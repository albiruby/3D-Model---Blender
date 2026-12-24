"""Parametric townhouses. Local frame: x along the front, y into the block, z up; front faces -y."""
import math
import numpy as np
from gt_core import MB, MATS, col, put, put_many, rng, rotz, euler, norm, mat_to_euler
from gt_materials import hexc

AWN, DEC, DETAIL = MB(), MB(), MB()          # shared meshes: awnings, projected decals, shopfront joinery
DEC_MATS = ['caffe', 'forno', 'libri', 'fiori', 'osteria', 'vino', 'albergo', 'grime_a', 'grime_b']
DET_MATS = ['GT_Painted_Front', 'GT_Stone', 'GT_Iron', 'GT_Brass', 'GT_Timber_Dark', 'GT_Dark']
FOOT, ROOFS, CHIMS = [], [], []
TILE_PAL = [hexc(h) for h in ('#b96d42', '#c47f50', '#a5593a', '#c9915b', '#d0a66e', '#924c30', '#c0926b', '#864730', '#ba764c', '#cfaa7c')]
WARM = np.array([1.0, .70, .38])
SH = {k: hexc(v) for k, v in dict(green='#4f6b52', teal='#5f8379', grey='#8f8f84', sage='#7d8d6c', brown='#6f4a30', blue='#5f7488', olive='#6a6b40').items()}
CL = {k: hexc(v) for k, v in dict(red='#b2402f', taupe='#8d7a62', brown='#a4683f', green='#6f9a82', gold='#d49a3e', rust='#b8583a', blue='#6d8fa3', rose='#c98270').items()}
FL = [(.82, .07, .09), (.86, .22, .34), (.95, .52, .10), (.80, .28, .62), (.95, .88, .80), (.90, .10, .22)]


class Facade:
    """Maps facade coordinates (along, out, up) to world space. BASE lifts whole houses onto hillsides."""
    BASE = 0.0

    def __init__(s, o, u, L):
        s.o, s.u, s.L = np.asarray(o, float), np.asarray(u, float), L
        s.n = np.array([s.u[1], -s.u[0]]); s.a = math.atan2(s.u[1], s.u[0])

    def p(s, x, o, z):
        q = s.o + s.u * x + s.n * o
        return (q[0], q[1], z + Facade.BASE)


def _wall(mb, F, H, holes, z0=0.0, mat=0):
    """Facade grid with rectangular openings plus their reveals."""
    xs = sorted({0.0, F.L, *[h[0] for h in holes], *[h[1] for h in holes]})
    zs = sorted({z0, H, *[h[2] for h in holes], *[h[3] for h in holes]})
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(h[0] < cx < h[1] and h[2] < cz < h[3] for h in holes):
                continue
            a, b, c, d = xs[i], xs[i + 1], zs[j], zs[j + 1]
            mb.quad(F.p(a, 0, c), F.p(b, 0, c), F.p(b, 0, d), F.p(a, 0, d), mat, np.array([[a, c], [b, c], [b, d], [a, d]]))
    for (a, b, c, d) in holes:
        r = -.24
        for q in ((F.p(a, 0, c), F.p(a, 0, d), F.p(a, r, d), F.p(a, r, c)), (F.p(b, 0, d), F.p(b, 0, c), F.p(b, r, c), F.p(b, r, d)),
                  (F.p(a, 0, d), F.p(b, 0, d), F.p(b, r, d), F.p(a, r, d)), (F.p(b, 0, c), F.p(a, 0, c), F.p(a, r, c), F.p(b, r, c))):
            mb.quad(*q, mat, np.array([[0, 0], [0, 1], [.2, 1], [.2, 0]]))


def fbox(mb, F, x0, x1, o0, o1, z0, z1, mat, color=None):
    c = F.p((x0 + x1) / 2, (o0 + o1) / 2, (z0 + z1) / 2)
    mb.box(c, (x1 - x0, abs(o1 - o0), z1 - z0), mat, rotz(F.a), color)


