"""
Port (interface) : stockage objet des artefacts (datasets, code, resultats, modeles).

Adaptateur concret : MinIO (compatible S3). Le cloisonnement par prefixe (un
utilisateur / un job ne lit/ecrit que sous son propre prefixe) fait partie de la
strategie d'isolation multi-tenant decrite dans le README.
"""

from abc import ABC, abstractmethod


class ArtifactStorePort(ABC):
    @abstractmethod
    def ensure_bucket(self, bucket: str) -> None:
        ...

    @abstractmethod
    def put_bytes(
        self, bucket: str, object_name: str, data: bytes, content_type: str = "application/octet-stream"
    ) -> str:
        """Stocke un objet et retourne son chemin logique (bucket/object)."""
        ...

    @abstractmethod
    def get_bytes(self, bucket: str, object_name: str) -> bytes:
        """Recupere le contenu brut d'un objet (utilise par le worker pour le workspace)."""
        ...

    @abstractmethod
    def presigned_get_url(self, bucket: str, object_name: str, expiry_seconds: int = 3600) -> str:
        """URL temporaire de telechargement (evite d'exposer les identifiants MinIO)."""
        ...

    @abstractmethod
    def list_objects(self, bucket: str, prefix: str = "") -> list[str]:
        ...
