"""
Port (interface) : ordonnanceur / allocateur de ressources GPU.

C'EST le point d'extension du passage 1 GPU -> N GPU. La strategie concrete
(SingleNodeScheduler aujourd'hui, ClusterScheduler demain) est choisie une seule
fois dans le composition root, via configuration. Le domaine appelle toujours la
meme methode `schedule` et recoit un Placement.

Une strategie qui ne peut jamais honorer la demande (ex: 4 GPU demandes, 1 seul
existe) leve domain.errors.SchedulingError.
"""

from abc import ABC, abstractmethod

from domain.value_objects.placement import Placement
from domain.value_objects.resource_request import ResourceRequest


class SchedulerPort(ABC):
    @abstractmethod
    def schedule(self, request: ResourceRequest) -> Placement:
        """Choisit ou placer un job en fonction de son besoin en ressources."""
        ...
