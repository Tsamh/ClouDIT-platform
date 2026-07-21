"""
Adaptateur : limites par utilisateur en Postgres (table user_limits).
"""

from __future__ import annotations

from domain.ports.user_limits_port import UserLimitsPort
from infrastructure.persistence.postgres_connection import PostgresDatabase

_FIELDS = ("max_executions_per_day", "memory_mb", "cpus")


class PostgresUserLimits(UserLimitsPort):
    def __init__(self, db: PostgresDatabase) -> None:
        self.db = db

    def get(self, user_id: str) -> dict | None:
        with self.db.cursor() as cur:
            cur.execute("SELECT * FROM user_limits WHERE user_id = %s", (user_id,))
            row = cur.fetchone()
        if not row:
            return None
        return {f: row.get(f) for f in _FIELDS}

    def set(self, user_id: str, limits: dict) -> None:
        values = {f: limits.get(f) for f in _FIELDS}
        with self.db.cursor() as cur:
            cur.execute(
                """
                INSERT INTO user_limits (user_id, max_executions_per_day, memory_mb, cpus, updated_at)
                VALUES (%s, %s, %s, %s, now())
                ON CONFLICT (user_id) DO UPDATE SET
                    max_executions_per_day = EXCLUDED.max_executions_per_day,
                    memory_mb = EXCLUDED.memory_mb,
                    cpus = EXCLUDED.cpus,
                    updated_at = now()
                """,
                (user_id, values["max_executions_per_day"], values["memory_mb"], values["cpus"]),
            )

    def set_for_all(self, limits: dict) -> None:
        values = {f: limits.get(f) for f in _FIELDS}
        with self.db.cursor() as cur:
            cur.execute(
                """
                INSERT INTO user_limits (user_id, max_executions_per_day, memory_mb, cpus, updated_at)
                SELECT id, %s, %s, %s, now() FROM users
                ON CONFLICT (user_id) DO UPDATE SET
                    max_executions_per_day = EXCLUDED.max_executions_per_day,
                    memory_mb = EXCLUDED.memory_mb,
                    cpus = EXCLUDED.cpus,
                    updated_at = now()
                """,
                (values["max_executions_per_day"], values["memory_mb"], values["cpus"]),
            )

    def reset_all(self) -> None:
        with self.db.cursor() as cur:
            cur.execute("DELETE FROM user_limits")
