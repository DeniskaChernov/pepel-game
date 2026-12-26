# Звери: тело с мышцами из слитых объёмов (вокселями), голова с веками, ноздрями и ртом, ноги, хвост, грива. Размеры настоящие, морда смотрит в +Z.
# Детали: _b туловище, _h шея с головой, _f и _r передняя и задняя нога (левая и правая одинаковы), у каждой пара _lo. j в _b — шея, плечо, бедро.
# blender -b -t 2 --factory-startup -P tools/blender/herd.py -- C:/zombi-game/game/3d/kit45 [имя…]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, numpy as np
import kit
from kit import B, C, bake_and_save
from math import sin, cos, pi, radians
V = lambda *a: np.array(a, float); H = lambda c: np.asarray(C(c) if isinstance(c, str) else c, float)[:3]; mix = lambda a, b, k: H(a) * (1 - k) + H(b) * k; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); unit = lambda v: v / max(1e-9, np.linalg.norm(v))

# ---------- объёмы ----------
class Flesh:
    """Сечения и мышцы складываются в одну кучу, затем сплавляются вокселями и сглаживаются: ни швов, ни труб"""
    def __init__(s): s.v, s.f = [], []
    def add(s, P, F): i = len(s.v); s.v += [tuple(map(float, p)) for p in P]; s.f += [tuple(a + i for a in f) for f in F]
    def sweep(s, rows, x=0., lean=0., seg=18, sub=4):      # (y, z, полуширина, полувысота)
        K = np.array(rows, float); n = len(K); Q = []
        for i in range(n - 1):
            p0, p1, p2, p3 = K[max(0, i - 1)], K[i], K[i + 1], K[min(n - 1, i + 2)]; Q += [.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3) for t in np.arange(sub) / sub]
        Q = np.array(Q + [K[-1]]); m = len(Q); P = []
        for j in range(m):
            a, c = Q[max(0, j - 1)], Q[min(m - 1, j + 1)]; d = unit(V(0, c[0] - a[0], c[1] - a[1])); v = np.cross(d, V(1, 0, 0)); y, z, rx, ry = Q[j]; rx, ry = max(rx, .002), max(ry, .002)
            P += [V(x + lean * j / (m - 1), y, z) + V(1, 0, 0) * cos(q) * rx + v * sin(q) * ry for q in np.linspace(0, 2 * pi, seg, endpoint=False)]
        F = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(m - 1) for i in range(seg)] + [tuple(range(seg))[::-1], tuple(range((m - 1) * seg, m * seg))]; s.add(P, F)
    def egg(s, c, r, rx=0., n=14):                          # мышца: эллипсоид, наклонённый вокруг X
        P, F = [], []; a = cos(rx), sin(rx); m = n // 2
        for j in range(1, m):
            for i in range(n): t, q = pi * j / m, 2 * pi * i / n; p = V(sin(t) * cos(q) * r[0], cos(t) * r[1], sin(t) * sin(q) * r[2]); P.append(V(c[0] + p[0], c[1] + p[1] * a[0] - p[2] * a[1], c[2] + p[1] * a[1] + p[2] * a[0]))
        k = len(P); P += [V(c[0], c[1] + r[1] * a[0], c[2] + r[1] * a[1]), V(c[0], c[1] - r[1] * a[0], c[2] - r[1] * a[1])]
        F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(m - 2) for i in range(n)] + [(k, i, (i + 1) % n) for i in range(n)] + [(k + 1, (m - 2) * n + (i + 1) % n, (m - 2) * n + i) for i in range(n)]; s.add(P, F)
    def melt(s, vox, smooth, tris):
        """Готовая сетка: вершины, нормали, треугольники"""
        me = bpy.data.meshes.new('m'); me.from_pydata([(x, -z, y) for x, y, z in s.v], [], s.f); me.update(); o = bpy.data.objects.new('m', me); bpy.context.collection.objects.link(o)
        m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = smooth; dg = bpy.context.evaluated_depsgraph_get(); n = sum(len(p.vertices) - 2 for p in o.evaluated_get(dg).data.polygons)
        if n > tris: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / n
        dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); P = np.array([v.co[:] for v in e.vertices]); N = np.array([v.normal[:] for v in e.vertices]); T = np.array([t.vertices[:] for t in e.loop_triangles]); bpy.data.objects.remove(o)
        return np.c_[P[:, 0], P[:, 2], -P[:, 1]], np.c_[N[:, 0], N[:, 2], -N[:, 1]], T
def paint(b, M, col, seed=1, var=.07, layer='plain'):
    P, N, T = M; r = np.random.default_rng(seed); K = np.array([np.clip(col(p, n) * (1 + r.uniform(-var, var)), 0, 1) for p, n in zip(P, N)]); i0 = len(b.p); b.add(P, N, np.c_[P[:, 0] + P[:, 2], P[:, 1] + P[:, 2]] * 3, [tuple(t) for t in T], layer, 'ffffff'); w = len(b.c[i0]); b.c[i0:] = [list(k) + [1.] * (w - 3) for k in K]; return P, N, T, K
def fur(b, M, dens, ln, grow, seed=1, keep=lambda p, n: 1., lift=.3, layer='plain', dark=(.72, 1.2)):
    """Клочья: треугольники вдоль роста шерсти. keep — где и насколько длинно"""
    P, N, T, K = M; r = random.Random(seed)
    for t in T:
        a, c, d = P[t]; ar = np.linalg.norm(np.cross(c - a, d - a)) / 2 * dens; k = int(ar) + (r.random() < ar % 1)
        for _ in range(k):
            u, v = r.random(), r.random(); u, v = (1 - u, 1 - v) if u + v > 1 else (u, v); p = a + (c - a) * u + (d - a) * v; n = unit(N[t].sum(0)); q = keep(p, n)
            if q <= 0: continue
            g = grow(p, n); g = unit(g - n * (g @ n)); l = ln * q * r.uniform(.6, 1.35); s = unit(np.cross(g, n)); w = l * .2; tip = p + (g * .88 + n * lift * r.uniform(.5, 1.4) + s * r.uniform(-.25, .25)) * l; col = np.clip(K[t[0]] * r.uniform(*dark), 0, 1); i0 = len(b.p); b.add([p - s * w - n * .004, p + s * w - n * .004, tip], [n] * 3, [(0, 0), (.1, 0), (.05, .3)], [(0, 1, 2), (0, 2, 1)], layer, 'ffffff'); wd = len(b.c[i0]); b.c[i0:] = [list(col * .86) + [1.] * (wd - 3)] * 2 + [list(np.clip(col * 1.12, 0, 1)) + [1.] * (wd - 3)]
def orb(b, c, r, col, seg=12, layer='paint', sq=(1, 1, 1)):
    n = seg; m = seg // 2; P, N, F = [], [], []
    for j in range(m + 1):
        for i in range(n + 1): t, q = pi * j / m, 2 * pi * i / n; d = V(sin(t) * cos(q), cos(t), sin(t) * sin(q)); P.append(V(*c) + d * r * V(*sq)); N.append(unit(d / V(*sq)))
    W = n + 1; F = [(j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i) for j in range(m) for i in range(n)]; b.add(P, N, [(0, 0)] * len(P), F, layer, col)
