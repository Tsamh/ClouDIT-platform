from flask_socketio import SocketIO

# ✅ On configure explicitement TOUT ici dès la création pour éviter les effets de bord
socketio = SocketIO(
    cors_allowed_origins="*",
    async_mode="eventlet",
    logger=True,          # 🔥 Active les logs internes de Socket.IO
    engineio_logger=True  # 🔥 Active les logs réseau bas niveau
)

class SocketFactory:
    @staticmethod
    def create_socket(app, config):
        socketio.init_app(app)
        return socketio