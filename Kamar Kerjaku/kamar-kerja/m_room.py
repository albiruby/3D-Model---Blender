"""Room shell: walls, floor tiles, ceiling, window + venetian blinds, door, bed."""
import math
import b_lib as L

W, D, H = 3.70, 4.40, 2.75          # room inner size
WT = 0.10                           # wall thickness

# window opening (left wall, on the y axis)
WIN_Y0, WIN_Y1 = 0.45, 2.20
WIN_Z0, WIN_Z1 = 0.62, 2.36

# door opening (right wall)
DOOR_Y0, DOOR_Y1 = 0.60, 1.50
DOOR_Z1 = 2.10


def build():
    L.set_collection("Room")

    wall = L.mat("Wall", "#E9E1D5", rough=0.94, spec=0.35)
    wall_side = L.mat("WallSide", "#E3DACD", rough=0.94, spec=0.35)
    base = L.mat("Baseboard", "#D5CBBD", rough=0.6, spec=0.4)
    floor_mat = L.mat("FloorTile", "#E3D8C8", rough=0.34, spec=0.55, coat=0.05)
    grout = L.mat("Grout", "#C2B2A0", rough=0.85)
    dark = L.mat("FrameBlack", "#1B1B1D", rough=0.6, metal=0.25)
    blind = L.mat("Blind", "#202023", rough=0.62, metal=0.15)
    blind_w = L.mat("BlindWand", "#2A2A2E", rough=0.55, metal=0.2)
    glass = L.mat("Glass", "#EAF2F8", rough=0.03, transmission=1.0, ior=1.45)
    sky = L.mat("Sky", "#D6E6F5", rough=1.0, emission="#D6E6F5", emission_strength=3.2)
    bush = L.mat("Bush", "#4E7A46", rough=1.0, emission="#6E9A5F", emission_strength=0.55)
    door_mat = L.mat("Door", "#D9D3C9", rough=0.55, spec=0.5)
    sill = L.mat("Sill", "#E4DDD3", rough=0.4)
    metal_black = L.mat("MetalBlack", "#1E1E20", rough=0.38, metal=0.85)
    bed_base = L.mat("BedBase", "#44424B", rough=0.88)
    duvet = L.mat("Duvet", "#5A5763", rough=0.96, spec=0.2)
    sheet = L.mat("Sheet", "#767380", rough=0.96, spec=0.2)

    # ---------------------------------------------------------------- floor
    L.set_collection("Room")
    nx, ny = 6, 7
    gap = 0.007
    tw, td = W / nx, D / ny
    L.box("FloorBase", (W, D, 0.05), loc=(W / 2, D / 2, -0.038), mat_=grout)
    for i in range(nx):
        for j in range(ny):
            L.box(f"Tile_{i}_{j}", (tw - gap, td - gap, 0.012),
                  loc=((i + 0.5) * tw, (j + 0.5) * td, -0.006),
                  mat_=floor_mat, bev=0.0015, seg=1)

    # ---------------------------------------------------------- back wall
    L.box("WallBack", (W + 2 * WT, WT, H + 0.12),
          loc=(W / 2, -WT / 2, (H + 0.12) / 2 - 0.01), mat_=wall)

    # --------------------------------------------------------- front wall
    L.box("WallFront", (W + 2 * WT, WT, H + 0.12),
          loc=(W / 2, D + WT / 2, (H + 0.12) / 2 - 0.01), mat_=wall)

    # ---------------------------------------------------------- left wall
    # four pieces around the window opening
    L.box("WallL_bot", (WT, D, WIN_Z0),
          loc=(-WT / 2, D / 2, WIN_Z0 / 2), mat_=wall_side)
    L.box("WallL_top", (WT, D, H - WIN_Z1),
          loc=(-WT / 2, D / 2, (H + WIN_Z1) / 2), mat_=wall_side)
    L.box("WallL_front", (WT, WIN_Y0, WIN_Z1 - WIN_Z0),
          loc=(-WT / 2, WIN_Y0 / 2, (WIN_Z0 + WIN_Z1) / 2), mat_=wall_side)
    L.box("WallL_back", (WT, D - WIN_Y1, WIN_Z1 - WIN_Z0),
          loc=(-WT / 2, (D + WIN_Y1) / 2, (WIN_Z0 + WIN_Z1) / 2), mat_=wall_side)

    # --------------------------------------------------------- right wall
    L.box("WallR_front", (WT, DOOR_Y0, H),
          loc=(W + WT / 2, DOOR_Y0 / 2, H / 2), mat_=wall_side)
    L.box("WallR_back", (WT, D - DOOR_Y1, H),
          loc=(W + WT / 2, (D + DOOR_Y1) / 2, H / 2), mat_=wall_side)
    L.box("WallR_top", (WT, DOOR_Y1 - DOOR_Y0, H - DOOR_Z1),
          loc=(W + WT / 2, (DOOR_Y0 + DOOR_Y1) / 2, (H + DOOR_Z1) / 2),
          mat_=wall_side)

    # ------------------------------------------------------------- ceiling
    L.box("Ceiling", (W + 2 * WT, D + 2 * WT, 0.10),
          loc=(W / 2, D / 2, H + 0.05), mat_=wall)

    # ----------------------------------------------------------- baseboard
    bh, bt = 0.085, 0.018
    L.box("Base_Back", (W, bt, bh), loc=(W / 2, bt / 2, bh / 2), mat_=base, bev=0.002, seg=1)
    L.box("Base_Left", (bt, D, bh), loc=(bt / 2, D / 2, bh / 2), mat_=base, bev=0.002, seg=1)
    L.box("Base_Front", (W, bt, bh), loc=(W / 2, D - bt / 2, bh / 2), mat_=base, bev=0.002, seg=1)
    L.box("Base_R0", (bt, DOOR_Y0, bh), loc=(W - bt / 2, DOOR_Y0 / 2, bh / 2), mat_=base, bev=0.002, seg=1)
    L.box("Base_R1", (bt, D - DOOR_Y1, bh), loc=(W - bt / 2, (D + DOOR_Y1) / 2, bh / 2), mat_=base, bev=0.002, seg=1)

    # -------------------------------------------------------------- window
    wy = (WIN_Y0 + WIN_Y1) / 2
    wz = (WIN_Z0 + WIN_Z1) / 2
    ww = WIN_Y1 - WIN_Y0
    wh = WIN_Z1 - WIN_Z0
    fw = 0.055
    fd = 0.10
    fx = -0.048

    L.box("WinFrame_T", (fd, ww, fw), loc=(fx, wy, WIN_Z1 - fw / 2), mat_=dark, bev=0.004, seg=2)
    L.box("WinFrame_B", (fd, ww, fw), loc=(fx, wy, WIN_Z0 + fw / 2), mat_=dark, bev=0.004, seg=2)
    L.box("WinFrame_F", (fd, fw, wh), loc=(fx, WIN_Y0 + fw / 2, wz), mat_=dark, bev=0.004, seg=2)
    L.box("WinFrame_K", (fd, fw, wh), loc=(fx, WIN_Y1 - fw / 2, wz), mat_=dark, bev=0.004, seg=2)
    L.box("WinMullion", (0.05, 0.035, wh), loc=(-0.055, WIN_Y0 + ww * 0.62, wz), mat_=dark, bev=0.003, seg=1)

    L.box("WindowGlass", (0.006, ww - 0.02, wh - 0.02), loc=(-0.058, wy, wz),
          mat_=glass).visible_shadow = False

    # window sill (projects into the room)
    L.box("Sill", (0.155, ww + 0.09, 0.028), loc=(-0.03, wy, WIN_Z0 - 0.014),
          mat_=sill, bev=0.004, seg=2)

    # outside backdrop: bright sky + a soft green foliage mass.
    # `visible_shadow=False` keeps them out of the sun's way so daylight
    # still rakes through the venetian blinds into the room.
    sky_o = L.box("OutsideSky", (0.02, 5.0, 5.0), loc=(-1.10, 1.30, 1.60), mat_=sky)
    sky_o.visible_shadow = False
    bush_o = L.box("OutsideBush", (0.02, 3.4, 1.70), loc=(-1.85, 1.20, 0.55), mat_=bush, bev=0.02, seg=2)
    bush_o.visible_shadow = False
    bush2_o = L.box("OutsideBush2", (0.02, 1.35, 2.4), loc=(-2.02, 0.30, 1.10), mat_=bush, bev=0.02, seg=2)
    bush2_o.visible_shadow = False

    # ---------------------------------------------------------- venetian blinds
    n = 20
    z_top, z_bot = WIN_Z1 - 0.10, WIN_Z0 + 0.055
    step = (z_top - z_bot) / (n - 1)
    slant = math.radians(34)
    for i in range(n):
        L.box(f"Slat_{i:02d}", (0.088, ww - 0.045, 0.0045),
              loc=(-0.036, wy, z_top - i * step), rot=(0, slant, 0),
              mat_=blind, bev=0.0008, seg=1)

    L.box("BlindHead", (0.10, ww - 0.02, 0.052), loc=(-0.036, wy, z_top + 0.035),
          mat_=blind, bev=0.004, seg=2)
    L.box("BlindRail", (0.092, ww - 0.045, 0.016), loc=(-0.036, wy, z_bot - 0.010),
          mat_=blind, bev=0.003, seg=2)
    for k, yy in enumerate((WIN_Y0 + 0.30, WIN_Y1 - 0.30)):
        L.box(f"BlindTape_{k}", (0.0015, 0.013, z_top - z_bot + 0.02),
              loc=(0.003, yy, (z_top + z_bot) / 2), mat_=blind_w)
    L.cyl("BlindWand", 0.0045, 0.62, loc=(0.008, WIN_Y1 - 0.19, z_top - 0.33), mat_=blind_w, verts=12)
    L.sphere("BlindWandTip", 0.009, loc=(0.008, WIN_Y1 - 0.19, z_top - 0.645), mat_=blind_w, scale=(0.6, 1, 1))

    # ---------------------------------------------------------------- door
    dy = (DOOR_Y0 + DOOR_Y1) / 2
    dw = DOOR_Y1 - DOOR_Y0
    # casing on the room side
    L.box("DoorCasing_T", (0.026, dw + 0.10, 0.075),
          loc=(W - 0.012, dy, DOOR_Z1 + 0.010), mat_=base, bev=0.004, seg=2)
    L.box("DoorCasing_F", (0.026, 0.055, DOOR_Z1 + 0.05),
          loc=(W - 0.012, DOOR_Y0 - 0.027, (DOOR_Z1 + 0.05) / 2), mat_=base, bev=0.004, seg=2)
    L.box("DoorCasing_K", (0.026, 0.055, DOOR_Z1 + 0.05),
          loc=(W - 0.012, DOOR_Y1 + 0.027, (DOOR_Z1 + 0.05) / 2), mat_=base, bev=0.004, seg=2)

    # leaf
    L.box("DoorLeaf", (0.045, dw - 0.035, DOOR_Z1 - 0.02),
          loc=(W + 0.052, dy, (DOOR_Z1 - 0.02) / 2), mat_=door_mat, bev=0.004, seg=2)
    # shallow vertical shadow groove
    L.box("DoorGroove", (0.048, 0.008, DOOR_Z1 - 0.30),
          loc=(W + 0.052, DOOR_Y0 + 0.115, (DOOR_Z1 - 0.30) / 2 + 0.14), mat_=base)

    # handle (room side, hinge on the back jamb)
    hy, hz = DOOR_Y0 + 0.085, 1.02
    L.cyl("HandlePlate", 0.027, 0.016, loc=(W + 0.020, hy, hz), rot=(0, math.pi / 2, 0),
          mat_=metal_black, verts=32, bev=0.002)
    L.rod("HandleLever", (W + 0.014, hy, hz), (W - 0.045, hy + 0.012, hz - 0.005),
          0.011, metal_black, verts=16, taper=0.008)
    L.sphere("HandleEnd", 0.012, loc=(W - 0.048, hy + 0.013, hz - 0.006), mat_=metal_black)
    L.cyl("DoorLock", 0.015, 0.012, loc=(W + 0.020, hy, hz - 0.10), rot=(0, math.pi / 2, 0),
          mat_=metal_black, verts=24)

    # ----------------------------------------------------------------- bed
    L.set_collection("Bed")
    bx = 0.60
    L.box("BedFrame", (1.16, 1.84, 0.28), loc=(bx, 3.04, 0.16), mat_=bed_base, bev=0.018, seg=3)
    L.box("Mattress", (1.12, 1.80, 0.24), loc=(bx, 3.04, 0.42), mat_=sheet, bev=0.055, seg=4)
    L.box("Duvet", (1.19, 1.42, 0.15), loc=(bx, 3.22, 0.545), mat_=duvet, bev=0.065, seg=4)
    L.box("DuvetDrape", (1.22, 1.46, 0.14), loc=(bx, 3.22, 0.470), mat_=duvet, bev=0.055, seg=4)
    L.box("DuvetFold", (1.19, 0.34, 0.10), loc=(bx, 2.73, 0.575), rot=(0.12, 0, 0),
          mat_=duvet, bev=0.045, seg=3)
    L.box("Pillow", (0.56, 0.34, 0.15), loc=(bx + 0.26, 3.70, 0.585), rot=(0, 0, 0.06),
          mat_=sheet, bev=0.06, seg=4)
    L.box("Pillow2", (0.56, 0.34, 0.15), loc=(bx - 0.28, 3.72, 0.585), rot=(0.04, 0, -0.05),
          mat_=sheet, bev=0.06, seg=4)
    L.box("Headboard", (1.22, 0.07, 0.62), loc=(bx, 3.94, 0.62), mat_=bed_base, bev=0.02, seg=3)
