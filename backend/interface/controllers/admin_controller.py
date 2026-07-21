"""
Controleur HTTP : administration (/api/admin). Reserve au role admin.
"""

from __future__ import annotations

from flask import Blueprint, current_app, jsonify, request

from interface.http.auth import require_admin

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


def _svc():
    return current_app.container.admin_service()


@admin_bp.get("/users")
@require_admin
def list_users():
    return jsonify(_svc().list_users(request.args.get("q", "")))


@admin_bp.put("/users/<user_id>/limits")
@require_admin
def set_user_limits(user_id: str):
    body = request.get_json(silent=True) or {}
    return jsonify(_svc().set_user_limits(user_id, body))


@admin_bp.put("/limits/all")
@require_admin
def set_limits_all():
    body = request.get_json(silent=True) or {}
    return jsonify(_svc().set_limits_for_all(body))


@admin_bp.post("/limits/reset")
@require_admin
def reset_limits():
    _svc().reset_limits()
    return jsonify({"reset": True})


@admin_bp.get("/executions")
@require_admin
def running_executions():
    return jsonify(_svc().running_executions())


@admin_bp.get("/defaults")
@require_admin
def defaults():
    return jsonify(_svc().dynamic_defaults())
