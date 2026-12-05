from __future__ import annotations

import re

from .presets import DETAIL_GUIDANCE, STYLE_PRESETS

_CODE_FENCE_RE = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)

MESHKIT_SPEC = """You are generating a Blender Python script for Polydeck.
Target Blender version: {blender_version}

STRICT OUTPUT CONTRACT:
1. Return ONLY a single ```python code block containing valid Python. No explanations outside the block.
2. Define a top-level function `def build_scene(mk):` (the runner clears the scene, calls `build_scene(meshkit)`, applies modifiers, and exports `.glb`/`.blend` automatically).
3. Do NOT import `os`, `sys`, `subprocess`, `pathlib`, `shutil`, or call `open()`, `eval()`, `exec()`, or `bpy.ops.wm.save_as_mainfile`.
4. Allowed imports: `bpy`, `bmesh`, `math`, `mathutils`, `random`, `colorsys`, `itertools`.
5. Keep the model centered around X=0, Y=0 and resting on the ground plane Z=0.
6. Prefer the `mk` (meshkit) helpers and `bmesh` over context-sensitive `bpy.ops` calls so the script runs reliably in headless mode.
7. Optionally expose 2-4 key dimensions at the top of the file using `# @param name default min max` followed by `name = default` so users can tweak them live with sliders.

AVAILABLE `mk` (meshkit) HELPERS:
- `mk.make_material(name, color=(r,g,b,1), metallic=0.0, roughness=0.45, specular=0.5, emission_color=None, emission_strength=0.0, transmission=0.0, ior=1.45, coat=0.0, alpha=1.0)`
- `mk.add_box(name, size=(sx,sy,sz), location=(x,y,z), rotation=(rx,ry,rz), material=mat, bevel=0.0, bevel_segments=2, collection=None)`
- `mk.add_cylinder(name, radius=0.5, depth=1.0, segments=24, location=(x,y,z), rotation=(rx,ry,rz), material=mat, smooth=True, collection=None)`
- `mk.add_cone(name, radius1=0.5, radius2=0.0, depth=1.0, segments=24, location=(x,y,z), rotation=(rx,ry,rz), material=mat, smooth=True, collection=None)`
- `mk.add_sphere(name, radius=0.5, segments=24, ring_count=16, location=(x,y,z), scale=(1,1,1), material=mat, smooth=True, collection=None)`
- `mk.add_torus(name, major_radius=0.5, minor_radius=0.15, major_segments=32, minor_segments=16, location=(x,y,z), rotation=(rx,ry,rz), material=mat, smooth=True, collection=None)`
- `mk.add_lathe(name, profile_rz=[(r0,z0), (r1,z1), ...], segments=32, location=(x,y,z), rotation=(rx,ry,rz), material=mat, smooth=True, cap_bottom=True, cap_top=True, collection=None)`
- `mk.create_mesh(name, bm, location=(0,0,0), rotation=(0,0,0), scale=(1,1,1), material=mat, smooth=False, collection=None)`
- `mk.add_bevel(obj, width=0.02, segments=2)` | `mk.add_subsurf(obj, levels=2)` | `mk.add_solidify(obj, thickness=0.02)` | `mk.add_array(obj, count, offset=(1,0,0), relative=True)`
- `mk.boolean_op(target, cutter, operation="DIFFERENCE", hide_cutter=True)`
- `mk.set_smooth(obj, True)` | `mk.assign_material(obj, mat)`
"""


def compose_prompt(
    *,
    prompt: str,
    style: str = "stylized",
    detail: str = "standard",
    scale_meters: float = 1.0,
    color_notes: str = "",
    blender_version: str = "4.x / 5.x",
    has_reference_image: bool = False,
    reference_image_count: int = 0,
    base_code: str | None = None,
    refine_instruction: str | None = None,
) -> tuple[str, str]:
    preset = STYLE_PRESETS.get(style, STYLE_PRESETS["stylized"])
    detail_text = DETAIL_GUIDANCE.get(detail, DETAIL_GUIDANCE["standard"])

    sections = [
        MESHKIT_SPEC.format(blender_version=blender_version),
        f"STYLE ({preset['label']}): {preset['guidance']}",
        f"DETAIL BUDGET ({detail}): {detail_text}",
        f"TARGET SCALE: Largest overall dimension roughly {scale_meters:.2f} meters.",
    ]

    if color_notes.strip():
        sections.append(f"COLOR & MATERIAL NOTES: {color_notes.strip()}")

    if has_reference_image or reference_image_count > 0:
        if reference_image_count > 1:
            sections.append(
                f"REFERENCE IMAGES ({reference_image_count} views attached): Cross-reference "
                "all attached views (e.g. front, side, top) to match 3D depth, silhouette, "
                "part alignment, and dominant material colors."
            )
        else:
            sections.append(
                "REFERENCE IMAGE: Match the overall silhouette, proportions, part layout, "
                "and dominant material colors shown in the attached reference image."
            )

    if base_code and refine_instruction:
        sections.append(
            "TASK — MODIFY EXISTING MODEL:\n"
            f"Original description: {prompt.strip()}\n"
            f"Requested changes: {refine_instruction.strip()}\n\n"
            "Keep the existing structure intact except where changes are requested.\n"
            f"EXISTING CODE:\n```python\n{base_code.strip()}\n```"
        )
    else:
        sections.append(f"MODEL DESCRIPTION:\n{prompt.strip()}")

    return "\n\n".join(sections), preset["label"]


def compose_fix_prompt(
    *,
    code: str,
    error_log: str,
    original_prompt: str = "",
    blender_version: str = "4.x / 5.x",
) -> str:
    parts = [
        f"The following Polydeck Blender ({blender_version}) script failed during headless execution.",
        "Fix the error and return ONLY the corrected ```python code block defining `def build_scene(mk):`.",
    ]
    if original_prompt.strip():
        parts.append(f"ORIGINAL REQUEST:\n{original_prompt.strip()}")
    parts.append(f"ERROR TRACEBACK:\n```\n{error_log.strip()[-3000:]}\n```")
    parts.append(f"BROKEN SCRIPT:\n```python\n{code.strip()}\n```")
    return "\n\n".join(parts)


def compose_visual_critique_prompt(
    *,
    code: str,
    original_prompt: str,
    style_label: str,
    blender_version: str = "4.x / 5.x",
) -> str:
    return "\n\n".join(
        [
            f"The attached isometric preview image was rendered in Blender ({blender_version}) from your script below.",
            f"ORIGINAL GOAL ({style_label}): {original_prompt.strip()}",
            "Critically inspect the rendered silhouette, part proportions, alignment (no floating or intersecting parts), and material contrast.",
            "Improve the script to fix any visual weaknesses and return ONLY the updated ```python code block defining `def build_scene(mk):`.",
            f"CURRENT SCRIPT:\n```python\n{code.strip()}\n```",
        ]
    )


def extract_python_code(raw_output: str) -> str:
    text = raw_output.strip()
    matches = _CODE_FENCE_RE.findall(text)
    if matches:
        # Prefer the block that defines build_scene, else the longest block
        for block in matches:
            if "def build_scene" in block:
                return block.strip()
        return max(matches, key=len).strip()
    return text
