"""Core helpers: collections, mesh builder, geometry-nodes instancer, shader expression layer."""
import math
import bpy
import numpy as np

SEED = 11
rng = np.random.default_rng(SEED)

# ------------------------------------------------------------------ scene / collections


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def col(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (bpy.data.collections[parent] if parent else bpy.context.scene.collection).children.link(c)
    return c


# ------------------------------------------------------------------ small math


def rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def euler(rx, ry, rz):
    cx, sx, cy, sy = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry)
    a = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], float)
    b = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], float)
    return rotz(rz) @ b @ a


def mat_to_euler(m):
    """3x3 rotation matrix (columns = local axes) to XYZ euler."""
    sy = -m[2, 0]
    sy = max(-1.0, min(1.0, sy))
    ry = math.asin(sy)
    if abs(sy) < 0.99999:
        return (math.atan2(m[2, 1], m[2, 2]), ry, math.atan2(m[1, 0], m[0, 0]))
    return (0.0, ry, math.atan2(-m[0, 1], m[1, 1]))


def norm(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def catmull(pts, n=12, closed=False):
    pts = np.asarray(pts, float)
    out = []
    m = len(pts)
    for i in range(m if closed else m - 1):
        if closed:
            p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        else:
            p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, m - 1)]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    if not closed:
        out.append(pts[-1])
    return np.array(out)


# ------------------------------------------------------------------ mesh builder


