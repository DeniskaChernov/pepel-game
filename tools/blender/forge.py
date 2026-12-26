# Кузница: предметы лепятся телами Blender (фаски, сглаживание, шум, срезы плоскостями), цвет по вершинам: сколы светлее, впадины и низ темнее.
# blender -b -P tools/blender/forge.py -- C:/zombi-game/game/3d/kit26 [fast] [only имя…]   — новые вещи; redo() из props.py заменяет старые
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, math, random
import numpy as np
import kit
from kit import B, C, L, TILE, LAMP, GLASS, LEAF, norm, bake_and_save
from mathutils import Vector, noise as nz
from math import sin, cos, pi
V3 = lambda *a: np.array(a, float)
nse = lambda p, s=0.: nz.noise(Vector((p[0] + s * 7.13, p[1] - s * 3.7, p[2] + s * 1.9)))
WOOD, WOODD, IRON, STEEL = 'a98a66', '7c6248', '55575a', 'b9bdc0'

# ---------- из тела Blender в деталь ----------
def put(b, o, layer, col, angle=38, wear=.22, dirt=.2, var=.1, axis=None, ground=0., seed=0, tint=None, vt=0):
    """axis — куда идёт волокно; wear — светлее на рёбрах; dirt — темнее во впадинах; ground — темнее у земли; tint(центр, нормаль) — свой цвет грани"""
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); bm = bmesh.new(); bm.from_mesh(e.to_mesh()); e.to_mesh_clear(); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.normal_update(); bm.verts.ensure_lookup_table(); ca = cos(math.radians(angle)); t = TILE.get(layer, 1) if isinstance(layer, str) else 1; base = np.array(C(col))
    cur = [0.] * len(bm.verts)
    for v in bm.verts:
        s = [(v.co - q.other_vert(v).co).normalized().dot(v.normal) for q in v.link_edges]; cur[v.index] = sum(s) / max(1, len(s))
    P, N, UV, K, F, seen = [], [], [], [], [], {}; ax = None if axis is None else norm(axis); lo = min((v.co.y for v in bm.verts), default=0)
    if ax is not None: h = V3(1, 0, 0) if abs(ax[0]) < .8 else V3(0, 0, 1); ux = norm(np.cross(ax, h)); vx = np.cross(ax, ux)
    for f in bm.faces:
        fn = np.array(f.normal[:]); a = int(np.argmax(np.abs(fn))); face = []; tc = np.array(C(tint(np.array(f.calc_center_median()[:]), fn))) if tint and not vt else base
        for v in f.verts:
            n = Vector((0, 0, 0))
            for q in v.link_faces:
                if q.normal.dot(f.normal) > ca: n += q.normal * q.calc_area()
            n = np.array(n.normalized()[:]) if n.length > 1e-9 else fn; tc = tint(np.array(v.co[:]), n) if tint and vt else tc; k = (v.index, tuple(np.round(n, 1)), a, tuple(np.round(tc, 2)))
            if k not in seen:
                seen[k] = len(P); c = np.array(v.co[:]); P.append(c); N.append(n); m = 1 + var * nse(c * 2.3, seed) + var * .7 * nse(c * 9, seed + 3) + wear * max(0, cur[v.index]) * 2 - dirt * max(0, -cur[v.index]) * 2.4 - (ground * max(0, 1 - (c[1] - lo) / .5) if ground else 0); K.append(np.clip(tc * m, 0, 1))
                if ax is not None: UV.append(((c @ ux if abs(fn @ vx) > abs(fn @ ux) else c @ vx) / t + seed * .37, (c @ ax) / t + seed * .61))
                else: UV.append((c[2] / t, c[1] / t) if a == 0 else (c[0] / t, c[2] / t) if a == 1 else (c[0] / t, c[1] / t))
            face.append(seen[k])
        F.append(face)
    b.add(P, N, UV, F, layer, np.array(K)); bm.free(); me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
def mk(V, F, bevel=0., seg=1, sub=0, ang=30):
    o = kit.obj(V, F)
    if bevel: m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(ang); m.use_clamp_overlap = True
    if sub: m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = sub
    return o
def beam(b, p0, p1, w, h=None, col=WOOD, layer='planks', seed=0, seg=2, warp=.12, bev=.16, up=(0, 1, 0), **k):
    """Брус или доска: чуть кривая, с фаской и сколотыми углами"""
    p0, p1 = V3(*p0), V3(*p1); h = h or w; d = norm(p1 - p0); u = norm(up) if abs(norm(up) @ d) < .95 else V3(1, 0, 0); s = norm(np.cross(d, u)); u = np.cross(s, d); q = random.Random(seed * 31 + 7); V, F = [], []; j = min(w, h) * warp
    for i in range(seg + 1):
        c = p0 + (p1 - p0) * i / seg + (s * q.uniform(-j, j) + u * q.uniform(-j, j)) * (0 < i < seg); a, e = w / 2 * q.uniform(.94, 1.04), h / 2 * q.uniform(.94, 1.04)
        V += [c + s * x * a + u * y * e + d * (q.uniform(-j, j) * (i in (0, seg))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    F = [(i * 4 + m, i * 4 + (m + 1) % 4, i * 4 + 4 + (m + 1) % 4, i * 4 + 4 + m) for i in range(seg) for m in range(4)] + [(3, 2, 1, 0), tuple(seg * 4 + m for m in range(4))]
    put(b, mk(V, F, min(w, h) * bev), layer, col, axis=d, seed=seed, **{'wear': .3, 'var': .16, **k})
def tube(b, pts, R, seg=10, layer='bark', col='ffffff', lump=.08, seed=0, flare=0., flat=1., cap=None, col2=None, tw=0.):
    """Ствол, рукоять, труба: кольца по точкам, неровный радиус, корневые наплывы"""
    pts = [V3(*p) for p in pts]; n = len(pts); P, UV, K = [], [], []; t = TILE.get(layer, 1); q = random.Random(seed); lob = q.randint(4, 6); ph = q.uniform(0, 6); ly = 0.; c0, c1 = np.array(C(col)), np.array(C(col2 or col)); Rm = max(R); cr = max(1, round(2 * pi * Rm / t)); h = V3(1, 0, 0) if abs(norm(pts[-1] - pts[0])[0]) < .8 else V3(0, 0, 1)
    for i, p in enumerate(pts):
        d = norm(pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]); u = norm(np.cross(h, d)); v = np.cross(d, u); ly += 0 if i == 0 else np.linalg.norm(p - pts[i - 1])
        for j in range(seg + 1):
            a = 2 * pi * (j % seg) / seg + tw * i; e = u * cos(a) * flat + v * sin(a); k = 1 + lump * 2 * nse(e * 1.6 + d * ly * 1.3, seed) + (flare * max(0, 1 - i / 2) ** 1.6 * (.45 + max(0, cos(a * lob + ph))) if flare else 0); P.append(p + e * R[i] * k); UV.append((j / seg * cr, ly / t)); K.append((c0 + (c1 - c0) * i / max(1, n - 1)) * (1 + .14 * nse(P[-1] * 3, seed)))
    W = seg + 1; F = [(i * W + j, i * W + j + 1, i * W + W + j + 1, i * W + W + j) for i in range(n - 1) for j in range(seg)]; P = np.array(P); N = np.zeros_like(P)
    for f in F:
        m = np.cross(P[f[1]] - P[f[0]], P[f[3]] - P[f[0]]) + np.cross(P[f[3]] - P[f[2]], P[f[1]] - P[f[2]])
        for x in f: N[x] += m
    for i in range(n): N[i * W] += N[i * W + seg]; N[i * W + seg] = N[i * W]
    b.add(P, N, UV, F, layer, np.clip(K, 0, 1))
    for i in (cap if cap is not None else ()): grain(b, P[(i % n) * W:(i % n) * W + seg], norm(pts[i] - pts[i - 1 if i else 1]), seed + i)
def grain(b, ring, d, seed=0, a='d9b98a', z='a97f52'):
    """Спил: годовые кольца и трещина"""
    ring = np.array(ring); c = ring.mean(0) + (ring[0] - ring.mean(0)) * .1; n = len(ring); P, K = [c + d * .004], [np.array(C('7a5535'))]; F = []; q = random.Random(seed); crack = q.randrange(n); T = [.2, .24, .45, .49, .72, .76, .93, 1.]
    for k, t in enumerate(T):
        for j in range(n): P.append(c + (ring[j] - c) * t + d * .004 * (t < .95)); K.append(np.array(C('5a4030' if k == 7 else (z if k % 2 else a))) * (.55 if j == crack and t < .9 else 1) * q.uniform(.94, 1.05))
    F = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)] + [(1 + k * n + j, 1 + (k + 1) * n + j, 1 + (k + 1) * n + (j + 1) % n, 1 + k * n + (j + 1) % n) for k in range(len(T) - 1) for j in range(n)]
    if np.cross(P[1] - P[0], P[2] - P[0]) @ d < 0: F = [f[::-1] for f in F]
    b.add(P, [d] * len(P), [(0, 0)] * len(P), F, 'plain', np.clip(K, 0, 1))
def plate(b, out, th, layer='paint', col='3a3d42', bev=.004, seg=1, x=0., thin=None, angle=35, **k):
    """Силуэт (z, y) с толщиной по X, фаской и заточкой thin(z, y) -> доля толщины"""
    n = len(out); V = [(x + s * th / 2 * (thin(z, y) if thin else 1), y, z) for s in (-1, 1) for z, y in out]; F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    put(b, mk(V, F, bev, seg, ang=25), layer, col, angle=angle, **{'wear': .5, 'var': .08, **k})
def block(b, a, z, layer='paint', col='3a3d42', bev=.006, seg=1, **k):
    (x0, y0, z0), (x1, y1, z1) = a, z; V = [(x, y, w) for y in (y0, y1) for x, w in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]; put(b, mk(V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], bev, seg), layer, col, **k)
def turn(b, prof, p, d, layer='paint', col='3a3d42', seg=12, **k):
    """Точёная деталь: профиль [(радиус, вдоль)] вокруг оси d из точки p"""
    p, d = V3(*p), norm(d); h = V3(0, 1, 0) if abs(d[1]) < .8 else V3(1, 0, 0); u = norm(np.cross(h, d)); v = np.cross(d, u); V, F = [], []
    for r, y in prof: V += [p + d * y + (u * cos(2 * pi * j / seg) + v * sin(2 * pi * j / seg)) * max(r, .0004) for j in range(seg)]
    F = [(i * seg + j, i * seg + (j + 1) % seg, i * seg + seg + (j + 1) % seg, i * seg + seg + j) for i in range(len(prof) - 1) for j in range(seg)] + [tuple(range(seg))[::-1], tuple((len(prof) - 1) * seg + j for j in range(seg))]
    put(b, mk(V, F), layer, col, axis=d, **{'wear': .3, 'var': .06, **k})
