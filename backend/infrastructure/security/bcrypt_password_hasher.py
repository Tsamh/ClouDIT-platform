"""
Adaptateur : implementation bcrypt du PasswordHasherPort.

bcrypt integre un sel aleatoire et un cout configurable (rounds), ce qui ralentit
volontairement le hachage pour resister aux attaques par force brute. On ne stocke
jamais le mot de passe en clair, uniquement ce hash.
"""

from __future__ import annotations

import bcrypt

from domain.ports.password_hasher_port import PasswordHasherPort


class BcryptPasswordHasher(PasswordHasherPort):
    def __init__(self, rounds: int = 12) -> None:
        self._rounds = rounds

    def hash(self, plain_password: str) -> str:
        # Note : bcrypt ne prend en compte que les 72 premiers octets ; suffisant ici.
        salt = bcrypt.gensalt(self._rounds)
        return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")

    def verify(self, plain_password: str, hashed_password: str) -> bool:
        try:
            return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
        except (ValueError, TypeError):
            # Hash malforme -> echec de verification plutot qu'une exception non geree.
            return False
