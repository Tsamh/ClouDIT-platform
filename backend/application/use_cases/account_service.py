"""
Use case : gestion du compte par son proprietaire (Parametres).

- Changer de pseudo (unicite verifiee) ;
- Changer de mot de passe (ancien mot de passe exige, memes regles de robustesse
  qu'a l'inscription) ;
- Activer/desactiver les notifications par e-mail de fin d'execution.
"""

from __future__ import annotations

from application.use_cases.register_user import _password_problems
from domain.entities.user import User
from domain.errors import AuthenticationError, ConflictError, ValidationError
from domain.ports.password_hasher_port import PasswordHasherPort
from domain.ports.user_repository_port import UserRepositoryPort


class AccountService:
    def __init__(self, users: UserRepositoryPort, hasher: PasswordHasherPort) -> None:
        self.users = users
        self.hasher = hasher

    def update_username(self, user: User, new_username: str) -> User:
        new_username = (new_username or "").strip()
        if len(new_username) < 3:
            raise ValidationError("Le pseudo doit contenir au moins 3 caractères")
        existing = self.users.get_by_username(new_username)
        if existing is not None and existing.id != user.id:
            raise ConflictError("Ce pseudo est déjà utilisé")
        self.users.update_username(user.id, new_username)
        user.username = new_username
        return user

    def change_password(self, user: User, old_password: str, new_password: str) -> None:
        if not self.hasher.verify(old_password or "", user.password_hash):
            raise AuthenticationError("L'ancien mot de passe est incorrect")
        problems = _password_problems(new_password or "")
        if problems:
            raise ValidationError("Mot de passe trop faible : " + " ; ".join(problems))
        self.users.update_password(user.id, self.hasher.hash(new_password))

    def set_notifications(self, user: User, enabled: bool) -> User:
        self.users.set_notify_email(user.id, bool(enabled))
        user.notify_email = bool(enabled)
        return user
