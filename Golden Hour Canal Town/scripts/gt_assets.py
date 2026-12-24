"""Library assets. Each is one mesh object in the hidden LIBRARY collection, instanced by put()."""
import math
import numpy as np
from gt_core import MB, MATS, col, rng, rotz, euler

M = MATS


def lib(name, mb, mats, attrs=None):
    return mb.build(name, [M[m] for m in mats], col('LIBRARY'), attrs)


# ------------------------------------------------------------------ cards


def card(mb, cell, w, h, loc, rot, mat=0, bend=.12, down=False):
    """Bent sprite quad. Origin at the stem (bottom centre), or top centre when hanging."""
    c, r = cell % 4, cell // 4
    e = .004
    u0, u1, v0, v1 = c / 4 + e, (c + 1) / 4 - e, (1 - r) / 2 + e, (2 - r) / 2 - e
    n = 3
    s = np.linspace(-.5, .5, n); t = np.linspace(0, 1, n)
    P = np.zeros((n, n, 3)); P[..., 0] = s[None] * w; P[..., 2] = (t[:, None] * h) if not down else (-h + t[:, None] * h)
    P[..., 1] = bend * h * ((s[None] * 2) ** 2 * .6 + (t[:, None] - .5) ** 2 * 1.2)
    uv = np.zeros((n, n, 2)); uv[..., 0] = u0 + (s[None] + .5) * (u1 - u0); uv[..., 1] = v0 + t[:, None] * (v1 - v0)
    mb.push(loc, rot); mb.grid(P, mat, True, uv); mb.pop()


def bouquet(mb, mat, r, n_leaf, n_fl, cells, h=.32, fs=.13, base=(0, 0, 0), leafcell=(1, 2, 3), sx=1.0, spread=1.0):
    base = np.asarray(base, float)
    for i in range(n_leaf):
        a = rng.random() * 6.283; q = math.sqrt(rng.random()) * r
        card(mb, int(rng.choice(leafcell)), h * rng.uniform(.8, 1.25), h * rng.uniform(.85, 1.3), base + (q * math.cos(a) * sx, q * math.sin(a), 0),
             euler(rng.uniform(-.2, .75) * spread, 0, a + math.pi / 2 + rng.uniform(-.5, .5)), mat)
    for i in range(n_fl):
        a = rng.random() * 6.283; q = math.sqrt(rng.random()) * r * 1.15
        z = h * rng.uniform(.72, 1.18) * (1 - .25 * (q / max(r, .01)) ** 2)
        f = fs * rng.uniform(.75, 1.25)
        card(mb, int(rng.choice(cells)), f, f, base + (q * math.cos(a) * sx, q * math.sin(a), z), euler(-1.0 + rng.uniform(-.5, .5), 0, a - math.pi / 2 + rng.uniform(-.6, .6)), mat, .2)


# ------------------------------------------------------------------ roof


def roof_tiles():
    def tile(mb, x0, y0, full=True):
        n = 9; th = np.linspace(math.pi, 0, n); L = .475
        rows = np.array([0, .5, 1.0]) * L
        P = np.zeros((3, n, 3))
        for i, y in enumerate(rows):
            r = .098 - .018 * i / 2; P[i, :, 0] = x0 + r * np.cos(th); P[i, :, 1] = y0 + y; P[i, :, 2] = .036 + r * .92 * np.sin(th) + .022 * (1 - i / 2)
        mb.grid(P, 0, True)
        In = P[0].copy(); In[:, 0] = x0 + (In[:, 0] - x0) * .80; In[:, 2] = .036 + (In[:, 2] - .036) * .80
        mb.grid(np.stack([In, P[0]]), 0, False)
        Pd = np.zeros((2, 6, 3)); q = np.linspace(-1, 1, 6)
        for i, y in enumerate((-.02, L)):
            Pd[i, :, 0] = x0 + .135 + q * .092; Pd[i, :, 1] = y0 + y; Pd[i, :, 2] = .004 + .042 * q ** 2 + .012 * (1 - i)
        mb.grid(Pd, 0, True)
    mb = MB(); tile(mb, 0, 0); lib('TILE', mb, ['GT_Roof_Tile'])
    mb = MB()
    for i in range(3):
        for j in range(3):
            tile(mb, (i - 1) * .27, (j - 1) * .40)
    lib('TILE9', mb, ['GT_Roof_Tile_Far'])
    mb = MB(); n = 10; th = np.linspace(math.pi * 1.05, -.05 * math.pi, n); P = np.zeros((3, n, 3))
    for i, y in enumerate((0, .24, .48)):
        r = .165 - .02 * i / 2; P[i, :, 0] = r * np.cos(th); P[i, :, 1] = y; P[i, :, 2] = r * np.sin(th) + .02 * (1 - i / 2)
    mb.grid(P, 0, True); I = P[0].copy(); I[:, 0] *= .8; I[:, 2] *= .8; mb.grid(np.stack([I, P[0]]), 0, False)
    lib('RIDGE', mb, ['GT_Roof_Tile'])
    mb = MB(); mb.lathe([(.16, 0), (.17, .05), (.13, .07), (.115, .42), (.145, .45), (.145, .50), (.10, .50), (.09, .30)], 14, 0); lib('CHIMPOT', mb, ['GT_Terracotta'])


