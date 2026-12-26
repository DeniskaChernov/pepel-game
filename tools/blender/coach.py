# Кузовной цех: машины из отдельных панелей. Каждая панель — точная кривая поверхность с густой сеткой; арки, окна и решётки вырезаются по контуру, швы продавлены, края подвёрнуты.
# Вдали: … coach.py -- C:/zombi-game/game/3d/kit34 lo   (car_<имя>, около 9 тысяч вершин); вблизи: … -- C:/zombi-game/game/3d/hd   (hd_car_<имя>, 100–230 тысяч, по папке на машину)
# Посмотреть: … -- папка dev only имя…
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, random
import kit
from kit import B, C, L, TILE, LAMP, GLASS, CLEAR, CHROME, SATIN, RED, bake_and_save
sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians
RUB, DARK, STEEL, CHR, IRON = '1b1c1e', '26282b', '8d9296', 'd6dadc', '55585c'
HD = 1; R = random.Random(5); A = lambda *a: np.array(a, float)
FINE = .46      # во сколько раз мельче сетка подробной машины
def q(hd, lo): return (hd * FINE if isinstance(hd, float) else round(hd * 1.75) if hd > 5 else hd) if HD else lo

# ---------- поверхности ----------
def sta(a, b, step, marks=(), w=.006):
    """Станции сетки от a до b; у шва (marks) сетка сгущается, чтобы он вышел тонким"""
    s, e = min(a, b), max(a, b); n = max(1, round((e - s) / step)); V = set(np.round(np.linspace(s, e, n + 1), 5).tolist())
    for m in marks:
        if s + .012 < m < e - .012: V = {v for v in V if abs(v - m) > w * 2.4}; V |= {round(m + k * w, 5) for k in ((-1.6, -.5, .5, 1.6) if HD else (-.9, .9))}
    V = sorted(V); return np.array(V if a < b else V[::-1])
def surf(b, fn, us, vs, layer='paint', col='ffffff', out=(0, 1, 0), cuts=(), seams=(), hem=.016, hemcol=None, deep=.013, grime=0., both=False):
    """fn(U, V) → точки. cuts: g(P) > 0 оставить. seams: d(P) — расстояние до шва"""
    us, vs = np.asarray(us, float), np.asarray(vs, float); V, U = np.meshgrid(vs, us); e = 1e-4; f = lambda u, v: np.stack(np.broadcast_arrays(*fn(u, v)), -1).astype(float)
    P = f(U, V); du = f(U + e, V) - f(U - e, V); dv = f(U, V + e) - f(U, V - e); N = np.cross(du, dv); ln = np.linalg.norm(N, axis=-1, keepdims=True); N = N / np.maximum(ln, 1e-12); bad = ln[..., 0] < 1e-12
    O = np.asarray(out(P) if callable(out) else out, float); s = np.sign(np.nansum((N * O).sum(-1)[~bad])) or 1; N *= s
    if bad.any(): N[bad] = O if O.ndim == 1 else O[bad]
    nu, nv = len(us), len(vs); shade = np.ones((nu, nv))
    for d in seams: k = np.clip(1.35 - np.abs(d(P)) / .0062, 0, 1); shade = np.minimum(shade, 1 - .88 * k); P = P - N * (deep * k)[..., None]
    base = np.array(C(col)) if isinstance(col, str) else None if callable(col) else np.array(col, float)[:3]; K = np.tile(base, (nu, nv, 1)) if base is not None else np.array([[C(col(p)) for p in r] for r in P]); K = K * shade[..., None]
    if grime: g = np.clip(1 - (P[..., 1] - .22) / .5, 0, 1) ** 1.6 * grime; K = K * (1 - g[..., None]) + np.array(C('6a5a46')) * g[..., None]
    G = np.full((nu, nv), 9.)
    for c in cuts: G = np.minimum(G, c(P))
    t = TILE.get(layer, 1) if isinstance(layer, str) else 0; PP, NN, KK, F, X = [], [], [], [], {}
    def vid(i, j):
        k = (i, j)
        if k not in X: X[k] = len(PP); PP.append(P[i, j]); NN.append(N[i, j]); KK.append(K[i, j])
        return X[k]
    def eid(a, c):
        k = (min(a, c), max(a, c))
        if k not in X: g0, g1 = G[k[0]], G[k[1]]; w = g0 / (g0 - g1); X[k] = len(PP); PP.append(P[k[0]] * (1 - w) + P[k[1]] * w); NN.append(N[k[0]] * (1 - w) + N[k[1]] * w); KK.append(K[k[0]] * (1 - w) + K[k[1]] * w)
        return X[k]
    for i in range(nu - 1):
        for j in range(nv - 1):
            c4 = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; g4 = [G[c] for c in c4]
            if max(g4) <= 0: continue
            if min(g4) > 0: F.append([vid(*c) for c in c4]); continue
            fc = []
            for m in range(4):
                a, c = c4[m], c4[(m + 1) % 4]
                if G[a] > 0: fc.append(vid(*a))
                if (G[a] > 0) != (G[c] > 0): fc.append(eid(a, c))
            if len(fc) > 2: F.append(fc)
    if not F: return
    PP, NN, KK = map(np.array, (PP, NN, KK)); f0 = max(F, key=lambda f: np.linalg.norm(np.cross(PP[f[1]] - PP[f[0]], PP[f[2]] - PP[f[0]]))); flip = np.cross(PP[f0[1]] - PP[f0[0]], PP[f0[2]] - PP[f0[0]]) @ NN[f0[0]] < 0
    if flip: F = [f[::-1] for f in F]
    def uv(P, N): a = np.argmax(np.abs(N), -1); return [((p[2], p[1]), (p[0], p[2]), (p[0], p[1]))[k] for p, k in zip(P / (t or 1), a)] if t else [(p[0] + p[2], p[1]) for p in P]
    b.add(PP, NN, uv(PP, NN), F, layer, KK)
    if both: b.add(PP, -NN, uv(PP, NN), [f[::-1] for f in F], layer, KK)
    if hem and HD:      # подвёрнутый край: панель перестаёт быть бумажной
        E = {}
        for f in F:
            for m in range(len(f)): a, c = f[m], f[(m + 1) % len(f)]; E[(a, c)] = 1
        ed = [(a, c) for a, c in E if (c, a) not in E]; hc = np.array(C(hemcol)) if hemcol else None
        for a, c in ed:
            p0, p1 = PP[a], PP[c]; n = NN[a] + NN[c]; n /= max(np.linalg.norm(n), 1e-9); o = np.cross(p1 - p0, n); lo = np.linalg.norm(o)
            if lo < 1e-9: continue
            b.add([p0, p1, p1 - n * hem, p0 - n * hem], [o / lo] * 4, [(0, 0), (.02, 0), (.02, .01), (0, .01)], [(0, 3, 2, 1)], layer if not hemcol else 'plain', np.stack([KK[a], KK[c], KK[c], KK[a]]) * .55 if hc is None else hc)
def soft(b, c, r, e=.35, layer='paint', col='ffffff', n=None, ry=0, rx=0, rz=0, e2=None, shape=None):
    """Мягкий брусок: суперэллипсоид. r — полуразмеры, e — 0 острый, 1 шар. shape(P) правит точки"""
    n = n or q(18, 6); th = np.linspace(-pi / 2, pi / 2, n + 1); ph = np.linspace(-pi, pi, n * 2 + 1); T, H = np.meshgrid(th, ph, indexing='ij'); pw = lambda x, k: np.sign(x) * np.abs(x) ** k; e2 = e if e2 is None else e2
    P = np.stack([r[0] * pw(np.cos(T), e) * pw(np.cos(H), e2), r[1] * pw(np.sin(T), e), r[2] * pw(np.cos(T), e) * pw(np.sin(H), e2)], -1); N = np.stack([pw(np.cos(T), 2 - e) * pw(np.cos(H), 2 - e2) / r[0], pw(np.sin(T), 2 - e) / r[1], pw(np.cos(T), 2 - e) * pw(np.sin(H), 2 - e2) / r[2]], -1)
    P, N = P.reshape(-1, 3), N.reshape(-1, 3); N[np.linalg.norm(N, axis=1) < 1e-6] = (0, 1, 0); P = shape(P) if shape else P; W = n * 2 + 1; F = [(i * W + j, (i + 1) * W + j, (i + 1) * W + j + 1, i * W + j + 1) for i in range(n) for j in range(n * 2)]
    F = [f for f in F if len({tuple(np.round(P[k], 5)) for k in f}) > 2]; t = TILE.get(layer, 1) if isinstance(layer, str) else 1
    with b.at(c[0], c[1], c[2], ry, 1, rx, rz): b.add(P, N, [(p[0] / t + p[2] / t, p[1] / t) for p in P], F, layer, col)
def pipe(b, pts, r, n=None, layer='rust', col=STEEL, cl=False, sm=0):
    """Гнутая труба без изломов: кольца по биссектрисам"""
    pts = [A(*p) for p in pts]
    for _ in range(sm if HD else 0):      # скругление углов по Чайкину
        Q = [pts[0]]
        for a, c in zip(pts[:-1], pts[1:]): Q += [a * .75 + c * .25, a * .25 + c * .75]
        pts = Q + [pts[-1]]
    n = n or q(10, 5); m = len(pts); rs = r if isinstance(r, (list, tuple)) else [r] * m; P, N, F = [], [], []; h = None
    for i, p in enumerate(pts):
        a = pts[(i - 1) % m] if cl or i else p; c = pts[(i + 1) % m] if cl or i < m - 1 else p; d = c - a; d /= max(np.linalg.norm(d), 1e-9); h = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)) if h is None else h - d * (h @ d); h /= max(np.linalg.norm(h), 1e-9); v = np.cross(d, h)
        for k in range(n + 1): t = 2 * pi * k / n; o = h * cos(t) + v * sin(t); P.append(p + o * rs[min(i, len(rs) - 1)]); N.append(o)
    W = n + 1; F = [((i % m) * W + k, (i % m) * W + k + 1, ((i + 1) % m) * W + k + 1, ((i + 1) % m) * W + k) for i in range(m if cl else m - 1) for k in range(n)]; f = F[0]; P, N = np.array(P), np.array(N)
    if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) @ N[f[0]] < 0: F = [f[::-1] for f in F]
    b.add(P, N, [(p[0] + p[2], p[1]) for p in P], F, layer, col)
    if not cl:
        for i, s in ((0, -1), (m - 1, 1)): d = pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]; d /= max(np.linalg.norm(d), 1e-9); g = list(range(i * W, i * W + n)); b.add(P[g], [d * s] * n, [(0, 0)] * n, [tuple(range(n))[::(1 if np.cross(P[g[1]] - P[g[0]], P[g[2]] - P[g[0]]) @ d * s > 0 else -1)]], layer, col)
def disc(b, x, y, z, prof, layer='paint', col='ffffff', n=None, ry=0, rx=90):      # тело вращения вокруг оси, смотрящей вперёд
    with b.at(x, y, z, ry, 1, rx): b.lathe(prof, layer, col, n or q(28, 12))
def box(b, a, c, layer='plain', col=DARK, r=.01): b.box(a, c, layer, col, r if HD else 0, bottom=True)
def bolt(b, x, y, z, r=.009, ry=0, rx=0, col='a8acb0'):
    if HD:
        with b.at(x, y, z, ry, 1, rx): b.cyl((0, 0, 0), (0, .006, 0), r, seg=6, layer='rust', col=col)
def rbox(z0, z1, y0, y1, r=.05, ax=(2, 1)):
    """Скруглённый прямоугольник: > 0 снаружи"""
    def g(P): dx = np.abs(P[..., ax[0]] - (z0 + z1) / 2) - (abs(z1 - z0) / 2 - r); dy = np.abs(P[..., ax[1]] - (y0 + y1) / 2) - (abs(y1 - y0) / 2 - r); return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r
    return g
def poly(V, r=.03, ax=(2, 1)):
    """Скруглённый многоугольник (обход любой): > 0 снаружи"""
    V = np.array(V, float); cc = V.mean(0); m = len(V); E = []
    for i in range(m):
        a, c = V[i], V[(i + 1) % m]; d = c - a; n = A(d[1], -d[0]) / np.linalg.norm(d); n = -n if n @ (cc - a) > 0 else n; E.append((a - n * r, n))
    def g(P): D = np.stack([(P[..., ax[0]] - a[0]) * n[0] + (P[..., ax[1]] - a[1]) * n[1] for a, n in E], -1); D = np.maximum(D, 0) if 0 else D; k = 26.; pos = np.sqrt((np.maximum(D, 0) ** 2).sum(-1)); return np.where(D.max(-1) > 0, pos, D.max(-1)) - r
    return g
neg = lambda g: (lambda P: -g(P))
def ring(g, seed, n=64):
    """Контур нулевой линии g в плоскости (z, y) из точки seed"""
    O = []
    for i in range(n):
        a = 2 * pi * i / n; lo, hi = 0., 3.
        for _ in range(26):
            m = (lo + hi) / 2; p = np.zeros(3); p[2], p[1] = seed[0] + cos(a) * m, seed[1] + sin(a) * m
            lo, hi = (m, hi) if g(p[None])[0] < 0 else (lo, m)
        O.append((seed[0] + cos(a) * lo, seed[1] + sin(a) * lo))
    return O

# ---------- колесо ----------
def wheel(name, r=.31, w=.2, style='steel', blocks=30, knob=.012, rim=.62):
    b = B(); hw = w / 2; ri = r * rim; n = q(72, 20)
    def rot(prof, layer, col, seg=n):
        with b.at(0, 0, 0, 0, 1, 0, -90): b.lathe(prof, layer, col, seg)
    T = [(ri - .004, -hw * .78), (ri + .012, -hw * .93), (ri + .03, -hw * .99), (ri + (r - ri) * .5, -hw * 1.04), (r - .028, -hw * .99), (r - .01, -hw * .9), (r - .003, -hw * .72), (r, -hw * .3), (r, hw * .3), (r - .003, hw * .72), (r - .01, hw * .9), (r - .028, hw * .99), (ri + (r - ri) * .5, hw * 1.04), (ri + .03, hw * .99), (ri + .012, hw * .93), (ri - .004, hw * .78)]; S = list(T)
    if HD:      # плавная боковина
        S = [T[0]]
        for a, c in zip(T[:-1], T[1:]): S += [((a[0] * 3 + c[0]) / 4, (a[1] * 3 + c[1]) / 4), ((a[0] + c[0] * 3) / 4, (a[1] + c[1] * 3) / 4)]
        S.append(T[-1])
    smooth(b, S, n, 'plain', '222325')
    for i in range(blocks if HD else 0):      # протектор: ёлочка из трёх рядов и плечевые шашки
        a = 360 * i / blocks
        for s in (-1, 1):
            with b.at(0, 0, 0, 0, 1, a + (s > 0) * 180 / blocks): box(b, (s * hw * .1, r - .004, -r * pi / blocks * .62), (s * hw * .46, r + knob, r * pi / blocks * .5), 'plain', '1d1e20', .003); box(b, (s * hw * .54, r - .012, -r * pi / blocks * .5), (s * hw * .97, r + knob * .72, r * pi / blocks * .62), 'plain', '1d1e20', .004)
            with b.at(0, 0, 0, 0, 1, a + (s > 0) * 180 / blocks): box(b, (s * hw * .97, r - .045, -r * pi / blocks * .3), (s * (hw * 1.03), r - .012, r * pi / blocks * .3), 'plain', '1d1e20', .002)
    if HD: [smooth(b, [(ri + (r - ri) * k - .003, s * hw * 1.035), (ri + (r - ri) * k, s * (hw * 1.035 + .003)), (ri + (r - ri) * k + .003, s * hw * 1.035)], n, 'plain', '2c2d30') for k in (.34, .68) for s in (-1, 1)]
    smooth(b, [(ri - .002, hw * .8), (ri + .006, hw * .84), (ri + .004, hw * .9), (ri - .01, hw * .86), (ri - .014, hw * .6), (ri - .03, hw * .5), (ri - .034, 0), (ri - .03, -hw * .5), (ri - .012, -hw * .7), (ri + .004, -hw * .84), (ri - .006, -hw * .9)], n, SATIN, 'c0c4c8' if style != 'dark' else '3c3e40')      # обод
    if style in ('steel', 'dark'):
        cm = 'c0c4c8' if style == 'steel' else '3c3e40'; smooth(b, [(ri - .03, hw * .5), (ri * .86, hw * .42), (ri * .72, hw * .62), (ri * .55, hw * .66), (ri * .4, hw * .44), (ri * .2, hw * .42)], n, SATIN, cm)
        for i in range(8):      # окна штамповки
            with b.at(0, sin(i * pi / 4) * ri * .76, cos(i * pi / 4) * ri * .76, 0, 1, -i * 45): soft(b, (hw * .53, 0, 0), (.012, ri * .1, ri * .075), .6, 'plain', '0e0f10', q(8, 4))
        smooth(b, [(ri * .4, hw * .5), (ri * .36, hw * .82), (ri * .26, hw * .95), (.001, hw * 1.)], q(40, 12), CHROME, CHR)
        for i in range(5):
            a = i * 2 * pi / 5 + .3
            with b.at(hw * .44, sin(a) * ri * .47, cos(a) * ri * .47, 0, 1, 0, -90): b.cyl((0, 0, 0), (0, .02, 0), .011, seg=6, layer='rust', col='8a8e92')
    elif style == 'alloy':
        for i in range(5):
            with b.at(0, 0, 0, 0, 1, i * 72): soft(b, (hw * .5, ri * .55, 0), (.022, ri * .46, ri * .13), .5, SATIN, 'd0d4d8', q(12, 5), shape=lambda P: P * np.stack([np.ones(len(P)), np.ones(len(P)), 1.25 - .5 * (P[:, 1] / (ri * .46))], -1)); soft(b, (hw * .5, ri * .5, 0), (.03, ri * .3, ri * .028), .5, 'rust', '9aa0a4', q(8, 4))
        smooth(b, [(ri * .3, hw * .5), (ri * .28, hw * .78), (ri * .2, hw * .86), (.001, hw * .88)], q(40, 12), SATIN, 'd0d4d8')
    elif style == 'truck':
        smooth(b, [(ri - .03, -hw * .1), (ri * .8, -hw * .18), (ri * .62, hw * .2), (ri * .56, hw * .5), (ri * .3, hw * .52)], n, SATIN, 'b8a898')
        for i in range(10):
            a = i * pi / 5
            with b.at(hw * .5, sin(a) * ri * .47, cos(a) * ri * .47, 0, 1, 0, -90): b.cyl((0, 0, 0), (0, .035, 0), .016, seg=6, layer='rust', col='a8acb0')
        smooth(b, [(ri * .3, hw * .5), (ri * .28, hw * 1.05), (ri * .22, hw * 1.15), (.001, hw * 1.17)], q(36, 12), SATIN, '9a9690')
        for i in range(6):
            with b.at(0, sin(i * pi / 3 + .4) * ri * .76, cos(i * pi / 3 + .4) * ri * .76, 0, 1, -math.degrees(i * pi / 3 + .4)): soft(b, (hw * -.02, 0, 0), (.02, ri * .08, ri * .13), .6, 'plain', '0e0f10', q(8, 4))
    smooth(b, [(ri * .84, -hw * .1), (ri * .84, -hw * .2), (ri * .3, -hw * .2)], q(48, 10), 'rust', '7a7e82'); smooth(b, [(ri * .5, -hw * .2), (ri * .5, -hw * .9), (.001, -hw * .9)], q(32, 8), 'rust', '4a4440')      # тормозной диск и барабан
    smooth(b, [(ri * .97, -hw * .5), (ri * .9, -hw * .56), (ri * .52, -hw * .6)], q(40, 10), 'plain', '1a1b1c')      # щит тормоза: колесо не просвечивает изнутри
    if HD:
        with b.at(hw * .84, 0, 0, 0, 1, 0, -90): b.cyl((ri * 0, 0, ri - .02), (0, .02, ri - .024), .004, seg=6, layer='plain', col=RUB)
    b.meta = dict(r=r); b.done(name)
