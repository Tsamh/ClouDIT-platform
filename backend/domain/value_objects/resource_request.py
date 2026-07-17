"""
Value Object : demande de ressources GPU d'un job.

C'est LE decouplage central pour le passage "1 GPU -> N GPU". Un job n'exige jamais
un GPU precis : il exprime un BESOIN (combien de GPU, combien de VRAM, quelle capacite
de calcul, quelle duree max). C'est l'ordonnanceur (SchedulerPort) qui apparie ce
besoin avec les GPU reellement disponibles. Le domaine ignore donc totalement la
topologie materielle.

Value Object => immuable (frozen) et compare par valeur.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ResourceRequest:
    gpu_count: int = 1                      # nombre de GPU simultanes requis par le job
    min_vram_mb: int = 0                    # VRAM minimale par GPU (0 = indifferent)
    min_compute_capability: float | None = None  # ex: 8.7 pour la generation Jetson Thor
    max_runtime_seconds: int = 3600         # garde-fou : au-dela, le job est tue

    def __post_init__(self) -> None:
        # La validation dans le VO garantit qu'un ResourceRequest invalide
        # ne peut jamais exister dans le systeme.
        if self.gpu_count < 1:
            raise ValueError("gpu_count doit etre >= 1")
        if self.min_vram_mb < 0:
            raise ValueError("min_vram_mb doit etre >= 0")
        if self.max_runtime_seconds <= 0:
            raise ValueError("max_runtime_seconds doit etre > 0")

    def to_dict(self) -> dict:
        return {
            "gpu_count": self.gpu_count,
            "min_vram_mb": self.min_vram_mb,
            "min_compute_capability": self.min_compute_capability,
            "max_runtime_seconds": self.max_runtime_seconds,
        }

    @classmethod
    def from_dict(cls, data: dict | None) -> "ResourceRequest":
        data = data or {}
        return cls(
            gpu_count=int(data.get("gpu_count", 1)),
            min_vram_mb=int(data.get("min_vram_mb", 0)),
            min_compute_capability=(
                float(data["min_compute_capability"])
                if data.get("min_compute_capability") is not None
                else None
            ),
            max_runtime_seconds=int(data.get("max_runtime_seconds", 3600)),
        )
