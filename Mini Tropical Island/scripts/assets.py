"""TROPICO — low-poly asset builders.

All builders work in local space with the base at Z=0 and the front facing -Y.
Parts are joined into a single object per asset (with materials preserved) so the
final scene stays lightweight and easy to instance.
"""

import bpy
import bmesh
import math
import random
from mathutils import Vector

TAU = math.pi * 2.0


# ------------------------------------------------------------------ primitives
def new_obj(name, verts, faces, mats, coll, mat_idx=None, smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate(verbose=False)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    if mats:
        for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
            mesh.materials.append(m)
    if mat_idx:
        for p, idx in zip(mesh.polygons, mat_idx):
            p.material_index = min(idx, max(0, len(mesh.materials) - 1))
    for p in mesh.polygons:
        p.use_smooth = smooth
    return obj


def box(name, size, loc, mat, coll, rot=(0.0, 0.0, 0.0), bevel=0.0):
    sx, sy, sz = (abs(v) * 0.5 for v in size)
    verts = [
        (-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
        (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz),
    ]
    faces = [
        (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
        (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
    ]
    obj = new_obj(name, verts, faces, mat, coll)
    obj.location = loc
    obj.rotation_euler = rot
    if bevel > 0.0:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        mod.limit_method = "ANGLE"
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
        except Exception:
            pass
        obj.select_set(False)
    return obj


def recalc_normals(obj):
    """Make closed low-poly shells shade outward consistently."""
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def rock(M, coll, name, loc, scale, seed=1, subdiv=2, jitter=0.18,
         mats=None, rot=None):
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    for v in bm.verts:
        f = 1.0 + rng.uniform(-jitter, jitter)
        v.co.x *= f
        v.co.y *= f
        v.co.z *= 1.0 + rng.uniform(-jitter * 0.6, jitter * 0.6)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    mats = mats or [M["rock"], M["rock_light"], M["rock_dark"], M["rock_warm"]]
    for m in mats:
        mesh.materials.append(m)
    for p in mesh.polygons:
        p.use_smooth = False
        p.material_index = rng.randrange(len(mats))
    obj.location = loc
    obj.scale = scale
    if rot is None:
        obj.rotation_euler = (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15),
                              rng.uniform(0.0, TAU))
    else:
        obj.rotation_euler = rot
    return obj


def ico(name, loc, scale, mat, coll, subdiv=1, rot=(0.0, 0.0, 0.0), seed=1, jitter=0.0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    if jitter > 0.0:
        rng = random.Random(seed)
        for v in bm.verts:
            f = 1.0 + rng.uniform(-jitter, jitter)
            v.co.x *= f
            v.co.y *= f
            v.co.z *= f * 0.82
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    mesh.materials.append(mat)
    obj.location = loc
    obj.scale = scale
    obj.rotation_euler = rot
    for p in mesh.polygons:
        p.use_smooth = False
    return obj


def cyl(name, p1, p2, r1, r2, mat, coll, segments=8, cap=True):
    p1 = Vector(p1)
    p2 = Vector(p2)
    d = p2 - p1
    length = d.length
    if length < 1e-6:
        return None
    verts = []
    for i in range(segments):
        a = TAU * i / segments
        verts.append((math.cos(a) * r1, math.sin(a) * r1, 0.0))
    for i in range(segments):
        a = TAU * i / segments
        verts.append((math.cos(a) * r2, math.sin(a) * r2, length))
    faces = []
    for i in range(segments):
        j = (i + 1) % segments
        faces.append((i, j, segments + j, segments + i))
    if cap:
        faces.append(tuple(range(segments - 1, -1, -1)))
        faces.append(tuple(range(segments, segments * 2)))
    obj = new_obj(name, verts, faces, mat, coll)
    obj.location = p1
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Vector((0.0, 0.0, 1.0)).rotation_difference(d.normalized())
    return obj


def ring_obj(name, center, r_in, r_out, thickness, mat, coll, segments=12, z=0.0):
    cx, cy = center
    verts = []
    for zz in (z, z + thickness):
        for r in (r_in, r_out):
            for i in range(segments):
                a = TAU * i / segments
                verts.append((cx + math.cos(a) * r, cy + math.sin(a) * r, zz))
    faces = []
    n = segments
    for i in range(n):
        j = (i + 1) % n
        # top
        faces.append((i, j, n + j, n + i))
        # bottom
        faces.append((2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j))
        # outer
        faces.append((n + i, n + j, 3 * n + j, 3 * n + i))
        # inner
        faces.append((2 * n + i, 2 * n + j, j, i))
    return new_obj(name, verts, faces, mat, coll)


def join_parts(parts, name, coll):
    anchor = new_obj(name + "_anchor", [], [], None, coll)
    bpy.ops.object.select_all(action="DESELECT")
    anchor.select_set(True)
    for p in parts:
        if p is not None and p.name in bpy.data.objects:
            p.select_set(True)
    bpy.context.view_layer.objects.active = anchor
    bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    obj.data.name = name + "_mesh"
    return obj


# ------------------------------------------------------------------ vegetation
def frond_obj(name, length, width, arch, droop, mat, coll, segs=9):
    verts = []
    faces = []
    for i in range(segs):
        t = i / segs
        x = length * t
        w = max(0.015, width * (math.sin(math.pi * t) ** 0.55) * (1.0 - 0.12 * t))
        serr = 1.0 if i % 2 == 0 else 0.70
        zc = arch * math.sin(math.pi * t) - droop * (t ** 2)
        verts += [(x, -w * serr, zc), (x, 0.0, zc + 0.035 * (1.0 - t)), (x, w * serr, zc)]
    zt = arch * math.sin(math.pi) - droop
    tip = len(verts)
    verts.append((length, 0.0, zt))
    for i in range(segs - 1):
        a = 3 * i
        b = 3 * (i + 1)
        faces.append((a, b, b + 1, a + 1))
        faces.append((a + 1, b + 1, b + 2, a + 2))
    a = 3 * (segs - 1)
    faces.append((a, tip, a + 1))
    faces.append((a + 1, tip, a + 2))
    return new_obj(name, verts, faces, mat, coll)


def palm(M, coll, name, height=5.0, lean=0.9, lean_angle=0.0, seed=1):
    rng = random.Random(seed)
    parts = []
    n = 5
    pts = []
    for i in range(n + 1):
        t = i / n
        x = lean * (t ** 1.7) * math.cos(lean_angle)
        y = lean * (t ** 1.7) * math.sin(lean_angle)
        pts.append(Vector((x, y, height * t)))
    for i in range(n):
        r0 = 0.19 * (1.0 - 0.45 * (i / n)) + 0.035
        r1 = 0.19 * (1.0 - 0.45 * ((i + 1) / n)) + 0.035
        parts.append(cyl(name + "_seg", pts[i], pts[i + 1], r0, r1, M["trunk"], coll, 7))
        if i > 0:
            p = pts[i]
            d = (pts[i + 1] - pts[i]).normalized()
            parts.append(cyl(name + "_collar", p - d * 0.05, p + d * 0.05,
                             r0 * 1.20, r0 * 1.20, M["trunk_light"], coll, 7))
    top = pts[-1]
    for k in range(7):
        ang = TAU * k / 7.0 + rng.uniform(-0.14, 0.14)
        L = rng.uniform(1.55, 2.15)
        W = rng.uniform(0.24, 0.32)
        arch = rng.uniform(0.18, 0.34)
        droop = rng.uniform(0.28, 0.55)
        mi = [M["palm"], M["palm_light"], M["palm_dark"]][k % 3]
        fr = frond_obj(name + "_frond", L, W, arch, droop, mi, coll)
        fr.location = top + Vector((0.06 * math.cos(ang), 0.06 * math.sin(ang), 0.02))
        tilt = math.radians(rng.uniform(-8.0, 42.0))
        fr.rotation_euler = (math.radians(rng.uniform(-5.0, 5.0)), tilt, ang)
        parts.append(fr)
    for k in range(3):
        a = TAU * k / 3.0 + 0.5
        parts.append(ico(name + "_coconut", top + Vector((0.13 * math.cos(a), 0.13 * math.sin(a), -0.08)),
                          (0.11, 0.11, 0.11), M["trunk"], coll, subdiv=1, seed=seed + k))
    return join_parts(parts, name, coll)


def bush(M, coll, name, radius=0.55, seed=1, mats=None):
    rng = random.Random(seed)
    mats = mats or [M["leaf"], M["leaf_light"], M["leaf_dark"]]
    parts = []
    count = rng.randint(4, 6)
    for i in range(count):
        a = TAU * i / count + rng.uniform(-0.3, 0.3)
        r = radius * rng.uniform(0.25, 0.55)
        s = radius * rng.uniform(0.45, 0.8)
        parts.append(ico(name + "_blob",
                         (math.cos(a) * r, math.sin(a) * r, radius * 0.45 + rng.uniform(0.0, 0.18)),
                         (s, s * rng.uniform(0.8, 1.15), s * 0.9),
                         mats[i % len(mats)], coll, subdiv=1, seed=seed * 10 + i))
    return join_parts(parts, name, coll)


def flower_cluster(M, coll, name, seed=1, count=4, height=0.42, colors=None):
    rng = random.Random(seed)
    colors = colors or [M["flower_pink"], M["flower_red"], M["flower_yellow"]]
    parts = []
    for i in range(count):
        x = rng.uniform(-0.24, 0.24)
        y = rng.uniform(-0.18, 0.18)
        h = height * rng.uniform(0.7, 1.15)
        parts.append(cyl(name + "_stem", (x, y, 0.0), (x, y, h), 0.015, 0.012,
                         M["leaf_dark"], coll, 4))
        cx, cy, cz = x, y, h
        mat = colors[i % len(colors)]
        for k in range(5):
            a = TAU * k / 5.0
            parts.append(ico(name + "_petal",
                             (cx + 0.055 * math.cos(a), cy + 0.055 * math.sin(a), cz),
                             (0.055, 0.035, 0.018), mat, coll, subdiv=1,
                             rot=(0.0, 0.0, a), seed=seed + i * 7 + k))
        parts.append(ico(name + "_heart", (cx, cy, cz + 0.015),
                         (0.028, 0.028, 0.022), M["flower_yellow"], coll, subdiv=1, seed=seed + i))
        parts.append(ico(name + "_leaf", (x + 0.08, y - 0.03, h * 0.45),
                         (0.09, 0.05, 0.02), M["leaf"], coll, subdiv=1, seed=seed + i * 13))
    return join_parts(parts, name, coll)


def grass_clump(M, coll, name, seed=1, blades=6, height=0.35):
    rng = random.Random(seed)
    parts = []
    for i in range(blades):
        a = rng.uniform(0.0, TAU)
        h = height * rng.uniform(0.6, 1.25)
        w = rng.uniform(0.03, 0.055)
        lean = rng.uniform(0.08, 0.28)
        dx, dy = math.cos(a) * lean, math.sin(a) * lean
        verts = [(-w, 0.0, 0.0), (w, 0.0, 0.0), (dx, dy, h)]
        mat = [M["leaf"], M["leaf_light"], M["leaf_dark"]][i % 3]
        parts.append(new_obj(name + "_blade", verts, [(0, 1, 2)], mat, coll))
    return join_parts(parts, name, coll)


def monstera(M, coll, name, seed=1):
    rng = random.Random(seed)
    parts = []
    for i in range(5):
        a = TAU * i / 5.0 + rng.uniform(-0.3, 0.3)
        h = rng.uniform(0.4, 0.95)
        r = rng.uniform(0.18, 0.34)
        bx, by = 0.11 * math.cos(a), 0.11 * math.sin(a)
        tx, ty = bx + r * math.cos(a), by + r * math.sin(a)
        parts.append(cyl(name + "_stem", (bx, by, 0.0), (tx, ty, h), 0.022, 0.015,
                         M["leaf_dark"], coll, 4))
        # lobed monstera leaf, built in local XY then rotated flat-ish
        L, W = rng.uniform(0.34, 0.5), rng.uniform(0.24, 0.34)
        outline = [
            (0.0, L), (W * 0.55, L * 0.62), (W * 0.32, L * 0.48), (W * 0.9, L * 0.34),
            (W * 0.46, L * 0.2), (W, L * 0.02), (W * 0.42, -L * 0.12), (W * 0.16, -L * 0.3),
            (0.0, -L * 0.42), (-W * 0.16, -L * 0.3), (-W * 0.42, -L * 0.12),
            (-W, L * 0.02), (-W * 0.46, L * 0.2), (-W * 0.9, L * 0.34),
            (-W * 0.32, L * 0.48), (-W * 0.55, L * 0.62),
        ]
        verts = [(x, y, 0.0) for x, y in outline]
        center = len(verts)
        verts.append((0.0, 0.0, 0.02))
        faces = [(center, (i + 1) % len(outline), i) for i in range(len(outline))]
        leaf = new_obj(name + "_leaf", verts, faces, M["leaf"] if i % 2 else M["leaf_light"], coll)
        leaf.location = (tx, ty, h)
        leaf.rotation_euler = (math.radians(rng.uniform(8.0, 26.0)), 0.0,
                               a + math.radians(rng.uniform(-25.0, 25.0)))
        parts.append(leaf)
    return join_parts(parts, name, coll)


def shore_plant(M, coll, name, seed=1):
    rng = random.Random(seed)
    parts = []
    for i in range(6):
        a = TAU * i / 6.0 + rng.uniform(-0.2, 0.2)
        h = rng.uniform(0.35, 0.62)
        verts = [(-0.05, 0.0, 0.0), (0.05, 0.0, 0.0),
                 (math.cos(a) * h * 0.55, math.sin(a) * h * 0.55, h)]
        parts.append(new_obj(name + "_blade", verts, [(0, 1, 2)],
                             [M["leaf_dark"], M["leaf"], M["palm_dark"]][i % 3], coll))
    return join_parts(parts, name, coll)


# ------------------------------------------------------------------ cottage
def cottage(M, coll, name="Cottage"):
    parts = []
    # stone foundation
    parts.append(box(name + "_foundation", (3.3, 2.7, 0.30), (0.0, 0.0, 0.15),
                     M["rock_light"], coll, bevel=0.04))
    # timber body
    parts.append(box(name + "_walls", (3.0, 2.4, 1.70), (0.0, 0.0, 1.10),
                     M["wood"], coll, bevel=0.025))
    for x in (-1.46, 1.46):
        for y in (-1.16, 1.16):
            parts.append(box(name + "_corner", (0.14, 0.14, 1.72), (x, y, 1.10),
                             M["wood_dark"], coll, bevel=0.015))
    # horizontal timber trims
    for z in (0.45, 1.02, 1.62):
        parts.append(box(name + "_trim_front", (3.02, 0.05, 0.075), (0.0, -1.215, z),
                         M["wood_light"], coll))
        parts.append(box(name + "_trim_right", (0.05, 2.36, 0.075), (1.515, 0.0, z),
                         M["wood_light"], coll))
    # gable walls
    def gable(name_, y0, y1):
        verts = [(-1.5, y0, 1.95), (1.5, y0, 1.95), (0.0, y0, 2.95),
                 (-1.5, y1, 1.95), (1.5, y1, 1.95), (0.0, y1, 2.95)]
        faces = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
        return new_obj(name_, verts, faces, M["wood"], coll)
    parts.append(gable(name + "_gable_front", -1.2, -1.10))
    parts.append(gable(name + "_gable_back", 1.10, 1.2))

    # roof slabs
    def roof_slab(name_, sign):
        x_eave = -1.78 if sign < 0 else 1.78
        z_eave = 1.82
        verts = [
            (x_eave, -1.64, z_eave), (0.0, -1.64, 2.95), (0.0, 1.64, 2.95), (x_eave, 1.64, z_eave),
            (x_eave, -1.64, z_eave - 0.10), (0.0, -1.64, 2.85), (0.0, 1.64, 2.85), (x_eave, 1.64, z_eave - 0.10),
        ]
        faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2),
                 (0, 4, 5, 1), (3, 2, 6, 7)]
        return new_obj(name_, verts, faces, M["roof_blue"], coll)
    parts.append(roof_slab(name + "_roof_L", -1))
    parts.append(roof_slab(name + "_roof_R", 1))
    # ridge cap and eaves
    parts.append(box(name + "_ridge", (0.14, 3.36, 0.10), (0.0, 0.0, 2.97),
                     M["roof_blue_dark"], coll, bevel=0.02))
    for x in (-1.76, 1.76):
        parts.append(box(name + "_eave", (0.10, 3.32, 0.10), (x, 0.0, 1.82),
                         M["roof_blue_dark"], coll))
    # chimney
    parts.append(box(name + "_chimney", (0.36, 0.36, 0.9), (0.95, 0.55, 3.05),
                     M["rock_light"], coll, bevel=0.025))
    parts.append(box(name + "_chimney_cap", (0.46, 0.46, 0.10), (0.95, 0.55, 3.52),
                     M["rock_dark"], coll, bevel=0.02))
    # door
    parts.append(box(name + "_door_frame", (0.78, 0.09, 1.36), (-0.42, -1.235, 0.95),
                     M["ivory"], coll, bevel=0.02))
    parts.append(box(name + "_door", (0.64, 0.06, 1.20), (-0.42, -1.285, 0.93),
                     M["wood_dark"], coll, bevel=0.015))
    parts.append(box(name + "_door_plank", (0.03, 0.015, 1.14), (-0.50, -1.32, 0.93),
                     M["wood"], coll))
    parts.append(ico(name + "_knob", (-0.18, -1.33, 0.93), (0.045, 0.02, 0.045),
                     M["flower_yellow"], coll, subdiv=1, seed=3))
    # front window + shutters + window box
    parts.append(box(name + "_winF_frame", (0.92, 0.08, 0.82), (0.66, -1.235, 1.32),
                     M["ivory"], coll, bevel=0.02))
    parts.append(box(name + "_winF_glass", (0.76, 0.04, 0.66), (0.66, -1.285, 1.32),
                     M["glass"], coll))
    parts.append(box(name + "_winF_mullV", (0.045, 0.02, 0.66), (0.66, -1.305, 1.32),
                     M["ivory"], coll))
    parts.append(box(name + "_winF_mullH", (0.76, 0.02, 0.045), (0.66, -1.305, 1.32),
                     M["ivory"], coll))
    for x in (0.12, 1.20):
        parts.append(box(name + "_shutter", (0.16, 0.05, 0.80), (x, -1.25, 1.32),
                         M["wood_dark"], coll, bevel=0.01))
    parts.append(box(name + "_window_box", (0.95, 0.18, 0.16), (0.66, -1.32, 0.86),
                     M["wood_light"], coll, bevel=0.012))
    for k in range(4):
        parts.append(ico(name + "_win_flower", (0.33 + k * 0.22, -1.33, 0.98),
                         (0.07, 0.06, 0.06),
                         [M["flower_red"], M["flower_pink"], M["flower_yellow"]][k % 3],
                         coll, subdiv=1, seed=10 + k))
    # side window
    parts.append(box(name + "_winS_frame", (0.08, 0.92, 0.80), (1.54, 0.05, 1.30),
                     M["ivory"], coll, bevel=0.02))
    parts.append(box(name + "_winS_glass", (0.04, 0.76, 0.64), (1.59, 0.05, 1.30),
                     M["glass"], coll))
    parts.append(box(name + "_winS_mullV", (0.02, 0.045, 0.64), (1.615, 0.05, 1.30),
                     M["ivory"], coll))
    parts.append(box(name + "_winS_mullH", (0.02, 0.76, 0.045), (1.615, 0.05, 1.30),
                     M["ivory"], coll))
    # attic window in the front gable
    parts.append(box(name + "_attic_frame", (0.56, 0.08, 0.52), (0.0, -1.16, 2.40),
                     M["ivory"], coll, bevel=0.015))
    parts.append(box(name + "_attic_glass", (0.44, 0.03, 0.40), (0.0, -1.21, 2.40),
                     M["glass"], coll))
    parts.append(box(name + "_attic_mull", (0.035, 0.02, 0.40), (0.0, -1.23, 2.40),
                     M["ivory"], coll))
    # porch deck and railing
    parts.append(box(name + "_porch", (3.1, 1.0, 0.14), (0.0, -1.72, 0.34),
                     M["wood_light"], coll, bevel=0.02))
    for x in (-1.40, 1.40):
        parts.append(box(name + "_porch_post", (0.10, 0.10, 1.55), (x, -2.14, 1.15),
                         M["wood_dark"], coll, bevel=0.012))
    for x0, x1 in ((-1.45, -0.85), (0.08, 1.45)):
        mid = (x0 + x1) * 0.5
        length = abs(x1 - x0)
        for z in (0.86, 0.55):
            parts.append(box(name + "_rail", (length, 0.07, 0.06), (mid, -2.18, z),
                             M["wood_dark"], coll))
        n = max(2, int(length / 0.28))
        for i in range(n):
            x = x0 + (i + 0.5) * length / n
            parts.append(box(name + "_baluster", (0.05, 0.05, 0.30), (x, -2.18, 0.70),
                             M["wood_dark"], coll))
    # steps
    for i, (d, z) in enumerate(((2.42, 0.22), (2.65, 0.10))):
        parts.append(box(name + "_step", (1.0, 0.34, 0.12), (-0.42, -d, z),
                         M["wood_light"], coll, bevel=0.015))
    # striped awning above the front window
    for i in range(6):
        x = 0.22 + i * 0.175
        mat = M["lighthouse_red"] if i % 2 == 0 else M["ivory"]
        parts.append(box(name + "_awning", (0.18, 0.66, 0.045), (x, -1.55, 1.80),
                         mat, coll, rot=(math.radians(22.0), 0.0, 0.0)))
        parts.append(box(name + "_valance", (0.18, 0.03, 0.13), (x, -1.865, 1.69),
                         mat, coll, rot=(math.radians(22.0), 0.0, 0.0)))
    parts.append(box(name + "_awning_bar", (1.12, 0.05, 0.05), (0.66, -1.88, 1.68),
                     M["wood_dark"], coll))
    # small plaque above the door
    parts.append(box(name + "_plaque", (0.5, 0.04, 0.22), (-0.42, -1.27, 1.72),
                     M["teal"], coll, bevel=0.01))
    parts.append(box(name + "_plaque_wave", (0.30, 0.015, 0.045), (-0.42, -1.295, 1.72),
                     M["ivory"], coll))
    obj = join_parts(parts, name, coll)
    recalc_normals(obj)
    return obj


# ------------------------------------------------------------------ lighthouse
def lighthouse(M, coll, name="Lighthouse"):
    parts = []
    parts.append(cyl(name + "_base", (0, 0, 0.0), (0, 0, 0.32), 0.88, 0.82,
                     M["rock_light"], coll, 10))
    parts.append(cyl(name + "_base_trim", (0, 0, 0.32), (0, 0, 0.40), 0.80, 0.74,
                     M["ivory"], coll, 10))
    bands = [
        (0.40, 1.22, 0.72, 0.65, "white"),
        (1.22, 1.98, 0.65, 0.59, "lighthouse_red"),
        (1.98, 2.74, 0.59, 0.53, "white"),
        (2.74, 3.50, 0.53, 0.48, "lighthouse_red"),
        (3.50, 4.18, 0.48, 0.44, "white"),
    ]
    for i, (z0, z1, r0, r1, key) in enumerate(bands):
        parts.append(cyl(name + "_band", (0, 0, z0), (0, 0, z1), r0, r1, M[key], coll, 10))
        parts.append(ring_obj(name + "_band_edge", (0, 0), r1 * 0.97, r1 * 1.03,
                              0.035, M["ivory"] if key == "lighthouse_red" else M["rock_light"],
                              coll, 10, z=z1 - 0.035))
    # door
    parts.append(box(name + "_door_frame", (0.46, 0.12, 0.86), (0.0, -0.66, 0.83),
                     M["ivory"], coll, bevel=0.02))
    parts.append(box(name + "_door", (0.32, 0.08, 0.72), (0.0, -0.72, 0.80),
                     M["teal"], coll, bevel=0.015))
    parts.append(box(name + "_door_step", (0.62, 0.30, 0.10), (0.0, -0.86, 0.40),
                     M["rock_light"], coll))
    # tower windows (kept flush with the tapering tower)
    for z, wr in ((2.20, 0.565), (3.10, 0.505)):
        parts.append(box(name + "_win_frame", (0.20, 0.02, 0.34),
                         (0.0, -(wr + 0.005), z), M["ivory"], coll, bevel=0.006))
        parts.append(box(name + "_win_glass", (0.13, 0.02, 0.26),
                         (0.0, -(wr + 0.022), z), M["glass"], coll))
    # balcony
    parts.append(ring_obj(name + "_balcony", (0, 0), 0.30, 0.66, 0.08, M["ivory"], coll, 12, z=4.18))
    for i in range(12):
        a = TAU * i / 12.0
        x, y = 0.585 * math.cos(a), 0.585 * math.sin(a)
        parts.append(cyl(name + "_rail_post", (x, y, 4.26), (x, y, 4.62), 0.023, 0.023,
                         M["ivory"], coll, 5))
    parts.append(ring_obj(name + "_rail_top", (0, 0), 0.555, 0.615, 0.04, M["ivory"], coll, 12, z=4.58))
    # lantern room
    parts.append(cyl(name + "_lantern_floor", (0, 0, 4.20), (0, 0, 4.28), 0.40, 0.40,
                     M["ivory"], coll, 10))
    parts.append(cyl(name + "_lantern_glass", (0, 0, 4.28), (0, 0, 4.82), 0.34, 0.34,
                     M["lantern"], coll, 8, cap=False))
    for i in range(8):
        a = TAU * i / 8.0
        x, y = 0.345 * math.cos(a), 0.345 * math.sin(a)
        parts.append(cyl(name + "_mullion", (x, y, 4.28), (x, y, 4.82), 0.022, 0.022,
                         M["ivory"], coll, 4))
    parts.append(cyl(name + "_lantern_top", (0, 0, 4.82), (0, 0, 4.90), 0.40, 0.40,
                     M["ivory"], coll, 10))
    # roof + finial
    parts.append(cyl(name + "_roof", (0, 0, 4.90), (0, 0, 5.38), 0.49, 0.03,
                     M["lighthouse_red"], coll, 10))
    parts.append(cyl(name + "_roof_ring", (0, 0, 4.90), (0, 0, 4.96), 0.50, 0.50,
                     M["lighthouse_red_dark"], coll, 10))
    parts.append(ico(name + "_finial", (0, 0, 5.44), (0.07, 0.07, 0.07),
                     M["lighthouse_red_dark"], coll, subdiv=1, seed=7))
    parts.append(cyl(name + "_spike", (0, 0, 5.48), (0, 0, 5.68), 0.015, 0.005,
                     M["metal"], coll, 4))
    # little weather vane arrow
    parts.append(box(name + "_vane_h", (0.34, 0.02, 0.025), (0.0, 0.0, 5.62), M["metal"], coll))
    parts.append(box(name + "_vane_v", (0.02, 0.02, 0.18), (0.0, 0.0, 5.55), M["metal"], coll))
    # fence around the plateau, opening at the front (-Y)
    posts = []
    for i in range(14):
        a = TAU * i / 14.0
        if math.sin(a) < -0.72:
            continue
        x, y = 1.38 * math.cos(a), 1.38 * math.sin(a)
        parts.append(cyl(name + "_fence_post", (x, y, 0.0), (x, y, 0.66), 0.035, 0.030,
                         M["wood_dark"], coll, 5))
        posts.append((x, y, a))
    for k in range(len(posts)):
        x0, y0, a0 = posts[k]
        # connect only to the next post if they are neighbours on the circle
        nxt = None
        for x1, y1, a1 in posts:
            if x1 == x0 and y1 == y0:
                continue
            da = (a1 - a0) % TAU
            if da < (TAU / 14.0) * 1.5:
                nxt = (x1, y1)
                break
        if not nxt:
            continue
        for z in (0.30, 0.58):
            p1 = Vector((x0, y0, z))
            p2 = Vector((nxt[0], nxt[1], z))
            parts.append(cyl(name + "_fence_rail", p1, p2, 0.025, 0.025,
                             M["wood_dark"], coll, 4))
    obj = join_parts(parts, name, coll)
    recalc_normals(obj)
    return obj


# ------------------------------------------------------------------ pier + boat
def crate(M, coll, name, size=0.42):
    parts = []
    s = size
    parts.append(box(name + "_body", (s, s, s), (0, 0, s * 0.5), M["wood"], coll, bevel=0.02))
    for x in (-s * 0.46, s * 0.46):
        for y in (-s * 0.46, s * 0.46):
            parts.append(box(name + "_post", (0.05, 0.05, s * 0.98), (x, y, s * 0.5),
                             M["wood_dark"], coll))
    for z in (s * 0.18, s * 0.82):
        parts.append(box(name + "_band_x", (s * 1.02, s * 1.02, 0.045), (0, 0, z),
                         M["wood_dark"], coll))
    # X brace on the front face
    for sign in (-1, 1):
        parts.append(box(name + "_brace", (s * 1.15, 0.03, 0.045), (0, -s * 0.505, s * 0.5),
                         M["wood_light"], coll, rot=(0, math.radians(38.0 * sign), 0)))
    return join_parts(parts, name, coll)


def pier(M, coll, name="Pier"):
    parts = []
    length = 4.7
    width = 1.55
    # main deck planks
    x = 0.12
    idx = 0
    while x < length:
        mat = [M["wood"], M["wood_light"], M["wood_pale"]][idx % 3]
        parts.append(box(name + "_plank", (0.25, width, 0.09), (x, 0.0, 0.0),
                         mat, coll, bevel=0.008))
        x += 0.285
        idx += 1
    # end platform
    px = length + 0.65
    for i in range(5):
        parts.append(box(name + "_platform", (0.25, 2.15, 0.09),
                         (length + 0.12 + i * 0.275, 0.0, 0.0),
                         [M["wood"], M["wood_light"]][i % 2], coll, bevel=0.008))
    # support posts and cross beams
    for x in (0.45, 1.45, 2.45, 3.45, 4.35, length + 1.15):
        for y in (-0.64, 0.64):
            parts.append(cyl(name + "_post", (x, y, -0.85), (x, y, 0.0), 0.075, 0.070,
                             M["wood_dark"], coll, 6))
        parts.append(box(name + "_beam", (0.14, 1.75, 0.12), (x, 0.0, -0.10),
                         M["wood_dark"], coll))
    # railings on both sides (open near the platform)
    for y in (-0.80, 0.80):
        for x in (0.45, 1.45, 2.45, 3.45):
            parts.append(cyl(name + "_rail_post", (x, y, 0.0), (x, y, 0.78), 0.050, 0.045,
                             M["wood_dark"], coll, 6))
        for x0, x1 in ((0.45, 1.45), (1.45, 2.45), (2.45, 3.45)):
            parts.append(cyl(name + "_rail_top", (x0, y, 0.75), (x1, y, 0.75), 0.045, 0.045,
                             M["wood"], coll, 6))
            parts.append(cyl(name + "_rail_mid", (x0, y, 0.40), (x1, y, 0.40), 0.030, 0.030,
                             M["wood"], coll, 5))
    # corner posts and rails on the end platform
    for x in (length + 0.05, length + 1.30):
        for y in (-1.02, 1.02):
            parts.append(cyl(name + "_endpost", (x, y, 0.0), (x, y, 0.82), 0.06, 0.05,
                             M["wood_dark"], coll, 6))
    for y in (-1.02, 1.02):
        parts.append(box(name + "_endrail", (1.40, 0.06, 0.08), (length + 0.68, y, 0.78),
                         M["wood"], coll))
        parts.append(box(name + "_endrail2", (1.40, 0.05, 0.05), (length + 0.68, y, 0.42),
                         M["wood"], coll))
    # mooring bollards
    for y in (-1.20, 1.20):
        parts.append(cyl(name + "_bollard", (length + 0.9, y, 0.0), (length + 0.9, y, 0.30),
                         0.09, 0.075, M["wood_dark"], coll, 8))
    # crates
    c1 = crate(M, coll, name + "_crate1", 0.42)
    c1.location = (length + 0.55, 0.30, 0.05)
    c1.rotation_euler = (0.0, 0.0, math.radians(12.0))
    parts.append(c1)
    c2 = crate(M, coll, name + "_crate2", 0.34)
    c2.location = (length + 0.95, -0.28, 0.05)
    c2.rotation_euler = (0.0, 0.0, math.radians(-18.0))
    parts.append(c2)
    # coiled rope
    for r in (0.16, 0.11):
        parts.append(ring_obj(name + "_rope", (length + 0.15, -0.85), r, r + 0.035, 0.045,
                              M["wood_pale"], coll, 10, z=0.05))
    # lantern post at the root
    parts.append(cyl(name + "_lamp_post", (0.12, 0.92, 0.0), (0.12, 0.92, 1.45),
                     0.055, 0.045, M["wood_dark"], coll, 6))
    parts.append(box(name + "_lamp_arm", (0.38, 0.05, 0.05), (0.28, 0.92, 1.43),
                     M["wood_dark"], coll))
    parts.append(box(name + "_lamp_frame", (0.24, 0.24, 0.32), (0.45, 0.92, 1.24),
                     M["metal"], coll, bevel=0.015))
    parts.append(box(name + "_lamp_glass", (0.18, 0.18, 0.26), (0.45, 0.92, 1.24),
                     M["lantern"], coll))
    parts.append(cyl(name + "_lamp_cap", (0.45, 0.92, 1.40), (0.45, 0.92, 1.51),
                     0.19, 0.03, M["lighthouse_red"], coll, 6))
    obj = join_parts(parts, name, coll)
    recalc_normals(obj)
    return obj


def boat(M, coll, name="Sailboat"):
    parts = []
    sections = [
        (-1.25, 0.52, 0.40, 0.04, -0.10),
        (-0.85, 0.60, 0.43, -0.02, -0.15),
        (-0.25, 0.62, 0.45, -0.10, -0.20),
        (0.35, 0.54, 0.47, -0.04, -0.14),
        (0.90, 0.38, 0.51, 0.10, -0.02),
        (1.30, 0.14, 0.56, 0.25, 0.08),
    ]
    verts = []
    idx = []
    for (x, w, deck, keel, chine_z) in sections:
        base = len(verts)
        verts += [(x, -w, deck), (x, w, deck),
                  (x, -w * 0.86, chine_z), (x, w * 0.86, chine_z),
                  (x, 0.0, keel)]
        idx.append(base)
    faces = []
    white_mat = []
    # Build panels between consecutive sections; material 0 = hull white, 1 = blue bottom
    for i in range(len(sections) - 1):
        a = idx[i]
        b = idx[i + 1]
        # deck-to-chine sides
        faces.append((a, b, b + 2, a + 2)); white_mat.append(0)  # left white
        faces.append((a + 1, a + 3, b + 3, b + 1)); white_mat.append(0)  # right white
        # chine-to-keel bottom
        faces.append((a + 2, b + 2, b + 4, a + 4)); white_mat.append(1)
        faces.append((a + 3, a + 4, b + 4, b + 3)); white_mat.append(1)
        # deck (wood)
        faces.append((a, a + 1, b + 1, b)); white_mat.append(2)
    # transom / bow caps
    a = idx[0]
    faces.append((a, a + 2, a + 4, a + 3, a + 1)); white_mat.append(1)
    b = idx[-1]
    faces.append((b, b + 1, b + 3, b + 4, b + 2)); white_mat.append(1)
    obj = new_obj(name + "_hull", verts, faces,
                  [M["hull_white"], M["sail_blue"], M["wood_light"]], coll, mat_idx=white_mat)
    recalc_normals(obj)
    parts.append(obj)
    # inner floor
    parts.append(box(name + "_floor", (1.55, 0.62, 0.05), (-0.35, 0.0, 0.30),
                     M["wood_light"], coll))
    # gunwale strips
    for y in (-0.62, 0.62):
        parts.append(box(name + "_gunwale", (2.2, 0.07, 0.07), (-0.25, y * 0.86, 0.47),
                         M["wood"], coll))
    # bench
    parts.append(box(name + "_bench", (0.16, 0.78, 0.08), (-0.55, 0.0, 0.40),
                     M["wood"], coll))
    # mast + boom
    parts.append(cyl(name + "_mast", (0.12, 0.0, 0.35), (0.12, 0.0, 2.75),
                     0.055, 0.038, M["wood_dark"], coll, 6))
    parts.append(cyl(name + "_boom", (0.10, 0.0, 1.20), (-1.05, 0.0, 1.12),
                     0.035, 0.028, M["wood_dark"], coll, 5))
    # main sail (thin prism), white upper + blue lower accent
    sail_verts = [
        (0.10, -0.02, 2.68), (-1.02, -0.02, 0.72), (-1.02, -0.02, 1.35),
        (0.10, 0.02, 2.68), (-1.02, 0.02, 0.72), (-1.02, 0.02, 1.35),
    ]
    sail_faces = [(0, 1, 2), (5, 4, 3),
                  (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    parts.append(new_obj(name + "_sail", sail_verts, sail_faces, M["sail"], coll))
    blue_verts = [
        (-1.02, -0.025, 0.72), (-0.50, -0.025, 0.70), (-1.02, -0.025, 1.10),
        (-1.02, 0.025, 0.72), (-0.50, 0.025, 0.70), (-1.02, 0.025, 1.10),
    ]
    blue_faces = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    parts.append(new_obj(name + "_sail_blue", blue_verts, blue_faces, M["sail_blue"], coll))
    # rigging
    for p2 in ((1.22, 0.0, 0.50), (-1.18, 0.0, 0.45), (0.0, 0.0, 2.55)):
        parts.append(cyl(name + "_rig", (0.12, 0.0, 2.63), p2, 0.012, 0.010,
                         M["metal"], coll, 4))
    # flag
    flag_verts = [(0.10, 0.0, 2.95), (0.52, 0.0, 2.82), (0.10, 0.0, 2.70),
                  (0.10, 0.02, 2.95), (0.52, 0.02, 2.82), (0.10, 0.02, 2.70)]
    parts.append(new_obj(name + "_flag", flag_verts,
                         [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)],
                         M["lighthouse_red"], coll))
    # rudder
    parts.append(box(name + "_rudder", (0.06, 0.30, 0.45), (-1.30, 0.0, 0.18),
                     M["wood_dark"], coll, rot=(0.0, math.radians(-8.0), 0.0)))
    # fenders
    # fenders
    for i, y in enumerate((-0.63, 0.63)):
        parts.append(ico(name + "_fender", (-0.30, y * 0.92, 0.30), (0.10, 0.07, 0.16),
                         M["sail_blue"] if i == 0 else M["hull_white"], coll, subdiv=1, seed=21 + i))
    obj = join_parts(parts, name, coll)
    recalc_normals(obj)
    return obj


# ------------------------------------------------------------------ bridge
def bridge(M, coll, name="Bridge", length=3.4, width=1.25):
    parts = []
    n = 13
    for i in range(n):
        t = (i + 0.5) / n
        x = (t - 0.5) * length
        z = 0.34 + 0.58 * math.cos(math.pi * (t - 0.5) * 0.9)
        slope = -0.58 * math.pi * 0.9 / length * math.sin(math.pi * (t - 0.5) * 0.9)
        parts.append(box(name + "_plank", (length / n * 0.92, width, 0.08), (x, 0.0, z),
                         [M["wood"], M["wood_light"]][i % 2], coll,
                         rot=(0.0, -math.atan(slope), 0.0)))
    # railings
    for y in (-width * 0.46, width * 0.46):
        tops = []
        for i in range(n + 1):
            t = i / n
            x = (t - 0.5) * length
            z = 0.34 + 0.58 * math.cos(math.pi * (t - 0.5) * 0.9)
            if i in (0, 3, 6, 9, 12):
                parts.append(cyl(name + "_rpost", (x, y, z), (x, y, z + 0.62),
                                 0.045, 0.040, M["wood_dark"], coll, 5))
            tops.append((x, y, z + 0.60))
        for i in range(len(tops) - 1):
            parts.append(cyl(name + "_rail", tops[i], tops[i + 1], 0.035, 0.035,
                             M["wood"], coll, 5))
    # support posts
    for x in (-length * 0.42, 0.0, length * 0.42):
        for y in (-0.45, 0.45):
            parts.append(cyl(name + "_support", (x, y, -0.65), (x, y, 0.45),
                             0.06, 0.055, M["wood_dark"], coll, 5))
    # small steps at both ends
    for sx in (-length * 0.5 - 0.16, length * 0.5 + 0.16):
        parts.append(box(name + "_step", (0.32, width * 0.9, 0.12), (sx, 0.0, 0.25),
                         M["wood_light"], coll))
    obj = join_parts(parts, name, coll)
    recalc_normals(obj)
    return obj


# ------------------------------------------------------------------ beach props
def umbrella(M, coll, name="BeachUmbrella"):
    parts = []
    parts.append(cyl(name + "_pole", (0, 0, 0.0), (0, 0, 2.0), 0.045, 0.040,
                     M["wood"], coll, 6))
    parts.append(cyl(name + "_base", (0, 0, 0.0), (0, 0, 0.12), 0.30, 0.24,
                     M["rock_dark"], coll, 8))
    n = 8
    for i in range(n):
        a0 = TAU * i / n
        a1 = TAU * (i + 1) / n
        r = 1.28
        verts = [(0.0, 0.0, 2.10), (r * math.cos(a0), r * math.sin(a0), 1.80),
                 (r * math.cos(a1), r * math.sin(a1), 1.80)]
        mat = M["lighthouse_red"] if i % 2 == 0 else M["ivory"]
        parts.append(new_obj(name + "_panel", verts, [(0, 1, 2)], mat, coll))
        # scalloped rim tab
        mid = (a0 + a1) * 0.5
        parts.append(ico(name + "_rim", (r * math.cos(mid), r * math.sin(mid), 1.775),
                         (0.14, 0.09, 0.035), mat, coll, subdiv=1,
                         rot=(0, 0, mid), seed=40 + i))
    parts.append(ico(name + "_cap", (0, 0, 2.14), (0.08, 0.08, 0.10),
                     M["lighthouse_red"], coll, subdiv=1, seed=5))
    parts.append(cyl(name + "_tip", (0, 0, 2.20), (0, 0, 2.30), 0.025, 0.01,
                     M["metal"], coll, 4))
    return join_parts(parts, name, coll)


def lounger(M, coll, name="Lounger"):
    parts = []
    # frame side rails
    for x in (-0.30, 0.30):
        parts.append(box(name + "_side", (0.06, 1.52, 0.07), (x, 0.0, 0.34),
                         M["wood_light"], coll))
    for x in (-0.30, 0.30):
        for y in (-0.58, 0.58):
            parts.append(box(name + "_leg", (0.06, 0.06, 0.30), (x, y, 0.15),
                             M["wood_light"], coll))
    # seat slats
    for i in range(6):
        y = -0.60 + i * 0.20
        parts.append(box(name + "_seat", (0.60, 0.16, 0.06), (0.0, y, 0.39),
                         M["sail_blue"] if i % 2 == 0 else M["ivory"], coll))
    # angled backrest
    for i in range(4):
        z = 0.50 + i * 0.16
        y = 0.62 + i * 0.055
        parts.append(box(name + "_back", (0.60, 0.15, 0.06), (0.0, y, z),
                         M["sail_blue"] if i % 2 == 0 else M["ivory"], coll,
                         rot=(math.radians(-24.0), 0.0, 0.0)))
    for x in (-0.30, 0.30):
        parts.append(box(name + "_back_rail", (0.05, 0.05, 0.72), (x, 0.70, 0.74),
                         M["wood_light"], coll, rot=(math.radians(-24.0), 0.0, 0.0)))
    obj = join_parts(parts, name, coll)
    recalc_normals(obj)
    return obj


def surfboard(M, coll, name="Surfboard"):
    # outline in XY, extruded in Z
    pts = [(0.0, 1.02), (0.10, 0.92), (0.24, 0.55), (0.28, 0.10),
           (0.25, -0.40), (0.16, -0.82), (0.06, -1.02), (-0.06, -1.02),
           (-0.16, -0.82), (-0.25, -0.40), (-0.28, 0.10), (-0.24, 0.55),
           (-0.10, 0.92)]
    verts = [(x, y, 0.0) for x, y in pts] + [(x, y, 0.07) for x, y in pts]
    n = len(pts)
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    parts = [new_obj(name + "_board", verts, faces, M["hull_white"], coll)]
    # coral stripe down the centre
    parts.append(box(name + "_stripe", (0.09, 1.55, 0.012), (0.0, 0.06, 0.078),
                     M["coral"], coll))
    # fin
    parts.append(box(name + "_fin", (0.035, 0.30, 0.22), (0.0, -0.72, -0.08),
                     M["sail_blue"], coll, rot=(math.radians(12.0), 0.0, 0.0)))
    obj = join_parts(parts, name, coll)
    recalc_normals(obj)
    return obj


def signpost(M, coll, name="Signpost"):
    parts = []
    parts.append(cyl(name + "_post", (0, 0, 0.0), (0, 0, 1.78), 0.075, 0.065,
                     M["wood_dark"], coll, 6))
    parts.append(ico(name + "_cap", (0, 0, 1.80), (0.10, 0.10, 0.07),
                     M["wood_light"], coll, subdiv=1, seed=9))

    def arrow(name_, z, direction):
        L = 0.92
        verts = [(0, -0.035, 0), (L, -0.035, 0), (L + 0.14, -0.035, 0.13),
                 (L, -0.035, 0.26), (0, -0.035, 0.26),
                 (0, 0.035, 0), (L, 0.035, 0), (L + 0.14, 0.035, 0.13),
                 (L, 0.035, 0.26), (0, 0.035, 0.26)]
        faces = [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5),
                 (0, 4, 9, 5), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4)]
        obj = new_obj(name_, verts, faces, M["wood_light"], coll)
        obj.location = (0, 0, z)
        obj.rotation_euler = (0, 0, 0 if direction > 0 else math.pi)
        return obj
    parts.append(arrow(name + "_arrow1", 1.32, 1))
    parts.append(arrow(name + "_arrow2", 1.58, -1))
    # painted white marks on both boards
    for z, direction in ((1.38, 1), (1.52, -1)):
        xx = 0.22 if direction > 0 else -0.52
        parts.append(box(name + "_paint", (0.28, 0.02, 0.055), (xx, -0.05, z),
                         M["ivory"], coll))
    obj = join_parts(parts, name, coll)
    recalc_normals(obj)
    return obj


def lantern(M, coll, name="Lantern"):
    parts = []
    parts.append(cyl(name + "_post", (0, 0, 0.0), (0, 0, 1.55), 0.06, 0.05,
                     M["wood_dark"], coll, 6))
    parts.append(box(name + "_arm", (0.42, 0.06, 0.06), (0.18, 0, 1.52),
                     M["wood_dark"], coll))
    parts.append(cyl(name + "_chain", (0.36, 0, 1.49), (0.36, 0, 1.38), 0.012, 0.012,
                     M["metal"], coll, 4))
    parts.append(box(name + "_frame", (0.26, 0.26, 0.34), (0.36, 0, 1.19),
                     M["metal"], coll, bevel=0.015))
    parts.append(box(name + "_glass", (0.19, 0.19, 0.27), (0.36, 0, 1.19),
                     M["lantern"], coll))
    parts.append(cyl(name + "_cap", (0.36, 0, 1.36), (0.36, 0, 1.48), 0.21, 0.035,
                     M["lighthouse_red"], coll, 6))
    return join_parts(parts, name, coll)


def fishing_net(M, coll, name="FishingNet"):
    parts = []
    w, h = 0.95, 0.68
    # frame
    for p1, p2 in (((-w / 2, 0, 0), (w / 2, 0, 0)),
                   ((w / 2, 0, 0), (w / 2, 0, h)),
                   ((w / 2, 0, h), (-w / 2, 0, h)),
                   ((-w / 2, 0, h), (-w / 2, 0, 0))):
        parts.append(cyl(name + "_frame", p1, p2, 0.022, 0.022, M["wood_dark"], coll, 4))
    for i in range(1, 5):
        x = -w / 2 + w * i / 5
        parts.append(cyl(name + "_net", (x, 0.01, 0.0), (x, 0.01, h), 0.007, 0.007,
                         M["wood_pale"], coll, 3))
    for j in range(1, 4):
        z = h * j / 4
        parts.append(cyl(name + "_net", (-w / 2, 0.01, z), (w / 2, 0.01, z), 0.007, 0.007,
                         M["wood_pale"], coll, 3))
    return join_parts(parts, name, coll)


def coconut(M, coll, name="Coconut"):
    parts = [ico(name + "_nut", (0, 0, 0.14), (0.16, 0.16, 0.15), M["capybara_dark"],
                 coll, subdiv=1, seed=31)]
    for i in range(3):
        a = TAU * i / 3.0
        parts.append(ico(name + "_eye", (0.05 * math.cos(a), 0.05 * math.sin(a), 0.26),
                         (0.022, 0.022, 0.012), M["eye"], coll, subdiv=1, seed=41 + i))
    return join_parts(parts, name, coll)


def starfish(M, coll, name="Starfish"):
    n = 5
    pts = []
    for i in range(n * 2):
        a = math.pi / 2.0 + TAU * i / (n * 2)
        r = 0.34 if i % 2 == 0 else 0.13
        pts.append((r * math.cos(a), r * math.sin(a)))
    verts = [(x, y, 0.0) for x, y in pts] + [(x, y, 0.06) for x, y in pts]
    m = len(pts)
    faces = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))]
    for i in range(m):
        j = (i + 1) % m
        faces.append((i, j, m + j, m + i))
    obj = new_obj(name, verts, faces, M["crab"], coll)
    recalc_normals(obj)
    return obj


