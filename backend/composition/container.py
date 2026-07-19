"""
Composition root : le SEUL endroit qui connait les classes concretes.

Ici, et nulle part ailleurs, on decide quel adaptateur implemente quel port. C'est
le coeur de l'injection de dependances : les use cases recoivent des interfaces,
le container fournit les implementations. Changer de strategie (ordonnanceur mono
-> cluster, GPU simule -> NVML, bac a sable Docker -> autre) se fait ici, pilote par
la configuration, sans toucher au domaine ni a l'application.
"""

from __future__ import annotations

import logging

from application.use_cases.cancel_job import CancelJob
from application.use_cases.get_job import GetJob
from application.use_cases.list_gpus import ListGpus
from application.use_cases.list_jobs import ListJobs
from application.use_cases.login_user import LoginUser
from application.use_cases.register_user import RegisterUser
from application.use_cases.submit_job import SubmitJob
<<<<<<< HEAD
from application.use_cases.workspace_service import WorkspaceService
=======
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
from composition.config import AppConfig
from domain.services.job_policy import JobPolicy
from infrastructure.gpu.cluster_scheduler import ClusterScheduler
from infrastructure.gpu.simulated_gpu_registry import SimulatedGpuRegistry
from infrastructure.gpu.single_node_scheduler import SingleNodeScheduler
from infrastructure.messaging.redpanda_event_publisher import RedpandaEventPublisher
from infrastructure.messaging.redpanda_job_queue import RedpandaJobQueue
from infrastructure.persistence.postgres_connection import PostgresDatabase
from infrastructure.persistence.postgres_job_repository import PostgresJobRepository
from infrastructure.persistence.postgres_user_repository import PostgresUserRepository
from infrastructure.sandbox.docker_sandbox_executor import DockerSandboxExecutor
from infrastructure.security.bcrypt_password_hasher import BcryptPasswordHasher
from infrastructure.security.jwt_token_service import JwtTokenService
from infrastructure.storage.minio_artifact_store import MinioArtifactStore

logger = logging.getLogger("cloudit.container")


class Container:
    def __init__(self, config: AppConfig) -> None:
        self.config = config

        # --- Adaptateurs (singletons) ---
        self._db = PostgresDatabase(config.postgres_dsn)
        self._user_repo = PostgresUserRepository(self._db)
        self._job_repo = PostgresJobRepository(self._db)
        self._events = RedpandaEventPublisher(config.kafka_bootstrap)
        self._queue = RedpandaJobQueue(config.kafka_bootstrap)
        self._artifacts = MinioArtifactStore(
            config.minio_endpoint, config.minio_access_key, config.minio_secret_key, config.minio_secure
        )
        self._hasher = BcryptPasswordHasher(config.bcrypt_rounds)
        self._tokens = JwtTokenService(config.jwt_secret, ttl_seconds=config.jwt_ttl_seconds)

        # --- Choix des strategies GPU (le levier 1 GPU -> N GPU) ---
        self._registry = self._build_registry()
        self._scheduler = self._build_scheduler()

        # --- Politique metier (quotas / garde-fous) ---
        self._policy = JobPolicy(
            allowed_job_types=config.allowed_job_types,
            max_gpu_per_job=config.max_gpu_per_job,
            max_runtime_seconds=config.max_runtime_seconds,
            max_active_jobs_per_user=config.max_active_jobs_per_user,
        )

    # ------------------------------------------------------------------ #
<<<<<<< HEAD
=======
    # Selection des implementations GPU en fonction de la configuration.
    # ------------------------------------------------------------------ #
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
    def _build_registry(self):
        mode = self.config.gpu_registry_mode.lower()

        def simulated():
            return SimulatedGpuRegistry(
                node_id=self.config.node_id,
                device_count=self.config.gpu_simulated_count,
                total_memory_mb=self.config.gpu_simulated_total_mb,
            )

        if mode == "simulated":
            return simulated()
        if mode == "nvml":
            from infrastructure.gpu.nvml_gpu_registry import NvmlGpuRegistry

            return NvmlGpuRegistry(self.config.node_id)

<<<<<<< HEAD
=======
        # mode "auto" : essayer le GPU reel, retomber sur le simule si indisponible.
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
        try:
            from infrastructure.gpu.nvml_gpu_registry import NvmlGpuRegistry

            registry = NvmlGpuRegistry(self.config.node_id)
            logger.info("Inventaire GPU : NVML (materiel reel detecte)")
            return registry
        except Exception as exc:  # noqa: BLE001
            logger.warning("NVML indisponible (%s) -> inventaire GPU simule", exc)
            return simulated()

    def _build_scheduler(self):
        if self.config.scheduler_strategy.lower() == "cluster":
            logger.info("Ordonnanceur : ClusterScheduler (multi-noeud)")
            return ClusterScheduler(self._registry)
        logger.info("Ordonnanceur : SingleNodeScheduler (mono-noeud)")
        return SingleNodeScheduler(self._registry)

<<<<<<< HEAD
    # --- Accesseurs sur les ports ------------------------------------- #
=======
    # ------------------------------------------------------------------ #
    # Accesseurs sur les ports (pour l'authentification, le worker, ...).
    # ------------------------------------------------------------------ #
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
    def user_repository(self):
        return self._user_repo

    def job_repository(self):
        return self._job_repo

    def token_service(self):
        return self._tokens

    def password_hasher(self):
        return self._hasher

    def gpu_registry(self):
        return self._registry

    def scheduler(self):
        return self._scheduler

    def event_publisher(self):
        return self._events

    def artifact_store(self):
        return self._artifacts

    def code_executor(self) -> DockerSandboxExecutor:
<<<<<<< HEAD
=======
        # Bac a sable Docker configure par l'environnement (image, limites, GPU...).
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
        return DockerSandboxExecutor(
            image=self.config.sandbox_image,
            network=self.config.sandbox_network,
            cpus=self.config.sandbox_cpus,
            memory_mb=self.config.sandbox_memory_mb,
            pids_limit=self.config.sandbox_pids_limit,
            gpu=self.config.sandbox_gpu,
            pip_install=self.config.sandbox_pip_install,
            workdir=self.config.sandbox_workdir,
        )

<<<<<<< HEAD
    def workspace_service(self) -> WorkspaceService:
        return WorkspaceService(
            self._artifacts,
            self.config.bucket_artifacts,
            self.config.max_upload_mb * 1024 * 1024,
        )

    # --- Fabriques de use cases --------------------------------------- #
=======
    # ------------------------------------------------------------------ #
    # Fabriques de use cases (objets legers, construits a la demande).
    # ------------------------------------------------------------------ #
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
    def register_user(self) -> RegisterUser:
        return RegisterUser(self._user_repo, self._hasher)

    def login_user(self) -> LoginUser:
        return LoginUser(self._user_repo, self._hasher, self._tokens)

    def submit_job(self) -> SubmitJob:
        return SubmitJob(self._job_repo, self._queue, self._policy, self._events)

    def list_jobs(self) -> ListJobs:
        return ListJobs(self._job_repo)

    def get_job(self) -> GetJob:
        return GetJob(self._job_repo)

    def cancel_job(self) -> CancelJob:
        return CancelJob(self._job_repo, self._events)

    def list_gpus(self) -> ListGpus:
        return ListGpus(self._registry)
