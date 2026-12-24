"""Fractal trees, cypresses, rolling hills and planting."""
import math
import numpy as np
from gt_core import MB, MATS, col, put, put_many, rng, rotz, euler, norm
import gt_ground as GR


# ------------------------------------------------------------------ fractal trees


def fractal_tree(name, seed, H=6.5, r0=.17, levels=5, leaf=.135, per=11, leafmat='GT_Leaf_A', spread=.66, trunk=.32, sides=7):
    """Self-similar branching: every limb spawns 3-4 copies of itself at the golden angle, scaled by ~0.7."""
    R = np.random.default_rng(seed); mb = MB(); L_pos, L_dir = [], []

    def limb(p, d, L, r, lv, roll):
        n = 6 if lv < 2 else 4; pts = [p]; dd = d.copy()
        for i in range(n):
            dd = norm(dd + R.normal(0, .10 + .03 * lv, 3) + np.array([0, 0, .07 if lv else 0])); pts.append(pts[-1] + dd * L / n)
        pts = np.array(pts); rad = np.linspace(r, r * .62, n + 1)
        if lv == 0: rad[0] *= 1.6; rad[1] *= 1.12
        if r > .006: mb.tube(pts, rad, max(3, sides - lv), 0, True, False)
        if lv >= levels - 1:
            m = per
            for i in range(m):
                t = R.random(); k = min(int(t * n), n - 1); q = pts[k] + (pts[k + 1] - pts[k]) * (t * n - k)
                L_pos.append(q); L_dir.append(norm(dd * .6 + R.normal(0, .75, 3) + [0, 0, .1]))
            if lv >= levels: return
        kids = 4 if lv < 2 else 3
        for c in range(kids):
            t = (.55 + .45 * (c + 1) / kids) if lv else (.62 + .38 * (c + 1) / kids)
            k = min(int(t * n), n - 1); q = pts[k] + (pts[k + 1] - pts[k]) * (t * n - k)
            roll += 2.39996; a = norm(np.cross(dd, [.31, .87, .2])); b = np.cross(dd, a); ang = spread * R.uniform(.75, 1.25) * (1.0 if c < kids - 1 else .45)
            nd = norm(dd * math.cos(ang) + (a * math.cos(roll) + b * math.sin(roll)) * math.sin(ang))
            limb(q, nd, L * R.uniform(.66, .80), rad[k] * (.62 if c < kids - 1 else .78), lv + 1, roll)
    limb(np.zeros(3), np.array([0, 0, 1.0]), H * trunk, r0, 0, R.random() * 6)
    P, D = np.array(L_pos), np.array(L_dir); n = len(P)
    up = norm(np.array([.1, .2, 1.0])); S = np.cross(D, up + R.normal(0, .5, (n, 3))); S /= np.linalg.norm(S, axis=1, keepdims=True); N = np.cross(S, D)
    l = leaf * R.uniform(.7, 1.3, n)[:, None]; w = l * .36
    V = np.stack([P, P + D * l * .45 + S * w - N * l * .08, P + D * l, P + D * l * .45 - S * w - N * l * .08], 1).reshape(-1, 3)
    i = np.arange(n) * 4; F = np.concatenate([np.stack([i, i + 1, i + 2], -1), np.stack([i, i + 2, i + 3], -1)])
    nb = mb.n; mb.add(V, F, 1, True)
    lr = np.concatenate([np.zeros(nb), np.repeat(R.random(n), 4)])
    ob = mb.build(name, [MATS['GT_Bark'], MATS[leafmat]], col('LIBRARY'), dict(lr=lr))
    return n, V[:, 2].max()


