# Снаряжение, посаженное на настоящую поверхность тела (fit_m.npz снимает tools/fit.py). Тёзки из kit17 и kit30 убраны.
# Куда ложится ремень, решает луч: из середины тела наружу до последней ткани; потом ремень натягивается, чтобы не повторял складки.
# blender -b -t 2 --factory-startup -P tools/blender/gear2.py -- C:/zombi-game/game/3d/kit51
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, contextlib, numpy as np
import kit
from kit import B, C, norm, bake_and_save, GLASS
from herd import orb, mix
from wear import P0
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin, cos, pi, radians
V = lambda *a: np.array(a, float); UP = V(0, 1, 0)
_D = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fit_m.npz')); _P, _F, _K = _D['p'].astype(float), _D['f'], _D['k']
def tree(parts, keep=None):
    f = _F[np.isin(_K, parts)]; f = f[keep(_P[f].mean(1))] if keep else f; return BVHTree.FromPolygons([tuple(p) for p in _P], [tuple(int(i) for i in t) for t in f])
TORSO = tree((1, 2), lambda c: (np.abs(c[:, 0]) < .225) & (c[:, 1] > .86)); LEGS = tree((2,)); ARMS = tree((0, 1)); FACE = tree((0,), lambda c: c[:, 1] > 1.5); HEAD = tree((0, 4), lambda c: c[:, 1] > 1.56); NECK = tree((0, 1), lambda c: (c[:, 1] > 1.36) & (np.abs(c[:, 0]) < .2))
def out(T, c, d, rmax):
    """Последняя ткань на луче из середины наружу: (расстояние, нормаль)"""
    d = norm(V(*d)); o = V(*c); r = 0; got = None
    for _ in range(12):
        h = T.ray_cast(Vector(o), Vector(d), rmax - r)
        if h[0] is None: break
        r += h[3]; n = V(*h[1]); got = (r, n if n @ d > 0 else -n); o = V(*c) + d * (r + 1e-4); r += 1e-4
    return got
def taut(R, close, k=4):
    """Натянуть: точка не глубже середины соседей"""
    R = list(R); n = len(R)
    for _ in range(k): R = [max(R[i], ((R[i - 1] if i or close else R[i]) + (R[(i + 1) % n] if i < n - 1 or close else R[i])) / 2) for i in range(n)]
    return R
def lay(T, C_, D, rmax, off=.004, close=False, k=4):
    """Линия по телу. C_ — середина (одна или по точкам), D — направления. Возвращает точки и наружные нормали"""
    n = len(D); C_ = [V(*C_)] * n if np.ndim(C_) == 1 else [V(*c) for c in C_]; H = [out(T, C_[i], D[i], rmax) for i in range(n)]; R = [h[0] if h else None for h in H]
    for i in range(n):
        if R[i] is None: j = next((j for q in range(1, n) for j in ((i - q) % n, (i + q) % n) if H[j]), None); R[i] = H[j][0] if j is not None else rmax * .7
    R = taut(R, close, k); return [C_[i] + norm(V(*D[i])) * (R[i] + off) for i in range(n)], [norm(V(*d)) for d in D]
def ribbon(b, P, N, w, t, layer='fabric', col='3a2c1e', close=False, uv=(3., .5), cols=None):
    """Ремень со скруглёнными краями: w — полуширина, t — толщина"""
    n = len(P); PR = [(-1, -.004, -1, 0), (-1, t * .6, -.8, .5), (-.8, t, -.3, 1), (.8, t, .3, 1), (1, t * .6, .8, .5), (1, -.004, 1, 0)]; m = len(PR); X, NN, UV, K, s = [], [], [], [], 0
    for i in range(n + (1 if close else 0)):
        i0 = i % n; a, c = P[(i0 - 1) % n] if close or i0 else P[i0], P[(i0 + 1) % n] if close or i0 < n - 1 else P[i0]; d = norm(c - a); o = norm(N[i0] - d * (N[i0] @ d)); u = norm(np.cross(o, d)); s += np.linalg.norm(P[i0] - P[i0 - 1]) if i else 0
        for su, h, nu, no in PR: X.append(P[i0] + u * w * su + o * h); NN.append(norm(u * nu + o * no)); UV.append((s * uv[0], su * uv[1] * w * 3)); K.append(C(cols[i0] if cols else col))
    F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - (0 if close else 1)) for j in range(m - 1)]; put(b, X, NN, UV, F, layer, K)
def put(b, X, NN, UV, F, layer, K):
    a = np.cross(X[F[0][1]] - X[F[0][0]], X[F[0][2]] - X[F[0][0]]); i0 = len(b.p); b.add(X, NN, UV, F, layer, 'ffffff'); wd = len(b.c[i0]); b.c[i0:] = [list(np.asarray(k)[:3]) + [1.] * (wd - 3) for k in K]
