from __future__ import annotations

import json
import uuid

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, Response

from ..blender.locator import find_blender_executable, get_blender_version
from ..blender.runner import (
    build_project_in_blender,
    export_project_format,
    list_project_exports,
    open_project_in_blender,
    render_project_views,
)
from ..config import PROJECTS_DIR, ROOT_DIR, load_settings
from ..db import get_project, upsert_project
from ..models import (
    ApplyParamsRequest,
    BuildRequest,
    BuildResponse,
    ExportFormat,
    MeshStats,
)
from ..prompts.builder import compose_fix_prompt, extract_python_code
from ..prompts.params import apply_param_values, parse_params

router = APIRouter(prefix="/api", tags=["build"])


def _derive_title(title: str, prompt: str) -> str:
    if title.strip():
        return title.strip()[:80]
    if prompt.strip():
        first_line = prompt.strip().splitlines()[0]
        return first_line[:60] + ("..." if len(first_line) > 60 else "")
    return "Untitled Model"


def _run_and_persist_build(
    *,
    code: str,
    prompt: str,
    style: str,
    detail: str,
    title: str,
    project_id: str | None,
    export_formats: list[str],
) -> BuildResponse:
    pid = project_id or uuid.uuid4().hex[:10]
    derived_title = _derive_title(title, prompt)

    run_res = build_project_in_blender(
        project_id=pid,
        code=code,
        formats=export_formats,
    )

    bust = uuid.uuid4().hex[:6]
    glb_path = PROJECTS_DIR / pid / "model.glb"
    thumb_path = PROJECTS_DIR / pid / "thumb.png"
    glb_url = f"/api/projects/{pid}/model.glb?v={bust}" if glb_path.is_file() else None
    thumb_url = f"/api/projects/{pid}/thumb.png?v={bust}" if thumb_path.is_file() else None
    exports = list_project_exports(pid)

    fix_prompt = None
    if not run_res.ok and run_res.error:
        settings = load_settings()
        exe = find_blender_executable(settings.get("blender_path", ""))
        b_ver = get_blender_version(exe) if exe else "4.x / 5.x"
        fix_prompt = compose_fix_prompt(
            code=code,
            error_log=run_res.error,
            original_prompt=prompt,
            blender_version=b_ver or "4.x / 5.x",
        )

    upsert_project(
        project_id=pid,
        title=derived_title,
        prompt=prompt,
        style=style,
        detail=detail,
        code=code,
        status="ok" if run_res.ok else "error",
        stats=run_res.stats,
        duration_ms=run_res.duration_ms,
        logs=run_res.logs,
        error=run_res.error,
    )

    return BuildResponse(
        ok=run_res.ok,
        project_id=pid,
        title=derived_title,
        code=code,
        glb_url=glb_url,
        thumb_url=thumb_url,
        available_exports=exports,
        params=parse_params(code),
        stats=MeshStats(**run_res.stats) if run_res.stats else MeshStats(),
        duration_ms=run_res.duration_ms,
        logs=run_res.logs,
        error=run_res.error,
        fix_prompt=fix_prompt,
    )


@router.post("/build", response_model=BuildResponse)
def build_scene_endpoint(req: BuildRequest) -> BuildResponse:
    code = extract_python_code(req.raw_output)
    return _run_and_persist_build(
        code=code,
        prompt=req.prompt,
        style=req.style,
        detail=req.detail,
        title=req.title,
        project_id=req.project_id,
        export_formats=list(req.export_formats),
    )


@router.post("/build/params", response_model=BuildResponse)
def apply_params_endpoint(req: ApplyParamsRequest) -> BuildResponse:
    updated_code = apply_param_values(req.code, req.overrides)
    return _run_and_persist_build(
        code=updated_code,
        prompt=req.prompt,
        style=req.style,
        detail=req.detail,
        title=req.title,
        project_id=req.project_id,
        export_formats=["glb", "blend"],
    )


@router.get("/projects/{project_id}/model.glb")
def serve_project_glb(project_id: str) -> FileResponse:
    glb_path = PROJECTS_DIR / project_id / "model.glb"
    if not glb_path.is_file():
        raise HTTPException(status_code=404, detail="GLB model not found.")
    return FileResponse(
        path=str(glb_path),
        media_type="model/gltf-binary",
        filename=f"{project_id}.glb",
    )


@router.get("/projects/{project_id}/thumb.png")
def serve_project_thumb(project_id: str) -> FileResponse:
    thumb_path = PROJECTS_DIR / project_id / "thumb.png"
    if not thumb_path.is_file():
        raise HTTPException(status_code=404, detail="Thumbnail not found.")
    return FileResponse(path=str(thumb_path), media_type="image/png")


@router.post("/projects/{project_id}/render")
def render_studio_views_endpoint(project_id: str) -> dict:
    try:
        views = render_project_views(project_id, views=["iso", "front", "side", "top"], resolution=640)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    bust = uuid.uuid4().hex[:6]
    return {
        "ok": True,
        "views": [
            {"name": v, "url": f"/api/projects/{project_id}/renders/{v}.png?v={bust}"}
            for v in views
        ],
    }


@router.get("/projects/{project_id}/renders/{view}.png")
def serve_studio_render(project_id: str, view: str) -> FileResponse:
    if view not in ("iso", "front", "side", "top"):
        raise HTTPException(status_code=400, detail="Invalid view name.")
    img_path = PROJECTS_DIR / project_id / f"render_{view}.png"
    if not img_path.is_file():
        raise HTTPException(status_code=404, detail="Render not found.")
    return FileResponse(
        path=str(img_path),
        media_type="image/png",
        filename=f"polydeck_{project_id}_{view}.png",
    )


@router.get("/projects/{project_id}/export/{fmt}")
def download_project_export(project_id: str, fmt: ExportFormat) -> FileResponse:
    try:
        out_path = export_project_format(project_id, fmt)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return FileResponse(
        path=str(out_path),
        media_type="application/octet-stream",
        filename=f"polydeck_{project_id}.{fmt}",
    )


@router.get("/projects/{project_id}/bundle")
def download_polydeck_bundle(project_id: str) -> Response:
    proj = get_project(project_id)
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found.")
    bundle = {
        "format": "polydeck-bundle",
        "version": 1,
        "title": proj["title"],
        "prompt": proj["prompt"],
        "style": proj["style"],
        "detail": proj["detail"],
        "code": proj["code"],
    }
    return Response(
        content=json.dumps(bundle, indent=2),
        media_type="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="polydeck_{project_id}.polydeck.json"'
        },
    )


@router.post("/projects/{project_id}/open-blender")
def open_in_blender_endpoint(project_id: str) -> dict[str, bool]:
    try:
        open_project_in_blender(project_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return {"ok": True}


@router.get("/addon/polydeck_bridge.py")
def download_blender_addon() -> FileResponse:
    addon_path = ROOT_DIR / "addon" / "polydeck_bridge.py"
    if not addon_path.is_file():
        raise HTTPException(status_code=404, detail="Blender add-on file not found.")
    return FileResponse(
        path=str(addon_path),
        media_type="text/x-python",
        filename="polydeck_bridge.py",
    )
