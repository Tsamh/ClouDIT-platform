"""
Adaptateur : execution du code utilisateur dans un conteneur Docker isole.

Pour chaque job, on cree un conteneur ephemere dedie, on y injecte les fichiers du
workspace (via put_archive, donc AUCUN montage d'un chemin de l'hote), on execute le
script (ou le notebook), on capture la sortie, puis on detruit le conteneur.

Types d'entree supportes :
- .py  -> execute avec `python <entrypoint>` ;
- .ipynb -> converti en script par nbconvert puis execute (`jupyter nbconvert
  --to script --stdout <nb> | python -`), ce qui donne la sortie du notebook.

Durcissement (bac a sable) : reseau desactive par defaut, capabilities retirees,
no-new-privileges, utilisateur non-root, limites memoire/CPU/PID, delai maximal,
suppression du conteneur apres usage.

Dependances : image de base SANDBOX_IMAGE (pile scientifique preinstallee) ; si un
requirements.txt est present et SANDBOX_PIP_INSTALL=true, il est installe avant le run.
"""

from __future__ import annotations

import io
import logging
import os
import tarfile
import time
from typing import Callable

from domain.ports.code_executor_port import CodeExecutorPort
from domain.value_objects.placement import Placement

logger = logging.getLogger("cloudit.sandbox")

_MAX_LOG_CHARS = 64 * 1024  # on ne conserve que les derniers 64 Ko de logs


class DockerSandboxExecutor(CodeExecutorPort):
    def __init__(
        self,
        image: str,
        network: str = "none",
        cpus: float = 1.0,
        memory_mb: int = 1024,
        pids_limit: int = 256,
        gpu: bool = False,
        pip_install: bool = False,
        workdir: str = "/work",
    ) -> None:
        self._image = image
        self._network = network
        self._cpus = cpus
        self._memory_mb = memory_mb
        self._pids_limit = pids_limit
        self._gpu = gpu
        self._pip_install = pip_install
        self._workdir = workdir
        self._client = None  # connexion Docker paresseuse

    def _docker(self):
        if self._client is None:
            import docker  # import local : dependance presente uniquement cote worker

            self._client = docker.from_env()
        return self._client

    def _build_command(self, workspace_dir: str, entrypoint: str):
        """Construit la commande a executer selon le type de fichier et pip."""
        is_notebook = entrypoint.lower().endswith(".ipynb")
        if is_notebook:
            # Convertit le notebook en script puis l'execute ; la sortie du notebook
            # (print, resultats) est capturee sur stdout.
            run = f"jupyter nbconvert --to script --stdout '{entrypoint}' | python -"
        else:
            run = f"python '{entrypoint}'"

        has_requirements = os.path.exists(os.path.join(workspace_dir, "requirements.txt"))
        if self._pip_install and has_requirements:
            run = f"pip install --no-cache-dir -r requirements.txt && {run}"
            return ["sh", "-c", run]

        if is_notebook:
            return ["sh", "-c", run]
        # Cas simple .py sans pip : forme exec (pas de shell).
        return ["python", entrypoint]

    def run(
        self,
        workspace_dir: str,
        entrypoint: str,
        placement: Placement,
        max_runtime_seconds: int,
        should_cancel: Callable[[], bool],
        memory_mb: int | None = None,
        cpus: float | None = None,
    ) -> dict:
        import docker

        client = self._docker()
        command = self._build_command(workspace_dir, entrypoint)

        # Attribution GPU (seulement si active et un placement existe).
        device_requests = None
        cuda_visible = ""
        if self._gpu and placement.device_indices:
            device_requests = [
                docker.types.DeviceRequest(
                    device_ids=[str(i) for i in placement.device_indices], capabilities=[["gpu"]]
                )
            ]
            cuda_visible = placement.cuda_visible_devices

        container = client.containers.create(
            image=self._image,
            command=command,
            runtime="nvidia" if self._gpu else None,
            working_dir=self._workdir,
            network_mode=self._network,
            mem_limit=f"{memory_mb or self._memory_mb}m",
            nano_cpus=int((cpus or self._cpus) * 1_000_000_000),
            pids_limit=self._pids_limit,
            cap_drop=["ALL"],
            security_opt=["no-new-privileges:true"],
            user="1000:1000",
            environment={
                "CUDA_VISIBLE_DEVICES": cuda_visible,
                # Runtime nvidia (Jetson) : expose le(s) GPU du placement, rien sinon.
                "NVIDIA_VISIBLE_DEVICES": (cuda_visible or "all") if self._gpu else "void",
                "HOME": self._workdir,
                "PYTHONUNBUFFERED": "1",
            },
            device_requests=device_requests,
            detach=True,
            tty=False,
        )

        timed_out = False
        canceled = False
        exit_code = -1
        stdout = ""
        stderr = ""

        try:
            # Injection des fichiers du workspace dans /work (pas de montage hote).
            container.put_archive(self._workdir, self._make_tar(workspace_dir))
            container.start()

            started = time.time()
            while True:
                container.reload()
                if container.status == "exited":
                    exit_code = int(container.attrs.get("State", {}).get("ExitCode", -1))
                    break
                if should_cancel and should_cancel():
                    container.kill()
                    canceled = True
                    break
                if time.time() - started > max_runtime_seconds:
                    container.kill()
                    timed_out = True
                    break
                time.sleep(1)

            stdout = self._logs(container, stdout=True)
            stderr = self._logs(container, stdout=False)
        finally:
            try:
                container.remove(force=True)
            except Exception:  # noqa: BLE001
                pass

        return {
            "exit_code": exit_code,
            "stdout": stdout,
            "stderr": stderr,
            "timed_out": timed_out,
            "canceled": canceled,
            "device": placement.cuda_visible_devices,
        }

    @staticmethod
    def _logs(container, stdout: bool) -> str:
        try:
            data = container.logs(stdout=stdout, stderr=not stdout)
        except Exception:  # noqa: BLE001
            return ""
        text = data.decode("utf-8", errors="replace")
        if len(text) > _MAX_LOG_CHARS:
            text = "...[tronque]\n" + text[-_MAX_LOG_CHARS:]
        return text

    @staticmethod
    def _make_tar(src_dir: str) -> bytes:
        """Construit une archive tar (en memoire) du workspace, fichiers appartenant a uid 1000."""
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w") as tar:
            for name in sorted(os.listdir(src_dir)):
                path = os.path.join(src_dir, name)
                info = tar.gettarinfo(path, arcname=name)
                info.uid = 1000
                info.gid = 1000
                if info.isfile():
                    with open(path, "rb") as handle:
                        tar.addfile(info, handle)
                else:
                    tar.addfile(info)
        return buffer.getvalue()
