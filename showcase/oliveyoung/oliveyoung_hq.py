"""
CJ Olive Young HQ (former KDB Life Tower / Centreville Asterium Seoul Office D)
Location: 372 Hangang-daero, Dongja-dong, Yongsan-gu, Seoul
Headless Blender 5.x (Eevee) procedural architectural scene script.
Scale: 1 Blender unit = 1 meter.
"""

import math
import os
import random
import time
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

START_TIME = time.time()

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
BLEND_PATH = os.path.join(OUT_DIR, "oliveyoung_hq.blend")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_create_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def make_material(
    name,
    base_color=(0.5, 0.5, 0.5, 1.0),
    metallic=0.0,
    roughness=0.5,
    ior=1.45,
    specular=0.5,
    coat_weight=0.0,
    coat_roughness=0.05,
    emission_color=(0.0, 0.0, 0.0, 1.0),
    emission_strength=0.0,
    alpha=1.0,
):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    nt = mat.node_tree
    bsdf = None
    for n in nt.nodes:
        if n.type == "BSDF_PRINCIPLED":
            bsdf = n
            break
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["IOR"].default_value = ior
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat_weight
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = coat_roughness
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emission_color
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if alpha < 0.999 and hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    return mat


def create_mesh_object(name, bm, col, materials=None, smooth=False):
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    if materials:
        for m in materials:
            mesh.materials.append(m)

    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth = True

    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj, col)
    return obj


def add_box(bm, center, size, mat_index=0, rot_z=0.0):
    cx, cy, cz = center
    sx, sy, sz = size
    mat = (
        Matrix.Translation((cx, cy, cz))
        @ Matrix.Rotation(rot_z, 4, "Z")
        @ Matrix.Diagonal((sx, sy, sz, 1.0))
    )
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    for v in res["verts"]:
        for f in v.link_faces:
            f.material_index = mat_index
    return res["verts"]


def add_cylinder(bm, center, radius, depth, segments=16, mat_index=0):
    mat = Matrix.Translation(center)
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius,
        radius2=radius,
        depth=depth,
        matrix=mat,
    )
    for v in res["verts"]:
        for f in v.link_faces:
            f.material_index = mat_index
    return res["verts"]


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------

def build_materials():
    mats = {}

    # Curtain wall vision glass (deep cool blue-grey mirror-like glass reflecting sunset sky)
    mats["glass_dark"] = make_material(
        "Glass_Vision_Dark",
        base_color=(0.025, 0.085, 0.165, 1.0),
        metallic=0.62,
        roughness=0.028,
        ior=1.52,
        specular=1.0,
        coat_weight=1.0,
        coat_roughness=0.012,
    )
    # Lit office vision glass (subtle warm interior evening glow behind glossy reflective glass)
    mats["glass_warm"] = make_material(
        "Glass_Vision_WarmLit",
        base_color=(0.035, 0.090, 0.155, 1.0),
        metallic=0.52,
        roughness=0.032,
        ior=1.52,
        specular=0.95,
        coat_weight=1.0,
        coat_roughness=0.015,
        emission_color=(1.0, 0.72, 0.36, 1.0),
        emission_strength=0.22,
    )
    # Lit office vision glass (subtle cool-white interior glow behind glossy reflective glass)
    mats["glass_cool"] = make_material(
        "Glass_Vision_CoolLit",
        base_color=(0.030, 0.095, 0.175, 1.0),
        metallic=0.55,
        roughness=0.032,
        ior=1.52,
        specular=0.95,
        coat_weight=1.0,
        coat_roughness=0.015,
        emission_color=(0.76, 0.88, 1.0, 1.0),
        emission_strength=0.14,
    )
    # Spandrel glass (deep slate-blue floor slab band)
    mats["spandrel"] = make_material(
        "Glass_Spandrel",
        base_color=(0.014, 0.034, 0.065, 1.0),
        metallic=0.38,
        roughness=0.18,
        ior=1.50,
        specular=0.75,
        coat_weight=0.55,
        coat_roughness=0.08,
    )
    # Clear transparent lobby glass (1F double-height lobby)
    mats["glass_lobby"] = make_material(
        "Glass_Lobby_Clear",
        base_color=(0.08, 0.18, 0.28, 1.0),
        metallic=0.12,
        roughness=0.025,
        ior=1.52,
        specular=0.95,
        coat_weight=1.0,
        coat_roughness=0.015,
        alpha=0.24,
    )
    # Canopy laminated glass
    mats["glass_canopy"] = make_material(
        "Glass_Canopy",
        base_color=(0.12, 0.22, 0.32, 1.0),
        metallic=0.18,
        roughness=0.05,
        ior=1.52,
        coat_weight=0.95,
        coat_roughness=0.025,
        alpha=0.48,
    )
    # Brushed anodized silver aluminum mullions & vertical fins
    mats["alu_silver"] = make_material(
        "Aluminum_Silver",
        base_color=(0.50, 0.54, 0.60, 1.0),
        metallic=0.88,
        roughness=0.24,
        specular=0.68,
    )
    # Dark charcoal aluminum / steel frames
    mats["alu_dark"] = make_material(
        "Aluminum_DarkCharcoal",
        base_color=(0.06, 0.07, 0.09, 1.0),
        metallic=0.80,
        roughness=0.34,
    )
    # Architectural louver dark steel (17F refuge & crown louvers)
    mats["louver_dark"] = make_material(
        "Louver_DarkSteel",
        base_color=(0.04, 0.052, 0.072, 1.0),
        metallic=0.72,
        roughness=0.40,
    )
    # Podium light-grey polished granite
    mats["granite_light"] = make_material(
        "Granite_LightGrey",
        base_color=(0.38, 0.385, 0.39, 1.0),
        metallic=0.0,
        roughness=0.34,
        specular=0.52,
        coat_weight=0.15,
        coat_roughness=0.24,
    )
    # Dark granite accent / curb / monolith
    mats["granite_dark"] = make_material(
        "Granite_Dark",
        base_color=(0.11, 0.115, 0.125, 1.0),
        metallic=0.0,
        roughness=0.36,
    )
    # Interior warm travertine marble
    mats["lobby_marble"] = make_material(
        "Lobby_Marble",
        base_color=(0.58, 0.53, 0.46, 1.0),
        metallic=0.0,
        roughness=0.16,
        coat_weight=0.35,
        coat_roughness=0.12,
    )
    # Interior warm wood slat wall
    mats["lobby_wood"] = make_material(
        "Lobby_Wood",
        base_color=(0.28, 0.16, 0.09, 1.0),
        metallic=0.0,
        roughness=0.45,
    )
    # Warm architectural LED strip / lobby ceiling light
    mats["led_warm"] = make_material(
        "LED_WarmWhite",
        base_color=(1.0, 0.88, 0.68, 1.0),
        roughness=0.2,
        emission_color=(1.0, 0.80, 0.48, 1.0),
        emission_strength=4.8,
    )
    # Crown subtle architectural edge accent light
    mats["crown_led"] = make_material(
        "Crown_AccentLED",
        base_color=(0.95, 0.97, 1.0, 1.0),
        roughness=0.2,
        emission_color=(0.94, 0.96, 1.0, 1.0),
        emission_strength=2.4,
    )
    # Olive Young top signage green panel (rich matte-satin olive-lime green, no sun glare blowout)
    mats["sign_green"] = make_material(
        "Sign_OliveGreen",
        base_color=(0.16, 0.44, 0.03, 1.0),
        metallic=0.02,
        roughness=0.52,
        specular=0.20,
        coat_weight=0.0,
        emission_color=(0.15, 0.42, 0.03, 1.0),
        emission_strength=0.28,
    )
    # Olive Young top signage crisp white lettering (high contrast against olive green)
    mats["sign_text"] = make_material(
        "Sign_WhiteText",
        base_color=(0.98, 0.99, 0.97, 1.0),
        roughness=0.25,
        emission_color=(0.98, 1.0, 0.96, 1.0),
        emission_strength=2.2,
    )
    # Roof concrete & helipad markings
    mats["roof_concrete"] = make_material(
        "Roof_Concrete",
        base_color=(0.20, 0.21, 0.23, 1.0),
        roughness=0.84,
    )
    mats["helipad_yellow"] = make_material(
        "Helipad_Yellow",
        base_color=(0.82, 0.62, 0.10, 1.0),
        roughness=0.55,
    )
    # Ground / plaza / road / markings
    mats["ground_urban"] = make_material(
        "Ground_Urban",
        base_color=(0.11, 0.115, 0.13, 1.0),
        roughness=0.90,
    )
    mats["plaza_stone"] = make_material(
        "Plaza_GranitePaver",
        base_color=(0.26, 0.265, 0.27, 1.0),
        roughness=0.48,
        specular=0.52,
    )
    mats["asphalt"] = make_material(
        "Road_Asphalt",
        base_color=(0.06, 0.064, 0.072, 1.0),
        roughness=0.62,
        specular=0.48,
    )
    mats["road_white"] = make_material(
        "Road_Marking_White",
        base_color=(0.74, 0.74, 0.72, 1.0),
        roughness=0.65,
    )
    mats["road_yellow"] = make_material(
        "Road_Marking_Yellow",
        base_color=(0.82, 0.56, 0.08, 1.0),
        roughness=0.65,
    )
    # Subway exit blue accent
    mats["subway_blue"] = make_material(
        "Subway_BlueStripe",
        base_color=(0.04, 0.24, 0.62, 1.0),
        roughness=0.35,
        emission_color=(0.06, 0.30, 0.76, 1.0),
        emission_strength=0.75,
    )
    # Trees / foliage
    mats["tree_trunk"] = make_material(
        "Tree_Trunk",
        base_color=(0.13, 0.09, 0.06, 1.0),
        roughness=0.90,
    )
    mats["tree_leaf"] = make_material(
        "Tree_Foliage",
        base_color=(0.06, 0.16, 0.05, 1.0),
        roughness=0.82,
    )
    # Surrounding context buildings (cool matte architectural grey boxes)
    mats["context_grey"] = make_material(
        "Context_GreyBox",
        base_color=(0.20, 0.215, 0.24, 1.0),
        metallic=0.02,
        roughness=0.82,
    )
    mats["context_grey_dark"] = make_material(
        "Context_GreyBox_Dark",
        base_color=(0.15, 0.165, 0.19, 1.0),
        metallic=0.02,
        roughness=0.84,
    )
    # Streetlamp warm bulb
    mats["lamp_glow"] = make_material(
        "Streetlamp_Glow",
        base_color=(1.0, 0.85, 0.58, 1.0),
        emission_color=(1.0, 0.76, 0.42, 1.0),
        emission_strength=16.0,
    )
    return mats


