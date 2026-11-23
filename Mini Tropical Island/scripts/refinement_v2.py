"""TROPICO v2 — non-destructive refinement of the v1 island.

Opens the existing v1 blend, widens the coastline with a new beach apron and
shallow-water shelf, enlarges the lighthouse terrace, improves the water,
repositions the four animal characters and the two humans, refines lighting and
saves a separate v2 project.

    blender -b --factory-startup --python scripts/refinement_v2.py

v1 is never overwritten. The script is deterministic and always starts from the
v1 file, so it can be re-run while tuning the v2 presentation.
"""

import bpy
import bmesh
import math
import random
import sys
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
import assets as A  # noqa: E402

BLEND_V1 = ROOT / "project" / "tropico_mini_island.blend"
BLEND_V1_BACKUP = ROOT / "project" / "tropico_mini_island_v1_backup.blend"
BLEND_V2 = ROOT / "project" / "tropico_mini_island_v2.blend"
RENDERS = ROOT / "renders"
DOCS = ROOT / "documentation"
TAU = math.pi * 2.0

C = Vector((-0.8, -0.2, 0.0))          # main-island centre used by the coast functions
INLET_ANGLE = math.atan2(-2.35, 7.40)  # sea inlet under the bridge, relative to C
ISLET_CENTRE = Vector((8.05, 2.45, 0.0))
ISLET_TOP_Z = 2.0

APRON_IN = 0.55       # overlap into the existing beach
APRON_MID = 0.30      # kept for reference
APRON_OUT = 0.72      # new waterline
APRON_SKIRT = 1.15    # submerged shelf under the water
FOAM_IN = 0.10
FOAM_OUT = 0.12
SHALLOW_W1 = 0.45
SHALLOW_W2 = 0.45
SHALLOW_W3 = 0.85
PIER_SHIFT = 0.35

CAM_ORTHO = 21.0
CAM_TARGET = Vector((1.70, -1.10, 1.95))


def wrap(a):
    while a > math.pi:
        a -= TAU
    while a < -math.pi:
        a += TAU
    return a


