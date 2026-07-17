"""
Use case : lister les jobs.

Regle d'autorisation : un administrateur voit tous les jobs ; un utilisateur
standard ne voit que les siens. L'autorisation est une regle applicative, exprimee
ici et non dans la couche HTTP.
"""

from __future__ import annotations

from domain.entities.compute_job import ComputeJob
from domain.entities.user import User
from domain.ports.job_repository_port import JobRepositoryPort


class ListJobs:
    def __init__(self, jobs: JobRepositoryPort) -> None:
        self.jobs = jobs

    def execute(self, requester: User) -> list[ComputeJob]:
        if requester.is_admin:
            return self.jobs.list_all()
        return self.jobs.list_by_owner(requester.id)
