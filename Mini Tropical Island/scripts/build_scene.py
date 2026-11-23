"""TROPICO — Mini Tropical Island scene assembly.

Builds the whole diorama procedurally, saves the .blend and renders the
blockout / preview / final stills.

    blender -b --factory-startup --python scripts/build_scene.py -- --mode blockout
    blender -b --factory-startup --python scripts/build_scene.py -- --mode preview
    blender -b --factory-startup --python scripts/build_scene.py -- --mode final
    blender -b --factory-startup --python scripts/build_scene.py -- --mode save

All geometry is low-poly, flat shaded, single-sided materials. No external
assets, no simulations, no volumetrics, no transparency tricks.
"""

import bpy
import bmesh
import math
import sys
import os
import random
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from materials import create_materials  # noqa: E402
import assets as A  # noqa: E402

TAU = math.pi * 2.0
RENDERS = ROOT / "renders"
PROJECT = ROOT / "project"

COLLECTIONS = [
    "00_SCENE_SETUP", "01_TERRAIN", "02_WATER", "03_FX", "04_VEGETATION",
    "05_COTTAGE", "06_LIGHTHOUSE", "07_PIER", "08_BOAT", "09_BRIDGE",
    "10_BEACH_PROPS", "11_PROPS", "12_ANIMALS", "13_CHARACTERS",
    "14_DETAILS", "15_REFERENCE",
]

MAIN_CENTRE = (-0.8, -0.2)
ISLET_CENTRE = (8.05, 2.45)
ISLET_TOP_Z = 2.00
LAGOON_CENTRE = (1.7, -1.6)
PIER_ROOT = (3.9, -4.3)
PIER_ANGLE = math.radians(-20.0)
BRIDGE_CENTRE = (4.98, 1.38)
BRIDGE_ANGLE = math.radians(21.5)
BRIDGE_Z = 1.00
CAM_TARGET = (1.60, -1.00, 1.95)
CAM_OFFSET = (3.5, -16.2, 14.9)
CAM_ORTHO = 19.6


# ---------------------------------------------------------------- args / setup
def get_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    mode = "preview"
    if "--mode" in argv:
        mode = argv[argv.index("--mode") + 1]
    return mode


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights,
                 bpy.data.cameras, bpy.data.images):
        for block in list(coll):
            if block.users == 0:
                coll.remove(block)


def make_collections():
    root = bpy.context.scene.collection
    out = {}
    for name in COLLECTIONS:
        c = bpy.data.collections.new(name)
        root.children.link(c)
        out[name] = c
    return out


# ---------------------------------------------------------------- island maths
def wrap_angle(a):
    while a > math.pi:
        a -= TAU
    while a < -math.pi:
        a += TAU
    return a


def coast_radius(a):
    """Lobed coastline of the main island."""
    base = 6.55
    base += 0.38 * math.sin(3.0 * a + 0.9)
    base += 0.22 * math.sin(5.0 * a + 2.6)
    base += 0.18 * math.cos(2.0 * a - 0.2)
    base += 0.42 * math.exp(-((wrap_angle(a - 1.45) / 0.55) ** 2))     # north arm
    base -= 0.78 * math.exp(-((wrap_angle(a - 0.24) / 0.20) ** 2))     # islet inlet
    base -= 0.30 * math.exp(-((wrap_angle(a + 2.55) / 0.35) ** 2))     # west cove
    return base


def gauss(x, y, cx, cy, amp, sigma):
    d = (x - cx) ** 2 + (y - cy) ** 2
    return amp * math.exp(-d / (2.0 * sigma * sigma))


def seg_dist(x, y, ax, ay, bx, by):
    px, py = x - ax, y - ay
    vx, vy = bx - ax, by - ay
    t = 0.0 if (vx * vx + vy * vy) < 1e-9 else max(0.0, min(1.0, (px * vx + py * vy) / (vx * vx + vy * vy)))
    return math.hypot(px - vx * t, py - vy * t)


def main_height(x, y):
    """Terrain surface of the main island (world Z)."""
    dx, dy = x - MAIN_CENTRE[0], y - MAIN_CENTRE[1]
    r = math.hypot(dx, dy)
    a = math.atan2(dy, dx)
    u = r / max(coast_radius(a), 0.5)

    if u <= 0.56:
        h = 0.80
    elif u <= 0.88:
        h = 0.80 - 0.34 * (u - 0.56) / 0.32
    else:
        t = min(1.0, (u - 0.88) / 0.12)
        h = 0.46 - 2.01 * (t ** 1.25)

    # ridge / hills
    h += gauss(x, y, 0.6, 2.4, 3.05, 1.85)
    h += gauss(x, y, 0.25, 2.7, 0.95, 0.85)
    h += gauss(x, y, -3.3, 2.7, 0.55, 1.7)
    h += gauss(x, y, -0.7, -4.6, 0.22, 1.9)

    # waterfall lagoon bowl
    dl = math.hypot(x - LAGOON_CENTRE[0], y - LAGOON_CENTRE[1])
    h -= 2.15 * math.exp(-((dl / 1.55) ** 4))

    # small crest behind the waterfall
    h += gauss(x, y, 0.6, 3.2, 0.55, 0.9)

    # cottage shelf: flattened lawn
    dc = math.hypot(x + 4.2, y - 0.7)
    w = 1.0 - min(1.0, max(0.0, (dc - 3.1) / 1.5))
    inside = max(0.0, min(1.0, (coast_radius(a) * 0.90 - r) / 0.9))
    h = h * (1.0 - w * inside) + 0.98 * (w * inside)

    # bridge landing shelf
    db = math.hypot(x - 3.9, y - 0.9)
    w = 1.0 - min(1.0, max(0.0, (db - 1.0) / 1.0))
    h = h * (1.0 - 0.55 * w) + 0.62 * (0.55 * w)

    # flooded sea inlet under the bridge, running roughly north-south
    dch = seg_dist(x, y, 6.60, -2.55, 4.35, 3.35)
    h -= 2.05 * math.exp(-((dch / 0.58) ** 4))

    h += 0.025 * math.sin(7.0 * x + 2.0 * y) + 0.018 * math.cos(6.0 * y - 3.0 * x)
    return h


def main_waterline_radius(a):
    """Outermost water/land boundary along an island angle."""
    lo, hi = 0.15 * coast_radius(a), 1.04 * coast_radius(a)
    for _ in range(20):
        mid = 0.5 * (lo + hi)
        h = main_height(math.cos(a) * mid + MAIN_CENTRE[0],
                        math.sin(a) * mid + MAIN_CENTRE[1])
        if h > 0.0:
            lo = mid
        else:
            hi = mid
    return lo


def islet_height(x, y):
    d = math.hypot(x - ISLET_CENTRE[0], y - ISLET_CENTRE[1])
    if d < 1.28:
        return ISLET_TOP_Z
    for r0, r1, z0, z1 in ((1.28, 1.58, 2.00, 1.72), (1.58, 2.06, 1.72, 0.95),
                           (2.06, 2.30, 0.95, 0.48), (2.30, 2.52, 0.48, -0.35),
                           (2.52, 2.72, -0.35, -1.1), (2.72, 2.95, -1.1, -2.2)):
        if d < r1:
            t = (d - r0) / (r1 - r0)
            return z0 * (1.0 - t) + z1 * t
    return -2.2


