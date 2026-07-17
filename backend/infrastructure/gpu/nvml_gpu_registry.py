"""
Adaptateur : inventaire GPU reel via NVML (NVIDIA Management Library).

Utilise pynvml pour interroger l'etat en direct des GPU (VRAM, utilisation,
temperature, capacite de calcul). C'est l'implementation "production" sur le
Jetson Thor. Si NVML n'est pas disponible (machine sans GPU NVIDIA), l'initialisation
leve une exception : le composition root bascule alors sur l'adaptateur simule.
"""

from __future__ import annotations

from domain.entities.gpu_device import GpuDevice
from domain.ports.gpu_registry_port import GpuRegistryPort


class NvmlGpuRegistry(GpuRegistryPort):
    def __init__(self, node_id: str) -> None:
        # Import local : ne charger pynvml que si cet adaptateur est reellement choisi.
        import pynvml

        self._pynvml = pynvml
        self._node_id = node_id
        # Peut lever NVMLError si aucun pilote/GPU : gere en amont (fallback simule).
        pynvml.nvmlInit()

    def list_devices(self) -> list[GpuDevice]:
        nvml = self._pynvml
        devices: list[GpuDevice] = []
        count = nvml.nvmlDeviceGetCount()

        for index in range(count):
            handle = nvml.nvmlDeviceGetHandleByIndex(index)
            mem = nvml.nvmlDeviceGetMemoryInfo(handle)

            # Certaines metriques peuvent ne pas etre exposees selon le materiel :
            # on les protege individuellement pour ne jamais casser l'inventaire.
            try:
                utilization = float(nvml.nvmlDeviceGetUtilizationRates(handle).gpu)
            except nvml.NVMLError:
                utilization = 0.0
            try:
                temperature = float(
                    nvml.nvmlDeviceGetTemperature(handle, nvml.NVML_TEMPERATURE_GPU)
                )
            except nvml.NVMLError:
                temperature = None
            try:
                major, minor = nvml.nvmlDeviceGetCudaComputeCapability(handle)
                capability = float(f"{major}.{minor}")
            except nvml.NVMLError:
                capability = None

            name = nvml.nvmlDeviceGetName(handle)
            if isinstance(name, bytes):  # anciennes versions de pynvml renvoient des bytes
                name = name.decode("utf-8", errors="replace")

            devices.append(
                GpuDevice(
                    index=index,
                    node_id=self._node_id,
                    name=name,
                    total_memory_mb=int(mem.total // (1024 * 1024)),
                    used_memory_mb=int(mem.used // (1024 * 1024)),
                    utilization_percent=utilization,
                    temperature_c=temperature,
                    compute_capability=capability,
                )
            )
        return devices
