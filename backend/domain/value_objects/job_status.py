"""
Value Object : statut d'un job de calcul (machine a etats).

Herite de `str` pour une serialisation JSON triviale (la valeur EST la chaine).
Cycle de vie normal :

    QUEUED -> SCHEDULED -> RUNNING -> SUCCEEDED
                                   -> FAILED
    (QUEUED | SCHEDULED | RUNNING) -> CANCELED
"""

from enum import Enum


class JobStatus(str, Enum):
    QUEUED = "queued"        # cree, en attente d'un worker/GPU
    SCHEDULED = "scheduled"  # un placement GPU a ete decide
    RUNNING = "running"      # execution en cours sur le GPU
    SUCCEEDED = "succeeded"  # termine avec succes
    FAILED = "failed"        # termine en erreur
    CANCELED = "canceled"    # annule par l'utilisateur

    @property
    def is_terminal(self) -> bool:
        """Un statut terminal ne peut plus evoluer."""
        return self in (JobStatus.SUCCEEDED, JobStatus.FAILED, JobStatus.CANCELED)

    @property
    def is_active(self) -> bool:
        """Un job actif consomme (ou consommera) des ressources GPU."""
        return not self.is_terminal
