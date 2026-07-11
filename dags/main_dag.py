from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
from confluent_kafka import Producer
import json
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


def produce_kafka_message(topic, message):
    """
    Envoie un événement vers Redpanda/Kafka.
    """

    try:
        producer = Producer(
            {
                "bootstrap.servers": "redpanda_broker:9092"
            }
        )

        # Timestamp généré au moment réel de l'exécution
        message["timestamp"] = datetime.now(timezone.utc).isoformat()

        producer.produce(
            topic=topic,
            value=json.dumps(message)
        )

        producer.flush()

        logger.info(
            f"✨ [Airflow] Message envoyé avec succès sur le topic '{topic}'"
        )

    except Exception as e:
        logger.error(
            f"❌ [Airflow] Erreur lors de l'envoi vers Redpanda : {e}"
        )
        raise

#
# with DAG(
#     dag_id="dag_event_oxtorrent_magnet",
#     start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
#     schedule="*/1 * * * *",
#     catchup=False,
#     tags=["dash", "events", "oxtorrent", "ingestion"]
# ) as dag_oxtorrent_scraping:
#     task_trigger_oxtorrent_scraper = PythonOperator(
#         task_id="send_start_testing_event",
#         python_callable=produce_kafka_message,
#         op_kwargs={
#             "topic": "ingestion-sio",
#             "message": {
#                 "source" : "geonames",
#                 "action" : "getting African's countries",
#                 "done" : "SN / Sénégal : Téléchargé !",
#                 'counter': 1
#             }
#         }
#     )
#

with DAG(
    dag_id="dag_event_oxtorrent_scrapping_magnet",
    start_date=datetime(2026, 1, 1),
    schedule="*/1 * * * *",
    catchup=False,
    tags=["dash", "events", "scrapping"]
) as dag_oxtorrent_treatment:

    task_trigger_minio_treatment = PythonOperator(
        task_id="send_start_sscrapping_magnet_torrent_event",
        python_callable=produce_kafka_message,
        op_kwargs={
            "topic": "ingestion-magnet",
            "message": {
                "action": "start scrapping magnet torrent"

            }
        }
    )