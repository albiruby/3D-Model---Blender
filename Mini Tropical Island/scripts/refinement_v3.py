"""TROPICO v3 — animal cast, landscape details and final presentation.

Opens the expanded working scene, creates the dedicated ANIMALS collection,
places the four characters, repairs the waterfall foam at the new scale, adds
paths/vegetation/shore details, renders the terrain preview and final still and
saves tropico_mini_island_v3.blend.

    blender -b --factory-startup --python scripts/refinement_v3.py
"""

import bpy
import math
import sys
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import assets as A  # noqa: E402

WORK = ROOT / "project" / "tropico_mini_island_v3_working.blend"
FINAL = ROOT / "project" / "tropico_mini_island_v3.blend"
RENDERS = ROOT / "renders"
PREVIEW = RENDERS / "v3_terrain_preview.png"
FINAL_RENDER = RENDERS / "v3_final_render.png"
TAU = math.pi * 2.0
SX, SY = 1.25, 1.20
C = Vector((-0.8, -0.2, 0.0))
FALL_TOP = Vector((-0.8 + (1.55 + 0.8) * SX, -0.2 + (1.42 + 0.2) * SY, 4.10))
FALL_BOTTOM = Vector((-0.8 + (2.05 + 0.8) * SX, -0.2 + (-0.78 + 0.2) * SY, 0.05))


def coll(name):
    c = bpy.data.collections.get(name)
    if c is None:
        raise RuntimeError("missing collection " + name)
    return c


def mats():
    return {m.name[4:].lower(): m for m in bpy.data.materials
            if m.name.startswith("MAT_")}


def ground_z(x, y):
    best = None
    for name in ("TERRAIN_MainIsland", "V3_TERRAIN_Isthmus"):
        obj = bpy.data.objects.get(name)
        if not obj:
            continue
        hit, loc, normal, index = obj.ray_cast(Vector((x, y, 30.0)),
                                               Vector((0.0, 0.0, -1.0)))
        if hit and (best is None or loc.z > best):
            best = loc.z
    return best


def shore_radius(angle):
    terrain = bpy.data.objects["TERRAIN_MainIsland"]
    lo, hi = 1.0, 12.0
    for _ in range(26):
        mid = 0.5 * (lo + hi)
        x = C.x + mid * math.cos(angle)
        y = C.y + mid * math.sin(angle)
        hit, loc, normal, index = terrain.ray_cast(Vector((x, y, 30.0)),
                                                   Vector((0.0, 0.0, -1.0)))
        if hit and loc.z > 0.0:
            lo = mid
        else:
            hi = mid
    return lo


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


def ensure_animals_collection():
    c = bpy.data.collections.get("ANIMALS")
    if c is None:
        c = bpy.data.collections.new("ANIMALS")
        bpy.context.scene.collection.children.link(c)
    mapping = {
        "ANIMAL_Capybara": "Animal_Capybara",
        "ANIMAL_Turtle": "Animal_SeaTurtle",
        "ANIMAL_Crab": "Animal_Crab",
        "ANIMAL_Parrot": "Animal_Parrot",
    }
    for old, new in mapping.items():
        obj = bpy.data.objects.get(old)
        if not obj:
            print("V3_ANIMAL_MISSING|" + old, flush=True)
            continue
        obj.name = new
        for src in list(obj.users_collection):
            src.objects.unlink(obj)
        c.objects.link(obj)
    return c


def add_capybara_flower(M):
    cap = bpy.data.objects["Animal_Capybara"]
    bpy.context.view_layer.update()
    ear = cap.matrix_world @ Vector((0.50, 0.16, 0.80))
    parts = []
    for i in range(5):
        a = TAU * i / 5.0
        parts.append(A.ico("DETAIL_CapybaraFlower_petal",
                           (ear.x + 0.037 * math.cos(a), ear.y - 0.015,
                            ear.z + 0.037 * math.sin(a)),
                           (0.035, 0.014, 0.035), M["flower_pink"],
                           coll("14_DETAILS"), subdiv=1, seed=4100 + i))
    parts.append(A.ico("DETAIL_CapybaraFlower_center",
                       (ear.x, ear.y - 0.022, ear.z),
                       (0.026, 0.016, 0.026), M["flower_yellow"],
                       coll("14_DETAILS"), subdiv=1, seed=4110))
    flower = A.join_parts(parts, "DETAIL_CapybaraFlower", coll("14_DETAILS"))
    A.recalc_normals(flower)
    return flower


