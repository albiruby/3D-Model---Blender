"""Town plan, cobbled ground with splat attributes, canal, bridges, steps, railings and the fountain."""
import math
import numpy as np
import bpy
from gt_core import MB, MATS, catmull, col, put, put_many, rng, rotz, norm, set_attr, mat_to_euler

# ------------------------------------------------------------------ plan (metres, fountain at the origin, camera looks +Y)
_L = np.array([(-90, -30), (-75, -23), (-60, -15.6), (-45, -8.6), (-30, -1.4), (-16, 5.0), (-7.7, 9.0), (-1.6, 12.2), (6, 16.1),
               (14.3, 20.3), (30, 28.9), (45.7, 37.3), (56, 42.6), (66.8, 48.4), (78, 55.8), (90, 66), (105, 82), (125, 108)], float)
_S = catmull(_L, 16)
SHORE = np.array([-0.868, 0.497])          # direction pointing away from the canal on the left bank
W_CANAL = 7.3
STEPS = (-13.6, -7.4)                      # y-range of the landing steps cut into the left quay
WATER_Z = -1.45
BED_Z = -3.1


def left_x(y): return np.interp(y, _S[:, 0], _S[:, 1])


def edge_l(y):
    y = np.asarray(y, float)
    return np.stack([left_x(y), y], -1)


def edge_r(y): return edge_l(y) - SHORE * W_CANAL


def tangent(y):
    a, b = edge_l(y + .5), edge_l(y - .5)
    return norm(a - b)


def across(p):
    """(signed distance from left edge toward the water, y-parameter of the nearest left-edge sample)."""
    p = np.asarray(p, float).reshape(-1, 2)
    ys = np.linspace(-85, 120, 1200); e = edge_l(ys)
    out = np.zeros(len(p)); yy = np.zeros(len(p))
    # solve p = edge(y) - SHORE*d by projecting out SHORE
    perp = np.array([-SHORE[1], SHORE[0]]); ek = e @ perp; order = np.argsort(ek)
    k = np.interp(p @ perp, ek[order], ys[order])
    out = (edge_l(k) - p) @ SHORE
    return out, k


BR1_Y, BR2_Y = 5.4, 52.6                   # left-bank y of the two bridges

SIDEWALKS = [
    [(-15.4, 23.5), (-13.6, 19.6), (-9, 17.2), (-3, 18.0), (1.6, 21.8), (3.1, 27), (3.0, 34), (0, 38), (-7, 37), (-13, 29)],
    [(7.0, 38), (6.2, 31), (7.0, 25.8), (9.8, 21.4), (13.9, 19.0), (17.8, 20.0), (21, 24.0), (26, 31), (30.6, 38.2), (35.2, 46), (39.4, 54),
     (44.4, 62.6), (52, 74), (44, 72), (32, 52), (22, 39), (13, 36)],
    [(-26, -28), (-19.4, -20), (-15.0, -11), (-11.0, -3.4), (-10.6, 3), (-11.5, 10.4), (-14, 13), (-19, 12), (-21, 0), (-27, -16)],
]


def smooth_poly(p):
    return catmull(p, 10, True)


def poly_sd(P, poly):
    """Signed distance (positive inside) and arc-length coordinate of the closest boundary point."""
    a = poly; b = np.roll(poly, -1, 0); ab = b - a; L = np.linalg.norm(ab, axis=1); s0 = np.concatenate([[0], np.cumsum(L)[:-1]])
    best = np.full(len(P), 1e9); arc = np.zeros(len(P)); inside = np.zeros(len(P), bool)
    for i in range(len(a)):
        ap = P - a[i]; t = np.clip((ap @ ab[i]) / (L[i] ** 2 + 1e-9), 0, 1)
        d = np.linalg.norm(ap - t[:, None] * ab[i], axis=1); m = d < best
        best[m] = d[m]; arc[m] = (s0[i] + t * L[i])[m]
        c = ((a[i, 1] > P[:, 1]) != (b[i, 1] > P[:, 1]))
        with np.errstate(divide='ignore', invalid='ignore'):
            xi = (b[i, 0] - a[i, 0]) * (P[:, 1] - a[i, 1]) / (b[i, 1] - a[i, 1]) + a[i, 0]
        inside ^= c & (P[:, 0] < xi)
    return np.where(inside, best, -best), arc


