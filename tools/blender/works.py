# Четырнадцатый набор: ров, подземный ход, канатка, водокачка с трубами, дом на дереве, Великий Самовар; армрестлинг, группа, театр, кухня, тату, настолка.
# blender -b -P tools/blender/works.py -- C:/zombi-game/game/3d/kit14 [fast]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, random
from kit import *
import kit
from buildings import text, table, chair, crates, barrel_, shelf, leaf
R = random.Random(147); sin, cos, pi = math.sin, math.cos, math.pi
ring = lambda n, r, a0=0: [(r * cos(a0 + 2 * pi * i / n), r * sin(a0 + 2 * pi * i / n)) for i in range(n)]
def stone(b, x, y, z, r, seed, col='6a6258'):
    o = blob(r, seed, .7, .3, 1); M = b.M.copy(); T = np.eye(4); T[:3, 3] = (x, y, z); b.M = M @ T; b.mesh(o, lambda c, n, m: ('concrete', col), angle=60); bpy.data.objects.remove(o); b.M = M
def ladder(b, x, z, h, w=.5, lean=.5):
    [b.cyl((x + s * w / 2, 0, z + lean), (x + s * w / 2, h + .5, z - .06), .035, seg=7, layer='planks', col='8a6844') for s in (1, -1)]; n = int(h / .36)
    for i in range(1, n + 1): t = i * .36 / (h + .5); q = z + lean + (-.06 - lean) * t; b.cyl((x - w / 2, i * .36, q), (x + w / 2, i * .36, q), .025, seg=6, layer='planks', col='a58460')

def moat():
    b = B()
    for s in (1, -1):                                                                  # два вала с покатыми боками, между ними вода и колья
        P = [(1.45, -.1), (1.2, .22), (.95, .36), (.72, .3), (.5, -.02)]
        for (z0, y0), (z1, y1) in zip(P, P[1:]):
            o, v = (-1.52, y0, s * z0), (0, y1 - y0, s * (z1 - z0)); b.patch(o if s > 0 else (1.52, y0, s * z0), (3.04 * s, 0, 0), v, 'gravel' if z0 < 1.3 else 'grass', '7a5c40' if z0 < 1.3 else 'a8a070', .5)
        for i in range(5): stone(b, R.uniform(-1.4, 1.4), .3, s * R.uniform(.75, 1.1), R.uniform(.07, .14), i + (s > 0) * 9)
    b.patch((-1.52, .05, .62), (3.04, 0, 0), (0, 0, -1.24), GLASS, '2c4038', .8)
    for i in range(7):
        x = -1.3 + i * .43; s = 1 if i % 2 else -1; b.cyl((x, .0, s * .34), (x + R.uniform(-.06, .06), .78 + R.uniform(-.08, .1), s * .02), .045, .008, 7, 'planks', 'b08c60')
    b.meta = dict(flat=1, box=[3, 2.4]); b.done('moat')
def tunnel():
    b = B(); n = 14
    for i, (x, z) in enumerate(ring(n, .82)):
        with b.at(x, 0, z, -math.degrees(2 * pi * i / n) + 90): b.box((-.19, 0, -.12), (.19, .3 + .05 * (i % 2), .12), 'concrete', R.choice(['8a857a', '7c776c', '96907f']), .05)
    b.cyl((0, .04, 0), (0, .06, 0), .74, seg=24, layer='plain', col='0c0a08')
    for i in range(3): b.box((-.62, .14, -.5 + i * .36), (-.02, .2, -.18 + i * .36), 'planks', '6a4c32', .012)          # половина крышки лежит, половина откинута
    with b.at(.72, .3, 0, 0, 1, 0, -62): b.cyl((0, -.03, 0), (0, .03, 0), .6, seg=20, layer='rust', col='6a6e68'); b.tube([(-.1, .04, -.1), (-.1, .12, 0), (-.1, .04, .1)], .02, 6, 'rust', '9a9a92')
    [b.cyl((x, .05, .5), (x, 1.05, .56), .03, seg=7, layer='rust', col='a08a58') for x in (-.22, .2)]; [b.cyl((-.22, y, .52), (.2, y, .52), .022, seg=6, layer='rust', col='a08a58') for y in (.4, .68, .96)]
    b.cyl((-1.05, 0, -.5), (-1.05, 1.5, -.5), .045, seg=8, layer='planks', col='6a4c32'); b.box((-1.5, 1.02, -.47), (-.6, 1.42, -.42), 'planks', '9a7a50', .015, bottom=True); text(b, 'МЕТРО', -1.05, 1.13, -.415, .22, 'paint', 'b8342a', .01); b.box((-1.13, 1.5, -.58), (-.97, 1.72, -.42), LAMP, 'ffc060', .03)
    b.meta = dict(r=.85, light=[-1.05, 1.6, -.5]); b.done('tunnel')
