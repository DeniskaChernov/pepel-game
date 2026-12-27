# Природа дальних краёв: basalt1..2 (гранёные столбы), mesa1..2 (столовая гора слоями), fumarole (дымящая трещина), totem (резные лица). Тёзки из 3d/kit8 убраны.
# blender -b -t 2 --factory-startup -P tools/blender/land.py -- C:/zombi-game/game/3d/kit50
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, numpy as np
import kit, stone
from kit import B, C, norm, bake_and_save
from herd import orb, mix
from mathutils import Vector, noise as nz
from math import sin, cos, pi
V = lambda *a: np.array(a, float)
def done(b, name, **m): b.meta = {'noground': 1, **m}; b.done(name)
def basalt(name, seed, n):
    """Столбы шестигранные, вплотную; середина выше краёв, макушки сколоты под своим углом"""
    q = random.Random(seed); b = B(); s = .34; k = 0
    for i in range(-4, 5):
        for j in range(-4, 5):
            x, z = (i + j * .5) * s * 1.732, j * s * 1.5; d = math.hypot(x, z)
            if d > 1.42 or k >= n: continue
            k += 1; h = max(.18, (2.45 - d * 1.35) * q.uniform(.72, 1.08)); tl = V(q.uniform(-.16, .16), 0, q.uniform(-.16, .16)); r = s * q.uniform(.93, 1.0); c = mix('4a4a50', '6c6860', q.random()); A = [i6 * pi / 3 + pi / 6 for i6 in range(6)]; top = [V(x + cos(a) * r, h + (tl @ V(cos(a), 0, sin(a))), z + sin(a) * r) for a in A]; m = len(range(6))
            for e in range(6):
                f = (e + 1) % 6; n_ = V(cos((A[e] + A[f]) / 2 if f else A[e] + pi / 6), 0, sin((A[e] + A[f]) / 2 if f else A[e] + pi / 6)); ys = [-.15] + [h * t for t in (.33, .66)] + [None]
                for y0, y1 in zip(ys, ys[1:]):
                    P = [V(x + cos(A[e]) * r, y0, z + sin(A[e]) * r), V(x + cos(A[f]) * r, y0, z + sin(A[f]) * r), top[f] if y1 is None else V(x + cos(A[f]) * r, y1 - .012, z + sin(A[f]) * r), top[e] if y1 is None else V(x + cos(A[e]) * r, y1 - .012, z + sin(A[e]) * r)]; b.add(P, [n_] * 4, [(0, 0), (.3, 0), (.3, .5), (0, .5)], [(3, 2, 1, 0)], 'concrete', list(np.clip(c * (.82 + .22 * q.random()) * (.75 if y0 < 0 else 1), 0, 1)))
            tn = norm(np.cross(top[2] - top[0], top[1] - top[0])); tn = tn if tn[1] > 0 else -tn; b.add(top, [tn] * 6, [(cos(a) * .3, sin(a) * .3) for a in A], [(5, 4, 3, 2, 1, 0)], 'concrete', list(np.clip(mix(c, '6a7440', .5 * (q.random() < .35)) * 1.18, 0, 1)))
    done(b, name, r=1.5)
