"""Helper library: mesh building, materials, shading, render setup.

Everything is built as real geometry in metres. No image textures anywhere.
"""
import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix

TAU = math.pi * 2.0
_MATS = {}
_TARGET = [None]


# --------------------------------------------------------------------------
# collections
# --------------------------------------------------------------------------
def collection(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def set_collection(name):
    _TARGET[0] = collection(name)


def _link(obj, col=None):
    target = col or _TARGET[0] or bpy.context.scene.collection
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    target.objects.link(obj)


# --------------------------------------------------------------------------
# materials
# --------------------------------------------------------------------------
def srgb(hexstr):
    h = hexstr.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))

    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (lin(r), lin(g), lin(b), 1.0)


def mat(name, color, rough=0.55, metal=0.0, spec=0.5, transmission=0.0,
        ior=1.45, emission=None, emission_strength=0.0, coat=0.0):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    col = srgb(color) if isinstance(color, str) else color

    def setv(key, val):
        sock = bsdf.inputs.get(key)
        if sock is not None:
            sock.default_value = val

    setv("Base Color", col)
    setv("Roughness", rough)
    setv("Metallic", metal)
    setv("IOR", ior)
    setv("Specular IOR Level", spec)
    setv("Transmission Weight", transmission)
    setv("Coat Weight", coat)
    if emission is not None:
        setv("Emission Color", srgb(emission) if isinstance(emission, str) else emission)
        setv("Emission Strength", emission_strength)
    m.diffuse_color = col
    m.roughness = rough
    _MATS[name] = m
    return m


# --------------------------------------------------------------------------
# shading
# --------------------------------------------------------------------------
def shade_smooth(obj, angle=35.0):
    """Smooth the mesh but keep hard edges above `angle` degrees."""
    for p in obj.data.polygons:
        p.use_smooth = True
    try:
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
        return
    except Exception:
        pass
    try:
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.shade_auto_smooth(angle=math.radians(angle))
    except Exception:
        pass


def bevel(obj, width, segments=2, angle=40.0, harden=True):
    b = obj.modifiers.new("Bevel", 'BEVEL')
    b.width = width
    b.segments = segments
    b.limit_method = 'ANGLE'
    b.angle_limit = math.radians(angle)
    b.harden_normals = harden
    b.miter_outer = 'MITER_ARC'
    return b


def subsurf(obj, levels=1):
    s = obj.modifiers.new("Subsurf", 'SUBSURF')
    s.levels = levels
    s.render_levels = levels
    return s


# --------------------------------------------------------------------------
# primitives
# --------------------------------------------------------------------------
def _finish(name, bm, loc, rot, mat_, col, smooth, smooth_angle):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.update()
    obj = bpy.data.objects.new(name, me)
    _link(obj, col)
    obj.location = loc
    if rot:
        obj.rotation_euler = rot
    if mat_ is not None:
        me.materials.append(mat_)
    if smooth:
        shade_smooth(obj, smooth_angle)
    return obj


def box(name, size, loc=(0, 0, 0), rot=(0, 0, 0), mat_=None, bev=0.0,
        seg=2, col=None, smooth=False, parent=None):
    sx, sy, sz = (s / 2.0 for s in size)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx * 2.0
        v.co.y *= sy * 2.0
        v.co.z *= sz * 2.0
    obj = _finish(name, bm, loc, rot, mat_, col, smooth, 35)
    if bev > 0:
        bevel(obj, bev, seg)
        shade_smooth(obj, 30)
    if parent is not None:
        obj.parent = parent
        obj.matrix_parent_inverse = parent.matrix_world.inverted()
    return obj