def shell(M, coll, name="Shell", mat=None):
    mat = mat or M["ivory"]
    # fan shape
    pts = [(0, 0)]
    for i in range(7):
        a = math.radians(20 + i * 20)
        pts.append((0.20 * math.cos(a), 0.20 * math.sin(a)))
    verts = [(x, y, 0.0) for x, y in pts] + [(x, y, 0.035) for x, y in pts]
    n = len(pts)
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    body = new_obj(name + "_body", verts, faces, mat, coll)
    recalc_normals(body)
    parts = [body]
    for i in range(3):
        a = math.radians(38 + i * 32)
        p1 = (0.03 * math.cos(a), 0.03 * math.sin(a), 0.04)
        p2 = (0.19 * math.cos(a), 0.19 * math.sin(a), 0.04)
        parts.append(cyl(name + "_rib", p1, p2, 0.012, 0.006, M["sand_wet"], coll, 3))
    return join_parts(parts, name, coll)


def sandcastle(M, coll, name="Sandcastle"):
    parts = []
    parts.append(cyl(name + "_base", (0, 0, 0.0), (0, 0, 0.28), 0.38, 0.34,
                     M["sand"], coll, 8))
    parts.append(cyl(name + "_mid", (0, 0, 0.28), (0, 0, 0.52), 0.24, 0.20,
                     M["sand_light"], coll, 8))
    for i in range(4):
        a = TAU * i / 4.0 + 0.4
        parts.append(cyl(name + "_tower", (0.29 * math.cos(a), 0.29 * math.sin(a), 0.0),
                         (0.29 * math.cos(a), 0.29 * math.sin(a), 0.34), 0.09, 0.08,
                         M["sand_light"], coll, 6))
        parts.append(cyl(name + "_cone", (0.29 * math.cos(a), 0.29 * math.sin(a), 0.34),
                         (0.29 * math.cos(a), 0.29 * math.sin(a), 0.48), 0.10, 0.01,
                         M["sand"], coll, 6))
    parts.append(cyl(name + "_spire", (0, 0, 0.52), (0, 0, 0.72), 0.05, 0.03,
                     M["sand_light"], coll, 6))
    parts.append(cyl(name + "_flagpole", (0, 0, 0.72), (0, 0, 0.92), 0.008, 0.006,
                     M["wood_dark"], coll, 4))
    fv = [(0, 0, 0.92), (0.16, 0, 0.86), (0, 0, 0.80), (0, 0.015, 0.92),
          (0.16, 0.015, 0.86), (0, 0.015, 0.80)]
    parts.append(new_obj(name + "_flag", fv,
                         [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)],
                         M["coral"], coll))
    obj = join_parts(parts, name, coll)
    recalc_normals(obj)
    return obj


