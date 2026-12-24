"""Everything that stands in the streets: market stalls, cafe terraces, lanterns, string lights, boats, planters."""
import math
import numpy as np
import bpy
from gt_core import MB, MATS, col, put, rng, rotz, euler, norm
from gt_buildings import Facade, CL, FL
from gt_materials import hexc
import gt_ground as GR

SEATS, STRINGS = [], []
GZ = GR.ground_z


def rot2(a): return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])


# ------------------------------------------------------------------ market stalls


def stall(name, x, y, a, color, kind, W=2.7, D=1.5):
    z0 = GZ(x, y); R = rot2(a); mb = MB(); mb.push((x, y, z0), rotz(a))
    for sx in (-1, 1):
        for sy, h in ((-1, 2.08), (1, 2.52)):
            mb.box((sx * (W / 2 - .05), sy * (D / 2 - .05), h / 2), (.075, .075, h), 0)
        mb.box((sx * (W / 2 - .05), 0, 2.20), (.05, D, .05), 0, euler(.285, 0, 0))
    for sy, h in ((-1, 2.05), (1, 2.48)): mb.box((0, sy * (D / 2 - .05), h), (W + .1, .06, .07), 0)
    n, m = 34, 9; xs = np.linspace(-W / 2 - .25, W / 2 + .25, n); t = np.linspace(0, 1, m); P = np.zeros((m, n, 3)); U = np.zeros((m, n, 2))
    for i, q in enumerate(t):
        P[i, :, 0] = xs; P[i, :, 1] = D / 2 + .22 - q * (D + .78); P[i, :, 2] = 2.62 - .60 * q - .05 * np.sin(q * math.pi) - .018 * np.sin((xs + W) * 5.2) * math.sin(q * math.pi); U[i, :, 0] = xs + 5; U[i, :, 1] = q * 2
    mb.grid(P[:, ::-1], 1, True, U[:, ::-1], CL[color])
    for row, sg in ((P[-1], -1), (P[0], 1)):
        lo = row - [0, 0, .17] - np.stack([0 * xs, 0 * xs, .05 * np.abs(np.sin(xs / .42 * math.pi))], -1); mb.grid(np.stack([row, lo]), 1, True, np.stack([U[0], U[0] + [0, .2]]), CL[color])
    mb.box((0, .05, .74), (W - .1, D - .25, .05), 0); mb.box((0, -D / 2 + .16, .38), (W - .12, .04, .70), 2)
    for k in range(9): mb.box((-W / 2 + .2 + k * (W - .4) / 8, -D / 2 + .135, .38), (.02, .012, .68), 0)
    mb.pop(); mb.build(name, [MATS['GT_Timber'], MATS['GT_Awning_Linen'], MATS['GT_Crate']], col('MARKET'))
    w = lambda lx, ly: (R @ np.array([lx, ly])) + (x, y)
    if kind == 'fruit':
        kinds = [('#e08a1e', .042, 'FRUIT'), ('#b8231c', .040, 'FRUIT'), ('#e8c21e', .038, 'FRUIT'), ('#6d9a2c', .040, 'FRUIT'), ('#c9421f', .046, 'FRUIT'), ('#5b2350', .034, 'FRUIT'), ('#3f7a2a', .10, 'LONGFRUIT'), ('#e3702a', .11, 'LONGFRUIT'), (None, .9, 'LETTUCE')]
        def crate(lx, ly, z, tilt, ca, k, s=1.0):
            q = w(lx, ly); put('CRATE', (*q, z), (tilt, 0, a + ca), s, hexc('#ffffff')); M_ = rotz(a + ca) @ euler(tilt, 0, 0); c, r, as_ = kinds[k]
            cnt = 60 if as_ == 'FRUIT' else (14 if as_ == 'LONGFRUIT' else 9)
            for i in range(cnt):
                p = np.array([rng.uniform(-.26, .26), rng.uniform(-.165, .165), 0]); p[2] = .17 + .10 * (1 - (p[0] / .3) ** 2) * (1 - (p[1] / .2) ** 2) * rng.uniform(.5, 1.1)
                v = M_ @ (p * s) + [*q, z]; tn = np.array(hexc(c)) * rng.uniform(.8, 1.2) if c else (1, 1, 1)
                put(as_, v, (rng.uniform(-.6, .6), rng.uniform(-.6, .6), rng.random() * 6.3), r * rng.uniform(.88, 1.12) * s, tn)
        ks = list(rng.permutation(9))
        for i in range(4):
            crate(-W / 2 + .42 + i * (W - .84) / 3, -.36, z0 + .80, .30, 0, ks[i]); crate(-W / 2 + .42 + i * (W - .84) / 3, .10, z0 + .92, .30, 0, ks[(i + 4) % 9])
        for lx, ly, ca, z, k in ((-W / 2 - .42, -.35, .2, 0, 8), (W / 2 + .45, -.5, -.3, 0, 1), (W / 2 + .5, .12, .1, 0, 0), (W / 2 + .47, -.46, .15, .27, 3), (-.6, -D / 2 - .30, .05, 0, 2), (.2, -D / 2 - .32, -.08, 0, 4), (-W / 2 - .4, .3, 1.5, 0, 6)):
            crate(lx, ly, z0 + z, 0, ca, k)
    else:
        for i in range(8):
            for j, (ly, z) in enumerate(((-.42, .77), (0, .90), (.38, 1.02))):
                q = w(-W / 2 + .24 + i * (W - .48) / 7, ly); s = rng.uniform(.8, 1.05); put('BUCKET', (*q, z0 + z), rng.random() * 6, .72 * s, rng.choice([hexc('#7f9c97'), hexc('#d9d0bb'), hexc('#5b7284')])); put('BOUQUET%d' % rng.integers(4), (*q, z0 + z + .19), rng.random() * 6, s * .95, FL[int(rng.integers(6))])
        for lx, ly in ((-1.65, -.5), (-1.75, .1), (-1.6, .65), (1.65, -.6), (1.8, 0), (1.62, .6), (-1.2, -1.12), (-.7, -1.2), (.0, -1.15), (.65, -1.18), (1.25, -1.1), (2.1, -.95), (-2.1, -.9)):
            q = w(lx, ly); s = rng.uniform(1.0, 1.35)
            if rng.random() < .4: put('CRATE', (*q, z0), a + rng.uniform(-.3, .3), 1.0); [put('BOUQUET%d' % rng.integers(4), (*(q + rng.uniform(-.17, .17, 2)), z0 + .1), rng.random() * 6, .9, FL[int(rng.integers(6))]) for _ in range(4)]
            else: put('BUCKET', (*q, z0), rng.random() * 6, s, rng.choice([hexc('#7f9c97'), hexc('#c9bfa8'), hexc('#a8683f'), hexc('#5b7284')])); put('BOUQUET%d' % rng.integers(4), (*q, z0 + .26 * s), rng.random() * 6, s * 1.15, FL[int(rng.integers(6))])


