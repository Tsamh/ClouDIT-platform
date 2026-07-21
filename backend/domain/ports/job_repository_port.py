"""
Port (interface) : persistance des jobs de calcul.

Source de verite du cycle de vie d'un job. L'API l'utilise pour creer/lister,
le worker pour mettre a jour l'avancement et le resultat.
"""

from abc import ABC, abstractmethod

from domain.entities.compute_job import ComputeJob


class JobRepositoryPort(ABC):
    @abstractmethod
    def add(self, job: ComputeJob) -> None:
        ...

    @abstractmethod
    def get(self, job_id: str) -> ComputeJob | None:
        ...

    @abstractmethod
    def update(self, job: ComputeJob) -> None:
        ...

    @abstractmethod
    def list_by_owner(self, owner_id: str) -> list[ComputeJob]:
        ...

    @abstractmethod
    def list_all(self) -> list[ComputeJob]:
        ...

    @abstractmethod
    def delete(self, job_id: str) -> None:
        """Supprime definitivement un job (historique)."""
        ...

    @abstractmethod
    def list_active_all(self) -> list[ComputeJob]:
        """Tous les jobs non termines (administration / partage des ressources)."""
        ...

    @abstractmethod
    def count_users_with_active_jobs(self) -> int:
        """Nombre d'utilisateurs distincts ayant au moins un job actif."""
        ...

    @abstractmethod
    def count_active_by_owner(self, owner_id: str) -> int:
        """Nombre de jobs non termines d'un utilisateur (pour appliquer les quotas)."""
        ...
