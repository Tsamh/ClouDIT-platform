"""
Adaptateur utilitaire : consommateur Redpanda/Kafka.

Enveloppe le Consumer confluent-kafka derriere une petite API (poll/commit/close)
qui masque les details du protocole. Utilise a deux endroits :
- le worker : consomme la file `jobs.submitted` (validation manuelle apres succes) ;
- l'API : consomme `jobs.events` pour les relayer via Socket.IO.

Le commit manuel (enable.auto.commit=false) permet de ne valider un message
qu'une fois son traitement reussi ; en cas d'echec, il pourra etre reconsomme
(base d'une future Dead Letter Queue).
"""

from __future__ import annotations

import json

from confluent_kafka import Consumer, KafkaError


class RedpandaConsumer:
    def __init__(self, bootstrap_servers: str, group_id: str, topics: list[str]) -> None:
        self._consumer = Consumer(
            {
                "bootstrap.servers": bootstrap_servers,
                "group.id": group_id,
                "auto.offset.reset": "earliest",
                "enable.auto.commit": False,
            }
        )
        self._consumer.subscribe(list(topics))

    def poll(self, timeout: float = 1.0) -> dict | None:
        """Retourne {"topic", "payload"} si un message JSON valide arrive, sinon None."""
        msg = self._consumer.poll(timeout)
        if msg is None:
            return None
        if msg.error():
            # Fin de partition ou topic pas encore cree : ce n'est pas une vraie erreur.
            if msg.error().code() in (KafkaError._PARTITION_EOF, KafkaError.UNKNOWN_TOPIC_OR_PART):
                return None
            # Autres erreurs : on les ignore silencieusement ici (elles seront reessayees).
            return None
        try:
            payload = json.loads(msg.value().decode("utf-8"))
        except (ValueError, AttributeError):
            payload = None
        return {"topic": msg.topic(), "payload": payload}

    def commit(self) -> None:
        self._consumer.commit(asynchronous=False)

    def close(self) -> None:
        self._consumer.close()