class MB:
    """Accumulates geometry in numpy chunks; one MB becomes one mesh object."""

    def __init__(self):
        self.v, self.f, self.n = [], [], 0
        self.stack = [(np.eye(3), np.zeros(3))]

    # -- transforms
    def push(self, loc=(0, 0, 0), rot=None):
        r0, t0 = self.stack[-1]
        r = np.eye(3) if rot is None else np.asarray(rot, float)
        self.stack.append((r0 @ r, r0 @ np.asarray(loc, float) + t0))
        return self

    def pop(self):
        self.stack.pop()

    def world(self, p):
        r, t = self.stack[-1]
        return np.asarray(p, float) @ r.T + t

    # -- raw
    def add(self, verts, faces, mat=0, smooth=False, uv=None, color=None):
        """faces: (N,k) int array, or list of tuples (mixed). uv: per loop (N*k,2)."""
        verts = np.asarray(verts, float).reshape(-1, 3)
        r, t = self.stack[-1]
        self.v.append(verts @ r.T + t)
        if isinstance(faces, np.ndarray):
            groups = [(faces, uv)]
        else:
            by = {}
            for i, q in enumerate(faces):
                by.setdefault(len(q), []).append(i)
            groups = []
            if uv is not None:
                off = np.cumsum([0] + [len(q) for q in faces])
            for k, idx in by.items():
                arr = np.array([faces[i] for i in idx])
                u = None if uv is None else np.concatenate([uv[off[i]:off[i + 1]] for i in idx])
                groups.append((arr, u))
        for arr, u in groups:
            if len(arr) == 0:
                continue
            u = np.zeros((arr.size, 2)) if u is None else np.asarray(u, float).reshape(-1, 2)
            c = np.ones((len(arr), 4)) if color is None else np.tile(
                np.append(np.asarray(color, float)[:3], 1.0), (len(arr), 1))
            self.f.append((arr + self.n, mat, smooth, u, c))
        self.n += len(verts)

    # -- primitives
    def quad(self, a, b, c, d, mat=0, uv=None, color=None):
        self.add([a, b, c, d], np.array([[0, 1, 2, 3]]), mat, False, uv, color)

    def box(self, c, s, mat=0, rot=None, color=None, taper=1.0):
        x, y, z = np.asarray(s, float) / 2
        k = taper
        v = np.array([[-x, -y, -z], [x, -y, -z], [x, y, -z], [-x, y, -z],
                      [-x * k, -y * k, z], [x * k, -y * k, z], [x * k, y * k, z], [-x * k, y * k, z]])
        if rot is not None:
            v = v @ np.asarray(rot).T
        v = v + np.asarray(c, float)
        f = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
        sx, sy, sz = s
        uv = np.array([[0, 0], [0, sy], [sx, sy], [sx, 0], [0, 0], [sx, 0], [sx, sy], [0, sy],
                       [0, 0], [sx, 0], [sx, sz], [0, sz], [0, 0], [sy, 0], [sy, sz], [0, sz],
                       [0, 0], [sx, 0], [sx, sz], [0, sz], [0, 0], [sy, 0], [sy, sz], [0, sz]], float)
        self.add(v, f, mat, False, uv, color)

    def lathe(self, prof, n=32, mat=0, smooth=True, cap=True, color=None, a0=0.0, uvscale=1.0):
        prof = np.asarray(prof, float)
        m = len(prof)
        th = a0 + np.arange(n) / n * 2 * np.pi
        v = np.zeros((m, n, 3))
        v[:, :, 0] = prof[:, :1] * np.cos(th)
        v[:, :, 1] = prof[:, :1] * np.sin(th)
        v[:, :, 2] = prof[:, 1:2]
        i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij')
        j2 = (j + 1) % n
        f = np.stack([i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j], -1).reshape(-1, 4)
        ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))])
        a, b = j / n, (j + 1) / n
        l0, l1 = ln[i], ln[i + 1]
        uv = np.stack([np.stack([a, l0], -1), np.stack([b, l0], -1), np.stack([b, l1], -1),
                       np.stack([a, l1], -1)], -2).reshape(-1, 2) * uvscale
        self.add(v.reshape(-1, 3), f, mat, smooth, uv, color)
        if cap:
            for k, rev in ((0, True), (m - 1, False)):
                if prof[k, 0] > 1e-4:
                    ring = v[k]
                    idx = np.arange(n)
                    self.add(ring, np.array([idx[::-1] if rev else idx]), mat, False, None, color)

    def tube(self, path, r, n=8, mat=0, smooth=True, cap=True, color=None, closed=False, flat=1.0):
        path = np.asarray(path, float)
        m = len(path)
        r = np.broadcast_to(np.asarray(r, float), (m,))
        if closed:
            tan = np.roll(path, -1, 0) - np.roll(path, 1, 0)
        else:
            tan = np.gradient(path, axis=0)
        tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
        up = np.array([0, 0, 1.0]) if abs(tan[0, 2]) < 0.9 else np.array([1.0, 0, 0])
        nrm = np.zeros((m, 3))
        x = np.cross(up, tan[0]); x /= np.linalg.norm(x) + 1e-12
        for i in range(m):
            x = x - tan[i] * (x @ tan[i]); x /= np.linalg.norm(x) + 1e-12
            nrm[i] = x
        bi = np.cross(tan, nrm)
        th = np.arange(n) / n * 2 * np.pi
        v = (path[:, None] + (nrm[:, None] * np.cos(th)[None, :, None]
                              + bi[:, None] * np.sin(th)[None, :, None] * flat) * r[:, None, None])
        k = m if closed else m - 1
        i, j = np.meshgrid(np.arange(k), np.arange(n), indexing='ij')
        j2, i2 = (j + 1) % n, (i + 1) % m
        f = np.stack([i * n + j, i * n + j2, i2 * n + j2, i2 * n + j], -1).reshape(-1, 4)
        self.add(v.reshape(-1, 3), f, mat, smooth, None, color)
        if cap and not closed:
            idx = np.arange(n)
            self.add(v[0], np.array([idx[::-1]]), mat, False, None, color)
            self.add(v[-1], np.array([idx]), mat, False, None, color)

    def rod(self, a, b, r, n=6, mat=0, color=None, r2=None):
        self.tube([a, b], [r, r if r2 is None else r2], n, mat, n > 5, True, color)

    def grid(self, P, mat=0, smooth=True, uv=None, color=None, flip=False):
        """P: (a,b,3) vertex grid; uv: (a,b,2)."""
        P = np.asarray(P, float)
        a, b = P.shape[:2]
        i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij')
        f = np.stack([i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j], -1).reshape(-1, 4)
        if flip:
            f = f[:, ::-1]
        u = None if uv is None else np.asarray(uv, float).reshape(-1, 2)[f.reshape(-1)]
        self.add(P.reshape(-1, 3), f, mat, smooth, u, color)

    def ball(self, c, r, seg=12, ring=8, mat=0, color=None):
        r = np.broadcast_to(np.asarray(r, float), (3,))
        t = np.linspace(0, np.pi, ring + 1)
        prof = np.stack([np.maximum(np.sin(t), 1e-5), -np.cos(t)], -1)
        self.push(c, np.diag(r))
        self.lathe(prof, seg, mat, True, False, color)
        self.pop()

    def poly_prism(self, pts, z0, z1, mat=0, color=None, matside=None):
        """Extruded convex-ish polygon (ccw)."""
        pts = np.asarray(pts, float)
        n = len(pts)
        v = np.concatenate([np.c_[pts, np.full(n, z0)], np.c_[pts, np.full(n, z1)]])
        idx = np.arange(n)
        d = np.linalg.norm(np.roll(pts, -1, 0) - pts, axis=1)
        s = np.concatenate([[0], np.cumsum(d)])
        side = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        uv = np.concatenate([[[s[i], z0], [s[i + 1], z0], [s[i + 1], z1], [s[i], z1]] for i in range(n)])
        ms = mat if matside is None else matside
        self.add(v, np.array(side), ms, False, uv, color)
        self.add(v, [tuple(idx + n)], mat, False, pts, color)
        self.add(v, [tuple(idx[::-1])], mat, False, pts[::-1], color)

    # -- finalize
    def build(self, name, mats, collection, attrs=None):
        me = bpy.data.meshes.new(name)
        if self.n:
            v = np.concatenate(self.v)
            vi = np.concatenate([f[0].reshape(-1) for f in self.f]).astype(np.int32)
            tot = np.concatenate([np.full(len(f[0]), f[0].shape[1]) for f in self.f]).astype(np.int32)
            me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).reshape(-1))
            me.loops.add(len(vi)); me.loops.foreach_set('vertex_index', vi)
            me.polygons.add(len(tot))
            me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(tot)[:-1]]).astype(np.int32))
            me.polygons.foreach_set('material_index', np.concatenate(
                [np.full(len(f[0]), f[1]) for f in self.f]).astype(np.int32))
            sm = np.concatenate([np.full(len(f[0]), f[2]) for f in self.f])
            me.update(calc_edges=True)
            me.polygons.foreach_set('use_smooth', sm.astype(bool))
            uvl = me.uv_layers.new(name='UVMap')
            uvl.data.foreach_set('uv', np.concatenate([f[3] for f in self.f]).astype(np.float32).reshape(-1))
            c = np.concatenate([f[4] for f in self.f])
            if not np.all(c == 1.0):
                set_attr(me, 'tint', c, 'FACE')
        for m in mats:
            me.materials.append(m)
        for k, arr in (attrs or {}).items():
            set_attr(me, k, arr)
        me.validate(clean_customdata=False)
        ob = bpy.data.objects.new(name, me)
        collection.objects.link(ob)
        return ob


