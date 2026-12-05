from __future__ import annotations

import re
import time
from typing import Any

import httpx

from ..config import load_settings

_DATA_URL_RE = re.compile(r"^data:([^;]+);base64,(.+)$", re.DOTALL)

DEFAULT_MODELS: dict[str, str] = {
    "gemini": "gemini-2.5-pro",
    "openai": "gpt-4.1",
    "anthropic": "claude-sonnet-4-20250514",
    "openrouter": "google/gemini-2.5-pro",
    "ollama": "qwen2.5-coder:14b",
}


def _parse_data_url(data_url: str) -> tuple[str, str]:
    match = _DATA_URL_RE.match(data_url.strip())
    if not match:
        raise ValueError("Invalid image data URL format.")
    return match.group(1), match.group(2)


async def generate_with_provider(
    *,
    prompt: str,
    provider: str | None = None,
    model: str | None = None,
    image_data_url: str | None = None,
    image_data_urls: list[str] | None = None,
) -> str:
    settings = load_settings()
    active_provider = (provider or settings.get("provider") or "gemini").lower()
    active_model = (model or settings.get("model") or DEFAULT_MODELS.get(active_provider, "")).strip()
    api_keys: dict[str, str] = settings.get("api_keys", {})

    images: list[str] = []
    if image_data_urls:
        images.extend([u for u in image_data_urls if u])
    if image_data_url and image_data_url not in images:
        images.append(image_data_url)

    if active_provider == "gemini":
        api_key = api_keys.get("gemini", "").strip()
        if not api_key:
            raise ValueError("Gemini API key is not configured. Add it in Settings or use Prompt Relay mode.")
        return await _call_gemini(api_key, active_model, prompt, images)

    if active_provider == "anthropic":
        api_key = api_keys.get("anthropic", "").strip()
        if not api_key:
            raise ValueError("Anthropic API key is not configured. Add it in Settings or use Prompt Relay mode.")
        return await _call_anthropic(api_key, active_model, prompt, images)

    if active_provider in ("openai", "openrouter", "ollama"):
        if active_provider == "openai":
            base_url = settings.get("openai_base_url", "https://api.openai.com/v1").rstrip("/")
            api_key = api_keys.get("openai", "").strip()
            if not api_key:
                raise ValueError("OpenAI API key is not configured. Add it in Settings or use Prompt Relay mode.")
        elif active_provider == "openrouter":
            base_url = "https://openrouter.ai/api/v1"
            api_key = api_keys.get("openrouter", "").strip()
            if not api_key:
                raise ValueError("OpenRouter API key is not configured. Add it in Settings or use Prompt Relay mode.")
        else:
            base_url = settings.get("ollama_base_url", "http://localhost:11434/v1").rstrip("/")
            api_key = "ollama"
        return await _call_openai_compat(base_url, api_key, active_model, prompt, images)

    raise ValueError(f"Unsupported provider: {active_provider}")


async def _call_gemini(
    api_key: str,
    model: str,
    prompt: str,
    images: list[str],
) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    parts: list[dict[str, Any]] = [{"text": prompt}]
    for img in images:
        mime, b64 = _parse_data_url(img)
        parts.append({"inline_data": {"mime_type": mime, "data": b64}})

    payload = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {"temperature": 0.25},
    }
    async with httpx.AsyncClient(timeout=120.0) as client:
        resp = await client.post(url, params={"key": api_key}, json=payload)
        if resp.status_code >= 400:
            raise RuntimeError(f"Gemini API error ({resp.status_code}): {resp.text[:500]}")
        data = resp.json()

    candidates = data.get("candidates") or []
    if not candidates:
        raise RuntimeError("Gemini returned no candidates.")
    text_parts = [
        p.get("text", "")
        for p in candidates[0].get("content", {}).get("parts", [])
        if "text" in p
    ]
    return "\n".join(text_parts).strip()


