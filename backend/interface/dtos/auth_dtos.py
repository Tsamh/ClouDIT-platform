"""
DTO (Data Transfer Objects) d'authentification.

Role : valider et normaliser la forme des donnees entrantes AVANT d'atteindre les
use cases. Le domaine peut ainsi supposer des donnees bien formees. On leve une
ValidationError (traduite en HTTP 400) en cas de corps invalide.
"""

from __future__ import annotations

from domain.errors import ValidationError


def parse_register(body: dict | None) -> dict:
    if not isinstance(body, dict):
        raise ValidationError("Corps JSON attendu")
    email = body.get("email")
    username = body.get("username")
    password = body.get("password")
    if not email or not username or not password:
        raise ValidationError("Les champs email, username et password sont requis")
    return {"email": str(email), "username": str(username), "password": str(password)}


def parse_login(body: dict | None) -> dict:
    if not isinstance(body, dict):
        raise ValidationError("Corps JSON attendu")
    # On accepte 'identifier', ou a defaut 'email'/'username'.
    identifier = body.get("identifier") or body.get("email") or body.get("username")
    password = body.get("password")
    if not identifier or not password:
        raise ValidationError("Un identifiant (email ou pseudo) et un mot de passe sont requis")
    return {"identifier": str(identifier), "password": str(password)}
