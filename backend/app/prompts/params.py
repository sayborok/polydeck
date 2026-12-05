from __future__ import annotations

import re
from typing import Any

# Matches:
#   # @param height 0.5 0.1 2.0
#   # @param segments 32 8 64 int
#   # @param color #d4a373 color
_PARAM_LINE_RE = re.compile(
    r"^\s*#\s*@param\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+([^\r\n]+)$",
    re.MULTILINE,
)


def parse_params(code: str) -> list[dict[str, Any]]:
    """Extract @param annotations and their current assigned values from a scene script."""
    params: list[dict[str, Any]] = []
    seen: set[str] = set()

    for match in _PARAM_LINE_RE.finditer(code):
        name = match.group(1)
        if name in seen:
            continue
        seen.add(name)
        tokens = match.group(2).strip().split()
        if not tokens:
            continue

        # Detect color param: # @param accent #e57c3a color
        if tokens[0].startswith("#") or (len(tokens) >= 2 and tokens[-1].lower() == "color"):
            default_hex = tokens[0] if tokens[0].startswith("#") else "#cccccc"
            current = _find_current_str_value(code, name) or default_hex
            params.append(
                {
                    "name": name,
                    "type": "color",
                    "value": current,
                    "default": default_hex,
                }
            )
            continue

        # Numeric param: # @param radius 0.25 0.05 1.0 [int|float]
        try:
            default_val = float(tokens[0])
            min_val = float(tokens[1]) if len(tokens) > 1 else round(default_val * 0.2, 4)
            max_val = float(tokens[2]) if len(tokens) > 2 else round(default_val * 2.5, 4)
            is_int = (len(tokens) > 3 and tokens[3].lower() == "int") or (
                "." not in tokens[0] and (len(tokens) <= 1 or "." not in tokens[1])
            )
            current_num = _find_current_num_value(code, name)
            val = current_num if current_num is not None else default_val
            if is_int:
                val = int(round(val))
                default_val = int(round(default_val))
                min_val = int(round(min_val))
                max_val = int(round(max_val))
            params.append(
                {
                    "name": name,
                    "type": "int" if is_int else "float",
                    "value": val,
                    "default": default_val,
                    "min": min_val,
                    "max": max_val,
                    "step": 1 if is_int else round(max((max_val - min_val) / 50.0, 0.005), 4),
                }
            )
        except ValueError:
            continue

    return params


def _find_current_num_value(code: str, name: str) -> float | None:
    pattern = re.compile(rf"^\s*{re.escape(name)}\s*=\s*(-?\d+(?:\.\d+)?)\b", re.MULTILINE)
    m = pattern.search(code)
    if m:
        try:
            return float(m.group(1))
        except ValueError:
            return None
    return None


def _find_current_str_value(code: str, name: str) -> str | None:
    pattern = re.compile(rf"""^\s*{re.escape(name)}\s*=\s*["'](#[0-9a-fA-F]{{6}})["']""", re.MULTILINE)
    m = pattern.search(code)
    return m.group(1) if m else None


def apply_param_values(code: str, overrides: dict[str, Any]) -> str:
    """Update top-level variable assignments matching @param names."""
    updated = code
    for name, value in overrides.items():
        if not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", name):
            continue
        if isinstance(value, str) and value.startswith("#"):
            pattern = re.compile(
                rf"""^(\s*{re.escape(name)}\s*=\s*)["']#[0-9a-fA-F]{{6}}["']""",
                re.MULTILINE,
            )
            updated, count = pattern.subn(rf'\1"{value}"', updated, count=1)
        elif isinstance(value, (int, float)):
            formatted = str(int(value)) if isinstance(value, int) else f"{float(value):.4f}".rstrip("0").rstrip(".")
            pattern = re.compile(
                rf"^(\s*{re.escape(name)}\s*=\s*)-?\d+(?:\.\d+)?\b",
                re.MULTILINE,
            )
            updated, count = pattern.subn(rf"\g<1>{formatted}", updated, count=1)
        else:
            count = 0

        # If variable wasn't assigned yet, insert right after its @param comment
        if count == 0:
            comment_pat = re.compile(
                rf"(^\s*#\s*@param\s+{re.escape(name)}\b[^\r\n]*$)",
                re.MULTILINE,
            )
            literal = f'"{value}"' if isinstance(value, str) else str(value)
            updated = comment_pat.sub(rf"\1\n{name} = {literal}", updated, count=1)

    return updated