def eye(b, c, r, s, iris, lid, lo):
    """Глаз с радужкой, зрачком, бликом и веком: веко — чуть больший шар, срезанный сверху"""
    c = V(*c); orb(b, c, r, iris if not lo else '100c08', 6 if lo else 12)
    if lo: return
    out = unit(V(s, .05, .55)); orb(b, c + out * r * .45, r * .68, '080604', 10); orb(b, c + out * r * .98 + V(0, r * .32, 0), r * .16, 'ffffff', 6)
    P, N, F = [], [], []; n, m = 12, 5
    for j in range(m + 1):
        for i in range(n + 1): t = pi * .5 * j / m * .92; q = 2 * pi * i / n; d = V(sin(t) * cos(q), cos(t), sin(t) * sin(q)); d = V(d[0], d[1] * cos(-.35) - d[2] * sin(-.35) * .0, d[2]); P.append(c + d * r * 1.14); N.append(d)
    W = n + 1; b.add(P, N, [(0, 0)] * len(P), [(j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i) for j in range(m) for i in range(n)], 'plain', H(lid) * .8)
def ear(b, base, d, face, L, w, col, inn, fold=.35, lo=0, tip=None):
    """Ухо-раковина: d — куда растёт, face — куда смотрит раковина, fold — насколько свёрнуто у корня"""
    base, d, face = V(*base), unit(V(*d)), unit(V(*face)); side = unit(np.cross(d, face)); face = unit(np.cross(side, d)); nu, nv = (3, 2) if lo else (8, 6)
    for sg, kc in ((1, inn), (-1, col)):
        P, N, K = [], [], []
        for i in range(nu + 1):
            t = i / nu; wd = w * (sin(pi * min(1, .16 + t * .84)) ** .75) * (.55 + .45 * min(1, t * 3))
            for j in range(nv + 1): u = (j / nv - .5) * 2; a = u * (1.25 * (1 - t) + fold); P.append(base + d * L * t + side * sin(a) * wd / max(.6, sin(1.25 * (1 - t) + fold) if 1.25 * (1 - t) + fold < pi / 2 else 1) * .5 * 1.0 + face * ((1 - cos(a)) * wd * .6 - .002 * sg * L)); N.append(unit(face * cos(a) - side * sin(a)) * sg); K.append(mix(kc, tip or kc, ss(.72, 1, t)) * (.8 + .2 * abs(u) if sg > 0 else 1))
        W = nv + 1; i0 = len(b.p); F = [(i * W + j, i * W + j + 1, (i + 1) * W + j + 1, (i + 1) * W + j) for i in range(nu) for j in range(nv)]; q = np.cross(np.array(P[1]) - P[0], np.array(P[W]) - P[0]) @ N[0]; b.add(P, N, [(0, 0)] * len(P), F if q > 0 else [f[::-1] for f in F], 'plain', 'ffffff'); wd_ = len(b.c[i0]); b.c[i0:] = [list(np.clip(k, 0, 1)) + [1.] * (wd_ - 3) for k in K]
def horn(b, pts, r0, r1, col='b8a488', tip='e8dcc4', seg=9, ridge=0.):
    P = [V(*p) for p in pts]; Q = []; n = len(P)
    for i in range(n - 1):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]; Q += [.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3) for t in (0, .33, .66)]
    Q.append(P[-1]); m = len(Q)
    for i in range(m - 1): a, c = i / (m - 1), (i + 1) / (m - 1); b.cyl(Q[i], Q[i + 1], r0 + (r1 - r0) * a + (ridge * r0 if i % 2 else 0), r0 + (r1 - r0) * c + (ridge * r0 if (i + 1) % 2 else 0), seg, 'bark', list(mix(col, tip, c ** 2)), caps=i == m - 2)

