"""
Port (interface) : limites personnalisees par utilisateur (fixees par l'admin).

Une limite absente (None / pas de ligne) signifie "valeur par defaut de la
plateforme" ; pour la RAM et les CPU, le defaut est DYNAMIQUE : ressources de la
machine partagees entre les utilisateurs ayant une execution en cours.
"""

from abc import ABC, abstractmethod


class UserLimitsPort(ABC):
    @abstractmethod
    def get(self, user_id: str) -> dict | None:
        """{'max_executions_per_day': int|None, 'memory_mb': int|None, 'cpus': float|None} ou None."""
        ...

    @abstractmethod
    def set(self, user_id: str, limits: dict) -> None:
        """Upsert des limites d'un utilisateur (une valeur None = defaut)."""
        ...

    @abstractmethod
    def set_for_all(self, limits: dict) -> None:
        """Applique les memes limites a tous les utilisateurs existants."""
        ...

    @abstractmethod
    def reset_all(self) -> None:
        """Supprime toutes les limites personnalisees (retour aux defauts)."""
        ...
