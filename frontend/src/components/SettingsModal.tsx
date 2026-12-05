import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  X,
  Check,
  Loader2,
  Download,
  Cpu,
  KeyRound,
  Plug,
  RefreshCw,
  Eye,
  EyeOff,
  Trash2,
  Search,
  AlertTriangle,
  CheckCircle2,
} from "lucide-react";
import { api, ProviderId, ProviderModelItem } from "../api/client";
import { useT } from "../i18n";
import { useStudioStore } from "../store/useStudioStore";

const PROVIDERS: { id: ProviderId; name: string; sub: string; defaultModel: string }[] = [
  { id: "gemini", name: "Google Gemini", sub: "Multimodal + fast coding", defaultModel: "gemini-2.5-pro" },
  { id: "openai", name: "OpenAI", sub: "GPT-4.1 / o3 / o4-mini", defaultModel: "gpt-4.1" },
  { id: "anthropic", name: "Anthropic", sub: "Claude Sonnet / Opus", defaultModel: "claude-sonnet-4-20250514" },
  { id: "openrouter", name: "OpenRouter", sub: "Unified multi-provider gateway", defaultModel: "google/gemini-2.5-pro" },
  { id: "ollama", name: "Ollama (Local)", sub: "Zero-cloud local models", defaultModel: "qwen2.5-coder:14b" },
];

type SettingsTab = "providers" | "blender" | "livelink";

