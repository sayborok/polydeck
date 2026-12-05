# Polydeck

**English** · [Türkçe](docs/README.tr.md) · [Español](docs/README.es.md) · [Русский](docs/README.ru.md)

A local web studio that drives your installed **Blender** in headless mode to build, inspect, refine, and export 3D models from structured prompts or multi-view reference images.

![Polydeck Studio — Retro Espresso Machine](docs/assets/polydeck-studio.png)

Works in two modes:
- **Prompt Relay (No API key required):** Composes a Blender-version-aware prompt you can copy into any browser chat (Gemini, ChatGPT, Claude), then paste the returned Python block back into Polydeck to build locally.
- **Direct API:** Optional one-click generation using your own API key (Gemini, OpenAI, Anthropic, OpenRouter) or a local Ollama endpoint — with live model discovery, visual self-critique, and automatic traceback repair.

---

## Features

- **Headless Blender Pipeline** — Auto-detects local Blender installations (3.6, 4.x, 5.x) on Windows, macOS, and Linux, building `.glb` and `.blend` outputs on demand.
- **Version-Safe `meshkit` SDK** — Abstracts `Principled BSDF` socket changes and shading differences across Blender 3.6, 4.x, and 5.x.
- **AST Safety Sandbox** — Validates generated or pasted Python before execution, blocking filesystem, network, and shell access (`os`, `subprocess`, `open`, `eval`, `exec`, dunder escapes).
- **Interactive 3D Viewport** — Real-time Three.js preview with shaded/wireframe/normals views, studio lighting presets, grid, turntable, and mesh metrics.
- **5 Built-in Sample Models** — Instant one-click templates (`Ceramic Vessel`, `Architect Desk Lamp`, `Retro Espresso Machine`, `Low-Poly Pine Cabin`, `Voxel Mini Mech`).
- **Scene Outliner & Live Material Tweaker** — Toggle individual mesh parts on/off and adjust base color, roughness, and metallic values live in the viewport.
- **Parametric Sliders (`# @param`)** — Declare `# @param name default min max` in any script to automatically expose sliders and rebuild geometry on the fly.
- **Mesh Health Diagnostics** — Automatic manifold, loose-vertex, zero-area-face, and triangle checks with 3D-print (`.stl`) and game-engine readiness indicators.
- **4-Angle Studio Renders & Thumbnails** — Automatic isometric thumbnails for local history plus on-demand Iso, Front, Side, and Top PNG studio renders.
- **Multi-View Image-to-3D & Visual Self-Critique** — Attach Front, Side, and Top reference views, and optionally run a visual self-critique pass in Direct API mode.
- **Shareable `.polydeck.json` Bundles & Blender Live Link** — Export/import complete prompt+script packages and install `addon/polydeck_bridge.py` in Blender for live viewport syncing.
- **4-Language Interface** — Built-in English, Turkish, Spanish, and Russian localization.

---

## Architecture

```text
Browser UI (React + Three.js + CodeMirror + i18n)
        │  REST API
        ▼
FastAPI Backend (Python)
  ├── Prompt Builder & Style Presets (Low-Poly, Stylized, PBR, Hard-Surface, Architectural, Voxel, Clay)
  ├── Optional Provider Adapters + Live Model Discovery (Gemini / OpenAI / Anthropic / OpenRouter / Ollama)
  ├── AST Sandbox Validator & Parametric @param Engine
  ├── Headless Blender Runner + meshkit.py + Studio Renderer
  └── SQLite Local History (workspace/polydeck.db)
```

---

## Requirements

- **Blender** 3.6, 4.x, or 5.x installed locally
- **Python** 3.10+
- **Node.js** 18+ (only needed once to build the web UI)

---

## Quickstart

```bash
# 1. Backend setup
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r backend/requirements.txt

# 2. Build the frontend
cd frontend && npm install && npm run build && cd ..

# 3. Start Polydeck (opens http://127.0.0.1:8000)
python run.py
```

On Windows, you can also double-click `start.bat`.

---

## Running Tests

```bash
pytest backend/tests -v
```

---

## License

MIT
