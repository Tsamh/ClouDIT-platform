"""
Middleware d'authentification/autorisation (HTTP).

Fournit deux decorateurs, `require_auth` et `require_admin`, qui :
- extraient le jeton JWT de l'entete Authorization ;
- le verifient via le TokenServicePort (aucune session serveur) ;
- chargent l'utilisateur et le rendent disponible via `current_user()`.

L'autorisation fine (proprietaire du job, etc.) reste dans les use cases ; ici on ne
gere que l'authentification et le garde-fou de role.
"""

from __future__ import annotations

from functools import wraps

from flask import current_app, g, request

from domain.errors import AuthenticationError, AuthorizationError


def _extract_bearer_token() -> str | None:
    header = request.headers.get("Authorization", "")
    if header.startswith("Bearer "):
        return header[len("Bearer ") :].strip()
    return None


def _load_user_from_request():
    token = _extract_bearer_token()
    if not token:
        raise AuthenticationError("Jeton d'authentification manquant")

    container = current_app.container
    claims = container.token_service().verify(token)  # leve AuthenticationError si invalide
    user = container.user_repository().get_by_id(claims.get("sub"))
    if user is None:
        raise AuthenticationError("Utilisateur introuvable")
    return user


def current_user():
    """Utilisateur authentifie de la requete courante (ou None hors contexte protege)."""
    return getattr(g, "current_user", None)


def require_auth(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        g.current_user = _load_user_from_request()
        return view(*args, **kwargs)

    return wrapper


def require_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        user = _load_user_from_request()
        if not user.is_admin:
            raise AuthorizationError("Action réservée aux administrateurs")
        g.current_user = user
        return view(*args, **kwargs)

    return wrapper
