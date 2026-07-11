# main_flask.py
import os
from bootstrap_flask.init_bootstrap.init_flask import FlaskInitializer
from bootstrap_flask.init_bootstrap.init_socketio import SocketInitializer
from routes import init_routes
from domaine.service.handler.listerner_redpanda.listener import run_multi_topic_consumer
import eventlet
eventlet.monkey_patch()

def create_app():
    # 1. Initialisation du cœur de Flask (Configuration, Templates, Static)
    flask_initializer = FlaskInitializer()
    app = flask_initializer.run()

    # 2. Initialisation du système WebSocket (Socket.IO)
    socket_initializer = SocketInitializer(app)
    socketio_instance = socket_initializer.run()

    # On attache l'instance socketio à l'application pour la transporter partout facilement
    app.socketio = socketio_instance

    # 3. Enregistrement des routes de ton application (API, pages HTML)
    print("📦 Registering routes...")
    init_routes(app)

    return app, app.socketio


# C'est ici que le conteneur Docker démarre le serveur d'écoute
if __name__ == '__main__':
    app, socketio = create_app()

    # On récupère le port depuis les variables d'environnement (ou 5000 par défaut)
    port = int(os.getenv("FLASK_PORT", 5000))

    print(f"🚀 [SERVER] Application Dash démarrée sur http://0.0.0.0:{port}")

    socketio.start_background_task(run_multi_topic_consumer, app, socketio)

    socketio.run(
        app,
        host="0.0.0.0",
        port=port,
        debug=True
    )



