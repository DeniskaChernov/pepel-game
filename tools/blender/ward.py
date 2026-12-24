# Шестой набор: указатели районов, трофейная броня главарей, зима (ёлка, снеговик, лунка, лыжи, рыбалка).
# blender -b -P tools/blender/ward.py -- C:/zombi-game/game/3d/kit6
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, random
import kit
from kit import *
import town as T
from props import pine
from world import post, beam
from beasts import limb, eye
R = random.Random(61); WOOD, OAK, DARK, STEEL, IRON = T.WOOD, T.OAK, T.DARK, T.STEEL, T.IRON
sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians

def ball(b, p, r, layer='paint', col='ffffff', seg=14, ky=1, n=7):
    with b.at(*p): b.lathe([(r * sin(pi * i / n), -r * ky * cos(pi * i / n)) for i in range(n + 1)], layer, col, seg)
def shell(b, r, y0, y1, a0, a1, prof, layer, col, n=14, m=5):
    """Гнутая пластина: сектор a0..a1 (0 — вперёд), prof(t) — радиус по высоте. Две стороны."""
    P, N, F = [], [], []
    for j in range(m + 1):
        t = j / m
        for i in range(n + 1): a = a0 + (a1 - a0) * i / n; q = prof(t) * r; P.append((sin(a) * q, y0 + (y1 - y0) * t, cos(a) * q * .82)); N.append((sin(a), .15, cos(a)))
    W = n + 1; F = [(j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i) for j in range(m) for i in range(n)]; uv = [(p[0] * 2, p[1] * 2) for p in P]
    b.add(P, N, uv, F, layer, col); b.add(P, -np.array(N), uv, [f[::-1] for f in F], layer, col)

# ================= УКАЗАТЕЛИ РАЙОНОВ: резной столб, щит на цепях, фонарь =================
def emblem(b, k, z, s):
    """Рельефный знак на щите. s=1 — лицо, -1 — оборот"""
    G, BR, IV = 'e0b050', 'b8743a', 'efe4c8'; Z = z * s
    def cyl(p, q, r, r1=None, col=G, seg=10, layer='paint'): b.cyl((p[0] * s, p[1], Z + p[2] * s), (q[0] * s, q[1], Z + q[2] * s), r, r1, seg, layer, col)
    def bx(x0, y0, x1, y1, d=.05, col=G, layer='paint'): b.box((min(x0 * s, x1 * s), y0, min(Z - .01 * s, Z + d * s)), (max(x0 * s, x1 * s), y1, max(Z - .01 * s, Z + d * s)), layer, col, .012, bottom=True)
    if k == 'craft':
        cyl((0, 0, 0), (0, 0, .05), .2, col=STEEL, seg=22); cyl((0, 0, .05), (0, 0, .055), .09, col=DARK, seg=16)
        for i in range(10): a = i * pi / 5; cyl((.17 * cos(a), .17 * sin(a), .025), (.27 * cos(a), .27 * sin(a), .025), .036, .028, STEEL, 8)
        cyl((-.24, -.26, .07), (.17, .17, .07), .022, col=WOOD, layer='planks'); cyl((.06, .28, .07), (.28, .06, .07), .06, col=G, seg=12)
    if k == 'farm':
        for t in (-.42, 0, .42):
            tip = (sin(t) * .62, .32 * cos(t * .8), .03); cyl((0, -.3, .03), tip, .013, .009, 'c89a3a')
            for i in range(5):
                f = .5 + i * .125; x, y = tip[0] * f, -.3 + (tip[1] + .3) * f
                for sg in (1, -1): cyl((x, y, .035), (x + sg * .05 + sin(t) * .03, y + .075, .05), .024, .006, G, 7)
        bx(-.1, -.2, .1, -.14, .06, 'a8442e')
    if k == 'trade':
        cyl((0, -.3, .03), (0, .3, .03), .02); cyl((-.13, -.3, .03), (.13, -.3, .03), .024); cyl((-.28, .22, .03), (.28, .22, .03), .016); ball(b, (0, .33, Z + .03 * s), .035, 'paint', G)
        for sg in (1, -1):
            [cyl((sg * .27, .22, .03), (sg * .27 + dx, -.04, .03), .005, col=DARK, seg=4) for dx in (-.1, .1)]; cyl((sg * .27, -.09, .04), (sg * .27, -.04, .04), .05, .12, G, 14); cyl((sg * .27, -.04, .04), (sg * .27, -.02, .04), .1, .07, 'f0d080', 14)
    if k == 'guard':
        P = [(-.24, .24), (.24, .24), (.24, 0), (.14, -.2), (0, -.32), (-.14, -.2), (-.24, 0)]; d = .055; n = len(P); O = P if s > 0 else [(-x, y) for x, y in P]; V = [(x, y, Z + d * s) for x, y in O]; W_ = [(x, y, Z) for x, y in O]; f = tuple(range(n))
        b.add(V, [(0, 0, s)] * n, [(p[0], p[1]) for p in V], [f[::-1]], 'paint', '7a2f28')
        for i in range(n): j = (i + 1) % n; q = [V[i], V[j], W_[j], W_[i]]; nn = norm(np.cross(np.subtract(V[j], V[i]), (0, 0, s))); b.add(q, [nn] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2, 3)], 'paint', STEEL); b.add(q, [-nn] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(3, 2, 1, 0)], 'paint', STEEL)
        cyl((0, -.22, .07), (0, .1, .07), .022, .022, STEEL, 6); cyl((0, .1, .07), (0, .2, .07), .018, col='5a3a24'); cyl((-.08, .1, .07), (.08, .1, .07), .016); ball(b, (0, .215, Z + .07 * s), .026, 'paint', G)
    if k == 'home':
        bx(-.18, -.24, .18, .06, .06, IV, 'plaster'); [cyl((sg * .27, .02, .04), (0, .3, .04), .028, col='a8442e') for sg in (1, -1)]; bx(-.05, -.24, .05, -.06, .075, OAK, 'planks'); bx(.12, .16, .19, .3, .05, 'a0503c')
        for sg in (1, -1): cyl((sg * .115, -.04, .055), (sg * .115, -.04, .068), .042, col='ffc870', seg=10, layer=LAMP)
        [bx(-.02 - .045 * (3 - i), .06 + i * .045, .02 + .045 * (3 - i), .11 + i * .045, .045, IV, 'plaster') for i in range(4)]
    if k == 'sci':
        for sg in (1, -1): b.box((min(sg * .01, sg * .27), -.2, min(Z, Z + .035 * s)), (max(sg * .01, sg * .27), .1, max(Z, Z + .035 * s)), 'fabric', IV, .012, bottom=True); [bx(sg * .06, y, sg * .22, y + .012, .042, '6a6258') for y in (-.13, -.07, -.01, .05)]
        cyl((0, -.21, .03), (0, .11, .03), .02, col='7a2f28'); cyl((0, .14, .04), (0, .26, .04), .075, .022, '6fc0b8', 14); cyl((0, .26, .04), (0, .33, .04), .02, .026, 'd8ecec', 12); cyl((0, .12, .04), (0, .14, .04), .06, .075, '6fc0b8', 14)