def zipl():
    b = B(); H = 5.0
    for x in (-1, 1):
        for z in (-1, 1): b.cyl((x * 1.15, 0, z * 1.15), (x * .8, H, z * .8), .1, .085, 9, 'bark', '9a7a58')
    for y0, y1, k0, k1 in ((.3, 2.5, 1.13, .97), (2.5, 4.8, .97, .81)):
        for a, c in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): b.cyl((a[0] * k0, y0, a[1] * k0), (c[0] * k1, y1, c[1] * k1), .045, seg=6, layer='planks', col='8a6844')
    [b.box((-1.15 + i * .29, H, -1.15), (-.89 + i * .29, H + .08, 1.15), 'planks', R.choice(['a58460', '94744e', 'b08e68']), .012, bottom=True) for i in range(8)]
    for s in (1, -1): b.cyl((-1.1, H + .95, s * 1.1), (1.1, H + .95, s * 1.1), .035, seg=7, layer='planks', col='7a5a3c'); [b.cyl((x, H, s * 1.1), (x, H + 1.0, s * 1.1), .04, seg=7, layer='planks', col='7a5a3c') for x in (-1.1, 0, 1.1)]
    b.cyl((0, H, 0), (0, H + 2.3, 0), .09, .07, 10, 'bark', '8a6a48'); b.cyl((-.05, H + 2.1, 0), (.05, H + 2.1, 0), .26, seg=20, layer='rust', col='b84a34'); b.cyl((-.08, H + 2.1, 0), (.08, H + 2.1, 0), .06, seg=10, layer='rust', col='d8c8a0')
    b.add([(0, H + 2.3, .02), (0, H + 1.85, .02), (.75, H + 2.1, .02)], [(0, 0, 1)] * 3, [(0, 0), (0, .5), (.8, .2)], [(0, 1, 2)], 'fabric', 'e0a030'); b.add([(0, H + 2.3, .015), (0, H + 1.85, .015), (.75, H + 2.1, .015)], [(0, 0, -1)] * 3, [(0, 0), (0, .5), (.8, .2)], [(2, 1, 0)], 'fabric', 'e0a030')
    ladder(b, 0, 1.12, H, .55, .75)
    b.meta = dict(r=1.25); b.done('zip')
def water():
    b = B(); H = 4.2; Q = ring(6, 1.35, .3); T = ring(6, 1.05, .3)
    for i in range(6): (x, z), (u, w), (x2, z2), (u2, w2) = Q[i], T[i], Q[(i + 1) % 6], T[(i + 1) % 6]; b.cyl((x, 0, z), (u, H, w), .075, seg=8, layer='rust', col='7a7e78'); m = lambda p, q, t: p + (q - p) * t; [b.cyl((m(x, u, t), H * t, m(z, w, t)), (m(x2, u2, t + .42), H * (t + .42), m(z2, w2, t + .42)), .025, seg=5, layer='rust', col='8a8e88') for t in (.08, .54)]; b.box((x - .18, 0, z - .18), (x + .18, .16, z + .18), 'concrete', '8a867c', .03)
    b.lathe([(.12, H - .5), (.9, H - .15), (1.4, H + .1), (1.45, H + .2), (1.45, H + 2.2), (1.5, H + 2.26), (1.05, H + 2.75), (.3, H + 3.1), (.12, H + 3.3), (.02, H + 3.32)], 'planks', '8f6f4c', 28); [b.lathe([(1.455, H + y), (1.49, H + y + .04), (1.455, H + y + .08)], 'rust', '5a5e5c', 28) for y in (.4, 1.1, 1.8)]
    b.cyl((0, 0, 0), (0, H - .3, 0), .11, seg=12, layer='rust', col='5a7a8a'); b.tube([(0, .35, 0), (0, .3, .6), (0, .3, 1.5)], .09, 10, 'rust', '5a7a8a'); b.cyl((0, .62, .6), (0, .66, .6), .2, seg=16, layer='rust', col='c0402c'); b.cyl((0, .3, .6), (0, .62, .6), .03, seg=6, layer='rust', col='8a8a86')
    text(b, 'ВОДА', 0, H + 1.05, 1.47, .55, 'paint', 'e8e4d4', .02); b.meta = dict(r=1.5); b.done('pumptower')
    b = B(); b.cyl((-1.5, .3, 0), (1.5, .3, 0), .11, seg=14, layer='rust', col='6a8a98'); [b.cyl((x - .045, .3, 0), (x + .045, .3, 0), .17, seg=14, layer='rust', col='4c6470') for x in (-1.45, 0, 1.45)]; [b.box((x - .09, 0, -.17), (x + .09, .22, .17), 'concrete', '8a867c', .03) for x in (-.8, .8)]
    [b.cyl((x + .05, .3 + .14 * cos(a), .14 * sin(a)), (x + .075, .3 + .14 * cos(a), .14 * sin(a)), .018, seg=5, layer='rust', col='b0b0a8') for x in (-1.45, 0, 1.4) for a in np.linspace(0, 2 * pi, 7)[:-1]]; b.meta = dict(flat=1, box=[3, .34]); b.done('pipe')
