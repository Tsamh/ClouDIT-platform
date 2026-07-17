"""
Adaptateur : implementation MinIO du ArtifactStorePort (stockage objet compatible S3).

Sert a stocker le code et les fichiers televerses (workspaces), ainsi que les
resultats/modeles. Les URL pre-signees permettent au front de telecharger un artefact
sans jamais recevoir les identifiants MinIO (bonne pratique de securite).
"""

from __future__ import annotations

import io
from datetime import timedelta

from minio import Minio

from domain.ports.artifact_store_port import ArtifactStorePort


class MinioArtifactStore(ArtifactStorePort):
    def __init__(self, endpoint: str, access_key: str, secret_key: str, secure: bool = False) -> None:
        self._client = Minio(
            endpoint, access_key=access_key, secret_key=secret_key, secure=secure
        )

    def ensure_bucket(self, bucket: str) -> None:
        if not self._client.bucket_exists(bucket):
            self._client.make_bucket(bucket)

    def put_bytes(
        self, bucket: str, object_name: str, data: bytes, content_type: str = "application/octet-stream"
    ) -> str:
        self.ensure_bucket(bucket)
        self._client.put_object(
            bucket, object_name, io.BytesIO(data), length=len(data), content_type=content_type
        )
        return f"{bucket}/{object_name}"

    def get_bytes(self, bucket: str, object_name: str) -> bytes:
        response = self._client.get_object(bucket, object_name)
        try:
            return response.read()
        finally:
            response.close()
            response.release_conn()

    def presigned_get_url(self, bucket: str, object_name: str, expiry_seconds: int = 3600) -> str:
        return self._client.presigned_get_object(
            bucket, object_name, expires=timedelta(seconds=expiry_seconds)
        )

    def list_objects(self, bucket: str, prefix: str = "") -> list[str]:
        if not self._client.bucket_exists(bucket):
            return []
        return [
            obj.object_name
            for obj in self._client.list_objects(bucket, prefix=prefix, recursive=True)
        ]