def mesa(name, seed, R, H):
    """Столовая гора: слои породы разной твёрдости, внизу осыпь"""
    q = random.Random(seed); b = B(); N = 34; Y = []; y = -.3
    while y < H: t = q.uniform(.18, .62); Y.append((y, min(H, y + t), q.uniform(-.10, .10), q.choice(['a8573a', 'c07a4c', '8f4a36', 'd09a68', 'b06a44']))); y += t
    rad = lambda a, yy: R * (1 - .22 * (max(0, yy) / H) ** .7) * (1 + .16 * nz.noise(Vector((cos(a) * 1.3 + seed, sin(a) * 1.3, yy * .15))) + .05 * nz.noise(Vector((cos(a) * 5, sin(a) * 5 + seed, yy * .8))))
    for y0, y1, off, c in Y:
        P, NN, UV, K = [], [], [], []
        for yy in (y0, y1):
            for i in range(N + 1): a = i / N * 2 * pi; r = rad(a, yy) * (1 + off * .55); P.append(V(cos(a) * r, yy, sin(a) * r)); NN.append(V(cos(a), .18, sin(a))); UV.append((i / N * 5, yy * .5)); K.append(np.clip(V(*C(c)[:3]) * (.86 + .3 * nz.noise(Vector((cos(a) * 4, yy * 3, sin(a) * 4 + seed)))) * (.72 if yy == y0 else 1), 0, 1))
        i0 = len(b.p); b.add(P, NN, UV, [(i, i + 1, i + N + 2, i + N + 1) for i in range(N)], 'concrete', 'ffffff'); wd = len(b.c[i0]); b.c[i0:] = [list(k) + [1.] * (wd - 3) for k in K]; r1 = [rad(i / N * 2 * pi, y1) * (1 + off * .55) for i in range(N + 1)]
        b.add([V(0, y1 + (.04 if y1 >= H else 0), 0)] + [V(cos(i / N * 2 * pi) * r1[i], y1, sin(i / N * 2 * pi) * r1[i]) for i in range(N + 1)], [(0, 1, 0)] * (N + 2), [(0, 0)] + [(cos(i / N * 6.283), sin(i / N * 6.283)) for i in range(N + 1)], [(0, i + 2, i + 1) for i in range(N)], 'concrete', c)
        r0 = [rad(i / N * 2 * pi, y0) * (1 + off * .55) for i in range(N + 1)]; b.add([V(0, y0, 0)] + [V(cos(i / N * 2 * pi) * r0[i], y0, sin(i / N * 2 * pi) * r0[i]) for i in range(N + 1)], [(0, -1, 0)] * (N + 2), [(0, 0)] * (N + 2), [(0, i + 1, i + 2) for i in range(N)], 'concrete', '5a3020')      # дно: тень рисуют грани, отвёрнутые от солнца, без дна она выходит полосатой
    for i in range(11): a = q.uniform(0, 6.283); r = q.uniform(.1, .24) * R * .5; stone.rock(b, r, seed * 7 + i, (1.1, .75, 1), (cos(a) * R * 1.02, 0, sin(a) * R * 1.02), 2, .9, col='a8603e', moss=-.6)
    done(b, name, r=round(R * .93, 2))
def fumarole():
    q = random.Random(4); b = B()
    for i in range(16): a = i * .3927; r = .82 + q.uniform(-.1, .12); stone.rock(b, q.uniform(.18, .34), 80 + i, (1.1, q.uniform(.7, 1.3), .9), (cos(a) * r, 0, sin(a) * r * .8), 2, .9, col='5a524c', moss=-.7)
    for i in range(14): a = q.uniform(0, 6.28); r = q.uniform(.45, .75); orb(b, (cos(a) * r, .07, sin(a) * r * .8), q.uniform(.05, .11), mix('d8b83a', 'e8dc90', q.random()), 6, 'concrete', (1.2, .5, 1))
    P = [V(0, -.02, 0)] + [V(cos(i / 18 * 6.283) * .62 * (1 + .1 * sin(i * 2.3)), .03, sin(i / 18 * 6.283) * .48 * (1 + .1 * sin(i * 1.7))) for i in range(19)]; b.add(P, [(0, 1, 0)] * 20, [(0, 0)] * 20, [(0, i + 2, i + 1) for i in range(18)], 'plain', '1a0e0a')
    for i in range(5): a = i * 1.3; b.cyl((cos(a) * .1, .015, sin(a) * .08), (cos(a) * .42, .03, sin(a) * .32), .035, .008, 5, 'plain', 'ff7a28', caps=False)
    done(b, 'fumarole', r=.9, light=[0, .9, 0])
