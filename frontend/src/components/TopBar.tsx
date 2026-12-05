import React, { useRef, useState } from "react";
import {
  Box,
  Camera,
  Code2,
  Download,
  ExternalLink,
  Globe,
  History,
  Settings,
  ChevronDown,
  Shapes,
  Sliders,
  Upload,
} from "lucide-react";
import { api, ExportFormat } from "../api/client";
import { LOCALES, useT } from "../i18n";
import { useStudioStore } from "../store/useStudioStore";

export const TopBar: React.FC = () => {
  const {
    locale,
    settings,
    samples,
    projectId,
    title,
    historyOpen,
    inspectorOpen,
    codeDrawerOpen,
    isBuilding,
    setLocale,
    setField,
    runSample,
    renderStudioViews,
    importBundleText,
  } = useStudioStore();

  const t = useT();
  const [exportOpen, setExportOpen] = useState(false);
  const [samplesOpen, setSamplesOpen] = useState(false);
  const [langOpen, setLangOpen] = useState(false);
  const [openingBlender, setOpeningBlender] = useState(false);
  const bundleInputRef = useRef<HTMLInputElement>(null);

  const blenderVersion = settings?.blender_version;

  const exportFormats: { fmt: ExportFormat; label: string }[] = [
    { fmt: "glb", label: t("topbar.export.glb") },
    { fmt: "blend", label: t("topbar.export.blend") },
    { fmt: "obj", label: t("topbar.export.obj") },
    { fmt: "fbx", label: t("topbar.export.fbx") },
    { fmt: "stl", label: t("topbar.export.stl") },
  ];

  const handleOpenBlender = async () => {
    if (!projectId) return;
    setOpeningBlender(true);
    try {
      await api.openInBlender(projectId);
    } catch (err) {
      setField("error", err instanceof Error ? err.message : "Could not open Blender.");
    } finally {
      setOpeningBlender(false);
    }
  };

  return (
    <header className="h-11 bg-[#141417] border-b border-[#27272c] px-3 flex items-center justify-between select-none shrink-0 z-20">
      {/* Left: Brand + Blender Status */}
      <div className="flex items-center gap-3 min-w-0">
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 rounded bg-[#e57c3a]/15 border border-[#e57c3a]/40 flex items-center justify-center">
            <Box className="w-3.5 h-3.5 text-[#e57c3a]" />
          </div>
          <span className="font-semibold text-sm tracking-tight text-zinc-100">
            Polydeck
          </span>
        </div>

        <div className="h-4 w-px bg-[#27272c]" />

        <button
          onClick={() => setField("settingsOpen", true)}
          className="hidden sm:flex items-center gap-1.5 text-xs font-mono px-2 py-1 rounded hover:bg-[#1b1b1f] transition-colors"
          title={settings?.detected_blender_path || t("topbar.settingsTitle")}
        >
          <span
            className={`w-1.5 h-1.5 rounded-full ${
              blenderVersion ? "bg-emerald-400" : "bg-amber-400"
            }`}
          />
          <span className="text-zinc-400">
            {blenderVersion ? `Blender ${blenderVersion}` : t("topbar.blenderNotFound")}
          </span>
        </button>

        {title && (
          <>
            <div className="h-4 w-px bg-[#27272c] hidden sm:block" />
            <span className="text-xs text-zinc-400 truncate max-w-[200px] hidden sm:block">
              {title}
            </span>
          </>
        )}
      </div>

      {/* Right: Actions */}
      <div className="flex items-center gap-1.5">
        <input
          ref={bundleInputRef}
          type="file"
          accept=".json,.polydeck.json,.py"
          className="hidden"
          onChange={async (e) => {
            const file = e.target.files?.[0];
            if (file) {
              const txt = await file.text();
              await importBundleText(txt);
            }
            e.target.value = "";
          }}
        />

        <button
          onClick={() => bundleInputRef.current?.click()}
          className="hidden md:flex h-7 px-2 rounded text-xs text-zinc-400 hover:text-zinc-200 hover:bg-[#1b1b1f] items-center gap-1 transition-colors"
          title={t("topbar.importTitle")}
        >
          <Upload className="w-3.5 h-3.5" />
          <span className="hidden xl:inline">{t("topbar.import")}</span>
        </button>

        {/* Built-in Samples Dropdown */}
        {samples.length > 0 && (
          <div className="relative">
            <button
              onClick={() => setSamplesOpen((v) => !v)}
              disabled={isBuilding}
              className="h-7 px-2.5 rounded text-xs font-medium bg-[#1b1b1f] hover:bg-[#24242a] border border-[#2c2c33] text-zinc-200 flex items-center gap-1.5 transition-colors disabled:opacity-50"
            >
              <Shapes className="w-3.5 h-3.5 text-zinc-400" />
              <span className="hidden sm:inline">{t("topbar.samples")}</span>
              <ChevronDown className="w-3 h-3 text-zinc-500" />
            </button>

            {samplesOpen && (
              <>
                <div className="fixed inset-0 z-30" onClick={() => setSamplesOpen(false)} />
                <div className="absolute right-0 mt-1 w-60 rounded-md bg-[#18181c] border border-[#2c2c33] shadow-xl py-1 z-40">
                  <div className="px-3 py-1 text-[10px] font-mono uppercase tracking-wider text-zinc-500">
                    {t("topbar.builtInModels", { count: samples.length })}
                  </div>
                  {samples.map((s) => (
                    <button
                      key={s.id}
                      onClick={() => {
                        setSamplesOpen(false);
                        runSample(s);
                      }}
                      className="w-full text-left px-3 py-1.5 hover:bg-[#24242b] transition-colors flex items-center justify-between gap-2"
                    >
                      <span className="text-xs text-zinc-200 truncate">{s.title}</span>
                      <span className="text-[10px] font-mono text-zinc-500 shrink-0">
                        {s.style}
                      </span>
                    </button>
                  ))}
                </div>
              </>
            )}
          </div>
        )}

        {projectId && (
          <>
            <div className="relative">
              <button
                onClick={() => setExportOpen((v) => !v)}
                className="h-7 px-2.5 rounded text-xs font-medium bg-[#1b1b1f] hover:bg-[#24242a] border border-[#2c2c33] text-zinc-200 flex items-center gap-1.5 whitespace-nowrap transition-colors"
              >
                <Download className="w-3.5 h-3.5 text-zinc-400" />
                <span className="hidden sm:inline">{t("topbar.export")}</span>
                <ChevronDown className="w-3 h-3 text-zinc-500" />
              </button>

              {exportOpen && (
                <>
                  <div className="fixed inset-0 z-30" onClick={() => setExportOpen(false)} />
                  <div className="absolute right-0 mt-1 w-52 rounded-md bg-[#18181c] border border-[#2c2c33] shadow-xl py-1 z-40">
                    {exportFormats.map(({ fmt, label }) => (
                      <a
                        key={fmt}
                        href={api.exportUrl(projectId, fmt)}
                        download
                        onClick={() => setExportOpen(false)}
                        className="block px-3 py-1.5 text-xs text-zinc-300 hover:bg-[#24242b] hover:text-white transition-colors"
                      >
                        {label}
                      </a>
                    ))}
                    <div className="my-1 border-t border-[#26262e]" />
                    <a
                      href={api.bundleUrl(projectId)}
                      download
                      onClick={() => setExportOpen(false)}
                      className="block px-3 py-1.5 text-xs text-[#e57c3a] hover:bg-[#24242b] transition-colors"
                    >
                      {t("topbar.export.bundle")}
                    </a>
                  </div>
                </>
              )}
            </div>

            <button
              onClick={renderStudioViews}
              className="hidden sm:flex h-7 px-2.5 rounded text-xs font-medium bg-[#1b1b1f] hover:bg-[#24242a] border border-[#2c2c33] text-zinc-200 items-center gap-1.5 transition-colors"
              title={t("topbar.rendersTitle")}
            >
              <Camera className="w-3.5 h-3.5 text-zinc-400" />
              <span className="hidden lg:inline">{t("topbar.renders")}</span>
            </button>

            <button
              onClick={handleOpenBlender}
              disabled={openingBlender}
              className="hidden sm:flex h-7 px-2.5 rounded text-xs font-medium bg-[#1b1b1f] hover:bg-[#24242a] border border-[#2c2c33] text-zinc-200 items-center gap-1.5 transition-colors disabled:opacity-50"
              title={t("topbar.openBlenderTitle")}
            >
              <ExternalLink className="w-3.5 h-3.5 text-[#e57c3a]" />
              <span className="hidden md:inline">{t("topbar.openBlender")}</span>
            </button>

            <div className="h-4 w-px bg-[#27272c] mx-0.5" />
          </>
        )}

        <button
          onClick={() => setField("inspectorOpen", !inspectorOpen)}
          className={`h-7 px-2.5 rounded text-xs font-medium border flex items-center gap-1.5 transition-colors ${
            inspectorOpen
              ? "bg-[#24242b] border-[#3a3a44] text-white"
              : "bg-transparent border-transparent text-zinc-400 hover:text-zinc-200 hover:bg-[#1b1b1f]"
          }`}
          title={t("topbar.inspectTitle")}
        >
          <Sliders className="w-3.5 h-3.5" />
          <span className="hidden sm:inline">{t("topbar.inspect")}</span>
        </button>

        <button
          onClick={() => setField("codeDrawerOpen", !codeDrawerOpen)}
          className={`h-7 px-2.5 rounded text-xs font-medium border flex items-center gap-1.5 transition-colors ${
            codeDrawerOpen
              ? "bg-[#24242b] border-[#3a3a44] text-white"
              : "bg-transparent border-transparent text-zinc-400 hover:text-zinc-200 hover:bg-[#1b1b1f]"
          }`}
          title={t("topbar.scriptTitle")}
        >
          <Code2 className="w-3.5 h-3.5" />
          <span className="hidden sm:inline">{t("topbar.script")}</span>
        </button>

        <button
          onClick={() => setField("historyOpen", !historyOpen)}
          className={`h-7 px-2.5 rounded text-xs font-medium border flex items-center gap-1.5 transition-colors ${
            historyOpen
              ? "bg-[#24242b] border-[#3a3a44] text-white"
              : "bg-transparent border-transparent text-zinc-400 hover:text-zinc-200 hover:bg-[#1b1b1f]"
          }`}
          title={t("topbar.historyTitle")}
        >
          <History className="w-3.5 h-3.5" />
          <span className="hidden sm:inline">{t("topbar.history")}</span>
        </button>

        {/* Language Switcher */}
        <div className="relative">
          <button
            onClick={() => setLangOpen((v) => !v)}
            className="h-7 px-2 rounded text-[11px] font-mono text-zinc-400 hover:text-zinc-100 hover:bg-[#1b1b1f] flex items-center gap-1 transition-colors"
            title={t("topbar.languageTitle")}
          >
            <Globe className="w-3.5 h-3.5" />
            <span>{locale.toUpperCase()}</span>
          </button>

          {langOpen && (
            <>
              <div className="fixed inset-0 z-30" onClick={() => setLangOpen(false)} />
              <div className="absolute right-0 mt-1 w-36 rounded-md bg-[#18181c] border border-[#2c2c33] shadow-xl py-1 z-40">
                {LOCALES.map((loc) => (
                  <button
                    key={loc.code}
                    onClick={() => {
                      setLocale(loc.code);
                      setLangOpen(false);
                    }}
                    className={`w-full text-left px-3 py-1.5 text-xs flex items-center justify-between transition-colors ${
                      locale === loc.code
                        ? "bg-[#24242c] text-white font-medium"
                        : "text-zinc-300 hover:bg-[#222229]"
                    }`}
                  >
                    <span>{loc.label}</span>
                    <span className="text-[10px] font-mono text-zinc-500">{loc.short}</span>
                  </button>
                ))}
              </div>
            </>
          )}
        </div>

        <button
          onClick={() => setField("settingsOpen", true)}
          className="h-7 w-7 rounded flex items-center justify-center text-zinc-400 hover:text-zinc-100 hover:bg-[#1b1b1f] transition-colors"
          title={t("topbar.settingsTitle")}
        >
          <Settings className="w-3.5 h-3.5" />
        </button>
      </div>
    </header>
  );
};