def decal(F, x0, x1, z0, z1, img, off=.006):
    DEC.quad(F.p(x0, off, z0), F.p(x1, off, z0), F.p(x1, off, z1), F.p(x0, off, z1), DEC_MATS.index(img), np.array([[0, 0], [1, 0], [1, 1], [0, 1.]]))


def lit(kind, k=1.0):
    return tuple(WARM * k * rng.uniform(.75, 1.25))


def window(mb, F, x, z, w, h, shut=None, box=None, room=3, light=None, surround=True, frame='#e8dfcc', far=False):
    """Opening is assumed cut already. Casement + interior-mapped pane + trim + shutters + planter + grime."""
    if light is None:
        light = rng.choice([.10, .22, 1.2, 2.0], p=[.30, .25, .30, .15])
    put('PANE', F.p(x, -.155, z), F.a, (w, 1, h), lit(3, light), (w, room, h))
    put('CASEMENT', F.p(x, -.13, z), F.a, (w, 1, h), hexc(frame))
    if surround and not far:
        s = 2; t = .13
        fbox(mb, F, x - w / 2 - t, x - w / 2, -.02, .045, z, z + h, s); fbox(mb, F, x + w / 2, x + w / 2 + t, -.02, .045, z, z + h, s)
        fbox(mb, F, x - w / 2 - t - .05, x + w / 2 + t + .05, -.02, .085, z + h, z + h + .17, s)
    fbox(mb, F, x - w / 2 - .18, x + w / 2 + .18, -.16, .13, z - .10, z, 2)
    if shut is not None:
        sw = w * .5 / .5
        for sgn in (-1, 1):
            op = rng.uniform(.03, .16) if rng.random() < .82 else rng.uniform(.4, 1.0)
            xx = x + sgn * (w / 2 + .06); r = F.a + (0 if sgn > 0 else math.pi)
            a = r - op if sgn > 0 else r + op
            put('SHUTTER', F.p(xx, .075, z - .02), a, (sw, 1, h + .04), SH[shut])
    if box is not None:
        put('FLOWERBOX%d' % rng.integers(3), F.p(x, .13, z - .12), F.a, ((w + .22), 1, 1.0), FL[int(rng.integers(len(FL)))] if box is True else box)
    if not far:
        decal(F, x - w / 2 - .16, x + w / 2 + .16, z - .1 - rng.uniform(1.0, 1.7), z - .1, rng.choice(['grime_a', 'grime_b']))


def awning(F, x0, x1, z=3.02, d=1.75, drop=.72, c='red', o0=.06):
    c = CL[c]; L = x1 - x0; n = max(8, int(L * 12)); xs = np.linspace(x0, x1, n + 1); t = np.linspace(0, 1, 9)
    P = np.zeros((9, n + 1, 3)); U = np.zeros((9, n + 1, 2))
    for i, q in enumerate(t):
        sag = .05 * math.sin(q * math.pi) + .012 * np.sin(xs * 7.0) * q
        pts = np.array([F.p(x, o0 + d * q, 0) for x in xs]); P[i] = pts; P[i, :, 2] = z - drop * q - sag; U[i, :, 0] = xs - x0; U[i, :, 1] = q * 1.9
    AWN.grid(P, 0, True, U, c)
    lo = P[-1].copy(); lo[:, 2] -= .20 + .05 * np.abs(np.sin((xs - x0) / .42 * math.pi)); U2 = np.stack([U[-1], U[-1] + [0, .2]])
    AWN.grid(np.stack([P[-1], lo]), 0, True, U2, c)
    for x in (x0 + .04, x1 - .04):
        AWN.rod(F.p(x, o0, z - drop - .15), F.p(x, o0 + d, z - drop - .02), .013, 6, 1); AWN.rod(F.p(x, o0, z), F.p(x, o0 + d, z - drop - .01), .011, 6, 1)
    AWN.rod(F.p(x0, o0 + d, z - drop - .02), F.p(x1, o0 + d, z - drop - .02), .015, 6, 1); AWN.rod(F.p(x0, o0, z), F.p(x1, o0, z), .03, 6, 1)


