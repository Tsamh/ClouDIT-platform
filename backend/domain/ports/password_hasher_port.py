"""
Port (interface) : hachage et verification des mots de passe.

Le domaine impose que les mots de passe soient haches, mais reste agnostique de
l'algorithme. L'adaptateur concret utilise bcrypt. Isoler ce port permet de changer
d'algorithme (argon2, ...) sans toucher aux use cases.
"""

from abc import ABC, abstractmethod


class PasswordHasherPort(ABC):
    @abstractmethod
    def hash(self, plain_password: str) -> str:
        ...

    @abstractmethod
    def verify(self, plain_password: str, hashed_password: str) -> bool:
        ...