# ------------------------------------------------------------------ terraces


def table(p, n=3, parasol=False, occ=.5, a0=None):
    z = GZ(*p); put('TABLE', (*p, z), rng.random() * 6.3, 1.0, hexc(str(rng.choice(['#5e86a0', '#c9b27a', '#a4553c']))))
    a0 = rng.random() * 6.3 if a0 is None else a0
    for i in range(n):
        a = a0 + i * 2 * math.pi / n + rng.uniform(-.2, .2); d = np.array([math.cos(a), math.sin(a)]); used = rng.random() < occ; r = .74 if used else rng.uniform(.62, .85); q = np.asarray(p) + d * r
        th = math.atan2(-d[1], -d[0]) + math.pi / 2 + (0 if used else rng.uniform(-.5, .5)); put('CHAIR', (*q, z), th)
        if used: SEATS.append((q[0], q[1], z, th))
    if parasol: put('PARASOL', (*(np.asarray(p) + (.0, .0)), z), rng.random())


def terraces():
    F = Facade((-8.4, 27.5), norm(np.array([8.8, 6.1])), 10.7); g = lambda f, x, o: np.array(f.p(x, o, 0)[:2])
    for x, o, n, pr in ((1.3, 1.7, 2, 0), (3.5, 1.6, 3, 0), (6.6, 1.6, 3, 0), (9.0, 1.7, 2, 0), (.6, 4.3, 3, 0), (2.7, 4.0, 4, 0), (4.9, 4.4, 3, 1), (7.3, 4.0, 3, 0), (9.6, 3.8, 3, 0), (2.3, 6.6, 3, 1), (5.0, 7.0, 3, 0)): table(g(F, x, o), n, pr, .55)
    F = Facade((-12.6, 23.9), norm(np.array([4.25, 3.6])), 5.57)
    for x, o, n in ((1.0, 1.9, 2), (3.6, 2.2, 3), (1.6, 4.2, 3)): table(g(F, x, o), n, 0, .5)
    F = Facade((8.6, 28.3), norm(np.array([6.0, -5.5])), 8.14)
    for x, o, n, pr in ((1.2, 1.5, 2, 0), (3.2, 1.5, 3, 0), (5.3, 1.5, 3, 0), (7.4, 1.8, 3, 0)): table(g(F, x, o), n, pr, .5)
    F = Facade((14.6, 22.8), norm(np.array([5.5, 6.0])), 13)
    for x, o, n, pr in ((5.2, 1.5, 3, 0), (7.2, 1.6, 3, 0), (9.3, 1.5, 3, 0), (11.4, 1.6, 2, 0), (3.6, 2.6, 3, 1)): table(g(F, x, o), n, pr, .5)
    F = Facade((-13.3, -2.4), norm(np.array([-1.15, 11.0])), 11)
    for x, o, n, pr in ((1.3, 1.5, 3, 0), (3.2, 1.5, 3, 0), (5.2, 1.5, 3, 0), (9.6, 1.6, 2, 0)): table(g(F, x, o), n, pr, .35)
    F = Facade((28.5, 39.7), norm(np.array([4.9, 7.8])), 9.2)
    for x, o in ((2.0, 1.4), (4.4, 1.4), (7.0, 1.4)): table(g(F, x, o), 2, 0, .5)
    F = Facade((37.5, 55.4), norm(np.array([4.7, 7.6])), 9)
    for x, o in ((2.0, 1.4), (5.4, 1.4)): table(g(F, x, o), 2, 0, .4)