def shop(F, x0, x1, room, sign=None, c='#5a3a24', door=None, top=3.0, light=5.2):
    """Timber shopfront standing in a full-width opening: riser, bays, transom, fascia, optional glazed door bay."""
    c = hexc(c); W = x1 - x0; o = -.02
    fbox(DETAIL, F, x0 - .16, x1 + .16, -.05, .16, top, top + .52, 0, c); fbox(DETAIL, F, x0 - .24, x1 + .24, -.05, .26, top + .52, top + .62, 0, c); fbox(DETAIL, F, x0 - .2, x1 + .2, -.05, .20, top - .06, top, 0, c)
    if sign:
        r = dict(forno=3.4, libri=4.0, vino=3.65, fiori=4.0, caffe=2.67)[sign]; w = min(W * .8, .42 * r); m = (x0 + x1) / 2
        decal(F, m - w / 2, m + w / 2, top + .05, top + .05 + w / r, sign, .165)
    n = max(2, int(round(W / 1.45))); bw = W / n; dn = None if door is None else (door if door >= 0 else n + door)
    for i in range(n + 1):
        x = x0 + i * bw; fbox(DETAIL, F, x - .075, x + .075, -.08, .09, .12, top, 0, c); fbox(DETAIL, F, x - .10, x + .10, -.06, .12, .12, .30, 0, c)
    fbox(DETAIL, F, x0 - .1, x1 + .1, -.2, .12, .0, .14, 1)
    for i in range(n):
        a, b = x0 + i * bw + .075, x0 + (i + 1) * bw - .075; w = b - a; m = (a + b) / 2
        if i == dn:
            z0, z1 = .16, 2.42
            for q in (a + .06, b - .06):
                fbox(DETAIL, F, q - .06, q + .06, -.12, -.05, z0, z1, 0, c)
            fbox(DETAIL, F, a, b, -.12, -.05, z0, z0 + .62, 0, c); fbox(DETAIL, F, a, b, -.12, -.05, z1 - .1, z1, 0, c)
            put('PANE', F.p(m, -.10, z0 + .6), F.a, (w - .2, 1, z1 - z0 - .68), lit(room, light), (w - .2, room, z1 - z0 - .68))
            DETAIL.ball(F.p(b - .16, -.02, 1.12), .035, 8, 6, 3)
        else:
            fbox(DETAIL, F, a, b, -.12, -.02, .12, .66, 0, c); fbox(DETAIL, F, a + .1, b - .1, -.03, .005, .24, .56, 0, c)
            fbox(DETAIL, F, a, b, -.14, .05, .66, .71, 0, c)
            put('PANE', F.p(m, -.09, .71), F.a, (w, 1, 1.66), lit(room, light), (w, room, 1.66))
            fbox(DETAIL, F, m - .018, m + .018, -.09, -.05, .71, 2.37, 0, c)
        fbox(DETAIL, F, a, b, -.12, -.01, 2.37, 2.46, 0, c)
        put('PANE', F.p(m, -.09, 2.46), F.a, (w, 1, top - 2.52), lit(room, light * .9), (w, room, top - 2.52))


# ------------------------------------------------------------------ roofs


