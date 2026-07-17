"""
Port (interface) : file d'attente des jobs a executer.

L'API depose un job dans la file ; un (ou plusieurs) worker(s) le consomment.
Adaptateur concret : un topic Redpanda. Avec 1 GPU, un seul consommateur ; avec N
GPU, N consommateurs dans le meme groupe et le partitionnement repartit la charge
automatiquement. La file est donc le mecanisme naturel de mise a l'echelle.
"""

from abc import ABC, abstractmethod


class JobQueuePort(ABC):
    @abstractmethod
    def enqueue(self, job_id: str) -> None:
        """Publie l'identifiant d'un job pret a etre pris en charge par un worker."""
        ...
