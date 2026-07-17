"""
Controleur HTTP : etat des GPU (/api/gpus).

Renvoie l'inventaire temps reel des GPU (VRAM, utilisation, temperature). Le tableau
de bord du front interroge cette route periodiquement. Le format est identique que
le parc compte 1 ou N GPU.
"""

from __future__ import annotations

from flask import Blueprint, current_app, jsonify

from interface.http.auth import require_auth

gpu_bp = Blueprint("gpus", __name__, url_prefix="/api/gpus")


@gpu_bp.get("")
@require_auth
def list_gpus():
    devices = current_app.container.list_gpus().execute()
    return jsonify([device.to_dict() for device in devices])