def tree():
    b = B(); H = 3.5; b.lathe([(1.0, -.1), (.78, .12), (.6, .5), (.52, 1.4), (.5, 3.4), (.44, 4.6), (.38, 6.2), (.3, 7.4)], 'bark', '8a705a', 18)
    for a in (.3, 1.5, 2.8, 4.1, 5.3): b.tube([(.45 * cos(a), .4, .45 * sin(a)), (.95 * cos(a), .1, .95 * sin(a)), (1.35 * cos(a), -.06, 1.35 * sin(a))], .13, 8, 'bark', '806650')
    ends = []
    for i, (a, y, L) in enumerate(((.4, 5.9, 2.2), (1.7, 6.4, 2.0), (2.9, 6.0, 2.3), (4.2, 6.6, 1.9), (5.4, 6.1, 2.2), (.9, 7.2, 1.2), (3.6, 7.3, 1.2))): e = (L * cos(a), y + 1.3, L * sin(a)); b.tube([(.25 * cos(a), y - .4, .25 * sin(a)), (L * .55 * cos(a), y + .45, L * .55 * sin(a)), e], .1, 7, 'bark', '86705c'); ends.append(e)
    ends += [(0, 8.6, 0), (.9, 8.2, .8), (-.9, 8.3, -.7)]
    for e in ends:
        for i in range(26): d = norm([R.gauss(0, 1), R.gauss(0, .7), R.gauss(0, 1)]); p = np.array(e) + d * R.uniform(.5, 1.15); u = norm(np.cross(d, [.2, 1, .1])) * R.uniform(.55, .85); v = norm(np.cross(u, d) + d * .35) * R.uniform(.55, .85); leaf(b, p - u / 2 - v / 2, u, v, 1 + i % 2, R.choice(['b8c890', 'a4b87c', 'c8d49c']), d)
    [b.box((-1.7 + i * .285, H, -1.55), (-1.43 + i * .285, H + .08, 1.75), 'planks', R.choice(['a58460', '94744e', 'b08e68']), .012, bottom=True) for i in range(12)]; [b.cyl((x * .42, H - 1.5, z * .42), (x * 1.45, H - .02, z * 1.4), .07, seg=8, layer='planks', col='6a4c32') for x in (1, -1) for z in (1, -1)]
    W = 1.5; y = H + .08
    for (x0, z0, x1, z1) in ((-W, -1.4, W, -1.28), (-W, -1.4, -W + .12, .6), (W - .12, -1.4, W, .6)): b.box((x0, y, z0), (x1, y + 1.75, z1), 'siding', 'b89468', .02)
    b.box((-W, y, .5), (-.35, y + 1.75, .62), 'siding', 'b89468', .02); b.box((.42, y, .5), (W, y + 1.75, .62), 'siding', 'b89468', .02); b.box((-.35, y + 1.5, .5), (.42, y + 1.75, .62), 'siding', 'b89468', .02); b.box((-.3, y, .52), (.38, y + 1.48, .56), 'planks', '6a4630', .01); b.box((.75, y + .7, .6), (1.25, y + 1.2, .64), WIN, 'ffd9a0', .01)
    for s in (1, -1): b.patch((-W - .2 if s > 0 else W + .2, y + 1.65, s * 1.2 - .4), (2 * (W + .2) * s, 0, 0), (0, .75, -s * 1.2), 'shingle', '8a4a36', .6, both=True)
    for (x0, z0, x1, z1) in ((-1.66, 1.7, -.4, 1.7), (.4, 1.7, 1.66, 1.7), (-1.66, .7, -1.66, 1.7), (1.66, .7, 1.66, 1.7)): b.cyl((x0, y + .8, z0), (x1, y + .8, z1), .035, seg=7, layer='planks', col='7a5a3c'); [b.cyl((x, y, z), (x, y + .82, z), .035, seg=7, layer='planks', col='7a5a3c') for x, z in ((x0, z0), (x1, z1))]
    ladder(b, 0, 1.75, H, .5, .8); b.box((-1.3, y + .95, .62), (-.5, y + 1.25, .66), 'planks', 'd8c090', .01, bottom=True); text(b, 'ШТАБ', -.9, y + 1.02, .665, .2, 'paint', 'a83428', .008); b.cyl((1.45, y + .8, 1.7), (1.45, y + 1.0, 1.7), .07, seg=9, layer=LAMP, col='ffc060')
    b.meta = dict(r=1.1, light=[1.4, 4.4, 1.7]); b.done('treehouse')
