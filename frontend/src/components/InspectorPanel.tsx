import React, { useEffect, useState } from "react";
import {
  Eye,
  EyeOff,
  Sliders,
  Layers,
  ShieldCheck,
  AlertCircle,
  X,
  Play,
  Loader2,
  RotateCcw,
} from "lucide-react";
import { useT } from "../i18n";
import { useStudioStore } from "../store/useStudioStore";

export const InspectorPanel: React.FC = () => {
  const {
    inspectorOpen,
    stats,
    params,
    hiddenObjects,
    materialOverrides,
    selectedObject,
    isBuilding,
    setField,
    toggleObjectVisibility,
    setMaterialOverride,
    applyParams,
  } = useStudioStore();

  const t = useT();
  const [tab, setTab] = useState<"outliner" | "params" | "health">("outliner");
  const [draftParams, setDraftParams] = useState<Record<string, number | string>>({});

  useEffect(() => {
    const next: Record<string, number | string> = {};
    params.forEach((p) => {
      next[p.name] = p.value;
    });
    setDraftParams(next);
  }, [params]);

  if (!inspectorOpen) return null;

  const outliner = stats.outliner || [];
  const health = stats.health;
  const activeOverride = selectedObject ? materialOverrides[selectedObject] || {} : {};

  return (
    <aside className="w-72 shrink-0 bg-[#141417] border-l border-[#27272c] flex flex-col overflow-hidden">
      {/* Header + Tabs */}
      <div className="h-10 px-2.5 border-b border-[#242429] flex items-center justify-between shrink-0">
        <div className="flex items-center gap-0.5">
          <button
            onClick={() => setTab("outliner")}
            className={`px-2 py-1 rounded text-[11px] font-medium flex items-center gap-1 transition-colors ${
              tab === "outliner" ? "bg-[#222228] text-white" : "text-zinc-400 hover:text-zinc-200"
            }`}
          >
            <Layers className="w-3 h-3" />
            <span>{t("inspector.tab.scene")}</span>
          </button>
          <button
            onClick={() => setTab("params")}
            className={`px-2 py-1 rounded text-[11px] font-medium flex items-center gap-1 transition-colors ${
              tab === "params" ? "bg-[#222228] text-white" : "text-zinc-400 hover:text-zinc-200"
            }`}
          >
            <Sliders className="w-3 h-3" />
            <span>{t("inspector.tab.params")}</span>
            {params.length > 0 && (
              <span className="text-[10px] font-mono text-[#e57c3a]">{params.length}</span>
            )}
          </button>
          <button
            onClick={() => setTab("health")}
            className={`px-2 py-1 rounded text-[11px] font-medium flex items-center gap-1 transition-colors ${
              tab === "health" ? "bg-[#222228] text-white" : "text-zinc-400 hover:text-zinc-200"
            }`}
          >
            <ShieldCheck className="w-3 h-3" />
            <span>{t("inspector.tab.health")}</span>
          </button>
        </div>

        <button
          onClick={() => setField("inspectorOpen", false)}
          className="p-1 text-zinc-400 hover:text-zinc-100 rounded hover:bg-[#1f1f26]"
        >
          <X className="w-3.5 h-3.5" />
        </button>
      </div>

      {/* Body */}
      <div className="flex-1 overflow-y-auto p-2.5">
        {tab === "outliner" && (
          <div className="space-y-3">
            {outliner.length === 0 ? (
              <p className="text-xs text-zinc-500 text-center py-8">
                {t("inspector.scene.empty")}
              </p>
            ) : (
              <>
                <div className="space-y-1">
                  {outliner.map((item) => {
                    const hidden = Boolean(hiddenObjects[item.name]);
                    const selected = selectedObject === item.name;
                    return (
                      <div
                        key={item.name}
                        onClick={() => setField("selectedObject", selected ? null : item.name)}
                        className={`px-2 py-1.5 rounded border text-xs flex items-center justify-between gap-2 cursor-pointer transition-colors ${
                          selected
                            ? "bg-[#202028] border-[#e57c3a]/60 text-white"
                            : "bg-[#0e0e10] border-[#222228] text-zinc-300 hover:border-[#32323c]"
                        }`}
                      >
                        <div className="min-w-0">
                          <div className={`truncate font-mono text-[11px] ${hidden ? "line-through text-zinc-600" : ""}`}>
                            {item.name}
                          </div>
                          <div className="text-[10px] text-zinc-500 truncate">
                            {item.material || t("inspector.scene.noMaterial")} ·{" "}
                            {t("inspector.scene.tris", { count: item.triangles })}
                          </div>
                        </div>
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            toggleObjectVisibility(item.name);
                          }}
                          className="p-1 text-zinc-400 hover:text-zinc-100 shrink-0"
                        >
                          {hidden ? <EyeOff className="w-3.5 h-3.5 text-zinc-600" /> : <Eye className="w-3.5 h-3.5" />}
                        </button>
                      </div>
                    );
                  })}
                </div>

                {/* Live Material Override for Selected Object */}
                {selectedObject && (
                  <div className="rounded-md bg-[#0e0e10] border border-[#2a2a33] p-2.5 space-y-2.5">
                    <div className="flex items-center justify-between">
                      <span className="text-[11px] font-mono text-zinc-200 truncate">
                        {selectedObject}
                      </span>
                      <button
                        onClick={() => {
                          const next = { ...materialOverrides };
                          delete next[selectedObject];
                          setField("materialOverrides", next);
                        }}
                        className="text-[10px] text-zinc-500 hover:text-zinc-200 flex items-center gap-0.5"
                      >
                        <RotateCcw className="w-2.5 h-2.5" /> {t("inspector.scene.reset")}
                      </button>
                    </div>

                    <div className="flex items-center justify-between">
                      <label className="text-[11px] text-zinc-400">{t("inspector.scene.baseColor")}</label>
                      <input
                        type="color"
                        value={activeOverride.color || "#cccccc"}
                        onChange={(e) =>
                          setMaterialOverride(selectedObject, { color: e.target.value })
                        }
                        className="w-8 h-6 rounded bg-transparent border border-[#2c2c34] cursor-pointer"
                      />
                    </div>

                    <div>
                      <div className="flex justify-between text-[11px] text-zinc-400 mb-1">
                        <span>{t("inspector.scene.roughness")}</span>
                        <span className="font-mono">
                          {(activeOverride.roughness ?? 0.45).toFixed(2)}
                        </span>
                      </div>
                      <input
                        type="range"
                        min={0}
                        max={1}
                        step={0.02}
                        value={activeOverride.roughness ?? 0.45}
                        onChange={(e) =>
                          setMaterialOverride(selectedObject, {
                            roughness: parseFloat(e.target.value),
                          })
                        }
                        className="w-full accent-[#e57c3a]"
                      />
                    </div>

                    <div>
                      <div className="flex justify-between text-[11px] text-zinc-400 mb-1">
                        <span>{t("inspector.scene.metallic")}</span>
                        <span className="font-mono">
                          {(activeOverride.metallic ?? 0.0).toFixed(2)}
                        </span>
                      </div>
                      <input
                        type="range"
                        min={0}
                        max={1}
                        step={0.02}
                        value={activeOverride.metallic ?? 0.0}
                        onChange={(e) =>
                          setMaterialOverride(selectedObject, {
                            metallic: parseFloat(e.target.value),
                          })
                        }
                        className="w-full accent-[#e57c3a]"
                      />
                    </div>
                  </div>
                )}
              </>
            )}
          </div>
        )}

        {tab === "params" && (
          <div className="space-y-3">
            {params.length === 0 ? (
              <div className="text-xs text-zinc-500 py-6 px-2 space-y-2">
                <p>{t("inspector.params.empty")}</p>
                <p className="font-mono text-[10px] text-zinc-400 bg-[#0e0e10] p-2 rounded border border-[#242429]">
                  # @param height 0.6 0.2 1.5{"\n"}height = 0.6
                </p>
              </div>
            ) : (
              <>
                {params.map((p) => {
                  const val = draftParams[p.name] ?? p.value;
                  return (
                    <div key={p.name} className="space-y-1">
                      <div className="flex items-center justify-between text-[11px]">
                        <span className="font-mono text-zinc-300">{p.name}</span>
                        <span className="font-mono text-zinc-400">{String(val)}</span>
                      </div>
                      {p.type === "color" ? (
                        <input
                          type="color"
                          value={String(val)}
                          onChange={(e) =>
                            setDraftParams((prev) => ({ ...prev, [p.name]: e.target.value }))
                          }
                          className="w-full h-7 rounded bg-[#0e0e10] border border-[#2c2c34]"
                        />
                      ) : (
                        <input
                          type="range"
                          min={p.min ?? 0}
                          max={p.max ?? 2}
                          step={p.step ?? 0.01}
                          value={Number(val)}
                          onChange={(e) =>
                            setDraftParams((prev) => ({
                              ...prev,
                              [p.name]:
                                p.type === "int"
                                  ? parseInt(e.target.value, 10)
                                  : parseFloat(e.target.value),
                            }))
                          }
                          className="w-full accent-[#e57c3a]"
                        />
                      )}
                    </div>
                  );
                })}

                <button
                  onClick={() => applyParams(draftParams)}
                  disabled={isBuilding}
                  className="w-full h-8 rounded text-xs font-semibold bg-[#e57c3a] hover:bg-[#ed8a4b] text-zinc-950 disabled:opacity-40 flex items-center justify-center gap-1.5 transition-colors"
                >
                  {isBuilding ? (
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  ) : (
                    <Play className="w-3 h-3 fill-current" />
                  )}
                  <span>{t("inspector.params.apply")}</span>
                </button>
              </>
            )}
          </div>
        )}

        {tab === "health" && (
          <div className="space-y-2.5">
            {!health ? (
              <p className="text-xs text-zinc-500 text-center py-8">
                {t("inspector.health.empty")}
              </p>
            ) : (
              <>
                <div className="grid grid-cols-2 gap-2">
                  <div
                    className={`rounded p-2 border ${
                      health.print_ready
                        ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-300"
                        : "bg-amber-500/10 border-amber-500/30 text-amber-300"
                    }`}
                  >
                    <div className="text-[10px] uppercase tracking-wider opacity-80">
                      {t("inspector.health.printLabel")}
                    </div>
                    <div className="text-xs font-medium mt-0.5 flex items-center gap-1">
                      {health.print_ready ? (
                        <ShieldCheck className="w-3.5 h-3.5" />
                      ) : (
                        <AlertCircle className="w-3.5 h-3.5" />
                      )}
                      {health.print_ready ? t("inspector.health.watertight") : t("inspector.health.checkMesh")}
                    </div>
                  </div>

                  <div
                    className={`rounded p-2 border ${
                      health.game_ready
                        ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-300"
                        : "bg-amber-500/10 border-amber-500/30 text-amber-300"
                    }`}
                  >
                    <div className="text-[10px] uppercase tracking-wider opacity-80">
                      {t("inspector.health.gameLabel")}
                    </div>
                    <div className="text-xs font-medium mt-0.5 flex items-center gap-1">
                      <ShieldCheck className="w-3.5 h-3.5" />
                      {health.game_ready ? t("inspector.health.optimized") : t("inspector.health.highPoly")}
                    </div>
                  </div>
                </div>

                <div className="rounded bg-[#0e0e10] border border-[#242429] divide-y divide-[#1e1e24] text-xs font-mono">
                  <div className="px-2.5 py-1.5 flex justify-between">
                    <span className="text-zinc-400">{t("inspector.health.triangles")}</span>
                    <span className="text-zinc-200">{(stats.triangles || 0).toLocaleString()}</span>
                  </div>
                  <div className="px-2.5 py-1.5 flex justify-between">
                    <span className="text-zinc-400">{t("inspector.health.manifold")}</span>
                    <span className={health.is_manifold ? "text-emerald-400" : "text-amber-400"}>
                      {health.is_manifold ? t("inspector.health.yes") : t("inspector.health.no")}
                    </span>
                  </div>
                  <div className="px-2.5 py-1.5 flex justify-between">
                    <span className="text-zinc-400">{t("inspector.health.nonManifold")}</span>
                    <span className="text-zinc-200">{health.non_manifold_edges}</span>
                  </div>
                  <div className="px-2.5 py-1.5 flex justify-between">
                    <span className="text-zinc-400">{t("inspector.health.looseVerts")}</span>
                    <span className="text-zinc-200">{health.loose_verts}</span>
                  </div>
                  <div className="px-2.5 py-1.5 flex justify-between">
                    <span className="text-zinc-400">{t("inspector.health.zeroFaces")}</span>
                    <span className="text-zinc-200">{health.degenerate_faces}</span>
                  </div>
                </div>
              </>
            )}
          </div>
        )}
      </div>
    </aside>
  );
};
