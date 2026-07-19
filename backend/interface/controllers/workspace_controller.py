"""
Controleur HTTP : espace de travail Code (/api/workspace).

Gestion d'un repertoire persistant par utilisateur (code + datasets) : lister, lire,
ecrire, televerser, supprimer, telecharger, et executer. Toutes les routes sont
authentifiees et scopees a l'utilisateur courant. Le telechargement est relaye par le
backend (pas d'URL pre-signee exposee).
"""

from __future__ import annotations

from flask import Blueprint, Response, current_app, jsonify, request
from werkzeug.utils import secure_filename

from domain.errors import ValidationError
from domain.services.workspace_path import validate_relative_path
from interface.http.auth import current_user, require_auth

workspace_bp = Blueprint("workspace", __name__, url_prefix="/api/workspace")


def _svc():
    return current_app.container.workspace_service()


@workspace_bp.get("/files")
@require_auth
def list_files():
    return jsonify(_svc().list_files(current_user()))


@workspace_bp.get("/file")
@require_auth
def read_file():
    path = request.args.get("path", "")
    data = _svc().read_file(current_user(), path)
    try:
        text = data.decode("utf-8")
        return jsonify({"path": path, "content": text, "binary": False, "size": len(data)})
    except UnicodeDecodeError:
        # Fichier binaire (image, dataset...) : non editable, a telecharger.
        return jsonify({"path": path, "content": None, "binary": True, "size": len(data)})


@workspace_bp.put("/file")
@require_auth
def write_file():
    body = request.get_json(silent=True) or {}
    path = body.get("path")
    content = body.get("content")
    if not path or content is None:
        raise ValidationError("path et content sont requis")
    rel = _svc().write_file(current_user(), str(path), str(content).encode("utf-8"))
    return jsonify({"path": rel})


@workspace_bp.post("/upload")
@require_auth
def upload():
    files = [f for f in request.files.getlist("files") if f and f.filename]
    if not files:
        raise ValidationError("Aucun fichier a televerser")
    subdir = (request.form.get("path") or "").strip().strip("/")
    svc = _svc()
    stored = []
    for uploaded in files:
        name = secure_filename(uploaded.filename)
        if not name:
            continue
        rel = f"{subdir}/{name}" if subdir else name
        stored.append(svc.write_file(current_user(), rel, uploaded.read()))
    return jsonify({"files": stored}), 201


@workspace_bp.delete("/file")
@require_auth
def delete_file():
    path = request.args.get("path", "")
    _svc().delete_file(current_user(), path)
    return jsonify({"deleted": path})


@workspace_bp.get("/download")
@require_auth
def download():
    path = request.args.get("path", "")
    data = _svc().read_file(current_user(), path)
    filename = validate_relative_path(path).split("/")[-1]
    return Response(
        data,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        mimetype="application/octet-stream",
    )


@workspace_bp.post("/run")
@require_auth
def run():
    body = request.get_json(silent=True) or {}
    entrypoint = validate_relative_path(str(body.get("entrypoint") or ""))
    if not entrypoint.lower().endswith((".py", ".ipynb")):
        raise ValidationError("Le point d'entree doit etre un fichier .py ou .ipynb")

    container = current_app.container
    config = container.config

    # Instantane du workspace vers un prefixe de job ephemere (isolation).
    job_prefix, files = container.workspace_service().snapshot(current_user())
    if entrypoint not in files:
        raise ValidationError("Le point d'entree ne figure pas dans l'espace de travail")

    params = {
        "entrypoint": entrypoint,
        "bucket": config.bucket_artifacts,
        "workspace": job_prefix,
        "files": files,
    }
    resource_request = {
        "gpu_count": 1,
        "min_vram_mb": 0,
        "max_runtime_seconds": config.max_runtime_seconds,
    }
    job = container.submit_job().execute(
        owner_id=current_user().id,
        job_type="python_script",
        params=params,
        resource_request=resource_request,
    )
    return jsonify(job.to_dict()), 201