# ------------------------------------------------------------------ windows, shutters, balconies, doors


def openings():
    # casement: unit 1 x 1 (x centred, z from 0), instanced with (w,1,h)
    mb = MB(); t = .055
    for x in (-.5 + t / 2, .5 - t / 2):
        mb.box((x, 0, .5), (t, .07, 1), 0)
    for z in (t / 2, 1 - t / 2):
        mb.box((0, 0, z), (1, .07, t), 0)
    mb.box((0, -.012, .5), (.075, .07, 1), 0)
    for z in (.36, .68):
        mb.box((0, -.004, z), (1, .04, .026), 0)
    lib('CASEMENT', mb, ['GT_Painted_Wood'])
    mb = MB(); mb.quad((-.5, 0, 0), (.5, 0, 0), (.5, 0, 1), (-.5, 0, 1), 0); lib('PANE', mb, ['GT_Interior_Pane'])
    # louvred shutter, unit .5 x 1, hinge at x=0
    mb = MB()
    for x in (.03, .47):
        mb.box((x, 0, .5), (.06, .045, 1), 0)
    for z in (.03, .5, .97):
        mb.box((.25, 0, z), (.44, .045, .06), 0)
    for k in range(20):
        z = .085 + k * .0435
        if abs(z - .5) > .04:
            mb.box((.25, 0, z), (.42, .04, .010), 0, euler(.6, 0, 0))
    lib('SHUTTER', mb, ['GT_Painted_Wood'])
    # flower boxes: petals pick up the instance tint
    for k in range(3):
        mb = MB(); mb.box((0, -.14, .10), (1.0, .22, .20), 0 if k else 2, taper=1.0); mb.box((0, -.14, .20), (.96, .18, .01), 1)
        for i in range(24):
            x = rng.uniform(-.48, .48); fr = rng.random()
            card(mb, int(rng.choice((1, 1, 2, 3))), rng.uniform(.26, .36), rng.uniform(.26, .38), (x, -.12 - .1 * fr, .17), euler(.1 + fr * 1.35, 0, rng.uniform(-.7, .7)), 3)
        for i in range(9):
            card(mb, 0, .20, rng.uniform(.28, .5), (rng.uniform(-.46, .46), -.26, .2), euler(.16, 0, rng.uniform(-.4, .4)), 3, .06, True)
        for i in range(34):
            f = rng.uniform(.10, .17); a = rng.uniform(-.6, 1.0)
            card(mb, int(rng.choice((4, 4, 5, 6))), f, f, (rng.uniform(-.5, .5), -.18 - .20 * rng.random(), rng.uniform(.20, .44)), euler(-.35 - a * .5, 0, rng.uniform(-.6, .6)), 3, .2)
        lib('FLOWERBOX%d' % k, mb, ['GT_Terracotta', 'GT_Soil', 'GT_Crate', 'GT_Foliage_Card'])
    # wrought balcony, 2.3 m
    mb = MB(); w, d = 2.3, .85
    mb.box((0, -d / 2, -.08), (w, d, .16), 0); mb.box((0, -d / 2, -.19), (w - .14, d - .1, .07), 0)
    for x in (-.8, .8):
        mb.box((x, -.24, -.40), (.18, .46, .36), 0, taper=1.0); mb.box((x, -.5, -.29), (.18, .20, .15), 0)
    pts = [(-w / 2 + .05, 0), (-w / 2 + .05, -d + .06), (w / 2 - .05, -d + .06), (w / 2 - .05, 0)]
    for z, r in ((.06, .012), (.92, .022)):
        for a, b in zip(pts[:-1], pts[1:]):
            mb.rod((*a, z), (*b, z), r, 6, 1)
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a), np.array(b); n = int(np.linalg.norm(b - a) / .115)
        for i in range(n + 1):
            p = a + (b - a) * i / n; o = np.array([0, -.05]) if a[1] == b[1] else np.array([.05 * np.sign(a[0]), 0])
            mb.tube([(*p, .06), (*(p + o * .3), .2), (*(p + o * 1.3), .34), (*(p + o * .4), .58), (*p, .92)], .0085, 5, 1)
    for a in pts[1:3]:
        mb.ball((*a, .96), .032, 8, 6, 2)
    lib('BALCONY', mb, ['GT_Stone', 'GT_Iron', 'GT_Brass'])
    # arched timber door with stone frame, 1.25 x 2.5
    mb = MB(); w, sp = .62, 1.85
    th = np.linspace(math.pi, 0, 17)
    arc = lambda r, y: [(-r, y, 0)] + [(r * math.cos(q), y, sp + r * math.sin(q)) for q in th] + [(r, y, 0)]
    A, B, C, D = (np.array(arc(r, y)) for r, y in ((w, -.10), (w + .22, -.10), (w, .10), (w + .22, .05)))
    mb.grid(np.stack([A, B]), 0, False); mb.grid(np.stack([B, D]), 0, False); mb.grid(np.stack([C, A]), 0, False)
    mb.box((0, -.13, sp + w + .13), (.24, .10, .34), 0, taper=1.25)
    mb.box((0, -.2, -.05), (1.9, .5, .16), 0)
    k = 7
    for i in range(k):
        x0, x1 = -w + 2 * w * i / k, -w + 2 * w * (i + 1) / k; xm = (x0 + x1) / 2; h = sp + math.sqrt(max(w * w - xm * xm, 0))
        mb.box((xm, -.025 - .008 * (i % 2), h / 2), ((x1 - x0) * .97, .05, h), 1)
    for z in (.42, 1.2, 1.95):
        mb.box((0, -.06, z), (w * 1.96, .03, .11), 2)
        for x in np.linspace(-w + .1, w - .1, 6):
            mb.ball((x, -.08, z), .02, 6, 4, 2)
    mb.ball((.40, -.10, 1.08), .042, 10, 7, 3); mb.box((.40, -.06, 1.08), (.08, .02, .22), 3)
    lib('DOOR', mb, ['GT_Stone', 'GT_Timber', 'GT_Iron', 'GT_Brass'])
    mb = MB()       # iron window grille, unit
    for x in np.linspace(-.42, .42, 6):
        mb.rod((x, 0, 0), (x, 0, 1), .011, 6, 0)
    for z in (.12, .37, .63, .88):
        mb.rod((-.5, 0, z), (.5, 0, z), .011, 6, 0)
    lib('GRILLE', mb, ['GT_Iron'])


