"""
Adaptateur : implementation MinIO du ArtifactStorePort (stockage objet compatible S3).

Sert a stocker le code et les fichiers (espaces de travail persistants et workspaces
de jobs), ainsi que les resultats. Un objet absent est traduit en NotFoundError du
domaine (l'adaptateur peut dependre du domaine, pas l'inverse).
"""

from __future__ import annotations

import io
from datetime import timedelta

from minio import Minio
from minio.commonconfig import CopySource
from minio.error import S3Error

from domain.errors import NotFoundError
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
        try:
            response = self._client.get_object(bucket, object_name)
        except S3Error as exc:
            if exc.code in ("NoSuchKey", "NoSuchBucket"):
                raise NotFoundError("Fichier introuvable") from exc
            raise
        try:
            return response.read()
        finally:
            response.close()
            response.release_conn()

    def delete_object(self, bucket: str, object_name: str) -> None:
        self._client.remove_object(bucket, object_name)

    def copy_object(self, bucket: str, source_object: str, dest_object: str) -> None:
        self._client.copy_object(bucket, dest_object, CopySource(bucket, source_object))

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
