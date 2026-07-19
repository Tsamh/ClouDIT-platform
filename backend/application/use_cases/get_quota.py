"""
Use case : etat du quota d'executions de l'utilisateur.

Renvoie l'utilisation de la fenetre glissante de 24h (limite, utilise, restant)
et, si la limite est atteinte, l'heure a partir de laquelle relancer.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from domain.entities.user import User
from domain.ports.execution_log_port import ExecutionLogPort
from domain.ports.user_limits_port import UserLimitsPort
from domain.services.job_policy import JobPolicy


class GetQuota:
    def __init__(self, exec_log: ExecutionLogPort, policy: JobPolicy, user_limits: UserLimitsPort) -> None:
        self.exec_log = exec_log
        self.policy = policy
        self.user_limits = user_limits

    def execute(self, user: User) -> dict:
        now = datetime.now(timezone.utc)
        timestamps = self.exec_log.timestamps_since(user.id, now - timedelta(hours=24))
        custom = self.user_limits.get(user.id) or {}
        quota = self.policy.execution_quota(timestamps, now, custom.get("max_executions_per_day"))
        return {
            "limit": quota["limit"],
            "used": quota["used"],
            "remaining": quota["remaining"],
            "retry_at": quota["retry_at"].isoformat() if quota["retry_at"] else None,
        }