# ---------------------------------------------------------------------------
# Tower Perimeter Geometry (Curved Leaf-Wing + Rear Core Wing)
# ---------------------------------------------------------------------------

def front_west_x(y, half_y=22.5, x_corner=-17.2, bow=3.3):
    """Smooth convex bow along the Hangang-daero (West) facade."""
    t = max(-1.0, min(1.0, y / half_y))
    return x_corner - bow * math.cos(t * math.pi * 0.5)


def crown_top_z(x, y):
    """
    Graceful sweeping curved crown profile on top of the 30F roof (Z=132.8m).
    Soars highest on the North-West front corner (148.5m) facing Seoul Station,
    gently sweeps to 143.0m at South-West, and steps cleanly down toward East.
    """
    if x < 2.2:
        t = max(-1.0, min(1.0, y / 22.5))
        front_h = 145.6 + 2.9 * math.sin(t * math.pi * 0.5) + 0.8 * math.cos(t * math.pi * 0.5)
        x_factor = max(0.0, min(1.0, (x - (-20.5)) / 22.0))
        return front_h - 4.2 * (x_factor ** 1.2)
    else:
        return 137.8


def generate_tower_profile(rear_stepback=False):
    """
    Ordered 2D counter-clockwise perimeter points [(x, y), ...]
    with ~1.5 m module spacing for clean curtain wall bay subdivision.
    """
    pts = []
    slot_x1 = 1.2
    slot_x2 = 3.8
    slot_y = 19.6
    rear_y = 20.6
    rear_x = 14.8 if rear_stepback else 17.5

    # 1. West bowed facade: North -> South (CCW so outward normal points -X)
    n_west = 28
    y_start = 20.8
    y_end = -20.8
    for i in range(n_west + 1):
        u = i / n_west
        y = y_start + (y_end - y_start) * u
        x = front_west_x(y)
        pts.append((x, y))

    # 2. SW rounded corner
    pts.extend([
        (front_west_x(-21.6) + 0.55, -21.75),
        (-16.1, -22.35),
        (-14.6, -22.50),
    ])

    # 3. South front-wing edge
    n_s1 = 10
    for i in range(1, n_s1 + 1):
        x = -14.6 + (slot_x1 - (-14.6)) * (i / n_s1)
        pts.append((x, -22.50))

    # 4. South vertical architectural reveal slot
    pts.append((slot_x1, -slot_y))
    pts.append((slot_x2, -slot_y))
    pts.append((slot_x2, -rear_y))

    # 5. South rear-wing edge
    n_s2 = 8
    for i in range(1, n_s2 + 1):
        x = slot_x2 + ((rear_x - 0.8) - slot_x2) * (i / n_s2)
        pts.append((x, -rear_y))

    pts.append((rear_x, -rear_y + 0.8))

    # 6. East facade
    n_east = 26
    for i in range(1, n_east + 1):
        y = (-rear_y + 0.8) + ((rear_y - 0.8) - (-rear_y + 0.8)) * (i / n_east)
        pts.append((rear_x, y))

    pts.append((rear_x - 0.8, rear_y))

    # 7. North rear-wing edge
    for i in range(1, n_s2 + 1):
        x = (rear_x - 0.8) + (slot_x2 - (rear_x - 0.8)) * (i / n_s2)
        pts.append((x, rear_y))

    # 8. North vertical architectural reveal slot
    pts.append((slot_x2, slot_y))
    pts.append((slot_x1, slot_y))
    pts.append((slot_x1, 22.50))

    # 9. North front-wing edge
    for i in range(1, n_s1 + 1):
        x = slot_x1 + (-14.6 - slot_x1) * (i / n_s1)
        pts.append((x, 22.50))

    # 10. NW rounded corner
    pts.extend([
        (-16.1, 22.35),
        (front_west_x(21.6) + 0.55, 21.75),
    ])

    return pts


def edge_outward_normal(p0, p1):
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    length = math.hypot(dx, dy)
    if length < 1e-6:
        return (0.0, 0.0)
    return (dy / length, -dx / length)


def build_extruded_band(bm, pts, z0, z1, mat_fn, cap_top=False, cap_bottom=False, z1_fn=None):
    n = len(pts)
    bot_verts = [bm.verts.new((x, y, z0)) for (x, y) in pts]
    top_verts = [
        bm.verts.new((x, y, z1_fn(x, y) if z1_fn else z1)) for (x, y) in pts
    ]

    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((bot_verts[i], bot_verts[j], top_verts[j], top_verts[i]))
        f.material_index = mat_fn(i, pts[i], pts[j])

    if cap_top:
        f_top = bm.faces.new(top_verts)
        f_top.material_index = 4
    if cap_bottom:
        f_bot = bm.faces.new(list(reversed(bot_verts)))
        f_bot.material_index = 4


# ---------------------------------------------------------------------------
# Build Main Tower (4F–30F + Crown + Mullions + Fins + Penthouse)
# ---------------------------------------------------------------------------

