"""TROPICO v3 — major landmass expansion.

Starts from the v2 scene, removes the v2 shoreline apron/ring, expands the real
terrain by 25% in X and 20% in Y (1.50x land area), repositions the existing
assets, connects the lighthouse headland with a rear isthmus and builds a larger
floating underside.  Renders the mandatory blockout and saves a working file for
refinement_v3.py.

    blender -b --factory-startup --python scripts/expansion_v3.py
"""

import bpy
import math
import random
import sys
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
import assets as A  # noqa: E402

V2 = ROOT / "project" / "tropico_mini_island_v2.blend"
V2_BACKUP = ROOT / "project" / "tropico_mini_island_v2_backup.blend"
V1_BACKUP = ROOT / "project" / "tropico_mini_island_v1_backup.blend"
WORK = ROOT / "project" / "tropico_mini_island_v3_working.blend"
RENDERS = ROOT / "renders"
BLOCKOUT = RENDERS / "v3_blockout.png"

SX = 1.25
SY = 1.20
C = Vector((-0.8, -0.2, 0.0))

# World-coordinate meshes that must stretch with the terrain, not move as props.
WORLD_MESH = {
    "TERRAIN_MainIsland", "TERRAIN_LighthouseIslet", "WATER_Lagoon",
    "WATER_BridgeInlet", "FX_Waterfall", "FX_FallFoam_Fan",
}

# v2 additions that formed the rejected cyan apron/ring and its details.
DELETE_PREFIXES = (
    "V2_TERRAIN_", "V2_WATER_", "V2_ROCK_", "V2_DETAIL_", "V2_FX_",
    "WATER_Ripple_", "WATER_LagoonFoam_", "FX_Waterfall_foam",
    "DETAIL_CapybaraFlower",
)

CAM_ORTHO = 24.3
CAM_TARGET = Vector((2.40, -1.20, 2.00))


def wrap(a):
    while a > math.pi:
        a -= TAU
    while a < -math.pi:
        a += TAU
    return a


TAU = math.pi * 2.0


def coll(name):
    c = bpy.data.collections.get(name)
    if c is None:
        raise RuntimeError("missing collection " + name)
    return c


def materials_map():
    return {m.name[4:].lower(): m for m in bpy.data.materials
            if m.name.startswith("MAT_")}


def ensure_v3_materials(M):
    if "earth" not in M:
        m = bpy.data.materials.new("MAT_V3_EARTH")
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.16, 0.10, 0.065, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.9
        m.diffuse_color = (0.16, 0.10, 0.065, 1.0)
        M["earth"] = m
    return M


def mesh_verts(obj):
    return [obj.matrix_world @ v.co for v in obj.data.vertices]


def obj_ray(obj, x, y, z=30.0):
    hit, loc, normal, index = obj.ray_cast(Vector((x, y, z)),
                                           Vector((0.0, 0.0, -1.0)))
    return loc.z if hit else None


def ground_z(x, y):
    best = None
    for name in ("TERRAIN_MainIsland", "V3_TERRAIN_Isthmus"):
        obj = bpy.data.objects.get(name)
        if not obj:
            continue
        z = obj_ray(obj, x, y)
        if z is not None and (best is None or z > best):
            best = z
    return best


def add_mesh(name, verts, faces, materials, collection, face_mats=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate(verbose=False)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    for m in (materials if isinstance(materials, (list, tuple)) else [materials]):
        mesh.materials.append(m)
    for i, p in enumerate(mesh.polygons):
        p.use_smooth = False
        if face_mats and i < len(face_mats):
            p.material_index = min(face_mats[i], len(mesh.materials) - 1)
    return obj


def clean_v2():
    for obj in list(bpy.data.objects):
        if any(obj.name.startswith(p) for p in DELETE_PREFIXES):
            me = obj.data if obj.type == "MESH" else None
            bpy.data.objects.remove(obj, do_unlink=True)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)


def scale_terrain_and_water():
    for name in WORLD_MESH:
        obj = bpy.data.objects.get(name)
        if not obj:
            print("V3_MISSING_WORLD|" + name, flush=True)
            continue
        for v in obj.data.vertices:
            v.co.x = C.x + (v.co.x - C.x) * SX
            v.co.y = C.y + (v.co.y - C.y) * SY
        obj.data.update()
    bpy.context.view_layer.update()


