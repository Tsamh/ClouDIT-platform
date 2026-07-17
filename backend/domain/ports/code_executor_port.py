"""
Port (interface) : execution du code utilisateur dans un environnement isole.

Le domaine declare "executer le code d'un workspace et me rendre le resultat", sans
savoir COMMENT l'isolation est realisee. L'adaptateur concret (DockerSandboxExecutor)
lance un conteneur dedie, verrouille, pour chaque job. On pourrait le remplacer par un
autre bac a sable (gVisor, Kata, Firecracker...) sans toucher au worker ni au domaine.
"""

from abc import ABC, abstractmethod
from typing import Callable

from domain.value_objects.placement import Placement


class CodeExecutorPort(ABC):
    @abstractmethod
    def run(
        self,
        workspace_dir: str,
        entrypoint: str,
        placement: Placement,
        max_runtime_seconds: int,
        should_cancel: Callable[[], bool],
    ) -> dict:
        """Execute `entrypoint` sur le contenu de `workspace_dir` dans un bac a sable.

        Retourne un dictionnaire de resultat : exit_code, stdout, stderr, timed_out,
        canceled, device. `should_cancel` est consulte periodiquement pour interrompre
        proprement l'execution en cas d'annulation par l'utilisateur.
        """
        ...