def build_main_tower(col, mats):
    rng = random.Random(42)

    cw_mats = [
        mats["glass_dark"],     # 0
        mats["glass_warm"],     # 1
        mats["glass_cool"],     # 2
        mats["spandrel"],       # 3
        mats["roof_concrete"],  # 4
        mats["louver_dark"],    # 5
        mats["alu_silver"],     # 6
        mats["alu_dark"],       # 7
    ]

    bm_skin = bmesh.new()
    bm_mullion = bmesh.new()

    pts_main = generate_tower_profile(rear_stepback=False)
    pts_upper = generate_tower_profile(rear_stepback=True)

    floors = []
    z = 17.0
    for fnum in range(4, 17):  # 4F to 16F
        floors.append((fnum, z, z + 4.15, "office"))
        z += 4.15
    floors.append((17, z, z + 4.40, "refuge"))  # 17F Refuge/Mechanical
    z += 4.40
    for fnum in range(18, 30):  # 18F to 29F
        floors.append((fnum, z, z + 4.15, "office"))
        z += 4.15
    floors.append((30, z, 132.80, "top_office"))  # 30F + roof slab (132.8 m)

    for fnum, z0, z1, kind in floors:
        use_stepback = fnum >= 28
        pts = pts_upper if use_stepback else pts_main

        if fnum == 28:
            add_box(bm_skin, (16.1, 0.0, z0 - 0.15), (2.9, 41.0, 0.30), mat_index=4)

        if kind == "refuge":
            build_extruded_band(bm_skin, pts, z0, z0 + 0.35, lambda i, p0, p1: 6)
            build_extruded_band(bm_skin, pts, z0 + 0.35, z1 - 0.35, lambda i, p0, p1: 5)
            build_extruded_band(bm_skin, pts, z1 - 0.35, z1, lambda i, p0, p1: 6)
            for k in range(6):
                zl = z0 + 0.65 + k * 0.58
                for i in range(len(pts)):
                    p0, p1 = pts[i], pts[(i + 1) % len(pts)]
                    nx, ny = edge_outward_normal(p0, p1)
                    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
                    if L < 0.2:
                        continue
                    mx = 0.5 * (p0[0] + p1[0]) + nx * 0.08
                    my = 0.5 * (p0[1] + p1[1]) + ny * 0.08
                    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
                    add_box(bm_mullion, (mx, my, zl), (L, 0.14, 0.08), mat_index=1, rot_z=ang)
            continue

        spandrel_h = 1.20 if kind == "office" else 2.25
        vision_z0 = z0 + 0.12
        vision_z1 = z1 - spandrel_h

        # Tasteful evening office illumination (~30% of bays gently lit so blue sky reflection dominates!)
        n_edges = len(pts)
        floor_lit_prob = 0.32 if (6 <= fnum <= 22) else 0.18
        bay_mats = []
        cluster_state = 0
        cluster_len = 0
        for i in range(n_edges):
            if cluster_len <= 0:
                cluster_len = rng.randint(2, 5)
                r = rng.random()
                if r < floor_lit_prob * 0.72:
                    cluster_state = 1  # warm lit
                elif r < floor_lit_prob:
                    cluster_state = 2  # cool lit
                else:
                    cluster_state = 0  # pure dark reflective sunset glass
            p0 = pts[i]
            if 1.0 <= p0[0] <= 4.0 and abs(p0[1]) > 19.2:
                bay_mats.append(0)
            else:
                bay_mats.append(cluster_state)
            cluster_len -= 1

        build_extruded_band(bm_skin, pts, z0, vision_z0, lambda i, p0, p1: 6)
        build_extruded_band(bm_skin, pts, vision_z0, vision_z1, lambda i, p0, p1: bay_mats[i])
        build_extruded_band(bm_skin, pts, vision_z1, vision_z1 + 0.12, lambda i, p0, p1: 6)
        build_extruded_band(
            bm_skin,
            pts,
            vision_z1 + 0.12,
            z1,
            lambda i, p0, p1: 3,
            cap_top=(fnum == 30),
        )

        # Horizontal aluminum transom rails
        for z_rail in (vision_z1 + 0.06, z1 - 0.06):
            for i in range(n_edges):
                p0, p1 = pts[i], pts[(i + 1) % n_edges]
                L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
                if L < 0.25:
                    continue
                nx, ny = edge_outward_normal(p0, p1)
                mx = 0.5 * (p0[0] + p1[0]) + nx * 0.07
                my = 0.5 * (p0[1] + p1[1]) + ny * 0.07
                ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
                add_box(bm_mullion, (mx, my, z_rail), (L + 0.02, 0.13, 0.11), mat_index=0, rot_z=ang)

    # Sweeping Architectural Crown / Parapet Screen Wall (Z = 132.8 -> 148.5 m)
    z_roof = 132.80
    build_extruded_band(
        bm_skin,
        pts_upper,
        z_roof,
        z_roof + 3.2,
        lambda i, p0, p1: 3 if p0[0] < 2.2 else 5,
    )
    build_extruded_band(
        bm_skin,
        pts_upper,
        z_roof + 3.2,
        145.0,
        lambda i, p0, p1: 0 if p0[0] < 2.2 else 5,
        z1_fn=crown_top_z,
    )

    pts_crown_inner = [(x * 0.96, y * 0.96) for (x, y) in pts_upper]
    build_extruded_band(
        bm_skin,
        list(reversed(pts_crown_inner)),
        z_roof,
        145.0,
        lambda i, p0, p1: 7,
        z1_fn=lambda x, y: crown_top_z(x / 0.96, y / 0.96) - 0.1,
    )

    bm_crown_led = bmesh.new()
    n_up = len(pts_upper)
    for i in range(n_up):
        j = (i + 1) % n_up
        p0, p1 = pts_upper[i], pts_upper[j]
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if L < 0.2:
            continue
        z_top0 = crown_top_z(p0[0], p0[1])
        z_top1 = crown_top_z(p1[0], p1[1])
        z_mid = 0.5 * (z_top0 + z_top1)
        nx, ny = edge_outward_normal(p0, p1)
        mx = 0.5 * (p0[0] + p1[0]) - nx * 0.25
        my = 0.5 * (p0[1] + p1[1]) - ny * 0.25
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        slope = math.atan2(z_top1 - z_top0, L)
        mat_cap = (
            Matrix.Translation((mx, my, z_mid + 0.15))
            @ Matrix.Rotation(ang, 4, "Z")
            @ Matrix.Rotation(-slope, 4, "Y")
            @ Matrix.Diagonal((L + 0.08, 0.78, 0.35, 1.0))
        )
        res = bmesh.ops.create_cube(bm_mullion, size=1.0, matrix=mat_cap)
        for v in res["verts"]:
            for f in v.link_faces:
                f.material_index = 0
        if p0[0] < 2.2:
            for k in range(3):
                zl = z_mid - 1.2 - k * 1.15
                if zl > z_roof + 3.5:
                    add_box(
                        bm_mullion,
                        (0.5 * (p0[0] + p1[0]) + nx * 0.10, 0.5 * (p0[1] + p1[1]) + ny * 0.10, zl),
                        (L + 0.02, 0.18, 0.12),
                        mat_index=0,
                        rot_z=ang,
                    )
            mat_led = (
                Matrix.Translation((0.5 * (p0[0] + p1[0]) + nx * 0.16, 0.5 * (p0[1] + p1[1]) + ny * 0.16, z_mid - 0.12))
                @ Matrix.Rotation(ang, 4, "Z")
                @ Matrix.Rotation(-slope, 4, "Y")
                @ Matrix.Diagonal((L + 0.04, 0.10, 0.14, 1.0))
            )
            bmesh.ops.create_cube(bm_crown_led, size=1.0, matrix=mat_led)

    # Vertical Mullions & Sculpted Accent Fins
    for i, p in enumerate(pts_main):
        p_prev = pts_main[(i - 1) % len(pts_main)]
        p_next = pts_main[(i + 1) % len(pts_main)]
        n1 = edge_outward_normal(p_prev, p)
        n2 = edge_outward_normal(p, p_next)
        nx, ny = n1[0] + n2[0], n1[1] + n2[1]
        nl = math.hypot(nx, ny)
        if nl < 1e-5:
            continue
        nx, ny = nx / nl, ny / nl
        ang = math.atan2(ny, nx)

        is_rear_east = p[0] > 14.5
        z_bot = 17.0
        z_top = 116.85 if is_rear_east else crown_top_z(p[0], p[1])
        h = z_top - z_bot
        zc = 0.5 * (z_bot + z_top)

        is_major_fin = (i % 4 == 0) and not (1.0 <= p[0] <= 4.0 and abs(p[1]) > 19.2)
        if is_major_fin:
            depth, width, offset = 0.42, 0.22, 0.20
        else:
            depth, width, offset = 0.16, 0.09, 0.07

        add_box(
            bm_mullion,
            (p[0] + nx * offset, p[1] + ny * offset, zc),
            (depth, width, h),
            mat_index=0,
            rot_z=ang,
        )

    for i, p in enumerate(pts_upper):
        if p[0] > 13.5:
            p_prev = pts_upper[(i - 1) % len(pts_upper)]
            p_next = pts_upper[(i + 1) % len(pts_upper)]
            n1 = edge_outward_normal(p_prev, p)
            n2 = edge_outward_normal(p, p_next)
            nx, ny = n1[0] + n2[0], n1[1] + n2[1]
            nl = math.hypot(nx, ny)
            if nl < 1e-5:
                continue
            nx, ny = nx / nl, ny / nl
            ang = math.atan2(ny, nx)
            z_bot = 116.85
            z_top = crown_top_z(p[0], p[1])
            h = z_top - z_bot
            is_major_fin = (i % 4 == 0)
            depth = 0.36 if is_major_fin else 0.15
            width = 0.20 if is_major_fin else 0.09
            add_box(
                bm_mullion,
                (p[0] + nx * (depth * 0.45), p[1] + ny * (depth * 0.45), 0.5 * (z_bot + z_top)),
                (depth, width, h),
                mat_index=0,
                rot_z=ang,
            )

    # Rooftop Mechanical Penthouse & Helipad
    bm_roof = bmesh.new()
    roof_mats = [
        mats["roof_concrete"],   # 0
        mats["louver_dark"],     # 1
        mats["alu_silver"],      # 2
        mats["helipad_yellow"],  # 3
    ]
    add_box(bm_roof, (-1.0, 0.0, 136.6), (22.0, 26.0, 7.6), mat_index=1)
    add_box(bm_roof, (-1.0, 0.0, 140.55), (22.4, 26.4, 0.35), mat_index=2)
    add_box(bm_roof, (-1.0, 0.0, 140.45), (21.6, 25.6, 0.20), mat_index=0)
    add_box(bm_roof, (11.2, -5.0, 135.2), (4.8, 12.0, 4.8), mat_index=1)
    for k in range(3):
        add_cylinder(bm_roof, (11.2, -8.5 + k * 3.5, 137.8), 1.35, 0.8, segments=16, mat_index=2)
    add_box(bm_roof, (-13.5, 2.0, 133.6), (2.4, 3.2, 1.6), mat_index=2)

    hp_x, hp_y, hp_z = -1.5, 0.0, 140.62
    add_cylinder(bm_roof, (hp_x, hp_y, hp_z), 7.8, 0.16, segments=32, mat_index=0)
    n_seg = 32
    for s in range(n_seg):
        a0 = 2.0 * math.pi * s / n_seg
        a1 = 2.0 * math.pi * (s + 1) / n_seg
        am = 0.5 * (a0 + a1)
        seg_l = 2.0 * math.pi * 7.0 / n_seg + 0.05
        add_box(
            bm_roof,
            (hp_x + 7.0 * math.cos(am), hp_y + 7.0 * math.sin(am), hp_z + 0.10),
            (0.6, seg_l, 0.05),
            mat_index=3,
            rot_z=am,
        )
    add_box(bm_roof, (hp_x - 2.1, hp_y, hp_z + 0.10), (0.85, 6.2, 0.05), mat_index=3)
    add_box(bm_roof, (hp_x + 2.1, hp_y, hp_z + 0.10), (0.85, 6.2, 0.05), mat_index=3)
    add_box(bm_roof, (hp_x, hp_y, hp_z + 0.10), (4.2, 0.85, 0.05), mat_index=3)

    create_mesh_object("Tower_CurtainWall", bm_skin, col, materials=cw_mats, smooth=False)
    create_mesh_object("Tower_Mullions_Fins", bm_mullion, col, materials=[mats["alu_silver"], mats["alu_dark"]], smooth=False)
    create_mesh_object("Tower_Crown_LED", bm_crown_led, col, materials=[mats["crown_led"]], smooth=False)
    create_mesh_object("Tower_Roof_Penthouse", bm_roof, col, materials=roof_mats, smooth=False)


