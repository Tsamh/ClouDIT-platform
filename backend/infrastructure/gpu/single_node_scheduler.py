"""
Adaptateur : ordonnanceur mono-noeud (strategie par defaut, 1 machine).

Strategie : parmi les GPU du noeud capables d'honorer la demande, choisir ceux qui
ont le plus de VRAM libre ("least-loaded"). Fonctionne deja pour 1 comme pour
plusieurs GPU d'une meme machine (ex: un Jetson a plusieurs GPU, ou plusieurs GPU
simules). Le passage a un vrai cluster multi-noeud se fait en injectant l'autre
strategie (ClusterScheduler) via la configuration, sans toucher au domaine.
"""

from __future__ import annotations

from domain.errors import SchedulingError
from domain.ports.gpu_registry_port import GpuRegistryPort
from domain.ports.scheduler_port import SchedulerPort
from domain.value_objects.placement import Placement
from domain.value_objects.resource_request import ResourceRequest


class SingleNodeScheduler(SchedulerPort):
    def __init__(self, registry: GpuRegistryPort) -> None:
        self.registry = registry

    def schedule(self, request: ResourceRequest) -> Placement:
        devices = self.registry.list_devices()
        if not devices:
            raise SchedulingError("Aucun GPU disponible sur le noeud")

        # Mono-noeud : on se limite au noeud du premier GPU.
        node_id = devices[0].node_id
        eligible = [
            d for d in devices if d.node_id == node_id and d.can_satisfy(request)
        ]
        if len(eligible) < request.gpu_count:
            raise SchedulingError(
                f"Ressources insuffisantes : {request.gpu_count} GPU demande(s), "
                f"{len(eligible)} eligible(s) sur le noeud '{node_id}'"
            )

        # Least-loaded : les GPU avec le plus de VRAM libre en premier.
        eligible.sort(key=lambda d: d.free_memory_mb, reverse=True)
        chosen = eligible[: request.gpu_count]
        indices = tuple(sorted(d.index for d in chosen))
        return Placement(node_id=node_id, device_indices=indices)
