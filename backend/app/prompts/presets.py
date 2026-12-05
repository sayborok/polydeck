from __future__ import annotations

from typing import Any

STYLE_PRESETS: dict[str, dict[str, Any]] = {
    "low_poly": {
        "id": "low_poly",
        "label": "Low-Poly",
        "short": "Faceted flat-shaded game asset",
        "guidance": (
            "Use clean, faceted low-poly geometry (6-12 segments on cylinders/spheres, "
            "flat shading with smooth=False, crisp silhouettes, bold matte color blocks)."
        ),
    },
    "stylized": {
        "id": "stylized",
        "label": "Stylized",
        "short": "Clean proportions, soft bevels, vibrant palette",
        "guidance": (
            "Use stylized proportions with slight exaggeration, clean beveled edges "
            "(width 0.01-0.03), smooth shading on curved parts, and rich, readable PBR materials."
        ),
    },
    "realistic_pbr": {
        "id": "realistic_pbr",
        "label": "Realistic PBR",
        "short": "True-to-life proportions & physical materials",
        "guidance": (
            "Use accurate real-world proportions, higher segment counts (32-48), subtle "
            "bevels on every manufactured edge, and physically plausible roughness/metallic/IOR values."
        ),
    },
    "hard_surface": {
        "id": "hard_surface",
        "label": "Hard-Surface",
        "short": "Mechanical, industrial, chamfers & panels",
        "guidance": (
            "Build layered mechanical sub-assemblies: chassis, panels, vents, fasteners, "
            "beveled chamfers, boolean cutouts where needed, and contrasting matte/metallic finishes."
        ),
    },
    "architectural": {
        "id": "architectural",
        "label": "Architectural",
        "short": "Clean structural geometry & real-world scale",
        "guidance": (
            "Use crisp architectural proportions aligned to a ground plane (Z=0), distinct "
            "structural elements (slabs, columns, frames, glazing with transmission), and neutral materials."
        ),
    },
    "voxel": {
        "id": "voxel",
        "label": "Voxel",
        "short": "Grid-aligned blocky cubic construction",
        "guidance": (
            "Construct the entire model exclusively from uniform grid-aligned cubes on a "
            "fixed voxel step (e.g. 0.1m), using crisp flat colors and no smooth shading."
        ),
    },
    "sculpt_clay": {
        "id": "sculpt_clay",
        "label": "Clay / Sculpt",
        "short": "Organic subdivided forms with matte clay look",
        "guidance": (
            "Compose organic forms using smooth spheres, lathed profiles, and subdivision "
            "surfaces (add_subsurf), shaded with a uniform warm studio clay material (roughness ~0.65)."
        ),
    },
}

DETAIL_GUIDANCE: dict[str, str] = {
    "draft": "Keep geometry lightweight and fast (5-12 distinct parts, simple silhouettes).",
    "standard": "Build a well-detailed multi-part asset (12-30 distinct parts with secondary details).",
    "high": "Build a richly detailed hero asset (25-60 parts with trim, fasteners, bevels, and layered sub-parts).",
}


def list_styles() -> list[dict[str, Any]]:
    return [
        {"id": v["id"], "label": v["label"], "short": v["short"]}
        for v in STYLE_PRESETS.values()
    ]
