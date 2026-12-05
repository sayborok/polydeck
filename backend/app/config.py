from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parents[2]
WORKSPACE_DIR = ROOT_DIR / "workspace"
PROJECTS_DIR = WORKSPACE_DIR / "projects"
DB_PATH = WORKSPACE_DIR / "polydeck.db"
SETTINGS_PATH = WORKSPACE_DIR / "settings.json"
FRONTEND_DIST_DIR = ROOT_DIR / "frontend" / "dist"


def ensure_workspace() -> None:
    WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)


DEFAULT_SETTINGS: dict[str, Any] = {
    "blender_path": "",
    "provider": "gemini",
    "model": "gemini-2.5-pro",
    "api_keys": {
        "gemini": "",
        "openai": "",
        "anthropic": "",
        "openrouter": "",
    },
    "ollama_base_url": "http://localhost:11434/v1",
    "openai_base_url": "https://api.openai.com/v1",
    "max_repair_attempts": 2,
    "timeout_seconds": 120,
}


def load_settings() -> dict[str, Any]:
    ensure_workspace()
    data = json.loads(json.dumps(DEFAULT_SETTINGS))
    if SETTINGS_PATH.exists():
        try:
            saved = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                for key, value in saved.items():
                    if key == "api_keys" and isinstance(value, dict):
                        data["api_keys"].update(value)
                    else:
                        data[key] = value
        except (OSError, json.JSONDecodeError):
            pass

    # Allow env var fallbacks without overwriting explicit saved values
    env_map = {
        "gemini": "GEMINI_API_KEY",
        "openai": "OPENAI_API_KEY",
        "anthropic": "ANTHROPIC_API_KEY",
        "openrouter": "OPENROUTER_API_KEY",
    }
    for provider, env_var in env_map.items():
        if not data["api_keys"].get(provider) and os.getenv(env_var):
            data["api_keys"][provider] = os.getenv(env_var, "")

    return data


def save_settings(updates: dict[str, Any]) -> dict[str, Any]:
    current = load_settings()
    for key, value in updates.items():
        if value is None:
            continue
        if key == "api_keys" and isinstance(value, dict):
            for p_key, p_val in value.items():
                if p_val is not None:
                    current["api_keys"][p_key] = p_val
        else:
            current[key] = value

    ensure_workspace()
    SETTINGS_PATH.write_text(json.dumps(current, indent=2), encoding="utf-8")
    return current
