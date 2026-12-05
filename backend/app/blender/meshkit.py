"""Version-safe Blender helper library injected into Polydeck scripts.

Supports Blender 3.6, 4.x, and 5.x without exposing socket-name or
shading-API incompatibilities to generated scene scripts.
"""
from __future__ import annotations

import math
from typing import Iterable, Sequence

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector


def _version() -> tuple[int, int, int]:
    return tuple(bpy.app.version[:3])


def _set_input(bsdf, names: Sequence[str], value) -> None:
    for name in names:
        sock = bsdf.inputs.get(name)
        if sock is not None:
            sock.default_value = value
            return


def ensure_collection(name: str):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def link_object(obj, collection_name: str | None = None):
    target = ensure_collection(collection_name) if collection_name else bpy.context.scene.collection
    if obj.name not in target.objects:
        target.objects.link(obj)
    return obj


def make_material(
    name: str,
    color: Sequence[float] = (0.75, 0.75, 0.78, 1.0),
    *,
    metallic: float = 0.0,
    roughness: float = 0.45,
    specular: float = 0.5,
    emission_color: Sequence[float] | None = None,
    emission_strength: float = 0.0,
    transmission: float = 0.0,
    ior: float = 1.45,
    coat: float = 0.0,
    alpha: float = 1.0,
):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()

    out = tree.nodes.new("ShaderNodeOutputMaterial")
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    rgba = tuple(color) + (1.0,) * max(0, 4 - len(color))
    _set_input(bsdf, ("Base Color",), rgba[:4])
    _set_input(bsdf, ("Metallic",), float(metallic))
    _set_input(bsdf, ("Roughness",), float(roughness))
    _set_input(bsdf, ("Specular IOR Level", "Specular"), float(specular))
    _set_input(bsdf, ("IOR",), float(ior))
    _set_input(bsdf, ("Alpha",), float(alpha))
    _set_input(bsdf, ("Transmission Weight", "Transmission"), float(transmission))
    _set_input(bsdf, ("Coat Weight", "Clearcoat"), float(coat))

    if emission_color is not None and emission_strength > 0.0:
        e_rgba = tuple(emission_color) + (1.0,) * max(0, 4 - len(emission_color))
        _set_input(bsdf, ("Emission Color", "Emission"), e_rgba[:4])
        _set_input(bsdf, ("Emission Strength",), float(emission_strength))

    if alpha < 0.999 and hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"

    return mat


def assign_material(obj, mat) -> None:
    if obj.data is None or not hasattr(obj.data, "materials"):
        return
    if len(obj.data.materials) == 0:
        obj.data.materials.append(mat)
    else:
        obj.data.materials[0] = mat


def set_smooth(obj, smooth: bool = True) -> None:
    if obj.type != "MESH" or obj.data is None:
        return
    mesh = obj.data
    polys = mesh.polygons
    if len(polys) > 0:
        polys.foreach_set("use_smooth", [smooth] * len(polys))
    mesh.update()


def add_bevel(obj, width: float = 0.02, segments: int = 2, angle_limit_deg: float = 30.0):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle_limit_deg)
    return mod


def add_subsurf(obj, levels: int = 2, render_levels: int | None = None):
    mod = obj.modifiers.new(name="Subdivision", type="SUBSURF")
    mod.levels = levels
    mod.render_levels = levels if render_levels is None else render_levels
    return mod


def add_solidify(obj, thickness: float = 0.02, offset: float = -1.0):
    mod = obj.modifiers.new(name="Solidify", type="SOLIDIFY")
    mod.thickness = thickness
    mod.offset = offset
    return mod


def add_array(obj, count: int, offset: Sequence[float] = (1.0, 0.0, 0.0), relative: bool = True):
    mod = obj.modifiers.new(name="Array", type="ARRAY")
    mod.count = count
    mod.use_relative_offset = relative
    mod.use_constant_offset = not relative
    if relative:
        mod.relative_offset_displace = tuple(offset)
    else:
        mod.constant_offset_displace = tuple(offset)
    return mod


def boolean_op(target, cutter, operation: str = "DIFFERENCE", hide_cutter: bool = True):
    mod = target.modifiers.new(name=f"Bool_{operation}", type="BOOLEAN")
    mod.operation = operation.upper()
    mod.object = cutter
    if hasattr(mod, "solver"):
        mod.solver = "EXACT"
    if hide_cutter:
        cutter.hide_viewport = True
        cutter.hide_render = True
    return mod


def create_mesh(
    name: str,
    bm: bmesh.types.BMesh,
    *,
    location: Sequence[float] = (0.0, 0.0, 0.0),
    rotation: Sequence[float] = (0.0, 0.0, 0.0),
    scale: Sequence[float] = (1.0, 1.0, 1.0),
    material=None,
    smooth: bool = False,
    collection: str | None = None,
):
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(location)
    obj.rotation_euler = Euler(rotation, "XYZ")
    obj.scale = Vector(scale)
    link_object(obj, collection)
    if material is not None:
        assign_material(obj, material)
    if smooth:
        set_smooth(obj, True)
    return obj


