# Набор kit30: приметы мертвецов (грибница, знак в груди, шина на поясе, капельница) и вещи людей (фартук, шаль, платок, ушанка, баян).
# Координаты как в wear.py: поза покоя мужской модели. blender -b -P tools/blender/horde.py -- C:/zombi-game/game/3d/kit30 [fast]
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from wear import part, strap, ring, on, pouch, P0
from buildings import text
sin, cos, pi = math.sin, math.cos, math.pi
def cap(b, p, d, r, col, k=1.):
    """Гриб: ножка по направлению d, шляпка на конце, снизу светлая губка."""
    p, d = np.array(p, float), norm(np.array(d, float)); e = p + d * r * 1.5 * k; b.cyl(p, e, r * .3, r * .24, 7, 'fabric', 'c9bda8', False)
    with b.at(*e, math.degrees(math.atan2(d[0], d[2])), 1, math.degrees(math.acos(max(-1, min(1, d[1]))))): b.lathe([(r * .2, -r * .12), (r * .96, -r * .16)], 'fabric', 'd8c8a8', 12); b.lathe([(r * .96, -r * .16), (r, -r * .05), (r * .82, r * .28), (r * .42, r * .46), (0, r * .52)], 'fabric', col, 12)
def shelf(b, x, y, z, ry, r, col, col2='e0d4b8'):
    """Трутовик: полка полукругом."""
    with b.at(x, y, z, ry):
        n = 9; A = [(-pi / 2 + pi * i / n) for i in range(n + 1)]
        for k, (h, q, c) in enumerate(((0, 1, col2), (.018, .97, col))):
            P = [(0, h, 0)] + [(sin(a) * r * q, h - .012 * (k == 0), cos(a) * r * q * .8) for a in A]; N = [(0, 1 if k else -1, 0)] * len(P); F = [(0, i + 1, i + 2) if k else (0, i + 2, i + 1) for i in range(n)]; b.add(P, N, [(p[0], p[2]) for p in P], F, 'fabric', c)
        for i in range(n): a, c_ = A[i], A[i + 1]; b.add([(sin(a) * r, -.012, cos(a) * r * .8), (sin(c_) * r, -.012, cos(c_) * r * .8), (sin(c_) * r * .97, .018, cos(c_) * r * .776), (sin(a) * r * .97, .018, cos(a) * r * .776)], [(sin(a), .2, cos(a)), (sin(c_), .2, cos(c_))] * 2, [(0, 0), (.1, 0), (.1, .03), (0, .03)], [(0, 1, 2, 3)], 'fabric', 'c8a878')
def blob(b, p, r, layer, col, seg=9):
    with b.at(*p): b.lathe([(0, -r), (r * .7, -r * .7), (r, 0), (r * .7, r * .7), (0, r)], layer, col, seg, True)
def fung(b):
    q = random.Random(4)
    for i in range(6): b.tube([(q.uniform(-.1, .1), 1.05 + i * .06, -.125), (q.uniform(-.16, .16), 1.2 + i * .04, -.135), (q.uniform(-.14, .14), 1.36 + i * .02, -.12)], .007, 5, 'fabric', 'd8d0c0')
    for i in range(11): x = q.uniform(-.15, .15); y = q.uniform(1.12, 1.47); r = q.uniform(.028, .06); cap(b, (x, y, -.115 + abs(x) * .2), (x * 2.4, .5 + q.random() * .5, -1), r, q.choice(['8a4a34', 'a0643c', '6a4a5a', '9a3a2c']), q.uniform(.8, 1.7))
    for x, y, r, a in ((.13, 1.4, .085, 160), (-.14, 1.31, .1, 200), (.1, 1.22, .075, 170), (-.07, 1.13, .09, 185)): shelf(b, x, y, -.1, a, r, 'a86a3a')
    for i in range(7): blob(b, (q.uniform(-.13, .13), q.uniform(1.14, 1.46), -.14), q.uniform(.012, .022), LAMP, 'b8e060')