# ------------------------------------------------------------------ animals
def capybara(M, coll, name="Capybara"):
    parts = []
    parts.append(ico(name + "_body", (0, 0, 0.36), (0.55, 0.34, 0.31),
                     M["capybara"], coll, subdiv=2, seed=2))
    parts.append(ico(name + "_head", (0.53, 0.0, 0.52), (0.26, 0.21, 0.23),
                     M["capybara"], coll, subdiv=2, seed=3))
    parts.append(ico(name + "_muzzle", (0.75, 0.0, 0.43), (0.16, 0.14, 0.12),
                     M["capybara_dark"], coll, subdiv=1, seed=4))
    for y in (-0.16, 0.16):
        parts.append(ico(name + "_ear", (0.46, y, 0.71), (0.07, 0.055, 0.08),
                         M["capybara_dark"], coll, subdiv=1, seed=5))
        parts.append(ico(name + "_eye", (0.64, y * 0.62, 0.58), (0.035, 0.028, 0.035),
                         M["eye"], coll, subdiv=1, seed=6))
    for x in (-0.28, 0.30):
        for y in (-0.19, 0.19):
            parts.append(cyl(name + "_leg", (x, y, 0.0), (x, y, 0.24), 0.075, 0.065,
                             M["capybara_dark"], coll, 5))
    parts.append(ico(name + "_tail", (-0.55, 0, 0.38), (0.06, 0.05, 0.06),
                     M["capybara_dark"], coll, subdiv=1, seed=7))
    obj = join_parts(parts, name, coll)
    recalc_normals(obj)
    return obj