# ---------------------------------------------------------------------------
# Top Signage: Green Rectangular Backing Panel + Simple Text "OLIVE YOUNG"
# ---------------------------------------------------------------------------

def load_bold_font():
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return bpy.data.fonts.load(path)
            except Exception:
                pass
    return None


def build_top_signage(col, mats):
    font = load_bold_font()
    bm_signs = bmesh.new()
    sign_mats = [mats["sign_green"], mats["alu_dark"]]

    # 1. West Sign (Main facade facing Hangang-daero)
    w_cx, w_cy, w_cz = -21.05, 0.0, 138.8
    w_width, w_height, w_thick = 18.0, 4.0, 0.50
    add_box(bm_signs, (w_cx + 0.12, w_cy, w_cz), (w_thick + 0.16, w_width + 0.36, w_height + 0.36), mat_index=1)
    add_box(bm_signs, (w_cx, w_cy, w_cz), (w_thick, w_width, w_height), mat_index=0)
    for by in (-7.6, -2.5, 2.5, 7.6):
        add_box(bm_signs, (-20.2, by, w_cz), (1.8, 0.25, 0.30), mat_index=1)

    # 2. North Sign (Facing Seoul Station Plaza)
    n_cx, n_cy, n_cz = -6.8, 23.05, 139.2
    n_width, n_height, n_thick = 13.0, 3.3, 0.45
    add_box(bm_signs, (n_cx, n_cy - 0.12, n_cz), (n_width + 0.32, n_thick + 0.16, n_height + 0.32), mat_index=1)
    add_box(bm_signs, (n_cx, n_cy, n_cz), (n_width, n_thick, n_height), mat_index=0)
    for bx in (-11.5, -6.8, -2.1):
        add_box(bm_signs, (bx, 22.4, n_cz), (0.25, 1.3, 0.28), mat_index=1)

    create_mesh_object("Signage_GreenPanels", bm_signs, col, materials=sign_mats)

    def make_text(name, body, loc, rot_euler, size, extrude=0.14):
        curve = bpy.data.curves.new(name=name + "_Curve", type="FONT")
        curve.body = body
        curve.size = size
        curve.align_x = "CENTER"
        curve.align_y = "CENTER"
        curve.extrude = extrude
        curve.bevel_depth = 0.02
        curve.space_character = 1.06
        if font is not None:
            curve.font = font
        curve.materials.append(mats["sign_text"])
        obj = bpy.data.objects.new(name, curve)
        obj.location = loc
        obj.rotation_euler = rot_euler
        link_obj(obj, col)
        return obj

    make_text(
        "SignText_West_OliveYoung",
        "OLIVE YOUNG",
        loc=(w_cx - w_thick * 0.5 - 0.08, w_cy, w_cz - 0.05),
        rot_euler=Euler((math.radians(90), 0.0, math.radians(-90)), "XYZ"),
        size=2.15,
        extrude=0.16,
    )

    make_text(
        "SignText_North_OliveYoung",
        "OLIVE YOUNG",
        loc=(n_cx, n_cy + n_thick * 0.5 + 0.08, n_cz - 0.04),
        rot_euler=Euler((math.radians(90), 0.0, math.radians(180)), "XYZ"),
        size=1.60,
        extrude=0.14,
    )


# ---------------------------------------------------------------------------
# Low-Rise Podium (1F–3F), Grand Lobby, Entrance Canopy & Streetscape
# ---------------------------------------------------------------------------

