"""
Service de domaine : validation des chemins de l'espace de travail (securite).

Le code utilisateur ne doit jamais pouvoir sortir de son propre prefixe. Cette
fonction refuse toute traversee de repertoire ('..'), chemin absolu, octet nul,
antislash ou caractere hors liste blanche. Elle renvoie un chemin relatif normalise.
"""

from __future__ import annotations

import re

from domain.errors import ValidationError

# Liste blanche de caracteres par segment (lettres, chiffres, . _ - espace).
_SEGMENT = re.compile(r"^[A-Za-z0-9._ \-]+$")


def validate_relative_path(path: str) -> str:
    if not path or not isinstance(path, str):
        raise ValidationError("Chemin de fichier requis")
    candidate = path.strip().replace("\\", "/")
    if candidate.startswith("/") or "\x00" in candidate:
        raise ValidationError("Chemin de fichier invalide")

    segments = [s for s in candidate.split("/") if s != ""]
    if not segments:
        raise ValidationError("Chemin de fichier invalide")
    for segment in segments:
        if segment in (".", "..") or not _SEGMENT.match(segment):
            raise ValidationError(f"Segment de chemin invalide : '{segment}'")
    return "/".join(segments)
