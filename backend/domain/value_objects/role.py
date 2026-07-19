"""
Value Object : role utilisateur (controle d'acces base sur les roles - RBAC).

Volontairement minimaliste : deux roles suffisent pour la plateforme. On centralise
les constantes ici pour eviter les chaines magiques dispersees dans le code.
"""


class Role:
    ADMIN = "admin"
    USER = "user"

    ALL = (ADMIN, USER)

    @classmethod
    def is_valid(cls, value: str) -> bool:
        return value in cls.ALL
