"""Node materials. Everything is procedural except the atlases drawn by gt_textures."""
import math
import bpy
from gt_core import G, S, MATS

SUN_AZ = math.radians(25.0)      # angle of the sun behind the picture plane (0 = exactly right, 90 = straight ahead)
SUN_EL = math.radians(20.0)
SUN = (math.cos(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_EL))
IMG = {}


def hexc(h, k=1.0):
    h = h.lstrip('#')
    return tuple(k * ((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4))


# ------------------------------------------------------------------ atmosphere


def sky_color(g, d, clouds=True):
    """Golden-to-lavender gradient (atmospheric scattering look). d = normalized direction socket."""
    x, y, z = g.sep(d)
    hl = g.m('SQRT', x * x + y * y + 1e-5)
    toward = (x * SUN[0] + y * SUN[1]) / (hl * math.hypot(SUN[0], SUN[1]))     # -1..1 azimuth to sun
    t = g.smooth(-0.55, 1.0, toward)
    zz = g.max(z, 0.0)
    hor = g.mix(t, hexc('#f3b98f', .98), hexc('#ffb453', 1.45))
    mid = g.mix(t, hexc('#a4a4da', .86), hexc('#ffc77f', 1.22))
    top = g.mix(t, hexc('#6a80c8', .70), hexc('#a29fd6', .84))
    c = g.mix(g.smooth(0.0, .055, zz), hor, mid)
    c = g.mix(g.smooth(.030, .30, zz), c, top)
    glow = g.max(g.dot(d, SUN), 0.0)
    c = g.mix(1.0, c, g.mix(g.sat(glow ** 7.0 * .55 + glow ** 60.0 * .9), (0, 0, 0), (1.5, .86, .36)), 'ADD')
    if clouds:
        inv = 1.0 / (zz + 0.10)
        p = g.comb(x * inv * .62 + 3.1, zz * 21.0, y * .6)
        n = g.noise(p, .95, 7.0, .56, .35)
        cov = g.smooth(.50, .68, n) * g.smooth(.010, .030, zz) * g.smooth(.80, .25, zz)
        lit = g.noise(p + (.10, .22, 0), .95, 5.0, .55, .35)
        shade = g.smooth(-.05, .09, n - lit)
        cc = g.mix(shade, g.mix(t, hexc('#9c8bb8', .70), hexc('#d08a72', .85)), g.mix(t, hexc('#ffc39c', 1.12), hexc('#ffd48a', 1.7)))
        c = g.mix(cov * .82, c, cc)
    return c


def haze(g, sh, L=2100.0, start=70.0):
    """Aerial perspective: blend camera rays toward the horizon sky colour with distance."""
    inc = g.geo('Incoming')
    x, y, z = g.sep(inc)
    d = g.normalize(g.comb(-1.0 * x, -1.0 * y, .008))
    c = sky_color(g, d, False)
    dist = g.max(g._in('ShaderNodeCameraData', 'View Distance') - start, 0.0)
    f = (1.0 - g.exp(dist * (-1.0 / L))) * g.lp('Is Camera Ray')
    return g.mixs(f * .96, sh, g.emission(c, 1.0))


def new(name, disp=None):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    m.node_tree.nodes.clear()
    if disp:
        m.displacement_method = disp
    MATS[name] = m
    return m, G(m.node_tree)


def out(g, sh, disp=None, vol=None, hz=True):
    o = g.t.nodes.new('ShaderNodeOutputMaterial'); o.location = (4800, 0)
    if sh is not None:
        g.set(o.inputs['Surface'], haze(g, sh) if hz else sh)
    if disp is not None:
        g.set(o.inputs['Displacement'], disp)
    if vol is not None:
        g.set(o.inputs['Volume'], vol)


def displace(g, h, scale=1.0, mid=0.0):
    return g.node('ShaderNodeDisplacement', {'Height': h, 'Midlevel': mid, 'Scale': scale})


# ------------------------------------------------------------------ pattern helpers


def courses(g, u, v, w, h, joint=.022, seed=0.0, jitter=.35):
    """Running-bond stones with random widths. Returns (height 0..1, per-stone random, joint mask)."""
    row = g.floor(v / h)
    off = g.white(g.comb(row, seed, 3.7))
    uu = u / w + off * 7.31
    uu = uu + (g.noise(g.comb(uu * .8, row * 5.17 + seed, 1.3), 1.0, 0.0) - .5) * jitter * 2
    cell = g.floor(uu)
    fu, fv = uu - cell, g.fract(v / h)
    dx, dy = g.min(fu, 1.0 - fu) * w, g.min(fv, 1.0 - fv) * h
    rnd = g.white(g.comb(cell, row, seed + .5), None)
    r, rc = S(g, rnd.outputs['Value']), S(g, rnd.outputs['Color'])
    d = g.m('SMOOTH_MIN', dx, dy, joint * 1.6)
    return g.smooth(joint * .25, joint * 2.6, d), r, rc, 1.0 - g.smooth(joint * .45, joint * 1.25, d)


# ------------------------------------------------------------------ ground: cobbles, curbs, splatting


def ground():
    m, g = new('GT_Cobble_Ground', 'DISPLACEMENT')
    P = g.geo('Position'); x, y, _ = g.sep(P)
    sw, swl, bank, bld = (g.attr(k) for k in ('sw', 'swl', 'bank', 'bld'))
    wob = g.noise(g.comb(x, y, 0), .55, 2.0, .5, out='Color')
    wx, wy, _z = g.sep(wob)
    px, py = x + (wx - .5) * .5, y + (wy - .5) * .5
    r = g.m('SQRT', px * px + py * py)
    # -- concentric rings around the fountain
    rh = .26
    rr = (g.floor(r / rh) + .5) * rh
    n = g.floor(rr * 2 * math.pi / .36)
    th = g.m('ARCTAN2', py, px) / (2 * math.pi) + .5
    hA, rA, cA, jA = courses(g, th * n * .36, r, .36, rh, seed=1.0, jitter=0.0)
    # -- straight courses in the streets, turned to follow the canal
    a = math.radians(28)
    hB, rB, cB, jB = courses(g, px * math.cos(a) + py * math.sin(a), py * math.cos(a) - px * math.sin(a), .36, .26, seed=2.0)
    ring = g.smooth(12.95, 13.0, r)
    band = g.gt(g.max(g.smooth(.36, .34, g.abs(r - 8.4)), g.smooth(.36, .34, g.abs(r - 12.6))), .5)
    sel = g.gt(ring, .5)
    hC, rC, jC = g.lerp(sel, hA, hB), g.lerp(sel, rA, rB), g.lerp(sel, jA, jB)
    # -- sidewalk slabs and curb blocks (sw = signed distance to the pavement edge)
    hS, rS, cS, jS = courses(g, px * .8 + py * .6, py * .8 - px * .6, .82, .56, .012, 3.0)
    cu = swl / .95; cid = g.floor(cu); fu = cu - cid
    ce = g.min(g.min(fu, 1.0 - fu) * .95, g.min(sw, .30 - sw))
    hK, jK, rK = g.smooth(0.0, .035, ce), 1.0 - g.smooth(.008, .02, ce), g.white(g.comb(cid, 5.0, 1.0))
    inS, inK = g.gt(sw, 0.0), g.gt(sw, 0.0) * g.lt(sw, .30)
    # -- per-stone relief
    fine = g.noise(P, 9.0, 4.0, .6)
    pit = g.noise(P, 38.0, 2.0, .6)
    worn = g.smooth(.38, .66, g.noise(P, .19, 3.0, .55))
    cob = hC * (.052 + .012 * rC) + (fine - .5) * .022 + rC * .016
    slab = .125 + hS * .014 + (fine - .5) * .008 + rS * .006
    curb = .125 + hK * .034 + (fine - .5) * .012 - g.smooth(.62, .74, g.noise(P, 5.0, 2.0)) * g.smooth(.07, .0, sw) * .05
    H = g.lerp(inK, g.lerp(inS, cob, slab), curb)
    J = g.lerp(inK, g.lerp(inS, jC, jS), jK)
    Rn = g.lerp(inK, g.lerp(inS, rC, rS), rK)
    # -- texture splatting weights
    big = g.noise(P, .85, 4.0, .62); med = g.noise(P, 3.1, 4.0, .6)
    edge = g.max(g.smooth(1.5, .0, bank), g.max(g.smooth(1.1, .0, bld) * .8, g.smooth(.6, .0, g.abs(sw + .10)) * g.lt(sw, 0.0) * g.smooth(.40, .62, g.noise(P, .45, 3.0, .6)) * 1.0))
    moss = g.sat(g.smooth(.57, .76, edge * .52 + med * .34 + big * .30) + J * g.smooth(.42, .7, big) * .75 * g.smooth(.0, .4, edge + .22))
    earth = g.sat(g.smooth(.47, .74, big * .62 + edge * .40) * .75 + J * .85)
    dirt = worn * g.smooth(.35, .7, med) * .45
    splash = g.smooth(7.4, 5.9, r + (big - .5) * 2.2) * g.smooth(.35, .55, med)
    damp = g.sat(splash * .9 + g.smooth(1.2, .1, bank) * g.smooth(.45, .6, big) * .8)
    stone = g.ramp(Rn, [(0, hexc('#75685a')), (.22, hexc('#948470')), (.45, hexc('#ad9a7e')), (.66, hexc('#83786a')), (.84, hexc('#bdaa8a')), (1, hexc('#9d8868'))])
    stone = g.mix(g.lerp(inS, band * .55, .52), stone, hexc('#b9ac97'))
    stone = g.mix(.34, stone, g.ramp(fine, [(.25, (.10, .09, .08)), (.75, (.72, .66, .56))]), 'OVERLAY')
    stone = g.mix(g.smooth(.55, .75, pit) * .28, stone, (.08, .07, .06))
    c = g.mix(earth * .82, stone, g.mix(med, hexc('#3b2f22'), hexc('#5d4b36')))
    c = g.mix(dirt, c, hexc('#a08a68'))
    c = g.mix(moss * .88, c, g.mix(fine, hexc('#35431c'), hexc('#6e7c34')))
    c = g.mix(damp, c, c * (.42, .42, .45))
    # -- projected street stencils (object-space decal projectors)
    for nm, emp in (('bike', 'DECAL_Bike'), ('bike', 'DECAL_Bike2'), ('arrow', 'DECAL_Arrow')):
        q = g.node('ShaderNodeTexCoord', None, 'Object', object=bpy.data.objects[emp])
        qx, qy, qz = g.sep(q)
        uv = g.comb(qx + .5, qy + .5, 0.0)
        t = g.image(IMG['decal_' + nm], uv, None)
        inside = g.lt(g.abs(qx), .5) * g.lt(g.abs(qy), .5)
        A = S(g, t.outputs['Alpha']) * inside * (1.0 - J * .8) * (.35 + .4 * fine)
        c = g.mix(A, c, S(g, t.outputs['Color']))
    ao = g.ao(.55, 3)
    c = c * g.lerp(ao, .55, 1.0)
    rough = g.lerp(damp, g.lerp(moss, .62 + .22 * fine, .95), .16)
    b = g.principled(color=c, rough=rough, spec=.5, normal=g.bump(pit, .25, .01))
    H = H + moss * (fine * .035 + .008) - J * (1.0 - moss) * .012
    out(g, b, displace(g, H))


# ------------------------------------------------------------------ masonry / stone


def masonry(name, base, w=.62, h=.34, disp=.05, moss=.0, real=True, wet=False):
    m, g = new(name, 'BOTH' if real else 'BUMP')
    u, v, _ = g.sep(g.tc('UV')); P = g.geo('Position'); z = P.z
    ht, r, rc, j = courses(g, u, v, w, h, .016, 7.0)
    f = g.noise(P, 6.0, 5.0, .62); big = g.noise(P, .7, 3.0, .6)
    c = g.mix(r, hexc(base[0]), hexc(base[1]))
    c = g.mix(.4, c, g.ramp(f, [(.25, (.12, .11, .10)), (.78, (.72, .68, .6))]), 'OVERLAY')
    c = g.mix(j * .75, c, hexc('#4a4034'))
    c = g.mix(g.smooth(.52, .78, big) * .4, c, hexc('#5a4e3e'))
    ro = .72 + .2 * f
    if moss:
        mz = g.smooth(-1.05, -1.75, z + (big - .5) * 1.0)
        ms = g.sat(mz * g.smooth(.32, .58, f) + g.smooth(.6, .8, big) * .5 * g.smooth(.45, .65, f)) * moss
        c = g.mix(ms * .85, c, g.mix(f, hexc('#2c3a18'), hexc('#5f7030')))
    if wet:
        wz = g.smooth(-1.22, -1.5, z + (big - .5) * .3)
        c = g.mix(wz, c, c * (.35, .37, .36)); ro = g.lerp(wz, ro, .2)
    H = (ht * .8 + r * .45 + (f - .5) * .55)
    if name == 'GT_Bridge_Stone':
        e = g.edge(.05, 4)
        c = g.mix(e * g.smooth(.35, .6, f) * .75, c, hexc('#d9ccb2'))
        c = g.mix(g.smooth(.35, .0, g.ao(.5, 3)) * .6, c, hexc('#3a3226'))
    b = g.principled(color=c, rough=ro, normal=None if real else g.bump(H, .8, disp))
    out(g, b, displace(g, H, disp, .4) if real else None)


def stone(name, a, b_, wear=.8, scale=1.0, ao=True, carve=False, bump=.35):
    """Dressed stone: Bevel-node edge wear on corners, AO-driven crevice grime."""
    m, g = new(name, 'BOTH' if carve else 'BUMP')
    P = g.geo('Position')
    f = g.noise(P, 7.0 * scale, 5.0, .62); big = g.noise(P, 1.1 * scale, 3.0, .6)
    c = g.mix(big, hexc(a), hexc(b_))
    c = g.mix(.32, c, g.ramp(f, [(.25, (.14, .13, .12)), (.75, (.7, .67, .6))]), 'OVERLAY')
    st = g.smooth(.5, .75, g.noise(P * (3.0, 3.0, .5), 1.0, 3.0, .6))
    c = g.mix(st * .34, c, hexc('#5f5444'))
    if ao:
        c = g.mix(g.smooth(.75, .1, g.ao(.35, 3)) * .62, c, hexc('#463b2d'))
    if wear:
        e = g.edge(.035, 4) * g.smooth(.34, .56, f + big * .2)
        c = g.mix(e * wear, c, hexc('#e6dbc3'))
    H = None
    if carve:       # carved ledges: egg-and-dart / fluting driven by lathe UV (u = turn, v = profile length)
        u, v, _ = g.sep(g.tc('UV'))
        amp = g.attr('carve')
        eg = g.abs(g.sin(u * math.pi * 44.0)); fl = g.smooth(.15, .85, eg)
        H = (fl * .045 + (f - .5) * .012) * amp + (f - .5) * .012
        c = g.mix(amp * g.smooth(.45, .0, eg) * .6, c, hexc('#4b4133'))
    wet = 0.0
    if carve:
        wn = g.smooth(.44, .62, g.noise(P * (2.6, 2.6, .35), 1.0, 3.0, .6))
        c = g.mix(wn * .55, c, c * (.42, .43, .42)); wet = wn
    b = g.principled(color=c, rough=(.78 - wet * .5) if carve else .72 + .2 * f, normal=g.bump(f, bump, .02))
    out(g, b, displace(g, H) if carve else None)


# ------------------------------------------------------------------ plaster / wood / metal / ceramic


def plaster():
    m, g = new('GT_Plaster')
    u, v, _ = g.sep(g.tc('UV')); P = g.geo('Position'); z = P.z
    base = g.oi('Color')
    big = g.noise(P, .42, 4.0, .6); med = g.noise(P, 1.9, 5.0, .64); f = g.noise(P, 13.0, 4.0, .6)
    c = g.mix(g.smooth(.38, .66, big) * .55, base, base * (1.16, 1.13, 1.08))
    c = g.mix(g.smooth(.50, .70, med) * .60, c, base * (.66, .60, .54))
    streak = g.smooth(.50, .78, g.noise(g.comb(u * 2.6, v * .16, z * .02), 1.0, 4.0, .62))
    c = g.mix(streak * .52, c, hexc('#7d6a52'))
    low = g.smooth(1.7, .1, z + (med - .5) * 2.0)
    c = g.mix(low * .55, c, hexc('#7f6d53'))
    # fallen render: patches of old brick near the base and at random higher up
    bare = g.smooth(.632, .652, med * .72 + big * .20 + g.smooth(2.2, .0, z) * .15 + g.smooth(.5, .7, f) * .012)
    hb, rb, _c, jb = courses(g, u, v, .26, .085, .008, 4.0)
    brick = g.mix(jb, g.mix(rb, hexc('#8d5237'), hexc('#b77a55')), hexc('#a4937a'))
    c = g.mix(bare, c, brick)
    e = g.edge(.05, 4) * g.smooth(.42, .56, med)
    c = g.mix(e * .7, c, hexc('#d9c9a8'))
    c = c * g.lerp(g.smooth(.0, .9, g.ao(.9, 3)), .55, 1.0)
    h = f * .25 + med * .5 - bare * (.6 - hb * .35)
    out(g, g.principled(color=c, rough=.88, spec=.3, normal=g.bump(h, .55, .03)))


def wood(name, a, b_, tinted=False, scale=1.0, gloss=.6, wear=.75, inst=False):
    m, g = new(name)
    P = g.tc('Object')
    q = P * (9.0 * scale, 9.0 * scale, .9 * scale)
    n = g.noise(q, 1.0, 5.0, .62, 1.2); f = g.noise(P, 5.0 * scale, 3.0, .6)
    c = g.mix(n, hexc(a), hexc(b_))
    if tinted:
        t = g.attr('tint', 'Color', inst)
        c = g.mix(g.smooth(.60, .72, n * .5 + f * .5) * .8, t * g.lerp(n, .72, 1.12), c)
    e = g.edge(.018, 4) * g.smooth(.36, .54, f)
    c = g.mix(e * wear, c, hexc('#cbb08a'))
    out(g, g.principled(color=c, rough=gloss + n * .25, normal=g.bump(n, .35, .01)))


def simple(name, c, rough=.5, metal=0.0, **kw):
    m, g = new(name)
    n = g.noise(g.tc('Object'), 8.0, 4.0, .6)
    col = g.mix(g.smooth(.5, .75, n) * kw.pop('dirt', .25), c, tuple(q * .45 for q in c))
    out(g, g.principled(color=col, rough=g.lerp(n, max(rough - .1, .02), min(rough + .12, 1)), metal=metal, **kw))


def metals():
    m, g = new('GT_Brass')
    n = g.noise(g.tc('Object'), 9.0, 5.0, .65)
    pat = g.smooth(.52, .70, n)
    c = g.mix(pat, hexc('#d6a452'), hexc('#5c5a3c'))
    c = g.mix(g.edge(.012, 4) * .7, c, hexc('#f3cf86'))
    out(g, g.principled(color=c, rough=g.lerp(pat, .24, .62), metal=g.lerp(pat, 1.0, .55)))
    m, g = new('GT_Iron')
    n = g.noise(g.geo('Position'), 11.0, 4.0, .65)
    rust = g.smooth(.60, .74, n)
    c = g.mix(rust, hexc('#24262a'), hexc('#5c3a24'))
    c = g.mix(g.edge(.01, 4) * .45, c, hexc('#8d8c88'))
    out(g, g.principled(color=c, rough=g.lerp(rust, .42, .86), metal=g.lerp(rust, .85, .1)))


def tinted(name, rough=.6, inst=True, var=.25, **kw):
    """Generic PBR surface whose base colour is the instance / face tint."""
    m, g = new(name)
    n = g.noise(g.tc('Object'), 10.0, 3.0, .6)
    t = g.attr('tint', 'Color', inst)
    c = t * g.lerp(n, 1.0 - var, 1.0 + var)
    out(g, g.principled(color=c, rough=rough, normal=g.bump(n, .12, .01), **kw))


def terracotta_tiles():
    """Tile colour variation: each tile instance carries its own tint."""
    m, g = new('GT_Roof_Tile')
    t = g.attr('tint', 'Color', True); P = g.geo('Position')
    n = g.noise(P, 5.5, 4.0, .65); big = g.noise(P, .55, 3.0, .6); f = g.noise(P, 24.0, 3.0, .6)
    c = t * g.lerp(n, .58, 1.08)
    c = g.mix(g.smooth(.55, .74, n * .6 + big * .4) * .55, c, hexc('#5b4636'))
    lich = g.smooth(.60, .67, f * .45 + big * .55) * .6
    c = g.mix(lich, c, g.mix(n, hexc('#8c8558'), hexc('#c9b98c')))
    out(g, g.principled(color=c, rough=.80, spec=.35, normal=g.bump(n, .4, .012)))


def ceramic():
    m, g = new('GT_Glazed_Ceramic')
    t = g.attr('tint', 'Color', True)
    n = g.noise(g.tc('Object'), 6.0, 3.0, .6); z = g.tc('Object').z
    c = g.mix(g.smooth(.55, .7, n) * .35, t, t * (.55, .5, .45))
    out(g, g.principled(color=c, rough=.32, coat=.9, coatr=.07, normal=g.bump(n, .1, .01)))


# ------------------------------------------------------------------ translucent cloth and plants (SSS)


def awning():
    m, g = new('GT_Awning_Linen')
    u, v, _ = g.sep(g.tc('UV'))
    t = g.attr('tint', 'Color')
    P = g.geo('Position')
    st = g.smooth(.47, .53, g.m('PINGPONG', u, .21) / .21)
    n = g.noise(P, 2.2, 4.0, .6); w = g.noise(g.comb(u * 160.0, v * 160.0, 0), 1.0, 1.0)
    cream = hexc('#efe2c6')
    c = g.mix(st, cream, t)
    c = g.mix(g.smooth(.5, .75, n) * .30, c, hexc('#a08d6c'))
    nm = g.bump(w, .12, .004)
    d = g.principled(color=c, rough=.9, sheen=.35, sheenr=.4, normal=nm, sss=.35, sssr=(1.0, .55, .28), ssss=.03, spec=.2)
    tr = g.translucent(c * (1.25, .98, .70))
    out(g, g.mixs(.44, d, tr))


def foliage_card():
    """Alpha masking + SSS: sprites cut from the foliage atlas; petals take the instance tint."""
    m, g = new('GT_Foliage_Card')
    uv = g.tc('UV')
    n = g.image(IMG['foliage_atlas'], uv, None, 'EXTEND')
    tex, al = S(g, n.outputs['Color']), S(g, n.outputs['Alpha'])
    t = g.attr('tint', 'Color', True)
    x, y, z = g.sep(tex)
    neutral = g.smooth(.16, .05, g.abs(x - z) + g.abs(y - z)) * g.lt(uv.y, .5)      # petals are neutral grey in the atlas
    r = g.oi('Random')
    c = g.mix(neutral, tex * (1.0, .86, .80) * g.lerp(r, .62, 1.12), tex * t)
    d = g.principled(color=c, rough=.5, spec=.35, sss=.25, sssr=(.6, .5, .15), ssss=.01)
    tr = g.translucent(g.mix(neutral, c * (1.6, 1.7, .6), c * (1.3, .95, .9)))
    s = g.mixs(.46, d, tr)
    out(g, g.mixs(g.gt(al, .5), g.transparent(), s))


def leaves(name, a, b_, trans=.48, hz=True):
    m, g = new(name)
    r = g.oi('Random'); isl = g.attr('lr')
    c = g.mix(isl, hexc(a), hexc(b_))
    c = g.mix(g.smooth(.86, .95, isl) * .6, c, hexc('#a89a3a'))
    c = c * g.lerp(r, .78, 1.22)
    d = g.principled(color=c, rough=.46, spec=.4, sss=.15, sssr=(.5, .6, .1), ssss=.02)
    out(g, g.mixs(trans, d, g.translucent(c * (1.75, 1.75, .55))), hz=hz)


def bark():
    m, g = new('GT_Bark')
    P = g.tc('Object')
    n = g.noise(P * (7.0, 7.0, 1.4), 1.0, 5.0, .65, .6)
    c = g.ramp(n, [(.25, hexc('#2f251b')), (.6, hexc('#6b5843')), (.85, hexc('#97856a'))])
    out(g, g.principled(color=c, rough=.92, normal=g.bump(n, .8, .03)))


# ------------------------------------------------------------------ interior mapping


def interior():
    """Parallax room behind a flat pane: analytic ray-box intersection plus one furniture plane.
    par = (pane width m, room type 0-3, pane height m); tint = warm light colour * strength."""
    m, g = new('GT_Interior_Pane')
    par = g.attr('par', 'Vector', True); lit = g.attr('tint', 'Color', True)
    W, typ, Hh = g.sep(par)
    O = g.tc('Object')
    V = g.node('ShaderNodeVectorTransform', {0: g.geo('Incoming')}, vector_type='VECTOR', convert_from='WORLD', convert_to='OBJECT')
    ox, oy, oz = g.sep(O); vx, vy, vz = g.sep(V)
    px, pz = ox * W, oz * Hh                                     # metres on the pane, x centred, z from pane bottom
    dx, dy, dz = -1.0 * vx * W, g.max(-1.0 * vy, .02), -1.0 * vz * Hh
    rw = g.max(W * .5 + .55, 1.35)                              # room half-width
    zf, zc = -.75, Hh + .45
    depth = 2.9
    sgnx = g.m('SIGN', dx)
    tx = (sgnx * rw - px) / (dx + sgnx * 1e-4 + 1e-6)
    zt = g.lerp(g.gt(dz, 0.0), zf, zc)
    tz = (zt - pz) / (dz + g.m('SIGN', dz) * 1e-4 + 1e-6)
    ty = depth / dy
    t = g.min(g.min(tx, tz), ty)
    hx, hy, hz_ = px + dx * t, dy * t, pz + dz * t
    isb = g.lt(ty, g.min(tx, tz) + 1e-4)
    isx = g.lt(tx, tz) * (1.0 - isb)
    H = zc - zf
    ub, vb = hx / (rw * 2.0) + .5, (hz_ - zf) / H
    cu = lambda q: (g.sat(q) * .994 + .003 + typ) / 4.0
    back = g.image(IMG['interior_back'], g.comb(cu(ub), vb, 0.0), 'Color', 'EXTEND')
    side = g.image(IMG['interior_back'], g.comb(cu(hy / depth), vb, 0.0), 'Color', 'EXTEND') * (.62, .56, .50)
    plank = g.smooth(.04, .10, g.m('PINGPONG', hx, .09)) * .4 + .6
    floor = g.mix(plank, hexc('#3b2414'), hexc('#9a6638'))
    fc = g.mix(g.gt(dz, 0.0), floor, hexc('#d9bd8e'))
    c = g.mix(isb, g.mix(isx, fc, side), back)
    # lamp falloff inside the room
    lx, ly, lz = hx, hy - depth * .55, hz_ - (zc - .35)
    fall = 1.0 / (.42 + .5 * (lx * lx + ly * ly + lz * lz))
    c = c * fall
    # furniture / people plane
    tm = depth * .42 / dy
    mx, mz = px + dx * tm, pz + dz * tm
    vm = (mz - zf) / H
    n = g.image(IMG['interior_mid'], g.comb(cu(mx / (rw * 2.0) + .5), vm, 0.0), None, 'EXTEND')
    ok = S(g, n.outputs['Alpha']) * g.lt(tm, t) * g.gt(vm, 0.0) * g.lt(vm, 1.0) * g.gt(Hh, .9)      # transoms show only the room behind
    c = g.mix(ok, c, S(g, n.outputs['Color']) * (.85, .8, .74))
    # small pendant glow seen through the glass
    tl = depth * .55 / dy
    gx, gz = px + dx * tl, pz + dz * tl - (zc - .42)
    gl = g.exp((gx * gx + gz * gz) * -90.0) * 5.0
    c = c + g.comb(gl, gl * .72, gl * .36)
    dirt = g.smooth(.45, .8, g.noise(g.comb(px, pz, typ), 3.0, 4.0, .6))
    cam = g.max(g.lp('Is Camera Ray'), g.lp('Is Glossy Ray'))
    em = g.emission(c * lit * g.lerp(dirt, 1.0, .8), g.lerp(cam, .9, .52))
    s = g.mixs(g.sat(g.fresnel(1.5) * 1.15 + .02), em, g.glossy((.95, .95, .95), .03 + dirt * .06))
    out(g, s)


# ------------------------------------------------------------------ emissive


def emissive(name, c, s, cam=None, sample='AUTO', hz=False):
    m, g = new(name)
    st = s if cam is None else g.lerp(g.lp('Is Camera Ray'), s, cam)
    out(g, g.emission(c, st), hz=hz)
    m.cycles.emission_sampling = sample
    return m


def glass():
    m, g = new('GT_Lantern_Glass')
    s = g.mixs(g.sat(g.fresnel(1.45) + .04), g.transparent((1.0, .93, .80)), g.glossy((1, 1, 1), .05))
    s = g.adds(s, g.emission((1.0, .52, .16), .55))
    out(g, s, hz=False)
    m.cycles.emission_sampling = 'NONE'
    m, g = new('GT_Clear_Glass')
    out(g, g.mixs(g.sat(g.fresnel(1.45) + .05), g.transparent((.95, .97, .95)), g.glossy((1, 1, 1), .03)), hz=False)


# ------------------------------------------------------------------ water


def water():
    """Planar water: sharp reflections, flow-map distorted ripples, depth-tinted see-through bed."""
    m, g = new('GT_Canal_Water')
    P = g.geo('Position'); x, y, _ = g.sep(P)
    fl = g.attr('flow', 'Vector'); fx, fy, _f = g.sep(fl)
    wake, dep, foam = g.attr('wake'), g.attr('depth'), g.attr('foam')
    tn = g.t.nodes.new('ShaderNodeValue'); tn.name = tn.label = 'Flow Time'; tn.outputs[0].default_value = 1.0
    d = tn.outputs[0].driver_add('default_value').driver; d.type = 'SCRIPTED'; d.expression = 'frame/60'
    T = S(g, tn.outputs[0])
    # local frame: s along the current, t across it
    ln = g.m('SQRT', fx * fx + fy * fy + 1e-5); cx, cy = fx / ln, fy / ln
    H = None
    hs = []
    for k in (0.0, .5):                                   # two-phase flow-map advection
        ph = g.fract(T + k)
        qx, qy = x - fx * ph * 1.7, y - fy * ph * 1.7
        s_, t_ = qx * cx + qy * cy, qy * cx - qx * cy
        big = g.noise(g.comb(s_ * .55 + k * 9, t_ * 1.7, 0), 1.0, 3.0, .55, .5)
        small = g.noise(g.comb(s_ * 2.3 + k * 5, t_ * 5.4, 1), 1.0, 3.0, .6, .4)
        hs.append((big * .62 + small * .30, 1.0 - g.abs(ph * 2.0 - 1.0)))
    w = hs[0][1] / (hs[0][1] + hs[1][1] + 1e-4)
    H = hs[0][0] * w + hs[1][0] * (1.0 - w)
    od = g.attr('od')                                     # distance to nearest pier / boat hull -> bow ripples
    ripple = g.sin(od * 13.0 - T * 6.283) * g.exp(od * -1.15) * wake
    calm = g.smooth(.3, .7, g.noise(P, .16, 2.0))
    H = H * (.30 + calm * .45 + wake * .9) + ripple * .55
    nm = g.bump(H, .22, .085)
    fr = g.sat(g.fresnel(1.333, nm) * 1.25 + .035)
    deep = g.mix(g.smooth(.3, .8, g.noise(P, .3, 3.0)), hexc('#1c2f2a'), hexc('#2c4438'))
    body = g.diffuse(deep, nm)
    df = g.smooth(.15, 1.5, dep)
    see = g.transparent(g.mix(g.smooth(.0, 1.2, dep), (.90, .95, .90), (.34, .50, .42)))
    s = g.mixs(df * .86, see, body)
    s = g.mixs(fr, s, g.glossy((1, .985, .96), .018, nm))
    fm = g.sat(foam * g.smooth(.42, .62, g.noise(P, 7.0, 4.0, .65)))
    s = g.mixs(fm * .7, s, g.diffuse((.85, .87, .84)))
    s = g.mixs(g.lp('Is Shadow Ray'), s, g.transparent((.62, .72, .62)))    # let the sun reach the bed
    out(g, s)

    m, g = new('GT_Fountain_Water')
    P = g.geo('Position')
    r = g.attr('rad')
    n1 = g.noise(P, 5.0, 3.0, .6, .8); rip = g.sin(r * 26.0) * g.smooth(3.4, .8, r) * .35
    imp = g.attr('imp')
    nm = g.bump(n1 * .7 + rip + imp * g.noise(P, 16.0, 3.0) * 1.2, .30, .05)
    s = g.mixs(.42, g.transparent((.72, .88, .84)), g.diffuse(hexc('#5d8f8c'), nm))
    s = g.mixs(g.sat(g.fresnel(1.333, nm) * 1.2 + .05), s, g.glossy((1, 1, 1), .02, nm))
    s = g.mixs(g.sat(imp * g.smooth(.35, .6, g.noise(P, 14.0, 3.0))) * .75, s, g.diffuse((.92, .94, .92)))
    s = g.mixs(g.lp('Is Shadow Ray'), s, g.transparent((.75, .85, .82)))
    out(g, s)

    m, g = new('GT_Falling_Water')
    P = g.geo('Position')
    n = g.noise(P * (14.0, 14.0, 3.2), 1.0, 3.0, .6)
    s = g.mixs(.5, g.translucent((.95, .97, 1.0)), g.diffuse((.90, .94, .97)))
    s = g.mixs(g.smooth(.40, .62, n) * .62 + .18, g.transparent((.97, .99, .99)), s)
    s = g.mixs(g.sat(g.fresnel(1.33) + .03), s, g.glossy((1, 1, 1), .05))
    out(g, s)


def canal_bed():
    """Shallow stone bed with a caustic web: two scrolling Voronoi edge fields, kept where they overlap."""
    m, g = new('GT_Canal_Bed')
    P = g.geo('Position'); x, y, z = g.sep(P)
    ht, r, rc, j = courses(g, x * .87 + y * .5, y * .87 - x * .5, .55, .40, .02, 6.0)
    f = g.noise(P, 5.0, 4.0, .6)
    c = g.mix(r, hexc('#8a8468'), hexc('#b8ab86')); c = g.mix(j * .7, c, hexc('#3d3c28'))
    c = g.mix(g.smooth(.5, .7, f) * .5, c, hexc('#55602f'))
    q = g.noise(P, 1.3, 2.0, .5, out='Color') * (.55, .55, 0)
    a = g.vor(P * (1, 1, 0) + q, 2.3, 'DISTANCE_TO_EDGE', out='Distance')
    b = g.vor(P * (1, 1, 0) * (1.13, .9, 0) + q * (-1, 1, 0) + (3.3, 1.7, 0), 2.9, 'DISTANCE_TO_EDGE', out='Distance')
    ca = g.smooth(.15, .0, a) ** 2.4 + g.smooth(.13, .0, b) ** 2.4 + g.smooth(.22, .0, a + b) * 1.4
    shallow = g.smooth(-2.75, -1.75, z)
    ca = ca * shallow * g.smooth(-1.2, -1.45, z)
    s = g.principled(color=c, rough=.7, normal=g.bump(ht + f * .4, .6, .04))
    s = g.adds(s, g.emission((1.0, .80, .46), ca * .34))
    out(g, s)
    m.cycles.emission_sampling = 'NONE'


def bioluminescence():
    """Faint algae flecks on the shaded stones at the waterline under the bridge."""
    m, g = new('GT_Biolum_Algae')
    P = g.geo('Position')
    v = g.vor(P, 26.0, 'F1', out=None)
    d, rc = S(g, v.outputs['Distance']), S(g, v.outputs['Color'])
    k = g.white(rc)
    clump = g.smooth(.46, .66, g.noise(P, 1.5, 3.0, .6))
    dot = g.smooth(.24, .05, d) * g.gt(k, .45) * clump
    z = P.z
    band = g.smooth(-.55, -1.25, z)
    film = g.smooth(.50, .75, g.noise(P, 4.0, 4.0, .65)) * clump * band * .05
    e = g.emission(g.mix(k, (.05, .55, 1.0), (.12, 1.0, .85)), dot * band * .34 + film)
    out(g, g.adds(g.transparent(), e), hz=False)
    m.cycles.emission_sampling = 'NONE'


# ------------------------------------------------------------------ decals


def decal(name, img, rough=.85, strength=1.0, emit=False):
    m, g = new('GT_Decal_' + name)
    n = g.image(IMG[img], g.tc('UV'), None)
    a = S(g, n.outputs['Alpha']) * strength
    s = g.principled(color=S(g, n.outputs['Color']), rough=rough, spec=.2)
    out(g, g.mixs(a, g.transparent(), s))
    return m


# ------------------------------------------------------------------ hills


def meadow():
    m, g = new('GT_Hill_Meadow')
    P = g.geo('Position'); x, y, z = g.sep(P)
    wx = g.noise(P, .004, 2.0, .5, out='Color') * (160.0, 160.0, 0)
    v = g.vor(P * (1, 1, 0) + wx, .0085, 'F1', out='Color')
    r = g.white(v)
    n = g.noise(P, .035, 5.0, .62); f = g.noise(P, .35, 4.0, .65)
    c = g.ramp(r, [(0, hexc('#76893a')), (.22, hexc('#96a049')), (.42, hexc('#647e33')), (.60, hexc('#b9ab5a')), (.76, hexc('#83943f')), (.9, hexc('#a59d52'))], 'CONSTANT')
    c = g.mix(g.smooth(.4, .66, n) * .45, c, hexc('#46602a'))
    furrow = g.smooth(.3, .7, g.m('PINGPONG', x * .8 + y * .6, 2.6) / 2.6)
    c = g.mix(g.gt(r, .56) * g.lt(r, .72) * furrow * .35, c, hexc('#7a6a38'))
    c = c * g.lerp(f, .72, 1.25)
    c = g.mix(g.smooth(.62, .70, n) * .35, c, hexc('#8f7a4d'))
    town = g.smooth(175.0, 120.0, g.length(P * (1, 1, 0) - (10.0, 60.0, 0)))
    c = g.mix(town * g.smooth(.35, .6, f) * .75, c, hexc('#8a765a'))
    d = g.principled(color=c, rough=.95, spec=.1)
    out(g, d)


def cloth_skin():
    for nm, inst, rough in (('GT_Cloth', False, .88), ('GT_Skin', False, .5)):
        m, g = new(nm)
        t = g.attr('tint', 'Color', inst); P = g.tc('Object')
        if nm == 'GT_Cloth':
            n = g.noise(P, 7.0, 3.0, .6); wv = g.noise(P, 220.0, 0.0)
            nn = g.bump(n * .9 + wv * .05, .55, .03)
            out(g, g.principled(color=t * g.lerp(n, .8, 1.18), rough=rough, sheen=.3, normal=nn, spec=.25))
        else:
            out(g, g.principled(color=t, rough=rough, sss=.3, sssr=(1, .35, .18), ssss=.02))


def build(images):
    IMG.update(images)
    ground()
    masonry('GT_Canal_Wall', ('#8d816e', '#b8ab93'), .72, .36, .075, 1.0, True, True)
    masonry('GT_Bridge_Stone', ('#a2937b', '#c9b99c'), .58, .30, .05, .5, False)
    masonry('GT_House_Stone', ('#a08d70', '#c8b48f'), .52, .28, .05, .0, False)
    stone('GT_Stone', '#b9aa8e', '#d2c5aa')
    stone('GT_Stone_Dark', '#8e8270', '#b0a289')
    stone('GT_Fountain_Stone', '#b7a88c', '#d6c9ae', .8, 1.0, True, True)
    plaster()
    wood('GT_Timber', '#4a2f1c', '#8a5c36')
    wood('GT_Timber_Dark', '#2e1c11', '#5f3c22', gloss=.45)
    wood('GT_Crate', '#8a6540', '#c79f6c', scale=.8, gloss=.75)
    wood('GT_Painted_Wood', '#7a5a3c', '#a88560', True, inst=True)
    wood('GT_Painted_Front', '#6a4c30', '#a07c54', True, inst=False, gloss=.42)
    wood('GT_Boat_Wood', '#6b4527', '#a9773f', True, inst=True, gloss=.4)
    wood('GT_Wicker', '#8a5d34', '#c0935a', scale=3.0)
    metals(); terracotta_tiles(); ceramic(); awning(); foliage_card(); bark(); interior(); glass()
    leaves('GT_Leaf_A', '#33521c', '#6f8f33'); leaves('GT_Leaf_B', '#44591f', '#8a9a3e')
    leaves('GT_Leaf_Far', '#3b5524', '#6d8436', .35); leaves('GT_Leaf_Cypress', '#1f3518', '#3d5626', .2)
    tinted('GT_Tint', .6); tinted('GT_Tint_Face', .6, False); tinted('GT_Fruit', .34, True, .18, coat=.25, coatr=.2, sss=.12, sssr=(1, .4, .1), ssss=.02)
    tinted('GT_Fur', .85, False, .3, sheen=.4); cloth_skin()
    tinted('GT_Pigeon', .55, True, .35, sheen=.2)
    simple('GT_Terracotta', hexc('#b0663c'), .82); simple('GT_White_Enamel', hexc('#e9e2d2'), .28, coat=.5, dirt=.1)
    simple('GT_Rubber', (.02, .02, .02), .7); simple('GT_Steel', (.55, .55, .56), .3, 1.0); simple('GT_Marble', hexc('#ddd5c6'), .25, dirt=.18)
    simple('GT_Soil', hexc('#3a2a1c'), .95); simple('GT_Rope', hexc('#a98f62'), .9)
    water(); canal_bed(); bioluminescence(); meadow()
    emissive('GT_Bulb_Lamp', (1.0, .50, .15), 42.0, 26.0)
    emissive('GT_Bulb_String', (1.0, .43, .10), 5.0, 1.9, 'NONE')
    emissive('GT_Firefly', (.62, 1.0, .40), 2.0, 5.0, 'NONE')
    emissive('GT_Biolum_Speck', (.10, .85, 1.0), .8, 1.7, 'NONE')
    emissive('GT_Dust', (1.0, .80, .48), .2, .75, 'NONE')
    m, g = new('GT_Mist_Drop')
    out(g, g.mixs(.45, g.transparent(), g.mixs(.5, g.diffuse((1, 1, 1)), g.translucent((1, .97, .92)))), hz=False)
    for k in ('caffe', 'forno', 'libri', 'fiori', 'osteria', 'vino', 'albergo', 'chalk_a', 'chalk_b', 'grime_a', 'grime_b'):
        decal(k, 'decal_' + k, strength=1.0 if k.startswith('chalk') else (.62 if k.startswith('grime') else .85))
    m, g = new('GT_Roof_Base'); out(g, g.principled(color=hexc('#7a4a30'), rough=.95))
    m, g = new('GT_Dark'); out(g, g.principled(color=(.02, .017, .014), rough=.9))
    # The haze layer is an emission seen only by camera rays. Sampling it as a light would put every
    # diced triangle into the light tree, so only the lamps and the lit windows stay real light sources.
    for m in MATS.values():
        if m.name not in ('GT_Bulb_Lamp', 'GT_Interior_Pane'): m.cycles.emission_sampling = 'NONE'