def cube_raw(name, verts, col=None, mat_=None):
    """Box from an explicit 8-corner list (BLF, BRF, ... order-agnostic)."""
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    bm.verts.ensure_lookup_table()
    for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
              (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        bm.faces.new([vs[i] for i in f])
    return _finish(name, bm, (0, 0, 0), None, mat_, col, False, 35)


def cyl(name, r1, h, loc=(0, 0, 0), rot=(0, 0, 0), mat_=None, verts=48,
        r2=None, col=None, bev=0.0, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts,
                          radius1=r1, radius2=(r1 if r2 is None else r2), depth=h)
    obj = _finish(name, bm, loc, rot, mat_, col, False, 35)
    if bev > 0:
        bevel(obj, bev, 2)
    if smooth:
        shade_smooth(obj, 40)
    return obj


def sphere(name, r, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), mat_=None,
           segs=28, rings=14, col=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    for v in bm.verts:
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
    obj = _finish(name, bm, loc, rot, mat_, col, False, 35)
    shade_smooth(obj, 80)
    return obj


def torus(name, R, r, loc=(0, 0, 0), rot=(0, 0, 0), mat_=None, major=48,
          minor=12, col=None):
    bm = bmesh.new()
    rings = []
    for i in range(major):
        a = TAU * i / major
        ring = []
        for j in range(minor):
            b = TAU * j / minor
            x = (R + r * math.cos(b)) * math.cos(a)
            y = (R + r * math.cos(b)) * math.sin(a)
            z = r * math.sin(b)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for i in range(major):
        for j in range(minor):
            a, b = rings[i][j], rings[i][(j + 1) % minor]
            c, d = rings[(i + 1) % major][(j + 1) % minor], rings[(i + 1) % major][j]
            bm.faces.new((a, b, c, d))
    obj = _finish(name, bm, loc, rot, mat_, col, False, 35)
    shade_smooth(obj, 80)
    return obj


def rod(name, p1, p2, r, mat_=None, verts=20, col=None, taper=None):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    L = d.length
    if L < 1e-7:
        return None
    obj = cyl(name, r, L, loc=(p1 + p2) / 2.0, mat_=mat_, verts=verts,
              r2=taper, col=col)
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = d.to_track_quat('Z', 'Y')
    return obj


def plane(name, size, loc=(0, 0, 0), rot=(0, 0, 0), mat_=None, col=None):
    sx, sy = size
    bm = bmesh.new()
    vs = [bm.verts.new((-sx / 2, -sy / 2, 0)), bm.verts.new((sx / 2, -sy / 2, 0)),
          bm.verts.new((sx / 2, sy / 2, 0)), bm.verts.new((-sx / 2, sy / 2, 0))]
    bm.faces.new(vs)
    return _finish(name, bm, loc, rot, mat_, col, False, 35)


def grid_panel(name, w, h, nx, ny, loc=(0, 0, 0), rot=(0, 0, 0), mat_=None,
               thickness=0.003, col=None):
    """Perforated panel: a subdivided plane converted to a wire lattice."""
    bm = bmesh.new()
    rows = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            # slight bulge along Y so the panel is not perfectly flat
            u = i / nx - 0.5
            bulge = (1.0 - (2 * u) ** 2) * 0.012
            row.append(bm.verts.new((u * w, bulge, (j / ny - 0.5) * h)))
        rows.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((rows[j][i], rows[j][i + 1],
                          rows[j + 1][i + 1], rows[j + 1][i]))
    obj = _finish(name, bm, loc, rot, mat_, col, False, 35)
    wf = obj.modifiers.new("Wire", 'WIREFRAME')
    wf.thickness = thickness
    wf.use_even_offset = True
    return obj


def leaf(name, length, width, loc=(0, 0, 0), rot=(0, 0, 0), mat_=None,
         curl=0.22, col=None, segs=9):
    """A single pointed leaf blade: flat mesh, cupped slightly across the width."""
    bm = bmesh.new()
    outline = []
    for i in range(segs + 1):
        t = i / segs
        z = (t - 0.5) * length
        w = (width / 2.0) * (math.sin(math.pi * t) ** 0.68)
        outline.append((w, 0, z))
    for i in range(segs - 1, 0, -1):
        t = i / segs
        z = (t - 0.5) * length
        w = (width / 2.0) * (math.sin(math.pi * t) ** 0.68)
        outline.append((-w, 0, z))
    vs = []
    for (x, _y, z) in outline:
        u = abs(x) / (width / 2.0)
        y = -curl * u * u * width * 0.5
        vs.append(bm.verts.new((x, y, z)))
    bm.faces.new(vs)
    obj = _finish(name, bm, loc, rot, mat_, col, False, 35)
    return obj


def curve_tube(name, points, radius, mat_=None, col=None, res=10):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.resolution_u = res
    cu.bevel_depth = radius
    cu.bevel_resolution = 4
    sp = cu.splines.new('POLY')
    sp.points.add(len(points) - 1)
    for i, p in enumerate(points):
        sp.points[i].co = (p[0], p[1], p[2], 1.0)
    obj = bpy.data.objects.new(name, cu)
    _link(obj, col)
    if mat_:
        cu.materials.append(mat_)
    return obj


# --------------------------------------------------------------------------
# misc
# --------------------------------------------------------------------------
def bez(p0, p1, p2, t):
    u = 1.0 - t
    return (u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
            u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1],
            u * u * p0[2] + 2 * u * t * p1[2] + t * t * p2[2])