COL = dict(craft='3f5866', farm='56703a', trade='7a5a2c', guard='4a4f3a', home='5a6f86', sci='4a4672')
def wards():
    for k, c in COL.items():
        b = B(); b.lathe([(.52, 0), (.5, .1), (.4, .16), (.36, .3), (.24, .36), (.16, .36)], 'concrete', '9a948a', 18); q = random.Random(3)
        for i in range(9): a = i * .7; b.cyl((cos(a) * .42, 0, sin(a) * .42), (cos(a) * .4, .1 + q.random() * .08, sin(a) * .4), .1, .07, 7, 'concrete', q.choice(['b0a898', '948c80', 'a49c90']))
        b.cyl((0, .3, 0), (0, 3.35, 0), .13, .105, 14, 'bark', 'a4825e'); [b.lathe_ring(y, r) for y, r in ()]
        for y, r in ((.55, .165), (1.1, .15), (3.0, .142)):
            with b.at(0, y, 0): b.lathe([(.11, -.05), (r, -.03), (r, .03), (.11, .05)], 'rust', '5a4a3c', 14)
        for i in range(8): a = i * pi / 4; b.cyl((cos(a) * .125, 1.2, sin(a) * .125), (cos(a + .9) * .12, 1.62, sin(a + .9) * .12), .018, .018, 6, 'planks', c)
        with b.at(0, 3.35, 0): b.lathe([(.3, -.02), (.28, .02), (.16, .16), (.05, .34), (.02, .42), (0, .43)], 'shingle', '7a4a38', 12); b.lathe([(0, -.02), (.3, -.02)], 'planks', OAK, 12)
        b.tube([(-.75, 2.82, 0), (0, 2.82, 0), (1.32, 2.82, 0)], .035, 9, 'rust', '4a4642'); b.tube([(0, 2.35, 0), (.18, 2.62, 0), (.55, 2.8, 0)], .022, 8, 'rust', '4a4642'); b.tube([(1.32, 2.82, 0), (1.42, 2.88, 0), (1.4, 2.97, 0), (1.31, 2.95, 0)], .02, 7, 'rust', '4a4642')
        for x in (.42, 1.08):                                 # цепи
            for j in range(4): b.tube([(x + .018 * cos(a) * (j % 2), 2.79 - j * .06 + .036 * sin(a), .018 * cos(a) * (1 - j % 2)) for a in np.linspace(0, 6.283, 7)], .007, 4, 'rust', '7a746c')
        with b.at(.75, 1.98, 0):                              # щит: доски в железном ободе
            b.cyl((0, 0, -.05), (0, 0, .05), .52, seg=30, layer='planks', col=c); b.tube([(.52 * cos(a), .52 * sin(a), 0) for a in np.linspace(0, 6.283, 31)], .036, 8, 'rust', '6a5a48'); [b.tube([(.43 * cos(a), .43 * sin(a), s * .055) for a in np.linspace(0, 6.283, 25)], .01, 5, 'paint', 'e0b050') for s in (1, -1)]
            [b.cyl((x, .4, 0), (x, .56, 0), .018, seg=6, layer='rust', col='6a5a48') for x in (-.33, .33)]; [emblem(b, k, .055, s) for s in (1, -1)]
        b.cyl((-.62, 2.82, 0), (-.62, 2.66, 0), .008, seg=5, col='3a3632')     # фонарь
        with b.at(-.62, 2.3, 0): b.lathe([(.03, .4), (.13, .3), (.15, .28), (.02, .28)], 'rust', '3a3632', 10); b.lathe([(.085, .03), (.115, .27)], LAMP, 'ffc878', 10); b.lathe([(.04, 0), (.12, .0), (.12, .035), (.02, .035)], 'rust', '3a3632', 10); [b.cyl((.1 * cos(a), .02, .1 * sin(a)), (.13 * cos(a), .29, .13 * sin(a)), .008, seg=4, layer='rust', col='3a3632') for a in np.linspace(0, 6.283, 7)[:-1]]
        b.meta = dict(r=.5, light=[-.62, 2.4, 0]); b.done('ward_' + k)

