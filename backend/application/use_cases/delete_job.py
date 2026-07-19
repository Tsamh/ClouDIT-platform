"""
Use case : supprimer une execution de l'historique.

Seul le proprietaire (ou un admin) peut supprimer. Si le job est encore actif, il
est d'abord annule (cooperativement) puis supprime. La suppression ne restitue
PAS le quota d'executions (le journal execution_log est conserve).
"""

from __future__ import annotations

from domain.entities.user import User
from domain.errors import AuthorizationError, NotFoundError
from domain.events import EVENT_CANCELED, TOPIC_JOB_EVENTS, make_job_event
from domain.ports.event_publisher_port import EventPublisherPort
from domain.ports.job_repository_port import JobRepositoryPort


class DeleteJob:
    def __init__(self, jobs: JobRepositoryPort, events: EventPublisherPort) -> None:
        self.jobs = jobs
        self.events = events

    def execute(self, requester: User, job_id: str) -> None:
        job = self.jobs.get(job_id)
        if job is None:
            raise NotFoundError("Job introuvable")
        if not requester.is_admin and job.owner_id != requester.id:
            raise AuthorizationError("Acces refuse a ce job")

        # Job encore actif : annulation cooperative avant suppression.
        if not job.status.is_terminal:
            try:
                job.mark_canceled()
                self.jobs.update(job)
                self.events.publish(
                    TOPIC_JOB_EVENTS,
                    make_job_event(job, EVENT_CANCELED, "Annule avant suppression"),
                )
            except Exception:  # noqa: BLE001 - deja termine entre-temps
                pass

        self.jobs.delete(job_id)
