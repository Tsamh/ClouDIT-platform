"""
Port (interface) : inventaire des GPU disponibles et de leur etat en temps reel.

Aujourd'hui : un adaptateur NVML lit l'unique GPU du Jetson Thor.
Demain : un adaptateur "cluster" agrege l'inventaire de plusieurs noeuds.
Les couches superieures ne voient toujours qu'une liste de GpuDevice.
"""

from abc import ABC, abstractmethod

from domain.entities.gpu_device import GpuDevice


class GpuRegistryPort(ABC):
    @abstractmethod
    def list_devices(self) -> list[GpuDevice]:
        """Retourne l'etat courant (VRAM, utilisation, ...) de tous les GPU connus."""
        ...