def smooth(b, prof, n, layer, col):
    """Тело вращения вокруг оси X с плавными нормалями: профиль (радиус, x)"""
    p = np.array(prof, float); d = np.zeros_like(p); d[1:-1] = p[2:] - p[:-2]; d[0] = p[1] - p[0]; d[-1] = p[-1] - p[-2]; nr, nx = d[:, 1], -d[:, 0]; l = np.hypot(nr, nx); l[l < 1e-9] = 1; nr, nx = nr / l, nx / l; P, N, UV = [], [], []
    for (r, x), a, c in zip(p, nr, nx):
        for k in range(n + 1): t = 2 * pi * k / n; P.append((x, r * sin(t), r * cos(t))); N.append((c, a * sin(t), a * cos(t))); UV.append((k / n * 3, r + x))
    W = n + 1; F = [(i * W + k, i * W + k + 1, (i + 1) * W + k + 1, (i + 1) * W + k) for i in range(len(p) - 1) for k in range(n)]; P, N = np.array(P), np.array(N); f = max(F[::n // 4 or 1], key=lambda f: np.linalg.norm(np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])))
    m = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]); mid = (N[f[0]] + N[f[2]])
    if m @ mid < 0: F = [f[::-1] for f in F]
    b.add(P, N, UV, F, layer, col)

# ================= ЛЕГКОВЫЕ: седан, универсал, патрульная, масл-кар =================
lerp = lambda a, c, t: a + (c - a) * t
def contour(g, seed, ax=(2, 1), n=None):
    n = n or q(56, 20); O = []
    for i in range(n):
        a = 2 * pi * i / n; lo, hi = 0., 3.
        for _ in range(24):
            m = (lo + hi) / 2; p = np.zeros(3); p[ax[0]], p[ax[1]] = seed[0] + cos(a) * m, seed[1] + sin(a) * m
            lo, hi = (m, hi) if g(p[None])[0] < 0 else (lo, m)
        O.append((seed[0] + cos(a) * lo, seed[1] + sin(a) * lo))
    return O
def roll(t): t = np.clip(t, 0, 1); return 1 - np.sqrt(np.maximum(0, 1 - t * t))
def plate_(b, x, y, z, ry, txt='А 041 УЕ', w=.26):
    with b.at(x, y, z, ry):
        box(b, (-w, -.058, -.006), (w, .058, .004), 'plain', 'e4e6e0', .004); box(b, (-w - .012, -.07, -.012), (w + .012, .07, -.004), 'plain', RUB, .004)
        if HD: from buildings import text; text(b, txt, -.03, -.033, .0055, .085, 'plain', '16181a', .0015); box(b, (w - .095, -.058, .004), (w - .091, .058, .005), 'plain', '16181a', .001); text(b, '96', w - .05, -.01, .0055, .05, 'plain', '16181a', .0015); [bolt(b, s * (w - .02), 0, .004, .006, rx=90) for s in (-1, 1)]
def seat(b, x, y, z, col='4a4038', bench=0, back=.62, w=.24, head=True):
    W = bench or w; dk = '2c2826'
    soft(b, (x, y + .1, z), (W, .085, .25), .45, 'fabric', col); soft(b, (x, y + .09, z + .2), (W * .98, .07, .07), .6, 'fabric', dk)
    if HD and not bench: [soft(b, (x + s * W * .86, y + .13, z), (.045, .07, .24), .6, 'fabric', dk) for s in (-1, 1)]; [box(b, (x - W * .7, y + .185, z - .16 + k * .09), (x + W * .7, y + .192, z - .15 + k * .09), 'fabric', dk, .001) for k in range(4)]
    soft(b, (x, y + .12 + back * .5, z - .27), (W * .97, back * .5, .07), .45, 'fabric', col, rx=-11)
    if HD: [soft(b, (x + s * W * .84, y + .1 + back * .48, z - .23), (.045, back * .42, .06), .6, 'fabric', dk, rx=-11) for s in ((-1, 1) if not bench else ())]
    if head: [(soft(b, (hx, y + .2 + back, z - .36), (.12, .085, .045), .55, 'fabric', col, rx=-11), HD and [pipe(b, [(hx + s * .05, y + .02 + back, z - .33), (hx + s * .05, y + .16 + back, z - .355)], .006) for s in (-1, 1)]) for hx in ((x,) if not bench else (x - W * .55, x + W * .55))]
    if HD: [box(b, (x + s * W * .8 - .015, y - .06, z - .24), (x + s * W * .8 + .015, y + .02, z + .24), 'rust', '4a4c50', .004) for s in (-1, 1)]
def steer(b, x, y, z, rx=-62, r=.19):
    with b.at(x, y, z, 0, 1, rx):
        pipe(b, [(cos(a) * r, 0, sin(a) * r) for a in np.linspace(0, 2 * pi, q(32, 12), endpoint=False)], .013, q(10, 5), 'plain', '1c1a1a', cl=True); soft(b, (0, -.01, 0), (.075, .025, .055), .6, 'plain', '222022', q(10, 5)); [pipe(b, [(0, -.005, 0), (cos(a) * r, 0, sin(a) * r)], .011, 6, 'plain', '222022') for a in (.25, pi - .25, -pi / 2)]
        pipe(b, [(0, 0, 0), (0, -.45, 0)], .02, 8, 'plain', '202022')
def dash(b, W, y, z, wheel=-.36):
    surf(b, lambda u, v: (u, y - .17 * np.abs(v) ** 1.6, z - .28 * np.sqrt(np.maximum(v, 0)) ** .7), sta(-W, W, .12), np.linspace(0, 1, q(12, 5)), 'plain', '2a2728', (0, 1, -.6), hem=0); box(b, (-W, y - .32, z - .3), (W, y - .14, z - .24), 'plain', '242122', .02)
    if HD:
        soft(b, (wheel, y + .015, z - .2), (.2, .075, .09), .4, 'plain', '1e1c1d'); [disc(b, wheel + dx, y + .015, z - .283, [(0, 0), (r0, 0), (r0 + .006, -.006)], 'plain', 'e8e4d0' if r0 > .03 else 'c8443a', 20, 180) for dx, r0 in ((-.075, .043), (.03, .043), (.105, .022))]; [box(b, (.02 + k * .055, y - .13, z - .305), (.06 + k * .055, y - .1, z - .298), 'plain', c, .003) for k, c in enumerate(('c8c4b8', '3a3638', 'c8443a', '3a3638', '4a8a5a'))]; box(b, (.3, y - .22, z - .304), (.62, y - .1, z - .298), 'plain', '302c2e', .008); box(b, (.44, y - .15, z - .31), (.49, y - .14, z - .303), CHROME, CHR, .002)
        pipe(b, [(.0, y - .5, z - .42), (0, y - .26, z - .48)], .008); soft(b, (0, y - .245, z - .483), (.022, .026, .022), 1, 'plain', '1a1819', 8); [box(b, (wheel + dx - .025, y - .47, z - .1), (wheel + dx + .025, y - .4, z - .085), 'rust', '4a4c50', .004) for dx in (-.12, 0, .12)]
def rlamp(b, x, y, z, r, ry=0, bez=CHR):
    """Круглая фара: хромовый ободок, отражатель, рифлёное стекло"""
    with b.at(x, y, z, ry):
        disc(b, 0, 0, 0, [(r * 1.0, -.03), (r * 1.17, -.018), (r * 1.2, .004), (r * 1.13, .02), (r * 1.0, .016), (r * .97, .006)], CHROME, bez); disc(b, 0, 0, 0, [(r * .985, .008), (r * .8, .017), (r * .45, .024), (.001, .027)], LAMP, 'fff4da')
        if HD: [box(b, (k * r * .17 - .0016, -math.sqrt(max(0, 1 - (k * .17) ** 2)) * r * .93, .014 + .01 * (1 - (k * .17) ** 2)), (k * r * .17 + .0016, math.sqrt(max(0, 1 - (k * .17) ** 2)) * r * .93, .019 + .01 * (1 - (k * .17) ** 2)), LAMP, 'd8d0b8', .001) for k in range(-5, 6)]
def blamp(b, x0, x1, y0, y1, z, ry=0, col='fff4da', layer=LAMP, ribs=8, bez=CHR, d=.05):
    """Прямоугольная фара или фонарь с рёбрами"""
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0) / 2, (y1 - y0) / 2
    with b.at(cx, cy, z, ry):
        if bez: fr = [(-w, -h), (w, -h), (w, h), (-w, h)]; pipe(b, [(x, y, .008) for x, y in fr], .009, q(8, 4), CHROME, bez, cl=True)
        box(b, (-w, -h, -d), (w, h, 0), 'plain', '1a1b1c', .004); soft(b, (0, 0, -.004), (w * .985, h * .97, .016), .22, layer, col, q(12, 5))
        if HD: [box(b, (-w + (k + 1) * 2 * w / (ribs + 1) - .0015, -h * .9, .008), (-w + (k + 1) * 2 * w / (ribs + 1) + .0015, h * .9, .0145), layer, tuple(np.array(C(col)) * .78), .001) for k in range(ribs)]
