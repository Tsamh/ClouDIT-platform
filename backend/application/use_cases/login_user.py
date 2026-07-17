"""
Use case : authentification d'un utilisateur.

Retourne l'utilisateur et un jeton signe. On accepte l'email OU le pseudo comme
identifiant. En cas d'echec, on leve toujours la meme erreur generique pour ne pas
divulguer si c'est l'identifiant ou le mot de passe qui est faux (bonne pratique
de securite).
"""

from __future__ import annotations

from domain.entities.user import User
from domain.errors import AuthenticationError
from domain.ports.password_hasher_port import PasswordHasherPort
from domain.ports.token_service_port import TokenServicePort
from domain.ports.user_repository_port import UserRepositoryPort


class LoginUser:
    def __init__(
        self,
        users: UserRepositoryPort,
        hasher: PasswordHasherPort,
        tokens: TokenServicePort,
    ) -> None:
        self.users = users
        self.hasher = hasher
        self.tokens = tokens

    def execute(self, identifier: str, password: str) -> tuple[User, str]:
        identifier = (identifier or "").strip()

        user = self.users.get_by_email(identifier.lower()) or self.users.get_by_username(identifier)
        if user is None or not self.hasher.verify(password or "", user.password_hash):
            raise AuthenticationError("Identifiants invalides")

        token = self.tokens.issue(user)
        return user, token
