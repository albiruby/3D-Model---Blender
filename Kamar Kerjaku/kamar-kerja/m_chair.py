"""Office chair: mesh back, cushion, armrests, gas lift, 5-star base, casters."""
import math
import b_lib as L
from mathutils import Vector, Matrix, Euler

CX, CY = 1.56, 1.22
YAW = math.radians(-15.0)
M = Matrix.Translation(Vector((CX, CY, 0.0))) @ Matrix.Rotation(YAW, 4, 'Z')


def P(x, y, z):
    return tuple(M @ Vector((x, y, z)))


def R(rx=0.0, ry=0.0, rz=0.0):
    m = M.to_3x3() @ Euler((rx, ry, rz), 'XYZ').to_matrix()
    return tuple(m.to_euler('XYZ'))


def rounded_loop(w, h, r, zc, y, seg=7):
    """Points of a rounded rectangle in the local X-Z plane."""
    pts = []
    hw, hh = w / 2 - r, h / 2 - r
    corners = [(hw, hh, 0), (-hw, hh, math.pi / 2),
               (-hw, -hh, math.pi), (hw, -hh, 3 * math.pi / 2)]
    for cx, cz, a0 in corners:
        for i in range(seg + 1):
            a = a0 + (math.pi / 2) * i / seg
            pts.append((cx + r * math.cos(a), y, zc + cz + r * math.sin(a)))
    pts.append(pts[0])
    return pts


def build():
    L.set_collection("Chair")
    shell = L.mat("ChairShell", "#191A1D", rough=0.66, spec=0.32)
    mesh = L.mat("ChairMesh", "#1B1B1E", rough=0.88, spec=0.2)
    cushion = L.mat("Cushion", "#17171A", rough=0.86, spec=0.2)
    metal = L.mat("ChairMetal", "#2E2E34", rough=0.42, metal=0.85)
    rubber = L.mat("CasterRubber", "#111113", rough=0.72)

    # ------------------------------------------------------------ seat
    L.box("SeatCushion", (0.500, 0.480, 0.080), loc=P(0, 0.0, 0.470), rot=R(0.035, 0, 0),
          mat_=cushion, bev=0.030, seg=4)
    L.box("SeatPlate", (0.430, 0.400, 0.028), loc=P(0, 0.0, 0.418), rot=R(0.035, 0, 0),
          mat_=shell, bev=0.010, seg=2)
    L.box("SeatLip", (0.470, 0.450, 0.020), loc=P(0, 0.0, 0.438), rot=R(0.035, 0, 0),
          mat_=shell, bev=0.009, seg=2)

    # --------------------------------------------------------- backrest
    bz = 0.80
    back_y = 0.245
    L.curve_tube("BackFrame", [P(*p) for p in rounded_loop(0.435, 0.500, 0.072, bz, back_y)],
                 0.0135, shell, res=8)
    # perforated mesh panel (real lattice geometry)
    L.grid_panel("BackMesh", 0.392, 0.458, 38, 46, loc=P(0, back_y - 0.004, bz),
                 rot=R(-0.10, 0, 0), mat_=mesh, thickness=0.0013)
    # lumbar band
    L.box("Lumbar", (0.360, 0.035, 0.030), loc=P(0, back_y - 0.012, bz - 0.150),
          rot=R(-0.10, 0, 0), mat_=shell, bev=0.010, seg=3)
    # back upright / spine connecting to the seat plate
    L.box("BackSpine", (0.075, 0.045, 0.300), loc=P(0, back_y - 0.020, 0.560),
          rot=R(-0.05, 0, 0), mat_=shell, bev=0.014, seg=3)

    # --------------------------------------------------------- armrests
    for sx in (-1, 1):
        L.box(f"ArmPost_{sx}", (0.045, 0.070, 0.150), loc=P(sx * 0.232, 0.005, 0.545),
              rot=R(0, 0, 0), mat_=shell, bev=0.012, seg=3)
        L.box(f"ArmPad_{sx}", (0.080, 0.255, 0.038), loc=P(sx * 0.240, 0.010, 0.630),
              rot=R(0, 0, 0), mat_=cushion, bev=0.017, seg=4)

    # ----------------------------------------------------------- gas lift
    L.cyl("GasLift", 0.0235, 0.220, loc=P(0, 0, 0.310), rot=R(), mat_=metal, verts=28, bev=0.002)
    L.cyl("LiftShroud", 0.036, 0.150, loc=P(0, 0, 0.240), rot=R(), mat_=shell, verts=32, bev=0.004)
    L.box("Mech", (0.150, 0.150, 0.055), loc=P(0, 0, 0.398), rot=R(), mat_=shell, bev=0.010, seg=2)

    # ------------------------------------------------------- 5-star base
    L.cyl("Hub", 0.052, 0.075, loc=P(0, 0, 0.130), rot=R(), mat_=shell, verts=28, bev=0.006)
    for i in range(5):
        a = YAW + i * math.tau / 5 + 0.35
        ca, sa = math.cos(a), math.sin(a)
        L.box(f"BaseArm_{i}", (0.330, 0.060, 0.030),
              loc=P(ca * 0.165, sa * 0.165, 0.100), rot=R(0, 0, a),
              mat_=shell, bev=0.012, seg=2)
        # caster
        wx, wy = ca * 0.312, sa * 0.312
        L.cyl(f"CasterStem_{i}", 0.010, 0.055, loc=P(wx, wy, 0.070), rot=R(), mat_=shell, verts=12)
        L.box(f"CasterCage_{i}", (0.050, 0.026, 0.040), loc=P(wx, wy, 0.043),
              rot=R(0, 0, a), mat_=shell, bev=0.010, seg=2)
        for s in (-1, 1):
            off = 0.017 * s
            px = wx - sa * off
            py = wy + ca * off
            L.cyl(f"CasterWheel_{i}_{s}", 0.029, 0.016,
                  loc=P(px, py, 0.029), rot=R(0, math.pi / 2, a + math.pi / 2),
                  mat_=rubber, verts=24, bev=0.004)