def crab(M, coll, name="Crab"):
    parts = []
    parts.append(ico(name + "_body", (0, 0, 0.16), (0.25, 0.20, 0.11),
                     M["crab"], coll, subdiv=1, seed=12))
    for y in (-0.10, 0.10):
        parts.append(cyl(name + "_stalk", (0.13, y, 0.20), (0.18, y, 0.34), 0.018, 0.015,
                         M["crab"], coll, 4))
        parts.append(ico(name + "_eye", (0.19, y, 0.36), (0.045, 0.045, 0.045),
                         M["eye"], coll, subdiv=1, seed=13))
    for y in (-0.22, 0.22):
        parts.append(ico(name + "_claw", (0.24, y, 0.14), (0.13, 0.10, 0.09),
                         M["crab"], coll, subdiv=1, seed=14))
        parts.append(cyl(name + "_pincer", (0.33, y, 0.13), (0.43, y, 0.17), 0.045, 0.012,
                         M["crab"], coll, 4))
    for side in (-1, 1):
        for i in range(3):
            y = side * (0.19 + i * 0.07)
            parts.append(cyl(name + "_leg", (0.0, side * 0.12, 0.12),
                             (-0.18 - i * 0.045, y, 0.02), 0.022, 0.012,
                             M["crab"], coll, 4))
    obj = join_parts(parts, name, coll)
    recalc_normals(obj)
    return obj