class Group:
    """Local coordinate frame for assembling a rotated sub-assembly."""

    def __init__(self, loc=(0, 0, 0), rot=(0, 0, 0)):
        from mathutils import Euler
        self.rot = rot
        self.M = (Matrix.Translation(Vector(loc))
                  @ Euler(rot, 'XYZ').to_matrix().to_4x4())

    def p(self, co):
        return tuple(self.M @ Vector(co))

    def r(self, local=(0, 0, 0)):
        from mathutils import Euler
        m = (Euler(self.rot, 'XYZ').to_matrix()
             @ Euler(local, 'XYZ').to_matrix())
        return tuple(m.to_euler('XYZ'))



def reset():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.curves, bpy.data.materials,
                  bpy.data.lights, bpy.data.cameras):
        for item in list(block):
            if item.users == 0:
                block.remove(item)
    for c in list(bpy.data.collections):
        if c.users == 0:
            bpy.data.collections.remove(c)
    _MATS.clear()


# --------------------------------------------------------------------------
# render
# --------------------------------------------------------------------------
def setup_gpu():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons.get('cycles')
    if not prefs:
        return 'CPU'
    p = prefs.preferences
    log = []
    for backend in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try:
            p.compute_device_type = backend
        except Exception as exc:
            log.append(f"{backend}:no-enum")
            continue
        try:
            p.get_devices()
        except Exception as exc:
            log.append(f"{backend}:{exc}")
            continue
        devs = list(p.devices)
        log.append(f"{backend}:[{','.join(d.type + ':' + d.name for d in devs)}]")
        real = [d for d in devs if d.type != 'CPU']
        if real:
            for d in devs:
                d.use = (d.type != 'CPU')
            sc.cycles.device = 'GPU'
            print("GPU_LOG", log)
            return backend + ":" + real[0].name
    sc.cycles.device = 'CPU'
    print("GPU_LOG", log)
    return 'CPU'



def configure_render(res=(1920, 1080), samples=160, pct=100):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = pct
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.compression = 15
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    except Exception:
        pass
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 6
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.use_persistent_data = True
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        try:
            sc.view_settings.view_transform = 'Filmic'
        except Exception:
            pass
    sc.view_settings.exposure = -0.10


def aim_camera(cam, loc, target, lens=40.0, ortho=None):
    cam.location = loc
    cam.rotation_mode = 'QUATERNION'
    d = Vector(target) - Vector(loc)
    cam.rotation_quaternion = (-d).to_track_quat('Z', 'Y')
    cam.data.lens = lens
    cam.data.sensor_width = 36
    if ortho:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho
    else:
        cam.data.type = 'PERSP'
    cam.data.clip_start = 0.02
    cam.data.clip_end = 100.0


def make_camera(name, loc, target, lens=40.0):
    cd = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(cam)
    aim_camera(cam, loc, target, lens)
    return cam


def render_to(path, cam, res=(1920, 1080), samples=160, pct=100):
    sc = bpy.context.scene
    sc.camera = cam
    configure_render(res, samples, pct)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