# ------------------------------------------------------------------ street furniture


def lantern_head(mb, z, s=1.0, iron=0, brass=1, glass=2, bulb=3):
    a, b, h = .115 * s, .19 * s, .42 * s
    cs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    mb.box((0, 0, z - .02 * s), (a * 2.3, a * 2.3, .05 * s), brass); mb.lathe([(.03 * s, z - .16 * s), (.06 * s, z - .1 * s), (.09 * s, z - .04 * s)], 10, brass)
    for (x0, y0), (x1, y1) in zip(cs, cs[1:] + cs[:1]):
        mb.quad((x0 * a, y0 * a, z), (x1 * a, y1 * a, z), (x1 * b, y1 * b, z + h), (x0 * b, y0 * b, z + h), glass)
        mb.rod((x0 * a, y0 * a, z), (x0 * b, y0 * b, z + h), .013 * s, 6, brass)
        mb.rod((x0 * b, y0 * b, z + h), (x1 * b, y1 * b, z + h), .016 * s, 6, brass)
    zz = z + h
    mb.box((0, 0, zz + .02 * s), (b * 2.35, b * 2.35, .035 * s), brass); mb.box((0, 0, zz + .12 * s), (b * 2.2, b * 2.2, .17 * s), brass, taper=.32)
    mb.lathe([(.07 * s, zz + .2 * s), (.08 * s, zz + .24 * s), (.05 * s, zz + .29 * s), (.03 * s, zz + .31 * s), (.035 * s, zz + .35 * s), (.004, zz + .43 * s)], 10, brass)
    mb.lathe([(.02 * s, z), (.022 * s, z + .12 * s), (.055 * s, z + .17 * s), (.062 * s, z + .24 * s), (.035 * s, z + .31 * s), (.004, z + .335 * s)], 12, bulb)


