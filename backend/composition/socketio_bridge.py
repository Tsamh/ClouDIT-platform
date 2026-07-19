"""
Pont temps reel : Redpanda -> Socket.IO.

Deux responsabilites :
1. Authentifier les connexions Socket.IO avec le meme jeton JWT que l'API, puis
   ranger chaque client dans une "room" propre a son utilisateur (isolation : un
   utilisateur ne recoit que les evenements de SES jobs).
2. Consommer le topic `jobs.events` et relayer chaque evenement a la room du
   proprietaire concerne (suivi en direct dans le navigateur).
"""

from __future__ import annotations

import logging

import eventlet
from flask import request
from flask_socketio import SocketIO, emit, join_room

from domain.events import TOPIC_JOB_EVENTS
from infrastructure.messaging.redpanda_consumer import RedpandaConsumer

logger = logging.getLogger("cloudit.socketio")


def create_socketio(cors_origins: list[str]) -> SocketIO:
    # async_mode eventlet : indispensable pour tenir des WebSockets + une tache de fond.
    # CORS_ORIGINS=* : toutes les origines (utile pour l'acces par IP sur le LAN).
    return SocketIO(
        cors_allowed_origins="*" if "*" in cors_origins else cors_origins,
        async_mode="eventlet",
        logger=False,
        engineio_logger=False,
    )


def register_socket_handlers(socketio: SocketIO, container) -> None:
    @socketio.on("connect")
    def on_connect(auth):
        # Le front envoie le jeton via `auth={token}` ; on accepte aussi ?token= en repli.
        token = auth.get("token") if isinstance(auth, dict) else None
        if not token:
            token = request.args.get("token")
        if not token:
            logger.info("Connexion Socket.IO refusee : jeton manquant")
            return False
        try:
            claims = container.token_service().verify(token)
        except Exception:  # noqa: BLE001
            logger.info("Connexion Socket.IO refusee : jeton invalide")
            return False

        user_id = claims.get("sub")
        join_room(f"user:{user_id}")
        emit("connected", {"user_id": user_id})
        return True


def run_events_bridge(socketio: SocketIO, container) -> None:
    """Boucle de fond : relaie jobs.events vers les rooms utilisateurs.

    Lancee via socketio.start_background_task depuis l'entrypoint API. Les
    eventlet.sleep rendent la main a la boucle cooperative pour que les WebSockets
    restent reactifs.
    """
    consumer = RedpandaConsumer(container.config.kafka_bootstrap, "backend-sio", [TOPIC_JOB_EVENTS])
    logger.info("Pont d'evenements demarre (topic=%s)", TOPIC_JOB_EVENTS)
    try:
        while True:
            eventlet.sleep(0.01)
            message = consumer.poll(0.1)
            if not message or not message.get("payload"):
                continue
            event = message["payload"]
            owner_id = event.get("owner_id")
            if owner_id:
                socketio.emit("job:update", event, room=f"user:{owner_id}")
    finally:
        consumer.close()
