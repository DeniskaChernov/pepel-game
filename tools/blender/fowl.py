# Птицы: тело, голова, раскрытое крыло из трёх рядов перьев, сложенные крылья, ноги. Размеры настоящие, в метрах, клюв смотрит в +Z.
# blender -b -t 2 --factory-startup -P tools/blender/fowl.py -- C:/zombi-game/game/3d/kit44 [имя…]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, numpy as np
import kit
from kit import B, C, bake_and_save
from math import sin, cos, pi, radians
V = lambda *a: np.array(a, float); mix = lambda a, b, k: np.asarray(C(a) if isinstance(a, str) else a) * (1 - k) + np.asarray(C(b) if isinstance(b, str) else b) * k; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))

def loft(b, P, R, col, seg=16, layer='plain'):
    """Тело вокруг линии P в плоскости YZ. R — полуширина и полувысота, col(t, верх −1…1) — цвет"""
    n = len(P); P = [V(0, y, z) for y, z in P]; back = -1 if P[-1][2] - P[0][2] < -abs(P[-1][1] - P[0][1]) else 1; pp, nn, uv, cc = [], [], [], []
    for i in range(n):
        d = P[min(n - 1, i + 1)] - P[max(0, i - 1)]; d /= np.linalg.norm(d); up = np.cross(d, V(1, 0, 0)) * back; rx, ry = R[i]; k0 = R[max(0, i - 1)][1]; k1 = R[min(n - 1, i + 1)][1]; sl = (k0 - k1) / max(1e-6, np.linalg.norm(P[min(n - 1, i + 1)] - P[max(0, i - 1)]))
        for j in range(seg + 1): a = 2 * pi * j / seg; pp.append(P[i] + V(1, 0, 0) * sin(a) * rx + up * cos(a) * ry); nn.append(V(1, 0, 0) * sin(a) / max(rx, 1e-4) * min(rx, ry) + up * cos(a) / max(ry, 1e-4) * min(rx, ry) + d * sl); uv.append((j / seg, i / n)); cc.append(col(i / (n - 1), cos(a)))
    W = seg + 1; b.add(pp, nn, uv, [(i * W + j, i * W + j + 1, (i + 1) * W + j + 1, (i + 1) * W + j) for i in range(n - 1) for j in range(seg)][:: 1], layer, 'ffffff'); b.c[-len(pp):] = [list(np.asarray(c)[:3]) + list(b.c[-1][3:]) if len(b.c[-1]) > 3 else list(np.asarray(c)[:3]) for c in cc]
    m = b.p[-len(pp):]; f = b.f[-(n - 1) * seg:]; q = np.array(m); i0 = len(b.p) - len(pp); a, c, d = [q[k - i0] for k in f[(n // 2) * seg][:3]]; g = np.cross(c - a, d - a)      # обход граней наружу
    if g @ np.array(b.n[f[(n // 2) * seg][0]]) < 0: b.f[-(n - 1) * seg:] = [t[::-1] for t in f]
    for i, sg in ((0, -1), (n - 1, 1)):      # донца: без них нос и хвост остаются дырами
        if min(R[i]) > 2e-4: d = P[min(n - 1, i + 1)] - P[max(0, i - 1)]; k = np.asarray(col(i / (n - 1), 0.))[:3]; j0 = len(b.p); b.add([P[i]] + pp[i * W:i * W + seg], [d * sg] * (seg + 1), [(0, 0)] * (seg + 1), [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)], layer, k); a, c, e_ = (np.array(b.p[j0 + q]) for q in (0, 1, 2)); g = np.cross(c - a, e_ - a) @ (d * sg); b.f[-seg:] = [f[::-1] for f in b.f[-seg:]] if g < 0 else b.f[-seg:]
def feather(b, o, d, up, L, w, col, tip=None, curl=.0, both=True):
    """Перо: o — корень, d — куда растёт, up — наружная сторона. Шесть точек, стержень чуть светлее"""
    d = d / np.linalg.norm(d); s = np.cross(d, up); s /= np.linalg.norm(s); up = np.cross(s, d); P, K = [], []; tip = tip or col
    for t, k in ((0, .55), (.35, 1), (.75, .92), (1, .0)): c = o + d * L * t - up * curl * L * t * t; K += [mix(col, tip, ss(.55, .9, t))] * 3; P += [c - s * w * k / 2, c + up * w * .06 * (k > 0), c + s * w * k / 2]
    F = [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(3) for j in (0, 1)]
    for sg in (1, -1) if both else (1,):
        n0 = len(b.p); b.add(P, [up * sg] * len(P), [(0, 0)] * len(P), F if sg > 0 else [f[::-1] for f in F], 'plain', 'ffffff'); b.c[n0:] = [list(np.asarray(k)[:3] if sg > 0 or UNDER is None else mix(k, UNDER, .4)[:3]) + [1.] * (len(b.c[n0]) - 3) for k in K]
    a, c, e = (np.array(b.p[k]) for k in b.f[-1][:3])
def flipcheck(b, i0, f0):
    for i in range(f0, len(b.f)):
        f = b.f[i]; a, c, d = (np.array(b.p[k]) for k in f[:3]); g = np.cross(c - a, d - a)
        if g @ np.array(b.n[f[1]]) < 0: b.f[i] = f[::-1]
def ball(b, c, r, col, seg=10):
    pr = [(sin(pi * i / 6) * r, -cos(pi * i / 6) * r) for i in range(7)]
    with b.at(*c): b.lathe(pr, 'paint', col, seg)

# имя: длина, полнота, шея (длина, подъём), голова, клюв (длина, толщина, крюк), ноги, хвост (длина, вид), размах, ширина крыла, острота крыла, цвета, рисунок
S = dict(
 crow=dict(L=.46, fat=.40, neck=.05, up=.05, hd=.058, bk=(.056, .024, .3), leg=.085, tail=(.17, 'fan'), span=.92, ch=.17, pt=.55, back='26272c', belly='8d8f92', cap='1c1d22', cheek='1c1d22', wing='23242a', tip='15161a', tl='1d1e23', beak='1c1c1e', feet='1c1c1e', eye='2a1a10', vest=1),
 pigeon=dict(L=.33, fat=.46, neck=.045, up=.06, hd=.04, bk=(.022, .009, .1), leg=.05, tail=(.11, 'fan'), span=.66, ch=.13, pt=.6, back='8f98a8', belly='9aa3b0', cap='6e7889', cheek='4f7a62', wing='a7b0bd', tip='4c525e', tl='6d7583', beak='3a3634', feet='c8504a', eye='e07a20', bars='3c424e'),
 gull=dict(L=.42, fat=.38, neck=.05, up=.05, hd=.048, bk=(.045, .013, .35), leg=.075, tail=(.12, 'fan'), span=1.1, ch=.14, pt=.85, back='a9b2bc', belly='fafaf6', cap='fbfbf8', cheek='fbfbf8', wing='b4bdc6', tip='1e2024', tl='fbfbf8', beak='e8b030', feet='e0a060', eye='d8c040', trail='ffffff'),
 sparrow=dict(L=.15, fat=.42, neck=.012, up=.022, hd=.025, bk=(.012, .009, .05), leg=.022, tail=(.055, 'fan'), span=.24, ch=.055, pt=.35, back='8a5c38', belly='c6b8a4', cap='7a6a5a', cheek='d8d0c0', wing='7c5230', tip='4a3626', tl='4e3c2c', beak='2e2a26', feet='b08060', eye='161210', bib='201a16', streak='3a2818', bars='e8dcc8'),
 tit=dict(L=.14, fat=.40, neck=.01, up=.02, hd=.025, bk=(.010, .007, .05), leg=.02, tail=(.06, 'fan'), span=.23, ch=.052, pt=.3, back='7c8a4e', belly='f0cf3a', cap='15171c', cheek='f8f8f2', wing='6d8298', tip='38424e', tl='4c5a6a', beak='202020', feet='5a6470', eye='101010', bib='15171c', tie='15171c', bars='f0f0ea'),
 bullfinch=dict(L=.16, fat=.48, neck=.008, up=.02, hd=.027, bk=(.010, .012, .15), leg=.02, tail=(.065, 'fan'), span=.27, ch=.06, pt=.35, back='8790a0', belly='e8543c', cap='14141a', cheek='e8543c', wing='1c1c24', tip='101016', tl='15151c', beak='18181a', feet='6a4a40', eye='0c0c0c', bars='e8e8ea', rump='f4f4f2'),
 magpie=dict(L=.45, fat=.46, neck=.035, up=.045, hd=.045, bk=(.035, .013, .15), leg=.07, tail=(.26, 'long'), span=.58, ch=.13, pt=.3, back='14161c', belly='f6f6f2', cap='101218', cheek='101218', wing='1a3a5c', tip='f0f0ee', tl='123a34', beak='141414', feet='141414', eye='101010', vest=2, scap='f6f6f2'),
 owl=dict(L=.40, fat=.44, neck=.01, up=.05, hd=.085, bk=(.022, .012, .7), leg=.05, tail=(.12, 'fan'), span=.98, ch=.22, pt=.15, back='7a5c40', belly='c9b393', cap='6e5238', cheek='cbb89c', wing='7c5e42', tip='4e3a28', tl='6a4e36', beak='c8a848', feet='b09a7c', eye='f0b020', streak='46321f', disc='d8c8ac', big=1),
 eagleowl=dict(L=.66, fat=.46, neck=.01, up=.07, hd=.145, bk=(.034, .018, .8), leg=.08, tail=(.19, 'fan'), span=1.6, ch=.34, pt=.15, back='8a5a30', belly='d0a060', cap='7a4e28', cheek='c89a5e', wing='85582e', tip='4a3018', tl='6e4824', beak='28241e', feet='b8905c', eye='ff8a18', streak='38220f', disc='c8a070', big=1, ears=1),
 woodpecker=dict(L=.24, fat=.34, neck=.03, up=.03, hd=.034, bk=(.032, .009, 0), leg=.03, tail=(.085, 'wedge'), span=.44, ch=.09, pt=.4, back='16161a', belly='e4d8c4', cap='16161a', cheek='f4f0e6', wing='1a1a1e', tip='141416', tl='18181a', beak='3a3c40', feet='4a4c50', eye='701810', nape='d02a20', vent='d8382c', bars='f4f2ea', scap='f6f4ec'),
 duck=dict(L=.55, fat=.36, neck=.10, up=.10, hd=.055, bk=(.055, .012, 0), leg=.05, tail=(.09, 'fan'), span=.90, ch=.13, pt=.75, back='8a8478', belly='d4d2cc', cap='17553c', cheek='1c6a4a', wing='8e8a80', tip='4c4840', tl='e8e6e0', beak='d8c040', feet='e8762a', eye='141414', chest='6a3826', ring='f8f8f4', bars='3050a0', flat=1),
 duckf=dict(L=.52, fat=.36, neck=.09, up=.09, hd=.052, bk=(.052, .012, 0), leg=.05, tail=(.085, 'fan'), span=.86, ch=.13, pt=.75, back='7a5e42', belly='b89a74', cap='5e4830', cheek='a88a66', wing='7e6448', tip='4a3a2a', tl='8a6e50', beak='c88a40', feet='d87a30', eye='141414', streak='3e2c1c', bars='3050a0', flat=1),
 goose=dict(L=.82, fat=.34, neck=.24, up=.20, hd=.07, bk=(.062, .022, .05), leg=.10, tail=(.13, 'fan'), span=1.65, ch=.22, pt=.75, back='8a8076', belly='b8b0a6', cap='8c8074', cheek='968a7e', wing='90867c', tip='3e3a36', tl='6a625a', beak='f09030', feet='e89080', eye='2a2018', vent='f2f0ea', streak='6e655c', flat=1),
 swallow=dict(L=.18, fat=.32, neck=.008, up=.012, hd=.022, bk=(.007, .006, 0), leg=.01, tail=(.10, 'fork'), span=.33, ch=.045, pt=1., back='1c2c54', belly='f4ead8', cap='1c2c54', cheek='1c2c54', wing='1a264a', tip='141a30', tl='18244a', beak='141414', feet='2a2420', eye='0c0c0c', bib='a83c22'),
 stork=dict(L=1.0, fat=.28, neck=.34, up=.34, hd=.07, bk=(.19, .018, 0), leg=.55, tail=(.15, 'fan'), span=1.9, ch=.30, pt=.45, back='f8f6f0', belly='f8f6f0', cap='f8f6f0', cheek='f8f6f0', wing='f6f4ee', tip='16161a', tl='f8f6f0', beak='d8382a', feet='d8442e', eye='101010', trail='16161a'),
 hawk=dict(L=.55, fat=.33, neck=.03, up=.05, hd=.055, bk=(.026, .015, .9), leg=.08, tail=(.23, 'long'), span=1.1, ch=.21, pt=.4, back='66707c', belly='eae6de', cap='4e5662', cheek='8a929c', wing='6a7480', tip='3c424a', tl='7a8490', beak='30343a', feet='e8c030', eye='f08a18', barred='6a6258', bars='4c545e'),
 heron=dict(L=.92, fat=.26, neck=.40, up=.30, hd=.065, bk=(.13, .014, 0), leg=.42, tail=(.13, 'fan'), span=1.75, ch=.30, pt=.35, back='98a2ae', belly='e8eaec', cap='f4f4f4', cheek='f4f4f4', wing='9aa4b0', tip='2c3038', tl='8a94a0', beak='d8a040', feet='8a7a58', eye='e8c830', crest='16181e', sneck=1),
)
UNDER = None                 # изнанка крыла светлее: примесь цвета брюха
LO = 0                       # 1 — лёгкая сетка для обычной высоты камеры
def bez(P, t): P = [V(*p) for p in P]; return P[0] * (1 - t) ** 3 + P[1] * 3 * t * (1 - t) ** 2 + P[2] * 3 * t * t * (1 - t) + P[3] * t ** 3
def bird(k, q):
    r = random.Random(k); sfx = '_lo' if LO else ''; seg = 7 if LO else 18; L = q['L'] - q['tail'][0] - q['bk'][0] * .6; H = q['fat'] * L * .62; leg = q['leg']; cy = leg + H * .95; tilt = .12 if q.get('flat') else .80 if q.get('big') else .30; z0, z1 = -L * .5, L * .42; NB = 7 if LO else 15
    ax = lambda t: (cy + (t - .52) * L * tilt, z0 + (z1 - z0) * t); rd = lambda t: H * max(.30 * (1 - min(1, t / .25)) + .02, sin(pi * min(1, .05 + t * .95) ** .86) ** .62) if t < .98 else H * .2
    T = np.linspace(0, 1, NB); body = [ax(t) for t in T]; rad = [rd(t) for t in T]
    def skin(t, u):
        c = mix(q['belly'], q['back'], ss(-.2, .4, u)); c = mix(c, q['cap'] if q.get('vest') == 2 else q['cheek'], ss(.86, 1, t)) if not q.get('bib') else c
        if q.get('vest') == 1: c = mix(mix(q['belly'], '77797d', ss(-.2, .5, u) * .5), q['cap'], ss(.70, .82, t + (.10 if abs(u) < .5 else 0) - .06))
        if q.get('vest') == 2 and t > .55 and u < .3: c = mix(c, q['cap'], ss(.62, .74, t))
        if q.get('chest') and t > .62 and u < .6: c = mix(c, q['chest'], ss(.62, .74, t))
        if q.get('bib') and u < .1 and t > .82: c = mix(c, q['bib'], ss(.82, .9, t))
        if q.get('tie') and u < -.93: c = C(q['tie'])
        if q.get('vent') and t < .26 and u < .2: c = C(q['vent'])
        if q.get('rump') and t < .24 and u > .2: c = C(q['rump'])
        if q.get('barred') and u < .35 and int(t * 30) % 2: c = mix(c, q['barred'], .75)
        if q.get('streak') and r.random() < .3: c = mix(c, q['streak'], .45)
        return np.asarray(c)[:3] * r.uniform(.94, 1.05)
    b = B(); loft(b, body, [(w * .94, w) for w in rad], skin, seg); f0 = len(b.f)
    if not LO:               # перья спины чешуёй: от хвоста к шее
        for i in range(8):
            t = .10 + i * .095; y, z = ax(t); w = rd(t)
            for a in np.linspace(-1., 1., 6 if i % 2 else 5): n = V(sin(a), cos(a), 0); feather(b, V(0, y, z) + V(sin(a) * w * .95, cos(a) * w * 1.01, L * .05), V(sin(a) * .06, -tilt * .9, -1), n, L * .15, w * .55, skin(t, cos(a)), None, .06, False)
    flipcheck(b, 0, f0); tj = .74; jy, jz = ax(tj); jr = rd(tj); sy, sz = ax(.66); hr = q['hd'] * .5; nk, up = q['neck'], q['up']
    hp = V(0, jy, jz); b.meta = dict(noground=1, sh=[round(H * .55, 4), round(sy + H * .55, 4), round(sz, 4)], hd=[0, round(jy, 4), round(jz, 4)], leg=leg); b.done(k + '_b' + sfx)
    # шея и голова одной линией из плеч; начало в плечах, поэтому поворот головы не рвёт шею
    b = B(); top = V(0, max(up, H * .5) + H * .42 + hr * .35, L * .10 + nk * .55 + hr * .75) if nk > .08 else V(0, H * .60 + hr * .42 + up * .25, L * .15 + nk * .3 + hr * .45); n = 5 if LO else 13
    if q.get('sneck'): CP = [(0, 0, 0), (0, up * .30, L * .30 + nk * .30), (0, up * .75, -nk * .30), top]
    else: CP = [(0, 0, 0), (0, H * .12, L * .16), (0, top[1] * .55, top[2] * .78), top]
    P = [bez(CP, t) for t in np.linspace(0, 1, n)]; thin = hr * (.62 if nk > .08 else .92); RR = []
    for t in np.linspace(0, 1, n): w = jr * .97 * (1 - t) ** (1.5 if nk < .08 else 2.4) + thin * (1 - (1 - t) ** 2); RR.append((w * .95, w))
    def neck(t, u):
        c = mix(q['belly'], q['back'], ss(-.2, .4, u)) if not q.get('vest') else C(q['cap']); c = mix(c, q['chest'], 1) if q.get('chest') and u < .6 else c; e = mix(q['cheek'], q['cap'], ss(.1, .5, u)) if nk < .08 else C(q['cap']) if u > -.2 else mix(q['cap'], q['cheek'], .8)
        if q.get('bib') and u < -.1: e = c = mix(c, q['bib'], ss(.05, .35, t))
        c = mix(c, e, ss(.12, .5, t) if not q.get('ring') else ss(.40, .5, t)); c = C(q['ring']) if q.get('ring') and .30 < t < .44 else c; c = C(q['nape']) if q.get('nape') and t > .7 and u > .1 else c
        return np.asarray(c)[:3] * r.uniform(.95, 1.04)
    loft(b, [(p[1], p[2]) for p in P], RR, neck, seg - 2 if not LO else 6); c = P[-1]; big = 1.22 if q.get('big') else 1.; m = 5 if LO else 11
    HP = [(c[1] + hr * .12 * sin(t * pi), c[2] + (t - .42) * hr * 2.35) for t in np.linspace(0, 1, m)]; HR = [(lambda w: (w * .93 * big, w))(max(.002, hr * 1.04 * sin(pi * min(1, .05 + t * .93)) ** .62)) for t in np.linspace(0, 1, m)]
    def face(t, u):
        c_ = mix(q['cheek'], q['cap'], ss(.10, .30, u)); c_ = C(q['nape']) if q.get('nape') and t < .35 and u > .1 else c_; c_ = C(q['bib']) if q.get('bib') and u < -.45 and t > .35 else c_
        if q.get('disc') and t > .52: c_ = mix(q['disc'], q['cap'], .85 if abs(u) > .8 else .12 * (int(u * 9) % 2))
        if q.get('streak') and r.random() < .25: c_ = mix(c_, q['streak'], .4)
        return np.asarray(c_)[:3] * r.uniform(.96, 1.03)
    loft(b, HP, HR, face, 6 if LO else 16); es = 4 if LO else 10
    for s in (1, -1):
        if q.get('big'):
            p = V(s * hr * .42, c[1] + hr * .22, c[2] + hr * 1.0); ball(b, p, hr * .27, q['eye'], es)
            if not LO: ball(b, p + V(s * .02 * hr, 0, hr * .16), hr * .155, '0a0a0a', 10); ball(b, p + V(s * hr * .06, hr * .09, hr * .28), hr * .05, 'ffffff', 6)
        else:
            p = V(s * hr * .78, c[1] + hr * .26, c[2] + hr * .50); ball(b, p, hr * .22, q['eye'] if not LO else '0c0c0c', es)
            if not LO: ball(b, p + V(s * hr * .075, 0, .02 * hr), hr * .16, '0a0a0a', 8); ball(b, p + V(s * hr * .20, hr * .08, hr * .06), hr * .05, 'ffffff', 6)
    bl, bt, hk = q['bk']; bz = c[2] + hr * 1.10; by = c[1] - hr * .02; nb = 3 if LO else 8; TT = np.linspace(0, 1, nb)
    for up_, th in ((1, 1.),) if LO else ((1, 1.), (-1, .62)):
        Q = [(by + up_ * bt * .10 - hk * bt * 1.1 * t ** 3 * (1 if up_ > 0 else .55), bz - hr * .25 + (bl * (1 if up_ > 0 else .92) + hr * .25) * t) for t in TT]; W_ = 1.5 if q.get('flat') else 1.
        loft(b, Q, [(max(.0006, bt * .56 * W_ * ((1 - t) ** .55 if not q.get('flat') else 1 - .35 * t - .6 * t ** 8)), max(.0005, bt * .58 * th * (1 - t) ** (.6 if not q.get('flat') else .5))) for t in TT], lambda t, u: np.asarray(mix(q['beak'], '181614', .5 * ss(.7, 1, t) * (hk > .2)))[:3], 4 if LO else 10, 'paint')
    f0 = len(b.f)
    if q.get('ears'): [feather(b, V(s * hr * .62, c[1] + hr * .72, c[2] + hr * (.25 - j * .1)), V(s * .5, 1, -.35), V(0, .3, 1), hr * (.95 - j * .15), hr * .30, q['streak'], q['cap']) for s in (1, -1) for j in range(1 if LO else 3)]
    if q.get('crest'): [feather(b, V(s * hr * .25, c[1] + hr * .62, c[2] - hr * .3), V(s * .12, -.12, -1), V(0, 1, 0), hr * 3.4, hr * .3, q['crest']) for s in (1, -1)]
    flipcheck(b, 0, f0); b.meta = dict(noground=1); b.done(k + '_h' + sfx)
    # раскрытое крыло: кость вдоль +X, ряды перьев
    global UNDER; UNDER = np.asarray(C(q['belly'])); b = B(); sp = q['span'] * .5 - H * .5; ch = q['ch']; pt = q['pt']; arm = lambda t: V(sp * t * (.52 if t > .45 else 1) + (0 if t <= .45 else sp * .45 * .48), sin(t * pi) * sp * .03, ch * (.28 * sin(min(1, t / .45) * pi * .5) - (max(0, t - .45) * .5 * pt)))
    A = np.linspace(0, 1, 4 if LO else 9); loft_x(b, [arm(t) for t in A], [max(.003, H * .16 * (1 - t * .85)) for t in A], mix(q['wing'], q['back'], .4), 4 if LO else 8); f0 = len(b.f); np_, ns, fw = (4, 3, 2.3) if LO else (10, 9, 1)
    for i in range(np_): t = i / (np_ - 1); o = arm(.52 + t * .46); an = radians(12 + 66 * t ** 1.15 + pt * 6); ln = ch * (1.12 + (.55 + pt * .95) * sin((.18 + t * .72) * pi * .62)) * (1 - .30 * (1 - pt) * t * t); feather(b, o + V(0, -.0012 * i, 0), V(sin(an), 0, -cos(an)), V(0, 1, 0), ln, ch * (.25 - .06 * pt) * fw, q['wing'], q['tip'], .05 * (1 - pt) + .02)
    for i in range(ns): t = i / (ns - 1); o = arm(.03 + t * .5); feather(b, o + V(0, -.0008 * i, 0), V(.02 + t * .16, 0, -1), V(0, 1, 0), ch * (1.02 + .1 * t), ch * .24 * fw * 1.2, mix(q['wing'], q['tip'], .15), q.get('trail') or q['wing'], .04)
    for row, (n_, k_, lift, ln) in enumerate(((4 if LO else 15, 0, .004, .60), (0 if LO else 15, .5, .008, .36))):
        for i in range(n_): t = (i + k_) / n_; o = arm(.02 + t * .93) + V(0, lift * (1 + H * 4), ch * .03); an = radians(4 + 58 * max(0, t - .45) * 1.6); cl = q.get('scap') if t < .28 and q.get('scap') and (row or LO) else mix(q['wing'], q['back'], .35 * row); feather(b, o, V(sin(an), -.02, -cos(an)), V(0, 1, 0), ch * ln * (1 - .3 * t), ch * .2 * (3 if LO else 1), cl, q.get('bars') if not row and t < .72 else None, .05)
    flipcheck(b, 0, f0); b.meta = dict(noground=1); b.done(k + '_w' + sfx); UNDER = None
    # хвост: spread 1 — раскрытый (полёт), .2 — сложенный (на земле)
    def tail(b, spread):
        tl, kind = q['tail']; y, z = ax(.10); T0 = V(0, y + H * .10, z); n = 4 if LO else 11; dy = q.get('tup', -tilt * .95)
        for i in range(n):
            s = (i / (n - 1) - .5) * 2; ln = tl + L * .16; ln *= dict(fan=1 - .10 * abs(s), long=1 - .52 * abs(s), wedge=1 - .35 * abs(s), fork=.55 + .75 * abs(s) ** 2.2)[kind]; an = s * dict(fan=.42, long=.30, wedge=.24, fork=.30)[kind] * spread
            white = q.get('trail') == 'ffffff'; feather(b, T0 + V(s * H * .22, -abs(s) * H * .06 + i % 2 * .0012, 0), V(sin(an), dy, -cos(an)), V(0, 1, dy), ln, (tl * .15 + H * .16) * (2 if LO else 1), mix(q['tl'], q['wing'] if not white else q['tl'], .12 * (i % 2)))
    b = B(); f0 = 0; tail(b, 1.); flipcheck(b, 0, f0); b.meta = dict(noground=1); b.done(k + '_t' + sfx)
    # сложенные крылья лежат на боках: поверхность S(u вдоль, v сверху вниз), по ней ряды перьев
    b = B(); f0 = 0; tail(b, .22); WL = .92 + .22 * pt
    def S_(s, u, v):
        t = .80 - u * WL; y, z = ax(t); w = max(rd(max(0, min(.97, t))) if t > .02 else 0, H * (.62 - .42 * u)) * (.90 + .15 * ss(0, .22, u)) + H * .05 * ss(0, .3, u); a0 = .42 - .12 * u; a1 = 1.95 - 1.15 * ss(.25, 1, u); a = a0 + (a1 - a0) * v; return V(s * sin(a) * w * .98, y + cos(a) * w * (1 - .25 * max(0, u - .6)), z)
    def lay(s, u, v, ln, wd, col, tip, lift): o = S_(s, u, v); e = S_(s, min(1.05, u + ln * .5), v); e2 = S_(s, u, min(1, v + .06)) - S_(s, u, max(0, v - .06)); d = e - o; n = np.cross(d, e2) * s; n = n / np.linalg.norm(n); n = n if n @ V(s, .4, 0) > 0 else -n; feather(b, o + n * H * lift, d + n * .06 * np.linalg.norm(d) * -1, n, L * WL * ln, wd, col, tip, .0, False)
    for s in (1, -1):
        NU, NV = (4, 3) if LO else (12, 7); G = [[S_(s, u, v) for v in np.linspace(0, 1, NV)] for u in np.linspace(0, 1, NU)]; P = [p for g in G for p in g]; Nn = [(lambda a, c: (lambda n: n if n @ V(s, .4, 0) > 0 else -n)(np.cross(a, c) / max(1e-9, np.linalg.norm(np.cross(a, c)))))(G[min(i + 1, NU - 1)][j] - G[max(i - 1, 0)][j], G[i][min(j + 1, NV - 1)] - G[i][max(j - 1, 0)]) for i in range(NU) for j in range(NV)]
        F = [(i * NV + j, i * NV + j + 1, (i + 1) * NV + j + 1, (i + 1) * NV + j) for i in range(NU - 1) for j in range(NV - 1)]; n0 = len(b.p); b.add(P, Nn, [(0, 0)] * len(P), F, 'plain', 'ffffff'); cc = [mix(q['wing'], q['tip'], ss(.55, .95, u)) if not (q.get('scap') and v < .3 and u < .5) else C(q['scap']) for u in np.linspace(0, 1, NU) for v in np.linspace(0, 1, NV)]; b.c[n0:] = [list(np.asarray(c_)[:3]) + [1.] * (len(b.c[n0]) - 3) for c_ in cc]
        if LO: continue
        W = H * .5
        for i in range(6): v = .95 - i * .15; lay(s, .52 + .03 * i, v, .50 - .02 * i, W * .62, mix(q['wing'], q['tip'], .8), q['tip'], .02 + .012 * i)                      # маховые кисти
        for i in range(8): v = .98 - i * .125; lay(s, .36 + .01 * (i % 2), v, .36, W * .66, mix(q['wing'], q['tip'], .25), q.get('trail') if q.get('trail') != 'ffffff' else q['wing'], .09 + .008 * i)
        for i in range(9): v = .98 - i * .115; sc = q.get('scap') and v < .35; lay(s, .22 + .012 * (i % 2), v, .22, W * .56, q['scap'] if sc else q['wing'], None if sc else q.get('bars'), .16 + .006 * i)
        for row in range(3):
            for i in range(9 - row): v = .97 - i * (.115 + .012 * row) - .03 * row; sc = q.get('scap') and v < .4; lay(s, .14 - row * .065, v, .15, W * .5, q['scap'] if sc else mix(q['wing'], q['back'], .3 + .2 * row + r.uniform(-.1, .1)), None, .21 + .03 * row)
    flipcheck(b, 0, f0); b.meta = dict(noground=1); b.done(k + '_f' + sfx)
    b = B(); lr = max(.0016, H * .05); sg = 4 if LO else 8; hy, hz = ax(.44)
    for s in (1, -1):
        x = s * H * .42; hip, kn, ft = V(x, max(leg * .9, cy - H * .55), hz), V(x * 1.03, leg * .56, hz - leg * .12), V(x * 1.06, lr, hz + leg * .06 + L * .03); md = hip * .35 + kn * .65; th = mix(q['belly'], q['back'], .35) if not q.get('vest') == 1 else C('55575b')
        b.cyl(hip, md, H * .30, lr * 1.5, sg, 'plain', th); b.cyl(md, kn, lr * 1.4, lr * 1.25, sg, 'paint', q['feet']); b.cyl(kn, ft, lr * 1.2, lr, sg, 'paint', q['feet']); tl_ = max(.012, leg * .42 if leg < .2 else leg * .16) * (1.3 if q.get('big') else 1)
        for an in (-.45, .0, .45, pi): d = V(sin(an), 0, cos(an)); e_ = ft + d * tl_ * (1 if an != pi else .6); b.cyl(ft, e_, lr * .95, lr * .55, 3 if LO else 6, 'paint', q['feet']); LO or b.cyl(e_, e_ + d * lr * 2.4 - V(0, lr * .5, 0), lr * .55, .0004, 5, 'paint', '1c1a18')
        if q.get('flat'): P = [ft + V(sin(a), .02, cos(a)) * tl_ * w for a, w in ((-.42, .95), (-.2, .82), (0, .97), (.2, .82), (.42, .95))]; [b.add([ft, P[i], P[i + 1]], [(0, g, 0)] * 3, [(0, 0)] * 3, [(0, 1, 2)[::g]], 'paint', q['feet']) for i in range(4) for g in (1, -1)]
    b.meta = dict(noground=1); b.done(k + '_l' + sfx)
def loft_x(b, P, R, col, seg=8):
    for i in range(len(P) - 1): b.cyl(P[i], P[i + 1], R[i], R[i + 1], seg, 'plain', col, caps=False)
if __name__ == '__main__':
    out, *only = sys.argv[sys.argv.index('--') + 1:]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; kit.OUT.clear()
    for k, q in S.items():
        if not only or k in only:
            for LO in (0, 1): bird('fw_' + k, q)
    if not only or 'brook' in only: sys.modules['fowl'] = sys.modules['__main__']; import brook; brook.all()
    for a, b in kit.OUT:      # солнце в игре яркое: средние тона темнее, белый остаётся белым
        if a.startswith('fw_'): b.c = [[min(1, v) ** 1.45 for v in c[:3]] + list(c[3:]) for c in b.c]
    n = {}; [n.__setitem__(a.rsplit('_', 1)[0] if not a.endswith('_lo') else a.rsplit('_', 2)[0] + '_lo', n.get(a.rsplit('_', 1)[0] if not a.endswith('_lo') else a.rsplit('_', 2)[0] + '_lo', 0) + sum(len(f) - 2 for f in b.f)) for a, b in kit.OUT]; print('tris', n); bake_and_save(out, True, own=True)
