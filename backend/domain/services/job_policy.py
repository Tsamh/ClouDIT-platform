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

from datetime import datetime, timedelta, timezone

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
        max_executions_per_day: int = 40,
        execution_cooldown_seconds: int = 3600,
    ) -> None:
        self.allowed_job_types = list(allowed_job_types)
        self.max_gpu_per_job = max_gpu_per_job
        self.max_runtime_seconds = max_runtime_seconds
        self.max_active_jobs_per_user = max_active_jobs_per_user
        self.max_executions_per_day = max_executions_per_day
        self.execution_cooldown_seconds = execution_cooldown_seconds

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

    # ------------------------------------------------------------------ #
    # Quota d'executions : fenetre glissante de 24h + pause obligatoire.
    # ------------------------------------------------------------------ #
    def execution_quota(
        self,
        recent_timestamps: list[datetime],
        now: datetime | None = None,
        limit_override: int | None = None,
    ) -> dict:
        """Calcule l'etat du quota a partir des horodatages d'executions recentes.

        Regle : au plus `max_executions_per_day` executions sur les dernieres 24h.
        Quand la limite est atteinte, l'utilisateur doit patienter au moins
        `execution_cooldown_seconds` (1h par defaut) apres sa derniere execution,
        et de toute facon jusqu'a ce qu'une place se libere dans la fenetre de 24h.
        """
        now = now or datetime.now(timezone.utc)
        window = sorted(
            (t for t in recent_timestamps if (now - t) < timedelta(hours=24)),
            reverse=True,
        )
        limit = limit_override if limit_override is not None else self.max_executions_per_day
        used = len(window)
        retry_at = None
        if used >= limit and limit > 0:
            frees_up = window[limit - 1] + timedelta(hours=24)
            cooldown = window[0] + timedelta(seconds=self.execution_cooldown_seconds)
            retry_at = max(frees_up, cooldown)
        return {
            "limit": limit,
            "used": used,
            "remaining": max(0, limit - used),
            "retry_at": retry_at,
        }

    def validate_execution_rate(
        self,
        recent_timestamps: list[datetime],
        now: datetime | None = None,
        limit_override: int | None = None,
    ) -> None:
        quota = self.execution_quota(recent_timestamps, now, limit_override)
        if quota["remaining"] <= 0:
            error = QuotaExceededError(
                f"Limite de {quota['limit']} exécutions par 24h atteinte. "
                "Patientez avant de relancer une exécution."
            )
            error.extra = {
                "limit": quota["limit"],
                "used": quota["used"],
                "retry_at": quota["retry_at"].isoformat() if quota["retry_at"] else None,
            }
            raise error