def shell(b, G, NG, t, layer, col, uvs=2., tint=None):
    """Панцирь по сетке точек G[строка][столбец]: лицо и толщина по краю"""
    h, w = len(G), len(G[0]); X = [G[j][i] + NG[j][i] * t for j in range(h) for i in range(w)]; N = []
    for j in range(h):
        for i in range(w):
            du = G[j][min(w - 1, i + 1)] - G[j][max(0, i - 1)]; dv = G[min(h - 1, j + 1)][i] - G[max(0, j - 1)][i]; n = np.cross(du, dv); n = norm(n) if np.linalg.norm(n) > 1e-9 else NG[j][i]; N.append(n if n @ NG[j][i] > 0 else -n)
    K = [np.clip(V(*C(col)[:3]) * (tint(j / (h - 1), i / (w - 1)) if tint else 1), 0, 1) for j in range(h) for i in range(w)]; put(b, X, N, [(i / w * uvs, j / h * uvs) for j in range(h) for i in range(w)], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(h - 1) for i in range(w - 1)], layer, K)
    E = [(0, i) for i in range(w)] + [(j, w - 1) for j in range(1, h)] + [(h - 1, i) for i in range(w - 2, -1, -1)] + [(j, 0) for j in range(h - 2, -1, -1)]; mid = sum(X) / len(X)
    for (j, i), (l, k) in zip(E, E[1:]): p, q = G[j][i], G[l][k]; o = norm((p + q) / 2 - mid); b.add([p + NG[j][i] * t, q + NG[l][k] * t, q - NG[l][k] * .004, p - NG[j][i] * .004], [o] * 4, [(0, 0), (.1, 0), (.1, .1), (0, .1)], [(0, 1, 2, 3)], layer, list(np.clip(V(*C(col)[:3]) * .7, 0, 1)))
@contextlib.contextmanager
def frame(b, p, n, up=UP):
    """Местные оси: x — вдоль ремня, y — вверх, z — наружу от тела"""
    n = norm(V(*n)); u = norm(up - n * (up @ n)); t = np.cross(u, n); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = t, u, n, p; old = b.M; b.M = old @ M
    try: yield
    finally: b.M = old
def round_(y, C_, T, rmax, n=44, off=.004, tilt=0., k=5):
    D = [V(sin(a), 0, cos(a)) for a in (i / n * 2 * pi for i in range(n))]; return lay(T, [V(C_[0], y + tilt * cos(i / n * 2 * pi), C_[1]) for i in range(n)], D, rmax, off, True, k)
def pick(PN, a): P, N = PN; i = int(round((a % (2 * pi)) / (2 * pi) * len(P))) % len(P); return P[i], N[i]
def part(name, bone, fn, side=1):
    b = B(); p = V(*P0[bone.replace('_r', '_l')]); p[0] *= side
    with b.at(*(-p)): fn(b)
    b.meta = dict(bone=bone, noground=1); b.done('o_' + name)
# ---------- пояс ----------
def pouch(b, PN, a, w, h, d, col, flap, dy=-.012, stud='c0b890'):
    p, n = pick(PN, a); n = norm(V(n[0], 0, n[2]))
    with frame(b, p + V(0, dy, 0), n):
        b.box((-w, -h, .004), (w, h * .5, d), 'fabric', col, .011, .35, bottom=True); b.box((-w - .004, -h * .05, .002), (w + .004, h * .58, d + .006), 'fabric', flap, .009, .35, bottom=True); b.box((-.009, -h * .45, d), (.009, h * .1, d + .009), 'fabric', '2a2018', .003, .3, bottom=True); b.cyl((0, -h * .28, d + .007), (0, -h * .28, d + .013), .0065, .005, 9, 'rust', stud)
        for s in (1, -1): b.box((s * w * .62 - .008, h * .2, -.002), (s * w * .62 + .008, h * .72, .018), 'fabric', '3a2c1e', .003, .3, bottom=True)
def base(b, col='3a2a1c', w=.024):
    PN = round_(1.0, (0, .03), TORSO, .27, 48, .003, -.006); ribbon(b, *PN, w, .008, 'fabric', col, True, (5, 1)); p, n = pick(PN, 0)
    with frame(b, p, n):
        for x0, x1, y0, y1 in ((-.034, .034, .020, .029), (-.034, .034, -.029, -.020), (-.034, -.025, -.029, .029), (.025, .034, -.029, .029)): b.box((x0, y0, .005), (x1, y1, .015), 'rust', 'c0b498', .0025, bottom=True)
        b.cyl((-.028, 0, .014), (.030, 0, .012), .0028, seg=6, layer='rust', col='d8ccb0'); [b.cyl((x, 0, .0085), (x, 0, .0095), .003, seg=7, layer='plain', col='120c08') for x in (.05, .068, .086)]; b.box((-.075, -.027, .002), (-.06, .027, .013), 'fabric', '2a1e14', .003, bottom=True)
    return PN
def belt(b):
    PN = base(b); pouch(b, PN, .62, .034, .058, .040, '5a5238', '4a4430'); pouch(b, PN, .62 + .46, .034, .058, .040, '5a5238', '4a4430'); pouch(b, PN, -.62, .046, .062, .038, '4c4a40', '3e3c34'); pouch(b, PN, -2.35, .055, .060, .046, '4a4238', '3c352c'); p, n = pick(PN, 1.95); n = norm(V(n[0], 0, n[2]))
    with frame(b, p, n): b.box((-.019, -.19, .003), (.019, .02, .024), 'fabric', '2a2018', .007, .3, bottom=True); b.cyl((0, .018, .013), (0, .118, .013), .0145, .012, 10, 'planks', '6a4a30'); b.cyl((0, .118, .013), (0, .128, .013), .0155, .014, 10, 'rust', '8a8c8c'); b.box((-.025, .010, .001), (.025, .023, .026), 'rust', 'a0a4a4', .004, bottom=True); [b.cyl((x, -.17, .024), (x, -.17, .027), .003, seg=7, layer='rust', col='c0b890') for x in (-.012, .012)]
