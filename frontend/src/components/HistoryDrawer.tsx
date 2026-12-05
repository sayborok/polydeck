import React from "react";
import { Trash2, X, Box } from "lucide-react";
import { useT } from "../i18n";
import { useStudioStore } from "../store/useStudioStore";

export const HistoryDrawer: React.FC = () => {
  const {
    historyOpen,
    projects,
    projectId,
    setField,
    loadProject,
    removeProject,
  } = useStudioStore();

  const t = useT();
  if (!historyOpen) return null;

  return (
    <aside className="w-80 shrink-0 bg-[#141417] border-l border-[#27272c] flex flex-col overflow-hidden">
      <div className="h-10 px-3 border-b border-[#242429] flex items-center justify-between shrink-0">
        <span className="text-xs font-medium text-zinc-200">
          {t("history.title", { count: projects.length })}
        </span>
        <button
          onClick={() => setField("historyOpen", false)}
          className="p-1 text-zinc-400 hover:text-zinc-100 rounded hover:bg-[#1f1f26]"
        >
          <X className="w-3.5 h-3.5" />
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-2 space-y-1.5">
        {projects.length === 0 ? (
          <div className="text-center py-10 px-4">
            <Box className="w-6 h-6 text-zinc-600 mx-auto mb-2" />
            <p className="text-xs text-zinc-500">{t("history.empty")}</p>
          </div>
        ) : (
          projects.map((p) => {
            const active = p.id === projectId;
            return (
              <div
                key={p.id}
                onClick={() => loadProject(p.id)}
                className={`group rounded-md p-2.5 border cursor-pointer transition-colors ${
                  active
                    ? "bg-[#1e1e24] border-[#e57c3a]/50"
                    : "bg-[#0e0e10] border-[#222228] hover:border-[#34343e]"
                }`}
              >
                <div className="flex items-start gap-2.5">
                  <div className="w-11 h-11 rounded bg-[#16161b] border border-[#24242b] overflow-hidden shrink-0 flex items-center justify-center">
                    {p.thumb_url ? (
                      <img
                        src={p.thumb_url}
                        alt={p.title}
                        className="w-full h-full object-cover"
                      />
                    ) : (
                      <Box className="w-4 h-4 text-zinc-600" />
                    )}
                  </div>
                  <div className="min-w-0 flex-1">
                    <div className="text-xs font-medium text-zinc-200 truncate">
                      {p.title}
                    </div>
                    <div className="mt-1 flex items-center gap-2 text-[10px] font-mono text-zinc-500">
                      <span
                        className={`w-1.5 h-1.5 rounded-full ${
                          p.status === "ok" ? "bg-emerald-400" : "bg-red-400"
                        }`}
                      />
                      <span>{p.style}</span>
                      {p.stats?.faces > 0 && (
                        <span>{t("history.faces", { count: p.stats.faces.toLocaleString() })}</span>
                      )}
                    </div>
                  </div>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      removeProject(p.id);
                    }}
                    className="opacity-0 group-hover:opacity-100 p-1 text-zinc-500 hover:text-red-400 transition-opacity"
                    title={t("history.deleteTitle")}
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            );
          })
        )}
      </div>
    </aside>
  );
};