def bumper(b, zf, W, y, sg, h=.055, out=.075, wrap=.32, col=CHR, over=True, layer=CHROME):
    """Профиль, протянутый вдоль носа с загибом на борта"""
    X = np.linspace(-1, 1, q(41, 13)); path = [(x * (W + .02), zf(x * W) + sg * out) for x in X]; e = path[0], path[-1]; k = q(7, 3); L_ = [(e[0][0] - .035 * sin(t * pi / 2), e[0][1] - sg * (.05 * (1 - cos(t * pi / 2)) + wrap * max(0, t - .3))) for t in np.linspace(1.3, .15, k)]; R_ = [(-x, z) for x, z in L_[::-1]]; path = L_ + path + R_; P = np.array(path); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N2 = np.stack([-T[:, 1], T[:, 0]], -1); N2 *= np.sign((N2[len(P) // 2] @ (0, sg)) or 1)
    prof = [(-.05, -h), (-.012, -h), (.004, -h * .8), (.012, -h * .35), (.006, 0), (.012, h * .35), (.004, h * .8), (-.012, h), (-.05, h)] if HD else [(-.04, -h), (.008, -h * .6), (.008, h * .6), (-.04, h)]; V, F = [], []; m = len(prof)
    for (x, z), (nx, nz) in zip(P, N2): V += [(x + nx * o, y + dy, z + nz * o) for o, dy in prof]
    o = kit.obj(V, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(len(P) - 1) for j in range(m - 1)]); mod = o.modifiers.new('s', 'SOLIDIFY'); mod.thickness = .004; b.mesh(o, lambda c, n, mm: (layer, col), angle=42); bpy.data.objects.remove(o)
    if HD: V, F = [], []; pipe(b, [(x + nx * .013, y, z + nz * .013) for (x, z), (nx, nz) in zip(P, N2)], .011, 8, 'plain', RUB)
    if over: [soft(b, (s * W * .42, y, zf(W * .42) + sg * (out + .012)), (.03, h * 1.25, .03), .5, 'plain', RUB, q(12, 5)) for s in (-1, 1)]
    if HD: [box(b, (s * W * .55 - .025, y - .03, zf(W * .5) - sg * .1), (s * W * .55 + .025, y + .03, zf(W * .5) + sg * (out - .03)), 'rust', IRON, .004) for s in (-1, 1)]
def mirror(b, x, y, z, s, col='paint', c2='ffffff'):
    pipe(b, [(x - s * .02, y - .06, z), (x + s * .06, y - .03, z + .01), (x + s * .1, y, z)], .014, q(8, 5), 'plain', DARK, sm=1); soft(b, (x + s * .13, y + .02, z), (.085, .055, .035), .45, col, c2, q(14, 6)); box(b, (x + s * .13 - .07, y - .022, z - .037), (x + s * .13 + .07, y + .062, z - .033), GLASS, 'b8c8d0', .004)
def handle(b, x, y, z, s, ry=0):
    with b.at(x, y, z, 90 * s + ry): soft(b, (0, 0, -.002), (.075, .02, .008), .5, 'plain', '222325', q(10, 4)); soft(b, (0, .006, .014), (.062, .009, .007), .5, CHROME, CHR, q(10, 4)); HD and disc(b, .085, -.012, .004, [(.008, 0), (.008, .004), (0, .005)], CHROME, CHR, 10)
def wiper(b, x, fn, t0, ang, ln=.44):
    """Щётка лежит на стекле: fn(x, t) → точка и нормаль"""
    p0, n0 = fn(x, t0); p1, n1 = fn(x + ang, t0 + .3); pipe(b, [p0 + n0 * .012, p0 * .5 + p1 * .5 + n0 * .035, p1 + n1 * .022], .006, 6, 'plain', '1a1b1c'); a, na = fn(x + ang * .1 - ln * .06, t0 + .1); c, nc = fn(x + ang * 1.55, t0 + .52); pipe(b, [a + na * .012, (a + c) / 2 + na * .014, c + nc * .012], .006, 5, 'plain', '141516')
    if HD: disc(b, *(p0 + n0 * .01), [(0, .02), (.014, .016), (.016, 0)], 'plain', '1a1b1c', 10, 0, 20)
def under(b, W, zf, zr, wz, wr, y=.24, tail=1):
    """Днище: лонжероны, кардан, мосты, рессоры, глушитель, бак"""
    box(b, (-W * .82, y, zr + .12), (W * .82, y + .05, zf - .16), 'plain', '1c1a19', .01)
    if not HD: return
    [box(b, (s * W * .46 - .04, y - .06, zr + .15), (s * W * .46 + .04, y + .01, zf - .2), 'rust', '3a3634', .008) for s in (-1, 1)]; pipe(b, [(0, y - .02, wz[0] - .5), (0, wr * .95, wz[1] + .1)], .035, 10, 'rust', '5a5550'); soft(b, (0, wr, wz[1]), (.14, .12, .12), .8, 'rust', '4a4540', 12); pipe(b, [(-W + .2, wr, wz[1]), (W - .2, wr, wz[1])], .038, 10, 'rust', '4a4540'); pipe(b, [(-W + .2, wr, wz[0]), (W - .2, wr, wz[0])], .03, 8, 'rust', '4a4540'); soft(b, (0, y - .01, wz[0] - .05), (.2, .1, .3), .5, 'rust', '4a4844', 12)
    for z in wz:
        for s in (-1, 1): pipe(b, [(s * (W - .3), wr + .02 + .19 * k / 40, z + .055 * sin(k * .95)) if 0 else (s * (W - .33) + .05 * cos(k * .95), wr + .02 + .0055 * k, z + .05 * sin(k * .95)) for k in range(34)], .008, 5, 'rust', '2c2a2a'); pipe(b, [(s * (W - .26), wr - .02, z - .08), (s * (W - .3), wr + .28, z - .06)], .02, 7, 'rust', 'b0843a')
    if tail: pipe(b, [(.12, y - .03, wz[0] - .4), (.2, y - .05, 0), (.34, y - .05, wz[1] + .55), (.36, y - .04, wz[1] + .3)], .022, 8, 'rust', '7a6a5a', sm=1); soft(b, (.34, y - .03, zr + .52), (.09, .065, .22), .5, 'rust', '7a6a5a', 14); pipe(b, [(.36, y - .03, zr + .32), (.42, y - .03, zr + .1), (.42, y - .035, zr - .05)], .022, 10, 'rust', '8a7a6a', sm=1); soft(b, (-.3, y + .01, zr + .42), (.28, .09, .2), .4, 'rust', '4a4844', 12)

def trim(b, k):
    """То, что видно вблизи: личинки, шильдики, карты дверей, педали, рычаги, ремни, козырьки, нити обогрева, хомуты выхлопа"""
    from types import SimpleNamespace as NS
    from buildings import text
    k = NS(**k); W, sx, y0, zc = k.W, k.sx, k.y0, k.zc
    for s in (-1, 1):
        for i, (a, c) in enumerate(k.doors):
            disc(b, s * (float(sx(c + .13, k.ys - .01)) + .001), k.ys - .005, c + .13, [(.012, 0), (.011, .004), (.004, .005), (.004, .002), (0, .002)], CHROME, CHR, 16, 90 * s)      # личинка
            xi = lambda z, y: float(sx(z, y)) - .058; m = (a + c) / 2; w = (a - c) / 2 - .05
            soft(b, (s * (xi(m, k.sh + .12) - .03), k.sh + .13, m - .02), (.035, .022, w * .62), .4, 'plain', '2a2523', 18); surf(b, lambda z, y, s=s: (s * (sx(z, y) - .064), y, z), np.linspace(m - w * .9, m + w * .9, 14), np.linspace(k.sill + .12, k.sh + .04, 8), 'fabric', '5a4a3e', (-s, 0, 0), hem=.006); pipe(b, [(s * xi(z, k.sill + .1), k.sill + .1, z) for z in np.linspace(m - w * .9, m + w * .9, 6)], .005, 7, CHROME, CHR)
            disc(b, s * (xi(m, y0 - .1) - .004), y0 - .12, m + w * .3, [(.024, 0), (.022, .008), (0, .01)], CHROME, CHR, 20, -90 * s); pipe(b, [(s * (xi(m, y0 - .1) - .014), y0 - .12, m + w * .3), (s * (xi(m, y0 - .1) - .022), y0 - .18, m + w * .36), (s * (xi(m, y0 - .1) - .04), y0 - .185, m + w * .365)], .007, 10, CHROME, CHR, sm=1); soft(b, (s * (xi(m, y0 - .06) - .006), y0 - .06, m + w * .62), (.008, .012, .035), .5, CHROME, CHR, 14); disc(b, s * (xi(m, k.sill + .2) - .004), k.sill + .2, m + w * .62, [(.06, 0), (.062, .004), (.055, .008), (.05, .004), (0, .002)], 'plain', '161718', 28, -90 * s)
            pipe(b, [(s * (float(sx(c + .06, y0)) - .05), y0 + .01, c + .1), (s * (float(sx(c + .06, y0)) - .05), y0 + .035, c + .1)], .006, 10, 'plain', '1a1b1c')
        pipe(b, [(s * (float(k.XS(k.yr - .1)) - .05), k.yr - .16, k.zc - 1.12), (s * (W - .13), k.sh + .3, k.zc - 1.1), (s * (W - .16), k.sill + .08, k.zc - 1.08)], .0035, 5, 'fabric', '1a1a1c'); surf(b, lambda u, v, s=s: (s * lerp(float(k.XS(k.yr - .1)) - .055, W - .13, v), lerp(k.yr - .16, k.sh + .1, v), k.zc - 1.12 + (u - .5) * .045), (0, 1), np.linspace(0, 1, 8), 'fabric', '222326', (-s, 0, 0), hem=0, both=True)      # ремень
        soft(b, (s * .33, k.yr - .035, k.z1 - .06), (.15, .008, .06), .3, 'fabric', '8a8272', 16, rx=12)      # козырёк
        pipe(b, [(s * (float(sx(z, k.sill + .01)) + .003), k.sill + .012, z) for z in np.linspace(k.wz[0] - k.wr - .1, k.wz[1] + k.wr + .1, 24)], .007, 8, 'plain', '1c1d1e')
        [bolt(b, s * (float(sx(k.wz[j] + cos(a) * (k.wr + .055), k.wr * .97 + sin(a) * (k.wr + .055))) + .001), k.wr * .97 + sin(a) * (k.wr + .055), k.wz[j] + cos(a) * (k.wr + .055), .005, 90 * s, 90) for j in (0, 1) for a in np.linspace(.35, pi - .35, 7) if k.wz[j] > k.zt]
    for i, x in enumerate((-.47, -.38, -.27)): box(b, (x - .025, k.sill + .16, zc - .1), (x + .025, k.sill + .23, zc - .09), 'plain', '1a1b1c', .004); pipe(b, [(x, k.sill + .2, zc - .09), (x, k.sill + .3, zc - .04)], .006, 7, 'rust', '6a6c6e')
    zt_ = zc - .62; soft(b, (0, k.sill + .06, zt_), (.09, .05, .3), .3, 'plain', '2a2624', 20); soft(b, (0, k.sill + .13, zt_ + .08), (.05, .035, .06), .5, 'fabric', '26221f', 18); pipe(b, [(0, k.sill + .13, zt_ + .08), (.005, k.sill + .3, zt_ + .05)], .008, 10, CHROME, CHR); soft(b, (.005, k.sill + .32, zt_ + .047), (.022, .026, .022), .9, 'plain', '1a1b1c', 16); pipe(b, [(.0, k.sill + .1, zt_ - .22), (0, k.sill + .2, zt_ - .04)], .012, 12, 'plain', '1c1d1e'); soft(b, (0, k.sill + .205, zt_ - .03), (.014, .014, .045), .6, 'plain', '1c1d1e', 12, rx=-28)
    box(b, (-.09, y0 - .14, zc - .345), (.12, y0 - .085, zc - .33), 'plain', '141516', .004); box(b, (-.05, y0 - .12, zc - .348), (.08, y0 - .1, zc - .344), LAMP, '6a9a5a', .001); [disc(b, x, y0 - .112, zc - .345, [(.011, 0), (.01, .014), (0, .015)], CHROME, CHR, 16, 180) for x in (-.073, .103)]      # приёмник
    if not k.wagon: [pipe(b, [(x, lerp(k.y0 + .05, k.yr - .07, t), float(k.zb(k.tt(lerp(k.y0 + .05, k.yr - .07, t)))) - .035 * (1 - (x / .6) ** 2)) for x in np.linspace(-.42, .42, 9)], .0016, 4, 'rust', '7a4a2a') for t in np.linspace(.08, .92, 9)]
    if k.badge:
        for t, x, y, h in ((k.badge, -W * .36, k.by + .36, .05),):
            with b.at(x, y, float(k.ZT(x)) - .006, 180): text(b, t, 0, 0, 0, h, CHROME, CHR, .005)
        for s in (-1, 1):
            z = k.wz[0] - k.wr - .22
            with b.at(s * (float(sx(z, k.sy + .1)) + .002), k.sy + .09, z, 90 * s): text(b, k.badge.split()[0], 0, 0, 0, .036, CHROME, CHR, .004)
def boxcar(name, W=.83, zn=2.14, zt=-2.12, wz=(1.32, -1.28), wr=.31, sill=.25, ys=.7, bl=((2.14, .775), (1.2, .855), (.8, .885), (-1.2, .905), (-2.12, .89)), zc=.86, z1=.24, z2=-.86, z3=-1.42, yr=1.415, wt=.57, doors=((.72, -.2), (-.2, -1.0)), lamps='quad', grille='slats', col='ffffff', stripe=None, crown=.03, wagon=False, extra=None, plate='А 041 УЕ', chrome=CHR, side='strip', tails='wide', seatc='4a4038', bump='chrome', fl=.02, H=1.45, wx=.7, cp=.0, bowf=.075, noglass=False, pil=None, wmask=None, gy=(.575, None), by=.43, sy=.56, sh=None, bed=0, rlid=True, seats=True, wood=False, cyw=None, fascia=True, muds=(1,), mir=True, wip=True, ant=True, tz=None, badge='ВОЛНА 1600', **meta):
    b = B(); bz, bq = np.array([p[0] for p in bl][::-1]), np.array([p[1] for p in bl][::-1]); BL = lambda z: np.interp(z, bz, bq); zm = (zn + zt) / 2; hl = (zn - zt) / 2
    ZN = lambda x: zn - .1 * np.abs(np.asarray(x) / W) ** 2.6; ZT = lambda x: zt + .085 * np.abs(np.asarray(x) / W) ** 2.6; wp = lambda z: W * (1 - .055 * np.abs((z - zm) / hl) ** 3.4)
    fy = lambda y: np.interp(y, [sill - .02, sill + .05, lerp(sill, ys, .38), lerp(sill, ys, .68), ys - .03, ys, ys + .035, ys + .5], [.925, .968, .992, .998, 1.004, 1.008, .99, .95]); Ra = wr + .065; ya = wr * .97
    arch = lambda P: np.minimum(*[np.hypot(P[..., 2] - z, (P[..., 1] - ya) * (1.0 if 1 else 1)) - Ra for z in wz]); lip = lambda z, y: fl * sum(np.exp(-(np.clip(np.hypot(z - w, y - ya) - Ra, 0, 9) / .05) ** 2) for w in wz)
    rr = .035; sx = lambda z, y: wp(z) * fy(y) + lip(z, y); zd = sorted({v for d in doors for v in d}) or [-99., 99.]; sh = sill + .09 if sh is None else sh; sill2 = sill + .055; pc = lambda s: col if not stripe else stripe
    # борта
    for s in (-1, 1):
        dz = lambda P: np.where((P[..., 1] > sill2 - .004), np.min([np.abs(P[..., 2] - v) for v in zd], 0), 9); dl = lambda P: np.where((P[..., 2] < zd[-1] + .004) & (P[..., 2] > zd[0] - .004), np.abs(P[..., 1] - sill2), 9); cap = lambda P: np.abs(np.hypot(P[..., 2] - (wz[1] - .42), P[..., 1] - (ys + .0)) - .062)
        zs = sta(ZT(W) + .002, ZN(W) - .002, q(.045, .16), zd); ysn = sta(sill - .02, max(bq), q(.032, .11), (sill2, ys), .006); surf(b, lambda z, y: (s * sx(z, y), y, z), zs, ysn, 'paint', col, (s, 0, 0), (arch, lambda P: BL(P[..., 2]) - rr * .72 - P[..., 1]), (dz, dl) + ((cap,) if s > 0 and HD else ()), hem=.03, grime=.55)
        # ниши колёс
        for z in wz: surf(b, lambda a, x: (s * x, ya + np.sin(a) * (Ra + .015), z + np.cos(a) * (Ra + .015)), np.linspace(-.25, pi + .25, q(22, 9)), (W * .5, W * .98), 'plain', '171513', lambda P: A(0, ya, z) - P * A(0, 1, 1), hem=0); surf(b, lambda a, r: (s * W * .5, ya + np.sin(a) * r, z + np.cos(a) * r), np.linspace(-.25, pi + .25, q(18, 8)), (.02, Ra + .015), 'plain', '171513', (s, 0, 0), hem=0)
        if side == 'strip': surf(b, lambda z, t: (s * (sx(z, sy + t) + .006 + .006 * np.cos(t * 100)), sy + t, z), sta(ZT(W) + .06, ZN(W) - .05, q(.05, .2)), np.linspace(-.016, .016, q(5, 3)), 'plain', RUB, (s, 0, 0), (arch,), (lambda P: np.min([np.abs(P[..., 2] - v) for v in zd], 0),), hem=.008); HD and [surf(b, lambda z, t: (s * (sx(z, sy + k * .017 + t) + .012), sy + k * .017 + t, z), sta(ZT(W) + .06, ZN(W) - .05, .06), (-.0025, .0025), CHROME, CHR, (s, 0, 0), (arch,), hem=.004) for k in (-1, 1)]
        [handle(b, s * (sx(a - .0, .76) + .003) if 0 else s * (sx(c + .13, ys + .06) + .002), ys + .06, c + .13, s) for a, c in doors]
        blink = (zn - .32); box(b, (s * (sx(blink, ys - .06) - .01), ys - .08, blink - .03), (s * (sx(blink, ys - .06) + .012), ys - .048, blink + .03), 'paint' if 0 else 'rust', 'f08a20', .005)
    # капот и багажник
    def lidf(za, zb, sgn):
        def f(u, v):
            x = u * wp(lerp(za, zb(u * W), v)) * .952; z = lerp(za - bowf * .55 * (1 - u * u) * 0, zb(x), v); wx_ = wp(z) * fy(BL(z)); x = u * wx_; y = BL(z) + crown * (1 - np.abs(u) ** 2.4) - rr * roll((np.abs(x) - (wx_ - .045)) / .045) - .045 * roll(((z - zb(x)) * sgn + .06) / .06) + cp * np.exp(-((np.abs(x) - .3) / .035) ** 2) * (sgn > 0); return x, y, z
        return f
    us = np.concatenate([sta(-1, -.94, .015), sta(-.94, .94, q(.055, .22), (-.83, .83), .006)[1:-1], sta(.94, 1, .015)]); hl_ = lambda P: np.where(P[..., 2] < zn - .1, np.abs(np.abs(P[..., 0]) - wp(P[..., 2]) * .8), 9); cf = lambda P: np.where(np.abs(P[..., 0]) < wp(P[..., 2]) * .8, np.abs(P[..., 2] - (zc + .1)), 9)
    stc = (lambda p: stripe if stripe and abs(abs(p[0]) - .17) < .11 else col) if stripe else col
    hb_ = B() if HD else b; surf(hb_, lidf(zc - .02, ZN, 1), us, np.concatenate([sta(0, .93, q(.045, .16), (.12 / (zn - zc),), .005), np.linspace(.945, 1, q(6, 3))]), 'paint', stc, (0, 1, 0), (), (hl_, cf), hem=.02)
    if HD:
        import motor as M_; lf = lidf(zc - .02, ZN, 1); M_.lining(hb_, lambda u, v, o: tuple(np.asarray(k) - (0, o, 0)[i] for i, k in enumerate(lf(np.asarray(u) * .97, v))), zc, W, col if isinstance(col, str) else 'ffffff', 0); [box(hb_, (s * W * .72 - .03, float(BL(zc)) - .055, zc + .0), (s * W * .72 + .03, float(BL(zc)) - .02, zc + .12), 'rust', '3a3c3e', .006) for s in (-1, 1)]; pipe(hb_, [(-.025, float(BL(zn)) - .05, zn - .1), (-.02, float(BL(zn)) - .1, zn - .1), (.02, float(BL(zn)) - .1, zn - .1), (.025, float(BL(zn)) - .05, zn - .1)], .006, 8, 'rust', '8a8c8e', sm=1)
        (M_.bay if zn - zc > .55 else M_.flat)(b, zc + .12, zn - .16, float(BL((zc + zn) / 2)) - .06, W, wz[0], wr, col if isinstance(col, str) else 'ffffff', lambda z: (wp(z) * .985, BL(z) - rr * .72))
        ych = float(BL(zc)) - .03; surf(b, lambda x, z: (x, ych + 0 * x, z), sta(-W * .84, W * .84, .06), sta(zc - .04, zc + .135, .03), 'paint', col, (0, 1, 0), hem=.05); [box(b, (x - .05, ych, zc + .04), (x + .05, ych + .004, zc + .05), 'plain', '101112', .001) for x in np.arange(-W * .55, W * .56, .14)]; pipe(b, [(-W * .84, ych + .004, zc + .137), (W * .84, ych + .004, zc + .137)], .011, 10, 'plain', RUB)
    if not wagon and not bed and rlid:
        cb = lambda P: np.where(np.abs(P[..., 0]) < wp(P[..., 2]) * .8, np.abs(P[..., 2] - (z3 - .1)), 9); hb = lambda P: np.where(P[..., 2] > zt + .1, np.abs(np.abs(P[..., 0]) - wp(P[..., 2]) * .8), 9); surf(b, lidf(z3 + .02, ZT, -1), us, np.concatenate([sta(0, .9, q(.06, .2), (.12 / (z3 - zt),), .006), np.linspace(.92, 1, q(6, 3))]), 'paint', stc, (0, 1, 0), (), (hb, cb), hem=.02)
    # остекление
    yb = float(BL(zc)) - rr + .004; ybr = float(BL(z3)) - rr + .004; tt = lambda y: (y - yb) / (yr - yb); zq = (zc + z3) / 2; XS = lambda y: lerp(float(wp(zq) * fy(BL(zq)) + .002), wt, np.clip(tt(y), -.2, 1.)) + .014 * np.sin(np.clip(tt(y), 0, 1) * pi); zf = lambda t: lerp(zc, z1, t); zb = lambda t: lerp(z3, z2, t); m = .045
    ytop = yr - .035; win = []
    Tz = lambda y: tt(y); fr = [zc - .02 - .1 if 0 else None]
    free = pil is not None; pil = [v for v in zd[1:-1]] if pil is None else sorted(pil, reverse=True); y0 = float(BL(zq)) + .006; y1 = ytop - .02
    edge = [(lambda y: zf(tt(y)) - .075)] + [e for v in pil for e in ((lambda y, v=v: v + .035 * 1), (lambda y, v=v: v - .035 * 1))] + [(lambda y: zb(tt(y)) + (.09 if not wagon else .1))]
    for k in range(0, len(edge), 2): win.append(poly([(edge[k](y0), y0), (edge[k](y1), y1), (edge[k + 1](y1), y1), (edge[k + 1](y0), y0)], .03))
    if wagon and not free: win[-1] = poly([(pil[-1] - .035, y0), (pil[-1] - .035, y1), (zd[0] + .05, y1), (zd[0] + .05, y0)], .03); win.append(poly([(zd[0] - .03, y0), (zd[0] - .03, y1), (zb(tt(y1)) + .1, y1), (zb(tt(y0)) + .1, y0)], .03))
    win = [w for i, w in enumerate(win) if (wmask is None or i in wmask) and min(w(A(0, (y0 + y1) / 2, v)[None])[0] for v in np.linspace(zn, zt, 240)) < -.03]
    for s in (-1, 1):
        gs = lambda u, t: (s * XS(yb + t * (yr - yb)), yb + t * (yr - yb) - rr * 0, lerp(zf(t), zb(t), u)); g2 = lambda u, t, o: (s * (XS(yb + t * (yr - yb)) - o), yb + t * (yr - yb), lerp(zf(t), zb(t), u))
        dzz = lambda P: np.where(P[..., 1] < ytop + .006, np.min([np.abs(P[..., 2] - v) for v in (zd if wagon else zd[1:-1])] or [np.full(P.shape[:-1], 9.)], 0), 9)
        surf(b, gs, np.linspace(0, 1, q(90, 26)), np.linspace(-.03, 1, q(26, 9)), 'paint', col, (s, .2, 0), tuple(win), (dzz,), hem=.028, hemcol='1a1b1c')
        for w in win:
            if not noglass: surf(b, lambda u, t: g2(u, t, .02), np.linspace(0, 1, q(60, 20)), np.linspace(0, 1, q(18, 8)), CLEAR, '9ab0b8', (s, .2, 0), (lambda P: .012 - w(P),), hem=0)
        for w in win:
            zz = np.linspace(zn, zt, 240); ww = [w(A(0, (y0 + y1) / 2, v)[None])[0] for v in zz]; sd = (float(zz[int(np.argmin(ww))]), (y0 + y1) / 2); C_ = contour(w, sd); pipe(b, [(s * (XS(y) + .001), y, z) for z, y in C_], .0085, q(6, 4), 'plain', RUB, cl=True)
            if HD: pipe(b, [(s * (XS(y0 - .012) + .006), y0 - .013, z) for z in np.linspace(min(c[0] for c in C_), max(c[0] for c in C_), 12)], .005, 6, CHROME, CHR)
        pipe(b, [(s * (XS(yr) + .004), yr - .004, z) for z in np.linspace(z1 + .02, z2 - .02, q(16, 5))], .009, q(8, 4), CHROME, CHR if HD else IRON)      # водосток
        if HD: pipe(b, [(s * (XS(yb + t * (yr - yb)) + .002), yb + t * (yr - yb), zf(t) + .004) for t in np.linspace(.02, 1, 12)], .008, 6, CHROME, CHR); pipe(b, [(s * (XS(yb + t * (yr - yb)) + .002), yb + t * (yr - yb), zb(t) - .004) for t in np.linspace(.02, 1, 12)], .008, 6, CHROME, CHR)
        if mir: mirror(b, s * (XS(y0 + .03)), y0 + .06, zf(tt(y0)) - .13, s, 'paint', col)
    def shield(front):
        z_ = zf if front else zb; sg = 1 if front else -1; bw = bowf if front else bowf * .7
        f = lambda u, t, o=0.: (u * XS(yb + t * (yr - yb)), yb + t * (yr - yb) + .0 - o * .5, z_(t) + sg * (bw * (1 - u * u) - o)); X0, X1, ya_, yb_ = XS(y0) - m, XS(y1) - m, y0 + .02, y1 - .005; g = poly([(-X0, ya_), (X0, ya_), (X1, yb_), (-X1, yb_)], .05, (0, 1)); out = (0, .5, sg)
        surf(b, f, np.linspace(-1, 1, q(48, 14)), np.linspace(-.06, 1, q(24, 8)), 'paint', col, out, (g,), hem=.02, hemcol='1a1b1c'); 
        if not noglass: surf(b, lambda u, t: f(u, t, .012), np.linspace(-1, 1, q(36, 12)), np.linspace(0, 1, q(16, 7)), CLEAR, '9ab0b8', out, (lambda P: .012 - g(P),), hem=0)
        pipe(b, [(x, y, float(z_(tt(y)) + sg * (bw * (1 - (x / XS(y)) ** 2) + .002))) for x, y in contour(g, (0, (ya_ + yb_) / 2), (0, 1))], .012, q(7, 4), 'plain', RUB, cl=True)
        def pn(x, t): y = lerp(ya_, yb_, t); p = A(x, y, z_(tt(y)) + sg * bw * (1 - (x / XS(y)) ** 2)); n = A(0, (z_(0) - z_(1)) * sg / (yr - yb) * 1., sg * 1.); return p, n / np.linalg.norm(n)
        return pn
    pn = shield(1); wip and (wiper(b, -.42, pn, .0, .3), wiper(b, .06, pn, .0, .3)); shield(0)
    zr1, zr2 = z1, z2
    def roof(u, v): x = u * wt; za, zz = zr1 + bowf * (1 - u * u), zr2 - bowf * .7 * (1 - u * u); z = lerp(za, zz, v); y = yr + .045 * (1 - np.abs(u) ** 2.2) * (np.sin(np.clip(v, 0, 1) * pi) ** .35) ; return x, y, z
    surf(b, roof, np.concatenate([sta(-1, -.9, .02), sta(-.9, .9, q(.08, .25))[1:-1], sta(.9, 1, .02)]), np.concatenate([np.linspace(0, .06, q(6, 2))[:-1], np.linspace(.06, .94, q(20, 6)), np.linspace(.94, 1, q(6, 2))[1:]]), 'paint', stc, (0, 1, 0), hem=.01)
    # нос
    yh = float(BL(zn)) - .045; nx_ = lambda x: wp(ZN(x)) * 1.; f = lambda u, y: (u * wp(zn - .1) * fy(y), y, ZN(u * W) + .012 * np.sin((y - by + .13) / (yh - by + .13) * pi)); cuts = []; gy0, gy1 = gy[0], gy[1] or yh - .045; f0 = by - .13
    lx = W - .2
    if lamps == 'quad': cuts += [rbox(s * (W - .335) - .125, s * (W - .335) + .125, gy0 - .01, gy1 + .01, .02, (0, 1)) for s in (-1, 1)]; gx = W - .48
    elif lamps == 'round': cuts += [lambda P, s=s: np.hypot(P[..., 0] - s * lx, P[..., 1] - (gy0 + gy1) / 2) - .098 for s in (-1, 1)]; gx = lx - .13
    elif lamps == 'duo': cuts += [lambda P, x=x: np.hypot(P[..., 0] - x, P[..., 1] - (gy0 + gy1) / 2) - .078 for s in (-1, 1) for x in (s * (W - .15), s * (W - .32))]; gx = W - .42
    cuts.append(rbox(-gx, gx, gy0, gy1, .015, (0, 1))); surf(b, f, sta(-1, 1, q(.04, .15)), sta(f0, yh, q(.028, .1)), 'paint', col, (0, 0, 1), tuple(cuts), hem=.045, grime=.4); surf(b, lambda u, y: (u * W * .9, y, ZN(u * W) - .07), np.linspace(-1, 1, 9), (by, yh), 'plain', '0c0d0e', (0, 0, 1), hem=0); cy = (gy0 + gy1) / 2
    for s in (-1, 1):
        a = -math.degrees(math.atan(.1 * 2.6 * (.7) ** 1.6 / W)) * -s
        if lamps == 'quad': blamp(b, s * (W - .335) - .118, s * (W - .335) + .118, gy0, gy1, float(ZN(W - .335)) - .004, s * 9); blamp(b, s * (W - .135) - .05, s * (W - .135) + .05, gy0, gy1, float(ZN(W - .135)) + .006, s * 22, 'f0952a', 'rust', 3)
        elif lamps == 'round': rlamp(b, s * lx, cy, float(ZN(lx)) - .002, .088, s * 8); blamp(b, s * lx - .05, s * lx + .05, gy0 - .12, gy0 - .075, float(ZN(lx)) + .008, s * 12, 'f0952a', 'rust', 3)
        else: [rlamp(b, s * x, cy, float(ZN(x)) - .002, .07, s * 6) for x in (W - .15, W - .32)]
    gz = lambda x: float(ZN(x)) - .012; pipe(b, [(x, y, gz(x) + .014) for x, y in [(-gx, gy0), (-gx * .5, gy0), (0, gy0), (gx * .5, gy0), (gx, gy0), (gx, gy1), (gx * .5, gy1), (0, gy1), (-gx * .5, gy1), (-gx, gy1)]], .009, q(8, 4), CHROME, chrome, cl=True)
    n = 9 if grille == 'slats' else 5
    for k in range(n if HD else 4): y = lerp(gy0, gy1, (k + .5) / (n if HD else 4)); pipe(b, [(x, y, gz(x) - .004) for x in np.linspace(-gx, gx, q(9, 3))], .0062 if grille == 'slats' else .009, q(6, 4), SATIN, 'b0b4b8' if grille == 'slats' else '2a2c2e')
    if HD: [box(b, (x - .003, gy0, gz(x) - .018), (x + .003, gy1, gz(x) - .006), 'plain', '1a1b1c', .001) for x in np.linspace(-gx, gx, 13 if grille == 'slats' else 25)]; soft(b, (0, cy, gz(0) + .012), (.05, .03, .01), .5, CHROME, CHR, 12); soft(b, (0, cy, gz(0) + .02), (.036, .018, .006), .6, 'paint' if 0 else 'rust', '8a2a22', 10)
    # корма
    ty = float(BL(zt)) - .045; g = lambda u, y: (u * wp(zt + .1) * fy(y), y, ZT(u * W) - .014 * np.sin((y - by + .13) / (ty - by + .13) * pi)); tw = .22 if tails == 'wide' else .1; ty0, ty1 = tz or ((.585, ty - .035) if tails != 'tall' else (by + .13, 1.0)); sm_ = by + .1
    if not wagon: surf(b, g, sta(-1, 1, q(.04, .15)), sta(f0, ty, q(.028, .1), (sm_,)), 'paint', col, (0, 0, -1), tuple(rbox(s * (W - .1) - tw * (s > 0) * 1, s * (W - .1) + tw * (s < 0), ty0, ty1, .015, (0, 1)) for s in (-1, 1)), (lambda P: np.where(np.abs(P[..., 0]) < W * .8, np.abs(P[..., 1] - sm_), 9),), hem=.03, grime=.5)
    else:
        surf(b, g, sta(-1, 1, q(.05, .18)), sta(f0, ybr + .02, q(.03, .1), (sm_,)), 'paint', col, (0, 0, -1), (), (lambda P: np.where(np.abs(P[..., 0]) < W * .8, np.abs(P[..., 1] - sm_), 9), lambda P: np.where(P[..., 1] > sm_, np.abs(np.abs(P[..., 0]) - W * .8), 9)), hem=.03, grime=.5)
    for s in (-1, 1) if tails else ():
        x0, x1 = sorted((s * (W - .1), s * (W - .1 - tw)));
        if tails == 'round': [disc(b, s * (W - .2 - k * .17), (ty0 + ty1) / 2, float(ZT(W - .2)) - .004, [(.07, -.02), (.075, .01), (.066, .014), (.045, .02), (0, .024)], RED, 'c82018', None, 180) or disc(b, s * (W - .2 - k * .17), (ty0 + ty1) / 2, float(ZT(W - .2)) + .002, [(.07, 0), (.085, .008), (.076, .018), (.068, .014)], CHROME, CHR, None, 180) for k in (0, 1)]
        elif tails == 'tall': blamp(b, s * (W - .09) - .05, s * (W - .09) + .05, ty0, ty0 + .22, float(ZT(W - .09)) - .006, 180 - s * 12, 'c82018', RED, 3); blamp(b, s * (W - .09) - .05, s * (W - .09) + .05, ty0 + .225, ty0 + .3, float(ZT(W - .09)) - .006, 180 - s * 12, 'f0952a', 'rust', 3); blamp(b, s * (W - .09) - .05, s * (W - .09) + .05, ty0 + .305, ty0 + .36, float(ZT(W - .09)) - .006, 180 - s * 12, 'f0f0e8', LAMP, 3)
        else: z = float(ZT(W - .1 - tw / 2)) - .004; blamp(b, x0, lerp(x0, x1, .62) if s < 0 else x1 - (x1 - x0) * 0 if 0 else lerp(x0, x1, .62), ty0, ty1, z, 180 - s * 5, 'c82018', RED, 6); blamp(b, lerp(x0, x1, .64), x1, ty0, ty1, z, 180 - s * 5, 'f0952a' if s > 0 else 'c82018', 'rust' if s > 0 else RED, 3)
    if bump: [bumper(b, ZZ, W, by, sg, col=CHR if bump == 'chrome' else '3a3c3e', layer=CHROME if bump == 'chrome' else 'plain') for ZZ, sg in ((ZN, 1), (ZT, -1))]
    surf(b, lambda u, y: (u * W * .9, y, ZN(u * W) - .02 - (by - .07 - y) * .35), np.linspace(-1, 1, q(17, 7)), sta(by - .23, by - .11, .04), 'plain', '232426', (0, 0, 1), hem=.01); plate_(b, 0, by, float(ZN(0)) + .1, 0, plate); plate_(b, 0, by + .24, float(ZT(0)) - .022, 180, plate)
    # салон
    box(b, (-W * .84, sill + .01, z3 + .1), (W * .84, sill + .05, zc), 'plain', '2a2624', .004); dash(b, wp(zq) * .86, y0 - .01, zc - .04); steer(b, -.36, y0 + .02, zc - .42); [seat(b, x, sh, zc - .88, seatc) for x in (-.36, .36)]
    if seats and not bed and (len(doors) > 1 or wagon): seat(b, 0, sh, zd[0] + .18 if len(doors) > 1 else -.9, seatc, bench=.6, back=.56, head=False)
    [surf(b, lambda z, y: (s * (sx(z, y) - .055), y, z), sta(z3 if not wagon else zt + .1, zc, .12), sta(sill + .05, y0, .09), 'plain', '3a3230', (-s, 0, 0), (arch,), hem=0) for s in (-1, 1)]; surf(b, lambda u, v: (u * wt * .97, yr - .012 + .03 * (1 - u * u), lerp(z1, z2, v)), np.linspace(-1, 1, 7), np.linspace(0, 1, 5), 'fabric', '8a8272', (0, -1, 0), hem=0)
    if not bed: box(b, (-W * .78, y0 - .03, z3 + .02) if not wagon else (-W * .78, sill + .27, zt + .12), (W * .78, y0 - .01, z3 + .34) if not wagon else (W * .78, sill + .3, z3 + .4), 'fabric', '3a3432', .006); soft(b, (0, ytop - .02, z1 - .02), (.1, .03, .012), .5, 'plain', '1c1c1e', q(10, 4)); surf(b, lambda u, y: (u * W * .84, y, zc + .0 * u), (-1, 1), (sill + .03, y0 - .02), 'plain', '1c1a1a', (0, 0, -1), hem=0, both=True)
    under(b, W, zn, zt, wz, wr, sill - .01); [box(b, (s * (wx - .09), .13, z - wr - .13), (s * (wx + .1), wr + .02, z - wr - .118), 'plain', RUB, .003) for s in (-1, 1) for z in [wz[k] for k in muds]]
    if HD and ant: pipe(b, [(-W * .86, float(BL(zc)) + .01, zc + .05), (-W * .88, float(BL(zc)) + .75, zc - .12)], .003, 5, 'rust', '4a4c50')
    if HD: trim(b, dict(W=W, sx=sx, sill=sill, sill2=sill2, y0=y0, zc=zc, z3=z3, zt=zt, ZT=ZT, doors=doors, sh=sh, by=by, ys=ys, yr=yr, z1=z1, z2=z2, wt=wt, XS=XS, zb=zb, tt=tt, arch=arch, badge=badge, wagon=wagon, wz=wz, wr=wr, sy=sy))
    if extra: extra(b, dict(W=W, yr=yr, z1=z1, z2=z2, sx=sx, XS=XS, BL=BL, wt=wt, y0=y0, y1=y1, zb=zb, tt=tt, ybr=ybr, zt=zt, z3=z3, ZT=ZT, wp=wp, fy=fy, yb=yb, bowf=bowf, col=col))
    if HD: hy = float(BL(zc)); P_ = np.array(hb_.p); P_ -= (0, hy, zc); hb_.p = P_.tolist(); hb_.meta = dict(noground=1); hb_.done('hd_hood_' + name)
    r4 = lambda *a: [round(float(v), 3) for v in a]; mt = dict(nose=r4(zn, by), tail=r4(zt, by), roof=r4(yr + .045, z1, z2, wt), hood=r4(BL(zc), zc, zn, BL(zn)), side=r4(sill, BL(zq), wz[0] - Ra, (wz[1] if wz[1] > zt else zt) + Ra * (wz[1] > zt), sx(zq, ys)), win=r4(y0, y1, zc, z3, XS(y0), wt, z1, z2), eng=r4(float(BL((zc + zn) / 2)) - .56, zc + .12 + (zn - zc - .28) * .42, min(1., (zn - zc - .28) / 1.05))); b.meta = dict(mt=mt, L=round(zn - zt + .1, 2), W=round(W * 2 + .04, 2), H=H, wz=list(wz), wr=wr, wx=wx, **meta); b.done(('hd_' if HD else '') + 'car_' + name)

def sedan(): boxcar('sedan')
def wagon():
    def rack(b, k):
        for s in (-1, 1): pipe(b, [(s * (k['wt'] - .06), k['yr'] + .03, k['z1'] - .1), (s * (k['wt'] - .06), k['yr'] + .1, k['z1'] - .16), (s * (k['wt'] - .06), k['yr'] + .1, k['z2'] + .16), (s * (k['wt'] - .06), k['yr'] + .03, k['z2'] + .1)], .013, 8, CHROME, CHR, sm=1)
        [pipe(b, [(-k['wt'] + .06, k['yr'] + .1, z), (k['wt'] - .06, k['yr'] + .1, z)], .011, 7, CHROME, CHR) for z in np.linspace(k['z1'] - .3, k['z2'] + .3, 4)]
    boxcar('wagon', wagon=True, z2=-1.78, z3=-2.0, zt=-2.1, tails='tall', bl=((2.14, .775), (1.2, .855), (.8, .885), (-1.2, .9), (-2.1, .9)), extra=rack, seatc='5a3a30', plate='К 772 ОХ')
def lightbar(b, y, z, w=.52):
    box(b, (-w - .02, y, z - .1), (w + .02, y + .035, z + .1), 'plain', '26282b', .01); [soft(b, (s * w * .62, y + .09, z), (w * .36, .055, .1), .3, RED, c, q(14, 6)) for s, c in ((-1, '2a50ff'), (1, 'ff2a1a'))]; soft(b, (0, y + .085, z), (w * .2, .05, .085), .35, SATIN, 'c8ccd0', q(12, 5)); [pipe(b, [(s * (w - .06), y - .03, z), (s * (w - .06), y + .02, z)], .018, 8, 'rust', IRON) for s in (-1, 1)]
def police():
    def kitp(b, k):
        lightbar(b, k['yr'] + .055, -.28)
        if HD:
            from buildings import text
            for s in (-1, 1):
                with b.at(s * (k['sx'](-.3, .4) + .012), .36, -.28, 90 * s): text(b, 'ПОЛИЦИЯ', 0, 0, 0, .15, 'plain', '1c2c5a', .002)
        for s in (-1, 1): surf(b, lambda z, t: (s * (k['sx'](z, .62 + t) + .0045), .62 + t, z), sta(-1.75, 1.8, q(.06, .2)), np.linspace(-.035, .035, 3), 'plain', '2a4a9a', (s, 0, 0), (lambda P: np.minimum(*[np.hypot(P[..., 2] - w, P[..., 1] - .3) - .39 for w in (1.32, -1.28)]),), hem=0)
        pipe(b, [(-.52, .36, 2.22), (-.52, .76, 2.3), (.52, .76, 2.3), (.52, .36, 2.22)], .024, q(12, 6), 'plain', '1c1e20', sm=2); [pipe(b, [(x, .36, 2.24), (x, .76, 2.3)], .018, q(9, 5), 'plain', '1c1e20') for x in (-.2, .2)]; pipe(b, [(-.52, .56, 2.27), (.52, .56, 2.27)], .018, q(9, 5), 'plain', '1c1e20'); rlamp(b, -.9, .98, .78, .05, 0, DARK)
    boxcar('police', side='', grille='mesh', extra=kitp, seatc='2a3038', plate='О 102 РМ')
def muscle():
    def pack(b, k):
        soft(b, (0, k['BL'](1.35) + .06, 1.3), (.24, .06, .36), .4, 'paint', '22252a', q(16, 7)); box(b, (-.19, float(k['BL'](1.3)) + .05, 1.62), (.19, float(k['BL'](1.3)) + .1, 1.665), 'plain', '0c0d0e', .01)      # воздухозаборник
        surf(b, lambda u, v: (u * .86, .98 + .035 * np.cos(u * 1.4) + .035 * v, -2.18 - .16 * v + .02), np.linspace(-1, 1, q(20, 8)), np.linspace(0, 1, q(7, 3)), 'paint', '22252a', (0, 1, 0), hem=.02, both=True); [box(b, (s * .6 - .02, .84, -2.24), (s * .6 + .02, .99, -2.12), 'paint', '22252a', .006) for s in (-1, 1)]
        for s in (-1, 1):
            pipe(b, [(s * .78, .24, .7), (s * .87, .2, .5), (s * .89, .2, -.5), (s * .93, .2, -.72)], .032, q(12, 6), CHROME, CHR, sm=1); [box(b, (s * k['sx'](z, .6) - .004 * s, .52, z - .012), (s * (k['sx'](z, .6) + .012), .66, z + .012), 'plain', '141516', .003) for z in (.86, .92, .98)]
    boxcar('muscle', W=.9, zn=2.4, zt=-2.4, wz=(1.52, -1.42), wr=.34, sill=.22, ys=.66, bl=((2.4, .74), (1.4, .83), (.6, .87), (-.9, .9), (-1.4, .96), (-2.4, .86)), zc=.55, z1=-.15, z2=-.8, z3=-1.62, yr=1.29, wt=.56, doors=((.42, -.72),), lamps='duo', grille='mesh', stripe='23262b', side='', tails='round', extra=pack, seatc='1c1a1a', wx=.76, H=1.35, fl=.035, cp=.02, tz=(.56, .74), plate='В 350 МС', H2=0)
def bull(b, y0, y1, z, w, r=.028, col='2a2c2e'):
    pipe(b, [(-w, y0, z - .1), (-w, y0 + .1, z), (-w * .9, y1, z), (w * .9, y1, z), (w, y0 + .1, z), (w, y0, z - .1)], r, q(12, 6), 'rust', col, sm=2); pipe(b, [(-w, (y0 + y1) / 2, z), (w, (y0 + y1) / 2, z)], r * .8, q(10, 5), 'rust', col); [pipe(b, [(x, y0 + .02, z - .03), (x, y1, z)], r * .7, q(9, 5), 'rust', col) for x in (-w * .45, w * .45)]
def rack(b, w, z0, z1, y, col='26282b', n=6):
    [pipe(b, [(-w, yy, z0), (w, yy, z0), (w, yy, z1), (-w, yy, z1)], .013, q(8, 4), 'rust', col, cl=True) for yy in (y + .07, y + .19)]; [pipe(b, [(-w, y + .07, z), (w, y + .07, z)], .01, q(7, 4), 'rust', col) for z in np.linspace(z0, z1, q(n + 3, n))]; [pipe(b, [(s * w, y - .03, z), (s * w, y + .19, z)], .012, q(7, 4), 'rust', col) for s in (-1, 1) for z in np.linspace(z0, z1, 4)]
def jerry(b, x, y, z, ry=0, col='7a2a20'):
    with b.at(x, y, z, ry): soft(b, (0, .2, 0), (.17, .2, .085), .22, SATIN, col, q(14, 6)); [pipe(b, [(-.12, .06, s * .087), (.12, .34, s * .087)], .008, 5, SATIN, col) or pipe(b, [(.12, .06, s * .087), (-.12, .34, s * .087)], .008, 5, SATIN, col) for s in (-1, 1)] if HD else None; disc(b, .1, .4, 0, [(.03, 0), (.03, .04), (0, .042)], 'rust', '3a3c3e', 12, 0, 0); pipe(b, [(-.13, .39, 0), (-.12, .43, 0), (.02, .43, 0), (.03, .39, 0)], .01, 6, SATIN, col, sm=1)
def bag(b, x, y, z, r=(.3, .13, .2), col='5a5a3a', ry=0):
    with b.at(x, y, z, ry): soft(b, (0, r[1], 0), r, .5, 'fabric', col, q(18, 7), shape=lambda P: P * (1 + .05 * np.sin(P[:, :1] * 17 + P[:, 2:] * 11))); [pipe(b, [(k * r[0], r[1] + r[1] * 1.03 * sin(a), r[2] * 1.03 * cos(a)) for a in np.linspace(-.4, pi + .4, q(14, 6))], .012, q(6, 4), 'fabric', '2a241c') for k in (-.45, .45)]
def tire_(b, x, y, z, r, w, ry=0, rx=0, rz=0):
    ri = r * .6
    with b.at(x, y, z, ry, 1, rx, rz): smooth(b, [(ri, -w / 2 * .8), (ri + .03, -w / 2), (r - .03, -w / 2), (r, -w / 2 * .7), (r, w / 2 * .7), (r - .03, w / 2), (ri + .03, w / 2), (ri, w / 2 * .8), (ri - .01, 0), (ri, -w / 2 * .8)], q(48, 16), 'plain', '1e1f21'); HD and [box(b, (-w / 2 * .9, 0, 0), (0, 0, 0)) for _ in ()]
OFF = dict(bump='black', side='', wx=.76)
def uaz():
    def kitu(b, k):
        0
        tire_(b, .28, 1.02, -2.2, .36, .2, 90); disc(b, .28, 1.02, -2.31, [(.21, 0), (.2, .02), (.08, .03), (0, .03)], SATIN, 'c0c4c8', None, 180)
        for s in (-1, 1): box(b, (s * .8 - .1, .36, -.95), (s * .8 + .13, .4, .82), 'rust', '2c2e30', .012); [pipe(b, [(s * .8, .42, z), (s * .9, .37, z)], .016, 7, 'rust', '2c2e30') for z in (-.7, .6)]
        [box(b, (s * .62 - .03, 1.12, 1.45), (s * .62 + .03, 1.16, 1.53), CHROME, CHR, .008) for s in (-1, 1)]; pipe(b, [(-.3, .52, 2.08), (.3, .52, 2.08)], .05, q(14, 7), 'rust', '3a3c3e')
    boxcar('uaz', col='7a8560', W=.88, zn=1.98, zt=-2.02, wz=(1.28, -1.22), wr=.38, sill=.44, ys=.9, bl=((1.98, .99), (1.5, 1.05), (.72, 1.1), (-2.02, 1.12)), zc=.72, z1=.46, z2=-1.86, z3=-1.98, yr=1.84, wt=.74, doors=((.62, -.28), (-.28, -1.02)), lamps='round', grille='mesh', wagon=True, tails='tall', gy=(.72, None), by=.55, sy=.8, extra=kitu, bowf=.03, seatc='3a3a30', H=2.0, L2=0, plate='Т 469 УА', **OFF)
def niva():
    def kitn(b, k): [box(b, (s * k['sx'](z, .52) - .01, .46, z - .3), (s * (k['sx'](z, .52) + .012), .58, z + .3), 'plain', RUB, .008) for s in (-1, 1) for z in (.05,)]
    boxcar('niva', col='a86a4a', W=.83, zn=1.84, zt=-1.82, wz=(1.16, -1.08), wr=.36, sill=.4, ys=.82, bl=((1.84, .9), (1., .97), (.6, 1.0), (-1.82, 1.02)), zc=.62, z1=.08, z2=-1.5, z3=-1.78, yr=1.6, wt=.6, doors=((.5, -.42),), pil=(-.42,), lamps='round', grille='slats', wagon=True, tails='tall', gy=(.66, None), by=.52, sy=.74, extra=kitn, H=1.7, fl=.035, plate='Н 121 ВА', **{**OFF, 'wx': .72})
def bedbox(b, W, z0, z1, yb, yt, col, ribs=5):
    """Кузов пикапа: пол с рёбрами, внутренние борта, планширь"""
    box(b, (-W * .9, yb - .02, z1 + .04), (W * .9, yb, z0), 'plain', '2c2e30', .004); [box(b, (-W * .86 + i * W * 1.72 / 11, yb, z1 + .06), (-W * .86 + (i + .5) * W * 1.72 / 11, yb + .012, z0 - .02), 'plain', '34373a', .003) for i in range(11)] if HD else None
    for s in (-1, 1): box(b, (s * W * .9 - .012, yb, z1 + .04), (s * W * .9 + .012, yt, z0), 'paint', col, .004); soft(b, (s * W * .955, yt + .004, (z0 + z1) / 2), (.045, .02, (z0 - z1) / 2 - .01), .25, 'plain', '1c1d1f', q(12, 5)); [box(b, (s * W * .9 - s * .012, yb, z - .03), (s * W * .9 - s * .03, yt - .03, z + .03), 'paint', col, .004) for z in np.linspace(z1 + .25, z0 - .2, ribs)] if HD else None
    box(b, (-W * .9, yb, z0 - .012), (W * .9, yt + .06, z0 + .012), 'paint', col, .004); box(b, (-W * .9, yb, z1 + .02), (W * .9, yt - .01, z1 + .05), 'paint', col, .004)
PK = dict(W=.88, zn=2.5, zt=-2.5, wz=(1.7, -1.55), wr=.38, sill=.42, ys=.86, bl=((2.5, .93), (1.4, 1.0), (1., 1.02), (-2.5, 1.04)), zc=1.12, z1=.62, z2=-.3, z3=-.48, yr=1.66, wt=.64, doors=((.98, -.22),), lamps='quad', grille='mesh', bed=1, tails='tall', gy=(.68, None), by=.54, sy=.76, H=1.75, seatc='4a4640')
def pickup():
    def kitk(b, k):
        bedbox(b, .88, -.56, -2.46, .72, 1.04, k['col']); s_ = [(-.72, 1.08, -.62), (-.66, 1.78, -.66), (.66, 1.78, -.66), (.72, 1.08, -.62)]; pipe(b, s_, .03, q(12, 6), 'plain', '1c1d1f', sm=2); [pipe(b, [(s * .66, 1.72, -.68), (s * .76, 1.08, -1.6)], .026, q(10, 5), 'plain', '1c1d1f') for s in (-1, 1)]
        tire_(b, .42, .84, -1.0, .38, .22, 0, 0, 90); tire_(b, .4, 1.06, -1.02, .38, .22, 20, 0, 90); box(b, (-.78, .73, -1.4), (-.1, 1.02, -.75), 'rust', '4a5a4a', .03); jerry(b, -.5, .73, -1.72, 90); bag(b, .3, .74, -1.95, (.32, .13, .22)); jerry(b, -.2, .73, -1.72, 90, '4a5a3a')
    boxcar('pickup', col='d4ac48', extra=kitk, side='', wx=.78, bump='chrome', plate='Р 520 ТХ', **PK)
def tow():
    def kitt(b, k):
        box(b, (-.86, .98, -2.46), (.86, 1.04, -.56), SATIN, '8a8e92', .012); [box(b, (-.8 + i * .16, 1.04, -2.44), (-.74 + i * .16, 1.047, -.6), SATIN, 'a0a4a8', .002) for i in range(11)] if HD else None; lightbar(b, k['yr'] + .055, .16, .5)
        for s in (-1, 1): pipe(b, [(s * .5, 1.04, -.8), (s * .22, 1.95, -2.1)], .05, q(12, 6), 'paint' if 0 else SATIN, 'd8a020'); pipe(b, [(s * .5, 1.04, -1.9), (s * .22, 1.93, -2.08)], .04, q(10, 5), SATIN, 'd8a020'); box(b, (s * .86 - .05, .56, -1.1), (s * .86 + .02, .96, -.6), SATIN, '6a6e72', .015)
        pipe(b, [(-.26, 1.95, -2.1), (.26, 1.95, -2.1)], .055, q(12, 6), SATIN, 'd8a020'); disc(b, -.03, 1.95, -2.1, [(.09, 0), (.09, .06), (0, .06)], 'rust', '3a3c3e', 20, 90); pipe(b, [(0, 1.98, -2.02), (0, 2.02, -2.16), (0, 1.3, -2.28)], .012, 6, 'rust', '8a8e92'); pipe(b, [(0, 1.3, -2.28), (0, 1.2, -2.28), (.05, 1.13, -2.28), (0, 1.09, -2.28), (-.05, 1.14, -2.28)], .02, 8, 'rust', 'b04030', sm=1)
        box(b, (-.3, 1.05, -.98), (.3, 1.32, -.66), 'rust', '4a4c50', .03); pipe(b, [(-.24, 1.2, -1.06), (.24, 1.2, -1.06)], .1, q(20, 8), 'rust', '7a7e82'); [pipe(b, [(-.22 + i * .034, 1.2, -1.06), (-.2 + i * .034, 1.2, -1.06)], .108, 16, 'rust', '9aa0a4') for i in range(13)] if HD else None
        if HD:
            from buildings import text
            for s in (-1, 1):
                with b.at(s * (k['sx'](.4, .66) + .008), .62, .38, 90 * s): text(b, 'ЭВАКУАТОР', 0, 0, 0, .13, 'plain', '1c1e20', .002)
    boxcar('tow', extra=kitt, side='', wx=.78, bump='black', plate='Э 911 ВК', **{**PK, 'col': 'd8d4c8'})
VAN = dict(W=.97, zn=2.44, zt=-2.44, wz=(1.5, -1.45), wr=.34, wx=.84, sill=.32, ys=.88, bl=((2.44, .98), (2.1, 1.04), (1.9, 1.06), (-2.44, 1.06)), zc=2.0, z1=1.4, z2=-2.3, z3=-2.42, yr=2.02, wt=.83, wagon=True, seats=False, tails='tall', by=.48, sy=.72, gy=(.62, None), H=2.15, bump='black', side='', bowf=.09, tz=(.72, 1.0))
def slide(b, k, s, z0, z1):
    'Сдвижная дверь: шов, направляющая, ручка'
    x = lambda y, z: s * (k['sx'](z, y) + .003); pipe(b, [(x(.98, z), .97, z) for z in np.linspace(z0, z0 - 1.5, 6)], .012, q(7, 4), SATIN, 'a8acb0'); [pipe(b, [(x(y, z) if y < 1.03 else s * (k['XS'](y) + .003), y, z) for y in np.linspace(.4, 1.96, q(14, 5))], .005, 5, 'plain', '101112') for z in (z0, z1)]; handle(b, x(.92, z0 - .12), .92, z0 - .12, s)
def reardoors(b, k, y0=.62, y1=1.96):
    z = float(k['ZT'](0)) - .004; pipe(b, [(0, y0, z), (0, 1.03, z)], .005, 5, 'plain', '101112'); handle(b, .09, .92, z - .004, 0, 180); [box(b, (s * .9 - .02, y, z + .05), (s * .9 + .02, y + .1, z + .09), SATIN, '8a8e92', .008) for s in (-1, 1) for y in (.7, .95)]
def van():
    def kv(b, k):
        slide(b, k, 1, .62, -.72); reardoors(b, k); [crate_(b, x, .42, z, w, h, d) for x, z, w, h, d in ((-.5, -1.9, .6, .42, .6), (.4, -1.95, .7, .5, .55), (.45, -1.2, .5, .36, .5))] if HD else None; [bag(b, x, .42, z, r, c, a) for x, z, r, c, a in ((-.4, -1.2, (.34, .14, .22), '6a5a3a', 0), (-.1, -.7, (.3, .16, .24), '5a6a48', 12))] if HD else None; [box(b, (x - .02, k['yr'] + .03, -2.1), (x + .02, k['yr'] + .055, 1.2), SATIN, 'c8ccd0', .006) for x in (-.55, 0, .55)]
        for s in (-1, 1): surf(b, lambda z, t: (s * (k['sx'](z, .62 + t) + .005), .62 + t, z), sta(-2.3, 2.2, q(.06, .25)), np.linspace(-.05, .05, 3), 'plain', '8a3a2a', (s, 0, 0), (lambda P: np.minimum(*[np.hypot(P[..., 2] - w, P[..., 1] - .33) - .42 for w in (1.5, -1.45)]),), hem=0)
    boxcar('van', doors=((1.62, .72),), pil=(.72, -.62, -1.5), lamps='round', grille='mesh', extra=kv, plate='У 452 БХ', **VAN)
def crate_(b, x, y, z, w, h, d):
    with b.at(x, y, z): [box(b, (-w / 2, i * h / 3 + .006, s * d / 2 - .012), (w / 2, (i + 1) * h / 3 - .006, s * d / 2 + .012), 'planks', 'b09a78', .004) for i in range(3) for s in (-1, 1)]; [box(b, (s * w / 2 - .012, i * h / 3 + .006, -d / 2), (s * w / 2 + .012, (i + 1) * h / 3 - .006, d / 2), 'planks', 'a08a68', .004) for i in range(3) for s in (-1, 1)]; [box(b, (-w / 2 - .02, h, -d / 2 + k * d / 4), (w / 2 + .02, h + .025, -d / 2 + (k + 1) * d / 4 - .012), 'planks', 'b8a280', .004) for k in range(4)]
def ambul():
    def ka(b, k):
        slide(b, k, 1, .62, -.72); reardoors(b, k); lightbar(b, k['yr'] + .055, 1.1, .62); [soft(b, (s * .7, k['yr'] + .06, -2.1), (.09, .06, .09), .5, RED, c, q(12, 5)) for s, c in ((-1, '2a50ff'), (1, 'ff2a1a'))]; soft(b, (0, k['yr'] + .07, -.4), (.42, .09, .55), .3, 'paint', 'e8ecec', q(16, 7)); [box(b, (-.3, k['yr'] + .1 + .0, z), (.3, k['yr'] + .165, z + .03), 'plain', '2a2c2e', .004) for z in (-.7, -.55, -.4, -.25)]
        for s in (-1, 1):
            surf(b, lambda z, t: (s * (k['sx'](z, .74 + t) + .005), .74 + t, z), sta(-2.3, 2.2, q(.06, .25)), np.linspace(-.075, .075, 4), 'plain', 'c02a22', (s, 0, 0), (lambda P: np.minimum(*[np.hypot(P[..., 2] - w, P[..., 1] - .33) - .42 for w in (1.5, -1.45)]),), hem=0)
            f = lambda z, t: (s * (k['XS'](t) + .006), t, z); [surf(b, f, np.linspace(-1.6 - a, -1.6 + a, 5), np.linspace(1.52 - c, 1.52 + c, 5), 'plain', 'c02a22', (s, 0, 0), hem=0) for a, c in ((.24, .08), (.08, .24))]
            if HD:
                from buildings import text
                with b.at(s * (k['sx'](-.1, .56) + .012), .5, -.15, 90 * s): text(b, 'СКОРАЯ ПОМОЩЬ', 0, 0, 0, .13, 'plain', 'c02a22', .002)
    boxcar('ambul', doors=((1.62, .72),), pil=(.72, -.62), wmask=(0, 1), lamps='quad', grille='slats', extra=ka, plate='М 103 СП', **{**VAN, 'bump': 'chrome', 'zn': 2.56, 'zt': -2.6, 'wz': (1.6, -1.5), 'wr': .36, 'wx': .86, 'H': 2.4})
def ice():
    def ki(b, k):
        reardoors(b, k); s = 1; X = lambda y: k['XS'](y); box(b, (X(1.5) - .02, 1.16, -1.35), (X(1.5) + .03, 1.92, .15), CHROME, 'c8ccd0', .02); box(b, (X(1.5) + .02, 1.24, -1.28), (X(1.5) + .036, 1.86, .08), 'plain', '1a1614', .006); box(b, (X(1.2) - .02, 1.14, -1.4), (X(1.2) + .34, 1.18, .2), SATIN, 'd8dce0', .012)
        for i in range(8): z0 = -1.5 + i * .23; c = ('e8506a', 'f4f0e8')[i % 2]; surf(b, lambda z, t: (X(1.92) + .02 + t * .62, 2.04 - .26 * t - .03 * np.sin(t * pi), z), (z0, z0 + .23), np.linspace(0, 1, q(8, 3)), 'fabric', c, (.4, 1, 0), hem=0, both=True)
        for sg in (-1, 1): surf(b, lambda z, t: (sg * (k['sx'](z, .7 + t) + .005), .7 + t + .035 * np.sin(z * 9), z), sta(-2.2, 2.1, q(.05, .2)), np.linspace(-.11, .11, 4), 'plain', 'e88aa0', (sg, 0, 0), (lambda P: np.minimum(*[np.hypot(P[..., 2] - w, P[..., 1] - .33) - .42 for w in (1.45, -1.4)]),), hem=0)
        with b.at(0, k['yr'] + .04, -.3):      # рожок на крыше
            smooth_y(b, [(.001, 0), (.07, .02), (.34, .82), (.37, .84), (.36, .9), (.3, .9)], 'fabric', 'd8a860', q(36, 14)); HD and [pipe(b, [(cos(a + t * 1.4 * d) * (.075 + .27 * t), .03 + .79 * t, sin(a + t * 1.4 * d) * (.075 + .27 * t)) for t in np.linspace(0, 1, 9)], .009, 5, 'fabric', 'b8843c') for a in np.linspace(0, 2 * pi, 9)[:-1] for d in (-1, 1)]
            [soft(b, (0, .98 + i * .2, 0), (.4 - i * .1, .17, .4 - i * .1), .9, 'plain', c, q(20, 8), shape=lambda P: P * (1 + .045 * np.sin(np.arctan2(P[:, 2], P[:, 0]) * 7 + P[:, 1] * 20))[:, None]) for i, c in enumerate(('f4e0e4', 'e88aa0', 'f8f0e4'))]; soft(b, (.05, 1.6, 0), (.075, .075, .075), 1, 'plain', 'c81e2a', q(14, 6)); pipe(b, [(.05, 1.66, 0), (.08, 1.76, .02), (.14, 1.82, .02)], .01, 6, 'plain', '4a6a2a')
        [soft(b, (x, k['yr'] + .1, 1.0), (.11, .08, .14), .5, SATIN, 'c8ccd0', q(12, 5)) or None for x in (-.4, .4)]
        if HD:
            from buildings import text
            for sg in (-1, 1):
                with b.at(sg * (k['sx'](.8, .5) + .012), .48, .8 if sg < 0 else -.2, 90 * sg): text(b, 'ПЛОМБИР', 0, 0, 0, .14, 'plain', '3a6a9a', .002)
    boxcar('ice', doors=((1.62, .72),), pil=(.72,), wmask=(0,), lamps='round', grille='slats', extra=ki, plate='Е 007 МО', **{**VAN, 'bump': 'chrome', 'wz': (1.45, -1.4), 'zn': 2.4, 'zt': -2.4, 'H': 2.2})
def smooth_y(b, prof, layer, col, n):
    'Тело вращения вокруг вертикали с плавными нормалями'
    p = np.array(prof, float); d = np.gradient(p, axis=0); nr, ny = d[:, 1], -d[:, 0]; l = np.maximum(np.hypot(nr, ny), 1e-9); P, N, UV = [], [], []
    for (r, y), a, c in zip(p, nr / l, ny / l):
        for k in range(n + 1): t = 2 * pi * k / n; P.append((r * cos(t), y, -r * sin(t))); N.append((a * cos(t), c, -a * sin(t))); UV.append((k / n * 3, y * 2))
    W = n + 1; b.add(P, N, UV, [(i * W + k, i * W + k + 1, (i + 1) * W + k + 1, (i + 1) * W + k) for i in range(len(p) - 1) for k in range(n)], layer, col)
def truck():
    def kt(b, k):
        [box(b, (s * .42 - .05, .62, -3.35), (s * .42 + .05, .82, 2.4), 'rust', '4a4642', .012) for s in (-1, 1)]; [box(b, (-.42, .66, z - .04), (.42, .76, z + .04), 'rust', '4a4642', .01) for z in (-3.2, -2.3, -1.2, -.2, .8)]; z0, z1, y0, y1, w = 1.12, -3.38, .9, 2.98, 1.18      # рама и фургон
        n = q(46, 16)
        for s in (-1, 1): surf(b, lambda u, v: (s * (w - .018 * (np.sign(np.sin(u * n * 2 * pi / 2)) * np.minimum(1, np.abs(np.sin(u * n * pi)) * 3) * .5 + .5)), v, lerp(z0, z1, u)), np.linspace(0, 1, n * q(8, 3) + 1), (y0 + .06, y1 - .06), 'corrug' if 0 else SATIN, 'b8bcb8', (s, 0, 0), hem=0); [box(b, (s * w - .03, y - .05, z1), (s * w + .025, y + .05, z0), SATIN, '8a8e92', .012) for y in (y0 + .02, y1 - .02)]; [box(b, (s * w - .03, y0, z - .05), (s * w + .025, y1, z + .05), SATIN, '8a8e92', .012) for z in (z0 - .03, z1 + .03)]
        box(b, (-w, y0 - .06, z1), (w, y0, z0), 'planks', '7a6248', .01); box(b, (-w, y1 - .02, z1), (w, y1 + .02, z0), SATIN, 'a8aca8', .015); [box(b, (-w, y1 + .02, z - .025), (w, y1 + .035, z + .025), SATIN, '9a9e9a', .006) for z in np.linspace(z0 - .4, z1 + .4, q(9, 4))]; box(b, (-w + .02, y0, z0 - .02), (w - .02, y1, z0 + .02), SATIN, 'a8aca8', .01)
        for s in (-1, 1): box(b, (s * .02 if s > 0 else -w + .05, y0 + .04, z1 - .03), (w - .05 if s > 0 else -.02, y1 - .05, z1 + .02), SATIN, 'b0b4b0', .012); [pipe(b, [(s * x, y0 + .02, z1 - .05), (s * x, y1 - .04, z1 - .05)], .018, q(9, 5), 'rust', '6a6e72') for x in (.14, .3)]; [box(b, (s * (w - .06) - .04, y, z1 - .05), (s * (w - .06) + .04, y + .1, z1 - .02), 'rust', '6a6e72', .008) for y in (1.2, 1.9, 2.6)]; box(b, (s * .22 - .1, 1.55, z1 - .075), (s * .22 + .1, 1.6, z1 - .045), 'rust', '6a6e72', .008); blamp(b, s * .98 - .11, s * .98 + .11, .66, .78, z1 - .02, 180, 'c82018', RED, 5); box(b, (s * .98 - .24, .36, -2.42), (s * .98 + .22, 1.0, -2.4), 'plain', RUB, .004)
        soft(b, (.86, .62, .35), (.26, .24, .5), .35, SATIN, '9a9e9a', q(16, 7)); [box(b, (.6, .36, z - .025), (1.13, .88, z + .025), 'rust', '3a3c3e', .008) for z in (.08, .62)]; box(b, (-1.1, .4, .0), (-.66, .84, .62), 'plain', '2a2c2e', .03); tire_(b, 0, .6, -2.9, .44, .24, 0, 0, 90)      # бак, АКБ, запаска
        box(b, (-1.16, .5, z1 - .06), (1.16, .62, z1 + .02), 'rust', '5a5450', .02); plate_(b, 0, .56, z1 - .065, 180, 'С 130 ЕР'); pipe(b, [(-1.0, .9, 1.3), (-1.0, 2.55, 1.24), (-1.0, 2.75, 1.16)], .055, q(12, 6), CHROME, 'b8bcc0', sm=1); [soft(b, (x, k['yr'] + .09, 2.4), (.06, .05, .05), .6, LAMP, 'f0a030', q(10, 5)) for x in (-.6, -.2, .2, .6)]
        for s in (-1, 1): [box(b, (s * 1.0 - .12, y, 1.75), (s * 1.0 + .1, y + .04, 2.35 if y < .5 else 2.2), 'rust', '3a3c3e', .01) for y in (.42, .62)]; pipe(b, [(s * 1.06, 1.55, 2.62), (s * 1.3, 1.6, 2.72), (s * 1.3, 2.1, 2.72), (s * 1.06, 2.15, 2.6)], .014, q(8, 4), 'rust', '2a2c2e', sm=1); soft(b, (s * 1.3, 1.85, 2.72), (.1, .2, .045), .4, 'plain', '1c1d1f', q(12, 5)); box(b, (s * 1.3 - .085, 1.68, 2.672), (s * 1.3 + .085, 2.02, 2.678), GLASS, 'b8c8d0', .004)
        if HD:
            from buildings import text
            for s in (-1, 1):
                with b.at(s * (w + .008), 1.85, -1.1, 90 * s): text(b, 'СЕВЕРТРАНС', 0, 0, 0, .46, 'plain', '2a5a8a', .004)
    boxcar('truck', col='5a88b4', W=1.1, zn=3.3, zt=1.32, wz=(2.35, -1.7), wr=.46, wx=.98, sill=.62, ys=1.2, bl=((3.3, 1.36), (3.0, 1.42), (2.7, 1.44), (1.32, 1.44)), zc=2.92, z1=2.62, z2=1.42, z3=1.34, yr=2.32, wt=.96, doors=((2.78, 1.62),), pil=(), wmask=(0,), wagon=True, seats=False, lamps='round', grille='mesh', tails='', gy=(.92, None), by=.68, sy=1.0, side='', bump='black', sh=.86, muds=(), mir=False, ant=False, extra=kt, H=3.1, bowf=.06, rtail=0, plate='С 130 ЕР')
def bus():
    pl = (3.55, 2.35, 1.05, -.25, -1.55, -2.85, -4.05)
    def kb(b, k):
        W, X = 1.25, k['XS']
        for s in (-1, 1): surf(b, lambda z, t: (s * (k['sx'](z, .78 + t) + .005), .78 + t, z), sta(-5.05, 5.0, q(.08, .4)), np.linspace(-.3, .16, 6), 'plain', '1f6a74', (s, 0, 0), (lambda P: np.minimum(*[np.hypot(P[..., 2] - w, P[..., 1] - .465) - .56 for w in (3.3, -2.9)]),), hem=0); surf(b, lambda z, t: (s * (k['sx'](z, .99 + t) + .007), .99 + t, z), sta(-5.05, 5.0, q(.1, .5)), np.linspace(-.02, .02, 3), 'plain', 'd8b04a', (s, 0, 0), hem=0)
        for z0 in (4.62, .72):      # складные двери справа по ходу
            for i in range(2): z = z0 - i * .44; box(b, (-W - .012, .42, z - .43), (-W + .03, 2.55, z), 'plain', '2a2c2e', .02); box(b, (-X(1.9) - .035, 1.36, z - .37), (-X(1.9) - .02, 2.45, z - .06), CLEAR, '9ab0b8', .01); box(b, (-W - .018, .56, z - .37), (-W - .008, 1.2, z - .06), CLEAR, '9ab0b8', .01)
        for z in np.arange(3.0, -4.2, -.82): [seat(b, x, .74, z, ('2a5a6a', '6a3a30')[int(z * 7) % 2], back=.5, w=.21, head=False) for x in ((.88, .42, -.88) if not .1 < z < 1. else (.88, .42))] if HD or int(z * 10) % 2 else None
        [pipe(b, [(x, 2.45, 4.0), (x, 2.45, -4.4)], .014, q(8, 4), CHROME, CHR) for x in (-.4, .3)]; [pipe(b, [(x, .8, z), (x, 2.45, z)], .014, q(8, 4), CHROME, 'd8a840') for x, z in ((-.4, 3.4), (-.4, 1.0), (.3, -1.2), (-.4, -2.6))]; box(b, (-1.1, .5, -5.0), (1.1, .62, 4.6), 'plain', '3a3a38', .01)
        box(b, (-.62, 2.46, 5.0), (.62, 2.72, 5.12), 'plain', '16181a', .03); [box(b, (-.42, y1_, z - .4), (.42, y1_ + .08, z + .4), SATIN, 'd0d4d4', .03) for y1_, z in ((2.82, 2.4), (2.82, -2.2))]; soft(b, (0, 2.92, -.2), (.7, .1, .9), .3, SATIN, 'd8dcdc', q(16, 7))
        if HD:
            from buildings import text; text(b, '7 РАССВЕТ', 0, 2.52, 5.125, .15, LAMP, 'ffb040', .004)
        for s in (-1, 1): pipe(b, [(s * 1.1, 2.62, 5.0), (s * 1.36, 2.6, 5.24), (s * 1.4, 2.3, 5.26)], .016, q(8, 4), 'plain', '1c1d1f', sm=1); soft(b, (s * 1.4, 2.08, 5.26), (.1, .22, .05), .4, 'plain', '1c1d1f', q(12, 5)); box(b, (s * 1.4 - .085, 1.9, 5.205), (s * 1.4 + .085, 2.26, 5.212), GLASS, 'b8c8d0', .004); [box(b, (s * k['sx'](z, .5) - .01, .4, z - .4), (s * (k['sx'](z, .5) + .008), .68, z + .4), 'paint', 'e8e8e4', .008) for z in (-4.2, 1.6, -.8)]
        [box(b, (-.5, 1.0 + i * .045, -5.2), (.5, 1.025 + i * .045, -5.17), 'plain', '1a1b1c', .003) for i in range(6)]; pipe(b, [(.8, .34, -4.6), (.8, .32, -5.3)], .045, q(12, 6), 'rust', '7a6a5a')
    boxcar('bus', W=1.25, zn=5.15, zt=-5.15, wz=(3.3, -2.9), wr=.48, wx=1.06, sill=.36, ys=1.08, bl=((5.15, 1.3), (-5.15, 1.32)), zc=5.02, z1=4.78, z2=-4.98, z3=-5.08, yr=2.74, wt=1.14, doors=(), pil=pl, wagon=True, seats=False, lamps='round', grille='mesh', tails='tall', gy=(.72, .98), by=.52, side='', bump='chrome', sh=.8, mir=False, ant=False, extra=kb, H=3.1, bowf=.16, tz=(.74, 1.1), plate='А 700 ВТ', cp=0)
def armor():
    """Броневик: сварной корпус из скошенных листов, башня, люки, приборы наблюдения"""
    b = B(); W, WT = 1.06, .8; G, D2 = '5f6a4c', '3c4632'
    def camo(p): k = sin(p[0] * 2.3 + p[2] * 1.9) + sin(p[2] * 3.1 - p[1] * 2.7 + 1.3) + .6 * sin(p[0] * 5.1 + p[1] * 4.3); return '414c36' if k > .75 else '84764f' if k < -1.25 else G
    def leaf(a, c, d, e, cuts=(), col=camo, step=.09):      # лист брони между четырьмя углами
        P = [np.array(v, float) for v in (a, c, d, e)]; m = sum(P) / 4; lu, lv = np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[3] - P[0]); f = lambda u, v: np.moveaxis(P[0] * ((1 - u) * (1 - v))[..., None] + P[1] * (u * (1 - v))[..., None] + P[2] * (u * v)[..., None] + P[3] * ((1 - u) * v)[..., None], -1, 0)
        surf(b, lambda u, v: tuple(f(*np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)))), np.linspace(0, 1, max(2, round(lu / q(step, .3)))), np.linspace(0, 1, max(2, round(lv / q(step, .3)))), 'paint', col, m - A(0, 1.1, m[2] * .55), cuts, hem=.03)
    weld = lambda *P, r=.018: pipe(b, P, r, q(8, 4), 'paint', '55603f')
    arch = tuple((lambda P, z=z: np.hypot(P[..., 2] - z, (P[..., 1] - .5) * 1.02) - .64) for z in (1.75, -1.6))
    for s in (1, -1):
        leaf((s * W, .5, 2.5), (s * W, .5, -2.55), (s * W, 1.28, -2.65), (s * W, 1.28, 2.1), arch); leaf((s * W, 1.28, 1.35), (s * W, 1.28, -2.65), (s * WT, 2.08, -2.2), (s * WT, 2.08, .75)); leaf((s * W, .5, 2.5), (s * W, 1.28, 2.1), (s * .84, 1.12, 2.66), (s * .84, .5, 2.6)); leaf((s * W, 1.28, 2.1), (s * W, 1.28, 1.35), (s * .84, 1.3, 1.35), (s * .84, 1.12, 2.66))
        weld((s * W, 1.28, 2.1), (s * W, 1.28, -2.65), (s * WT, 2.08, -2.2), (s * WT, 2.08, .75), (s * W, 1.28, 1.35)); weld((s * W, .5, 2.5), (s * W, 1.28, 2.1), (s * .84, 1.12, 2.66), (s * .84, .5, 2.6)); weld((s * W, .5, -2.55), (s * W, 1.28, -2.65))
        for z in (1.75, -1.6):      # крылья с отбортовкой и болтами
            an = np.linspace(-.12, pi + .12, q(26, 9)); surf(b, lambda a, x, z=z, s=s: (s * x, .5 + .67 * np.sin(a), z + .67 * np.cos(a)), an, (W - .02, W + .06, W + .14), 'paint', D2, lambda P, z=z: np.stack([P[..., 0] * 0, P[..., 1] - .5, P[..., 2] - z], -1), hem=.02, both=True); [bolt(b, s * (W + .004), .5 + .72 * sin(a), z + .72 * cos(a), .016, 90 * s, 90) for a in np.linspace(.1, pi - .1, 9)]
            surf(b, lambda a, x, z=z, s=s: (s * x, .5 + .63 * np.sin(a), z + .63 * np.cos(a)), an, (.3, W), 'plain', '1a1b19', lambda P, z=z: np.stack([P[..., 0] * 0, .5 - P[..., 1], z - P[..., 2]], -1), hem=0)
            pipe(b, [(0, .5, z), (s * .9, .5, z)], .07, q(12, 6), 'rust', '3a3634'); soft(b, (0, .5, z), (.2, .17, .19), .7, 'rust', '4a4540', q(12, 5))
        with b.at(s * (W + .004), .9, .06, 90 * s):      # дверь, петли, ручка, заклёпки
            box(b, (-.4, -.33, 0), (.4, .35, .035), 'paint', G, .025); [pipe(b, [(-.41, y, .03), (-.41, y + .12, .03)], .022, q(12, 6), 'rust', '5a6048') for y in (-.25, .16)]; pipe(b, [(.22, .1, .035), (.22, .12, .085), (.36, .12, .085), (.36, .1, .035)], .012, q(8, 5), 'rust', '2a2c2e'); [bolt(b, x, y, .035, .011, rx=90) for x in np.linspace(-.34, .34, 7) for y in (-.28, .3)]
        a = -math.degrees(math.atan2(W - WT, .8))
        for z in (.35, -.55, -1.45):      # бойницы с триплексом и заслонкой
            with b.at(s * .945, 1.66, z, 90 * s, 1, a):
                box(b, (-.19, -.1, -.01), (.19, .1, .03), 'paint', D2, .015); box(b, (-.14, -.055, .02), (.14, .055, .036), GLASS, '2c4048', .01); [bolt(b, x, y, .03, .009, rx=90) for x in (-.165, .165) for y in (-.075, .075)]; pipe(b, [(-.2, .115, .03), (.2, .115, .03)], .014, q(8, 5), 'rust', '4a5040'); soft(b, (0, .17, .07), (.19, .012, .06), .3, 'paint', G, q(8, 4), rx=35); disc(b, 0, -.16, .0, [(.045, 0), (.045, .03), (.03, .045), (.012, .045), (.012, .01)], 'rust', '3a3e38', q(16, 8), 0, 90)
        with b.at(s * .55, 1.72, 1.02, 0, 1, -36.9): box(b, (-.3, -.2, -.02), (.18, .2, .035), 'paint', D2, .02); box(b, (-.25, -.15, .02), (.13, .15, .05), CLEAR, '4a6068', .015); [bolt(b, x, y, .035, .011, rx=90) for x in (-.275, -.06, .155) for y in (-.175, .175)]; pipe(b, [(-.28, .215, .04), (.16, .215, .04)], .016, q(8, 5), 'rust', '4a5040'); soft(b, (-.06, .24, .16), (.235, .014, .14), .25, 'paint', G, q(10, 4), rx=62); pipe(b, [(-.2, .21, .03), (-.2, .3, .2)], .009, 5, 'rust', '2a2c2e')
        with b.at(s * .78, .92, 2.63, s * 8): rlamp(b, 0, 0, .06, .1); [pipe(b, [(x, -.14, .02), (x, -.13, .17), (x, .13, .17), (x, .14, .02)], .008, q(7, 4), 'rust', '2a2c2e', sm=1) for x in (-.06, .06)]; pipe(b, [(-.13, 0, .02), (-.12, 0, .18), (.12, 0, .18), (.13, 0, .02)], .008, q(7, 4), 'rust', '2a2c2e', sm=1)
        blamp(b, s * .88 - .1, s * .88 + .1, .98, 1.1, -2.62, 180, 'c82018', RED, 5); pipe(b, [(s * .5, .62, 2.6), (s * .5, .6, 2.72), (s * .5, .72, 2.76), (s * .5, .8, 2.66)], .024, q(10, 5), 'rust', '6a4a38', sm=1); [soft(b, (s * .62 - s * i * .13, 2.2, -.95 - .02 * i), (.04, .04, .11), .6, 'rust', '2c302a', q(10, 5), rx=-40) for i in range(3)]      # крюки, дымовые мортирки
        pipe(b, [(s * .72, 2.1, -1.0), (s * .74, 2.26, -1.02), (s * .72, 2.26, -2.1), (s * .7, 2.1, -2.12)], .015, q(8, 4), 'rust', '3a4032', sm=1)
    leaf((-.84, .5, 2.6), (.84, .5, 2.6), (.84, 1.12, 2.66), (-.84, 1.12, 2.66)); leaf((-.84, 1.12, 2.66), (.84, 1.12, 2.66), (.84, 1.3, 1.35), (-.84, 1.3, 1.35)); leaf((-W, 1.28, 1.35), (W, 1.28, 1.35), (WT, 2.08, .75), (-WT, 2.08, .75)); leaf((-WT, 2.08, .75), (WT, 2.08, .75), (WT, 2.08, -2.2), (-WT, 2.08, -2.2)); leaf((-WT, 2.08, -2.2), (WT, 2.08, -2.2), (W, 1.28, -2.65), (-W, 1.28, -2.65)); leaf((-W, 1.28, -2.65), (W, 1.28, -2.65), (W, .5, -2.55), (-W, .5, -2.55))
    weld((-.84, 1.12, 2.66), (.84, 1.12, 2.66)); weld((-W, 1.28, 1.35), (W, 1.28, 1.35)); weld((-WT, 2.08, .75), (WT, 2.08, .75)); weld((-WT, 2.08, -2.2), (WT, 2.08, -2.2)); weld((-W, 1.28, -2.65), (W, 1.28, -2.65)); box(b, (-.7, .42, -2.4), (.7, .56, 2.5), 'plain', '1c1a19', .02)
    [box(b, (-.42, 1.205 + .0 * i, 1.62 + i * .1), (.42, 1.29 - i * .014, 1.655 + i * .1), 'paint', D2, .006) for i in range(6)]; [pipe(b, [(s * .6, 1.31, 1.5), (s * .6, 1.17, 2.5)], .012, q(8, 4), 'paint', D2) for s in (1, -1)]      # жалюзи мотора
    box(b, (-1.12, .46, 2.72), (1.12, .8, 2.82), 'rust', '6a6058', .03); [b.cyl((x, .56, 2.8), (x, .68, 3.1), .05, .006, q(10, 6), 'rust', 'a0a4a4') for x in np.arange(-.96, 1.0, .24)]; [box(b, (x - .05, .5, 2.55), (x + .05, .74, 2.74), 'rust', '4a4642', .01) for x in (-.7, 0, .7)]; [bolt(b, x, y, 2.82, .018, rx=90) for x in np.arange(-1.05, 1.06, .21) for y in (.5, .76)]
    with b.at(0, 2.08, -.2):      # башня
        disc(b, 0, .0, 0, [(.56, 0), (.56, .05), (.5, .07), (.48, .07)], 'paint', D2, q(40, 16), 0, 0); [bolt(b, .53 * cos(t), .05, .53 * sin(t), .013) for t in np.linspace(0, 2 * pi, 20, endpoint=False)]; P8 = [(cos(t) * r1, y, sin(t) * r1 * 1.08) for r1, y in ((.5, .07), (.47, .4), (.3, .5)) for t in np.linspace(pi / 8, 2 * pi + pi / 8, 9)[:-1]]
        for i in range(8):
            j = (i + 1) % 8
            for k in (0, 8): a0, a1, a2, a3 = P8[i + k], P8[j + k], P8[j + k + 8], P8[i + k + 8]; m = (A(*a0) + A(*a1) + A(*a2) + A(*a3)) / 4; surf(b, lambda u, v, a0=A(*a0), a1=A(*a1), a2=A(*a2), a3=A(*a3): tuple(np.moveaxis(a0 * ((1 - u) * (1 - v))[..., None] + a1 * (u * (1 - v))[..., None] + a2 * (u * v)[..., None] + a3 * ((1 - u) * v)[..., None], -1, 0)), np.linspace(0, 1, q(7, 3)), np.linspace(0, 1, q(5, 2)), 'paint', camo, A(m[0], .3 + k * .1, m[2]), hem=.012)
            pipe(b, [P8[i], P8[i + 8], P8[i + 16]], .011, q(7, 4), 'paint', '55603f')
        disc(b, 0, .5, 0, [(.3, 0), (.29, .012), (.22, .012), (.22, .05), (.2, .065), (0, .07)], 'paint', D2, q(32, 12), 0, 0); pipe(b, [(-.08, .57, .1), (-.06, .62, .1), (.06, .62, .1), (.08, .57, .1)], .011, q(8, 4), 'rust', '2a2c2e', sm=1); [(box(b, (.27 * cos(t) - .05, .5, .27 * sin(t) - .035), (.27 * cos(t) + .05, .57, .27 * sin(t) + .035), 'paint', G, .01), box(b, (.27 * cos(t) - .035, .52, .27 * sin(t) - .04), (.27 * cos(t) + .035, .56, .27 * sin(t) + .04), GLASS, '2c4048', .004)) for t in (.5, 1.57, 2.64)]
        soft(b, (0, .25, .5), (.17, .13, .13), .5, 'paint', D2, q(16, 6)); pipe(b, [(0, .26, .55), (0, .27, .8)], .06, q(18, 8), 'rust', '3a3e3a'); pipe(b, [(0, .27, .78), (0, .285, 1.55)], .034, q(16, 7), 'rust', '2c2f31'); pipe(b, [(0, .285, 1.5), (0, .287, 1.68)], .05, q(16, 7), 'rust', '26282a'); [box(b, (-.055, .24, z), (.055, .335, z + .02), 'plain', '141516', .003) for z in (1.54, 1.59, 1.64)]; pipe(b, [(.12, .3, .55), (.12, .305, 1.05)], .016, q(10, 5), 'rust', '2a2c2e'); disc(b, -.36, .3, .33, [(.09, 0), (.1, .02), (.1, .08), (.085, .085)], 'rust', '3a4032', q(22, 8), -35, 90); disc(b, -.36, .3, .33, [(.085, .083), (0, .1)], LAMP, 'fff2d0', q(20, 8), -35, 90)
    box(b, (.2, 2.08, -1.75), (.68, 2.13, -1.25), 'paint', G, .025); pipe(b, [(.3, 2.13, -1.5), (.3, 2.18, -1.5), (.5, 2.18, -1.5), (.5, 2.13, -1.5)], .012, q(8, 4), 'rust', '2a2c2e', sm=1); soft(b, (-.4, 2.2, -1.6), (.27, .1, .36), .5, 'fabric', '5a5638', q(16, 6)); [pipe(b, [(-.68, 2.1, z), (-.66, 2.29, z), (-.4, 2.315, z), (-.14, 2.29, z), (-.12, 2.1, z)], .012, q(7, 4), 'fabric', '2a2620', sm=1) for z in (-1.78, -1.42)]; pipe(b, [(-.7, 2.05, -2.1), (-.72, 3.3, -2.25), (-.74, 3.9, -2.45)], [.014, .008, .004] if not HD else .007, 6, 'plain', '1a1b1c', sm=2); disc(b, -.7, 2.05, -2.1, [(.05, 0), (.04, .06), (.02, .14), (0, .15)], 'plain', '1a1b1c', 14, 0, 0)
    with b.at(0, 1.66, -2.44, 180, 1, -29.4): box(b, (-.62, -.4, 0), (-.03, .36, .035), 'paint', G, .02); box(b, (.03, -.4, 0), (.62, .36, .035), 'paint', G, .02); [pipe(b, [(x, y, .035), (x, y, .07), (x, y + .16, .07), (x, y + .16, .035)], .012, q(8, 4), 'rust', '2a2c2e', sm=1) for x, y in ((-.1, -.1), (.1, -.1))]
    tire_(b, -.55, .95, -2.72, .4, .22, 180) if 0 else tire_(b, -.5, .92, -2.74, .36, .2, 90); jerry(b, .28, .62, -2.72); jerry(b, .62, .62, -2.72); box(b, (.08, .58, -2.86), (.82, .62, -2.58), 'rust', '3a3c36', .008); pipe(b, [(.08, .8, -2.6), (.08, .8, -2.87), (.82, .8, -2.87), (.82, .8, -2.6)], .012, q(8, 4), 'rust', '3a3c36')
    pipe(b, [(-1.1, 1.36, -2.3), (-1.09, 1.36, -1.1)], .018, q(10, 5), 'planks', '8a6844'); soft(b, (-1.09, 1.36, -.95), (.016, .11, .16), .5, 'rust', '5a5e60', q(10, 5)); pipe(b, [(1.09, .72, -.6), (1.14, .7, -.8), (1.14, .7, -1.0)], .05, q(12, 6), 'rust', '7a5a44')
    if HD: from buildings import text; [text_side(b, s) for s in (1, -1)]
    b.meta = dict(L=5.7, W=2.3, H=2.7, wz=[1.75, -1.6], wr=.5, wx=.92); b.done(('hd_' if HD else '') + 'car_armor')