def tiles_on(poly, e, s, far, tint0, avoid=(), fade=0.0):
    """Fill a planar roof polygon (world coords) with tile instances. e = eave dir, s = up-slope dir."""
    poly = np.asarray(poly, float); n = np.cross(e, s); o = poly[0]
    q = np.stack([(poly - o) @ e, (poly - o) @ s], -1)
    px, py = (.81, 1.20) if far else (.27, .40)
    X = np.arange(q[:, 0].min() + px * .5, q[:, 0].max(), px); Y = np.arange(q[:, 1].min() - (.0 if not far else -.42), q[:, 1].max() - (.1 if not far else .3), py)
    gx, gy = np.meshgrid(X, Y); g = np.stack([gx.ravel(), gy.ravel()], -1)
    c = g + [0, .2 if not far else 0]
    ins = np.ones(len(g), bool); area = 0.5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
    for i in range(len(q)):
        a, b = q[i], q[(i + 1) % len(q)]; ab = b - a; L = np.linalg.norm(ab)
        if L < 1e-6: continue
        ins &= ((ab[0] * (c[:, 1] - a[1]) - ab[1] * (c[:, 0] - a[0])) / L * np.sign(area)) > -.02
    g = g[ins]
    P = o + g[:, :1] * e + g[:, 1:] * s
    for (ctr, u, hx, hy) in avoid:                     # skip under dormers and chimneys
        d = (P + s * .2)[:, :2] - ctr; uu = np.array([-u[1], u[0]])
        P = P[~((np.abs(d @ u) < hx) & (np.abs(d @ uu) < hy))]
    m = len(P)
    if m == 0: return
    P = P + n * rng.normal(.0, .004, m)[:, None] + e * rng.normal(0, .006, m)[:, None]
    ang = np.array(mat_to_euler(np.stack([e, s, n], -1)))
    R = np.tile(ang, (m, 1)); R[:, 2] += rng.normal(0, .02, m)
    pick = np.clip(rng.normal(tint0, 2.6, m), 0, 9.99).astype(int)
    pal = np.array(TILE_PAL)[pick] * rng.uniform(.72, 1.22, (m, 1)); pal = pal * (1 - fade) + np.array(hexc('#bb9474')) * fade
    put_many('TILE9' if far else 'TILE', P + n * .03, R, np.ones(m) * (1 if far else 1.0), pal)


def ridge(a, b, tint0, r=1.0):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d /= L
    side = norm(np.cross(d, [0, 0, 1])); up = np.cross(side, d); eu = mat_to_euler(np.stack([side, d, up], -1))
    for t in np.arange(0, L - .1, .40):
        c = np.array(TILE_PAL[int(np.clip(rng.normal(tint0, 2), 0, 9.9))]) * rng.uniform(.75, 1.15)
        put('RIDGE', a + d * t + [0, 0, .02], eu, r, c)


