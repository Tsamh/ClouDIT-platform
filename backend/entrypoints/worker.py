"""
Point d'entrée : worker de calcul (conteneur "worker").

Boucle :
  1. consommer un identifiant de job dans la file `jobs.submitted` ;
  2. demander un placement GPU a l'ordonnanceur (SchedulerPort) ;
  3. telecharger le workspace de l'utilisateur (script + fichiers) depuis MinIO ;
  4. executer le script dans un CONTENEUR ISOLE dedie (DockerSandboxExecutor) ;
  5. renvoyer le resultat (stdout/stderr/code de sortie) et le statut, en base et
     en temps reel.

Mise a l'echelle multi-GPU : un worker par GPU, tous dans le meme groupe de
consommateurs ; Redpanda repartit les jobs automatiquement.
"""

from __future__ import annotations

import logging
import os
import shutil
import tempfile

from composition.config import AppConfig
from composition.container import Container
from domain.events import (
    EVENT_CANCELED,
    EVENT_FAILED,
    EVENT_PROGRESS,
    EVENT_RUNNING,
    EVENT_SCHEDULED,
    EVENT_SUCCEEDED,
    TOPIC_JOB_EVENTS,
    TOPIC_JOB_SUBMITTED,
    make_job_event,
)
from domain.value_objects.job_status import JobStatus
from infrastructure.messaging.redpanda_consumer import RedpandaConsumer


def _system_total_memory_mb() -> int:
    try:
        with open("/proc/meminfo", encoding="ascii") as handle:
            for line in handle:
                if line.startswith("MemTotal"):
                    return int(line.split()[1]) // 1024
    except Exception:  # noqa: BLE001
        pass
    return 0


def _exit_code_message(code: int) -> str:
    """Traduit le code de sortie du script en message comprehensible."""
    if code == 137:
        return "Le script a été arrêté : mémoire dépassée ou arrêt forcé (code 137)"
    if code == 139:
        return "Le script a planté : accès mémoire invalide (segmentation fault, code 139)"
    if code == 2:
        return "Il y a une erreur dans le code : Python n'a pas pu lancer le script (code 2)"
    if code < 0 or code > 128:
        return f"Le script a été interrompu par un signal système (code {code})"
    return f"Il y a une erreur dans le code (le script s'est terminé avec le code {code})"

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("cloudit.worker")