def rect_dist(P, foot):
    """Distance to a building footprint (4 corners); 0 inside."""
    sd, _ = poly_sd(P, np.asarray(foot, float))
    return np.maximum(-sd, 0)


def in_sidewalk(p):
    p = np.asarray(p, float).reshape(-1, 2)
    return np.max([poly_sd(p, smooth_poly(q))[0] for q in SIDEWALKS], axis=0)


def ground_z(x, y):
    return .135 if in_sidewalk([(x, y)])[0] > 0.02 else .035


# ------------------------------------------------------------------ ground


def _adaptive(ob, px=1.6):
    m = ob.modifiers.new('Adaptive', 'SUBSURF'); m.subdivision_type = 'SIMPLE'; m.levels = 0; m.render_levels = 6
    m.use_adaptive_subdivision = True; m.adaptive_space = 'PIXEL'; m.adaptive_pixel_size = px


def build_ground(footprints):
    c = col('GROUND')
    ys = np.concatenate([np.arange(-80, -42, 1.0), np.arange(-42, STEPS[0], .36), np.linspace(STEPS[0], STEPS[1], 18),
                         np.arange(STEPS[1] + .36, 72, .36), np.arange(72, 118, .8)])
    tl = np.concatenate([np.linspace(0, 3.24, 10), np.arange(3.6, 46, .36), np.arange(46, 120, .9)])
    tr = np.concatenate([np.arange(0, 26, .36), np.arange(26, 95, .9)])
    for side, tt in (('L', tl), ('R', tr)):
        E = edge_l(ys) if side == 'L' else edge_r(ys)
        P = E[:, None] + (SHORE if side == 'L' else -SHORE)[None, None] * tt[None, :, None]
        a, b = P.shape[:2]; Q = P.reshape(-1, 2)
        i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij')
        f = np.stack([i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j], -1)
        if side == 'R':
            f = f[..., ::-1]
        if side == 'L':     # cut the landing notch
            ym = (ys[:-1] + ys[1:]) / 2; tm = (tt[:-1] + tt[1:]) / 2
            keep = ~((ym[:, None] > STEPS[0]) & (ym[:, None] < STEPS[1]) & (tm[None] < 3.24))
            f = f[keep]
        f = f.reshape(-1, 4)
        # keep quads facing up
        v = np.c_[Q, np.zeros(len(Q))]
        n = np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]])
        if n[2] < 0:
            f = f[:, ::-1]
        sw = np.full(len(Q), -50.0); swl = np.zeros(len(Q))
        if side == 'L':
            for poly in SIDEWALKS:
                d, l = poly_sd(Q, smooth_poly(poly)); m = d > sw; sw[m] = d[m]; swl[m] = l[m]
        bank = np.tile(tt, a)
        if side == 'L':
            yy = np.repeat(ys, b); dn = np.maximum(np.maximum(STEPS[0] - yy, yy - STEPS[1]), 0) / .87
            bank = np.minimum(bank, np.hypot(dn, np.maximum(bank - 3.24, 0)))
        bld = np.full(len(Q), 50.0)
        for ft in footprints:
            ctr = np.mean(ft, 0); m = np.linalg.norm(Q - ctr, axis=1) < 16
            if m.any():
                bld[m] = np.minimum(bld[m], rect_dist(Q[m], ft))
        mb = MB(); mb.add(v, f, 0, True, np.zeros((f.size, 2)))
        ob = mb.build('Ground_' + side, [MATS['GT_Cobble_Ground']], c, dict(sw=sw, swl=swl, bank=bank, bld=bld))
        _adaptive(ob, 1.5)
    return c


# ------------------------------------------------------------------ canal


