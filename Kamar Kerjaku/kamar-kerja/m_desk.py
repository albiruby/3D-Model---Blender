"""Desk group: top, steel frame, drawer pedestal, monitor, keyboard, mouse,
mat, articulated lamp, speaker, pen cup, small potted plant."""
import math
import random
import b_lib as L
from mathutils import Vector

DESK_X0, DESK_X1 = 0.62, 2.92
DESK_Y0, DESK_Y1 = 0.04, 0.68
TOP_Z = 0.76


def build():
    L.set_collection("Desk")

    wood = L.mat("Oak", "#C08A52", rough=0.46, spec=0.5)
    wood_dark = L.mat("OakEdge", "#A9743F", rough=0.5)
    steel = L.mat("SteelBlack", "#1C1C1F", rough=0.42, metal=0.75)
    plastic = L.mat("PlasticBlack", "#232327", rough=0.52)
    plastic_soft = L.mat("PlasticSoft", "#2A2A2E", rough=0.72)
    rubber = L.mat("Rubber", "#161618", rough=0.85)
    screen = L.mat("ScreenGlass", "#1A1526", rough=0.24, coat=0.0, spec=0.40)
    bezel = L.mat("Bezel", "#141416", rough=0.35, metal=0.2)
    mat_black = L.mat("DeskMat", "#3A3A42", rough=0.92, spec=0.2)
    keycap = L.mat("Keycap", "#26262A", rough=0.55)
    keycase = L.mat("Keycase", "#1D1D20", rough=0.5)
    pot_white = L.mat("PotWhite", "#E6E1D9", rough=0.6, spec=0.45)
    soil = L.mat("Soil", "#33251B", rough=1.0)
    leaf_a = L.mat("Leaf", "#2F6B36", rough=0.55, spec=0.4)
    leaf_b = L.mat("LeafLight", "#468A41", rough=0.55, spec=0.4)
    bulb = L.mat("BulbWarm", "#FFE3B8", rough=0.2, emission="#FFD79A", emission_strength=26.0)

    dz = TOP_Z

    # ------------------------------------------------------------ desktop
    L.box("DeskTop", (DESK_X1 - DESK_X0, DESK_Y1 - DESK_Y0, 0.042),
          loc=((DESK_X0 + DESK_X1) / 2, (DESK_Y0 + DESK_Y1) / 2, dz - 0.021),
          mat_=wood, bev=0.006, seg=3)
    # thin edge banding so the top reads as a board with a rounded nose
    L.box("DeskTopLip", (DESK_X1 - DESK_X0 - 0.004, DESK_Y1 - DESK_Y0 - 0.004, 0.006),
          loc=((DESK_X0 + DESK_X1) / 2, (DESK_Y0 + DESK_Y1) / 2, dz - 0.045),
          mat_=wood_dark, bev=0.002, seg=1)

    # --------------------------------------------------------- steel frame
    t = 0.038
    fx_r = DESK_X1 - 0.045
    fy_f, fy_b = DESK_Y1 - 0.06, DESK_Y0 + 0.06
    # right trestle
    L.box("Leg_RF", (t, t, dz - 0.06), loc=(fx_r, fy_f, (dz - 0.06) / 2), mat_=steel, bev=0.004, seg=2)
    L.box("Leg_RB", (t, t, dz - 0.06), loc=(fx_r, fy_b, (dz - 0.06) / 2), mat_=steel, bev=0.004, seg=2)
    L.box("Leg_RBot", (t, fy_f - fy_b, t), loc=(fx_r, (fy_f + fy_b) / 2, 0.035), mat_=steel, bev=0.004, seg=2)
    L.box("Leg_RTop", (t, fy_f - fy_b + 0.01, t), loc=(fx_r, (fy_f + fy_b) / 2, dz - 0.065), mat_=steel, bev=0.004, seg=2)
    # rear stretcher along the wall
    L.box("Leg_Stretcher", (fx_r - 0.72, t, t), loc=((fx_r + 0.72) / 2, fy_b, 0.055), mat_=steel, bev=0.004, seg=2)
    # left trestle (mostly hidden by the pedestal)
    L.box("Leg_LF", (t, t, dz - 0.06), loc=(0.70, fy_f, (dz - 0.06) / 2), mat_=steel, bev=0.004, seg=2)
    L.box("Leg_LB", (t, t, dz - 0.06), loc=(0.70, fy_b, (dz - 0.06) / 2), mat_=steel, bev=0.004, seg=2)

    # ------------------------------------------------------ drawer pedestal
    px0, px1 = 0.60, 1.10
    py0, py1 = 0.07, 0.67
    pcz = (dz - 0.055) / 2 + 0.02
    ph = dz - 0.06
    L.box("Pedestal", (px1 - px0, py1 - py0, ph),
          loc=((px0 + px1) / 2, (py0 + py1) / 2, ph / 2 + 0.03),
          mat_=L.mat("CabinetBlack", "#26262A", rough=0.55), bev=0.006, seg=2)
    # four drawer fronts
    df_h = (ph - 0.05 - 3 * 0.013) / 4
    for i in range(4):
        z = 0.035 + 0.012 + i * (df_h + 0.013) + df_h / 2
        L.box(f"Drawer_{i}", (px1 - px0 - 0.012, 0.019, df_h),
              loc=((px0 + px1) / 2, py1 + 0.0055, z), mat_=plastic, bev=0.003, seg=2)
        L.box(f"DrawerHandle_{i}", (px1 - px0 - 0.012 - 0.20, 0.007, 0.013),
              loc=((px0 + px1) / 2, py1 + 0.0155, z + df_h / 2 - 0.026),
              mat_=rubber, bev=0.002, seg=1)
    for i, (fx, fy) in enumerate([(px0 + 0.03, py0 + 0.03), (px1 - 0.03, py0 + 0.03),
                                  (px0 + 0.03, py1 - 0.03), (px1 - 0.03, py1 - 0.03)]):
        L.cyl(f"PedFoot_{i}", 0.014, 0.03, loc=(fx, fy, 0.015), mat_=rubber, verts=16)

    # ------------------------------------------------------------- monitor
    mx, my = 1.74, 0.235
    mz = 1.045
    g = L.Group((mx, my, mz), (math.radians(3.0), 0, 0))
    L.box("MonitorBody", (0.700, 0.034, 0.400), loc=g.p((0, 0, 0)), rot=g.rot,
          mat_=bezel, bev=0.008, seg=3)
    L.box("MonitorScreen", (0.672, 0.004, 0.370), loc=g.p((0, 0.0175, 0.001)), rot=g.rot,
          mat_=screen, bev=0.002, seg=2)
    L.box("MonitorChin", (0.700, 0.036, 0.022), loc=g.p((0, 0.002, -0.211)), rot=g.rot,
          mat_=bezel, bev=0.004, seg=2)
    # stand
    L.cyl("MonBase", 0.125, 0.014, loc=(mx, 0.20, dz + 0.007), mat_=bezel, verts=56, bev=0.003)
    b = L.cyl("MonBase2", 0.105, 0.02, loc=(mx, 0.20, dz + 0.018), mat_=bezel, verts=56, bev=0.004)
    b.scale = (1.0, 0.72, 1.0)
    L.box("MonNeck", (0.085, 0.030, 0.235), loc=(mx, 0.188, dz + 0.135), mat_=bezel, bev=0.012, seg=3)
    L.box("MonNeckBack", (0.030, 0.050, 0.180), loc=(mx, 0.163, dz + 0.150), mat_=bezel, bev=0.010, seg=2)

    # -------------------------------------------------------------- desk mat
    mat_cx, mat_cy = 1.81, 0.505
    L.box("DeskMat", (0.86, 0.315, 0.005), loc=(mat_cx, mat_cy, dz + 0.0025),
          mat_=mat_black, bev=0.004, seg=2)

    # ------------------------------------------------------------- keyboard
    kx, ky = 1.58, 0.505
    base_z = dz + 0.005
    L.box("KeyboardCase", (0.442, 0.140, 0.019), loc=(kx, ky, base_z + 0.0095),
          mat_=keycase, bev=0.004, seg=2)
    cols, rows = 18, 6
    px, py = 0.0234, 0.0218
    key_w, key_d, key_h = 0.0200, 0.0186, 0.0068
    x0 = kx - (cols * px) / 2 + px / 2
    y0 = ky - (rows * py) / 2 + py / 2
    top = base_z + 0.019
    for r in range(rows):
        for c in range(cols):
            if r == rows - 1 and 5 <= c <= 10:
                continue
            L.box(f"Key_{r}_{c}", (key_w, key_d, key_h),
                  loc=(x0 + c * px, y0 + r * py, top + key_h / 2 - 0.001),
                  mat_=keycap, bev=0.0018, seg=1)
    L.box("Key_Space", (6 * px - 0.004, key_d, key_h),
          loc=(x0 + 7.5 * px, y0 + (rows - 1) * py, top + key_h / 2 - 0.001),
          mat_=keycap, bev=0.0018, seg=1)

    # ---------------------------------------------------------------- mouse
    mxs, mys = 2.19, 0.515
    ms = L.sphere("Mouse", 1.0, loc=(mxs, mys, base_z + 0.0125), scale=(0.033, 0.058, 0.020),
                  mat_=L.mat("MouseBody", "#232327", rough=0.78, spec=0.15), segs=32, rings=18)
    for v in ms.data.vertices:
        if v.co.z < -0.0135:
            v.co.z = -0.0135
    L.box("MouseSplit", (0.0012, 0.050, 0.004), loc=(mxs, mys - 0.010, base_z + 0.0345),
          mat_=rubber)
    L.cyl("MouseWheel", 0.006, 0.010, loc=(mxs, mys - 0.032, base_z + 0.0325),
          rot=(0, math.pi / 2, 0), mat_=L.mat("Wheel", "#3C3C44", rough=0.6), verts=16)

    # ----------------------------------------------------------- desk lamp
    lamp_base = (2.66, 0.245, dz)
    L.cyl("LampBase", 0.072, 0.020, loc=(lamp_base[0], lamp_base[1], dz + 0.010),
          mat_=plastic, verts=48, bev=0.004)
    L.cyl("LampBaseCap", 0.040, 0.026, loc=(lamp_base[0], lamp_base[1], dz + 0.028),
          mat_=plastic, verts=32, bev=0.005)
    J0 = Vector((2.660, 0.245, dz + 0.046))
    J1 = Vector((2.598, 0.315, 1.205))
    J2 = Vector((2.318, 0.430, 1.238))
    for off in (-0.020, 0.020):
        o = Vector((0, off, 0))
        L.rod(f"LampArm1_{off}", J0 + o, J1 + o, 0.0065, plastic, verts=14)
        L.rod(f"LampArm2_{off}", J1 + o, J2 + o, 0.0065, plastic, verts=14)
    # springs
    L.rod("LampSpring1", J0 + Vector((0, 0.014, 0.02)), J1 + Vector((0, 0.014, -0.01)), 0.0018,
          L.mat("SpringSteel", "#8A8A92", rough=0.35, metal=0.9), verts=8)
    L.rod("LampSpring2", J1 + Vector((0, 0.014, 0.01)), J2 + Vector((0, 0.014, -0.02)), 0.0018,
          L.mat("SpringSteel2", "#8A8A92", rough=0.35, metal=0.9), verts=8)
    for nm, J in (("J0", J0), ("J1", J1), ("J2", J2)):
        L.cyl(f"LampJoint_{nm}", 0.017, 0.062, loc=tuple(J), rot=(math.pi / 2, 0, 0),
              mat_=plastic, verts=28, bev=0.003)
        L.cyl(f"LampJointCap_{nm}", 0.009, 0.070, loc=tuple(J), rot=(math.pi / 2, 0, 0),
              mat_=steel, verts=20)
    # shade: wide mouth pointing down at the desk, narrow end on J2
    mouth = Vector((2.185, 0.395, 1.075))
    L.rod("LampShade", mouth, J2, 0.090, plastic, verts=48, taper=0.030)
    L.torus("LampShadeRim", 0.088, 0.006, loc=tuple(mouth), mat_=plastic,
            major=40, minor=8)
    L.sphere("LampBulb", 0.030, loc=tuple(mouth + Vector((0.010, -0.004, 0.045))), mat_=bulb, segs=20, rings=12)
    L.cyl("LampShadeCap", 0.031, 0.020, loc=tuple(J2), mat_=plastic, verts=24, bev=0.003)

    # ------------------------------------------------------------- speaker
    gs = L.Group((2.40, 0.195, dz), (0, 0, math.radians(-11)))
    L.box("SpeakerBody", (0.132, 0.150, 0.212), loc=gs.p((0, 0.075, 0.106)), rot=gs.rot,
          mat_=plastic_soft, bev=0.006, seg=3)
    L.box("SpeakerBaffle", (0.132, 0.010, 0.212), loc=gs.p((0, 0.148, 0.106)), rot=gs.rot,
          mat_=L.mat("Baffle", "#1A1A1D", rough=0.75))
    L.cyl("SpeakerWoofer", 0.050, 0.014, loc=gs.p((0, 0.152, 0.082)), rot=gs.r((math.pi / 2, 0, 0)),
          mat_=L.mat("Cone", "#111113", rough=0.9), verts=40, bev=0.002)
    L.cyl("SpeakerWooferCap", 0.019, 0.010, loc=gs.p((0, 0.158, 0.082)), rot=gs.r((math.pi / 2, 0, 0)),
          mat_=steel, verts=24)
    L.cyl("SpeakerTweeter", 0.022, 0.010, loc=gs.p((0, 0.153, 0.157)), rot=gs.r((math.pi / 2, 0, 0)),
          mat_=L.mat("Cone2", "#131316", rough=0.9), verts=28)

    # -------------------------------------------------------------- pen cup
    cxp, cyp = 1.20, 0.225
    L.cyl("PenCup", 0.042, 0.108, loc=(cxp, cyp, dz + 0.054), mat_=plastic_soft, verts=36, bev=0.004)
    L.cyl("PenCupInner", 0.036, 0.004, loc=(cxp, cyp, dz + 0.104), mat_=rubber, verts=32)
    random.seed(7)
    pens = ["#222226", "#1B1B1E", "#31313A", "#8A1F1F", "#242428", "#2E2E36"]
    for i in range(6):
        a = random.uniform(0, math.tau)
        rr = random.uniform(0.0, 0.020)
        tilt = random.uniform(0.04, 0.17)
        base = Vector((cxp + math.cos(a) * rr, cyp + math.sin(a) * rr, dz + 0.045))
        tip = base + Vector((math.cos(a) * tilt, math.sin(a) * tilt, 0.155))
        L.rod(f"Pen_{i}", base, tip, 0.0042, L.mat(f"Pen{i}", pens[i], rough=0.45), verts=10)

    # ------------------------------------------------------- small desk plant
    ppx, ppy = 0.95, 0.245
    L.cyl("DeskPot", 0.058, 0.104, loc=(ppx, ppy, dz + 0.052), mat_=pot_white, verts=36,
          r2=0.050, bev=0.004)
    L.cyl("DeskSoil", 0.052, 0.006, loc=(ppx, ppy, dz + 0.100), mat_=soil, verts=32)
    random.seed(3)
    for i in range(14):
        a = (i / 14.0) * math.tau + random.uniform(-0.15, 0.15)
        rr = random.uniform(0.012, 0.040)
        hgt = random.uniform(0.075, 0.175)
        out = random.uniform(0.030, 0.085)
        base = Vector((ppx + math.cos(a) * rr, ppy + math.sin(a) * rr, dz + 0.098))
        tip = base + Vector((math.cos(a) * out, math.sin(a) * out, hgt))
        L.rod(f"Stem_{i}", base, tip, 0.0016, leaf_a, verts=6)
        lf = L.leaf(f"LeafD_{i}", 0.072, 0.044, loc=tuple(tip),
                    rot=(random.uniform(-0.5, 0.5), random.uniform(-0.6, 0.6), a),
                    mat_=leaf_b if i % 2 else leaf_a, curl=0.35)
