"""
Erreurs metier (domaine).

Ces exceptions appartiennent au coeur hexagonal : elles n'ont AUCUNE dependance
technique (pas de Flask, pas de HTTP, pas de SQL). La couche interface se charge
de les traduire en codes HTTP (voir interface/http/error_handlers.py).

Regle d'architecture : le domaine leve des erreurs "metier" ; l'exterieur decide
comment les presenter a l'utilisateur.
"""


class DomainError(Exception):
    """Erreur de base du domaine. Toutes les autres en heritent."""


class ValidationError(DomainError):
    """Donnee invalide (regle metier non respectee)."""


class NotFoundError(DomainError):
    """Ressource demandee introuvable (job, utilisateur, ...)."""


class ConflictError(DomainError):
    """Conflit d'unicite (email/pseudo deja pris, etc.)."""


class AuthenticationError(DomainError):
    """Identifiants invalides ou jeton absent/expire."""


class AuthorizationError(DomainError):
    """Utilisateur authentifie mais non autorise pour cette action."""


class QuotaExceededError(DomainError):
    """Quota utilisateur depasse (trop de jobs actifs, VRAM, duree, ...)."""


class InvalidStateTransition(DomainError):
    """Transition de cycle de vie interdite pour un job (ex: relancer un job termine)."""


class SchedulingError(DomainError):
    """Aucun placement possible : la demande ne peut jamais etre honoree par le parc GPU."""
