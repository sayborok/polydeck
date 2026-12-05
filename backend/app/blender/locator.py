from __future__ import annotations

import os
import platform
import re
import shutil
import subprocess
from pathlib import Path

_VERSION_RE = re.compile(r"Blender\s+(\d+\.\d+(?:\.\d+)?)", re.IGNORECASE)


def find_blender_executable(configured_path: str = "") -> str | None:
    if configured_path:
        candidate = Path(configured_path).expanduser()
        if candidate.is_file():
            return str(candidate)

    env_path = os.getenv("BLENDER_PATH", "").strip()
    if env_path and Path(env_path).is_file():
        return env_path

    on_path = shutil.which("blender")
    if on_path:
        return on_path

    system = platform.system()
    candidates: list[Path] = []

    if system == "Windows":
        for root in (
            Path("C:/Program Files/Blender Foundation"),
            Path("C:/Program Files (x86)/Blender Foundation"),
            Path.home() / "AppData/Local/Programs/Blender Foundation",
        ):
            if root.is_dir():
                candidates.extend(root.glob("Blender */blender.exe"))
        # Pick highest version folder first
        candidates.sort(key=lambda p: p.parent.name, reverse=True)
    elif system == "Darwin":
        candidates.append(Path("/Applications/Blender.app/Contents/MacOS/Blender"))
        candidates.append(Path.home() / "Applications/Blender.app/Contents/MacOS/Blender")
    else:
        for p in ("/usr/bin/blender", "/usr/local/bin/blender", "/snap/bin/blender"):
            candidates.append(Path(p))

    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)

    return None


def get_blender_version(executable: str) -> str | None:
    try:
        proc = subprocess.run(
            [executable, "--version"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        output = (proc.stdout or "") + "\n" + (proc.stderr or "")
        match = _VERSION_RE.search(output)
        if match:
            return match.group(1)
    except (OSError, subprocess.SubprocessError):
        return None
    return None
