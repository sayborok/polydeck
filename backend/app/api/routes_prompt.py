from __future__ import annotations

import base64
import uuid

from fastapi import APIRouter, HTTPException

from ..blender.locator import find_blender_executable, get_blender_version
from ..blender.runner import build_project_in_blender, list_project_exports
from ..config import PROJECTS_DIR, load_settings
from ..db import upsert_project
from ..models import (
    BuildResponse,
    ComposePromptRequest,
    ComposePromptResponse,
    FixPromptRequest,
    FixPromptResponse,
    GenerateRequest,
    MeshStats,
)
from ..prompts.builder import (
    compose_fix_prompt,
    compose_prompt,
    compose_visual_critique_prompt,
    extract_python_code,
)
from ..prompts.params import parse_params
from ..prompts.samples import SAMPLE_MODELS
from ..providers.client import generate_with_provider

router = APIRouter(prefix="/api", tags=["prompt"])


@router.get("/samples")
def list_samples_endpoint() -> list[dict]:
    return SAMPLE_MODELS


def _detected_blender_version() -> str:
    settings = load_settings()
    exe = find_blender_executable(settings.get("blender_path", ""))
    if exe:
        ver = get_blender_version(exe)
        if ver:
            return ver
    return "4.x / 5.x"


@router.post("/prompt/compose", response_model=ComposePromptResponse)
def compose_prompt_endpoint(req: ComposePromptRequest) -> ComposePromptResponse:
    b_ver = _detected_blender_version()
    composed, style_label = compose_prompt(
        prompt=req.prompt,
        style=req.style,
        detail=req.detail,
        scale_meters=req.scale_meters,
        color_notes=req.color_notes,
        blender_version=b_ver,
        has_reference_image=req.has_reference_image,
        reference_image_count=req.reference_image_count,
        base_code=req.base_code,
        refine_instruction=req.refine_instruction,
    )
    return ComposePromptResponse(
        composed_prompt=composed,
        blender_version=b_ver,
        style_label=style_label,
    )


@router.post("/prompt/fix", response_model=FixPromptResponse)
def compose_fix_endpoint(req: FixPromptRequest) -> FixPromptResponse:
    b_ver = _detected_blender_version()
    fix = compose_fix_prompt(
        code=req.code,
        error_log=req.error_log,
        original_prompt=req.original_prompt,
        blender_version=b_ver,
    )
    return FixPromptResponse(fix_prompt=fix)


@router.post("/generate", response_model=BuildResponse)
async def generate_direct_endpoint(req: GenerateRequest) -> BuildResponse:
    settings = load_settings()
    b_ver = _detected_blender_version()
    max_repairs = int(settings.get("max_repair_attempts", 2))

    images = [u for u in req.image_data_urls if u]
    if req.image_data_url and req.image_data_url not in images:
        images.append(req.image_data_url)

    composed, style_label = compose_prompt(
        prompt=req.prompt,
        style=req.style,
        detail=req.detail,
        scale_meters=req.scale_meters,
        color_notes=req.color_notes,
        blender_version=b_ver,
        has_reference_image=bool(images),
        reference_image_count=len(images),
        base_code=req.base_code,
        refine_instruction=req.refine_instruction,
    )

    try:
        raw_reply = await generate_with_provider(
            prompt=composed,
            provider=req.provider,
            model=req.model,
            image_data_urls=images,
        )
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    project_id = uuid.uuid4().hex[:10]
    code = extract_python_code(raw_reply)
    title = req.title.strip()[:80] if req.title.strip() else req.prompt.strip().splitlines()[0][:60]

    run_res = build_project_in_blender(project_id=project_id, code=code)
    attempts = 0

    while not run_res.ok and attempts < max_repairs and run_res.error:
        attempts += 1
        repair_prompt = compose_fix_prompt(
            code=code,
            error_log=run_res.error,
            original_prompt=req.prompt,
            blender_version=b_ver,
        )
        try:
            repair_reply = await generate_with_provider(
                prompt=repair_prompt,
                provider=req.provider,
                model=req.model,
            )
            code = extract_python_code(repair_reply)
            run_res = build_project_in_blender(project_id=project_id, code=code)
        except (ValueError, RuntimeError):
            break

    # Optional Visual Self-Critique pass using rendered isometric thumbnail
    thumb_path = PROJECTS_DIR / project_id / "thumb.png"
    if req.visual_critique and run_res.ok and thumb_path.is_file():
        try:
            b64_thumb = base64.b64encode(thumb_path.read_bytes()).decode("ascii")
            thumb_data_url = f"data:image/png;base64,{b64_thumb}"
            critique_prompt = compose_visual_critique_prompt(
                code=code,
                original_prompt=req.prompt,
                style_label=style_label,
                blender_version=b_ver,
            )
            critique_reply = await generate_with_provider(
                prompt=critique_prompt,
                provider=req.provider,
                model=req.model,
                image_data_urls=[thumb_data_url],
            )
            improved_code = extract_python_code(critique_reply)
            improved_res = build_project_in_blender(project_id=project_id, code=improved_code)
            if improved_res.ok:
                code = improved_code
                run_res = improved_res
            else:
                # Roll back to the working first build if critique broke it
                build_project_in_blender(project_id=project_id, code=code)
        except (ValueError, RuntimeError, OSError):
            pass

    bust = uuid.uuid4().hex[:6]
    glb_path = PROJECTS_DIR / project_id / "model.glb"
    glb_url = f"/api/projects/{project_id}/model.glb?v={bust}" if glb_path.is_file() else None
    thumb_url = f"/api/projects/{project_id}/thumb.png?v={bust}" if thumb_path.is_file() else None
    exports = list_project_exports(project_id)

    fix_prompt = None
    if not run_res.ok and run_res.error:
        fix_prompt = compose_fix_prompt(
            code=code,
            error_log=run_res.error,
            original_prompt=req.prompt,
            blender_version=b_ver,
        )

    upsert_project(
        project_id=project_id,
        title=title,
        prompt=req.prompt,
        style=req.style,
        detail=req.detail,
        code=code,
        status="ok" if run_res.ok else "error",
        stats=run_res.stats,
        duration_ms=run_res.duration_ms,
        logs=run_res.logs,
        error=run_res.error,
    )

    return BuildResponse(
        ok=run_res.ok,
        project_id=project_id,
        title=title,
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
