"""
Use case : lister l'etat des GPU.

Simple facade sur le GpuRegistryPort. Que le parc compte 1 ou 100 GPU, l'appelant
recoit la meme structure : une liste de GpuDevice. Le tableau de bord du front
consomme directement ce resultat.
"""

from __future__ import annotations

from domain.entities.gpu_device import GpuDevice
from domain.ports.gpu_registry_port import GpuRegistryPort


class ListGpus:
    def __init__(self, registry: GpuRegistryPort) -> None:
        self.registry = registry

    def execute(self) -> list[GpuDevice]:
        return self.registry.list_devices()