def flask(b):
    PN = base(b); pouch(b, PN, .62, .036, .052, .034, '4a4c3a', '3e4030'); p, n = pick(PN, -2.45); n = norm(V(n[0], 0, n[2]))
    with frame(b, p + V(0, -.055, 0), n):
        orb(b, (0, 0, .030), .062, '4e5a3c', 18, 'fabric', (.92, 1.12, .46)); b.cyl((0, .062, .030), (0, .082, .030), .017, .015, 12, 'rust', '8a8c84'); b.cyl((0, .080, .030), (0, .100, .030), .0185, .0175, 12, 'plain', '1c1e1a'); b.box((-.058, -.010, .002), (.058, .010, .062), 'fabric', '33291f', .006, .3, bottom=True); b.box((-.012, -.05, .052), (.012, .078, .062), 'fabric', '33291f', .004, .3, bottom=True); b.cyl((.017, .09, .03), (.045, .055, .034), .0016, seg=5, layer='rust', col='9a9c98'); b.cyl((0, .012, .064), (0, .012, .067), .005, seg=8, layer='rust', col='c0b890')
def tools_(b):
    PN = base(b, '4a3524'); pouch(b, PN, -.7, .050, .056, .040, '6a4a30', '56391f'); pouch(b, PN, .55, .026, .050, .030, '6a4a30', '56391f'); p, n = pick(PN, 1.6); n = norm(V(n[0], 0, n[2]))
    with frame(b, p, n):      # молоток в петле и отвёртки
        b.box((-.026, -.034, .001), (.026, .026, .009), 'fabric', '56391f', .003, bottom=True); b.cyl((0, -.22, .022), (0, .040, .022), .0135, .0115, 10, 'planks', 'b08a58'); b.cyl((-.045, .050, .022), (.034, .050, .022), .0135, .0145, 12, 'rust', '8e9294'); b.box((-.074, .044, .012), (-.040, .058, .032), 'rust', '8e9294', .004, bottom=True); b.cyl((.034, .05, .022), (.044, .05, .022), .0175, .0165, 12, 'rust', 'a4a8aa'); b.cyl((0, -.225, .022), (0, -.13, .022), .0155, .0145, 10, 'plain', '2a2c2c')
    p, n = pick(PN, 2.3); n = norm(V(n[0], 0, n[2]))
    with frame(b, p, n):
        for x, c in ((-.026, 'b83226'), (0, 'd8a030'), (.026, '2f5a78')): b.cyl((x, .03, .013), (x, .082, .013), .0085, .0095, 8, 'plain', c); b.cyl((x, -.075, .013), (x, .03, .013), .003, seg=6, layer='rust', col='a8acac')
        b.box((-.042, -.045, .003), (.042, .005, .022), 'fabric', '56391f', .004, .3, bottom=True)
def holster(b):
    a0, a1 = V(.111, .966, -.005), V(.152, .519, .03); ax = lambda y: a0 + (a1 - a0) * ((.966 - y) / .447)
    for y in (.80, .705): c = ax(y); ribbon(b, *round_(y, (c[0], c[2]), LEGS, .125, 26, .003, 0, 4), .013, .006, 'fabric', '26221e', True, (5, 1))
    c = ax(.79); h = out(LEGS, c, (1, 0, .12), .15); p = c + norm(V(1, 0, .12)) * (h[0] + .006); n = norm(V(1, .05, .12))
    with frame(b, p, n):
        b.box((-.038, -.105, .0), (.030, .045, .032), 'fabric', '33291f', .012, .3, bottom=True); b.box((-.042, .012, -.002), (.034, .036, .037), 'fabric', '2a2118', .006, .3, bottom=True); b.box((-.030, .035, .006), (.012, .080, .026), 'rust', '4a4e50', .004, bottom=True); b.box((-.052, .030, .005), (-.024, .100, .027), 'plain', '1c1a18', .008, bottom=True); b.cyl((.0, .022, .037), (.0, .022, .042), .006, seg=9, layer='rust', col='c0b890')
    w = [out(TORSO, (0, y, .03), (1, 0, .02), .27) for y in (1.0, .95)]; P = [V(.0, 1.0, .03) + norm(V(1, 0, .02)) * (w[0][0] + .006), V(.0, .95, .03) + norm(V(1, 0, .02)) * ((w[1] or w[0])[0] + .006), p + UP * .04]; ribbon(b, P, [V(1, 0, 0)] * 3, .015, .006, 'fabric', '26221e', False, (5, 1))
# ---------- ноги и руки ----------
def knee(sg):
    def f(b):
        c = lambda y: V(.152 * sg + (.519 - y) * .10 * sg, y, .030)
        rows = np.linspace(.590, .405, 9); A = np.linspace(-1.05, 1.05, 11); G, N = [], []
        for y in rows:
            D = [V(sin(a), 0, cos(a)) for a in A]; P, _ = lay(LEGS, c(y), D, .14, .006, False, 5); k = (y - .4975) / .1; dome = .020 * max(0, 1 - k * k) ** .5; G.append([p + d * dome * cos(a * 1.35) for p, d, a in zip(P, D, A)]); N.append([norm(d + UP * k * .5) for d in D])
        shell(b, G, N, .010, 'plain', '2c2f30', 2., lambda v, u: 1.25 if abs(v - .5) < .16 and abs(u - .5) < .3 else 1)
        for v in (.36, .5, .64): j = v * 8; j0 = int(j); P = [G[j0][i] * (1 - j + j0) + G[j0 + 1][i] * (j - j0) + N[j0][i] * .010 for i in range(2, 9)]; ribbon(b, P, [N[j0][i] for i in range(2, 9)], .006, .005, 'plain', '1c1e1f', False)
        for y in (.535, .435):
            A2 = np.linspace(.95, 2 * pi - .95, 20); P, NN = lay(LEGS, c(y), [V(sin(a), 0, cos(a)) for a in A2], .14, .003, False, 5); ribbon(b, P, NN, .012, .005, 'fabric', '1e1e20', False, (5, 1))
            for a in (-.98, .98): h = out(LEGS, c(y), (sin(a), 0, cos(a)), .14); p = c(y) + V(sin(a), 0, cos(a)) * (h[0] + .018); q = V(sin(a), 0, cos(a)); b.cyl(p, p + q * .006, .008, .007, 9, 'rust', 'a8acac')
    return f
