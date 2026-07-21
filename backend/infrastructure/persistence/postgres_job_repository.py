"""
Adaptateur : implementation Postgres du JobRepositoryPort.

Reconstruit les Value Objects (JobSpec, ResourceRequest, Placement) a partir des
colonnes JSONB. La table `jobs` est la source de verite du cycle de vie ; le worker
et l'API la mettent a jour au travers de ce meme depot.
"""

from __future__ import annotations

from psycopg2.extras import Json

from domain.entities.compute_job import ComputeJob
from domain.ports.job_repository_port import JobRepositoryPort
from domain.value_objects.job_spec import JobSpec
from domain.value_objects.job_status import JobStatus
from domain.value_objects.placement import Placement
from domain.value_objects.resource_request import ResourceRequest
from infrastructure.persistence.postgres_connection import PostgresDatabase

# Statuts consideres "actifs" (pour le calcul des quotas).
_ACTIVE_STATUSES = (JobStatus.QUEUED.value, JobStatus.SCHEDULED.value, JobStatus.RUNNING.value)


def _row_to_job(row: dict) -> ComputeJob:
    spec = JobSpec(
        job_type=row["job_type"],
        params=row["params"] or {},
        dataset_ref=row["dataset_ref"],
    )
    return ComputeJob(
        id=row["id"],
        owner_id=row["owner_id"],
        spec=spec,
        resource_request=ResourceRequest.from_dict(row["resource_request"]),
        status=JobStatus(row["status"]),
        progress=float(row["progress"]),
        placement=Placement.from_dict(row["placement"]),
        result=row["result"],
        error=row["error"],
        created_at=row["created_at"],
        started_at=row["started_at"],
        finished_at=row["finished_at"],
    )


class PostgresJobRepository(JobRepositoryPort):
    def __init__(self, db: PostgresDatabase) -> None:
        self.db = db

    def add(self, job: ComputeJob) -> None:
        with self.db.cursor() as cur:
            cur.execute(
                """
                INSERT INTO jobs (
                    id, owner_id, job_type, params, dataset_ref, resource_request,
                    status, progress, placement, result, error,
                    created_at, started_at, finished_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    job.id, job.owner_id, job.spec.job_type, Json(job.spec.params),
                    job.spec.dataset_ref, Json(job.resource_request.to_dict()),
                    job.status.value, job.progress,
                    Json(job.placement.to_dict()) if job.placement else None,
                    Json(job.result) if job.result is not None else None,
                    job.error, job.created_at, job.started_at, job.finished_at,
                ),
            )

    def update(self, job: ComputeJob) -> None:
        with self.db.cursor() as cur:
            cur.execute(
                """
                UPDATE jobs SET
                    status = %s, progress = %s, placement = %s, result = %s,
                    error = %s, started_at = %s, finished_at = %s
                WHERE id = %s
                """,
                (
                    job.status.value, job.progress,
                    Json(job.placement.to_dict()) if job.placement else None,
                    Json(job.result) if job.result is not None else None,
                    job.error, job.started_at, job.finished_at, job.id,
                ),
            )

    def get(self, job_id: str) -> ComputeJob | None:
        with self.db.cursor() as cur:
            cur.execute("SELECT * FROM jobs WHERE id = %s", (job_id,))
            row = cur.fetchone()
        return _row_to_job(row) if row else None

    def list_by_owner(self, owner_id: str) -> list[ComputeJob]:
        with self.db.cursor() as cur:
            cur.execute(
                "SELECT * FROM jobs WHERE owner_id = %s ORDER BY created_at DESC", (owner_id,)
            )
            rows = cur.fetchall()
        return [_row_to_job(r) for r in rows]

    def list_all(self) -> list[ComputeJob]:
        with self.db.cursor() as cur:
            cur.execute("SELECT * FROM jobs ORDER BY created_at DESC")
            rows = cur.fetchall()
        return [_row_to_job(r) for r in rows]

    def delete(self, job_id: str) -> None:
        with self.db.cursor() as cur:
            cur.execute("DELETE FROM jobs WHERE id = %s", (job_id,))

    def list_active_all(self) -> list[ComputeJob]:
        with self.db.cursor() as cur:
            cur.execute(
                "SELECT * FROM jobs WHERE status = ANY(%s) ORDER BY created_at DESC",
                (list(_ACTIVE_STATUSES),),
            )
            rows = cur.fetchall()
        return [_row_to_job(r) for r in rows]

    def count_users_with_active_jobs(self) -> int:
        with self.db.cursor() as cur:
            cur.execute(
                "SELECT COUNT(DISTINCT owner_id) AS n FROM jobs WHERE status = ANY(%s)",
                (list(_ACTIVE_STATUSES),),
            )
            row = cur.fetchone()
        return int(row["n"]) if row else 0

    def count_active_by_owner(self, owner_id: str) -> int:
        with self.db.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) AS n FROM jobs WHERE owner_id = %s AND status = ANY(%s)",
                (owner_id, list(_ACTIVE_STATUSES)),
            )
            row = cur.fetchone()
        return int(row["n"]) if row else 0