def spread_objects():
    skipped = []
    for obj in bpy.context.scene.objects:
        if obj.name in WORLD_MESH or obj.name == "WATER_Ocean":
            continue
        if obj.name.startswith("LIGHT_") or obj.name.startswith("CAM_"):
            continue
        if obj.parent is not None:
            skipped.append(obj.name)
            continue
        obj.location.x = C.x + (obj.location.x - C.x) * SX
        obj.location.y = C.y + (obj.location.y - C.y) * SY
    if skipped:
        print("V3_SKIP_PARENTED|" + ",".join(skipped), flush=True)


def build_isthmus(M):
    """A broad grassy land neck connects the lighthouse headland to the island."""
    main = bpy.data.objects["TERRAIN_MainIsland"]
    isle = bpy.data.objects["TERRAIN_LighthouseIslet"]
    # scan for the main-island east edge and the islet west edge around y=3.4
    y = 3.4
    xs_main = []
    xs_isle = []
    for i in range(0, 100):
        x = 3.0 + i * 0.1
        a = obj_ray(main, x, y)
        if a is not None and a > 0.02:
            xs_main.append((x, a))
        b = obj_ray(isle, x, y)
        if b is not None and b > 0.02:
            xs_isle.append((x, b))
    if not xs_main or not xs_isle:
        print("V3_ISTHMUS_SCAN_FAIL", flush=True)
        return None
    x0, z0 = xs_main[-1]
    x1, z1 = xs_isle[0]
    if x1 <= x0:
        x1 = x0 + 1.0
    top = max(z0, z1, 0.65) + 0.12
    width = 1.35
    segments = 7
    verts = []
    faces = []
    for i in range(segments + 1):
        t = i / segments
        x = x0 - 0.55 + (x1 - x0 + 1.1) * t
        z = top + 0.08 * math.sin(math.pi * t)
        w = width * (1.0 + 0.12 * math.sin(math.pi * t))
        for dy, zz in ((-w, -0.55), (-w * 0.94, z - 0.18), (0.0, z),
                       (w * 0.94, z - 0.18), (w, -0.55)):
            verts.append((x, y + dy, zz))
    for i in range(segments):
        for k in range(4):
            a = i * 5 + k
            b = (i + 1) * 5 + k
            faces.append((a, b, b + 1, a + 1))
    fm = []
    for i in range(segments):
        for k in range(4):
            if k == 2:
                fm.append(0)  # grassy top
            elif k in (1, 3):
                fm.append(1)  # rock shoulder
            else:
                fm.append(2)  # dark rock side
    obj = add_mesh("V3_TERRAIN_Isthmus", verts, faces,
                   [M["grass"], M["rock"], M["rock_dark"]],
                   coll("01_TERRAIN"), fm)
    obj["v3_role"] = "connected lighthouse isthmus"
    print("V3_ISTHMUS|%.2f..%.2f|top=%.2f" % (x0, x1, top), flush=True)
    return obj


