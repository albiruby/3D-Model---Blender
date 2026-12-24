"""People, dogs, cats and pigeons. Bodies are signed-distance fields blended with a smooth union and
meshed with Blender's bundled OpenVDB, so limbs, sleeves and hems flow into each other."""
import math
import numpy as np
import bpy
from gt_core import MB, MATS, col, put, rng, rotz, euler, norm
from gt_materials import hexc
import gt_ground as GR
import gt_props as PR

bpy.utils.expose_bundled_modules()
import openvdb as vdb  # noqa: E402


class SDF:
    def __init__(s, k=.03): s.p, s.k, s.cut = [], k, []

    def cap(s, a, b, r1, r2=None): s.p.append(('c', np.asarray(a, float), np.asarray(b, float), r1, r1 if r2 is None else r2)); return s

    def ell(s, c, r, rot=None): s.p.append(('e', np.asarray(c, float), np.asarray(r, float), rot, 0)); return s

    def minus(s, c, r): s.cut.append((np.asarray(c, float), np.asarray(r, float))); return s

    def mesh(s, vox=.016, fold=0.0):
        lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for q in s.p:
            if q[0] == 'c': pts, r = np.array([q[1], q[2]]), max(q[3], q[4])
            else: pts, r = q[1][None], q[2].max()
            lo, hi = np.minimum(lo, pts.min(0) - r), np.maximum(hi, pts.max(0) + r)
        lo -= vox * 3 + s.k; hi += vox * 3 + s.k; n = np.ceil((hi - lo) / vox).astype(int) + 1
        X = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * vox for i in range(3)], indexing='ij'), -1); D = None
        for q in s.p:
            if q[0] == 'c':
                ab = q[2] - q[1]; t = np.clip(((X - q[1]) @ ab) / (ab @ ab + 1e-9), 0, 1); d = np.linalg.norm(X - q[1] - t[..., None] * ab, axis=-1) - (q[3] + (q[4] - q[3]) * t)
            else:
                Y = X - q[1]; Y = Y if q[3] is None else Y @ q[3]; k0 = np.linalg.norm(Y / q[2], axis=-1); k1 = np.linalg.norm(Y / q[2] ** 2, axis=-1); d = k0 * (k0 - 1) / (k1 + 1e-6); d = np.where(k0 < .3, -q[2].min() * (1 - k0), d)
            if D is None: D = d
            else: h = np.clip(.5 + .5 * (D - d) / s.k, 0, 1); D = D * (1 - h) + d * h - s.k * h * (1 - h)
        for c, r in s.cut: D = np.maximum(D, (1 - np.linalg.norm((X - c) / r, axis=-1)) * r.min())
        if fold: D = D + fold * np.sin(X[..., 2] * 46 + 5 * np.sin(X[..., 0] * 17) + 4 * np.sin(X[..., 1] * 21)) * np.sin(X[..., 0] * 13 + 2)
        g = vdb.FloatGrid(1.0); g.copyFromArray(D.astype(np.float32)); v, f = g.convertToQuads(0.0)
        return v * vox + lo, f.astype(int)[:, ::-1]


SKIN = [hexc(h) for h in ('#dba583', '#c98f6b', '#b87a55', '#e3b496', '#8d5a3c', '#6e4530')]
HAIR = [hexc(h) for h in ('#2a1c14', '#4a2f1d', '#63432a', '#7d5b38', '#54351f', '#1a1512', '#6b3a22')]
MATN = ['GT_Skin', 'GT_Cloth', 'GT_Timber_Dark', 'GT_Wicker', 'GT_Iron']


