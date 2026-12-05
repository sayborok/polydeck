import { create } from "zustand";
import { detectInitialLocale, Locale } from "../i18n";
import {
  api,
  BuildResponse,
  DetailLevel,
  MeshStats,
  ParamSpec,
  ProjectSummary,
  SampleModel,
  SettingsData,
  StyleId,
} from "../api/client";

export type WorkMode = "relay" | "api";
export type ShadingMode = "shaded" | "wireframe" | "normals";

export interface ReferenceImageSlot {
  view: "front" | "side" | "top";
  dataUrl: string;
  name: string;
}

export interface MaterialOverride {
  color?: string;
  roughness?: number;
  metallic?: number;
}

const EMPTY_STATS: MeshStats = {
  objects: 0,
  vertices: 0,
  edges: 0,
  faces: 0,
  triangles: 0,
  materials: 0,
  dimensions: [0, 0, 0],
};

interface StudioState {
  // Settings & drawers
  locale: Locale;
  settings: SettingsData | null;
  settingsOpen: boolean;
  historyOpen: boolean;
  inspectorOpen: boolean;
  codeDrawerOpen: boolean;
  renderModalOpen: boolean;

  // Input controls
  mode: WorkMode;
  prompt: string;
  style: StyleId;
  detail: DetailLevel;
  scaleMeters: number;
  colorNotes: string;
  referenceImages: ReferenceImageSlot[];
  visualCritique: boolean;

  // Relay workflow
  composedPrompt: string;
  pastedOutput: string;

  // Refine workflow
  refineMode: boolean;
  refineInstruction: string;

  // Active model / scene
  projectId: string | null;
  title: string;
  code: string;
  glbUrl: string | null;
  thumbUrl: string | null;
  params: ParamSpec[];
  stats: MeshStats;
  durationMs: number;
  logs: string;
  error: string | null;
  fixPrompt: string | null;

  // Live Outliner & Material Tweaks (client-side Three.js)
  hiddenObjects: Record<string, boolean>;
  materialOverrides: Record<string, MaterialOverride>;
  selectedObject: string | null;

  // Studio renders
  studioRenders: { name: string; url: string }[];
  isRenderingViews: boolean;

  // Viewport controls
  shading: ShadingMode;
  showGrid: boolean;
  autoRotate: boolean;
  lightPreset: "studio" | "city" | "warehouse" | "sunset";

  // Async flags
  isComposing: boolean;
  isBuilding: boolean;
  isGenerating: boolean;
  projects: ProjectSummary[];
  samples: SampleModel[];

  // Actions
  setLocale: (locale: Locale) => void;
  init: () => Promise<void>;
  refreshProjects: () => Promise<void>;
  setField: <K extends keyof StudioState>(key: K, value: StudioState[K]) => void;
  setReferenceImage: (view: "front" | "side" | "top", dataUrl: string, name: string) => void;
  removeReferenceImage: (view: "front" | "side" | "top") => void;
  toggleObjectVisibility: (name: string) => void;
  setMaterialOverride: (objName: string, patch: MaterialOverride) => void;
  composePrompt: () => Promise<void>;
  buildFromRaw: (raw: string, reuseProjectId?: boolean) => Promise<void>;
  applyParams: (overrides: Record<string, number | string>) => Promise<void>;
  runSample: (sample: SampleModel) => Promise<void>;
  generateDirect: () => Promise<void>;
  renderStudioViews: () => Promise<void>;
  importBundleText: (jsonText: string) => Promise<void>;
  loadProject: (id: string) => Promise<void>;
  removeProject: (id: string) => Promise<void>;
  saveSettings: (updates: Record<string, unknown>) => Promise<void>;
  applyBuildResult: (res: BuildResponse) => void;
}