def turtle(M, coll, name="Turtle"):
    parts = []
    parts.append(ico(name + "_shell", (0, 0, 0.26), (0.46, 0.56, 0.21),
                     M["turtle_shell"], coll, subdiv=2, seed=22))
    parts.append(ico(name + "_belly", (0, 0, 0.15), (0.40, 0.48, 0.10),
                     M["khaki"], coll, subdiv=1, seed=23))
    parts.append(ico(name + "_head", (0.56, 0, 0.24), (0.20, 0.16, 0.16),
                     M["turtle_skin"], coll, subdiv=2, seed=24))
    parts.append(cyl(name + "_neck", (0.36, 0, 0.23), (0.55, 0, 0.23), 0.10, 0.11,
                     M["turtle_skin"], coll, 6))
    for y in (-0.07, 0.07):
        parts.append(ico(name + "_eye", (0.69, y, 0.30), (0.025, 0.02, 0.025),
                         M["eye"], coll, subdiv=1, seed=25))
    for i, (x, y, ang) in enumerate(((-0.30, -0.40, -50), (-0.30, 0.40, 50),
                                     (0.30, -0.40, -130), (0.30, 0.40, 130))):
        parts.append(ico(name + "_flipper", (x, y, 0.14), (0.28, 0.12, 0.055),
                         M["turtle_skin"], coll, subdiv=1,
                         rot=(0, 0, math.radians(ang)), seed=26 + i))
    parts.append(ico(name + "_tail", (-0.48, 0, 0.22), (0.09, 0.06, 0.06),
                     M["turtle_skin"], coll, subdiv=1, seed=30))
    # shell plates
    for i, (x, y) in enumerate(((0.0, 0.0), (0.0, 0.27), (0.0, -0.27), (0.22, 0.14), (-0.22, 0.14))):
        parts.append(ico(name + "_plate", (x, y, 0.44), (0.13, 0.13, 0.025),
                         M["turtle_shell_light"], coll, subdiv=1, seed=31 + i))
    obj = join_parts(parts, name, coll)
    recalc_normals(obj)
    return obj


