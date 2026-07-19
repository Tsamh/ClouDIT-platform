"""
Use case : annuler un job.

L'annulation est cooperative : on marque le job CANCELED en base et on publie un
evenement. Si le job est deja en cours d'execution, le worker verifie regulierement
le statut et interrompt proprement le calcul (voir entrypoints/worker.py).
"""

from __future__ import annotations

from domain.entities.compute_job import ComputeJob
from domain.entities.user import User
from domain.errors import AuthorizationError, NotFoundError
from domain.events import EVENT_CANCELED, TOPIC_JOB_EVENTS, make_job_event
from domain.ports.event_publisher_port import EventPublisherPort
from domain.ports.job_repository_port import JobRepositoryPort


class CancelJob:
    def __init__(self, jobs: JobRepositoryPort, events: EventPublisherPort) -> None:
        self.jobs = jobs
        self.events = events

    def execute(self, requester: User, job_id: str) -> ComputeJob:
        job = self.jobs.get(job_id)
        if job is None:
            raise NotFoundError("Job introuvable")
        if not requester.is_admin and job.owner_id != requester.id:
            raise AuthorizationError("Accès refusé à ce job")

        job.mark_canceled()  # leve InvalidStateTransition si deja termine
        self.jobs.update(job)
        self.events.publish(
            TOPIC_JOB_EVENTS, make_job_event(job, EVENT_CANCELED, "Annulation demandée")
        )
        return job
