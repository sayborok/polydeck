from __future__ import annotations

import json
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..config import PROJECTS_DIR, load_settings
from .locator import find_blender_executable
from .sandbox import validate_script

ENTRY_SCRIPT = Path(__file__).resolve().parent / "blender_entry.py"


@dataclass
class RunResult:
    ok: bool
    stats: dict[str, Any] = field(default_factory=dict)
    exported: list[str] = field(default_factory=list)
    duration_ms: int = 0
    logs: str = ""
    error: str | None = None


def _run_blender_job(
    blender_exe: str,
    job: dict[str, Any],
    work_dir: Path,
    timeout_seconds: int,
) -> RunResult:
    job_path = work_dir / "job.json"
    result_path = work_dir / "result.json"
    if result_path.exists():
        result_path.unlink()

    job["result_path"] = str(result_path)
    job_path.write_text(json.dumps(job, indent=2), encoding="utf-8")

    cmd = [
        blender_exe,
        "--background",
        "--factory-startup",
        "--python-exit-code",
        "1",
        "--python",
        str(ENTRY_SCRIPT),
        "--",
        "--job",
        str(job_path),
    ]

    t0 = time.perf_counter()
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired:
        duration_ms = int((time.perf_counter() - t0) * 1000)
        return RunResult(
            ok=False,
            duration_ms=duration_ms,
            error=f"Blender build timed out after {timeout_seconds}s.",
        )
    except OSError as exc:
        duration_ms = int((time.perf_counter() - t0) * 1000)
        return RunResult(
            ok=False,
            duration_ms=duration_ms,
            error=f"Failed to launch Blender: {exc}",
        )

    duration_ms = int((time.perf_counter() - t0) * 1000)
    combined_logs = "\n".join(
        part for part in (proc.stdout.strip(), proc.stderr.strip()) if part
    )

    if result_path.exists():
        try:
            payload = json.loads(result_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            payload = {}
        if payload.get("ok"):
            return RunResult(
                ok=True,
                stats=payload.get("stats", {}),
                exported=payload.get("exported", []),
                duration_ms=duration_ms,
                logs=combined_logs,
            )
        err_text = payload.get("traceback") or payload.get("error") or "Blender execution failed."
        return RunResult(
            ok=False,
            duration_ms=duration_ms,
            logs=combined_logs,
            error=err_text,
        )

    return RunResult(
        ok=False,
        duration_ms=duration_ms,
        logs=combined_logs,
        error=f"Blender exited with code {proc.returncode} without writing a result.",
    )


def build_project_in_blender(
    *,
    project_id: str,
    code: str,
    formats: list[str] | None = None,
) -> RunResult:
    sandbox = validate_script(code)
    if not sandbox.ok:
        return RunResult(
            ok=False,
            error="Sandbox validation failed:\n" + "\n".join(sandbox.violations),
        )

    settings = load_settings()
    blender_exe = find_blender_executable(settings.get("blender_path", ""))
    if not blender_exe:
        return RunResult(
            ok=False,
            error="Blender executable not found. Configure the path in Settings.",
        )

    project_dir = PROJECTS_DIR / project_id
    project_dir.mkdir(parents=True, exist_ok=True)
    script_path = project_dir / "scene.py"
    script_path.write_text(code, encoding="utf-8")

    job = {
        "mode": "build",
        "script_path": str(script_path),
        "output_dir": str(project_dir),
        "formats": formats or ["glb", "blend"],
        "render_thumbnail": True,
    }
    return _run_blender_job(
        blender_exe,
        job,
        project_dir,
        timeout_seconds=int(settings.get("timeout_seconds", 120)),
    )


def render_project_views(
    project_id: str,
    views: list[str] | None = None,
    resolution: int = 640,
) -> list[str]:
    project_dir = PROJECTS_DIR / project_id
    blend_path = project_dir / "model.blend"
    if not blend_path.is_file():
        raise FileNotFoundError("Project does not have a saved .blend file to render.")

    settings = load_settings()
    blender_exe = find_blender_executable(settings.get("blender_path", ""))
    if not blender_exe:
        raise RuntimeError("Blender executable not found.")

    target_views = views or ["iso", "front", "side", "top"]
    res = _run_blender_job(
        blender_exe,
        {
            "mode": "render_views",
            "blend_path": str(blend_path),
            "output_dir": str(project_dir),
            "views": target_views,
            "resolution": resolution,
        },
        project_dir,
        timeout_seconds=int(settings.get("timeout_seconds", 120)),
    )
    if not res.ok:
        raise RuntimeError(res.error or "Failed to render studio views.")
    return [v for v in target_views if (project_dir / f"render_{v}.png").is_file()]


def export_project_format(project_id: str, fmt: str) -> Path:
    project_dir = PROJECTS_DIR / project_id
    target = project_dir / f"model.{fmt}"
    if target.is_file():
        return target

    blend_path = project_dir / "model.blend"
    if not blend_path.is_file():
        raise FileNotFoundError("Project does not have a saved .blend file to export from.")

    settings = load_settings()
    blender_exe = find_blender_executable(settings.get("blender_path", ""))
    if not blender_exe:
        raise RuntimeError("Blender executable not found.")

    res = _run_blender_job(
        blender_exe,
        {
            "mode": "export_only",
            "blend_path": str(blend_path),
            "output_dir": str(project_dir),
            "formats": [fmt],
        },
        project_dir,
        timeout_seconds=int(settings.get("timeout_seconds", 120)),
    )
    if not res.ok or not target.is_file():
        raise RuntimeError(res.error or f"Failed to export .{fmt}")
    return target


def list_project_exports(project_id: str) -> list[str]:
    project_dir = PROJECTS_DIR / project_id
    if not project_dir.is_dir():
        return []
    found = []
    for fmt in ("glb", "blend", "obj", "fbx", "stl"):
        if (project_dir / f"model.{fmt}").is_file():
            found.append(fmt)
    return found


def open_project_in_blender(project_id: str) -> None:
    project_dir = PROJECTS_DIR / project_id
    blend_path = project_dir / "model.blend"
    if not blend_path.is_file():
        raise FileNotFoundError("No .blend file found for this project.")

    settings = load_settings()
    blender_exe = find_blender_executable(settings.get("blender_path", ""))
    if not blender_exe:
        raise RuntimeError("Blender executable not found.")

    subprocess.Popen([blender_exe, str(blend_path)])
