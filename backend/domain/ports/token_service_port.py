"""
Port (interface) : emission et verification de jetons d'authentification.

Adaptateur concret : JWT. Le front (React) recoit un jeton a la connexion et le
renvoie a chaque appel (entete Authorization) ainsi qu'a l'ouverture du canal
Socket.IO. Ce decouplage front/back sans session serveur est le modele adapte a
une application a page unique (SPA) servie par un conteneur separe.
"""

from abc import ABC, abstractmethod

from domain.entities.user import User


class TokenServicePort(ABC):
    @abstractmethod
    def issue(self, user: User) -> str:
        """Cree un jeton signe portant l'identite et le role de l'utilisateur."""
        ...

    @abstractmethod
    def verify(self, token: str) -> dict:
        """Valide le jeton et retourne ses claims (sub, role, ...) ou leve AuthenticationError."""
        ...
