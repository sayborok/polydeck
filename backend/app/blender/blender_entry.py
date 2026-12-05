"""Headless entry script executed inside Blender by Polydeck."""
from __future__ import annotations

import json
import math
import sys
import traceback
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import meshkit  # noqa: E402


def _parse_job_path(argv: list[str]) -> Path:
    if "--" in argv:
        extra = argv[argv.index("--") + 1 :]
    else:
        extra = argv
    for i, token in enumerate(extra):
        if token == "--job" and i + 1 < len(extra):
            return Path(extra[i + 1])
    raise ValueError("Missing --job <path> argument")


def _clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _apply_all_modifiers() -> None:
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in list(bpy.data.objects):
        if obj.type != "MESH" or obj.hide_viewport or obj.hide_render:
            continue
        if len(obj.modifiers) == 0:
            continue
        eval_obj = obj.evaluated_get(depsgraph)
        new_mesh = bpy.data.meshes.new_from_object(
            eval_obj, preserve_all_data_layers=True, depsgraph=depsgraph
        )
        old_mesh = obj.data
        obj.modifiers.clear()
        obj.data = new_mesh
        if old_mesh.users == 0:
            bpy.data.meshes.remove(old_mesh)


def _remove_hidden_cutters() -> None:
    for obj in list(bpy.data.objects):
        if obj.hide_viewport and obj.hide_render:
            bpy.data.objects.remove(obj, do_unlink=True)


def _scene_bounds() -> tuple[Vector, Vector, Vector, float]:
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render]
    min_co = Vector((math.inf, math.inf, math.inf))
    max_co = Vector((-math.inf, -math.inf, -math.inf))

    for obj in mesh_objs:
        for corner in obj.bound_box:
            w = obj.matrix_world @ Vector(corner)
            min_co.x = min(min_co.x, w.x)
            min_co.y = min(min_co.y, w.y)
            min_co.z = min(min_co.z, w.z)
            max_co.x = max(max_co.x, w.x)
            max_co.y = max(max_co.y, w.y)
            max_co.z = max(max_co.z, w.z)

    if not mesh_objs or not math.isfinite(min_co.x):
        return Vector((0, 0, 0)), Vector((0, 0, 0)), Vector((0, 0, 0)), 1.0

    center = (min_co + max_co) * 0.5
    radius = max((max_co - min_co).length * 0.5, 0.15)
    return min_co, max_co, center, radius


def _compute_stats() -> dict:
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render]
    verts = 0
    edges = 0
    faces = 0
    triangles = 0
    non_manifold_edges = 0
    loose_verts = 0
    degenerate_faces = 0
    materials: set[str] = set()
    object_items: list[dict] = []

    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in mesh_objs:
        eval_obj = obj.evaluated_get(depsgraph)
        mesh = eval_obj.to_mesh()
        v_count = len(mesh.vertices)
        e_count = len(mesh.edges)
        f_count = len(mesh.polygons)
        verts += v_count
        edges += e_count
        faces += f_count

        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.edges.ensure_lookup_table()
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()

        non_manifold_edges += sum(1 for e in bm.edges if not e.is_manifold)
        loose_verts += sum(1 for v in bm.verts if len(v.link_edges) == 0)
        degenerate_faces += sum(1 for f in bm.faces if f.calc_area() < 1e-8)
        obj_tris = sum(max(len(f.verts) - 2, 1) for f in bm.faces)
        triangles += obj_tris
        bm.free()

        mat_name = None
        for mat in obj.data.materials:
            if mat is not None:
                materials.add(mat.name)
                if mat_name is None:
                    mat_name = mat.name

        object_items.append(
            {
                "name": obj.name,
                "faces": f_count,
                "triangles": obj_tris,
                "material": mat_name,
            }
        )
        eval_obj.to_mesh_clear()

    min_co, max_co, _center, _radius = _scene_bounds()
    if mesh_objs and math.isfinite(min_co.x):
        dims = [
            round(max_co.x - min_co.x, 3),
            round(max_co.y - min_co.y, 3),
            round(max_co.z - min_co.z, 3),
        ]
    else:
        dims = [0.0, 0.0, 0.0]

    is_manifold = non_manifold_edges == 0 and faces > 0
    print_ready = is_manifold and loose_verts == 0 and degenerate_faces == 0
    game_ready = triangles <= 50000 and loose_verts == 0

    return {
        "objects": len(mesh_objs),
        "vertices": verts,
        "edges": edges,
        "faces": faces,
        "triangles": triangles,
        "materials": len(materials),
        "dimensions": dims,
        "health": {
            "is_manifold": is_manifold,
            "non_manifold_edges": non_manifold_edges,
            "loose_verts": loose_verts,
            "degenerate_faces": degenerate_faces,
            "print_ready": print_ready,
            "game_ready": game_ready,
        },
        "outliner": object_items,
    }