def build_podium_and_lobby(col, mats):
    pod_mats = [
        mats["granite_light"],  # 0
        mats["granite_dark"],   # 1
        mats["alu_silver"],     # 2
        mats["alu_dark"],       # 3
        mats["glass_lobby"],    # 4
        mats["glass_dark"],     # 5
        mats["glass_warm"],     # 6
        mats["glass_canopy"],   # 7
        mats["lobby_marble"],   # 8
        mats["lobby_wood"],     # 9
        mats["led_warm"],       # 10
        mats["sign_green"],     # 11
    ]

    bm_pod = bmesh.new()
    bm_glass = bmesh.new()

    pts_pod = generate_tower_profile(rear_stepback=False)

    pts_collar = []
    for (x, y) in pts_pod:
        sx = x * 1.032 if x < 0 else x * 1.028
        sy = y * 1.025
        pts_collar.append((sx, sy))

    build_extruded_band(bm_pod, pts_collar, 0.0, 0.45, lambda i, p0, p1: 1)
    build_extruded_band(bm_pod, pts_collar, 7.4, 8.8, lambda i, p0, p1: 0)
    build_extruded_band(bm_pod, pts_collar, 11.8, 13.0, lambda i, p0, p1: 0)
    pts_cornice = [(x * 1.048, y * 1.036) for (x, y) in pts_pod]
    build_extruded_band(bm_pod, pts_cornice, 16.0, 16.85, lambda i, p0, p1: 0)
    build_extruded_band(bm_pod, pts_cornice, 16.85, 17.15, lambda i, p0, p1: 2)
    for i in range(len(pts_pod)):
        j = (i + 1) % len(pts_pod)
        p0, p1 = pts_pod[i], pts_pod[j]
        c0, c1 = pts_cornice[i], pts_cornice[j]
        v0 = bm_pod.verts.new((p0[0], p0[1], 17.15))
        v1 = bm_pod.verts.new((p1[0], p1[1], 17.15))
        v2 = bm_pod.verts.new((c1[0], c1[1], 17.15))
        v3 = bm_pod.verts.new((c0[0], c0[1], 17.15))
        f = bm_pod.faces.new((v0, v1, v2, v3))
        f.material_index = 2

    # Podium 2F & 3F glazing: mostly reflective dark blue glass with tasteful warm bays
    build_extruded_band(
        bm_pod,
        pts_pod,
        8.8,
        11.8,
        lambda i, p0, p1: 6 if (i % 4 in (1, 2)) else 5,
    )
    build_extruded_band(
        bm_pod,
        pts_pod,
        13.0,
        16.0,
        lambda i, p0, p1: 6 if (i % 5 == 2) else 5,
    )

    # Monumental Granite Piers & Dark Vertical Glazing Fins
    for i, p in enumerate(pts_pod):
        p_prev = pts_pod[(i - 1) % len(pts_pod)]
        p_next = pts_pod[(i + 1) % len(pts_pod)]
        n1 = edge_outward_normal(p_prev, p)
        n2 = edge_outward_normal(p, p_next)
        nx, ny = n1[0] + n2[0], n1[1] + n2[1]
        nl = math.hypot(nx, ny)
        if nl < 1e-5:
            continue
        nx, ny = nx / nl, ny / nl
        ang = math.atan2(ny, nx)

        is_entrance_center = (p[0] < -18.0 and abs(p[1]) < 4.8)

        if (i % 4 == 0) and not is_entrance_center:
            add_box(
                bm_pod,
                (p[0] + nx * 0.42, p[1] + ny * 0.42, 8.4),
                (1.15, 0.95, 16.8),
                mat_index=0,
                rot_z=ang,
            )
            add_box(
                bm_pod,
                (p[0] + nx * 0.44, p[1] + ny * 0.44, 0.55),
                (1.22, 1.02, 1.10),
                mat_index=1,
                rot_z=ang,
            )
        else:
            if not is_entrance_center:
                add_box(
                    bm_pod,
                    (p[0] + nx * 0.12, p[1] + ny * 0.12, 8.4),
                    (0.26, 0.10, 16.0),
                    mat_index=3,
                    rot_z=ang,
                )

    # 1F Double-Height Transparent Lobby Glass Curtain Wall
    pts_lobby_glass = [(x * 0.988, y * 0.988) for (x, y) in pts_pod]
    build_extruded_band(bm_glass, pts_lobby_glass, 0.2, 7.4, lambda i, p0, p1: 0)

    for zt in (3.2, 5.4):
        for i in range(len(pts_lobby_glass)):
            p0 = pts_lobby_glass[i]
            p1 = pts_lobby_glass[(i + 1) % len(pts_lobby_glass)]
            L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            if L < 0.25:
                continue
            mx = 0.5 * (p0[0] + p1[0])
            my = 0.5 * (p0[1] + p1[1])
            ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
            add_box(bm_pod, (mx, my, zt), (L, 0.12, 0.12), mat_index=3, rot_z=ang)

    # Grand 1F Lobby Interior
    add_box(bm_pod, (-1.0, 0.0, 0.16), (34.0, 41.0, 0.24), mat_index=8)
    add_box(bm_pod, (-1.0, 0.0, 7.35), (34.0, 41.0, 0.30), mat_index=8)
    for ly in (-14.0, -9.0, -4.5, 0.0, 4.5, 9.0, 14.0):
        add_box(bm_pod, (-12.5, ly, 7.16), (11.5, 0.55, 0.10), mat_index=10)
    add_box(bm_pod, (-5.5, 0.0, 3.7), (1.2, 24.0, 7.2), mat_index=9)
    for wy in range(-11, 12):
        add_box(bm_pod, (-6.18, wy * 1.0, 3.7), (0.18, 0.22, 7.1), mat_index=1)
    add_box(bm_pod, (-6.12, -11.6, 3.7), (0.15, 0.30, 7.0), mat_index=10)
    add_box(bm_pod, (-6.12, 11.6, 3.7), (0.15, 0.30, 7.0), mat_index=10)
    add_box(bm_pod, (-12.8, 0.0, 0.65), (1.3, 6.2, 1.10), mat_index=1)
    add_box(bm_pod, (-12.8, 0.0, 1.22), (1.42, 6.32, 0.08), mat_index=8)
    add_box(bm_pod, (-13.48, 0.0, 0.30), (0.08, 5.8, 0.12), mat_index=10)
    add_box(bm_pod, (-6.22, 0.0, 4.3), (0.12, 7.5, 1.4), mat_index=11)
    for cy in (-12.0, -6.0, 6.0, 12.0):
        add_cylinder(bm_pod, (-14.5, cy, 3.7), 0.45, 7.2, segments=20, mat_index=8)

    # Main Entrance Revolving Doors & Portal
    door_x = -20.2
    add_box(bm_pod, (door_x, -5.8, 2.7), (0.65, 0.35, 5.4), mat_index=3)
    add_box(bm_pod, (door_x, 5.8, 2.7), (0.65, 0.35, 5.4), mat_index=3)
    add_box(bm_pod, (door_x, 0.0, 5.25), (0.75, 12.0, 0.38), mat_index=3)
    for ry in (-2.4, 2.4):
        add_cylinder(bm_pod, (door_x, ry, 3.10), 1.45, 0.22, segments=24, mat_index=2)
        add_cylinder(bm_pod, (door_x, ry, 0.14), 1.48, 0.12, segments=24, mat_index=2)
        add_cylinder(bm_pod, (door_x, ry, 1.6), 0.10, 2.95, segments=12, mat_index=2)
        for a in (0.3, math.pi * 0.5 + 0.3):
            add_box(bm_pod, (door_x, ry, 1.6), (2.7, 0.07, 2.85), mat_index=2, rot_z=a)
        add_cylinder(bm_glass, (door_x, ry, 1.6), 1.43, 2.85, segments=24, mat_index=0)

    for dy in (-4.8, 4.8):
        add_box(bm_pod, (door_x, dy, 1.55), (0.12, 1.5, 3.0), mat_index=2)

    # Cantilevered Glass & Steel Main Entrance Canopy (West)
    can_z = 5.45
    can_x0, can_x1 = -20.1, -26.4
    can_xc = 0.5 * (can_x0 + can_x1)
    can_depth = abs(can_x1 - can_x0)
    can_width = 20.4
    add_box(bm_pod, (can_x1, 0.0, can_z), (0.36, can_width, 0.44), mat_index=3)
    add_box(bm_pod, (can_xc, -can_width * 0.5, can_z), (can_depth, 0.36, 0.44), mat_index=3)
    add_box(bm_pod, (can_xc, can_width * 0.5, can_z), (can_depth, 0.36, 0.44), mat_index=3)
    add_box(bm_pod, (can_x1 - 0.19, 0.0, can_z), (0.06, can_width + 0.1, 0.22), mat_index=2)
    for cy in (-8.0, -4.0, 0.0, 4.0, 8.0):
        add_box(bm_pod, (can_xc, cy, can_z - 0.04), (can_depth - 0.2, 0.18, 0.32), mat_index=3)
    add_box(bm_glass, (can_xc, 0.0, can_z + 0.16), (can_depth - 0.2, can_width - 0.3, 0.08), mat_index=1)
    for cy in (-6.0, -2.0, 2.0, 6.0):
        add_box(bm_pod, (can_xc, cy, can_z - 0.22), (can_depth - 1.2, 0.24, 0.06), mat_index=10)
    for cy in (-7.5, -2.5, 2.5, 7.5):
        p_bot = Vector((can_x1 + 0.7, cy, can_z + 0.22))
        p_top = Vector((front_west_x(cy) - 0.2, cy, 8.45))
        dv = p_top - p_bot
        rod_len = dv.length
        mid = 0.5 * (p_bot + p_top)
        pitch = math.atan2(dv.x, dv.z)
        mat_rod = (
            Matrix.Translation(mid)
            @ Matrix.Rotation(pitch, 4, "Y")
            @ Matrix.Diagonal((0.08, 0.08, rod_len, 1.0))
        )
        res = bmesh.ops.create_cube(bm_pod, size=1.0, matrix=mat_rod)
        for v in res["verts"]:
            for f in v.link_faces:
                f.material_index = 2

    # Secondary North Podium Canopy
    add_box(bm_pod, (-7.0, 24.4, 5.2), (9.5, 3.6, 0.34), mat_index=3)
    add_box(bm_pod, (-7.0, 24.4, 5.01), (8.2, 0.22, 0.06), mat_index=10)

    # Entrance Monolith Totem ("372")
    add_box(bm_pod, (-29.2, 13.5, 1.8), (0.55, 1.45, 3.6), mat_index=1)
    add_box(bm_pod, (-29.50, 13.5, 2.85), (0.06, 1.35, 0.85), mat_index=11)

    create_mesh_object("Podium_Structure_Lobby", bm_pod, col, materials=pod_mats)
    create_mesh_object(
        "Podium_ClearGlass",
        bm_glass,
        col,
        materials=[mats["glass_lobby"], mats["glass_canopy"]],
    )

    font = load_bold_font()
    curve = bpy.data.curves.new(name="TotemText_Curve", type="FONT")
    curve.body = "372"
    curve.size = 0.52
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.extrude = 0.03
    if font is not None:
        curve.font = font
    curve.materials.append(mats["sign_text"])
    t_obj = bpy.data.objects.new("TotemText_372", curve)
    t_obj.location = (-29.55, 13.5, 2.85)
    t_obj.rotation_euler = Euler((math.radians(90), 0.0, math.radians(-90)), "XYZ")
    link_obj(t_obj, col)


