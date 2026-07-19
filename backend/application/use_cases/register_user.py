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
        if len(password or "") < 8:
            raise ValidationError("Le mot de passe doit contenir au moins 8 caracteres")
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