def _setup_render_rig(scene, center: Vector, radius: float):
    # Choose fast headless engine (Workbench works without GPU/OpenGL issues in most setups; fallback EEVEE)
    available_engines = {item.identifier for item in scene.render.bl_rna.properties["engine"].enum_items}
    if "BLENDER_WORKBENCH" in available_engines:
        scene.render.engine = "BLENDER_WORKBENCH"
        scene.display.shading.light = "STUDIO"
        scene.display.shading.color_type = "MATERIAL"
        scene.display.shading.show_cavity = True
    elif "BLENDER_EEVEE_NEXT" in available_engines:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    elif "BLENDER_EEVEE" in available_engines:
        scene.render.engine = "BLENDER_EEVEE"
    else:
        scene.render.engine = "CYCLES"

    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False

    if scene.world is None:
        scene.world = bpy.data.worlds.new("PolydeckWorld")
    scene.world.color = (0.075, 0.075, 0.088)

    cam_data = bpy.data.cameras.new("PolydeckCam")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new("PolydeckCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Key light for EEVEE/Cycles fallback
    light_data = bpy.data.lights.new("PolydeckKey", type="SUN")
    light_data.energy = 3.0
    light_obj = bpy.data.objects.new("PolydeckKey", light_data)
    light_obj.location = center + Vector((radius * 3, -radius * 3, radius * 4))
    scene.collection.objects.link(light_obj)

    return cam_obj, light_obj


def _aim_camera(cam_obj, target: Vector, direction: Vector, distance: float) -> None:
    cam_obj.location = target + direction.normalized() * distance
    look_vec = target - cam_obj.location
    cam_obj.rotation_euler = look_vec.to_track_quat("-Z", "Y").to_euler()


def _render_views(output_dir: Path, views: list[str], resolution: int = 512) -> list[str]:
    scene = bpy.context.scene
    _min_co, _max_co, center, radius = _scene_bounds()
    distance = max(radius * 3.1, 0.8)

    cam_obj, light_obj = _setup_render_rig(scene, center, radius)
    scene.render.resolution_x = resolution
    scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100

    view_dirs = {
        "thumb": Vector((1.0, -1.25, 0.72)),
        "iso": Vector((1.0, -1.25, 0.72)),
        "front": Vector((0.0, -1.0, 0.12)),
        "side": Vector((1.0, 0.0, 0.12)),
        "top": Vector((0.0, -0.05, 1.0)),
    }

    rendered: list[str] = []
    try:
        for view in views:
            direction = view_dirs.get(view)
            if direction is None:
                continue
            _aim_camera(cam_obj, center, direction, distance)
            out_name = "thumb.png" if view == "thumb" else f"render_{view}.png"
            scene.render.filepath = str(output_dir / out_name)
            bpy.ops.render.render(write_still=True)
            rendered.append(view)
    except Exception as exc:  # noqa: BLE001
        print(f"[polydeck] render skipped ({exc})", file=sys.stderr)
    finally:
        # Remove temporary camera/light so exported .blend/.glb stays clean
        bpy.data.objects.remove(cam_obj, do_unlink=True)
        bpy.data.objects.remove(light_obj, do_unlink=True)

    return rendered


def _export_formats(output_dir: Path, formats: list[str]) -> list[str]:
    exported: list[str] = []

    if "blend" in formats:
        blend_path = output_dir / "model.blend"
        bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
        exported.append("blend")

    if "glb" in formats:
        glb_path = output_dir / "model.glb"
        bpy.ops.export_scene.gltf(
            filepath=str(glb_path),
            export_format="GLB",
            export_apply=True,
            export_materials="EXPORT",
            export_yup=True,
        )
        exported.append("glb")

    if "obj" in formats:
        obj_path = output_dir / "model.obj"
        if hasattr(bpy.ops.wm, "obj_export"):
            bpy.ops.wm.obj_export(filepath=str(obj_path))
        else:
            bpy.ops.export_scene.obj(filepath=str(obj_path))
        exported.append("obj")

    if "fbx" in formats:
        fbx_path = output_dir / "model.fbx"
        bpy.ops.export_scene.fbx(filepath=str(fbx_path), use_mesh_modifiers=True)
        exported.append("fbx")

    if "stl" in formats:
        stl_path = output_dir / "model.stl"
        if hasattr(bpy.ops.wm, "stl_export"):
            bpy.ops.wm.stl_export(filepath=str(stl_path))
        else:
            bpy.ops.export_mesh.stl(filepath=str(stl_path))
        exported.append("stl")

    return exported


def main() -> int:
    job_path = _parse_job_path(sys.argv)
    job = json.loads(job_path.read_text(encoding="utf-8"))
    result_path = Path(job["result_path"])
    output_dir = Path(job["output_dir"])
    output_dir.mkdir(parents=True, exist_ok=True)
    formats = list(job.get("formats", ["glb", "blend"]))

    try:
        mode = job.get("mode", "build")
        if mode == "export_only":
            blend_path = Path(job["blend_path"])
            bpy.ops.wm.open_mainfile(filepath=str(blend_path))
            exported = _export_formats(output_dir, formats)
            result_path.write_text(
                json.dumps({"ok": True, "exported": exported}),
                encoding="utf-8",
            )
            return 0

        if mode == "render_views":
            blend_path = Path(job["blend_path"])
            bpy.ops.wm.open_mainfile(filepath=str(blend_path))
            views = list(job.get("views", ["iso", "front", "side", "top"]))
            res_px = int(job.get("resolution", 640))
            rendered = _render_views(output_dir, views, resolution=res_px)
            result_path.write_text(
                json.dumps({"ok": True, "rendered": rendered}),
                encoding="utf-8",
            )
            return 0

        _clear_scene()

        script_path = Path(job["script_path"])
        user_code = script_path.read_text(encoding="utf-8")

        namespace: dict = {
            "__name__": "__polydeck_scene__",
            "bpy": bpy,
            "meshkit": meshkit,
        }
        exec(compile(user_code, str(script_path), "exec"), namespace)

        build_fn = namespace.get("build_scene")
        if callable(build_fn):
            try:
                build_fn(meshkit)
            except TypeError:
                build_fn()

        bpy.context.view_layer.update()
        _apply_all_modifiers()
        _remove_hidden_cutters()
        bpy.context.view_layer.update()

        stats = _compute_stats()
        if stats["objects"] == 0 or stats["vertices"] == 0:
            raise RuntimeError(
                "Scene script finished without creating any visible mesh geometry."
            )

        exported = _export_formats(output_dir, formats)
        rendered: list[str] = []
        if job.get("render_thumbnail", True):
            rendered = _render_views(output_dir, ["thumb"], resolution=384)

        result_path.write_text(
            json.dumps(
                {
                    "ok": True,
                    "stats": stats,
                    "exported": exported,
                    "rendered": rendered,
                }
            ),
            encoding="utf-8",
        )
        return 0

    except Exception as exc:  # noqa: BLE001
        tb = traceback.format_exc()
        result_path.write_text(
            json.dumps({"ok": False, "error": f"{type(exc).__name__}: {exc}", "traceback": tb}),
            encoding="utf-8",
        )
        print(tb, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
