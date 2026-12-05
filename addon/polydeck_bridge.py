bl_info = {
    "name": "Polydeck Live Link",
    "author": "Polydeck",
    "version": (0, 1, 0),
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar > Polydeck",
    "description": "Import or live-sync 3D models built in the local Polydeck web studio.",
    "category": "Import-Export",
}

import json
import tempfile
import urllib.request
from pathlib import Path

import bpy

_STATE = {
    "live": False,
    "last_stamp": "",
}


def _fetch_latest_project(base_url: str):
    url = base_url.rstrip("/") + "/api/projects"
    with urllib.request.urlopen(url, timeout=4) as resp:
        items = json.loads(resp.read().decode("utf-8"))
    for item in items:
        if item.get("status") == "ok" and item.get("glb_url"):
            return item
    return None


def _clear_polydeck_collection():
    col = bpy.data.collections.get("Polydeck")
    if col is None:
        col = bpy.data.collections.new("Polydeck")
        bpy.context.scene.collection.children.link(col)
        return col
    for obj in list(col.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    return col


def _import_project_glb(base_url: str, project: dict) -> str:
    glb_url = base_url.rstrip("/") + project["glb_url"]
    tmp_path = Path(tempfile.gettempdir()) / f"polydeck_live_{project['id']}.glb"
    urllib.request.urlretrieve(glb_url, str(tmp_path))

    col = _clear_polydeck_collection()
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(tmp_path))
    after = set(bpy.data.objects)

    for obj in after - before:
        for existing_col in list(obj.users_collection):
            existing_col.objects.unlink(obj)
        col.objects.link(obj)

    return project.get("title") or project["id"]


def _live_timer():
    if not _STATE["live"]:
        return None
    scene = bpy.context.scene
    base_url = getattr(scene, "polydeck_url", "http://127.0.0.1:8000")
    try:
        latest = _fetch_latest_project(base_url)
        if latest:
            stamp = f"{latest['id']}::{latest['updated_at']}"
            if stamp != _STATE["last_stamp"]:
                _import_project_glb(base_url, latest)
                _STATE["last_stamp"] = stamp
    except Exception as exc:  # noqa: BLE001
        print(f"[Polydeck Live Link] sync check skipped: {exc}")
    return 2.5


class POLYDECK_OT_import_latest(bpy.types.Operator):
    bl_idname = "polydeck.import_latest"
    bl_label = "Import Latest Build"
    bl_description = "Fetch the newest build from Polydeck into the Polydeck collection"

    def execute(self, context):
        base_url = context.scene.polydeck_url
        try:
            latest = _fetch_latest_project(base_url)
            if not latest:
                self.report({"WARNING"}, "No completed builds found in Polydeck.")
                return {"CANCELLED"}
            title = _import_project_glb(base_url, latest)
            _STATE["last_stamp"] = f"{latest['id']}::{latest['updated_at']}"
            self.report({"INFO"}, f"Imported '{title}' from Polydeck.")
            return {"FINISHED"}
        except Exception as exc:  # noqa: BLE001
            self.report({"ERROR"}, f"Polydeck connection failed: {exc}")
            return {"CANCELLED"}


class POLYDECK_OT_toggle_live(bpy.types.Operator):
    bl_idname = "polydeck.toggle_live"
    bl_label = "Toggle Live Sync"
    bl_description = "Automatically sync new Polydeck builds into this Blender scene"

    def execute(self, context):
        _STATE["live"] = not _STATE["live"]
        if _STATE["live"]:
            if not bpy.app.timers.is_registered(_live_timer):
                bpy.app.timers.register(_live_timer, first_interval=0.5)
            self.report({"INFO"}, "Polydeck Live Sync enabled.")
        else:
            if bpy.app.timers.is_registered(_live_timer):
                bpy.app.timers.unregister(_live_timer)
            self.report({"INFO"}, "Polydeck Live Sync paused.")
        return {"FINISHED"}


class POLYDECK_PT_panel(bpy.types.Panel):
    bl_label = "Polydeck"
    bl_idname = "POLYDECK_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Polydeck"

    def draw(self, context):
        layout = self.layout
        layout.prop(context.scene, "polydeck_url", text="Server")
        layout.operator("polydeck.import_latest", icon="IMPORT")
        label = "Stop Live Sync" if _STATE["live"] else "Start Live Sync"
        icon = "PAUSE" if _STATE["live"] else "PLAY"
        layout.operator("polydeck.toggle_live", text=label, icon=icon)


classes = (
    POLYDECK_OT_import_latest,
    POLYDECK_OT_toggle_live,
    POLYDECK_PT_panel,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.polydeck_url = bpy.props.StringProperty(
        name="Polydeck URL",
        default="http://127.0.0.1:8000",
    )


def unregister():
    _STATE["live"] = False
    if bpy.app.timers.is_registered(_live_timer):
        bpy.app.timers.unregister(_live_timer)
    if hasattr(bpy.types.Scene, "polydeck_url"):
        del bpy.types.Scene.polydeck_url
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