def person(name, x, y, z, th, pose='stand', h=1.72, ph=0.0, top='#5f7a94', bot='#3d3f46', shoe='#3a2a20', skin=None, hair=None, style='short', legs='trousers', sleeve='long', fem=False,
           arms=None, hat=None, apron=False, bag=None, coat=False, lean=0.0):
    """Figure facing -Y in local space. Proportions shift with height so children read as children."""
    s = h / 1.72; kid = np.clip((1.45 - h) / .6, 0, 1); sk = SKIN[int(rng.choice(6, p=[.27, .24, .16, .2, .08, .05]))] if skin is None else skin
    hr = HAIR[int(rng.integers(len(HAIR)))] if hair is None else hexc(hair); hs = 1 + .42 * kid                          # head scale
    D = lambda a, sx=0.0: np.array([sx, -math.sin(a), -math.cos(a)])
    hipz = .915; TH, SHN, UA, FA = .43, .425, .275, .245; back = 0.0; L = {}
    if pose == 'walk':
        A = .42 * math.sin(ph); L = {1: (A + .08, .18 + .42 * max(0, -math.sin(ph))), -1: (-A + .08, .18 + .42 * max(0, math.sin(ph)))}; ar = {1: (-A * .9, .35), -1: (A * .9, .35)}; hipz -= .02; back = .05
    elif pose == 'run':
        A = .75 * math.sin(ph); L = {1: (A + .2, .35 + 1.0 * max(0, -math.sin(ph))), -1: (-A + .2, .35 + 1.0 * max(0, math.sin(ph)))}; ar = {1: (-A * 1.1, 1.3), -1: (A * 1.1, 1.3)}; back = .22; hipz -= .01
    elif pose == 'sit':
        L = {1: (1.50, 1.50 + rng.uniform(-.25, .15)), -1: (1.46, 1.46 + rng.uniform(-.25, .15))}; ar = {1: (.75, .95), -1: (.62, 1.05)}; hipz = .54; back = rng.uniform(-.06, .14)
    elif pose == 'cycle':
        L = {1: (.95, 1.0), -1: (.42, .72)}; ar = {1: (1.02, .16), -1: (1.02, .16)}; hipz = 1.02; back = .30
    elif pose == 'crouch':
        L = {1: (1.9, 2.35), -1: (1.75, 2.3)}; ar = {1: (.9, .5), -1: (1.1, .5)}; hipz = .33; back = .5
    else:
        L = {1: (.05, .08), -1: (-.06, .03)}; ar = {1: (.05, .22), -1: (.02, .30)}
    if arms == 'hold': ar = {1: (.45, 1.25), -1: (.40, 1.25)}
    elif arms == 'point': ar = {**ar, 1: (1.25, .12)}
    elif arms == 'up': ar = {1: (2.6, .3), -1: (2.3, .5)}
    elif arms == 'leash': ar = {**ar, -1: (.55, .35)}
    elif arms == 'hips': ar = {1: (-.45, 1.9), -1: (-.45, 1.9)}
    hip = np.array([0, 0, hipz]); up = np.array([0, -math.sin(back), math.cos(back)]); ch = hip + up * .36; neck = hip + up * .535; fwd = np.array([0, -math.cos(back), -math.sin(back)])
    head = neck + up * (.135 + .03 * kid) + np.array([0, -.022, 0]) + (up * .0); w = .165 if fem else .195; wh = .088
    knee, ank, elb, han, sho = {}, {}, {}, {}, {}
    for q in (1, -1):
        a, b = L[q]; hp = hip + [q * wh, 0, -.02]; knee[q] = hp + D(a, q * .02) * TH; ank[q] = knee[q] + D(a - b, 0) * SHN
        sho[q] = neck + [q * w, 0, 0] - up * .065; a, b = ar[q]; out = .10 if arms != 'hips' else .55
        elb[q] = sho[q] + norm(D(a + back * .4, q * out)) * UA; han[q] = elb[q] + norm(D(a + b + back * .4, -q * (.16 if arms in ('hold',) else .04) if arms != 'hips' else -q * .9)) * FA
    low = min(ank[1][2], ank[-1][2]) if pose in ('walk', 'run', 'stand', 'crouch') else .065
    mb = MB(); mb.push((0, 0, (.065 - low) * s), np.eye(3) * s); vx = .0165
    add = lambda sd, c, m=1, f=0.0, v=vx: mb.add(*sd.mesh(v, f), m, True, None, c)
    R1 = (1 + .12 * kid)
    # skin: head, neck, hands, bare limbs
    k = SDF(.022); hd = head + up * .02 * kid; k.ell(hd, np.array([.078, .096, .112]) * hs).ell(hd + fwd * .028 * hs - up * .055 * hs, np.array([.052, .058, .050]) * hs).cap(neck - up * .02, hd - up * .05, .052, .047)
    k.ell(hd + fwd * .102 * hs - up * .018 * hs, np.array([.013, .018, .022]) * hs)
    for q in (1, -1):
        k.ell(hd + np.array([q * .078 * hs, .008, 0]) - up * .012, np.array([.012, .022, .032]) * hs); d = norm(han[q] - elb[q]); k.cap(han[q] - d * .03, han[q] + d * .055, .030, .024)
        if sleeve != 'long': k.cap(elb[q], han[q], .040, .028)
        if legs in ('shorts', 'skirt', 'dress'): k.cap(knee[q] + [0, 0, .06], knee[q], .058, .052); k.cap(knee[q], ank[q], .054 * R1, .036)
    add(k, sk, 0, 0, .0135)
    for q in (1, -1):         # eyes and brows
        e = hd + fwd * .089 * hs + np.array([q * .030 * hs, 0, 0]) + up * .012 * hs; mb.ball(e, .0095 * hs, 6, 4, 1, (.02, .015, .012)); mb.box(e + up * .021 * hs + fwd * .001, (.030 * hs, .008, .006), 1, None, tuple(np.array(hr) * .7))
    mb.box(hd + fwd * .083 * hs - up * .060 * hs, (.036 * hs, .010, .007), 1, None, tuple(np.array(sk) * (.62, .38, .36)))
    # upper garment
    t = SDF(.055); W = .150 if fem else .170; t.ell(ch + up * .06, (W, .105, .20)).ell(hip + up * .12, (.135 if fem else .150, .105, .17)).ell(neck - up * .06, (w * .95, .078, .062))
    if fem and not kid: t.ell(ch + up * .055 + fwd * .075, (.115, .062, .066))
    if coat: t.ell(hip - [0, 0, .10], (.185, .145, .22))
    for q in (1, -1):
        t.cap(sho[q], elb[q] if sleeve != 'none' else sho[q] + (elb[q] - sho[q]) * .25, .062 * R1, .052 * R1)
        if sleeve == 'long': t.cap(elb[q], han[q] - norm(han[q] - elb[q]) * .035, .050 * R1, .040)
    add(t, hexc(top), 1, .0045)
    # lower garment
    b = SDF(.05); b.ell(hip + [0, 0, .0], (.155 if not fem else .165, .118, .13)); m = (knee[1] + knee[-1]) / 2; mid = (ank[1] + ank[-1]) / 2
    if legs == 'trousers':
        for q in (1, -1): b.cap(hip + [q * wh, 0, -.03], knee[q], .092, .066 * R1); b.cap(knee[q], ank[q] + [0, 0, .02], .064 * R1, .055)
    elif legs == 'shorts':
        for q in (1, -1): b.cap(hip + [q * wh, 0, -.03], knee[q] + (hip - knee[q]) * .18, .095, .082)
    else:
        e = .72 if legs == 'skirt' else .86
        for q in (1, -1): b.cap(hip + [q * wh * .9, 0, -.02], knee[q] + (ank[q] - knee[q]) * (e - .62), .11, .125 if legs == 'skirt' else .135)
        b.cap(hip, m + (mid - m) * (e - .62), .13, .15); b.k = .10
    add(b, hexc(bot if legs != 'dress' else top), 1, .005)
    # shoes
    f = SDF(.02)
    for q in (1, -1):
        a = L[q][0] - L[q][1]; a = 0 if pose in ('stand', 'sit') else np.clip(-a * .6, -.3, .5); fd = np.array([0, -math.cos(a), -math.sin(a)]); f.cap(ank[q] - fd * .035 - [0, 0, .028], ank[q] + fd * .13 - [0, 0, .036], .036, .032)
    add(f, hexc(shoe), 1, 0, .013)
    # hair / hat
    H = SDF(.03); bk = -fwd
    H.ell(hd + up * .022 * hs + bk * .014 * hs, np.array([.089, .104, .112]) * hs)
    if style in ('long', 'bob'): H.cap(hd + bk * .05, neck + bk * .075 + up * (.02 if style == 'bob' else -.10), .075 * hs, .058)
    if style == 'bun': H.ell(hd + up * .085 * hs + bk * .085 * hs, np.full(3, .045) * hs)
    if style == 'pony': H.cap(hd + bk * .10 * hs + up * .05, neck + bk * .13 - up * .02, .030, .018)
    H.minus(hd + fwd * .098 * hs - up * .030 * hs, np.array([.078, .070, .092]) * hs)
    add(H, hr, 1, 0, .0135)
    if hat:
        mb.push(hd + up * .055 * hs, euler(back, 0, 0)); hc = hexc(hat)
        mb.lathe([(.165 * hs, .0), (.165 * hs, .012), (.098 * hs, .022), (.094 * hs, .09), (.070 * hs, .108), (.001, .108)], 20, 3, True, False, None); mb.lathe([(.099 * hs, .022), (.098 * hs, .045)], 20, 1, True, False, hc); mb.pop()
    if apron:
        A = SDF(.03); A.ell(hip + fwd * .055 + up * .03, (.135, .085, .20)).ell(hip + fwd * .06 - [0, 0, .22], (.145, .085, .20)); add(A, hexc('#e6dcc6'), 1, .003)
    if bag:
        q = -1; p = han[q]; B = SDF(.02); B.ell(p - [0, 0, .20], (.045, .13, .12)); add(B, hexc(bag), 1, .002); mb.tube([p - [0, .08, .12], p + [0, 0, .01], p - [0, -.08, .12]], .007, 5, 1, True, False, hexc(bag))
    mb.pop(); ob = mb.build(name, [MATS[m] for m in MATN], col('PEOPLE')); ob.location = (x, y, z); ob.rotation_euler = (0, lean, th)
    M = rotz(th); W_ = lambda p: M @ ((np.asarray(p) + [0, 0, .065 - low]) * s) + [x, y, z]
    return {q: W_(han[q]) for q in (1, -1)}