def turtle_splash(M, x, y):
    for i, (dx, dy, s) in enumerate(((0.34, 0.20, 0.22), (-0.38, 0.10, 0.18),
                                      (0.12, -0.34, 0.15))):
        A.ico("V3_WATER_TurtleSplash_%d" % (i + 1), (x + dx, y + dy, 0.045),
              (s, s * 0.7, 0.035), M["foam"], coll("02_WATER"),
              subdiv=1, seed=4120 + i)


def fall_ribbon(name, top, bottom, offset, ribbon_w, mat, y_off, z_off):
    verts = []
    rows = 10
    for r in range(rows + 1):
        f = r / rows
        c = top.lerp(bottom, f)
        c.y -= 0.14 * math.sin(math.pi * f) + y_off
        c.x += 0.10 * math.sin(math.pi * f * 1.2)
        w = 1.10 * 1.25 * (0.82 + 0.30 * math.sin(math.pi * f)) * (0.9 + 0.1 * math.sin(f * 9.0))
        u = offset * w
        z = c.z - 0.035 * abs(u) * 2.0 + z_off
        verts.append((c.x + u - ribbon_w * 0.5, c.y, z))
        verts.append((c.x + u + ribbon_w * 0.5, c.y, z))
    faces = []
    for r in range(rows):
        a, b = 2 * r, 2 * r + 1
        c = 2 * (r + 1)
        faces.append((a, c, c + 1, b))
    return add_mesh(name, verts, faces, mat, coll("03_FX"))


def rebuild_waterfall_foam(M):
    top, bottom = FALL_TOP, FALL_BOTTOM
    fall_ribbon("V3_FX_FallFoam_Center", top, bottom, 0.0, 0.24,
                M["foam"], 0.028, 0.008)
    fall_ribbon("V3_FX_FallFoam_Left", top, bottom, -0.42, 0.06,
                M["foam"], 0.014, 0.005)
    fall_ribbon("V3_FX_FallFoam_Right", top, bottom, 0.42, 0.06,
                M["foam"], 0.014, 0.005)
    for i, (x, y, z, s) in enumerate(((2.55, -0.95, 0.11, 0.36),
                                       (2.95, -1.10, 0.09, 0.28),
                                       (2.25, -1.05, 0.09, 0.24))):
        A.ico("V3_FX_FallSplash_%d" % (i + 1), (x, y, z),
              (s, s * 0.65, 0.055), M["foam"], coll("03_FX"),
              subdiv=1, rot=(0, 0, 0.5 * i), seed=4130 + i)


def add_lagoon_details(M):
    for i, (x, y, s) in enumerate(((3.05, -2.10, 0.28), (1.15, -3.25, 0.23))):
        A.ico("V3_WATER_LagoonFoam_%d" % (i + 1), (x, y, 0.082),
              (s, s * 0.62, 0.035), M["foam"], coll("02_WATER"),
              subdiv=1, rot=(0, 0, 0.6 * i), seed=4140 + i)
    for i, (x, y, r) in enumerate(((1.20, -2.95, 0.21), (2.70, -3.10, 0.17))):
        A.cyl("V3_DETAIL_LilyPad_%d" % (i + 1), (x, y, 0.072), (x, y, 0.086),
              r, r, M["leaf_dark"] if i else M["leaf"], coll("14_DETAILS"), 8)


def add_ripples(M):
    for i, deg in enumerate((250.0, 290.0, 330.0, 155.0, 75.0, 20.0)):
        a = math.radians(deg)
        r = shore_radius(a) + 1.1 + 0.22 * (i % 3)
        x = C.x + r * math.cos(a)
        y = C.y + r * math.sin(a)
        angle = a + math.pi * 0.5 + 0.3 * math.sin(i * 1.7)
        length = 0.6 + 0.10 * (i % 3)
        dx, dy = math.cos(angle) * length * 0.5, math.sin(angle) * length * 0.5
        nx, ny = -math.sin(angle) * 0.035, math.cos(angle) * 0.035
        verts = [(x - dx, y - dy, 0.027), (x - nx, y - ny, 0.027),
                 (x + dx, y + dy, 0.027), (x + nx, y + ny, 0.027)]
        add_mesh("V3_WATER_Ripple_%d" % (i + 1), verts, [(0, 1, 2, 3)],
                 M["foam"] if i in (0, 3) else M["shallow"], coll("02_WATER"))