def set_attr(me, name, arr, domain='POINT'):
    arr = np.asarray(arr, np.float32)
    if arr.ndim == 1:
        a = me.attributes.new(name, 'FLOAT', domain); a.data.foreach_set('value', arr)
    elif arr.shape[1] == 3:
        a = me.attributes.new(name, 'FLOAT_VECTOR', domain); a.data.foreach_set('vector', arr.reshape(-1))
    else:
        a = me.attributes.new(name, 'FLOAT_COLOR', domain); a.data.foreach_set('color', arr.reshape(-1))


def raw_mesh(name, v, f, mats, collection, smooth=True, uv=None, attrs=None, color=None):
    b = MB()
    b.add(v, f, 0, smooth, uv, color)
    return b.build(name, mats, collection, attrs)


# ------------------------------------------------------------------ instancing (geometry nodes)

ACC = {}


def put(asset, pos, rot=(0, 0, 0), scl=(1, 1, 1), tint=(1, 1, 1), par=(0, 0, 0)):
    """Queue one instance of a library asset."""
    if np.isscalar(scl):
        scl = (scl, scl, scl)
    if np.isscalar(rot):
        rot = (0, 0, rot)
    ACC.setdefault(asset, []).append((*pos, *rot, *scl, *tint[:3], *par))


