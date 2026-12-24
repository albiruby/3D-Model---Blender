"""Particles and glow: dust motes, fountain mist, bakery smoke, fireflies, bioluminescent flecks."""
import math
import numpy as np
from gt_core import MB, MATS, col, put_many, rng, S, rotz
from gt_materials import new
import gt_ground as GR


def cloud(asset, P, r):
    if len(P): put_many(asset, P, np.zeros((len(P), 3)), r)


def dust():
    n = 2600; x = rng.uniform(-14, 22, n); y = rng.uniform(-22, 34, n); z = .4 + rng.gamma(2.0, 1.9, n); cloud('DUST', np.stack([x, y, z], -1), rng.lognormal(0, .45, n) * .0042)
    n = 420; cloud('DUST', np.stack([rng.uniform(.2, 5.0, n), rng.uniform(34, 56, n), rng.uniform(.4, 6, n)], -1), rng.lognormal(0, .4, n) * .006)


def bridge_glow(b):
    """Tiny cyan specks at the waterline plus fireflies drifting in the shaded arch."""
    R = np.array([b['dx'], [-b['dx'][1], b['dx'][0]]]); half = GR.W_CANAL / 2 - .3
    n = 150; s = rng.choice([-1, 1], n); lx = s * (half - rng.exponential(.42, n)); ly = rng.uniform(-b['width'] / 2 - .5, b['width'] / 2 + .2, n); q = np.stack([lx, ly], -1) @ R + b['ctr']; cloud('BIOSPECK', np.c_[q, GR.WATER_Z + rng.uniform(.0, .012, n)], rng.lognormal(0, .45, n) * .0055)
    n = 22; lx = rng.uniform(-half, half, n); ly = rng.uniform(-b['width'] / 2 - 1.6, b['width'] / 2, n); q = np.stack([lx, ly], -1) @ R + b['ctr']; cloud('FIREFLY', np.c_[q, GR.WATER_Z + rng.uniform(.18, 1.25, n)], rng.uniform(.008, .013, n))


def _vol(name, dens_fn, colr, aniso):
    m, g = new(name); o = g.t.nodes.new('ShaderNodeOutputMaterial'); v = g.node('ShaderNodeVolumeScatter', {'Color': colr, 'Density': dens_fn(g), 'Anisotropy': aniso}); g.set(o.inputs['Volume'], v); return m


def mist():
    def d(g):
        P = g.tc('Object'); x, y, z = g.sep(P); r = g.m('SQRT', x * x + y * y); n = g.noise(P * (1.6, 1.6, .9), 1.0, 4.0, .6, .6)
        jet = g.smooth(1.15, .1, r + z * .05) * g.smooth(5.9, 4.6, z) * g.smooth(2.2, 3.4, z); low = g.smooth(.75, .0, g.abs(r - 2.1)) * g.smooth(1.5, .7, z) * g.smooth(.2, .7, z)
        return (jet * .32 + low * .20) * g.smooth(.36, .68, n)
    _vol('GT_Vol_Mist', d, (1.0, .97, .92), .5); mb = MB(); mb.box((0, 0, 3.4), (6.6, 6.6, 5.6)); mb.build('Fountain_Mist', [MATS['GT_Vol_Mist']], col('FX'))


def smoke(points):
    """Tapered plumes leaning with the breeze; density is advected noise that thins with height."""
    def d(g):
        P = g.tc('Object'); x, y, z = g.sep(P); h = z / 5.2; cx = h * h * 1.9 + g.sin(z * 1.3) * .10; dx = x + cx; dy = y - h * .35; r = g.m('SQRT', dx * dx + dy * dy) / (.13 + h * .62)
        n = g.noise(P * (1.5, 1.5, .85) + g.comb(cx * 1.2, 0, 0), 1.6, 5.0, .62, .8); return g.smooth(1.0, .15, r + (n - .5) * 1.5) * g.smooth(1.0, .15, h) * g.smooth(-.02, .05, h) * 2.0
    _vol('GT_Vol_Smoke', d, (.93, .90, .88), .2)
    for i, (x, y, z, s) in enumerate(points):
        mb = MB(); mb.box((-1.0, .1, 2.6), (3.6, 2.0, 5.2)); o = mb.build('Chimney_Smoke_%d' % i, [MATS['GT_Vol_Smoke']], col('FX')); o.location = (x, y, z); o.scale = (s, s, s)


def build(br, chims):
    dust(); [bridge_glow(b) for b in br]; mist()
    C = np.array(chims); want = [(-20.0, -4.0), (-9.8, 28.6), (16.4, 31.2), (28.0, 41.0)]; sel = [C[np.argmin(np.linalg.norm(C[:, :2] - w, axis=1))] for w in want]
    smoke([(*c, s) for c, s in zip(sel, (1.0, .7, .7, .75))])