# ---------- виды ----------
# ht — высота плеча, len — от плеча до бедра, cw/ch — полуширина и полувысота груди, wa — живот, nl/na — длина и подъём шеи, nr — толщина шеи у холки и у головы, hl/hw/hh — длина, полуширина, полувысота черепа, mz — морда (ширина, высота, длина доли), leg — толщина ног, foot, ear
S = dict(
 deer=dict(ht=.86, len=.72, cw=.155, ch=.205, wa=.86, nl=.50, na=52, nr=(.115, .062), hl=.30, hw=.068, hh=.078, mz=(.034, .036, .52), leg=.92, foot='hoof', c='a8683a', belly='e6d2b2', dk='4a342a', face='8a5a38', eye='2a1a10', ear=('leaf', .17, .085), tail='scut', dens=1700, fl=.03),
 moose=dict(ht=1.22, len=1.12, cw=.25, ch=.36, wa=.84, nl=.50, na=20, nr=(.23, .15), hl=.62, hw=.105, hh=.125, mz=(.085, .10, .60), leg=1.35, foot='hoof', c='4a3626', belly='6a5440', dk='8a7a66', face='3a2a1e', eye='1a100a', ear=('leaf', .22, .10), tail='stub', hump=.10, dens=1100, fl=.05),
 cow=dict(ht=.88, len=1.12, cw=.29, ch=.36, wa=1.04, nl=.46, na=14, nr=(.22, .15), hl=.46, hw=.115, hh=.13, mz=(.088, .085, .46), leg=1.35, foot='hoof', c='1c1a1a', belly='f0ece4', dk='2a2624', face='1c1a1a', eye='1a100a', ear=('leaf', .19, .10), tail='tuft', patch='f2eee6', dens=1500, fl=.018),
 horse=dict(ht=1.0, len=1.02, cw=.215, ch=.29, wa=.92, nl=.70, na=46, nr=(.205, .098), hl=.54, hw=.095, hh=.125, mz=(.058, .062, .55), leg=1.22, foot='hoof', c='6e3a1e', belly='7a4626', dk='16100e', face='6a381e', eye='1a0e08', ear=('leaf', .15, .06), tail='long', mane='14100e', dens=1500, fl=.016),
 donkey=dict(ht=.74, len=.78, cw=.18, ch=.235, wa=1.0, nl=.44, na=38, nr=(.145, .085), hl=.42, hw=.085, hh=.10, mz=(.056, .058, .50), leg=1.0, foot='hoof', c='8a837c', belly='d8d2c8', dk='4a4440', face='7c756e', eye='1a100a', ear=('long', .27, .085), tail='tuft', mane='3a3430', light='e4ded4', dens=1900, fl=.03),
 goat=dict(ht=.50, len=.50, cw=.125, ch=.165, wa=1.06, nl=.29, na=44, nr=(.085, .058), hl=.25, hw=.058, hh=.066, mz=(.033, .034, .50), leg=.78, foot='hoof', c='ece6da', belly='f6f2ea', dk='5a5048', face='e6dfd2', eye='c8a040', ear=('leaf', .13, .055), tail='scut', beard=1, dens=2600, fl=.045),
 pig=dict(ht=.40, len=.66, cw=.215, ch=.225, wa=1.05, nl=.12, na=4, nr=(.17, .15), hl=.32, hw=.115, hh=.12, mz=(.052, .052, .44), leg=1.05, foot='hoof', c='e0a898', belly='e8b8a8', dk='b87868', face='dc9f90', eye='2a1a14', ear=('flop', .15, .12), tail='curl', snout=1, mud='6a4a34', dens=700, fl=.014),
 boar=dict(ht=.50, len=.70, cw=.185, ch=.255, wa=.86, nl=.14, na=2, nr=(.19, .15), hl=.37, hw=.108, hh=.125, mz=(.05, .052, .50), leg=.98, foot='hoof', c='4a3c32', belly='6a5a4c', dk='1c1614', face='3c302a', eye='2a1208', ear=('tri', .12, .075), tail='tuft', snout=1, tusk=1, hump=.09, bristle='1a1412', dens=2400, fl=.065),
 wolf=dict(ht=.60, len=.60, cw=.118, ch=.175, wa=.74, nl=.27, na=26, nr=(.125, .092), hl=.29, hw=.075, hh=.074, mz=(.036, .038, .52), leg=.86, foot='paw', c='7e7a74', belly='cfc6b8', dk='3a3632', face='8a847a', eye='e0a828', ear=('tri', .115, .07), tail='bush', ruff=1.9, mask='d8d0c2', dens=2600, fl=.07),
 dog=dict(ht=.47, len=.50, cw=.10, ch=.148, wa=.78, nl=.22, na=38, nr=(.088, .066), hl=.235, hw=.066, hh=.064, mz=(.034, .034, .46), leg=.76, foot='paw', c='a87a48', belly='e6d6b8', dk='4a3420', face='9a6e40', eye='5a3214', ear=('flop', .11, .075), tail='plume', mask='ead9bc', dens=2600, fl=.04),
 fox=dict(ht=.32, len=.40, cw=.068, ch=.092, wa=.80, nl=.15, na=30, nr=(.066, .05), hl=.195, hw=.05, hh=.046, mz=(.018, .019, .56), leg=.50, foot='paw', c='c8602a', belly='f2e8da', dk='1e1614', face='c05a28', eye='c88a20', ear=('tri', .098, .062), tail='brush', mask='f4ece0', socks=1, ruff=1.5, dens=5200, fl=.05),
 bear=dict(ht=.70, len=.92, cw=.29, ch=.345, wa=.98, nl=.30, na=4, nr=(.25, .19), hl=.42, hw=.145, hh=.14, mz=(.066, .066, .46), leg=1.9, foot='plant', c='4a3020', belly='5a3c28', dk='2a1a12', face='5e4028', eye='1a0c06', ear=('round', .11, .11), tail='stub', hump=.10, mask='8a6a48', dens=1500, fl=.085),
 cat=dict(ht=.205, len=.255, cw=.05, ch=.062, wa=.92, nl=.075, na=40, nr=(.042, .036), hl=.112, hw=.045, hh=.042, mz=(.019, .017, .34), leg=.36, foot='paw', c='d08a48', belly='f2e4cc', dk='a05c28', face='d08a48', eye='8ab83a', ear=('tri', .05, .042), tail='cat', stripe='9a5424', dens=9000, fl=.022),
 hare=dict(ht=.165, len=.17, cw=.058, ch=.075, wa=1.12, nl=.06, na=48, nr=(.042, .034), hl=.115, hw=.036, hh=.038, mz=(.019, .021, .42), leg=.36, foot='paw', c='9a8262', belly='efe6d4', dk='4a3c2c', face='94805e', eye='3a2010', ear=('long', .145, .042), tail='scut', big=1.7, eartip='1e1814', dens=9000, fl=.026),
 squirrel=dict(ht=.082, len=.092, cw=.030, ch=.036, wa=1.05, nl=.03, na=50, nr=(.024, .02), hl=.062, hw=.0215, hh=.021, mz=(.009, .009, .40), leg=.20, foot='paw', c='b4532a', belly='f6ece0', dk='7a3418', face='a84e28', eye='0c0806', ear=('tri', .034, .017), tail='fan', big=1.5, dens=26000, fl=.013),
 hedgehog=dict(ht=.045, len=.10, cw=.058, ch=.054, wa=1.1, nl=.02, na=-4, nr=(.04, .03), hl=.075, hw=.026, hh=.025, mz=(.008, .008, .56), leg=.20, foot='paw', c='8a7258', belly='b8a084', dk='3a2c20', face='9a8064', eye='0c0806', ear=('round', .018, .02), tail='none', spines=1, dens=0, fl=0),
)
KIDS = dict(deer=('spots', 'f0e2c8'), boar=('lines', 'd8b888'))      # молодняк красит игра: здесь только узор
def skin(k, q, part, q0):
    """Цвет по месту: спина темнее, живот светлый, маска, носки, пятна"""
    c, bl, dk = H(q['c']), H(q['belly']), H(q['dk']); ht, ln = q['ht'], q['len']; sd = sum(map(ord, k)); blob = lambda p: sin(p[2] * 5.3 / ht + 1.7 + sd) * cos(p[1] * 4.7 / ht + p[0] * 3.1 / ht) + .6 * sin(p[2] * 9.1 / ht + p[1] * 6 / ht + 2.2 * np.sign(p[0]))
    def body(p, n):
        w = p + q0; x = mix(c, bl, ss(.15, .75, -n[1])) * (1.0 + .10 * n[1]); x = mix(x, dk, .55 * ss(.72, .98, n[1]) * (abs(w[0]) < q['cw'] * .35)) if not q.get('patch') else x
        if q.get('patch') and part != 'h': x = H(q['patch']) if blob(w) > .15 or n[1] < -.55 else c
        if q.get('patch') and part == 'h': x = H(q['patch']) if abs(w[0]) < q['hw'] * .42 and n[1] > -.2 or p[1] < -9 else c
        if q.get('mud'): x = mix(x, q['mud'], .75 * ss(ht * .85, ht * .45, w[1] + .05 * ht * sin(w[2] * 23)) if part != 'h' else 0)
        if q.get('stripe'): x = mix(x, q['stripe'], .8 * (sin(w[2] * 58 + 5 * abs(w[0]) / q['cw']) > .45) * ss(-.3, .3, n[1]))
        return x
    def legs(p, n, L): t = -p[1] / L; x = mix(c, bl, .35 * ss(.2, .7, -n[0] * 1.0)); x = mix(x, dk if not q.get('patch') else H(q['patch']), ss(.42, .62, t) if q.get('socks') or q['foot'] == 'hoof' else 0 * t); x = H(q['light']) if q.get('light') and t > .45 else x; x = mix(x, q['mud'], .8 * ss(.3, .6, t)) if q.get('mud') else x; return mix(x, H(q['stripe']), .8 * (sin(t * 40) > .5)) if q.get('stripe') else x
    return body, legs
