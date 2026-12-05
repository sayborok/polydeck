import React, { Suspense, useEffect, useMemo, useRef } from "react";
import { Canvas } from "@react-three/fiber";
import {
  Bounds,
  Center,
  ContactShadows,
  Environment,
  Grid,
  OrbitControls,
  useGLTF,
} from "@react-three/drei";
import * as THREE from "three";
import {
  Grid3X3,
  Loader2,
  RotateCcw,
  RefreshCw,
  Sun,
  Layers,
  Play,
  ShieldCheck,
  AlertCircle,
} from "lucide-react";
import { useT } from "../i18n";
import { MaterialOverride, ShadingMode, useStudioStore } from "../store/useStudioStore";

interface LoadedModelProps {
  url: string;
  shading: ShadingMode;
  hiddenObjects: Record<string, boolean>;
  materialOverrides: Record<string, MaterialOverride>;
}

const LoadedModel: React.FC<LoadedModelProps> = ({
  url,
  shading,
  hiddenObjects,
  materialOverrides,
}) => {
  const { scene } = useGLTF(url);

  const cloned = useMemo(() => {
    const copy = scene.clone(true);
    const normalMat = new THREE.MeshNormalMaterial();

    copy.traverse((child) => {
      if ((child as THREE.Mesh).isMesh) {
        const mesh = child as THREE.Mesh;
        mesh.castShadow = true;
        mesh.receiveShadow = true;
        mesh.visible = !hiddenObjects[mesh.name];

        const ov = materialOverrides[mesh.name];

        if (shading === "normals") {
          mesh.material = normalMat;
        } else if (mesh.material) {
          const mats = Array.isArray(mesh.material)
            ? mesh.material.map((m) => m.clone())
            : [mesh.material.clone()];
          mats.forEach((m) => {
            const std = m as THREE.MeshStandardMaterial;
            if ("wireframe" in std) {
              std.wireframe = shading === "wireframe";
            }
            if (ov?.color && std.color) {
              std.color.set(ov.color);
            }
            if (typeof ov?.roughness === "number" && "roughness" in std) {
              std.roughness = ov.roughness;
            }
            if (typeof ov?.metallic === "number" && "metalness" in std) {
              std.metalness = ov.metallic;
            }
          });
          mesh.material = Array.isArray(mesh.material) ? mats : mats[0];
        }
      }
    });
    return copy;
  }, [scene, shading, hiddenObjects, materialOverrides]);

  return (
    <Center top>
      <primitive object={cloned} />
    </Center>
  );
};

class ViewportErrorBoundary extends React.Component<
  { children: React.ReactNode; resetKey: string | null },
  { hasError: boolean }
> {
  constructor(props: { children: React.ReactNode; resetKey: string | null }) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidUpdate(prevProps: { resetKey: string | null }) {
    if (prevProps.resetKey !== this.props.resetKey && this.state.hasError) {
      this.setState({ hasError: false });
    }
  }

  render() {
    if (this.state.hasError) {
      return null;
    }
    return this.props.children;
  }
}