def add_box(
    name: str = "Box",
    size: Sequence[float] = (1.0, 1.0, 1.0),
    location: Sequence[float] = (0.0, 0.0, 0.0),
    rotation: Sequence[float] = (0.0, 0.0, 0.0),
    material=None,
    bevel: float = 0.0,
    bevel_segments: int = 2,
    collection: str | None = None,
):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    bmesh.ops.scale(bm, vec=Vector((sx, sy, sz)), verts=bm.verts)
    obj = create_mesh(
        name,
        bm,
        location=location,
        rotation=rotation,
        material=material,
        collection=collection,
    )
    if bevel > 0.0:
        add_bevel(obj, width=bevel, segments=bevel_segments)
    return obj


def add_cylinder(
    name: str = "Cylinder",
    radius: float = 0.5,
    depth: float = 1.0,
    segments: int = 24,
    location: Sequence[float] = (0.0, 0.0, 0.0),
    rotation: Sequence[float] = (0.0, 0.0, 0.0),
    material=None,
    smooth: bool = True,
    collection: str | None = None,
):
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius,
        radius2=radius,
        depth=depth,
    )
    return create_mesh(
        name,
        bm,
        location=location,
        rotation=rotation,
        material=material,
        smooth=smooth,
        collection=collection,
    )


def add_cone(
    name: str = "Cone",
    radius1: float = 0.5,
    radius2: float = 0.0,
    depth: float = 1.0,
    segments: int = 24,
    location: Sequence[float] = (0.0, 0.0, 0.0),
    rotation: Sequence[float] = (0.0, 0.0, 0.0),
    material=None,
    smooth: bool = True,
    collection: str | None = None,
):
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius1,
        radius2=radius2,
        depth=depth,
    )
    return create_mesh(
        name,
        bm,
        location=location,
        rotation=rotation,
        material=material,
        smooth=smooth,
        collection=collection,
    )


def add_sphere(
    name: str = "Sphere",
    radius: float = 0.5,
    segments: int = 24,
    ring_count: int = 16,
    location: Sequence[float] = (0.0, 0.0, 0.0),
    scale: Sequence[float] = (1.0, 1.0, 1.0),
    material=None,
    smooth: bool = True,
    collection: str | None = None,
):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(
        bm,
        u_segments=segments,
        v_segments=ring_count,
        radius=radius,
    )
    return create_mesh(
        name,
        bm,
        location=location,
        scale=scale,
        material=material,
        smooth=smooth,
        collection=collection,
    )


def add_torus(
    name: str = "Torus",
    major_radius: float = 0.5,
    minor_radius: float = 0.15,
    major_segments: int = 32,
    minor_segments: int = 16,
    location: Sequence[float] = (0.0, 0.0, 0.0),
    rotation: Sequence[float] = (0.0, 0.0, 0.0),
    material=None,
    smooth: bool = True,
    collection: str | None = None,
):
    bm = bmesh.new()
    rings = []
    for i in range(major_segments):
        theta = 2.0 * math.pi * i / major_segments
        cos_t, sin_t = math.cos(theta), math.sin(theta)
        ring = []
        for j in range(minor_segments):
            phi = 2.0 * math.pi * j / minor_segments
            r = major_radius + minor_radius * math.cos(phi)
            x = r * cos_t
            y = r * sin_t
            z = minor_radius * math.sin(phi)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)

    bm.verts.ensure_lookup_table()
    for i in range(major_segments):
        r1 = rings[i]
        r2 = rings[(i + 1) % major_segments]
        for j in range(minor_segments):
            jn = (j + 1) % minor_segments
            bm.faces.new((r1[j], r2[j], r2[jn], r1[jn]))

    return create_mesh(
        name,
        bm,
        location=location,
        rotation=rotation,
        material=material,
        smooth=smooth,
        collection=collection,
    )


def add_lathe(
    name: str,
    profile_rz: Iterable[tuple[float, float]],
    segments: int = 32,
    location: Sequence[float] = (0.0, 0.0, 0.0),
    rotation: Sequence[float] = (0.0, 0.0, 0.0),
    material=None,
    smooth: bool = True,
    cap_bottom: bool = True,
    cap_top: bool = True,
    collection: str | None = None,
):
    """Revolve a 2D (radius, z) profile around the Z axis."""
    pts = list(profile_rz)
    if len(pts) < 2:
        raise ValueError("add_lathe requires at least 2 profile points")

    bm = bmesh.new()
    rings = []
    for r, z in pts:
        ring = []
        for i in range(segments):
            a = 2.0 * math.pi * i / segments
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)

    for k in range(len(rings) - 1):
        r1, r2 = rings[k], rings[k + 1]
        for i in range(segments):
            inext = (i + 1) % segments
            bm.faces.new((r1[i], r1[inext], r2[inext], r2[i]))

    if cap_bottom and pts[0][0] > 1e-5:
        bm.faces.new(list(reversed(rings[0])))
    if cap_top and pts[-1][0] > 1e-5:
        bm.faces.new(rings[-1])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return create_mesh(
        name,
        bm,
        location=location,
        rotation=rotation,
        material=material,
        smooth=smooth,
        collection=collection,
    )