def street():
    mats = ['GT_Iron', 'GT_Brass', 'GT_Lantern_Glass', 'GT_Bulb_Lamp']
    mb = MB()
    mb.lathe([(.24, 0), (.24, .10), (.19, .14), (.17, .46), (.20, .50), (.13, .58), (.095, .66), (.085, 1.05), (.105, 1.08), (.105, 1.13), (.06, 1.18), (.047, 2.9), (.075, 2.93), (.05, 2.98), (.05, 3.06)], 16, 0)
    for zz in (.52, 1.10, 2.95):
        mb.lathe([(.085 if zz > 1 else .16, zz - .025), (.112 if zz < 2 else .085, zz), (.085 if zz > 1 else .16, zz + .025)], 16, 1)
    for i in range(8):
        a = i / 8 * 6.283; mb.box((.178 * math.cos(a), .178 * math.sin(a), .30), (.03, .03, .30), 0, rotz(a))
    mb.rod((-.34, 0, 2.80), (.34, 0, 2.80), .017, 6, 0)
    for s in (-1, 1):
        mb.ball((s * .35, 0, 2.80), .03, 8, 6, 1); t = np.linspace(0, 1, 9)
        mb.tube(np.stack([s * (.05 + .26 * t), 0 * t, 2.52 + .27 * np.sin(t * math.pi / 2)], -1), .012, 6, 0)
    lantern_head(mb, 3.16, 1.18); lib('LAMP', mb, mats)
    mb = MB(); t = np.linspace(0, 1, 12)
    mb.box((0, -.02, 0), (.12, .04, .34), 0)
    mb.tube(np.stack([0 * t, -.02 - .46 * t, .02 + .30 * np.sin(t * math.pi)], -1), .015, 7, 0)
    mb.push((0, -.48, -.52)); lantern_head(mb, 0, .85); mb.pop(); lib('WALL_LAMP', mb, mats)
    # canal railing panel, 1.5 m along +x
    mb = MB()
    mb.box((0, 0, .5), (.055, .055, 1.02), 0); mb.ball((0, 0, 1.05), .045, 9, 6, 1); mb.box((0, 0, .02), (.13, .13, .05), 0)
    mb.box((.75, 0, .95), (1.5, .05, .035), 0); mb.box((.75, 0, .82), (1.5, .022, .022), 0); mb.box((.75, 0, .13), (1.5, .03, .03), 0)
    for i in range(1, 12):
        x = i * .125; mb.rod((x, 0, .13), (x, 0, .82), .009, 5, 0)
        if i % 2 == 0:
            mb.tube([(x - .0625 + .045 * math.cos(q), 0, .885 + .045 * math.sin(q)) for q in np.linspace(0, 6.283, 9)[:-1]], .0065, 4, 0, closed=True)
    lib('RAIL', mb, ['GT_Iron', 'GT_Brass'])
    mb = MB()       # bollard
    mb.lathe([(.14, 0), (.14, .06), (.10, .10), (.085, .62), (.11, .66), (.11, .71), (.07, .76), (.075, .84), (.01, .92)], 14, 0); lib('BOLLARD', mb, ['GT_Iron'])
    mb = MB()       # slatted bench
    for x in (-.72, .72):
        t = np.linspace(0, 1, 8); mb.tube(np.stack([0 * t + x, -.28 + .05 * np.sin(t * 3), .02 + .44 * t], -1), .018, 6, 1); mb.tube([(x, .24, 0), (x, .22, .44), (x, .34, .9)], .018, 6, 1); mb.rod((x, -.28, .44), (x, .24, .44), .016, 6, 1)
    for i in range(5):
        mb.box((0, -.25 + i * .11, .465), (1.7, .09, .03), 0)
    for i in range(3):
        mb.box((0, .255 + i * .03, .60 + i * .12), (1.7, .025, .09), 0, euler(-.25, 0, 0))
    lib('BENCH', mb, ['GT_Timber', 'GT_Iron'])
    # sandwich boards, chalk decals on both faces
    for k in 'ab':
        mb = MB()
        for s in (1, -1):
            mb.push((0, 0, 0), rotz(0 if s > 0 else math.pi)); mb.push((0, -.225, 0), euler(-.20, 0, 0))
            mb.quad((-.31, -.012, .19), (.31, -.012, .19), (.31, -.012, 1.02), (-.31, -.012, 1.02), 0, np.array([[0, 0], [1, 0], [1, 1], [0, 1.]]))
            for x in (-.33, .33):
                mb.box((x, 0, .53), (.05, .035, 1.08), 1)
            for z in (.16, 1.05):
                mb.box((0, 0, z), (.7, .035, .06), 1)
            mb.box((0, .012, .6), (.62, .012, .84), 1); mb.pop(); mb.pop()
        lib('BOARD_' + k, mb, ['GT_Decal_chalk_' + k, 'GT_Timber'])


# ------------------------------------------------------------------ cafe