class Worker:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.container = Container(config)
        self.jobs = self.container.job_repository()
        self.scheduler = self.container.scheduler()
        self.events = self.container.event_publisher()
        self.store = self.container.artifact_store()
        self.executor = self.container.code_executor()
        self.user_limits = self.container.user_limits()
        self.users = self.container.user_repository()
        self.mailer = self.container.email_sender()
        self.consumer = RedpandaConsumer(
            config.kafka_bootstrap, group_id="workers", topics=[TOPIC_JOB_SUBMITTED]
        )

    def run(self) -> None:
        logger.info("Worker demarre (noeud=%s, sandbox=%s)", self.config.node_id, self.config.sandbox_image)
        try:
            while True:
                message = self.consumer.poll(1.0)
                if message and message.get("payload"):
                    job_id = message["payload"].get("job_id")
                    if job_id:
                        self._process(job_id)
                    self.consumer.commit()
        except KeyboardInterrupt:
            logger.info("Arret du worker demande")
        finally:
            self.consumer.close()

    def _process(self, job_id: str) -> None:
        job = self.jobs.get(job_id)
        if job is None:
            logger.warning("Job %s introuvable, ignore", job_id)
            return
        if job.status.is_terminal:
            logger.info("Job %s deja '%s', ignore", job_id, job.status.value)
            return

        workspace_dir = None
        try:
            # 1. Placement GPU.
            placement = self.scheduler.schedule(job.resource_request)
            job.mark_scheduled(placement)
            self.jobs.update(job)
            self.events.publish(
                TOPIC_JOB_EVENTS,
                make_job_event(job, EVENT_SCHEDULED, f"Placement GPU {placement.cuda_visible_devices}"),
            )

            # 2. Passage en RUNNING.
            job.mark_running()
            self.jobs.update(job)
            self.events.publish(TOPIC_JOB_EVENTS, make_job_event(job, EVENT_RUNNING, "Préparation du conteneur"))

            # 3. Telechargement du workspace utilisateur.
            workspace_dir = self._download_workspace(job)
            entrypoint = job.spec.params.get("entrypoint", "main.py")
            job.update_progress(10)
            self.jobs.update(job)
            self.events.publish(
                TOPIC_JOB_EVENTS, make_job_event(job, EVENT_PROGRESS, "Exécution dans le conteneur isolé")
            )

            # 4. Execution dans le bac a sable, avec les ressources de l'utilisateur :
            # limites fixees par l'admin, sinon defaut dynamique (machine partagee
            # equitablement entre les utilisateurs ayant une execution en cours).
            memory_mb, cpus = self._resources_for(job.owner_id)

            # Battement de progression : pendant l'execution, la barre avance
            # progressivement (10 -> 90) et l'interface voit le job vivre en direct.
            import time as _time
            run_started = _time.time()
            last_beat = [0.0]

            def _check_cancel() -> bool:
                now = _time.time()
                if now - last_beat[0] >= 3.0:
                    last_beat[0] = now
                    elapsed = now - run_started
                    pct = min(90.0, 10.0 + 80.0 * elapsed / (elapsed + 90.0))
                    try:
                        current = self.jobs.get(job_id)
                        if current and current.status == JobStatus.RUNNING:
                            current.update_progress(pct)
                            self.jobs.update(current)
                            self.events.publish(
                                TOPIC_JOB_EVENTS,
                                make_job_event(current, EVENT_PROGRESS, f"Exécution en cours ({int(elapsed)} s)"),
                            )
                    except Exception:  # noqa: BLE001
                        pass
                return self._is_canceled(job_id)

            result = self.executor.run(
                workspace_dir=workspace_dir,
                entrypoint=entrypoint,
                placement=placement,
                max_runtime_seconds=job.resource_request.max_runtime_seconds,
                should_cancel=_check_cancel,
                memory_mb=memory_mb,
                cpus=cpus,
            )

            # 5. Interpretation du resultat.
            if result.get("canceled"):
                logger.info("Job %s annule pendant l'execution", job_id)
                refreshed = self.jobs.get(job_id)
                if refreshed:
                    self.events.publish(TOPIC_JOB_EVENTS, make_job_event(refreshed, EVENT_CANCELED, "Annule"))
                return

            # Fichiers generes par l'execution -> object store (telechargement + rendu
            # du notebook execute). On les retire du resultat persiste en base.
            collected = result.pop("collected_files", {}) or {}
            output_names: list[str] = []
            if collected:
                bucket = job.spec.params.get("bucket", self.config.bucket_artifacts)
                prefix = job.spec.params.get("workspace", "")
                for rel, data in collected.items():
                    try:
                        self.store.put_bytes(bucket, f"{prefix}/outputs/{rel}", data)
                        output_names.append(rel)
                    except Exception:  # noqa: BLE001
                        logger.exception("Envoi du fichier genere %s impossible", rel)
            result["outputs"] = sorted(output_names)

            job.result = result  # on conserve toujours la sortie, succes ou echec
            if result.get("timed_out"):
                job.mark_failed(f"Temps d'exécution dépassé ({job.resource_request.max_runtime_seconds}s)")
                self.jobs.update(job)
                self.events.publish(TOPIC_JOB_EVENTS, make_job_event(job, EVENT_FAILED, "Délai dépassé"))
            elif result.get("exit_code") == 0:
                job.mark_succeeded(result)
                self.jobs.update(job)
                self.events.publish(TOPIC_JOB_EVENTS, make_job_event(job, EVENT_SUCCEEDED, "Terminé avec succès"))
            else:
                job.mark_failed(_exit_code_message(int(result.get("exit_code", -1))))
                self.jobs.update(job)
                self.events.publish(TOPIC_JOB_EVENTS, make_job_event(job, EVENT_FAILED, "Échec d'exécution"))
            logger.info("Job %s traite (code=%s)", job_id, result.get("exit_code"))
            self._notify_completion(job)

        except Exception as exc:  # noqa: BLE001
            logger.exception("Echec du traitement du job %s", job_id)
            refreshed = self.jobs.get(job_id)
            if refreshed and not refreshed.status.is_terminal:
                refreshed.mark_failed(str(exc))
                self.jobs.update(refreshed)
                self.events.publish(TOPIC_JOB_EVENTS, make_job_event(refreshed, EVENT_FAILED, str(exc)))
        finally:
            if workspace_dir:
                shutil.rmtree(workspace_dir, ignore_errors=True)

    def _notify_completion(self, job) -> None:
        """E-mail personnalise de fin d'execution (si l'utilisateur l'a active)."""
        try:
            if not self.mailer.is_enabled():
                return
            owner = self.users.get_by_id(job.owner_id)
            if owner is None or not owner.notify_email:
                return
            entrypoint = job.spec.params.get("entrypoint", "script")
            ok = job.status.value == "succeeded"
            statut = "réussie ✅" if ok else f"terminée en échec ❌ ({job.error or 'erreur'})"
            duree = ""
            if job.started_at and job.finished_at:
                secondes = int((job.finished_at - job.started_at).total_seconds())
                duree = f"Durée : {secondes // 60} min {secondes % 60} s\n"
            self.mailer.send(
                to=owner.email,
                subject=f"ClouDIT — Votre exécution « {entrypoint} » est terminée",
                body=(
                    f"Bonjour {owner.username},\n\n"
                    f"Votre exécution « {entrypoint} » sur le GPU du DIT est {statut}.\n"
                    f"{duree}\n"
                    f"Retrouvez la sortie complète et les fichiers générés dans votre\n"
                    f"espace ClouDIT, section « Mes exécutions ».\n\n"
                    f"— L'équipe ClouDIT, Dakar Institute of Technology"
                ),
            )
        except Exception:  # noqa: BLE001 - ne jamais faire echouer un job pour un e-mail
            logger.exception("Envoi de l'e-mail de fin d'execution impossible")

    def _resources_for(self, owner_id: str) -> tuple[int | None, float | None]:
        """(memoire Mo, cpus) pour ce job : limites admin ou defauts dynamiques."""
        import os as _os

        custom = {}
        try:
            custom = self.user_limits.get(owner_id) or {}
        except Exception:  # noqa: BLE001 - jamais bloquer une execution pour ca
            pass
        active_users = 1
        try:
            active_users = max(1, self.jobs.count_users_with_active_jobs())
        except Exception:  # noqa: BLE001
            pass
        total_mb = _system_total_memory_mb()
        total_cpus = _os.cpu_count() or 1
        memory = custom.get("memory_mb") or max(
            self.config.sandbox_memory_mb, int(total_mb * 0.8) // active_users if total_mb else 0
        )
        cpus = custom.get("cpus") or max(self.config.sandbox_cpus, round(total_cpus / active_users, 2))
        return int(memory) if memory else None, float(cpus) if cpus else None

    def _download_workspace(self, job) -> str:
        """Recopie les fichiers du workspace (MinIO) dans un dossier temporaire local."""
        params = job.spec.params
        bucket = params.get("bucket", self.config.bucket_artifacts)
        prefix = params["workspace"]
        temp_dir = tempfile.mkdtemp(prefix="cloudit_job_")
        for object_name in self.store.list_objects(bucket, prefix):
            relative = object_name[len(prefix):].lstrip("/")
            if not relative:
                continue
            data = self.store.get_bytes(bucket, object_name)
            destination = os.path.join(temp_dir, relative)
            os.makedirs(os.path.dirname(destination), exist_ok=True)
            with open(destination, "wb") as handle:
                handle.write(data)
        return temp_dir

    def _is_canceled(self, job_id: str) -> bool:
        current = self.jobs.get(job_id)
        return current is not None and current.status == JobStatus.CANCELED


def main() -> None:
    Worker(AppConfig()).run()


if __name__ == "__main__":
    main()