def roof(mb, F, w, d, H, kind, pitch, tint0, far, avoid, fade, over=.48):
    """Returns roof height function z(x,y) in local coordinates."""
    o = over; k = pitch
    P = lambda x, y, z: np.array(F.p(x, -y, z))
    ex = np.array([*F.u, 0]); ey = np.array([*(-F.n), 0]); base = H + .08 - o * k * .55
    def plane(pts, e, sdir):
        s = norm(sdir + np.array([0, 0, k])); tiles_on(pts, e, s, far, tint0, avoid, fade)
        mb.add(pts, [tuple(range(len(pts)))], 3); mb.add(np.array(pts) - [0, 0, .10], [tuple(range(len(pts)))[::-1]], 4)
        a, b = np.array(pts[0]), np.array(pts[1])                 # eave fascia + gutter
        mb.quad(a - [0, 0, .11], b - [0, 0, .11], b + [0, 0, .015], a + [0, 0, .015], 4)
        if not far:
            out_ = -norm(sdir); mb.tube([a + out_ * .05 - [0, 0, .05], b + out_ * .05 - [0, 0, .05]], .055, 7, 5)
    if kind == 'gable':
        zr = base + (d / 2 + o) * k; g = .30
        A = [P(-g, -o, base), P(w + g, -o, base), P(w + g, d / 2, zr), P(-g, d / 2, zr)]
        B = [P(w + g, d + o, base), P(-g, d + o, base), P(-g, d / 2, zr), P(w + g, d / 2, zr)]
        plane(A, ex, ey); plane(B, -ex, -ey); ridge(P(-g, d / 2, zr), P(w + g, d / 2, zr), tint0)
        for x, s in ((0, 1), (w, -1)):          # gable walls
            q = [P(x, 0, H), P(x, d, H), P(x, d / 2, H + d / 2 * k)]; q = q[::-1] if s > 0 else q
            q = [q[0], q[1], q[2]]
            uv = np.array([[d / 2, H + d / 2 * k], [d, H], [0, H]]) if s > 0 else np.array([[0, H], [d, H], [d / 2, H + d / 2 * k]])
            mb.add(q, np.array([[0, 1, 2]]), 0, False, uv)
        if not far:
            for x in (-g, w + g):               # barge tiles along the verge
                ridge(P(x, -o, base), P(x, d / 2, zr), tint0, .72); ridge(P(x, d + o, base), P(x, d / 2, zr), tint0, .72)
        return lambda x, y: base + (min(y, d - y) + o) * k
    # hip
    m = min(w, d) / 2 + o; zr = base + m * k
    c = [P(-o, -o, base), P(w + o, -o, base), P(w + o, d + o, base), P(-o, d + o, base)]
    if w >= d:
        r0, r1 = P(-o + m, d / 2, zr), P(w + o - m, d / 2, zr)
        fs = [([c[0], c[1], r1, r0], ex, ey), ([c[1], c[2], r1], ey, -ex), ([c[2], c[3], r0, r1], -ex, -ey), ([c[3], c[0], r0], -ey, ex)]
        hips = [(c[0], r0), (c[3], r0), (c[1], r1), (c[2], r1)]
    else:
        r0, r1 = P(w / 2, -o + m, zr), P(w / 2, d + o - m, zr)
        fs = [([c[0], c[1], r0], ex, ey), ([c[1], c[2], r1, r0], ey, -ex), ([c[2], c[3], r1], -ex, -ey), ([c[3], c[0], r0, r1], -ey, ex)]
        hips = [(c[0], r0), (c[1], r0), (c[2], r1), (c[3], r1)]
    for pts, e, s in fs:
        plane(pts, e, s)
    for a, b in hips + ([(r0, r1)] if np.linalg.norm(r1 - r0) > .3 else []):
        ridge(a, b, tint0)
    return lambda x, y: base + (min(x, w - x, y, d - y) + o) * k


def dormer(mb, F, x, y, zf, k, tint0):
    """Small gabled dormer rising from the front slope."""
    w, h = 1.36, 1.12; z0 = zf(x, y) - .12; run = 2.1
    D = Facade(F.p(x - w / 2, -y, 0)[:2], F.u, w)
    _wall(mb, D, z0 + h + .1, [(.30, w - .30, z0 + .24, z0 + h - .04)], z0)
    window(mb, D, w / 2, z0 + .24, w - .6, h - .28, None, None, 3, rng.choice([.2, 1.4]), False)
    for s, xx in ((-1, 0), (1, w)):
        q = [D.p(xx, 0, z0), D.p(xx, 0, z0 + h + .1), D.p(xx, -run, z0 + h + .1), D.p(xx, -run, z0)]
        mb.quad(*(q if s < 0 else q[::-1]), 0, np.array([[0, 0], [0, h], [run, h], [run, 0]]))
    zt = z0 + h + .06; pk = .46; rise = (w / 2 + .18) * pk
    mb.add([D.p(0, 0, zt), D.p(w, 0, zt), D.p(w / 2, 0, zt + w / 2 * pk)], np.array([[0, 1, 2]]), 0)
    ex, ey = np.array([*F.u, 0]), np.array([*(-F.n), 0])
    a, b = -.18, -.20 - w * .0
    for s in (-1, 1):
        x0 = w / 2 + s * (w / 2 + .18)
        e0, e1 = np.array(D.p(x0, .2, zt - .08)), np.array(D.p(x0, -run, zt - .08)); r0, r1 = np.array(D.p(w / 2, .2, zt - .08 + rise)), np.array(D.p(w / 2, -run, zt - .08 + rise))
        e = ey if s > 0 else -ey; sl = norm(-s * ex + np.array([0, 0, pk]))
        pts = [e0, e1, r1, r0] if s > 0 else [e1, e0, r0, r1]
        tiles_on(pts, e, sl, False, tint0); mb.add(np.array(pts), [(0, 1, 2, 3)], 3); mb.add(np.array(pts) - [0, 0, .07], [(3, 2, 1, 0)], 4)
        mb.quad(e0 - [0, 0, .08], r0 - [0, 0, .08], r0 + [0, 0, .02], e0 + [0, 0, .02], 4)
    ridge(D.p(w / 2, .22, zt - .06 + rise), D.p(w / 2, -run, zt - .06 + rise), tint0, .85)