def build_underside(M):
    """Large tapered floating-island underside (hidden below the ocean)."""
    seg = 28
    rings = ((8.2, 7.4, -1.1), (6.1, 5.4, -2.8), (3.4, 3.0, -4.8),
             (1.2, 1.0, -6.4))
    verts = []
    for rx, ry, z in rings:
        for i in range(seg):
            a = TAU * i / seg
            j = 1.0 + 0.05 * math.sin(3 * a + 0.7)
            verts.append((C.x + rx * j * math.cos(a),
                          C.y + ry * j * math.sin(a), z))
    bottom = len(verts)
    verts.append((C.x, C.y, -7.2))
    faces = []
    fm = []
    for r in range(len(rings) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            a = r * seg + i
            b = r * seg + j
            c = (r + 1) * seg + i
            d = (r + 1) * seg + j
            faces.append((a, b, d, c))
            fm.append(0 if (i + r) % 3 else 1)
    last = (len(rings) - 1) * seg
    for i in range(seg):
        j = (i + 1) % seg
        faces.append((last + i, last + j, bottom))
        fm.append(1)
    obj = add_mesh("V3_TERRAIN_Underside", verts, faces,
                   [M["rock_dark"], M["rock_warm"], M["earth"]],
                   coll("01_TERRAIN"), fm)
    obj["v3_role"] = "expanded tapered underside"
    return obj


def find_pier_land():
    pier = bpy.data.objects["PIER_Main"]
    axis = Vector((math.cos(math.radians(-20.0)), math.sin(math.radians(-20.0)), 0))
    root = pier.location.copy()
    for i in range(14):
        z = ground_z(root.x, root.y)
        if z is not None and z > 0.06:
            break
        root -= axis * 0.22
    delta = Vector((root.x - pier.location.x, root.y - pier.location.y, 0.0))
    if delta.length > 1e-5:
        for cname in ("07_PIER", "08_BOAT"):
            for obj in coll(cname).objects:
                obj.location += delta
        fisher = bpy.data.objects.get("CHAR_Fisherman")
        if fisher:
            fisher.location += delta
        print("V3_PIER_SHIFT|(%.2f,%.2f)" % (delta.x, delta.y), flush=True)
    return delta


def place_boat_at_pier_end(M):
    pier = bpy.data.objects["PIER_Main"]
    ang = math.radians(-20.0)
    axis = Vector((math.cos(ang), math.sin(ang), 0.0))
    side = Vector((-axis.y, axis.x, 0.0))
    end = pier.location + axis * 6.15 + side * 0.25
    boat = bpy.data.objects["BOAT_Sailboat"]
    boat.location = (end.x, end.y, 0.10)
    boat.rotation_euler = (0.0, 0.0, math.radians(163.0))
    # rebuild the mooring rope from the bow to the pier end
    rope = bpy.data.objects.get("BOAT_MooringRope")
    if rope:
        me = rope.data
        bpy.data.objects.remove(rope, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    bow = Vector((boat.location.x + 1.20 * math.cos(math.radians(163.0)),
                  boat.location.y + 1.20 * math.sin(math.radians(163.0)), 0.62))
    pier_head = Vector((end.x, end.y, 0.92))
    A.cyl("BOAT_MooringRope", bow, pier_head, 0.022, 0.022,
          M["wood_pale"], coll("08_BOAT"), 4)
    print("V3_BOAT|end=%.2f,%.2f" % (end.x, end.y), flush=True)


def regroup_beach():
    # Keep the umbrella, pull the loungers into one open recreation pocket.
    umbrella = bpy.data.objects["BEACH_Umbrella"]
    ux, uy = -1.35, -5.15
    umbrella.location = (ux, uy, (ground_z(ux, uy) or 0.25) + 0.01)
    for name, x, y, rz in (("BEACH_Lounger_A", -2.85, -5.55, 18.0),
                            ("BEACH_Lounger_B", -0.05, -5.25, -9.0)):
        obj = bpy.data.objects[name]
        obj.location = (x, y, (ground_z(x, y) or 0.25) + 0.01)
        obj.rotation_euler = (0.0, 0.0, math.radians(rz))
    # clear sand path props on the left of the beach
    for name, x, y, rz in (("PROP_Signpost", -4.20, -5.55, 4.0),
                            ("BEACH_Surfboard", -4.55, -4.25, 28.0),
                            ("PROP_Sandcastle", -5.00, -6.10, 18.0),
                            ("PROP_Crate_Beach", 3.90, -4.30, 24.0)):
        obj = bpy.data.objects.get(name)
        if not obj:
            continue
        z = ground_z(x, y)
        if z is None:
            continue
        obj.location = (x, y, z + (0.94 if name == "BEACH_Surfboard" else 0.02))
        obj.rotation_euler = (obj.rotation_euler.x, obj.rotation_euler.y,
                              math.radians(rz))


def sample_waterline(obj, cx, cy, nseg, rmax):
    out = []
    for i in range(nseg):
        a = TAU * i / nseg
        lo, hi = 1.0, rmax
        zlo = obj_ray(obj, cx + math.cos(a) * lo, cy + math.sin(a) * lo)
        if zlo is None or zlo <= 0.0:
            continue
        for _ in range(24):
            mid = 0.5 * (lo + hi)
            z = obj_ray(obj, cx + math.cos(a) * mid, cy + math.sin(a) * mid)
            if z is None or z <= 0.0:
                hi = mid
            else:
                lo = mid
        out.append((a, lo))
    return out


def build_coast(M, samples, name_prefix, center, cx, cy):
    n = len(samples)
    if n < 8:
        return None, None
    foam_v = []
    foam_f = []
    for a, r0 in samples:
        ri = r0 - 0.07
        ro = r0 + 0.15
        foam_v.append((cx + ri * math.cos(a), cy + ri * math.sin(a), 0.062))
        foam_v.append((cx + ro * math.cos(a), cy + ro * math.sin(a), 0.054))
    for i in range(n):
        j = (i + 1) % n
        a, b = 2 * i, 2 * j
        foam_f.append((a + 1, b + 1, b))
        foam_f.append((a + 1, b, a))
    foam = add_mesh(name_prefix + "_Foam", foam_v, foam_f, M["foam"],
                    coll("02_WATER"))
    # thin two-step shallow water: 0.38 m light strip, then ocean material
    sv = []
    sf = []
    fm = []
    for a, r0 in samples:
        r1 = r0 + 0.06
        r2 = r1 + 0.38 + 0.05 * math.sin(3 * a + 1.1)
        r3 = r2 + 0.85 + 0.10 * math.sin(2 * a + 2.0)
        for r, z in ((r1, 0.024), (r2, 0.020), (r3, 0.016)):
            sv.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    for i in range(n):
        j = (i + 1) % n
        for ring in range(2):
            a = i * 3 + ring
            b = j * 3 + ring
            sf.append((a + 1, b + 1, b))
            sf.append((a + 1, b, a))
            fm.extend([ring, ring])
    shallow = add_mesh(name_prefix + "_Shallows", sv, sf,
                       [M["shallow"], M["ocean"]], coll("02_WATER"), fm)
    return foam, shallow


def build_paths(M):
    stones = [
        (-4.25, -1.20), (-3.95, -1.95), (-3.55, -2.75), (-3.15, -3.55),
        (-2.70, -4.30), (-2.15, -5.00), (-1.55, -5.45),
        (0.00, -4.70), (1.40, -5.00), (2.80, -4.80), (4.00, -4.00),
        (4.90, -2.80), (5.40, -1.40), (5.40, 0.00), (5.20, 1.00),
    ]
    for i, (x, y) in enumerate(stones):
        z = ground_z(x, y)
        if z is None:
            continue
        A.ico("V3_DETAIL_PathStone_%d" % (i + 1), (x, y, z + 0.035),
              (0.30, 0.25, 0.055),
              M["rock_light"] if i % 2 else M["sand_wet"],
              coll("14_DETAILS"), subdiv=1, rot=(0, 0, i * 0.65),
              seed=3100 + i)


def measure_land():
    objs = [bpy.data.objects.get(n) for n in
            ("TERRAIN_MainIsland", "TERRAIN_LighthouseIslet",
             "V3_TERRAIN_Isthmus", "V3_TERRAIN_Underside")]
    area = 0.0
    pts = []
    for obj in objs:
        if not obj:
            continue
        if "Underside" in obj.name:
            continue
        me = obj.data
        mw = obj.matrix_world
        for p in me.polygons:
            vs = [mw @ me.vertices[i].co for i in p.vertices]
            cz = sum(v.z for v in vs) / len(vs)
            if cz < 0.0:
                continue
            a = 0.0
            for k in range(1, len(vs) - 1):
                v1, v2, v3 = vs[0], vs[k], vs[k + 1]
                a += 0.5 * abs((v2.x - v1.x) * (v3.y - v1.y)
                               - (v2.y - v1.y) * (v3.x - v1.x))
            area += a
            pts.extend(vs)
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    return area, max(xs) - min(xs), max(ys) - min(ys)


def set_camera(scene):
    cam = scene.camera
    cam.data.ortho_scale = CAM_ORTHO
    target = CAM_TARGET
    offset = Vector((3.5, -16.2, 14.9))
    cam.location = target + offset
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    empty = bpy.data.objects.get("CAM_Target")
    if empty:
        empty.location = target


def set_lighting(scene):
    sun = bpy.data.objects["LIGHT_Sun"]
    sun.data.energy = 3.50
    sun.data.angle = math.radians(8.0)
    sun.data.color = (1.0, 0.965, 0.91)
    sun.rotation_euler = (math.radians(31.0), 0.0, math.radians(-40.0))
    for name, energy, loc, color in (
            ("LIGHT_Fill", 340.0, (12.0, -13.0, 12.0), (0.80, 0.92, 1.0)),
            ("LIGHT_Rim", 130.0, (-11.0, 9.0, 10.0), (0.88, 0.97, 1.0))):
        obj = bpy.data.objects.get(name)
        if obj:
            obj.data.energy = energy
            obj.location = loc
            obj.data.color = color
            obj.rotation_euler = (Vector((2.0, -1.2, 1.6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    world = scene.world
    if world and world.use_nodes:
        bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs["Color"].default_value = (0.36, 0.62, 0.80, 1.0)
        bg.inputs["Strength"].default_value = 0.74


def setup_render(scene, res, samples, path):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 20
    scene.render.filepath = str(path)
    ee = scene.eevee
    for attr, val in (("taa_render_samples", samples), ("use_raytracing", True),
                      ("use_shadows", True), ("use_fast_gi", True)):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0


def render_blockout(scene, M):
    """Clay blockout of land + structures, with water kept for the coastline."""
    hidden = {}
    for cname in ("04_VEGETATION", "10_BEACH_PROPS", "11_PROPS", "12_ANIMALS",
                  "13_CHARACTERS", "14_DETAILS", "15_REFERENCE"):
        c = bpy.data.collections.get(cname)
        if c:
            hidden[cname] = c.hide_render
            c.hide_render = True
    clay = bpy.data.materials.new("MAT_V3_BLOCKOUT_CLAY")
    clay.use_nodes = True
    bsdf = next(n for n in clay.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.52, 0.50, 0.47, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.9
    saved = {}
    for obj in scene.objects:
        if obj.type != "MESH" or not obj.visible_get():
            continue
        if obj.name.startswith(("WATER_", "FX_", "V3_WATER_")):
            continue
        me = obj.data
        if me.name in saved:
            continue
        # replace existing slots in place so polygon material indices survive
        entries = [(i, m) for i, m in enumerate(me.materials) if m is not None]
        saved[me.name] = entries
        if not entries and len(me.materials) == 0:
            me.materials.append(clay)
            saved[me.name] = [(0, None)]
            continue
        for i, m in entries:
            me.materials[i] = clay
    setup_render(scene, 960, 32, BLOCKOUT)
    bpy.ops.render.render(write_still=True)
    for me_name, entries in saved.items():
        me = bpy.data.meshes.get(me_name)
        if not me:
            continue
        for i, m in entries:
            if i < len(me.materials):
                if m is None:
                    # a slot was created purely for the clay pass
                    me.materials.pop(index=i)
                else:
                    me.materials[i] = m
    for cname, state in hidden.items():
        c = bpy.data.collections.get(cname)
        if c:
            c.hide_render = state
    bpy.data.materials.remove(clay)
    print("V3_BLOCKOUT_DONE", flush=True)


def main():
    import time
    RENDERS.mkdir(parents=True, exist_ok=True)
    if not V1_BACKUP.exists() or not V2_BACKUP.exists():
        raise RuntimeError("Missing v1/v2 backup checkpoint")
    bpy.ops.wm.open_mainfile(filepath=str(V2))
    scene = bpy.context.scene
    scene.name = "TROPICO_Mini_Island_v3_working"
    M = materials_map()
    ensure_v3_materials(M)
    bpy.context.view_layer.update()

    old_area = 167.90  # measured v2 land area (same method)
    clean_v2()
    scale_terrain_and_water()
    spread_objects()
    build_isthmus(M)
    build_underside(M)
    find_pier_land()
    place_boat_at_pier_end(M)
    regroup_beach()
    build_paths(M)
    set_camera(scene)
    set_lighting(scene)
    # expand the ocean depth ramp for the larger footprint
    ocean = M.get("ocean")
    if ocean:
        nt = ocean.node_tree
        div = next((n for n in nt.nodes if n.type == "MATH"
                    and n.operation == "DIVIDE"), None)
        if div:
            div.inputs[1].default_value = 20.5

    main_obj = bpy.data.objects["TERRAIN_MainIsland"]
    isle_obj = bpy.data.objects["TERRAIN_LighthouseIslet"]
    main_samples = sample_waterline(main_obj, C.x, C.y, 64, 11.5)
    isle_cx, isle_cy = 10.39, 2.98
    isle_samples = sample_waterline(isle_obj, isle_cx, isle_cy, 40, 6.0)
    build_coast(M, main_samples, "V3_WATER_Main", C, C.x, C.y)
    # The headland is a rocky cliff, not a beach: no cyan ring around it.

    area, width, depth = measure_land()
    scene["v3_area_m2"] = round(area, 2)
    scene["v3_width"] = round(width, 2)
    scene["v3_depth"] = round(depth, 2)
    scene["v3_v1_area_m2"] = 122.31
    scene["v3_v2_area_m2"] = 167.90
    scene["v3_area_increase"] = round((area / 122.31 - 1.0) * 100.0, 1)
    scene["v3_version"] = "3.0 major expansion"
    print("V3_MEASURE|area=%.2f|width=%.2f|depth=%.2f|vs_v1=+%.1f%%|vs_v2=+%.1f%%"
          % (area, width, depth, (area / 122.31 - 1.0) * 100.0,
             (area / 167.90 - 1.0) * 100.0), flush=True)

    render_blockout(scene, M)

    setup_render(scene, 960, 32, BLOCKOUT)
    set_camera(scene)
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK))
    print("V3_WORK_SAVED|%s|objects=%d|meshes=%d|tris=?" %
          (WORK, len(scene.objects),
           len([o for o in scene.objects if o.type == "MESH"])), flush=True)
    print("V3_EXPANSION_DONE", flush=True)


if __name__ == "__main__":
    main()