def bird(M, coll, name="Bird"):
    parts = []
    parts.append(ico(name + "_body", (0, 0, 0.17), (0.18, 0.12, 0.12),
                     M["bird"], coll, subdiv=2, seed=51))
    parts.append(ico(name + "_head", (0.15, 0, 0.30), (0.11, 0.09, 0.10),
                     M["bird"], coll, subdiv=1, seed=52))
    parts.append(cyl(name + "_beak", (0.24, 0, 0.30), (0.34, 0, 0.28), 0.035, 0.005,
                     M["beak"], coll, 4))
    for y in (-0.055, 0.055):
        parts.append(ico(name + "_eye", (0.23, y, 0.33), (0.018, 0.015, 0.018),
                         M["eye"], coll, subdiv=1, seed=53))
    for side in (-1, 1):
        parts.append(ico(name + "_wing", (-0.04, side * 0.12, 0.20),
                         (0.18, 0.06, 0.09), M["bird"], coll, subdiv=1,
                         rot=(math.radians(side * 18), 0, 0), seed=54 + side))
    parts.append(cyl(name + "_tail", (-0.16, 0, 0.16), (-0.36, 0, 0.12), 0.06, 0.015,
                     M["bird"], coll, 4))
    for y in (-0.055, 0.055):
        parts.append(cyl(name + "_leg", (0, y, 0.10), (0, y, 0.0), 0.014, 0.010,
                         M["beak"], coll, 4))
    return join_parts(parts, name, coll)