export const Viewport3D: React.FC = () => {
  const {
    glbUrl,
    stats,
    durationMs,
    shading,
    showGrid,
    autoRotate,
    lightPreset,
    isBuilding,
    isGenerating,
    samples,
    hiddenObjects,
    materialOverrides,
    setField,
    runSample,
  } = useStudioStore();

  const t = useT();
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const controlsRef = useRef<any>(null);

  useEffect(() => {
    if (controlsRef.current) {
      controlsRef.current.reset();
    }
  }, [glbUrl]);

  const busy = isBuilding || isGenerating;

  return (
    <div className="relative flex-1 bg-[#0e0e10] overflow-hidden select-none">
      {/* Top Floating Viewport Toolbar */}
      <div className="absolute top-3 left-3 right-3 z-10 flex items-center justify-between pointer-events-none">
        <div className="pointer-events-auto flex items-center gap-1 bg-[#141417]/90 backdrop-blur border border-[#27272c] rounded-md p-1">
          {(["shaded", "wireframe", "normals"] as ShadingMode[]).map((m) => (
            <button
              key={m}
              onClick={() => setField("shading", m)}
              className={`px-2 py-1 rounded text-[11px] font-medium transition-colors ${
                shading === m
                  ? "bg-[#26262e] text-white"
                  : "text-zinc-400 hover:text-zinc-200"
              }`}
            >
              {t(`viewport.shading.${m}`)}
            </button>
          ))}
        </div>

        <div className="pointer-events-auto flex items-center gap-1 bg-[#141417]/90 backdrop-blur border border-[#27272c] rounded-md p-1">
          <button
            onClick={() => setField("showGrid", !showGrid)}
            className={`p-1.5 rounded transition-colors ${
              showGrid ? "bg-[#26262e] text-white" : "text-zinc-400 hover:text-zinc-200"
            }`}
            title={t("viewport.gridTitle")}
          >
            <Grid3X3 className="w-3.5 h-3.5" />
          </button>

          <button
            onClick={() => setField("autoRotate", !autoRotate)}
            className={`p-1.5 rounded transition-colors ${
              autoRotate ? "bg-[#26262e] text-[#e57c3a]" : "text-zinc-400 hover:text-zinc-200"
            }`}
            title={t("viewport.turntableTitle")}
          >
            <RefreshCw className="w-3.5 h-3.5" />
          </button>

          <button
            onClick={() => {
              const order: ("studio" | "city" | "warehouse" | "sunset")[] = [
                "studio",
                "city",
                "warehouse",
                "sunset",
              ];
              const next = order[(order.indexOf(lightPreset) + 1) % order.length];
              setField("lightPreset", next);
            }}
            className="px-2 py-1 rounded text-[11px] text-zinc-400 hover:text-zinc-200 flex items-center gap-1 transition-colors"
            title={t("viewport.lightingTitle")}
          >
            <Sun className="w-3.5 h-3.5" />
            <span className="capitalize hidden sm:inline">{lightPreset}</span>
          </button>

          <button
            onClick={() => controlsRef.current?.reset()}
            className="p-1.5 rounded text-zinc-400 hover:text-zinc-200 transition-colors"
            title={t("viewport.resetCameraTitle")}
          >
            <RotateCcw className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* 3D Canvas */}
      <Canvas
        shadows
        dpr={[1, 2]}
        camera={{ position: [2.0, 1.4, -2.4], fov: 42, near: 0.05, far: 500 }}
        className="w-full h-full"
      >
        <color attach="background" args={["#0e0e10"]} />
        <ambientLight intensity={0.35} />
        <directionalLight
          position={[5, 8, 5]}
          intensity={1.1}
          castShadow
          shadow-mapSize={[1024, 1024]}
        />
        <Environment preset={lightPreset} />

        {showGrid && (
          <Grid
            args={[20, 20]}
            cellSize={0.25}
            cellThickness={0.5}
            cellColor="#1e1e24"
            sectionSize={1}
            sectionThickness={1}
            sectionColor="#2d2d36"
            fadeDistance={18}
            fadeStrength={1.2}
            infiniteGrid
          />
        )}

        <ContactShadows
          position={[0, 0.001, 0]}
          opacity={0.45}
          scale={8}
          blur={2.2}
          far={4}
        />

        {glbUrl && (
          <ViewportErrorBoundary resetKey={glbUrl}>
            <Suspense fallback={null}>
              <Bounds key={glbUrl} fit clip observe margin={1.55}>
                <LoadedModel
                  url={glbUrl}
                  shading={shading}
                  hiddenObjects={hiddenObjects}
                  materialOverrides={materialOverrides}
                />
              </Bounds>
            </Suspense>
          </ViewportErrorBoundary>
        )}

        <OrbitControls
          ref={controlsRef}
          makeDefault
          enableDamping
          dampingFactor={0.08}
          autoRotate={autoRotate}
          autoRotateSpeed={1.6}
          target={[0, 0.35, 0]}
        />
      </Canvas>

      {/* Empty State Overlay */}
      {!glbUrl && !busy && (
        <div className="absolute inset-0 flex items-center justify-center pointer-events-none p-4">
          <div className="pointer-events-auto w-full max-w-md bg-[#141417]/90 backdrop-blur border border-[#27272c] rounded-lg p-5">
            <div className="flex items-center gap-2.5 mb-2">
              <Layers className="w-5 h-5 text-[#e57c3a]" />
              <h2 className="text-sm font-medium text-zinc-100">{t("viewport.empty.title")}</h2>
            </div>
            <p className="text-xs text-zinc-400 leading-relaxed">
              {t("viewport.empty.subtitle")}
            </p>
            <div className="mt-4 space-y-1.5">
              {samples.map((s) => (
                <button
                  key={s.id}
                  onClick={() => runSample(s)}
                  className="w-full px-3 py-2 rounded-md bg-[#1b1b20] hover:bg-[#24242c] border border-[#2a2a33] hover:border-[#3b3b47] text-left flex items-center justify-between gap-3 transition-colors group"
                >
                  <div className="min-w-0 flex items-center gap-2">
                    <Play className="w-3 h-3 text-[#e57c3a] shrink-0" />
                    <span className="text-xs font-medium text-zinc-200 group-hover:text-white truncate">
                      {s.title}
                    </span>
                  </div>
                  <span className="text-[10px] font-mono text-zinc-500 shrink-0">
                    {s.style}
                  </span>
                </button>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Building Overlay */}
      {busy && (
        <div className="absolute inset-0 bg-black/45 backdrop-blur-[1px] flex items-center justify-center z-20">
          <div className="bg-[#141417] border border-[#2c2c33] rounded-md px-4 py-3 flex items-center gap-3 shadow-2xl">
            <Loader2 className="w-4 h-4 text-[#e57c3a] animate-spin" />
            <span className="text-xs font-mono text-zinc-200">
              {isGenerating ? t("viewport.busy.generating") : t("viewport.busy.building")}
            </span>
          </div>
        </div>
      )}

      {/* Bottom Stats HUD */}
      {stats.objects > 0 && (
        <div className="absolute bottom-3 left-3 z-10 bg-[#141417]/85 backdrop-blur border border-[#27272c] rounded px-2.5 py-1.5 font-mono text-[11px] text-zinc-400 flex items-center gap-3">
          <span>
            {t("viewport.hud.objects")} <strong className="text-zinc-200">{stats.objects}</strong>
          </span>
          <span>
            {t("viewport.hud.verts")} <strong className="text-zinc-200">{stats.vertices.toLocaleString()}</strong>
          </span>
          <span>
            {t("viewport.hud.faces")} <strong className="text-zinc-200">{stats.faces.toLocaleString()}</strong>
          </span>
          <span>
            {t("viewport.hud.dims")}{" "}
            <strong className="text-zinc-200">
              {stats.dimensions.map((d) => d.toFixed(2)).join(" × ")}m
            </strong>
          </span>
          {durationMs > 0 && (
            <span className="text-zinc-500">{(durationMs / 1000).toFixed(2)}s</span>
          )}
          {stats.health && (
            <button
              onClick={() => setField("inspectorOpen", true)}
              className={`ml-1 inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] ${
                stats.health.print_ready
                  ? "bg-emerald-500/15 text-emerald-300"
                  : "bg-amber-500/15 text-amber-300"
              }`}
              title={t("viewport.hud.healthTitle")}
            >
              {stats.health.print_ready ? (
                <ShieldCheck className="w-3 h-3" />
              ) : (
                <AlertCircle className="w-3 h-3" />
              )}
              {stats.health.print_ready ? t("viewport.hud.manifold") : t("viewport.hud.checkMesh")}
            </button>
          )}
        </div>
      )}
    </div>
  );
};
