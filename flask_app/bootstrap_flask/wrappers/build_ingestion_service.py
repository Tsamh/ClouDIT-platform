from interface.controller.ingestion_controller import IngestionController
from application.use_cases.ingestion import IngestionService
from infrastructure.persistence.adapters.postgres_adapter import AdapterPostgresIngestion
from infrastructure.persistence.adapters.minio_adapter import AdapterMinioIngestion
from infrastructure.persistence.executors.postgres_executor import PostgresExecutor
from infrastructure.persistence.executors.minio_executor import MinioExecutor
from connexion import PostgresConfig, MinioConfig


def init_ingestion_service():
    conn = PostgresConfig.create_connection()
    client = MinioConfig.create_client()

    executor = PostgresExecutor()
    executor_minio = MinioExecutor()

    port_postgres = AdapterPostgresIngestion(
        conn=conn,
        executor=executor
    )
    port_minio = AdapterMinioIngestion(
        client=client,
        executor=executor_minio
    )

    service = IngestionService(
        port_postgres=port_postgres,
        port_minio=port_minio
    )
    controller = IngestionController(
        service=service
    )

    return controller

