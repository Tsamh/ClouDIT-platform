"""
Adaptateur : codes de reinitialisation en Postgres (table password_resets).
"""

from __future__ import annotations

from datetime import datetime

from domain.ports.password_reset_port import PasswordResetPort
from infrastructure.persistence.postgres_connection import PostgresDatabase


class PostgresPasswordResets(PasswordResetPort):
    def __init__(self, db: PostgresDatabase) -> None:
        self.db = db

    def save_code(self, user_id: str, code_hash: str, expires_at: datetime) -> None:
        with self.db.cursor() as cur:
            cur.execute(
                """
                INSERT INTO password_resets (user_id, code_hash, expires_at, attempts, created_at)
                VALUES (%s, %s, %s, 0, now())
                ON CONFLICT (user_id) DO UPDATE SET
                    code_hash = EXCLUDED.code_hash,
                    expires_at = EXCLUDED.expires_at,
                    attempts = 0,
                    created_at = now()
                """,
                (user_id, code_hash, expires_at),
            )

    def get(self, user_id: str) -> dict | None:
        with self.db.cursor() as cur:
            cur.execute("SELECT * FROM password_resets WHERE user_id = %s", (user_id,))
            row = cur.fetchone()
        return dict(row) if row else None

    def increment_attempts(self, user_id: str) -> None:
        with self.db.cursor() as cur:
            cur.execute(
                "UPDATE password_resets SET attempts = attempts + 1 WHERE user_id = %s", (user_id,)
            )

    def delete(self, user_id: str) -> None:
        with self.db.cursor() as cur:
            cur.execute("DELETE FROM password_resets WHERE user_id = %s", (user_id,))