def forearm(n, turns, off):
    a, c = V(.392, 1.222, .040), V(.492, 1.129, .183); d = c - a; h = norm(np.cross(d, UP)); u = norm(np.cross(h, d)); Cn = [a + d * (i / (n - 1)) for i in range(n)]; D = [h * cos(t) + u * sin(t) for t in (i / (n - 1) * turns * 2 * pi for i in range(n))]; P, N = lay(ARMS, Cn, D, .095, off, False, 2); return P, N, D
def wrap(col, blood):
    def f(b):
        P, N, D = forearm(118, 7.2, .003); r = random.Random(3); cols = []
        for i, p in enumerate(P):
            k = V(*C(col)[:3]) * r.uniform(.90, 1.04)
            if blood: w = np.linalg.norm(p - P[52]); g = np.clip(1.25 - w / .062, 0, 1); k = k + (V(*C('5a0f0a')[:3]) - k) * g
            cols.append(list(k) + [1.])
        P = [p + n * .0035 * ((i * 7.2 / 117) % 1) for i, (p, n) in enumerate(zip(P, N))]; ribbon(b, P, N, .0145, .004, 'fabric', col, False, (4, 1), cols=cols); e = P[-1]; b.cyl(e, e + V(.004, -.034, .010), .0055, .003, 5, 'fabric', col); b.cyl(e, e + V(.018, -.026, .004), .005, .003, 5, 'fabric', col)
    return f
def cuffs(b):
    a, c = V(.376, 1.238, .019), V(.512, 1.109, .211); d = norm(c - a); m = a + (c - a) * .955; h = norm(np.cross(d, UP)); u = norm(np.cross(h, d)); D = [h * cos(t) + u * sin(t) for t in (i / 20 * 2 * pi for i in range(20))]; P, N = lay(ARMS, m, D, .075, .004, True, 6); ribbon(b, P, N, .009, .007, 'rust', 'b4b8ba', True)
    q = m - UP * .055; L = [q + V(0, -.012 * i, .004 * (i % 2)) for i in range(6)]; [b.cyl(L[i] + V(.004 * (i % 2), 0, 0), L[i + 1] + V(-.004 * (i % 2), 0, 0), .0035, seg=5, layer='rust', col='a4a8aa') for i in range(5)]; e = L[-1] - UP * .04; R = [e + V(cos(t) * .036, sin(t) * .040, 0) for t in (i / 18 * 2 * pi for i in range(15))]; ribbon(b, R, [norm(r - e) for r in R], .008, .006, 'rust', 'b4b8ba')
def pad(b):
    c = V(.185, 1.415, .012)
    for k, (e0, e1, t) in enumerate(((.95, 1.50, .030), (.48, 1.08, .022), (.02, .60, .014))):
        G, N = [], []
        for e in np.linspace(e1, e0, 6): D = [norm(V(cos(e) * cos(a), sin(e), cos(e) * sin(a))) for a in np.linspace(-1.15, 1.15, 11)]; P, _ = lay(ARMS, c, D, .20 if e > .6 else .13, t - .004, False, 5); G.append(P); N.append(D)
        shell(b, G, N, .008, 'plain', ('2a2d30', '232628', '1d2022')[k], 1.5, lambda v, u: 1.35 if v > .85 else 1)
    for a in (-.6, 0, .6): d = norm(V(cos(.75) * cos(a), sin(.75), cos(.75) * sin(a))); h = out(ARMS, c, d, .2); p = c + d * (h[0] + .026); b.cyl(p, p + d * .055, .013, .001, 9, 'rust', 'b8b0a0'); b.cyl(p - d * .002, p + d * .004, .018, .017, 9, 'rust', '6a6c6c')
    a, q = V(.205, 1.436, .021), V(.376, 1.238, .019); d = norm(q - a); h = norm(np.cross(d, UP)); u = norm(np.cross(h, d))      # ремень вокруг плеча: ходит вместе с рукой
    P, N = lay(ARMS, a + (q - a) * .52, [h * cos(t) + u * sin(t) for t in (i / 26 * 2 * pi for i in range(26))], .115, .004, True, 6); ribbon(b, P, N, .014, .006, 'fabric', '3a2c1e', True, (5, 1)); m = max(range(26), key=lambda i: N[i][0] + N[i][1]); e = a + V(.075, .02, 0); ribbon(b, [P[m], (P[m] + e) / 2 + V(.006, .006, 0), e], [N[m]] * 3, .013, .006, 'fabric', '3a2c1e', False, (5, 1))