G1, G2 = 'd8a040', 'b87a28'
def samovar():
    b = B(); b.lathe([(2.6, -.2), (2.6, .35), (2.5, .42), (2.1, .42), (2.1, .8), (2.02, .88), (.1, .88)], 'slabs', 'b8b0a0', 32, smooth=False); [b.box((x - .22, .42, z - .22), (x + .22, .6, z + .22), 'concrete', 'a8a294', .04) for x, z in ring(8, 2.32, .39)]
    b.box((-.9, .45, 2.02), (.9, .8, 2.16), 'paint', '3a2c20', .02); text(b, 'ВЕЛИКИЙ САМОВАР', 0, .55, 2.165, .16, 'paint', 'e8c060', .01); b.meta = dict(r=2.65, light=[0, 3.2, 2.6]); b.done('wonder')
    b = B()                                                                           # леса на время стройки
    for x in (-2.3, 2.3):
        for z in (-2.3, 2.3): b.cyl((x, 0, z), (x, 7.2, z), .06, seg=7, layer='planks', col='a08058')
    for y in (2.2, 4.4, 6.6):
        for (x0, z0, x1, z1) in ((-2.5, -2.3, 2.5, -2.3), (2.3, -2.5, 2.3, 2.5), (-2.3, -2.5, -2.3, 2.5)): b.cyl((x0, y, z0), (x1, y, z1), .045, seg=6, layer='planks', col='a08058')
        b.box((-2.6, y, -2.85), (2.6, y + .06, -2.2), 'planks', 'b8986c', .01, bottom=True); b.box((2.2, y, -2.4), (2.85, y + .06, 2.4), 'planks', 'b08e60', .01, bottom=True)
    [b.cyl((-2.3, y, -2.3), (2.3, y + 2.2, -2.3), .035, seg=5, layer='planks', col='8a6a48') for y in (0, 2.2, 4.4)]; ladder(b, 2.5, 1.2, 6.4, .45, .9); b.meta = dict(noground=1); b.done('wonder_s')
    b = B()
    for x, z in ring(4, 1.05, pi / 4):
        with b.at(x, .88, z): b.lathe([(.05, 0), (.3, .04), (.34, .2), (.2, .4), (.24, .55)], 'paint', G2, 16)
    b.lathe([(.9, 1.38), (1.3, 1.4), (1.34, 1.55), (1.0, 1.72), (.72, 1.9), (.7, 2.05), (1.1, 2.3), (1.55, 2.9), (1.75, 3.7), (1.72, 4.5), (1.5, 5.0), (1.36, 5.15)], 'paint', G1, 40); [b.lathe([(r, y - .05), (r + .05, y), (r, y + .05)], 'paint', G2, 40) for r, y in ((.7, 1.98), (1.755, 3.72), (1.36, 5.1))]
    for i in range(20): a = 2 * pi * i / 20; b.tube([(1.12 * cos(a), 2.32, 1.12 * sin(a)), (1.585 * cos(a), 2.95, 1.585 * sin(a)), (1.77 * cos(a), 3.6, 1.77 * sin(a))], .04, 6, 'paint', 'e4b458')
    b.meta = dict(noground=1); b.done('wonder_1')
    b = B(); b.lathe([(1.36, 5.14), (1.62, 5.2), (1.62, 5.32), (1.1, 5.5), (.72, 5.62), (.66, 5.95), (.8, 6.05), (.8, 6.15), (.5, 6.2)], 'paint', G1, 36)
    for s in (1, -1):
        b.tube([(s * 1.6, 4.75, 0), (s * 2.1, 4.9, 0), (s * 2.35, 4.5, 0), (s * 2.25, 4.05, 0), (s * 1.75, 3.95, 0)], .09, 10, 'paint', G2); b.cyl((s * 2.36, 4.2, 0), (s * 2.36, 4.75, 0), .15, seg=14, layer='planks', col='4a2c1c')
    b.cyl((0, 2.75, 1.4), (0, 2.75, 2.1), .16, .13, 14, 'paint', G2); b.tube([(0, 2.75, 2.05), (0, 2.7, 2.35), (0, 2.45, 2.42)], .1, 10, 'paint', G2); b.cyl((0, 2.8, 2.1), (0, 3.12, 2.1), .05, seg=8, layer='paint', col=G2); b.tube([(-.28, 3.16, 2.1), (0, 3.12, 2.1), (.28, 3.16, 2.1)], .05, 8, 'paint', 'e4b458'); b.cyl((0, 3.5, 1.72), (0, 3.5, 1.8), .42, seg=28, layer='paint', col=G2); text(b, '№1', 0, 3.34, 1.81, .4, 'paint', 'fff0c0', .03); b.meta = dict(noground=1); b.done('wonder_2')
    b = B(); O = 6.2; b.lathe([(.4, O), (.62, O + .1), (.86, O + .45), (.82, O + .8), (.5, O + 1.05), (.42, O + 1.08), (.4, O + 1.14), (.12, O + 1.24), (.14, O + 1.36), (.05, O + 1.44)], 'paint', 'e8e4da', 30); b.tube([(.7, O + .4, 0), (1.15, O + .55, 0), (1.35, O + 1.0, 0)], .1, 10, 'paint', 'e8e4da'); b.tube([(-.75, O + .75, 0), (-1.2, O + .85, 0), (-1.25, O + .45, 0), (-.8, O + .3, 0)], .06, 9, 'paint', 'e8e4da')
    for i in range(7): a = 2 * pi * i / 7; p = np.array([.87 * cos(a), O + .52, .87 * sin(a)]); n = np.array([cos(a), 0, sin(a)]); b.cyl(p, p + n * .02, .13, seg=12, layer='paint', col='c03428'); b.cyl(p + n * .02, p + n * .03, .05, seg=8, layer='paint', col='e8b840')
    for i, (x, z) in enumerate(ring(12, 2.35, .1)): b.cyl((x, .9, z), (x, 1.0, z), .05, seg=8, layer=LAMP, col=['ffc060', 'ff7050'][i % 2])
    for i in range(16): a = 2 * pi * i / 16; b.cyl((1.66 * cos(a), 5.26, 1.66 * sin(a)), (1.7 * cos(a), 5.26, 1.7 * sin(a)), .05, .06, 8, LAMP, 'ffd070')
    b.meta = dict(noground=1); b.done('wonder_3')