def cypress(name, seed, H=9.0, n=5200, leaf=.30):
    R = np.random.default_rng(seed); mb = MB(); mb.tube([(0, 0, 0), (0, 0, H * .9)], [.16, .03], 6, 0)
    t = R.random(n) ** .9; prof = np.sin(np.clip(t * .97 + .03, 0, 1) * math.pi) ** .55 * (1 - t * .55) * .98 + .02
    a = R.random(n) * 6.283; rr = prof * H * .105 * np.sqrt(R.uniform(.45, 1, n)) * (1 + .18 * np.sin(a * 3 + t * 9))
    P = np.stack([rr * np.cos(a), rr * np.sin(a), .35 + t * (H - .3)], -1)
    D = np.stack([np.cos(a) * .35, np.sin(a) * .35, np.ones(n)], -1) + R.normal(0, .22, (n, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True)
    S = np.cross(D, R.normal(0, 1, (n, 3))); S /= np.linalg.norm(S, axis=1, keepdims=True); l = leaf * R.uniform(.6, 1.3, n)[:, None]
    V = np.stack([P, P + D * l * .5 + S * l * .22, P + D * l, P + D * l * .5 - S * l * .22], 1).reshape(-1, 3); i = np.arange(n) * 4
    nb = mb.n; mb.add(V, np.concatenate([np.stack([i, i + 1, i + 2], -1), np.stack([i, i + 2, i + 3], -1)]), 1, True)
    mb.build(name, [MATS['GT_Bark'], MATS['GT_Leaf_Cypress']], col('LIBRARY'), dict(lr=np.concatenate([np.zeros(nb), np.repeat(R.random(n), 4)])))


def build_library():
    tops = []
    for k, (s, H, mat, sp) in enumerate(((3, 7.4, 'GT_Leaf_A', .66), (8, 6.6, 'GT_Leaf_B', .74), (21, 8.2, 'GT_Leaf_A', .58))):
        tops.append(fractal_tree('TREE%d' % k, s, H, .19, 5, .17, 11, mat, sp))
    for k, s in enumerate((5, 14, 33)):
        tops.append(fractal_tree('TREEFAR%d' % k, s, 7.6, .2, 4, .46, 12, 'GT_Leaf_Far', .70, sides=5))
    tops.append(fractal_tree('SHRUB', 44, 2.2, .04, 4, .12, 12, 'GT_Leaf_A', .8, .22, 4))
    cypress('CYPRESS', 2); return tops


# ------------------------------------------------------------------ terrain


def _vnoise(x, y, seed):
    R = np.random.default_rng(seed); T = R.random((256, 256)); xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - xi, y - yi
    u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10); g = lambda a, b: T[a & 255, b & 255]
    return (g(xi, yi) * (1 - u) + g(xi + 1, yi) * u) * (1 - v) + (g(xi, yi + 1) * (1 - u) + g(xi + 1, yi + 1) * u) * v


def fbm(x, y, s, o=4, seed=1):
    r, a, t = 0, 1, 0
    for i in range(o): r = r + a * _vnoise(x / s * 2 ** i + 37.2 * i, y / s * 2 ** i + 11.7 * i, seed + i); t += a; a *= .48
    return r / t


def _ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def height(x, y):
    R = np.hypot(x - 5, y - 60)
    h = _ss(125, 380, R) * (3 + 26 * np.maximum(fbm(x, y, 210, 3, 4) - .25, 0) * 1.35)
    h += _ss(330, 800, R) * (6 + 44 * np.maximum(fbm(x + 90, y, 380, 3, 9) - .30, 0) * 1.4)
    h += _ss(800, 1900, R) * (18 + 80 * np.maximum(fbm(x, y - 70, 760, 3, 15) - .28, 0) * 1.3)
    return h + _ss(120, 200, R) * 1.2 * fbm(x, y, 28, 3, 21) - .14


def hills():
    xs = np.concatenate([-np.geomspace(150, 2300, 90)[::-1], np.arange(-144, 145, 6.0), np.geomspace(150, 2300, 90)])
    ys = np.concatenate([np.arange(-160, 260, 6.0), np.geomspace(262, 3300, 190)])
    X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = height(X, Y); P = np.stack([X, Y, Z], -1)
    a, b = X.shape; i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij')
    f = np.stack([i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1], -1).reshape(-1, 4)
    c = P.reshape(-1, 3)[f].mean(1); d, _ = GR.across(c[:, :2]); f = f[~((d > -11) & (d < GR.W_CANAL + 11) & (c[:, 1] < 122))]
    mb = MB(); mb.add(P.reshape(-1, 3), f, 0, True); mb.build('Rolling_Hills', [MATS['GT_Hill_Meadow']], col('LANDSCAPE'))