# ================= ТРОФЕИ: сырьё (tr_*) и броня на теле (z_*) =================
def cord(b, w=.12, h=.24, col='2a2420', y=0): b.tube([(w * sin(a) * (1 - .35 * cos(a)), y + h / 2 - h / 2 * cos(a), .0) for a in np.linspace(0, 6.283, 22)], .007, 5, 'fabric', col)
def heart(b, k=1.):
    q = random.Random(9); H = [(0, -.1), (.05, -.085), (.095, -.02), (.1, .04), (.065, .085), (.02, .1), (0, .1)]; b.lathe([(r * k, y * k) for r, y in H], 'fabric', '7a3a4a', 16)
    for i in range(9): a = q.uniform(0, 6.28); e = q.uniform(-.7, .9); d = np.array([cos(a) * cos(e), sin(e), sin(a) * cos(e)]); ball(b, d * .092 * k, .018 * k, LAMP, 'b8e060', 8)
    for i in range(6): a = i * 1.05 + .2; b.tube([(.085 * k * cos(a), -.04 * k, .085 * k * sin(a)), (.1 * k * cos(a + .3), .03 * k, .1 * k * sin(a + .3)), (.05 * k * cos(a + .7), .1 * k, .05 * k * sin(a + .7))], .008 * k, 5, 'bark', '9a7a6a')
