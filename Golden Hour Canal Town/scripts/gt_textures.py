"""Draws every bitmap used in the scene (needs Pillow + numpy; run once, output is kept in ../textures):
interior-mapping room atlases, alpha-masked foliage/petal sprites, sign / chalk / stencil decals.
    python scripts/gt_textures.py"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = np.random.default_rng(5)
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'textures')
FONTS = ['/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',
         'C:/Windows/Fonts/georgiab.ttf', '/Library/Fonts/Georgia Bold.ttf']


def font(sz, script=False):
    for f in FONTS:
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default(sz)


def save(name, im):
    im.save(os.path.join(OUT, name + '.png'), optimize=True)


def fractal(w, h, base=4, octs=5, seed=0):
    r = np.random.default_rng(seed); o = np.zeros((h, w)); a = 1
    for i in range(octs):
        n = base * 2 ** i
        t = Image.fromarray((r.random((n, n)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        o += a * np.asarray(t) / 255.0; a *= .55
    return (o - o.min()) / (o.max() - o.min())


# ------------------------------------------------------------------ interiors
CW, CH = 768, 672


def _j(c, a=14):
    k = R.integers(-a, a + 1)
    return tuple(int(np.clip(q + k, 0, 255)) for q in c)


def _loaf(d, x, y, w, h, c=(196, 128, 62)):
    d.ellipse([x, y - h, x + w, y + h * .35], fill=_j(c))
    d.ellipse([x + w * .12, y - h * .92, x + w * .8, y - h * .25], fill=_j((226, 168, 96)))
    for k in range(3):
        d.line([x + w * (.25 + .2 * k), y - h * .8, x + w * (.35 + .2 * k), y - h * .3], fill=(140, 84, 36), width=3)


def back_bakery():
    im = Image.new('RGB', (CW, CH), (222, 184, 130)); d = ImageDraw.Draw(im)
    for x in range(0, CW, 48):
        d.line([x, 0, x, CH], fill=(206, 166, 112), width=3)
    for i, y in enumerate((170, 290, 410, 530)):
        d.rectangle([30, y - 104, CW - 30, y], fill=(150, 98, 54))
        d.rectangle([30, y, CW - 30, y + 15], fill=(108, 66, 32))
        x = 42
        while x < CW - 110:
            w = int(R.integers(48, 96))
            if i == 0:
                d.rounded_rectangle([x, y - 84, x + 22, y], 9, fill=_j((206, 146, 76))); w = 18
            else:
                _loaf(d, x, y, w, int(R.integers(26, 46)), [(196, 128, 62), (172, 100, 44), (222, 172, 104)][int(R.integers(3))])
            x += w + 9
        d.rectangle([30, y - 104, 38, y], fill=(96, 58, 28)); d.rectangle([CW // 2 - 5, y - 104, CW // 2 + 5, y], fill=(96, 58, 28))
    d.rectangle([0, 560, CW, CH], fill=(116, 72, 38))
    return im


def back_books():
    im = Image.new('RGB', (CW, CH), (92, 56, 30)); d = ImageDraw.Draw(im)
    pal = [(140, 40, 34), (38, 66, 92), (52, 86, 58), (182, 142, 72), (206, 188, 150), (94, 48, 72), (46, 44, 50), (164, 92, 44)]
    for y in range(96, CH + 1, 92):
        x = 14
        while x < CW - 20:
            w = int(R.integers(10, 25)); h = int(R.integers(54, 80)); c = _j(pal[int(R.integers(len(pal)))])
            d.rectangle([x, y - h, x + w, y], fill=c)
            d.line([x + 3, y - h + 12, x + w - 3, y - h + 12], fill=_j((214, 178, 104)), width=3)
            x += w + 2
            if R.random() < .06: x += 30
        d.rectangle([0, y, CW, y + 13], fill=(120, 76, 40))
    for x in (0, 250, 505, CW - 14):
        d.rectangle([x, 0, x + 14, CH], fill=(120, 76, 40))
    return im


def back_cafe():
    im = Image.new('RGB', (CW, CH), (176, 106, 66)); d = ImageDraw.Draw(im)
    d.rectangle([0, 390, CW, CH], fill=(86, 52, 32))
    for x in range(10, CW, 126):
        d.rectangle([x, 410, x + 108, CH - 40], outline=(122, 78, 48), width=6)
    d.rectangle([60, 70, 330, 330], fill=(98, 58, 34))
    for y in (150, 236, 322):
        for x in range(72, 318, 23):
            c = [(60, 92, 52), (134, 66, 30), (188, 158, 92), (112, 30, 30)][int(R.integers(4))]
            d.rectangle([x, y - 46, x + 14, y], fill=_j(c)); d.rectangle([x + 4, y - 62, x + 10, y - 46], fill=_j(c))
        d.rectangle([60, y, 330, y + 8], fill=(58, 32, 18))
    d.rectangle([410, 90, 560, 300], fill=(196, 152, 78)); d.rectangle([424, 104, 546, 286], fill=(104, 124, 112))
    d.polygon([(424, 286), (424, 220), (480, 180), (546, 232), (546, 286)], fill=(92, 98, 62))
    d.rectangle([600, 110, 710, 290], fill=(98, 62, 36)); d.rectangle([610, 120, 700, 280], fill=(44, 48, 44))
    for y in range(140, 270, 18):
        d.line([622, y, 622 + int(R.integers(34, 66)), y], fill=(206, 200, 184), width=4)
    return im


def back_home():
    im = Image.new('RGB', (CW, CH), (206, 168, 120)); d = ImageDraw.Draw(im)
    for x in range(0, CW, 56):
        for y in range(0, CH, 64):
            d.ellipse([x + 18, y + 18, x + 32, y + 32], fill=(188, 146, 98))
    d.rectangle([220, 110, 520, 320], fill=(128, 84, 42)); d.rectangle([238, 128, 502, 302], fill=(132, 156, 164))
    d.polygon([(238, 302), (238, 236), (320, 196), (400, 250), (502, 206), (502, 302)], fill=(96, 112, 66))
    d.rectangle([140, 470, 630, CH], fill=(104, 62, 34))
    for x in (160, 325, 490):
        d.rectangle([x, 490, x + 125, 640], outline=(70, 40, 22), width=6)
    d.polygon([(170, 390), (250, 390), (272, 440), (148, 440)], fill=(255, 226, 160)); d.rectangle([203, 440, 217, 472], fill=(180, 140, 70))
    return im


def person(d, x, y, s, c, hair=(38, 26, 20)):
    """Half-length sitter, kept low in contrast so it reads as someone inside a lamp-lit room."""
    k = [int(q * .62 + 22) for q in c]
    d.polygon([(x - 46 * s, y + 6 * s), (x - 50 * s, y - 62 * s), (x - 40 * s, y - 92 * s), (x - 13 * s, y - 108 * s), (x + 13 * s, y - 108 * s), (x + 40 * s, y - 92 * s), (x + 50 * s, y - 62 * s), (x + 46 * s, y + 6 * s)], fill=tuple(k))
    d.polygon([(x + 8 * s, y + 6 * s), (x + 16 * s, y - 106 * s), (x + 40 * s, y - 92 * s), (x + 50 * s, y - 62 * s), (x + 46 * s, y + 6 * s)], fill=tuple(int(q * .74) for q in k))
    d.rectangle([x - 9 * s, y - 124 * s, x + 9 * s, y - 102 * s], fill=(148, 98, 70))
    d.ellipse([x - 19 * s, y - 166 * s, x + 19 * s, y - 116 * s], fill=(176, 120, 86)); d.chord([x - 22 * s, y - 172 * s, x + 22 * s, y - 122 * s], 170, 372, fill=hair)


def mids():
    out = []
    for k in range(4):
        im = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if k == 0:
            d.rectangle([0, 440, CW, CH], fill=(120, 74, 38)); d.rectangle([0, 424, CW, 446], fill=(196, 150, 96))
            for x in range(14, CW, 128):
                d.rectangle([x, 470, x + 112, CH - 30], fill=(214, 164, 92))
                for q in range(5):
                    _loaf(d, x + 6 + q * 20, 560, 26, 18); _loaf(d, x + 6 + q * 20, 625, 26, 18, (214, 120, 84))
            for x in (70, 210, 350):
                d.rectangle([x + 44, 396, x + 56, 426], fill=(150, 118, 86)); d.ellipse([x, 384, x + 100, 402], fill=(206, 184, 154))      # cake on a stand
                d.rounded_rectangle([x + 14, 340, x + 86, 393], 9, fill=(176, 116, 70)); d.rectangle([x + 14, 340, x + 86, 356], fill=(222, 196, 160)); d.rectangle([x + 14, 368, x + 86, 374], fill=(148, 70, 52))
        elif k == 1:
            d.rectangle([90, 500, 670, 526], fill=(136, 86, 46)); d.rectangle([120, 526, 146, CH], fill=(92, 56, 30)); d.rectangle([614, 526, 640, CH], fill=(92, 56, 30))
            for x in (150, 262, 380, 500):
                y = 500
                for q in range(int(R.integers(3, 7))):
                    w = int(R.integers(70, 100)); d.rectangle([x, y - 18, x + w, y - 1], fill=_j([(150, 48, 38), (44, 72, 98), (196, 160, 92), (60, 92, 62)][int(R.integers(4))], 20)); y -= 18
            person(d, 610, 480, 1.25, (72, 86, 104))
        elif k == 2:
            for x in (170, 520):
                person(d, x - 88, 560, 1.12, _j((120, 58, 48), 30)); person(d, x + 96, 560, 1.12, _j((70, 82, 96), 30), (104, 66, 34))
                d.ellipse([x - 92, 506, x + 92, 546], fill=(222, 206, 182)); d.rectangle([x - 8, 540, x + 8, CH], fill=(42, 34, 30))
                d.ellipse([x - 9, 470, x + 9, 512], fill=(255, 214, 130))
        else:
            d.rounded_rectangle([440, 430, 690, 640], 40, fill=(146, 74, 52)); d.rounded_rectangle([420, 500, 480, 650], 24, fill=(128, 62, 44))
            d.rectangle([92, 560, 168, CH], fill=(176, 108, 66))
            for a in range(0, 180, 14):
                q = math.radians(a); x2, y2 = 130 + 130 * math.cos(q), 556 - 190 * math.sin(q)
                d.line([130, 566, x2, y2], fill=(66, 100, 52), width=9); d.ellipse([x2 - 24, y2 - 12, x2 + 24, y2 + 12], fill=_j((76, 116, 58)))
        if k in (2, 3):   # side curtains
            for x0, x1 in ((0, 66), (CW - 66, CW)):
                for x in range(x0, x1, 11):
                    d.rectangle([x, 0, x + 11, CH], fill=(214, 190, 158) if (x // 11) % 2 else (190, 160, 126))
        out.append(im.filter(ImageFilter.GaussianBlur(1.3)))
    return out


def interiors():
    b = Image.new('RGB', (CW * 4, CH)); m = Image.new('RGBA', (CW * 4, CH), (0, 0, 0, 0))
    for i, f in enumerate((back_bakery, back_books, back_cafe, back_home)):
        b.paste(f(), (CW * i, 0))
    for i, q in enumerate(mids()):
        m.paste(q, (CW * i, 0))
    save('interior_back', b.filter(ImageFilter.GaussianBlur(.8)))
    save('interior_mid', m)


# ------------------------------------------------------------------ alpha-masked foliage
Q = 640


def leaf(d, x, y, L, W, a, c, kind='oval', vein=True):
    t = np.linspace(0, 1, 22)
    if kind == 'ivy':
        pts = [(0, 0), (-.42, .1), (-.62, .42), (-.3, .44), (-.36, .78), (-.1, .66), (0, 1.05),
               (.1, .66), (.36, .78), (.3, .44), (.62, .42), (.42, .1)]
        pts = [(p[0] * W * 1.5, p[1] * L) for p in pts]
    elif kind == 'round':
        th = np.linspace(-1.35, 1.35, 30) + math.pi / 2
        pts = [(math.cos(q) * L * .55 * (1 + .09 * math.cos(q * 14)), L * .5 + math.sin(q) * L * .5 * (1 + .09 * math.cos(q * 14))) for q in th]
        pts = [(0, L * .3)] + pts + [(0, L * .3)]
    else:
        w = np.sin(np.pi * t ** .8) * W * (1 + .12 * np.sin(t * 60) * (kind == 'serr'))
        pts = list(zip(-w, t * L)) + list(zip(w[::-1], t[::-1] * L))
    ca, sa = math.cos(a), math.sin(a)
    f = lambda p: (x + p[0] * ca - p[1] * sa, y - (p[0] * sa + p[1] * ca))
    d.polygon([f(p) for p in pts], fill=(*c, 255))
    if vein:
        v = tuple(min(255, int(q * 1.32 + 12)) for q in c)
        d.line([f((0, 0)), f((0, L * .92))], fill=(*v, 255), width=3)
        for s in (.3, .5, .7):
            for g in (-1, 1):
                d.line([f((0, L * s * .9)), f((g * W * .55, L * (s + .13)))], fill=(*v, 255), width=2)


def _green(v=0, base=(70, 104, 40)):
    k = R.uniform(.72, 1.3)
    return tuple(int(np.clip(q * k + R.integers(-6, 7), 0, 255)) for q in base)


def cell_ivy():
    im = Image.new('RGBA', (Q, Q), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x, y = Q * .5, 8
    pts = []
    for i in range(15):
        pts.append((x, y)); y += 42; x += R.uniform(-26, 26)
    d.line(pts, fill=(84, 66, 40, 255), width=7)
    for i, (x, y) in enumerate(pts[:-1]):
        for s in (-1, 1):
            a = s * R.uniform(1.4, 2.5); L = R.uniform(86, 142)
            leaf(d, x, y, L, L * .5, a, _green(), 'ivy')
    return im


def cell_geranium():
    im = Image.new('RGBA', (Q, Q), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(34):
        x, y = Q * .5 + R.normal() * Q * .19, Q * .94 - R.random() * Q * .66
        d.line([Q * .5, Q, x, y], fill=(92, 116, 54, 255), width=6)
        leaf(d, x, y + 40, R.uniform(98, 150), 60, R.uniform(-.9, .9), _green(0, (78, 116, 48)), 'round')
    return im


def cell_sprig(base=(82, 104, 58), serr='oval', n=13, L0=150, W=.17):
    im = Image.new('RGBA', (Q, Q), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for s in range(5):
        a0 = (s - 2) * .3 + R.uniform(-.08, .08); x, y = Q * .5, Q - 6; L = R.uniform(.72, .92) * Q
        for i in range(n):
            t = i / (n - 1); X = x - math.sin(a0) * L * t; Y = y - math.cos(a0) * L * t
            for g in (-1, 1):
                leaf(d, X, Y, L0 * (1 - .5 * t), L0 * W * (1 - .4 * t), a0 + g * R.uniform(.5, 1.0), _green(0, base), serr)
        d.line([x, y, x - math.sin(a0) * L, y - math.cos(a0) * L], fill=(92, 78, 46, 255), width=5)
    return im


def petals(kind):
    """Petal sprites are near-white: the instance tint supplies the flower colour."""
    im = Image.new('RGBA', (Q, Q), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind == 'cluster':
        for i in range(30):
            r, a = Q * .34 * math.sqrt(R.random()), R.random() * 6.3
            cx, cy = Q * .5 + r * math.cos(a), Q * .5 + r * math.sin(a); s = R.uniform(48, 66)
            for k in range(5):
                q = k * 1.2566 + i; g = int(R.integers(196, 256))
                x, y = cx + math.cos(q) * s * .55, cy + math.sin(q) * s * .55
                d.ellipse([x - s * .5, y - s * .5, x + s * .5, y + s * .5], fill=(g, g, g, 255), outline=(150, 150, 150, 255), width=3)
            d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(255, 236, 150, 255))
    elif kind == 'rose':
        for i in range(16, 0, -1):
            s = Q * .43 * i / 16; a = i * 2.4; g = 150 + int(100 * (i / 16)) - (i % 3) * 16
            x, y = Q * .5 + math.cos(a) * s * .28, Q * .5 + math.sin(a) * s * .28
            d.ellipse([x - s, y - s, x + s, y + s], fill=(g, g, g, 255), outline=(max(g - 60, 60),) * 3 + (255,), width=4)
    elif kind == 'daisy':
        for k in range(17):
            a = k / 17 * 2 * math.pi; g = int(R.integers(212, 256))
            t = np.linspace(0, 1, 14); w = np.sin(np.pi * t ** 1.3) * 42
            p = [(Q * .5 + math.cos(a) * (60 + u * 230) - math.sin(a) * v, Q * .5 + math.sin(a) * (60 + u * 230) + math.cos(a) * v) for u, v in list(zip(t, w)) + list(zip(t[::-1], -w[::-1]))]
            d.polygon(p, fill=(g, g, g, 255), outline=(170, 170, 170, 255))
        d.ellipse([Q * .5 - 76, Q * .5 - 76, Q * .5 + 76, Q * .5 + 76], fill=(238, 176, 44, 255))
    else:   # tulip, side view with stem
        d.line([Q * .5, Q, Q * .5, Q * .5], fill=(96, 134, 62, 255), width=16)
        leaf(d, Q * .5, Q, 420, 40, .28, (88, 128, 58)); leaf(d, Q * .5, Q, 380, 36, -.32, (80, 120, 54))
        for k, g in ((-1, 206), (1, 220), (0, 250)):
            leaf(d, Q * .5 + k * 46, Q * .56, 300, 88, -k * .1, (g, g, g), vein=False)
    return im


def foliage():
    cells = [cell_ivy(), cell_geranium(), cell_sprig(), cell_sprig((92, 122, 44), 'serr', 9, 190, .28),
             petals('cluster'), petals('rose'), petals('daisy'), petals('tulip')]
    A = Image.new('RGBA', (Q * 4, Q * 2), (0, 0, 0, 0))
    for i, c in enumerate(cells):
        A.paste(c, (Q * (i % 4), Q * (i // 4)))
    # bleed colour under the mask so filtering never picks up a black fringe
    a = np.asarray(A).astype(float); al = a[..., 3:] / 255
    blur = np.asarray(Image.fromarray((a[..., :3] * al).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))).astype(float)
    wb = np.asarray(Image.fromarray(a[..., 3].astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))).astype(float)[..., None] / 255
    rgb = a[..., :3] * al + (1 - al) * blur / np.maximum(wb, .02)
    A = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a[..., 3]]).astype(np.uint8), 'RGBA')
    save('foliage_atlas', A)


# ------------------------------------------------------------------ decals
def _erode(im, seed, lo=.2, soft=.3, k=9):
    w, h = im.size
    n = fractal(w, h, k, 6, seed)
    m = np.clip((n - lo) / soft, 0, 1)
    a = np.asarray(im).astype(float); a[..., 3] *= .3 + .7 * m
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def sign(text, sub, w, h, fg, bg, seed, frame=True):
    im = Image.new('RGBA', (w, h), (*bg, 210 if bg != (0, 0, 0) else 0)); d = ImageDraw.Draw(im)
    if frame:
        d.rectangle([18, 18, w - 18, h - 18], outline=(*fg, 255), width=6); d.rectangle([32, 32, w - 32, h - 32], outline=(*fg, 255), width=3)
    s = 40
    while font(s + 6).getlength(text) < w * .8 and s < h * (.5 if sub else .66):
        s += 6
    d.text((w / 2, h * (.42 if sub else .5)), text, font=font(s), fill=(*fg, 255), anchor='mm')
    if sub:
        d.text((w / 2, h * .78), sub, font=font(int(s * .36)), fill=(*fg, 255), anchor='mm')
    return _erode(im, seed)


def chalk(title, rows, seed):
    w, h = 512, 768
    im = Image.new('RGB', (w, h), (38, 42, 40)); n = fractal(w, h, 5, 6, seed)[..., None]
    im = Image.fromarray((np.asarray(im) + 34 * n).astype(np.uint8)); L = Image.new('L', (w, h), 0); d = ImageDraw.Draw(L)
    d.text((w / 2, 84), title, font=font(74), fill=240, anchor='mm'); d.line([70, 142, w - 70, 142], fill=210, width=5)
    y = 204
    for a, b in rows:
        d.text((44, y), a, font=font(40), fill=225, anchor='lm'); d.text((w - 44, y), b, font=font(40), fill=225, anchor='rm'); y += 74
    d.ellipse([200, y + 14, 312, y + 74], outline=215, width=5); d.arc([300, y + 22, 342, y + 62], -90, 90, fill=215, width=5)
    for k in (230, 256, 282):
        d.line([k, y + 2, k + 8, y - 16], fill=190, width=4)
    g = (np.asarray(L) / 255.0) * (.55 + .45 * np.random.default_rng(seed).random((h, w)))
    a = np.asarray(im).astype(float); a = a * (1 - g[..., None]) + np.array([236, 230, 214]) * g[..., None]
    return Image.fromarray(a.astype(np.uint8)).convert('RGBA')


def stencil(kind, seed):
    w, h = 512, 512
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (232, 224, 204, 255)
    if kind == 'bike':
        for x in (140, 372):
            d.ellipse([x - 84, 226, x + 84, 394], outline=c, width=18)
        for a, b in (((140, 310), (206, 190)), ((206, 190), (330, 190)), ((330, 190), (372, 310)), ((206, 190), (252, 310)),
                     ((252, 310), (330, 190)), ((140, 310), (252, 310)), ((330, 190), (318, 146)), ((318, 146), (362, 140)), ((206, 190), (196, 160)), ((168, 158), (226, 158))):
            d.line([a, b], fill=c, width=16)
    else:
        d.polygon([(256, 30), (400, 210), (312, 210), (312, 480), (200, 480), (200, 210), (112, 210)], fill=c)
    return _erode(im, seed, .3, .3, 10)


def grime(seed):
    """Vertical run-off stain: dense at the sill, feathering out in streaks below it."""
    w, h = 384, 512
    r = np.random.default_rng(seed)
    s = np.interp(np.linspace(0, 40, w), np.arange(41), r.random(41)) * .6 + np.interp(np.linspace(0, 110, w), np.arange(111), r.random(111)) * .4
    y = np.linspace(0, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None]
    s = (s - s.min()) / np.ptp(s)
    a = np.clip(1 - y / (.10 + .95 * s[None] ** 1.8), 0, 1) ** 1.2 * (.15 + .85 * s[None] ** 1.3)
    a = a * np.clip((1 - np.abs(x)) * 2.2, 0, 1) ** 1.5 * np.clip(y * 40, 0, 1) * (.35 + .65 * fractal(w, h, 6, 5, seed))
    o = np.zeros((h, w, 4)); o[..., :3] = (58, 47, 36); o[..., 3] = 255 * a * .85
    return Image.fromarray(o.astype(np.uint8), 'RGBA')


def decals():
    D = {}
    D['caffe'] = sign('CAFFÈ', 'DELLA PIAZZA', 1024, 384, (118, 52, 34), (0, 0, 0), 1)
    D['forno'] = sign('PANETTERIA', 'PANE · DOLCI', 1024, 300, (226, 190, 118), (0, 0, 0), 2, False)
    D['libri'] = sign('LIBRERIA', '', 1024, 256, (222, 196, 140), (0, 0, 0), 3, False)
    D['fiori'] = sign('FIORI E FRUTTA', '', 1024, 256, (60, 84, 58), (226, 206, 164), 4)
    D['osteria'] = sign('OSTERIA', 'DEL CANALE', 1024, 420, (74, 62, 92), (0, 0, 0), 5)
    D['vino'] = sign('VINO & CAFFÈ', '', 1024, 280, (222, 190, 132), (0, 0, 0), 6, False)
    D['albergo'] = sign('ALBERGO', 'AL PONTE', 900, 400, (96, 60, 42), (0, 0, 0), 9)
    D['chalk_a'] = chalk('Menù', [('Espresso', '1,2'), ('Cornetto', '1,5'), ('Focaccia', '3,0'), ('Gelato', '2,5'), ('Spritz', '4,5')], 7)
    D['chalk_b'] = chalk('Oggi', [('Pane fresco', '2,0'), ('Torta', '3,5'), ('Biscotti', '1,8'), ('Cannoli', '2,2'), ('Tè', '1,5')], 8)
    D['bike'] = stencil('bike', 11); D['arrow'] = stencil('arrow', 12)
    D['grime_a'], D['grime_b'] = grime(21), grime(22)
    for k, v in D.items():
        save('decal_' + k, v)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    interiors(); foliage(); decals()
