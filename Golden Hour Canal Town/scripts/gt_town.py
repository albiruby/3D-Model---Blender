"""Placement of every building: hero houses around the square and quay, then the background town and hill villas."""
import math
import numpy as np
from gt_core import rng, norm, put
import gt_buildings as B
from gt_buildings import house, upper, arch_block, Facade, FL
import gt_ground as GR


def W(x, z, w=1.0, h=1.55, **k): return ('win', x, z, w, h, k)


def heroes():
    Z2 = 4.35
    # left side of the square -------------------------------------------------
    house('House_Pink_Left', (-21.4, -18.7), (-17.1, -9.7), 9, 6.7, '#d99a86', tint0=5, chim=[(6.0, 6.2)], string=3.55,
          front=[('door', 2.6, 1.05), W(6.4, 1.15, 1.05, 1.5, room=3, light=1.4), ('grille', 6.4, 1.15, 1.05, 1.5), W(2.6, Z2, shut='olive', box=True), W(6.6, Z2, shut='olive', box=True, light=1.6),
                 ('ivy', 3.6, 5.2, .2, 3.4, 2.6), ('ivy', .1, 1.6, .2, 2.6, 2.2), ('lamp', 4.6, 3.1)],
          right=upper(9, 2, Z2, shut='olive'))
    house('House_Bakery', (-17.0, -9.5), (-13.2, -1.8), 11, 7.1, '#ecdcb8', tint0=4, dorm=[(2.4, 1.1), (6.2, 1.1)], chim=[(4.3, 7.0), (.9, 3.4)], string=3.75,
          front=[('shop', .75, 7.0, dict(room=0, sign='forno', door=-2, c='#5b3820', light=6.0)), W(2.3, Z2 + .2, 1.05, 1.7, box=FL[2]), W(6.0, Z2 + .05, 1.15, 2.0, light=1.8), ('balcony', 6.0, Z2),
                 ('lamp', .35, 3.0), ('lamp', 7.9, 3.0)],
          left=upper(11, 3, Z2, shut='grey'))
    house('House_Corner_Cafe', (-13.3, -2.4), (-14.45, 8.6), 8.6, 6.7, '#ead8b2', 'hip', tint0=5, chim=[(3.0, 5.2)], string=3.75,
          front=[('shop', 1.2, 5.4, dict(room=2, c='#4d3222', door=1)), ('shop', 6.5, 10.2, dict(room=1, sign='libri', c='#33473f')), ('awn', 1.0, 5.6, dict(c='red', z=3.55, d=1.9)), *upper(11.06, 4, Z2, shut='grey', box=True)],
          right=[('sign', 4.2, 1.9, 3.2, 'caffe'), *upper(8.6, 2, Z2, shut='grey', box=True)])
    house('House_Behind_Left', (-27.6, 5.5), (-28.8, 18.0), 9, 6.3, '#d8b27c', tint0=3, chim=[(3, 6), (9.8, 3.2)], front=upper(12.5, 4, 3.95, shut='green') + upper(12.5, 4, 1.0, light=1.2), right=upper(9, 2, 3.95))
    # arched street and north cafes --------------------------------------------
    arch_block('Arcade_West', (-21.8, 21.4), (-12.6, 23.9), 6.5, 6.5, 5.75, 4.7, 2.25, '#dcb472', [W(1.7, 3.6, .9, 1.4, shut='brown', light=1.5), ('sign', 1.75, 1.3, 2.3, 'osteria'), ('lamp', 8.75, 3.0)], 4)
    house('House_Ochre_Shop', (-12.6, 23.9), (-8.35, 27.5), 9, 6.7, '#dfb468', 'hip', tint0=5, chim=[(2.0, 5.4)], string=3.7,
          front=[('shop', .7, 4.9, dict(room=0, sign='vino', c='#5a3a22', door=-1)), ('awn', .5, 5.1, dict(c='brown', z=3.6, d=1.5)), *upper(5.57, 2, Z2, .95, 1.55, m=1.35, shut='sage', box=True)],
          left=upper(9, 2, Z2, shut='sage'))
    house('House_Cream_Cafe', (-8.4, 27.5), (.4, 33.6), 9.5, 7.6, '#f0e2c2', tint0=4, dorm=[(3.2, 1.2), (7.5, 1.2)], chim=[(.9, 4.0), (9.9, 4.2)], string=3.95,
          front=[('shop', 1.0, 9.6, dict(room=2, c='#4a3021', door=3, light=5.6)), ('awn', .7, 9.9, dict(c='taupe', z=3.85, d=2.4, drop=.95)), *upper(10.7, 3, Z2 + .35, 1.1, 1.75, shut='grey', box=True)],
          right=upper(9.5, 2, Z2 + .35, shut='grey', box=True) + [('ivy', 5.5, 9.0, 1.0, 6.8, 1.5)])
    # alley --------------------------------------------------------------------
    house('House_Alley_West', (-11.4, 43.4), (-1.6, 41.9), 13, 6.9, '#cfae93', tint0=6, chim=[(3, 5), (8.4, 9)], front=upper(9.9, 3, 4.2, shut='green'), right=upper(13, 4, 4.2, shut='green', box=True) + upper(13, 4, 1.0, light=1.8))
    house('House_Pink_Tall', (5.0, 32.4), (12.4, 31.1), 13, 8.2, '#cf8a74', pitch=.52, tint0=5, dorm=[(3.4, 1.3)], chim=[(6.4, 5.5), (1.1, 9.2)], string=3.75,
          front=[('shop', .6, 4.2, dict(room=1, c='#3f2a1e', sign=None)), W(1.7, 4.6, 1.0, 1.8, shut='green', box=True), W(4.2, 4.6, 1.0, 1.8, shut='green', box=True)],
          left=upper(13, 4, 4.5, 1.0, 1.75, shut='green') + upper(13, 3, 1.0, 1.1, 1.6, light=1.8) + [('lamp', 6.4, 3.3), ('lamp', 11.2, 3.3)])
    house('House_Alley_East', (7.0, 47.4), (15.6, 46.2), 11, 7.0, '#dcbf8e', tint0=4, chim=[(5, 4)], front=upper(8.7, 2, 4.2, shut='teal'), left=upper(11, 3, 4.2, shut='teal') + upper(11, 3, 1.0, light=1.6))
    arch_block('Arcade_North', (-1.9, 56.6), (6.9, 55.4), 4.5, 6.6, 4.35, 3.5, 2.1, '#d9b37a', [W(1.4, 4.0, .8, 1.2, light=1.8), W(4.35, 4.8, .9, 1.15, light=2.0), W(7.4, 4.0, .8, 1.2)], 5)
    house('House_North_West', (-12.6, 58.0), (-2.2, 56.6), 11, 6.6, '#e2cba0', tint0=4, chim=[(3, 5)], front=upper(10.5, 3, 4.0, shut='brown'), right=upper(11, 3, 4.0))
    # corner cafe and the quay row -----------------------------------------------
    house('House_Corner_Ochre', (8.6, 28.3), (14.6, 22.8), 13, 7.0, '#e3c585', 'hip', tint0=5, dorm=[(4.0, 1.4)], chim=[(6.0, 6.0), (2.2, 9.2)], string=3.75,
          front=[('shop', .8, 7.3, dict(room=2, c='#5d3b22', light=5.8)), ('awn', .5, 7.5, dict(c='taupe', z=3.6, d=1.9)), *upper(8.1, 3, Z2, .98, 1.6, shut='teal', box=True), ('lamp', .3, 3.1), ('lamp', 7.95, 3.1)],
          right=[('shop', .9, 3.4, dict(room=2, c='#5d3b22', door=0)), ('shop', 5.0, 12.0, dict(room=0, c='#5d3b22', light=5.8)), ('awn', 4.8, 12.2, dict(c='gold', z=3.6, d=1.8)), W(2.1, Z2, 1.15, 2.0, shut='teal', light=1.8), ('balcony', 2.1, Z2),
                 W(6.0, Z2, shut='teal', box=True), W(9.0, Z2, shut='teal', box=True), W(11.6, Z2, shut='teal', box=True)])
    row = [((23.0, 32.4), (28.5, 39.7), 6.9, '#dfc588', 'green', 'sage', 1, 'gable', '#45604c', 'fiori'), ((28.5, 39.7), (33.4, 47.5), 7.9, '#f1e6cc', 'red', 'grey', 2, 'gable', '#5a2f22', None),
           ((33.4, 47.5), (37.5, 55.4), 6.7, '#dcb673', 'gold', 'brown', 1, 'hip', '#4c3726', None), ((37.5, 55.4), (42.2, 63.0), 7.5, '#ecdfc4', 'blue', 'blue', 2, 'gable', '#33424c', None),
           ((43.0, 65.2), (50.6, 75.6), 6.8, '#d9a08c', 'rose', 'olive', 0, 'hip', '#4c3726', None), ((53.6, 80.0), (63.2, 89.0), 6.8, '#cf9888', 'taupe', 'green', 3, 'gable', '#4c3726', None)]
    for i, (a, b, H, c, aw, sh, rm, kd, tc, sg) in enumerate(row):
        L = math.dist(a, b)
        house('House_Quay_%d' % (i + 1), a, b, 9.2, H, c, kd, tint0=[3, 5, 4, 6, 5, 4][i], dorm=[(L * .32, 1.2), (L * .7, 1.2)] if kd == 'gable' and i < 4 else [], chim=[(1.2, 5.0), (L - 1.3, 5.8)], string=3.7,
              front=[('shop', .9, L - .9, dict(room=rm, c=tc, door=1, light=5.4)), ('awn', 1.0, L - 1.0, dict(c=aw, z=3.55, d=1.7)), *upper(L, 3, Z2, shut=sh, box=True)] + ([('ivy', .1, 2.4, 3.4, 6.4, 1.8)] if i == 0 else []),
              right=upper(9.2, 2, Z2, shut=sh), left=upper(9.2, 2, Z2, shut=sh))
    # right bank ----------------------------------------------------------------
    house('House_Right_Front', (19.9, -9.9), (28.6, -14.9), 6.4, 6.9, '#dcb878', 'hip', tint0=5, chim=[(6, 4.2)], string=3.7,
          front=[W(1.9, 1.0, 1.05, 1.6, shut='green', light=1.4), W(5.0, 1.0, 1.05, 1.6, shut='green'), *upper(10, 3, Z2, 1.05, 1.6, m=1.9, shut='green', box=True)], left=upper(6.4, 2, Z2, shut='green') + upper(6.4, 2, 1.0, light=1.5))
    house('House_Right_Low', (23.1, -4.2), (31.8, -9.2), 8.6, 3.7, '#dcb983', tint0=5, pitch=.40, chim=[(5, 2.4)], left=upper(8.6, 3, 1.05, .95, 1.4, shut='green', light=1.4), back=upper(10, 3, 1.05, .95, 1.4))
    house('House_Right_Mid', (40.2, 27.2), (49.0, 22.2), 13, 6.9, '#d9b276', 'hip', tint0=4, chim=[(4, 5)], front=upper(10, 3, Z2, shut='green', box=True, m=1.8) + upper(10, 3, 1.0, m=1.8, light=1.6), left=upper(13, 4, Z2, shut='green'))
    house('House_Right_Far1', (51.0, 47.2), (60.0, 42.4), 10, 6.6, '#e8d9b8', tint0=5, chim=[(3, 6)], front=upper(10.2, 3, Z2, shut='teal', box=True) + upper(10.2, 3, 1.0), left=upper(10, 3, Z2, shut='teal'))
    house('House_Right_Far2', (59.6, 61.0), (68.6, 56.2), 10, 6.6, '#d89c80', tint0=4, chim=[(6, 4)], front=upper(10.2, 3, Z2, shut='sage'), left=upper(10, 3, Z2, shut='sage'))
    # near roof closing the bottom of the frame -----------------------------------
    house('House_Foreground', (-15.0, -38.6), (-1.0, -37.6), 14.5, 5.9, '#d8b98a', 'hip', pitch=.50, tint0=4, back=upper(13.4, 4, 3.0), right=upper(14.5, 4, 3.0))


