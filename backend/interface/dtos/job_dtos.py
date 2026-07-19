"""
DTO de soumission de job.

Valide la structure de la requete de creation de job. La validation "metier"
(type autorise, quotas, limites de ressources) reste, elle, dans le domaine
(JobPolicy) : ici on ne verifie que la FORME.
"""

from __future__ import annotations

from domain.errors import ValidationError


def parse_submit_job(body: dict | None) -> dict:
    if not isinstance(body, dict):
        raise ValidationError("Corps JSON attendu")

    job_type = body.get("job_type")
    if not job_type:
        raise ValidationError("Le champ job_type est requis")

    params = body.get("params") or {}
    if not isinstance(params, dict):
        raise ValidationError("params doit etre un objet")

    resource_request = body.get("resource_request") or {}
    if not isinstance(resource_request, dict):
        raise ValidationError("resource_request doit etre un objet")

    return {
        "job_type": str(job_type),
        "params": params,
        "resource_request": resource_request,
    }