def crown(b):
    q = random.Random(9)
    for i in range(12): a = i * 2.4; e = q.uniform(.45, 1.35); d = np.array((sin(a) * cos(e), sin(e), cos(a) * cos(e) * .8 - .15)); cap(b, np.array((0, 1.68, .02)) + d * .1, d, q.uniform(.022, .05), q.choice(['c8a060', '8a4a34', 'b0603a']), q.uniform(1.2, 2.6))
    for sg, y, r in ((1, 1.66, .07), (-1, 1.63, .085), (1, 1.6, .05)): shelf(b, sg * .075, y, .0, 90 * sg, r, '9a5a34')
    for i in range(5): a = q.uniform(0, 6.28); blob(b, (sin(a) * .07, 1.77, .02 + cos(a) * .07), .014, LAMP, 'b8e060')
def sign(b):
    a, e = np.array((-.06, 1.1, .42)), np.array((.12, 1.62, -.5)); b.cyl(a, e, .019, seg=9, layer='rust', col='9a9c9c'); d = norm(e - a); c = e - d * .02
    with b.at(*c, math.degrees(math.atan2(-d[0], -d[2])), 1, math.degrees(math.asin(d[1]))): b.cyl((0, 0, -.012), (0, 0, .0), .235, seg=26, layer='rust', col='7a7c7e'); b.cyl((0, 0, 0), (0, 0, .006), .232, seg=26, layer='paint', col='b8322a'); b.cyl((0, 0, .006), (0, 0, .009), .178, seg=24, layer='paint', col='e8e4da'); text(b, '40', 0, -.075, .011, .2, 'paint', '1a1a1c', .003)
    b.cyl(a - d * .0, a + d * .05, .03, .022, 8, 'fabric', '4a0c0a'); b.cyl(np.array((.0, 1.27, .12)), np.array((.0, 1.27, .2)), .05, .03, 9, 'fabric', '3a0a08')
def cone(b):
    with b.at(0, 1.665, .03, 0, 1, -8, 5): b.box((-.185, -.01, -.185), (.185, .02, .185), 'plain', '26282a', .02, bottom=True); P = [(.15, .02), (.118, .16), (.086, .3), (.055, .43), (.035, .5), (0, .505)]; [b.lathe([P[i], P[i + 1]], 'plain', 'e8e4da' if i in (1, 3) else 'd8561e', 18) for i in range(5)]
def bucket(b):
    with b.at(0, 1.6, .04, 20, 1, 7, -6):
        b.lathe([(.148, -.03), (.14, .1), (.122, .235), (0, .238)], 'rust', '8a9090', 20); b.lathe([(.152, -.03), (.156, -.022), (.15, -.012)], 'rust', '6a7070', 20); b.box((-.075, .055, .128), (-.02, .085, .15), 'plain', '08080a', .004, bottom=True); b.box((.02, .05, .128), (.08, .078, .15), 'plain', '08080a', .004, bottom=True)
        b.tube([(sin(a) * .15, -.02 - cos(a) * .11 - .02, cos(a) * .05 + .04) for a in np.linspace(-1.57, 1.57, 9)], .004, 5, 'rust', '5a6060'); [blob(b, (sg * .148, -.015, .03), .013, 'rust', '5a6060') for sg in (1, -1)]
def pot(b):
    with b.at(0, 1.655, .035, -25, 1, -4, 4):
        b.lathe([(.135, -.02), (.138, .06), (.128, .13), (.08, .152), (0, .156)], 'paint', '7a2a24', 20); b.lathe([(.139, -.024), (.144, -.016), (.137, -.006)], 'rust', '26282a', 20); b.box((-.02, .02, .13), (.02, .038, .3), 'plain', '1c1c1e', .008, bottom=True); strap(b, [(-.13, 0, .02), (-.105, -.1, .06), (0, -.15, .08), (.105, -.1, .06), (.13, 0, .02)], (0, 0, .02), .008, .004, 'fabric', '3a2c1e')