def cafe():
    mb = MB(); mb.lathe([(.40, .735), (.41, .75), (.40, .765), (.001, .766)], 28, 0); mb.lathe([(.035, .05), (.028, .70), (.10, .735)], 10, 1)
    for i in range(3):
        a = i * 2.094; t = np.linspace(0, 1, 8); mb.tube(np.stack([math.cos(a) * .32 * t, math.sin(a) * .32 * t, .20 * (1 - t) ** 2 + .015], -1), .017, 6, 1)
    for a, r in ((.6, .20), (3.6, .19), (2.0, .1)):
        x, y = r * math.cos(a), r * math.sin(a); mb.push((x, y, .766))
        mb.lathe([(.075, .006), (.07, .012), (.001, .010)], 14, 2); mb.lathe([(.022, .01), (.036, .035), (.040, .066), (.035, .066), (.03, .03), (.001, .02)], 12, 2); mb.pop()
    mb.lathe([(.03, .768), (.036, .80), (.02, .86), (.024, .90)], 10, 3); card(mb, 6, .11, .11, (0, 0, .92), euler(-.5, 0, .4), 4); card(mb, 5, .09, .09, (.03, .03, .90), euler(-.5, 0, 2.4), 4)
    lib('TABLE', mb, ['GT_Marble', 'GT_Iron', 'GT_White_Enamel', 'GT_Glazed_Ceramic', 'GT_Foliage_Card'])
    mb = MB()       # bentwood bistro chair facing -y (sitter looks toward -y)
    mb.lathe([(.205, .435), (.215, .45), (.205, .468), (.001, .462)], 20, 1)
    for a in (-2.2, -.94):
        mb.tube([(.17 * math.cos(a), .17 * math.sin(a), .44), (.20 * math.cos(a), .20 * math.sin(a), .2), (.225 * math.cos(a), .225 * math.sin(a), 0)], .014, 6, 0)
    t = np.linspace(-1, 1, 19); hoop = np.stack([.195 * np.sin(t * 1.57) * (1 - .12 * (1 - np.abs(t))), .15 + .12 * np.cos(t * 1.57), .44 + .48 * np.cos(t * 1.57) ** .6], -1)
    hoop[0] = (-.19, .13, .44); hoop[-1] = (.19, .13, .44); mb.tube(hoop, .0135, 7, 0)
    mb.tube(hoop * (.62, 1, .86) + (0, 0, .055), .010, 6, 0)
    for s in (-1, 1):
        mb.tube([(s * .19, .13, .44), (s * .19, .17, .2), (s * .20, .23, 0)], .014, 6, 0)
    mb.tube([(.18 * math.cos(q), .18 * math.sin(q), .22) for q in np.linspace(0, 6.283, 17)[:-1]], .009, 5, 0, closed=True)
    lib('CHAIR', mb, ['GT_Timber_Dark', 'GT_Wicker'])
    mb = MB()       # market parasol, cloth uses the awning material (UV.x = metres around the rim)
    mb.rod((0, 0, 0), (0, 0, 2.75), .026, 10, 1); mb.lathe([(.26, 0), (.26, .06), (.05, .10)], 18, 2)
    n = 8; R = 1.5
    for i in range(n):
        a0, a1 = i / n * 6.283, (i + 1) / n * 6.283; u = np.linspace(0, 1, 7); v = np.linspace(0, 1, 7)
        P = np.zeros((7, 7, 3)); U = np.zeros((7, 7, 2))
        for k, vv in enumerate(v):
            p0 = np.array([math.cos(a0), math.sin(a0)]) * R * vv; p1 = np.array([math.cos(a1), math.sin(a1)]) * R * vv
            q = p0[None] + (p1 - p0)[None] * u[:, None]; P[k, :, :2] = q; P[k, :, 2] = 2.72 - .52 * vv ** 1.15 - .05 * np.sin(u * math.pi) * vv; U[k, :, 0] = i * .42 + u * .42; U[k, :, 1] = vv * R
        mb.grid(P, 0, True, U, (.36, .10, .06))
        rim = P[-1]; lo = rim - [0, 0, .16] - np.stack([0 * u, 0 * u, .035 * np.abs(np.sin(u * math.pi * 3))], -1)
        mb.grid(np.stack([rim, lo]), 0, True, np.stack([np.stack([U[-1, :, 0], U[-1, :, 1]], -1), np.stack([U[-1, :, 0], U[-1, :, 1] + .16], -1)]), (.36, .10, .06))
        mb.rod((0, 0, 2.70), (math.cos(a0) * R, math.sin(a0) * R, 2.185), .009, 5, 1); mb.rod((0, 0, 2.12), (math.cos(a0) * R * .5, math.sin(a0) * R * .5, 2.46), .008, 5, 1)
    mb.ball((0, 0, 2.77), .04, 8, 6, 1)
    lib('PARASOL', mb, ['GT_Awning_Linen', 'GT_Timber', 'GT_Stone_Dark'])


# ------------------------------------------------------------------ plants in pots, crates, produce


