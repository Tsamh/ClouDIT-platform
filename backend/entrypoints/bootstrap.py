"""
Point d'entrée : initialisation du systeme (conteneur "bootstrap", one-shot).

Responsabilites (idempotentes : rejouables sans effet de bord) :
  1. attendre puis creer la base PostgreSQL applicative si besoin ;
  2. creer le schema (tables users et jobs + index) ;
  3. creer les buckets MinIO (artifacts, datasets) ;
  4. creer les topics Redpanda (jobs.submitted, jobs.events) ;
  5. creer le compte administrateur initial.

Le conteneur se termine ensuite proprement (restart: "no").
"""

from __future__ import annotations

import logging
import time
import uuid
from datetime import datetime, timezone

import psycopg2

from composition.config import AppConfig
from domain.entities.user import User
from domain.events import TOPIC_JOB_EVENTS, TOPIC_JOB_SUBMITTED
from domain.value_objects.role import Role
from infrastructure.persistence.postgres_connection import PostgresDatabase
from infrastructure.persistence.postgres_user_repository import PostgresUserRepository
from infrastructure.security.bcrypt_password_hasher import BcryptPasswordHasher
from infrastructure.storage.minio_artifact_store import MinioArtifactStore

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("cloudit.bootstrap")


def _retry(step_name: str, func, attempts: int = 60, delay: float = 2.0):
    """Reessaie une etape jusqu'a ce qu'une dependance soit prete (ou echec definitif)."""
    last_error = None
    for attempt in range(1, attempts + 1):
        try:
            return func()
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            logger.info("En attente de '%s' (%d/%d) : %s", step_name, attempt, attempts, exc)
            time.sleep(delay)
    raise RuntimeError(f"Echec de l'etape '{step_name}' : {last_error}")


# --- 1. Base de donnees ------------------------------------------------- #
def ensure_database(config: AppConfig) -> None:
    conn = psycopg2.connect(config.postgres_admin_dsn)
    conn.autocommit = True
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (config.postgres_db,))
            if cur.fetchone() is None:
                cur.execute(f'CREATE DATABASE "{config.postgres_db}"')
                logger.info("Base de donnees creee : %s", config.postgres_db)
            else:
                logger.info("Base de donnees deja presente : %s", config.postgres_db)
    finally:
        conn.close()


_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id            TEXT PRIMARY KEY,
    email         TEXT UNIQUE NOT NULL,
    username      TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL DEFAULT 'user',
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS jobs (
    id               TEXT PRIMARY KEY,
    owner_id         TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_type         TEXT NOT NULL,
    params           JSONB NOT NULL DEFAULT '{}'::jsonb,
    dataset_ref      TEXT,
    resource_request JSONB NOT NULL DEFAULT '{}'::jsonb,
    status           TEXT NOT NULL DEFAULT 'queued',
    progress         DOUBLE PRECISION NOT NULL DEFAULT 0,
    placement        JSONB,
    result           JSONB,
    error            TEXT,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    started_at       TIMESTAMPTZ,
    finished_at      TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_jobs_owner   ON jobs(owner_id);
CREATE INDEX IF NOT EXISTS idx_jobs_status  ON jobs(status);
CREATE INDEX IF NOT EXISTS idx_jobs_created ON jobs(created_at DESC);

-- Journal des executions (quota glissant 24h). Jamais purge par la suppression
-- des jobs : la suppression d'une execution ne "rembourse" pas le quota.
CREATE TABLE IF NOT EXISTS execution_log (
    id         BIGSERIAL PRIMARY KEY,
    owner_id   TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_execlog_owner_created ON execution_log(owner_id, created_at DESC);

-- Notifications par e-mail de fin d'execution (opt-in, desactive par defaut).
ALTER TABLE users ADD COLUMN IF NOT EXISTS notify_email BOOLEAN NOT NULL DEFAULT FALSE;

-- Codes de reinitialisation de mot de passe (haches, expiration courte).
CREATE TABLE IF NOT EXISTS password_resets (
    user_id    TEXT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    code_hash  TEXT NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    attempts   INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Limites personnalisees par utilisateur (fixees par l'admin). Absence de ligne
-- ou valeur NULL = defaut de la plateforme (dynamique pour RAM/CPU).
CREATE TABLE IF NOT EXISTS user_limits (
    user_id                TEXT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    max_executions_per_day INTEGER,
    memory_mb              INTEGER,
    cpus                   DOUBLE PRECISION,
    updated_at             TIMESTAMPTZ NOT NULL DEFAULT now()
);
"""


def ensure_schema(config: AppConfig) -> None:
    db = PostgresDatabase(config.postgres_dsn)
    with db.cursor() as cur:
        cur.execute(_SCHEMA_SQL)
    logger.info("Schema PostgreSQL pret (tables users, jobs, execution_log)")


# --- 2. Stockage objet -------------------------------------------------- #
def ensure_buckets(config: AppConfig) -> None:
    store = MinioArtifactStore(
        config.minio_endpoint, config.minio_access_key, config.minio_secret_key, config.minio_secure
    )
    for bucket in (config.bucket_artifacts, config.bucket_datasets):
        store.ensure_bucket(bucket)
        logger.info("Bucket MinIO pret : %s", bucket)


# --- 3. Topics du bus --------------------------------------------------- #
def ensure_topics(config: AppConfig) -> None:
    from confluent_kafka.admin import AdminClient, NewTopic

    admin = AdminClient({"bootstrap.servers": config.kafka_bootstrap})
    # jobs.submitted : plusieurs partitions pour permettre a plusieurs workers de
    # consommer en parallele (mise a l'echelle multi-GPU). jobs.events : 1 suffit.
    topics = [
        NewTopic(TOPIC_JOB_SUBMITTED, num_partitions=6, replication_factor=1),
        NewTopic(TOPIC_JOB_EVENTS, num_partitions=1, replication_factor=1),
    ]
    futures = admin.create_topics(topics)
    for topic, future in futures.items():
        try:
            future.result()
            logger.info("Topic cree : %s", topic)
        except Exception as exc:  # noqa: BLE001
            # "TopicExistsException" est un cas normal en re-execution.
            logger.info("Topic %s : %s", topic, exc)


# --- 4. Compte administrateur ------------------------------------------ #
def ensure_admin(config: AppConfig) -> None:
    users = PostgresUserRepository(PostgresDatabase(config.postgres_dsn))
    if users.get_by_email(config.admin_email.lower()) is not None:
        logger.info("Administrateur deja present : %s", config.admin_email)
        return
    hasher = BcryptPasswordHasher(config.bcrypt_rounds)
    admin = User(
        id=str(uuid.uuid4()),
        email=config.admin_email.lower(),
        username=config.admin_username,
        password_hash=hasher.hash(config.admin_password),
        role=Role.ADMIN,
        created_at=datetime.now(timezone.utc),
    )
    users.add(admin)
    logger.info("Administrateur cree : %s (pseudo=%s)", config.admin_email, config.admin_username)


def main() -> None:
    config = AppConfig()
    logger.info("=== BOOTSTRAP ClouDIT ===")

    _retry("postgres", lambda: ensure_database(config))
    _retry("schema", lambda: ensure_schema(config))
    _retry("minio", lambda: ensure_buckets(config))
    _retry("redpanda", lambda: ensure_topics(config))
    _retry("admin", lambda: ensure_admin(config))

    logger.info("=== BOOTSTRAP TERMINE : systeme pret ===")


if __name__ == "__main__":
    main()
