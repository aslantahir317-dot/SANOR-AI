"""Safe project workspace inspection; deliberately no arbitrary shell endpoint."""
from __future__ import annotations
import json
from pathlib import Path
from fastapi import APIRouter, HTTPException
from sanor.app_builder import WORKSPACE, SLUG_RE

router = APIRouter(prefix="/v1/studio", tags=["studio"])


@router.get("/projects")
def projects():
    WORKSPACE.mkdir(parents=True, exist_ok=True)
    result = []
    for folder in sorted(WORKSPACE.iterdir()):
        marker = folder / "SANOR_PROJECT.json"
        if folder.is_dir() and marker.is_file():
            try:
                meta = json.loads(marker.read_text(encoding="utf-8"))
                result.append({"project_id": folder.name, "name": meta.get("name", folder.name),
                               "package_name": meta.get("package_name", "")})
            except (OSError, json.JSONDecodeError):
                continue
    return {"projects": result}


@router.get("/projects/{project_id}/validate")
def validate_project(project_id: str):
    if not SLUG_RE.fullmatch(project_id):
        raise HTTPException(status_code=422, detail="Proje kimliği geçersiz.")
    project = (WORKSPACE / project_id).resolve()
    if WORKSPACE.resolve() not in project.parents or not (project / "SANOR_PROJECT.json").is_file():
        raise HTTPException(status_code=404, detail="Proje bulunamadı.")
    required = ["settings.gradle", "build.gradle", "app/build.gradle",
                "app/src/main/AndroidManifest.xml"]
    missing = [name for name in required if not (project / name).is_file()]
    return {"project_id": project_id, "valid": not missing, "missing_files": missing,
            "checks": ["project marker", "required Android Gradle files"]}