# ---------- через плечо ----------
def diag(b, y0, y1, x0, x1, side, n=18, off=.004):
    """Полоса поперёк груди или спины от (x0, y0) до (x1, y1)"""
    s = 1 if side == 'front' else -1; Cn, D = [], []
    for i in range(n): t = i / (n - 1); x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; a = math.asin(max(-1, min(1, x / .215))); Cn.append(V(0, y, .03)); D.append(V(sin(a), 0, s * cos(a)))
    return lay(TORSO, Cn, D, .27, off, False, 5)
def sash(sx=-1, n=56, off=.004, hi=(.125, 1.50), lo=(.185, 1.08)):
    """Петля через плечо: перёд, бок, спина, плечо. sx — на каком плече лежит (−1 правое)"""
    A, Bp = V(sx * hi[0], hi[1], .02), V(-sx * lo[0], lo[1], .03); m = (A + Bp) / 2; ax = norm(A - Bp); w = V(0, 0, 1); D = [ax * cos(t) + w * sin(t) for t in (i / n * 2 * pi for i in range(n))]; return lay(TORSO, m, D, .36, off, True, 7)
def bandol(b):
    P, N = sash(); ribbon(b, P, N, .026, .007, 'fabric', '4a3524', True, (5, 1)); n = len(P); L = [0]
    for i in range(1, n): L.append(L[-1] + np.linalg.norm(P[i] - P[i - 1]))
    s = L[4]
    while s < L[25]:
        i = max(1, next(k for k in range(n) if L[k] >= s)); f = (s - L[i - 1]) / (L[i] - L[i - 1]); p = P[i - 1] + (P[i] - P[i - 1]) * f; o = norm(N[i]); d = norm(P[i] - P[i - 1]); u = norm(np.cross(o, d)); u = u if u[1] > 0 else -u; q = p + o * .0155; b.cyl(q - u * .024, q + u * .010, .0088, seg=9, layer='paint', col='a83226'); b.cyl(q - u * .033, q - u * .022, .0094, seg=9, layer='rust', col='d0a850'); b.cyl(q + u * .010, q + u * .012, .0088, .006, 9, 'paint', '7a2018'); b.cyl(q - u * .009, q + u * .003, .0108, seg=9, layer='fabric', col='3a281a', caps=False); s += .0225
    i = 28; p, o = P[i], N[i]
    with frame(b, p, o, norm(np.cross(o, P[i + 1] - P[i - 1]))): b.box((-.026, -.030, .004), (.026, .030, .012), 'rust', 'b8b09a', .004, bottom=True); b.box((-.015, -.02, .011), (.015, .02, .0135), 'plain', '1e1a16', .002, bottom=True)
def satchel(b): P, N = sash(1, 56, .004, (.13, 1.50), (.2, 1.02)); ribbon(b, P, N, .017, .006, 'fabric', '3e2c1c', True, (5, 1))
def rope(b):
    q = random.Random(4)
    for k in range(6): P, N = sash(-1, 44, .010 + .010 * (k % 3), (.105 + .008 * k, 1.50), (.18, 1.10 - .013 * k)); w = .006 * (k - 2.5); P = [p + n * q.uniform(-.002, .003) + V(w * .6, w, 0) for p, n in zip(P, N)]; b.tube(P + [P[0]], .0085, 6, 'fabric', mix('b89c6c', '9a7e50', q.random()))
    P, N = sash(-1, 44, .016); p = P[13]; d = norm(P[14] - P[12]); u = norm(np.cross(N[13], d)); [b.tube([p + d * (.010 * j - .02) + (u * cos(t) * .036 + N[13] * sin(t) * .026) for t in (i / 10 * 2 * pi for i in range(11))], .0075, 6, 'fabric', 'a88c5c') for j in range(5)]
def chain(b):
    for sx in (1, -1):
        P, N = sash(sx, 60, .009, (.12, 1.49), (.185, 1.13))
        for i in range(0, 60): p, o = P[i], N[i]; d = norm(P[(i + 1) % 60] - P[i - 1]); u = norm(np.cross(o, d)); e = u if i % 2 else o; R = [p + d * cos(t) * .017 + e * sin(t) * .0095 for t in (j / 7 * 2 * pi for j in range(8))]; b.tube(R, .0034, 4, 'rust', 'a0a2a0' if i % 2 else '8c8e8c')
    h = out(TORSO, (0, 1.31, .03), (0, 0, 1), .27)
    with frame(b, V(0, 1.31, .03 + h[0] + .016), (0, 0, 1)): b.box((-.026, -.034, 0), (.026, .016, .022), 'rust', '8a5a34', .005, bottom=True); b.tube([V(cos(t) * .017, .014 + sin(t) * .024, .011) for t in (i / 9 * pi for i in range(10))], .0045, 6, 'rust', 'b0b2b0'); b.cyl((0, -.008, .022), (0, -.008, .024), .005, seg=8, layer='plain', col='100c0a')
