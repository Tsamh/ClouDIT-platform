"""
Point d'entrée : serveur API + temps reel (conteneur "backend").

Important : eventlet.monkey_patch() DOIT etre appele en tout premier, avant tout
import qui touche au reseau (psycopg2, kafka, flask), pour que les entrees/sorties
deviennent cooperatives. On patche aussi psycopg2 via psycogreen afin que les
requetes SQL ne bloquent pas la boucle eventlet.
"""

import eventlet

eventlet.monkey_patch()

try:
    # Rend psycopg2 compatible avec eventlet (non bloquant). Optionnel mais recommande.
    from psycogreen.eventlet import patch_psycopg

    patch_psycopg()
except Exception:  # noqa: BLE001
    pass

# Les imports applicatifs viennent APRES le monkey_patch (ordre volontaire).
from composition.app_factory import create_app  # noqa: E402
from composition.config import AppConfig  # noqa: E402
from composition.socketio_bridge import run_events_bridge  # noqa: E402


def main() -> None:
    config = AppConfig()
    app, socketio = create_app(config)

    # Tache de fond : relaie les evenements de jobs (Redpanda) vers Socket.IO.
    socketio.start_background_task(run_events_bridge, socketio, app.container)

    app.logger.info("API ClouDIT en ecoute sur http://0.0.0.0:%s", config.api_port)
    socketio.run(app, host="0.0.0.0", port=config.api_port)


if __name__ == "__main__":
    main()