def potted():
    for k, (cells, h, r, nl, nf) in enumerate((((4, 5), .42, .20, 26, 16), ((6, 5), .55, .24, 34, 18), ((4,), .9, .30, 60, 0), ((7,), .36, .15, 12, 22))):
        mb = MB(); mb.lathe([(.15, 0), (.17, .02), (.215, .30), (.245, .32), (.245, .38), (.21, .38), (.20, .33)], 20, 0); mb.lathe([(.20, .335), (.001, .345)], 14, 1, cap=False)
        bouquet(mb, 2, r, nl, nf, cells, h, .14, (0, 0, .33), (1, 2, 3) if k != 2 else (2, 3)); lib('POT%d' % k, mb, ['GT_Glazed_Ceramic', 'GT_Soil', 'GT_Foliage_Card'])
    mb = MB()       # clipped cone topiary built from leaf cards
    mb.lathe([(.18, 0), (.20, .02), (.25, .36), (.285, .38), (.285, .45), (.24, .45)], 20, 0); mb.lathe([(.235, .40), (.001, .41)], 14, 1, cap=False); mb.rod((0, 0, .4), (0, 0, 1.2), .025, 7, 3)
    for i in range(230):
        t = rng.random() ** 1.4; a = rng.random() * 6.283; rr = (.36 * (1 - t) + .03) * rng.uniform(.75, 1.0)
        card(mb, int(rng.choice((2, 3))), .17, .19, (rr * math.cos(a), rr * math.sin(a), .52 + 1.1 * t), euler(rng.uniform(.5, 1.2), 0, a + math.pi / 2 + rng.uniform(-.4, .4)), 2)
    lib('TOPIARY', mb, ['GT_Terracotta', 'GT_Soil', 'GT_Foliage_Card', 'GT_Bark'])
    mb = MB()       # crate .62 x .42 x .26, open top
    for z in (.05, .135, .22):
        for y in (-.205, .205):
            mb.box((0, y, z), (.62, .014, .068), 0)
        for x in (-.303, .303):
            mb.box((x, 0, z), (.014, .40, .068), 0)
    for x in (-.29, .29):
        for y in (-.19, .19):
            mb.box((x, y, .13), (.03, .03, .26), 0)
    for i in range(5):
        mb.box((0, -.16 + i * .08, .012), (.60, .07, .012), 0)
    lib('CRATE', mb, ['GT_Crate'])
    mb = MB(); mb.lathe([(.115, 0), (.155, .30), (.165, .30), (.165, .315), (.145, .315), (.135, .24)], 18, 0); mb.lathe([(.14, .26), (.001, .26)], 12, 1, cap=False); lib('BUCKET', mb, ['GT_Glazed_Ceramic', 'GT_Soil'])
    for k, cells in enumerate(((5,), (6,), (7,), (4,))):
        mb = MB(); bouquet(mb, 0, .15, 11, 20, cells, .36 if k != 2 else .30, .15 if k != 2 else .20, (0, 0, 0)); lib('BOUQUET%d' % k, mb, ['GT_Foliage_Card'])
    mb = MB(); mb.ball((0, 0, 0), (1, 1, .92), 12, 8, 0); mb.rod((0, 0, .85), (.06, 0, 1.12), .06, 5, 1); lib('FRUIT', mb, ['GT_Fruit', 'GT_Bark'])
    mb = MB(); t = np.linspace(-1, 1, 9); mb.tube(np.stack([t, .25 * t ** 2, 0 * t], -1), .26 * np.sqrt(np.clip(1.02 - t ** 2, .02, 1)), 9, 0); lib('LONGFRUIT', mb, ['GT_Fruit'])
    mb = MB()       # leafy lettuce / cabbage
    for i in range(16):
        a = i * 2.4; q = .02 + .06 * i / 16; card(mb, 1, .20, .20, (q * math.cos(a), q * math.sin(a), 0), euler(.15 + .06 * i, 0, a + math.pi / 2), 0, .35)
    lib('LETTUCE', mb, ['GT_Foliage_Card'])
    # wall climbers: single hanging / clinging ivy cards and a dense patch
    mb = MB()
    for i in range(26):
        card(mb, int(rng.choice((0, 0, 3))), rng.uniform(.28, .44), rng.uniform(.4, .62), (rng.uniform(-.45, .45), -.03 - .07 * rng.random(), rng.uniform(.15, 1.0)), euler(rng.uniform(.05, .35), 0, rng.uniform(-.6, .6)), 0, .08, True)
    lib('IVY_PATCH', mb, ['GT_Foliage_Card'])
    mb = MB(); n = 26        # grass tuft for curb edges
    for i in range(n):
        a = rng.random() * 6.283; h = rng.uniform(.07, .17); d = np.array([math.cos(a), math.sin(a)]); q = d * rng.random() * .05; s = np.array([-d[1], d[0]]) * .006
        p = [(*(q - s), 0), (*(q + s), 0), (*(q + d * h * .25 + s * .7), h * .6), (*(q + d * h * .25 - s * .7), h * .6), (*(q + d * h * .7), h)]
        mb.add(p, [(0, 1, 2, 3), (3, 2, 4)], 0)
    lib('GRASS', mb, ['GT_Leaf_B'], dict(lr=np.repeat(rng.random(n), 5)))