# ---------------------------------------------------------------- terrain mesh
def build_mesh(name, verts, faces, mats, coll, mat_for_face=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate(verbose=False)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    for m in mats:
        mesh.materials.append(m)
    for p in mesh.polygons:
        p.use_smooth = False
    if mat_for_face:
        mesh.calc_loop_triangles()
        for p in mesh.polygons:
            p.material_index = mat_for_face(p)
    mesh.update()
    return obj


def make_terrain(M, coll, nseg=44, nring=10, seed=7):
    rng = random.Random(seed)
    verts = [(MAIN_CENTRE[0], MAIN_CENTRE[1], main_height(*MAIN_CENTRE))]
    rings = []
    for j in range(1, nring + 1):
        u = (j / nring) ** 0.96
        ring = []
        for i in range(nseg):
            a = TAU * i / nseg + 0.010 * math.sin(i * 3.1 + j * 1.7)
            rc = coast_radius(a) * u
            rr = rc * (1.0 + 0.012 * math.sin(i * 2.3 + j * 0.9))
            x = MAIN_CENTRE[0] + rr * math.cos(a)
            y = MAIN_CENTRE[1] + rr * math.sin(a)
            z = main_height(x, y)
            z += 0.035 * math.sin(i * 1.7 + j * 2.3) * (u ** 2) * (0.4 if u > 0.97 else 1.0)
            ring.append(len(verts))
            verts.append((x, y, z))
        rings.append(ring)

    faces = []
    first = rings[0]
    for i in range(nseg):
        j = (i + 1) % nseg
        faces.append((0, first[i], first[j]))
    for j in range(nring - 1):
        a_ring, b_ring = rings[j], rings[j + 1]
        for i in range(nseg):
            k = (i + 1) % nseg
            a, b, c, d = a_ring[i], a_ring[k], b_ring[k], b_ring[i]
            if (i + j) % 2:
                faces.append((a, b, c))
                faces.append((a, c, d))
            else:
                faces.append((a, b, d))
                faces.append((b, c, d))

    order = ["sand", "sand_light", "sand_wet", "grass", "grass_light", "grass_dark",
             "rock", "rock_light", "rock_dark", "rock_warm"]
    idx = {n: i for i, n in enumerate(order)}
    mats = [M[n] for n in order]

    def mat_for_face(p):
        c = p.center
        h = c.z
        x, y = c.x, c.y
        r = math.hypot(x - MAIN_CENTRE[0], y - MAIN_CENTRE[1])
        u = r / coast_radius(math.atan2(y - MAIN_CENTRE[1], x - MAIN_CENTRE[0]))
        nz = p.normal.z
        dl = math.hypot(x - LAGOON_CENTRE[0], y - LAGOON_CENTRE[1])
        pick = rng.random()
        if h < -0.05:
            return idx["sand_wet"] if pick < 0.7 else idx["rock_dark"]
        if (u > 0.66 and h < 0.72) or dl < 2.25 and h < 0.55:
            return idx["sand_light"] if pick < 0.35 else idx["sand"]
        if h > 3.15 or nz < 0.68:
            if h > 3.30 and nz > 0.42 and pick < 0.42:
                return idx["grass_dark"]
            if nz < 0.58 and pick < 0.16:
                return idx["grass_dark"]
            return idx[("rock", "rock_light", "rock_dark", "rock_warm")[int(pick * 4) % 4]]
        if nz < 0.82:
            return idx["grass_dark"] if pick < 0.4 else idx["rock_warm"]
        if pick < 0.22:
            return idx["grass_light"]
        if pick < 0.36:
            return idx["grass_dark"]
        return idx["grass"]

    obj = build_mesh("TERRAIN_MainIsland", verts, faces, mats, coll, mat_for_face)
    return obj


def make_islet(M, coll, nseg=30, seed=13):
    rng = random.Random(seed)
    cx, cy = ISLET_CENTRE
    profile = [(1.28, ISLET_TOP_Z), (1.58, 1.70), (2.06, 0.95), (2.30, 0.48),
               (2.52, -0.35), (2.72, -1.10), (2.95, -2.00)]
    verts = [(cx, cy, ISLET_TOP_Z)]
    rings = []
    for j, (rr, zz) in enumerate(profile):
        ring = []
        for i in range(nseg):
            a = TAU * i / nseg
            jitter = 1.0 + 0.055 * math.sin(i * 2.7 + j * 1.3)
            x = cx + rr * jitter * math.cos(a)
            y = cy + rr * jitter * math.sin(a)
            z = zz + 0.045 * math.sin(i * 1.9 + j * 2.2)
            ring.append(len(verts))
            verts.append((x, y, z))
        rings.append(ring)
    faces = []
    for i in range(nseg):
        j = (i + 1) % nseg
        faces.append((0, rings[0][i], rings[0][j]))
    for j in range(len(rings) - 1):
        a_ring, b_ring = rings[j], rings[j + 1]
        for i in range(nseg):
            k = (i + 1) % nseg
            faces.append((a_ring[i], b_ring[i], b_ring[k]))
            faces.append((a_ring[i], b_ring[k], a_ring[k]))

    order = ["grass_light", "grass", "grass_dark", "rock", "rock_light", "rock_dark", "rock_warm", "sand_light"]
    idx = {n: i for i, n in enumerate(order)}
    mats = [M[n] for n in order]

    def mat_for_face(p):
        pick = rng.random()
        if p.center.z > ISLET_TOP_Z - 0.06 and p.normal.z > 0.8:
            return idx["grass"] if pick < 0.65 else idx["grass_light"]
        if p.center.z > 0.5 and p.normal.z > 0.72:
            return idx["grass_dark"] if pick < 0.3 else idx["rock_warm"]
        return idx[("rock", "rock_light", "rock_dark", "rock_warm")[int(pick * 4) % 4]]

    return build_mesh("TERRAIN_LighthouseIslet", verts, faces, mats, coll, mat_for_face)


# ---------------------------------------------------------------- water meshes
def make_ocean(M, coll, nseg=64):
    radii = [0.0, 3.0, 6.5, 10.5, 15.0, 20.5, 27.0, 35.0, 45.0, 58.0]
    verts = [(0.0, 0.0, 0.0)]
    rings = []
    for r in radii[1:]:
        ring = []
        for i in range(nseg):
            a = TAU * i / nseg
            ring.append(len(verts))
            verts.append((r * math.cos(a), r * math.sin(a), 0.0))
        rings.append(ring)
    faces = []
    for i in range(nseg):
        j = (i + 1) % nseg
        faces.append((0, rings[0][i], rings[0][j]))
    for k in range(len(rings) - 1):
        a_ring, b_ring = rings[k], rings[k + 1]
        for i in range(nseg):
            j = (i + 1) % nseg
            faces.append((a_ring[i], b_ring[i], b_ring[j]))
            faces.append((a_ring[i], b_ring[j], a_ring[j]))
    obj = build_mesh("WATER_Ocean", verts, faces, [M["ocean"]], coll)
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj


def make_lagoon(M, coll, nseg=26, seed=5):
    rng = random.Random(seed)
    cx, cy = LAGOON_CENTRE
    verts = [(cx, cy, 0.055)]
    ring = []
    for i in range(nseg):
        a = TAU * i / nseg
        r = 2.30 + 0.14 * math.sin(3.0 * a + 0.7) + 0.07 * math.cos(5.0 * a)
        ring.append(len(verts))
        verts.append((cx + r * math.cos(a), cy + r * math.sin(a), 0.055))
    faces = [(0, ring[i], ring[(i + 1) % nseg]) for i in range(nseg)]
    obj = build_mesh("WATER_Lagoon", verts, faces, [M["lagoon"]], coll)
    return obj


def foam_xy(name, coll, cx, cy, rx, ry, mat, z=0.035, seg=12):
    verts = [(cx, cy, z)]
    for i in range(seg):
        a = TAU * i / seg
        verts.append((cx + rx * math.cos(a), cy + ry * math.sin(a), z))
    faces = [(0, i + 1, (i + 1) % seg + 1) for i in range(seg)]
    return build_mesh(name, verts, faces, [mat], coll)


def make_shore_foam(M, coll, nseg=44):
    """Irregular white ribbon hugging the main island waterline."""
    verts = []
    faces = []
    prev = None
    for i in range(nseg + 1):
        a = TAU * (i % nseg) / nseg
        r = main_waterline_radius(a)
        if r < 0.5:
            prev = None
            continue
        cx, cy = MAIN_CENTRE
        width = 0.19 + 0.06 * math.sin(5.0 * a + 1.2)
        inner = r - 0.05
        outer = r + width
        base = len(verts)
        verts.append((cx + inner * math.cos(a), cy + inner * math.sin(a), 0.045))
        verts.append((cx + outer * math.cos(a), cy + outer * math.sin(a), 0.030))
        if prev is not None:
            p = prev
            faces.append((p, p + 1, base + 1))
            faces.append((p, base + 1, base))
        prev = base
    if len(faces) == 0:
        return None
    return build_mesh("WATER_ShoreFoam", verts, faces, [M["foam"]], coll)


def make_shallows(M, coll, cx, cy, inner_fn, width, mat, name, nseg=64,
                  seed=3, z=0.018):
    """Bright turquoise apron between the waterline and the deep ocean."""
    rng = random.Random(seed)
    verts = []
    faces = []
    prev = None
    for i in range(nseg + 1):
        a = TAU * (i % nseg) / nseg
        r0 = inner_fn(a)
        if r0 < 0.4:
            prev = None
            continue
        w = width * (0.82 + 0.18 * math.sin(3.0 * a + 1.1)
                     + 0.10 * math.sin(7.0 * a + 2.4))
        base = len(verts)
        verts.append((cx + (r0 - 0.12) * math.cos(a),
                      cy + (r0 - 0.12) * math.sin(a), z))
        verts.append((cx + (r0 + w) * math.cos(a),
                      cy + (r0 + w) * math.sin(a), z - 0.004))
        if prev is not None:
            faces.append((prev, prev + 1, base + 1))
            faces.append((prev, base + 1, base))
        prev = base
    return build_mesh(name, verts, faces, [mat], coll)


def make_channel(M, coll, p0, p1, width, mat, name, seg=8):
    """Water strip filling the flooded inlet under the bridge."""
    verts = []
    faces = []
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux
    prev = None
    for i in range(seg + 1):
        t = i / seg
        w = width * (0.62 + 0.38 * math.sin(math.pi * t))
        cx = p0[0] + dx * t
        cy = p0[1] + dy * t
        base = len(verts)
        verts.append((cx + nx * w, cy + ny * w, 0.045))
        verts.append((cx - nx * w, cy - ny * w, 0.045))
        if prev is not None:
            faces.append((prev, prev + 1, base + 1))
            faces.append((prev, base + 1, base))
        prev = base
    return build_mesh(name, verts, faces, [mat], coll)


def foam_ring(name, coll, cx, cy, rx, ry, mat, z=0.032, seg=14, thickness=0.30):
    verts = []
    faces = []
    for i in range(seg):
        a = TAU * i / seg
        wobble = 1.0 + 0.10 * math.sin(i * 2.3 + 0.7) + 0.05 * math.cos(i * 3.7)
        verts.append((cx + rx * 0.70 * wobble * math.cos(a),
                      cy + ry * 0.70 * wobble * math.sin(a), z))
        verts.append((cx + rx * 1.28 * wobble * math.cos(a),
                      cy + ry * 1.28 * wobble * math.sin(a), z + 0.003))
    for i in range(seg):
        a = 2 * i
        b = 2 * ((i + 1) % seg)
        faces.append((a, a + 1, b + 1))
        faces.append((a, b + 1, b))
    return build_mesh(name, verts, faces, [mat], coll)


def water_ripple(name, coll, x, y, length, angle, mat, z=0.012):
    dx, dy = math.cos(angle) * length * 0.5, math.sin(angle) * length * 0.5
    nx, ny = -math.sin(angle) * 0.045, math.cos(angle) * 0.045
    verts = [(x - dx, y - dy, z), (x + nx, y + ny, z),
             (x + dx, y + dy, z), (x - nx, y - ny, z)]
    return build_mesh(name, verts, [(0, 1, 2, 3)], [mat], coll)


# ---------------------------------------------------------------- scene helpers
def surface_h(terrain, x, y, fallback=None):
    hit = terrain.ray_cast(Vector((x, y, 30.0)), Vector((0.0, 0.0, -1.0)))
    if hit[0]:
        return hit[1].z
    return fallback if fallback is not None else main_height(x, y)


def place(obj, loc, rz=0.0, scale=None):
    obj.location = loc
    obj.rotation_euler = (obj.rotation_euler.x, obj.rotation_euler.y,
                          obj.rotation_euler.z + rz)
    if scale is not None:
        if isinstance(scale, (int, float)):
            obj.scale = (scale, scale, scale)
        else:
            obj.scale = scale
    return obj


def linked_copy(src, name, coll, loc, rz=0.0, scale=1.0):
    obj = src.copy()
    obj.data = src.data
    obj.name = name
    coll.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = (0.0, 0.0, rz)
    obj.scale = (scale, scale, scale)
    return obj


def shore_rock(M, coll, terrain, name, x, y, size, seed=1, submerged=False,
               foam=True):
    z = -0.35 if submerged else surface_h(terrain, x, y) + size * 0.10
    sx = size * (0.9 + 0.25 * math.sin(seed * 1.7))
    sy = size * (0.8 + 0.20 * math.cos(seed * 2.1))
    sz = size * (0.62 + 0.16 * math.sin(seed * 0.9))
    obj = A.rock(M, coll, name, (x, y, z + sz * 0.30), (sx, sy, sz),
                 seed=seed, subdiv=2, jitter=0.16)
    if foam:
        # kept for API compatibility: heavy white collars read as floating
        # outlines at diorama scale, so the shoreline ribbon carries the foam
        pass
    return obj


def add_waterfall_rocks(M, coll):
    specs = [
        ("FALL_Rock_Lip", (1.55, 1.40, 4.28), (1.30, 0.50, 0.30), 30),
        ("FALL_Rock_Top", (0.25, 2.45, 4.35), (1.05, 0.85, 1.00), 31),
        ("FALL_Rock_Left", (0.20, 0.85, 1.25), (0.62, 0.70, 1.25), 33),
        ("FALL_Rock_Right", (2.85, 0.55, 1.25), (0.80, 0.82, 1.45), 34),
        ("FALL_Rock_Pool", (2.85, -1.55, 0.26), (0.72, 0.60, 0.44), 35),
    ]
    for name, (x, y, z), (sx, sy, sz), sd in specs:
        A.rock(M, coll, name, (x, y, z), (sx, sy, sz), seed=sd, subdiv=2,
               jitter=0.15)


# ---------------------------------------------------------------- environment
def build_environment(M, C, terrain):
    make_ocean(M, C["02_WATER"])
    make_lagoon(M, C["02_WATER"])
    make_shore_foam(M, C["02_WATER"])
    make_channel(M, C["02_WATER"], (6.60, -2.55), (4.35, 3.35), 0.80,
                 M["lagoon"], "WATER_BridgeInlet")
    for k, (x, y, ln, ang) in enumerate(((-6.90, -4.60, 0.70, -0.4),
                                          (-2.90, -7.10, 0.80, 0.2),
                                          (2.60, -6.90, 0.75, -0.2),
                                          (6.90, -4.90, 0.65, 0.4),
                                          (9.40, -1.80, 0.60, 0.1),
                                          (7.80, 5.20, 0.70, -0.3),
                                          (-2.50, 5.90, 0.65, 0.25),
                                          (-7.60, 2.40, 0.70, -0.15))):
        water_ripple("WATER_Ripple_%d" % (k + 1), C["02_WATER"], x, y, ln, ang,
                     M["shallow"])
    # waterfall curtain + ribbons
    A.waterfall(M, C["03_FX"], "FX_Waterfall", top=(1.55, 1.42, 4.10),
                bottom=(2.05, -0.78, 0.05), width=1.10)
    # lily pads floating in the lagoon
    for k, (x, y, rr, rz) in enumerate(((0.55, -1.85, 0.22, 0.4),
                                         (0.90, -2.30, 0.17, 1.3),
                                         (2.55, -2.55, 0.20, 2.1),
                                         (2.85, -1.95, 0.15, 0.8),
                                         (0.35, -1.35, 0.14, 2.6),
                                         (1.55, -2.65, 0.19, 0.2),
                                         (2.05, -2.20, 0.16, 1.7))):
        A.cyl("DETAIL_LilyPad_%d" % (k + 1), (x, y, 0.075), (x, y, 0.088),
              rr, rr, M["leaf_dark"] if k % 2 else M["leaf"], C["14_DETAILS"], 8)
        if k == 2:
            A.ico("DETAIL_LilyFlower", (x + 0.05, y + 0.03, 0.14),
                  (0.055, 0.055, 0.045), M["flower_pink"], C["14_DETAILS"],
                  subdiv=1, seed=910)
    # splash at the pool
    foam_xy("FX_FallFoam_Fan", C["03_FX"], 2.05, -0.95, 0.92, 0.50,
            M["foam"], z=0.078, seg=14)
    for k, (dx, dy, sc) in enumerate(((0.0, 0.0, 0.62), (0.55, 0.15, 0.42),
                                       (-0.45, 0.25, 0.38), (0.2, 0.55, 0.3))):
        A.ico("FX_Splash_%d" % (k + 1), (2.05 + dx, -0.82 + dy, 0.10),
              (sc, sc * 0.7, 0.09), M["foam"], C["03_FX"], subdiv=1,
              rot=(0.0, 0.0, k * 1.1), seed=901 + k)
    # lagoon rim foam
    foam_xy("WATER_LagoonFoam_A", C["02_WATER"], 0.15, -2.55, 0.55, 0.26,
            M["foam"], z=0.062, seg=9)
    foam_xy("WATER_LagoonFoam_B", C["02_WATER"], 2.95, -2.65, 0.45, 0.22,
            M["foam"], z=0.062, seg=9)
    foam_xy("WATER_LagoonFoam_C", C["02_WATER"], 1.55, -3.00, 0.62, 0.20,
            M["foam"], z=0.062, seg=9)
    foam_xy("WATER_LagoonFoam_D", C["02_WATER"], 3.25, -1.75, 0.30, 0.16,
            M["foam"], z=0.062, seg=9)


# ---------------------------------------------------------------- scene content
def build_vegetation(M, C, terrain):
    coll = C["04_VEGETATION"]
    palms = [
        ("PALM_West_Tall", (-6.55, -2.05), 4.6, 1.05, -1.05, 101),
        ("PALM_Hilltop", (-1.05, 3.30), 4.9, 0.90, 0.55, 102),
        ("PALM_Beach_Front", (-5.35, -3.55), 3.9, 1.15, -1.85, 103),
    ]
    for name, (x, y), hgt, lean, ang, seed in palms:
        z = surface_h(terrain, x, y) - 0.06
        obj = A.palm(M, coll, name, height=hgt, lean=lean, lean_angle=ang, seed=seed)
        obj.location = (x, y, z)
    # islet palm, framing the lighthouse from the right
    ip = (8.95, 3.15)
    z = surface_h(C["_islet"], ip[0], ip[1], ISLET_TOP_Z) - 0.05
    obj = A.palm(M, coll, "PALM_Islet", height=3.1, lean=0.65,
                 lean_angle=math.radians(-15.0), seed=104)
    obj.location = (ip[0], ip[1], z)

    bush_specs = [
        ((-5.75, 1.55), 0.62, 201), ((-3.35, 2.75), 0.78, 202),
        ((-2.35, 1.15), 0.55, 203), ((-6.35, -0.35), 0.52, 204),
        ((-2.25, -1.35), 0.48, 205), ((0.15, 0.75), 0.62, 206),
        ((3.05, 1.75), 0.58, 207), ((-0.65, 3.35), 0.66, 208),
        ((4.25, 2.35), 0.55, 209), ((3.55, -2.55), 0.52, 210),
        ((0.85, -2.55), 0.44, 211), ((-4.25, -4.15), 0.40, 212),
        ((4.35, 0.15), 0.46, 213), ((2.95, -3.65), 0.40, 214),
        ((8.55, 2.95), 0.44, 215), ((6.55, 2.95), 0.40, 216),
        ((-6.85, 0.55), 0.46, 217), ((1.95, 4.55), 0.52, 218),
        ((-1.55, 2.55), 0.58, 219), ((0.10, 1.55), 0.48, 220),
        ((1.35, 3.90), 0.52, 221), ((2.95, 2.10), 0.55, 222),
        ((-0.45, 3.20), 0.50, 223), ((1.95, 4.95), 0.55, 224),
        ((-2.45, 3.25), 0.44, 225), ((3.55, 1.65), 0.48, 226),
    ]
    templates = []
    for k in range(3):
        templates.append(A.bush(M, coll, "BUSH_Template_%d" % (k + 1), radius=0.60,
                                seed=220 + k))
    for k, ((x, y), scl, seed) in enumerate(bush_specs):
        if x > 5.5 or (x > 5.0 and y > 1.0):
            t = surface_h(C["_islet"], x, y, ISLET_TOP_Z)
        else:
            t = surface_h(terrain, x, y)
        tpl = templates[k % 3]
        rz = (seed * 1.37) % TAU
        if k < 3:
            place(tpl, (x, y, t - 0.02), rz=rz, scale=scl / 0.60)
        else:
            linked_copy(tpl, "BUSH_%02d" % (k + 1), coll, (x, y, t - 0.02),
                        rz=rz, scale=scl / 0.60)

    flower_specs = [
        ("FLOWERS_CottageFront", (-2.95, -1.30), 301),
        ("FLOWERS_CottageSteps", (-5.15, -1.25), 302),
        ("FLOWERS_LagoonBank", (0.15, -1.95), 303),
        ("FLOWERS_LighthousePath", (6.15, 1.05), 304),
        ("FLOWERS_West", (-6.15, 0.35), 305),
        ("FLOWERS_Hill", (2.25, 2.55), 306),
        ("FLOWERS_WaterfallBase", (0.45, -0.35), 307),
        ("FLOWERS_IsletLedge", (6.80, 2.20), 308),
        ("FLOWERS_CottageSide", (-4.90, 2.60), 309),
        ("FLOWERS_BeachEast", (3.85, -3.10), 310),
    ]
    for name, (x, y), seed in flower_specs:
        if x > 5.5:
            z = surface_h(C["_islet"], x, y, ISLET_TOP_Z)
        else:
            z = surface_h(terrain, x, y)
        A.flower_cluster(M, coll, name, seed=seed, count=4,
                         colors=[M["flower_pink"], M["flower_red"], M["flower_yellow"]]).location = (x, y, z)

    grass_tpl = A.grass_clump(M, coll, "GRASS_Template", seed=401, blades=7, height=0.34)
    grass_specs = [
        (-2.85, -2.35), (-1.25, -3.55), (2.05, -3.25), (4.05, -2.05),
        (-5.25, -2.55), (0.55, 1.55), (-3.35, 0.35), (3.15, 0.75),
        (5.15, 2.65), (1.25, -4.55), (-4.85, 3.25), (-1.95, 1.25),
    ]
    for k, (x, y) in enumerate(grass_specs):
        z = surface_h(terrain, x, y)
        if k == 0:
            place(grass_tpl, (x, y, z - 0.02), rz=(k * 0.9) % TAU, scale=1.0)
        else:
            linked_copy(grass_tpl, "GRASS_%02d" % (k + 1), coll, (x, y, z - 0.02),
                        rz=(k * 0.9) % TAU, scale=0.85 + 0.28 * ((k * 7) % 3))

    for k, (x, y, sd) in enumerate(((-5.05, -1.55, 501), (-2.45, 2.05, 502),
                                     (3.15, -1.35, 503), (7.95, 2.95, 504),
                                     (0.55, 0.35, 505), (3.45, -1.15, 506),
                                     (0.25, 3.00, 507))):
        if x > 5.5:
            z = surface_h(C["_islet"], x, y, ISLET_TOP_Z)
        else:
            z = surface_h(terrain, x, y)
        obj = A.monstera(M, coll, "MONSTERA_%02d" % (k + 1), seed=sd)
        place(obj, (x, y, z - 0.02), rz=(sd * 0.7) % TAU, scale=0.9)

    for k, (x, y) in enumerate(((-6.45, -3.15), (-2.55, -5.15), (4.55, -3.95),
                                 (0.35, -5.55), (5.65, -2.15))):
        z = surface_h(terrain, x, y)
        obj = A.shore_plant(M, coll, "SHOREPLANT_%02d" % (k + 1), seed=601 + k)
        obj.location = (x, y, max(z, 0.02) - 0.02)


def build_cottage(M, C, terrain):
    coll = C["05_COTTAGE"]
    x, y = -3.8, 0.9
    z = surface_h(terrain, x, y, 0.98)
    obj = A.cottage(M, coll, "COTTAGE_BeachHouse")
    obj.location = (x, y, z - 0.02)
    obj.rotation_euler = (0.0, 0.0, math.radians(23.0))
    obj.scale = (1.06, 1.06, 1.06)
    return obj


def build_pier(M, C, terrain):
    coll = C["07_PIER"]
    root = PIER_ROOT
    z = 0.55
    obj = A.pier(M, coll, "PIER_Main")
    obj.location = (root[0], root[1], z)
    obj.rotation_euler = (0.0, 0.0, PIER_ANGLE)
    ang = PIER_ANGLE
    # landing steps at the beach root
    for k, (t, top) in enumerate(((-0.18, 0.38), (-0.52, 0.20))):
        x = root[0] + math.cos(ang) * t
        y = root[1] + math.sin(ang) * t
        A.box("PIER_Step_%d" % (k + 1), (0.42, 1.35, 0.18), (x, y, top),
              M["wood_light"], coll, rot=(0.0, 0.0, ang), bevel=0.012)
    # fishing net leaning by the root
    nx = root[0] + 0.55
    ny = root[1] + 1.05
    net = A.fishing_net(M, coll, "PIER_FishingNet")
    net.location = (nx, ny, surface_h(terrain, nx, ny) + 0.02)
    net.rotation_euler = (math.radians(12.0), 0.0, math.radians(48.0))
    return obj


def build_boat(M, C, terrain):
    coll = C["08_BOAT"]
    x, y = 10.05, -4.85
    obj = A.boat(M, coll, "BOAT_Sailboat")
    obj.location = (x, y, 0.10)
    obj.scale = (1.25, 1.25, 1.25)
    obj.rotation_euler = (0.0, 0.0, math.radians(163.0))
    # mooring rope to the pier head
    ang = PIER_ANGLE
    bx = PIER_ROOT[0] + math.cos(ang) * 5.55
    by = PIER_ROOT[1] + math.sin(ang) * 5.55
    bow = (x + 1.22 * math.cos(math.radians(163.0)),
           y + 1.22 * math.sin(math.radians(163.0)), 0.62)
    A.cyl("BOAT_MooringRope", bow, (bx, by, 0.92), 0.022, 0.022,
          M["wood_pale"], coll, 4)
    return obj


def build_beach_props(M, C, terrain):
    coll = C["10_BEACH_PROPS"]
    ux, uy = -0.45, -4.35
    uz = surface_h(terrain, ux, uy)
    umb = A.umbrella(M, coll, "BEACH_Umbrella")
    umb.location = (ux, uy, uz - 0.02)
    umb.rotation_euler = (math.radians(4.0), 0.0, math.radians(15.0))
    umb.scale = (1.12, 1.12, 1.12)
    lounger_tpl = A.lounger(M, coll, "BEACH_Lounger_A")
    lx, ly = -1.85, -4.55
    place(lounger_tpl, (lx, ly, surface_h(terrain, lx, ly) - 0.02),
          rz=math.radians(18.0))
    lx, ly = 0.72, -4.30
    linked_copy(lounger_tpl, "BEACH_Lounger_B", coll,
                (lx, ly, surface_h(terrain, lx, ly) - 0.02),
                rz=math.radians(-9.0))
    # surfboard planted in the sand, leaning
    sx, sy = -3.25, -3.45
    board = A.surfboard(M, coll, "BEACH_Surfboard")
    board.location = (sx, sy, surface_h(terrain, sx, sy) + 0.94)
    board.rotation_euler = (math.radians(82.0), 0.0, math.radians(28.0))
    return umb


def build_props(M, C, terrain):
    coll = C["11_PROPS"]
    x, y = -3.15, -4.55
    sign = A.signpost(M, coll, "PROP_Signpost")
    sign.location = (x, y, surface_h(terrain, x, y) - 0.02)
    sign.rotation_euler = (0.0, 0.0, math.radians(4.0))
    sign.scale = (1.28, 1.28, 1.28)
    x, y = -3.35, -2.15
    lan = A.lantern(M, coll, "PROP_Lantern_CottagePath")
    lan.location = (x, y, surface_h(terrain, x, y) - 0.02)
    lan.rotation_euler = (0.0, 0.0, math.radians(-30.0))
    # beach crate near the pier
    cr = A.crate(M, coll, "PROP_Crate_Beach", size=0.40)
    x, y = 3.55, -3.55
    cr.location = (x, y, surface_h(terrain, x, y) + 0.02)
    cr.rotation_euler = (0.0, 0.0, math.radians(24.0))
    # sandcastle on the open beach
    x, y = -3.60, -5.30
    sc = A.sandcastle(M, coll, "PROP_Sandcastle")
    sc.location = (x, y, surface_h(terrain, x, y) - 0.02)
    sc.rotation_euler = (0.0, 0.0, math.radians(18.0))
    return sign


def build_animals(M, C, terrain, islet):
    coll = C["12_ANIMALS"]
    specs = [
        ("ANIMAL_Capybara", A.capybara, (-2.00, -0.40), math.radians(-28.0), terrain),
        ("ANIMAL_Crab", A.crab, (-0.95, -5.70), math.radians(35.0), terrain),
        ("ANIMAL_Turtle", A.turtle, (2.30, -4.90), math.radians(-42.0), terrain),
        ("ANIMAL_Bird", A.bird, (0.40, -5.45), math.radians(150.0), terrain),
    ]
    for name, fn, (x, y), rz, ter in specs:
        obj = fn(M, coll, name)
        z = surface_h(ter, x, y)
        obj.location = (x, y, max(z, 0.02) - 0.01)
        obj.rotation_euler = (0.0, 0.0, rz)
        if name == "ANIMAL_Capybara":
            obj.scale = (1.12, 1.12, 1.12)
        elif name == "ANIMAL_Turtle":
            obj.scale = (1.18, 1.18, 1.18)
    gull_tpl = A.seagull(M, coll, "ANIMAL_Seagull_1")
    gull_tpl.location = (-6.10, -0.20, 7.10)
    gull_tpl.rotation_euler = (0.0, 0.0, math.radians(20.0))
    gull_tpl.scale = (1.0, 1.0, 1.0)
    linked_copy(gull_tpl, "ANIMAL_Seagull_2", coll, (-7.15, 1.35, 7.95),
                rz=math.radians(-25.0), scale=0.82)
    linked_copy(gull_tpl, "ANIMAL_Seagull_3", coll, (-4.95, 1.05, 8.45),
                rz=math.radians(60.0), scale=0.66)
    return coll


def build_characters(M, C, terrain):
    coll = C["13_CHARACTERS"]
    beach = A.human(M, coll, "CHAR_BeachVisitor", variant="beach")
    x, y = 1.05, -3.55
    beach.location = (x, y, surface_h(terrain, x, y) - 0.01)
    beach.rotation_euler = (0.0, 0.0, math.radians(-50.0))
    # fisherman standing on the pier
    ang = PIER_ANGLE
    lx, ly = 2.95, 0.18
    fx = PIER_ROOT[0] + lx * math.cos(ang) - ly * math.sin(ang)
    fy = PIER_ROOT[1] + lx * math.sin(ang) + ly * math.cos(ang)
    fish = A.human(M, coll, "CHAR_Fisherman", variant="fisher")
    fish.location = (fx, fy, 0.56)
    fish.rotation_euler = (0.0, 0.0, ang)
    return beach, fish


def build_details(M, C, terrain):
    coll = C["14_DETAILS"]
    # stepping stones from the cottage down to the beach
    stones = [(-3.45, -1.15), (-3.05, -1.70), (-2.55, -2.25), (-2.05, -2.75),
              (-1.45, -3.25), (-0.85, -3.70)]
    for k, (x, y) in enumerate(stones):
        z = surface_h(terrain, x, y)
        A.ico("DETAIL_PathStone_%d" % (k + 1), (x, y, z + 0.035),
              (0.32, 0.27, 0.055), M["rock_light"] if k % 2 else M["sand_wet"],
              coll, subdiv=1, rot=(0.0, 0.0, k * 0.8), seed=701 + k)
    # starfish, shells and coconuts
    for name, x, y, rz, sd in (("DETAIL_Starfish", 2.35, -5.35, 0.5, 801),
                                ("DETAIL_Starfish_2", -2.10, -5.15, -1.1, 802)):
        obj = A.starfish(M, coll, name)
        obj.location = (x, y, surface_h(terrain, x, y) + 0.03)
        obj.rotation_euler = (0.0, 0.0, rz)
    shell_tpl = A.shell(M, coll, "DETAIL_Shell_A", mat=M["ivory"])
    shell_tpl.location = (-1.20, -4.95, surface_h(terrain, -1.20, -4.95) + 0.03)
    shell_tpl.rotation_euler = (0.0, 0.0, 0.7)
    linked_copy(shell_tpl, "DETAIL_Shell_B", coll,
                (2.95, -4.30, surface_h(terrain, 2.95, -4.30) + 0.03),
                rz=-0.5)
    linked_copy(shell_tpl, "DETAIL_Shell_C", coll,
                (0.35, -5.85, surface_h(terrain, 0.35, -5.85) + 0.03),
                rz=1.6)
    for k, (x, y) in enumerate(((-3.05, -1.65), (-5.65, -0.75), (4.35, -3.95))):
        z = surface_h(terrain, x, y)
        A.coconut(M, coll, "DETAIL_Coconut_%d" % (k + 1)).location = (x, y, z + 0.02)


def build_terrain_rocks(M, C, terrain):
    coll = C["01_TERRAIN"]
    big = [
        ("ROCK_WestCliff", -6.35, -3.05, 1.25, True, 11),
        ("ROCK_WestFoam", -7.05, -2.05, 0.85, True, 12),
        ("ROCK_SouthWest", -4.85, -5.35, 1.10, False, 13),
        ("ROCK_Foreground", -2.55, -6.55, 0.80, False, 14),
        ("ROCK_SouthEast", 2.05, -6.10, 0.70, False, 15),
        ("ROCK_East", 5.15, -3.95, 0.85, False, 16),
        ("ROCK_EastWater", 6.85, -1.65, 0.85, True, 17),
        ("ROCK_Inlet", 5.20, 0.25, 0.72, True, 18),
        ("ROCK_NorthShore", 2.35, 4.95, 0.85, True, 19),
        ("ROCK_NorthWest", -3.25, 4.75, 0.95, True, 20),
        ("ROCK_IsletSouth", 6.75, 0.15, 0.80, True, 21),
        ("ROCK_IsletEast", 9.35, 1.35, 1.15, True, 22),
        ("ROCK_IsletBack", 8.75, 4.50, 1.05, True, 23),
        ("ROCK_InletMouth", 6.55, -2.15, 0.70, True, 24),
        ("ROCK_InletWest", 5.45, -2.85, 0.55, True, 25),
        ("ROCK_Offshore_SE", 7.90, -6.20, 0.75, True, 26),
        ("ROCK_Offshore_S", 4.40, -6.90, 0.60, True, 27),
        ("ROCK_Offshore_W", -7.20, -5.30, 0.80, True, 28),
        ("ROCK_LagoonRim_W", 0.00, -2.90, 0.55, True, 29),
        ("ROCK_LagoonRim_B", 2.30, -3.20, 0.50, True, 30),
        ("ROCK_LagoonRim_E", 3.30, -2.55, 0.44, True, 31),
        ("ROCK_CoveNorth", 4.55, 3.05, 0.60, True, 32),
        ("ROCK_CoveNorth2", 5.15, 2.45, 0.48, True, 33),
    ]
    for name, x, y, size, submerged, sd in big:
        shore_rock(M, coll, terrain, name, x, y, size, seed=sd,
                   submerged=submerged, foam=True)
    add_waterfall_rocks(M, coll)


def build_lighthouse(M, C, terrain):
    coll = C["06_LIGHTHOUSE"]
    x, y = ISLET_CENTRE
    z = ISLET_TOP_Z
    obj = A.lighthouse(M, coll, "LIGHTHOUSE_Main")
    obj.location = (x, y, z)
    obj.rotation_euler = (0.0, 0.0, math.radians(-73.0))
    # stone landing slab at the bridge end
    lang = BRIDGE_ANGLE
    lx = BRIDGE_CENTRE[0] + 1.36 * math.cos(lang)
    ly = BRIDGE_CENTRE[1] + 1.36 * math.sin(lang)
    slab_z = islet_height(lx, ly) - 0.06
    A.box("LIGHTHOUSE_LandingSlab", (0.95, 1.30, 0.14), (lx, ly, slab_z),
          M["rock_light"], coll, rot=(0.0, 0.0, lang), bevel=0.02)
    # stone stairs spiralling up the front face of the islet
    rail_pts = []
    for k in range(9):
        t = k / 8.0
        a = math.radians(200.0 + 100.0 * t)
        r = 1.95 - 0.58 * t
        sx = x + r * math.cos(a)
        sy = y + r * math.sin(a)
        top = 1.22 + 0.095 * k
        A.box("LIGHTHOUSE_Step_%d" % (k + 1), (0.38, 0.72, 0.26),
              (sx, sy, top - 0.13), M["wood_light"], coll,
              rot=(0.0, 0.0, a + math.pi * 0.5), bevel=0.012)
        rx, ry = x + (r + 0.30) * math.cos(a), y + (r + 0.30) * math.sin(a)
        A.cyl("LIGHTHOUSE_StairPost_%d" % (k + 1), (rx, ry, top - 0.10),
              (rx, ry, top + 0.34), 0.028, 0.024, M["wood_dark"], coll, 5)
        rail_pts.append((rx, ry, top + 0.32))
    for k in range(len(rail_pts) - 1):
        A.cyl("LIGHTHOUSE_StairRail_%d" % (k + 1), rail_pts[k], rail_pts[k + 1],
              0.028, 0.028, M["wood_dark"], coll, 5)
    return obj


def build_bridge(M, C, terrain):
    coll = C["09_BRIDGE"]
    obj = A.bridge(M, coll, "BRIDGE_WoodenArch", length=2.6, width=1.20)
    obj.location = (BRIDGE_CENTRE[0], BRIDGE_CENTRE[1], BRIDGE_Z)
    obj.rotation_euler = (0.0, 0.0, BRIDGE_ANGLE)
    ang = BRIDGE_ANGLE
    axis = (math.cos(ang), math.sin(ang))
    A.rock(M, coll, "BRIDGE_StoneAbutment", (3.55, 0.72, 0.30),
           (0.62, 0.72, 0.68), seed=41, subdiv=2, jitter=0.14)
    # steps down to the main island
    for k in range(4):
        t = -1.30 - 0.26 * k
        x = BRIDGE_CENTRE[0] + axis[0] * t
        y = BRIDGE_CENTRE[1] + axis[1] * t
        top = BRIDGE_Z + 0.43 - 0.20 * (k + 1)
        A.box("BRIDGE_Step_%d" % (k + 1), (0.34, 1.12, 0.16),
              (x, y, top - 0.08), M["wood_light"], coll,
              rot=(0.0, 0.0, ang), bevel=0.012)
    return obj


# ---------------------------------------------------------------- presentation
def setup_world(M):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("WORLD_TropicalSky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    sky = M["ocean_light"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value
    bg.inputs["Color"].default_value = (sky[0] * 0.85, sky[1] * 0.95, sky[2] * 1.0, 1.0)
    bg.inputs["Strength"].default_value = 0.80
    return world


def add_sun(coll):
    data = bpy.data.lights.new("LIGHT_Sun", type="SUN")
    data.energy = 3.2
    data.angle = math.radians(10.0)
    data.color = (1.0, 0.975, 0.93)
    obj = bpy.data.objects.new("LIGHT_Sun", data)
    coll.objects.link(obj)
    obj.location = (0.0, 0.0, 16.0)
    obj.rotation_euler = (math.radians(29.0), 0.0, math.radians(-38.0))
    if hasattr(data, "use_shadow"):
        data.use_shadow = True
    return obj


def add_area(coll, name, loc, energy, size, color=(1.0, 1.0, 1.0)):
    data = bpy.data.lights.new(name, type="AREA")
    data.energy = energy
    data.size = size
    data.shape = "SQUARE"
    data.color = color
    obj = bpy.data.objects.new(name, data)
    coll.objects.link(obj)
    obj.location = loc
    direction = Vector((0.0, 0.0, 1.0)) - Vector(loc)
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if hasattr(data, "use_shadow"):
        data.use_shadow = True
    return obj


def setup_lights(C):
    coll = C["00_SCENE_SETUP"]
    add_sun(coll)
    add_area(coll, "LIGHT_Fill", (10.0, -11.0, 10.0), 320.0, 12.0,
             color=(0.82, 0.94, 1.0))
    add_area(coll, "LIGHT_Rim", (-9.0, 7.0, 8.0), 120.0, 9.0,
             color=(0.88, 0.97, 1.0))


def setup_camera(C):
    scene = bpy.context.scene
    coll = C["00_SCENE_SETUP"]
    target = Vector(CAM_TARGET)
    loc = target + Vector(CAM_OFFSET)
    cam_data = bpy.data.cameras.new("CAM_Diorama")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = CAM_ORTHO
    cam_data.clip_start = 0.1
    cam_data.clip_end = 200.0
    cam = bpy.data.objects.new("CAM_Diorama", cam_data)
    coll.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    empty = bpy.data.objects.new("CAM_Target", None)
    empty.empty_display_size = 0.6
    empty.location = target
    coll.objects.link(empty)
    return cam


def setup_render(scene, mode):
    scene.render.engine = "BLENDER_EEVEE"
    res = 1600 if mode == "final" else 960
    samples = 128 if mode == "final" else (64 if mode == "preview" else 20)
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 20
    ee = scene.eevee
    for attr, val in (("taa_render_samples", samples), ("use_raytracing", True),
                      ("use_shadows", True), ("use_fast_gi", True)):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass
    if hasattr(ee, "ray_tracing_options"):
        rto = ee.ray_tracing_options
        for attr, val in (("use_denoise", True), ("resolution_scale", "1")):
            if hasattr(rto, attr):
                try:
                    setattr(rto, attr, val)
                except Exception:
                    pass
    vs = scene.view_settings
    try:
        vs.view_transform = "Standard"
    except Exception:
        try:
            vs.view_transform = "AgX"
        except Exception:
            pass
    try:
        vs.look = "None"
    except Exception:
        pass
    vs.exposure = 0.0
    vs.gamma = 1.0
    print("COLOR|view=%s|look=%s|exposure=%.2f"
          % (vs.view_transform, vs.look, vs.exposure), flush=True)
    file_map = {"blockout": "blockout_preview.png",
                "preview": "preview_render.png",
                "final": "final_render.png"}
    scene.render.filepath = str(RENDERS / file_map.get(mode, "preview_render.png"))


def clay_pass(objects, clay):
    saved = {}
    for obj in objects:
        if obj.type != "MESH":
            continue
        me = obj.data
        if me.name in saved:
            continue
        saved[me.name] = [m for m in me.materials]
        me.materials.clear()
        me.materials.append(clay)
    return saved


def restore_pass(saved):
    for me_name, mats in saved.items():
        me = bpy.data.meshes.get(me_name)
        if not me:
            continue
        me.materials.clear()
        for m in mats:
            me.materials.append(m)


def add_reference(C):
    coll = C["15_REFERENCE"]
    img_path = ROOT / "documentation" / "reference.png"
    if img_path.exists():
        img = bpy.data.images.load(str(img_path), check_existing=True)
        img.colorspace_settings.name = "sRGB"
        w, h = 8.0, 8.0 * img.size[1] / max(1, img.size[0])
        verts = [(-w / 2, -h / 2, 0.0), (w / 2, -h / 2, 0.0),
                 (w / 2, h / 2, 0.0), (-w / 2, h / 2, 0.0)]
        mesh = bpy.data.meshes.new("REF_Plate")
        mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
        mesh.update()
        obj = bpy.data.objects.new("REF_OriginalArtwork", mesh)
        coll.objects.link(obj)
        mat = bpy.data.materials.new("MAT_REFERENCE")
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        emit = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
        nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
        mesh.materials.append(mat)
        obj.location = (0.0, 0.0, -28.0)
        obj.hide_render = True
        obj.display_type = "WIRE"
    else:
        empty = bpy.data.objects.new("REF_OriginalArtwork_Missing", None)
        coll.objects.link(empty)
    txt = bpy.data.texts.new("SCENE_NOTES")
    txt.write("TROPICO — Mini Tropical Island\n"
              "Procedural low-poly diorama, Blender 5.2.3 LTS / EEVEE.\n"
              "Camera: orthographic 3/4, 42 degrees down.\n"
              "Run scripts/validate_scene.py for the asset checklist.\n")


# ---------------------------------------------------------------- stats
def scene_stats():
    dg = bpy.context.evaluated_depsgraph_get()
    tris = 0
    verts = 0
    meshes = set()
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        ev = obj.evaluated_get(dg)
        me = ev.to_mesh()
        verts += len(me.vertices)
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        ev.to_mesh_clear()
        meshes.add(obj.data.name)
    print("STATS|objects=%d|meshes=%d|verts=%d|tris=%d|materials=%d"
          % (len(bpy.context.scene.objects), len(meshes), verts, tris,
             len(bpy.data.materials)), flush=True)
    for coll in COLLECTIONS:
        c = bpy.data.collections.get(coll)
        print("COLL|%s|%d" % (coll, len(c.objects) if c else -1), flush=True)


# ---------------------------------------------------------------- main
def build_all(mode):
    reset_scene()
    scene = bpy.context.scene
    scene.name = "TROPICO_Mini_Island"
    M = create_materials()
    C = make_collections()

    terrain = make_terrain(M, C["01_TERRAIN"])
    islet = make_islet(M, C["01_TERRAIN"])
    C["_islet"] = islet

    build_environment(M, C, terrain)
    build_terrain_rocks(M, C, terrain)
    build_cottage(M, C, terrain)
    build_lighthouse(M, C, terrain)
    build_bridge(M, C, terrain)
    build_pier(M, C, terrain)
    build_boat(M, C, terrain)
    build_vegetation(M, C, terrain)
    build_beach_props(M, C, terrain)
    build_props(M, C, terrain)
    build_animals(M, C, terrain, islet)
    build_characters(M, C, terrain)
    build_details(M, C, terrain)
    add_reference(C)

    setup_world(M)
    setup_lights(C)
    setup_camera(C)
    setup_render(scene, mode)

    scene["title"] = "TROPICO — Mini Tropical Island"
    scene["art_direction"] = "Premium low-poly tropical diorama, flat shaded, bright daylight"
    scene["render_engine_note"] = "EEVEE, orthographic 3/4 camera, 42 degree tilt"
    scene.render.filepath = str(RENDERS / {"blockout": "blockout_preview.png",
                                           "preview": "preview_render.png",
                                           "final": "final_render.png"}.get(mode, "preview_render.png"))

    RENDERS.mkdir(parents=True, exist_ok=True)
    PROJECT.mkdir(parents=True, exist_ok=True)
    bpy.context.view_layer.update()
    return M, C, scene


def main():
    mode = get_args()
    M, C, scene = build_all(mode)
    objs = list(scene.objects)
    if mode == "blockout":
        clay = bpy.data.materials.new("MAT_BLOCKOUT_CLAY")
        clay.use_nodes = True
        bsdf = next(n for n in clay.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.55, 0.53, 0.50, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.9
        saved = clay_pass([o for o in objs
                           if o not in set(C["02_WATER"].objects)
                           and o not in set(C["03_FX"].objects)], clay)
        scene_stats()
        bpy.ops.render.render(write_still=True)
        restore_pass(saved)
        print("RENDER_DONE|blockout", flush=True)
        return
    scene_stats()
    if mode in ("preview", "final"):
        bpy.ops.render.render(write_still=True)
        print("RENDER_DONE|" + mode, flush=True)
    filepath = PROJECT / "tropico_mini_island.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(filepath))
    print("SAVE_DONE|" + str(filepath), flush=True)


if __name__ == "__main__":
    main()
