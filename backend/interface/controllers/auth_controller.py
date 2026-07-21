"""
Controleur HTTP : authentification (/api/auth).

Un controleur est un adaptateur "driving" (pilote) : il traduit une requete HTTP en
appel de use case, puis le resultat en reponse JSON. Il ne contient aucune logique
metier ; il delegue tout au use case obtenu depuis le container.
"""

from __future__ import annotations

from flask import Blueprint, current_app, jsonify, request

from domain.errors import ValidationError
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


@auth_bp.put("/profile")
@require_auth
def update_profile():
    body = request.get_json(silent=True) or {}
    user = current_app.container.account_service().update_username(
        current_user(), str(body.get("username") or "")
    )
    return jsonify(user.to_public_dict())


@auth_bp.put("/password")
@require_auth
def change_password():
    body = request.get_json(silent=True) or {}
    current_app.container.account_service().change_password(
        current_user(), str(body.get("old_password") or ""), str(body.get("new_password") or "")
    )
    return jsonify({"changed": True})


@auth_bp.put("/notifications")
@require_auth
def set_notifications():
    body = request.get_json(silent=True) or {}
    user = current_app.container.account_service().set_notifications(
        current_user(), bool(body.get("enabled"))
    )
    return jsonify(user.to_public_dict())


@auth_bp.get("/mail-status")
def mail_status():
    """Indique si l'envoi d'e-mails est configure (pour adapter l'interface)."""
    return jsonify({"enabled": current_app.container.email_sender().is_enabled()})


@auth_bp.post("/forgot")
def forgot_password():
    body = request.get_json(silent=True) or {}
    email = str(body.get("email") or "").strip()
    if not email:
        raise ValidationError("Adresse e-mail requise")
    try:
        current_app.container.password_reset_service().request_code(email)
    except Exception:  # noqa: BLE001 - reponse neutre meme en cas d'echec SMTP
        current_app.logger.exception("Echec d'envoi du code de reinitialisation")
    # Reponse volontairement identique que le compte existe ou non.
    return jsonify({"sent": True})


@auth_bp.post("/reset")
def reset_password():
    body = request.get_json(silent=True) or {}
    current_app.container.password_reset_service().confirm(
        str(body.get("email") or ""), str(body.get("code") or ""), str(body.get("new_password") or "")
    )
    return jsonify({"reset": True})