# ------------------------------------------------------------------ boats and bicycles


def vehicles():
    L, W, H = 4.0, 1.42, .52      # clinker rowing boat, bow at +x, origin at the waterline
    mb = MB(); ns, nr = 25, 9
    xs = np.linspace(-1, 1, ns)
    beam = np.where(xs > 0, np.cos(np.clip(xs, 0, 1) * math.pi / 2) ** .72, 1 - .34 * np.abs(xs) ** 2.4)
    beam = np.maximum(beam, .012); sheer = .30 + .20 * np.abs(xs) ** 2.2 + .10 * np.clip(xs, 0, 1) ** 3; keel = -.20 + .34 * np.clip(xs, 0, 1) ** 4 + .05 * np.clip(-xs, 0, 1) ** 3
    def hull(sc, lift):
        P = np.zeros((ns, 2 * nr - 1, 3))
        for j in range(-(nr - 1), nr):
            q = abs(j) / (nr - 1); prof = math.sin(q * math.pi / 2) ** .62; zz = q ** 1.9; lap = .012 * ((abs(j) % 2) if sc == 1 else 0)
            P[:, j + nr - 1, 0] = xs * L / 2 * (1 - .0 * q); P[:, j + nr - 1, 1] = np.sign(j) * beam * W / 2 * prof * sc + np.sign(j) * lap; P[:, j + nr - 1, 2] = keel + lift + (sheer - keel - lift) * zz
        return P
    out_, inn = hull(1, 0), hull(.94, .035)
    mb.grid(out_, 0, False); mb.grid(inn, 1, True, flip=True)
    for s in (0, -1):
        rim = out_[:, s]; mb.tube(rim + [0, 0, .012], .026, 6, 2)
    for k, m, dx in ((out_, 0, 0.0), (inn, 1, .03)):               # transom closes the stern along the hull profile
        lo = k[0] + [dx, 0, 0]; hi = lo.copy(); hi[:, 2] = sheer[0]; mb.grid(np.stack([lo, hi]), m, False)
    mb.rod((L / 2 - .01, 0, keel[-1] - .02), (L / 2 + .02, 0, sheer[-1] + .06), .032, 7, 2)      # stem post
    # floor boards sit above the waterline, cut to the inner hull at that height
    zf = .03; q = np.clip((zf - keel - .035) / (sheer - keel - .035), 0, 1) ** (1 / 1.9); hw = beam * W / 2 * .955 * np.sin(q * math.pi / 2) ** .62
    mb.grid(np.stack([np.stack([xs * L / 2, hw * k, 0 * xs + zf], -1) for k in np.linspace(-1, 1, 5)], 1), 1, False)
    for y in (-.38, -.23, -.08, .08, .23, .38):
        w = np.nonzero(hw > abs(y) + .02)[0]
        if len(w) > 2: mb.rod((xs[w[0]] * L / 2 + .03, y, zf), (xs[w[-1]] * L / 2, y, zf), .005, 4, 3)
    for x, w in ((-1.25, .93), (-.25, .98), (.85, .80)):
        i = int((x / (L / 2) + 1) / 2 * (ns - 1)); mb.box((x, 0, .20), (.26, beam[i] * W * .92, .035), 2)
    for x in np.linspace(-1.6, 1.45, 11):
        i = int(round((x / (L / 2) + 1) / 2 * (ns - 1))); mb.tube(inn[i][1:-1] + [0, 0, .012], .013, 5, 1)
    for s in (-1, 1):
        mb.rod((-1.25, s * .20, .26), (1.10, s * .34, .30), .020, 7, 2); mb.box((1.32, s * .355, .305), (.5, .13, .022), 2, rotz(s * .06)); mb.box((-.62, s * .62, .36), (.05, .03, .09), 3)
    lib('BOAT', mb, ['GT_Boat_Wood', 'GT_Timber', 'GT_Crate', 'GT_Iron'])
    mb = MB()       # bicycle, wheels in the XZ plane, front at +x, origin on the ground between the wheels
    for x in (-.52, .52):
        th = np.linspace(0, 6.283, 33)[:-1]; ring = np.stack([x + .335 * np.cos(th), 0 * th, .345 + .335 * np.sin(th)], -1); mb.tube(ring, .017, 6, 1, closed=True); mb.tube((ring - [x, 0, .345]) * .94 + [x, 0, .345], .008, 4, 2, closed=True)
        for q in th[::2]:
            mb.rod((x, 0, .345), (x + .315 * math.cos(q), 0, .345 + .315 * math.sin(q)), .0022, 3, 2)
        mb.rod((x, -.05, .345), (x, .05, .345), .02, 7, 2)
        q = np.linspace(.35, 2.7, 10) if x < 0 else np.linspace(.6, 2.4, 9); mb.tube(np.stack([x + .365 * np.cos(q), 0 * q, .345 + .365 * np.sin(q)], -1), .02, 6, 0, flat=.4)
    bb, st, hd, ra, fa = (-.08, 0, .30), (-.24, 0, .82), (.36, 0, .84), (-.52, 0, .345), (.52, 0, .345)
    for a, b, r in ((bb, st, .016), (st, hd, .016), (bb, (.38, 0, .74), .018), (st, ra, .010), (bb, ra, .011), (hd, fa, .014)):
        mb.rod(a, b, r, 8, 0)
    mb.rod(hd, (.33, 0, .98), .013, 7, 2); mb.tube([(.18, -.28, .99), (.30, -.24, 1.01), (.34, 0, .99), (.30, .24, 1.01), (.18, .28, .99)], .012, 7, 2); mb.rod(st, (-.27, 0, .92), .013, 7, 2)
    mb.box((-.27, 0, .945), (.25, .15, .05), 3, taper=.7)
    for s in (-1, 1):
        mb.rod((-.08, s * .06, .30), (-.08 + s * .11, s * .06, .30 - s * .12), .009, 5, 2); mb.box((-.08 + s * .11, s * .10, .30 - s * .12), (.09, .07, .02), 1); mb.rod((.16, s * .28, .99), (.26, s * .26, 1.0), .017, 6, 1)
    th = np.linspace(0, 6.283, 17)[:-1]; mb.tube(np.stack([-.08 + .085 * np.cos(th), 0 * th + .045, .30 + .085 * np.sin(th)], -1), .006, 4, 2, closed=True)
    for zz, k in ((.80, .8), (.90, .92), (1.0, 1.0)):        # wicker basket
        mb.tube([(.56 + .13 * k * a, .17 * k * b, zz) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .013, 5, 4, closed=True)
    mb.box((.56, 0, .895), (.25, .33, .20), 4, taper=1.15)
    lib('BIKE', mb, ['GT_Tint', 'GT_Rubber', 'GT_Steel', 'GT_Timber_Dark', 'GT_Wicker'])


def small():
    mb = MB(); mb.ball((0, 0, 0), 1.0, 6, 4, 0); lib('DROPLET', mb, ['GT_Mist_Drop'])
    mb = MB(); mb.ball((0, 0, 0), 1.0, 6, 4, 0); lib('DUST', mb, ['GT_Dust'])
    mb = MB(); mb.ball((0, 0, 0), 1.0, 8, 6, 0); lib('FIREFLY', mb, ['GT_Firefly'])
    mb = MB(); mb.ball((0, 0, 0), 1.0, 6, 4, 0); lib('BIOSPECK', mb, ['GT_Biolum_Speck'])
    mb = MB(); mb.lathe([(.014, 0), (.016, -.03), (.016, -.045)], 8, 1); mb.lathe([(.016, -.045), (.032, -.075), (.036, -.10), (.025, -.13), (.002, -.143)], 10, 0); lib('BULB', mb, ['GT_Bulb_String', 'GT_Dark'])


def build():
    # far roof tiles: same shader, but one instance covers 3x3 tiles so colour varies by object-space cell
    from gt_materials import new, out, hexc
    m, g = new('GT_Roof_Tile_Far')
    t = g.attr('tint', 'Color', True); O = g.tc('Object'); P = g.geo('Position')
    cell = g.comb(g.floor(O.x / .27 + .5), g.floor(O.y / .40 + .02), g.oi('Random') * 91.0)
    k = g.white(cell); n = g.noise(P, 2.2, 3.0, .6)
    c = t * g.lerp(k, .52, 1.20); c = g.mix(g.gt(k, .82) * .5, c, hexc('#cf9660')); c = g.mix(g.smooth(.5, .74, n) * .45, c, hexc('#63492f'))
    out(g, g.principled(color=c, rough=.82, spec=.3))
    roof_tiles(); openings(); street(); cafe(); potted(); vehicles(); small()
    c = col('LIBRARY'); c.hide_render = True; c.hide_viewport = True
