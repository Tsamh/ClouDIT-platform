"""
Vocabulaire partage des evenements de cycle de vie des jobs.

On centralise ici les noms de topics et la fabrique d'evenements pour que
producteurs (API, worker) et consommateurs (pont Socket.IO) parlent exactement
le meme langage. Eviter les chaines magiques dispersees limite les bugs d'integration.
"""

from __future__ import annotations


# File de travail : ne transporte que l'identifiant du job. Consommee par les workers
# (groupe de consommateurs) -> c'est le mecanisme de repartition sur 1..N GPU.
TOPIC_JOB_SUBMITTED = "jobs.submitted"

# Flux de suivi temps reel : transitions et progression, relaye vers le navigateur
# via Socket.IO par l'API.
TOPIC_JOB_EVENTS = "jobs.events"


# Types d'evenements de suivi (valeurs stables, utilisees aussi cote front).
EVENT_QUEUED = "queued"
EVENT_SCHEDULED = "scheduled"
EVENT_RUNNING = "running"
EVENT_PROGRESS = "progress"
EVENT_SUCCEEDED = "succeeded"
EVENT_FAILED = "failed"
EVENT_CANCELED = "canceled"


def make_job_event(job, event_type: str, message: str | None = None) -> dict:
    """Construit la charge utile standard d'un evenement de suivi de job."""
    return {
        "type": event_type,
        "job_id": job.id,
        "owner_id": job.owner_id,
        "status": job.status.value,
        "progress": job.progress,
        "message": message,
        "job": job.to_dict(),
    }
