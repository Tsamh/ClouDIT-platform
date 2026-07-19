"""
Port (interface) : envoi d'e-mails (notifications, codes de reinitialisation).
"""

from abc import ABC, abstractmethod


class EmailSenderPort(ABC):
    @abstractmethod
    def is_enabled(self) -> bool:
        """Vrai si un serveur SMTP est configure."""
        ...

    @abstractmethod
    def send(self, to: str, subject: str, body: str) -> None:
        """Envoie un e-mail texte. Leve une exception en cas d'echec."""
        ...