def put_many(asset, pos, rot, scl, tint=None, par=None):
    n = len(pos)
    scl = np.asarray(scl, float)
    if scl.ndim == 1:
        scl = np.repeat(scl[:, None], 3, 1)
    tint = np.ones((n, 3)) if tint is None else np.asarray(tint)
    par = np.zeros((n, 3)) if par is None else np.asarray(par)
    ACC.setdefault(asset, []).extend(map(tuple, np.c_[pos, rot, scl, tint, par]))


def _scatter_group(ob):
    g = bpy.data.node_groups.new('GN_inst_' + ob.name, 'GeometryNodeTree')
    g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = g.nodes
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    ip = N.new('GeometryNodeInstanceOnPoints')
    oi = N.new('GeometryNodeObjectInfo')
    oi.inputs['Object'].default_value = ob
    oi.inputs['As Instance'].default_value = True
    na = []
    for i, k in enumerate(('rot', 'scl')):
        a = N.new('GeometryNodeInputNamedAttribute'); a.data_type = 'FLOAT_VECTOR'
        a.inputs['Name'].default_value = k
        a.location = (-400, -200 * i - 200); na.append(a)
    e = N.new('FunctionNodeEulerToRotation')
    L = g.links.new
    L(gi.outputs[0], ip.inputs['Points'])
    L(oi.outputs['Geometry'], ip.inputs['Instance'])
    L(na[0].outputs[0], e.inputs[0]); L(e.outputs[0], ip.inputs['Rotation'])
    L(na[1].outputs[0], ip.inputs['Scale'])
    L(ip.outputs[0], go.inputs[0])
    return g


def flush(collection):
    """Turn every queued instance list into one point-cloud object with a scatter modifier."""
    tot = 0
    for name, rows in ACC.items():
        a = np.array(rows, float)
        me = bpy.data.meshes.new('PTS_' + name)
        me.vertices.add(len(a)); me.vertices.foreach_set('co', a[:, :3].astype(np.float32).reshape(-1))
        set_attr(me, 'rot', a[:, 3:6]); set_attr(me, 'scl', a[:, 6:9])
        set_attr(me, 'tint', np.c_[a[:, 9:12], np.ones(len(a))]); set_attr(me, 'par', a[:, 12:15])
        ob = bpy.data.objects.new('INST_' + name, me)
        collection.objects.link(ob)
        m = ob.modifiers.new('Scatter', 'NODES')
        m.node_group = _scatter_group(bpy.data.objects[name])
        tot += len(a)
    ACC.clear()
    return tot


# ------------------------------------------------------------------ shader expression layer


class S:
    """Thin wrapper around a node output socket with arithmetic operators."""
    __slots__ = ('g', 's')

    def __init__(self, g, s):
        self.g, self.s = g, s

    vec = property(lambda self: self.s.type in ('VECTOR', 'RGBA'))

    def __add__(a, b): return a.g.op('ADD', a, b)
    def __radd__(a, b): return a.g.op('ADD', b, a)
    def __sub__(a, b): return a.g.op('SUBTRACT', a, b)
    def __rsub__(a, b): return a.g.op('SUBTRACT', b, a)
    def __mul__(a, b): return a.g.op('MULTIPLY', a, b)
    def __rmul__(a, b): return a.g.op('MULTIPLY', b, a)
    def __truediv__(a, b): return a.g.op('DIVIDE', a, b)
    def __rtruediv__(a, b): return a.g.op('DIVIDE', b, a)
    def __neg__(a): return a.g.op('MULTIPLY', a, -1.0)
    def __pow__(a, b): return a.g.m('POWER', a, b)
    x = property(lambda self: self.g.sep(self)[0])
    y = property(lambda self: self.g.sep(self)[1])
    z = property(lambda self: self.g.sep(self)[2])