def hill_trees():
    n = 90000; rr = 128 + 1500 * rng.random(n) ** 1.55; th = rng.uniform(-.75, math.pi + .35, n); x, y = 5 + rr * np.cos(th), 60 + rr * np.sin(th)
    R = np.hypot(x - 5, y - 60); clump = fbm(x, y, 75, 3, 51); hedge = np.abs(fbm(x, y, 130, 2, 71) - .5)
    p = _ss(.535, .60, clump) * .95 + (hedge < .008) * .9 + .010; keep = (R > 128) & (rng.random(n) < p * _ss(125, 175, R)); x, y = x[keep][:9500], y[keep][:9500]
    m = len(x); z = height(x, y) - .15; s = rng.uniform(.75, 1.45, m) * np.where(y > 700, 1.5, 1.0); k = rng.integers(0, 3, m)
    for q in range(3):
        w = k == q; put_many('TREEFAR%d' % q, np.stack([x, y, z], -1)[w], np.stack([0 * x, 0 * x, rng.random(m) * 6.3], -1)[w], np.stack([s, s, s * rng.uniform(.8, 1.1, m)], -1)[w])
    m = 420; x = rng.uniform(-420, 460, m * 6); y = rng.uniform(140, 720, m * 6); c = fbm(x, y, 48, 2, 91); w = np.nonzero((c > .665) & (np.hypot(x - 5, y - 60) > 122))[0][:m]
    s = rng.uniform(.7, 1.35, len(w)); put_many('CYPRESS', np.stack([x[w], y[w], height(x[w], y[w]) - .2], -1), np.stack([0 * s, 0 * s, rng.random(len(w)) * 6], -1), np.stack([s, s, s * rng.uniform(.9, 1.2, len(w))], -1))
    return int(keep.sum()), len(w)


def town_trees(gardens, foots):
    """Gardens between the blocks, plus named street trees."""
    n = 0
    def free(p, r):
        return all(np.linalg.norm(np.mean(f, 0) - p) > 14 or GR.rect_dist(np.array([p]), f)[0] > r for f in foots)
    for g in gardens:
        for _ in range(int(rng.integers(3, 8))):
            p = g + rng.uniform(-6.5, 6.5, 2); d = GR.across([p])[0][0]
            if -5 < d < GR.W_CANAL + 5 or not free(p, 1.4) or (abs(p[0] - 2) < 3.4 and p[1] < 80) or (abs(p[0] - 2) < 27 and p[1] < 40): continue
            far = np.hypot(p[0] - 2, p[1] + 52) > 95; s = rng.uniform(.62, 1.12)
            put(('TREEFAR%d' if far else 'TREE%d') % rng.integers(3), (*p, -.05), rng.random() * 6.3, (s, s, s * rng.uniform(.9, 1.15))); n += 1
            if rng.random() < .10: put('CYPRESS', (*(p + rng.uniform(-3, 3, 2)), -.1), rng.random() * 6, rng.uniform(.8, 1.15))
    for x, y, s, k in ((3.7, 27.6, .56, 1), (-16.2, 13.6, .60, 0), (-6.6, 19.2, .50, 2), (-25.2, 14.2, .92, 0), (-30.5, 22.0, 1.05, 2), (-22.0, 31.5, .95, 1), (-2.6, 38.4, .62, 0), (14.8, 42.6, .82, 1), (-33.0, -3.0, 1.0, 0), (46.8, 78.6, .8, 0), (52.0, 77.6, .7, 1), (37.0, 13.8, .85, 0), (34.5, 6.8, .72, 1), (55.5, 34.5, .9, 2)):
        put('TREE%d' % k, (x, y, 0), rng.random() * 6, s); n += 1
    return n


def curb_grass(foots):
    """Stray grass tufts splatted where stone meets wall, curb or water."""
    pos = []
    for poly in GR.SIDEWALKS:
        p = GR.smooth_poly(poly); i = rng.integers(0, len(p), 700); t = rng.random(700)[:, None]; q = p[i] * (1 - t) + p[(i + 1) % len(p)] * t
        c = np.mean(p, 0); q = q + (q - c) / np.linalg.norm(q - c, axis=1, keepdims=True) * rng.uniform(.02, .16, 700)[:, None]; pos.append(np.c_[q, np.full(700, .02)])
    y = rng.uniform(-40, 70, 1500); e = np.concatenate([GR.edge_l(y[:750]) + GR.SHORE * rng.uniform(.5, .75, 750)[:, None], GR.edge_r(y[750:]) - GR.SHORE * rng.uniform(.5, .75, 750)[:, None]])
    e = e[~((e[:, 1] > GR.STEPS[0] - 1) & (e[:, 1] < GR.STEPS[1] + 2.5) & (GR.across(e)[0] > -4))]; pos.append(np.c_[e, np.full(len(e), .03)])
    P = np.concatenate(pos); cl = fbm(P[:, 0], P[:, 1], 2.2, 2, 5); P = P[cl > .64]
    put_many('GRASS', P, np.stack([0 * P[:, 0], 0 * P[:, 0], rng.random(len(P)) * 6.3], -1), rng.uniform(.4, 1.05, len(P)))
    return len(P)