def _corners(p, a, w, d):
    u = np.array([math.cos(a), math.sin(a)]); n = np.array([u[1], -u[0]])
    return np.array([p, p + u * w, p + u * w - n * d, p - n * d])


def _overlap(A, B_, m=.8):
    for P in (A, B_):
        for i in range(4):
            e = P[(i + 1) % 4] - P[i]; ax = norm(np.array([-e[1], e[0]])); a, b = A @ ax, B_ @ ax
            if a.max() + m < b.min() or b.max() + m < a.min():
                return False
    return True


COL = ['#e6d2a8', '#dfbd84', '#d9a08c', '#efe3c8', '#cfa878', '#e2c893', '#cc967e', '#d9c39a', '#e4c9a4', '#d9b478']


def background():
    """Fill the blocks behind the heroes with simpler houses; far tiles carry three-by-three tile instances."""
    n0 = len(B.FOOT); placed = 0; gardens = []
    cand = []
    for i in range(-9, 10):
        for j in range(-4, 14):
            q = np.array([4.0 + i * 13.2 + (j % 2) * 5.2, 18.0 + j * 12.0]) + rng.uniform(-1.6, 1.6, 2)
            cand.append(q)
    cand.sort(key=lambda q: np.hypot(*(q - (3, 45))))
    for q in cand:
        d = float(GR.across([q])[0][0])
        if -13.5 < d < GR.W_CANAL + 14 and q[1] < 112: continue
        if q[1] < 26 and -34 < q[0] < 30: continue
        if 0 < q[0] < 52 and q[1] < 30: continue
        if -3.2 < q[0] < 5.0 and 30 < q[1] < 80: continue
        R = np.hypot(q[0] - 5, q[1] - 60)
        if R > 118 or (R > 84 and rng.random() < .45) or rng.random() < .24:
            gardens.append(q); continue
        ok = False
        for _ in range(7):
            a = rng.choice([-.12, .22, .60, -.45]) + rng.uniform(-.08, .08); w, dd = rng.uniform(8.5, 12.5), rng.uniform(8, 10.5)
            C = _corners(q - np.array([w / 2, dd / 2]), a, w, dd)
            if not any(np.linalg.norm(C.mean(0) - np.mean(f, 0)) < 24 and _overlap(C, np.array(f)) for f in B.FOOT):
                ok = True; break
        if not ok:
            gardens.append(q); continue
        H = rng.choice([4.0, 6.2, 6.6, 7.0], p=[.15, .3, .3, .25]); sh = str(rng.choice(['green', 'grey', 'teal', 'brown', 'sage', 'olive']))
        nw = 2 + int(w > 9.5); up = upper(w, nw, H - 2.4, shut=sh) if H > 5 else []; gr = upper(w, nw, 1.0, light=rng.choice([.2, 1.8]))
        side = upper(dd, 2, H - 2.4, shut=sh) if H > 5 else upper(dd, 2, 1.0)
        house('Town_%02d' % placed, C[0], C[1], dd, H, COL[int(rng.integers(len(COL)))], str(rng.choice(['gable', 'gable', 'hip'])), rng.uniform(.42, .52), tint0=rng.uniform(2.5, 6.5), far=bool(np.hypot(q[0] - 2.3, q[1] + 52) > 88),
              front=up + gr, right=side, left=side, chim=[(rng.uniform(1.5, w - 1.5), rng.uniform(2.6, dd - 2.6))] + ([(rng.uniform(1.5, w - 1.5), dd * .35)] if rng.random() < .5 else []), quoin=False, plinth=False, fade=.10)
        placed += 1
    return placed, gardens


def villas(height):
    for i in range(16):
        x = rng.uniform(-340, 420); y = rng.uniform(230, 560); a = rng.uniform(-.5, .5)
        for k in range(int(rng.integers(1, 4))):
            q = np.array([x, y]) + rng.uniform(-13, 13, 2) * (k > 0); C = _corners(q, a, rng.uniform(9, 15), rng.uniform(8, 10))
            Facade.BASE = float(height(np.array([q[0]]), np.array([q[1]]))[0]) - .6
            house('Villa_%02d_%d' % (i, k), C[0], C[1], np.linalg.norm(C[2] - C[1]), rng.choice([4.5, 6.8]), COL[int(rng.integers(len(COL)))], 'gable', .42, front=upper(np.linalg.norm(C[1] - C[0]), 3, 1.2, light=.4), far=True, quoin=False, plinth=False, fade=.2,
                  chim=[(3, 3)])
    Facade.BASE = 0.0