def dog(name, x, y, z, th, L=.72, c='#8a5a34', c2=None, ph=.6, ear='flop', sit=False):
    """Local -Y is forward."""
    s = L / .72; c = hexc(c); c2 = c if c2 is None else hexc(c2); b = SDF(.05); hz = .44; b.cap((0, .24, hz), (0, -.20, hz + .02), .098, .128); b.cap((0, -.24, hz + .05), (0, -.36, hz + .20), .082, .066)
    b.ell((0, -.405, hz + .255), (.068, .088, .070)); b.cap((0, -.45, hz + .235), (0, -.545, hz + .215), .044, .030)
    for q, yy, o in ((1, -.20, 0), (-1, -.20, math.pi), (1, .25, math.pi), (-1, .25, 0)):
        a = .42 * math.sin(ph + o); k = np.array([q * .070, yy - .20 * math.sin(a), hz - .03 - .20 * math.cos(a)]); f = k + [0, (.045 if yy > 0 else .01) + .06 * max(0, -math.sin(a)), -.20]; b.cap((q * .066, yy, hz - .02), k, .060 if yy > 0 else .050, .036); b.cap(k, f, .032, .024); b.cap(f, f + [0, -.045, -.006], .026, .022)
    b.cap((0, .30, hz + .05), (0, .44, hz + .20), .030, .016); b.k = .035
    for q in (1, -1): b.cap((q * .058, -.385, hz + .30), (q * (.088 if ear == 'flop' else .062), -.385, hz + (.215 if ear == 'flop' else .385)), .024, .016)
    mb = MB(); mb.push((0, 0, 0), np.eye(3) * s); mb.add(*b.mesh(.0135), 0, True, None, c); mb.ball((0, -.578, hz + .222), .017, 7, 5, 1, (.01, .01, .01))
    for q in (1, -1): mb.ball((q * .037, -.468, hz + .283), .010, 6, 4, 1, (.01, .008, .006))
    th_ = np.linspace(0, 6.283, 17)[:-1]; mb.tube(np.stack([.083 * np.cos(th_), -.30 + .045 * np.sin(th_), hz + .13 + .068 * np.sin(th_)], -1), .010, 5, 1, True, True, hexc('#a5312a'), True); mb.pop()
    ob = mb.build(name, [MATS['GT_Fur'], MATS['GT_Cloth']], col('ANIMALS')); ob.location = (x, y, z); ob.rotation_euler = (0, 0, th)
    return rotz(th) @ (np.array([0, -.29, hz + .19]) * s) + [x, y, z]