def tyre(b):
    with b.at(0, .985, .03, 0, 1, 5, -4):
        n = 24; Q = [(.2, -.06), (.24, -.092), (.3, -.092), (.335, -.06), (.342, 0), (.335, .06), (.3, .092), (.24, .092), (.2, .06), (.2, -.06)]; b.lathe(Q, 'plain', '1b1c1e', n)
        for i in range(n): a = 2 * pi * i / n; [b.box((-.012, y0, -.004), (.012, y1, .008), 'plain', '101112', .002, bottom=True) for y0, y1 in ()]; c = np.array((sin(a) * .34, 0, cos(a) * .34)); t = np.array((cos(a), 0, -sin(a))); b.patch(c - t * .012 + (0, -.06, 0) + norm(c) * .003, t * .02, (t * .02 + (0, .12, 0)), 'plain', '0e0f10', 1, None, True)
        b.lathe([(.262, .0935), (.276, .0935)], 'paint', 'c8c4b8', n)
    strap(b, [(.15, 1.05, .1), (.13, 1.25, .17), (.11, 1.44, .1), (.1, 1.46, .02), (.1, 1.35, -.1), (.12, 1.05, -.1)], (.1, 1.25, .02), .02, .008, 'fabric', '4a4030')
def drip(b):
    p = (.13, 1.0, -.2); b.cyl(p, (.13, 2.02, -.2), .011, seg=8, layer='rust', col='c8cccc'); b.tube([(.13, 2.02, -.2), (.13, 2.06, -.14), (.13, 2.04, -.08)], .008, 6, 'rust', 'c8cccc'); b.tube([(.13, 2.02, -.2), (.13, 2.06, -.27), (.13, 2.04, -.32)], .008, 6, 'rust', 'c8cccc')
    for z, col in ((-.08, 'a8201a'), (-.32, 'd8dcc8')): b.box((.075, 1.8, z - .022), (.185, 2.02, z + .022), 'plain', col, .02, bottom=True); b.box((.095, 1.92, z + .02), (.165, 1.99, z + .025), 'plain', 'f0ece0', .002, bottom=True); b.cyl((.13, 1.74, z), (.13, 1.8, z), .009, .012, 7, 'plain', 'e0e4dc')
    b.tube([(.13, 1.74, -.08), (.2, 1.6, -.1), (.24, 1.45, -.04), (.27, 1.38, .06)], .005, 5, 'plain', 'b8302a'); strap(b, ring(0, 1.22, .03, .19, .15), (0, 1.22, .03), .02, .009, 'fabric', 'd8d4c4', True)
def chain(b):
    def run(P):
        L_ = [np.array(p, float) for p in P]; k = 0
        for a, c in zip(L_[:-1], L_[1:]):
            d = c - a; m = max(1, int(np.linalg.norm(d) / .034))
            for i in range(m): k += 1; o = a + d * (i + .5) / m; u = norm(d) * .022; h = norm(np.cross(d, (0, 0, 1) if k % 2 else (0, 1, 0))) * .011; b.tube([o - u, o - u * .4 + h, o + u * .4 + h, o + u, o + u * .4 - h, o - u * .4 - h, o - u], .0048, 5, 'rust', '7c7672')
    for t in (-.75, .75): P = ring(0, 1.27, .032, .2, .162, 14, t); run([*P, P[0]])
    b.box((-.035, 1.2, .195), (.035, 1.27, .225), 'rust', 'b09040', .008, bottom=True); b.tube([(-.022, 1.27, .21), (-.022, 1.31, .21), (.022, 1.31, .21), (.022, 1.27, .21)], .007, 6, 'rust', 'b0b4b4')
def wire(b):
    q = random.Random(3)
    for y0, t in ((1.12, .16), (1.2, -.2), (1.29, .22), (1.37, -.14)):
        P = ring(0, y0, .032, .196, .158, 26, t); P = [np.array(p) + (q.uniform(-.006, .006), q.uniform(-.01, .01), q.uniform(-.004, .01)) for p in P]; b.tube([*P, P[0]], .0038, 5, 'rust', '6a5a50')
        for p in P[::2]: [b.cyl(p - np.array(d) * .018, p + np.array(d) * .018, .0025, .0008, 4, 'rust', '8a7a70') for d in ((.6, .8, .3), (-.5, .6, .7))]