def totem():
    """Три лица одно над другим: брови, глаза, нос, зубы вырезаны, наверху крылья"""
    b = B(); b.cyl((0, -.2, 0), (0, 3.0, 0), .27, .22, 16, 'bark', '8a6a4c', True, 8); b.cyl((0, -.05, 0), (0, .12, 0), .36, .31, 14, 'concrete', '7a746a')
    for i, (y, c1, c2, sm) in enumerate(((.62, 'b8402c', 'e8d8a8', 1), (1.42, '2f6a78', 'e8c04a', -1), (2.22, 'd8a030', '2a2a30', 1))):
        z = .25 - .012 * i
        for s in (1, -1):
            orb(b, (s * .115, y + .20, z), .072, c2, 12, 'paint', (1, 1, .55)); orb(b, (s * .115, y + .20, z + .035), .032, '14100c', 8, 'paint'); b.cyl((s * .03, y + .285, z + .03), (s * .215, y + .335, z - .06), .032, .022, 7, 'paint', c1); b.cyl((s * .20, y + .10, z - .08), (s * .235, y - .12, z - .12), .03, .02, 6, 'paint', c1); orb(b, (s * .27, y + .12, .02), .085, c1, 8, 'bark', (.6, 1.4, 1))
        b.cyl((0, y + .22, z + .02), (0, y + .04, z + .12), .035, .062, 8, 'bark', '9a7450'); orb(b, (0, y - .12, z - .01), .135, '1c100c', 12, 'plain', (1.15, .55 if sm > 0 else .75, .5))
        for k in range(6): x = -.105 + .042 * k; b.cyl((x, y - .075, z + .055 - abs(x) * .3), (x, y - .125, z + .058 - abs(x) * .3), .017, .006, 4, 'plain', 'f0e8d0')
        b.cyl((0, y - .32, 0), (0, y - .27, 0), .285 - .012 * i, .285 - .012 * i, 16, 'paint', c1)
    for s in (1, -1):
        for k in range(5): b.box((min(s * .2, s * (.72 - .07 * k)), 2.62 - .11 * k, -.05), (max(s * .2, s * (.72 - .07 * k)), 2.71 - .11 * k, .03), 'planks', ('b8402c', 'e8d8a8', '2f6a78', 'd8a030', 'b8402c')[k], .01)
    orb(b, (0, 3.08, .02), .2, '8a6a4c', 12, 'bark', (1, .9, 1)); b.cyl((0, 3.06, .16), (0, 3.0, .44), .06, .012, 7, 'paint', 'e8c04a'); [orb(b, (s * .09, 3.14, .15), .035, 'f4f0e0', 8, 'paint') for s in (1, -1)]; done(b, 'totem', r=.4, light=[0, 1.8, .6])
def palm(name, seed, H, lean, n):
    """Пальма: гнутый ствол в кольцах, перистые листья дугой, старые сухие висят, под кроной кокосы"""
    q = random.Random(seed); b = B(); at = lambda t: V(lean * t * t, H * t, lean * .3 * sin(t * 3)); m = 9
    for i in range(m): b.cyl(at(i / m) - V(0, .1 * (not i), 0), at((i + 1) / m), .20 * (1 - .45 * i / m) + (.07 if not i else .015), .20 * (1 - .45 * (i + 1) / m) - .006, 9, 'bark', ('a8937a', '94806a')[i % 2], caps=False)
    top = at(1)
    for i in range(n):
        dry = i >= n - 3; a = i * 2.4 + q.uniform(-.2, .2); L = H * q.uniform(.40, .50); up = (.75 - .9 * i / n) if not dry else -.9; d = V(cos(a), 0, sin(a)); s = V(-d[2], 0, d[0]); f = lambda t: top + d * L * (t * (1 - .22 * t) if not dry else t * .45) + V(0, L * (up * t - (.75 if not dry else .15) * t * t), 0); c0, c1 = ('3a6428', '8aa84a') if not dry else ('8a7040', 'b89a5c'); k = 5
        for j in range(k): b.cyl(f(j / k), f((j + 1) / k), .024 * (1 - j / k) + .004, .024 * (1 - (j + 1) / k) + .003, 4, 'plain', '8a9a4c' if not dry else '9a8048', caps=False)
        for j in range(1, 13):
            t = j / 12.5; p = f(t); tg = norm(f(min(1, t + .04)) - f(t - .04)); l = L * .30 * sin(pi * (.12 + .84 * t)) ** .7
            for g in (1, -1):
                e = p + (s * g * .86 + tg * .5) * l - V(0, l * .34, 0); w = tg * L * .034; nn = norm(np.cross(w, e - p)); nn = nn if nn[1] > 0 else -nn; b.add([p - w, p + w, e], [nn] * 3, [(0, 0)] * 3, [(0, 1, 2)], 'plain', list(mix(c0, c1, t * .6 + q.uniform(-.1, .3))))
    for i in range(5): a = i * 1.26; orb(b, top + V(cos(a) * .2, -.16 - .04 * (i % 2), sin(a) * .2), .10, ('6a4a2c', '7a8a3a')[i % 3 == 0], 9, 'plain', (1, 1.15, 1))
    done(b, name, r=.3)
if __name__ == '__main__':
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; basalt('basalt1', 3, 99); basalt('basalt2', 11, 26); mesa('mesa1', 5, 2.55, 4.3); mesa('mesa2', 9, 4.4, 7.3); fumarole(); totem(); palm('palm1', 5, 5.6, 1.1, 16); palm('palm2', 8, 4.1, -.6, 14)
    print({a: sum(len(f) - 2 for f in b.f) for a, b in kit.OUT}); bake_and_save(sys.argv[sys.argv.index('--') + 1], True, own=True)