def add_isthmus_details(M):
    # two bushes and a couple of rocks soften the new land bridge
    for i, (x, y, s, seed) in enumerate(((5.45, 2.85, 0.52, 4200),
                                          (6.85, 3.95, 0.46, 4201))):
        z = ground_z(x, y)
        if z is None:
            continue
        obj = A.bush(M, coll("04_VEGETATION"), "V3_BUSH_Isthmus_%d" % (i + 1),
                     radius=0.55, seed=seed)
        obj.location = (x, y, z - 0.02)
        obj.scale = (s / 0.55, s / 0.55, s / 0.55)
    for i, (x, y, s) in enumerate(((5.20, 4.35, 0.40), (7.20, 4.45, 0.34))):
        A.rock(M, coll("01_TERRAIN"), "V3_ROCK_Isthmus_%d" % (i + 1),
               (x, y, 0.12), (s, s * 0.8, s * 0.7), seed=4210 + i,
               subdiv=1, jitter=0.15)
    for i, (x, y) in enumerate(((5.95, 3.30), (6.65, 3.40))):
        z = ground_z(x, y)
        if z is not None:
            A.ico("V3_DETAIL_IsthmusStone_%d" % (i + 1), (x, y, z + 0.03),
                  (0.27, 0.22, 0.05), M["sand_wet"], coll("14_DETAILS"),
                  subdiv=1, rot=(0, 0, i * 0.8), seed=4220 + i)


def add_beach_details(M):
    # one additional palm frames the right/marina side
    x, y = 5.60, -3.20
    z = ground_z(x, y)
    if z is None or z < 0.05:
        x, y = 4.80, -3.40
        z = ground_z(x, y)
    if z is not None and z > 0.05:
        palm = A.palm(M, coll("04_VEGETATION"), "V3_PALM_Marina",
                      height=4.6, lean=0.85, lean_angle=math.radians(-35.0),
                      seed=4230)
        palm.location = (x, y, z - 0.06)
    # a couple of small shells/starfish in the newly opened sand
    for i, (x, y) in enumerate(((4.30, -6.00), (0.65, -7.05), (-3.10, -6.55))):
        z = ground_z(x, y)
        if z is None:
            continue
        A.ico("V3_DETAIL_Shell_%d" % (i + 1), (x, y, z + 0.03),
              (0.15, 0.11, 0.035), M["ivory"], coll("14_DETAILS"),
              subdiv=1, rot=(0, 0, i * 1.1), seed=4240 + i)
    # frame the expanded cottage garden / west lawn with two soft plant groups
    for i, (x, y, seed, radius) in enumerate(((-6.55, -4.10, 4250, 0.62),
                                               (-5.60, -5.45, 4251, 0.48))):
        z = ground_z(x, y)
        if z is None:
            continue
        bush = A.bush(M, coll("04_VEGETATION"), "V3_BUSH_WestGarden_%d" % (i + 1),
                      radius=0.55, seed=seed)
        bush.location = (x, y, z - 0.02)
        bush.scale = (radius / 0.55, radius / 0.55, radius / 0.55)
    for i, (x, y, seed) in enumerate(((-6.20, -1.30, 4260), (-5.70, -0.20, 4261))):
        z = ground_z(x, y)
        if z is None:
            continue
        A.flower_cluster(M, coll("04_VEGETATION"),
                         "V3_FLOWERS_WestGarden_%d" % (i + 1), seed=seed,
                         count=4, colors=[M["flower_pink"], M["flower_red"],
                                          M["flower_yellow"]]).location = (x, y, z)


def place_characters(M):
    # beach vacationer
    human = bpy.data.objects["CHAR_BeachVisitor"]
    hx, hy = 2.65, -5.35
    z = ground_z(hx, hy)
    human.location = (hx, hy, (z if z is not None else 0.3) + 0.01)
    human.rotation_euler = (0.0, 0.0, math.radians(-50.0))
    human.scale = (1.10, 1.10, 1.10)

    # fisherman on the pier
    pier = bpy.data.objects["PIER_Main"]
    fisher = bpy.data.objects["CHAR_Fisherman"]
    p = pier.matrix_world @ Vector((3.20, 0.10, 0.0))
    fisher.location = (p.x, p.y, 0.565)
    fisher.rotation_euler = (0.0, 0.0, math.radians(-20.0))
    fisher.scale = (1.10, 1.10, 1.10)