# ---------- досуг ----------
def arm():
    b = B(); b.box((-.55, .85, -.42), (.55, .93, .42), 'planks', '8a5a38', .03, bottom=True); b.box((-.5, .93, -.37), (.5, .955, .37), 'fabric', 'a03028', .012); b.cyl((0, 0, 0), (0, .86, 0), .1, .14, 12, 'rust', '5a5e62'); b.cyl((0, 0, 0), (0, .06, 0), .4, .36, 18, 'rust', '4a4e52')
    for s in (1, -1): b.cyl((s * .42, .93, -s * .28), (s * .42, 1.2, -s * .28), .025, seg=8, layer='paint', col='c8ccc8'); b.box((s * .3 - .11, .95, s * .16 - .09), (s * .3 + .11, 1.02, s * .16 + .09), 'fabric', '2a2c34', .03)
    b.box((-1.5, 0, -1.15), (-1.42, 1.9, -1.07), 'planks', '6a4c32', .01); b.box((1.42, 0, -1.15), (1.5, 1.9, -1.07), 'planks', '6a4c32', .01); b.box((-1.55, 1.35, -1.12), (1.55, 1.95, -1.06), 'fabric', '2c3a58', .015, bottom=True); text(b, 'КТО ТУТ СИЛЬНЫЙ', 0, 1.54, -1.055, .24, 'paint', 'f0c050', .008)
    b.cyl((1.0, 0, -.75), (1.0, .5, -.75), .25, seg=16, layer='planks', col='8a6a48'); b.cyl((.98, .5, -.75), (.98, .72, -.75), .05, .06, 10, 'paint', 'c8a040'); b.meta = dict(r=.8); b.done('armtable')
def drum(b, x, y, z, r, h, col): b.cyl((x, y, z), (x, y + h, z), r, seg=22, layer='paint', col=col); b.cyl((x, y + h, z), (x, y + h + .012, z), r * .96, seg=22, layer='paint', col='f0ece0')
def band():
    b = B(); b.box((-1.9, 0, -1.3), (1.9, .12, 1.3), 'planks', '7a5a3e', .02); b.box((-1.4, .12, -1.1), (1.2, .135, .9), 'fabric', '6a2a34', .006)
    b.cyl((0, .5, -.75), (0, .5, -.3), .38, seg=28, layer='paint', col='b03028'); b.cyl((0, .5, -.3), (0, .5, -.285), .36, seg=28, layer='paint', col='f0ece0'); text(b, 'ОПЯТЬ', 0, .43, -.28, .15, 'paint', '1a1a1e', .006)
    drum(b, -.3, .92, -.55, .17, .18, 'b03028'); drum(b, .3, .92, -.55, .17, .18, 'b03028'); drum(b, .72, .4, -.45, .24, .3, 'b03028'); drum(b, -.72, .55, -.6, .2, .14, 'c8c8c0')
    for x, y, z in ((-.85, 1.25, -.9), (.85, 1.4, -.9)): b.cyl((x, .12, z), (x, y, z), .015, seg=6, layer='rust', col='b8b8b4'); b.cyl((x, y, z), (x, y + .02, z), .26, .05, 24, 'paint', 'd8b050')
    for x in (-1.5, 1.5): b.box((x - .32, .12, -1.1), (x + .32, 1.0, -.7), 'fabric', '1e2024', .03); b.cyl((x, .52, -.7), (x, .52, -.685), .24, seg=22, layer='plain', col='3c3e46'); b.cyl((x, .52, -.685), (x, .52, -.68), .08, seg=14, layer='plain', col='6a6c74'); [b.cyl((x - .22 + k * .11, .92, -.7), (x - .22 + k * .11, .92, -.67), .025, seg=8, layer='paint', col='d8c890') for k in range(5)]
    with b.at(1.25, .14, .25, -25, 1, -12):                                            # гитара на подставке
        b.cyl((0, .26, 0), (0, .26, .07), .2, seg=24, layer='paint', col='d88a30'); b.cyl((0, .54, 0), (0, .54, .07), .15, seg=22, layer='paint', col='d88a30'); b.cyl((0, .4, .07), (0, .4, .075), .07, seg=16, layer='plain', col='2a1a10'); b.box((-.03, .6, .03), (.03, 1.25, .075), 'planks', '4a2c1c', .008); b.box((-.05, 1.25, .03), (.05, 1.42, .07), 'planks', '3a2014', .01)
    b.cyl((-.2, .12, .8), (-.2, .16, .8), .16, seg=16, layer='rust', col='3a3c40'); b.cyl((-.2, .14, .8), (-.2, 1.5, .8), .014, seg=6, layer='rust', col='a8a8a4'); b.cyl((-.2, 1.5, .8), (-.2, 1.6, .9), .035, .045, 10, 'plain', '2a2c30'); [b.cyl((x, .12, -1.2), (x, 2.3, -1.2), .03, seg=7, layer='planks', col='6a4c32') for x in (-1.8, 1.8)]
    for i in range(9): t = i / 8; b.cyl((-1.8 + 3.6 * t, 2.24 - .9 * t * (1 - t), -1.2), (-1.8 + 3.6 * t, 2.14 - .9 * t * (1 - t), -1.2), .045, seg=8, layer=LAMP, col=['ff7050', 'ffd060', '70c0ff'][i % 3])
    b.tube([(-1.8 + 3.6 * t, 2.26 - .9 * t * (1 - t), -1.2) for t in np.linspace(0, 1, 11)], .01, 4, 'plain', '2a2a2a'); b.meta = dict(box=[3.7, 2.5], light=[0, 1.9, -.6]); b.done('drums')
