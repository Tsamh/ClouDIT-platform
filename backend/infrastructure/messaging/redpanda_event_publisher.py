"""
Adaptateur : implementation Redpanda/Kafka du EventPublisherPort.

Publie les evenements de suivi de jobs sur le bus. L'API les reconsomme pour les
relayer au navigateur via Socket.IO (suivi en direct). Redpanda est compatible avec
le protocole Kafka : on utilise le client confluent-kafka.
"""

from __future__ import annotations

import json

from confluent_kafka import Producer

from domain.ports.event_publisher_port import EventPublisherPort


class RedpandaEventPublisher(EventPublisherPort):
    def __init__(self, bootstrap_servers: str) -> None:
        self._producer = Producer({"bootstrap.servers": bootstrap_servers})

    def publish(self, topic: str, event: dict) -> None:
        payload = json.dumps(event, ensure_ascii=False).encode("utf-8")
        self._producer.produce(topic, value=payload)
        # flush() borne le temps d'attente ; suffisant pour un volume d'evenements modere.
        self._producer.flush(5)
