"""Floating shelf and everything standing on it: trailing plant, books,
a small mecha figure and a black storage box."""
import math
import random
import b_lib as L
from mathutils import Vector

SHELF_X0, SHELF_X1 = 0.95, 3.02
SHELF_Y0, SHELF_Y1 = 0.006, 0.228
SHELF_TOP = 1.638


def _leaf(name, loc, rx, rz, mat, scale=(0.025, 0.006, 0.033), ry=0.0):
    # scale[0] ~ half width, scale[2] ~ half length
    return L.leaf(name, scale[2] * 2.0, scale[0] * 2.0, loc=loc,
                  rot=(rx, ry, rz), mat_=mat, curl=0.30)


def build():
    L.set_collection("Shelf")
    wood = L.mat("Oak", "#C08A52", rough=0.46, spec=0.5)
    steel = L.mat("SteelBlack", "#1C1C1F", rough=0.42, metal=0.75)
    white_pot = L.mat("PotWhite", "#E6E1D9", rough=0.6, spec=0.45)
    soil = L.mat("Soil", "#33251B", rough=1.0)
    leaf_a = L.mat("Leaf", "#2F6B36", rough=0.55, spec=0.4)
    leaf_b = L.mat("LeafLight", "#468A41", rough=0.55, spec=0.4)
    page = L.mat("Paper", "#E4DBC8", rough=0.92)
    box_black = L.mat("BoxBlack", "#1F1F22", rough=0.55, metal=0.25)
    steel2 = L.mat("SteelTrim", "#6A6A72", rough=0.35, metal=0.9)

    # --------------------------------------------------------------- board
    L.box("ShelfBoard", (SHELF_X1 - SHELF_X0, SHELF_Y1 - SHELF_Y0, 0.038),
          loc=((SHELF_X0 + SHELF_X1) / 2, (SHELF_Y0 + SHELF_Y1) / 2, SHELF_TOP - 0.019),
          mat_=wood, bev=0.005, seg=3)
    L.box("ShelfBracket", (SHELF_X1 - SHELF_X0 - 0.10, 0.055, 0.030),
          loc=((SHELF_X0 + SHELF_X1) / 2, 0.035, SHELF_TOP - 0.050), mat_=steel,
          bev=0.004, seg=1)

    # ------------------------------------------------------- trailing plant
    px, py = 1.135, 0.112
    L.cyl("ShelfPot", 0.057, 0.138, loc=(px, py, SHELF_TOP + 0.069),
          mat_=white_pot, verts=40, r2=0.076, bev=0.004)
    L.cyl("ShelfPotRim", 0.0785, 0.014, loc=(px, py, SHELF_TOP + 0.132),
          mat_=white_pot, verts=40, bev=0.003)
    L.cyl("ShelfSoil", 0.070, 0.008, loc=(px, py, SHELF_TOP + 0.136), mat_=soil, verts=36)

    random.seed(11)
    # crown foliage
    for i in range(26):
        a = (i / 26.0) * math.tau + 0.25
        rr = random.uniform(0.008, 0.058)
        h = random.uniform(0.145, 0.240)
        out = random.uniform(0.015, 0.085)
        base = Vector((px + math.cos(a) * rr, py + math.sin(a) * rr, SHELF_TOP + 0.140))
        tip = base + Vector((math.cos(a) * out, math.sin(a) * out * 0.7, h - 0.14))
        L.rod(f"SVine_{i}", base, tip, 0.0018, leaf_a, verts=6)
        s = random.uniform(0.75, 1.15)
        _leaf(f"SLeaf_{i}", tuple(tip), random.uniform(-0.4, 0.4), a + math.pi / 2,
              leaf_b if i % 3 else leaf_a,
              scale=(0.024 * s, 0.005, 0.031 * s), ry=random.uniform(-0.9, 0.9))

    # hanging vines in front of the board
    vine_specs = [(-0.055, 1.750, 1.055, 0.0), (0.030, 1.755, 1.150, 0.35),
                  (-0.005, 1.730, 1.290, -0.30), (0.070, 1.740, 1.195, 0.6)]
    for vi, (dx, z_start, z_end, xdrift) in enumerate(vine_specs):
        p0 = Vector((px + dx, 0.145, z_start))
        p1 = Vector((px + dx * 1.9 + xdrift * 0.05, 0.248, (z_start + z_end) / 2 + 0.05))
        p2 = Vector((px + dx * 1.4 + xdrift * 0.10, 0.240, z_end))
        pts = [tuple(L.bez(p0, p1, p2, t / 18.0)) for t in range(19)]
        L.curve_tube(f"HangVine_{vi}", pts, 0.0020, leaf_a, res=6)
        for k in range(1, 15):
            t = k / 15.0 + random.uniform(-0.02, 0.02)
            pos = L.bez(p0, p1, p2, t)
            side = 1 if k % 2 else -1
            off = random.uniform(0.012, 0.032) * side
            leaf_pos = (pos[0] + off, pos[1] - 0.004 + random.uniform(-0.012, 0.012),
                        pos[2] + random.uniform(-0.012, 0.012))
            s = random.uniform(0.7, 1.2)
            _leaf(f"HLeaf_{vi}_{k}", leaf_pos, random.uniform(-0.4, 0.4),
                  random.uniform(-0.6, 0.6), leaf_b if k % 3 else leaf_a,
                  scale=(0.021 * s, 0.005, 0.028 * s), ry=random.uniform(-1.0, 1.0))

    # ---------------------------------------------------------------- books
    bx = 1.325
    books = [(0.030, 0.250, "#1E2230", 0.0), (0.046, 0.272, "#121216", 0.0),
             (0.026, 0.232, "#3D4350", 0.0), (0.040, 0.262, "#182028", 0.0),
             (0.030, 0.240, "#2A3040", -0.19)]
    for i, (th, hh, col, lean) in enumerate(books):
        m = L.mat(f"Book{i}", col, rough=0.62, spec=0.4)
        zc = SHELF_TOP + hh / 2 * math.cos(lean) + th / 2 * abs(math.sin(lean))
        xc = bx + th / 2 - math.sin(lean) * hh / 2
        L.box(f"Book_{i}", (th, 0.156, hh), loc=(xc, 0.088, zc),
              rot=(0, lean, 0), mat_=m, bev=0.0022, seg=2)
        # pale page block under the cover boards
        L.box(f"Pages_{i}", (th - 0.006, 0.148, hh - 0.004),
              loc=(xc, 0.086, zc - 0.002), rot=(0, lean, 0), mat_=page,
              bev=0.001, seg=1)
        if i in (1, 3):
            L.box(f"Spine_{i}", (th * 0.55, 0.003, hh - 0.055),
                  loc=(xc, 0.1668, zc + 0.010), rot=(0, lean, 0), mat_=steel2,
                  bev=0.001, seg=1)
        bx += th + 0.006

    # ------------------------------------------------------------- mecha
    _mecha(2.045, 0.098, SHELF_TOP)

    # --------------------------------------------------------- storage box
    bxc, byc = 2.645, 0.112
    L.box("StorageBody", (0.352, 0.176, 0.086), loc=(bxc, byc, SHELF_TOP + 0.047),
          mat_=box_black, bev=0.008, seg=2)
    L.box("StorageLid", (0.360, 0.184, 0.032), loc=(bxc, byc, SHELF_TOP + 0.104),
          mat_=box_black, bev=0.008, seg=2)
    L.box("StorageHandle", (0.086, 0.010, 0.018), loc=(bxc, byc + 0.092, SHELF_TOP + 0.104),
          mat_=steel2, bev=0.003, seg=1)
    L.box("StorageLatch", (0.026, 0.008, 0.030), loc=(bxc, byc + 0.090, SHELF_TOP + 0.062),
          mat_=steel2, bev=0.002, seg=1)
    for i, (sx, sy) in enumerate([(-0.15, -0.07), (0.15, -0.07), (-0.15, 0.07), (0.15, 0.07)]):
        L.box(f"StorageFoot_{i}", (0.030, 0.020, 0.006),
              loc=(bxc + sx, byc + sy, SHELF_TOP + 0.003), mat_=steel2)