export const SettingsModal: React.FC = () => {
  const { settings, settingsOpen, setField, saveSettings } = useStudioStore();
  const t = useT();

  const [tab, setTab] = useState<SettingsTab>("providers");
  const [blenderPath, setBlenderPath] = useState("");
  const [provider, setProvider] = useState<ProviderId>("gemini");
  const [model, setModel] = useState("gemini-2.5-pro");
  const [apiKeyInput, setApiKeyInput] = useState("");
  const [showKey, setShowKey] = useState(false);
  const [ollamaUrl, setOllamaUrl] = useState("http://localhost:11434/v1");
  const [openaiUrl, setOpenaiUrl] = useState("https://api.openai.com/v1");
  const [maxRepairs, setMaxRepairs] = useState(2);
  const [timeoutSec, setTimeoutSec] = useState(120);

  // Live model discovery state
  const [models, setModels] = useState<ProviderModelItem[]>([]);
  const [modelFilter, setModelFilter] = useState("");
  const [loadingModels, setLoadingModels] = useState(false);
  const [modelsMeta, setModelsMeta] = useState<{ count: number; latency_ms: number } | null>(null);
  const [modelsError, setModelsError] = useState<string | null>(null);

  const [saving, setSaving] = useState(false);
  const [savedToast, setSavedToast] = useState(false);

  const loadModels = useCallback(
    async (targetProvider: ProviderId, keyOverride?: string, urlOverride?: string) => {
      setLoadingModels(true);
      setModelsError(null);
      try {
        const res = await api.fetchProviderModels({
          provider: targetProvider,
          api_key: keyOverride?.trim() || undefined,
          base_url: urlOverride?.trim() || undefined,
        });
        setModels(res.models);
        setModelsMeta({ count: res.count, latency_ms: res.latency_ms });
        if (res.models.length > 0) {
          setModel((prev) =>
            res.models.some((m) => m.id === prev) ? prev : res.models[0].id
          );
        }
      } catch (err) {
        setModels([]);
        setModelsMeta(null);
        setModelsError(err instanceof Error ? err.message : "Failed to fetch models.");
      } finally {
        setLoadingModels(false);
      }
    },
    []
  );

  useEffect(() => {
    if (settings && settingsOpen) {
      setBlenderPath(settings.blender_path || "");
      setProvider(settings.provider);
      setModel(settings.model);
      setOllamaUrl(settings.ollama_base_url);
      setOpenaiUrl(settings.openai_base_url);
      setMaxRepairs(settings.max_repair_attempts);
      setTimeoutSec(settings.timeout_seconds);
      setApiKeyInput("");
      setShowKey(false);
      setModelFilter("");
      setModelsError(null);
      setModelsMeta(null);
      setModels([]);

      const hasKey =
        settings.provider === "ollama" ||
        Boolean(settings.configured_keys?.[settings.provider]);
      if (hasKey) {
        const baseUrl =
          settings.provider === "ollama"
            ? settings.ollama_base_url
            : settings.provider === "openai"
              ? settings.openai_base_url
              : undefined;
        loadModels(settings.provider, undefined, baseUrl);
      }
    }
  }, [settings, settingsOpen, loadModels]);

  const filteredModels = useMemo(() => {
    const q = modelFilter.trim().toLowerCase();
    if (!q) return models;
    return models.filter(
      (m) => m.id.toLowerCase().includes(q) || m.label.toLowerCase().includes(q)
    );
  }, [models, modelFilter]);

  if (!settingsOpen) return null;

  const isKeyConfigured =
    provider === "ollama" || Boolean(settings?.configured_keys?.[provider]);

  const activeBaseUrl =
    provider === "ollama" ? ollamaUrl : provider === "openai" ? openaiUrl : undefined;

  const handleSelectProvider = (next: ProviderId) => {
    setProvider(next);
    const meta = PROVIDERS.find((p) => p.id === next);
    setModel(meta?.defaultModel || "");
    setApiKeyInput("");
    setShowKey(false);
    setModelFilter("");
    setModels([]);
    setModelsMeta(null);
    setModelsError(null);

    const hasSaved = next === "ollama" || Boolean(settings?.configured_keys?.[next]);
    if (hasSaved) {
      const nextUrl =
        next === "ollama" ? ollamaUrl : next === "openai" ? openaiUrl : undefined;
      loadModels(next, undefined, nextUrl);
    }
  };

  const handleClearKey = async () => {
    if (provider === "ollama") return;
    const updated = await api.clearApiKey(provider);
    setField("settings", updated);
    setApiKeyInput("");
    setModels([]);
    setModelsMeta(null);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      const payload: Record<string, unknown> = {
        blender_path: blenderPath.trim(),
        provider,
        model: model.trim(),
        ollama_base_url: ollamaUrl.trim(),
        openai_base_url: openaiUrl.trim(),
        max_repair_attempts: maxRepairs,
        timeout_seconds: timeoutSec,
      };
      if (apiKeyInput.trim() && provider !== "ollama") {
        payload.api_keys = { [provider]: apiKeyInput.trim() };
      }
      await saveSettings(payload);
      setApiKeyInput("");
      setSavedToast(true);
      setTimeout(() => setSavedToast(false), 1800);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-xs flex items-center justify-center p-4">
      <div className="w-full max-w-3xl h-[600px] max-h-[90vh] bg-[#141417] border border-[#2c2c34] rounded-xl shadow-2xl flex flex-col overflow-hidden">
        {/* Modal Header */}
        <div className="h-12 px-5 border-b border-[#242429] flex items-center justify-between shrink-0">
          <div>
            <h2 className="text-sm font-semibold text-zinc-100">{t("settings.title")}</h2>
          </div>
          <button
            onClick={() => setField("settingsOpen", false)}
            className="p-1.5 text-zinc-400 hover:text-zinc-100 rounded-md hover:bg-[#1f1f26] transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* 2-Column Body */}
        <form onSubmit={handleSave} className="flex-1 flex min-h-0 overflow-hidden">
          {/* Left Navigation Rail */}
          <nav className="w-48 shrink-0 bg-[#101013] border-r border-[#242429] p-2.5 space-y-1">
            {[
              { id: "providers" as SettingsTab, label: t("settings.tab.providers"), icon: KeyRound },
              { id: "blender" as SettingsTab, label: t("settings.tab.blender"), icon: Cpu },
              { id: "livelink" as SettingsTab, label: t("settings.tab.livelink"), icon: Plug },
            ].map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                type="button"
                onClick={() => setTab(id)}
                className={`w-full px-3 py-2 rounded-md text-xs font-medium flex items-center gap-2.5 transition-colors ${
                  tab === id
                    ? "bg-[#222229] text-white"
                    : "text-zinc-400 hover:text-zinc-200 hover:bg-[#18181d]"
                }`}
              >
                <Icon className={`w-3.5 h-3.5 ${tab === id ? "text-[#e57c3a]" : "text-zinc-500"}`} />
                <span>{label}</span>
              </button>
            ))}
          </nav>

          {/* Right Pane */}
          <div className="flex-1 flex flex-col min-w-0">
            <div className="flex-1 overflow-y-auto p-5 space-y-5">
              {tab === "providers" && (
                <>
                  {/* Provider Cards */}
                  <div>
                    <label className="block text-[11px] font-medium uppercase tracking-wider text-zinc-400 mb-2">
                      {t("settings.provider.label")}
                    </label>
                    <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                      {PROVIDERS.map((p) => {
                        const configured =
                          p.id === "ollama" || Boolean(settings?.configured_keys?.[p.id]);
                        const active = provider === p.id;
                        return (
                          <button
                            key={p.id}
                            type="button"
                            onClick={() => handleSelectProvider(p.id)}
                            className={`p-2.5 rounded-lg border text-left transition-colors ${
                              active
                                ? "bg-[#e57c3a]/12 border-[#e57c3a]/70 text-white"
                                : "bg-[#0e0e10] border-[#24242a] text-zinc-300 hover:border-[#363640]"
                            }`}
                          >
                            <div className="flex items-center justify-between gap-1">
                              <span className="text-xs font-medium truncate">{p.name}</span>
                              <span
                                className={`w-1.5 h-1.5 rounded-full shrink-0 ${
                                  configured ? "bg-emerald-400" : "bg-zinc-700"
                                }`}
                                title={configured ? "Configured" : "Not configured"}
                              />
                            </div>
                            <div className="text-[10px] text-zinc-500 truncate mt-0.5">{p.sub}</div>
                          </button>
                        );
                      })}
                    </div>
                  </div>

                  {/* Credentials / Endpoint */}
                  <div className="rounded-lg bg-[#0e0e10] border border-[#24242a] p-3.5 space-y-3">
                    {provider !== "ollama" ? (
                      <div>
                        <div className="flex items-center justify-between mb-1.5">
                          <label className="text-[11px] font-medium uppercase tracking-wider text-zinc-400">
                            {t("settings.apiKey.label", { provider })}
                          </label>
                          <div className="flex items-center gap-2">
                            {isKeyConfigured && (
                              <>
                                <span className="text-[10px] font-mono text-emerald-400 flex items-center gap-1">
                                  <CheckCircle2 className="w-3 h-3" /> {t("settings.apiKey.saved")}
                                </span>
                                <button
                                  type="button"
                                  onClick={handleClearKey}
                                  className="text-[10px] text-zinc-500 hover:text-red-400 flex items-center gap-0.5"
                                >
                                  <Trash2 className="w-3 h-3" /> {t("settings.apiKey.clear")}
                                </button>
                              </>
                            )}
                          </div>
                        </div>

                        <div className="flex gap-2">
                          <div className="relative flex-1">
                            <input
                              type={showKey ? "text" : "password"}
                              value={apiKeyInput}
                              onChange={(e) => setApiKeyInput(e.target.value)}
                              placeholder={
                                isKeyConfigured
                                  ? t("settings.apiKey.placeholderSaved")
                                  : t("settings.apiKey.placeholderNew", { provider })
                              }
                              className="w-full h-9 bg-[#141417] border border-[#2c2c34] rounded-md pl-3 pr-9 text-xs font-mono text-zinc-100 placeholder:text-zinc-500 focus:outline-none focus:border-[#e57c3a]"
                            />
                            <button
                              type="button"
                              onClick={() => setShowKey((v) => !v)}
                              className="absolute right-2.5 top-1/2 -translate-y-1/2 text-zinc-500 hover:text-zinc-200"
                            >
                              {showKey ? <EyeOff className="w-3.5 h-3.5" /> : <Eye className="w-3.5 h-3.5" />}
                            </button>
                          </div>

                          <button
                            type="button"
                            onClick={() => loadModels(provider, apiKeyInput, activeBaseUrl)}
                            disabled={loadingModels || (!apiKeyInput.trim() && !isKeyConfigured)}
                            className="h-9 px-3 rounded-md text-xs font-medium bg-[#1f1f27] hover:bg-[#2a2a35] border border-[#343440] text-zinc-100 disabled:opacity-40 flex items-center gap-1.5 shrink-0 transition-colors"
                          >
                            {loadingModels ? (
                              <Loader2 className="w-3.5 h-3.5 animate-spin text-[#e57c3a]" />
                            ) : (
                              <RefreshCw className="w-3.5 h-3.5 text-[#e57c3a]" />
                            )}
                            <span>{t("settings.fetchModels")}</span>
                          </button>
                        </div>
                      </div>
                    ) : (
                      <div>
                        <label className="block text-[11px] font-medium uppercase tracking-wider text-zinc-400 mb-1.5">
                          {t("settings.ollama.endpoint")}
                        </label>
                        <div className="flex gap-2">
                          <input
                            type="text"
                            value={ollamaUrl}
                            onChange={(e) => setOllamaUrl(e.target.value)}
                            className="flex-1 h-9 bg-[#141417] border border-[#2c2c34] rounded-md px-3 text-xs font-mono text-zinc-100 focus:outline-none focus:border-[#e57c3a]"
                          />
                          <button
                            type="button"
                            onClick={() => loadModels("ollama", undefined, ollamaUrl)}
                            disabled={loadingModels}
                            className="h-9 px-3 rounded-md text-xs font-medium bg-[#1f1f27] hover:bg-[#2a2a35] border border-[#343440] text-zinc-100 flex items-center gap-1.5 shrink-0"
                          >
                            {loadingModels ? (
                              <Loader2 className="w-3.5 h-3.5 animate-spin text-[#e57c3a]" />
                            ) : (
                              <RefreshCw className="w-3.5 h-3.5 text-[#e57c3a]" />
                            )}
                            <span>{t("settings.ollama.loadModels")}</span>
                          </button>
                        </div>
                      </div>
                    )}

                    {provider === "openai" && (
                      <div>
                        <label className="block text-[11px] text-zinc-400 mb-1">
                          {t("settings.openai.baseUrl")}
                        </label>
                        <input
                          type="text"
                          value={openaiUrl}
                          onChange={(e) => setOpenaiUrl(e.target.value)}
                          className="w-full h-8 bg-[#141417] border border-[#2c2c34] rounded px-2.5 text-xs font-mono text-zinc-200 focus:outline-none focus:border-[#e57c3a]"
                        />
                      </div>
                    )}

                    {/* Live Model Fetch Status */}
                    {modelsError && (
                      <div className="rounded bg-red-500/10 border border-red-500/30 px-2.5 py-2 text-[11px] text-red-300 flex items-start gap-2">
                        <AlertTriangle className="w-3.5 h-3.5 shrink-0 mt-0.5 text-red-400" />
                        <span className="break-words">{modelsError}</span>
                      </div>
                    )}

                    {/* Model Selector */}
                    <div>
                      <div className="flex items-center justify-between mb-1.5">
                        <label className="text-[11px] font-medium uppercase tracking-wider text-zinc-400">
                          {t("settings.activeModel.label")}
                        </label>
                        {modelsMeta && (
                          <span className="text-[10px] font-mono text-emerald-400">
                            {t("settings.activeModel.meta", {
                              count: modelsMeta.count,
                              ms: modelsMeta.latency_ms,
                            })}
                          </span>
                        )}
                      </div>

                      {models.length > 0 ? (
                        <div className="space-y-2">
                          {models.length > 10 && (
                            <div className="relative">
                              <Search className="w-3.5 h-3.5 text-zinc-500 absolute left-2.5 top-1/2 -translate-y-1/2" />
                              <input
                                type="text"
                                value={modelFilter}
                                onChange={(e) => setModelFilter(e.target.value)}
                                placeholder={t("settings.activeModel.filter")}
                                className="w-full h-8 bg-[#141417] border border-[#27272e] rounded pl-8 pr-3 text-xs text-zinc-200 placeholder:text-zinc-500 focus:outline-none focus:border-[#e57c3a]"
                              />
                            </div>
                          )}
                          <select
                            value={model}
                            onChange={(e) => setModel(e.target.value)}
                            className="w-full h-9 bg-[#141417] border border-[#2c2c34] rounded-md px-2.5 text-xs font-mono text-zinc-100 focus:outline-none focus:border-[#e57c3a]"
                          >
                            {!filteredModels.some((m) => m.id === model) && model && (
                              <option value={model}>{model} (custom)</option>
                            )}
                            {filteredModels.map((m) => (
                              <option key={m.id} value={m.id}>
                                {m.id} {m.label !== m.id ? `— ${m.label}` : ""}
                              </option>
                            ))}
                          </select>
                        </div>
                      ) : (
                        <input
                          type="text"
                          value={model}
                          onChange={(e) => setModel(e.target.value)}
                          placeholder={t("settings.activeModel.placeholder")}
                          className="w-full h-9 bg-[#141417] border border-[#2c2c34] rounded-md px-3 text-xs font-mono text-zinc-100 placeholder:text-zinc-500 focus:outline-none focus:border-[#e57c3a]"
                        />
                      )}
                    </div>
                  </div>

                  {/* Generation Tuning */}
                  <div className="grid grid-cols-2 gap-3">
                    <div className="rounded-lg bg-[#0e0e10] border border-[#24242a] p-3">
                      <div className="flex justify-between text-[11px] text-zinc-400 mb-1.5">
                        <span>{t("settings.autoRepair")}</span>
                        <span className="font-mono text-zinc-200">{maxRepairs}</span>
                      </div>
                      <input
                        type="range"
                        min={0}
                        max={5}
                        step={1}
                        value={maxRepairs}
                        onChange={(e) => setMaxRepairs(parseInt(e.target.value, 10))}
                        className="w-full accent-[#e57c3a]"
                      />
                    </div>

                    <div className="rounded-lg bg-[#0e0e10] border border-[#24242a] p-3">
                      <div className="flex justify-between text-[11px] text-zinc-400 mb-1.5">
                        <span>{t("settings.timeout")}</span>
                        <span className="font-mono text-zinc-200">{timeoutSec}s</span>
                      </div>
                      <input
                        type="range"
                        min={30}
                        max={300}
                        step={15}
                        value={timeoutSec}
                        onChange={(e) => setTimeoutSec(parseInt(e.target.value, 10))}
                        className="w-full accent-[#e57c3a]"
                      />
                    </div>
                  </div>
                </>
              )}

              {tab === "blender" && (
                <div className="space-y-4">
                  <div className="rounded-lg bg-[#0e0e10] border border-[#24242a] p-4 flex items-center justify-between gap-3">
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <span
                          className={`w-2 h-2 rounded-full ${
                            settings?.blender_version ? "bg-emerald-400" : "bg-amber-400"
                          }`}
                        />
                        <span className="text-sm font-medium text-zinc-100">
                          {settings?.blender_version
                            ? `Blender ${settings.blender_version}`
                            : t("settings.blender.notDetected")}
                        </span>
                      </div>
                      <p className="text-[11px] font-mono text-zinc-500 mt-1 truncate">
                        {settings?.detected_blender_path || t("settings.blender.manualHint")}
                      </p>
                    </div>
                  </div>

                  <div>
                    <label className="block text-[11px] font-medium uppercase tracking-wider text-zinc-400 mb-1.5">
                      {t("settings.blender.customPath")}
                    </label>
                    <input
                      type="text"
                      value={blenderPath}
                      onChange={(e) => setBlenderPath(e.target.value)}
                      placeholder={t("settings.blender.customPlaceholder")}
                      className="w-full h-9 bg-[#0e0e10] border border-[#27272c] rounded-md px-3 text-xs font-mono text-zinc-200 placeholder:text-zinc-500 focus:outline-none focus:border-[#e57c3a]"
                    />
                    <p className="mt-1.5 text-[11px] text-zinc-500">
                      {t("settings.blender.versionSupport")}
                    </p>
                  </div>
                </div>
              )}

              {tab === "livelink" && (
                <div className="space-y-4">
                  <div className="rounded-lg bg-[#0e0e10] border border-[#24242a] p-4 space-y-3">
                    <div>
                      <h3 className="text-sm font-medium text-zinc-100">
                        {t("settings.livelink.title")}
                      </h3>
                      <p className="text-xs text-zinc-400 mt-1 leading-relaxed">
                        {t("settings.livelink.desc")}
                      </p>
                    </div>

                    <ol className="text-xs text-zinc-300 space-y-1.5 list-decimal list-inside">
                      <li>{t("settings.livelink.step1")}</li>
                      <li>{t("settings.livelink.step2")}</li>
                      <li>{t("settings.livelink.step3")}</li>
                    </ol>

                    <div className="pt-1">
                      <a
                        href={api.addonUrl()}
                        download="polydeck_bridge.py"
                        className="h-9 px-4 rounded-md text-xs font-semibold bg-[#e57c3a] hover:bg-[#ed8a4b] text-zinc-950 inline-flex items-center gap-2 transition-colors"
                      >
                        <Download className="w-3.5 h-3.5" />
                        <span>{t("settings.livelink.download")}</span>
                      </a>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Footer Save Bar */}
            <div className="h-13 px-5 py-2.5 border-t border-[#242429] bg-[#111114] flex items-center justify-between shrink-0">
              <span className="text-[11px] text-zinc-500">
                {t("settings.footer.storageNote")}
              </span>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => setField("settingsOpen", false)}
                  className="h-8 px-3 rounded-md text-xs text-zinc-400 hover:text-zinc-200 hover:bg-[#1f1f26]"
                >
                  {t("settings.close")}
                </button>
                <button
                  type="submit"
                  disabled={saving}
                  className="h-8 px-4 rounded-md text-xs font-semibold bg-[#e57c3a] hover:bg-[#ed8a4b] text-zinc-950 flex items-center gap-1.5 transition-colors disabled:opacity-50"
                >
                  {saving ? (
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  ) : savedToast ? (
                    <Check className="w-3.5 h-3.5" />
                  ) : null}
                  <span>{savedToast ? t("settings.saved") : t("settings.save")}</span>
                </button>
              </div>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
};
