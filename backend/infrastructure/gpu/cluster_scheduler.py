"""
Adaptateur : ordonnanceur multi-noeud (strategie pour un futur cluster de GPU).

Demontre concretement le point d'extension du passage 1 GPU -> N GPU. Meme port
(SchedulerPort), meme signature ; seule la strategie change, et on la selectionne
par configuration (SCHEDULER_STRATEGY=cluster).

Strategie implementee : regrouper les GPU par noeud, puis placer le job sur le noeud
le moins charge capable de fournir TOUS les GPU demandes (co-localisation, utile pour
l'entrainement distribue avec NCCL). Le "gang-scheduling" reparti sur plusieurs
noeuds est laisse comme extension explicite (voir la SchedulingError dediee).
"""

from __future__ import annotations

from collections import defaultdict

from domain.errors import SchedulingError
from domain.ports.gpu_registry_port import GpuRegistryPort
from domain.ports.scheduler_port import SchedulerPort
from domain.value_objects.placement import Placement
from domain.value_objects.resource_request import ResourceRequest


class ClusterScheduler(SchedulerPort):
    def __init__(self, registry: GpuRegistryPort) -> None:
        self.registry = registry

    def schedule(self, request: ResourceRequest) -> Placement:
        devices = self.registry.list_devices()
        if not devices:
            raise SchedulingError("Aucun GPU disponible dans le cluster")

        # Regrouper les GPU eligibles par noeud.
        by_node: dict[str, list] = defaultdict(list)
        for d in devices:
            if d.can_satisfy(request):
                by_node[d.node_id].append(d)

        # Ne conserver que les noeuds capables de fournir tous les GPU demandes.
        candidate_nodes = {
            node: gpus for node, gpus in by_node.items() if len(gpus) >= request.gpu_count
        }
        if not candidate_nodes:
            raise SchedulingError(
                f"Aucun noeud ne peut fournir {request.gpu_count} GPU co-localises. "
                "Le gang-scheduling multi-noeud est une extension a implementer."
            )

        # Choisir le noeud le moins charge (VRAM libre totale la plus elevee).
        best_node = max(
            candidate_nodes,
            key=lambda n: sum(d.free_memory_mb for d in candidate_nodes[n]),
        )
        gpus = sorted(candidate_nodes[best_node], key=lambda d: d.free_memory_mb, reverse=True)
        chosen = gpus[: request.gpu_count]
        indices = tuple(sorted(d.index for d in chosen))
        return Placement(node_id=best_node, device_indices=indices)