def trophies():
    b = B(); cord(b, .13, .3, 'c23a2c', .1); b.cyl((-.03, .07, -.03), (-.03, .07, .03), .055, seg=18, layer='rust', col='e4e6e6'); b.box((-.03, .085, -.025), (.12, .125, .025), 'rust', 'dcdede', .008, bottom=True); b.box((.02, .118, -.012), (.05, .13, .012), 'plain', '1a1a1a', .002, bottom=True); ball(b, (-.03, .07, 0), .02, 'planks', 'c89a60'); b.done('tr_coach')
    b = B(); b.tube([(0, .34, 0), (0, .24, 0), (.02, .2, 0), (.075, .15, 0), (.085, .08, 0), (.03, .02, 0), (-.05, .02, 0), (-.095, .07, 0), (-.1, .13, 0)], .024, 10, 'paint', 'd8a02a'); b.cyl((-.1, .13, 0), (-.095, .19, 0), .024, .004, 10, 'paint', 'e8e0d0'); b.cyl((0, .3, -.045), (0, .3, .045), .06, seg=16, layer='rust', col='6a6e70'); b.tube([(.045 * cos(a), .39 + .05 * sin(a), 0) for a in np.linspace(0, 6.283, 14)], .012, 7, 'rust', '8a8e90'); b.done('tr_crane')
    b = B(); b.tube([(.13 * cos(a), .06, .13 * sin(a)) for a in np.linspace(0, 6.283, 25)], .017, 9, 'paint', 'c0382a'); [b.cyl((0, .06, 0), (.13 * cos(a), .06, .13 * sin(a)), .013, .011, 8, 'paint', 'a83024') for a in (0, 1.57, 3.14, 4.71)]; b.lathe([(0, .02), (.035, .02), (.04, .05), (.03, .09), (0, .095)], 'rust', '8a8e90', 14); b.cyl((0, 0, 0), (0, .03, 0), .018, seg=10, layer='rust', col='b87a40'); b.done('tr_forge')
    b = B(); cord(b, .1, .28, '6a6e70', .06); [b.box((x, .0, z), (x + .07, .11, z + .008), 'rust', 'c8ccd0', .004, bottom=True) for x, z in ((-.05, 0), (-.015, .012))]; P = []
    for i in range(10): a = i * pi / 5 + pi / 2; r = .03 if i % 2 == 0 else .013; P.append((.02 + r * cos(a), .055 + r * sin(a), .023))
    b.add(P + [(.02, .055, .03)], [(0, 0, 1)] * 11, [(0, 0)] * 11, [(i, (i + 1) % 10, 10) for i in range(10)], 'paint', 'c0302a'); b.done('tr_major')
    b = B(); b.at(0, .12, 0); heart(b, 1.15); b.M = np.eye(4); b.done('tr_zero')
    O = lambda n, b: (b.meta.update(noground=1), b.done('z_' + n))
    # каска крановщика: битая, с наваренным забралом и фонарём
    b = B(); b.lathe([(.134, .01), (.14, .06), (.126, .115), (.085, .16), (.03, .178), (0, .18)], 'paint', 'e0a828', 22); b.lathe([(.165, .012), (.15, .02), (.134, .032)], 'paint', 'e0a828', 22); b.lathe([(.134, .01), (.165, .012)], 'paint', 'c08a1c', 22); [b.box((x - .012, .05, -.12), (x + .012, .185 - abs(x) * .3, .12), 'paint', 'c88f20', .01, bottom=True) for x in (-.05, 0, .05)]
    shell(b, .172, -.1, .035, -1., 1., lambda t: 1, 'rust', '6f767a', 12, 3); [b.box((x, -.052, .137), (x + .052, -.036, .152), 'plain', '14181a', .002, bottom=True) for x in (-.075, .02)]; [b.cyl((s * .128, .025, .09), (s * .15, .025, .1), .018, seg=10, layer='rust', col='b0b4b6') for s in (1, -1)]; b.cyl((0, .085, .12), (0, .085, .165), .034, .042, 14, 'rust', '3a3f43'); b.cyl((0, .085, .165), (0, .085, .168), .036, seg=14, layer=LAMP, col='fff0c0'); O('thelm', b)
    # ранец литейщика: два баллона, медные трубки, манометр, рёбра охлаждения
    b = B(); b.box((-.17, -.2, -.17), (.17, .24, -.125), 'fabric', '3a2f28', .03, .1, bottom=True)
    for sg in (1, -1):
        with b.at(sg * .105, -.24, -.26): b.lathe([(0, 0), (.06, .005), (.092, .04), (.095, .08), (.095, .42), (.07, .49), (.03, .52), (.03, .555), (0, .555)], 'paint', '8a3a28', 16); [b.lathe([(.096, y), (.104, y + .008), (.104, y + .022), (.096, y + .03)], 'rust', '4a4642', 16) for y in (.08, .2, .32)]; b.cyl((0, .55, 0), (0, .58, 0), .03, seg=10, layer='rust', col='c89a50')
        b.tube([(sg * .105, .34, -.26), (sg * .16, .4, -.2), (sg * .19, .3, -.06), (sg * .17, .12, .1)], .015, 8, 'paint', 'c87a40'); b.box((sg * .12 - .025, -.16, .1), (sg * .12 + .025, .2, .15), 'fabric', '2f2620', .012, .1, bottom=True)
    b.box((-.05, .06, -.37), (.05, .2, -.32), 'rust', '5a5450', .015, bottom=True); b.cyl((0, .14, -.37), (0, .14, -.39), .04, seg=16, layer='paint', col='efe8d8'); b.box((-.003, .14, -.394), (.003, .17, -.391), 'paint', 'c0302a', .001, bottom=True); b.box((-.04, .07, -.374), (.04, .085, -.371), LAMP, 'ff8030', .001, bottom=True); O('ttank', b)
    # панцирь Гордеева: пластины внахлёст, наплечники, ворот, подсумки
    b = B(); ol, dk, st = '4a5238', '2c3024', '7a8288'
    shell(b, .235, -.24, .2, -1.25, 1.25, lambda t: .92 + .12 * sin(t * 2.6), 'fabric', ol, 16, 6); shell(b, .235, -.24, .22, pi - 1.25, pi + 1.25, lambda t: .92 + .12 * sin(t * 2.4), 'fabric', ol, 16, 6)
    for i, (y0, y1) in enumerate(((.02, .19), (-.1, .04), (-.21, -.08))): shell(b, .25 + i * .004, y0, y1, -.72, .72, lambda t: 1 - .05 * t, 'rust', st, 12, 2); [b.cyl((sin(a) * .25, (y0 + y1) / 2, cos(a) * .206), (sin(a) * .258, (y0 + y1) / 2, cos(a) * .213), .009, seg=7, layer='rust', col='c8ccd0') for a in (-.62, .62)]
    for sg in (1, -1):
        with b.at(sg * .2, .165, 0, 0, 1, 0, -sg * 22): b.lathe([(0, .09), (.05, .083), (.092, .05), (.108, .0), (.108, -.03)], 'rust', st, 16); b.lathe([(.111, -.03), (.114, -.012), (.109, 0)], 'paint', 'a8342a', 16); b.lathe([(.104, -.03), (.09, .04), (0, .08)][::-1], 'plain', '1a1c18', 16)
        b.box((sg * .13 - .035, .13, -.15), (sg * .13 + .035, .22, .15), 'fabric', dk, .025, .1, bottom=True)
    shell(b, .15, .17, .27, .5, 2 * pi - .5, lambda t: 1 - .1 * t, 'fabric', dk, 18, 2); [b.box((x, -.23, .2), (x + .085, -.1, .255), 'fabric', dk, .02, .1, bottom=True) for x in (-.15, -.043, .064)]; b.box((-.05, .1, .213), (.05, .125, .225), 'fabric', 'e0d8c4', .003, bottom=True); O('tvest', b)
    b = B(); b.tube([(-.1, .2, .06), (-.075, .08, .15), (0, .0, .19), (.075, .08, .15), (.1, .2, .06)], .007, 6, 'rust', '8a8e90')     # сердце ноля на цепи
    with b.at(0, -.035, .205): heart(b, .62)
    O('tvest_heart', b)
    # кроссовки физрука: одна штука, носком к +Z, подошва на y=0
    b = B(); limb(b, [(.035, -.095, .012, .014), (.045, -.085, .04, .04), (.052, -.03, .044, .05), (.05, .05, .046, .044), (.04, .12, .046, .034), (.035, .17, .034, .024), (.03, .19, .006, .008)], 'c8382c', None, 'fabric', 14); b.lathe([(.043, .05), (.05, .1), (.048, .115), (.04, .115)], 'fabric', 'b02e24', 14); b.M = np.eye(4)
    P = [(.047 * (1 - max(0, abs(t) - .75) * 2.6), t) for t in np.linspace(-1, 1, 15)]; [b.box((-w, 0, .045 + t * .15 - .012), (w, .024, .045 + t * .15 + .012), 'plain', 'f0ece0', .006, bottom=True) for w, t in P]
    [b.box((sg * .046 - .002, .03, z), (sg * .046 + .002, .075, z + .012), 'paint', 'f4f0e4', .001, bottom=True) for sg in (1, -1) for z in (.0, .03, .06)]; [b.cyl((-.022, .098 - i * .008, .035 + i * .022), (.022, .098 - i * .008, .035 + i * .022), .004, seg=5, col='f4f0e4') for i in range(4)]; O('tshoe', b)