# ------------------------------------------------------------------ lanterns and string lights


def lamps(br):
    B1 = br[0]; L = []
    n = np.array([-B1['dx'][1], B1['dx'][0]])
    L += [(-11.35, 6.6), (3.1, -16.6), (-13.9, -8.0), (3.15, 23.2), (8.0, 22.3), (-5.2, 17.7)]
    L += [tuple(B1['ctr'] - B1['dx'] * (B1['X'] + .1) + n * s * 2.35) for s in (-1, 1)] + [tuple(B1['ctr'] + B1['dx'] * (B1['X'] + .1) + n * s * 2.35) for s in (-1, 1)]
    for y in (13.2, 21.5, 30.0, 38.5, 47.0, 58.2, 66.5): L.append(tuple(GR.edge_l(y) + GR.SHORE * .95))
    for y in (13.5, 24.5, 36.0, 47.0, 58.0): L.append(tuple(GR.edge_r(y) - GR.SHORE * .95))
    for p in L: put('LAMP', (*p, GZ(*p) if GR.across([p])[0][0] < 0 else .035), rng.uniform(-.2, .2) + .5)
    return L


def strand(a, b, sag=.075, step=.70):
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); t = np.linspace(0, 1, max(8, int(L / .5)))
    f = lambda q: a + (b - a) * np.asarray(q)[..., None] - np.array([0, 0, 1.0]) * (4 * sag * L * np.asarray(q) * (1 - np.asarray(q)))[..., None]
    STRINGS.append(f(t)); k = int(L / step)
    for q in (np.arange(k) + .5) / k: put('BULB', f(q), rng.random() * 6, rng.uniform(1.45, 1.75))


def strings():
    for a, b, s in (((-11.6, 24.6, 5.5), (8.9, 27.9, 5.4), .085), ((-7.6, 28.0, 5.9), (10.4, 26.5, 5.5), .08), ((-4.2, 30.4, 6.0), (12.4, 24.6, 5.4), .085), ((-.6, 32.9, 6.1), (9.0, 27.8, 5.9), .08),
                    ((-12.4, 23.7, 5.0), (-14.3, 8.7, 5.3), .06), ((-9.0, 26.9, 5.1), (-13.9, 3.4, 5.4), .07), ((-1.5, 42.5, 5.6), (7.1, 44.2, 5.6), .06), ((.3, 34.2, 5.8), (5.3, 34.0, 5.8), .06), ((-1.4, 46.0, 5.4), (7.3, 48.4, 5.4), .06),
                    ((-12.9, .4, 5.2), (-11.35, 6.6, 3.7), .06)):
        strand(a, b, s)
    mb = MB()
    for p in STRINGS: mb.tube(p, .011, 4, 0, True, False)
    mb.build('String_Light_Cables', [MATS['GT_Dark']], col('LIGHTING'))
    # low practical lights carry the glow of the strings and shop windows onto the paving
    for i, (x, y, z, e, r) in enumerate(((-4.5, 25.5, 4.2, 130, .7), (1.5, 26.6, 4.2, 120, .7), (7.0, 25.8, 4.0, 110, .7), (-10.5, 21.8, 3.6, 60, .5), (17.0, 27.6, 3.2, 70, .5), (-11.2, 1.0, 3.2, 45, .5), (2.8, 40.5, 4.2, 110, .6), (2.8, 50.5, 3.4, 90, .4))):
        l = bpy.data.lights.new('Glow_%d' % i, 'POINT'); l.energy = e; l.color = (1.0, .56, .22); l.shadow_soft_size = r; o = bpy.data.objects.new('Glow_%d' % i, l); o.location = (x, y, z); col('LIGHTING').objects.link(o)