def text_side(b, s):
    from buildings import text
    with b.at(s * (W_AR + .006), 1.02, -.62, 90 * s): text(b, '013', 0, 0, 0, .3, 'plain', 'd8d4c0', .003)
W_AR = 1.06
# ================= новые машины 27.12 =================
def hatch():
    def ex(b, k):
        surf(b, lambda u, v: (u * .56, k['yr'] - .0 + .03 * v + .02 * (1 - u * u), k['z2'] + .02 - .2 * v), np.linspace(-1, 1, q(24, 8)), np.linspace(0, 1, q(7, 3)), 'paint', '22252a', (0, 1, 0), hem=.02, both=True)
        for s in (-1, 1): [box(b, (s * k['sx'](z, .52) - .012 * (s > 0), .46, z - .34), (s * k['sx'](z, .52) + .012 * (s < 0) + s * .014, .56, z + .34), 'plain', RUB, .01) for z in (.24,)]
        pipe(b, [(.4, .2, -1.6), (.4, .19, -1.82)], .032, q(14, 7), CHROME, CHR)
    boxcar('hatch', W=.79, zn=1.88, zt=-1.72, wz=(1.18, -1.1), wr=.3, sill=.24, ys=.7, bl=((1.88, .75), (1.1, .84), (.6, .88), (-1.72, .92)), zc=.78, z1=.22, z2=-1.24, z3=-1.62, yr=1.4, wt=.57, doors=((.64, -.42),), pil=(-.42,), wagon=True, tails='wide', lamps='quad', gy=(.55, None), side='', bump='black', extra=ex, seatc='34405a', H=1.42, wx=.66, tz=(.62, .8), badge='ИСКРА', plate='Х 008 АМ')