class G:
    """Shader graph builder."""

    def __init__(self, tree):
        self.t = tree
        self.k = 0
        self._sep = {}
        self._cache = {}

    def node(self, typ, inp=None, out=0, **props):
        n = self.t.nodes.new(typ)
        n.location = ((self.k % 24) * 190, -(self.k // 24) * 260)
        self.k += 1
        for a, b in props.items():
            setattr(n, a, b)
        for a, b in (inp or {}).items():
            self.set(n.inputs[a], b)
        return n if out is None else S(self, n.outputs[out])

    def set(self, sock, v):
        if v is None:
            return
        if isinstance(v, S):
            self.t.links.new(v.s, sock)
        elif sock.type == 'RGBA' and not np.isscalar(v):
            sock.default_value = (*v[:3], 1.0)
        elif sock.type == 'RGBA':
            sock.default_value = (v, v, v, 1.0)
        elif sock.type == 'VECTOR' and np.isscalar(v):
            sock.default_value = (v, v, v)
        else:
            sock.default_value = v

    def op(self, o, a, b):
        if any((isinstance(q, S) and q.vec) or isinstance(q, (tuple, list)) for q in (a, b)):
            return self.node('ShaderNodeVectorMath', {0: a, 1: b}, operation=o)
        return self.m(o, a, b)

    def m(self, o, a, b=None, c=None, clamp=False):
        return self.node('ShaderNodeMath', {i: v for i, v in enumerate((a, b, c)) if v is not None},
                         operation=o, use_clamp=clamp)

    def vm(self, o, a, b=None, out=0):
        d = {0: a}
        if b is not None:
            d[1] = b
        return self.node('ShaderNodeVectorMath', d, out, operation=o)

    def dot(self, a, b): return self.vm('DOT_PRODUCT', a, b, 'Value')
    def length(self, a): return self.vm('LENGTH', a, None, 'Value')
    def normalize(self, a): return self.vm('NORMALIZE', a)
    def floor(self, a): return self.m('FLOOR', a)
    def fract(self, a): return self.m('FRACT', a)
    def abs(self, a): return self.m('ABSOLUTE', a)
    def min(self, a, b): return self.m('MINIMUM', a, b)
    def max(self, a, b): return self.m('MAXIMUM', a, b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def sat(self, a): return self.m('ADD', a, 0.0, clamp=True)
    def sin(self, a): return self.m('SINE', a)
    def exp(self, a): return self.m('EXPONENT', a)

    def sep(self, v):
        key = (v.s.node.name, v.s.identifier)
        if key not in self._sep:
            n = self.node('ShaderNodeSeparateXYZ', {0: v}, None)
            self._sep[key] = tuple(S(self, o) for o in n.outputs)
        return self._sep[key]

    def comb(self, x=0.0, y=0.0, z=0.0): return self.node('ShaderNodeCombineXYZ', {0: x, 1: y, 2: z})

    def smooth(self, a, b, x, lo=0.0, hi=1.0, kind='SMOOTHSTEP'):
        """smoothstep; a may be larger than b (falling edge)."""
        if not isinstance(a, S) and not isinstance(b, S) and a > b:
            a, b, lo, hi = b, a, hi, lo
        return self.node('ShaderNodeMapRange', {0: x, 1: a, 2: b, 3: lo, 4: hi}, interpolation_type=kind)

    def lerp(self, f, a, b):
        return self.node('ShaderNodeMix', {0: f, 2: a, 3: b}, 0, data_type='FLOAT')

    def mix(self, f, a, b, mode='MIX'):
        n = self.t.nodes.new('ShaderNodeMix')
        n.location = ((self.k % 24) * 190, -(self.k // 24) * 260); self.k += 1
        n.data_type = 'RGBA'; n.blend_type = mode
        self.set(n.inputs[0], f); self.set(n.inputs[6], a); self.set(n.inputs[7], b)
        return S(self, n.outputs[2])

    def ramp(self, f, stops, interp='LINEAR'):
        n = self.node('ShaderNodeValToRGB', {0: f}, None)
        cr = n.color_ramp; cr.interpolation = interp
        while len(cr.elements) < len(stops):
            cr.elements.new(0.5)
        for e, (p, c) in zip(cr.elements, stops):
            e.position = p; e.color = (*c[:3], 1.0)
        return S(self, n.outputs[0])

    # -- textures
    def noise(self, v, scale=1.0, detail=3.0, rough=0.5, dist=0.0, out=0):
        return self.node('ShaderNodeTexNoise', {'Vector': v, 'Scale': scale, 'Detail': detail, 'Roughness': rough,
                                                'Distortion': dist}, out)

    def vor(self, v, scale=1.0, feature='F1', rand=1.0, out='Distance', dim='3D'):
        d = {'Scale': scale, 'Randomness': rand}
        d['Vector'] = v
        return self.node('ShaderNodeTexVoronoi', d, out, feature=feature, voronoi_dimensions=dim)

    def white(self, v, out='Value'):
        return self.node('ShaderNodeTexWhiteNoise', {'Vector': v}, out, noise_dimensions='3D')

    # -- inputs
    def geo(self, o): return self._in('ShaderNodeNewGeometry', o)
    def tc(self, o): return self._in('ShaderNodeTexCoord', o)
    def oi(self, o): return self._in('ShaderNodeObjectInfo', o)
    def lp(self, o): return self._in('ShaderNodeLightPath', o)

    def _in(self, t, o):
        if t not in self._cache:
            self._cache[t] = self.node(t, None, None)
        return S(self, self._cache[t].outputs[o])

    def attr(self, name, out='Factor', inst=False):
        k = (name, inst)
        if k not in self._cache:
            self._cache[k] = self.node('ShaderNodeAttribute', None, None, attribute_name=name,
                                       attribute_type='INSTANCER' if inst else 'GEOMETRY')
        return S(self, self._cache[k].outputs[out])

    def image(self, img, vec, out='Color', ext='CLIP', interp='Linear'):
        n = self.t.nodes.new('ShaderNodeTexImage'); n.image = img; n.extension = ext; n.interpolation = interp
        n.location = ((self.k % 24) * 190, -(self.k // 24) * 260); self.k += 1
        self.set(n.inputs[0], vec)
        return n if out is None else S(self, n.outputs[out])

    # -- shaders
    def principled(self, **kw):
        names = dict(color='Base Color', rough='Roughness', metal='Metallic', normal='Normal', sss='Subsurface Weight',
                     sssr='Subsurface Radius', ssss='Subsurface Scale', spec='Specular IOR Level', coat='Coat Weight',
                     coatr='Coat Roughness', sheen='Sheen Weight', emit='Emission Color', emits='Emission Strength',
                     alpha='Alpha', trans='Transmission Weight', ior='IOR', sheenr='Sheen Roughness')
        return self.node('ShaderNodeBsdfPrincipled', {names[k]: v for k, v in kw.items()})

    def translucent(self, c, n=None): return self.node('ShaderNodeBsdfTranslucent', {'Color': c, 'Normal': n})
    def transparent(self, c=(1, 1, 1)): return self.node('ShaderNodeBsdfTransparent', {'Color': c})
    def glossy(self, c, r, n=None): return self.node('ShaderNodeBsdfAnisotropic', {'Color': c, 'Roughness': r, 'Normal': n})
    def diffuse(self, c, n=None): return self.node('ShaderNodeBsdfDiffuse', {'Color': c, 'Normal': n})
    def emission(self, c, s=1.0): return self.node('ShaderNodeEmission', {'Color': c, 'Strength': s})
    def mixs(self, f, a, b): return self.node('ShaderNodeMixShader', {0: f, 1: a, 2: b})
    def adds(self, a, b): return self.node('ShaderNodeAddShader', {0: a, 1: b})
    def fresnel(self, ior=1.45, n=None): return self.node('ShaderNodeFresnel', {'IOR': ior, 'Normal': n})

    def bump(self, h, strength=0.5, dist=0.02, n=None):
        return self.node('ShaderNodeBump', {'Height': h, 'Strength': strength, 'Distance': dist, 'Normal': n})

    def ao(self, dist=0.5, samples=4, inside=False):
        return self.node('ShaderNodeAmbientOcclusion', {'Distance': dist}, 'AO', samples=samples, inside=inside)

    def edge(self, radius=0.03, samples=4):
        """Edge-wear mask: how far the bevelled normal departs from the true normal."""
        b = self.node('ShaderNodeBevel', {'Radius': radius}, samples=samples)
        return self.smooth(0.02, 0.35, 1.0 - self.dot(b, self.geo('Normal')))


MATS = {}
