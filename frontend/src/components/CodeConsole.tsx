import React, { useEffect, useState } from "react";
import CodeMirror from "@uiw/react-codemirror";
import { python } from "@codemirror/lang-python";
import { oneDark } from "@codemirror/theme-one-dark";
import { Play, Terminal, Code2, X, Loader2 } from "lucide-react";
import { useT } from "../i18n";
import { useStudioStore } from "../store/useStudioStore";

export const CodeConsole: React.FC = () => {
  const {
    codeDrawerOpen,
    code,
    logs,
    error,
    isBuilding,
    setField,
    buildFromRaw,
  } = useStudioStore();

  const t = useT();
  const [tab, setTab] = useState<"script" | "console">("script");

  useEffect(() => {
    if (error) {
      setTab("console");
    }
  }, [error]);

  if (!codeDrawerOpen) return null;

  const handleRun = () => {
    if (!code.trim() || isBuilding) return;
    buildFromRaw(code, true);
  };

  return (
    <section className="h-64 shrink-0 bg-[#141417] border-t border-[#27272c] flex flex-col">
      {/* Drawer Header */}
      <div className="h-9 px-3 border-b border-[#242429] flex items-center justify-between shrink-0">
        <div className="flex items-center gap-1">
          <button
            onClick={() => setTab("script")}
            className={`px-2.5 py-1 rounded text-xs font-medium flex items-center gap-1.5 transition-colors ${
              tab === "script"
                ? "bg-[#222228] text-white"
                : "text-zinc-400 hover:text-zinc-200"
            }`}
          >
            <Code2 className="w-3.5 h-3.5" />
            <span>{t("console.tab.script")}</span>
          </button>

          <button
            onClick={() => setTab("console")}
            className={`px-2.5 py-1 rounded text-xs font-medium flex items-center gap-1.5 transition-colors ${
              tab === "console"
                ? "bg-[#222228] text-white"
                : "text-zinc-400 hover:text-zinc-200"
            }`}
          >
            <Terminal className="w-3.5 h-3.5" />
            <span>{t("console.tab.output")}</span>
            {error && <span className="w-1.5 h-1.5 rounded-full bg-red-400" />}
          </button>
        </div>

        <div className="flex items-center gap-2">
          {tab === "script" && (
            <button
              onClick={handleRun}
              disabled={isBuilding || !code.trim()}
              className="h-6 px-2.5 rounded text-[11px] font-medium bg-[#e57c3a] hover:bg-[#ed8a4b] text-zinc-950 disabled:opacity-40 flex items-center gap-1 transition-colors"
            >
              {isBuilding ? (
                <Loader2 className="w-3 h-3 animate-spin" />
              ) : (
                <Play className="w-3 h-3 fill-current" />
              )}
              <span>{t("console.rebuild")}</span>
            </button>
          )}
          <button
            onClick={() => setField("codeDrawerOpen", false)}
            className="p-1 text-zinc-400 hover:text-zinc-100 rounded hover:bg-[#1f1f26]"
          >
            <X className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* Drawer Content */}
      <div className="flex-1 overflow-hidden bg-[#0e0e10]">
        {tab === "script" ? (
          <CodeMirror
            value={code}
            height="220px"
            theme={oneDark}
            extensions={[python()]}
            onChange={(val) => setField("code", val)}
            basicSetup={{
              lineNumbers: true,
              foldGutter: false,
              highlightActiveLine: true,
            }}
            className="text-xs h-full"
          />
        ) : (
          <div className="h-full overflow-y-auto p-3 font-mono text-[11px] leading-relaxed">
            {error && (
              <div className="mb-3 text-red-400 whitespace-pre-wrap break-words">
                {error}
              </div>
            )}
            {logs ? (
              <pre className="text-zinc-400 whitespace-pre-wrap break-words">{logs}</pre>
            ) : (
              <p className="text-zinc-600">{t("console.empty")}</p>
            )}
          </div>
        )}
      </div>
    </section>
  );
};