def seagull(M, coll, name="Seagull"):
    parts = []
    parts.append(ico(name + "_body", (0, 0, 0), (0.24, 0.10, 0.10),
                     M["bird"], coll, subdiv=2, seed=61))
    parts.append(ico(name + "_head", (0.20, 0, 0.05), (0.10, 0.08, 0.08),
                     M["bird"], coll, subdiv=1, seed=62))
    parts.append(cyl(name + "_beak", (0.28, 0, 0.05), (0.40, 0, 0.03), 0.025, 0.004,
                     M["beak"], coll, 4))
    # wings as broad low-poly planes with dihedral
    for side in (-1, 1):
        verts = [(0.03, side * 0.08, 0.02), (-0.12, side * 0.62, 0.16),
                 (-0.34, side * 0.70, 0.10), (-0.18, side * 0.10, -0.01)]
        faces = [(0, 1, 2, 3)] if side < 0 else [(3, 2, 1, 0)]
        parts.append(new_obj(name + "_wing", verts, faces, M["bird"], coll))
    parts.append(cyl(name + "_tail", (-0.20, 0, 0.0), (-0.44, 0, -0.02), 0.06, 0.02,
                     M["bird"], coll, 4))
    return join_parts(parts, name, coll)


# ------------------------------------------------------------------ humans
def human(M, coll, name, variant="beach"):
    parts = []
    if variant == "beach":
        shirt, shorts, hat = M["coral"], M["navy"], M["ivory"]
    else:
        shirt, shorts, hat = M["teal"], M["khaki"], M["wood_pale"]
    # legs
    for x in (-0.12, 0.12):
        parts.append(cyl(name + "_leg", (x, 0, 0.06), (x, 0, 0.52), 0.075, 0.06,
                         M["skin"], coll, 5))
        parts.append(box(name + "_foot", (0.15, 0.24, 0.08), (x, -0.05, 0.06),
                         M["eye"], coll, bevel=0.015))
        parts.append(cyl(name + "_short_leg", (x, 0, 0.50), (x, 0, 0.64), 0.11, 0.10,
                         shorts, coll, 5))
    # shorts / hips
    parts.append(box(name + "_shorts", (0.46, 0.28, 0.26), (0, 0, 0.68), shorts, coll, bevel=0.03))
    # torso
    parts.append(box(name + "_torso", (0.46, 0.28, 0.48), (0, 0, 1.02), shirt, coll, bevel=0.04))
    # collar
    parts.append(box(name + "_collar", (0.30, 0.30, 0.06), (0, 0, 1.24), M["ivory"], coll))
    for i in range(3):
        parts.append(ico(name + "_button", (0.0, -0.155, 1.10 - i * 0.09),
                         (0.018, 0.012, 0.018), M["ivory"], coll, subdiv=1, seed=70 + i))
    # arms
    if variant == "beach":
        # right arm raised in a wave
        parts.append(cyl(name + "_armR1", (0.26, 0, 1.18), (0.44, -0.02, 1.36), 0.065, 0.055,
                         M["skin"], coll, 5))
        parts.append(cyl(name + "_armR2", (0.44, -0.02, 1.36), (0.50, -0.02, 1.62), 0.055, 0.05,
                         M["skin"], coll, 5))
        parts.append(ico(name + "_handR", (0.50, -0.02, 1.65), (0.075, 0.06, 0.09),
                         M["skin"], coll, subdiv=1, seed=71))
        # left arm relaxed
        parts.append(cyl(name + "_armL1", (-0.26, 0, 1.18), (-0.34, -0.02, 0.98), 0.065, 0.055,
                         M["skin"], coll, 5))
        parts.append(cyl(name + "_armL2", (-0.34, -0.02, 0.98), (-0.38, -0.02, 0.80), 0.055, 0.05,
                         M["skin"], coll, 5))
        parts.append(ico(name + "_handL", (-0.38, -0.02, 0.77), (0.07, 0.06, 0.08),
                         M["skin"], coll, subdiv=1, seed=72))
    else:
        # both arms forward holding a fishing rod
        for side in (-1, 1):
            parts.append(cyl(name + "_arm", (side * 0.26, 0, 1.18),
                             (side * 0.22, -0.30, 1.02), 0.065, 0.055,
                             M["skin"], coll, 5))
            parts.append(ico(name + "_hand", (side * 0.20, -0.38, 1.02),
                             (0.07, 0.07, 0.075), M["skin"], coll, subdiv=1, seed=73 + side))
    # head + face
    parts.append(ico(name + "_head", (0, 0, 1.43), (0.22, 0.20, 0.24),
                     M["skin"], coll, subdiv=2, seed=74))
    for y in (-0.09, 0.09):
        parts.append(ico(name + "_eye", (0.16, y, 1.47), (0.025, 0.020, 0.025),
                         M["eye"], coll, subdiv=1, seed=75))
    # sunglasses for the beach character
    if variant == "beach":
        parts.append(box(name + "_glasses", (0.10, 0.26, 0.075), (0.18, 0, 1.47),
                         M["eye"], coll, bevel=0.01))
        parts.append(box(name + "_glasses_bridge", (0.06, 0.06, 0.025), (0.18, 0, 1.47),
                         M["eye"], coll))
    parts.append(ico(name + "_nose", (0.22, 0, 1.39), (0.045, 0.04, 0.05),
                     M["skin_dark"], coll, subdiv=1, seed=76))
    # hat
    parts.append(cyl(name + "_hat_brim", (0, 0, 1.62), (0, 0, 1.66), 0.31, 0.29,
                     hat, coll, 10))
    parts.append(cyl(name + "_hat_crown", (0, 0, 1.64), (0, 0, 1.80), 0.19, 0.15,
                     hat, coll, 8))
    parts.append(cyl(name + "_hat_band", (0, 0, 1.65), (0, 0, 1.70), 0.20, 0.195,
                     shorts, coll, 8))
    obj = join_parts(parts, name, coll)
    # fishing rod for the fisherman
    if variant == "fisher":
        rod_parts = []
        rod_parts.append(cyl(name + "_rod", (0.10, -0.38, 1.00), (1.55, -0.75, 2.10),
                             0.025, 0.008, M["wood_dark"], coll, 4))
        rod_parts.append(cyl(name + "_line", (1.55, -0.75, 2.10), (1.55, -0.95, 0.35),
                             0.006, 0.005, M["metal"], coll, 3))
        rod = join_parts(rod_parts, name + "_FishingRod", coll)
        rod.parent = obj
        rod.matrix_parent_inverse = obj.matrix_world.inverted()
    return obj