# ------------------------------------------------------------------ planters, boards, bits


def dressing():
    def pots(f, L):
        for x, o, k, s in L:
            p = f.p(x, o, 0)[:2]; put(k, (*p, GZ(*p)), rng.random() * 6, s, hexc(str(rng.choice(['#b5673f', '#5f7f8c', '#c9a867', '#7c8f6a', '#a9563a']))) if k != 'TOPIARY' else FL[0])
    F = Facade((-17.0, -9.5), norm(np.array([3.8, 7.7])), 8.6)
    pots(F, [(.3, .5, 'POT0', 1.15), (7.6, .5, 'POT1', 1.2), (8.3, .55, 'POT2', 1.0)]); p = F.p(.95, 1.05, 0); put('BOARD_b', (*p[:2], GZ(*p[:2])), F.a + .35); q = F.p(6.2, .62, 0); put('BENCH', (*q[:2], GZ(*q[:2])), F.a, .8)
    F = Facade((-21.4, -18.7), norm(np.array([4.3, 9.0])), 9.97); pots(F, [(1.3, .5, 'POT1', 1.2), (3.9, .5, 'POT0', 1.2), (8.4, .5, 'POT2', .9)])
    F = Facade((-13.3, -2.4), norm(np.array([-1.15, 11.0])), 11); pots(F, [(.4, .5, 'TOPIARY', .9), (5.95, .5, 'TOPIARY', .9), (10.7, .5, 'POT2', 1.0)])
    F = Facade((-12.6, 23.9), norm(np.array([4.25, 3.6])), 5.57); pots(F, [(.1, .5, 'POT2', 1.1), (5.3, .5, 'TOPIARY', 1.0)]); p = F.p(-.6, 2.4, 0); put('BOARD_a', (*p[:2], GZ(*p[:2])), F.a - .1)
    F = Facade((-8.4, 27.5), norm(np.array([8.8, 6.1])), 10.7); pots(F, [(.3, .5, 'TOPIARY', 1.1), (4.9, .6, 'TOPIARY', .95), (10.3, .6, 'POT2', 1.2)])
    F = Facade((8.6, 28.3), norm(np.array([6.0, -5.5])), 8.14); pots(F, [(-.1, .5, 'POT2', 1.0), (7.75, .55, 'TOPIARY', 1.0)]); p = F.p(-.9, 2.5, 0); put('BOARD_a', (*p[:2], GZ(*p[:2])), F.a + .2)
    F = Facade((14.6, 22.8), norm(np.array([5.5, 6.0])), 13); pots(F, [(.4, .5, 'POT1', 1.3), (4.1, .5, 'TOPIARY', 1.0), (12.6, .5, 'POT2', 1.1)])
    for a, b in (((23.0, 32.4), (28.5, 39.7)), ((28.5, 39.7), (33.4, 47.5)), ((33.4, 47.5), (37.5, 55.4)), ((37.5, 55.4), (42.2, 63.0))):
        F = Facade(a, norm(np.subtract(b, a)), 9); pots(F, [(.4, .5, 'POT%d' % rng.integers(4), 1.2), (8.6, .5, 'TOPIARY', .95), (1.2, 2.6, 'POT%d' % rng.integers(4), 1.1)])
    F = Facade((19.9, -9.9), norm(np.array([8.7, -5.0])), 10); pots(F, [(.4, .5, 'POT2', 1.2), (3.4, .5, 'POT0', 1.3)])
    F = Facade((-1.6, 41.9), norm(np.array([.147, .989])), 13); pots(F, [(1.5, .5, 'POT2', 1.0), (5.0, .5, 'POT1', 1.1), (9, .5, 'TOPIARY', 1.0)])
    for y, d, k, s in ((-6.3, 1.0, 'POT0', 1.7), (-6.3, 1.9, 'POT1', 1.5), (-14.7, .9, 'POT1', 1.6), (-14.8, 1.8, 'POT0', 1.4), (1.6, 1.0, 'POT0', 1.4)):
        p = GR.edge_l(y) + GR.SHORE * d; put(k, (*p, .035), rng.random() * 6, s, hexc('#a9563a'))
    for x, y, a in ((12.0, 11.6, 2.6), (-9.6, -17.6, .45), (22.0, 24.2, 2.62)): put('BENCH', (x, y, GZ(x, y)), a)
    for r in (3.6, 5.2, 6.8): p = np.array([-10.6 + .25 * r, 13.6 + r * .5]); put('BOLLARD', (*p, .035), 0)
    put('BIKE', (15.6, 10.2, .035), (.10, 0, .98), 1.0, hexc('#4f7566')); put('BIKE', (4.05, 34.4, GZ(4.05, 34.4)), (.08, 0, 1.45), 1.0, hexc('#8c3b2c'))


