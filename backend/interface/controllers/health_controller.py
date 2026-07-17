"""
Controleur HTTP : sonde de sante (/api/health).

Route publique (non authentifiee) utilisee par Docker/monitoring pour verifier que
l'API repond. Volontairement minimale.
"""

from __future__ import annotations

from flask import Blueprint, jsonify

health_bp = Blueprint("health", __name__, url_prefix="/api")


@health_bp.get("/health")
def health():
    return jsonify({"status": "ok", "service": "cloudit-api"})
