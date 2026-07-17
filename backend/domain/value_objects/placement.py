"""
Value Object : placement d'un job sur le materiel.

Resultat d'une decision d'ordonnancement : "ce job s'execute sur le noeud N,
sur les GPU d'indices [...]". Aujourd'hui node_id vaut toujours celui du Jetson Thor
et device_indices ne contient qu'un element ; demain, avec un cluster, le meme VO
decrit un placement multi-GPU / multi-noeud sans changer le domaine.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Placement:
    node_id: str                      # identifiant logique du noeud (ex: "thor-01")
    device_indices: tuple[int, ...]   # indices GPU locaux au noeud (ex: (0,) ou (0, 1))

    def __post_init__(self) -> None:
        if not self.node_id:
            raise ValueError("node_id est obligatoire")
        if not self.device_indices:
            raise ValueError("au moins un GPU doit etre place")

    @property
    def cuda_visible_devices(self) -> str:
        """Valeur prete pour la variable d'environnement CUDA_VISIBLE_DEVICES.

        C'est exactement ce qui isole le job sur le(s) bon(s) GPU au moment de
        l'execution, sans qu'aucune couche superieure ne code "cuda:0" en dur.
        """
        return ",".join(str(i) for i in self.device_indices)

    def to_dict(self) -> dict:
        return {"node_id": self.node_id, "device_indices": list(self.device_indices)}

    @classmethod
    def from_dict(cls, data: dict | None) -> "Placement | None":
        if not data:
            return None
        return cls(
            node_id=data["node_id"],
            device_indices=tuple(int(i) for i in data.get("device_indices", [])),
        )