def place_animals(M):
    # capybara on the open beach
    cap = bpy.data.objects["Animal_Capybara"]
    cx, cy = 1.20, -6.20
    z = ground_z(cx, cy)
    cap.location = (cx, cy, (z if z is not None else 0.2) + 0.015)
    cap.rotation_euler = (0.0, 0.0, math.radians(-28.0))
    cap.scale = (1.05, 1.05, 1.05)
    add_capybara_flower(M)

    # crab on the open sand
    crab = bpy.data.objects["Animal_Crab"]
    kx, ky = -2.40, -6.90
    z = ground_z(kx, ky)
    crab.location = (kx, ky, (z if z is not None else 0.15) + 0.012)
    crab.rotation_euler = (0.0, 0.0, math.radians(35.0))
    crab.scale = (1.22, 1.22, 1.22)

    # turtle in the new shallow water along the front-right beach
    angle = math.radians(282.0)
    r = shore_radius(angle) + 0.45
    tx, ty = C.x + r * math.cos(angle), C.y + r * math.sin(angle)
    turtle = bpy.data.objects["Animal_SeaTurtle"]
    turtle.location = (tx, ty, 0.04)
    turtle.rotation_euler = (0.0, 0.0, math.radians(-42.0))
    turtle.scale = (0.95, 0.95, 0.95)
    turtle_splash(M, tx, ty)

    # parrot on the cottage roof ridge
    parrot = bpy.data.objects["Animal_Parrot"]
    cot = bpy.data.objects["COTTAGE_BeachHouse"]
    ridge = cot.matrix_world @ Vector((0.0, -1.02, 3.03))
    parrot.location = ridge + Vector((0.0, 0.0, 0.035))
    parrot.rotation_euler = (0.0, 0.0, cot.rotation_euler.z)
    parrot.scale = (1.18, 1.18, 1.18)


def set_render(scene, res, samples, path):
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


def stats(scene):
    dg = bpy.context.evaluated_depsgraph_get()
    tris = 0
    meshes = [o for o in scene.objects if o.type == "MESH"]
    for o in meshes:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        ev.to_mesh_clear()
    print("V3_STATS|objects=%d|meshes=%d|verts=%d|tris=%d|materials=%d"
          % (len(scene.objects), len(meshes),
             sum(len(o.data.vertices) for o in meshes), tris,
             len(bpy.data.materials)), flush=True)
    return tris


def main():
    import time
    bpy.ops.wm.open_mainfile(filepath=str(WORK))
    scene = bpy.context.scene
    scene.name = "TROPICO_Mini_Island_v3"
    M = mats()
    ensure_animals_collection()
    place_characters(M)
    place_animals(M)
    rebuild_waterfall_foam(M)
    add_lagoon_details(M)
    add_ripples(M)
    add_isthmus_details(M)
    add_beach_details(M)
    bpy.context.view_layer.update()

    # camera and render are inherited from the expansion pass
    set_render(scene, 1100, 64, PREVIEW)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    preview_seconds = time.time() - t0
    print("V3_RENDER|terrain_preview|%.1fs" % preview_seconds, flush=True)

    set_render(scene, 1600, 128, FINAL_RENDER)
    scene["v3_final_render"] = str(FINAL_RENDER)
    scene["v3_animals"] = "Animal_Capybara, Animal_SeaTurtle, Animal_Crab, Animal_Parrot"
    scene["v3_humans"] = "CHAR_BeachVisitor, CHAR_Fisherman"
    scene["v3_version"] = "3.0 major expansion"
    bpy.ops.wm.save_as_mainfile(filepath=str(FINAL))
    tris = stats(scene)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    final_seconds = time.time() - t0
    bpy.ops.wm.save_as_mainfile(filepath=str(FINAL))
    print("V3_RENDER|final|%.1fs" % final_seconds, flush=True)
    print("V3_FINAL_SAVED|%s|tris=%d|area=%s|width=%s|depth=%s"
          % (FINAL, tris, scene.get("v3_area_m2"), scene.get("v3_width"),
             scene.get("v3_depth")), flush=True)
    print("V3_REFINEMENT_DONE", flush=True)


if __name__ == "__main__":
    main()