def _mecha(bx, by, bz):
    pale = L.mat("MechaPale", "#CFC9D6", rough=0.5, spec=0.5)
    dark = L.mat("MechaDark", "#3A3350", rough=0.45, metal=0.35)
    mid = L.mat("MechaMid", "#8C86A0", rough=0.5, metal=0.2)
    gold = L.mat("MechaGold", "#C9A24B", rough=0.35, metal=0.75)
    eye = L.mat("MechaEye", "#7BE8D2", rough=0.2, emission="#7BE8D2", emission_strength=3.0)

    def P(x, y, z):
        return (bx + x, by + y, bz + z)

    for s in (-1, 1):
        L.box(f"Foot_{s}", (0.032, 0.058, 0.014), loc=P(s * 0.022, 0.008, 0.007), mat_=pale, bev=0.004)
        L.box(f"Toe_{s}", (0.030, 0.018, 0.012), loc=P(s * 0.022, 0.040, 0.008), mat_=dark, bev=0.003)
        L.box(f"Shin_{s}", (0.025, 0.032, 0.060), loc=P(s * 0.022, 0.002, 0.047), mat_=pale, bev=0.005)
        L.box(f"ShinSide_{s}", (0.026, 0.010, 0.040), loc=P(s * 0.022, 0.020, 0.050), mat_=dark, bev=0.003)
        L.sphere(f"Knee_{s}", 0.0135, loc=P(s * 0.022, 0.002, 0.084), mat_=mid, segs=14, rings=9)
        L.box(f"Thigh_{s}", (0.028, 0.034, 0.050), loc=P(s * 0.022, 0.0, 0.109), mat_=pale, bev=0.005)
        L.box(f"Knee_{s}b", (0.020, 0.016, 0.026), loc=P(s * 0.022, 0.020, 0.086), mat_=dark, bev=0.004)

    L.box("Skirt", (0.074, 0.050, 0.030), loc=P(0, 0, 0.142), mat_=dark, bev=0.006)
    L.box("Waist", (0.058, 0.038, 0.024), loc=P(0, 0, 0.156), mat_=mid, bev=0.005)
    L.box("Torso", (0.070, 0.044, 0.058), loc=P(0, 0, 0.191), mat_=pale, bev=0.008)
    L.box("ChestVent", (0.046, 0.012, 0.016), loc=P(0, 0.026, 0.198), mat_=gold, bev=0.003)
    L.box("Abdomen", (0.040, 0.032, 0.018), loc=P(0, 0, 0.166), mat_=dark, bev=0.004)
    L.box("Backpack", (0.052, 0.028, 0.050), loc=P(0, -0.034, 0.204), mat_=dark, bev=0.006)
    for s in (-1, 1):
        L.cyl(f"Thruster_{s}", 0.009, 0.030, loc=P(s * 0.018, -0.040, 0.170), mat_=mid, verts=14)
        L.cyl(f"Saber_{s}", 0.0045, 0.070, loc=P(s * 0.030, -0.036, 0.232),
              rot=(0.18, 0, s * 0.22), mat_=mid, verts=10)
        # shoulders / arms
        L.box(f"Shoulder_{s}", (0.032, 0.038, 0.032), loc=P(s * 0.052, 0, 0.211), mat_=pale, bev=0.007)
        L.box(f"ShoulderTop_{s}", (0.034, 0.026, 0.012), loc=P(s * 0.052, 0, 0.228), mat_=dark, bev=0.004)
        L.cyl(f"UpperArm_{s}", 0.0105, 0.040, loc=P(s * 0.052, 0.002, 0.183), mat_=mid, verts=14)
        L.sphere(f"Elbow_{s}", 0.0115, loc=P(s * 0.052, 0.002, 0.162), mat_=dark, segs=12, rings=8)
        L.box(f"Forearm_{s}", (0.023, 0.027, 0.044), loc=P(s * 0.052, 0.006, 0.140), mat_=pale, bev=0.005)
        L.box(f"Hand_{s}", (0.019, 0.021, 0.018), loc=P(s * 0.052, 0.010, 0.116), mat_=mid, bev=0.004)

    L.box("Head", (0.029, 0.031, 0.030), loc=P(0, 0.002, 0.242), mat_=pale, bev=0.006)
    L.box("Visor", (0.024, 0.004, 0.007), loc=P(0, 0.019, 0.244), mat_=eye, bev=0.001)
    L.box("HelmCrest", (0.008, 0.020, 0.014), loc=P(0, 0.006, 0.262), mat_=gold, bev=0.002)
    for s in (-1, 1):
        L.box(f"VFin_{s}", (0.026, 0.005, 0.006), loc=P(s * 0.020, 0.010, 0.256),
              rot=(0, 0, s * 0.42), mat_=gold, bev=0.001)
    L.box("Chin", (0.014, 0.010, 0.008), loc=P(0, 0.018, 0.232), mat_=dark, bev=0.002)
