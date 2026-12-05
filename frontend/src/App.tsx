import React, { useEffect } from "react";
import { TopBar } from "./components/TopBar";
import { Sidebar } from "./components/Sidebar";
import { Viewport3D } from "./components/Viewport3D";
import { CodeConsole } from "./components/CodeConsole";
import { HistoryDrawer } from "./components/HistoryDrawer";
import { InspectorPanel } from "./components/InspectorPanel";
import { SettingsModal } from "./components/SettingsModal";
import { RenderModal } from "./components/RenderModal";
import { useStudioStore } from "./store/useStudioStore";

export const App: React.FC = () => {
  const init = useStudioStore((s) => s.init);

  useEffect(() => {
    init();
  }, [init]);

  return (
    <div className="h-screen w-screen flex flex-col bg-[#0e0e10] text-zinc-100 overflow-hidden">
      <TopBar />
      <div className="flex-1 flex flex-col-reverse lg:flex-row min-h-0 overflow-hidden">
        <Sidebar />
        <main className="flex-1 flex flex-col min-w-0 min-h-0 overflow-hidden">
          <Viewport3D />
          <CodeConsole />
        </main>
        <InspectorPanel />
        <HistoryDrawer />
      </div>
      <SettingsModal />
      <RenderModal />
    </div>
  );
};

export default App;
