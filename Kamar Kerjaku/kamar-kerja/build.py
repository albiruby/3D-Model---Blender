"""Build the whole room, then optionally render.

  blender -b --factory-startup --python build.py -- --preview
  blender -b --factory-startup --python build.py -- --final
  blender -b --factory-startup --python build.py -- --final --shots hero,desk
"""
import os
import sys
import time
import math

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy
from mathutils import Vector
import b_lib as L
import m_room
import m_desk
import m_chair
import m_shelf
import m_props

BLEND = os.path.join(HERE, "kamar-kerja.blend")
W = 3.70


def mirror_x():
    """Mirror the built geometry about the room's centre line so the window
    ends up on the left of frame, exactly like the reference photo."""
    from mathutils import Matrix
    M = Matrix.Translation((W, 0, 0)) @ Matrix.Diagonal((-1.0, 1.0, 1.0, 1.0))
    for obj in list(bpy.context.scene.objects):
        if obj.type in {'MESH', 'CURVE'}:
            obj.matrix_world = M @ obj.matrix_world



# --------------------------------------------------------------------------
def lighting():
    sc = bpy.context.scene
    w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.52, 0.53, 0.57, 1.0)
    bg.inputs[1].default_value = 0.35

    def area(name, loc, target, size, power, color, shape='RECTANGLE', size_y=None):
        d = bpy.data.lights.new(name, 'AREA')
        d.shape = shape
        d.size = size
        if size_y:
            d.size_y = size_y
        d.energy = power
        d.color = color
        o = bpy.data.objects.new(name, d)
        bpy.context.scene.collection.objects.link(o)
        o.location = loc
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y')
        return o

    # daylight coming through the window (window now sits on +X after mirroring)
    area("KeyWindow", (W + 0.62, 1.32, 1.52), (1.80, 1.30, 1.34),
         size=2.30, power=340, color=(1.0, 0.95, 0.88), size_y=2.05)

    # broad fill from the room opening
    area("FillFront", (W - 1.72, 4.10, 2.30), (W - 1.55, 0.60, 0.95),
         size=3.0, power=50, color=(1.0, 0.94, 0.88))

    # soft ceiling bounce
    area("BounceCeil", (W - 1.80, 2.05, 2.60), (W - 1.75, 2.10, 0.0),
         size=3.0, power=26, color=(1.0, 0.96, 0.92))

    # desk lamp
    ld = bpy.data.lights.new("DeskLamp", 'POINT')
    ld.energy = 80.0
    ld.color = (1.0, 0.70, 0.38)
    ld.shadow_soft_size = 0.04
    lo = bpy.data.objects.new("DeskLamp", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = (W - 2.16, 0.395, 1.045)

    # low sun raking through the blinds
    sd = bpy.data.lights.new("SunBlinds", 'SUN')
    sd.energy = 18.0
    sd.angle = math.radians(0.4)
    sd.color = (1.0, 0.90, 0.76)
    so = bpy.data.objects.new("SunBlinds", sd)
    bpy.context.scene.collection.objects.link(so)
    so.location = (W + 3.4, -0.90, 2.75)
    so.rotation_mode = 'QUATERNION'
    so.rotation_quaternion = (Vector((W - 2.10, 1.10, 0.55)) - so.location).to_track_quat('-Z', 'Y')


# --------------------------------------------------------------------------
SHOTS = {
    "hero":     ((0.50, 4.00, 1.40), (2.05, 0.60, 1.05), 26.0),
    "front":    ((1.85, 3.80, 1.38), (1.85, 0.30, 1.08), 26.0),
    "window":   ((0.72, 3.00, 1.52), (3.55, 1.15, 1.18), 20.0),
    "door":     ((2.85, 2.85, 1.46), (0.15, 1.00, 1.00), 22.0),
    "desk":     ((1.58, 1.86, 1.22), (1.98, 0.18, 1.00), 38.0),
    "chair":    ((2.80, 2.62, 1.16), (2.08, 1.26, 0.74), 50.0),
    "shelf":    ((1.55, 2.30, 1.78), (1.55, 0.06, 1.66), 35.0),
    "birdseye": ((0.72, 3.72, 2.56), (2.15, 1.32, 0.45), 26.0),
}


def cameras():
    cams = {}
    for name, (loc, target, lens) in SHOTS.items():
        cams[name] = L.make_camera("CAM_" + name, loc, target, lens)
    return cams


# --------------------------------------------------------------------------
def build():
    L.reset()
    t0 = time.time()
    m_room.build()
    m_desk.build()
    m_shelf.build()
    m_chair.build()
    m_props.build()
    mirror_x()
    lighting()
    cams = cameras()
    print(f"BUILD_OK objects={len(bpy.context.scene.objects)} in {time.time() - t0:.1f}s")
    return cams


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

    def opt(flag, default=None):
        if flag in argv:
            i = argv.index(flag)
            if i + 1 < len(argv) and not argv[i + 1].startswith("--"):
                return argv[i + 1]
            return True
        return default

    cams = build()
    backend = L.setup_gpu()
    print("BACKEND", backend)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND)

    do_preview = "--preview" in argv or "--final" in argv
    if not do_preview:
        return

    final = "--final" in argv
    res = (1920, 1080) if final else (720, 405)
    samples = 180 if final else 40
    outdir = os.path.join(HERE, "render" if final else "preview")
    os.makedirs(outdir, exist_ok=True)

    shots = opt("--shots")
    names = list(SHOTS) if not shots else [s.strip() for s in str(shots).split(",")]

    for name in names:
        cam = cams[name]
        path = os.path.join(outdir, f"{name}.png")
        t = time.time()
        L.render_to(path, cam, res, samples)
        print(f"RENDERED {name} -> {path}  ({time.time() - t:.1f}s)")


main()