def boats():
    L = []
    for i, (y, off, yaw, tint) in enumerate(((-2.2, 1.6, .26, '#b9854e'), (-17.6, 1.6, -.06, '#8f6238'), (22.5, 6.1, .05, '#c7b489'), (10.2, 6.0, -.08, '#5f7f86'), (34.0, 1.5, .06, '#a86a40'), (62.5, 3.4, .2, '#e0d6be'))):
        p = GR.edge_l(y) - GR.SHORE * off; t = GR.tangent(y); a = math.atan2(t[1], t[0]) + yaw
        if i == 3: a += math.pi
        put('BOAT', (*p, GR.WATER_Z + .05), (rng.uniform(-.03, .03), rng.uniform(-.02, .02), a), 1.0, hexc(tint)); L.append((p[0], p[1], a, 4.0))
    mb = MB()
    for (x, y, a, _), side in zip(L[:5], (1, 1, -1, -1, 1)):         # mooring lines to the quay
        bow = np.array([x + math.cos(a) * 1.9, y + math.sin(a) * 1.9, GR.WATER_Z + .55]); d, k = GR.across([bow[:2]]); e = GR.edge_l(k[0] + .8) + GR.SHORE * .3 if side > 0 else GR.edge_r(k[0] + .8) - GR.SHORE * .3
        q = np.linspace(0, 1, 12)[:, None]; end = np.array([*e, .18]); mb.tube(bow + (end - bow) * q - np.array([0, 0, 1]) * (.5 * q * (1 - q)), .013, 5, 0)
    mb.build('Mooring_Ropes', [MATS['GT_Rope']], col('CANAL'))
    return L


STALLS = [('Stall_Fruit_A', 4.9, 13.4, -.38, 'green', 'fruit'), ('Stall_Fruit_B', 8.7, 9.6, -.42, 'rose', 'fruit'), ('Stall_Flowers', -7.0, -9.4, .42, 'gold', 'flower')]


def build(br):
    for s in STALLS: stall(*s)
    terraces(); lamps(br); strings(); dressing()
    return boats()


def cameras():
    """Nine street and roof-level views; CAM_01_Hero is placed by build_town.py."""
    from gt_look import camera
    for n, loc, tgt, lens in (
            ('CAM_02_Plaza', (1.5, -16.4, 2.0), (-.5, 4.0, 3.0), 27),
            ('CAM_03_Bakery', (-9.3, -11.0, 1.9), (-14.5, -4.3, 2.7), 23),
            ('CAM_04_Canal_Bridge', (7.6, -16.6, .35), (17.6, 3.6, -.25), 27),
            ('CAM_05_Cafe_Terrace', (4.6, 17.2, 2.5), (-4.6, 28.2, 2.3), 27),
            ('CAM_06_Market', (1.0, 5.6, 2.3), (7.4, 12.4, 1.3), 27),
            ('CAM_07_Canal_Steps', (15.0, -15.3, 2.0), (7.0, -7.2, -.1), 25),
            ('CAM_08_Rooftops', (-10.0, -21.5, 11.8), (-15.5, 4.0, 6.0), 36),
            ('CAM_09_Quay', (19.3, 15.4, 3.1), (31.8, 40.0, 2.0), 27),
            ('CAM_10_Sunward', (-31.0, -25.0, 16.5), (7.0, 17.0, 1.0), 30)):
        camera(n, loc, tgt, lens)
