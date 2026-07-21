"""
Entite : Utilisateur de la plateforme.

Le mot de passe n'est JAMAIS stocke en clair : l'entite ne connait qu'un
`password_hash`. Le hachage lui-meme (bcrypt) est un detail technique confie a un
adaptateur (PasswordHasherPort), le domaine ne fait que transporter le hash.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from domain.value_objects.role import Role


@dataclass
class User:
    id: str
    email: str
    username: str
    password_hash: str
    role: str = Role.USER
    created_at: datetime | None = None
    notify_email: bool = False

    @property
    def is_admin(self) -> bool:
        return self.role == Role.ADMIN

    def to_public_dict(self) -> dict:
        """Representation exposable a l'exterieur : sans le hash du mot de passe."""
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "notify_email": self.notify_email,
        }
