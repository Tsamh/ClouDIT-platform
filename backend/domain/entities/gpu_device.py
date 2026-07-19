"""
Entite : GPU physique vu comme une RESSOURCE abstraite.

Point cle de l'extensibilite multi-GPU : le reste du systeme ne manipule jamais
"le Jetson Thor" mais une collection de GpuDevice interchangeables. Passer de 1 a N
GPU (voire N noeuds) revient a ce que le GpuRegistryPort retourne plus d'elements ;
aucune logique metier ne change.
"""

from __future__ import annotations

from dataclasses import dataclass

from domain.value_objects.resource_request import ResourceRequest


@dataclass
class GpuDevice:
    index: int                     # indice local au noeud (0, 1, 2, ...)
    node_id: str                   # noeud qui heberge ce GPU
    name: str                      # ex: "NVIDIA Jetson Thor"
    total_memory_mb: int
    used_memory_mb: int
    utilization_percent: float = 0.0
    temperature_c: float | None = None
    compute_capability: float | None = None

    @property
    def free_memory_mb(self) -> int:
        return max(0, self.total_memory_mb - self.used_memory_mb)

    @property
    def global_id(self) -> str:
        """Identifiant unique a l'echelle du cluster (utile des qu'il y a >1 noeud)."""
        return f"{self.node_id}:{self.index}"

    def can_satisfy(self, request: ResourceRequest) -> bool:
        """Ce GPU peut-il, seul, honorer la demande (VRAM + capacite de calcul) ?"""
        if self.free_memory_mb < request.min_vram_mb:
            return False
        if (
            request.min_compute_capability is not None
            and (self.compute_capability or 0.0) < request.min_compute_capability
        ):
            return False
        return True

    def to_dict(self) -> dict:
        return {
            "index": self.index,
            "node_id": self.node_id,
            "global_id": self.global_id,
            "name": self.name,
            "total_memory_mb": self.total_memory_mb,
            "used_memory_mb": self.used_memory_mb,
            "free_memory_mb": self.free_memory_mb,
            "utilization_percent": self.utilization_percent,
            "temperature_c": self.temperature_c,
            "compute_capability": self.compute_capability,
        }
