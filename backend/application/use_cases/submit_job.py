"""
Use case : soumission d'un job de calcul GPU.

Flux :
  1. construire les Value Objects (JobSpec, ResourceRequest) a partir des donnees brutes ;
  2. appliquer la politique metier (types autorises, quotas, limites) ;
  3. creer le job au statut QUEUED et le persister ;
  4. le deposer dans la file (JobQueuePort) -> un worker le prendra en charge ;
  5. publier un evenement de suivi "queued" pour le temps reel.

Noter que ce use case ne sait RIEN du GPU physique : il delegue le placement a
l'ordonnanceur (cote worker) et la mise a l'echelle a la file. C'est ce decouplage
qui rend le systeme pret pour le multi-GPU.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

from domain.entities.compute_job import ComputeJob
from domain.events import EVENT_QUEUED, TOPIC_JOB_EVENTS, make_job_event
from domain.ports.event_publisher_port import EventPublisherPort
from domain.ports.execution_log_port import ExecutionLogPort
from domain.ports.job_queue_port import JobQueuePort
from domain.ports.job_repository_port import JobRepositoryPort
from domain.ports.user_limits_port import UserLimitsPort
from domain.services.job_policy import JobPolicy
from domain.value_objects.job_spec import JobSpec
from domain.value_objects.resource_request import ResourceRequest


class SubmitJob:
    def __init__(
        self,
        jobs: JobRepositoryPort,
        queue: JobQueuePort,
        policy: JobPolicy,
        events: EventPublisherPort,
        exec_log: ExecutionLogPort,
        user_limits: UserLimitsPort,
    ) -> None:
        self.jobs = jobs
        self.queue = queue
        self.policy = policy
        self.events = events
        self.exec_log = exec_log
        self.user_limits = user_limits

    def execute(
        self,
        owner_id: str,
        job_type: str,
        params: dict | None,
        resource_request: dict | None,
    ) -> ComputeJob:
        spec = JobSpec(job_type=job_type, params=params or {})
        request = ResourceRequest.from_dict(resource_request)

        # Regles metier + quotas (le nombre de jobs actifs vient du depot).
        active = self.jobs.count_active_by_owner(owner_id)
        self.policy.validate_submission(spec, request, active)

        # Quota d'executions : fenetre glissante de 24h + pause obligatoire.
        now = datetime.now(timezone.utc)
        recent = self.exec_log.timestamps_since(owner_id, now - timedelta(hours=24))
        custom = self.user_limits.get(owner_id) or {}
        self.policy.validate_execution_rate(recent, now, custom.get("max_executions_per_day"))

        job = ComputeJob(
            id=str(uuid.uuid4()),
            owner_id=owner_id,
            spec=spec,
            resource_request=request,
        )
        self.jobs.add(job)
        self.exec_log.record(owner_id)

        # Depot dans la file de travail (declenche le traitement asynchrone).
        self.queue.enqueue(job.id)

        # Evenement de suivi (relaye au navigateur via Socket.IO).
        self.events.publish(TOPIC_JOB_EVENTS, make_job_event(job, EVENT_QUEUED, "Job mis en file d'attente"))
        return job
