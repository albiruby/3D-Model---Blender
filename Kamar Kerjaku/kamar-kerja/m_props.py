"""Loose props: waste bin, cable box under the desk."""
import math
import b_lib as L


def build():
    L.set_collection("Props")
    plastic = L.mat("BinPlastic", "#1B1B1E", rough=0.48, spec=0.5)
    rubber = L.mat("Rubber", "#161618", rough=0.85)
    steel = L.mat("SteelBlack", "#1C1C1F", rough=0.42, metal=0.75)

    # ------------------------------------------------------------ waste bin
    bx, by = 3.22, 0.62
    L.cyl("Bin", 0.128, 0.330, loc=(bx, by, 0.165), mat_=plastic, verts=56,
          r2=0.112, bev=0.004, smooth=True)
    L.cyl("BinInner", 0.116, 0.010, loc=(bx, by, 0.328), mat_=rubber, verts=48)
    L.cyl("BinRim", 0.131, 0.012, loc=(bx, by, 0.331), mat_=plastic, verts=56, bev=0.003)
    L.cyl("BinBase", 0.100, 0.010, loc=(bx, by, 0.006), mat_=rubber, verts=40)

    # ------------------------------------------------- under-desk cable tray
    L.box("CableTray", (1.10, 0.16, 0.055), loc=(1.75, 0.18, 0.665), mat_=steel, bev=0.006, seg=2)
