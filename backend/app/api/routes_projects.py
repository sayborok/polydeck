from __future__ import annotations

import shutil

from fastapi import APIRouter, HTTPException

from ..blender.runner import list_project_exports
from ..config import PROJECTS_DIR
from ..db import delete_project, get_project, list_projects
from ..models import MeshStats, ProjectDetail, ProjectSummary
from ..prompts.params import parse_params

router = APIRouter(prefix="/api/projects", tags=["projects"])


def _glb_url_for(project_id: str) -> str | None:
    if (PROJECTS_DIR / project_id / "model.glb").is_file():
        return f"/api/projects/{project_id}/model.glb"
    return None


def _thumb_url_for(project_id: str) -> str | None:
    if (PROJECTS_DIR / project_id / "thumb.png").is_file():
        return f"/api/projects/{project_id}/thumb.png"
    return None


@router.get("", response_model=list[ProjectSummary])
def list_projects_endpoint() -> list[ProjectSummary]:
    rows = list_projects(limit=60)
    return [
        ProjectSummary(
            id=r["id"],
            title=r["title"],
            prompt=r["prompt"],
            style=r["style"],
            detail=r["detail"],
            status=r["status"],
            glb_url=_glb_url_for(r["id"]),
            thumb_url=_thumb_url_for(r["id"]),
            stats=MeshStats(**r["stats"]) if r.get("stats") else MeshStats(),
            duration_ms=r["duration_ms"],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )
        for r in rows
    ]


@router.get("/{project_id}", response_model=ProjectDetail)
def get_project_endpoint(project_id: str) -> ProjectDetail:
    r = get_project(project_id)
    if not r:
        raise HTTPException(status_code=404, detail="Project not found.")
    return ProjectDetail(
        id=r["id"],
        title=r["title"],
        prompt=r["prompt"],
        style=r["style"],
        detail=r["detail"],
        status=r["status"],
        glb_url=_glb_url_for(r["id"]),
        thumb_url=_thumb_url_for(r["id"]),
        stats=MeshStats(**r["stats"]) if r.get("stats") else MeshStats(),
        duration_ms=r["duration_ms"],
        created_at=r["created_at"],
        updated_at=r["updated_at"],
        code=r["code"],
        logs=r["logs"],
        error=r["error"],
        available_exports=list_project_exports(r["id"]),
        params=parse_params(r["code"]),
    )


@router.delete("/{project_id}")
def delete_project_endpoint(project_id: str) -> dict[str, bool]:
    deleted = delete_project(project_id)
    proj_dir = PROJECTS_DIR / project_id
    if proj_dir.is_dir():
        shutil.rmtree(proj_dir, ignore_errors=True)
    if not deleted:
        raise HTTPException(status_code=404, detail="Project not found.")
    return {"ok": True}
