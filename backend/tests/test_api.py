from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.main import app


def test_api_health_and_settings():
    with TestClient(app) as client:
        res = client.get("/api/health")
        assert res.status_code == 200
        body = res.json()
        assert body["status"] == "ok"
        assert body["blender_found"] is True

        s_res = client.get("/api/settings")
        assert s_res.status_code == 200
        s_body = s_res.json()
        assert len(s_body["styles"]) == 7


def test_api_compose_and_build_roundtrip():
    with TestClient(app) as client:
        c_res = client.post(
            "/api/prompt/compose",
            json={
                "prompt": "A minimalist table lamp",
                "style": "stylized",
                "detail": "draft",
                "scale_meters": 0.45,
                "color_notes": "warm brass and matte cream",
                "has_reference_image": False,
            },
        )
        assert c_res.status_code == 200
        assert "def build_scene(mk):" in c_res.json()["composed_prompt"]

        sample_code = """```python
# @param height 0.6 0.2 1.5
height = 0.6

def build_scene(mk):
    mat = mk.make_material("Stone", (0.7, 0.7, 0.72, 1.0), roughness=0.6)
    mk.add_box("Pedestal", size=(0.4, 0.4, height), location=(0, 0, height * 0.5), material=mat, bevel=0.02)
```"""
        b_res = client.post(
            "/api/build",
            json={
                "raw_output": sample_code,
                "prompt": "Stone pedestal",
                "style": "architectural",
                "detail": "draft",
            },
        )
        assert b_res.status_code == 200
        data = b_res.json()
        assert data["ok"] is True, data.get("error")
        assert data["glb_url"] is not None
        assert data["stats"]["objects"] == 1
        assert data["stats"]["health"]["is_manifold"] is True
        assert data["stats"]["health"]["print_ready"] is True
        assert len(data["stats"]["outliner"]) == 1
        assert len(data["params"]) == 1
        assert data["params"][0]["name"] == "height"
        pid = data["project_id"]

        # Verify GLB download works
        glb_res = client.get(data["glb_url"])
        assert glb_res.status_code == 200
        assert len(glb_res.content) > 200

        # Verify parametric rebuild works
        p_res = client.post(
            "/api/build/params",
            json={
                "code": data["code"],
                "overrides": {"height": 1.2},
                "prompt": "Stone pedestal",
                "style": "architectural",
                "detail": "draft",
                "project_id": pid,
            },
        )
        assert p_res.status_code == 200
        p_data = p_res.json()
        assert p_data["ok"] is True
        assert p_data["stats"]["dimensions"][2] > 1.0

        # Verify bundle & add-on endpoints
        bundle_res = client.get(f"/api/projects/{pid}/bundle")
        assert bundle_res.status_code == 200
        assert bundle_res.json()["format"] == "polydeck-bundle"

        addon_res = client.get("/api/addon/polydeck_bridge.py")
        assert addon_res.status_code == 200
        assert "POLYDECK_PT_panel" in addon_res.text

        # Clean up test project
        del_res = client.delete(f"/api/projects/{pid}")
        assert del_res.status_code == 200
