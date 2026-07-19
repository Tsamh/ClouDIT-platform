"""
Controleur HTTP : jobs de calcul (/api/jobs).

La soumission se fait en multipart : l'utilisateur televerse son script Python et
ses fichiers. On les stocke sous un prefixe "workspace" unique dans l'object store,
puis on cree un job de type "python_script" qui sera execute dans un conteneur isole
par le worker. Le listing, la consultation et l'annulation restent en JSON.
"""

from __future__ import annotations

import uuid

from flask import Blueprint, Response, current_app, jsonify, request
from werkzeug.utils import secure_filename

from domain.errors import NotFoundError, ValidationError
from domain.services.workspace_path import validate_relative_path
from interface.http.auth import current_user, require_auth

job_bp = Blueprint("jobs", __name__, url_prefix="/api/jobs")


def _safe_int(value, default: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


@job_bp.post("")
@require_auth
def submit_job():
    container = current_app.container
    config = container.config

    files = request.files.getlist("files")
    files = [f for f in files if f and f.filename]
    if not files:
        raise ValidationError("Au moins un fichier (votre script Python) est requis")

    entrypoint = secure_filename((request.form.get("entrypoint") or "main.py").strip()) or "main.py"

    # Stockage des fichiers sous un prefixe workspace unique (isolation par job).
    workspace_id = uuid.uuid4().hex
    prefix = f"workspaces/{workspace_id}"
    bucket = config.bucket_artifacts
    store = container.artifact_store()
    store.ensure_bucket(bucket)

    stored_names: list[str] = []
    for uploaded in files:
        name = secure_filename(uploaded.filename)
        if not name:
            continue
        store.put_bytes(bucket, f"{prefix}/{name}", uploaded.read())
        stored_names.append(name)

    if entrypoint not in stored_names:
        raise ValidationError(
            f"Le point d'entrée '{entrypoint}' ne figure pas parmi les fichiers téléversés"
        )

    resource_request = {
        "gpu_count": _safe_int(request.form.get("gpu_count"), 1),
        "min_vram_mb": _safe_int(request.form.get("min_vram_mb"), 0),
        "max_runtime_seconds": _safe_int(
            request.form.get("max_runtime_seconds"), config.max_runtime_seconds
        ),
    }
    params = {
        "entrypoint": entrypoint,
        "bucket": bucket,
        "workspace": prefix,
        "files": stored_names,
    }

    job = container.submit_job().execute(
        owner_id=current_user().id,
        job_type="python_script",
        params=params,
        resource_request=resource_request,
    )
    return jsonify(job.to_dict()), 201


@job_bp.get("/quota")
@require_auth
def quota():
    """Etat du quota d'executions (fenetre glissante de 24h)."""
    return jsonify(current_app.container.get_quota().execute(current_user()))


@job_bp.get("")
@require_auth
def list_jobs():
    jobs = current_app.container.list_jobs().execute(current_user())
    return jsonify([job.to_dict() for job in jobs])


@job_bp.get("/<job_id>")
@require_auth
def get_job(job_id: str):
    job = current_app.container.get_job().execute(current_user(), job_id)
    return jsonify(job.to_dict())


@job_bp.post("/<job_id>/cancel")
@require_auth
def cancel_job(job_id: str):
    job = current_app.container.cancel_job().execute(current_user(), job_id)
    return jsonify(job.to_dict())


@job_bp.get("/<job_id>/outputs")
@require_auth
def list_outputs(job_id: str):
    """Fichiers generes par l'execution (noms relatifs)."""
    job = current_app.container.get_job().execute(current_user(), job_id)
    outputs = (job.result or {}).get("outputs") or []
    return jsonify(outputs)


@job_bp.get("/<job_id>/outputs/<path:name>")
@require_auth
def download_output(job_id: str, name: str):
    """Telechargement (ou lecture brute avec ?raw=1) d'un fichier genere."""
    job = current_app.container.get_job().execute(current_user(), job_id)
    rel = validate_relative_path(name)
    outputs = (job.result or {}).get("outputs") or []
    if rel not in outputs:
        raise NotFoundError("Fichier généré introuvable")
    bucket = job.spec.params.get("bucket", current_app.container.config.bucket_artifacts)
    prefix = job.spec.params.get("workspace", "")
    data = current_app.container.artifact_store().get_bytes(bucket, f"{prefix}/outputs/{rel}")
    if request.args.get("raw"):
        return Response(data, mimetype="application/octet-stream")
    filename = rel.split("/")[-1]
    return Response(
        data,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        mimetype="application/octet-stream",
    )


@job_bp.delete("/<job_id>")
@require_auth
def delete_job(job_id: str):
    current_app.container.delete_job().execute(current_user(), job_id)
    return jsonify({"deleted": [job_id]})


@job_bp.post("/delete")
@require_auth
def delete_jobs():
    """Suppression en lot : { "ids": [...] }. Les jobs introuvables sont ignores."""
    body = request.get_json(silent=True) or {}
    ids = body.get("ids")
    if not isinstance(ids, list) or not ids:
        raise ValidationError("Fournissez la liste 'ids' des exécutions à supprimer")
    use_case = current_app.container.delete_job()
    deleted: list[str] = []
    for job_id in ids:
        try:
            use_case.execute(current_user(), str(job_id))
            deleted.append(str(job_id))
        except Exception:  # noqa: BLE001 - introuvable/deja supprime : on ignore
            continue
    return jsonify({"deleted": deleted})
