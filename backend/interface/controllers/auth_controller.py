"""
Controleur HTTP : authentification (/api/auth).

Un controleur est un adaptateur "driving" (pilote) : il traduit une requete HTTP en
appel de use case, puis le resultat en reponse JSON. Il ne contient aucune logique
metier ; il delegue tout au use case obtenu depuis le container.
"""

from __future__ import annotations

from flask import Blueprint, current_app, jsonify, request

from interface.dtos.auth_dtos import parse_login, parse_register
from interface.http.auth import current_user, require_auth

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    data = parse_register(request.get_json(silent=True))
    user = current_app.container.register_user().execute(
        email=data["email"], username=data["username"], password=data["password"]
    )
    return jsonify(user.to_public_dict()), 201


@auth_bp.post("/login")
def login():
    data = parse_login(request.get_json(silent=True))
    user, token = current_app.container.login_user().execute(data["identifier"], data["password"])
    return jsonify({"token": token, "user": user.to_public_dict()})


@auth_bp.get("/me")
@require_auth
def me():
    return jsonify(current_user().to_public_dict())
