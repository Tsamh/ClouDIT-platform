"""
Port (interface) : persistance des utilisateurs.

Le domaine declare CE dont il a besoin ("enregistrer / retrouver un utilisateur")
sans dire COMMENT. L'implementation Postgres vit dans infrastructure/. C'est
l'inversion de dependance : le domaine ne depend pas de la base, c'est la base
qui se conforme au domaine.
"""

from abc import ABC, abstractmethod

from domain.entities.user import User


class UserRepositoryPort(ABC):
    @abstractmethod
    def add(self, user: User) -> None:
        ...

    @abstractmethod
    def get_by_id(self, user_id: str) -> User | None:
        ...

    @abstractmethod
    def get_by_email(self, email: str) -> User | None:
        ...

    @abstractmethod
    def get_by_username(self, username: str) -> User | None:
        ...

    @abstractmethod
    def list_all(self) -> list[User]:
        """Tous les utilisateurs (administration)."""
        ...

    @abstractmethod
    def update_username(self, user_id: str, username: str) -> None:
        ...

    @abstractmethod
    def update_password(self, user_id: str, password_hash: str) -> None:
        ...

    @abstractmethod
    def set_notify_email(self, user_id: str, enabled: bool) -> None:
        ...
