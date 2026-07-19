"""
Adaptateur : journal des executions en Postgres (table execution_log).
"""

from __future__ import annotations

from datetime import datetime

from domain.ports.execution_log_port import ExecutionLogPort
from infrastructure.persistence.postgres_connection import PostgresDatabase


class PostgresExecutionLog(ExecutionLogPort):
    def __init__(self, db: PostgresDatabase) -> None:
        self.db = db

    def record(self, owner_id: str) -> None:
        with self.db.cursor() as cur:
            cur.execute("INSERT INTO execution_log (owner_id) VALUES (%s)", (owner_id,))

    def timestamps_since(self, owner_id: str, since: datetime) -> list[datetime]:
        with self.db.cursor() as cur:
            cur.execute(
                """
                SELECT created_at FROM execution_log
                WHERE owner_id = %s AND created_at >= %s
                ORDER BY created_at DESC
                """,
                (owner_id, since),
            )
            rows = cur.fetchall()
        return [row["created_at"] for row in rows]