def sport():
    def ex(b, k):
        for s in (-1, 1):
            [box(b, (s * k['sx'](z, .5) - .02 * (s > 0), .4, z - .018), (s * k['sx'](z, .5) + .02 * (s < 0) + s * .012, .62, z + .018), 'plain', '101112', .006) for z in (-.62, -.7, -.78)]; pipe(b, [(s * .26, .24, -1.95), (s * .26, .23, -2.2)], .045, q(18, 8), CHROME, CHR); surf(b, lambda z, x, s=s: (s * (k['W'] - .12 + x), .175 + 0 * z, z), sta(-.9, .9, q(.06, .3)), (0, .06, .13), 'plain', '16181a', (0, 1, 0), hem=.01, both=True)
        surf(b, lambda u, v: (u * .84, 1.0 + .03 * v + .02 * np.cos(u * 1.4), -1.86 - .2 * v), np.linspace(-1, 1, q(28, 9)), np.linspace(0, 1, q(8, 3)), 'plain', '16181a', (0, 1, 0), hem=.02, both=True); [box(b, (s * .55 - .015, .78, -1.98), (s * .55 + .015, 1.01, -1.88), 'plain', '16181a', .005) for s in (-1, 1)]; [box(b, (x - .01, .12, -2.1), (x + .01, .24, -1.85), 'plain', '16181a', .003) for x in np.linspace(-.5, .5, 7)]; surf(b, lambda u, v: (u * .8, .17 + .01 * np.abs(u), 2.1 + .16 * v - .08 * u * u), np.linspace(-1, 1, q(24, 8)), (0, .5, 1), 'plain', '16181a', (0, 1, 0), hem=.012, both=True)
        soft(b, (0, k['BL'](1.35) + .03, 1.25), (.2, .035, .34), .4, 'plain', '16181a', q(18, 7)); [box(b, (-.15, float(k['BL'](1.2)) + .055, z), (.15, float(k['BL'](1.2)) + .062, z + .03), 'plain', '3a3c40', .002) for z in (1.08, 1.18, 1.28, 1.38)]
    boxcar('sport', W=.95, zn=2.2, zt=-2.08, wz=(1.38, -1.3), wr=.335, sill=.18, ys=.56, bl=((2.2, .56), (1.4, .72), (.7, .78), (-.6, .8), (-1.3, .88), (-2.08, .84)), zc=.78, z1=-.12, z2=-.8, z3=-1.72, yr=1.17, wt=.54, doors=((.52, -.56),), lamps='quad', grille='mesh', gy=(.4, .5), by=.3, sy=.42, side='', bump='', tails='round', tz=(.6, .76), extra=ex, seatc='a82c20', wx=.8, H=1.2, fl=.05, cp=.03, badge='ВИХРЬ GT', stripe='e8e4dc', plate='О 777 ОО', mir=True, fascia=True)