# ------------------------------------------------------------------ waterfall
def waterfall(M, coll, name="Waterfall", top=(1.25, 0.55, 2.75),
              bottom=(1.55, -1.0, 0.52), width=0.70, rows=9, cols=4):
    t = Vector(top)
    b = Vector(bottom)
    verts = []
    for r in range(rows + 1):
        f = r / rows
        center = t.lerp(b, f)
        center.y -= 0.14 * math.sin(math.pi * f)
        center.x += 0.10 * math.sin(math.pi * f * 1.2)
        w = width * (0.82 + 0.30 * math.sin(math.pi * f)) * (0.9 + 0.1 * math.sin(f * 9.0))
        for c in range(cols + 1):
            u = c / cols - 0.5
            verts.append((center.x + u * w, center.y + 0.035 * math.sin(f * 16.0 + c),
                          center.z - 0.035 * abs(u) * 2.0))
    faces = []
    for r in range(rows):
        for c in range(cols):
            a = r * (cols + 1) + c
            b2 = a + 1
            c2 = a + cols + 1
            d = c2 + 1
            faces.append((a, c2, d, b2))
    main = new_obj(name, verts, faces, M["waterfall"], coll)
    # bright foam ribbons
    foam = []
    for off in (-0.22, 0.18):
        fv = []
        for r in range(rows + 1):
            f = r / rows
            center = t.lerp(b, f)
            center.y -= 0.14 * math.sin(math.pi * f) + 0.045
            center.x += 0.10 * math.sin(math.pi * f * 1.2) + off * width
            fv.append((center.x, center.y, center.z))
        for r in range(rows):
            p0 = fv[r]
            p1 = fv[r + 1]
            foam.append(cyl(name + "_foam", p0, p1, 0.025, 0.018, M["foam"], coll, 3))
    return main, foam
