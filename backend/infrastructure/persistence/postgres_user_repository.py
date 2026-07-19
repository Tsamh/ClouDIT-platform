"""
Adaptateur : implementation Postgres du UserRepositoryPort.

Traduit entre le modele de domaine (User) et les lignes de la table `users`.
Le domaine ignore tout de ce fichier ; on pourrait le remplacer par un autre
stockage sans rien changer aux use cases.
"""

from __future__ import annotations

from domain.entities.user import User
from domain.ports.user_repository_port import UserRepositoryPort
from infrastructure.persistence.postgres_connection import PostgresDatabase


def _row_to_user(row: dict) -> User:
    return User(
        id=row["id"],
        email=row["email"],
        username=row["username"],
        password_hash=row["password_hash"],
        role=row["role"],
        created_at=row["created_at"],
        notify_email=bool(row.get("notify_email", False)),
    )


class PostgresUserRepository(UserRepositoryPort):
    def __init__(self, db: PostgresDatabase) -> None:
        self.db = db

    def add(self, user: User) -> None:
        with self.db.cursor() as cur:
            cur.execute(
                """
                INSERT INTO users (id, email, username, password_hash, role, created_at)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (user.id, user.email, user.username, user.password_hash, user.role, user.created_at),
            )

    def get_by_id(self, user_id: str) -> User | None:
        return self._get_one("id", user_id)

    def get_by_email(self, email: str) -> User | None:
        return self._get_one("email", email)

    def get_by_username(self, username: str) -> User | None:
        return self._get_one("username", username)

    def update_username(self, user_id: str, username: str) -> None:
        with self.db.cursor() as cur:
            cur.execute("UPDATE users SET username = %s WHERE id = %s", (username, user_id))

    def update_password(self, user_id: str, password_hash: str) -> None:
        with self.db.cursor() as cur:
            cur.execute("UPDATE users SET password_hash = %s WHERE id = %s", (password_hash, user_id))

    def set_notify_email(self, user_id: str, enabled: bool) -> None:
        with self.db.cursor() as cur:
            cur.execute("UPDATE users SET notify_email = %s WHERE id = %s", (enabled, user_id))

    def list_all(self):
        with self.db.cursor() as cur:
            cur.execute("SELECT * FROM users ORDER BY created_at DESC")
            rows = cur.fetchall()
        return [_row_to_user(r) for r in rows]

    def _get_one(self, column: str, value: str) -> User | None:
        # `column` provient d'un ensemble ferme et controle (jamais de l'utilisateur),
        # donc pas de risque d'injection ; la valeur est bien parametree.
        with self.db.cursor() as cur:
            cur.execute(f"SELECT * FROM users WHERE {column} = %s", (value,))
            row = cur.fetchone()
        return _row_to_user(row) if row else None
