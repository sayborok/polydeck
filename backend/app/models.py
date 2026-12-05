from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field

StyleId = Literal[
    "low_poly",
    "stylized",
    "realistic_pbr",
    "hard_surface",
    "architectural",
    "voxel",
    "sculpt_clay",
]

DetailLevel = Literal["draft", "standard", "high"]
ExportFormat = Literal["glb", "blend", "obj", "fbx", "stl"]
ProviderId = Literal["gemini", "openai", "anthropic", "openrouter", "ollama"]


class ComposePromptRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=4000)
    style: StyleId = "stylized"
    detail: DetailLevel = "standard"
    scale_meters: float = Field(default=1.0, gt=0.01, le=500.0)
    color_notes: str = ""
    has_reference_image: bool = False
    reference_image_count: int = 0
    base_code: str | None = None
    refine_instruction: str | None = None


class ComposePromptResponse(BaseModel):
    composed_prompt: str
    blender_version: str
    style_label: str


class FixPromptRequest(BaseModel):
    code: str
    error_log: str
    original_prompt: str = ""


class FixPromptResponse(BaseModel):
    fix_prompt: str


class BuildRequest(BaseModel):
    raw_output: str = Field(..., min_length=1)
    prompt: str = ""
    style: StyleId = "stylized"
    detail: DetailLevel = "standard"
    title: str = ""
    project_id: str | None = None
    export_formats: list[ExportFormat] = Field(default_factory=lambda: ["glb", "blend"])


class MeshHealth(BaseModel):
    is_manifold: bool = False
    non_manifold_edges: int = 0
    loose_verts: int = 0
    degenerate_faces: int = 0
    print_ready: bool = False
    game_ready: bool = True


class OutlinerItem(BaseModel):
    name: str
    faces: int = 0
    triangles: int = 0
    material: str | None = None


class MeshStats(BaseModel):
    objects: int = 0
    vertices: int = 0
    edges: int = 0
    faces: int = 0
    triangles: int = 0
    materials: int = 0
    dimensions: list[float] = Field(default_factory=lambda: [0.0, 0.0, 0.0])
    health: MeshHealth = Field(default_factory=MeshHealth)
    outliner: list[OutlinerItem] = Field(default_factory=list)


class BuildResponse(BaseModel):
    ok: bool
    project_id: str
    title: str
    code: str
    glb_url: str | None = None
    thumb_url: str | None = None
    available_exports: list[str] = Field(default_factory=list)
    params: list[dict[str, Any]] = Field(default_factory=list)
    stats: MeshStats = Field(default_factory=MeshStats)
    duration_ms: int = 0
    logs: str = ""
    error: str | None = None
    fix_prompt: str | None = None


class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=4000)
    style: StyleId = "stylized"
    detail: DetailLevel = "standard"
    scale_meters: float = Field(default=1.0, gt=0.01, le=500.0)
    color_notes: str = ""
    image_data_url: str | None = None
    image_data_urls: list[str] = Field(default_factory=list)
    visual_critique: bool = False
    base_code: str | None = None
    refine_instruction: str | None = None
    provider: ProviderId | None = None
    model: str | None = None
    title: str = ""


class ApplyParamsRequest(BaseModel):
    code: str
    overrides: dict[str, Any]
    prompt: str = ""
    style: StyleId = "stylized"
    detail: DetailLevel = "standard"
    title: str = ""
    project_id: str | None = None


class ProjectSummary(BaseModel):
    id: str
    title: str
    prompt: str
    style: str
    detail: str
    status: str
    glb_url: str | None = None
    thumb_url: str | None = None
    stats: MeshStats = Field(default_factory=MeshStats)
    duration_ms: int = 0
    created_at: str
    updated_at: str


class ProjectDetail(ProjectSummary):
    code: str
    logs: str = ""
    error: str | None = None
    available_exports: list[str] = Field(default_factory=list)
    params: list[dict[str, Any]] = Field(default_factory=list)


class SettingsUpdate(BaseModel):
    blender_path: str | None = None
    provider: ProviderId | None = None
    model: str | None = None
    api_keys: dict[str, str | None] | None = None
    ollama_base_url: str | None = None
    openai_base_url: str | None = None
    max_repair_attempts: int | None = Field(default=None, ge=0, le=5)
    timeout_seconds: int | None = Field(default=None, ge=15, le=600)


class SettingsResponse(BaseModel):
    blender_path: str
    detected_blender_path: str | None = None
    blender_version: str | None = None
    provider: str
    model: str
    configured_keys: dict[str, bool]
    ollama_base_url: str
    openai_base_url: str
    max_repair_attempts: int
    timeout_seconds: int
    styles: list[dict[str, Any]] = Field(default_factory=list)
