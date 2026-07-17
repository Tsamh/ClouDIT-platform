"""
Service applicatif : espace de travail persistant de l'utilisateur.

Chaque utilisateur dispose d'un repertoire persistant (code + datasets) stocke dans
l'object store sous un prefixe STRICTEMENT derive de son identite (jamais du client).
Tous les chemins sont valides (anti-traversee). L'execution prend un instantane
(snapshot) du workspace vers un prefixe de job ephemere, puis reutilise le flux de job
existant (SubmitJob + bac a sable), garantissant l'isolation.
"""

from __future__ import annotations

import uuid

from domain.entities.user import User
from domain.errors import ValidationError
from domain.ports.artifact_store_port import ArtifactStorePort
from domain.services.workspace_path import validate_relative_path

_ROOT = "user-workspaces"


class WorkspaceService:
    def __init__(self, store: ArtifactStorePort, bucket: str, max_file_bytes: int) -> None:
        self.store = store
        self.bucket = bucket
        self.max_file_bytes = max_file_bytes

    def _prefix(self, user: User) -> str:
        return f"{_ROOT}/{user.id}"

    def list_files(self, user: User) -> list[str]:
        prefix = self._prefix(user)
        names = self.store.list_objects(self.bucket, prefix + "/")
        files = [name[len(prefix) + 1:] for name in names]
        return sorted(f for f in files if f)

    def read_file(self, user: User, path: str) -> bytes:
        rel = validate_relative_path(path)
        return self.store.get_bytes(self.bucket, f"{self._prefix(user)}/{rel}")

    def write_file(self, user: User, path: str, data: bytes) -> str:
        rel = validate_relative_path(path)
        if len(data) > self.max_file_bytes:
            raise ValidationError("Fichier trop volumineux")
        self.store.ensure_bucket(self.bucket)
        self.store.put_bytes(self.bucket, f"{self._prefix(user)}/{rel}", data)
        return rel

    def delete_file(self, user: User, path: str) -> None:
        rel = validate_relative_path(path)
        self.store.delete_object(self.bucket, f"{self._prefix(user)}/{rel}")

    def snapshot(self, user: User) -> tuple[str, list[str]]:
        """Copie le workspace vers un prefixe de job ephemere. Retourne (prefixe, fichiers)."""
        src = self._prefix(user)
        names = self.store.list_objects(self.bucket, src + "/")
        rels = [name[len(src) + 1:] for name in names if name[len(src) + 1:]]
        if not rels:
            raise ValidationError("Espace de travail vide : ajoutez au moins un fichier")
        job_prefix = f"workspaces/{uuid.uuid4().hex}"
        for rel in rels:
            self.store.copy_object(self.bucket, f"{src}/{rel}", f"{job_prefix}/{rel}")
        return job_prefix, rels
