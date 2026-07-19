"""
Fabrique de l'application Flask (API ClouDIT).

Assemble toutes les pieces : configuration -> container (DI) -> CORS -> blueprints
-> gestion des erreurs -> Socket.IO. C'est le point ou l'infrastructure rencontre
le web, tout en gardant le domaine parfaitement isole en dessous.
"""

from __future__ import annotations

import logging

from flask import Flask
from flask_cors import CORS

from composition.config import AppConfig
from composition.container import Container
from composition.socketio_bridge import create_socketio, register_socket_handlers
from interface.controllers.auth_controller import auth_bp
from interface.controllers.gpu_controller import gpu_bp
from interface.controllers.health_controller import health_bp
from interface.controllers.job_controller import job_bp
<<<<<<< HEAD
from interface.controllers.workspace_controller import workspace_bp
=======
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
from interface.http.error_handlers import register_error_handlers


def create_app(config: AppConfig | None = None):
    config = config or AppConfig()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    app = Flask(__name__)
<<<<<<< HEAD
    app.url_map.strict_slashes = False
=======
    # Evite les redirections 308 sur /api/jobs vs /api/jobs/ (qui cassent le preflight CORS).
    app.url_map.strict_slashes = False
    # Taille maximale des televersements (script + fichiers utilisateur).
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
    app.config["MAX_CONTENT_LENGTH"] = config.max_upload_mb * 1024 * 1024

    # --- Composition root : le container est attache a l'application ---
    app.container = Container(config)

    # --- CORS restreint aux origines du front (jamais '*') ---
    CORS(
        app,
        resources={r"/api/*": {"origins": config.cors_origins}},
        supports_credentials=True,
    )

    # --- Routes (blueprints) ---
    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(job_bp)
    app.register_blueprint(gpu_bp)
<<<<<<< HEAD
    app.register_blueprint(workspace_bp)
=======
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

    # --- Traduction des erreurs metier en reponses HTTP ---
    register_error_handlers(app)

    # --- Temps reel (Socket.IO) ---
    socketio = create_socketio(config.cors_origins)
    socketio.init_app(app)
    register_socket_handlers(socketio, app.container)
    app.socketio = socketio

    app.logger.info("Application ClouDIT initialisee (noeud=%s)", config.node_id)
    return app, socketio
