from confluent_kafka import Consumer, KafkaError, KafkaException
import json
import os
import eventlet
from domaine.service.handler.wrapper.wrapper_handler_event import WrapperHandlerEvent


def run_multi_topic_consumer(app, socket):
    # Récupération dynamique du broker (redpanda_broker:9092 dans Docker ou localhost:19092 en local)
    bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:19092")

    conf = {
        'bootstrap.servers': bootstrap_servers,
        'group.id': "dash-working-cluster",  # Même groupe pour l'équilibrage de charge
        'auto.offset.reset': 'earliest',
        'enable.auto.commit': False  # Commit manuel pour valider l'Event Sourcing
    }

    consumer = Consumer(conf)

    # Topics à écouter en simultané
    topics_to_listen = [
        "ingestion-sio",
        "processing-sio",
        "training-sio",
    ]
    consumer.subscribe(topics_to_listen)

    print(f"📡 Consumer connecté ({bootstrap_servers}). Écoute simultanée de : {topics_to_listen}")

    # On englobe la boucle dans le contexte Flask pour que toutes les extensions
    # ou les modèles de BDD restent accessibles à l'intérieur du thread asynchrone.
    with app.app_context():
        try:
            while True:
                # 💡 Crucial : Cède temporairement le contrôle à la boucle Eventlet.
                # Cela permet au serveur WebSockets de vider sa file d'attente réseau
                # et d'envoyer immédiatement les paquets .emit() en attente au client JS.
                eventlet.sleep(0.01)

                # Récupère le message (timeout réduit à 0.1s pour ne pas geler
                # l'ordonnanceur coopératif d'Eventlet trop longtemps en cas de file vide)
                msg = consumer.poll(timeout=0.1)

                if msg is None:
                    continue

                if msg.error():
                    # Case 1 : Fin de la partition (normal, on continue d'attendre)
                    if msg.error().code() == KafkaError._PARTITION_EOF:
                        continue

                    # Case 2 : Le topic est en cours de création par Redpanda
                    elif msg.error().code() == KafkaError.UNKNOWN_TOPIC_OR_PART:
                        print("⏳ Un topic n'est pas encore totalement initialisé par Redpanda, attente au prochain cycle...")
                        continue

                    # Case 3 : Erreur critique, on lève une exception
                    else:
                        print(f"❌ Erreur Kafka critique: {msg.error()}")
                        raise KafkaException(msg.error())

                # 💡 Extraction du TOPIC d'origine du message
                origin_topic = msg.topic()

                try:
                    # Décodage sécurisé du payload JSON
                    payload = json.loads(msg.value().decode('utf-8'))

                    print(f"📥 [Topic: {origin_topic}] Nouveau message reçu -sio !")

                    # Injection du topic, du payload ET de l'instance socket propre
                    router = WrapperHandlerEvent(origin_topic, payload, socket)

                    router.process_treatement_event()

                    # ✅ Validation (Commit) manuelle uniquement après succès du traitement
                    consumer.commit(asynchronous=False)

                except json.JSONDecodeError:
                    print(f"💥 Payload invalide reçu sur {origin_topic} (Impossible de décoder le JSON)")
                    # On commit pour éviter de bloquer indéfiniment la file sur un message corrompu
                    consumer.commit(asynchronous=False)

                except Exception as e:
                    print(f"💥 Erreur de traitement applicatif sur le topic {origin_topic}: {e}")
                    # On ne commit pas en cas d'erreur de traitement pour pouvoir re-consommer au besoin,
                    # ou pour rediriger plus tard vers une Dead Letter Queue (DLQ).

        except KeyboardInterrupt:
            print("🛑 Arrêt du consumer demandé par l'utilisateur...")
        finally:
            # Fermeture propre du lien pour libérer les ressources et rééquilibrer le cluster Redpanda
            consumer.close()
            print("🔌 Connexion du Consumer fermée proprement.")