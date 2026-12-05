import React from "react";
import { Download, Loader2, X, Camera } from "lucide-react";
import { useT } from "../i18n";
import { useStudioStore } from "../store/useStudioStore";

export const RenderModal: React.FC = () => {
  const { renderModalOpen, isRenderingViews, studioRenders, title, setField } =
    useStudioStore();

  const t = useT();
  if (!renderModalOpen) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-xs flex items-center justify-center p-4">
      <div className="w-full max-w-3xl bg-[#141417] border border-[#2c2c34] rounded-lg shadow-2xl overflow-hidden">
        <div className="h-11 px-4 border-b border-[#242429] flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Camera className="w-4 h-4 text-[#e57c3a]" />
            <h2 className="text-sm font-medium text-zinc-100">
              {t("renders.title", { name: title || "Model" })}
            </h2>
          </div>
          <button
            onClick={() => setField("renderModalOpen", false)}
            className="p-1 text-zinc-400 hover:text-zinc-100 rounded hover:bg-[#1f1f26]"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="p-4">
          {isRenderingViews ? (
            <div className="py-20 flex flex-col items-center justify-center gap-3 text-zinc-400">
              <Loader2 className="w-6 h-6 text-[#e57c3a] animate-spin" />
              <span className="text-xs font-mono">{t("renders.rendering")}</span>
            </div>
          ) : studioRenders.length === 0 ? (
            <p className="text-xs text-zinc-500 text-center py-12">{t("renders.empty")}</p>
          ) : (
            <div className="grid grid-cols-2 gap-3">
              {studioRenders.map((v) => (
                <div
                  key={v.name}
                  className="rounded-md bg-[#0e0e10] border border-[#27272c] overflow-hidden"
                >
                  <div className="px-2.5 py-1.5 border-b border-[#222228] flex items-center justify-between">
                    <span className="text-[11px] font-mono uppercase text-zinc-400">
                      {v.name}
                    </span>
                    <a
                      href={v.url}
                      download
                      className="text-[11px] text-[#e57c3a] hover:underline flex items-center gap-1"
                    >
                      <Download className="w-3 h-3" /> PNG
                    </a>
                  </div>
                  <img
                    src={v.url}
                    alt={v.name}
                    className="w-full aspect-square object-contain bg-[#131317]"
                  />
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
