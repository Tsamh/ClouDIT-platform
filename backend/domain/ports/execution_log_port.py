"""
Port (interface) : journal des executions (pour le quota glissant).

Chaque soumission d'execution est enregistree ici et n'est JAMAIS effacee par la
suppression d'un job : supprimer son historique ne "rembourse" donc pas le quota.
"""

from abc import ABC, abstractmethod
from datetime import datetime


class ExecutionLogPort(ABC):
    @abstractmethod
    def record(self, owner_id: str) -> None:
        """Enregistre une execution (horodatage courant) pour cet utilisateur."""
        ...

    @abstractmethod
    def timestamps_since(self, owner_id: str, since: datetime) -> list[datetime]:
        """Horodatages des executions de l'utilisateur depuis `since` (desc)."""
        ...