# ---------------------------------------------------------------------------
# Public Plaza, Sidewalk, Seoul Station Exit 12, Trees, Bollards & Hangang-daero
# ---------------------------------------------------------------------------

def build_streetscape_and_road(col, mats):
    env_mats = [
        mats["ground_urban"],   # 0
        mats["plaza_stone"],    # 1
        mats["granite_dark"],   # 2
        mats["asphalt"],        # 3
        mats["road_white"],     # 4
        mats["road_yellow"],    # 5
        mats["alu_dark"],       # 6
        mats["alu_silver"],     # 7
        mats["led_warm"],       # 8
        mats["lamp_glow"],      # 9
        mats["subway_blue"],    # 10
        mats["tree_trunk"],     # 11
    ]

    bm_env = bmesh.new()
    bm_foliage = bmesh.new()
    bm_sub_glass = bmesh.new()

    # 1. Expansive urban base ground plane (2400 x 2400 m so aerial.png has clean distant horizon)
    add_box(bm_env, (0.0, 0.0, -0.35), (2400.0, 2400.0, 0.40), mat_index=0)

    # 2. East Sidewalk & Granite Public Plaza
    add_box(bm_env, (16.0, 0.0, -0.05), (98.0, 1800.0, 0.24), mat_index=1)
    add_box(bm_env, (-1.0, 0.0, 0.04), (56.0, 68.0, 0.14), mat_index=1)
    add_box(bm_env, (-33.0, 0.0, 0.02), (0.45, 1800.0, 0.24), mat_index=2)

    # 3. West Sidewalk
    add_box(bm_env, (-145.0, 0.0, -0.05), (144.0, 1800.0, 0.24), mat_index=1)
    add_box(bm_env, (-73.0, 0.0, 0.02), (0.45, 1800.0, 0.24), mat_index=2)

    # 4. Hangang-daero (40 m wide 10-lane arterial road)
    add_box(bm_env, (-53.0, 0.0, -0.10), (40.0, 1800.0, 0.12), mat_index=3)

    # Central BRT Bus Lane Median Strips
    for my_c in (-310.0, -160.0, -10.0, 140.0, 290.0):
        add_box(bm_env, (-53.0, my_c, 0.04), (3.8, 120.0, 0.22), mat_index=2)
    for by in (-22.0, 18.0):
        add_box(bm_env, (-53.0, by, 3.1), (2.8, 16.0, 0.16), mat_index=6)
        for py in (by - 6.0, by, by + 6.0):
            add_box(bm_env, (-53.0, py, 1.55), (0.18, 0.18, 3.0), mat_index=6)

    for lx in (-55.3, -50.7):
        add_box(bm_env, (lx, 0.0, -0.03), (0.18, 1600.0, 0.02), mat_index=5)
    lane_xs = [-69.0, -65.0, -61.0, -57.2, -48.8, -45.0, -41.0, -37.0]
    for lx in lane_xs:
        for y in range(-650, 650, 14):
            add_box(bm_env, (lx, float(y), -0.03), (0.16, 6.0, 0.02), mat_index=4)

    for cx in range(-71, -34, 2):
        add_box(bm_env, (float(cx), 46.0, -0.025), (0.85, 6.0, 0.02), mat_index=4)

    # Cross street (Huam-ro)
    add_box(bm_env, (60.0, 60.0, -0.08), (200.0, 16.0, 0.18), mat_index=3)

    # 5. Architectural Granite Planters + Smooth Stylized Trees
    planter_spots = [
        (-28.8, -16.5, 4.6, 8.5),
        (-28.8, -26.5, 4.6, 6.5),
        (-28.8, 21.0, 4.6, 7.0),
        (-16.0, 29.0, 9.0, 4.0),
    ]
    rng = random.Random(101)
    for px, py, sx, sy in planter_spots:
        add_box(bm_env, (px, py, 0.36), (sx, sy, 0.56), mat_index=2)
        n_trees = 2 if max(sx, sy) > 6.5 else 1
        for t in range(n_trees):
            if sy >= sx:
                tx = px
                ty = py + (0.0 if n_trees == 1 else (-sy * 0.25 if t == 0 else sy * 0.25))
            else:
                tx = px + (0.0 if n_trees == 1 else (-sx * 0.25 if t == 0 else sx * 0.25))
                ty = py
            trunk_h = 3.2 + rng.uniform(-0.3, 0.4)
            add_cylinder(bm_env, (tx, ty, 0.5 + trunk_h * 0.5), 0.15, trunk_h, segments=12, mat_index=11)
            canopy_z = 0.5 + trunk_h + 0.9
            for ox, oy, oz, rad in [
                (0.0, 0.0, 0.55, 1.55),
                (-0.85, 0.45, 0.0, 1.18),
                (0.80, -0.45, 0.08, 1.22),
                (0.28, 0.80, -0.08, 1.10),
                (-0.48, -0.70, 0.15, 1.12),
            ]:
                m_ico = Matrix.Translation((tx + ox, ty + oy, canopy_z + oz))
                bmesh.ops.create_icosphere(bm_foliage, subdivisions=3, radius=rad, matrix=m_ico)

    # 6. Warm Pedestrian Bollard Lights
    for by in (-12.5, -9.0, -5.5, 5.5, 9.0, 12.5, 16.5):
        bx = -29.8
        add_cylinder(bm_env, (bx, by, 0.45), 0.11, 0.90, segments=12, mat_index=6)
        add_cylinder(bm_env, (bx, by, 0.78), 0.115, 0.14, segments=12, mat_index=8)

    # 7. Seoul Station Exit 12 Subway Entrance Hood
    sx, sy = -30.5, 30.5
    add_box(bm_env, (sx - 1.65, sy, 0.65), (0.28, 7.6, 1.15), mat_index=2)
    add_box(bm_env, (sx + 1.65, sy, 0.65), (0.28, 7.6, 1.15), mat_index=2)
    add_box(bm_env, (sx, sy + 3.7, 0.65), (3.55, 0.28, 1.15), mat_index=2)
    mat_sub = (
        Matrix.Translation((sx, sy + 0.4, 3.15))
        @ Matrix.Rotation(math.radians(-8), 4, "X")
        @ Matrix.Diagonal((3.7, 7.8, 0.16, 1.0))
    )
    res = bmesh.ops.create_cube(bm_env, size=1.0, matrix=mat_sub)
    for v in res["verts"]:
        for f in v.link_faces:
            f.material_index = 6
    for px_off in (-1.65, 1.65):
        for py_off in (-2.8, 0.4, 3.6):
            add_box(bm_env, (sx + px_off, sy + py_off, 1.9), (0.14, 0.14, 2.4), mat_index=6)
    add_box(bm_env, (sx, sy - 3.3, 2.65), (3.6, 0.22, 0.48), mat_index=10)
    add_box(bm_sub_glass, (sx - 1.65, sy + 0.4, 2.0), (0.06, 6.8, 1.7), mat_index=0)
    add_box(bm_sub_glass, (sx + 1.65, sy + 0.4, 2.0), (0.06, 6.8, 1.7), mat_index=0)

    # 8. Minimalist Streetlamps (offset so none directly cuts across entrance monolith in detail.png)
    for y in range(-280, 340, 36):
        ey = float(y) + 6.0  # puts lamps near -30, +6? Wait: -280+6=-274 -> ... -22, +14 -> let's use offset -14 -> -14, +22!
        ey = float(y) - 14.0
        add_cylinder(bm_env, (-33.8, ey, 4.6), 0.12, 9.2, segments=10, mat_index=6)
        add_box(bm_env, (-35.3, ey, 9.15), (3.2, 0.14, 0.14), mat_index=6)
        add_box(bm_env, (-36.7, ey, 9.02), (0.85, 0.32, 0.14), mat_index=9)

        wy = float(y) + 4.0
        add_cylinder(bm_env, (-72.2, wy, 4.6), 0.12, 9.2, segments=10, mat_index=6)
        add_box(bm_env, (-70.7, wy, 9.15), (3.2, 0.14, 0.14), mat_index=6)
        add_box(bm_env, (-69.3, wy, 9.02), (0.85, 0.32, 0.14), mat_index=9)

    create_mesh_object("Streetscape_HangangDaero", bm_env, col, materials=env_mats)
    create_mesh_object("Streetscape_TreeFoliage", bm_foliage, col, materials=[mats["tree_leaf"]], smooth=True)
    create_mesh_object("SubwayExit12_Glass", bm_sub_glass, col, materials=[mats["glass_canopy"]])