def theatre():
    b = B(); W = 3.4; b.box((-W, 0, -2.0), (W, .6, 1.4), 'planks', '7a5a3e', .03); [b.box((-W + i * .57, .6, -1.95), (-W + .54 + i * .57, .625, 1.35), 'planks', R.choice(['b08c60', 'a07e54', 'bc9a70']), .008) for i in range(12)]; b.box((-W, .05, 1.38), (W, .58, 1.44), 'fabric', '7a1f2a', .02)
    for x in (-W + .15, W - .15): b.box((x - .15, .6, .9), (x + .15, 4.0, 1.2), 'paint', 'd8c8a0', .03); b.box((x - .22, .6, .83), (x + .22, .85, 1.27), 'paint', 'c0a870', .03); b.box((x - .22, 3.85, .83), (x + .22, 4.1, 1.27), 'paint', 'c0a870', .03)
    b.box((-W - .1, 4.0, .8), (W + .1, 4.7, 1.3), 'paint', 'd8c8a0', .04, bottom=True); text(b, 'БОЛЬШОЙ, НО НЕ ОЧЕНЬ', 0, 4.23, 1.31, .34, LAMP, 'ffd070', .02)
    def cur(x0, x1, y0, y1, z, col, n=14):                                             # складчатый занавес
        P = [(x0 + (x1 - x0) * i / (n * 2), z + (.09 if i % 2 else -.05)) for i in range(n * 2 + 1)]
        for (a, za), (c, zc) in zip(P, P[1:]): b.patch((a, y0, za), (c - a, 0, zc - za), (0, y1 - y0, 0), 'fabric', col, 9, both=True)
    cur(-W + .3, -1.9, .62, 4.0, .75, 'a02430', 7); cur(1.9, W - .3, .62, 4.0, .75, 'a02430', 7); cur(-W + .3, W - .3, 3.3, 4.02, .95, '8a1c28', 22); [b.cyl((s * 1.95, 1.7, .78), (s * 2.6, 1.6, .8), .05, seg=8, layer='paint', col='d8a840') for s in (1, -1)]
    b.box((-W + .1, .6, -1.98), (W - .1, 3.9, -1.88), 'paint', '6a9ac0', .01); b.cyl((1.7, 3.0, -1.88), (1.7, 3.0, -1.84), .4, seg=26, layer='paint', col='f4d060')     # задник: солнце, дом, ёлки
    for x, h in ((-2.6, 1.6), (-2.0, 1.2), (2.7, 1.4)): b.add([(x - .5, .62, -1.8), (x + .5, .62, -1.8), (x, .62 + h, -1.8)], [(0, 0, 1)] * 3, [(0, 0), (1, 0), (.5, 1)], [(0, 1, 2)], 'paint', '3a6a40')
    b.box((-.9, .62, -1.75), (.7, 1.7, -1.7), 'paint', 'c89860', .004); b.add([(-1.1, 1.7, -1.69), (.9, 1.7, -1.69), (-.1, 2.4, -1.69)], [(0, 0, 1)] * 3, [(0, 0), (1, 0), (.5, 1)], [(0, 1, 2)], 'paint', 'a03a2c'); b.box((-.3, .62, -1.7), (.1, 1.3, -1.68), 'paint', '5a3a28', .003)
    [b.box((x - .11, .6, 1.2), (x + .11, .74, 1.34), LAMP, 'fff0c0', .02) for x in (-2.4, -1.2, 0, 1.2, 2.4)]; [b.box((-.5 + s * 1.2, 0, 1.45 + k * .25), (.5 + s * 1.2, .4 - k * .2, 1.7 + k * .25), 'planks', '8a6844', .01) for s in (0,) for k in (0, 1)]
    b.meta = dict(box=[6.8, 3.4], light=[0, 2.8, .4]); b.done('theatre')