def hex_lin(value):
    value = value.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(value[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def coll(name):
    c = bpy.data.collections.get(name)
    if c is None:
        raise RuntimeError("Missing collection " + name)
    return c


def mats_dict():
    out = {}
    for m in bpy.data.materials:
        if m.name.startswith("MAT_"):
            out[m.name[4:].lower()] = m
    return out


def ensure_v2_materials(M):
    """Create the one v2 material that is not guaranteed to exist in v1."""
    if "water_mid" not in M:
        m = bpy.data.materials.new("V2_MAT_WATER_MID")
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        c = hex_lin("#5EDFD8")
        bsdf.inputs["Base Color"].default_value = (*c, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.20
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 0.20
        m.diffuse_color = (*c, 1.0)
        M["water_mid"] = m
    return M


def obj_ray(obj, x, y):
    hit, loc, normal, index = obj.ray_cast(Vector((x, y, 30.0)),
                                           Vector((0.0, 0.0, -1.0)))
    return loc.z if hit else None


def ground_z(x, y):
    """Highest terrain/apron hit at XY, ignoring props and water."""
    best = None
    for name in ("TERRAIN_MainIsland", "V2_TERRAIN_ShoreApron"):
        obj = bpy.data.objects.get(name)
        if not obj:
            continue
        z = obj_ray(obj, x, y)
        if z is not None and (best is None or z > best):
            best = z
    return best if best is not None else 0.2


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


def add_annulus(name, cx, cy, r_in, r_out, z_in, z_out, mat, collection, seg=44,
                wobble=0.0, seed=1):
    rng = random.Random(seed)
    verts = []
    for i in range(seg):
        a = TAU * i / seg
        r0 = r_in * (1.0 + wobble * math.sin(3.0 * a + 0.7))
        r1 = r_out * (1.0 + wobble * math.sin(4.0 * a + 2.1))
        verts.append((cx + r0 * math.cos(a), cy + r0 * math.sin(a), z_in))
        verts.append((cx + r1 * math.cos(a), cy + r1 * math.sin(a), z_out))
    faces = []
    for i in range(seg):
        j = (i + 1) % seg
        a = 2 * i
        b = 2 * j
        faces.append((a, b, b + 1))
        faces.append((a, b + 1, a + 1))
    return add_mesh(name, verts, faces, mat, collection)


def foam_base():
    """Read the v1 shore foam as 44 waterline samples (angle, radius)."""
    foam = bpy.data.objects.get("WATER_ShoreFoam")
    pts = [foam.matrix_world @ v.co for v in foam.data.vertices]
    samples = []
    for i in range(44):
        p_in = pts[2 * i]
        p_out = pts[2 * i + 1]
        a = math.atan2(p_out.y - C.y, p_out.x - C.x)
        r = math.hypot(p_out.x - C.x, p_out.y - C.y)
        samples.append((a, r))
    return samples


def width_factor(a):
    """Keep the bridge inlet open by narrowing the apron near its mouth."""
    return 1.0 - 0.78 * math.exp(-((wrap(a - INLET_ANGLE) / 0.20) ** 2))


def waterline_radius(a, r0):
    w = width_factor(a)
    return r0 + APRON_OUT * w + 0.045 * math.sin(3.0 * a + 0.4) \
        + 0.020 * math.sin(5.0 * a + 1.7)


def build_apron(M, samples):
    verts = []
    faces = []
    face_mats = []
    materials = [M["sand_light"], M["sand"], M["sand_wet"]]
    rng = random.Random(4242)
    n = len(samples)
    for a, r0 in samples:
        w = width_factor(a)
        r_in = max(1.0, r0 - APRON_IN)
        r1 = r0 - 0.15
        r2 = r0 + 0.20 * w + 0.035 * math.sin(4.0 * a + 1.1)
        r3 = r0 + 0.45 * w + 0.045 * math.sin(3.0 * a + 0.4)
        r4 = waterline_radius(a, r0)
        r5 = r0 + APRON_SKIRT * w + 0.05 * math.sin(5.0 * a + 2.2)
        z_in = obj_ray(bpy.data.objects["TERRAIN_MainIsland"],
                       C.x + r_in * math.cos(a), C.y + r_in * math.sin(a))
        z_in = max(z_in if z_in is not None else 0.18, 0.05)
        z1 = max(0.10, min(0.38, z_in - 0.05)) + 0.010 * math.sin(5.0 * a)
        z2 = 0.16 + 0.025 * math.sin(4.0 * a + 0.9)
        z3 = 0.100 + 0.018 * math.sin(6.0 * a + 2.4)
        for r, z in ((r_in, z_in + 0.012), (r1, z1), (r2, z2),
                     (r3, z3), (r4, 0.055), (r5, -0.78)):
            verts.append((C.x + r * math.cos(a), C.y + r * math.sin(a), z))
    for i in range(n):
        j = (i + 1) % n
        for ring in range(5):
            a = i * 6 + ring
            b = j * 6 + ring
            faces.append((a + 1, b + 1, b))
            faces.append((a + 1, b, a))
            if ring == 0:
                idx = 0
            elif ring == 1:
                idx = 0 if rng.random() < 0.5 else 1
            elif ring == 2:
                idx = 1 if rng.random() < 0.8 else 0
            elif ring == 3:
                idx = 1 if rng.random() < 0.6 else 2
            else:
                idx = 2
            face_mats.extend([idx, idx])
    obj = add_mesh("V2_TERRAIN_ShoreApron", verts, faces, materials,
                   coll("01_TERRAIN"), face_mats)
    obj["v2_role"] = "organic beach apron"
    return obj


def build_new_foam(M, samples):
    verts = []
    faces = []
    n = len(samples)
    for a, r0 in samples:
        rw = waterline_radius(a, r0)
        ri = rw - FOAM_IN
        ro = rw + FOAM_OUT
        verts.append((C.x + ri * math.cos(a), C.y + ri * math.sin(a), 0.076))
        verts.append((C.x + ro * math.cos(a), C.y + ro * math.sin(a), 0.062))
    for i in range(n):
        j = (i + 1) % n
        a, b = 2 * i, 2 * j
        faces.append((a + 1, b + 1, b))
        faces.append((a + 1, b, a))
    obj = add_mesh("V2_WATER_ShoreFoam", verts, faces, M["foam"],
                   coll("02_WATER"))
    return obj


def build_shallows(M, samples):
    verts = []
    faces = []
    fm = []
    n = len(samples)
    for a, r0 in samples:
        w = width_factor(a)
        narrow = 0.35 + 0.65 * w
        rw = waterline_radius(a, r0) + 0.02
        r1 = rw + SHALLOW_W1 * narrow + 0.03 * math.sin(3.0 * a + 1.3)
        r2 = r1 + SHALLOW_W2 * narrow + 0.03 * math.sin(4.0 * a + 2.1)
        r3 = r2 + SHALLOW_W3 * (0.55 + 0.45 * w) + 0.10 * math.sin(2.0 * a + 2.6)
        for r, z in ((rw, 0.022), (r1, 0.019), (r2, 0.017), (r3, 0.015)):
            verts.append((C.x + r * math.cos(a), C.y + r * math.sin(a), z))
    for i in range(n):
        j = (i + 1) % n
        for ring in range(3):
            a = i * 4 + ring
            b = j * 4 + ring
            faces.append((a + 1, b + 1, b))
            faces.append((a + 1, b, a))
            fm.extend([ring, ring])
    obj = add_mesh("V2_WATER_Shallows", verts, faces,
                   [M["shallow"], M["water_mid"], M["ocean"]],
                   coll("02_WATER"), fm)
    return obj


def build_islet_terrace(M):
    cx, cy = ISLET_CENTRE.x, ISLET_CENTRE.y
    seg = 32
    verts = []
    for r, z in ((1.26, ISLET_TOP_Z - 0.003), (1.55, ISLET_TOP_Z - 0.006),
                 (1.70, 1.55), (1.82, 1.10)):
        for i in range(seg):
            a = TAU * i / seg
            verts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    faces = []
    fm = []
    for ring in range(3):
        for i in range(seg):
            j = (i + 1) % seg
            a = ring * seg + i
            b = ring * seg + j
            faces.append((a + seg, b + seg, b))
            faces.append((a + seg, b, a))
            idx = 0 if (i + ring) % 2 else 1
            if ring > 0:
                idx = 2 if (i + ring) % 2 else 3
            fm.extend([idx, idx])
    obj = add_mesh("V2_TERRAIN_IsletTerrace", verts, faces,
                   [M["grass"], M["grass_light"], M["rock"], M["rock_light"]],
                   coll("01_TERRAIN"), fm)
    return obj


def build_inset_rocks(M, samples):
    targets = (25.0, 140.0, 205.0)
    rocks = []
    for k, deg in enumerate(targets):
        a = math.radians(deg)
        # nearest waterline sample
        best = min(samples, key=lambda s: abs(wrap(s[0] - a)))
        r = best[1] + 0.98 * width_factor(best[0]) + 0.05
        x = C.x + r * math.cos(a)
        y = C.y + r * math.sin(a)
        size = (0.52, 0.42, 0.48)[k]
        rocks.append(A.rock(M, coll("01_TERRAIN"), "V2_ROCK_Shore_%02d" % (k + 1),
                            (x, y, 0.10), (size, size * 0.85, size * 0.72),
                            seed=880 + k, subdiv=1, jitter=0.16))
    return rocks


def measure_island():
    """Waterline extents and terrain extents from the current scene."""
    foam = bpy.data.objects.get("V2_WATER_ShoreFoam") or bpy.data.objects.get("WATER_ShoreFoam")
    pts = [foam.matrix_world @ v.co for v in foam.data.vertices]
    w = max(p.x for p in pts) - min(p.x for p in pts)
    d = max(p.y for p in pts) - min(p.y for p in pts)
    terr = bpy.data.objects["TERRAIN_MainIsland"]
    tpts = [terr.matrix_world @ v.co for v in terr.data.vertices]
    tw = max(p.x for p in tpts) - min(p.x for p in tpts)
    td = max(p.y for p in tpts) - min(p.y for p in tpts)
    return {"water_w": w, "water_d": d, "terrain_w": tw, "terrain_d": td}

# ---------------------------------------------------------------- animals / people
def move_pier_and_boat():
    ang = math.radians(-20.0)
    delta = Vector((math.cos(ang) * PIER_SHIFT, math.sin(ang) * PIER_SHIFT, 0.0))
    for cname in ("07_PIER", "08_BOAT"):
        for obj in coll(cname).objects:
            obj.location += delta
    fisher = bpy.data.objects.get("CHAR_Fisherman")
    if fisher:
        fisher.location += delta
    return delta


def waterline_point(samples, angle, offset):
    best = min(samples, key=lambda s: abs(wrap(s[0] - angle)))
    r = best[1] + APRON_OUT * width_factor(best[0]) + offset
    return C.x + r * math.cos(angle), C.y + r * math.sin(angle)


def add_capybara_flower(M):
    cap = bpy.data.objects["ANIMAL_Capybara"]
    bpy.context.view_layer.update()
    ear = cap.matrix_world @ Vector((0.50, 0.16, 0.80))
    parts = []
    for i in range(5):
        a = TAU * i / 5.0
        parts.append(A.ico("DETAIL_CapybaraFlower_petal",
                           (ear.x + 0.035 * math.cos(a), ear.y - 0.015,
                            ear.z + 0.035 * math.sin(a)),
                           (0.034, 0.014, 0.034), M["flower_pink"],
                           coll("14_DETAILS"), subdiv=1, seed=960 + i))
    parts.append(A.ico("DETAIL_CapybaraFlower_center",
                       (ear.x, ear.y - 0.022, ear.z),
                       (0.024, 0.016, 0.024), M["flower_yellow"],
                       coll("14_DETAILS"), subdiv=1, seed=970))
    flower = A.join_parts(parts, "DETAIL_CapybaraFlower", coll("14_DETAILS"))
    A.recalc_normals(flower)
    return flower


def add_turtle_splash(M, x, y):
    blobs = []
    for i, (dx, dy, s) in enumerate(((0.30, 0.18, 0.20), (-0.34, 0.10, 0.16),
                                      (0.10, -0.30, 0.14))):
        blobs.append(A.ico("V2_WATER_TurtleSplash_%d" % (i + 1),
                           (x + dx, y + dy, 0.042),
                           (s, s * 0.72, 0.035), M["foam"],
                           coll("02_WATER"), subdiv=1, seed=980 + i))
    return blobs


def build_parrot(M):
    animal = coll("12_ANIMALS")
    parts = []
    red, blue, yellow = M["lighthouse_red"], M["sail_blue"], M["flower_yellow"]
    dark = M["eye"]
    parts.append(A.ico("ANIMAL_Parrot_body", (0, 0, 0.21),
                       (0.155, 0.13, 0.21), red, animal, subdiv=2, seed=21))
    parts.append(A.ico("ANIMAL_Parrot_chest", (0, -0.10, 0.20),
                       (0.11, 0.065, 0.145), yellow, animal, subdiv=2, seed=22))
    parts.append(A.ico("ANIMAL_Parrot_head", (0, -0.015, 0.41),
                       (0.115, 0.105, 0.115), red, animal, subdiv=2, seed=23))
    for side in (-1, 1):
        parts.append(A.ico("ANIMAL_Parrot_cheek",
                           (side * 0.073, -0.083, 0.405),
                           (0.043, 0.030, 0.046), yellow, animal, subdiv=1,
                           seed=24 + side))
        parts.append(A.ico("ANIMAL_Parrot_eye",
                           (side * 0.058, -0.101, 0.437),
                           (0.020, 0.016, 0.020), dark, animal, subdiv=1,
                           seed=26 + side))
        parts.append(A.ico("ANIMAL_Parrot_wing",
                           (side * 0.145, 0.015, 0.23),
                           (0.055, 0.115, 0.155), blue, animal, subdiv=2,
                           rot=(0.0, side * 0.20, side * 0.10), seed=28 + side))
        parts.append(A.cyl("ANIMAL_Parrot_leg", (side * 0.055, 0.0, 0.0),
                           (side * 0.055, 0.0, 0.055), 0.018, 0.014,
                           M["wood_pale"], animal, 4))
    parts.append(A.cyl("ANIMAL_Parrot_beak", (0, -0.11, 0.405),
                       (0, -0.205, 0.375), 0.050, 0.006,
                       M["beak"], animal, 4))
    # three tail feathers
    for i, (dx, col) in enumerate(((-0.045, blue), (0.0, yellow), (0.045, red))):
        parts.append(A.box("ANIMAL_Parrot_tail_%d" % (i + 1),
                           (0.036, 0.30, 0.022), (dx, 0.17, 0.12),
                           col, animal, rot=(math.radians(30.0), 0.0,
                                             math.radians(dx * 90.0))))
    obj = A.join_parts(parts, "ANIMAL_Parrot", animal)
    A.recalc_normals(obj)
    obj.scale = (1.18, 1.18, 1.18)
    cot = bpy.data.objects["COTTAGE_BeachHouse"]
    ridge = cot.matrix_world @ Vector((0.0, -1.02, 3.03))
    obj.location = ridge + Vector((0.0, 0.0, 0.035))
    obj.rotation_euler = (0.0, 0.0, cot.rotation_euler.z)
    obj["v2_role"] = "tropical parrot perched on the cottage ridge"
    return obj


def update_characters_and_animals(M, samples):
    # Beach visitor moves into the widened beach, away from the umbrella.
    human = bpy.data.objects["CHAR_BeachVisitor"]
    hx, hy = 2.35, -4.95
    human.location = (hx, hy, ground_z(hx, hy) + 0.015)
    human.rotation_euler = (0.0, 0.0, math.radians(-50.0))
    human.scale = (1.10, 1.10, 1.10)

    fisher = bpy.data.objects["CHAR_Fisherman"]
    fisher.scale = (1.10, 1.10, 1.10)

    # Capybara: open beach in front of the loungers, facing the water.
    cap = bpy.data.objects["ANIMAL_Capybara"]
    cx, cy = 1.10, -5.60
    cap.location = (cx, cy, ground_z(cx, cy) + 0.015)
    cap.rotation_euler = (0.0, 0.0, math.radians(-28.0))
    cap.scale = (1.05, 1.05, 1.05)
    add_capybara_flower(M)

    # Crab: new open beach.
    crab = bpy.data.objects["ANIMAL_Crab"]
    kx, ky = -1.20, -6.05
    crab.location = (kx, ky, ground_z(kx, ky) + 0.012)
    crab.rotation_euler = (0.0, 0.0, math.radians(35.0))
    crab.scale = (1.22, 1.22, 1.22)

    # Turtle: shallow water outside the new shoreline.
    tx, ty = waterline_point(samples, math.radians(266.0), 0.55)
    turtle = bpy.data.objects["ANIMAL_Turtle"]
    turtle.location = (tx, ty, 0.038)
    turtle.rotation_euler = (0.0, 0.0, math.radians(-42.0))
    turtle.scale = (0.95, 0.95, 0.95)
    add_turtle_splash(M, tx, ty)

    # Replace the generic white bird with a tropical parrot.
    bird = bpy.data.objects.get("ANIMAL_Bird")
    if bird:
        me = bird.data
        bpy.data.objects.remove(bird, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    build_parrot(M)


# ---------------------------------------------------------------- detail props
def add_path_stones(M):
    stones = [(-2.90, -4.90, 0.30), (-2.40, -5.52, 0.27), (-1.90, -6.00, 0.24)]
    out = []
    for i, (x, y, s) in enumerate(stones):
        z = ground_z(x, y) + 0.035
        out.append(A.ico("V2_DETAIL_PathStone_%d" % (i + 1), (x, y, z),
                         (s, s * 0.82, 0.055),
                         M["rock_light"] if i % 2 else M["sand_wet"],
                         coll("14_DETAILS"), subdiv=1, rot=(0, 0, 0.7 * i),
                         seed=990 + i))
    return out


def add_lagoon_details(M):
    for i, (x, y, s) in enumerate(((2.55, -1.35, 0.24), (0.95, -2.95, 0.20))):
        A.ico("V2_WATER_LagoonFoam_%d" % (i + 1), (x, y, 0.082),
              (s, s * 0.62, 0.035), M["foam"], coll("02_WATER"),
              subdiv=1, rot=(0, 0, 0.6 * i), seed=995 + i)
    for i, (x, y, r) in enumerate(((0.92, -2.70, 0.19), (2.10, -2.92, 0.16))):
        A.cyl("V2_DETAIL_LilyPad_%d" % (i + 1), (x, y, 0.072), (x, y, 0.085),
              r, r, M["leaf_dark"] if i else M["leaf"], coll("14_DETAILS"), 8)


def add_shallow_ripples(M, samples):
    targets = (250.0, 290.0, 330.0, 165.0, 80.0, 20.0)
    for i, deg in enumerate(targets):
        a = math.radians(deg)
        best = min(samples, key=lambda s: abs(wrap(s[0] - a)))
        r = best[1] + APRON_OUT * width_factor(best[0]) + 2.1 + 0.25 * (i % 3)
        x = C.x + r * math.cos(a)
        y = C.y + r * math.sin(a)
        angle = a + math.pi * 0.5 + 0.3 * math.sin(i * 1.7)
        length = 0.55 + 0.10 * (i % 3)
        dx, dy = math.cos(angle) * length * 0.5, math.sin(angle) * length * 0.5
        nx, ny = -math.sin(angle) * 0.035, math.cos(angle) * 0.035
        verts = [(x - dx, y - dy, 0.027), (x - nx, y - ny, 0.027),
                 (x + dx, y + dy, 0.027), (x + nx, y + ny, 0.027)]
        add_mesh("V2_WATER_Ripple_%d" % (i + 1), verts, [(0, 1, 2, 3)],
                 M["foam"] if i in (0, 3) else M["shallow"], coll("02_WATER"))


# ---------------------------------------------------------------- waterfall / lagoon
def fall_ribbon(name, top, bottom, offset, ribbon_w, mat, y_off, z_off, col):
    verts = []
    rows = 10
    for r in range(rows + 1):
        f = r / rows
        c = Vector(top).lerp(Vector(bottom), f)
        c.y -= 0.14 * math.sin(math.pi * f) + y_off
        c.x += 0.10 * math.sin(math.pi * f * 1.2)
        w = 1.10 * (0.82 + 0.30 * math.sin(math.pi * f)) * (0.9 + 0.1 * math.sin(f * 9.0))
        u = offset * w
        z = c.z - 0.035 * abs(u) * 2.0 + z_off
        verts.append((c.x + u - ribbon_w * 0.5, c.y, z))
        verts.append((c.x + u + ribbon_w * 0.5, c.y, z))
    faces = []
    for r in range(rows):
        a, b = 2 * r, 2 * r + 1
        c, d = 2 * (r + 1), 2 * (r + 1) + 1
        faces.append((a, c, d, b))
    return add_mesh(name, verts, faces, mat, col)


def rebuild_waterfall_foam(M):
    for obj in list(bpy.data.objects):
        if obj.name.startswith("FX_Waterfall_foam"):
            me = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            if me.users == 0:
                bpy.data.meshes.remove(me)
    top = (1.55, 1.42, 4.10)
    bottom = (2.05, -0.78, 0.05)
    col = coll("03_FX")
    fall_ribbon("V2_FX_FallFoam_Center", top, bottom, 0.0, 0.22,
                M["foam"], 0.025, 0.008, col)
    fall_ribbon("V2_FX_FallFoam_Left", top, bottom, -0.42, 0.055,
                M["foam"], 0.012, 0.005, col)
    fall_ribbon("V2_FX_FallFoam_Right", top, bottom, 0.42, 0.055,
                M["foam"], 0.012, 0.005, col)
    for i, (x, y, z, s) in enumerate(((1.95, -0.80, 0.10, 0.33),
                                       (2.32, -0.92, 0.08, 0.26),
                                       (1.68, -0.92, 0.08, 0.22))):
        A.ico("V2_FX_FallSplash_%d" % (i + 1), (x, y, z),
              (s, s * 0.65, 0.055), M["foam"], col, subdiv=1,
              rot=(0, 0, 0.5 * i), seed=1000 + i)


# ---------------------------------------------------------------- ocean / lighting
def update_ocean(M):
    mat = M["ocean"]
    nt = mat.node_tree
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    length = next(n for n in nt.nodes if n.type == "VECT_MATH"
                  and n.operation == "LENGTH")
    addn = nt.nodes.new("ShaderNodeVectorMath")
    addn.operation = "ADD"
    addn.location = (-660, 150)
    addn.inputs[1].default_value = (-C.x, -C.y, 0.0)
    for link in list(length.inputs[0].links):
        nt.links.remove(link)
    nt.links.new(tc.outputs["Object"], addn.inputs[0])
    nt.links.new(addn.outputs["Vector"], length.inputs[0])
    div = next(n for n in nt.nodes if n.type == "MATH"
               and n.operation == "DIVIDE")
    div.inputs[1].default_value = 16.5

    ramp = next(n for n in nt.nodes if n.type == "VALTORGB")
    ramp.color_ramp.elements[-1].color = (*hex_lin("#075C7B"), 1.0)
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-560, -60)
    noise.inputs["Scale"].default_value = 0.28
    noise.inputs["Detail"].default_value = 1.2
    noise.inputs["Roughness"].default_value = 0.5
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    mult = nt.nodes.new("ShaderNodeMath")
    mult.operation = "MULTIPLY"
    mult.location = (-360, -60)
    mult.inputs[1].default_value = 0.09
    nt.links.new(noise.outputs["Fac"], mult.inputs[0])
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.location = (150, 100)
    mix.blend_type = "MIX"
    nt.links.new(ramp.outputs["Color"], mix.inputs[1])
    mix.inputs[2].default_value = (*hex_lin("#075C7B"), 1.0)
    nt.links.new(mult.outputs[0], mix.inputs[0])
    for link in list(bsdf.inputs["Base Color"].links):
        nt.links.remove(link)
    nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.22
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.16
    bump = next(n for n in nt.nodes if n.type == "BUMP")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.06


def update_lighting(scene):
    sun = bpy.data.objects["LIGHT_Sun"]
    sun.data.energy = 3.50
    sun.data.angle = math.radians(8.0)
    sun.data.color = (1.0, 0.965, 0.91)
    sun.rotation_euler = (math.radians(31.0), 0.0, math.radians(-40.0))
    fill = bpy.data.objects.get("LIGHT_Fill")
    if fill:
        fill.data.energy = 300.0
        fill.data.color = (0.80, 0.92, 1.0)
    rim = bpy.data.objects.get("LIGHT_Rim")
    if rim:
        rim.data.energy = 120.0
        rim.data.color = (0.88, 0.97, 1.0)
    world = scene.world
    if world and world.use_nodes:
        bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs["Color"].default_value = (*hex_lin("#A9DDF0"), 1.0)
        bg.inputs["Strength"].default_value = 0.74


def update_camera(scene):
    cam = scene.camera
    cam.data.ortho_scale = CAM_ORTHO
    offset = Vector((3.5, -16.2, 14.9))
    target = CAM_TARGET
    cam.location = target + offset
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    empty = bpy.data.objects.get("CAM_Target")
    if empty:
        empty.location = target


def set_render(scene, res, samples, path):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 20
    scene.render.film_transparent = False
    scene.render.filepath = str(path)
    ee = scene.eevee
    for attr, val in (("taa_render_samples", samples), ("use_raytracing", True),
                      ("use_shadows", True), ("use_fast_gi", True)):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass
    vs = scene.view_settings
    try:
        vs.view_transform = "Standard"
    except Exception:
        pass
    vs.exposure = 0.0
    vs.gamma = 1.0


# ---------------------------------------------------------------- main
def scene_stats():
    scene = bpy.context.scene
    meshes = [o for o in scene.objects if o.type == "MESH"]
    dg = bpy.context.evaluated_depsgraph_get()
    tris = 0
    for o in meshes:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        ev.to_mesh_clear()
    print("V2_STATS|objects=%d|meshes=%d|verts=%d|tris=%d|materials=%d"
          % (len(scene.objects), len(meshes),
             sum(len(o.data.vertices) for o in meshes), tris,
             len(bpy.data.materials)), flush=True)
    return len(scene.objects), len(meshes), tris


def main():
    import shutil
    import time
    RENDERS.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(parents=True, exist_ok=True)
    if not BLEND_V1_BACKUP.exists():
        shutil.copy2(BLEND_V1, BLEND_V1_BACKUP)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_V1))
    scene = bpy.context.scene
    scene.name = "TROPICO_Mini_Island_v2"
    M = mats_dict()
    ensure_v2_materials(M)
    bpy.context.view_layer.update()

    old = measure_island()
    samples = foam_base()

    # ---- Phase B: organic shoreline expansion
    build_apron(M, samples)
    build_new_foam(M, samples)
    old_foam = bpy.data.objects.get("WATER_ShoreFoam")
    if old_foam:
        me = old_foam.data
        bpy.data.objects.remove(old_foam, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    build_shallows(M, samples)
    build_islet_terrace(M)
    build_inset_rocks(M, samples)
    move_pier_and_boat()
    update_camera(scene)
    bpy.context.view_layer.update()

    # ---- layout preview (Phase B)
    set_render(scene, 960, 32, RENDERS / "v2_layout_preview.png")
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    layout_seconds = time.time() - t0
    print("V2_RENDER|layout|%.1fs" % layout_seconds, flush=True)

    # ---- Phase D/E/F: characters, animals, water and light refinement
    update_characters_and_animals(M, samples)
    add_path_stones(M)
    add_lagoon_details(M)
    rebuild_waterfall_foam(M)
    add_shallow_ripples(M, samples)
    update_ocean(M)
    update_lighting(scene)
    update_camera(scene)
    bpy.context.view_layer.update()
    new = measure_island()

    area_pct = ((new["water_w"] / old["water_w"]) *
                (new["water_d"] / old["water_d"]) - 1.0) * 100.0
    scene["v2_title"] = "TROPICO — Mini Tropical Island v2"
    scene["v2_old_waterline"] = "%.2f x %.2f m" % (old["water_w"], old["water_d"])
    scene["v2_new_waterline"] = "%.2f x %.2f m" % (new["water_w"], new["water_d"])
    scene["v2_area_increase_pct"] = round(area_pct, 1)
    scene["v2_changes"] = ("beach apron, shallow shelf, lighthouse terrace, "
                           "parrot, capybara/turtle/crab repositioned, "
                           "water mottling, softer daylight")
    print("V2_MEASURE|old=%.2fx%.2f|new=%.2fx%.2f|area=+%.1f%%"
          % (old["water_w"], old["water_d"], new["water_w"], new["water_d"],
             area_pct), flush=True)

    # ---- refinement preview
    set_render(scene, 1100, 64, RENDERS / "v2_refinement_preview.png")
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    refine_seconds = time.time() - t0
    print("V2_RENDER|refinement|%.1fs" % refine_seconds, flush=True)

    # ---- Phase H/I: final render and save
    set_render(scene, 1600, 128, RENDERS / "v2_final_render.png")
    scene["v2_render_path"] = str(RENDERS / "v2_final_render.png")
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_V2))
    objects, meshes, tris = scene_stats()
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    final_seconds = time.time() - t0
    print("V2_RENDER|final|%.1fs" % final_seconds, flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_V2))
    print("V2_SAVED|%s|objects=%d|meshes=%d|tris=%d|area=+%.1f%%"
          % (BLEND_V2, objects, meshes, tris, area_pct), flush=True)
    print("V2_DONE", flush=True)


if __name__ == "__main__":
    main()