def leash(n, a, b):
    t = np.linspace(0, 1, 14)[:, None]; mb = MB(); mb.tube(a + (b - a) * t - np.array([0, 0, 1]) * (.55 * t * (1 - t) * np.linalg.norm(b - a) * .5), .0075, 5, 0, color=hexc('#7a2f24')); mb.build(n, [MATS['GT_Cloth']], col('ANIMALS'))


def cat(name, x, y, z, th, c='#c98a4a', pose='curl'):
    b = SDF(.035)
    if pose == 'curl':
        a = np.linspace(.3, 4.6, 9); r = .115
        for i in range(8): b.cap((r * math.cos(a[i]), r * math.sin(a[i]), .068), (r * math.cos(a[i + 1]), r * math.sin(a[i + 1]), .068), .074 - .004 * i, .074 - .004 * (i + 1))
        hd = np.array([.125, -.045, .078]); b.ell(hd, (.052, .050, .044)); b.cap((-.02, -.145, .045), (.13, -.13, .03), .024, .017)
    else:
        b.ell((0, .02, .10), (.082, .165, .092)); hd = np.array([0, -.165, .165]); b.ell(hd, (.052, .050, .046)); b.cap((.05, .15, .05), (.13, -.02, .028), .022, .016); b.cap((-.04, -.11, .035), (-.04, -.19, .024), .024, .020); b.cap((.04, -.11, .035), (.04, -.19, .024), .024, .020)
    b.k = .012
    for q in (1, -1): b.cap(hd + [q * .030, 0, .030], hd + [q * .036, 0, .066], .017, .005)
    mb = MB(); mb.add(*b.mesh(.0085), 0, True, None, hexc(c)); ob = mb.build(name, [MATS['GT_Fur']], col('ANIMALS')); ob.location = (x, y, z); ob.rotation_euler = (0, 0, th)


