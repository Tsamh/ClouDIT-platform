"""
Use case : inscription d'un utilisateur.

Un use case orchestre le domaine via des PORTS uniquement (ici : le depot
d'utilisateurs et le hacheur de mots de passe). Il ne connait ni SQL, ni bcrypt :
il recoit des interfaces par injection. C'est ce qui le rend testable et
independant de la technique.
"""

from __future__ import annotations

import re
import uuid
from datetime import datetime, timezone

from domain.entities.user import User
from domain.errors import ConflictError, ValidationError
from domain.ports.password_hasher_port import PasswordHasherPort
from domain.ports.user_repository_port import UserRepositoryPort
from domain.value_objects.role import Role

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _password_problems(password: str) -> list[str]:
    """Regles de robustesse du mot de passe (memes criteres que le frontend)."""
    problems: list[str] = []
    if len(password) < 8:
        problems.append("au moins 8 caracteres")
    if not re.search(r"[a-zA-Z]", password):
        problems.append("au moins une lettre")
    if not re.search(r"[A-Z]", password):
        problems.append("au moins une majuscule")
    if not re.search(r"\d", password):
        problems.append("au moins un chiffre")
    if not re.search(r"[^a-zA-Z0-9]", password):
        problems.append("au moins un caractere special")
    return problems


class RegisterUser:
    def __init__(self, users: UserRepositoryPort, hasher: PasswordHasherPort) -> None:
        self.users = users
        self.hasher = hasher

    def execute(self, email: str, username: str, password: str, role: str = Role.USER) -> User:
        email = (email or "").strip().lower()
        username = (username or "").strip()

        # --- Validation des entrees (regles metier) ---
        if not _EMAIL_RE.match(email):
            raise ValidationError("Email invalide")
        if len(username) < 3:
            raise ValidationError("Le pseudo doit contenir au moins 3 caracteres")
        problems = _password_problems(password or "")
        if problems:
            raise ValidationError("Mot de passe trop faible : " + " ; ".join(problems))
        if not Role.is_valid(role):
            raise ValidationError("Role invalide")

        # --- Unicite ---
        if self.users.get_by_email(email) is not None:
            raise ConflictError("Cet email est deja utilise")
        if self.users.get_by_username(username) is not None:
            raise ConflictError("Ce pseudo est deja utilise")

        # --- Creation ---
        user = User(
            id=str(uuid.uuid4()),
            email=email,
            username=username,
            password_hash=self.hasher.hash(password),
            role=role,
            created_at=datetime.now(timezone.utc),
        )
        self.users.add(user)
        return user
