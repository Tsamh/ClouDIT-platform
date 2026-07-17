"""
Adaptateur : inventaire GPU simule (developpement et demonstration).

Permet de faire tourner TOUTE la plateforme sans carte NVIDIA. Deux usages :
- developpement local sur une machine sans GPU ;
- demonstration du multi-GPU : en fixant GPU_SIMULATED_COUNT a 2, 4, ... on voit
  l'ordonnanceur repartir les jobs sur plusieurs GPU, sans materiel reel.

Les valeurs (VRAM utilisee, utilisation) varient legerement a chaque appel pour
donner un tableau de bord vivant. Les caracteristiques imitent un Jetson Thor
(memoire unifiee ; la valeur de compute capability est illustrative).
"""

from __future__ import annotations

import random

from domain.entities.gpu_device import GpuDevice
from domain.ports.gpu_registry_port import GpuRegistryPort


class SimulatedGpuRegistry(GpuRegistryPort):
    def __init__(self, node_id: str, device_count: int = 1, total_memory_mb: int = 131072) -> None:
        self._node_id = node_id
        self._device_count = max(1, device_count)
        self._total_memory_mb = total_memory_mb

    def list_devices(self) -> list[GpuDevice]:
        devices: list[GpuDevice] = []
        for index in range(self._device_count):
            utilization = round(random.uniform(2.0, 35.0), 1)
            # VRAM utilisee correlee (grossierement) a l'utilisation, pour rester coherent.
            used = int(self._total_memory_mb * random.uniform(0.05, 0.30))
            devices.append(
                GpuDevice(
                    index=index,
                    node_id=self._node_id,
                    name="NVIDIA Jetson Thor (simule)",
                    total_memory_mb=self._total_memory_mb,
                    used_memory_mb=used,
                    utilization_percent=utilization,
                    temperature_c=round(random.uniform(40.0, 55.0), 1),
                    compute_capability=11.0,
                )
            )
        return devices
