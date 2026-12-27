# Кусты и травы: орешник, бузина, папоротник, камыш, крапива (weed3), борщевик (weed4), лопух (weed5), одуванчики (bloom4), клевер (bloom5), мухоморы (mushroom2).
# Имена начинаются так же, как у прежних: по началу имени игра узнаёт, что рубится, отбрасывает ли тень и куда садятся бабочки.
# blender -b -t 2 --factory-startup -P tools/blender/herb.py -- C:/zombi-game/game/3d/kit48
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, numpy as np
import kit
from kit import B, norm, bake_and_save
from fowl import feather, flipcheck
from herd import orb, mix
from wood import tuft
from math import sin, cos, pi
V = lambda *a: np.array(a, float); ND = dict(noground=1); LO = ''     # '_lo' — лёгкая пара для вида с высоты
N = lambda a, b: b if LO else a
def stem(b, P, r0, r1, col, n=5):
    for i in range(len(P) - 1): a, c = i / (len(P) - 1), (i + 1) / (len(P) - 1); b.cyl(P[i], P[i + 1], r0 + (r1 - r0) * a, r0 + (r1 - r0) * c, n, 'plain', col, caps=False)
def shrub(name, r, h, seed, cell, n, extra=None):
    q = random.Random(seed); b = B()
    for i in range(N(8, 3)): a = i * .785 + q.uniform(-.3, .3); t = V(cos(a) * r * q.uniform(.35, .7), h * q.uniform(.6, .9), sin(a) * r * q.uniform(.35, .7)); b.cyl((cos(a) * .06, -.08, sin(a) * .06), t, .028, .008, 5, 'bark', '7a6858', False, 2, bend=(cos(a) * .08, 0, sin(a) * .08))
    for i in range(N(n, n // 3)):
        u = norm([q.gauss(0, 1), abs(q.gauss(.45, .6)), q.gauss(0, 1)]); c = V(0, h * .22, 0) + u * V(r, h * .72, r) * q.uniform(.55, .98); k = np.clip(c[1] / h, 0, 1); tuft(b, c, u, r * q.uniform(.42, .62) * N(1, 1.5), q, cell, .58 + .44 * k)
    if extra and not LO: extra(b, q)
    b.meta = dict(ND); b.done(name + LO)
def umbel(b, q, p, r, col, n=26):
    """Зонтик соцветия: лучи из одной точки, на концах белые крупинки"""
    for i in range(n): a = i * 2.4; w = r * math.sqrt((i + .5) / n); e = V(*p) + V(cos(a) * w, r * .22 * (1 - (w / r) ** 2) + r * .3, sin(a) * w); b.cyl(p, e, .003, .002, 3, 'plain', '8aa060', caps=False) if i % 2 else None; orb(b, e, r * N(.13, .26), mix(col, 'c8d0a0', q.random() * .3), 4, 'plain', (1, .55, 1))
def elder(b, q):
    for i in range(6): a = i * 1.05 + .3; umbel(b, q, (cos(a) * .85, 1.05 + .25 * sin(i * 2), sin(a) * .85), .17, 'f4f0e0', 12)
def nuts(b, q):
    for i in range(12): a = q.uniform(0, 6.28); p = V(cos(a) * .66, q.uniform(.35, .8), sin(a) * .66); orb(b, p, .032, 'b88a50', 6, 'plain'); feather(b, p, V(cos(a), .3, sin(a)), V(0, 1, 0), .09, .06, '7a9a48')
def fern():
    q = random.Random(4); b = B()
    for i in range(N(10, 7)):
        a = i * N(.628, .9) + q.uniform(-.2, .2); L = q.uniform(.75, 1.0); d = V(cos(a), 0, sin(a)); s = V(-d[2], 0, d[0]); n = N(11, 5); at = lambda t: d * L * t * (1 - .12 * t) + V(0, L * (.95 * t - .98 * t * t), 0); stem(b, [at(t) for t in np.linspace(0, 1, 5)], .010, .003, '6a7a38', 3)
        for j in range(1, n):
            t = j / n; p = at(t); l = L * .30 * sin(pi * min(1, t * .92 + .12)) ** .8; tg = norm(at(min(1, t + .05)) - at(t - .05)); up = norm(np.cross(s, tg)); up = up if up[1] > 0 else -up; c = mix('3c6428', '7ea23e', t * .7 + q.uniform(-.1, .15))
            for g in (1, -1):
                e = p + (s * g * .92 + tg * .42) * l - V(0, l * .12, 0); w = tg * L * N(.042, .085)
                for sg in (1,): b.add([p - w, p + w, e], [up * sg] * 3, [(0, 0)] * 3, [(0, 1, 2)], 'plain', list(c * (1 if sg > 0 else .8)))
    flipcheck(b, 0, 0); b.meta = dict(ND); b.done('fern' + LO)
def cattail():
    q = random.Random(5); b = B()
    for i in range(N(26, 9)): a = q.uniform(0, 6.28); r = q.uniform(0, .28); o = V(cos(a) * r, -.05, sin(a) * r); d = V(cos(a) * q.uniform(.08, .34), 1, sin(a) * q.uniform(.08, .34)); feather(b, o, d, norm(V(cos(a + q.uniform(-1, 1)), .1, sin(a + q.uniform(-1, 1)))), q.uniform(.9, 1.65), N(.036, .07), mix('4a6a30', '6f8a3c', q.random()), 'a0a058', q.uniform(-.1, .12))
    for i in range(N(6, 2)): a = q.uniform(0, 6.28); r = q.uniform(0, .2); t = V(cos(a) * (r + .12), q.uniform(1.45, 1.95), sin(a) * (r + .12)); b.cyl((cos(a) * r, 0, sin(a) * r), t, .010, .007, 5, 'plain', '7a8a4a', caps=False); d = norm(t - V(cos(a) * r, 0, sin(a) * r)); b.cyl(t - d * .30, t - d * .08, .030, .028, 8, 'fabric', '5a3820'); b.cyl(t - d * .02, t + d * .10, .005, .002, 4, 'plain', 'a08a50')
    flipcheck(b, 0, 0); b.meta = dict(ND); b.done('cattail' + LO)
def nettle():
    q = random.Random(6); b = B()
    for i in range(N(9, 4)):
        a = i * 2.4; r = .10 + .045 * i; h = q.uniform(.7, 1.15); o = V(cos(a) * r, -.04, sin(a) * r); t = o + V(q.uniform(-.1, .1), h, q.uniform(-.1, .1)); b.cyl(o, t, .010, .005, 4, 'plain', '6a7a40', caps=False)
        for j in range(N(5, 3)):
            k = .22 + N(.17, .3) * j; p = o + (t - o) * k; f = a + j * 1.57
            for g in (0, pi): d = V(cos(f + g), .28 - .4 * (1 - k), sin(f + g)); feather(b, p, d, V(0, 1, 0), .23 * (1.15 - k * .6), .105 * (1.15 - k * .6), mix('2f5a26', '4f7a30', q.random()), '6a9038', .30)
    flipcheck(b, 0, 0); b.meta = dict(ND); b.done('weed3' + LO)
def lobed(b, q, o, a, L, w, col, up=.5):
    """Большой лист на черешке: сердцевидный, с жилкой и загнутым краем"""
    d = V(cos(a), 0, sin(a)); s = V(-d[2], 0, d[0]); base = o + d * L * .35 + V(0, L * up, 0); stem(b, [o, o + d * L * .15 + V(0, L * up * .7, 0), base], .016, .010, '7a8a50', 4); n = N(7, 3); P, K = [], []
    for i in range(n + 1):
        t = i / n; c = base + d * L * .75 * t + V(0, -L * .42 * t * t + L * .05 * sin(t * 3), 0); ww = w * sin(pi * min(1, .22 + t * .78)) ** .7
        for j in (-1, -.5, 0, .5, 1): P.append(c + s * ww * j + V(0, (.10 * abs(j) - .05 * j * j) * w - .02 * w * sin(i * 2.2 + j * 5), 0) - d * ww * .35 * (abs(j) ** 2) * (1 - t)); K.append(mix(col, 'a8b878', .55 if j == 0 else .08 * q.random()))
    F = [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(n) for j in range(4)]
    for g in (1,):      # одна сторона: материал листвы и так двусторонний, вторая рябила бы клетками
        i0 = len(b.p); b.add(P, [V(0, g, 0) + d * .15] * len(P), [(0, 0)] * len(P), F, 'plain', 'ffffff'); wd = len(b.c[i0]); b.c[i0:] = [list(np.asarray(k)[:3] * (1 if g > 0 else .78)) + [1.] * (wd - 3) for k in K]
def hogweed():
    q = random.Random(7); b = B(); H = 2.5; b.cyl((0, -.1, 0), (.05, H * .8, .02), .045, .026, 9, 'plain', '8a9a5c', caps=False)
    for i in range(5): lobed(b, q, V(0, .15 + .28 * i, 0), i * 2.4, 1.05 - .12 * i, .34 - .03 * i, '557a34', .32)
    umbel(b, q, (.05, H * .82, .02), .42, 'f6f4ea', N(44, 9))
    for i in range(3): a = i * 2.1 + .5; e = V(cos(a) * .55, H * .74 + .1 * i, sin(a) * .55); b.cyl((.03, H * .5, 0), e, .018, .010, 5, 'plain', '8a9a5c', caps=False); umbel(b, q, e, .24, 'f2f0e2', N(20, 5))
    flipcheck(b, 0, 0); b.meta = dict(ND); b.done('weed4' + LO)
def burdock():
    q = random.Random(8); b = B(); [lobed(b, q, V(0, .0, 0), i * .785 + q.uniform(-.2, .2), q.uniform(.62, .9), .27, ('4e7434', '587c3a')[i % 2], q.uniform(.25, .5)) for i in range(8)]; b.cyl((0, 0, 0), (.04, 1.05, 0), .018, .009, 6, 'plain', '7a6a50', caps=False)
    for i in range(N(9, 0)): a = i * 2.4; p = V(cos(a) * .14 + .03, .72 + .04 * i, sin(a) * .14); b.cyl((.02, p[1] - .10, 0), p, .006, .004, 3, 'plain', '7a6a50', caps=False); orb(b, p, .034, '7a8a4a', 6, 'plain'); b.cyl(p + V(0, .02, 0), p + V(0, .062, 0), .014, .024, 6, 'plain', 'b04a90')
    flipcheck(b, 0, 0); b.meta = dict(ND); b.done('weed5' + LO)
def dandelion():
    q = random.Random(9); b = B()
    for i in range(8):
        a = i * 2.4; r = .16 * math.sqrt(i) + .03; o = V(cos(a) * r, 0, sin(a) * r)
        for j in range(N(5, 2)): f = j * N(1.257, 3.1) + i; feather(b, o, V(cos(f), .32, sin(f)), V(0, 1, 0), q.uniform(.12, .18), .045, '4f7a2c', '6f9438', .35, False)
        h = q.uniform(.16, .30); t = o + V(q.uniform(-.03, .03), h, q.uniform(-.03, .03)); b.cyl(o, t, .004, .004, 3, 'plain', '9ab060', caps=False)
        if i % 4 == 3: orb(b, t, .042, 'f0f0ea', 7, 'plain')
        else: b.cyl(t - V(0, .012, 0), t + V(0, .006, 0), .012, .036, 8, 'plain', 'e8b818'); orb(b, t + V(0, .006, 0), .030, 'f8d028', 7, 'plain', (1, .4, 1))
    b.p[:] = [V(*p) * 1.7 for p in b.p]; flipcheck(b, 0, 0); b.meta = dict(ND); b.done('bloom4' + LO)
def clover():
    q = random.Random(10); b = B()
    for i in range(N(34, 10)):
        a = i * 2.4; r = .095 * math.sqrt(i); h = q.uniform(.06, .13); c = V(cos(a) * r, h, sin(a) * r)
        for j in range(3): f = j * 2.094 + a; d = V(cos(f), .15, sin(f)); s = V(-d[2], 0, d[0]); b.add([c, c + (d * .05 + s * .028) * N(1, 2), c + d * .072 * N(1, 2), c + (d * .05 - s * .028) * N(1, 2)], [(0, 1, 0)] * 4, [(0, 0)] * 4, [(0, 1, 2, 3)], 'plain', list(mix('3f7030', '6a9a48', q.random())))
    for i in range(9): a = i * 2.4 + 1; r = .17 * math.sqrt(i); h = q.uniform(.17, .25); b.cyl((cos(a) * r, 0, sin(a) * r), (cos(a) * r, h, sin(a) * r), .004, .003, 3, 'plain', '7a9a50', caps=False); orb(b, (cos(a) * r, h + .015, sin(a) * r), .032, ('d878a8', 'e8a8c4', 'f0e4ea')[i % 3], 7, 'plain')
    b.p[:] = [V(*p) * 1.7 for p in b.p]; flipcheck(b, 0, 0); b.meta = dict(ND); b.done('bloom5' + LO)
def agaric():
    q = random.Random(11); b = B()
    for x, z, h, r in ((0, 0, .26, .15), (.21, .10, .17, .105), (-.14, .17, .12, .06)):
        b.lathe_at((x, .02, z), r * .36, 'e8e2d0', 'plain'); b.cyl((x, 0, z), (x + .01, h, z), r * .22, r * .15, 9, 'plain', 'f0ece0', caps=False); b.cyl((x, h * .72, z), (x, h * .64, z), r * .17, r * .36, 10, 'plain', 'f4f0e4', caps=False)
        with b.at(x + .01, h, z): b.lathe([(r * .15, 0), (r * .98, -.012), (r, .004), (r * .92, r * .30), (r * .66, r * .54), (r * .32, r * .66), (0, r * .69)], 'paint', 'c42a1a', N(18, 10))
        for i in range(N(17, 9)): a = i * 2.4; k = math.sqrt((i + .4) / N(17, 9)) * .93; orb(b, (x + .01 + cos(a) * r * k, h + r * .69 * math.sqrt(max(0, 1 - k * k * .93)), z + sin(a) * r * k), r * q.uniform(.06, .11), 'f8f4e8', 5, 'plain', (1, .5, 1))
    b.meta = dict(ND); b.done('mushroom2' + LO)
def sapling(name, h, seed, cell):
    """Деревце по пояс и выше: прямой ствол, веточки лесенкой, на каждой по две кисти листьев"""
    q = random.Random(seed); b = B(); t = V(q.uniform(-.1, .1), h * .96, q.uniform(-.1, .1)); b.cyl((0, -.1, 0), t, .034, .010, 7, 'bark', '8a7866', False, 3)
    for i in range(N(11, 5)): k = .30 + .66 * i / N(10, 4); a = i * 2.4 + q.uniform(-.3, .3); o = t * k; l = h * .27 * (1.15 - k * .75); e = o + V(cos(a) * l, l * .55, sin(a) * l); b.cyl(o, e, .013, .004, 4, 'bark', '8a7866', False); [tuft(b, o + (e - o) * w, norm(V(cos(a), .8, sin(a))), l * q.uniform(.62, .8) * N(1, 1.3), q, cell, .68 + .3 * k) for w in N((.55, 1.0), (.9,))]
    b.meta = dict(ND); b.done(name + LO)
if __name__ == '__main__':
    import props                                         # lathe_at живёт там
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; kit.OUT.clear();
    for LO in ('', '_lo'): shrub('bush1', .8, 1.05, 1, 2, 26, nuts); shrub('bush2', 1.2, 1.6, 2, 2, 36, elder); fern(); cattail(); nettle(); hogweed(); burdock(); dandelion(); clover(); agaric(); sapling('sapling1', 2.7, 12, 1); sapling('sapling2', 2.2, 13, 2)
    print({a: sum(len(f) - 2 for f in b.f) for a, b in kit.OUT}); bake_and_save(sys.argv[sys.argv.index('--') + 1], True, own=True)
