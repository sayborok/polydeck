from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..blender.locator import find_blender_executable, get_blender_version
from ..config import load_settings, save_settings
from ..models import ProviderId, SettingsResponse, SettingsUpdate
from ..prompts.presets import list_styles
from ..providers.client import list_provider_models

router = APIRouter(prefix="/api", tags=["settings"])


class FetchModelsRequest(BaseModel):
    provider: ProviderId
    api_key: str | None = None
    base_url: str | None = None


def _build_settings_response(data: dict) -> SettingsResponse:
    detected = find_blender_executable(data.get("blender_path", ""))
    version = get_blender_version(detected) if detected else None
    keys = data.get("api_keys", {})
    configured = {k: bool(v and str(v).strip()) for k, v in keys.items()}

    return SettingsResponse(
        blender_path=data.get("blender_path", ""),
        detected_blender_path=detected,
        blender_version=version,
        provider=data.get("provider", "gemini"),
        model=data.get("model", "gemini-2.5-pro"),
        configured_keys=configured,
        ollama_base_url=data.get("ollama_base_url", "http://localhost:11434/v1"),
        openai_base_url=data.get("openai_base_url", "https://api.openai.com/v1"),
        max_repair_attempts=int(data.get("max_repair_attempts", 2)),
        timeout_seconds=int(data.get("timeout_seconds", 120)),
        styles=list_styles(),
    )


@router.get("/health")
def health_check() -> dict:
    data = load_settings()
    detected = find_blender_executable(data.get("blender_path", ""))
    version = get_blender_version(detected) if detected else None
    return {
        "status": "ok",
        "blender_found": bool(detected),
        "blender_path": detected,
        "blender_version": version,
    }


@router.get("/settings", response_model=SettingsResponse)
def get_settings_endpoint() -> SettingsResponse:
    return _build_settings_response(load_settings())


@router.put("/settings", response_model=SettingsResponse)
def update_settings_endpoint(req: SettingsUpdate) -> SettingsResponse:
    updated = save_settings(req.model_dump(exclude_none=True))
    return _build_settings_response(updated)


@router.post("/settings/models")
async def fetch_provider_models_endpoint(req: FetchModelsRequest) -> dict:
    try:
        return await list_provider_models(
            provider=req.provider,
            api_key=req.api_key,
            base_url=req.base_url,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.delete("/settings/api-key/{provider}", response_model=SettingsResponse)
def clear_api_key_endpoint(provider: ProviderId) -> SettingsResponse:
    updated = save_settings({"api_keys": {provider: ""}})
    return _build_settings_response(updated)
