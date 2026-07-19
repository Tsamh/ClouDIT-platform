"""
Use case : etat du quota d'executions de l'utilisateur.

Renvoie l'utilisation de la fenetre glissante de 24h (limite, utilise, restant)
et, si la limite est atteinte, l'heure a partir de laquelle relancer.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from domain.entities.user import User
from domain.ports.execution_log_port import ExecutionLogPort
from domain.services.job_policy import JobPolicy


class GetQuota:
    def __init__(self, exec_log: ExecutionLogPort, policy: JobPolicy) -> None:
        self.exec_log = exec_log
        self.policy = policy

    def execute(self, user: User) -> dict:
        now = datetime.now(timezone.utc)
        timestamps = self.exec_log.timestamps_since(user.id, now - timedelta(hours=24))
        quota = self.policy.execution_quota(timestamps, now)
        return {
            "limit": quota["limit"],
            "used": quota["used"],
            "remaining": quota["remaining"],
            "retry_at": quota["retry_at"].isoformat() if quota["retry_at"] else None,
        }