def limo():
    def ex(b, k):
        for s in (-1, 1):
            x = s * .62; pipe(b, [(x, float(k['BL'](2.75)), 2.72), (x, float(k['BL'](2.75)) + .3, 2.68)], .006, q(8, 4), CHROME, CHR); surf(b, lambda u, v, x=x: (x + .012 * np.sin(u * 7), float(k['BL'](2.75)) + .29 - .11 * v, 2.68 - .2 * u), np.linspace(0, 1, q(12, 5)), np.linspace(0, 1, q(5, 3)), 'fabric', 'a02a22', (s, 0, 0), hem=0, both=True)
            pipe(b, [(s * (k['sx'](z, .36) + .006), .36, z) for z in np.linspace(1.6, -1.6, q(18, 6))], .012, q(8, 4), CHROME, CHR)
            surf(b, lambda u, v, s=s: (s * (k['XS'](k['y0'] + .06 + .32 * v) - .045), k['y0'] + .06 + .32 * v, -.4 - 1.2 * u + .012 * np.sin(u * 70)), np.linspace(0, 1, q(70, 16)), (0, .5, 1), 'fabric', '6a5a44', (s, 0, 0), hem=0, both=True)
        soft(b, (0, float(k['BL'](2.9)) + .03, 2.86), (.012, .035, .05), .6, CHROME, CHR, q(14, 6))
    boxcar('limo', col='ffffff', W=.94, zn=3.0, zt=-2.95, wz=(2.02, -1.95), wr=.35, sill=.26, ys=.76, bl=((3.0, .86), (1.8, .94), (1.2, .97), (-1.8, .98), (-2.95, .94)), zc=1.36, z1=.86, z2=-1.75, z3=-2.2, yr=1.55, wt=.66, doors=((1.22, .28), (.28, -.66), (-.66, -1.6)), lamps='duo', grille='slats', gy=(.56, None), by=.45, extra=ex, seatc='5a2a24', wx=.79, H=1.6, badge='ЧАЙНАЯ 14', plate='0001 МОС', tails='tall', tz=(.58, .9))
