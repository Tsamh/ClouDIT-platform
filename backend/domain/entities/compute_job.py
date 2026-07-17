"""
Entite racine : ComputeJob (job de calcul GPU).

C'est un modele de domaine "riche" : il ne se contente pas de porter des donnees,
il encapsule les transitions LEGALES de son cycle de vie. Toute tentative de
transition illegale leve InvalidStateTransition. On garantit ainsi que la machine
a etats reste coherente, peu importe qui manipule le job (API ou worker).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from domain.errors import InvalidStateTransition
from domain.value_objects.job_spec import JobSpec
from domain.value_objects.job_status import JobStatus
from domain.value_objects.placement import Placement
from domain.value_objects.resource_request import ResourceRequest


def _now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class ComputeJob:
    id: str
    owner_id: str
    spec: JobSpec
    resource_request: ResourceRequest
    status: JobStatus = JobStatus.QUEUED
    progress: float = 0.0
    placement: Placement | None = None
    result: dict | None = None
    error: str | None = None
    created_at: datetime = field(default_factory=_now)
    started_at: datetime | None = None
    finished_at: datetime | None = None

    # --- Transitions de cycle de vie -------------------------------------

    def mark_scheduled(self, placement: Placement) -> None:
        self._require(JobStatus.QUEUED)
        self.placement = placement
        self.status = JobStatus.SCHEDULED

    def mark_running(self) -> None:
        self._require(JobStatus.SCHEDULED, JobStatus.QUEUED)
        self.status = JobStatus.RUNNING
        self.started_at = _now()

    def update_progress(self, percent: float) -> None:
        # La progression n'est acceptee que pendant l'execution.
        if self.status != JobStatus.RUNNING:
            raise InvalidStateTransition(
                f"Progression impossible depuis le statut {self.status.value}"
            )
        self.progress = max(0.0, min(100.0, float(percent)))

    def mark_succeeded(self, result: dict | None = None) -> None:
        self._require(JobStatus.RUNNING)
        self.status = JobStatus.SUCCEEDED
        self.progress = 100.0
        self.result = result or {}
        self.finished_at = _now()

    def mark_failed(self, error: str) -> None:
        # Un echec peut survenir depuis n'importe quel etat non terminal.
        if self.status.is_terminal:
            raise InvalidStateTransition("Job deja termine")
        self.status = JobStatus.FAILED
        self.error = error
        self.finished_at = _now()

    def mark_canceled(self) -> None:
        if self.status.is_terminal:
            raise InvalidStateTransition("Job deja termine, annulation impossible")
        self.status = JobStatus.CANCELED
        self.finished_at = _now()

    def _require(self, *allowed: JobStatus) -> None:
        if self.status not in allowed:
            attendus = ", ".join(s.value for s in allowed)
            raise InvalidStateTransition(
                f"Transition invalide depuis {self.status.value} (attendu : {attendus})"
            )

    # --- Serialisation ----------------------------------------------------

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "owner_id": self.owner_id,
            "spec": self.spec.to_dict(),
            "resource_request": self.resource_request.to_dict(),
            "status": self.status.value,
            "progress": self.progress,
            "placement": self.placement.to_dict() if self.placement else None,
            "result": self.result,
            "error": self.error,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "finished_at": self.finished_at.isoformat() if self.finished_at else None,
        }