def beast(k, q, lo):
    sf = '_lo' if lo else ''; ht, ln, cw, ch, wa = q['ht'], q['len'], q['cw'], q['ch'], q['wa']; zf, zr = ln / 2, -ln / 2; hm = q.get('hump', 0); T = (650, 420, 150) if lo else (5200, 3600, 1500); vx = ch / (10 if lo else 21)
    j0 = V(0, ht + ch * .30 + hm * .4, zf + ch * .38); body, legs = skin(k, q, 'b', V(0, 0, 0)); b = B(); f = Flesh()
    f.sweep([(ht + ch * .28, zr - ch * .92, cw * .22, ch * .2), (ht + ch * .16, zr - ch * .62, cw * .72, ch * .68), (ht + ch * .10, zr - ch * .1, cw * .90, ch * .90), (ht + ch * .08, zr + ln * .26, cw * wa * .92, ch * .90 * min(1, wa)), (ht - ch * (.02 + max(0, wa - .9) * .5), zr + ln * .52, cw * wa, ch * (.80 + .20 * wa) * min(1.04, wa)), (ht - ch * .04, zf - ln * .16, cw * 1.0, ch * 1.0), (ht + hm * .35, zf + ch * .12, cw * .92, ch * .96 + hm * .4), (ht + ch * .12 + hm * .4, zf + ch * .55, cw * .62, ch * .66), (ht + ch * .22 + hm * .3, zf + ch * .80, cw * .2, ch * .24)])
    for s in (1, -1):
        f.egg((s * cw * .60, ht - ch * .10, zf + ch * .02), (cw * .40, ch * .82, ch * .46), .25); f.egg((s * cw * .58, ht - ch * .08, zr - ch * .05), (cw * .46, ch * .86, ch * .66), -.15); f.egg((s * cw * .5, ht - ch * .55, zf + ch * .42), (cw * .34, ch * .34, ch * .28))
        f.egg((s * cw * .30, ht + ch * .78, zr + ln * .45), (cw * .28, ch * .16, ln * .42))
    if q.get('ruff'): f.egg((0, ht + ch * .05, zf + ch * .55), (cw * 1.0, ch * .92, ch * .55))
    tl = q['tail']; tz, ty = zr - ch * .86, ht + ch * .34
    if tl in ('bush', 'brush', 'plume'):
        k_ = dict(bush=1., brush=1.55, plume=.8)[tl]; f.sweep([(ty, tz + ch * .3, ch * .16, ch * .16), (ty - ch * .25, tz - ch * .25, ch * .24 * k_, ch * .24 * k_), (ty - ch * .95, tz - ch * .72 * k_, ch * .38 * k_, ch * .36 * k_), (ty - ch * 1.65, tz - ch * 1.0 * k_, ch * .30 * k_, ch * .28 * k_), (ty - ch * (2.15 if tl != 'brush' else 2.3), tz - ch * 1.15 * k_, ch * .05, ch * .05)] if tl != 'plume' else [(ty, tz + ch * .3, ch * .14, ch * .14), (ty + ch * .35, tz - ch * .3, ch * .18, ch * .18), (ty + ch * 1.0, tz - ch * .5, ch * .2, ch * .2), (ty + ch * 1.45, tz - ch * .2, ch * .05, ch * .05)], sub=3, seg=12)
    if tl == 'cat': f.sweep([(ty, tz + ch * .3, ch * .20, ch * .2), (ty + ch * .1, tz - ch * .6, ch * .17, ch * .17), (ty - ch * .5, tz - ch * 1.8, ch * .16, ch * .16), (ty - ch * .1, tz - ch * 3.0, ch * .15, ch * .15), (ty + ch * .8, tz - ch * 3.5, ch * .12, ch * .12)], sub=4, seg=9)
    if tl == 'fan': f.sweep([(ty, tz + ch * .4, ch * .2, ch * .2), (ty + ch * .1, tz - ch * .5, ch * .5, ch * .42), (ty + ch * 1.6, tz - ch * 1.1, ch * .78, ch * .62), (ty + ch * 3.2, tz - ch * .9, ch * .85, ch * .66), (ty + ch * 4.2, tz - ch * 1.4, ch * .6, ch * .5), (ty + ch * 4.3, tz - ch * 2.0, ch * .1, ch * .1)], sub=4, seg=12)
    if tl in ('scut', 'stub'): f.egg((0, ty - ch * .10, tz - ch * .02), (cw * (.32 if tl == 'scut' else .2), ch * .36, ch * .2), .3)
    if tl == 'tuft' or tl == 'long': f.sweep([(ty + ch * .1, tz + ch * .35, ch * .11, ch * .11), (ty - ch * .1, tz - ch * .06, ch * .085, ch * .085), (ty - ch * 1.0, tz - ch * .12, ch * .055, ch * .055), (ty - ch * 1.7, tz - ch * .08, ch * .045, ch * .045)], sub=3, seg=8)
    def bcol(p, n):
        x = body(p, n); back = p[2] < tz + ch * .1
        if tl == 'brush' and back: x = mix(x, 'f6f0e8', ss(ty - ch * 1.55, ty - ch * 1.75, p[1]))
        if tl == 'bush' and back: x = mix(x, q['dk'], ss(ty - ch * 1.3, ty - ch * 1.8, p[1]))
        if k == 'deer' and p[2] < zr - ch * .55 and p[1] > ht - ch * .7: x = mix(x, 'f4ece0', ss(.2, .6, -n[2]))
        if q.get('spines'): x = mix(q['dk'], q['belly'], ss(.1, .6, -n[1]))
        return x
    M = paint(b, f.melt(vx, 3 if lo else 7, T[0]), bcol, 3); grow = lambda p, n: V(p[0] * .1, -.55, -1) if p[2] > tz else V(0, -1.2, -.4) if tl != 'fan' else V(0, 1, -.3)
    if not lo and q['dens']: fur(b, M, q['dens'] * .55, q['fl'], grow, 5, lambda p, n: (1.0 if n[1] > -.5 else 1.25) * (q.get('ruff', 1) if p[2] > zf + ch * .1 else 1) * (1.6 if p[2] < tz and tl in ('bush', 'brush', 'plume', 'fan') else 1))
    r = random.Random(9); hair = lambda b, p, d, l, w, col, n=V(0, 0, 1): b.add([p - unit(np.cross(d, n)) * w, p + unit(np.cross(d, n)) * w, p + unit(d) * l], [n] * 3, [(0, 0)] * 3, [(0, 1, 2), (0, 2, 1)], 'plain', list(np.clip(H(col) * r.uniform(.8, 1.3), 0, 1)))
    if tl == 'tuft': [hair(b, V(r.uniform(-.02, .02), ty - ch * r.uniform(1.5, 1.8), tz - ch * .08), V(r.uniform(-.2, .2), -1, r.uniform(-.2, .15)), ch * r.uniform(.4, .8), ch * .04, q['dk']) for _ in range(6 if lo else 40)]
    if tl == 'long': [hair(b, V(r.uniform(-.03, .03), ty - ch * r.uniform(.05, 1.5), tz - ch * r.uniform(.02, .16)), V(r.uniform(-.12, .12), -1, r.uniform(-.25, .05)), ch * r.uniform(1.2, 2.0), ch * .05, q['mane'], unit(V(r.uniform(-1, 1), 0, -1))) for _ in range(18 if lo else 150)]
    if tl == 'curl': horn(b, [(0, ty, tz + ch * .1), (ch * .08, ty + ch * .12, tz - ch * .12), (0, ty + ch * .26, tz - ch * .2), (-ch * .1, ty + ch * .12, tz - ch * .26), (0, ty, tz - ch * .32), (ch * .06, ty + ch * .1, tz - ch * .4)], ch * .055, ch * .025, q['c'], q['c'], 6)
    if q.get('bristle'): top_ = lambda z: max([v[1] for v in M[0] if abs(v[2] - z) < ch * .12 and abs(v[0]) < cw * .4] or [ht]); [hair(b, V(r.uniform(-.03, .03), top_(z) - .012, z), V(r.uniform(-.2, .2), 1, -.9), ch * r.uniform(.3, .55), .008, q['bristle'], V(1, 0, 0)) for z in np.linspace(zr, zf + ch * .4, 14 if lo else 150)]
    if q.get('spines'):
        for _ in range(170 if lo else 900):
            a, t = r.uniform(-pi * .56, pi * .56), r.uniform(-.98, 1.0); w = math.sqrt(max(0, 1 - t * t * .92)); n = unit(V(sin(a), cos(a) * 1.0, t * .75)); p = V(sin(a) * cw * w * 1.06, ht + ch * .06 + cos(a) * ch * w * 1.02, t * (ln * .5 + ch * .7)); d = unit(n + V(0, 0, -.55) + V(r.uniform(-.25, .25), r.uniform(-.2, .2), r.uniform(-.25, .25))); l = .027 * r.uniform(.75, 1.2); c0 = mix('2e2218', 'e8dcc0', r.random() * .5); b.cyl(p - d * .004, p + d * l * .75, .0017 if not lo else .003, .0013 if not lo else .002, 3, 'plain', list(c0), caps=False); b.cyl(p + d * l * .75, p + d * l, .001 if not lo else .002, .0002, 3, 'plain', list(mix('f0e6d0', c0, .2)), caps=False)
    if k == 'cow' and not lo: orb(b, (0, ht - ch * 1.05, zr + ln * .14), ch * .3, 'e0a898', 14, 'plain', (1.1, .8, 1.1)); [b.cyl((s * ch * .13, ht - ch * 1.24, zr + ln * .14 + z), (s * ch * .15, ht - ch * 1.42, zr + ln * .14 + z), .016, .011, 7, 'plain', 'd08a7c') for s in (1, -1) for z in (-.05, .05)]
    b.meta = dict(noground=1, j=[[round(float(v), 4) for v in j0], [round(cw * .56, 4), round(ht - ch * .22, 4), round(zf, 4)], [round(cw * .56, 4), round(ht - ch * .16, 4), round(zr - ch * .06, 4)]]); b.done(k + '_b' + sf)
    # ---------- шея и голова ----------
    b = B(); f = Flesh(); nl, na = q['nl'], radians(q['na']); r0, r1 = q['nr']; hl, hw, hh = q['hl'], q['hw'], q['hh']; mw, mh, ml = q['mz']; N0 = V(0, sin(na), cos(na)) * nl; hp = radians(-24 if q['na'] > 30 else -16 if q['na'] > 10 else -20); ax = V(0, sin(hp), cos(hp)); up = V(0, cos(hp), -sin(hp)); at = lambda t, u=0, x=0: N0 + ax * hl * t + up * hh * u + V(x, 0, 0)
    f.sweep([(-ch * .12, -ch * .42, r0 * .72, r0 * .95), (0, 0, r0 * .92, r0 * 1.18), (N0[1] * .5, N0[2] * .5, (r0 + r1) / 2 * .86, (r0 + r1) / 2 * 1.06), (N0[1] * .92, N0[2] * .92, r1 * .88, r1 * 1.04), (N0[1] + hh * .1, N0[2] + hl * .12, r1 * .6, r1 * .6)])
    row = lambda t, dy, x, y: (*(at(t, dy)[1:]), x, y); sk = 1 - ml
    f.sweep([row(-.10, .0, hw * .5, hh * .5), row(.04, .06, hw * .92, hh * .92), row(sk * .52, .12, hw * 1.0, hh * 1.0), row(sk * .86, .0, hw * .80, hh * .84), row(sk + ml * .30, -.16, mw + (hw - mw) * .30, mh + (hh - mh) * .28), row(sk + ml * .72, -.26, mw * 1.0, mh * 1.0), row(.97, -.30, mw * .92, mh * .88), row(1.02, -.32, mw * .4, mh * .4)])
    for s in (1, -1): f.egg(at(sk * .45, -.35, s * hw * .55), (hw * .42, hh * .55, hl * .16), hp); f.egg(at(sk * .72, .52, s * hw * .55), (hw * .30, hh * .22, hl * .10), hp); f.egg(at(.93, -.26, s * mw * .55), (mw * .42, mh * .55, hl * .07), hp)
    if q.get('mane') or q['foot'] == 'hoof' and k in ('horse', 'moose', 'donkey'): f.egg(at(sk + ml * .55, -.12), (mw * .62, mh * .5, hl * .22), hp)
    if k == 'moose': f.egg(at(.90, -.10), (mw * .95, mh * .95, hl * .13), hp); f.sweep([(N0[1] - .12, N0[2] - .02, .05, .05), (N0[1] - .26, N0[2] - .02, .045, .05), (N0[1] - .40, N0[2] + .01, .012, .012)], sub=3, seg=8)
    if q.get('ruff'): f.egg((N0[1] * 0, N0[1] * .45 - r0 * .2, N0[2] * .55), (r0 * 1.12, r0 * 1.2, r0 * .95), na)
    hb = skin(k, q, 'h', j0)[0]; dkn = H('16110f') if q['foot'] != 'hoof' else H(q['dk']); noseT = at(1.02, -.2)
    def hcol(p, n):
        t = (p - N0) @ ax / hl; u = (p - N0) @ up / hh; x = mix(hb(p, n), q['face'], ss(-.1, .3, t)); x = mix(x, q['mask'], ss(-.02, -.35, u) * ss(.2, .45, t)) if q.get('mask') else x
        if t < 0 and q['belly'] and not q.get('patch'): x = mix(x, q['belly'], .7 * ss(.35, .85, -n[1] + .4 * n[2]) * (1 if q['na'] > 10 else .3))
        if k in ('horse', 'moose', 'donkey', 'cow', 'deer', 'goat'): x = mix(x, dict(horse='2a1a14', moose='6a5a4a', donkey='ece6da', cow='c89a8c', deer='2a1e18', goat='d8c4b0')[k], ss(.80, .93, t))
        if q.get('snout'): x = mix(x, 'd08878' if k == 'pig' else '3a2c26', ss(.93, .99, t))
        if q['foot'] in ('paw', 'plant') and t > .93 and u > -.42: x = mix(x, '120e0c', ss(.95, 1.0, t))
        if k == 'horse' and abs(p[0]) < hw * .28 and u > .2 and .1 < t < .75: x = H('efe8dc')
        return x
    M = paint(b, f.melt(min(vx, hh / (5 if lo else 11)), 2 if lo else 5, T[1]), hcol, 4)
    if not lo and q['dens']: fur(b, M, q['dens'] * .5, q['fl'], lambda p, n: V(p[0] * .2, -.35, -1) if (p - N0) @ ax > 0 else V(0, -1, -.35), 6, lambda p, n: (lambda t: .45 * (1 - ss(.35, .75, t)) if t > .0 else q.get('ruff', 1) * .9)((p - N0) @ ax / hl))
    es, et = (.86, sk * .74) if q['foot'] == 'hoof' or k in ('hare', 'squirrel', 'hedgehog') else (.66, sk * .90); er = max(.0034, hh * (.155 if q['foot'] == 'hoof' else .175) * (1.45 if k in ('hare', 'squirrel', 'cat', 'hedgehog') else 1) * (.72 if k in ('bear', 'pig', 'boar', 'cow', 'moose') else 1)); kd = q['ear']
    for s in (1, -1):
        eye(b, at(et, .30, s * hw * es), er, s, q['eye'], q['face'], lo); eb = at(sk * .10, .62, s * hw * .62); L_, w_ = kd[1], kd[2]
        if kd[0] == 'leaf': ear(b, eb, (s * 1.0, .55, -.30) if k not in ('horse',) else (s * .28, 1, .05), (s * .35, .1, 1), L_, w_, q['c'], mix(q['belly'], 'c8a090', .35), .35, lo)
        elif kd[0] == 'long': ear(b, eb, (s * .30, 1, -.38), (s * .55, .1, 1), L_, w_, q['c'], 'd8b8a4', .75, lo, q.get('eartip', q['dk']))
        elif kd[0] == 'tri': ear(b, eb, (s * .30, 1, .02), (s * .32, .0, 1), L_, w_, q['dk'] if k == 'fox' else q['c'], mix(q['belly'], 'c8a090', .4), .25, lo)
        elif kd[0] == 'round': ear(b, eb, (s * .75, 1, 0), (s * .25, 0, 1), L_, w_, q['c'], q['dk'], .5, lo)
        else: ear(b, eb + V(0, hh * .1, 0), (s * .8, -.35, .75) if k == 'pig' else (s * .9, -.75, .25), (s * .5, .6, .4), L_, w_, 'd0a090' if k == 'dog' else q['c'], q['dk'] if k == 'dog' else 'd0a090', .3, lo)
        nz = at(.985, -.16, s * mw * .42)
        if not lo: orb(b, nz, mw * .20, '0c0806', 8, 'paint', (1, .8, .7)); P_ = [at(t, u, s * x) for t, u, x in ((1.0, -.62 * mh / hh - .2, mw * .15), (.94, -.60 * mh / hh - .28, mw * .72), (sk + ml * .55, -.55 * mh / hh - .30, mw * 1.02), (sk + ml * .22, -.50 * mh / hh - .22, mw * 1.05 + (hw - mw) * .32))]; b.tube(P_, mw * .035, 5, 'paint', '1a100c')
        if k == 'deer': A = lambda x, y, z: at(sk * .12, .85, s * .03) + V(s * x, y, z); horn(b, [A(0, 0, 0), A(.05, .13, -.05), (A(.13, .28, -.06)), A(.17, .44, .02), A(.13, .56, .08)], .016, .005, '7a5c40', 'e0d0b0', 5 if lo else 9, .12); [horn(b, [A(*a_), A(*((np.array(a_) + c_) / 2 + V(0, -.01, .01))), A(*c_)], .010, .003, '8a6a4a', 'e8dcc4', 4 if lo else 7) for a_, c_ in (((.03, .08, -.03), (.05, .16, .13)), ((.10, .22, -.06), (.07, .34, .08)), ((.16, .36, -.02), (.26, .46, -.08)), ((.17, .44, .02), (.22, .57, .0)))]
        if k == 'moose':
            A = lambda x, y, z: at(sk * .15, .8, s * .05) + V(s * x, y, z); horn(b, [A(0, 0, 0), A(.10, .05, -.02), A(.22, .06, 0)], .035, .032, '8a6e50', 'a88c68', 6 if lo else 10)
            n_ = 11; P_ = [A(.20, .02, .10), A(.20, .10, -.08)] + [A(.26 + .34 * sin(pi * i / (n_ - 1)) ** .8 + (.10 if i % 2 else 0), .06 + .30 * i / (n_ - 1) + (.06 if i % 2 else 0) * i / n_, .26 - .46 * i / (n_ - 1)) for i in range(n_)]; F_ = [(0 if i < n_ // 2 else 1, 2 + i, 3 + i) for i in range(n_ - 1)] + [(0, 2 + n_ // 2, 1)]
            for g in (1, -1): b.add([p_ + V(0, .008 * g, 0) for p_ in P_], [unit(V(-s * .45, 1, 0)) * g] * len(P_), [(0, 0)] * len(P_), F_ + [f_[::-1] for f_ in F_], 'bark', 'b09470')
        if k == 'cow': horn(b, [at(sk * .06, .75, s * hw * .55), at(sk * .02, .95, s * hw * 1.35), at(sk * .16, 1.55, s * hw * 1.75), at(sk * .30, 2.0, s * hw * 1.62)], .026, .006, 'd8ccb4', '3a322c', 5 if lo else 9)
        if k == 'goat': horn(b, [at(sk * .20, .8, s * .020), at(.0, 2.0, s * .032), at(-.35, 2.9, s * .05), at(-.75, 3.0, s * .075), at(-1.0, 2.5, s * .085)], .017, .005, '6a5c4c', '9a8a74', 5 if lo else 9, .18)
        if q.get('tusk'): horn(b, [at(.88, -.52, s * mw * .85), at(.92, -.45, s * mw * 1.35), at(.90, .05, s * mw * 1.55)], .011, .003, 'e8dcc0', 'fffaf0', 7)
        if not lo and k in ('cat', 'fox', 'hare', 'wolf', 'squirrel', 'hedgehog'): [b.cyl(at(.90, -.30 - .10 * i, s * mw * .8), at(.84, -.35 - .30 * i, s * mw * (3.2 if k != 'wolf' else 2.2)), .0004 + hh * .004, .0002, 3, 'plain', 'e8e4dc', caps=False) for i in range(3)]
    if q.get('snout') and not lo: orb(b, at(1.015, -.30), mw * .98, 'd88f80' if k == 'pig' else '4a3832', 14, 'plain', (1, .92, .22)); [orb(b, at(1.045, -.26, s * mw * .36), mw * .17, '3a1c16', 8, 'paint', (.8, 1.2, .5)) for s in (1, -1)]
    if q.get('mane'):
        up_ = unit(np.cross(V(1, 0, 0), unit(N0))); up_ = up_ if up_[1] > 0 else -up_; long = k == 'horse'
        for i in range(24 if lo else (260 if long else 170)): t = r.random() ** .9 * 1.1 - .06; p = N0 * t + up_ * (r0 + (r1 - r0) * t) * (1.02 if t < 1 else .9); s = 1 if long and r.random() < .8 else r.choice((1, -1)); hair(b, p + V(s * r.uniform(0, .02), 0, 0), V(s * .75, -.9, -.15) if long else V(s * .16, 0, 0) + up_ * 1.0, (r.uniform(.16, .30) if long else r.uniform(.05, .085)), .016 if long else .009, q['mane'], unit(V(s, .35, 0)))
        if long: [hair(b, at(sk * .12, .9, r.uniform(-.02, .02)), V(r.uniform(-.25, .25), -.55, 1), r.uniform(.12, .2), .013, q['mane'], V(0, 1, .4)) for _ in range(4 if lo else 34)]
    if q.get('beard'): [hair(b, at(sk + ml * .25, -.95, r.uniform(-.012, .012)) + ax * r.uniform(-.02, .03), V(r.uniform(-.1, .1), -1, .1), r.uniform(.07, .13), .006, 'e8e0d0') for _ in range(5 if lo else 50)]
    b.meta = dict(noground=1); b.done(k + '_h' + sf)
    # ---------- ноги ----------
    for part, piv, back in (('_f', ht - ch * .22, 0), ('_r', ht - ch * .16, 1)):
        b = B(); f = Flesh(); L = piv; w = q['leg'] * (q.get('big', 1) ** .5 if back else 1); hoof = q['foot'] == 'hoof'; g = lambda y, z, a, c_: (-L * y, L * z, .052 * w * a, .052 * w * c_)
        if not back: rows = [g(-.16, -.02, .55, 1.4), g(.0, .0, 1.35, 1.95), g(.22, .03, 1.0, 1.35), g(.44, .015, .66, .78), g(.52, .015, .70, .80), g(.60, .0, .50, .56), g(.80, -.005, .44, .48), g(.88, .012, .56, .62)]
        else: k_ = q.get('big', 1); rows = [g(-.18, -.02, .6, 1.7), g(.0, .0, 1.6 * k_ ** .5, 2.7 * k_ ** .35), g(.20, .05, 1.2 * k_ ** .5, 1.9 * k_ ** .5), g(.40, -.06, .70, .92), g(.50, -.125, .60, .84), g(.62, -.105, .48, .56), g(.80, -.05, .44, .48), g(.88, -.02, .56, .62)]
        zt = L * (.012 if not back else -.02)
        if hoof: rows += [(-L * .93, zt + L * .025, .052 * w * .52, .052 * w * .56), (-L * .965, zt + L * .035, .052 * w * .50, .052 * w * .55)]
        else: fl = (1.5 if q['foot'] == 'paw' else 2.1) * (1.9 if back and k in ('hare', 'squirrel') else 1); rows += [(-L * .945, zt + L * .02, .052 * w * .78, .052 * w * .72)]; f.egg((0, -L * .962, zt + .052 * w * fl * .55), (.052 * w * .92, L * .036, .052 * w * fl)); [f.egg((x * .052 * w * .55, -L * .968, zt + .052 * w * fl * 1.35), (.052 * w * .30, L * .030, .052 * w * .55)) for x in (-1.05, -.35, .35, 1.05)]
        f.sweep(rows, seg=14); T_ = f.melt(max(.0016, .052 * w * (.20 if not lo else .42)), 2 if lo else 4, T[2]); M = paint(b, T_, lambda p, n: legs(p, n, L), 7 + back)
        if not lo and q['dens']: fur(b, M, q['dens'] * .5, q['fl'] * .8, lambda p, n: V(0, -1, -.15), 8 + back, lambda p, n: 1. if p[1] > -L * .55 else .45 if p[1] > -L * .88 else 0)
        rh = .052 * w
        if hoof:
            for s in (1, -1) if k not in ('horse', 'donkey') else (0,):   # копыто: у парнокопытных две половины
                x = s * rh * .36; a0, a1 = rh * (.36 if s else .66), rh * (.42 if s else .82); b.cyl((x, -L * .955, zt + L * .035), (x, -L, zt + L * .035 + rh * .30), a0, a1, 7 if lo else 12, 'paint', '2a201a' if k != 'pig' else '8a6a5c')
        elif not lo:
            for x in (-1.05, -.35, .35, 1.05): p = V(x * rh * .55, -L * .972, zt + rh * fl * 1.35 + rh * .42); b.cyl(p, p + V(0, -L * .018, rh * (.35 if q['foot'] == 'paw' else .75)), rh * .11, rh * .02, 6, 'paint', '1a1412' if k != 'bear' else 'c8b898')
        b.meta = dict(noground=1); b.done(k + part + sf)
# ---------- птичий двор: собирается птичьим генератором, делится на свои части ----------
YARD = dict(
 hen=dict(tup=.85, L=.44, fat=.52, neck=.05, up=.10, hd=.052, bk=(.022, .015, .25), leg=.11, tail=(.10, 'fan'), span=.5, ch=.13, pt=.1, back='a05a2a', belly='c08048', cap='b0602a', cheek='b0602a', wing='944c22', tip='34221a', tl='26241f', beak='e0b040', feet='e0b040', eye='e08020', streak='5a3018'),
 parrot=dict(L=.40, fat=.42, neck=.02, up=.05, hd=.062, bk=(.026, .026, 1.1), leg=.03, tail=(.20, 'long'), span=.6, ch=.12, pt=.3, back='2e8a34', belly='6ab83a', cap='3a9a3a', cheek='e8d24a', wing='267a3a', tip='1c4a8a', tl='c0301e', beak='d8d0b8', feet='6a625a', eye='f0e8d0', bars='2a5ab0'))
def poultry(k, q, lo):
    import fowl; fowl.LO = lo; i0 = len(kit.OUT); fowl.bird('t_' + k, q); sf = '_lo' if lo else ''; D = {n.split('_')[2]: b for n, b in kit.OUT[i0:]}; del kit.OUT[i0:]
    def cp(b, src, mv=(0, 0, 0), keep=None):
        n0 = len(b.p); P = np.array(src.p); F = [f for f in src.f if keep is None or all(keep(P[i]) for i in f)]; b.add(P + V(*mv), src.n, src.uv, F, 'plain', 'ffffff'); b.c[n0:] = [list(c) for c in src.c]; b.l[n0:] = list(src.l)
    hd = D['b'].meta['hd']; hr = q['hd'] * .5
    if k == 'hen':
        H_ = np.array(D['h'].p); top = H_[H_[:, 1].argmax()]; [orb(D['h'], (0, top[1] + .004 + .008 * sin(i / 5 * pi), top[2] + .024 - i * .011), .011 + .004 * sin(i / 5 * pi), 'c02818', 6 if lo else 10, 'plain', (.35, 1.1, .8)) for i in range(6)]; [orb(D['h'], (s * .008, top[1] - hr * 1.75, top[2] + .026), .012, 'c83020', 6 if lo else 10, 'plain', (.4, 1.3, .7)) for s in (1, -1)]
        L_ = np.array(D['l'].p); pv = L_[L_[:, 0] > 0]; hx, hy = float(pv[:, 0].mean()), float(pv[:, 1].max()); b = B(); cp(b, D['b']); cp(b, D['f']); b.meta = dict(noground=1, j=[[0, hd[1], hd[2]], [round(hx, 4), round(hy, 4), round(float(pv[:, 2].mean()) * .3, 4)], [.01, round(hy + .06, 4), 0]]); b.done('hen_b' + sf)
        b = B(); cp(b, D['h']); b.meta = dict(noground=1); b.done('hen_h' + sf); b = B(); cp(b, D['l'], (-hx, -hy, -float(pv[:, 2].mean()) * .3), lambda p: p[0] > 0); b.meta = dict(noground=1); b.done('hen_f' + sf); b = B(); orb(b, (0, 0, 0), .02, q['wing'], 6, 'plain'); b.meta = dict(noground=1); b.done('hen_r' + sf)
    elif not lo:
        b = B(); [cp(b, D[x], (0, hd[1], hd[2]) if x == 'h' else (0, 0, 0)) for x in 'bhfl']; b.meta = dict(noground=1); b.done(k)
def stable(l=1):
    """Хлев: сруб с сеновалом сзади, спереди навес, под ним кормушка и корыто. l — уровень: 2 обшит и утеплён, 3 с крышей из железа и фонарём"""
    b = B(); r = random.Random(4); W, D = 3.2, 1.6; H1 = 2.5; wood = (('8a6038', '7c5430', '966a40'), ('a4683c', '985e34', 'b07444'), ('8c3c2c', '7e3426', '984636'))[l - 1]; pl = lambda a, c, col=None: b.box(a, c, 'planks', col or r.choice(wood), .012)
    for i in range(9): y = i * H1 / 9; dy = H1 / 9 - .012; j = r.uniform(-.015, .015); pl((-W, y, -D + j), (W, y + dy, -D + .09 + j)); [pl((x - .045, y, -D), (x + .045, y + dy, D)) for x in (-W + .045, W - .045)]; [pl((x0, y, D - .09), (x1, y + dy, D)) for x0, x1 in ((-W, -2.0), (-.7, .7), (2.0, W)) if y < 1.95 or 1]
    for x in (-1.35, 1.35): pl((x - .66, 0, D - .05), (x + .66, 1.05, D - .01), '5a4028'); [pl((x + k * .3 - .03, .1, D), (x + k * .3 + .03, 1.0, D + .03), '6e5034') for k in (-1.7, -.6, .6, 1.7)]; b.cyl((x - .62, .15, D + .03), (x + .6, .95, D + .03), .03, .03, 6, 'planks', '6e5034')
    for x in (-3.0, 0, 3.0): b.cyl((x, 0, D + 2.0), (x, 2.25, D + 2.0), .075, .065, 10, 'bark', '8a6a48'); b.cyl((x, 1.75, D + 2.0), (x, 2.42, D + 1.4), .04, .04, 7, 'bark', '8a6a48')
    b.cyl((-3.3, 2.3, D + 2.0), (3.3, 2.3, D + 2.0), .06, .06, 9, 'bark', '7a5c3e'); lay, c1 = (('shingle', '8a7460'), ('shingle', '6a4a3a'), ('corrug', '7a8c94'))[l - 1]
    for z0, y0, z1, y1 in ((D + 2.35, 2.28, 0, 3.75), (-D - .4, 2.42, 0, 3.75)): sl = V(0, y1 - y0, z1 - z0); b.patch((-W - .35, y0, z0), (2 * W + .7, 0, 0), tuple(sl), lay, c1, both=True); b.patch((-W - .35, y0 - .07, z0), (2 * W + .7, 0, 0), tuple(sl), 'planks', '6a5038', both=True)
    b.box((-W - .38, 3.70, -.12), (W + .38, 3.80, .12), 'planks', '5a4430', .02)
    for s in (1, -1): b.add([(s * W, H1, -D), (s * W, H1, D), (s * W, 3.68, 0)], [(s, 0, 0)] * 3, [(0, 0), (2, 0), (1, .8)], [(0, 1, 2) if s < 0 else (2, 1, 0)], 'planks', wood[0]); b.add([(s * W, H1, -D), (s * W, H1, D), (s * W, 3.68, 0)], [(-s, 0, 0)] * 3, [(0, 0), (2, 0), (1, .8)], [(2, 1, 0) if s < 0 else (0, 1, 2)], 'planks', wood[0])
    # кормушка с сеном, корыто с водой, тюки, вилы
    b.box((-2.9, .35, D + .35), (-.5, .42, D + .85), 'planks', '7a5c3e', .015); [b.box((-2.9, .42, z), (-.5, .72, z + .05), 'planks', '86663f', .012) for z in (D + .33, D + .84)]; [b.box((x, 0, D + .38), (x + .08, .36, D + .82), 'planks', '6a5036', .01) for x in (-2.8, -.7)]
    for i in range(240): x, z = r.uniform(-2.85, -.55), D + r.uniform(.38, .82); a = r.uniform(0, 6.3); q = r.uniform(.12, .26); b.cyl((x, r.uniform(.55, .78), z), (x + q * cos(a), r.uniform(.66, .9), z + q * .5 * sin(a)), .006, .004, 3, 'fabric', r.choice(('d8b860', 'c8a448', 'e0c878')), caps=False)
    b.box((.7, 0, D + .35), (2.7, .48, D + .95), 'planks', '6a5440', .02); b.box((.78, .40, D + .42), (2.62, .46, D + .88), kit.GLASS, '4a7a90', .004)
    for x, y, z in ((2.35, 0, -.2), (2.35, .5, -.25), (1.35, 0, -.6)): b.box((x - .5, y, z - .33), (x + .5, y + .5, z + .33), 'fabric', 'c8a040', .05)
    for i in range(130): x, z = r.uniform(-3, 3), D + r.uniform(.2, 2.3); a = r.uniform(0, 6.3); b.cyl((x, .015, z), (x + .22 * cos(a), .03, z + .22 * sin(a)), .007, .005, 3, 'fabric', r.choice(('c8a850', 'b89440')), caps=False)
    b.cyl((3.02, .0, D + .5), (2.9, 1.55, D + .12), .018, .018, 7, 'planks', 'a8845a'); [b.cyl((2.9 + k * .05, 1.5, D + .13), (2.88 + k * .06, 1.85, D + .06), .008, .004, 5, 'rust', '8a8c8e') for k in (-1, 0, 1)]
    if l > 1:
        for x in np.arange(-W + .2, W, .42): b.box((x - .05, 0, -D - .04), (x + .05, H1, -D), 'planks', 'd8ccb4', .008)
    if l > 2: b.cyl((0, 2.3, D + 1.95), (0, 2.0, D + 1.95), .01, .01, 5, 'rust', '3a3a3a'); b.box((-.10, 1.72, D + 1.85), (.10, 2.0, D + 2.05), kit.LAMP, 'ffc860', .02)
    b.meta = dict(box=[6.6, 3.3], h=3.8); b.done('stable' + ('' if l == 1 else str(l)))
if __name__ == '__main__':
    out, *only = sys.argv[sys.argv.index('--') + 1:]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; kit.OUT.clear()
    for k, q in S.items():
        if not only or k in only:
            for lo in (0, 1): beast(k, q, lo)
            print(k, [sum(len(f) - 2 for f in b.f) for a, b in kit.OUT if a.split('_')[0] == k], flush=True)
    if not only or 'stable' in only: [stable(l) for l in (1, 2, 3)]
    for k, q in YARD.items():
        if not only or k in only: [poultry(k, q, lo) for lo in (0, 1)]
    for a, b in kit.OUT:
        if not a.startswith('stable'): b.c = [[v * (.3 * c[0] + .55 * c[1] + .15 * c[2] + .02) ** .3 * 1.02 for v in c[:3]] + list(c[3:]) for c in b.c]      # солнце в игре яркое, средние тона темнее
    bake_and_save(out, True, own=True)