def buhan():
    def ex(b, k):
        slide(b, k, 1, .7, -.6); reardoors(b, k); [box(b, (s * .62 - .16, .62, 2.16), (s * .62 + .16, .66, 2.24), 'rust', '4a4c4e', .01) for s in (-1, 1)]; pipe(b, [(-.62, k['yr'] + .1, .9), (-.62, k['yr'] + .1, -1.9)], .016, q(8, 4), 'rust', '3a3c3e'); pipe(b, [(.62, k['yr'] + .1, .9), (.62, k['yr'] + .1, -1.9)], .016, q(8, 4), 'rust', '3a3c3e'); [pipe(b, [(-.62, k['yr'] + .1, z), (.62, k['yr'] + .1, z)], .012, q(8, 4), 'rust', '3a3c3e') for z in np.linspace(.8, -1.8, 6)]; [pipe(b, [(s * .62, k['yr'] - .02, z), (s * .62, k['yr'] + .1, z)], .012, q(8, 4), 'rust', '3a3c3e') for s in (-1, 1) for z in (.8, -.5, -1.8)]
        tire_(b, 0, k['yr'] + .22, -1.2, .37, .2, 0, 0, 90)
        for s in (-1, 1): [box(b, (s * k['sx'](z, .5) - .01, .4, z - .36), (s * k['sx'](z, .5) + s * .1, .44, z + .36), 'rust', '2c2e30', .01) for z in (.3,)]
    boxcar('buhan', col='7f8a72', W=.95, zn=2.12, zt=-2.2, wz=(1.32, -1.22), wr=.38, wx=.76, sill=.42, ys=1.02, bl=((2.12, 1.1), (1.9, 1.14), (-2.2, 1.14)), zc=1.96, z1=1.66, z2=-2.1, z3=-2.18, yr=1.98, wt=.8, wagon=True, seats=False, tails='tall', by=.52, sy=.8, gy=(.74, .96), H=2.15, bump='black', side='', bowf=.05, tz=(.74, 1.0), lamps='round', grille='mesh', doors=((1.78, .96),), pil=(.92, -.1, -1.1), extra=ex, badge='', plate='Б 452 УХ')
TRK = dict(W=1.0, zn=3.42, zt=1.02, wz=(2.52, -1.9), wr=.47, wx=.93, sill=.62, ys=1.16, bl=((3.42, 1.26), (2.9, 1.38), (2.28, 1.44), (1.02, 1.46)), zc=2.3, z1=2.02, z2=1.14, z3=1.06, yr=2.2, wt=.82, doors=((2.16, 1.2),), pil=(), wmask=(0,), wagon=True, seats=False, lamps='round', grille='slats', tails='', gy=(.8, 1.16), by=.62, sy=1.0, side='', bump='black', sh=.9, muds=(), mir=False, ant=False, H=3.0, bowf=.05, rtail=0, badge='', fl=.07)
def frame_(b, z1=-3.35):
    [box(b, (s * .42 - .05, .64, z1), (s * .42 + .05, .82, 3.1), 'rust', '3c3a38', .012) for s in (-1, 1)]; [box(b, (-.42, .68, z - .04), (.42, .77, z + .04), 'rust', '3c3a38', .01) for z in (-3.1, -2.4, -1.4, -.4, .6)]; pipe(b, [(-.85, .47, -1.9), (.85, .47, -1.9)], .07, q(16, 8), 'rust', '3a3634'); soft(b, (0, .47, -1.9), (.2, .19, .2), .7, 'rust', '4a4540', q(16, 7)); pipe(b, [(0, .6, 1.4), (0, .47, -1.7)], .045, q(14, 6), 'rust', '5a5550')
    for s in (-1, 1):
        [box(b, (s * .5 - .04, .5 + k * .022, -1.9 - .55 + k * .08), (s * .5 + .04, .518 + k * .022, -1.9 + .55 - k * .08), 'rust', '3a3c3e', .003) for k in range(6)]; box(b, (s * .8 - .16, .3, z1 + .55), (s * .8 + .16, .86, z1 + .565), 'plain', RUB, .004); blamp(b, s * .8 - .13, s * .8 + .13, .68, .8, z1 - .04, 180, 'c82018', RED, 5)
        pipe(b, [(s * 1.02, 1.5, 2.2), (s * 1.24, 1.55, 2.32), (s * 1.24, 2.05, 2.32), (s * 1.0, 2.1, 2.1)], .013, q(8, 4), 'rust', '2a2c2e', sm=1); soft(b, (s * 1.24, 1.8, 2.32), (.1, .19, .04), .4, 'plain', '1c1d1f', q(14, 5)); box(b, (s * 1.24 - .085, 1.64, 2.278), (s * 1.24 + .085, 1.96, 2.283), GLASS, 'b8c8d0', .004); [box(b, (s * .98 - .1, y, 1.42), (s * .98 + .12, y + .035, 1.98), 'rust', '3a3c3e', .01) for y in (.42, .62)]
        wf = lambda a, x, s=s: (s * x, .5 + .62 * np.sin(a), -1.9 + .66 * np.cos(a)); surf(b, wf, np.linspace(.15, pi - .15, q(26, 9)), (.66, .9, 1.16), SATIN, '2c2e30', lambda P: P * A(0, 1, 1) - A(0, .5, -1.9), hem=.02, both=True)
    plate_(b, 0, .72, z1 - .05, 180, 'Р 130 МА'); box(b, (-1.05, .56, z1 - .04), (1.05, .66, z1 + .04), 'rust', '4a4642', .02); soft(b, (.84, .62, .5), (.22, .2, .42), .35, SATIN, '7a7e80', q(18, 7)); [box(b, (.62, .4, z - .02), (1.07, .84, z + .02), 'rust', '3a3c3e', .008) for z in (.26, .74)]; box(b, (-1.05, .42, .2), (-.66, .8, .78), 'plain', '2a2c2e', .03)
def dump():
    def ex(b, k):
        frame_(b); Y, w, z0, z1 = 'c89a30', 1.14, .92, -3.4
        n = 7
        for s in (-1, 1): surf(b, lambda u, v: (s * (w - .1 + .1 * v), 1.0 + .78 * v, lerp(z0, z1, u)), np.linspace(0, 1, q(40, 10)), np.linspace(0, 1, q(10, 4)), 'paint', Y, (s, 0, 0), hem=.03, both=True); [box(b, (s * (w - .05) - .035, .98, z - .04), (s * (w - .0) + .055, 1.76, z + .04), 'paint', 'b8882a', .012) for z in np.linspace(z0 - .15, z1 + .15, n)]; pipe(b, [(s * w, 1.79, z0), (s * w, 1.79, z1)], .04, q(12, 6), 'paint', 'b8882a')
        box(b, (-w + .08, .94, z1), (w - .08, 1.0, z0), 'rust', '6a5a44', .01); box(b, (-w + .02, 1.0, z0 - .03), (w - .02, 2.25, z0 + .04), 'paint', Y, .015); surf(b, lambda u, v: (u * (w - .02), 2.25 + .1 * v, z0 + 1.15 * v), np.linspace(-1, 1, q(16, 6)), np.linspace(0, 1, q(12, 5)), 'paint', Y, (0, 1, 0), hem=.03, both=True); [box(b, (x - .03, 1.0, z0 + .03), (x + .03, 2.24, z0 + .08), 'paint', 'b8882a', .01) for x in (-.8, -.4, 0, .4, .8)]
        box(b, (-w + .04, 1.0, z1 - .03), (w - .04, 1.72, z1 + .03), 'paint', Y, .015); [box(b, (x - .04, 1.0, z1 - .07), (x + .04, 1.7, z1 - .02), 'paint', 'b8882a', .01) for x in (-.9, -.45, 0, .45, .9)]; pipe(b, [(-w, 1.74, z1), (w, 1.74, z1)], .035, q(12, 6), 'rust', '4a4642')
        R_ = random.Random(4); [soft(b, (R_.uniform(-.85, .85), 1.35 + .38 * math.exp(-((z + 1.3) / 1.2) ** 2) + R_.uniform(-.12, .06), z), (R_.uniform(.13, .3), R_.uniform(.1, .2), R_.uniform(.14, .3)), .55, 'gravel', R_.choice(('8a8478', '78736a', '968e7e')), q(9, 4), R_.uniform(0, 360), R_.uniform(0, 60)) for z in np.linspace(z0 - .3, z1 + .3, q(26, 14)) for _ in (0, 1)]
        for s in (-1, 1): pipe(b, [(s * .3, .82, .3), (s * .3, 1.0, -.7)], .05, q(14, 6), CHROME, CHR)
    boxcar('dump', col='c89a30', extra=ex, plate='М 555 АЗ', **TRK)
def tanker():
    def ex(b, k):
        frame_(b); T_ = 'd4d0c4'; a_, h_ = 1.02, .72; cy = 1.62; z0, z1 = .8, -3.3; E = lambda t, m=1: (a_ * m * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .8, cy + h_ * m * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .8)
        surf(b, lambda t, z: (*E(t), z), np.linspace(0, 2 * pi, q(64, 22)), sta(z1, z0, q(.09, .5), (-1.9, -.5)), SATIN, T_, lambda P: P * A(1, 1, 0) - A(0, cy, 0), (), (lambda P: np.minimum(np.abs(P[..., 2] + 1.9), np.abs(P[..., 2] + .5)),), hem=0)
        for z, s in ((z0, 1), (z1, -1)): surf(b, lambda t, r: (*E(t, r), z + s * .16 * np.sqrt(np.maximum(0, 1 - r ** 2))), np.linspace(0, 2 * pi, q(64, 22)), np.linspace(.001, 1, q(12, 5)), SATIN, T_, (0, 0, s), hem=0)
        surf(b, lambda t, z: (*E(t, 1.006), z), np.concatenate([np.linspace(-.32, .32, q(10, 5))]), sta(z1 + .02, z0 - .02, .3), 'plain', 'c84a1a', (1, 0, 0), hem=0); surf(b, lambda t, z: (*E(t, 1.006), z), np.linspace(pi - .32, pi + .32, q(10, 5)), sta(z1 + .02, z0 - .02, .3), 'plain', 'c84a1a', (-1, 0, 0), hem=0)
        if HD:
            from buildings import text
            for s in (-1, 1):
                with b.at(s * (a_ + .012), 1.53, -1.2, 90 * s): text(b, 'ОГНЕОПАСНО', 0, 0, 0, .3, 'plain', 'f0ece0', .003)
        box(b, (-.3, cy + h_ - .02, z1 + .1), (.3, cy + h_ + .03, z0 - .1), SATIN, '8a8e90', .008); [smooth_at_(b, 0, cy + h_ + .02, z) for z in (-2.6, -1.2, .2)]; [pipe(b, [(s * .3, cy + h_ + .02, z1 + .1), (s * .3, cy + h_ + .32, z1 + .16), (s * .3, cy + h_ + .32, z0 - .16), (s * .3, cy + h_ + .02, z0 - .1)], .014, q(8, 4), CHROME, CHR, sm=1) for s in (-1, 1)]
        [pipe(b, [(x, .7, z1 - .22), (x, cy + h_ + .1, z1 - .14), (x, cy + h_ + .28, z1 + .1)], .016, q(8, 4), CHROME, CHR, sm=1) for x in (-.2, .2)]; [pipe(b, [(-.2, y, z1 - .2), (.2, y, z1 - .2)], .012, q(8, 4), CHROME, CHR) for y in np.arange(.85, 2.35, .24)]
        [box(b, (-.7, .8, z - .06), (.7, 1.05, z + .06), 'rust', '4a4642', .02) for z in (-3.0, -1.2, .5)]; [pipe(b, [(s * (1.05), 1.0, .5), (s * 1.12, .94, .3), (s * 1.12, .94, -2.9), (s * 1.05, 1.0, -3.1)], .06, q(14, 6), 'plain', '1e1f22', sm=1) for s in (-1, 1)]; soft(b, (-.62, .82, z1 - .1), (.2, .16, .12), .3, SATIN, REDC, q(16, 6)); pipe(b, [(-.62, .8, z1 - .2), (-.62, .66, z1 - .28)], .05, q(14, 6), 'rust', 'a8843a')
    boxcar('tanker', col='3f6a8a', extra=ex, plate='Г 033 СМ', **TRK)
REDC = 'a82c20'
def smooth_at_(b, x, y, z):
    with b.at(x, y, z): smooth_y(b, [(.23, 0), (.23, .05), (.25, .055), (.25, .075), (.2, .1), (0, .115)], SATIN, 'a8acae', q(30, 12)); [bolt(b, cos(a) * .24, .075, sin(a) * .24, .014) for a in np.linspace(0, 2 * pi, 10, endpoint=False)]; pipe(b, [(-.1, .1, 0), (-.08, .16, 0), (.08, .16, 0), (.1, .1, 0)], .01, q(8, 4), CHROME, CHR, sm=1)
