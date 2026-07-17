"""
Port (interface) : publication d'evenements (bus temps reel).

Sert a diffuser l'avancement des jobs (queued -> running -> progress -> done).
Adaptateur concret : Redpanda/Kafka. L'API reconsomme ces evenements et les relaie
au navigateur via Socket.IO pour le suivi en direct.
"""

from abc import ABC, abstractmethod


class EventPublisherPort(ABC):
    @abstractmethod
    def publish(self, topic: str, event: dict) -> None:
        ...