# ---------- голова и шея ----------
EY, EZ = 1.680, .148; HC = V(0, 1.690, .045)
def band(T, y, off, n=40, tilt=0., rmax=.17): return lay(T, [V(0, y + tilt * cos(i / n * 2 * pi), .045) for i in range(n)], [V(sin(a), 0, cos(a)) for a in (i / n * 2 * pi for i in range(n))], rmax, off, True, 6)
def gasmask(b):
    G, N = [], []
    for y in np.linspace(1.738, 1.578, 13):
        k = (y - 1.578) / .16; A = np.linspace(-1.22, 1.22, 17) * (1 if k > .25 else .72 + k * 1.1); D = [V(sin(a), 0, cos(a)) for a in A]; P, _ = lay(FACE, V(0, max(y, 1.60), .045), D, .17, .009, False, 6); P = [p + V(0, y - max(y, 1.60), 0) for p in P]; G.append(P); N.append(D)
    for _ in range(2): G = [[(G[max(0, j - 1)][i] + G[j][i] * 2 + G[min(12, j + 1)][i]) / 4 for i in range(17)] for j in range(13)]
    shell(b, G, N, .006, 'plain', '2a2c26', 2., lambda v, u: 1.3 if .06 > v or v > .94 or u < .05 or u > .95 else 1)
    for s in (1, -1):
        p = V(s * .034, EY + .002, EZ + .012); o = norm(V(s * .20, .02, 1)); b.cyl(p - o * .012, p + o * .012, .031, .029, 18, 'rust', '5a5e58'); b.cyl(p + o * .010, p + o * .0135, .025, .024, 18, GLASS, '4a5a50'); b.cyl(p + o * .012, p + o * .015, .031, .027, 18, 'rust', '8a8e86', caps=False)
    m = V(0, 1.622, .172); o = norm(V(0, -.42, 1)); b.cyl(m - o * .03, m + o * .012, .033, .036, 16, 'plain', '1c1e1a'); b.cyl(m + o * .012, m + o * .062, .041, .041, 18, 'paint', '55603c'); [b.cyl(m + o * (.020 + .011 * i), m + o * (.024 + .011 * i), .0425, .0425, 18, 'paint', '465030', caps=False) for i in range(4)]; b.cyl(m + o * .062, m + o * .066, .036, .034, 18, 'plain', '14150f'); [b.cyl(m + o * .0655 + V(cos(t) * .02, sin(t) * .018, 0), m + o * .067 + V(cos(t) * .02, sin(t) * .018, 0), .005, seg=6, layer='plain', col='3a3c34') for t in (i * 1.047 for i in range(6))]
    for y, tl in ((1.715, -.004), (1.655, .010)): P, NN = band(HEAD, y, .005, 40, tl); ribbon(b, P[7:34], NN[7:34], .009, .0045, 'fabric', '26261e', False, (5, 1))
def bandana(col, c2):
    def f(b):
        G, N = [], []
        for y in np.linspace(1.668, 1.545, 10):
            k = (1.668 - y) / .123; A = np.linspace(-1.55, 1.55, 19) * (1 - max(0, k - .45) * 1.15); D = [V(sin(a), 0, cos(a)) for a in A]; P, _ = lay(FACE, V(0, max(y, 1.60), .045), D, .17, .006 + .006 * k, False, 7); G.append([p + V(0, y - max(y, 1.60), .022 * max(0, k - .5)) + d * .0035 * sin(a * 9 + k * 5) for p, d, a in zip(P, D, A)]); N.append(D)
        shell(b, G, N, .003, 'fabric', col, 3., lambda v, u: 1.35 if v < .08 or (int(u * 9) + int(v * 6)) % 2 == 0 and .2 < v < .85 and (u * 9) % 1 < .35 and (v * 6) % 1 < .35 else 1); P, NN = band(HEAD, 1.655, .005, 40, .008); ribbon(b, P[9:32], NN[9:32], .012, .004, 'fabric', c2, False, (5, 1)); p = P[20]; orb(b, p + V(0, 0, -.010), .017, c2, 9, 'fabric', (1.2, .9, .8))
        for s in (1, -1): Q = [p + V(s * .012, -.004, -.014), p + V(s * .030, -.045, -.022), p + V(s * .036, -.085, -.016)]; ribbon(b, Q, [V(0, 0, -1)] * 3, .014, .003, 'fabric', c2, False, (5, 1))
    return f
def patch(b):
    c = V(-.034, EY, .045); G, N = [], []
    for j in np.linspace(1, -1, 7): D = [V(-.034 * 0 + s, 0, 1) for s in np.linspace(-.24, .24, 7)]; P, _ = lay(FACE, c + V(0, j * .025, 0), D, .17, .006, False, 6); w = (1 - max(0, -j) ** 2.2 * .55); mid = P[3]; G.append([mid + (p - mid) * w for p in P]); N.append([norm(d) for d in D])
    shell(b, G, N, .005, 'fabric', '1a1614', 2.); P, NN = band(HEAD, 1.70, .004, 48, -.0); P = [p + V(0, .030 * sin(i / 48 * 2 * pi), 0) for i, p in enumerate(P)]; ribbon(b, P, NN, .0055, .003, 'fabric', '1a1614', True, (5, 1))
