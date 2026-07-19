"""
Use case : administration de la plateforme (reserve au role admin).

- Lister/chercher les inscrits, avec leurs limites personnalisees et leurs
  executions actives ;
- Fixer les limites d'un utilisateur, de tout le monde, ou revenir aux defauts ;
- Consulter les executions en cours et les valeurs par defaut dynamiques
  (RAM disponible partagee entre les utilisateurs actifs, CPU equilibres).
"""

from __future__ import annotations

import os

from domain.ports.job_repository_port import JobRepositoryPort
from domain.ports.user_limits_port import UserLimitsPort
from domain.ports.user_repository_port import UserRepositoryPort

_LIMIT_FIELDS = ("max_executions_per_day", "memory_mb", "cpus")


def _system_total_memory_mb() -> int:
    try:
        with open("/proc/meminfo", encoding="ascii") as handle:
            for line in handle:
                if line.startswith("MemTotal"):
                    return int(line.split()[1]) // 1024
    except Exception:  # noqa: BLE001
        pass
    return 0


def _clean_limits(payload: dict) -> dict:
    """Ne garde que les champs connus ; convertit '' -> None et types numeriques."""
    result: dict = {}
    for field in _LIMIT_FIELDS:
        value = payload.get(field)
        if value in (None, "", "null"):
            result[field] = None
        else:
            result[field] = float(value) if field == "cpus" else int(value)
    return result


class AdminService:
    def __init__(
        self,
        users: UserRepositoryPort,
        jobs: JobRepositoryPort,
        limits: UserLimitsPort,
        default_max_executions: int,
        min_memory_mb: int,
        min_cpus: float,
    ) -> None:
        self.users = users
        self.jobs = jobs
        self.limits = limits
        self.default_max_executions = default_max_executions
        self.min_memory_mb = min_memory_mb
        self.min_cpus = min_cpus

    # ------------------------------------------------------------------ #
    def dynamic_defaults(self) -> dict:
        """Defauts dynamiques : ressources partagees entre utilisateurs actifs."""
        active_users = max(1, self.jobs.count_users_with_active_jobs())
        total_mb = _system_total_memory_mb()
        total_cpus = os.cpu_count() or 1
        memory_default = max(self.min_memory_mb, int(total_mb * 0.8) // active_users)
        cpus_default = max(self.min_cpus, round(total_cpus / active_users, 2))
        return {
            "active_users": active_users,
            "total_memory_mb": total_mb,
            "total_cpus": total_cpus,
            "memory_mb_default": memory_default,
            "cpus_default": cpus_default,
            "max_executions_default": self.default_max_executions,
        }

    def list_users(self, query: str = "") -> list[dict]:
        query = (query or "").strip().lower()
        active = self.jobs.list_active_all()
        active_by_owner: dict[str, int] = {}
        for job in active:
            active_by_owner[job.owner_id] = active_by_owner.get(job.owner_id, 0) + 1

        result = []
        for user in self.users.list_all():
            if query and query not in user.username.lower() and query not in user.email.lower():
                continue
            result.append({
                **user.to_public_dict(),
                "limits": self.limits.get(user.id),
                "active_jobs": active_by_owner.get(user.id, 0),
            })
        return result

    def set_user_limits(self, user_id: str, payload: dict) -> dict:
        limits = _clean_limits(payload)
        self.limits.set(user_id, limits)
        return limits

    def set_limits_for_all(self, payload: dict) -> dict:
        limits = _clean_limits(payload)
        self.limits.set_for_all(limits)
        return limits

    def reset_limits(self) -> None:
        self.limits.reset_all()

    def running_executions(self) -> list[dict]:
        usernames = {u.id: u.username for u in self.users.list_all()}
        return [
            {**job.to_dict(), "username": usernames.get(job.owner_id, "?")}
            for job in self.jobs.list_active_all()
        ]