def build_canal():
    c = col('CANAL')
    ys = np.concatenate([np.arange(-80, STEPS[0], .8), np.linspace(*STEPS, 9), np.arange(STEPS[1] + .8, 116, .8)])
    arc = lambda e: np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))])
    zs = np.linspace(.02, BED_Z - .1, 9)

    def wall(e, flip, name):
        s = arc(e); Pg = np.zeros((len(e), len(zs), 3)); Pg[..., :2] = e[:, None]; Pg[..., 2] = zs[None]
        uv = np.stack(np.broadcast_arrays(s[:, None], zs[None]), -1)
        mb = MB(); mb.grid(Pg, 0, True, uv, flip=flip)
        _adaptive(mb.build(name, [MATS['GT_Canal_Wall']], c), 2.0)
    a, b = ys <= STEPS[0] + 1e-6, ys >= STEPS[1] - 1e-6
    wall(edge_l(ys[a]), False, 'CanalWall_L1'); wall(edge_l(ys[b]), False, 'CanalWall_L2')
    wall(edge_r(ys), True, 'CanalWall_R')
    # notch walls around the landing
    p0, p1 = edge_l(STEPS[0]), edge_l(STEPS[1])
    seg = lambda a_, b_: a_ + (b_ - a_) * np.linspace(0, 1, 9)[:, None]
    wall(seg(p0, p0 + SHORE * 3.24), False, 'LandingWall_S'); wall(seg(p1 + SHORE * 3.24, p1), False, 'LandingWall_N')

    # stone cap blocks along both quays and the landing
    mb = MB()

    def caps(e, side, skip=()):
        s = arc(e); k = np.arange(0, s[-1] - .5, 1.05)
        for q in k:
            a_, b_ = [np.array([np.interp(q + o, s, e[:, i]) for i in (0, 1)]) for o in (.01, 1.04)]
            m = (a_ + b_) / 2; d = norm(b_ - a_)
            if any(np.linalg.norm(m - w) < r for w, r in skip):
                continue
            inn = np.array([-d[1], d[0]]) * side
            ctr = m + inn * .16
            mb.box((*ctr, .075 + rng.uniform(-.008, .008)), (1.02, .56, .19), 0, rotz(math.atan2(d[1], d[0]) + rng.uniform(-.006, .006)))
    bl = [(edge_l(y), 2.0) for y in (BR1_Y, BR2_Y)]; br = [(edge_r(y), 2.0) for y in (BR1_Y, BR2_Y)]
    caps(edge_l(ys[a]), 1, bl); caps(edge_l(ys[b]), 1, bl); caps(edge_r(ys), -1, br)
    caps(seg(p0, p0 + SHORE * 3.0), 1); caps(seg(p1 + SHORE * 3.0, p1), 1)
    mb.build('Quay_Capstones', [MATS['GT_Stone_Dark']], c)

    # landing steps descend to a submerged shelf
    mb = MB(); ang = math.atan2(-SHORE[1], -SHORE[0]); ctr = (p0 + p1) / 2; wid = np.linalg.norm(p1 - p0) * .985
    tdir = norm(p1 - p0); skew = math.atan2(tdir[1], tdir[0])
    n = 11
    for i in range(n):
        d = 3.24 - i * .36; z = .03 - i * .19
        q = ctr + SHORE * (d - .18)
        mb.box((*q, z - .55), (wid, .385, 1.1), int(z < WATER_Z), rotz(skew))
    q = ctr - SHORE * 1.1
    mb.box((*q, -2.55), (wid * 1.25, 1.9, .9), 1, rotz(skew))       # shallow shelf, caustics read here
    mb.build('Landing_Steps', [MATS['GT_Stone_Dark'], MATS['GT_Canal_Bed']], c)

    # bed: shallow beside the landing, deepening toward mid canal
    yb = np.arange(-80, 116, .7); tb = np.linspace(0, W_CANAL, 14)
    E = edge_l(yb); Pg = np.zeros((len(yb), 14, 3)); Pg[..., :2] = E[:, None] - SHORE * tb[None, :, None]
    near = np.exp(-((yb - np.mean(STEPS)) / 6.0) ** 2)
    prof = 1 - np.exp(-tb / 1.6)
    Pg[..., 2] = BED_Z + near[:, None] * (1.25 * (1 - prof[None] * .92)) + .18 * np.exp(-tb / .8)[None] + .15 * np.exp(-(W_CANAL - tb) / .8)[None]
    mb = MB(); mb.grid(Pg, 0, True); ob = mb.build('Canal_Bed', [MATS['GT_Canal_Bed']], c)
    if ob.data.polygons[0].normal.z < 0:
        ob.data.flip_normals()
    return Pg[..., 2], yb, tb