def scarf(col, c2):
    def f(b):
        r = random.Random(5)
        for k, (y, off, t, tl) in enumerate(((1.505, .020, .030, .012), (1.545, .016, .027, -.012), (1.580, .008, .021, .006))):
            n = 40; D = [V(sin(a), 0, cos(a)) for a in (i / n * 2 * pi for i in range(n))]; P, _ = lay(NECK, [V(0, y + tl * cos(i / n * 2 * pi), .022) for i in range(n)], D, .125, off + t * .55, True, 10); X, NN, UV, K = [], [], [], []; m = 12
            for i in range(n + 1):
                p, d = P[i % n], D[i % n]; a = i / n * 2 * pi
                for j in range(m): q = j / (m - 1) * 2 * pi; rr = t * (1 + .10 * sin(q * 3 + a * 2 + k) + .05 * sin(q * 5 - a * 4)) * (1 + .12 * sin(a * 3 + k * 2)); o = d * cos(q) * .82 + UP * sin(q); X.append(p + o * rr); NN.append(norm(o)); UV.append((a * 1.2, q * .16)); K.append(np.clip(V(*C(col if k != 1 else c2)[:3]) * (.86 + .22 * sin(q * 3 + a * 2 + k)), 0, 1))
            put(b, X, NN, UV, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n) for j in range(m - 1)], 'fabric', K)
        P, NN = lay(TORSO, [V(0, y, .03) for y in np.linspace(1.50, 1.20, 12)], [V(.30 + .04 * sin(i), 0, 1) for i in range(12)], .27, .012, False, 6); P = [p + n * .035 * max(0, 1 - i / 3) for i, (p, n) in enumerate(zip(P, NN))]; ribbon(b, P, NN, .040, .013, 'fabric', col, False, (4, 1), cols=[col if i % 4 < 2 or i < 8 else c2 for i in range(12)]); e = P[-1]; [b.cyl(e + V(-.034 + .0085 * i, .002, .006), e + V(-.036 + .009 * i, -.036 - .006 * (i % 2), .004), .0028, .002, 4, 'fabric', c2) for i in range(9)]
    return f