def pigeons():
    for k in range(2):
        b = SDF(.025); t = .0 if k == 0 else .5
        b.ell((0, .01, .115), (.052, .100, .056), euler(-.25 + t * .5, 0, 0)); hd = np.array([0, -.098, .205]) if k == 0 else np.array([0, -.150, .060]); b.cap((0, -.065, .135), hd, .036, .024); b.ell(hd, (.025, .029, .025)); b.cap((0, .09, .105), (0, .195, .085), .028, .018)
        mb = MB(); mb.add(*b.mesh(.0075), 0, True, None); d = norm([0, -1, -.15 if k == 0 else -1.0]); mb.rod(hd + d * .022, hd + d * .050, .008, 5, 1, r2=.002)
        for q in (1, -1): mb.rod((q * .02, 0, .07), (q * .02, -.01, .0), .005, 4, 2); mb.box((q * .02, -.022, .004), (.022, .045, .005), 2); mb.ball(hd + [q * .022, -.008, .006], .0045, 5, 4, 1)
        mb.build('PIGEON%d' % k, [MATS['GT_Pigeon'], MATS['GT_Dark'], MATS['GT_Terracotta']], col('LIBRARY'))
    b = SDF(.02); b.ell((0, 0, 0), (.046, .11, .046)); b.cap((0, -.08, .01), (0, -.14, .02), .03, .022); b.cap((0, .09, 0), (0, .19, .0), .03, .02); mb = MB(); mb.add(*b.mesh(.0085), 0, True, None)
    for q in (1, -1): mb.add([(q * .03, -.06, .02), (q * .19, -.10, .11), (q * .36, .02, .16), (q * .18, .08, .08), (q * .03, .07, .02)], [(0, 1, 2, 3, 4)], 0, False)
    mb.build('PIGEONFLY', [MATS['GT_Pigeon']], col('LIBRARY')); pal = [hexc(c) for c in ('#7d838c', '#94979c', '#6a6d75', '#b9b3aa', '#8a7a70')]
    P = [(rng.normal(.0, 1.5), rng.normal(-9.6, .95)) for _ in range(30)] + [(rng.normal(5.6, .5), rng.normal(-4.6, .5)) for _ in range(6)]
    for x, y in P:
        r = math.hypot(x, y)
        if r < 6.6 or GR.across([(x, y)])[0][0] > -1.0: continue
        put('PIGEON%d' % rng.integers(2), (x, y, .045), rng.random() * 6.3, rng.uniform(1.05, 1.25), pal[int(rng.integers(5))])
    for a in (.7, 2.4, 4.9): put('PIGEON0', (3.52 * math.cos(a), 3.52 * math.sin(a), 1.69), a + 1.3, 1.1, pal[int(rng.integers(5))])
    for x, y, z in ((-3.4, -10.6, 1.8), (-2.6, -9.6, 2.6), (1.9, -8.2, 2.2), (6.5, 2.5, 4.6)): put('PIGEONFLY', (x, y, z), (rng.uniform(-.2, .3), rng.uniform(-.3, .3), rng.random() * 6), 1.15, pal[int(rng.integers(5))])