def cook():
    b = B()
    for s in (1, -1):
        with b.at(s * 1.15, 0, 0):
            b.box((-.85, 0, -.35), (.85, .86, .35), 'planks', ['8a6a90', '5a8a7a'][s > 0], .02); b.box((-.9, .86, -.4), (.9, .92, .4), 'slabs', 'd8d4c8', .015, bottom=True); b.cyl((-.45, .92, 0), (-.45, .96, 0), .2, seg=18, layer='plain', col='2a2a2c'); b.lathe([(.01, .97), (.2, .97), (.23, 1.0), (.23, 1.22), (.25, 1.24)], 'rust', 'b8bcb8', 20); 
            with b.at(-.45, 0, 0): b.lathe([(.01, .97), (.2, .97), (.23, 1.0), (.23, 1.2), (.25, 1.22), (.21, 1.2), (.01, 1.17)], 'paint', 'c04030' if s > 0 else '3a6a9a', 20); [b.cyl((k * .24, 1.12, 0), (k * .32, 1.12, 0), .025, seg=7, layer='plain', col='2a2a2c') for k in (1, -1)]
            b.box((.05, .92, -.18), (.55, .945, .16), 'planks', 'c8a070', .008); [b.cyl((.12 + i * .1, .965, -.02), (.18 + i * .1, .965, -.02), .035, .03, 9, 'paint', ['e07030', 'e07030', '60a040', 'd8d040'][i]) for i in range(4)]; b.box((.62, .92, -.1), (.66, 1.0, .1), 'rust', 'c0c4c4', .004); [b.cyl((x, .92, -.28), (x, 1.12, -.28), .04, seg=9, layer='paint', col=c) for x, c in ((.1, 'c8b060'), (.22, 'b84838'), (.34, '5a7a4a'))]
    [b.cyl((x, 0, -.6), (x, 2.5, -.6), .04, seg=8, layer='planks', col='6a4c32') for x in (-2.1, 2.1)]; [b.patch((-2.2 + i * .4, 2.35, .55), (.4, 0, 0), (0, .3, -1.35), 'fabric', ['d8503a', 'f0e8d8'][i % 2], 2, both=True) for i in range(11)]; [b.cyl((x, .0, .5), (x, 2.36, .5), .035, seg=8, layer='planks', col='6a4c32') for x in (-2.1, 2.1)]
    b.box((-1.4, 1.95, .52), (1.4, 2.32, .56), 'planks', '2c3a34', .01, bottom=True); text(b, 'АД НА КУХНЕ', 0, 2.04, .565, .24, 'paint', 'f4e8c0', .008); b.meta = dict(box=[4.0, 1.0]); b.done('cookoff')
