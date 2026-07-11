import json


class WrapperHandlerEvent:
    def __init__(self, topic, payload, socketio):
        self.topic = topic
        self.payload = payload
        self.socketio = socketio

    def process_treatement_event(self):
        if self.topic.endswith("-sio"):
            try:
                payload_clean = json.loads(json.dumps(self.payload, ensure_ascii=False))
                self.socketio.emit(
                    "back-working-events-tracking",
                    payload_clean,
                    namespace="/"
                )
                print("🚀 Event envoyé avec succès !")

            except Exception as e:
                print(f"Erreur emit socket : {e}")