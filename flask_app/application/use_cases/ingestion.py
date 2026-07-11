from gunicorn.dirty import worker
import uuid, time
from domaine.ports.postgres_port import PortIngestion
from domaine.ports.minio_port import PortMionioIngestion


class IngestionService:
    def __init__(self, port_postgres: PortIngestion, port_minio: PortMionioIngestion):
        self.port_postgres = port_postgres
        self.port_minio = port_minio
        self.worker = worker

    def service_ingestion(self, doc):
        bucket = "datasets"
        for k, v in doc.items():
            if k not in ["url_youtube", "magnet"]:
                name = f"{k}-{bucket}-{uuid.uuid4().hex[:15]}-{int(time.time())}"
                if self.port_minio.save_file_to_minio(v, k, name, bucket):
                    self.port_postgres.save_ingestion_postgres_file(name, k, "done")
            elif k == "url_youtube":
                name = f"{k}-{bucket}-{uuid.uuid4().hex[:15]}-{int(time.time())}"
                self.port_postgres.save_ingestion_postgres_url(v, name)
            elif k == "magnet":
                name = f"{k}-{bucket}-{uuid.uuid4().hex[:15]}-{int(time.time())}"
                self.port_postgres.save_ingestion_postgres_magnet(v)