def chimney(mb, F, x, y, zf, h=1.7, s=(.95, .62), pots=2, far=False):
    z = zf(x, y) + Facade.BASE; c = F.p(x, -y, 0)[:2]; R = rotz(F.a)
    mb.box((*c, z + h / 2 - .5), (s[0], s[1], h + 1), 0, R); top = z + h
    for q, e, t in ((0, .16, .09), (.09, .26, .08), (.17, .10, .07)):
        mb.box((*c, top + q + t / 2), (s[0] + e, s[1] + e, t), 2 if q != .17 else 0, R)
    if far:
        put('CHIMPOT', (*c, top + .2), 0, 1.2)
        return
    for i in range(pots):
        o = (i - (pots - 1) / 2) * .42; put('CHIMPOT', (c[0] + F.u[0] * o, c[1] + F.u[1] * o, top + .22), rng.random() * 6, rng.uniform(.9, 1.1))
    CHIMS.append((c[0], c[1], top + .75))


# ------------------------------------------------------------------ house


def house(name, p0, p1, d, H, color, kind='gable', pitch=.50, front=(), right=(), back=(), left=(), dorm=(), chim=(), tint0=4, far=False,
          quoin=True, plinth=True, fade=0.0, cornice=True, string=None, mats0='GT_Plaster'):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); w = np.linalg.norm(p1 - p0); u = (p1 - p0) / w; n = np.array([u[1], -u[0]])
    F = Facade(p0, u, w); mb = MB()
    sides = [(F, front), (Facade(p1, -n, d), right), (Facade(p1 - n * d, -u, w), back), (Facade(p0 - n * d, n, d), left)]
    FOOT.append([p0, p1, p1 - n * d, p0 - n * d])
    for S_, items in sides:
        holes = []
        for it in items:
            t = it[0]
            if t == 'win': _, x, z, ww, hh, kw = it; holes.append((x - ww / 2, x + ww / 2, z, z + hh))
            if t == 'shop': _, a, b, kw = it; holes.append((a, b, .12, 3.0))
        _wall(mb, S_, H, holes)
        for it in items:
            t = it[0]
            if t == 'win': _, x, z, ww, hh, kw = it; window(mb, S_, x, z, ww, hh, far=far, **kw)
            elif t == 'shop': _, a, b, kw = it; shop(S_, a, b, **kw)
            elif t == 'awn': _, a, b, kw = it; awning(S_, a, b, **kw)
            elif t == 'door': put('DOOR', S_.p(it[1], .0, .13), S_.a, it[2] if len(it) > 2 else 1.0)
            elif t == 'balcony': put('BALCONY', S_.p(it[1], 0, it[2]), S_.a)
            elif t == 'grille': put('GRILLE', S_.p(it[1], .05, it[2]), S_.a, (it[3], 1, it[4]))
            elif t == 'lamp': put('WALL_LAMP', S_.p(it[1], 0, it[2]), S_.a)
            elif t == 'sign': _, x, z, ww, img = it; r = dict(caffe=2.67, osteria=2.44, albergo=2.25, fiori=4.0)[img]; decal(S_, x - ww / 2, x + ww / 2, z, z + ww / r, img)
            elif t == 'ivy':
                _, x0, x1, z0, z1, dens = it
                for _k in range(int(dens * (x1 - x0) * (z1 - z0))):
                    q = rng.random() ** 1.5; put('IVY_PATCH', S_.p(rng.uniform(x0, x1), .02, z0 + (z1 - z0) * q - .4), S_.a + rng.uniform(-.1, .1), rng.uniform(.7, 1.15))
        L = S_.L
        if cornice:
            for a, b, o in ((H - .32, H - .22, .07), (H - .22, H - .10, .14), (H - .10, H + .02, .24)):
                fbox(mb, S_, -o, L + o, -.02, o, a, b, 2)
        if string:
            fbox(mb, S_, -.05, L + .05, -.02, .06, string, string + .14, 2)
        if plinth and not far:
            hs = sorted([(h[0], h[1]) for h in holes if h[2] < .6] + [(it[1] - .86, it[1] + .86) for it in items if it[0] == 'door']); x = 0.0
            for a, b in hs + [(L, L)]:
                if a - x > .05: fbox(mb, S_, x, a, -.02, .055, -.1, .62, 1)
                x = max(x, b)
        if quoin and not far:
            z, i = .62, 0
            while z < H - .62:
                q = .42 if i % 2 else .27
                fbox(mb, S_, -.028, q, -.02, .028, z + .012, z + .318, 2); fbox(mb, S_, L - (.69 - q), L + .028, -.02, .028, z + .012, z + .318, 2); z += .33; i += 1
    av = [(np.array(F.p(x, -(y + 1.0), 0)[:2]), u, .62, 1.05) for x, y in dorm] + [(np.array(F.p(x, -y, 0)[:2]), u, .52, .40) for x, y in chim]
    zf = roof(mb, F, w, d, H, kind, pitch, tint0, far, av, fade)
    for x, y in dorm: dormer(mb, F, x, y, zf, pitch, tint0)
    for x, y in chim: chimney(mb, F, x, y, zf, rng.uniform(1.2, 1.8), pots=int(rng.integers(1, 3)), far=far)
    ob = mb.build(name, [MATS[m] for m in (mats0, 'GT_House_Stone', 'GT_Stone', 'GT_Roof_Base', 'GT_Timber_Dark', 'GT_Iron')], col('BUILDINGS'))
    c = hexc(color); ob.color = (*c, 1)
    return F, zf