def stone(b, r, seed, flat=.75, sx=1., sz=1., n=15, keep=.5, at=(0, 0, 0), col='c2bdb2', moss=1., sub=3, layer='asphalt'):
    """Валун: шар, стёсанный плоскостями, со сколами; мох ложится сверху пятнами"""
    q = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); pl = [(Vector(norm([q.gauss(0, 1), q.gauss(.1, .8), q.gauss(0, 1)])), q.uniform(.62, .92)) for _ in range(n)]
    for v in bm.verts:
        c = v.co * (1 + .1 * nz.noise(v.co * 1.4 + Vector((seed, 0, 0))))
        for m, k in pl:
            t = c.dot(m) - k
            if t > 0: c -= m * t * .93
        c += v.co * .035 * nz.noise(v.co * 5 + Vector((0, seed, 0))); c.x *= sx * r; c.z *= sz * r; c.y = max(c.y * flat * r, -.25 * r); v.co = c
    me = bpy.data.meshes.new('st'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('st', me); bpy.context.collection.objects.link(o)
    for v in me.vertices: v.co += Vector(at)
    if keep < 1: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = keep
    put(b, o, layer, col, angle=33, wear=.55, dirt=.4, var=.2, ground=.25, seed=seed, vt=1, tint=lambda c, f: np.array(C(col)) + (np.array(C('4a5526')) - np.array(C(col))) * (moss > 0) * min(1, max(0, (f[1] - .45) * 1.6 + nse(c * 2.2 / r, seed) * 1.6 - .55)))
def bolt(b, p, d, r=.012, col='8a8c8e'): turn(b, [(r, 0), (r, r * .7), (r * .6, r)], p, d, 'rust', col, 6)
def nails(b, P, d, r=.012): [bolt(b, p, d, r) for p in P]
def rope(b, p, d, r, w=.05, n=3, rr=.012, col='b89c6c'):
    p, d = V3(*p), norm(d); h = V3(0, 1, 0) if abs(d[1]) < .8 else V3(1, 0, 0); u = norm(np.cross(h, d)); v = np.cross(d, u)
    for i in range(n): c = p + d * (i - (n - 1) / 2) * w / max(1, n - 1); a = [c + (u * cos(t * pi / 5) + v * sin(t * pi / 5)) * r + d * rr * .4 * sin(t) for t in range(11)]; tube(b, a, [rr] * 11, 5, 'fabric', col, .04, i)
def done(b, name, **m): b.meta = {**b.meta, **m, **({'noground': 1} if name[:2] == 'w_' else {})}; b.done(name)

# ================= ПРИРОДА =================
def n_rocks():
    for i, (r, fl, sx, sz, k) in enumerate(((.55, .78, 1.1, .9, .4), (1.0, .72, 1.15, .95, .5), (1.7, .85, 1.05, 1.15, .6), (.4, .62, 1.2, .9, .3))):
        b = B(); stone(b, r, 11 + i * 5, fl, sx, sz, keep=k)
        if i in (1, 2): stone(b, r * .42, 31 + i, .7, 1.2, 1, keep=.16, at=(r * .95, 0, r * .55)); stone(b, r * .25, 41 + i, .7, keep=.1, at=(-r * .9, 0, r * .75))
        done(b, f'rock{i + 1}', r=round(r * .85, 2))
def n_stump():
    b = B(); tube(b, [(0, -.12, 0), (0, .04, 0), (0, .16, 0), (.01, .3, 0), (.015, .4, .01)], [.34, .3, .25, .23, .225], 16, 'bark', 'a88a70', .1, 4, .75, cap=(4,)); q = random.Random(2)
    for i in range(5): a = i * 1.26 + q.uniform(-.2, .2); r = q.uniform(.5, .72); tube(b, [(cos(a) * .2, .1, sin(a) * .2), (cos(a + .1) * .38, .03, sin(a + .1) * .38), (cos(a + .25) * r, -.08, sin(a + .25) * r)], [.09, .065, .025], 7, 'bark', '9a7e66', .12, i)
    done(b, 'stump')
def n_log():
    b = B(); tube(b, [(-2.2, .24, 0), (-1.5, .25, .03), (-.6, .23, -.02), (.4, .24, .04), (1.4, .22, .1), (2.2, .21, .15)], [.25, .245, .23, .215, .195, .18], 14, 'bark', '9c846e', .1, 7, cap=(0, 5), col2='a8927c')
    for p, q_, r, s in (((.55, .38, .02), (.95, .85, -.38), .055, 1), ((-.8, .4, 0), (-1.12, .78, .42), .05, 2), ((1.5, .3, .15), (1.62, .42, .5), .035, 3)): m = [(p[i] + q_[i]) / 2 + (.05 if i == 1 else 0) for i in range(3)]; tube(b, [p, m, q_], [r, r * .72, r * .4], 8, 'bark', 'c8b49c', .1, s, cap=(2,))
    for x in (-1.6, .2, 1.1): stone(b, .13, int(x * 10) + 60, .35, 1.6, 1, keep=.12, at=(x, .41, .0), col='66743c', moss=0, layer='forest')
    done(b, 'log', r=.9)

# ================= ОРУЖИЕ: рукоять в начале, древко +Y, ствол +Z =================
def haft(b, y0, y1, r, col='8a6442', layer='planks', knob=1.25, bend=.0, flat=.72, seed=1):
    H = y1 - y0; tube(b, [(0, y0 + H * t, bend * sin(t * pi * 1.6)) for t in (0, .03, .1, .3, .55, .8, .97, 1)], [r * .9 * knob, r * 1.12 * knob, r, r * .9, r * .86, r * .95, r * .95, r * .8], 9, layer, col, .025, seed, flat=flat, cap=(0, 7))
def W(b, n, **m): b.meta = dict(noground=1, **m); b.done('w_' + n)
def wrap(b, y0, y1, r, col='4a3426', n=5, flat=.8):
    for i in range(n): y = y0 + (y1 - y0) * (i + .5) / n; tube(b, [(0, y - (y1 - y0) / n * .52, 0), (0, y, 0), (0, y + (y1 - y0) / n * .52, 0)], [r * .97, r * 1.1, r * .97], 9, 'fabric', col, .02, i, flat=flat)
def w_melee():
    b = B(); tube(b, [(0, -.12, 0), (0, .02, .004), (0, .2, .012), (0, .4, .008), (0, .56, -.004), (0, .68, -.008), (0, .73, -.008)], [.024, .023, .026, .034, .05, .056, .038], 11, 'bark', 'b0907a', .14, 3, cap=(0, 6)); wrap(b, -.1, .06, .027); [turn(b, [(.013, -.01), (.011, .012), (.004, .02)], (cos(a) * .045, y, sin(a) * .045), (cos(a), .3, sin(a)), 'bark', '8a705c', 7) for a, y in ((.5, .5), (2.6, .6), (4.4, .46), (5.6, .64))]; W(b, 'club')
    b = B(); haft(b, -.14, .56, .02, 'a07c56', 'bark'); stone(b, .1, 9, 1., .42, 1.35, 12, .3, (0, .47, .05), '8d8a84', 0); rope(b, (0, .41, .01), (0, 1, 0), .036, .05, 4, .009); [tube(b, [(s * .04, .42, -.02), (s * .052, .47, .03), (s * .04, .53, -.01)], [.009] * 3, 5, 'fabric', 'b89c6c', .02, 2) for s in (1, -1)]; W(b, 'axe')
    b = B(); tube(b, [(0, -.7 + i * .3, .006 * sin(i * 1.7)) for i in range(7)], [.019, .02, .018, .019, .018, .018, .016], 9, 'bark', 'b4967a', .06, 5, cap=(0,)); plate(b, [(-.03, 1.12), (-.036, 1.2), (-.022, 1.33), (0, 1.44), (.022, 1.33), (.036, 1.2), (.03, 1.12), (0, 1.09)], .022, 'paint', 'b4b6b6', 0, thin=lambda z, y: 1 if abs(z) < .02 and y < 1.4 else .15); plate(b, [(-.004, 1.1), (-.003, 1.4), (.003, 1.4), (.004, 1.1)], .026, 'paint', 'c8caca', .001); rope(b, (0, 1.07, 0), (0, 1, 0), .021, .09, 6, .008); wrap(b, -.05, .16, .021, '5a4030', 6, 1); W(b, 'spear')
    b = B(); plate(b, [(-.018, -.075), (.012, -.08), (.016, -.03), (.013, .02), (.016, .06), (-.016, .06), (-.014, .01), (-.02, -.04)], .024, 'planks', '4a3426', .006, 2, wear=.3); [turn(b, [(.0045, -.014), (.0045, .014)], (0, y, -.001), (1, 0, 0), 'paint', 'c9b27a', 8) for y in (-.045, 0, .04)]; block(b, (-.013, .058, -.03), (.013, .07, .034), 'rust', '9a9c9e', .003); plate(b, [(-.017, .07), (.017, .07), (.018, .17), (.012, .24), (-.004, .285), (-.012, .23), (-.017, .15)], .007, 'paint', 'c6cacc', 0, thin=lambda z, y: .12 if z > .008 or y > .22 else 1); W(b, 'knife')
    b = B(); turn(b, [(.02, 0), (.034, .012), (.034, .03), (.018, .045), (.017, .16), (.02, .3), (.03, .5), (.037, .66), (.036, .8), (.028, .835), (.01, .845)], (0, -.12, 0), (0, 1, 0), 'planks', 'b98f60', 14); wrap(b, -.06, .1, .0175, '2c2a28', 7, 1); q = random.Random(4)
    for i in range(16): a = i * 2.4; y = .43 + (i % 8) * .034; d = V3(cos(a), q.uniform(-.25, .35), sin(a)); p = V3(0, y, 0) + d * .03; turn(b, [(.0036, 0), (.0036, .05), (.0006, .062)] if i % 3 else [(.0036, 0), (.0036, .034), (.009, .036), (.008, .04)], p, d, 'rust', 'a8a29c', 5)
    tube(b, [(cos(t) * .036, .56 + t * .012, sin(t) * .036) for t in np.linspace(0, 12, 26)], [.0028] * 26, 4, 'rust', '8c8884', 0, 1); W(b, 'nailbat')
    b = B(); plate(b, [(-.02, -.11), (.022, -.115), (.026, -.085), (.017, -.05), (.018, .05), (-.018, .055), (-.02, .0), (-.026, -.06)], .026, 'plain', '26221f', .007, 2, wear=.3); [turn(b, [(.005, -.015), (.005, .015)], (0, y, 0), (1, 0, 0), 'paint', 'b9bdc0', 8) for y in (-.06, -.01, .035)]; plate(b, [(-.016, .055), (.02, .055), (.03, .2), (.05, .38), (.058, .5), (.04, .57), (.012, .585), (-.006, .5), (-.02, .3), (-.022, .15)], .007, 'paint', 'aeb2b4', 0, thin=lambda z, y: .1 if z > .018 + max(0, y - .1) * .05 or y > .56 else 1); W(b, 'machete')
    b = B(); haft(b, -.2, .68, .021, 'c2a272', bend=.012, knob=1.35); wrap(b, -.12, .02, .021, '2a2826', 5); plate(b, [(-.045, .575), (-.12, .605), (-.165, .628), (-.12, .652), (-.045, .67), (.05, .67), (.12, .7), (.185, .755), (.205, .69), (.208, .6), (.19, .49), (.125, .55), (.05, .575)], .042, 'paint', 'a5281d', .006, 1, thin=lambda z, y: .07 if z > .17 or z < -.15 else .5 if z > .11 else 1, tint=lambda c, n: 'c4c8ca' if c[2] > .165 or c[2] < -.13 else 'a5281d'); block(b, (-.03, .565, -.035), (.03, .68, .045), 'paint', '8c2219', .008); W(b, 'fireaxe')
    b = B(); tube(b, [(0, -.17, .045), (0, -.17, .02), (0, -.145, .002), (0, 0, 0), (0, .25, 0), (0, .48, 0), (0, .56, .015), (0, .6, .055), (0, .585, .095)], [.012, .015, .016, .0155, .0155, .0155, .0155, .015, .011], 6, 'rust', '7c3a2c', .03, 2, cap=(0, 8)); [plate(b, [(.08, .59), (.125, .545), (.13, .55), (.095, .6)], .012, 'rust', '9a9490', .001, x=s * .009) for s in (1, -1)]; plate(b, [(.03, -.176), (.075, -.19), (.076, -.184), (.03, -.158)], .03, 'rust', '9a9490', .001); wrap(b, -.08, .1, .016, '2c2a28', 7, 1); W(b, 'crowbar')
GM, GD, WAL = '45484d', '2a2c30', 'b0764a'
def trig(b, z, y, r=.028, col=GD): tube(b, [(0, y, z - r), (0, y - r * .8, z - r * .8), (0, y - r * 1.15, z), (0, y - r * .8, z + r * .8), (0, y, z + r)], [.0032] * 5, 6, 'paint', col, 0, 1); plate(b, [(z - .006, y), (z + .004, y), (z + .003, y - r * .5), (z + .008, y - r * .85), (z + .002, y - r * .85), (z - .004, y - r * .45)], .006, 'paint', '8a8c8e', .001)
def w_guns():
    b = B(); plate(b, [(-.056, .036), (-.056, .062), (-.05, .068), (.148, .068), (.154, .062), (.154, .038), (.14, .034)], .027, 'paint', '4d5156', .004, 2); [plate(b, [(-.048 + i * .008, .039), (-.044 + i * .008, .039), (-.044 + i * .008, .062), (-.048 + i * .008, .062)], .0295, 'paint', '1e2022', 0) for i in range(5)]; block(b, (.0005, .045, .03), (.0145, .064, .075), 'paint', '1a1b1d', .001)
    plate(b, [(-.062, .034), (.13, .034), (.13, .02), (.066, .016), (.066, .008), (-.0, .008), (-.012, -.02), (-.024, -.09), (-.03, -.104), (-.078, -.1), (-.078, -.085), (-.06, -.03), (-.052, .01), (-.07, .026)], .0245, 'paint', GM, .004); [plate(b, [(-.016, -.0), (-.028, -.082), (-.07, -.082), (-.055, -.03), (-.048, .004)], .004, 'planks', '5a3a26', .0015, x=s * .0135) for s in (1, -1)]; trig(b, .032, .01, .025); turn(b, [(.0085, 0), (.0085, .008), (.0045, .0085), (.0045, .002)], (0, .05, .15), (0, 0, 1), 'paint', '6a6d70', 10)
    plate(b, [(-.06, .04), (-.074, .058), (-.066, .064), (-.056, .05)], .008, 'paint', '6a6d70', .001); block(b, (-.002, .067, .138), (.002, .075, .147), 'paint', GD, .0005); [block(b, (s * .006 - .003, .067, -.05), (s * .006 + .003, .074, -.042), 'paint', GD, .0005) for s in (1, -1)]; W(b, 'pistol', gun=1, muzzle=.16)
    b = B(); [turn(b, [(.0145, 0), (.0135, .1), (.0122, .4), (.0132, .455), (.0132, .462), (.0098, .463), (.0095, .44)], (s * .0132, .05, .06), (0, 0, 1), 'paint', '474b50', 12) for s in (1, -1)]; block(b, (-.003, .061, .06), (.003, .066, .515), 'paint', GM, .001); turn(b, [(.003, 0), (.003, .004), (.001, .006)], (0, .066, .508), (0, 1, 0), 'paint', 'd0b060', 7)
    plate(b, [(-.075, .02), (-.07, .055), (-.03, .068), (.066, .066), (.066, .016), (.02, .004), (-.05, .002)], .044, 'paint', '65686c', .006, 2); [plate(b, [(-.04, .058), (-.066, .086), (-.056, .09), (-.026, .064)], .006, 'paint', '5a5c60', .001, x=s * .013) for s in (1, -1)]; plate(b, [(.068, .034), (.068, .012), (.2, .006), (.33, .02), (.34, .034)], .046, 'planks', WAL, .009, 2, axis=(0, 0, 1)); [plate(b, [(.13 + i * .02, .009), (.135 + i * .02, .009), (.135 + i * .02, .03), (.13 + i * .02, .03)], .048, 'plain', '4a3020', 0) for i in range(6)]
    plate(b, [(-.07, .05), (-.1, .045), (-.13, .02), (-.165, -.05), (-.185, -.115), (-.16, -.135), (-.125, -.12), (-.105, -.06), (-.075, -.012), (-.05, .002)], .036, 'planks', WAL, .012, 3, axis=(0, .8, .6)); trig(b, -.005, .004, .03); wrap2(b); W(b, 'shotgun', gun=1, two=.22, muzzle=.54)
    b = B(); plate(b, [(-.41, .046), (-.415, -.052), (-.4, -.06), (-.24, -.018), (-.15, -.012), (-.115, -.045), (-.09, -.05), (-.075, -.03), (-.06, .008), (.1, .014), (.3, .022), (.42, .036), (.425, .05), (.3, .056), (-.02, .058), (-.1, .05), (-.16, .034), (-.22, .036)], .038, 'planks', WAL, .011, 3, axis=(0, 0, 1)); plate(b, [(-.418, .048), (-.424, -.052), (-.41, -.058), (-.404, .05)], .036, 'plain', '2a2522', .004)
    plate(b, [(-.1, .048), (-.1, .066), (-.08, .078), (.1, .078), (.12, .07), (.12, .048)], .03, 'paint', '4b4f54', .005, 2); turn(b, [(.0135, 0), (.0135, .07), (.0105, .11), (.009, .46), (.0098, .465), (.0098, .5), (.006, .501), (.0055, .49)], (0, .062, .12), (0, 0, 1), 'paint', '43474c', 12); tube(b, [(.012, .066, -.07), (.036, .058, -.075), (.052, .036, -.08)], [.005, .0045, .0045], 7, 'paint', 'a8abad', 0, 1); turn(b, [(.004, -.008), (.0085, -.003), (.0085, .004), (.004, .008)], (.056, .031, -.081), (.6, -.7, 0), 'paint', 'b8bbbd', 9)
    plate(b, [(.0, .012), (.07, .014), (.078, -.05), (.012, -.056)], .022, 'paint', GD, .003); trig(b, -.045, .01, .027); [turn(b, [(.0165, 0), (.0165, .012)], (0, .1, z), (0, 0, 1), 'paint', GD, 10) for z in (-.045, .055)]; turn(b, [(.017, 0), (.0195, .003), (.0195, .05), (.013, .075), (.013, .16), (.0215, .19), (.0225, .235), (.0195, .236), (.0185, .22)], (0, .104, -.11), (0, 0, 1), 'paint', '1d1f22', 14); turn(b, [(.0175, 0), (.0175, .001)], (0, .104, .118), (0, 0, 1), GLASS, '3a5a68', 12); turn(b, [(.007, 0), (.007, .014)], (0, .116, .008), (0, 1, 0), 'paint', GD, 8); block(b, (-.004, .078, -.045), (.004, .092, -.033), 'paint', GD, .001); block(b, (-.004, .078, .055), (.004, .092, .067), 'paint', GD, .001); block(b, (-.0015, .07, .6), (.0015, .086, .612), 'paint', GD, .0005); W(b, 'rifle', gun=1, two=.3, muzzle=.62)
    b = B(); plate(b, [(-.33, .035), (-.335, -.05), (-.31, -.06), (-.2, -.01), (-.13, -.012), (-.115, -.08), (-.085, -.082), (-.07, -.01), (.1, 0), (.3, .012), (.34, .02), (.34, .045), (-.05, .05), (-.2, .044)], .036, 'planks', '7e5a3a', .008, 2, axis=(0, 0, 1)); block(b, (-.02, .046, -.04), (.02, .06, .03), 'paint', GM, .004)
    for s in (1, -1): plate(b, [(.285, 0), (.33, .0), (.33, 0.012), (.285, .012)], .03, 'rust', '7a7c7e', .002) if s > 0 else None; tube(b, [(0, .036, .31), (s * .09, .036, .315), (s * .2, .037, .285), (s * .29, .04, .205), (s * .325, .042, .15)], [.014, .013, .011, .008, .006], 8, 'rust', '6c6e70', .02, 3, flat=.6); tube(b, [(s * .322, .043, .155), (0, .054, -.025)], [.0022, .0022], 4, 'fabric', 'd8d0c0', 0, 1)
    tube(b, [(0, .062, -.02), (0, .062, .36)], [.005, .005], 6, 'planks', 'd0b080', 0, 1); turn(b, [(.009, 0), (.005, .02), (.0005, .05)], (0, .062, .35), (0, 0, 1), 'paint', 'b9bdc0', 6); [plate(b, [(-.015, .064), (.05, .064), (.03, .084), (-.015, .084)], .0015, 'fabric', 'b8402c', 0)]; tube(b, [(0, .02, .345), (.045, -.01, .4), (0, -.02, .425), (-.045, -.01, .4), (0, .02, .345)], [.006] * 5, 6, 'rust', '7a7c7e', 0, 1); trig(b, -.03, 0, .028); b.meta = {}; W(b, 'crossbow', gun=1, two=.2, muzzle=.36)
def wrap2(b): rope(b, (0, -.075, -.143), (0, .8, .5), .024, .035, 4, .006, '3a322c')

# ================= ПОСТРОЙКИ =================
LOGC = ['d8c2a6', 'c8b094', 'e6d2b8']
def pole(b, p0, p1, r0, r1=None, seed=0, seg=8, n=3, col=None, cap=None, bend=.05, layer='bark'):
    p0, p1 = V3(*p0), V3(*p1); q = random.Random(seed + 5); r1 = r1 or r0 * .88; h = np.linalg.norm(p1 - p0) * bend * .3
    tube(b, [p0 + (p1 - p0) * i / n + (V3(q.uniform(-h, h), 0, q.uniform(-h, h)) if 0 < i < n else 0) for i in range(n + 1)], [r0 + (r1 - r0) * i / n for i in range(n + 1)], seg, layer, col or LOGC[seed % 3], .07, seed, cap=(n,) if cap is None else cap)
def c_wall(l=1):
    b = B(); q = random.Random(l); n = 12
    for i in range(n):
        x = -1.38 + i * .251; h = 2.08 + q.uniform(-.13, .16); r = q.uniform(.118, .136); z = q.uniform(-.03, .03); c = q.choice(LOGC); tube(b, [(x, -.1, z), (x, h, z + q.uniform(-.02, .02))], [r * 1.05, r * .95], 8, 'bark', c, .09, i + l * 20); tube(b, [(x, h, z), (x + q.uniform(-.02, .02), h + .36, z)], [r * .93, .008], 8, 'planks', 'd2ac7c', .06, i)
    for y in (.55, 1.62): pole(b, (-1.56, y, -.165), (1.56, y + .03, -.165), .062, seed=int(y * 9), cap=(0, 3)); [rope(b, (-1.38 + i * .251 * 3 + .12, y + .01, -.12), (1, 0, 0), .11, .06, 3, .011) for i in (0, 2)] if l == 1 else None
    if l > 1: [(block(b, (-1.52, y, .118), (1.52, y + .13, .145), 'rust', '7d7a76', .006, seg=1), nails(b, [(-1.38 + i * .251, y + .065, .143) for i in range(n)], (0, 0, 1), .02)) for y in (.42, 1.55)]
    if l > 2:
        [plate(b, [(-.5, .72 + .0), (.48, .7), (.5, 1.42), (-.46, 1.46)], .02, 'rust', c, .004) if 0 else block(b, (x - .47, .7, .125 + d), (x + .46, 1.45 + d, .145 + d), 'corrug', c, .003) for x, c, d in ((-.98, '8a8680', 0), (.02, '7a6a5c', .02), (1.0, '908c86', .005))]
        for i in range(9): x = -1.4 + i * .35; turn(b, [(.02, 0), (.017, .12), (.001, .36)], (x, 1.62, .13), (q.uniform(-.2, .2), .28, 1), 'rust', '8d8a86', 6)
    done(b, 'wall' + (str(l) if l > 1 else ''), box=[3, .35])
def c_wall2(): c_wall(2)
def c_wall3(): c_wall(3)
def c_gate(l=1):
    b = B(); q = random.Random(4 + l); [pole(b, (s * 1.5, -.1, 0), (s * 1.5, 2.72, 0), .165, .15, 3 + s, 11) for s in (1, -1)]; beam(b, (-1.72, 2.52, 0), (1.72, 2.55, 0), .19, .17, WOODD, seed=2); [beam(b, (s * 1.45, 2.05, 0), (s * 1.0, 2.46, 0), .09, .09, WOODD, seed=8 + s) for s in (1, -1)]
    for s in (1, -1):
        with b.at(s * 1.35, 0, 0, s * 75):
            for i in range(5): x = -s * (i * .26 + .125); beam(b, (x, .1 + q.uniform(-.02, .02), 0), (x, 2.12 + q.uniform(-.05, .05), 0), .05, .245, q.choice([WOOD, '9a7c5a', 'b5966f']), seed=i + 10 * l + s, up=(1, 0, 0))
            [beam(b, (0, y, .05), (-s * 1.3, y, .05), .12, .04, WOODD, seed=int(y * 7)) for y in (.42, 1.72)]; beam(b, (-s * .05, .5, .055), (-s * 1.25, 1.66, .055), .11, .035, WOODD, seed=5, up=(0, 0, 1))
            for y in (.42, 1.72): block(b, (min(0, -s * .6), y - .035, .07), (max(0, -s * .6), y + .035, .082), 'rust', '4c4a48', .003); nails(b, [(-s * x, y, .08) for x in (.1, .3, .5)], (0, 0, 1), .014)
            if l > 1: block(b, (min(-s * .04, -s * 1.28), .75, .03), (max(-s * .04, -s * 1.28), 1.4, .045), 'rust', '86827c', .004); nails(b, [(-s * (.12 + i * .21), y, .044) for i in range(6) for y in (.8, 1.35)], (0, 0, 1), .016)
            if l > 2: [turn(b, [(.022, 0), (.018, .1), (.001, .3)], (-s * (.15 + i * .33), y, .04), (0, .15, 1), 'rust', '8d8a86', 6) for i in range(4) for y in (.9, 1.25)]
    if l > 2: [turn(b, [(.02, 0), (.001, .3)], (-1.5 + i * .25, 2.62, 0), (0, 1, 0), 'rust', '8d8a86', 6) for i in range(13)]
    done(b, 'gate' + (str(l) if l > 1 else ''), gate=1)
def c_gate2(): c_gate(2)
def c_gate3(): c_gate(3)
def c_tower(l=1):
    b = B(); S = [(1, 1), (1, -1), (-1, -1), (-1, 1)]; q = random.Random(l * 3); P = lambda k, y: V3(k[0] * (1.4 - .1 * y), y, k[1] * (1.4 - .1 * y))
    for i, k in enumerate(S):
        if l < 3: pole(b, P(k, -.15), P(k, 4.05), .13, .105, i + l * 5, 9, 4); stone(b, .22, 70 + i, .5, keep=.12, at=(k[0] * 1.42, 0, k[1] * 1.42), moss=0)
        else: beam(b, P(k, -.1), P(k, 4.05), .17, .17, '6f7276', 'rust', i, 1, 0, .08); block(b, (k[0] * 1.4 - .24, 0, k[1] * 1.4 - .24), (k[0] * 1.4 + .24, .16, k[1] * 1.4 + .24), 'concrete', 'aaa69c', .02)
        m = S[(i + 1) % 4]
        for a, z in ((.35, 2.05), (2.15, 3.9)): (beam(b, P(k, a), P(m, z), .055, .1, WOODD, seed=i * 3) if l < 3 else beam(b, P(k, a), P(m, z), .05, .05, '5d6064', 'rust', i, 1, 0, .05)); (beam(b, P(m, a), P(k, z), .055, .1, WOODD, seed=i * 3 + 1) if l < 3 else beam(b, P(m, a), P(k, z), .05, .05, '5d6064', 'rust', i, 1, 0, .05)) if l > 1 else None
        beam(b, P(k, 2.1), P(m, 2.1), .09, .11, WOODD if l < 3 else '5d6064', 'planks' if l < 3 else 'rust', seed=i + 40)
    [beam(b, (-1.5, 3.98, z), (1.5, 3.98, z), .12, .14, WOODD, seed=20 + int(z * 3)) for z in (-.95, 0, .95)]
    for i in range(11): x = -1.4 + i * .28; beam(b, (x, 4.09, -1.45 + q.uniform(-.03, .03)), (x, 4.09, 1.45 + q.uniform(-.04, .04)), .265, .05, q.choice([WOOD, '9c7f5c', 'b79a74']), seed=i, seg=1)
    for sx, sz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        for j, y in enumerate((4.36, 4.62, 4.88)[:3]):
            if l == 1 and j == 2 or l == 3: continue
            o = q.uniform(-.06, .06); A, Z = ((-1.45 + o, y, sz * 1.42), (1.45 + o, y + q.uniform(-.03, .03), sz * 1.42)) if sz else ((sx * 1.42, y, -1.45 + o), (sx * 1.42, y + q.uniform(-.03, .03), 1.45 + o)); beam(b, A, Z, .045, .2 if l == 2 else .15, q.choice([WOOD, '9c7f5c', 'b79a74']), seed=int(y * 10) + sx + 3 * sz)
        if l == 3:
            c = q.choice(['7f8286', '8a8278', '777b80']); [block(b, *(((-1.45 + t * .74, 4.14, sz * 1.44 - .015), (-1.45 + t * .74 + .72, 5.05 + q.uniform(-.04, .04), sz * 1.44 + .015)) if sz else ((sx * 1.44 - .015, 4.14, -1.45 + t * .74), (sx * 1.44 + .015, 5.05 + q.uniform(-.04, .04), -1.45 + t * .74 + .72))), 'corrug', c, .004) for t in range(4)]
        elif l == 1: beam(b, *(((-1.45, 4.98, sz * 1.42), (1.45, 5.0, sz * 1.42)) if sz else ((sx * 1.42, 4.98, -1.45), (sx * 1.42, 5.0, 1.45))), .07, .08, WOODD, seed=33 + sx)
    [pole(b, (x * 1.36, 4.1, z * 1.36), (x * 1.36, 6.08, z * 1.36), .062, .055, 50 + x + z, 7, 2) for x, z in S]
    for s in (1, -1):
        for i in range(5):                                    # листы кровли внахлёст
            x = -1.62 + i * .66; r = [V3(x + u * .7, 6.04 + v * .82 + (i % 2) * .012 + q.uniform(-.008, .008), s * 1.72 * (1 - v)) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]; c = q.choice(['a39a90', '8f7f72', 'b0a79c', '94694e']); put(b, mk(r + [p + V3(0, .02, 0) for p in r], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]), 'corrug', c, angle=20, wear=.1)
        [beam(b, (x, 6.02, s * 1.5), (x, 6.76, 0), .06, .08, WOODD, seed=int(x) + 60, seg=1) for x in (-1.36, 0, 1.36)]
    beam(b, (-1.66, 6.87, 0), (1.72, 6.87, 0), .16, .05, '7a6f66', 'rust', 5); [beam(b, (x, .02, 1.82), (x, 4.7, 1.36), .055, .075, WOODD, seed=int(x * 9)) for x in (-.27, .27)]; [beam(b, (-.33, y, 1.83 - y * .098), (.33, y + q.uniform(-.02, .02), 1.83 - y * .098), .05, .05, WOOD, seed=int(y * 10), seg=1) for y in np.arange(.38, 4.1, .37)]
    if l > 1:
        for i in range(6): a = -1.05 + i * .42; sack(b, (a, 4.2 + (i % 2) * .0, -1.18), .3, seed=i, ry=q.uniform(-8, 8)); sack(b, (a + .2, 4.36, -1.18), .3, seed=i + 9, ry=q.uniform(-8, 8)) if i < 5 else None
    with b.at(1.05, 5.15, 1.34, 0): b.cyl((0, 0, 0), (0, 0, .17), .085, .11, 12, 'paint', '35383c'); b.cyl((0, 0, .168), (0, 0, .172), .095, seg=12, layer=LAMP, col='fff0c8')
    done(b, 'tower' + (str(l) if l > 1 else ''), box=[2.6, 2.6], light=[1, 5, 2.4])
