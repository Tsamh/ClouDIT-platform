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
_MAX_OUTPUT_FILE_BYTES = 20 * 1024 * 1024   # taille max d'un fichier genere recupere
_MAX_OUTPUT_TOTAL_BYTES = 100 * 1024 * 1024  # taille max cumulee des fichiers generes

_NB_RUNNER_NAME = "__cloudit_run_nb.py"
# Execution NATIVE des notebooks : le .ipynb est execute tel quel (nbconvert
# --execute), ses sorties (textes, tableaux, images) sont ecrites DANS le
# notebook, qui est ensuite recupere et affiche cellule par cellule dans
# l'interface. Une cellule en erreur (ex: chemin de dataset incorrect) fait
# echouer l'execution avec le traceback complet.
_NB_RUNNER_SOURCE = """import json, subprocess, sys

nb_path = sys.argv[1]
run = subprocess.run([
    "jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace",
    "--allow-errors", "--ExecutePreprocessor.timeout=-1", nb_path,
])
if run.returncode != 0:
    sys.exit(run.returncode)

with open(nb_path, encoding="utf-8") as handle:
    nb = json.load(handle)

for cell in nb.get("cells", []):
    for output in cell.get("outputs", []) or []:
        if output.get("output_type") == "error":
            tb = chr(10).join(output.get("traceback", []))
            print(tb, file=sys.stderr)
            sys.exit(1)
sys.exit(0)
"""


class DockerSandboxExecutor(CodeExecutorPort):
    def __init__(
        self,
        image: str,
        network: str = "none",
        cpus: float = 1.0,
        memory_mb: int = 1024,
        pids_limit: int = 256,
        shm_mb: int = 1024,
        gpu: bool = False,
        pip_install: bool = False,
        workdir: str = "/work",
    ) -> None:
        self._image = image
        self._network = network
        self._cpus = cpus
        self._memory_mb = memory_mb
        self._pids_limit = pids_limit
        self._shm_mb = shm_mb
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
            # Execution native du notebook via un petit lanceur injecte dans /work.
            run = f"python {_NB_RUNNER_NAME} '{entrypoint}'"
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
            # Entrypoint neutralise : supprime la banniere des images NVIDIA (licence,
            # version PyTorch...) qui polluait la sortie des executions.
            entrypoint=[],
            shm_size=f"{self._shm_mb}m",
            ulimits=[
                docker.types.Ulimit(name="memlock", soft=-1, hard=-1),
                docker.types.Ulimit(name="stack", soft=67108864, hard=67108864),
            ],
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

        collected: dict[str, bytes] = {}
        try:
            # Injection du lanceur de notebooks + releve des empreintes des fichiers
            # d'entree (pour ne recuperer ensuite que les fichiers crees/modifies).
            runner_path = os.path.join(workspace_dir, _NB_RUNNER_NAME)
            if entrypoint.lower().endswith(".ipynb"):
                with open(runner_path, "w", encoding="utf-8") as handle:
                    handle.write(_NB_RUNNER_SOURCE)
            input_digests = self._digests(workspace_dir)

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

            # Recuperation des fichiers CREES ou MODIFIES par l'execution (resultats,
            # figures, notebook execute avec ses sorties...).
            try:
                collected = self._collect_outputs(container, input_digests)
            except Exception:  # noqa: BLE001 - ne jamais faire echouer le job pour ca
                logger.exception("Recuperation des fichiers generes impossible")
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
            "collected_files": collected,  # retire par le worker avant persistance
        }

    @staticmethod
    def _digests(src_dir: str) -> dict[str, str]:
        """Empreintes SHA-256 des fichiers d'entree (chemins relatifs)."""
        import hashlib

        digests: dict[str, str] = {}
        for root, _dirs, files in os.walk(src_dir):
            for name in files:
                path = os.path.join(root, name)
                rel = os.path.relpath(path, src_dir).replace(os.sep, "/")
                h = hashlib.sha256()
                with open(path, "rb") as handle:
                    for chunk in iter(lambda: handle.read(65536), b""):
                        h.update(chunk)
                digests[rel] = h.hexdigest()
        return digests

    def _collect_outputs(self, container, input_digests: dict[str, str]) -> dict[str, bytes]:
        """Extrait de /work les fichiers nouveaux ou modifies (bornes en taille)."""
        import hashlib

        stream, _stat = container.get_archive(self._workdir)
        buffer = io.BytesIO()
        for chunk in stream:
            buffer.write(chunk)
            if buffer.tell() > 512 * 1024 * 1024:  # garde-fou global sur l'archive
                logger.warning("Archive de sortie trop volumineuse : recuperation abandonnee")
                return {}
        buffer.seek(0)

        collected: dict[str, bytes] = {}
        total = 0
        with tarfile.open(fileobj=buffer, mode="r") as tar:
            for member in tar.getmembers():
                if not member.isfile():
                    continue
                rel = member.name.split("/", 1)[1] if "/" in member.name else member.name
                if not rel or rel == _NB_RUNNER_NAME or "__pycache__" in rel or rel.startswith("."):
                    continue
                if member.size > _MAX_OUTPUT_FILE_BYTES:
                    continue
                extracted = tar.extractfile(member)
                if extracted is None:
                    continue
                data = extracted.read()
                digest = hashlib.sha256(data).hexdigest()
                if input_digests.get(rel) == digest:
                    continue  # fichier d'entree inchange
                if total + len(data) > _MAX_OUTPUT_TOTAL_BYTES:
                    logger.warning("Limite cumulee des fichiers generes atteinte")
                    break
                collected[rel] = data
                total += len(data)
        return collected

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