def upper(L, n, z, w=1.0, h=1.55, m=None, **kw):
    """n evenly spaced upper-storey windows."""
    m = L / (n * 2) if m is None else m
    return [('win', x, z, w, h, dict(kw)) for x in (np.linspace(m, L - m, n) if n > 1 else [L / 2])]


def arch_block(name, p0, p1, d, H, ax, aw, spring, color, wins=(), tint0=4, kind='gable'):
    """Building carried over a street on a round arch."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); w = np.linalg.norm(p1 - p0); u = (p1 - p0) / w; n = np.array([u[1], -u[0]])
    F = Facade(p0, u, w); B = Facade(p1 - n * d, -u, w); mb = MB(); r = aw / 2
    FOOT.append([p0, p0 + u * (ax - r), p0 + u * (ax - r) - n * d, p0 - n * d]); FOOT.append([p0 + u * (ax + r), p1, p1 - n * d, p0 + u * (ax + r) - n * d])
    for S_, cx, items in ((F, ax, wins), (B, w - ax, ())):
        holes = [(it[1] - it[3] / 2, it[1] + it[3] / 2, it[2], it[2] + it[4]) for it in items if it[0] == 'win']
        top = spring + r + .35
        for a, b in ((0, cx - r), (cx + r, w)):
            mb.quad(S_.p(a, 0, 0), S_.p(b, 0, 0), S_.p(b, 0, top), S_.p(a, 0, top), 0, np.array([[a, 0], [b, 0], [b, top], [a, top]]))
        th = np.linspace(math.pi, 0, 25)
        for i in range(24):
            xa, za, xb, zb = cx + r * math.cos(th[i]), spring + r * math.sin(th[i]), cx + r * math.cos(th[i + 1]), spring + r * math.sin(th[i + 1])
            mb.quad(S_.p(xa, 0, za), S_.p(xb, 0, zb), S_.p(xb, 0, top), S_.p(xa, 0, top), 0, np.array([[xa, za], [xb, zb], [xb, top], [xa, top]]))
            t0, t1 = th[i], th[i + 1]
            if i % 2 == 0:
                t1 = th[min(i + 2, 24)] + .012; o1 = .07
                q = [(cx + (r + e) * math.cos(t), spring + (r + e) * math.sin(t)) for t, e in ((t0, -.02), (t1, -.02), (t1, .36), (t0, .36))]
                v = [S_.p(x, -.05, z) for x, z in q] + [S_.p(x, o1, z) for x, z in q]
                mb.add(v, np.array([[4, 5, 6, 7], [0, 4, 7, 3], [1, 2, 6, 5], [0, 1, 5, 4], [3, 7, 6, 2]]), 2)
        for s in (-1, 1):
            x = cx + s * (r + .17)
            for k in range(int(spring / .38)):
                q = .19 if k % 2 else .27; fbox(mb, S_, x - q, x + q, -.05, .06, k * .38 + .01, k * .38 + .37, 2)
        G = Facade(S_.o, S_.u, w); _wall(mb, G, H, holes, top)
        for it in items:
            if it[0] == 'win': window(mb, S_, *it[1:5], **it[5])
            elif it[0] == 'lamp': put('WALL_LAMP', S_.p(it[1], 0, it[2]), S_.a)
            elif it[0] == 'sign': decal(S_, it[1] - it[3] / 2, it[1] + it[3] / 2, it[2], it[2] + it[3] / 2.44, it[4])
        for a, b, o in ((H - .32, H - .22, .07), (H - .22, H - .10, .14), (H - .10, H + .02, .24)):
            fbox(mb, S_, 0, w, -.02, o, a, b, 2)
    # vaulted passage
    th = np.linspace(math.pi, 0, 25); prof = [(ax - r, 0)] + [(ax + r * math.cos(t), spring + r * math.sin(t)) for t in th] + [(ax + r, 0)]
    yy = np.linspace(0, -d, 9); Pg = np.array([[F.p(x, y, z) for x, z in prof] for y in yy]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(prof), axis=0), axis=1))])
    mb.grid(Pg, 1, True, np.stack(np.broadcast_arrays(yy[:, None], s[None]), -1))
    for S_ in (Facade(p1, -n, d), Facade(p0 - n * d, n, d)):
        mb.quad(S_.p(0, 0, 0), S_.p(d, 0, 0), S_.p(d, 0, H), S_.p(0, 0, H), 0, np.array([[0, 0], [d, 0], [d, H], [0, H]]))
    zf = roof(mb, F, w, d, H, kind, .46, tint0, False, (), 0.0)
    ob = mb.build(name, [MATS[m] for m in ('GT_Plaster', 'GT_House_Stone', 'GT_Stone', 'GT_Roof_Base', 'GT_Timber_Dark', 'GT_Iron')], col('BUILDINGS'))
    ob.color = (*hexc(color), 1)
    return F, zf


def flush_shared():
    AWN.build('Awnings', [MATS['GT_Awning_Linen'], MATS['GT_Iron']], col('SHOPFRONTS'))
    DEC.build('Projected_Decals', [MATS['GT_Decal_' + k] for k in DEC_MATS], col('SHOPFRONTS'))
    DETAIL.build('Shopfront_Joinery', [MATS[k] for k in DET_MATS], col('SHOPFRONTS'))
