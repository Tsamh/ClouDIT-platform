"""
Adaptateur : implementation Redpanda/Kafka du JobQueuePort.

Depose l'identifiant d'un job pret sur le topic de travail. Les workers forment un
groupe de consommateurs : avec 1 GPU, un seul worker consomme ; avec N GPU, on lance
N workers et Redpanda repartit les partitions. La mise a l'echelle horizontale ne
demande donc aucun changement de code.
"""

from __future__ import annotations

import json

from confluent_kafka import Producer

from domain.events import TOPIC_JOB_SUBMITTED
from domain.ports.job_queue_port import JobQueuePort


class RedpandaJobQueue(JobQueuePort):
    def __init__(self, bootstrap_servers: str, topic: str = TOPIC_JOB_SUBMITTED) -> None:
        self._producer = Producer({"bootstrap.servers": bootstrap_servers})
        self._topic = topic

    def enqueue(self, job_id: str) -> None:
        # La cle = job_id : les evenements d'un meme job tombent dans la meme partition
        # (ordre garanti) tout en repartissant les jobs distincts sur les workers.
        payload = json.dumps({"job_id": job_id}).encode("utf-8")
        self._producer.produce(self._topic, key=job_id.encode("utf-8"), value=payload)
        self._producer.flush(5)
