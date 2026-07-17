"""
Adaptateur : implementation JWT du TokenServicePort.

Le jeton est signe (HMAC-SHA256) avec une cle secrete cote serveur : le client ne
peut ni le forger ni le modifier. Il porte l'identite (sub) et le role, ce qui evite
une requete base a chaque appel pour connaitre les droits. La duree de vie limite la
fenetre d'exploitation d'un jeton vole.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import jwt

from domain.entities.user import User
from domain.errors import AuthenticationError
from domain.ports.token_service_port import TokenServicePort


class JwtTokenService(TokenServicePort):
    def __init__(self, secret: str, algorithm: str = "HS256", ttl_seconds: int = 86400) -> None:
        self._secret = secret
        self._algorithm = algorithm
        self._ttl_seconds = ttl_seconds

    def issue(self, user: User) -> str:
        now = datetime.now(timezone.utc)
        claims = {
            "sub": user.id,
            "username": user.username,
            "role": user.role,
            "iat": now,
            "exp": now + timedelta(seconds=self._ttl_seconds),
        }
        return jwt.encode(claims, self._secret, algorithm=self._algorithm)

    def verify(self, token: str) -> dict:
        try:
            return jwt.decode(token, self._secret, algorithms=[self._algorithm])
        except jwt.PyJWTError as exc:
            raise AuthenticationError("Jeton invalide ou expire") from exc
