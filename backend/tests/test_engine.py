from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.blender.locator import find_blender_executable, get_blender_version
from backend.app.blender.runner import build_project_in_blender
from backend.app.blender.sandbox import validate_script
from backend.app.config import PROJECTS_DIR
from backend.app.prompts.builder import compose_prompt, extract_python_code
from backend.app.prompts.samples import SAMPLE_MODELS


def test_sandbox_allows_safe_scene():
    code = """
import math
import bpy

def build_scene(mk):
    mat = mk.make_material("Steel", (0.7, 0.72, 0.75, 1.0), metallic=0.9, roughness=0.25)
    mk.add_box("Base", size=(1.0, 1.0, 0.2), location=(0, 0, 0.1), material=mat, bevel=0.02)
"""
    res = validate_script(code)
    assert res.ok, res.violations


def test_sandbox_blocks_dangerous_code():
    bad_samples = [
        "import os\nos.system('whoami')",
        "import subprocess\nsubprocess.run(['dir'])",
        "def build_scene(mk):\n    open('secret.txt', 'w').write('x')",
        "def build_scene(mk):\n    eval('1+1')",
        "def build_scene(mk):\n    ().__class__.__bases__[0].__subclasses__()",
    ]
    for sample in bad_samples:
        res = validate_script(sample)
        assert not res.ok, f"Expected sandbox to reject: {sample}"


def test_extract_python_code_from_markdown():
    raw = """Here is your model:

```python
def build_scene(mk):
    mk.add_box("Cube", size=(1, 1, 1), location=(0, 0, 0.5))
```

Enjoy!"""
    extracted = extract_python_code(raw)
    assert extracted.startswith("def build_scene(mk):")
    assert "Enjoy!" not in extracted


def test_compose_prompt_contains_style_and_contract():
    text, label = compose_prompt(
        prompt="A minimal desk lamp",
        style="hard_surface",
        detail="high",
        scale_meters=0.5,
        blender_version="5.3.0",
    )
    assert label == "Hard-Surface"
    assert "5.3.0" in text
    assert "def build_scene(mk):" in text
    assert "A minimal desk lamp" in text


def test_real_blender_headless_build():
    exe = find_blender_executable()
    assert exe is not None, "Blender executable was not detected"
    version = get_blender_version(exe)
    assert version is not None

    sample_script = """
import math

def build_scene(mk):
    body_mat = mk.make_material("Ceramic", (0.85, 0.82, 0.76, 1.0), roughness=0.35)
    accent_mat = mk.make_material("Brass", (0.82, 0.65, 0.28, 1.0), metallic=0.95, roughness=0.25)

    profile = [
        (0.0, 0.0),
        (0.18, 0.0),
        (0.22, 0.12),
        (0.16, 0.35),
        (0.10, 0.50),
        (0.12, 0.56),
    ]
    mk.add_lathe("VaseBody", profile, segments=32, material=body_mat, smooth=True)
    mk.add_torus("RimRing", major_radius=0.115, minor_radius=0.012, location=(0, 0, 0.55), material=accent_mat)
"""
    test_id = "_pytest_vase"
    try:
        res = build_project_in_blender(
            project_id=test_id,
            code=sample_script,
            formats=["glb", "blend"],
        )
        assert res.ok, f"Blender build failed: {res.error}\nLogs:\n{res.logs}"
        assert res.stats["objects"] >= 2
        assert res.stats["vertices"] > 100
        assert res.stats["faces"] > 100
        assert (PROJECTS_DIR / test_id / "model.glb").is_file()
        assert (PROJECTS_DIR / test_id / "model.blend").is_file()
    finally:
        shutil.rmtree(PROJECTS_DIR / test_id, ignore_errors=True)


def test_all_five_samples_build_in_blender():
    assert len(SAMPLE_MODELS) == 5
    for sample in SAMPLE_MODELS:
        sb = validate_script(sample["code"])
        assert sb.ok, f"Sample {sample['id']} failed sandbox: {sb.violations}"
        pid = f"_pytest_sample_{sample['id']}"
        try:
            res = build_project_in_blender(
                project_id=pid,
                code=sample["code"],
                formats=["glb"],
            )
            assert res.ok, f"Sample {sample['id']} failed in Blender: {res.error}"
            assert res.stats["objects"] >= 2
            assert (PROJECTS_DIR / pid / "model.glb").is_file()
        finally:
            shutil.rmtree(PROJECTS_DIR / pid, ignore_errors=True)
