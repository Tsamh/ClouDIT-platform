"""
Traduction des erreurs metier -> reponses HTTP JSON.

C'est la frontiere entre le domaine (qui ignore HTTP) et le protocole. Chaque type
d'erreur du domaine est associe a un code HTTP pertinent. Le domaine reste ainsi
pur, et le front recoit des codes coherents.
"""

from __future__ import annotations

from flask import Flask, jsonify

from domain.errors import (
    AuthenticationError,
    AuthorizationError,
    ConflictError,
    DomainError,
    InvalidStateTransition,
    NotFoundError,
    QuotaExceededError,
    SchedulingError,
    ValidationError,
)

# Association type d'erreur metier -> statut HTTP.
_STATUS_BY_ERROR = {
    ValidationError: 400,
    AuthenticationError: 401,
    AuthorizationError: 403,
    NotFoundError: 404,
    ConflictError: 409,
    InvalidStateTransition: 409,
    SchedulingError: 409,
    QuotaExceededError: 429,
}


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(DomainError)
    def handle_domain_error(error: DomainError):
        status = 400
        for error_type, http_status in _STATUS_BY_ERROR.items():
            if isinstance(error, error_type):
                status = http_status
                break
        payload = {"error": error.__class__.__name__, "message": str(error)}
        extra = getattr(error, "extra", None)
        if isinstance(extra, dict):
            payload.update(extra)
        return jsonify(payload), status

    @app.errorhandler(404)
    def handle_not_found(_error):
        return jsonify({"error": "NotFound", "message": "Ressource introuvable"}), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(_error):
        return jsonify({"error": "MethodNotAllowed", "message": "Méthode non autorisée"}), 405

    @app.errorhandler(Exception)
    def handle_unexpected(error: Exception):
        # On journalise la trace complete cote serveur, mais on ne l'expose jamais au client.
        app.logger.exception("Erreur non geree : %s", error)
        return jsonify({"error": "InternalServerError", "message": "Erreur interne"}), 500