def heading(dx, dy): return math.atan2(dy, dx) + math.pi / 2


TOPS = ['#c9b79a', '#5f7a94', '#a5503f', '#e6dfd0', '#6f7f5e', '#8d5b6c', '#d7a453', '#40536b', '#b9cbd3', '#7a4b35', '#d98f7e', '#54685f']
BOTS = ['#3d3f46', '#5a4a3a', '#7d7058', '#2f3b4d', '#8a8272', '#4d4038']


def rnd(**k):
    fem = bool(rng.random() < .5); o = dict(fem=fem, top=str(rng.choice(TOPS)), bot=str(rng.choice(BOTS)), style=str(rng.choice(['long', 'bob', 'bun', 'pony'])) if fem else 'short', h=rng.uniform(1.58, 1.72) if fem else rng.uniform(1.68, 1.84),
                                            legs=str(rng.choice(['trousers', 'skirt', 'dress'], p=[.45, .3, .25])) if fem else 'trousers', hat=None if rng.random() < .86 else str(rng.choice(['#5a3a2a', '#40444a', '#8a3c2c'])), sleeve=str(rng.choice(['long', 'short'])))
    o.update(k); return o


def build(br):
    pigeons(); gz = GR.ground_z; n = [0]

    def P(x, y, dx, dy, pose='walk', z=None, **k):
        n[0] += 1; o = rnd(**k); return person('Person_%02d_%s' % (n[0], pose), x, y, gz(x, y) if z is None else z, heading(dx, dy), pose, ph=k.get('ph', rng.choice([.9, 1.2, 1.7, 4.2, 4.7, 5.2])), **{q: v for q, v in o.items() if q != 'ph'})
    # strolling through the square
    P(-9.0, 2.7, .12, -1, fem=False, top='#3c3f45', bot='#34363b', legs='trousers', h=1.80, coat=True, style='short'); P(-8.1, 2.4, .10, -1, fem=True, top='#e3d8c4', bot='#8a6f55', legs='skirt', bag='#7a4b2d', h=1.66)
    P(-4.6, 9.8, .4, -1, fem=False, top='#c9c3b4', bot='#4c4a45'); P(-5.6, 9.3, .4, -1, h=1.16, fem=True, top='#d98a96', legs='dress', style='pony', arms='up')
    P(-7.6, 13.4, -.7, -1, fem=True, top='#d9c7a8', bot='#6d7a86'); P(-8.5, 12.8, -.7, -1, 'run', h=1.08, fem=False, top='#4f78a0', bot='#7d7058', legs='shorts', sleeve='short')
    P(6.9, 1.7, .1, -1, fem=True, top='#b9563f', bot='#4a3a34', legs='trousers', style='long'); P(7.75, 1.4, .1, -1, h=1.22, fem=True, top='#e2a0a4', legs='dress', style='pony')
    P(7.0, -5.6, .55, 1, fem=False, top='#4c4238', bot='#383a40', coat=True, h=1.80); P(7.95, -5.9, .55, 1, fem=True, top='#8f4a3b', bot='#4d4038', legs='trousers', h=1.70, style='bob')
    P(-3.7, -10.7, -1, .15, 'stand', fem=True, top='#dccbb0', bot='#a2654a', legs='skirt', arms='point', style='bun'); P(-2.9, -10.3, -1, .2, 'stand', fem=True, top='#a85a48', bot='#46505c', legs='trousers', bag='#c9a467', style='long')
    P(-7.7, -8.35, .4, -1, 'stand', fem=True, top='#7f9a86', bot='#54483c', apron=True, style='bun', arms='hold')                      # florist
    P(2.2, 12.2, .9, .7, 'stand', fem=False, top='#46607a', bot='#3a3a3e', arms='hold'); P(1.4, 13.1, 1, .2, 'stand', fem=True, top='#33404e', bot='#5b4a40', legs='skirt', bag='#b98d55')
    P(5.6, 14.6, -.35, -1, 'stand', fem=False, top='#e6dfd0', bot='#4c4a45', apron=True, hat='#8a3c2c', arms='hips'); P(9.4, 10.75, -.35, -1, 'stand', fem=True, top='#c77e52', bot='#4d4038', apron=True, style='bun', arms='hold')
    P(12.3, 8.0, -1, .1, 'stand', fem=False, top='#3f6391', bot='#5a5a56', arms='hips', h=1.80); P(6.4, 7.9, .9, .5, 'stand', fem=True, top='#e3cfd0', bot='#75563f', legs='skirt', bag='#6d8a5e', arms='point')
    # children around the fountain
    P(1.4, -7.4, 1, -.25, 'run', h=1.18, fem=False, top='#6f97b8', bot='#6b5a43', legs='shorts', sleeve='short', ph=1.3); P(3.4, -7.0, -1, -.2, 'run', h=1.22, fem=True, top='#d97a72', legs='dress', style='pony', ph=4.6, arms='up'); P(-2.6, -7.0, .5, 1, 'stand', h=1.26, fem=True, top='#efe6d6', bot='#7fa0a8', legs='skirt', arms='up', sleeve='short', style='long')
    P(.2, -4.68, .1, -1, 'sit', z=.79 - .46, h=1.10, fem=False, top='#b8483a', bot='#4a5566', legs='shorts', sleeve='short'); P(-4.35, -1.0, -1, -.1, 'sit', z=.79 - .50, h=1.62, fem=True, top='#5d5147', bot='#37332f', legs='trousers', style='bun'); P(4.7, -.6, -1, .1, 'crouch', z=.60, h=1.05, fem=True, top='#e5b45e', legs='dress', style='bob')
    # dog walkers, leashes run hand to collar
    hd = P(-2.3, -14.2, .95, -.35, arms='leash', fem=False, top='#7f8ea0', bot='#46566b', h=1.78); leash('Leash_1', hd[-1], dog('Dog_Setter', -.75, -14.95, .045, heading(.97, -.25), .86, '#8a4a28'))
    hd = P(-10.2, 13.9, 1, -.55, arms='leash', fem=True, top='#e8dcc6', bot='#7b8a94', legs='trousers', h=1.66); leash('Leash_2', hd[-1], dog('Dog_Terrier', -9.0, 13.0, .045, heading(.9, -.5), .50, '#e4dccb', ear='up'))
    hd = P(20.6, 21.3, .5, .87, arms='leash', fem=False, top='#6f5a48', bot='#3d3f46', hat='#40444a'); leash('Leash_3', hd[-1], dog('Dog_Collie', 21.55, 22.35, gz(21.55, 22.35), heading(.5, .87), .74, '#3a2c22', ph=2.2))
    # quay and right bank
    for x, y, dx, dy, k in ((17.6, 14.9, .5, .87, {}), (18.4, 14.4, .5, .87, dict(fem=True)), (24.4, 30.2, -.5, -.87, {}), (29.8, 37.0, .5, .87, {}), (30.6, 36.5, .5, .87, dict(fem=True)), (35.0, 45.6, -.5, -.87, {}), (38.6, 51.0, .5, .87, {}), (43.0, 58.5, -.5, -.87, {}), (42.2, 59.0, -.5, -.87, dict(fem=True)), (47.0, 66.0, .6, .8, {}), (15.2, 17.2, -.8, -.6, dict(fem=True)),
                            (14.2, -16.9, -.5, -.87, dict(fem=False, top='#4c4038')), (24.9, 2.9, .5, .87, dict(fem=True)), (28.6, 9.0, -.5, -.87, {}), (30.0, 10.6, -.5, -.87, {}), (38.6, 28.0, .5, .87, {}), (47.6, 43.6, -.5, -.87, {})): P(x, y, dx, dy, **k)
    # alley under the arches
    for x, y, dx, dy in ((2.1, 52.6, 0, -1), (3.0, 52.8, 0, -1), (3.2, 43.2, .1, 1), (1.4, 38.0, .1, -1), (4.0, 36.4, 0, 1), (-13.6, 18.4, -.5, 1), (-14.4, 18.2, -.5, 1)): P(x, y, dx, dy)
    P(-10.7, 20.8, .3, -1, 'stand', fem=True, top='#efe8da', bot='#33343a', legs='skirt', apron=True, style='bun', arms='hold'); P(-1.2, 24.1, -.6, .8, fem=False, top='#efe8da', bot='#2c2d32', apron=True, arms='hold')
    # bridges
    for b, items in ((br[0], ((-3.9, .6, 1, 'walk', dict(fem=True, top='#a8322c')), (.2, -.7, 1, 'walk', {}))), (br[1], ((-1.0, .5, 1, 'walk', {}), (.2, .6, 1, 'walk', dict(fem=True)), (3.4, -.5, -1, 'walk', {})))):
        nn = np.array([-b['dx'][1], b['dx'][0]])
        for lx, ly, sg, ps, k in items: p = b['ctr'] + b['dx'] * lx + nn * ly; P(p[0], p[1], b['dx'][0] * sg, b['dx'][1] * sg, ps, z=float(b['deck'](np.array(lx))) + .03, **k)
    # cyclists: two crossing the bridge, one on each quay
    def cyc(x, y, dx, dy, z, slope=0.0, **k):
        a = math.atan2(dy, dx); n[0] += 1; o = rnd(**{**dict(legs='trousers'), **k}); o['h'] = 1.70; o.pop('legs')
        put('BIKE', (x, y, z), (0, -slope, a), 1.0, hexc(str(rng.choice(['#3f6b5c', '#9c3b2e', '#33485f', '#c2a25c'])))); d = np.array([math.cos(a), math.sin(a)]) * -.27; person('Cyclist_%02d' % n[0], x + d[0], y + d[1], z - .0 + slope * -.27, a + math.pi / 2, 'cycle', legs='trousers', **o)
    b = br[0]
    for lx, ly, sg, k in ((-1.5, -.25, 1, dict(fem=False, top='#d9d4c6', bot='#4a5a6c')), (2.3, .15, -1, dict(fem=False, top='#b9b2a2', bot='#5b5348', style='short'))):
        nn = np.array([-b['dx'][1], b['dx'][0]]); p = b['ctr'] + b['dx'] * lx + nn * ly; dz = float(b['deck'](np.array(lx + .3)) - b['deck'](np.array(lx - .3))) / .6; cyc(p[0], p[1], b['dx'][0] * sg, b['dx'][1] * sg, float(b['deck'](np.array(lx))) + .03, dz * sg, **k)
    for p, d, k in ((GR.edge_r(-13.4) - GR.SHORE * 1.6, (.5, .87), dict(fem=False, top='#4a6350')), (GR.edge_l(26.5) + GR.SHORE * 2.2, (.5, .87), {}), (GR.edge_l(18.6) + GR.SHORE * 1.9, (-.5, -.87), dict(fem=True, top='#e6dfd0'))): cyc(p[0], p[1], *d, .04, **k)
    # diners, bench sitters
    for i, (x, y, z, th) in enumerate(PR.SEATS):
        n[0] += 1; o = rnd(); person('Diner_%02d' % i, x, y, z - .015, th, 'sit', **o)
    for x, y, a in ((12.0, 11.6, 2.6), (22.0, 24.2, 2.62)):
        for q in (-.4, .35): n[0] += 1; o = rnd(); person('Bench_%02d' % n[0], x + math.cos(a) * q, y + math.sin(a) * q, gz(x, y) - .02, a, 'sit', **o)
    # sleepy cats on doorsteps and ledges, one curled up on the quay stones
    F = PR.Facade((-21.4, -18.7), norm(np.array([4.3, 9.0])), 9.97); q = F.p(3.75, .42, 0); cat('Cat_Doorstep', q[0], q[1], .16, 1.0); q = F.p(3.3, .72, 0); cat('Cat_Doorstep_2', q[0], q[1], gz(q[0], q[1]), 2.4, '#e6ddcc', 'loaf')
    F = PR.Facade((-17.0, -9.5), norm(np.array([3.8, 7.7])), 8.6); q = F.p(2.55, .02, 0); cat('Cat_Window_Ledge', q[0], q[1], 4.56, F.a + .3, '#5b5650', 'loaf')
    F = PR.Facade((19.9, -9.9), norm(np.array([8.7, -5.0])), 10); q = F.p(1.7, .02, 0); cat('Cat_Ledge_Right', q[0], q[1], 1.02, F.a, '#c98a4a', 'loaf')
    e = GR.edge_l(-5.4) + GR.SHORE * .12; cat('Cat_Quay', e[0], e[1], .17, .6, '#8d8478', 'curl'); F = PR.Facade((8.6, 28.3), norm(np.array([6.0, -5.5])), 8.14); q = F.p(.55, 1.0, 0); cat('Cat_Cafe', q[0], q[1], gz(q[0], q[1]), .4, '#3a3532', 'curl')
    print('people', n[0])
