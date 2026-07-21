"""
Port (interface) : codes de reinitialisation de mot de passe.

Le code n'est JAMAIS stocke en clair : seul son hash (bcrypt) est conserve,
avec une expiration courte et un compteur de tentatives.
"""

from abc import ABC, abstractmethod
from datetime import datetime


class PasswordResetPort(ABC):
    @abstractmethod
    def save_code(self, user_id: str, code_hash: str, expires_at: datetime) -> None:
        ...

    @abstractmethod
    def get(self, user_id: str) -> dict | None:
        """{'code_hash', 'expires_at', 'attempts', 'created_at'} ou None."""
        ...

    @abstractmethod
    def increment_attempts(self, user_id: str) -> None:
        ...

    @abstractmethod
    def delete(self, user_id: str) -> None:
        ...