# ================= ЗИМА =================
def winter():
    b = pine_b(5.4, 12); q = random.Random(4); h = 5.4
    def rad_(y): t = (y / h - .16) / .84; return h * .27 * (1 - t) ** .85 * .86 + .16
    yy = lambda y, r: y - r * .3                                # ветви клонятся
    for i in range(62):
        y = 1.0 + (h * .94 - 1.0) * (i / 61) ** .85; a = i * 2.39996; r = rad_(y) * q.uniform(.72, .95); p = (cos(a) * r, yy(y, r), sin(a) * r); k = i % 4
        if k == 0: ball(b, p, .055, LAMP, ('ffd070', 'ff9a60', 'a8e0ff')[i // 4 % 3], 8, 1, 5)
        else: ball(b, p, .085, 'paint', ('c8342a', 'e0b040', '3f6a94', 'd8d4c8')[i % 5 % 4], 12, 1, 6); b.cyl((p[0], p[1] + .08, p[2]), (p[0], p[1] + .11, p[2]), .018, seg=6, layer='rust', col='c8a850')
    G = [(cos(t) * rad_(y) * .93, yy(y, rad_(y) * .93), sin(t) * rad_(y) * .93) for t, y in ((i * .32, 1.05 + i * .0315) for i in range(118))]; b.tube(G, .012, 4, 'fabric', 'e0b050'); [ball(b, p, .035, LAMP, 'ffe0a0', 6, 1, 4) for p in G[::3]]
    P = []
    for i in range(10): a = i * pi / 5 + pi / 2; r = .3 if i % 2 == 0 else .12; P.append((r * cos(a), h + .08 + r * sin(a), 0))
    for s in (1, -1): b.add(P + [(0, h + .08, .07 * s)], [(0, 0, s)] * 11, [(0, 0)] * 11, [((i, (i + 1) % 10, 10) if s > 0 else ((i + 1) % 10, i, 10)) for i in range(10)], LAMP, 'ffd060')
    for x, z, w, hh, c, rb in ((1.0, .5, .24, .3, 'a8342a', 'e8d8a8'), (.5, 1.15, .3, .22, '3f6a5a', 'e0b050'), (-.7, 1.0, .2, .36, '4a5a86', 'e8e0d0'), (-1.15, .1, .26, .2, 'c89a3a', 'a8342a')): b.box((x - w, 0, z - w * .8), (x + w, hh, z + w * .8), 'paint', c, .025); b.box((x - .035, 0, z - w * .8 - .006), (x + .035, hh + .008, z + w * .8 + .006), 'fabric', rb, .004); b.box((x - w - .006, 0, z - .035), (x + w + .006, hh + .008, z + .035), 'fabric', rb, .004); [b.tube([(x, hh, z), (x + s * .1, hh + .08, z), (x + s * .12, hh + .02, z), (x, hh, z)], .014, 5, 'fabric', rb) for s in (1, -1)]
    b.meta = dict(r=.45, light=[0, 3.2, 1.2]); b.done('yolka')
    b = B(); S = 'eef2f6'                                      # снеговик
    for y, r in ((.4, .48), (1.02, .34), (1.5, .235)): b.M[:3, 3] = (0, y, 0); o = blob(r, y, .94, .05, 2); b.mesh(o, lambda c, n, m: ('plaster', S), angle=80); bpy.data.objects.remove(o); b.M = np.eye(4)
    b.lathe([(.62, 0), (.5, .1), (.36, .13)], 'plaster', S, 22); b.cyl((0, 1.5, .2), (.02, 1.47, .46), .036, .006, 9, 'paint', 'e07a2a'); [ball(b, (s * .085, 1.57, .2), .026, 'plain', '15171a', 8) for s in (1, -1)]; [ball(b, (sin(a) * .13, 1.42 - .035 * cos(a * 2.2), .195 + .01 * cos(a)), .015, 'plain', '15171a', 6) for a in np.linspace(-.7, .7, 5)]; [ball(b, (0, y, .33 - (y - 1.0) ** 2 * .8), .025, 'plain', '15171a', 7) for y in (.9, 1.04, 1.18)]
    with b.at(0, 1.66, -.02, 0, 1, -8, 6): b.lathe([(.2, 0), (.165, .3), (.0, .3)], 'corrug', '8a9498', 18); b.tube([(.2 * cos(a), .0, .2 * sin(a)) for a in np.linspace(0, 6.283, 20)], .012, 6, 'rust', '9aa2a6')
    b.tube([(.215 * cos(a), 1.29 + .015 * sin(3 * a), .215 * sin(a)) for a in np.linspace(0, 6.283, 20)], .055, 8, 'fabric', 'b0402f'); b.box((.06, .92, .27), (.17, 1.28, .34), 'fabric', 'b0402f', .025, .1, bottom=True); [b.box((.06, y, .265), (.17, y + .035, .345), 'fabric', 'e8dcc0', .01, bottom=True) for y in (.96, 1.04)]
    for s in (1, -1): b.tube([(s * .3, 1.1, 0), (s * .55, 1.25, .05), (s * .82, 1.42, .1)], .02, 6, 'bark', '6a5040'); [b.cyl((s * .78, 1.4, .09), (s * (.86 + dx), 1.5 + dy, .12), .011, .005, 5, 'bark', '6a5040') for dx, dy in ((.1, -.04), (.02, .06))]
    b.meta = dict(r=.5); b.done('snowman')
    b = B(); n = 22; q = random.Random(8); rr = [.42 + q.uniform(-.05, .05) for _ in range(n)]     # лунка: кромка, чёрная вода, ящик, удочка
    P = [(cos(i * 2 * pi / n) * rr[i], .012, -sin(i * 2 * pi / n) * rr[i]) for i in range(n)]; b.add(P, [(0, 1, 0)] * n, [(0, 0)] * n, [tuple(range(n))], 'plain', '0c1a22')
    for i in range(n): a = i * 2 * pi / n; r = rr[i] + .06; b.cyl((cos(a) * r, 0, -sin(a) * r), (cos(a) * r * 1.02, .05 + q.random() * .06, -sin(a) * r * 1.02), .085, .05, 7, 'plaster', q.choice(['dce8f0', 'cfe0ea', 'eaf2f6']))
    for i in range(7): a = q.uniform(2.2, 4.4); r = q.uniform(.7, 1.05); s_ = q.uniform(.06, .13); b.cyl((cos(a) * r, 0, sin(a) * r), (cos(a) * r + .03, s_, sin(a) * r), s_, s_ * .55, 5, 'plaster', 'c4dcea')
    b.box((-.24, 0, .82), (.24, .34, 1.2), 'planks', '9a7a54', .015); b.box((-.25, .34, .81), (.25, .4, 1.21), 'fabric', '7a4a3a', .03, .1, bottom=True); [b.box((-.245, y, .812), (.245, y + .02, 1.208), 'rust', '5a5450', .004, bottom=True) for y in (.06, .26)]
    b.tube([(.5, .0, .62), (.36, .3, .42), (.1, .62, .12)], .012, 6, 'planks', 'b89a60'); b.cyl((.1, .62, .12), (0, .02, 0), .003, seg=3, col='e0e8ec'); ball(b, (.0, .05, .0), .03, 'paint', 'd0402c', 9); b.cyl((.58, 0, .3), (.58, .3, .3), .13, .16, 14, 'paint', '5a7a86'); b.tube([(.42, .3, .3), (.46, .44, .3), (.7, .44, .3), (.74, .3, .3)], .008, 5, 'rust', '8a8e90'); b.meta = dict(r=.45, flat=1); b.done('icehole')
    b = B(); b.at(0, .055, 0); fishy(b); b.M = np.eye(4); b.done('fish')
    b = B(); b.lathe([(0, 0), (.09, 0), (.17, .05), (.2, .12), (.19, .125), (.15, .06), (0, .05)], 'paint', '8a4a30', 24); b.cyl((0, .1, 0), (0, .102, 0), .18, seg=24, layer='paint', col='d8b05a')
    with b.at(.02, .11, .01, 35, .75): fishy(b)
    [b.cyl((x, .1, z), (x, .122, z), .024, .02, 10, 'paint', 'e08a3a') for x, z in ((-.1, .06), (-.06, -.09), (.1, .1))]; [b.box((x, .1, z), (x + .05, .112, z + .01), 'paint', '5a8a3a', .002, bottom=True) for x, z in ((-.12, -.03), (.06, -.1), (-.02, .12), (.09, -.04))]; b.done('uha')
    b = B(); b.cyl((0, -.12, 0), (0, .2, 0), .018, .015, 10, 'fabric', '3a2f28'); b.cyl((0, .2, 0), (0, 1.75, -.06), .012, .003, 7, 'planks', 'c8a060'); b.cyl((-.02, .13, .05), (.02, .13, .05), .036, seg=14, layer='rust', col='8a9296'); b.tube([(.02, .13, .05), (.045, .13, .05), (.045, .17, .06)], .006, 5, 'rust', '4a4e50'); [b.tube([(.011 * cos(a), y, .022 + .011 * sin(a) - .035 * y) for a in np.linspace(0, 6.283, 7)], .002, 3, 'rust', 'a0a4a6') for y in (.5, .85, 1.2, 1.5)]; b.cyl((0, 1.75, -.06), (.0, .55, .16), .002, seg=3, col='e8eef0'); ball(b, (0, .53, .165), .022, 'paint', 'd0402c', 8); b.meta = dict(noground=1); b.done('w_rod')
    def ski(b, x=0):
        L = [(z, .012 + (max(0, z - .55) ** 2) * 1.1 + max(0, -z - .8) * .15) for z in np.linspace(-.85, .95, 19)]
        for (z0, y0), (z1, y1) in zip(L[:-1], L[1:]): w = .048 * (1 if z1 < .8 else (1.0 - z1) / .2 + .2); b.patch((x - w, y0, z1 * 0 + z0), (0, y1 - y0, z1 - z0), (2 * w, 0, 0), 'planks', 'c8783a', 1, both=True); b.patch((x - w, y0 - .012, z0), (0, y1 - y0, z1 - z0), (2 * w, 0, 0), 'planks', '8a5a30', 1, both=True); [b.patch((x + s * w, y0 - .012, z0), (0, .012, 0), (0, y1 - y0, z1 - z0), 'planks', 'e0c090', 1, both=True) for s in (1, -1)]
        b.box((x - .05, .012, -.1), (x + .05, .03, .16), 'fabric', '3a2f28', .006, bottom=True); b.tube([(x - .05, .02, .07), (x - .045, .085, .07), (x + .045, .085, .07), (x + .05, .02, .07)], .012, 6, 'fabric', '2a2420')
    b = B(); ski(b); b.meta = dict(noground=1); b.done('z_ski')
    b = B(); [ski(b, x) for x in (-.09, .09)]; [b.cyl((s * .22, .01, -.6), (s * .2, .03, .55), .009, .008, 7, 'planks', 'c8a870') or b.cyl((s * .22, .0, -.5), (s * .22, .02, -.5), .05, seg=12, layer='rust', col='6a6e70') for s in (1, -1)]; b.done('skis')
    b = B(); q = random.Random(5)                              # иней и сосульки на голове мерзляка
    b.lathe([(.126, .03), (.134, .07), (.11, .125), (.06, .155), (0, .162)], 'plaster', 'd8e8f2', 16)
    for i in range(17): a = i * .37 - 3.1 + q.uniform(-.1, .1); r = .128; ln = q.uniform(.05, .15); b.cyl((sin(a) * r, .045, cos(a) * r), (sin(a) * r * 1.05, .045 - ln, cos(a) * r * 1.05), .017, .002, 6, 'paint', 'b8dcf0')
    for i in range(9): a = q.uniform(0, 6.28); e = q.uniform(.5, 1.4); d = np.array([sin(a) * cos(e), sin(e), cos(a) * cos(e)]); b.cyl(d * .11 + (0, .03, 0), d * q.uniform(.2, .29) + (0, .03, 0), .026, .003, 5, 'paint', 'c8e6f6')
    b.meta = dict(noground=1); b.done('z_ice')
def fishy(b):
    limb(b, [(0, -.19, .003, .01), (0, -.15, .012, .022), (.0, -.05, .03, .05), (.0, .05, .034, .056), (0, .13, .024, .04), (0, .18, .008, .012)], '7a929a', 'e4e8e2', 'paint', 14)
    for s in (1, -1): b.add([(0, 0, -.17), (0, .06 * s, -.27), (0, .012 * s, -.235)], [(1, 0, 0)] * 3, [(0, 0)] * 3, [(0, 1, 2)], 'paint', '5a7078'); b.add([(0, 0, -.17), (0, .06 * s, -.27), (0, .012 * s, -.235)], [(-1, 0, 0)] * 3, [(0, 0)] * 3, [(2, 1, 0)], 'paint', '5a7078')
    for sg in (1, -1): b.add([(0, .045, .04), (0, .085, -.02), (0, .045, -.06)], [(sg, 0, 0)] * 3, [(0, 0)] * 3, [(0, 1, 2) if sg > 0 else (2, 1, 0)], 'paint', '5a7078')
    eye(b, .017, .012, .14, .005)
def pine_b(h, seed):
    """Та же ель, но деталь ещё не закрыта: на неё вешают игрушки."""
    pine('_', h, seed); b = kit.OUT.pop()[1]; b.meta = {}; return b
if __name__ == '__main__': [f() for f in (wards, trophies, winter)]; bake_and_save(sys.argv[sys.argv.index('--') + 1])
