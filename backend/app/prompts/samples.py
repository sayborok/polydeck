from __future__ import annotations

from typing import Any

SAMPLE_MODELS: list[dict[str, Any]] = [
    {
        "id": "ceramic_vessel",
        "title": "Ceramic Vessel",
        "style": "stylized",
        "detail": "standard",
        "prompt": "Minimal ceramic vessel on a walnut plinth with a brushed brass collar",
        "code": """import math

# @param vessel_height 0.58 0.30 1.00
vessel_height = 0.58
# @param belly_radius 0.22 0.12 0.38
belly_radius = 0.22
# @param segments 48 12 64 int
segments = 48

def build_scene(mk):
    ceramic = mk.make_material("MatteCeramic", (0.86, 0.83, 0.78, 1.0), roughness=0.42)
    brass = mk.make_material("BrushedBrass", (0.82, 0.64, 0.28, 1.0), metallic=0.92, roughness=0.28)
    wood = mk.make_material("Walnut", (0.26, 0.15, 0.08, 1.0), roughness=0.55)

    mk.add_cylinder("BasePlinth", radius=belly_radius * 1.18, depth=0.05, segments=segments, location=(0, 0, 0.025), material=wood)
    mk.add_torus("PlinthTrim", major_radius=belly_radius * 1.16, minor_radius=0.006, location=(0, 0, 0.05), material=brass)

    h = vessel_height
    r = belly_radius
    profile = [
        (0.0, 0.05),
        (r * 0.68, 0.05),
        (r, 0.05 + h * 0.24),
        (r * 0.90, 0.05 + h * 0.54),
        (r * 0.50, 0.05 + h * 0.84),
        (r * 0.59, 0.05 + h),
        (r * 0.52, 0.05 + h),
        (r * 0.43, 0.05 + h * 0.82),
    ]
    mk.add_lathe("VesselBody", profile, segments=segments, material=ceramic, smooth=True)
    mk.add_torus("BrassCollar", major_radius=r * 0.55, minor_radius=0.011, location=(0, 0, 0.05 + h * 0.87), material=brass)
""",
    },
    {
        "id": "desk_lamp",
        "title": "Architect Desk Lamp",
        "style": "realistic_pbr",
        "detail": "standard",
        "prompt": "Matte charcoal architect desk lamp with brass joints and warm glowing bulb",
        "code": """import math

def build_scene(mk):
    charcoal = mk.make_material("MatteCharcoal", (0.11, 0.11, 0.13, 1.0), metallic=0.25, roughness=0.45)
    brass = mk.make_material("SatinBrass", (0.84, 0.66, 0.28, 1.0), metallic=0.95, roughness=0.26)
    bulb = mk.make_material(
        "WarmBulb",
        (1.0, 0.92, 0.78, 1.0),
        roughness=0.15,
        emission_color=(1.0, 0.82, 0.55, 1.0),
        emission_strength=4.0,
    )

    # Heavy circular base + power switch
    mk.add_cylinder("Base", radius=0.16, depth=0.032, segments=40, location=(0, 0, 0.016), material=charcoal)
    mk.add_cylinder("BaseCollar", radius=0.04, depth=0.045, segments=24, location=(-0.05, 0, 0.05), material=brass)
    mk.add_cylinder("PowerButton", radius=0.014, depth=0.012, segments=20, location=(0.08, 0, 0.036), material=brass)

    # Lower articulated arm
    mk.add_cylinder(
        "LowerArm",
        radius=0.012,
        depth=0.42,
        segments=20,
        location=(-0.12, 0, 0.24),
        rotation=(0, math.radians(-20), 0),
        material=charcoal,
    )
    # Elbow joint
    mk.add_cylinder(
        "ElbowJoint",
        radius=0.022,
        depth=0.05,
        segments=24,
        location=(-0.19, 0, 0.43),
        rotation=(math.radians(90), 0, 0),
        material=brass,
    )
    # Upper arm reaching forward
    mk.add_cylinder(
        "UpperArm",
        radius=0.011,
        depth=0.38,
        segments=20,
        location=(-0.03, 0, 0.52),
        rotation=(0, math.radians(62), 0),
        material=charcoal,
    )
    # Head swivel
    mk.add_sphere("HeadSwivel", radius=0.022, location=(0.14, 0, 0.60), material=brass)

    # Spun conical shade
    shade_profile = [
        (0.03, 0.0),
        (0.045, -0.04),
        (0.11, -0.14),
        (0.135, -0.18),
        (0.128, -0.18),
        (0.10, -0.135),
    ]
    mk.add_lathe(
        "LampShade",
        shade_profile,
        segments=40,
        location=(0.17, 0, 0.61),
        rotation=(0, math.radians(24), 0),
        material=charcoal,
        cap_bottom=True,
        cap_top=False,
    )
    mk.add_sphere("Bulb", radius=0.035, location=(0.13, 0, 0.51), material=bulb)
""",
    },
    {
        "id": "espresso_machine",
        "title": "Retro Espresso Machine",
        "style": "hard_surface",
        "detail": "high",
        "prompt": "Compact retro espresso machine with brushed steel body, portafilter, gauge, and espresso cup",
        "code": """import math

def build_scene(mk):
    steel = mk.make_material("BrushedSteel", (0.76, 0.78, 0.80, 1.0), metallic=0.92, roughness=0.28)
    dark_metal = mk.make_material("DarkAnodized", (0.12, 0.12, 0.14, 1.0), metallic=0.7, roughness=0.38)
    cream = mk.make_material("RetroCream", (0.88, 0.84, 0.74, 1.0), roughness=0.25, coat=0.4)
    walnut = mk.make_material("WalnutWood", (0.30, 0.16, 0.08, 1.0), roughness=0.48)
    copper = mk.make_material("CopperAccent", (0.85, 0.48, 0.28, 1.0), metallic=0.95, roughness=0.25)
    porcelain = mk.make_material("CupPorcelain", (0.94, 0.94, 0.95, 1.0), roughness=0.18)

    # Rubber feet
    for sx in (-0.12, 0.12):
        for sy in (-0.14, 0.14):
            mk.add_cylinder(f"Foot_{sx}_{sy}", radius=0.018, depth=0.016, segments=16, location=(sx, sy, 0.008), material=dark_metal)

    # Drip tray base + grate bars
    mk.add_box("DripTray", size=(0.30, 0.34, 0.055), location=(0, 0, 0.044), material=steel, bevel=0.006)
    for i in range(-4, 5):
        mk.add_box(f"Grate_{i}", size=(0.24, 0.006, 0.004), location=(0, 0.09 + i * 0.014, 0.074), material=dark_metal)

    # Main vertical tower + side accent panels
    mk.add_box("MainChassis", size=(0.29, 0.20, 0.34), location=(0, -0.07, 0.24), material=cream, bevel=0.012)
    mk.add_box("FrontFaceplate", size=(0.25, 0.02, 0.30), location=(0, 0.032, 0.24), material=steel, bevel=0.005)
    mk.add_box("GroupHeadOverhang", size=(0.24, 0.12, 0.09), location=(0, 0.08, 0.34), material=steel, bevel=0.008)

    # Top cup warmer rail
    for sx in (-0.125, 0.125):
        mk.add_cylinder(f"RailPost_{sx}", radius=0.005, depth=0.035, segments=12, location=(sx, -0.14, 0.425), material=steel)
    mk.add_box("TopRailBack", size=(0.25, 0.008, 0.008), location=(0, -0.14, 0.44), material=steel)

    # Pressure gauge
    mk.add_cylinder("GaugeBezel", radius=0.036, depth=0.016, segments=32, location=(0, 0.142, 0.345), rotation=(math.radians(90), 0, 0), material=copper)
    mk.add_cylinder("GaugeFace", radius=0.030, depth=0.018, segments=32, location=(0, 0.143, 0.345), rotation=(math.radians(90), 0, 0), material=porcelain)

    # Toggle switches
    for sx in (-0.08, 0.08):
        mk.add_cylinder(f"SwitchBase_{sx}", radius=0.011, depth=0.012, segments=16, location=(sx, 0.142, 0.345), rotation=(math.radians(90), 0, 0), material=dark_metal)
        mk.add_cylinder(f"SwitchLever_{sx}", radius=0.004, depth=0.024, segments=12, location=(sx, 0.154, 0.35), rotation=(math.radians(70), 0, 0), material=steel)

    # Portafilter + wooden handle
    mk.add_cylinder("PortafilterBasket", radius=0.038, depth=0.042, segments=28, location=(0, 0.095, 0.275), material=steel)
    mk.add_cylinder("PortafilterSpout", radius=0.008, depth=0.025, segments=16, location=(0, 0.095, 0.245), material=steel)
    mk.add_cylinder("PortafilterNeck", radius=0.009, depth=0.045, segments=16, location=(0, 0.145, 0.275), rotation=(math.radians(90), 0, 0), material=steel)
    mk.add_cone("PortafilterHandle", radius1=0.012, radius2=0.018, depth=0.11, segments=20, location=(0, 0.215, 0.272), rotation=(math.radians(94), 0, 0), material=walnut)

    # Steam wand
    mk.add_cylinder("SteamKnob", radius=0.02, depth=0.028, segments=20, location=(0.155, 0.05, 0.34), rotation=(0, math.radians(90), 0), material=walnut)
    mk.add_cylinder("SteamWand", radius=0.005, depth=0.15, segments=14, location=(0.105, 0.095, 0.22), rotation=(math.radians(15), math.radians(-12), 0), material=steel)

    # Espresso cup on tray
    cup_prof = [(0.0, 0.075), (0.024, 0.075), (0.034, 0.135), (0.030, 0.135), (0.021, 0.082)]
    mk.add_lathe("EspressoCup", cup_prof, segments=28, location=(0, 0.095, 0.0), material=porcelain)
    mk.add_torus("CupHandle", major_radius=0.016, minor_radius=0.004, location=(0.035, 0.095, 0.108), rotation=(math.radians(90), 0, 0), material=porcelain)
""",
    },
    {
        "id": "lowpoly_cabin",
        "title": "Low-Poly Pine Cabin",
        "style": "low_poly",
        "detail": "standard",
        "prompt": "Faceted low-poly A-frame mountain cabin on a rocky island with glowing windows and pine trees",
        "code": """import math

def build_scene(mk):
    snow = mk.make_material("SnowGround", (0.86, 0.90, 0.94, 1.0), roughness=0.85)
    rock = mk.make_material("RockBase", (0.32, 0.34, 0.38, 1.0), roughness=0.9)
    timber = mk.make_material("CabinTimber", (0.45, 0.26, 0.14, 1.0), roughness=0.75)
    roof_mat = mk.make_material("RoofSlate", (0.16, 0.20, 0.26, 1.0), roughness=0.65)
    glow = mk.make_material(
        "WarmWindow",
        (1.0, 0.78, 0.35, 1.0),
        emission_color=(1.0, 0.72, 0.28, 1.0),
        emission_strength=3.2,
    )
    pine = mk.make_material("PineGreen", (0.14, 0.36, 0.22, 1.0), roughness=0.8)
    trunk = mk.make_material("Bark", (0.28, 0.18, 0.11, 1.0), roughness=0.85)

    # Faceted island plinth
    mk.add_cylinder("IslandBase", radius=1.35, depth=0.22, segments=9, location=(0, 0, 0.11), material=rock, smooth=False)
    mk.add_cylinder("SnowCap", radius=1.28, depth=0.06, segments=9, location=(0, 0, 0.24), material=snow, smooth=False)

    # Cabin foundation & timber body
    mk.add_box("Deck", size=(0.95, 1.25, 0.08), location=(0, 0.05, 0.31), material=timber)
    mk.add_box("CabinCore", size=(0.76, 0.92, 0.48), location=(0, -0.05, 0.59), material=timber)

    # A-frame roof slopes
    mk.add_box("RoofLeft", size=(0.72, 1.08, 0.07), location=(-0.27, -0.05, 0.85), rotation=(0, math.radians(-50), 0), material=roof_mat)
    mk.add_box("RoofRight", size=(0.72, 1.08, 0.07), location=(0.27, -0.05, 0.85), rotation=(0, math.radians(50), 0), material=roof_mat)

    # Chimney
    mk.add_box("Chimney", size=(0.15, 0.15, 0.42), location=(0.24, -0.22, 1.05), material=rock)

    # Glowing front windows & door
    mk.add_box("Door", size=(0.20, 0.04, 0.34), location=(0, 0.41, 0.52), material=roof_mat)
    mk.add_box("WindowLeft", size=(0.16, 0.04, 0.16), location=(-0.22, 0.41, 0.62), material=glow)
    mk.add_box("WindowRight", size=(0.16, 0.04, 0.16), location=(0.22, 0.41, 0.62), material=glow)
    mk.add_box("LoftWindow", size=(0.22, 0.04, 0.16), location=(0, 0.41, 0.86), material=glow)

    # Three stylized low-poly pine trees
    trees = [(-0.82, -0.32, 1.0), (0.85, -0.20, 0.85), (-0.70, 0.55, 0.72)]
    for idx, (tx, ty, sc) in enumerate(trees):
        mk.add_cylinder(f"Trunk_{idx}", radius=0.045 * sc, depth=0.22 * sc, segments=6, location=(tx, ty, 0.27 + 0.11 * sc), material=trunk, smooth=False)
        mk.add_cone(f"Tier1_{idx}", radius1=0.26 * sc, radius2=0.0, depth=0.38 * sc, segments=6, location=(tx, ty, 0.27 + 0.36 * sc), material=pine, smooth=False)
        mk.add_cone(f"Tier2_{idx}", radius1=0.21 * sc, radius2=0.0, depth=0.34 * sc, segments=6, location=(tx, ty, 0.27 + 0.56 * sc), material=pine, smooth=False)
        mk.add_cone(f"Tier3_{idx}", radius1=0.14 * sc, radius2=0.0, depth=0.26 * sc, segments=6, location=(tx, ty, 0.27 + 0.74 * sc), material=pine, smooth=False)
""",
    },
    {
        "id": "voxel_mech",
        "title": "Voxel Mini Mech",
        "style": "voxel",
        "detail": "standard",
        "prompt": "Blocky voxel bipedal mini mech with glowing teal visor and shoulder twin cannons",
        "code": """# @param voxel_size 0.08 0.04 0.14
voxel_size = 0.08

def build_scene(mk):
    armor = mk.make_material("MechArmor", (0.84, 0.42, 0.18, 1.0), roughness=0.5)
    frame = mk.make_material("DarkFrame", (0.16, 0.17, 0.20, 1.0), metallic=0.6, roughness=0.45)
    steel = mk.make_material("LightSteel", (0.62, 0.65, 0.70, 1.0), metallic=0.75, roughness=0.35)
    visor = mk.make_material(
        "TealVisor",
        (0.15, 0.88, 0.92, 1.0),
        emission_color=(0.15, 0.92, 0.96, 1.0),
        emission_strength=3.5,
    )

    v = voxel_size

    def vox(name, gx, gy, gz, sx=1, sy=1, sz=1, mat=armor):
        mk.add_box(
            name,
            size=(sx * v, sy * v, sz * v),
            location=(gx * v, gy * v, (gz + sz * 0.5) * v),
            material=mat,
        )

    # Feet & legs
    for side, s in (("L", -1), ("R", 1)):
        vox(f"Foot_{side}", s * 2.2, 0.5, 0, 2, 3.5, 1, frame)
        vox(f"Shin_{side}", s * 2.2, 0.0, 1, 1.5, 1.5, 3, steel)
        vox(f"Knee_{side}", s * 2.2, 0.4, 3.5, 1.8, 1.2, 1.2, armor)
        vox(f"Thigh_{side}", s * 2.2, -0.2, 4, 1.6, 1.8, 2.5, frame)

    # Pelvis & torso cockpit
    vox("Pelvis", 0, 0, 6, 5.5, 2.6, 1.5, frame)
    vox("TorsoCore", 0, 0, 7.5, 6.2, 4.2, 4.8, armor)
    vox("ChestPlate", 0, 2.2, 8.2, 4.8, 0.8, 3.2, steel)
    vox("Visor", 0, 2.5, 9.6, 3.6, 0.5, 1.2, visor)
    vox("TopHatch", 0, -0.2, 12.3, 4.2, 3.0, 0.8, frame)

    # Backpack & twin thrusters
    vox("Backpack", 0, -2.8, 8.2, 4.2, 1.8, 3.6, frame)
    for side, s in (("L", -1), ("R", 1)):
        vox(f"Thruster_{side}", s * 1.3, -3.5, 7.4, 1.2, 1.2, 1.4, steel)

    # Arms & shoulder cannons
    for side, s in (("L", -1), ("R", 1)):
        vox(f"Shoulder_{side}", s * 4.2, 0, 10.6, 2.2, 2.6, 2.2, armor)
        vox(f"UpperArm_{side}", s * 4.4, 0, 8.2, 1.4, 1.4, 2.4, frame)
        vox(f"Forearm_{side}", s * 4.4, 1.0, 7.0, 1.8, 2.8, 1.6, steel)
        vox(f"CannonPod_{side}", s * 3.8, 0.8, 12.6, 1.4, 3.2, 1.4, frame)
        vox(f"Barrel_{side}", s * 3.8, 2.8, 12.9, 0.6, 2.0, 0.6, steel)
""",
    },
]
