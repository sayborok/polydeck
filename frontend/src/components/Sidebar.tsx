import React, { useRef, useState } from "react";
import {
  Check,
  Copy,
  ImagePlus,
  Loader2,
  Play,
  Send,
  Wrench,
  X,
  AlertTriangle,
  SlidersHorizontal,
} from "lucide-react";
import { DetailLevel, StyleId } from "../api/client";
import { useT } from "../i18n";
import { useStudioStore } from "../store/useStudioStore";

const FALLBACK_STYLES: { id: StyleId; label: string }[] = [
  { id: "low_poly", label: "Low-Poly" },
  { id: "stylized", label: "Stylized" },
  { id: "realistic_pbr", label: "Realistic PBR" },
  { id: "hard_surface", label: "Hard-Surface" },
  { id: "architectural", label: "Architectural" },
  { id: "voxel", label: "Voxel" },
  { id: "sculpt_clay", label: "Clay / Sculpt" },
];

export const Sidebar: React.FC = () => {
  const {
    settings,
    mode,
    prompt,
    style,
    detail,
    scaleMeters,
    colorNotes,
    referenceImages,
    visualCritique,
    composedPrompt,
    pastedOutput,
    refineMode,
    refineInstruction,
    code,
    error,
    fixPrompt,
    isComposing,
    isBuilding,
    isGenerating,
    setField,
    setReferenceImage,
    removeReferenceImage,
    composePrompt,
    buildFromRaw,
    generateDirect,
  } = useStudioStore();

  const t = useT();
  const [copiedPrompt, setCopiedPrompt] = useState(false);
  const [copiedFix, setCopiedFix] = useState(false);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [activeImageSlot, setActiveImageSlot] = useState<"front" | "side" | "top">("front");
  const fileInputRef = useRef<HTMLInputElement>(null);

  const styles = settings?.styles?.length ? settings.styles : FALLBACK_STYLES;

  const handleImageFile = (file: File | undefined) => {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      if (typeof reader.result === "string") {
        setReferenceImage(activeImageSlot, reader.result, file.name);
      }
    };
    reader.readAsDataURL(file);
  };

  const copyText = async (text: string, which: "prompt" | "fix") => {
    await navigator.clipboard.writeText(text);
    if (which === "prompt") {
      setCopiedPrompt(true);
      setTimeout(() => setCopiedPrompt(false), 1800);
    } else {
      setCopiedFix(true);
      setTimeout(() => setCopiedFix(false), 1800);
    }
  };

  const activeProvider = settings?.provider || "gemini";
  const activeModel = settings?.model || "";
  const hasApiKey =
    activeProvider === "ollama" || Boolean(settings?.configured_keys?.[activeProvider]);

  return (
    <aside className="w-full h-[42vh] lg:h-auto lg:w-[360px] shrink-0 bg-[#141417] border-t lg:border-t-0 lg:border-r border-[#27272c] flex flex-col overflow-hidden">
      {/* Mode Switcher */}
      <div className="p-3 border-b border-[#27272c]">
        <div className="grid grid-cols-2 bg-[#0e0e10] p-0.5 rounded-md border border-[#242429]">
          <button
            onClick={() => setField("mode", "relay")}
            className={`py-1.5 rounded text-xs font-medium transition-colors ${
              mode === "relay"
                ? "bg-[#222228] text-white shadow-sm"
                : "text-zinc-400 hover:text-zinc-200"
            }`}
          >
            {t("sidebar.mode.relay")}
          </button>
          <button
            onClick={() => setField("mode", "api")}
            className={`py-1.5 rounded text-xs font-medium transition-colors ${
              mode === "api"
                ? "bg-[#222228] text-white shadow-sm"
                : "text-zinc-400 hover:text-zinc-200"
            }`}
          >
            {t("sidebar.mode.api")}
          </button>
        </div>
      </div>

      {/* Scrollable Controls */}
      <div className="flex-1 overflow-y-auto p-3 space-y-4">
        {/* Refine Existing Model Toggle */}
        {code && (
          <div className="rounded-md bg-[#1a1a1f] border border-[#2a2a32] p-2.5">
            <label className="flex items-center justify-between cursor-pointer">
              <span className="text-xs font-medium text-zinc-200 flex items-center gap-1.5">
                <Wrench className="w-3.5 h-3.5 text-[#e57c3a]" />
                {t("sidebar.refine.toggle")}
              </span>
              <input
                type="checkbox"
                checked={refineMode}
                onChange={(e) => setField("refineMode", e.target.checked)}
                className="accent-[#e57c3a]"
              />
            </label>
            {refineMode && (
              <textarea
                value={refineInstruction}
                onChange={(e) => setField("refineInstruction", e.target.value)}
                rows={2}
                placeholder={t("sidebar.refine.placeholder")}
                className="mt-2 w-full bg-[#111114] border border-[#2c2c34] rounded px-2.5 py-1.5 text-xs text-zinc-100 placeholder:text-zinc-500 focus:outline-none focus:border-[#e57c3a] resize-none"
              />
            )}
          </div>
        )}

        {/* Model Description */}
        <div>
          <label className="block text-[11px] font-medium uppercase tracking-wider text-zinc-400 mb-1.5">
            {t("sidebar.description.label")}
          </label>
          <textarea
            value={prompt}
            onChange={(e) => setField("prompt", e.target.value)}
            rows={3}
            placeholder={t("sidebar.description.placeholder")}
            className="w-full bg-[#0e0e10] border border-[#27272c] rounded-md px-2.5 py-2 text-xs text-zinc-100 placeholder:text-zinc-500 focus:outline-none focus:border-[#e57c3a] resize-none leading-relaxed"
          />
        </div>

        {/* Multi-View Reference Images */}
        <div>
          <div className="flex items-center justify-between mb-1.5">
            <label className="text-[11px] font-medium uppercase tracking-wider text-zinc-400">
              {t("sidebar.refViews.label")}
            </label>
            {referenceImages.length > 0 && (
              <span className="text-[10px] font-mono text-zinc-500">
                {t("sidebar.refViews.attached", { count: referenceImages.length })}
              </span>
            )}
          </div>

          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            className="hidden"
            onChange={(e) => {
              handleImageFile(e.target.files?.[0]);
              e.target.value = "";
            }}
          />

          <div className="grid grid-cols-3 gap-1.5">
            {(["front", "side", "top"] as const).map((view) => {
              const slot = referenceImages.find((r) => r.view === view);
              const viewLabel = t(`sidebar.refViews.${view}`);
              return slot ? (
                <div
                  key={view}
                  className="relative rounded-md overflow-hidden border border-[#2c2c34] bg-[#0e0e10] aspect-square group"
                >
                  <img
                    src={slot.dataUrl}
                    alt={viewLabel}
                    className="w-full h-full object-cover"
                  />
                  <span className="absolute bottom-1 left-1 px-1 py-0.5 rounded bg-black/75 text-[9px] font-mono uppercase text-zinc-200">
                    {viewLabel}
                  </span>
                  <button
                    onClick={() => removeReferenceImage(view)}
                    className="absolute top-1 right-1 p-0.5 rounded bg-black/75 text-zinc-300 hover:text-white opacity-0 group-hover:opacity-100 transition-opacity"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </div>
              ) : (
                <button
                  key={view}
                  onClick={() => {
                    setActiveImageSlot(view);
                    fileInputRef.current?.click();
                  }}
                  className="aspect-square rounded-md border border-dashed border-[#2f2f38] hover:border-[#464654] bg-[#0e0e10]/60 text-[11px] text-zinc-500 hover:text-zinc-200 flex flex-col items-center justify-center gap-1 transition-colors"
                >
                  <ImagePlus className="w-3.5 h-3.5" />
                  <span className="text-[10px]">{viewLabel}</span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Style Selector */}
        <div>
          <label className="block text-[11px] font-medium uppercase tracking-wider text-zinc-400 mb-1.5">
            {t("sidebar.style.label")}
          </label>
          <div className="grid grid-cols-2 gap-1.5">
            {styles.map((s) => (
              <button
                key={s.id}
                onClick={() => setField("style", s.id)}
                className={`px-2.5 py-1.5 rounded text-left text-xs border transition-colors ${
                  style === s.id
                    ? "bg-[#e57c3a]/15 border-[#e57c3a]/60 text-white"
                    : "bg-[#0e0e10] border-[#242429] text-zinc-400 hover:text-zinc-200 hover:border-[#34343c]"
                }`}
              >
                {s.label}
              </button>
            ))}
          </div>
        </div>

        {/* Detail & Scale */}
        <div>
          <button
            onClick={() => setShowAdvanced((v) => !v)}
            className="flex items-center gap-1.5 text-[11px] font-medium uppercase tracking-wider text-zinc-400 hover:text-zinc-200"
          >
            <SlidersHorizontal className="w-3 h-3" />
            <span>{t("sidebar.advanced.toggle")}</span>
          </button>

          {showAdvanced && (
            <div className="mt-2.5 space-y-3 pl-1">
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="block text-[11px] text-zinc-400 mb-1">
                    {t("sidebar.detail.label")}
                  </label>
                  <select
                    value={detail}
                    onChange={(e) => setField("detail", e.target.value as DetailLevel)}
                    className="w-full h-8 bg-[#0e0e10] border border-[#27272c] rounded px-2 text-xs text-zinc-200 focus:outline-none focus:border-[#e57c3a]"
                  >
                    <option value="draft">{t("sidebar.detail.draft")}</option>
                    <option value="standard">{t("sidebar.detail.standard")}</option>
                    <option value="high">{t("sidebar.detail.high")}</option>
                  </select>
                </div>
                <div>
                  <label className="block text-[11px] text-zinc-400 mb-1">
                    {t("sidebar.scale.label")}
                  </label>
                  <input
                    type="number"
                    min={0.05}
                    max={100}
                    step={0.1}
                    value={scaleMeters}
                    onChange={(e) => setField("scaleMeters", parseFloat(e.target.value) || 1)}
                    className="w-full h-8 bg-[#0e0e10] border border-[#27272c] rounded px-2 text-xs font-mono text-zinc-200 focus:outline-none focus:border-[#e57c3a]"
                  />
                </div>
              </div>
              <div>
                <label className="block text-[11px] text-zinc-400 mb-1">
                  {t("sidebar.colorNotes.label")}
                </label>
                <input
                  type="text"
                  value={colorNotes}
                  onChange={(e) => setField("colorNotes", e.target.value)}
                  placeholder={t("sidebar.colorNotes.placeholder")}
                  className="w-full h-8 bg-[#0e0e10] border border-[#27272c] rounded px-2 text-xs text-zinc-200 placeholder:text-zinc-500 focus:outline-none focus:border-[#e57c3a]"
                />
              </div>
            </div>
          )}
        </div>

        {/* Divider */}
        <div className="border-t border-[#242429] pt-3">
          {mode === "relay" ? (
            <div className="space-y-3">
              {/* Step 1: Compose & Copy */}
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-medium uppercase tracking-wider text-zinc-400">
                  {t("sidebar.relay.step1")}
                </span>
                <button
                  onClick={composePrompt}
                  disabled={isComposing || !prompt.trim()}
                  className="h-7 px-2.5 rounded text-xs font-medium bg-[#1f1f26] hover:bg-[#2a2a33] border border-[#32323c] text-zinc-100 disabled:opacity-40 flex items-center gap-1.5 transition-colors"
                >
                  {isComposing && <Loader2 className="w-3 h-3 animate-spin" />}
                  {t("sidebar.relay.generateBtn")}
                </button>
              </div>

              {composedPrompt && (
                <div className="rounded-md bg-[#0e0e10] border border-[#2a2a32] overflow-hidden">
                  <div className="flex items-center justify-between px-2.5 py-1.5 bg-[#18181d] border-b border-[#242429]">
                    <span className="text-[11px] font-mono text-zinc-400">
                      {t("sidebar.relay.readyForChat")}
                    </span>
                    <button
                      onClick={() => copyText(composedPrompt, "prompt")}
                      className="text-[11px] font-medium text-[#e57c3a] hover:text-[#f09257] flex items-center gap-1"
                    >
                      {copiedPrompt ? (
                        <>
                          <Check className="w-3 h-3" /> {t("sidebar.relay.copied")}
                        </>
                      ) : (
                        <>
                          <Copy className="w-3 h-3" /> {t("sidebar.relay.copy")}
                        </>
                      )}
                    </button>
                  </div>
                  <pre className="p-2.5 text-[11px] font-mono text-zinc-400 max-h-28 overflow-y-auto whitespace-pre-wrap break-words">
                    {composedPrompt}
                  </pre>
                </div>
              )}

              {/* Step 2: Paste Output & Build */}
              <div>
                <label className="block text-[11px] font-medium uppercase tracking-wider text-zinc-400 mb-1.5">
                  {t("sidebar.relay.step2")}
                </label>
                <textarea
                  value={pastedOutput}
                  onChange={(e) => setField("pastedOutput", e.target.value)}
                  rows={5}
                  placeholder={t("sidebar.relay.pastePlaceholder")}
                  className="w-full bg-[#0e0e10] border border-[#27272c] rounded-md px-2.5 py-2 text-[11px] font-mono text-zinc-200 placeholder:text-zinc-600 focus:outline-none focus:border-[#e57c3a] resize-none"
                />
                <button
                  onClick={() => buildFromRaw(pastedOutput, false)}
                  disabled={isBuilding || !pastedOutput.trim()}
                  className="mt-2 w-full h-9 rounded-md text-xs font-semibold bg-[#e57c3a] hover:bg-[#ed8a4b] text-zinc-950 disabled:opacity-40 flex items-center justify-center gap-2 transition-colors"
                >
                  {isBuilding ? (
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  ) : (
                    <Play className="w-3.5 h-3.5 fill-current" />
                  )}
                  <span>{t("sidebar.relay.buildBtn")}</span>
                </button>
              </div>
            </div>
          ) : (
            <div className="space-y-3">
              <div className="rounded-md bg-[#0e0e10] border border-[#27272c] px-3 py-2 flex items-center justify-between">
                <div className="min-w-0">
                  <div className="text-[11px] text-zinc-400">{t("sidebar.api.activeProvider")}</div>
                  <div className="text-xs font-mono text-zinc-200 truncate">
                    {activeProvider} · {activeModel}
                  </div>
                </div>
                <button
                  onClick={() => setField("settingsOpen", true)}
                  className="text-[11px] text-[#e57c3a] hover:underline shrink-0 ml-2"
                >
                  {t("sidebar.api.configure")}
                </button>
              </div>

              <label className="flex items-center justify-between rounded-md bg-[#0e0e10] border border-[#242429] px-3 py-2 cursor-pointer">
                <div>
                  <div className="text-xs text-zinc-200">{t("sidebar.api.visualCritique")}</div>
                  <div className="text-[10px] text-zinc-500">
                    {t("sidebar.api.visualCritiqueDesc")}
                  </div>
                </div>
                <input
                  type="checkbox"
                  checked={visualCritique}
                  onChange={(e) => setField("visualCritique", e.target.checked)}
                  className="accent-[#e57c3a]"
                />
              </label>

              {!hasApiKey && (
                <p className="text-[11px] text-amber-400/90 bg-amber-500/10 border border-amber-500/20 rounded px-2.5 py-2">
                  {t("sidebar.api.noKeyWarning", { provider: activeProvider })}
                </p>
              )}

              <button
                onClick={generateDirect}
                disabled={isGenerating || !prompt.trim() || !hasApiKey}
                className="w-full h-9 rounded-md text-xs font-semibold bg-[#e57c3a] hover:bg-[#ed8a4b] text-zinc-950 disabled:opacity-40 flex items-center justify-center gap-2 transition-colors"
              >
                {isGenerating ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                ) : (
                  <Send className="w-3.5 h-3.5" />
                )}
                <span>{refineMode ? t("sidebar.api.refineBtn") : t("sidebar.api.generateBtn")}</span>
              </button>
            </div>
          )}
        </div>

        {/* Error Box with One-Click Copy Fix Prompt */}
        {error && (
          <div className="rounded-md bg-red-500/10 border border-red-500/30 p-2.5 space-y-2">
            <div className="flex items-start gap-2 text-xs text-red-300">
              <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-red-400" />
              <pre className="text-[11px] font-mono whitespace-pre-wrap break-words max-h-28 overflow-y-auto">
                {error}
              </pre>
            </div>
            {fixPrompt && (
              <button
                onClick={() => copyText(fixPrompt, "fix")}
                className="w-full h-7 rounded bg-red-500/20 hover:bg-red-500/30 text-red-200 text-[11px] font-medium flex items-center justify-center gap-1.5 transition-colors"
              >
                {copiedFix ? (
                  <>
                    <Check className="w-3 h-3" /> {t("sidebar.error.fixCopied")}
                  </>
                ) : (
                  <>
                    <Copy className="w-3 h-3" /> {t("sidebar.error.copyFix")}
                  </>
                )}
              </button>
            )}
          </div>
        )}
      </div>
    </aside>
  );
};