# ---------------------------------------------------------------------------
# Surrounding Context Buildings (Simple Grey Massing Boxes)
# ---------------------------------------------------------------------------

def build_context_buildings(col, mats):
    bm_ctx = bmesh.new()
    ctx_mats = [mats["context_grey"], mats["context_grey_dark"]]

    # 1. Centreville Asterium Seoul Residential Towers (East, behind KDB Life Tower)
    asterium_towers = [
        (64.0, -36.0, 25.0, 23.0, 122.0, 0),   # A동
        (74.0, 14.0, 26.0, 24.0, 146.0, 0),    # B동
        (110.0, -14.0, 26.0, 24.0, 146.0, 1),  # C동
    ]
    for cx, cy, sx, sy, h, mi in asterium_towers:
        add_box(bm_ctx, (cx, cy, h * 0.5), (sx, sy, h), mat_index=mi)
        add_box(bm_ctx, (cx, cy, 7.0), (sx + 4.0, sy + 4.0, 14.0), mat_index=1)

    # 17F Skybridge connecting A-B and B-C
    add_box(bm_ctx, (69.0, -11.0, 68.5), (8.0, 28.0, 5.2), mat_index=1, rot_z=math.radians(-10))
    add_box(bm_ctx, (92.0, 0.0, 68.5), (30.0, 8.0, 5.2), mat_index=1, rot_z=math.radians(-35))

    # 2. Twin City Namsan (South along Hangang-daero)
    add_box(bm_ctx, (2.0, -112.0, 7.0), (42.0, 76.0, 14.0), mat_index=1)
    add_box(bm_ctx, (0.0, -92.0, 52.0), (30.0, 24.0, 104.0), mat_index=0)
    add_box(bm_ctx, (2.0, -132.0, 52.0), (30.0, 24.0, 104.0), mat_index=0)

    # 3. Gateway Tower (North across Huam-ro)
    add_box(bm_ctx, (6.0, 102.0, 47.0), (38.0, 34.0, 94.0), mat_index=0)

    # 4. Seoul Square (Farther North along Hangang-daero)
    add_box(bm_ctx, (18.0, 225.0, 44.0), (46.0, 118.0, 88.0), mat_index=1)

    # 5. Distant East / South-East Urban Massing Blocks
    bg_blocks = [
        (160.0, 50.0, 36.0, 36.0, 62.0, 1),
        (155.0, -88.0, 42.0, 34.0, 54.0, 1),
        (105.0, 118.0, 40.0, 38.0, 72.0, 0),
        (90.0, -165.0, 38.0, 32.0, 48.0, 1),
    ]
    for cx, cy, sx, sy, h, mi in bg_blocks:
        add_box(bm_ctx, (cx, cy, h * 0.5), (sx, sy, h), mat_index=mi)

    # 6. West Side Across Hangang-daero (Seoul Station low/mid-rise context)
    west_blocks = [
        (-135.0, 195.0, 56.0, 96.0, 24.0, 1),
        (-132.0, -115.0, 44.0, 52.0, 32.0, 1),
        (-205.0, -20.0, 48.0, 68.0, 26.0, 1),
    ]
    for cx, cy, sx, sy, h, mi in west_blocks:
        add_box(bm_ctx, (cx, cy, h * 0.5), (sx, sy, h), mat_index=mi)

    create_mesh_object("Context_NeighborBuildings", bm_ctx, col, materials=ctx_mats)


# ---------------------------------------------------------------------------
# Dusk / Sunset Sky World Shader & Scene Lighting
# ---------------------------------------------------------------------------