def tie(b):
    P, N = lay(TORSO, [V(0, y, .03) for y in np.linspace(1.475, 1.13, 13)], [V(.02 * sin(i * .4), 0, 1) for i in range(13)], .27, .005, False, 6); n = 13; X, NN, UV, K = [], [], [], []
    for i in range(n): t = i / (n - 1); w = .013 + .022 * t if i < n - 1 else .001; X += [P[i] - V(w, 0, 0) + N[i] * .001, P[i] + N[i] * .008, P[i] + V(w, 0, 0) + N[i] * .001]; NN += [norm(N[i] - V(.4, 0, 0)), N[i], norm(N[i] + V(.4, 0, 0))]; UV += [(-w * 4, t * 2), (0, t * 2), (w * 4, t * 2)]; K += [C('8a2420' if (i // 2) % 2 else '6a1814')] * 3
    put(b, X, NN, UV, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n - 1) for j in range(2)], 'fabric', K); orb(b, P[0] + V(0, .012, .004), .019, '7a201c', 9, 'fabric', (1, .9, .7))
def badge(b):
    for s in (1, -1): P, N = lay(TORSO, [V(0, y, .03) for y in np.linspace(1.50, 1.285, 10)], [V(s * .42 * (1 - i / 9), 0, 1) for i in range(10)], .27, .003, False, 6); ribbon(b, P, N, .006, .002, 'fabric', '2f5a9a', False, (5, 1))
    h = out(TORSO, (0, 1.245, .03), (0, 0, 1), .27)
    with frame(b, V(0, 1.245, .03 + h[0] + .006), (0, .06, 1)): b.box((-.027, -.038, 0), (.027, .036, .004), 'plain', 'e8e4d8', .002, bottom=True); b.box((-.022, -.002, .004), (.002, .028, .005), 'plain', '6a7a8a', .001); b.box((-.022, -.030, .004), (.022, -.024, .005), 'plain', '2a2c30', .001); b.box((-.022, -.018, .004), (.014, -.013, .005), 'plain', '2a2c30', .001); b.box((.007, .004, .004), (.022, .024, .005), 'plain', 'b83226', .001); b.cyl((0, .036, .002), (0, .046, .002), .004, seg=7, layer='rust', col='b0b2b0')
def wire(b):
    q = random.Random(6)
    for y, tl, k in ((1.40, .05, 0), (1.33, -.06, 1), (1.25, .04, 2), (1.17, -.03, 3)):
        n = 44; D = [V(sin(a), 0, cos(a)) for a in (i / n * 2 * pi for i in range(n))]; P, N = lay(TORSO, [V(0, y + tl * sin(i / n * 2 * pi + k), .03) for i in range(n)], D, .27, .005, True, 8); b.tube(P + [P[0]], .0024, 4, 'rust', '8a7a6a')
        for i in range(0, n, 4): p, o = P[i], N[i]; d = norm(P[(i + 1) % n] - P[i - 1]); [b.cyl(p, p + norm(o * q.uniform(.5, 1) + UP * s * .8 + d * q.uniform(-.5, .5)) * .020, .0018, .0004, 4, 'rust', 'a89a88') for s in (1, -1)]
def platok(col, c2):
    """Платок: облегает голову от лба до затылка, узел под подбородком, сзади уголок"""
    def f(b):
        G, N = [], []
        for ph in np.linspace(.62, -1.62, 13):
            wd = 2.02 + .28 * max(0, -ph); TH = np.linspace(-wd, wd, 21); D = [norm(V(sin(t) * cos(ph), cos(t) * cos(ph), sin(ph))) for t in TH]; P, _ = lay(HEAD, V(0, 1.688, .045), D, .19, .010, False, 8); G.append([p + d * .003 * sin(t * 7 + ph * 5) for p, d, t in zip(P, D, TH)]); N.append(D)
        def dots(v, u): return (1.9 if (int(u * 14) + int(v * 9)) % 2 == 0 and abs((u * 14) % 1 - .5) < .3 and abs((v * 9) % 1 - .5) < .3 else 1.12 if v < .07 else 1)
        shell(b, G, N, .004, 'fabric', col, 3., dots); k = V(0, 1.572, .118); orb(b, k, .020, c2, 10, 'fabric', (1.3, .85, .9))
        for s in (1, -1):
            e = G[1][20 if s > 0 else 0]; ribbon(b, [e, (e + k) / 2 + V(s * .012, -.012, .006), k], [norm(V(s * .7, -.3, .6))] * 3, .020, .005, 'fabric', col, False, (4, 1)); ribbon(b, [k + V(s * .008, -.006, .010), k + V(s * .034, -.050, .024), k + V(s * .042, -.100, .030)], [V(0, .1, 1)] * 3, .018, .004, 'fabric', c2, False, (4, 1))
        t = [V(-.075, 1.590, -.052), V(0, 1.600, -.075), V(.075, 1.590, -.052), V(0, 1.468, -.098)]; b.add(t, [V(0, .1, -1)] * 4, [(0, 0), (.3, 0), (.6, 0), (.3, .5)], [(0, 1, 3), (1, 2, 3)], 'fabric', col)
    return f
def apron_u(col, blood):
    def f(b):
        q = random.Random(7); G, N = [], []
        for y in np.linspace(1.40, 1.00, 12): w = .115 + .045 * min(1, (1.40 - y) / .12); X = np.linspace(-1, 1, 13); D = [V(math.tan(math.asin(x * w / .2)) if abs(x * w) < .19 else 3, 0, 1) for x in X]; P, _ = lay(TORSO, V(0, y, .03), D, .27, .008, False, 6); G.append(P); N.append([norm(d) for d in D])
        shell(b, G, N, .003, 'fabric', col, 3., stain(blood, 3))
        for s in (1, -1): Y = np.linspace(1.40, 1.505, 6); P, NN = lay(NECK, [V(0, y, .02) for y in Y], [V(s * (.11 - .5 * (y - 1.40)), 0, .13 - .9 * (y - 1.40)) for y in Y], .24, .006, False, 4); ribbon(b, P, NN, .010, .003, 'fabric', col, False, (5, 1))
    return f
def apron_d(col, blood):
    def f(b):
        PN = round_(1.02, (0, .03), TORSO, .27, 44, .010, 0); ribbon(b, *PN, .012, .004, 'fabric', col, True, (5, 1)); G, N = [], []
        for y in np.linspace(1.025, .640, 10): k = (1.025 - y) / .385; X = np.linspace(-1.05, 1.05, 15); D = [V(sin(x), 0, cos(x)) for x in X]; P, _ = lay(TORSO, V(0, 1.015, .03), D, .27, .012, False, 8); G.append([V(p[0], y, p[2]) + d * (.030 * k + .006 * sin(x * 8 + k * 2) * k) for p, d, x in zip(P, D, X)]); N.append(D)
        shell(b, G, N, .003, 'fabric', col, 3., stain(blood, 9)); p = [(G[3][i] + G[4][i]) / 2 for i in range(4, 11)]; ribbon(b, [q + N[3][i + 4] * .003 for i, q in enumerate(p)], N[3][4:11], .045, .003, 'fabric', col, False, (3, 1))
        q, n = pick(PN, pi); [ribbon(b, [q + n * .006, q + n * .02 + V(s * .035, -.05, 0), q + n * .016 + V(s * .045, -.13, 0)], [n] * 3, .010, .003, 'fabric', col, False, (5, 1)) for s in (1, -1)]; orb(b, q + n * .012, .016, col, 8, 'fabric', (1.3, .9, .8))
    return f
def stain(k, seed):
    q = random.Random(seed); S = [(q.uniform(.15, .9), q.uniform(.1, .9), q.uniform(.05, .17)) for _ in range(9 if k else 4)]; r = V(1.0, .22, .16) if k else V(.62, .55, .44)
    return lambda v, u: 1 - (1 - r) * max([0] + [max(0, 1 - math.hypot(v - a, (u - c) * .8) / w) ** .6 for a, c, w in S])
if __name__ == '__main__':
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; kit.OUT.clear()
    for n, bn, f in (('belt', 'pelvis', belt), ('flask', 'pelvis', flask), ('tools', 'pelvis', tools_), ('holster', 'thigh_l', holster), ('knee_l', 'calf_l', knee(1)), ('pad', 'upperarm_l', pad), ('wrap', 'lowerarm_l', wrap('d8d0bc', 0)), ('bloody', 'lowerarm_l', wrap('c8bca4', 1)), ('cuffs', 'hand_l', cuffs), ('bandol', 'spine_03', bandol), ('satchel_u', 'spine_03', satchel), ('rope', 'spine_03', rope), ('chain', 'spine_03', chain), ('wire', 'spine_03', wire), ('tie', 'spine_03', tie), ('badge', 'spine_03', badge), ('gasmask', 'head', gasmask), ('bandana', 'head', bandana('7a2420', '5a1814')), ('bandana2', 'head', bandana('2a2a2e', '1a1a1e')), ('patch', 'head', patch), ('platok', 'head', platok('8a2a2a', 'b88a3a')), ('platok2', 'head', platok('2f4a6a', '9a9aa0')), ('apron_u', 'spine_03', apron_u('c4baa4', 0)), ('apron_d', 'pelvis', apron_d('c4baa4', 0)), ('apronb_u', 'spine_03', apron_u('a89884', 1)), ('apronb_d', 'pelvis', apron_d('a89884', 1)), ('scarf', 'neck_01', scarf('8a3a30', '6a2a24')), ('scarf2', 'neck_01', scarf('5a6a4a', '46543a'))): part(n, bn, f)
    part('knee_r', 'calf_r', knee(-1), -1)
    print({a: sum(len(f) - 2 for f in b.f) for a, b in kit.OUT}); bake_and_save(sys.argv[sys.argv.index('--') + 1], True, own=True)