def build_water(bed, boats):
    """Water sheet with baked flow vectors, wake distance and depth attributes."""
    yb0, tb0, bz = bed[1], bed[2], bed[0]
    ys = np.arange(-78, 114, .22); tt = np.linspace(-.02, W_CANAL + .02, 44)
    E = edge_l(ys); Pg = np.zeros((len(ys), len(tt), 3)); Pg[..., :2] = E[:, None] - SHORE * tt[None, :, None]; Pg[..., 2] = WATER_Z
    # landing notch
    yn = np.linspace(STEPS[0], STEPS[1], 26); tn = np.linspace(3.2, 0, 14)
    Pn = np.zeros((26, 14, 3)); Pn[..., :2] = edge_l(yn)[:, None] + SHORE * tn[None, :, None]; Pn[..., 2] = WATER_Z
    mb = MB(); mb.grid(Pg, 0, True); mb.grid(Pn, 0, True)
    Q = np.concatenate([Pg.reshape(-1, 3), Pn.reshape(-1, 3)])[:, :2]
    d, yk = across(Q)
    tan = np.array([tangent(y) for y in np.linspace(-85, 118, 300)]); yt = np.linspace(-85, 118, 300)
    flow = np.stack([np.interp(yk, yt, tan[:, i]) for i in (0, 1)], -1) * -1.0           # current runs toward the camera
    flow *= (.35 + .65 * np.clip(1 - ((d - W_CANAL / 2) / (W_CANAL / 2)) ** 2, 0, 1))[:, None]
    od = np.full(len(Q), 60.0)
    obst = []                                                                       # bridge piers and boats as capsules
    for y in (BR1_Y, BR2_Y):
        for e, sg in ((edge_l(y), -1), (edge_r(y), 1)):
            t = tangent(y); obst.append((e + SHORE * .1 * -sg - t * 1.6, e + SHORE * .1 * -sg + t * 1.6, .45))
    for (x, y, a, L) in boats:
        u = np.array([math.cos(a), math.sin(a)]); obst.append((np.array([x, y]) - u * (L / 2 - .5), np.array([x, y]) + u * (L / 2 - .5), .62))
    for a, b, r in obst:
        ab = b - a; t = np.clip(((Q - a) @ ab) / (ab @ ab), 0, 1); near = a + t[:, None] * ab
        off = Q - near; dist = np.linalg.norm(off, axis=1); nn = off / (dist[:, None] + 1e-6)
        dd = np.maximum(dist - r, 0); k = np.exp(-dd / .9)
        into = np.sum(flow * nn, 1, keepdims=True)
        flow -= nn * np.minimum(into, 0) * k[:, None]                # slide along the obstacle
        side = np.stack([-nn[:, 1], nn[:, 0]], -1)
        flow += side * np.sign(np.sum(flow * side, 1, keepdims=True)) * (.45 * k)[:, None]
        od = np.minimum(od, dd)
    dep = np.zeros(len(Q))
    fi = np.interp(yk, yb0, np.arange(len(yb0))); fj = np.interp(np.clip(d, 0, W_CANAL), tb0, np.arange(len(tb0)))
    i0 = np.clip(fi.astype(int), 0, len(yb0) - 2); j0 = np.clip(fj.astype(int), 0, len(tb0) - 2); u, v = fi - i0, fj - j0
    zb = (bz[i0, j0] * (1 - u) * (1 - v) + bz[i0 + 1, j0] * u * (1 - v) + bz[i0, j0 + 1] * (1 - u) * v + bz[i0 + 1, j0 + 1] * u * v)
    dep = WATER_Z - zb
    inn = (d < 0); dep[inn] = np.clip(.62 + d[inn] * .5, .05, .6)
    shelf = (yk > STEPS[0] - .8) & (yk < STEPS[1] + .8) & (d >= 0) & (d < 2.05)
    dep[shelf] = np.minimum(dep[shelf], .62)
    foam = np.exp(-od / .10) * .55 + np.exp(-np.minimum(np.abs(d), np.abs(W_CANAL - d)) / .05) * .25
    ob = mb.build('Canal_Water', [MATS['GT_Canal_Water']], col('CANAL'),
                  dict(flow=np.c_[flow, np.zeros(len(Q))], wake=np.exp(-od / 1.1), od=od, depth=dep, foam=foam))
    if ob.data.polygons[0].normal.z < 0:
        ob.data.flip_normals()
    n0 = (len(ys) - 1) * (len(tt) - 1)
    if ob.data.polygons[n0 + 3].normal.z < 0:
        bpy.context.view_layer.update()
        fl = np.array([p.normal.z < 0 for p in ob.data.polygons])
        import bmesh
        bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
        bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in np.nonzero(fl)[0]]); bm.to_mesh(ob.data); bm.free()
    return ob