def setup_sunset_world_and_lights(col):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("Sunset_Seoul_World")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    out.location = (900, 0)

    bg = nt.nodes.new("ShaderNodeBackground")
    bg.location = (680, 0)
    bg.inputs["Strength"].default_value = 1.10

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-800, 0)

    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-560, 150)

    map_z = nt.nodes.new("ShaderNodeMapRange")
    map_z.location = (-360, 150)
    map_z.clamp = True
    map_z.inputs["From Min"].default_value = -0.02
    map_z.inputs["From Max"].default_value = 0.62

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.location = (-120, 150)
    cr = ramp.color_ramp
    cr.interpolation = "B_SPLINE"
    cr.elements[0].position = 0.00
    cr.elements[0].color = (0.03, 0.035, 0.06, 1.0)     # dark dusk horizon base
    cr.elements[1].position = 0.045
    cr.elements[1].color = (0.98, 0.28, 0.06, 1.0)     # rich fiery sunset horizon
    e2 = cr.elements.new(0.13)
    e2.color = (0.96, 0.45, 0.16, 1.0)                 # golden amber-orange
    e3 = cr.elements.new(0.26)
    e3.color = (0.56, 0.22, 0.34, 1.0)                 # sunset rose-magenta
    e4 = cr.elements.new(0.46)
    e4.color = (0.11, 0.17, 0.38, 1.0)                 # deep twilight cobalt
    e5 = cr.elements.new(0.84)
    e5.color = (0.03, 0.055, 0.145, 1.0)               # evening zenith navy

    # Directional sunset glow toward West-Southwest
    dot_node = nt.nodes.new("ShaderNodeVectorMath")
    dot_node.operation = "DOT_PRODUCT"
    dot_node.location = (-560, -160)
    dot_node.inputs[1].default_value = (-0.88, -0.45, 0.12)

    glow_map = nt.nodes.new("ShaderNodeMapRange")
    glow_map.location = (-360, -160)
    glow_map.clamp = True
    glow_map.inputs["From Min"].default_value = 0.30
    glow_map.inputs["From Max"].default_value = 1.0

    glow_pow = nt.nodes.new("ShaderNodeMath")
    glow_pow.operation = "POWER"
    glow_pow.location = (-160, -160)
    glow_pow.inputs[1].default_value = 2.8

    mix_sun = nt.nodes.new("ShaderNodeMix")
    mix_sun.data_type = "RGBA"
    mix_sun.blend_type = "ADD"
    mix_sun.location = (160, 80)
    mix_sun.inputs["B"].default_value = (1.65, 0.65, 0.20, 1.0)

    # Wispy golden-lit sunset clouds
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.location = (-560, -420)
    mapping.inputs["Scale"].default_value = (1.5, 1.5, 8.0)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-340, -420)
    noise.inputs["Scale"].default_value = 3.0
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.56

    cloud_ramp = nt.nodes.new("ShaderNodeValToRGB")
    cloud_ramp.location = (-120, -420)
    cloud_ramp.color_ramp.elements[0].position = 0.48
    cloud_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cloud_ramp.color_ramp.elements[1].position = 0.76
    cloud_ramp.color_ramp.elements[1].color = (0.34, 0.34, 0.34, 1.0)

    cloud_mask = nt.nodes.new("ShaderNodeMapRange")
    cloud_mask.location = (-120, -260)
    cloud_mask.clamp = True
    cloud_mask.inputs["From Min"].default_value = 0.03
    cloud_mask.inputs["From Max"].default_value = 0.16

    cloud_mul = nt.nodes.new("ShaderNodeMath")
    cloud_mul.operation = "MULTIPLY"
    cloud_mul.location = (140, -320)

    mix_clouds = nt.nodes.new("ShaderNodeMix")
    mix_clouds.data_type = "RGBA"
    mix_clouds.blend_type = "MIX"
    mix_clouds.location = (420, 60)
    mix_clouds.inputs["B"].default_value = (0.98, 0.46, 0.22, 1.0)

    nt.links.new(tex_coord.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], map_z.inputs["Value"])
    nt.links.new(map_z.outputs["Result"], ramp.inputs["Fac"])

    nt.links.new(tex_coord.outputs["Generated"], dot_node.inputs[0])
    nt.links.new(dot_node.outputs["Value"], glow_map.inputs["Value"])
    nt.links.new(glow_map.outputs["Result"], glow_pow.inputs[0])

    nt.links.new(glow_pow.outputs["Value"], mix_sun.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mix_sun.inputs["A"])

    nt.links.new(tex_coord.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], cloud_ramp.inputs["Fac"])
    nt.links.new(sep.outputs["Z"], cloud_mask.inputs["Value"])
    nt.links.new(cloud_ramp.outputs["Color"], cloud_mul.inputs[0])
    nt.links.new(cloud_mask.outputs["Result"], cloud_mul.inputs[1])

    nt.links.new(cloud_mul.outputs["Value"], mix_clouds.inputs["Factor"])
    nt.links.new(mix_sun.outputs["Result"], mix_clouds.inputs["A"])
    nt.links.new(mix_clouds.outputs["Result"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # --- Scene Lights ---
    # 1. Warm Low-Angle Sunset Sun (elevation ~9 deg from West-Southwest)
    sun_data = bpy.data.lights.new("Sun_Sunset", type="SUN")
    sun_data.energy = 2.6
    sun_data.color = (1.0, 0.50, 0.22)
    sun_data.angle = math.radians(2.5)
    sun_obj = bpy.data.objects.new("Sun_Sunset", sun_data)
    sun_obj.rotation_euler = Euler((math.radians(81), math.radians(0), math.radians(-116)), "XYZ")
    link_obj(sun_obj, col)

    # 2. Cool Twilight Fill (no shadows needed -> prevents shadow buffer overflow!)
    fill_data = bpy.data.lights.new("Sun_TwilightFill", type="SUN")
    fill_data.energy = 0.42
    fill_data.color = (0.38, 0.56, 1.0)
    fill_data.use_shadow = False
    fill_obj = bpy.data.objects.new("Sun_TwilightFill", fill_data)
    fill_obj.rotation_euler = Euler((math.radians(52), math.radians(0), math.radians(55)), "XYZ")
    link_obj(fill_obj, col)

    # 3. Warm Architectural Lobby Interior Lights (balanced so plaza isn't blown out!)
    for idx, ly in enumerate((-9.5, 0.0, 9.5)):
        ld = bpy.data.lights.new(f"Lobby_Light_{idx}", type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = 9.0
        ld.size_y = 7.0
        ld.energy = 4200.0
        ld.color = (1.0, 0.78, 0.46)
        ld.use_shadow = (idx == 1)  # Only center lobby light casts shadows
        lo = bpy.data.objects.new(f"Lobby_Light_{idx}", ld)
        lo.location = (-13.5, ly, 6.8)
        link_obj(lo, col)

    # 4. Under-Canopy Entrance Downlight (warm inviting glow without whiteout)
    cd = bpy.data.lights.new("Canopy_Downlight", type="AREA")
    cd.shape = "RECTANGLE"
    cd.size = 4.2
    cd.size_y = 16.0
    cd.energy = 2600.0
    cd.color = (1.0, 0.80, 0.50)
    cd.use_shadow = True
    co = bpy.data.objects.new("Canopy_Downlight", cd)
    co.location = (-23.2, 0.0, 5.15)
    link_obj(co, col)

    # 5. Subtle Warm Facade Uplights along Podium Base (shadowless fill)
    for idx, (ux, uy) in enumerate([(-22.5, -14.0), (-22.5, 14.0), (-8.0, 24.5)]):
        ud = bpy.data.lights.new(f"Podium_Uplight_{idx}", type="POINT")
        ud.energy = 1200.0
        ud.shadow_soft_size = 1.4
        ud.color = (1.0, 0.74, 0.42)
        ud.use_shadow = False
        uo = bpy.data.objects.new(f"Podium_Uplight_{idx}", ud)
        uo.location = (ux, uy, 1.3)
        link_obj(uo, col)


# ---------------------------------------------------------------------------
# Cameras & Render Settings (Eevee, 1920x1080)
# ---------------------------------------------------------------------------

def create_camera(name, loc, target, lens_mm, shift_y=0.0, col=None):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.2
    cam_data.clip_end = 3500.0
    cam_data.shift_y = shift_y

    cam_obj = bpy.data.objects.new(name, cam_data)
    cam_obj.location = Vector(loc)

    direction = Vector(target) - Vector(loc)
    rot_quat = direction.to_track_quat("-Z", "Y")
    cam_obj.rotation_euler = rot_quat.to_euler()

    if col is not None:
        link_obj(cam_obj, col)
    else:
        bpy.context.scene.collection.objects.link(cam_obj)
    return cam_obj


def setup_render_settings():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"

    eevee = scene.eevee
    eevee.taa_render_samples = 64
    if hasattr(eevee, "use_raytracing"):
        eevee.use_raytracing = True
    if hasattr(eevee, "use_shadows"):
        eevee.use_shadows = True
    if hasattr(eevee, "shadow_pool_size"):
        try:
            eevee.shadow_pool_size = "1024"
        except Exception:
            pass

    for vt in ("AgX", "Filmic", "Standard"):
        try:
            scene.view_settings.view_transform = vt
            break
        except Exception:
            pass
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        try:
            scene.view_settings.look = "None"
        except Exception:
            pass
    scene.view_settings.exposure = -0.25


def build_cameras(col):
    # 1. hero.png: Across Hangang-daero at human eye level (Z=1.75m), full building from sidewalk to crown
    cam_hero = create_camera(
        "Cam_Hero",
        loc=(-146.0, 76.0, 1.75),
        target=(-4.0, 2.0, 68.0),
        lens_mm=18.0,
        shift_y=0.03,
        col=col,
    )

    # 2. aerial.png: 45-degree elevated 3/4 view showing entire tower, crown/helipad, Hangang-daero & neighbors
    cam_aerial = create_camera(
        "Cam_Aerial",
        loc=(-215.0, 165.0, 215.0),
        target=(14.0, -8.0, 52.0),
        lens_mm=30.0,
        shift_y=0.0,
        col=col,
    )

    # 3. detail.png: Low-rise entrance canopy, revolving doors, warmly lit 1F lobby, granite podium & plaza
    cam_detail = create_camera(
        "Cam_Detail",
        loc=(-50.0, 22.0, 3.1),
        target=(-17.5, -1.5, 9.6),
        lens_mm=26.0,
        shift_y=0.03,
        col=col,
    )

    return {
        "hero.png": cam_hero,
        "aerial.png": cam_aerial,
        "detail.png": cam_detail,
    }


# ---------------------------------------------------------------------------
# Main Build & Render Pipeline
# ---------------------------------------------------------------------------

def main():
    clear_scene()

    col_tower = get_or_create_collection("01_OliveYoung_HQ_Tower")
    col_podium = get_or_create_collection("02_Podium_Lobby_Entrance")
    col_sign = get_or_create_collection("03_Signage")
    col_street = get_or_create_collection("04_Streetscape_HangangDaero")
    col_ctx = get_or_create_collection("05_Context_Buildings")
    col_cam = get_or_create_collection("06_Cameras_Lights")

    mats = build_materials()
    build_main_tower(col_tower, mats)
    build_podium_and_lobby(col_podium, mats)
    build_top_signage(col_sign, mats)
    build_streetscape_and_road(col_street, mats)
    build_context_buildings(col_ctx, mats)
    setup_sunset_world_and_lights(col_cam)
    setup_render_settings()
    cameras = build_cameras(col_cam)

    scene = bpy.context.scene
    scene.camera = cameras["hero.png"]

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print(f"[INFO] Saved blend file: {BLEND_PATH}")

    for fname, cam in cameras.items():
        scene.camera = cam
        out_path = os.path.join(OUT_DIR, fname)
        scene.render.filepath = out_path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"[INFO] Rendered {fname} in {time.time() - t0:.2f}s -> {out_path}")

    print(f"[DONE] Total script runtime: {time.time() - START_TIME:.2f}s")


if __name__ == "__main__":
    main()
