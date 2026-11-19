import bpy, math, random, os, sys
from mathutils import Vector, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLEND_DIR = os.path.join(ROOT, "blend")
RENDER_DIR = os.path.join(ROOT, "renders", "color")
os.makedirs(BLEND_DIR, exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)
random.seed(7)

# ---------- reset ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------- clay material ----------
def make_mat(name, v):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (v, v, v, 1)
    b.inputs["Roughness"].default_value = 0.65
    return m

CLAY = make_mat("Clay", 0.72)

def finish(o, bevel=0.0, segs=2):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        m = o.modifiers.new("Bevel", 'BEVEL')
        m.width = bevel
        m.segments = segs
        m.limit_method = 'ANGLE'
    o.data.materials.append(CLAY)
    try:
        bpy.ops.object.shade_auto_smooth()
    except Exception:
        bpy.ops.object.shade_smooth()
    return o

def box(name, x0, y0, z0, x1, y1, z1, bevel=0.004, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
    o = bpy.context.active_object
    o.name = name
    o.scale = (abs(x1-x0), abs(y1-y0), abs(z1-z0))
    finish(o, bevel)
    if parent: o.parent = parent
    return o

def boxc(name, loc, size, bevel=0.004, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    return finish(o, bevel)

def cyl(name, loc, r, h, verts=32, r2=None, bevel=0.0, rot=(0, 0, 0)):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish(o, bevel)

def rod(name, p1, p2, r, verts=16):
    p1, p2 = Vector(p1), Vector(p2)
    v = p2 - p1
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=v.length, location=(p1+p2)/2)
    o = bpy.context.active_object
    o.name = name
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = v.to_track_quat('Z', 'Y')
    return finish(o)

def sphere(name, loc, scale, segs=24, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=segs//2, radius=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    return finish(o)

def boolean_cut(target, cutter):
    m = target.modifiers.new("Cut", 'BOOLEAN')
    m.object = cutter
    m.operation = 'DIFFERENCE'
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier="Cut")
    bpy.data.objects.remove(cutter, do_unlink=True)

# =========================================================
# ROOM  (x: 0..3.6, y: -1.2..3.5, z: 0..2.7)
# back wall y=3.5, left wall x=0 (window), right wall x=3.6 (door)
# =========================================================
RX, RY0, RY1, RH = 2.75, -0.5, 3.5, 2.7
T = 0.12
floor = box("Floor", -T, RY0, -0.05, RX+T, RY1+T, 0.0, bevel=0)
ceiling = box("Ceiling", -T, RY0, RH, RX+T, RY1+T, RH+0.08, bevel=0)
back = box("Wall_Back", -T, RY1, 0, RX+T, RY1+T, RH, bevel=0)
left = box("Wall_Left", -T, RY0, 0, 0, RY1, RH, bevel=0)
right = box("Wall_Right", RX, RY0, 0, RX+T, RY1, RH, bevel=0)

# floor tiles (shallow grooves)
TILE = 0.6
for i in range(int(RX/TILE)+1):
    box(f"TileX{i}", i*TILE-0.002, RY0, 0, i*TILE+0.002, RY1, 0.0015, bevel=0)
for j in range(int((RY1-RY0)/TILE)+1):
    y = RY1 - j*TILE
    box(f"TileY{j}", 0, y-0.002, 0, RX, y+0.002, 0.0015, bevel=0)

# window hole on left wall
WY0, WY1, WZ0, WZ1 = 1.55, 3.0, 0.95, 2.3
cut = box("cut", -0.5, WY0, WZ0, 0.5, WY1, WZ1, bevel=0)
left.modifiers.clear()
boolean_cut(left, cut)

# window frame
F = 0.05
box("WinFrame_B", -T, WY0, WZ0, 0.03, WY1, WZ0+F)
box("WinFrame_T", -T, WY0, WZ1-F, 0.03, WY1, WZ1)
box("WinFrame_L", -T, WY0, WZ0, 0.03, WY0+F, WZ1)
box("WinFrame_R", -T, WY1-F, WZ0, 0.03, WY1, WZ1)
box("WinFrame_Mid", -T+0.02, (WY0+WY1)/2-0.02, WZ0, -0.02, (WY0+WY1)/2+0.02, WZ1)
box("WinSill", -0.02, WY0-0.04, WZ0-0.03, 0.06, WY1+0.04, WZ0)

# venetian blinds
box("Blind_Headrail", 0.02, WY0-0.03, WZ1, 0.09, WY1+0.03, WZ1+0.07)
z = WZ1 - 0.04
n = 0
while z > WZ0 + 0.04:
    boxc(f"Slat{n}", (0.055, (WY0+WY1)/2, z), (0.05, WY1-WY0+0.04, 0.004), bevel=0.0015, rot=(0, math.radians(-25), 0))
    z -= 0.03
    n += 1
box("Blind_Bottom", 0.03, WY0-0.03, z+0.01, 0.08, WY1+0.03, z+0.03)
for yy in (WY0+0.35, (WY0+WY1)/2, WY1-0.35):
    rod(f"Blind_Ladder{yy:.2f}", (0.055, yy, WZ1), (0.055, yy, z+0.02), 0.002)

# baseboards
BB = 0.08
box("Base_Back", 0, RY1-0.012, 0, RX, RY1, BB, bevel=0.002)
box("Base_Left", 0, RY0, 0, 0.012, RY1, BB, bevel=0.002)
box("Base_Right1", RX-0.012, RY0, 0, RX, 0.24, BB, bevel=0.002)
box("Base_Right2", RX-0.012, 1.26, 0, RX, RY1, BB, bevel=0.002)

# door on right wall
DY0, DY1, DH = 0.3, 1.2, 2.1
box("DoorFrame_L", RX-0.03, DY0-0.06, 0, RX, DY0, DH+0.06)
box("DoorFrame_R", RX-0.03, DY1, 0, RX, DY1+0.06, DH+0.06)
box("DoorFrame_T", RX-0.03, DY0-0.06, DH, RX, DY1+0.06, DH+0.06)
door = box("Door", RX-0.045, DY0+0.005, 0.01, RX-0.005, DY1-0.005, DH-0.005, bevel=0.003)
# panel grooves
box("DoorPanelLine", RX-0.047, DY0+0.12, 1.05, RX-0.044, DY1-0.12, 1.06, bevel=0)
hx = RX-0.06
cyl("Door_Rose", (hx+0.005, DY0+0.08, 1.02), 0.03, 0.012, rot=(0, math.radians(90), 0))
rod("Door_HandleStem", (hx+0.005, DY0+0.08, 1.02), (hx-0.04, DY0+0.08, 1.02), 0.009)
rod("Door_Handle", (hx-0.04, DY0+0.08, 1.02), (hx-0.04, DY0+0.22, 1.02), 0.01)
boxc("Door_LockPlate", (hx+0.005, DY0+0.08, 0.93), (0.008, 0.03, 0.05), bevel=0.002)

# =========================================================
# DESK  x 0.3..1.95, y 2.8..3.5, top at 0.75
# =========================================================
DX0, DX1, DY0d, DY1d, DZ = 0.30, 1.95, 2.80, 3.48, 0.75
box("Desk_Top", DX0, DY0d, DZ-0.035, DX1, DY1d, DZ, bevel=0.004)
L = 0.04
for name, x in (("Desk_LegFrameR", DX1-0.08), ("Desk_LegFrameL", DX0+0.55)):
    box(name+"_F", x, DY0d+0.04, 0, x+L, DY0d+0.04+L, DZ-0.035)
    box(name+"_B", x, DY1d-0.04-L, 0, x+L, DY1d-0.04, DZ-0.035)
    box(name+"_Bot", x, DY0d+0.04, 0, x+L, DY1d-0.04, L)
    box(name+"_Top", x, DY0d+0.04, DZ-0.035-L, x+L, DY1d-0.04, DZ-0.035)
box("Desk_RearBeam", DX0+0.55, DY1d-0.08, DZ-0.035-0.06, DX1-0.08, DY1d-0.04, DZ-0.035)

# drawer cabinet (under left end)
CX0, CX1, CY0, CY1, CH = 0.36, 0.80, 2.88, 3.44, 0.64
box("Cabinet_Body", CX0, CY0, 0.05, CX1, CY1, CH, bevel=0.006)
dh = (CH - 0.07) / 4
for i in range(4):
    z0 = 0.06 + i * dh
    box(f"Drawer{i}", CX0+0.01, CY0-0.015, z0+0.004, CX1-0.01, CY0+0.01, z0+dh-0.004, bevel=0.004)
    # recessed finger pull (notch on top edge)
    boxc(f"DrawerPull{i}", ((CX0+CX1)/2, CY0-0.016, z0+dh-0.03), (0.1, 0.006, 0.012), bevel=0.003)
for cx in (CX0+0.04, CX1-0.04):
    for cy in (CY0+0.04, CY1-0.04):
        sphere(f"Caster_{cx:.2f}_{cy:.2f}", (cx, cy, 0.025), (0.022, 0.012, 0.022))

# =========================================================
# ON THE DESK
# =========================================================
# desk mat
box("DeskMat", 0.88, 2.86, DZ, 1.72, 3.22, DZ+0.003, bevel=0.0015)
# keyboard
kb = box("Keyboard", 0.90, 2.92, DZ+0.003, 1.33, 3.06, DZ+0.025, bevel=0.004)
kz = DZ + 0.025
for r in range(5):
    for c in range(16):
        x = 0.915 + c * 0.0255
        y = 2.93 + r * 0.0255
        if x > 1.31:
            continue
        boxc(f"Key_{r}_{c}", (x+0.011, y+0.011, kz+0.006), (0.019, 0.019, 0.011), bevel=0.003)
# mouse
sphere("Mouse", (1.48, 3.0, DZ+0.017), (0.033, 0.058, 0.02))
# monitor + stand
MX, MY = 1.33, 3.34
box("Monitor_Base", MX-0.13, MY-0.12, DZ, MX+0.13, MY+0.08, DZ+0.012, bevel=0.004)
box("Monitor_Neck", MX-0.035, MY+0.03, DZ+0.012, MX+0.035, MY+0.06, DZ+0.30, bevel=0.006)
box("Monitor_Mount", MX-0.06, MY+0.005, DZ+0.24, MX+0.06, MY+0.03, DZ+0.33, bevel=0.006)
MW, MHt, MZ = 0.62, 0.37, DZ+0.13
box("Monitor_Back", MX-MW/2+0.02, MY-0.005, MZ+0.03, MX+MW/2-0.02, MY+0.03, MZ+MHt-0.03, bevel=0.012)
box("Monitor_Panel", MX-MW/2, MY-0.025, MZ, MX+MW/2, MY-0.005, MZ+MHt, bevel=0.003)
box("Monitor_Screen", MX-MW/2+0.01, MY-0.0265, MZ+0.025, MX+MW/2-0.01, MY-0.024, MZ+MHt-0.01, bevel=0)
# pen cup + pens
cyl("PenCup", (0.78, 3.30, DZ+0.055), 0.035, 0.11, bevel=0.002)
for i, (dx, dy, tx, ty) in enumerate([(0, 0, 0.01, 0), (0.012, 0.01, 0.02, 0.015), (-0.012, 0.008, -0.025, 0.01), (0.008, -0.012, 0.012, -0.02), (-0.01, -0.01, -0.015, -0.02)]):
    rod(f"Pen{i}", (0.78+dx, 3.30+dy, DZ+0.02), (0.78+dx+tx, 3.30+dy+ty, DZ+0.17+0.01*(i % 2)), 0.0045, verts=10)
# speaker
SX, SY = 1.80, 3.28
box("Speaker", SX-0.06, SY-0.07, DZ, SX+0.06, SY+0.08, DZ+0.18, bevel=0.006)
cyl("Speaker_Woofer", (SX, SY-0.072, DZ+0.065), 0.04, 0.008, rot=(math.radians(90), 0, 0), bevel=0.002)
cyl("Speaker_WooferCone", (SX, SY-0.077, DZ+0.065), 0.018, 0.006, rot=(math.radians(90), 0, 0))
cyl("Speaker_Tweeter", (SX, SY-0.072, DZ+0.14), 0.02, 0.008, rot=(math.radians(90), 0, 0), bevel=0.002)

# desk lamp (articulated)
LB = Vector((1.90, 3.18, DZ))
cyl("Lamp_Base", (LB.x, LB.y, DZ+0.012), 0.08, 0.024, bevel=0.006)
p0 = LB + Vector((0, 0, 0.024))
p1 = Vector((1.95, 3.30, DZ+0.52))       # elbow
p2 = Vector((1.62, 3.22, DZ+0.70))       # head joint
rod("Lamp_Post", p0, p0 + Vector((0, 0, 0.05)), 0.014)
rod("Lamp_Arm1a", p0 + Vector((0.012, 0, 0.05)), p1 + Vector((0.012, 0, 0)), 0.008)
rod("Lamp_Arm1b", p0 + Vector((-0.012, 0, 0.05)), p1 + Vector((-0.012, 0, 0)), 0.008)
sphere("Lamp_Elbow", p1, (0.022, 0.022, 0.022))
rod("Lamp_Arm2", p1, p2, 0.009)
sphere("Lamp_HeadJoint", p2, (0.018, 0.018, 0.018))
head_c = p2 + Vector((-0.10, -0.01, -0.02))
cone = cyl("Lamp_Shade", head_c, 0.11, 0.07, verts=48, r2=0.05, bevel=0.003)
cone.rotation_euler = (0, math.radians(-12), 0)
sol = cone.modifiers.new("Sol", 'SOLIDIFY'); sol.thickness = 0.004
cone.modifiers.move(1, 0) if len(cone.modifiers) > 1 else None
rod("Lamp_HeadNeck", p2, head_c + Vector((0, 0, 0.04)), 0.008)

# =========================================================
# PLANTS
# =========================================================
def leaf(name, base, direction, length=0.06, width=0.035):
    d = Vector(direction).normalized()
    loc = Vector(base) + d * length * 0.5
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = (width / 2, length / 2, 0.003)
    q = d.to_track_quat('Y', 'Z')
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = q
    finish(o)
    return o

def bush(prefix, center, radius, count, height):
    c = Vector(center)
    for i in range(count):
        a = random.uniform(0, math.tau)
        rr = random.uniform(0.2, 1.0) * radius
        h = random.uniform(0.3, 1.0) * height
        tip = c + Vector((math.cos(a) * rr, math.sin(a) * rr, h))
        rod(f"{prefix}_stem{i}", c, tip, 0.0018, verts=6)
        out = Vector((math.cos(a), math.sin(a), random.uniform(0.2, 0.9)))
        leaf(f"{prefix}_leaf{i}", tip, out, length=random.uniform(0.045, 0.07), width=random.uniform(0.03, 0.045))

# desk plant
pot = cyl("DeskPlant_Pot", (0.47, 3.33, DZ+0.06), 0.065, 0.12, r2=0.055, bevel=0.003)
cyl("DeskPlant_Soil", (0.47, 3.33, DZ+0.115), 0.058, 0.01)
bush("DeskPlant", (0.47, 3.33, DZ+0.11), 0.10, 34, 0.20)

# =========================================================
# SHELF + items
# =========================================================
SZ, SX0, SX1, SY0 = 1.88, 0.62, 1.95, 3.24
box("Shelf", SX0, SY0, SZ-0.04, SX1, RY1, SZ, bevel=0.004)
# hanging pot + trailing vines
cyl("ShelfPlant_Pot", (0.80, 3.37, SZ+0.065), 0.07, 0.13, r2=0.058, bevel=0.003)
bush("ShelfPlant", (0.80, 3.37, SZ+0.12), 0.11, 24, 0.14)
for v in range(5):
    start = Vector((0.80 + random.uniform(-0.07, 0.07), 3.30 + random.uniform(-0.03, 0.03), SZ+0.12))
    pts = [start]
    p = start.copy()
    drop = random.uniform(0.35, 0.8)
    steps = int(drop / 0.045)
    for s in range(steps):
        p = p + Vector((random.uniform(-0.015, 0.015), random.uniform(-0.01, 0.006) if s > 2 else -0.03, -0.045 if s > 1 else 0.0))
        pts.append(p.copy())
    for s in range(len(pts) - 1):
        rod(f"Vine{v}_{s}", pts[s], pts[s+1], 0.0016, verts=6)
        side = 1 if s % 2 else -1
        leaf(f"Vine{v}_leaf{s}", pts[s+1], (side * 0.8, -0.6, random.uniform(-0.6, 0.2)), length=0.035, width=0.028)
# books
bx = 1.12
for i in range(7):
    w = random.uniform(0.022, 0.038)
    h = random.uniform(0.2, 0.25)
    d = random.uniform(0.15, 0.19)
    tilt = math.radians(8) if i == 6 else 0
    if tilt:
        boxc(f"Book{i}", (bx + 0.03, RY1 - d/2 - 0.01, SZ + h/2 - 0.004), (w, d, h), bevel=0.002, rot=(0, tilt, 0))
    else:
        box(f"Book{i}", bx, RY1 - d - 0.01, SZ, bx + w, RY1 - 0.01, SZ + h, bevel=0.002)
    bx += w + 0.002
# robot figure (simple mecha)
FX, FY, FZ = 1.56, 3.37, SZ
box("Fig_Base", FX-0.04, FY-0.04, FZ, FX+0.04, FY+0.04, FZ+0.008)
for s in (-1, 1):
    box(f"Fig_Leg{s}", FX+s*0.018-0.011, FY-0.012, FZ+0.008, FX+s*0.018+0.011, FY+0.012, FZ+0.075, bevel=0.003)
    box(f"Fig_Foot{s}", FX+s*0.02-0.014, FY-0.022, FZ+0.008, FX+s*0.02+0.014, FY+0.018, FZ+0.02, bevel=0.003)
    box(f"Fig_Arm{s}", FX+s*0.05-0.01, FY-0.01, FZ+0.07, FX+s*0.05+0.01, FY+0.01, FZ+0.125, bevel=0.003)
    box(f"Fig_Shoulder{s}", FX+s*0.05-0.017, FY-0.017, FZ+0.12, FX+s*0.05+0.017, FY+0.017, FZ+0.145, bevel=0.004)
    boxc(f"Fig_Wing{s}", (FX+s*0.045, FY+0.03, FZ+0.15), (0.012, 0.012, 0.07), bevel=0.003, rot=(0, s*math.radians(25), 0))
box("Fig_Waist", FX-0.026, FY-0.014, FZ+0.07, FX+0.026, FY+0.014, FZ+0.09, bevel=0.003)
box("Fig_Torso", FX-0.034, FY-0.02, FZ+0.09, FX+0.034, FY+0.02, FZ+0.14, bevel=0.005)
box("Fig_Head", FX-0.012, FY-0.012, FZ+0.14, FX+0.012, FY+0.012, FZ+0.165, bevel=0.004)
boxc("Fig_Vfin", (FX, FY-0.013, FZ+0.165), (0.04, 0.003, 0.006), bevel=0.001)
# storage box
box("ShelfBox", 1.68, 3.27, SZ, 1.93, RY1-0.01, SZ+0.12, bevel=0.006)
box("ShelfBox_Lid", 1.675, 3.265, SZ+0.11, 1.935, RY1-0.005, SZ+0.125, bevel=0.004)
rod("ShelfBox_Handle", (1.78, 3.265, SZ+0.135), (1.83, 3.265, SZ+0.135), 0.004)

# =========================================================
# TRASH BIN
# =========================================================
binobj = cyl("TrashBin", (2.12, 3.25, 0.17), 0.12, 0.34, verts=48, r2=0.14, bevel=0.0)
s = binobj.modifiers.new("Sol", 'SOLIDIFY'); s.thickness = 0.006
# open top: delete top face via bmesh
import bmesh
bm = bmesh.new(); bm.from_mesh(binobj.data)
faces = [f for f in bm.faces if len(f.verts) > 4 and f.calc_center_median().z > 0]
bmesh.ops.delete(bm, geom=faces, context='FACES')
bm.to_mesh(binobj.data); bm.free()

# =========================================================
# OFFICE CHAIR (built at origin, then moved)
# =========================================================
chair = bpy.data.objects.new("Chair", None)
scene.collection.objects.link(chair)
parts = []
def P(o):
    parts.append(o); return o

# 5-star base
P(cyl("Chair_Hub", (0, 0, 0.09), 0.045, 0.06, bevel=0.005))
for i in range(5):
    a = math.radians(90 + i * 72)
    tip = Vector((math.cos(a) * 0.32, math.sin(a) * 0.32, 0.075))
    P(rod(f"Chair_Spoke{i}", (0, 0, 0.09), tip, 0.022, verts=12))
    P(rod(f"Chair_CasterStem{i}", tip, tip + Vector((0, 0, -0.025)), 0.008))
    cdir = Vector((math.cos(a), math.sin(a), 0))
    P(cyl(f"Chair_Wheel{i}a", tip + Vector((0, 0, -0.045)) + cdir.cross(Vector((0, 0, 1))) * 0.012, 0.03, 0.018, rot=(math.radians(90), 0, a), bevel=0.003))
    P(cyl(f"Chair_Wheel{i}b", tip + Vector((0, 0, -0.045)) - cdir.cross(Vector((0, 0, 1))) * 0.012, 0.03, 0.018, rot=(math.radians(90), 0, a), bevel=0.003))
    P(boxc(f"Chair_CasterHood{i}", tip + Vector((0, 0, -0.035)), (0.045, 0.04, 0.03), bevel=0.01, rot=(0, 0, a)))
# gas lift
P(cyl("Chair_GasCover", (0, 0, 0.2), 0.03, 0.18, r2=0.025, bevel=0.003))
P(cyl("Chair_GasRod", (0, 0, 0.36), 0.016, 0.16))
P(boxc("Chair_Mech", (0, 0.02, 0.44), (0.2, 0.24, 0.05), bevel=0.012))
# seat
seat = P(boxc("Chair_Seat", (0, 0.02, 0.5), (0.5, 0.48, 0.08), bevel=0.035))
seat.modifiers["Bevel"].segments = 5
P(boxc("Chair_SeatShell", (0, 0.02, 0.455), (0.46, 0.44, 0.02), bevel=0.008))
# backrest support
P(boxc("Chair_BackBar", (0, -0.25, 0.47), (0.07, 0.12, 0.03), bevel=0.01))
P(rod("Chair_BackSpine", (0, -0.30, 0.47), (0, -0.30, 0.62), 0.022))
# back frame + mesh
back_c = Vector((0, -0.29, 0.86))
frame = P(boxc("Chair_BackFrame", back_c, (0.48, 0.035, 0.55), bevel=0.04))
frame.modifiers["Bevel"].segments = 6
mesh = P(boxc("Chair_BackMesh", back_c + Vector((0, 0.02, 0)), (0.42, 0.01, 0.49), bevel=0.02))
for o in (frame, mesh):
    o.rotation_euler = (math.radians(-10), 0, 0)
    bend = o.modifiers.new("Bend", 'SIMPLE_DEFORM')
    bend.deform_method = 'BEND'
    bend.deform_axis = 'Z'
    bend.angle = math.radians(-35)
P(boxc("Chair_Lumbar", (0, -0.25, 0.70), (0.36, 0.03, 0.08), bevel=0.012, rot=(math.radians(-10), 0, 0)))
# armrests
for s in (-1, 1):
    x = s * 0.27
    P(boxc(f"Chair_ArmBracket{s}", (s * 0.2, 0.0, 0.45), (0.14, 0.05, 0.02), bevel=0.006))
    P(boxc(f"Chair_ArmPost{s}", (x, 0.0, 0.56), (0.035, 0.06, 0.22), bevel=0.01))
    pad = P(boxc(f"Chair_ArmPad{s}", (x, 0.04, 0.685), (0.08, 0.26, 0.035), bevel=0.015))
for o in parts:
    o.parent = chair
chair.location = (0.98, 2.3, 0)
chair.rotation_euler = (0, 0, math.radians(12))

# =========================================================
# BED (corner bottom-left)
# =========================================================
box("Bed_Frame", 0.0, RY0, 0.0, 1.4, 0.75, 0.32, bevel=0.01)
mat = box("Bed_Mattress", 0.03, RY0, 0.32, 1.37, 0.72, 0.52, bevel=0.05)
mat.modifiers["Bevel"].segments = 5
box("Bed_Blanket", 0.0, RY0, 0.45, 1.4, 0.75, 0.56, bevel=0.05)

# =========================================================
# FLAT COLORS (no textures)
# =========================================================
def col(name, rgb, rough=0.6, emit=0.0, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m

M = {
    "wall":   col("Wall",   (0.80, 0.74, 0.70), 0.9),
    "floor":  col("Floor",  (0.62, 0.55, 0.48), 0.35),
    "grout":  col("Grout",  (0.48, 0.42, 0.36), 0.9),
    "wood":   col("Wood",   (0.42, 0.24, 0.11), 0.45),
    "door":   col("Door",   (0.50, 0.42, 0.36), 0.5),
    "black":  col("Black",  (0.025, 0.025, 0.025), 0.45),
    "metal":  col("BlackMetal", (0.03, 0.03, 0.03), 0.35, metal=0.6),
    "white":  col("White",  (0.75, 0.74, 0.72), 0.5),
    "leaf":   col("Leaf",   (0.05, 0.25, 0.04), 0.5),
    "soil":   col("Soil",   (0.06, 0.04, 0.03), 0.95),
    "screen": col("Screen", (0.07, 0.03, 0.16), 0.2, emit=0.6),
    "bed":    col("Bed",    (0.12, 0.11, 0.12), 0.9),
    "blanket":col("Blanket",(0.20, 0.19, 0.21), 0.95),
    "fig":    col("Figure", (0.60, 0.60, 0.62), 0.4),
}
BOOKS = [col(f"Book{i}", c, 0.6) for i, c in enumerate([(0.02, 0.02, 0.02), (0.7, 0.7, 0.68), (0.02, 0.08, 0.12), (0.03, 0.03, 0.04), (0.05, 0.12, 0.15)])]

RULES = [
    ("Monitor_Screen", "screen"), ("Monitor", "black"),
    ("DeskPlant_Pot", "white"), ("ShelfPlant_Pot", "white"),
    ("DeskPlant_Soil", "soil"), ("DeskPlant", "leaf"), ("ShelfPlant", "leaf"), ("Vine", "leaf"),
    ("DeskMat", "black"), ("Desk_Top", "wood"), ("Desk", "metal"),
    ("ShelfBox", "black"), ("Shelf", "wood"),
    ("DoorFrame", "door"), ("DoorPanelLine", "door"), ("Door_", "metal"), ("Door", "door"),
    ("Tile", "grout"), ("Floor", "floor"), ("Ceiling", "wall"), ("Wall", "wall"), ("Base_", "door"),
    ("WinFrame", "black"), ("WinSill", "black"), ("Blind", "black"), ("Slat", "black"),
    ("Cabinet", "black"), ("Drawer", "black"), ("Caster", "black"),
    ("Keyboard", "black"), ("Key_", "black"), ("Mouse", "black"),
    ("PenCup", "black"), ("Pen", "black"), ("Speaker", "black"), ("Lamp", "black"),
    ("Fig_", "fig"), ("TrashBin", "black"), ("Chair", "black"),
    ("Bed_Blanket", "blanket"), ("Bed", "bed"),
]
for o in scene.objects:
    if o.type != 'MESH':
        continue
    mat = None
    if o.name.startswith("Book"):
        mat = random.choice(BOOKS)
    else:
        for pre, key in RULES:
            if o.name.startswith(pre):
                mat = M[key]
                break
    if mat:
        o.data.materials.clear()
        o.data.materials.append(mat)

# =========================================================
# LIGHTING (neutral, for clay)
# =========================================================
world = bpy.data.worlds.new("World"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.9, 0.93, 1.0, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25

sun_d = bpy.data.lights.new("Sun", 'SUN'); sun_d.energy = 2.5; sun_d.angle = math.radians(2)
sun = bpy.data.objects.new("Sun", sun_d); scene.collection.objects.link(sun)
sun.rotation_euler = Euler((math.radians(60), 0, math.radians(-65)))

area_d = bpy.data.lights.new("CeilFill", 'AREA'); area_d.energy = 70; area_d.size = 2.5
area = bpy.data.objects.new("CeilFill", area_d); scene.collection.objects.link(area)
area.location = (1.8, 1.2, RH - 0.05)

win_d = bpy.data.lights.new("WindowFill", 'AREA'); win_d.energy = 45; win_d.shape = 'RECTANGLE'
win_d.size = WY1 - WY0; win_d.size_y = WZ1 - WZ0
win = bpy.data.objects.new("WindowFill", win_d); scene.collection.objects.link(win)
win.location = (0.15, (WY0+WY1)/2, (WZ0+WZ1)/2)
win.rotation_euler = (0, math.radians(90), 0)

lamp_d = bpy.data.lights.new("LampBulb", 'SPOT'); lamp_d.energy = 45; lamp_d.color = (1.0, 0.72, 0.42); lamp_d.spot_size = math.radians(100); lamp_d.shadow_soft_size = 0.03
lampL = bpy.data.objects.new("LampBulb", lamp_d); scene.collection.objects.link(lampL)
lampL.location = head_c + Vector((0, 0, -0.01))

# =========================================================
# RENDER SETTINGS
# =========================================================
scene.render.engine = 'CYCLES'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = dt
            prefs.get_devices()
            if any(d.type == dt for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == dt
                scene.cycles.device = 'GPU'
                print("Using", dt)
                break
        except Exception:
            pass
except Exception as e:
    print("GPU setup failed", e)
scene.cycles.samples = 96
scene.cycles.use_denoising = True
scene.render.resolution_x = 1600
scene.render.resolution_y = 1200
scene.view_settings.view_transform = 'AgX'
scene.view_settings.exposure = -0.3
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e:
    print("look failed", e)
scene.render.film_transparent = False

def camera(name, loc, target, lens=24):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = 0.02
    c = bpy.data.objects.new(name, cd); scene.collection.objects.link(c)
    c.location = loc
    d = Vector(target) - Vector(loc)
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return c

views = [
    ("01_main_view",   (2.5, 0.35, 1.5), (1.05, 3.2, 0.95), 24, False),
    ("02_front",       (1.2, -0.35, 1.4), (1.15, 3.3, 1.05), 24, False),
    ("03_from_door",   (2.6, 1.55, 1.5), (0.55, 3.1, 0.9), 20, False),
    ("04_from_window", (0.25, 0.9, 1.6), (1.95, 3.3, 0.85), 20, False),
    ("05_desk_closeup",(1.45, 2.05, 1.25), (1.25, 3.3, 0.95), 26, False),
    ("06_top_down",    (2.35, -0.2, 5.0), (1.3, 2.2, 0.3), 22, True),
]

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND_DIR, "workspace_room_color.blend"))

only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for name, loc, tgt, lens, hide_ceiling in views:
    if only and name not in only:
        continue
    cam = camera(name, loc, tgt, lens)
    scene.camera = cam
    ceiling.hide_render = hide_ceiling
    area.hide_render = hide_ceiling
    scene.render.filepath = os.path.join(RENDER_DIR, name + "_color.png")
    bpy.ops.render.render(write_still=True)
    print("Rendered", name)