def tattoo():
    b = B(); b.cyl((0, 0, 0), (0, .06, 0), .38, seg=22, layer='rust', col='5a5e62'); b.cyl((0, .06, 0), (0, .42, 0), .07, seg=12, layer='paint', col='b8bcbc'); b.box((-.3, .42, -.28), (.3, .54, .32), 'fabric', '8a2028', .05, .3, bottom=True)
    with b.at(0, .5, -.26, 0, 1, -18): b.box((-.28, 0, -.07), (.28, .85, .06), 'fabric', '8a2028', .05, .3); b.box((-.15, .85, -.05), (.15, 1.05, .05), 'fabric', '8a2028', .04, .3)
    with b.at(0, .44, .3, 0, 1, 28): b.box((-.24, -.06, 0), (.24, .05, .6), 'fabric', '8a2028', .04, .3, bottom=True)
    for s in (1, -1): b.box((s * .36 - .06, .68, -.2), (s * .36 + .06, .75, .28), 'fabric', '2a2a2e', .03, bottom=True); b.cyl((s * .33, .5, 0), (s * .36, .7, 0), .02, seg=6, layer='paint', col='b8bcbc')
    b.box((.75, 0, -.3), (1.25, .75, .15), 'paint', '9aa8a8', .03); b.box((.7, .75, -.35), (1.3, .79, .2), 'paint', 'c8ccc8', .01); [b.cyl((.8 + i * .1, .79, -.2), (.8 + i * .1, .87, -.2), .03, seg=8, layer='paint', col=c) for i, c in enumerate(('1a1a1e', 'b02828', '2858a0', '388048', 'd8a830'))]; b.cyl((.85, .82, .05), (1.1, .84, .0), .025, .012, 8, 'rust', 'c8ccc8'); b.tube([(1.1, .84, .0), (1.25, .95, .05), (1.3, .5, .1), (1.28, .05, .2)], .01, 5, 'plain', '1a1a1a')
    b.cyl((-.8, 0, -.4), (-.8, 1.6, -.4), .02, seg=7, layer='rust', col='8a8e8e'); b.tube([(-.8, 1.6, -.4), (-.5, 1.85, -.2), (-.2, 1.75, 0)], .018, 7, 'rust', '8a8e8e'); b.cyl((-.2, 1.76, 0), (-.13, 1.64, .05), .06, .13, 14, 'paint', '3a6a5a'); b.cyl((-.135, 1.645, .05), (-.13, 1.635, .052), .11, seg=14, layer=LAMP, col='fff0d0')
    b.box((-1.2, 0, -.95), (-1.12, 2.2, -.87), 'planks', '6a4c32', .01); b.box((1.12, 0, -.95), (1.2, 2.2, -.87), 'planks', '6a4c32', .01); b.box((-1.2, 1.25, -.93), (1.2, 2.3, -.88), 'planks', '2a2226', .015, bottom=True); text(b, 'БОЛЬ', 0, 1.88, -.87, .32, LAMP, 'ff5a50', .012)
    for i, x in enumerate((-.85, -.3, .3, .85)): b.box((x - .2, 1.36, -.88), (x + .2, 1.76, -.868), 'fabric', 'e8e0cc', .003); b.cyl((x, 1.56, -.868), (x, 1.56, -.862), .1, seg=[3, 5, 18, 4][i], layer='paint', col=['1a1a1e', 'a02828', '2a4a80', '1a1a1e'][i])
    b.meta = dict(r=.85, light=[0, 1.7, 0]); b.done('tattoo')
def dnd():
    b = B(); b.cyl((0, .68, 0), (0, .76, 0), .95, .98, 34, 'planks', '6a4228'); b.cyl((0, 0, 0), (0, .68, 0), .1, .16, 12, 'planks', '5a3822'); b.cyl((0, 0, 0), (0, .07, 0), .45, .4, 20, 'planks', '5a3822'); b.box((-.5, .76, -.4), (.5, .768, .4), 'fabric', 'd8c898', .003)
    for i in range(9): x, z = -.42 + (i * 37 % 84) / 100, -.3 + (i * 53 % 60) / 100; b.box((x - .05, .768, z - .012), (x + .05, .771, z + .012), 'paint', ['5a4a34', '3a6a8a', '4a7a44'][i % 3], .001)
    for i, (x, z) in enumerate(((-.2, .1), (.05, -.12), (.22, .15), (-.05, .28))): c = ['a03028', '3058a0', '388048', 'd8a830'][i]; b.cyl((x, .768, z), (x, .78, z), .035, seg=10, layer='plain', col='2a2a2c'); b.cyl((x, .78, z), (x, .86, z), .028, .012, 9, 'paint', c); b.cyl((x, .86, z), (x, .9, z), .02, .014, 8, 'paint', 'e0b890')
    for x, z, r, c in ((.62, .2, .07, 'b02838'), (.55, .38, .05, '2a5a98')): o = blob(r, 3, 1, 0, 0); M = b.M.copy(); T = np.eye(4); T[:3, 3] = (x, .76 + r * .85, z); b.M = M @ T; b.mesh(o, lambda q, n, m: ('paint', c), smooth=False); bpy.data.objects.remove(o); b.M = M
    b.box((-.3, .76, -.82), (.3, 1.05, -.79), 'fabric', '3a2a4a', .004); b.box((-.45, .76, -.78), (-.3, 1.05, -.62), 'fabric', '3a2a4a', .004); b.box((.3, .76, -.78), (.45, 1.05, -.62), 'fabric', '3a2a4a', .004); text(b, 'МАСТЕР', 0, .87, -.786, .11, 'paint', 'd8b860', .004); b.cyl((-.6, .76, .3), (-.6, .88, .3), .045, .05, 12, 'paint', 'c8d0c8'); b.cyl((-.7, .76, -.15), (-.7, .9, -.15), .03, seg=8, layer='paint', col='e8e0d0'); b.cyl((-.7, .9, -.15), (-.7, .95, -.15), .014, .003, 6, LAMP, 'ffb040')
    for a in (0, 72, 144, 216, 288):
        with b.at(1.35 * sin(math.radians(a)), 0, 1.35 * cos(math.radians(a)), a + 180): chair(b, '7a5436')
    b.meta = dict(r=1.0, light=[0, 1.6, 0]); b.done('dndtable')

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear()
    for f in (moat, tunnel, zipl, water, tree, samovar, arm, band, theatre, cook, tattoo, dnd): f(); print('OK', f.__name__, len(kit.OUT))
    print('tris', sorted(((sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT), reverse=True))
    bake_and_save(a[0], 'fast' in a)