export const useStudioStore = create<StudioState>((set, get) => ({
  locale: detectInitialLocale(),
  settings: null,
  settingsOpen: false,
  historyOpen: false,
  inspectorOpen: false,
  codeDrawerOpen: false,
  renderModalOpen: false,

  mode: "relay",
  prompt: "",
  style: "stylized",
  detail: "standard",
  scaleMeters: 1.0,
  colorNotes: "",
  referenceImages: [],
  visualCritique: false,

  composedPrompt: "",
  pastedOutput: "",

  refineMode: false,
  refineInstruction: "",

  projectId: null,
  title: "",
  code: "",
  glbUrl: null,
  thumbUrl: null,
  params: [],
  stats: EMPTY_STATS,
  durationMs: 0,
  logs: "",
  error: null,
  fixPrompt: null,

  hiddenObjects: {},
  materialOverrides: {},
  selectedObject: null,

  studioRenders: [],
  isRenderingViews: false,

  shading: "shaded",
  showGrid: true,
  autoRotate: false,
  lightPreset: "studio",

  isComposing: false,
  isBuilding: false,
  isGenerating: false,
  projects: [],
  samples: [],

  setLocale: (locale) => {
    try {
      localStorage.setItem("polydeck_locale", locale);
    } catch {
      // ignore
    }
    set({ locale });
  },

  setField: (key, value) => set({ [key]: value } as Partial<StudioState>),

  setReferenceImage: (view, dataUrl, name) =>
    set((s) => ({
      referenceImages: [
        ...s.referenceImages.filter((r) => r.view !== view),
        { view, dataUrl, name },
      ],
    })),

  removeReferenceImage: (view) =>
    set((s) => ({
      referenceImages: s.referenceImages.filter((r) => r.view !== view),
    })),

  toggleObjectVisibility: (name) =>
    set((s) => ({
      hiddenObjects: { ...s.hiddenObjects, [name]: !s.hiddenObjects[name] },
    })),

  setMaterialOverride: (objName, patch) =>
    set((s) => ({
      materialOverrides: {
        ...s.materialOverrides,
        [objName]: { ...(s.materialOverrides[objName] || {}), ...patch },
      },
    })),

  init: async () => {
    try {
      const [settings, projects, samples] = await Promise.all([
        api.getSettings(),
        api.listProjects(),
        api.listSamples(),
      ]);
      set({ settings, projects, samples });
    } catch (err) {
      set({ error: err instanceof Error ? err.message : "Failed to connect to backend." });
    }
  },

  refreshProjects: async () => {
    try {
      const projects = await api.listProjects();
      set({ projects });
    } catch {
      // ignore
    }
  },

  applyBuildResult: (res) => {
    const hasParams = Boolean(res.params && res.params.length > 0);
    set({
      projectId: res.project_id,
      title: res.title,
      code: res.code,
      glbUrl: res.glb_url,
      thumbUrl: res.thumb_url || null,
      params: res.params || [],
      stats: res.stats || EMPTY_STATS,
      durationMs: res.duration_ms,
      logs: res.logs,
      error: res.error,
      fixPrompt: res.fix_prompt,
      hiddenObjects: {},
      materialOverrides: {},
      selectedObject: null,
      studioRenders: [],
      codeDrawerOpen: res.ok ? get().codeDrawerOpen : true,
      inspectorOpen: res.ok && hasParams ? true : get().inspectorOpen,
    });
  },

  composePrompt: async () => {
    const s = get();
    if (!s.prompt.trim()) return;
    set({ isComposing: true, error: null });
    try {
      const res = await api.composePrompt({
        prompt: s.prompt,
        style: s.style,
        detail: s.detail,
        scale_meters: s.scaleMeters,
        color_notes: s.colorNotes,
        has_reference_image: s.referenceImages.length > 0,
        reference_image_count: s.referenceImages.length,
        base_code: s.refineMode && s.code ? s.code : null,
        refine_instruction: s.refineMode && s.refineInstruction.trim() ? s.refineInstruction : null,
      });
      set({ composedPrompt: res.composed_prompt });
    } catch (err) {
      set({ error: err instanceof Error ? err.message : "Failed to compose prompt." });
    } finally {
      set({ isComposing: false });
    }
  },

  buildFromRaw: async (raw, reuseProjectId = false) => {
    const s = get();
    if (!raw.trim()) return;
    set({ isBuilding: true, error: null, fixPrompt: null });
    try {
      const res = await api.buildCode({
        raw_output: raw,
        prompt: s.prompt,
        style: s.style,
        detail: s.detail,
        title: s.title || undefined,
        project_id: reuseProjectId ? s.projectId : null,
      });
      get().applyBuildResult(res);
      await get().refreshProjects();
    } catch (err) {
      set({ error: err instanceof Error ? err.message : "Build request failed." });
    } finally {
      set({ isBuilding: false });
    }
  },

  applyParams: async (overrides) => {
    const s = get();
    if (!s.code.trim()) return;
    set({ isBuilding: true, error: null });
    try {
      const res = await api.applyParams({
        code: s.code,
        overrides,
        prompt: s.prompt,
        style: s.style,
        detail: s.detail,
        title: s.title || undefined,
        project_id: s.projectId,
      });
      get().applyBuildResult(res);
      await get().refreshProjects();
    } catch (err) {
      set({ error: err instanceof Error ? err.message : "Failed to apply parameters." });
    } finally {
      set({ isBuilding: false });
    }
  },

  runSample: async (sample) => {
    set({
      prompt: sample.prompt,
      style: sample.style,
      detail: sample.detail,
      title: sample.title,
      pastedOutput: sample.code,
      refineMode: false,
      refineInstruction: "",
    });
    await get().buildFromRaw(sample.code, false);
  },

  generateDirect: async () => {
    const s = get();
    if (!s.prompt.trim()) return;
    set({ isGenerating: true, error: null, fixPrompt: null });
    try {
      const res = await api.generateDirect({
        prompt: s.prompt,
        style: s.style,
        detail: s.detail,
        scale_meters: s.scaleMeters,
        color_notes: s.colorNotes,
        image_data_urls: s.referenceImages.map((r) => r.dataUrl),
        visual_critique: s.visualCritique,
        base_code: s.refineMode && s.code ? s.code : null,
        refine_instruction: s.refineMode && s.refineInstruction.trim() ? s.refineInstruction : null,
      });
      get().applyBuildResult(res);
      await get().refreshProjects();
    } catch (err) {
      set({ error: err instanceof Error ? err.message : "Generation failed." });
    } finally {
      set({ isGenerating: false });
    }
  },

  renderStudioViews: async () => {
    const pid = get().projectId;
    if (!pid) return;
    set({ renderModalOpen: true, isRenderingViews: true, error: null });
    try {
      const res = await api.renderStudioViews(pid);
      set({ studioRenders: res.views });
    } catch (err) {
      set({ error: err instanceof Error ? err.message : "Studio render failed." });
    } finally {
      set({ isRenderingViews: false });
    }
  },

  importBundleText: async (jsonText) => {
    const trimmed = jsonText.trim();
    // Also allow importing a raw .py scene script directly
    if (trimmed.includes("def build_scene")) {
      set({
        title: "Imported Script",
        pastedOutput: trimmed,
        refineMode: false,
      });
      await get().buildFromRaw(trimmed, false);
      return;
    }
    try {
      const bundle = JSON.parse(trimmed);
      if (!bundle || typeof bundle.code !== "string") {
        throw new Error("Invalid .polydeck.json bundle: missing scene code.");
      }
      set({
        title: bundle.title || "Imported Model",
        prompt: bundle.prompt || "",
        style: bundle.style || "stylized",
        detail: bundle.detail || "standard",
        pastedOutput: bundle.code,
        refineMode: false,
      });
      await get().buildFromRaw(bundle.code, false);
    } catch (err) {
      set({
        error:
          err instanceof SyntaxError
            ? "Selected file is not valid .polydeck.json (or a Python build_scene script)."
            : err instanceof Error
              ? err.message
              : "Failed to import bundle.",
      });
    }
  },

  loadProject: async (id) => {
    try {
      const detail = await api.getProject(id);
      set({
        projectId: detail.id,
        title: detail.title,
        prompt: detail.prompt,
        style: detail.style,
        detail: detail.detail,
        code: detail.code,
        pastedOutput: detail.code,
        glbUrl: detail.glb_url ? `${detail.glb_url}?t=${Date.now()}` : null,
        thumbUrl: detail.thumb_url ? `${detail.thumb_url}?t=${Date.now()}` : null,
        params: detail.params || [],
        stats: detail.stats || EMPTY_STATS,
        durationMs: detail.duration_ms,
        logs: detail.logs,
        error: detail.error,
        fixPrompt: null,
        hiddenObjects: {},
        materialOverrides: {},
        selectedObject: null,
        studioRenders: [],
        historyOpen: false,
      });
    } catch (err) {
      set({ error: err instanceof Error ? err.message : "Failed to load project." });
    }
  },

  removeProject: async (id) => {
    try {
      await api.deleteProject(id);
      if (get().projectId === id) {
        set({
          projectId: null,
          glbUrl: null,
          thumbUrl: null,
          code: "",
          params: [],
          stats: EMPTY_STATS,
          title: "",
        });
      }
      await get().refreshProjects();
    } catch {
      // ignore
    }
  },

  saveSettings: async (updates) => {
    const updated = await api.updateSettings(updates);
    set({ settings: updated });
  },
}));