async def _call_openai_compat(
    base_url: str,
    api_key: str,
    model: str,
    prompt: str,
    images: list[str],
) -> str:
    url = f"{base_url}/chat/completions"
    if images:
        content: Any = [{"type": "text", "text": prompt}] + [
            {"type": "image_url", "image_url": {"url": img}} for img in images
        ]
    else:
        content = prompt

    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": model,
        "temperature": 0.25,
        "messages": [{"role": "user", "content": content}],
    }
    async with httpx.AsyncClient(timeout=120.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code >= 400:
            raise RuntimeError(f"API error ({resp.status_code}): {resp.text[:500]}")
        data = resp.json()

    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError("Provider returned no choices.")
    return (choices[0].get("message", {}).get("content") or "").strip()


async def _call_anthropic(
    api_key: str,
    model: str,
    prompt: str,
    images: list[str],
) -> str:
    url = "https://api.anthropic.com/v1/messages"
    content: list[dict[str, Any]] = []
    for img in images:
        mime, b64 = _parse_data_url(img)
        content.append(
            {
                "type": "image",
                "source": {"type": "base64", "media_type": mime, "data": b64},
            }
        )
    content.append({"type": "text", "text": prompt})

    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    payload = {
        "model": model,
        "max_tokens": 8192,
        "temperature": 0.25,
        "messages": [{"role": "user", "content": content}],
    }
    async with httpx.AsyncClient(timeout=120.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        if resp.status_code >= 400:
            raise RuntimeError(f"Anthropic API error ({resp.status_code}): {resp.text[:500]}")
        data = resp.json()

    blocks = data.get("content") or []
    texts = [b.get("text", "") for b in blocks if b.get("type") == "text"]
    return "\n".join(texts).strip()


async def list_provider_models(
    *,
    provider: str,
    api_key: str | None = None,
    base_url: str | None = None,
) -> dict[str, Any]:
    """Verify credentials and fetch live model list from the selected provider."""
    settings = load_settings()
    active_provider = provider.lower().strip()
    saved_keys: dict[str, str] = settings.get("api_keys", {})
    key = (api_key or "").strip() or saved_keys.get(active_provider, "").strip()

    t0 = time.perf_counter()
    models: list[dict[str, str]] = []

    async with httpx.AsyncClient(timeout=20.0) as client:
        if active_provider == "gemini":
            if not key:
                raise ValueError("Enter a Gemini API key to load available models.")
            resp = await client.get(
                "https://generativelanguage.googleapis.com/v1beta/models",
                params={"key": key, "pageSize": 100},
            )
            if resp.status_code >= 400:
                raise RuntimeError(f"Gemini error ({resp.status_code}): {resp.text[:300]}")
            for m in resp.json().get("models", []):
                methods = m.get("supportedGenerationMethods") or []
                if "generateContent" not in methods:
                    continue
                raw_name = str(m.get("name", ""))
                model_id = raw_name.removeprefix("models/")
                if not model_id or "embedding" in model_id or "aqa" in model_id:
                    continue
                label = m.get("displayName") or model_id
                models.append({"id": model_id, "label": label})
            # Put newest Gemini 2.5 / 3 / 2.0 models first
            models.sort(key=lambda x: x["id"], reverse=True)

        elif active_provider == "openai":
            if not key:
                raise ValueError("Enter an OpenAI API key to load available models.")
            url = (base_url or settings.get("openai_base_url", "https://api.openai.com/v1")).rstrip("/")
            resp = await client.get(
                f"{url}/models",
                headers={"Authorization": f"Bearer {key}"},
            )
            if resp.status_code >= 400:
                raise RuntimeError(f"OpenAI error ({resp.status_code}): {resp.text[:300]}")
            prefixes = ("gpt-", "o1", "o3", "o4", "chatgpt-")
            skip = ("realtime", "audio", "transcribe", "tts", "image", "dall-e", "whisper", "embedding")
            for m in resp.json().get("data", []):
                mid = str(m.get("id", ""))
                if not mid:
                    continue
                if url == "https://api.openai.com/v1":
                    if not mid.startswith(prefixes) or any(s in mid for s in skip):
                        continue
                models.append({"id": mid, "label": mid})
            models.sort(key=lambda x: x["id"], reverse=True)

        elif active_provider == "anthropic":
            if not key:
                raise ValueError("Enter an Anthropic API key to load available models.")
            resp = await client.get(
                "https://api.anthropic.com/v1/models",
                headers={
                    "x-api-key": key,
                    "anthropic-version": "2023-06-01",
                },
                params={"limit": 100},
            )
            if resp.status_code >= 400:
                raise RuntimeError(f"Anthropic error ({resp.status_code}): {resp.text[:300]}")
            for m in resp.json().get("data", []):
                mid = str(m.get("id", ""))
                if mid:
                    models.append({"id": mid, "label": m.get("display_name") or mid})

        elif active_provider == "openrouter":
            if not key:
                raise ValueError("Enter an OpenRouter API key to load available models.")
            resp = await client.get(
                "https://openrouter.ai/api/v1/models",
                headers={"Authorization": f"Bearer {key}"},
            )
            if resp.status_code >= 400:
                raise RuntimeError(f"OpenRouter error ({resp.status_code}): {resp.text[:300]}")
            for m in resp.json().get("data", []):
                mid = str(m.get("id", ""))
                if mid:
                    models.append({"id": mid, "label": m.get("name") or mid})
            models.sort(key=lambda x: x["id"])

        elif active_provider == "ollama":
            url = (base_url or settings.get("ollama_base_url", "http://localhost:11434/v1")).rstrip("/")
            try:
                resp = await client.get(f"{url}/models")
                if resp.status_code < 400:
                    for m in resp.json().get("data", []):
                        mid = str(m.get("id", ""))
                        if mid:
                            models.append({"id": mid, "label": mid})
                else:
                    raise RuntimeError(f"Ollama returned HTTP {resp.status_code}")
            except httpx.HTTPError as exc:
                raise RuntimeError(f"Could not reach Ollama at {url}: {exc}") from exc
        else:
            raise ValueError(f"Unsupported provider: {active_provider}")

    latency_ms = int((time.perf_counter() - t0) * 1000)
    return {
        "ok": True,
        "provider": active_provider,
        "models": models,
        "count": len(models),
        "latency_ms": latency_ms,
    }