# ------------------------------------------------------------------ bridges


def build_bridge(name, y, width=3.3, rise=1.35):
    c = col('BRIDGES')
    pl, pr = edge_l(y), edge_r(y)
    ctr = (pl + pr) / 2; dx = norm(pr - pl); ang = math.atan2(dx[1], dx[0])
    half = W_CANAL / 2; ext = 3.1; X = half + ext
    deck = lambda x: rise * np.clip(np.cos(np.clip(np.abs(x) / X, 0, 1) * math.pi / 2), 0, 1) ** 1.25 + .05
    a, zs, b = half - .25, WATER_Z - .25, 0
    b = deck(0) - .42 - zs
    intr = lambda x: np.where(np.abs(x) < a, zs + b * np.sqrt(np.clip(1 - (x / a) ** 2, 0, 1)), BED_Z)
    mb = MB(); mb.push((*ctr, 0), rotz(ang))
    xs = np.unique(np.concatenate([np.linspace(-X, X, 61), a * np.cos(np.linspace(0, math.pi, 41)), [-a, a]]))
    for s in (-1, 1):
        yo = s * width / 2
        top = deck(xs); bot = np.where(np.abs(xs) >= a - 1e-6, np.where(np.abs(xs) > half + .1, -.3, BED_Z), intr(xs))
        nz = 7; t = np.linspace(0, 1, nz)
        Pg = np.zeros((len(xs), nz, 3)); Pg[..., 0] = xs[:, None]; Pg[..., 1] = yo; Pg[..., 2] = bot[:, None] + (top - bot)[:, None] * t[None]
        mb.grid(Pg, 0, False, np.stack(np.broadcast_arrays(Pg[..., 0], Pg[..., 2]), -1), flip=(s > 0))
        # voussoir ring standing proud of the spandrel
        n = 25; th = np.linspace(0, math.pi, n + 1)
        for i in range(n):
            t0, t1 = th[i] + .008, th[i + 1] - .008
            pt = lambda q, o: ((a + o) * math.cos(q), zs + (b + o) * math.sin(q))
            q4 = [pt(t0, 0), pt(t1, 0), pt(t1, .38), pt(t0, .38)]
            y0, y1 = yo - s * .05, yo + s * (.055 + .012 * (i % 2))
            v = [(p[0], y0, p[1]) for p in q4] + [(p[0], y1, p[1]) for p in q4]
            f = np.array([[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])
            mb.add(v, f if s < 0 else f[:, ::-1], 1)
        # parapet wall and cap stones following the deck curve
        px = np.linspace(-X + .35, X - .35, 27); pz = deck(px)
        for i in range(26):
            x0, x1, z0, z1 = px[i], px[i + 1], pz[i], pz[i + 1]
            for lo, hi, th_, mt, gp in ((-.05, .72, .15, 0, 0.0), (.72, .90, .22, 1, .008)):
                v = [(x0 + gp, yo - th_, z0 + lo), (x1 - gp, yo - th_, z1 + lo), (x1 - gp, yo + th_, z1 + lo), (x0 + gp, yo + th_, z0 + lo),
                     (x0 + gp, yo - th_, z0 + hi), (x1 - gp, yo - th_, z1 + hi), (x1 - gp, yo + th_, z1 + hi), (x0 + gp, yo + th_, z0 + hi)]
                f = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
                uv = np.zeros((24, 2)); uv[8:12] = [(x0, z0), (x1, z1), (x1, z1 + .8), (x0, z0 + .8)]; uv[16:20] = [(x1, z1), (x0, z0), (x0, z0 + .8), (x1, z1 + .8)]
                mb.add(v, f, mt, False, uv)
        for e in (-1, 1):       # end piers
            px_ = e * (X - .2)
            mb.box((px_, yo, .50), (.56, .56, 1.1), 0); mb.box((px_, yo, 1.10), (.70, .70, .14), 1); mb.box((px_, yo, 1.21), (.5, .5, .1), 1, taper=.6)
    # intrados and deck
    th = np.linspace(0, math.pi, 41); yy = np.linspace(-width / 2, width / 2, 5)
    Pg = np.zeros((41, 5, 3)); Pg[..., 0] = (a * np.cos(th))[:, None]; Pg[..., 2] = (zs + b * np.sin(th))[:, None]; Pg[..., 1] = yy[None]
    mb.grid(Pg, 0, True, np.stack(np.broadcast_arrays(yy[None], (th * 3)[:, None]), -1))
    dxs = np.linspace(-X, X, 45); Pg = np.zeros((45, 5, 3)); Pg[..., 0] = dxs[:, None]; Pg[..., 1] = yy[None]; Pg[..., 2] = deck(dxs)[:, None] + .02
    mb.grid(Pg, 2, True, np.stack(np.broadcast_arrays(dxs[:, None], yy[None]), -1), flip=True)
    for s in (-1, 1):       # broad low treads at each end, as on the reference bridge
        for i in range(5):
            x = s * (X - .25 - i * .62); mb.box((x, 0, deck(x) - .02), (.10, width - .34, .10), 1)
    # abutment faces below the quay line
    for s in (-1, 1):
        x = s * (a + .001); mb.box((s * (half + .2), 0, -1.6), (.95, width, 3.0), 0)
    mb.pop()
    mb.build(name, [MATS['GT_Bridge_Stone'], MATS['GT_Stone_Dark'], MATS['GT_House_Stone']], c)
    # bioluminescent film: a skin just off the shaded intrados + abutments at the waterline
    mb = MB(); mb.push((*ctr, 0), rotz(ang))
    th = np.concatenate([np.linspace(0.02, .42, 10)]); yy = np.linspace(-width / 2 + .05, width / 2 - .05, 9)
    for s in (-1, 1):
        Pg = np.zeros((10, 9, 3)); Pg[..., 0] = s * ((a - .03) * np.cos(th))[:, None]; Pg[..., 2] = (zs + (b - .03) * np.sin(th))[:, None]; Pg[..., 1] = yy[None]
        mb.grid(Pg, 0, True)
    mb.pop()
    mb.build(name + '_BiolumAlgae', [MATS['GT_Biolum_Algae']], col('FX'))
    return dict(ctr=ctr, ang=ang, X=X, deck=deck, dx=dx, width=width)


# ------------------------------------------------------------------ railings


def railings():
    """1.5 m cast-iron panels instanced along both quays, broken at bridges and the landing."""
    def run(e, inn, gaps):
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))])
        for q in np.arange(0, s[-1] - 1.5, 1.5):
            a, b = [np.array([np.interp(q + o, s, e[:, i]) for i in (0, 1)]) for o in (0, 1.5)]
            m = (a + b) / 2
            if any(np.linalg.norm(m - g) < r for g, r in gaps):
                continue
            d = norm(b - a); p = a + inn * .30
            put('RAIL', (*p, .16), math.atan2(d[1], d[0]))
    ys = np.arange(-40, 108, .5)
    gl = [(edge_l(y), 2.35) for y in (BR1_Y, BR2_Y)] + [(edge_l(np.mean(STEPS)), 3.9)]
    run(edge_l(ys), SHORE, gl)
    run(edge_r(ys), -SHORE, [(edge_r(y), 2.35) for y in (BR1_Y, BR2_Y)])
    for y in STEPS:
        e = edge_l(y); d = SHORE; off = tangent(y) * (.3 if y > np.mean(STEPS) else -.3)
        for k in (0.2, 1.7):
            p = e + d * k + off; put('RAIL', (*p, .16), math.atan2(d[1], d[0]))