def c_tower2(): c_tower(2)
def c_tower3(): c_tower(3)
def sack(b, p, w=.4, h=.17, d=.26, col='a8966e', seed=0, ry=0):
    with b.at(p[0], p[1], p[2], ry):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1)
        for v in bm.verts: c = v.co; k = 1 + .09 * nz.noise(c * 2 + Vector((seed, 0, 0))); v.co = Vector((math.copysign(abs(c.x) ** .55, c.x) * w * .55 * k, math.copysign(abs(c.y) ** .7, c.y) * h * .5 * k, math.copysign(abs(c.z) ** .62, c.z) * d * .52 * k))
        me = bpy.data.meshes.new('s'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('s', me); bpy.context.collection.objects.link(o); put(b, o, 'fabric', col, 80, .2, .4, .12, seed=seed)
def crate(b, p, w, h, d, ry=0, seed=0, col='b0926a', iron=0):
    with b.at(p[0], p[1], p[2], ry):
        q = random.Random(seed); n = max(2, round(h / .19)); block(b, (-w / 2 + .03, .02, -d / 2 + .03), (w / 2 - .03, h - .03, d / 2 - .03), 'planks', '4e3f30', 0)
        for i in range(n):
            y = h * (i + .5) / n; k = h / n * .93
            for z in (-1, 1): beam(b, (-w / 2, y, z * d / 2), (w / 2, y, z * d / 2), .028, k, q.choice([col, 'a08460', 'bd9f76']), seed=seed + i * 7 + z, seg=1); beam(b, (z * w / 2, y, -d / 2 + .02), (z * w / 2, y, d / 2 - .02), .028, k, q.choice([col, 'a08460']), seed=seed + i * 5 + z, seg=1)
        for x in (-1, 1):
            for z in (-1, 1): beam(b, (x * (w / 2 - .05), .01, z * (d / 2 + .02)), (x * (w / 2 - .05), h, z * (d / 2 + .02)), .025, .09, WOODD, seed=seed + x + z, seg=1, up=(1, 0, 0)); nails(b, [(x * (w / 2 - .05), y, z * (d / 2 + .032)) for y in (.08, h - .08)], (0, 0, z), .012)
        for i in range(max(3, round(d / .2))): m = max(3, round(d / .2)); beam(b, (-w / 2 - .02, h, -d / 2 + d * (i + .5) / m), (w / 2 + .02, h, -d / 2 + d * (i + .5) / m), d / m * .94, .03, q.choice([col, 'bd9f76', 'a08460']), seed=seed + i, seg=1, up=(0, 1, 0))
def drum(b, p, r=.29, h=.86, col='4a6a72', seed=0, ry=0):
    with b.at(p[0], p[1], p[2], ry): turn(b, [(r * .96, 0), (r, .02), (r, h * .3), (r * 1.045, h * .325), (r, h * .35), (r, h * .64), (r * 1.045, h * .665), (r, h * .69), (r, h - .02), (r * .97, h), (r * .93, h - .015)], (0, 0, 0), (0, 1, 0), 'rust', col, 18, dirt=.5, ground=.3, var=.3, seed=seed); turn(b, [(.035, 0), (.035, .02), (.02, .025)], (r * .5, h - .016, 0), (0, 1, 0), 'rust', '6a6c6e', 8)
def c_storage():
    b = B(); crate(b, (-.55, 0, 0), .92, .78, .86, 3, 1); crate(b, (-.62, .8, -.04), .68, .56, .62, -11, 2, 'a5865c'); crate(b, (.52, 0, -.08), .8, .62, .74, -6, 3, 'b99a70'); sack(b, (.42, .72, -.05), .52, .24, .36, 'b5a27a', 4, 20); sack(b, (.66, .9, -.12), .46, .22, .32, 'a2906a', 5, -25); drum(b, (1.18, 0, .2), .25, .74, '5d6a4a', 2); rope(b, (.13, .65, .4), (0, 0, 1), .11, .05, 4, .014); done(b, 'storage', box=[2.2, 1])
def c_barricade():
    b = B(); q = random.Random(3)
    for x, t in ((-.95, 0), (0, 1), (.95, 2)):
        for s in (1, -1): pole(b, (x + s * .06, -.12, s * .52), (x - s * .04, 1.12, -s * .42), .062, .05, 4 + t * 2 + s, 8, 2, cap=()); tube(b, [(x - s * .04, 1.1, -s * .405), (x - s * .07, 1.36, -s * .6)], [.05, .003], 8, 'planks', 'd2ac7c', .04, 3)
        rope(b, (x, .56, 0), (1, 0, 0), .1, .09, 4, .013)
    pole(b, (-1.32, .57, 0), (1.34, .55, .02), .07, .058, 5, 9, 4, cap=(0, 4)); [beam(b, (-1.2 + i * .05, y, .3 - i * .02), (1.15, y + d, .24), .035, .17, c, seed=i + 5) for i, (y, d, c) in enumerate(((.24, .06, '9c7f5c'), (.78, -.08, 'b79a74')))]; W_ = [(-1.3 + i * .11, .92 + .05 * sin(i * 1.1), .1 + .06 * cos(i * 1.7)) for i in range(25)]; tube(b, W_, [.006] * 25, 4, 'rust', '8a8480', 0, 1); [tube(b, [V3(*W_[i]) + V3(.03 * s, .035, .02 * s), V3(*W_[i]) - V3(.03 * s, .035, .02 * s)], [.004, .004], 3, 'rust', '9a9490', 0, 1) for i in range(1, 24, 2) for s in (1, -1)]
    done(b, 'barricade', box=[2.4, .8])
def c_tent():
    b = B(); n, m = 12, 7
    for s in (1, -1):
        V = []
        for i in range(n + 1):
            for j in range(m + 1): u = i / n; v = j / m; sag = .1 * sin(pi * u) * (.35 + v * .65) + .07 * sin(pi * v); w = .014 * sin(u * 26 + v * 5); V.append((s * (1.32 * (1 - v) + .02 - sag * .5 + w), .02 + 1.62 * v - sag * .55 + (.05 * abs(sin(u * pi * 4)) * (v == 0)), -1.4 + 2.8 * u))
        fs = [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]; o = mk(V, fs); mo = o.modifiers.new('t', 'SOLIDIFY'); mo.thickness = .018; put(b, o, 'fabric', '77804f' if s > 0 else '6d764a', 70, .1, .5, .22, ground=.4, seed=s)
    for s in (1, -1): V = [(s * 1.28, .02, -1.38), (0, .02, -1.38), (0, 1.55, -1.36), (s * .62, .85, -1.42)]; o = mk(V, [(0, 1, 2, 3)]); mo = o.modifiers.new('t', 'SOLIDIFY'); mo.thickness = .014; put(b, o, 'fabric', '667047', 60, ground=.4)
    for s in (1, -1):                                          # откинутый полог, подвязан
        V = [(s * 1.27, .02, 1.4), (s * .98, .03, 1.5), (s * .62, .78, 1.47), (s * .3, 1.22, 1.42), (0, 1.6, 1.4), (s * .72, .82, 1.4)]; o = mk(V, [(0, 1, 2, 5), (5, 2, 3, 4)]); mo = o.modifiers.new('t', 'SOLIDIFY'); mo.thickness = .02; mo = o.modifiers.new('s', 'SUBSURF'); mo.levels = mo.render_levels = 1; put(b, o, 'fabric', '7f8856', 60)
    pole(b, (0, 0, 1.42), (0, 1.74, 1.42), .026, .022, 2, 7, 2); pole(b, (0, 0, -1.42), (0, 1.74, -1.42), .026, .022, 3, 7, 2); tube(b, [(0, 1.66, -1.9), (0, 1.66, 1.9)], [.009, .009], 5, 'fabric', 'c8b88c', 0, 1)
    for z in (-1, 1): tube(b, [(0, 1.66, z * 1.45), (0, .03, z * 2.05)], [.007, .007], 4, 'fabric', 'c8b88c', 0, 1); [(tube(b, [(s * .72, .78, z * .7), (s * 1.72, .03, z * .85)], [.006, .006], 4, 'fabric', 'c8b88c', 0, 1), pole(b, (s * 1.7, -.08, z * .85), (s * 1.78, .16, z * .86), .022, .02, 6, 6, 1)) for s in (1, -1)]
    for x, c, c2 in ((-.56, '8a5a42', 'b8a890'), (.56, '4f6078', 'a89c88')): block(b, (x - .36, .03, -1.15), (x + .36, .13, .85), 'fabric', '8a8468', .04, 2); block(b, (x - .38, .1, -.45), (x + .38, .2, .9), 'fabric', c, .05, 2, var=.2); sack(b, (x, .2, -.9), .48, .15, .3, c2, 3)
    done(b, 'tent', box=[2.4, 2.8])
def c_fire():
    b = B(); q = random.Random(2)
    for i in range(10): a = i * .628 + q.uniform(-.08, .08); r = q.uniform(.12, .17); stone(b, r, 20 + i, .8, q.uniform(.9, 1.2), 1, 10, .13, (cos(a) * .53, .03, sin(a) * .53), q.choice(['8a867c', '77736a', '99948a']), 0)
    b.cyl((0, .005, 0), (0, .035, 0), .43, .36, 16, col='1f1a17'); b.cyl((0, .03, 0), (0, .075, 0), .23, .1, 12, LAMP, 'ff7a28')
    for i in range(6): a = i * 1.047 + q.uniform(-.1, .1); tube(b, [(cos(a) * .44, .05, sin(a) * .44), (cos(a + .1) * .22, .27, sin(a + .1) * .22), (cos(a + .2) * .03, .47, sin(a + .2) * .03)], [.06, .055, .04], 8, 'bark', '94785f', .12, i, cap=(0,), col2='2a2320')
    done(b, 'fire', r=.6, light=[0, .9, 0], fire=1)
def c_generator():
    b = B(); [tube(b, [(-.72, .06, z), (.72, .06, z), (.74, .2, z), (.74, .86, z), (.68, .98, z), (-.68, .98, z), (-.74, .86, z), (-.74, .2, z), (-.72, .06, z)], [.022] * 9, 8, 'paint', '2d3034', 0, 1) for z in (-.4, .4)]; [tube(b, [(x, y, -.4), (x, y, .4)], [.018, .018], 7, 'paint', '2d3034', 0, 1) for x, y in ((-.74, .3), (.74, .3), (-.68, .98), (.68, .98), (-.3, .06), (.3, .06))]
    block(b, (-.62, .68, -.32), (.34, .93, .32), 'paint', 'c4501f', .06, 3, var=.12); turn(b, [(.05, 0), (.055, .02), (.05, .04)], (-.1, .925, 0), (0, 1, 0), 'paint', '26282b', 12); turn(b, [(.24, 0), (.26, .03), (.26, .42), (.22, .47), (.1, .5)], (.08, .4, 0), (1, 0, 0), 'paint', '6a6e72', 18); [turn(b, [(.268, 0), (.268, .012)], (.16 + i * .05, .4, 0), (1, 0, 0), 'paint', '4c4f53', 18) for i in range(6)]
    block(b, (-.5, .16, -.24), (.08, .62, .24), 'paint', '777b80', .03, 2); [block(b, (-.44 + i * .05, .3, -.262), (-.42 + i * .05, .6, .262), 'paint', '595d61', .002) for i in range(9)]; turn(b, [(.17, 0), (.18, .02), (.18, .07), (.06, .1)], (-.52, .4, 0), (-1, 0, 0), 'paint', 'd8a020', 16); turn(b, [(.07, 0), (.09, .03), (.09, .22), (.07, .25)], (.42, .74, -.18), (0, 0, 1), 'rust', '8a7a6c', 12); tube(b, [(.42, .74, -.18), (.42, .82, -.34), (.42, 1.22, -.36), (.42, 1.34, -.46)], [.03, .03, .03, .034], 9, 'rust', '7a6a5e', .02, 2)
    block(b, (.14, .66, .27), (.6, .95, .36), 'paint', '2b2e32', .012); [turn(b, [(.034, 0), (.034, .016), (.02, .018)], (x, .76, .355), (0, 0, 1), 'paint', '8a8c90', 10) for x in (.24, .36)]; block(b, (.46, .72, .355), (.54, .8, .368), 'plain', 'b8241c', .004); turn(b, [(.04, 0), (.04, .008)], (.3, .87, .356), (0, 0, 1), 'plain', 'e4e0d0', 12); tube(b, [(.24, .76, .38), (.28, .4, .5), (.5, .06, .52), (.72, .03, .4)], [.012] * 4, 6, 'plain', 'c86a1a', 0, 1)
    done(b, 'generator', box=[1.5, .9])
def c_workbench():
    b = B(); [beam(b, (-1.02, .86, z), (1.02, .86, z), .235, .07, c, seed=i + 3) for i, (z, c) in enumerate(((-.24, 'a98662'), (0, '9c7a56'), (.24, 'b08d68')))]; [beam(b, (x, -.02, z), (x * .98, .83, z), .095, .095, WOODD, seed=int(x * 5 + z * 9)) for x in (-.9, .9) for z in (-.27, .27)]; [beam(b, (x, .7, -.3), (x, .7, .3), .06, .1, WOODD, seed=3) for x in (-.9, .9)]; [beam(b, (-.95, .3, z), (.95, .3, z), .22, .035, WOOD, seed=int(z * 10)) for z in (-.17, .1)]; beam(b, (-.92, .28, .3), (.92, .28, .3), .05, .09, WOODD, seed=9)
    [beam(b, (-1.0, 1.02 + i * .19, -.34), (1.0, 1.02 + i * .19, -.34), .03, .18, ('8f6f4e', '9a7a56', '856647', '94744f')[i], seed=30 + i) for i in range(4)]; [beam(b, (x, .85, -.37), (x, 1.74, -.37), .05, .08, WOODD, seed=2) for x in (-.8, .8)]
    block(b, (.52, .9, .02), (.72, .95, .3), 'paint', '3f5a72', .012, 2); plate(b, [(.02, .95), (.3, .95), (.3, 1.03), (.2, 1.09), (.17, 1.06), (.15, 1.06), (.12, 1.09), (.02, 1.03)], .15, 'paint', '4a6a86', .008, 2, x=.62); block(b, (.535, 1.06, .1), (.705, 1.1, .155), 'rust', '9a9c9e', .004); block(b, (.535, 1.06, .175), (.705, 1.1, .225), 'rust', '9a9c9e', .004); turn(b, [(.012, 0), (.012, .14)], (.62, 1.0, .29), (0, 0, 1), 'rust', '9a9c9e', 8); tube(b, [(.53, 1.0, .41), (.71, 1.0, .41)], [.008, .008], 6, 'rust', 'b0b2b4', 0, 1)
    with b.at(-.45, .925, .08, 24, 1, 0, 90): haft(b, -.16, .16, .014, 'c09a68'); block(b, (-.018, .14, -.055), (.018, .175, .06), 'rust', '5c5e62', .005)
    with b.at(-.05, 1.28, -.315, 0, 1, 0, 78): plate(b, [(-.004, -.3), (.0, .12), (.004, .12), (.004, -.3)], .16, 'rust', 'a8abad', .001); b.M = b.M
    for x, ln in ((-.78, .22), (-.66, .26), (-.54, .2), (.42, .24), (.54, .2)): turn(b, [(.011, 0), (.012, ln * .4), (.005, ln * .42), (.005, ln * .9), (.012, ln)], (x, 1.5, -.31), (0, -1, 0), 'rust', '8c8f92', 7); bolt(b, (x, 1.52, -.325), (0, 0, 1), .008)
    crate(b, (-.5, .32, -.02), .5, .24, .36, 4, 8); drum(b, (.3, .32, 0), .11, .26, '8a3a24', 3); [bolt(b, (.05 + i * .07, .9, .2 - (i % 3) * .06), (0, 1, 0), .014) for i in range(5)]; done(b, 'workbench', box=[2, .75])
def bed_(b, x0, x1, z, w, seed, l):
    q = random.Random(seed)
    if l > 1: [beam(b, (x0, .12, z + s * w / 2), (x1, .12, z + s * w / 2), .045, .24, q.choice([WOOD, '9c7f5c']), seed=seed + s) for s in (1, -1)]; [beam(b, (x, .12, z - w / 2), (x, .12, z + w / 2), .045, .24, WOODD, seed=seed) for x in (x0, x1)]
    n = 14; V = []; h = .2 if l > 1 else .13
    for i in range(n + 1):
        for j, (dz, y) in enumerate(((-.5, .0), (-.36, .75), (-.12, 1.), (.12, 1.), (.36, .75), (.5, 0))): V.append((x0 + (x1 - x0) * i / n, (y * h if 0 < i < n else 0) + (.03 * q.uniform(-1, 1) if y else 0) + (.08 if l > 1 else -.01), z + dz * w * .96 + q.uniform(-.015, .015)))
    N = [norm((0, 1, (-1.1, -.8, -.25, .25, .8, 1.1)[k % 6])) for k in range(len(V))]; q2 = random.Random(seed + 9)
    for i in range(n):                                          # каждая плашка своим тоном, лицом вверх
        for j in range(5): k = [i * 6 + j, i * 6 + 1 + j, i * 6 + 7 + j, i * 6 + 6 + j]; b.add([V[m] for m in k], [N[m] for m in k], [(V[m][0], V[m][2]) for m in k], [(0, 1, 2, 3)], 'forest', q2.choice(['8d7058', '846851', '96785e']))
def leafy(b, p, h, cell, k=1., w=None, n=2, a0=0.):
    from props import leaf
    for i in range(n): a = a0 + i * pi / n; d = V3(cos(a), 0, sin(a)) * (w or h) * .5; leaf(b, V3(*p) - d, d * 2, (0, h, 0), cell, (k, k * 1.04, k * .92), V3(0, .9, .4)) ; leaf(b, V3(*p) + d, -d * 2, (0, h, 0), cell, (k * .9, k * .95, k * .82), V3(0, .9, .4))
def c_farm(l=1):
    b = B(); q = random.Random(7 + l)
    for k, z in enumerate((-1.22, 0, 1.22)): bed_(b, -1.85, 1.85, z, .8, k + 3, l)
    y = .27 if l > 1 else .12
    for i in range(10): x = -1.62 + i * .36 + q.uniform(-.04, .04); leafy(b, (x, y - .02, -1.22 + q.uniform(-.08, .08)), q.uniform(.36, .5), 2, q.uniform(.85, 1.1), a0=q.random())
    for i in range(7):                                         # капуста: листья кочана вокруг шара
        x = -1.55 + i * .52; z = q.uniform(-.06, .06); r = q.uniform(.12, .155)
        with b.at(x, y + r * .7, z, q.uniform(0, 90)):
            b.lathe([(0, -r), (r * .8, -r * .5), (r, 0), (r * .78, r * .62), (0, r * .9)], 'plain', '9cb46a', 10)
            for j in range(7): a = j * .9; u = V3(cos(a), 0, sin(a)); s = V3(-sin(a), 0, cos(a)) * r * .75; V = [u * r * .55 - s * .6 + V3(0, -r * .75, 0), u * r * .55 + s * .6 + V3(0, -r * .75, 0), u * r * 1.45 + s + V3(0, -r * .1, 0), u * r * 1.75 + V3(0, r * .25, 0), u * r * 1.45 - s + V3(0, -r * .1, 0)]; m = norm(u * .4 + V3(0, 1, 0)); b.add(V, [m] * 5, [(0, 0)] * 5, [(0, 1, 2, 3, 4)], 'plain', '6f8f4a'); b.add(V, [-m] * 5, [(0, 0)] * 5, [(4, 3, 2, 1, 0)], 'plain', '55753a')
    for i in range(6): x = -1.55 + i * .62; pole(b, (x, y - .05, 1.22), (x + .02, y + 1.0, 1.22), .014, .011, i, 5, 1, 'b89a70'); leafy(b, (x, y + .02, 1.22), .92, 2, q.uniform(.85, 1.05), .5, 2, q.random()); [ball(b, (x + .13 * cos(a), y + h, 1.22 + .13 * sin(a)), .042, c) for a, h, c in ((.4, .3, 'c8321f'), (2.3, .5, 'd2502a'), (4.1, .42, 'c8321f'), (5.4, .68, '9aa040'))]
    if l > 1: pole(b, (1.72, 0, -.6), (1.72, 1.55, -.6), .035, .03, 3, 7, 2); pole(b, (1.36, 1.2, -.6), (2.02, 1.24, -.6), .025, .025, 4, 6, 1); sack(b, (1.7, .98, -.6), .4, .55, .2, '7a5a48', 3); sack(b, (1.7, 1.42, -.6), .23, .26, .22, 'c2ae80', 5); turn(b, [(.24, 0), (.23, .015), (.11, .03), (.1, .14), (.02, .16)], (1.7, 1.5, -.6), (0, 1, 0), 'fabric', 'b8965a', 12)
    if l > 2: drum(b, (-1.72, 0, .61), .22, .62, '3f6478', 2); [(tube(b, [(-1.6, .5, .61), (-1.4, .42, z * .6), (-1.3, .36, z), (1.7, .33, z)], [.014] * 4, 6, 'plain', '2a2c2e', 0, 1)) for z in (-1.22, 0, 1.22)]
    done(b, 'farm' + (str(l) if l > 1 else ''), box=[3.8, 3.4])
def ball(b, p, r, col, seg=8):
    with b.at(*p): b.lathe([(0, -r), (r * .75, -r * .65), (r, 0), (r * .75, r * .65), (0, r)], 'paint', col, seg)
def c_farm2(): c_farm(2)
def c_farm3(): c_farm(3)
def c_flag():
    b = B(); pole(b, (0, -.1, 0), (0, 3.7, 0), .062, .04, 4, 9, 4); V = [(.04 + .13 * i, 3.52 - .95 * j / 4 - .05 * (i / 11) ** 2 * (1 + j * .2), .09 * sin(i * .75 + j * .35) * (i / 11) ** .6) for i in range(12) for j in range(5)]; V[-3] = (1.3, V[-3][1], .02); o = mk(V, [(i * 5 + j, i * 5 + 5 + j, i * 5 + 6 + j, i * 5 + 1 + j) for i in range(11) for j in range(4)]); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .012; put(b, o, 'fabric', 'c4602a', 80, .1, .6, .16); [stone(b, .19, 80 + i, .7, keep=.12, at=(cos(i * 1.05) * .24, .02, sin(i * 1.05) * .24), moss=0) for i in range(6)]; [rope(b, (0, y, 0), (0, 1, 0), .058, .06, 3, .009) for y in (3.45, 2.6)]; done(b, 'flag', r=.35)

# ================= ДОБЫЧА, САД, УСАДЬБА =================
def pile(b, x, z, n=3, ln=2.2, r=.15, ry=0, seed=0):
    with b.at(x, 0, z, ry):
        k = 0
        for j in range(n):
            for i in range(n - j): pole(b, (-ln / 2 + .05 * sin(k * 3), r + j * r * 1.72, (i - (n - j - 1) / 2) * r * 2.05), (ln / 2 + .06 * sin(k * 5), r + j * r * 1.72, (i - (n - j - 1) / 2) * r * 2.05), r, r * .9, seed + k, 9, 2, cap=(0, 2), bend=.01); k += 1
def roof_(b, x0, x1, z0, z1, y0, y1, n=5, cols=('a39a90', '8f7f72', '94694e'), layer='corrug', seed=0):
    q = random.Random(seed); w = (x1 - x0) / n
    for i in range(n): r = [V3(x0 + (i + u * 1.06) * w, y0 + (y1 - y0) * v + (i % 2) * .012, z0 + (z1 - z0) * v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]; put(b, mk(r + [p + V3(0, .022, 0) for p in r], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]), layer, q.choice(cols), angle=20, wear=.1)
def t_mine_lumber():
    b = B(); pile(b, -.6, -1.0, 3, 2.6, .17, 4, 1); q = random.Random(3)
    for s in (1, -1): [pole(b, (.95 + s * .55, 0, .55 + d * .3), (.95 + s * .55, .95, .55 - d * .32), .05, .045, 4 + d + s, 7, 2) for d in (1, -1)]; rope(b, (.95 + s * .55, .5, .55), (1, 0, 0), .07, .06, 3, .012)
    pole(b, (-.1, .72, .55), (2.0, .72, .55), .15, .14, 8, 11, 3, cap=(0, 3)); plate(b, [(0, 0), (.9, .02), (.92, .1), (0, .13)], .006, 'paint', 'b4b8ba', .001) if 0 else None
    with b.at(.55, .86, .55, 0): plate(b, [(-.75, 0), (.75, 0), (.75, .1), (.35, .17), (-.35, .17), (-.75, .1)], .008, 'paint', 'aeb2b5', .001); [plate(b, [(-.75 + i * .06, .0), (-.69 + i * .06, .0), (-.72 + i * .06, -.035)], .008, 'paint', 'c2c6c8', 0) for i in range(25)]; [tube(b, [(0, .06, s * .76), (0, .3, s * .8)], [.02, .017], 7, 'planks', 'a07850', 0, 2) for s in (1, -1)]
    tube(b, [(-1.35, -.1, .95), (-1.35, .1, .95), (-1.35, .42, .95), (-1.35, .5, .95)], [.36, .3, .27, .27], 14, 'bark', 'a88a70', .08, 4, .3, cap=(3,))
    with b.at(-1.33, .62, .95, 25, 1.15, 0, 158): haft(b, -.5, .14, .02, 'b8905e'); plate(b, [(-.04, .04), (-.05, .13), (.05, .14), (.15, .19), (.16, -.02), (.05, .045)], .035, 'paint', '6a6d70', .004, thin=lambda z, y: .1 if z > .13 else 1)
    [pole(b, (x, 0, z), (x, h, z), .07, .06, int(x * 3 + z * 7) + 20, 8, 2) for x, z, h in ((-2.0, .1, 1.95), (2.0, .1, 1.95), (-2.0, -1.7, 2.45), (2.0, -1.7, 2.45))]; [beam(b, (-2.15, y, z), (2.15, y, z), .09, .11, WOODD, seed=int(z * 4)) for y, z in ((1.98, .1), (2.48, -1.7))]; roof_(b, -2.25, 2.25, .35, -1.95, 1.98, 2.62, 6, ('8a6e50', '9a7c5a', '7c6248'), 'shingle', 2)
    for i in range(26): a = q.uniform(-.9, 1.9); z = .6 + q.gauss(0, .3); b.patch((a, .012 + i * .0004, z), (.09, .0, .03), (-.02, .006, .07), 'plain', q.choice(['e0c490', 'caa872']), 1)
    [pole(b, (1.35 + i * .13, 0, -1.2), (1.5 + i * .1, 1.5, -1.55), .04, .035, i + 30, 6, 1) for i in range(4)]; b.meta = dict(box=[4.2, 3.2]); b.done('lumber')
def cart(b, x, y, z, ry, load='ore', seed=0):
    with b.at(x, y, z, ry):
        plate(b, [(-.5, .32), (.5, .32), (.62, .86), (-.62, .86)], .72, 'rust', '7c6a5c', .012, 1, var=.25); block(b, (-.39, .83, -.65), (.39, .89, .65), 'rust', '5d5650', .008); block(b, (-.24, .2, -.5), (.24, .33, .5), 'rust', '4a4744', .008); [turn(b, [(.05, -.04), (.17, -.035), (.17, .01), (.2, .012), (.2, .03), (.05, .035)], (sx * .33, .19, sz * .32), (sx, 0, 0), 'rust', '6a6662', 14) for sx in (1, -1) for sz in (1, -1)]; q = random.Random(seed); [stone(b, q.uniform(.12, .2), seed + i, .8, keep=.12, at=(q.uniform(-.22, .22), .88 + q.uniform(0, .1), q.uniform(-.42, .42)), col=q.choice(['5e4a42', '6d5548', '4f4a4c'] if load == 'ore' else ['99948a', '8a867c']), moss=0, sub=2) for i in range(11)]
def rails(b, z0, z1, x=0, y=.0):
    n = round(abs(z1 - z0) / .55); [beam(b, (x - .52, y + .04, z0 + (z1 - z0) * (i + .5) / n), (x + .52, y + .04, z0 + (z1 - z0) * (i + .5) / n), .16, .08, WOODD, seed=i, seg=1) for i in range(n)]; [block(b, (x + s * .33 - .025, y + .08, min(z0, z1)), (x + s * .33 + .025, y + .15, max(z0, z1)), 'rust', '8a7466', .006) for s in (1, -1)]
def t_mine_pit():
    b = B(); q = random.Random(9)
    for i, (x, z, r, f) in enumerate(((-1.35, -1.1, 1.15, .95), (1.4, -1.15, 1.2, .9), (0, -1.75, 1.35, 1.35), (-.85, -1.5, .95, 1.9), (.95, -1.55, .9, 1.9), (-1.95, -.2, .7, .7), (2.0, -.25, .62, .8), (0, -1.2, .8, 2.75))): stone(b, r, 100 + i, f, 1, .95, 16, .36, (x, 0, z), q.choice(['8a8378', '7e776c', '948d82']), .8)
    b.patch((-.72, 0, -.62), (1.44, 0, 0), (0, 1.75, 0), 'plain', '050506', 3)                # устье
    for z in (-.55, .05): [pole(b, (s * .82, -.1, z), (s * .7, 1.82, z), .11, .1, int(z * 10) + s + 40, 9, 2) for s in (1, -1)]; pole(b, (-1.02, 1.88, z), (1.02, 1.9, z), .12, .11, int(z * 7) + 45, 9, 2, cap=(0, 2))
    [beam(b, (x, 2.02, -.95), (x, 2.02, .3), .26, .05, q.choice([WOOD, '8a6e50']), seed=int(x * 10)) for x in (-.8, -.53, -.26, .01, .28, .55, .82)]; rails(b, -.7, 2.0); cart(b, 0, .13, 1.15, 0, 'ore', 5)
    for sx in (1, -1): [beam(b, (sx * 1.25, -.05, z), (sx * .28, 4.35, -.5 + (z + .5) * .2), .13, .13, WOODD, seed=int(z * 3) + sx) for z in (-1.5, .5)]; beam(b, (sx * .98, 1.2, -1.28), (sx * .98, 1.2, .32), .09, .1, WOODD, seed=6); beam(b, (sx * .62, 2.8, -.95), (sx * .62, 2.8, -.02), .09, .1, WOODD, seed=7)
    [beam(b, (-1.0, 1.22, z), (1.0, 1.22, z), .08, .1, WOODD, seed=8) for z in (-1.28,)]; [beam(b, (-.64, 2.82, z), (.64, 2.82, z), .08, .1, WOODD, seed=9) for z in (-.97, -.03)]; block(b, (-.42, 4.28, -.78), (.42, 4.42, -.22), 'planks', WOODD, .015)
    turn(b, [(.1, -.05), (.44, -.05), (.5, -.07), (.5, -.035), (.455, 0), (.5, .035), (.5, .07), (.44, .05), (.1, .05)], (0, 4.75, -.5), (1, 0, 0), 'rust', '6d5f56', 20); [beam(b, (s * .13, 4.35, -.5), (s * .13, 4.85, -.5), .06, .14, WOODD, seed=3, seg=1) for s in (1, -1)]; tube(b, [(0, 5.2, -.4), (0, 4.8, -.03), (0, 2.1, -.02)], [.014] * 3, 5, 'rust', '4a4846', 0, 1); tube(b, [(0, 5.2, -.55), (0, 3.0, 1.0), (1.5, .7, 1.62)], [.014] * 3, 5, 'rust', '4a4846', 0, 1)
    turn(b, [(.26, 0), (.26, .03), (.16, .035), (.16, .5), (.26, .505), (.26, .535)], (1.28, .52, 1.62), (1, 0, 0), 'rust', '7a6a5c', 16); [beam(b, (1.24 + k * .62, -.02, 1.62 + s * .3), (1.24 + k * .62, .56, 1.62), .07, .08, WOODD, seed=k, seg=1) for k in (0, 1) for s in (1, -1)]; tube(b, [(1.98, .52, 1.62), (1.98, .74, 1.62), (2.14, .74, 1.62)], [.016] * 3, 6, 'rust', '5a5856', 0, 1)
    [stone(b, q.uniform(.1, .22), 130 + i, .8, keep=.14, at=(-1.65 + q.gauss(0, .3), .03 + .1 * (i % 3), 1.25 + q.gauss(0, .28)), col=q.choice(['5e4a42', '6d5548', '77706a']), moss=0, sub=2) for i in range(18)]
    with b.at(-1.02, 0, .55, 0, 1, -16): haft(b, 0, .95, .02, 'b8905e'); plate(b, [(-.34, .8), (-.1, .9), (.1, .9), (.34, .8), (.1, .955), (-.1, .955)], .035, 'rust', '6a6d70', .003)
    b.cyl((.55, 1.6, .12), (.55, 1.76, .12), .05, .05, 10, LAMP, 'ffb45a'); b.cyl((.55, 1.76, .12), (.55, 1.82, .12), .07, .02, 10, 'rust', '4a4846'); b.meta = dict(box=[4.2, 3.4], light=[.55, 1.7, .5]); b.done('pit')
def t_mine_quarry():
    b = B(); q = random.Random(4); C_ = ['ddd6c8', 'cac2b4', 'e6dfd2']
    for i, (x, y, z, w, h, d) in enumerate(((-1.3, 0, -1.2, 1.5, .95, 1.0), (.2, 0, -1.3, 1.45, 1.25, .85), (1.5, 0, -1.2, 1.1, .8, .95), (-.6, .95, -1.35, 1.3, .7, .7), (.75, 1.2, -1.4, .9, .5, .6), (-1.75, 0, -.2, .8, .6, .9), (.1, 0, -.35, .9, .5, .7))):
        with b.at(x, y, z, q.uniform(-7, 7)): V = [(sx * w / 2 * q.uniform(.9, 1.03), sy * h * q.uniform(.95, 1.03), sz * d / 2 * q.uniform(.9, 1.05)) for sy in (0, 1) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o = mk(V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], .05, 2); m = o.modifiers.new('s', 'SUBSURF'); m.subdivision_type = 'SIMPLE'; m.levels = m.render_levels = 1; put(b, o, 'asphalt', C_[i % 3], 30, .6, .3, .18, ground=.25, seed=i)
    [stone(b, q.uniform(.12, .3), 30 + i, .75, keep=.15, at=(q.uniform(-1.9, .4), 0, q.uniform(.4, 1.5)), col=q.choice(C_), moss=0, sub=2) for i in range(12)]
    pole(b, (1.35, 0, .35), (1.35, 2.5, .35), .1, .085, 3, 9, 3); beam(b, (1.35, 2.4, .35), (-.75, 3.05, .1), .1, .12, WOODD, seed=4); beam(b, (1.35, 1.5, .35), (.35, 2.65, .22), .07, .08, WOODD, seed=5); beam(b, (1.35, 2.4, .35), (1.9, 2.22, .42), .1, .12, WOODD, seed=6, seg=1); [beam(b, (1.35, .5, .35), (1.35 + dx, 0, .35 + dz), .07, .08, WOODD, seed=7, seg=1) for dx, dz in ((.6, 0), (-.5, .1), (0, .6), (0, -.5))]
    tube(b, [(-.72, 3.0, .1), (-.72, 1.42, .1)], [.013, .013], 5, 'fabric', 'b89c6c', 0, 1); turn(b, [(.03, -.03), (.09, -.03), (.07, 0), (.09, .03), (.03, .03)], (-.72, 3.0, .1), (0, 0, 1), 'rust', '5a5856', 12)
    with b.at(-.72, .95, .1, 14): block(b, (-.34, 0, -.24), (.34, .4, .24), 'asphalt', 'b0aa9e', .03, 2, wear=.5); [rope(b, (x, .2, 0), (1, 0, 0), .32, .03, 2, .014) for x in (-.18, .18)]; tube(b, [(-.18, .42, 0), (0, .56, 0), (.18, .42, 0)], [.013] * 3, 5, 'fabric', 'b89c6c', 0, 1)
    with b.at(.75, 0, 1.0, 70, 1): cart2(b)
    with b.at(-.2, .52, -.1, 40, 1, 0, 74): haft(b, 0, .75, .02, 'b8905e'); block(b, (-.045, .7, -.1), (.045, .8, .1), 'rust', '5c5e62', .01, 1)
    b.meta = dict(box=[4.2, 3.4]); b.done('quarry')
def cart2(b):
    """Тачка с камнем"""
    plate(b, [(-.42, .36), (.38, .3), (.56, .66), (-.5, .62)], .56, 'rust', '6a7a6a', .015, 1, var=.25); turn(b, [(.04, -.03), (.17, -.035), (.19, 0), (.17, .035), (.04, .03)], (0, .19, .62), (1, 0, 0), 'rust', '4a4846', 14); [tube(b, [(s * .06, .19, .62), (s * .2, .32, .3), (s * .26, .4, -.4), (s * .27, .52, -.95)], [.018] * 4, 7, 'planks', 'a07850', 0, 1) for s in (1, -1)]; [beam(b, (s * .22, .38, -.35), (s * .24, 0, -.42), .04, .04, WOODD, seed=1, seg=1) for s in (1, -1)]; [stone(b, .15, 50 + i, .8, keep=.14, at=(-.12 + .12 * (i % 3), .62 + .05 * (i % 2), -.3 + .16 * i), moss=0, sub=2) for i in range(5)]
def appletree(b, x, z, h, stage, seed):
    from props import leaf, sph
    q = random.Random(seed); top = V3(x + q.uniform(-.1, .1), h * .5, z + q.uniform(-.1, .1)); r = .035 + h * .022; tube(b, [(x, -.1, z), (x, h * .06, z), (x + q.uniform(-.05, .05), h * .28, z), top], [r * 1.5, r * 1.1, r, r * .8], 8, 'bark', 'c8b49c', .12, seed, .5)
    n = 4 if stage < 2 else 6; tips = [top + V3(0, h * .3, 0)]
    for i in range(n): a = i * 2.4 + q.random(); e = top + V3(cos(a) * h * .3, h * q.uniform(.16, .36), sin(a) * h * .3); tube(b, [top - V3(0, h * .08, 0), (top + e) / 2 + V3(0, h * .05, 0), e], [r * .55, r * .4, r * .15], 5, 'bark', 'c8b49c', .1, i); tips += [e, (top + e) / 2 + V3(0, h * .1, 0)]
    c0 = top + V3(0, h * .18, 0); m = 10 if stage < 2 else 30
    for i in range(m): c = tips[i % len(tips)] + V3(q.uniform(-1, 1), q.uniform(-.7, .7), q.uniform(-1, 1)) * h * .09; s = h * q.uniform(.2, .28); f = norm(sph(c, c0 - V3(0, h * .2, 0), .3) + V3(*[q.uniform(-.5, .5) for _ in range(3)])); u = norm(np.cross((0, 1, .01), f)); v = np.cross(f, u); k = .72 + .4 * np.clip((c[1] - h * .5) / (h * .5), 0, 1); o = c - (u + v) * s / 2; leaf(b, o, u * s, v * s, 2, (k * 1.05, k * 1.08, k * .8), np.array([sph(o + g, c0 - V3(0, h * .2, 0)) for g in (0, u * s, (u + v) * s, v * s)]))
    if stage > 1:
        for i in range(16 if stage > 2 else 22): u = norm([q.gauss(0, 1), q.gauss(-.05, .6), q.gauss(0, 1)]); p = c0 + u * V3(h * .29, h * .2, h * .29); ball(b, p, .06 if stage > 2 else .038, q.choice(['c22a1c', 'd2452a', 'b8a030']) if stage > 2 else q.choice(['f4e4e4', 'eccad0']), 7)
def orch(s):
    b = B(); q = random.Random(s); h = (1.35, 2.5, 3.0)[s - 1]
    for i in range(6):
        x, z = -1.75 + (i % 3) * 1.75, -1.05 + (i // 3) * 2.1; b.cyl((x, .0, z), (x, .05, z), .5, .38, 14, 'forest', '7d6350'); appletree(b, x, z, h * q.uniform(.92, 1.06), s, i + s * 10)
        if s == 1: pole(b, (x + .16, -.1, z), (x + .16, 1.1, z), .02, .018, i, 6, 1); rope(b, (x + .08, .75, z), (1, 0, 0), .035, .12, 3, .007)
    for z in (-1.98, 1.98):
        for i in range(4):
            x = -2.55 + i * 1.7; pole(b, (x, -.1, z), (x, .85, z), .045, .04, i, 7, 1)
            if i < 3 and not (z > 0 and i == 1): [beam(b, (x, y, z), (x + 1.7, y + q.uniform(-.03, .03), z), .035, .08, WOOD, seed=i + int(y * 9)) for y in (.4, .7)]
    if s > 2: crate(b, (.85, 0, 0), .5, .3, .4, 12, 3); [ball(b, (.68 + (i % 4) * .11, .36 + (i % 2) * .04, -.1 + (i // 4) * .1), .055, q.choice(['c22a1c', 'd2452a'])) for i in range(12)]; [beam(b, (-.95 + s_ * .16, 0, .2), (-1.0 + s_ * .1, 2.1, -.35), .04, .05, WOOD, seed=3) for s_ in (1, -1)]; [beam(b, (-1.12, y, .2 - y * .26), (-.8, y, .2 - y * .26), .03, .04, WOOD, seed=int(y * 9), seg=1) for y in np.arange(.3, 2.1, .3)]
    b.meta = dict(box=[5, 3.8]); b.done(f'orchard{s}')
def t_orch1(): orch(1)
def t_orch2(): orch(2)
def t_orch3(): orch(3)
def t_orchplain(): b = B(); appletree(b, 0, 0, 1.3, 1, 3); done(b, 'orchard', box=[5, 3.8])
def y_all():
    b = B(); appletree(b, 0, 0, 2.9, 3, 5); done(b, 'orchtree', noground=1)
    b = B(); q = random.Random(2); [pole(b, (x, -.1, 0), (x, .95, 0), .045, .04, i, 7, 1) for i, x in enumerate((-1.55, 1.55))]; [beam(b, (-1.6, y, -.03), (1.6, y, -.03), .035, .07, WOODD, seed=int(y * 9)) for y in (.3, .7)]
    for i in range(13): x = -1.44 + i * .24; h = .88 + q.uniform(-.05, .06); plate2(b, x, h, q)
    done(b, 'y_fence')
    b = B(); [bed_(b, -1.35, 1.35, z, .72, 9 + i, 2) for i, z in enumerate((-.48, .48))]; [leafy(b, (-1.1 + i * .37, .25, -.48), .42, 2, q.uniform(.85, 1.1), a0=q.random()) for i in range(7)]; [(pole(b, (-1.1 + i * .55, .2, .48), (-1.1 + i * .55, 1.15, .48), .013, .01, i, 5, 1), leafy(b, (-1.1 + i * .55, .26, .48), .82, 2, 1, .5), ball(b, (-1.0 + i * .55, .6, .56), .045, 'c8321f'), ball(b, (-1.2 + i * .55, .78, .54), .04, 'd2502a')) for i in range(5)]; done(b, 'y_beds')
    b = B(); [pole(b, (-.62 + (i % 6) * .25, .12 + (i // 6) * .2, -.28), (-.62 + (i % 6) * .25, .12 + (i // 6) * .2, .28), .105, .1, i, 8, 1, cap=(0, 1)) for i in range(18)]; [pole(b, (s * .8, 0, z), (s * .8, 1.05 + (z < 0) * .2, z), .04, .035, 3 + s, 6, 1) for s in (1, -1) for z in (-.34, .34)]; roof_(b, -.95, .95, .5, -.5, 1.05, 1.28, 3, ('8a6e50', '9a7c5a'), 'shingle'); done(b, 'y_wood')
    b = B(); q = random.Random(6)
    for i in range(10): x = -.9 + i * .2; (beam(b, (x, 0, .75), (x, 2.0, .75), .03, .19, q.choice(['8d6f50', '9c7d5b', 'a88a66']), seed=i, up=(1, 0, 0)) if not 3 <= i <= 5 else None); beam(b, (x, 0, -.75), (x, 1.65, -.75), .03, .19, q.choice(['8d6f50', '9c7d5b']), seed=i + 20, up=(1, 0, 0))
    for s in (1, -1): [beam(b, (s * .98, 0, -.68 + i * .2), (s * .98, 1.68 + i * .045, -.68 + i * .2), .19, .03, q.choice(['8d6f50', '9c7d5b', 'a88a66']), seed=i + 40, up=(1, 0, 0)) for i in range(8)]
    with b.at(-.4, 0, .77, -38): [beam(b, (.1 + i * .2, .05, 0), (.1 + i * .2, 1.85, 0), .03, .19, '7f6448', seed=i + 60, up=(1, 0, 0)) for i in range(3)]; [beam(b, (0, y, .03), (.6, y, .03), .1, .03, WOODD, seed=2, seg=1, up=(0, 1, 0)) for y in (.4, 1.45)]
    b.patch((-.4, 0, .7), (.6, 0, 0), (0, 1.95, 0), 'plain', '0c0a09', 3); roof_(b, -1.2, 1.2, 1.05, -1.0, 2.1, 1.6, 4, seed=3); done(b, 'y_shed')
    b = B(); block(b, (-.75, .42, -.42), (.75, 1.05, .3), 'planks', 'a5825c', .02); [beam(b, (-.77, .5 + i * .14, .32), (.77, .5 + i * .14, .32), .025, .13, ('b09068', '9a7a56')[i % 2], seed=i) for i in range(4)]; b.patch((-.5, .5, .337), (.3, 0, 0), (0, .36, 0), 'plain', '0c0a09', 2); [pole(b, (x, -.05, z), (x, .5, z), .035, .03, 3, 6, 1) for x in (-.68, .68) for z in (-.36, .26)]; roof_(b, -.95, .95, .55, -.6, 1.02, 1.34, 3, ('8a4a34', '7c4230'), 'shingle'); beam(b, (-.35, .48, .36), (-.35, .02, 1.0), .26, .03, WOOD, seed=2, up=(0, 1, 0)); [beam(b, (-.47, .44 - i * .09, .42 + i * .125), (-.23, .44 - i * .09, .42 + i * .125), .025, .025, WOODD, seed=1, seg=1) for i in range(5)]
    for x, z, a, c in ((.3, .85, 40, 'e8e0d0'), (.75, .7, 190, 'b06a3a'), (-.85, .9, 100, 'd8c8a8')): hen(b, x, z, a, c)
    done(b, 'y_coop')
    b = B(); [beam(b, (-.7, .72, z), (.7, .72, z), .2, .045, WOOD, seed=int(z * 10)) for z in (-.21, 0, .21)]; [beam(b, (s * .5, 0, t * .35), (s * .5, .7, -t * .2), .07, .06, WOODD, seed=2) for s in (1, -1) for t in (1, -1)]; [(beam(b, (-.65, .42, s * .62), (.65, .42, s * .62), .2, .04, WOOD, seed=4), [pole(b, (x, -.05, s * .62), (x, .4, s * .62), .05, .045, 2, 7, 1) for x in (-.45, .45)]) for s in (1, -1)]
    turn(b, [(.07, 0), (.05, .03), (.04, .06), (.1, .12), (.12, .22), (.1, .3), (.05, .33), (.06, .36), (.03, .4)], (.1, .745, 0), (0, 1, 0), 'paint', 'c8962e', 14); tube(b, [(.1, .85, .1), (.1, .84, .18), (.1, .8, .19)], [.012] * 3, 6, 'paint', 'c8962e', 0, 1); [turn(b, [(.025, 0), (.035, .06), (.03, .06)], (x, .745, z), (0, 1, 0), 'paint', 'e8e4da', 9) for x, z in ((-.2, .15), (-.35, -.1), (.42, .12))]; done(b, 'y_table')
def plate2(b, x, h, q):
    """Штакетина с заострённым верхом"""
    with b.at(x, 0, 0): V = [(sx * .085, y, z) for z in (0, .028) for sx, y in ((-1, .04), (1, .04), (1, h - .09), (0, h), (-1, h - .09))]; V = [(v[0] if abs(v[0]) > .01 else 0, v[1], v[2]) for v in V]; put(b, mk(V, [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)], .005), 'planks', q.choice(['b8b0a0', 'a89c88', 'c4bcac']), axis=(0, 1, 0), seed=int(x * 9), wear=.4, ground=.3)
def hen(b, x, z, a, col):
    with b.at(x, 0, z, a, 1.1): tube(b, [(0, .2, -.17), (0, .2, -.1), (0, .19, 0), (0, .21, .08), (0, .29, .12), (0, .35, .135), (0, .37, .15)], [.02, .075, .095, .08, .042, .038, .012], 10, 'plain', col, .05, 1); plate(b, [(-.12, .2), (-.24, .33), (-.2, .36), (-.08, .27)], .03, 'plain', col, .006); plate(b, [(.11, .375), (.12, .41), (.14, .39), (.155, .41), (.165, .375)], .012, 'plain', 'c0281c', .002); turn(b, [(.012, 0), (.001, .035)], (0, .345, .165), (0, -.2, 1), 'plain', 'd8a03a', 5); [tube(b, [(s * .03, .13, 0), (s * .035, 0, .01), (s * .035, .005, .05)], [.007] * 3, 4, 'plain', 'd8a03a', 0, 1) for s in (1, -1)]
def t_small():
    b = B(); stone(b, .13, 3, .8, 1.1, 1, 10, .3, (0, .08, 0), '6a4c42', 0, 3); stone(b, .08, 5, .8, keep=.2, at=(.13, .04, .07), col='7a5a4a', moss=0); [ball(b, p, .016, 'd2874a') for p in ((.05, .16, .07), (-.04, .17, .05), (.09, .1, .08))]; done(b, 'ore', noground=1)
    b = B(); b.lathe([(0, .015), (.03, 0), (.062, .03), (.078, .075), (.07, .115), (.035, .135), (.0, .118)], 'paint', 'c4301f', 14); tube(b, [(0, .115, 0), (.006, .16, .003), (.016, .175, .006)], [.005, .005, .006], 5, 'bark', '6a4a34', 0, 1); b.add([(.01, .16, 0), (.05, .185, .02), (.085, .17, 0), (.05, .165, -.02)], [(0, 1, 0)] * 4, [(0, 0)] * 4, [(0, 1, 2, 3)], 'plain', '6a9a3a'); done(b, 'apple', noground=1)
    b = B(); turn(b, [(.16, 0), (.16, .02), (.05, .035), (.045, .26), (.07, .28), (.07, .32)], (0, 0, 0), (0, 1, 0), 'rust', '55585c', 12); [beam(b, (0, .02, 0), (cos(a) * .32, .02, sin(a) * .32), .05, .035, '55585c', 'rust', 1, 1, 0) for a in (0, 2.1, 4.2)]; done(b, 't_mount', noground=1)
    b = B(); turn(b, [(.05, -.2), (.13, -.17), (.19, -.05), (.21, .08), (.22, .1), (.2, .1)], (0, .22, 0), (0, 0, 1), 'paint', '3d4146', 18); b.cyl((0, .22, .085), (0, .22, .09), .195, seg=18, layer=LAMP, col='fff2cc'); [tube(b, [(s * .23, .22, 0), (s * .23, .04, 0), (0, .0, 0)], [.018] * 3, 7, 'paint', '2d3034', 0, 1) for s in (1, -1)]; done(b, 't_light', noground=1)
    b = B(); [beam(b, (s * .3, -.28, -.55), (s * .3, -.28, .6), .09, .1, WOODD, seed=s + 2) for s in (1, -1)]; [beam(b, (-.34, -.28, z), (.34, -.28, z), .08, .09, WOODD, seed=3, seg=1) for z in (-.5, .1, .55)]; [(beam(b, (s * .3, -.25, .12), (s * .3, .42, .12), .08, .09, WOOD, seed=5), beam(b, (s * .3, .3, .12), (s * .3, -.22, .52), .06, .06, WOOD, seed=6, seg=1)) for s in (1, -1)]; beam(b, (-.36, .42, .12), (.36, .42, .12), .1, .09, WOOD, seed=7, seg=1); beam(b, (0, -.2, .1), (0, .42, -.62), .075, .075, 'a07850', seed=8); turn(b, [(.0, 0), (.1, .02), (.15, .1), (.135, .1), (.0, .04)], (0, .44, -.66), (0, .8, .6), 'planks', WOODD, 12); stone(b, .11, 7, 1, keep=.2, at=(0, .53, -.6), moss=0); [rope(b, (s * .2, -.2, .1), (1, 0, 0), .07, .16, 6, .014) for s in (1, -1)]; done(b, 't_cata', noground=1)
def t_levels():
    b = B(); drum(b, (0, 0, 0), .2, .58, '4a6470', 2); crate(b, (-.48, 0, -.04), .42, .34, .36, 9, 5); sack(b, (-.46, .42, -.03), .34, .16, .24, seed=3, ry=20); done(b, 't_lvl2')
    b = B(); pole(b, (0, -.1, 0), (0, 2.5, 0), .05, .042, 4, 8, 3); beam(b, (0, 2.36, -.02), (0, 2.42, .45), .05, .06, WOODD, seed=2, seg=1); tube(b, [(0, 2.38, .4), (0, 2.22, .4)], [.006, .006], 4, 'rust', '4a4846', 0, 1); turn(b, [(.08, 0), (.08, .02), (.05, .03)], (0, 1.94, .4), (0, 1, 0), 'rust', '4a4846', 10); b.cyl((0, 1.96, .4), (0, 2.12, .4), .055, .045, 10, LAMP, 'ffc070'); turn(b, [(.09, 0), (.03, .07), (.02, .09)], (0, 2.12, .4), (0, 1, 0), 'rust', '4a4846', 10); block(b, (-.24, 1.25, .045), (.24, 1.56, .07), 'planks', 'a88a66', .008); done(b, 't_lamp3')
    b = B(); q = random.Random(3); [beam(b, (-1.46, y, .2 + i * .02), (1.46, y + q.uniform(-.05, .05), .2 + i * .02), .04, .17, q.choice([WOOD, '9c7f5c']), seed=i) for i, y in enumerate((.3, .72))]; [beam(b, (x, 0, .62), (x, .82, .24), .08, .09, WOODD, seed=int(x * 4)) for x in (-1.1, 0, 1.1)]; done(b, 't_line2')
    b = B(); [tube(b, [(-1.5 + i * .046, .13 + .12 * sin(i * .85), .12 * cos(i * .85)) for i in range(66)], [.0065] * 66, 3, 'rust', '8a8480', 0, 1)]; [pole(b, (x, -.4, 0), (x, .22, 0), .022, .02, 3, 5, 1, '6a6c6e', layer='rust') for x in (-1.45, 0, 1.45)]; [turn(b, [(.02, -.03), (.001, .03)], (-1.45 + i * .13, .13 + .12 * sin(i * 2.4), .12 * cos(i * 2.4)), (0, sin(i * 2.4), cos(i * 2.4)), 'rust', 'a09a96', 3) for i in range(23)]; done(b, 't_line3', noground=1)
def t_stairs():
    """Лестница на второй этаж: идёт вверх по -z, высота 3 м (в игре тянется под потолок), 2,6 на 1 м"""
    b = B(); n = 13; H, D = 3., 2.6; y = lambda t: H * t; z = lambda t: D / 2 - D * t
    for s in (1, -1): beam(b, (s * .47, .02, D / 2 + .02), (s * .47, H - .1, -D / 2 + .04), .055, .27, WOODD, seed=s + 4, seg=5, warp=.03)
    for i in range(n):
        t = (i + 1) / n; beam(b, (-.46, y(t) - .02, z(t) + .1), (.46, y(t) - .02, z(t) + .1), .26, .042, [WOOD, '9c7f5c', 'b39470'][i % 3], seed=i + 1, seg=2, warp=.03, up=(0, 1, 0)); beam(b, (-.44, y(t) - .13, z(t) - .005), (.44, y(t) - .13, z(t) - .005), .02, .19, '6f5a42', seed=i + 20, seg=1, warp=.02)
    for t in (.06, .5, .94): beam(b, (.47, y(t) - .1, z(t)), (.47, y(t) + (1.02 if t > .1 else 1.08), z(t)), .08, .08, WOODD, seed=int(t * 9) + 3, seg=2, warp=.03)
    for q in range(12):
        t = .13 + q * .066
        if abs(t - .5) > .03 and q != 7: beam(b, (.47, y(t), z(t)), (.47, y(t) + .84, z(t)), .032, .032, WOOD, seed=q + 40, seg=2, warp=.05)
    beam(b, (.47, y(.05) + .93, z(.05)), (.47, y(.95) + .93, z(.95)), .075, .055, '8a6a48', seed=9, seg=5, warp=.03); nails(b, [(s * .4, y((i + 1) / n) + .002, z((i + 1) / n) + .1 + q) for i in range(n) for s in (1, -1) for q in (-.05, .05)], (0, 1, 0), .009); done(b, 'stairs1')
F = {k: v for k, v in list(globals().items()) if k[:2] in ('n_', 'w_', 'c_', 't_', 'y_') and callable(v)}
def redo():
    """Из props.py: свежие детали встают на место старых тёзок"""
    old = dict(kit.OUT); kit.OUT.clear()
    for k, f in F.items():
        if k[:2] in ('n_', 'w_') or k[:2] == 'c_' and k[-1] not in '23': f()
    new = dict(kit.OUT); kit.OUT[:] = [(n, new.pop(n, b)) for n, b in old.items()]; assert not new, list(new)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear()
    for k, f in F.items():
        if 'only' in a and k not in a or 'only' not in a and (k[:2] in ('n_', 'w_') or k[:2] == 'c_' and k[-1] not in '23'): continue
        f(); print('OK', k)
    print('tris', [(n, sum(len(f) - 2 for f in b.f)) for n, b in kit.OUT]); bake_and_save(a[0], 'fast' in a)
