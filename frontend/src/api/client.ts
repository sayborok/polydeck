export type StyleId =
  | "low_poly"
  | "stylized"
  | "realistic_pbr"
  | "hard_surface"
  | "architectural"
  | "voxel"
  | "sculpt_clay";

export type DetailLevel = "draft" | "standard" | "high";
export type ProviderId = "gemini" | "openai" | "anthropic" | "openrouter" | "ollama";
export type ExportFormat = "glb" | "blend" | "obj" | "fbx" | "stl";

export interface StyleOption {
  id: StyleId;
  label: string;
  short: string;
}

export interface SampleModel {
  id: string;
  title: string;
  style: StyleId;
  detail: DetailLevel;
  prompt: string;
  code: string;
}

export interface ParamSpec {
  name: string;
  type: "int" | "float" | "color";
  value: number | string;
  default: number | string;
  min?: number;
  max?: number;
  step?: number;
}

export interface MeshHealth {
  is_manifold: boolean;
  non_manifold_edges: number;
  loose_verts: number;
  degenerate_faces: number;
  print_ready: boolean;
  game_ready: boolean;
}

export interface OutlinerItem {
  name: string;
  faces: number;
  triangles: number;
  material: string | null;
}

export interface MeshStats {
  objects: number;
  vertices: number;
  edges: number;
  faces: number;
  triangles?: number;
  materials: number;
  dimensions: [number, number, number];
  health?: MeshHealth;
  outliner?: OutlinerItem[];
}

export interface BuildResponse {
  ok: boolean;
  project_id: string;
  title: string;
  code: string;
  glb_url: string | null;
  thumb_url?: string | null;
  available_exports: string[];
  params?: ParamSpec[];
  stats: MeshStats;
  duration_ms: number;
  logs: string;
  error: string | null;
  fix_prompt: string | null;
}

export interface ProjectSummary {
  id: string;
  title: string;
  prompt: string;
  style: StyleId;
  detail: DetailLevel;
  status: string;
  glb_url: string | null;
  thumb_url?: string | null;
  stats: MeshStats;
  duration_ms: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectDetail extends ProjectSummary {
  code: string;
  logs: string;
  error: string | null;
  available_exports: string[];
  params?: ParamSpec[];
}

export interface ProviderModelItem {
  id: string;
  label: string;
}

export interface FetchModelsResponse {
  ok: boolean;
  provider: string;
  models: ProviderModelItem[];
  count: number;
  latency_ms: number;
}

export interface SettingsData {
  blender_path: string;
  detected_blender_path: string | null;
  blender_version: string | null;
  provider: ProviderId;
  model: string;
  configured_keys: Record<string, boolean>;
  ollama_base_url: string;
  openai_base_url: string;
  max_repair_attempts: number;
  timeout_seconds: number;
  styles: StyleOption[];
}

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
    ...init,
  });
  if (!res.ok) {
    let msg = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      if (err?.detail) msg = typeof err.detail === "string" ? err.detail : JSON.stringify(err.detail);
    } catch {
      // ignore
    }
    throw new Error(msg);
  }
  const contentType = res.headers.get("content-type") || "";
  if (!contentType.includes("application/json")) {
    throw new Error(
      `Unexpected response from ${url} (${contentType || "non-JSON"}). Make sure Polydeck backend (start.bat / run.py) is restarted and up to date.`
    );
  }
  return res.json() as Promise<T>;
}

export const api = {
  getSettings: () => request<SettingsData>("/api/settings"),

  listSamples: () => request<SampleModel[]>("/api/samples"),

  updateSettings: (payload: Record<string, unknown>) =>
    request<SettingsData>("/api/settings", {
      method: "PUT",
      body: JSON.stringify(payload),
    }),

  fetchProviderModels: (payload: {
    provider: ProviderId;
    api_key?: string;
    base_url?: string;
  }) =>
    request<FetchModelsResponse>("/api/settings/models", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  clearApiKey: (provider: ProviderId) =>
    request<SettingsData>(`/api/settings/api-key/${provider}`, {
      method: "DELETE",
    }),

  composePrompt: (payload: {
    prompt: string;
    style: StyleId;
    detail: DetailLevel;
    scale_meters: number;
    color_notes: string;
    has_reference_image: boolean;
    reference_image_count: number;
    base_code?: string | null;
    refine_instruction?: string | null;
  }) =>
    request<{ composed_prompt: string; blender_version: string; style_label: string }>(
      "/api/prompt/compose",
      { method: "POST", body: JSON.stringify(payload) }
    ),

  buildCode: (payload: {
    raw_output: string;
    prompt: string;
    style: StyleId;
    detail: DetailLevel;
    title?: string;
    project_id?: string | null;
  }) =>
    request<BuildResponse>("/api/build", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  applyParams: (payload: {
    code: string;
    overrides: Record<string, number | string>;
    prompt: string;
    style: StyleId;
    detail: DetailLevel;
    title?: string;
    project_id?: string | null;
  }) =>
    request<BuildResponse>("/api/build/params", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  generateDirect: (payload: {
    prompt: string;
    style: StyleId;
    detail: DetailLevel;
    scale_meters: number;
    color_notes: string;
    image_data_urls?: string[];
    visual_critique?: boolean;
    base_code?: string | null;
    refine_instruction?: string | null;
    provider?: ProviderId;
    model?: string;
  }) =>
    request<BuildResponse>("/api/generate", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  renderStudioViews: (id: string) =>
    request<{ ok: boolean; views: { name: string; url: string }[] }>(
      `/api/projects/${id}/render`,
      { method: "POST" }
    ),

  listProjects: () => request<ProjectSummary[]>("/api/projects"),

  getProject: (id: string) => request<ProjectDetail>(`/api/projects/${id}`),

  deleteProject: (id: string) =>
    request<{ ok: boolean }>(`/api/projects/${id}`, { method: "DELETE" }),

  openInBlender: (id: string) =>
    request<{ ok: boolean }>(`/api/projects/${id}/open-blender`, { method: "POST" }),

  exportUrl: (id: string, fmt: ExportFormat) => `/api/projects/${id}/export/${fmt}`,
  bundleUrl: (id: string) => `/api/projects/${id}/bundle`,
  addonUrl: () => "/api/addon/polydeck_bridge.py",
};