def fire():
    def ex(b, k):
        frame_(b); R_, w, z0, z1, y0, y1 = 'b8261c', 1.12, .9, -3.36, .86, 2.32
        for s in (-1, 1):
            surf(b, lambda z, y: (s * (w - .05 * np.clip((y - 2.0) / .32, 0, 1) ** 2), y, z), sta(z1, z0, q(.08, .4)), sta(y0, y1, q(.08, .3)), 'paint', R_, (s, 0, 0), (lambda P: np.hypot(P[..., 2] + 1.9, P[..., 1] - .5) - .62,), hem=.03)
            for z in (.18, -1.02, -2.62): W2 = .46 if z > -2 else .52; [box(b, (s * w - .005, 1.18 + i * NS_, z - W2), (s * (w + .012) + .005, 1.18 + (i + .84) * NS_, z + W2), SATIN, 'c8ccce', .004) for i, NS_ in ((i, .95 / q(15, 6)) for i in range(q(15, 6)))]; pipe(b, [(s * (w + .014), y, zz) for y, zz in ((1.18, z - W2 - .02), (2.14, z - W2 - .02), (2.14, z + W2 + .02), (1.18, z + W2 + .02))], .012, q(8, 4), CHROME, CHR, cl=True); box(b, (s * (w + .012) - .01, 1.2, z - .07), (s * (w + .012) + .012, 1.235, z + .07), CHROME, CHR, .004)
            surf(b, lambda z, t: (s * (w + .004), 1.04 + t, z), sta(z1, z0, .3), (-.06, .06), 'plain', 'f0ece0', (s, 0, 0), hem=0)
            if HD:
                from buildings import text
                with b.at(s * (w + .012), 1.0, -.42, 90 * s): text(b, 'ПОЖАРНАЯ ОХРАНА', 0, 0, 0, .1, 'plain', 'b8261c', .002)
                with b.at(s * (k['sx'](1.7, 1.2) + .006), 1.02, 1.68, 90 * s): text(b, '01', 0, 0, 0, .3, 'plain', 'f0ece0', .003)
        surf(b, lambda x, z: (x, y1 + 0 * x, z), sta(-w + .05, w - .05, q(.12, .4)), sta(z1, z0, q(.12, .5)), SATIN, '9a9ea0', (0, 1, 0), hem=.03); [box(b, (-w, y0, z - .02), (w, y1, z + .02), 'paint', R_, .01) for z in (z0, z1)]
        for x in (-.55, -.2): pipe(b, [(x, y1 + .16, 1.9), (x, y1 + .16, -3.5)], .026, q(10, 5), SATIN, 'd0b060')      # лестницы
        [pipe(b, [(-.55, y1 + .16, z), (-.2, y1 + .16, z)], .014, q(8, 4), SATIN, 'd0b060') for z in np.linspace(1.75, -3.35, q(18, 9))]; [box(b, (-.62, y1, z - .03), (-.13, y1 + .14, z + .03), SATIN, '3a3c3e', .01) for z in (.6, -1.2, -3.0)]
        disc(b, .5, y1 + .1, -.2, [(.16, 0), (.16, .08), (.1, .1), (.08, .22), (0, .22)], SATIN, '4a4c4e', q(26, 10), 0, 0); pipe(b, [(.5, y1 + .36, -.35), (.5, y1 + .42, .5)], [.06, .034] if not HD else .05, q(18, 7), SATIN, REDC); smooth_zz(b, (.5, y1 + .42, .5), [(.05, 0), (.065, .02), (.065, .06), (.04, .07), (0, .03)], CHROME, CHR)
        with b.at(.45, y1 + .3, -2.2, 90): [disc(b, 0, 0, s * .3, [(.3, 0), (.31, .015), (.3, .03), (.05, .03)], SATIN, REDC, q(36, 12)) for s in (-1, 1)]; pipe(b, [(cos(a) * (.13 + .004 * a), sin(a) * (.13 + .004 * a), -.24 + ((a / (2 * pi)) % 1) * .5) for a in np.linspace(0, 12 * pi, q(240, 50))], .024, q(8, 4), 'fabric', 'd8d0b8')
        lightbar(b, k['yr'] + .05, 1.75, .6); bumper(b, lambda x: 3.44 + 0 * np.asarray(x), 1.0, .6, 1, col='f0ece0', layer='plain', over=False)
    boxcar('fire', col='b8261c', extra=ex, plate='П 001 ОЖ', **TRK)
def smooth_zz(b, p, prof, layer, col):
    with b.at(p[0], p[1], p[2], 0, 1, 90): smooth_y(b, prof, layer, col, q(22, 9))
def quad():
    b = B(); D2, BL_ = '1c1d1f', 'ffffff'
    for s in (-1, 1):
        [pipe(b, P, .02, q(12, 6), SATIN, '2a2c30', sm=2) for P in ([(s * .16, .34, .72), (s * .2, .3, .3), (s * .2, .3, -.4), (s * .16, .42, -.75)], [(s * .14, .62, .62), (s * .17, .62, .1), (s * .17, .6, -.6), (s * .16, .42, -.75)], [(s * .16, .34, .72), (s * .14, .62, .62)])]
        for z, d in ((.62, 1), (-.62, -1)):
            [pipe(b, [(s * .18, y, z + o), (s * .44, .28, z)], .015, q(10, 5), SATIN, '3a3c40') for y, o in ((.34, .1), (.34, -.12), (.44, 0))]; pipe(b, [(s * .4, .32, z), (s * .22, .66, z - d * .06)], .024, q(12, 6), CHROME, CHR); pipe(b, [(s * .4 - s * .18 * t + .036 * cos(t * 44), .32 + .34 * t, z - d * .06 * t + .036 * sin(t * 44)) for t in np.linspace(.08, .85, q(70, 20))], .008, q(8, 4), SATIN, 'c8302a')
            surf(b, lambda a, x, s=s, z=z: (s * (.2 + .42 * x), .3 + .39 * np.sin(a) + .02 * np.sin(x * pi), z + .42 * np.cos(a)), np.linspace(.35, pi - .35, q(26, 9)), np.linspace(0, 1, q(10, 4)), 'paint', BL_, lambda P, z=z: P * A(0, 1, 1) - A(0, .3, z), hem=.018, both=True)
        soft(b, (s * .27, .32, 0), (.09, .02, .26), .3, 'plain', D2, q(16, 6)); [box(b, (s * .27 - .07, .338, z), (s * .27 + .07, .35, z + .02), SATIN, '6a6c70', .003) for z in np.linspace(-.2, .18, 6)]; pipe(b, [(0, .84, .3), (s * .16, .98, .24), (s * .36, .97, .12)], .015, q(12, 6), SATIN, D2, sm=1); pipe(b, [(s * .27, .975, .17), (s * .38, .97, .11)], .022, q(14, 6), 'plain', '141516'); pipe(b, [(s * .28, .985, .2), (s * .39, .99, .2)], .006, q(8, 4), CHROME, CHR); rlamp(b, s * .13, .68, .8, .062, s * 6); blamp(b, s * .22 - .06, s * .22 + .06, .58, .64, -.92, 180, 'c82018', RED, 3)
    soft(b, (0, .72, -.22), (.13, .07, .4), .45, 'fabric', '222326', q(24, 9)); soft(b, (0, .7, .28), (.15, .11, .2), .5, 'paint', BL_, q(24, 9)); disc(b, 0, .81, .3, [(.045, 0), (.045, .015), (.03, .022), (0, .022)], 'plain', D2, q(20, 8), 0, 0); soft(b, (0, .64, .62), (.2, .09, .2), .4, 'paint', BL_, q(24, 9)); soft(b, (0, .4, .0), (.15, .14, .24), .3, 'rust', '5a5c60', q(20, 8)); [box(b, (-.16, .42 + i * .025, -.12), (.16, .432 + i * .025, .16), 'rust', '7a7c80', .002) for i in range(5)]; pipe(b, [(.12, .4, .18), (.24, .36, .1), (.24, .42, -.3), (.22, .5, -.66), (.22, .52, -.92)], .028, q(14, 6), 'rust', '7a6a5a', sm=2); soft(b, (.22, .51, -.78), (.05, .055, .16), .5, SATIN, 'a8acb0', q(16, 6))
    pipe(b, [(0, .6, .42), (0, .84, .3)], .026, q(12, 6), SATIN, D2); soft(b, (0, .9, .28), (.06, .025, .04), .5, 'plain', D2, q(16, 6))
    for z0, z1, y in ((.42, .84, .8), (-.9, -.5, .78)): pipe(b, [(-.3, y, z0), (.3, y, z0), (.3, y, z1), (-.3, y, z1)], .012, q(10, 5), SATIN, D2, cl=True); [pipe(b, [(x, y, z0), (x, y, z1)], .008, q(8, 4), SATIN, D2) for x in (-.18, -.06, .06, .18)]; [pipe(b, [(s * .24, y, z), (s * .2, y - .16, z)], .01, q(8, 4), SATIN, D2) for s in (-1, 1) for z in (z0 + .06, z1 - .06)]
    bag(b, 0, .79, -.7, (.24, .1, .15), '5a5a3a'); pipe(b, [(-.26, .3, .92), (-.24, .56, 1.0), (.24, .56, 1.0), (.26, .3, .92)], .018, q(12, 6), SATIN, D2, sm=1); box(b, (-.16, .22, -.6), (.16, .28, .66), 'plain', '1c1a19', .02)
    b.meta = dict(L=1.95, W=1.2, H=1.1, wz=[.62, -.62], wr=.29, wx=.5); b.done(('hd_' if HD else '') + 'car_quad')
def dozer():
    b = B(); Y, Y2, D2 = 'd0941e', 'b07a14', '2a2c2e'
    for s in (-1, 1):      # гусеницы: башмаки по овалу, катки, рама
        x = s * .86; r, zf, zr, yc = .36, 1.12, -1.25, .42; L_ = 2 * (zf - zr) + 2 * pi * r; n = q(40, 26)
        def at(t):
            t = t % L_; a = zf - zr
            if t < a: return (yc + r, zr + t, 90)
            t -= a
            if t < pi * r: an = t / r; return (yc + r * cos(an), zf + r * sin(an), 90 - math.degrees(an))
            t -= pi * r
            if t < a: return (yc - r, zf - t, -90)
            an = (t - a) / r; return (yc - r * cos(an), zr - r * sin(an), -90 - math.degrees(an))
        for i in range(n):
            y, z, an = at(i / n * L_)
            with b.at(x, y, z, 0, 1, 90 - an): box(b, (-.24, -.01, -L_ / n * .47), (.24, .028, L_ / n * .47), 'rust', '4a4642', .005); box(b, (-.24, .025, -.014), (.24, .075, .006), 'rust', '6a645c', .003); HD and [box(b, (e * .07 - .03, -.055, -L_ / n * .5), (e * .07 + .03, -.01, L_ / n * .5), 'rust', '3a3836', .006) for e in (-1, 1)]; HD and [bolt(b, e * .15, .028, d * .035, .011) for e in (-1, 1) for d in (-1, 1)]
        box(b, (x - .1, .28, zr + .1), (x + .1, .54, zf - .1), 'paint', Y2, .03); [disc(b, x + s * .12, .2, z, [(.1, -.12), (.115, -.1), (.115, .02), (.1, .04), (.05, .05), (0, .05)], 'rust', '3a3c3e', q(24, 10), 90 * s) for z in np.linspace(zr + .35, zf - .35, 5)]
        for z, w in ((zf, 0), (zr, 1)):
            disc(b, x + s * .1, yc, z, [(.27, -.1), (.29, -.08), (.29, .0), (.2, .02), (.1, .06), (.05, .07), (0, .07)], 'paint' if not w else 'rust', Y if not w else '5a5c5e', q(36, 14), 90 * s); w and [box(b, (x - .04, yc + .27 * cos(a) - .03, z + .27 * sin(a) - .03), (x + .04, yc + .33 * cos(a) + .0, z + .33 * sin(a) + .03), 'rust', '5a5c5e', .006) for a in np.linspace(0, 2 * pi, 12, endpoint=False)]
        surf(b, lambda z, u, s=s: (x + .27 * u, .86 + .02 * (1 - u * u), z), sta(-1.5, 1.2, q(.08, .4)), (-1, 0, 1), 'paint', Y, (0, 1, 0), hem=.03, both=True); pipe(b, [(x - s * .1, .62, .5), (x + s * .06, .5, 1.3), (x + s * .02, .4, 1.95)], .075, q(14, 7), 'paint', Y2)
        pipe(b, [(s * .5, 1.2, 1.3), (s * .56, .82, 1.75)], .055, q(18, 8), 'paint', Y); pipe(b, [(s * .56, .84, 1.72), (s * .6, .5, 2.05)], .032, q(16, 7), CHROME, CHR)
    ZB = lambda v: 2.18 - .24 * np.abs(np.sin(v * pi)) ** 1.1 + .12 * v ** 3; surf(b, lambda u, v: (u * 1.42, .06 + 1.0 * v, ZB(v) + .06 * np.maximum(np.abs(u) - .84, 0) * 4), np.linspace(-1, 1, q(44, 14)), np.linspace(0, 1, q(18, 7)), SATIN, 'b8b0a0', (0, 0, 1), hem=.03, grime=.6); surf(b, lambda u, v: (u * 1.42, .06 + 1.0 * v, ZB(v) - .05), np.linspace(-1, 1, q(20, 8)), np.linspace(0, 1, q(12, 5)), 'paint', Y2, (0, 0, -1), hem=0); box(b, (-1.45, .0, 2.14), (1.45, .14, 2.23), SATIN, '8a8e90', .008); [bolt(b, x, .09, 2.23, .02, 0, 90) for x in np.linspace(-1.3, 1.3, 12)]; [box(b, (s * 1.42 - .02, .02, 1.9), (s * 1.42 + .02, 1.08, 2.3), 'paint', Y2, .01) for s in (-1, 1)]; [box(b, (x - .03, .15, 1.85), (x + .03, .95, 1.98), 'paint', Y2, .008) for x in (-.9, -.3, .3, .9)]
    box(b, (-.5, .5, -1.5), (.5, .86, 1.5), 'rust', '3a3836', .03)      # рама
    hd = lambda u, v: (.44 * np.sign(u) * np.minimum(1, np.abs(u) * 1.6), .86 + .56 * np.minimum(1, (1.6 - np.abs(u) * 1.6) / .6) + .02 * (1 - u * u), lerp(1.5, .1, v)); surf(b, hd, np.linspace(-1, 1, q(40, 14)), np.linspace(0, 1, q(18, 7)), 'paint', Y, lambda P: P - A(0, .95, 0) * A(1, 1, 0) - P * A(0, 0, 1), hem=.03); box(b, (-.42, .84, 1.46), (.42, 1.4, 1.52), 'plain', D2, .02); [box(b, (-.38, .9 + i * .045, 1.515), (.38, .915 + i * .045, 1.54), SATIN, '4a4c4e', .003) for i in range(11)]; [box(b, (s * .44 - .004, .95 + i * .05, .5), (s * .44 + .008, .975 + i * .05, 1.2), 'plain', '141516', .003) for i in range(7) for s in (-1, 1)]
    pipe(b, [(.2, 1.42, .95), (.2, 2.05, .95), (.2, 2.12, .9)], .05, q(18, 8), 'rust', '6a5040'); smooth_y_at(b, -.2, 1.42, .85, [(.09, 0), (.09, .2), (.11, .22), (.11, .3), (0, .33)], 'plain', '1c1d1f')
    W_, z0, z1, y0, y1 = .56, .08, -1.12, .9, 2.32; box(b, (-W_, y0 - .06, z1), (W_, y0 + .3, z0), 'paint', Y, .02); [pipe(b, [(sx_ * W_, y0 + .3, z), (sx_ * (W_ - .03), y1, z * .97)], .034, q(12, 6), 'paint', D2) for sx_ in (-1, 1) for z in (z0 - .02, z1 + .02)]; box(b, (-W_ - .06, y1, z1 - .1), (W_ + .06, y1 + .08, z0 + .16), 'paint', Y, .03)
    for s in (-1, 1): surf(b, lambda z, y: (s * (W_ - .012 - .03 * (y - y0 - .3) / 1.1), y, z), sta(z1 + .04, z0 - .04, .3), sta(y0 + .3, y1, .3), CLEAR, '8aa0a8', (s, 0, 0), hem=0); [pipe(b, [(s * W_, y0 + .3, zz), (s * (W_ - .03), y1, zz)], .014, q(8, 4), 'plain', D2) for zz in (-.5,)]; handle(b, s * W_, 1.32, -.4, s); [rlamp(b, s * .4, y1 + .14, z, .06, r_, D2) for z, r_ in ((z0 + .1, 0), (z1 - .04, 180))]
    for z, s in ((z0 - .01, 1), (z1 + .01, -1)): surf(b, lambda x, y: (x, y, z), sta(-W_ + .03, W_ - .03, .3), sta(y0 + .3, y1, .3), CLEAR, '8aa0a8', (0, 0, s), hem=0)
    seat(b, 0, 1.02, -.62, '2a2826'); [pipe(b, [(x, 1.1, -.16), (x, 1.5, -.22)], .012, q(8, 4), 'rust', '3a3c3e') or soft(b, (x, 1.53, -.22), (.024, .035, .024), .8, 'plain', '1a1b1c', q(12, 5)) for x in (-.3, -.2, .2, .3)]; soft(b, (0, 1.36, -.02), (.4, .1, .08), .3, 'plain', '1c1d1f', q(16, 6))
    box(b, (-.42, .56, -1.95), (.42, .74, -1.5), 'paint', Y2, .03); [(pipe(b, [(x, .7, -1.85), (x, .5, -2.02), (x, .16, -2.0), (x, .02, -1.86)], .045, q(12, 6), 'rust', '6a645c', sm=1)) for x in (-.32, 0, .32)]; soft(b, (0, .98, -1.36), (.46, .2, .2), .3, 'paint', Y, q(18, 7)); [blamp(b, s * .38 - .06, s * .38 + .06, .96, 1.04, -1.56, 180, 'c82018', RED, 3) for s in (-1, 1)]
    b.meta = dict(L=4.3, W=2.4, H=2.5, wz=[], wr=.36, wx=.86); b.done(('hd_' if HD else '') + 'car_dozer')
def smooth_y_at(b, x, y, z, prof, layer, col):
    with b.at(x, y, z): smooth_y(b, prof, layer, col, q(24, 10))
NEWC = dict(hatch=hatch, sport=sport, limo=limo, buhan=buhan, dump=dump, tanker=tanker, fire=fire, quad=quad, dozer=dozer)
CARS = dict(**NEWC, armor=armor, sedan=sedan, wagon=wagon, police=police, muscle=muscle, uaz=uaz, niva=niva, pickup=pickup, tow=tow, van=van, ambul=ambul, ice=ice, truck=truck, bus=bus)
WHEELS = dict(wheel=lambda n: wheel(n), wheel_big=lambda n: wheel(n, .46, .28, 'truck', 26, .018, .56))
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    pick = [k for k in list(CARS) + list(WHEELS) if 'only' not in a or k in a]
    if 'dev' in a:      # всё в одну папку: посмотреть
        kit.OUT.clear()
        for HD in (1, 0):
            for k in pick:
                try: (CARS[k]() if k in CARS else WHEELS[k](('hd_' if HD else '') + k)); print('OK', HD, k, len(kit.OUT[-1][1].p))
                except Exception as e: import traceback; print('Error', HD, k, traceback.format_exc()[-300:])
        bake_and_save(a[0], True, own=True)
    elif 'lo' in a: HD = 0; kit.OUT.clear(); [CARS[k]() if k in CARS else WHEELS[k](k) for k in pick]; bake_and_save(a[0], 'fast' in a, own=True)
    else:      # подробные машины лежат по одной: игра качает их, когда машина рядом
        HD = 1
        for k in [k for k in pick if k in CARS] + ['wheels']:
            for o in list(bpy.data.objects): bpy.data.objects.remove(o)
            kit.OUT.clear(); [WHEELS[w]('hd_' + w) for w in WHEELS] if k == 'wheels' else CARS[k](); bake_and_save(f'{a[0]}/{k}', 'fast' in a, own=True); print('ГОТОВО', k, flush=True)
