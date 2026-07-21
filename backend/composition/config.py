"""
Configuration centrale (lue depuis les variables d'environnement).

Regrouper toute la configuration ici (et nulle part ailleurs) evite les
`os.getenv` disperses. C'est aussi ce qui rend le systeme parametrable sans
recompiler : choix de l'ordonnanceur, mode d'inventaire GPU, bac a sable, quotas...
"""

from __future__ import annotations

import os
import socket
from dataclasses import dataclass, field


def _get(name: str, default: str) -> str:
    return os.getenv(name, default)


def _get_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


def _get_bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


def _get_list(name: str, default: list[str]) -> list[str]:
    raw = os.getenv(name)
    if not raw:
        return default
    return [item.strip() for item in raw.split(",") if item.strip()]


@dataclass
class AppConfig:
    # --- Identite du noeud ---
    node_id: str = field(default_factory=lambda: _get("NODE_ID", socket.gethostname()))

    # --- PostgreSQL ---
    postgres_host: str = field(default_factory=lambda: _get("POSTGRES_HOST", "postgres"))
    postgres_port: int = field(default_factory=lambda: _get_int("POSTGRES_PORT", 5432))
    postgres_db: str = field(default_factory=lambda: _get("POSTGRES_DB", "cloudit"))
    postgres_user: str = field(default_factory=lambda: _get("POSTGRES_USER", "cloudit"))
    postgres_password: str = field(default_factory=lambda: _get("POSTGRES_PASSWORD", "cloudit"))
    postgres_admin_db: str = field(default_factory=lambda: _get("POSTGRES_ADMIN_DB", "postgres"))

    # --- Bus d'evenements / file (Redpanda/Kafka) ---
    kafka_bootstrap: str = field(
        default_factory=lambda: _get("KAFKA_BOOTSTRAP_SERVERS", "redpanda:9092")
    )

    # --- Stockage objet (MinIO) ---
    minio_endpoint: str = field(default_factory=lambda: _get("MINIO_ENDPOINT", "minio:9000"))
    minio_access_key: str = field(default_factory=lambda: _get("MINIO_ACCESS_KEY", "cloudit"))
    minio_secret_key: str = field(default_factory=lambda: _get("MINIO_SECRET_KEY", "cloudit-secret"))
    minio_secure: bool = field(default_factory=lambda: _get_bool("MINIO_SECURE", False))
    bucket_artifacts: str = field(default_factory=lambda: _get("MINIO_ARTIFACTS_BUCKET", "artifacts"))
    bucket_datasets: str = field(default_factory=lambda: _get("MINIO_DATASETS_BUCKET", "datasets"))

    # --- Inventaire GPU : auto | nvml | simulated ---
    gpu_registry_mode: str = field(default_factory=lambda: _get("GPU_REGISTRY_MODE", "auto"))
    gpu_simulated_count: int = field(default_factory=lambda: _get_int("GPU_SIMULATED_COUNT", 1))
    gpu_simulated_total_mb: int = field(
        default_factory=lambda: _get_int("GPU_SIMULATED_TOTAL_MB", 131072)
    )

    # --- Ordonnanceur : single_node | cluster ---
    scheduler_strategy: str = field(default_factory=lambda: _get("SCHEDULER_STRATEGY", "single_node"))

    # --- Securite ---
    jwt_secret: str = field(default_factory=lambda: _get("JWT_SECRET", "change-me-in-production"))
    jwt_ttl_seconds: int = field(default_factory=lambda: _get_int("JWT_TTL_SECONDS", 86400))
    bcrypt_rounds: int = field(default_factory=lambda: _get_int("BCRYPT_ROUNDS", 12))
    cors_origins: list[str] = field(
        default_factory=lambda: _get_list("CORS_ORIGINS", ["http://localhost:5173", "http://localhost"])
    )

    # --- Politique des jobs (quotas / garde-fous) ---
    # Le seul "type" de job est desormais l'execution d'un script utilisateur.
    allowed_job_types: list[str] = field(
        default_factory=lambda: _get_list("ALLOWED_JOB_TYPES", ["python_script"])
    )
    max_gpu_per_job: int = field(default_factory=lambda: _get_int("MAX_GPU_PER_JOB", 1))
    max_runtime_seconds: int = field(default_factory=lambda: _get_int("MAX_RUNTIME_SECONDS", 3600))
    max_active_jobs_per_user: int = field(
        default_factory=lambda: _get_int("MAX_ACTIVE_JOBS_PER_USER", 5)
    )
    max_upload_mb: int = field(default_factory=lambda: _get_int("MAX_UPLOAD_MB", 100))
    max_executions_per_day: int = field(
        default_factory=lambda: _get_int("MAX_EXECUTIONS_PER_DAY", 40)
    )
    execution_cooldown_seconds: int = field(
        default_factory=lambda: _get_int("EXECUTION_COOLDOWN_SECONDS", 3600)
    )

    # --- Bac a sable d'execution (conteneur isole par job) ---
    sandbox_image: str = field(default_factory=lambda: _get("SANDBOX_IMAGE", "cloudit-sandbox:latest"))
    sandbox_network: str = field(default_factory=lambda: _get("SANDBOX_NETWORK", "none"))
    sandbox_pip_install: bool = field(default_factory=lambda: _get_bool("SANDBOX_PIP_INSTALL", False))
    sandbox_cpus: float = field(default_factory=lambda: float(_get("SANDBOX_CPUS", "1.0")))
    sandbox_memory_mb: int = field(default_factory=lambda: _get_int("SANDBOX_MEMORY_MB", 1024))
    sandbox_pids_limit: int = field(default_factory=lambda: _get_int("SANDBOX_PIDS_LIMIT", 256))
    sandbox_shm_mb: int = field(default_factory=lambda: _get_int("SANDBOX_SHM_MB", 1024))
    sandbox_gpu: bool = field(default_factory=lambda: _get_bool("SANDBOX_GPU", False))
    sandbox_workdir: str = field(default_factory=lambda: _get("SANDBOX_WORKDIR", "/work"))

    # --- E-mail (SMTP) : vide = notifications et mot de passe oublie desactives ---
    smtp_host: str = field(default_factory=lambda: _get("SMTP_HOST", ""))
    smtp_port: int = field(default_factory=lambda: _get_int("SMTP_PORT", 587))
    smtp_user: str = field(default_factory=lambda: _get("SMTP_USER", ""))
    smtp_password: str = field(default_factory=lambda: _get("SMTP_PASSWORD", ""))
    smtp_from: str = field(default_factory=lambda: _get("SMTP_FROM", ""))
    smtp_tls: bool = field(default_factory=lambda: _get_bool("SMTP_TLS", True))

    # --- Compte administrateur initial (cree par le bootstrap) ---
    admin_email: str = field(default_factory=lambda: _get("ADMIN_EMAIL", "admin@cloudit.dit"))
    admin_username: str = field(default_factory=lambda: _get("ADMIN_USERNAME", "admin"))
    admin_password: str = field(default_factory=lambda: _get("ADMIN_PASSWORD", "admin12345"))

    # --- Serveur HTTP ---
    api_port: int = field(default_factory=lambda: _get_int("API_PORT", 5000))

    @property
    def postgres_dsn(self) -> str:
        return (
            f"host={self.postgres_host} port={self.postgres_port} dbname={self.postgres_db} "
            f"user={self.postgres_user} password={self.postgres_password}"
        )

    @property
    def postgres_admin_dsn(self) -> str:
        """DSN vers la base d'administration (pour creer la base applicative au bootstrap)."""
        return (
            f"host={self.postgres_host} port={self.postgres_port} dbname={self.postgres_admin_db} "
            f"user={self.postgres_user} password={self.postgres_password}"
        )
