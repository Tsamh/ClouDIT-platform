"""
Use case : consulter un job precis.

Verifie l'existence (NotFoundError) puis l'appartenance : seul le proprietaire ou
un administrateur peut consulter un job (AuthorizationError sinon).
"""

from __future__ import annotations

from domain.entities.compute_job import ComputeJob
from domain.entities.user import User
from domain.errors import AuthorizationError, NotFoundError
from domain.ports.job_repository_port import JobRepositoryPort


class GetJob:
    def __init__(self, jobs: JobRepositoryPort) -> None:
        self.jobs = jobs

    def execute(self, requester: User, job_id: str) -> ComputeJob:
        job = self.jobs.get(job_id)
        if job is None:
            raise NotFoundError("Job introuvable")
        if not requester.is_admin and job.owner_id != requester.id:
            raise AuthorizationError("Accès refusé à ce job")
        return job