# ------------------------------------------------------------------ fountain


def build_fountain():
    c = col('FOUNTAIN')
    mb = MB()
    rad = [6.0, 5.45, 4.9, 4.35]
    for i, r in enumerate(rad):         # octagonal steps built from individual blocks so the joints and chipped edges read
        z0, z1 = -.1, .19 * (i + 1) + .03
        k = 8; R0 = r / math.cos(math.pi / 8)
        for s in range(8):
            a0, a1 = [(q + .5) / 8 * 2 * math.pi for q in (s, s + 1)]
            A, B = R0 * np.array([math.cos(a0), math.sin(a0)]), R0 * np.array([math.cos(a1), math.sin(a1)])
            inn = (r - .62) / r; m = max(3, int(np.linalg.norm(B - A) / .95))
            for j in range(m):
                t0, t1 = j / m + .004, (j + 1) / m - .004
                p = [A + (B - A) * t0, A + (B - A) * t1]
                q = [p[0], p[1], p[1] * inn, p[0] * inn]
                mb.poly_prism(q, z0, z1 + rng.uniform(-.006, .006), 0)
    mb.poly_prism([(4.0 * math.cos((s + .5) / 8 * 2 * math.pi) / math.cos(math.pi / 8), 4.0 * math.sin((s + .5) / 8 * 2 * math.pi) / math.cos(math.pi / 8)) for s in range(8)], .1, .77, 0)
    mb.build('Fountain_Steps', [MATS['GT_Stone']], c)

    def carved(name, prof, n, z=0.0):
        """prof rows: r, z, carve weight."""
        prof = np.asarray(prof, float); p2 = []
        for i in range(len(prof) - 1):
            k = max(2, int(np.linalg.norm(prof[i + 1, :2] - prof[i, :2]) / .05))
            for t in np.linspace(0, 1, k, endpoint=False):
                p2.append(prof[i] + (prof[i + 1] - prof[i]) * t)
        p2.append(prof[-1]); p2 = np.array(p2)
        m = MB(); m.lathe(p2[:, :2] + [0, z], n, 0, True, False)
        ob = m.build(name, [MATS['GT_Fountain_Stone']], c, dict(carve=np.repeat(p2[:, 2], n)))
        _adaptive(ob, 1.4)
    z = .76
    carved('Fountain_Basin', [(3.72, 0, 0), (3.72, .10, 0), (3.60, .16, 0), (3.50, .20, 0), (3.46, .30, 1), (3.46, .62, 1), (3.52, .66, 0), (3.60, .72, .7), (3.68, .80, .7),
                              (3.70, .86, 0), (3.66, .93, 0), (3.30, .93, 0), (3.22, .88, 0), (3.20, .20, 0), (.2, .16, 0)], 192, z)
    carved('Fountain_Pedestal', [(1.05, .1, 0), (1.05, .42, 0), (.92, .50, .6), (.80, .60, 0), (.56, .74, 0), (.46, 1.0, 1), (.42, 1.35, 1), (.50, 1.58, 0), (.44, 1.66, 0), (.52, 1.74, .6), (.9, 1.86, 1),
                                 (1.38, 2.05, 1), (1.62, 2.22, 0), (1.68, 2.30, .7), (1.68, 2.37, .4), (1.60, 2.40, 0), (1.50, 2.34, 0), (1.0, 2.20, 0), (.30, 2.16, 0),
                                 (.30, 2.40, 0), (.40, 2.48, .5), (.30, 2.60, 0), (.24, 2.85, 1), (.24, 3.1, 1), (.32, 3.24, 0), (.27, 3.32, 0), (.50, 3.42, 1), (.80, 3.55, 1), (.95, 3.66, .6), (.95, 3.71, 0),
                                 (.88, 3.73, 0), (.5, 3.62, 0), (.16, 3.60, 0), (.16, 3.78, 0), (.22, 3.86, .4), (.13, 4.0, 0), (.09, 4.16, 0), (.02, 4.2, 0)], 128, z)

    # water sheets: basin, middle bowl, upper bowl
    def pool(name, r, zz, imps):
        rr = np.linspace(.02, r, 40); th = np.linspace(0, 2 * math.pi, 97)
        Pg = np.stack([rr[:, None] * np.cos(th), rr[:, None] * np.sin(th), np.full((40, 97), zz)], -1)
        R_ = np.repeat(rr, 97); im = np.zeros(len(R_))
        for q in imps:
            im = np.maximum(im, np.exp(-((R_ - q) / .13) ** 2))
        m = MB(); m.grid(Pg, 0, True)
        ob = m.build(name, [MATS['GT_Fountain_Water']], c, dict(rad=R_, imp=im))
        if ob.data.polygons[200].normal.z < 0:
            ob.data.flip_normals()
    pool('Fountain_Water_Basin', 3.24, z + .72, [2.12]); pool('Fountain_Water_Mid', 1.56, z + 2.33, [1.18]); pool('Fountain_Water_Top', .90, z + 3.69, [.22])
    # falling streams follow ballistic arcs over each lip
    mb = MB()
    for r0, z0, z1, n, v in ((.95, 3.72, 2.33, 14, .42), (1.67, 2.40, .72, 22, .72)):
        T = math.sqrt(2 * (z0 - z1) / 9.8)
        for i in range(n):
            a = (i + rng.uniform(-.12, .12)) / n * 2 * math.pi; t = np.linspace(0, T, 12)
            rr = r0 - .03 + v * t * rng.uniform(.9, 1.1); zz = z + z0 - 4.9 * t * t
            pth = np.stack([rr * math.cos(a), rr * math.sin(a), zz], -1)
            mb.tube(pth, np.linspace(.050, .026, 12) * rng.uniform(.75, 1.25), 7, 0, True, False)
    for k in range(9):          # top jets
        a = k / 8 * 2 * math.pi; h = 1.15 if k == 8 else .72; rr = 0 if k == 8 else .20
        t = np.linspace(0, 1, 14); up = 4 * h * t * (1 - t) if k < 8 else h * np.sin(t * math.pi * .5)
        pth = np.stack([rr * t * 1.4 * math.cos(a), rr * t * 1.4 * math.sin(a), z + 4.18 + up - (0 if k == 8 else .3 * t)], -1)
        mb.tube(pth, np.linspace(.040, .016, 14), 7, 0, True, False)
    mb.build('Fountain_Falling_Water', [MATS['GT_Falling_Water']], c)
    # droplets for the spray: positions integrated along ballistic paths
    n = 2600; a = rng.random(n) * 6.283; t = rng.random(n) * .75; v0 = rng.uniform(2.2, 4.6, n); vr = rng.exponential(.28, n)
    pos = np.stack([vr * t * np.cos(a) * 1.4 - .12 * t, vr * t * np.sin(a) * 1.4 - .1 * t, z + 4.25 + v0 * t - 4.9 * t * t], -1)
    m2 = 1500; a2 = rng.random(m2) * 6.283; r2 = 2.12 + rng.normal(0, .16, m2); h2 = rng.exponential(.11, m2)
    p2 = np.stack([r2 * np.cos(a2), r2 * np.sin(a2), z + .74 + h2], -1)
    m3 = 900; a3 = rng.random(m3) * 6.283; r3 = 1.18 + rng.normal(0, .1, m3)
    p3 = np.stack([r3 * np.cos(a3), r3 * np.sin(a3), z + 2.36 + rng.exponential(.09, m3)], -1)
    P_ = np.concatenate([pos[pos[:, 2] > z + 2.3], p2, p3])
    put_many('DROPLET', P_, np.zeros_like(P_), rng.lognormal(-.2, .5, len(P_)) * .011)


# ------------------------------------------------------------------ decal projectors


def decal_empties():
    c = col('DECAL_PROJECTORS')
    for n, loc, rz, s in (('DECAL_Bike', (-6.8, 14.2, 0), .15, 2.0), ('DECAL_Bike2', (24.6, 23.6, 0), -.52, 1.7), ('DECAL_Arrow', (-9.0, -16.0, 0), -.45, 1.9)):
        e = bpy.data.objects.new(n, None); e.empty_display_type = 'CUBE'; e.empty_display_size = .5
        e.location = loc; e.rotation_euler = (0, 0, rz); e.scale = (s, s, s); c.objects.link(e)