def buoy(b):
    n = 28; C0 = np.array((0, 1.2, .03))
    with b.at(0, 1.2, .03, 0, 1, 14, 10):
        for i in range(n):
            a0, a1 = 2 * pi * i / n, 2 * pi * (i + 1) / n; b.cyl((sin(a0) * .27, 0, cos(a0) * .25), (sin(a1) * .27, 0, cos(a1) * .25), .062, seg=11, layer='paint', col='d8562a' if (i // 3) % 2 else 'e8e4da', caps=False)
def axehd(b):
    with b.at(.035, 1.77, .06, 20, 1, 0, 28): b.box((-.012, -.05, -.055), (.012, .05, .075), 'rust', '8a8e92', .004, bottom=True); b.box((-.018, .04, -.05), (.018, .1, .03), 'rust', '6a3028', .006, bottom=True); b.cyl((0, .075, -.03), (0, .11, -.46), .014, .017, 9, 'planks', '8a5a30')
    b.cyl((.03, 1.745, .06), (.036, 1.79, .06), .034, .018, 9, 'fabric', '3a0806')
def muzzle(b):
    for y, r in ((1.575, .088), (1.6, .098), (1.628, .1)): b.tube([(sin(a) * r, y, .055 + cos(a) * (r + .028)) for a in np.linspace(-1.35, 1.35, 11)], .0055, 5, 'rust', '6a6e70')
    for a in np.linspace(-.9, .9, 5): b.tube([(sin(a) * .1, 1.628, .055 + cos(a) * .128), (sin(a) * .09, 1.57, .055 + cos(a) * .116), (sin(a) * .04, 1.548, .06 + cos(a) * .07)], .005, 5, 'rust', '6a6e70')
    strap(b, [(-.1, 1.61, .07), (-.098, 1.63, -.01), (0, 1.65, -.07), (.098, 1.63, -.01), (.1, 1.61, .07)], (0, 1.62, .03), .012, .006, 'fabric', '2a2018'); strap(b, [(0, 1.72, .14), (0, 1.79, .07), (0, 1.77, -.04), (0, 1.66, -.075)], (0, 1.65, .03), .01, .006, 'fabric', '2a2018')
def minel(b):
    b.lathe([(0, 0)]) if 0 else None; strap(b, ring(0, 1.725, .035, .108, .122, 20), (0, 1.725, .035), .014, .006, 'fabric', '2a2622', True); b.cyl((0, 1.725, .15), (0, 1.725, .19), .03, .036, 14, 'rust', '4a4e50'); b.cyl((0, 1.725, .19), (0, 1.725, .194), .031, seg=14, layer=LAMP, col='ffe8b0'); b.box((-.03, 1.7, -.115), (.03, 1.75, -.085), 'plain', '1c1e20', .008, bottom=True)
def case(b):
    x, y, z = .52, 1.06, .235
    with b.at(x, y - .06, z, 20): b.box((-.06, -.3, -.2), (.06, 0, .2), 'fabric', '6a4228', .02, bottom=True); [b.box((-.064, -.305, s * .12 - .016), (.064, .004, s * .12 + .016), 'fabric', '3a2416', .006, bottom=True) for s in (1, -1)]; b.tube([(0, 0, -.05), (0, .035, -.04), (0, .035, .04), (0, 0, .05)], .009, 6, 'fabric', '2a1a10'); [b.box((-.066, -.06, s * .12 - .012), (.066, -.035, s * .12 + .012), 'rust', 'c0a860', .003, bottom=True) for s in (1, -1)]
# ---------- люди ----------
def apron_u(col):
    def f(b):
        n = 6
        for i in range(n):
            x0, x1 = -.115 + .23 * i / n, -.115 + .23 * (i + 1) / n; z = lambda x: .196 - x * x * 2.2; b.add([(x0, 1.0, z(x0) + .004), (x1, 1.0, z(x1) + .004), (x1 * .8, 1.4, z(x1) - .012), (x0 * .8, 1.4, z(x0) - .012)], [(x0 * 3, 0, 1), (x1 * 3, 0, 1)] * 2, [(x0, 0), (x1, 0), (x1, .4), (x0, .4)], [(0, 1, 2, 3)], 'fabric', col)
        for sg in (1, -1): strap(b, [(sg * .085, 1.39, .178), (sg * .09, 1.47, .11), (sg * .07, 1.51, .02), (sg * .02, 1.5, -.06)], (0, 1.42, .02), .009, .005, 'fabric', 'd8d0c0')
    return f
def apron_d(col):
    def f(b):
        n = 8
        for i in range(n):
            a0, a1 = -1.05 + 2.1 * i / n, -1.05 + 2.1 * (i + 1) / n; q = lambda a, y, k: (sin(a) * .2 * k, y, .034 + cos(a) * .158 * k); fl = .012 * (-1) ** i
            b.add([q(a0, .74, 1.12 + fl), q(a1, .74, 1.12 - fl), q(a1, 1.03, 1.03), q(a0, 1.03, 1.03)], [(sin(a0), .1, cos(a0)), (sin(a1), .1, cos(a1))] * 2, [(a0 * .2, 0), (a1 * .2, 0), (a1 * .2, .3), (a0 * .2, .3)], [(0, 1, 2, 3)], 'fabric', col); b.add([q(a0, .74, 1.11 + fl), q(a1, .74, 1.11 - fl), q(a1, 1.03, 1.02), q(a0, 1.03, 1.02)], [(-sin(a0), 0, -cos(a0))] * 4, [(0, 0)] * 4, [(3, 2, 1, 0)], 'fabric', col)
        strap(b, ring(0, 1.02, .034, .203, .157), (0, 1.02, .034), .014, .006, 'fabric', 'd8d0c0', True); b.box((-.07, .82, .204), (.07, .92, .214), 'fabric', col, .008, bottom=True)
    return f
def shawl(col, c2):
    def f(b):
        n, m = 22, 6; P, N, U, F, K = [], [], [], [], []
        for j in range(m + 1):
            t = j / m
            for i in range(n + 1):
                a = -2.75 + 5.5 * i / n + pi; back = (1 - cos(a - pi * 0)) / 2; r = .098 + .15 * min(1, t * 1.6) - .02 * max(0, t - .6); y = 1.545 - .05 * t - (.1 + .3 * back) * t ** 1.25; x = sin(a) * r * 1.12; z = .02 + cos(a) * (r * .74 + .02) + .012 * sin(a * 7 + j); P.append((x, y, z)); N.append((sin(a), .55, cos(a))); U.append((i * .06, t * .4)); K.append(c2 if j == m or j == m - 2 else col)
        W = n + 1
        for j in range(m):
            for i in range(n): F.append((j * W + i, (j + 1) * W + i, (j + 1) * W + i + 1, j * W + i + 1))
        CC = np.array([C(k) for k in K]); b.add(P, N, U, F, 'fabric', CC); b.add(np.array(P) * (.99, 1, .99), -np.array(N), U, [f[::-1] for f in F], 'fabric', CC * .7)
        for i in range(0, n + 1): p = np.array(P[m * W + i]); b.cyl(p, p - (0, .045, 0), .0035, .0015, 4, 'fabric', c2)
        blob(b, (0, 1.42, .2), .026, 'fabric', c2)
    return f
def platok(col, c2):
    def f(b):
        n = 14; Q = [(.0, 1.812, .02)]; rows = [(.055, 1.8), (.1, 1.765), (.122, 1.715), (.124, 1.655), (.116, 1.595), (.1, 1.545)]; P, N, U, F = [], [], [], []
        for r, y in rows:
            for i in range(n + 1): a = pi + (-2.2 + 4.4 * i / n) * (1 if y < 1.75 else 1); P.append((sin(a) * r * .93, y, .025 + cos(a) * r * 1.02)); N.append((sin(a), max(.1, (y - 1.66) * 6), cos(a))); U.append((i * .04, y))
        W = n + 1
        for j in range(len(rows) - 1):
            for i in range(n): F.append((j * W + i + 1, j * W + i, (j + 1) * W + i, (j + 1) * W + i + 1))
        b.add(P, N, U, F, 'fabric', col); b.add(np.array(P), -np.array(N), U, [f[::-1] for f in F], 'fabric', c2)
        T = [P[i] for i in range(n + 1)]; k = len(b.p); b.add([(0, 1.815, .03)] + T, [(0, 1, 0)] * (len(T) + 1), [(0, 0)] * (len(T) + 1), [(0, i + 1, i + 2) for i in range(n)], 'fabric', col); b.add([(0, 1.815, .03), P[n], (sin(.5) * .052, 1.8, .078), (-sin(.5) * .052, 1.8, .078), P[0]], [(0, 1, .4)] * 5, [(0, 0)] * 5, [(0, 1, 2), (0, 2, 3), (0, 3, 4)], 'fabric', col)
        for sg in (1, -1): b.tube([P[5 * W + (n if sg > 0 else 0)], (sg * .05, 1.52, .11), (0, 1.505, .135)], .016, 7, 'fabric', col); b.cyl((0, 1.505, .135), (sg * .045, 1.45, .16), .014, .02, 7, 'fabric', c2)
        blob(b, (0, 1.505, .138), .021, 'fabric', c2)
    return f
def ushanka(b):
    b.lathe([(0, 0)]) if 0 else None
    with b.at(0, 1.7, .03): b.lathe([(.122, .02), (.126, .07), (.11, .118), (.05, .142), (0, .145)], 'fabric', '5a5040', 18); b.lathe([(.12, -.0), (.142, .01), (.148, .04), (.134, .066), (.12, .066)], 'fabric', '7a6450', 18)
    b.box((-.075, 1.715, .14), (.075, 1.79, .182), 'fabric', '7a6450', .028, bottom=True)
    for sg in (1, -1): b.box((sg * .1 - .018, 1.575, -.02), (sg * .1 + .026 * sg + .018 * (sg > 0) - .0, 1.72, .075), 'fabric', '7a6450', .022, bottom=True)
    b.cyl((0, 1.755, .183), (0, 1.755, .188), .016, seg=5, layer='paint', col='b8322a')
def satchel_u(b): strap(b, [(-.2, 1.02, .05), (-.15, 1.2, .16), (-.04, 1.35, .185), (.08, 1.46, .12), (.1, 1.48, .03), (.04, 1.4, -.1), (-.1, 1.2, -.13), (-.2, 1.02, -.02)], (0, 1.25, .03), .018, .008, 'fabric', '4a3220')
def satchel_d(b):
    with b.at(-.225, .86, .03, -90):
        b.box((-.15, -.14, 0), (.15, .12, .1), 'fabric', '6a4a30', .025, bottom=True); b.box((-.156, -.03, .02), (.156, .13, .112), 'fabric', '7a5638', .02, bottom=True); b.box((-.02, -.06, .108), (.02, .0, .118), 'rust', 'c0a860', .004, bottom=True)
        for i, (x, r) in enumerate(((-.09, 8), (-.03, -6), (.05, 5), (.1, -9))): 
            with b.at(x, .1, .05, 0, 1, 0, r): b.box((-.045, 0, -.003 + i * .012 - .02), (.045, .075, .001 + i * .012 - .02), 'plain', 'e8e0cc', .001, bottom=True)
def medband(b):
    P = ring(.262, 1.36, .02, .068, .072, 14); strap(b, P, (.262, 1.36, .02), .036, .012, 'fabric', 'e4e4dc', True); b.box((.33, 1.335, .012), (.346, 1.385, .028), 'plain', 'b8322a', .001, bottom=True); b.box((.33, 1.352, -.005), (.346, 1.368, .045), 'plain', 'b8322a', .001, bottom=True)
def fur(b):
    q = random.Random(2); P = ring(0, 1.5, .022, .115, .108, 22); [b.lathe([(0, 0)]) if 0 else None]; b.tube([*P, P[0]], .042, 9, 'fabric', '6a5442')
    for i in range(90): a = q.uniform(0, 6.28); e = q.uniform(-.8, 1.4); p = np.array((sin(a) * .115, 1.5, .022 + cos(a) * .108)); d = norm(np.array((sin(a) * cos(e), sin(e), cos(a) * cos(e)))); b.cyl(p + d * .036, p + d * q.uniform(.055, .075), .006, .001, 4, 'fabric', q.choice(['7a6450', '8a7460', '5a4636']), False)
def patch_(b):
    with b.at(-.034, 1.665, .137, -8): b.lathe([(0, 0)]) if 0 else None; b.box((-.026, -.022, 0), (.026, .02, .012), 'fabric', '161416', .009, bottom=True)
    strap(b, [(-.05, 1.675, .14), (-.1, 1.7, .05), (-.07, 1.72, -.06), (.03, 1.735, -.075), (.1, 1.735, .03), (.06, 1.72, .13), (-.01, 1.685, .152)], (0, 1.7, .03), .005, .004, 'fabric', '161416')
def phones(b):
    b.tube([(sin(a) * .118, 1.67 + cos(a) * .145, .03) for a in np.linspace(-1.45, 1.45, 13)], .009, 6, 'plain', '1c1e20')
    for sg in (1, -1): b.cyl((sg * .092, 1.665, .03), (sg * .128, 1.665, .03), .04, .036, 14, 'plain', '26282a'); b.cyl((sg * .128, 1.665, .03), (sg * .132, 1.665, .03), .026, seg=12, layer='paint', col='c8562a')
def beads(b):
    for k, (r, n, y1, col) in enumerate(((.1, 20, 1.42, 'b8322a'), (.115, 24, 1.35, 'd8a83a'), (.125, 28, 1.29, '3a8a7a'))):
        for i in range(n): a = 2 * pi * i / n; f = (1 + cos(a)) / 2; blob(b, (sin(a) * r * (.8 + .25 * f), 1.5 - (1.5 - y1) * f ** 1.4, .02 + cos(a) * (r * .8) + .085 * f ** 1.2), .0085 + .003 * (i % 3 == 0), 'paint', col, 7)
def medals(b):
    for i, (x, y, c) in enumerate(((.06, 1.36, 'b8322a'), (.1, 1.355, '3a5a8a'), (.14, 1.345, 'b8322a'), (.08, 1.3, 'c8a03a'))): z = .19 - x * x * 2.4; b.box((x - .014, y, z), (x + .014, y + .03, z + .006), 'fabric', c, .002, bottom=True); b.cyl((x, y - .016, z + .002), (x, y - .016, z + .008), .016, seg=10, layer='rust', col='d8b050')
def accord(b):
    with b.at(0, 1.18, .19):
        for sg in (1, -1): b.box((sg * .13, -.16, .0), (sg * .2, .17, .17), 'paint', '8a1f1c', .015, bottom=True); b.box((sg * .2 - .002, -.13, .02), (sg * .2 + .004, .14, .15), 'paint', 'e8e0d0', .003, bottom=True)
        for i in range(9): x = -.12 + i * .03; b.box((x - .011, -.15, .008), (x + .011, .16, .162), 'fabric', '2a1a1a' if i % 2 else 'c8a03a', .008, bottom=True)
        for i in range(10): b.box((.142, -.13 + i * .027, .168), (.19, -.107 + i * .027, .178), 'plain', 'f0ece0' if i % 3 else '1a1a1c', .002, bottom=True); b.cyl((-.15 - (i % 2) * .025, -.12 + i * .027, .168), (-.15 - (i % 2) * .025, -.12 + i * .027, .177), .009, seg=8, layer='paint', col='f0ece0')
    for sg in (1, -1): strap(b, [(sg * .13, 1.33, .22), (sg * .125, 1.44, .12), (sg * .12, 1.48, .03), (sg * .11, 1.38, -.09), (sg * .15, 1.1, -.08), (sg * .19, 1.05, .1)], (0, 1.3, .02), .018, .008, 'fabric', '2a1a12')
def rope(b):
    q = random.Random(8)
    for k in range(5): P = ring(0, 1.27 + k * .006, .032, .2 + k * .006, .16 + k * .005, 26, .8 + k * .05); b.tube([*P, P[0]], .0115, 7, 'fabric', 'b89a68')
def quiver(b):
    with b.at(-.06, 1.12, -.17, 0, 1, 0, -24):
        b.lathe([(0, 0), (.05, 0), (.058, .42), (.05, .42), (.045, .3)], 'fabric', '5a3c24', 14); b.lathe([(.06, .38), (.062, .4), (.06, .42)], 'rust', 'b09040', 14)
        for i in range(6): a = i * 1.05; x, z = sin(a) * .028, cos(a) * .028; b.cyl((x, .3, z), (x * 1.5, .6, z * 1.5), .004, seg=5, layer='planks', col='c0a878'); [b.box((x * 1.5 - w, .5, z * 1.5 - t), (x * 1.5 + w, .59, z * 1.5 + t), 'fabric', 'c83a2a' if i % 2 else 'e8e0cc', .0008, bottom=True) for w, t in ((.014, .001), (.001, .014))]
    strap(b, [(-.12, 1.08, .15), (.0, 1.3, .19), (.1, 1.46, .1), (.09, 1.47, .02), (-.02, 1.35, -.13)], (0, 1.25, .03), .014, .007, 'fabric', '4a3220')
def bag(b):
    """Туристский рюкзак со скаткой и котелком: у бродяг и купцов"""
    b.box((-.17, 1.0, -.34), (.17, 1.46, -.12), 'fabric', '5f6a46', .05, .3, bottom=True); b.box((-.14, 1.03, -.4), (.14, 1.26, -.32), 'fabric', '54603e', .03, bottom=True); b.cyl((-.2, 1.5, -.22), (.2, 1.5, -.22), .062, seg=12, layer='fabric', col='7a5a42'); [strap(b, [(sg * .1, 1.44, -.12), (sg * .115, 1.49, .0), (sg * .12, 1.42, .13), (sg * .13, 1.24, .17), (sg * .16, 1.08, .06), (sg * .15, 1.05, -.12)], (sg * .06, 1.28, .02), .02, .01, 'fabric', '3a3c2c') for sg in (1, -1)]
    with b.at(.19, 1.08, -.26, 0, 1, 0, 6): b.lathe([(0, 0), (.055, 0), (.06, .09), (.05, .09), (.05, .01)], 'rust', '5a5450', 14); b.tube([(-.058, .085, 0), (0, .15, 0), (.058, .085, 0)], .004, 5, 'rust', '8a8480')
L_ = [('fung', 'spine_03', fung), ('crown', 'head', crown), ('sign', 'spine_03', sign), ('cone', 'head', cone), ('bucket', 'head', bucket), ('pot', 'head', pot), ('tyre', 'pelvis', tyre), ('drip', 'spine_03', drip), ('chain', 'spine_03', chain), ('wire', 'spine_03', wire), ('buoy', 'spine_03', buoy), ('axehd', 'head', axehd), ('muzzle', 'head', muzzle), ('minel', 'head', minel), ('case', 'hand_l', case),
    ('apron_u', 'spine_03', apron_u('c8c0ac')), ('apron_d', 'pelvis', apron_d('c8c0ac')), ('apronb_u', 'spine_03', apron_u('6a2a24')), ('apronb_d', 'pelvis', apron_d('6a2a24')), ('shawl', 'spine_03', shawl('8a3a4a', 'd8b080')), ('shawl2', 'spine_03', shawl('5a6474', 'c8ccd0')), ('platok', 'head', platok('b0383a', 'e0c080')), ('platok2', 'head', platok('4a6a8a', 'd8d4c8')), ('ushanka', 'head', ushanka), ('satchel_u', 'spine_03', satchel_u), ('satchel_d', 'pelvis', satchel_d),
    ('medband', 'upperarm_l', medband), ('fur', 'neck_01', fur), ('patch', 'head', patch_), ('phones', 'head', phones), ('beads', 'spine_03', beads), ('medals', 'spine_03', medals), ('accord', 'spine_03', accord), ('rope', 'spine_03', rope), ('quiver', 'spine_03', quiver), ('bag', 'spine_03', bag)]
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for n, bone, f in L_: part(n, bone, f); print('OK', n)
    print('tris', [(n, sum(len(f) - 2 for f in b.f)) for n, b in kit.OUT] if 'kit' in globals() else ''); bake_and_save(a[0], 'fast' in a)
