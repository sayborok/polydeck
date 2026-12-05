# Polydeck

[English](../README.md) · [Türkçe](README.tr.md) · **Español** · [Русский](README.ru.md)

Un estudio web local que controla tu instalación de **Blender** en modo headless para construir, inspeccionar, refinar y exportar modelos 3D a partir de prompts estructurados o imágenes de referencia multivista.

![Polydeck Studio](assets/polydeck-studio.png)

Funciona en dos modos:
- **Puente de Prompt (Sin clave API):** Genera un prompt adaptado a tu versión de Blender para copiarlo en Gemini, ChatGPT o Claude y pegar el bloque Python resultante de vuelta en Polydeck.
- **API Directa:** Generación opcional en un clic con tu propia clave API (Gemini, OpenAI, Anthropic, OpenRouter) o un servidor local de Ollama — con carga dinámica de modelos, autocrítica visual y autorreparación de errores.

---

## Características

- **Pipeline Headless de Blender** — Detecta automáticamente Blender (3.6, 4.x, 5.x) en Windows, macOS y Linux y genera salidas `.glb` y `.blend`.
- **SDK `meshkit` compatible entre versiones** — Abstrae diferencias de `Principled BSDF` y sombreado entre Blender 3.6, 4.x y 5.x.
- **Sandbox AST de Seguridad** — Analiza el código Python antes de ejecutarlo, bloqueando acceso a archivos, red y comandos del sistema (`os`, `subprocess`, `open`, `eval`, `exec`).
- **Visor 3D Interactivo** — Vista previa en Three.js con modos Sombreado/Alambre/Normales, iluminación de estudio, cuadrícula, rotación automática y métricas de malla.
- **5 Modelos Integrados** — Plantillas listas en un clic (`Ceramic Vessel`, `Architect Desk Lamp`, `Retro Espresso Machine`, `Low-Poly Pine Cabin`, `Voxel Mini Mech`).
- **Outliner y Editor de Materiales en Vivo** — Oculta/muestra piezas individuales y ajusta color base, rugosidad y metalizado en tiempo real.
- **Controles Paramétricos (`# @param`)** — Declara `# @param nombre defecto min max` en cualquier script para ajustar dimensiones con deslizadores.
- **Diagnóstico de Salud de Malla** — Comprobación de manifold, vértices sueltos, caras degeneradas y triángulos para impresión 3D (`.stl`) y motores de juego.
- **Renders de Estudio en 4 Ángulos** — Miniaturas isométricas automáticas y renders PNG bajo demanda (Isométrico, Frontal, Lateral, Superior).
- **Image-to-3D Multivista y Autocrítica Visual** — Adjunta vistas Frontal, Lateral y Superior, con pase opcional de mejora visual en modo API Directa.
- **Paquetes `.polydeck.json` y Complemento Live Link** — Exporta/importa proyectos completos e instala `addon/polydeck_bridge.py` en Blender para sincronización en vivo.
- **Interfaz en 4 Idiomas** — Inglés, Turco, Español y Ruso integrados.

---

## Inicio Rápido

```bash
# 1. Configurar backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r backend/requirements.txt

# 2. Compilar frontend
cd frontend && npm install && npm run build && cd ..

# 3. Iniciar Polydeck (abre http://127.0.0.1:8000)
python run.py
```

En Windows también puedes hacer doble clic en `start.bat`.

---

## Pruebas

```bash
pytest backend/tests -v
```

---

## Licencia

MIT
