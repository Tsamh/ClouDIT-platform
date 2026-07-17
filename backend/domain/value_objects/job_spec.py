"""
Value Object : specification fonctionnelle d'un job (le "quoi", pas le "ou").

Decrit le travail a executer independamment du GPU :
- job_type : categorie du job. Pour ClouDIT il vaut "python_script" : l'utilisateur
  televerse son propre code, execute dans un conteneur isole.
- params : parametres du job. Contient notamment `entrypoint` (fichier a lancer),
  `workspace` (prefixe MinIO du code + fichiers) et `bucket`.
- dataset_ref : reference optionnelle vers un dataset dans l'object store.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class JobSpec:
    job_type: str
    params: dict = field(default_factory=dict)
    dataset_ref: str | None = None

    def __post_init__(self) -> None:
        if not self.job_type:
            raise ValueError("job_type est obligatoire")

    def to_dict(self) -> dict:
        return {
            "job_type": self.job_type,
            "params": self.params,
            "dataset_ref": self.dataset_ref,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "JobSpec":
        return cls(
            job_type=data["job_type"],
            params=dict(data.get("params", {})),
            dataset_ref=data.get("dataset_ref"),
        )
