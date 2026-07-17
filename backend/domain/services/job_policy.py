"""
Service de domaine : politique de soumission des jobs (regles metier pures).

Un service de domaine porte une logique qui n'appartient a aucune entite en
particulier. Ici : valider qu'une soumission respecte les garde-fous de la
plateforme (types autorises, quotas, limites de ressources). Aucune I/O : les
donnees necessaires (ex: nombre de jobs actifs) sont fournies en argument.

Ces limites sont injectees depuis la configuration (composition root), donc
ajustables sans modifier le code.
"""

from __future__ import annotations

from domain.errors import QuotaExceededError, ValidationError
from domain.value_objects.job_spec import JobSpec
from domain.value_objects.resource_request import ResourceRequest


class JobPolicy:
    def __init__(
        self,
        allowed_job_types: list[str],
        max_gpu_per_job: int,
        max_runtime_seconds: int,
        max_active_jobs_per_user: int,
    ) -> None:
        self.allowed_job_types = list(allowed_job_types)
        self.max_gpu_per_job = max_gpu_per_job
        self.max_runtime_seconds = max_runtime_seconds
        self.max_active_jobs_per_user = max_active_jobs_per_user

    def validate_submission(
        self, spec: JobSpec, request: ResourceRequest, active_jobs_count: int
    ) -> None:
        if spec.job_type not in self.allowed_job_types:
            raise ValidationError(
                f"Type de job non autorise : '{spec.job_type}'. "
                f"Autorises : {', '.join(self.allowed_job_types)}"
            )
        if request.gpu_count > self.max_gpu_per_job:
            raise ValidationError(
                f"gpu_count={request.gpu_count} depasse la limite ({self.max_gpu_per_job})"
            )
        if request.max_runtime_seconds > self.max_runtime_seconds:
            raise ValidationError(
                f"max_runtime_seconds trop grand (max {self.max_runtime_seconds})"
            )
        if active_jobs_count >= self.max_active_jobs_per_user:
            raise QuotaExceededError(
                f"Quota atteint : {self.max_active_jobs_per_user} jobs actifs maximum par utilisateur"
            )
