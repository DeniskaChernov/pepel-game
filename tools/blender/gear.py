# Десятый набор: новые машины, дурацкое оружие, бронепоезд, люк бункера, сейф, арена, экран кино, протезы, личины, уличные будки.
# blender -b -P tools/blender/gear.py -- C:/zombi-game/game/3d/kit10 [nobake]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, random
from kit import *
import kit, props as PR
from props import Car, body, arches, cabin, interior, common, boxy, grip, blade
from buildings import text
R = random.Random(107); sin, cos, pi = math.sin, math.cos, math.pi
def ring(r, y, n, a0=0.): return [(r * cos(a0 + 2 * pi * i / n), y, r * sin(a0 + 2 * pi * i / n)) for i in range(n + 1)]

# ---------- машины ----------
def niva():
    c = Car('niva', 'ffffff'); W = .84; zs = [(1.82, .62, .72), (1.8, .84, .79), (1.5, .93, .82), (.9, .98, .84), (.62, 1.02, .845), (-.5, 1.02, .845), (-1.55, 1.0, .84), (-1.78, .97, .8), (-1.82, .7, .77)]
    o = body(3.7, W, zs, 1.0, .4, .94); arches(o, (1.16, -1.08), .44, W); c.surf(o); k = cabin(.8, .35, -1.35, -1.72, .97, 1.64, .78, .64, (.55,)); k['cab'] = 1; c.surf(k); interior(c, .55, -1.1, .74, .68); common(c, W, 1.82, -1.82, .97, .76, .8, (.66, -.55), .11); b = c.b
    for x in (-.55, .55): b.cyl((x, 1.72, -1.25), (x, 1.72, .15), .016, seg=6, layer='rust', col='4a4a4a'); [b.cyl((x, 1.62, z), (x, 1.72, z), .014, seg=6, layer='rust', col='4a4a4a') for z in (-1.15, .05)]
    [b.cyl((-.55, 1.72, z), (.55, 1.72, z), .013, seg=6, layer='rust', col='4a4a4a') for z in np.arange(-1.2, .2, .3)]; b.box((-.42, 1.74, -1.1), (.3, 1.95, -.4), 'fabric', '6a5a3a', .07, .3, bottom=True); b.box((-.8, .44, 1.76), (.8, .58, 1.9), 'plain', '2a2c2e', .04, bottom=True); b.box((-.78, .44, -1.92), (.78, .58, -1.78), 'plain', '2a2c2e', .04, bottom=True)
    c.fin(3.8, 1.74, 1.95, [1.16, -1.08], .36, .72)
def muscle():
    c = Car('muscle', 'ffffff'); W = .93; zs = [(2.42, .55, .8), (2.38, .72, .87), (2.0, .82, .9), (1.2, .87, .92), (.7, .9, .93), (-.2, .91, .93), (-1.1, .95, .945), (-1.9, .96, .92), (-2.3, .93, .87), (-2.36, .7, .82)]
    o = body(4.8, W, zs, .9); arches(o, (1.52, -1.42), .42, W); st = lambda q, n: '1d1e20' if .12 < abs(q[0]) < .34 and n[1] > .35 else 'ffffff'; c.surf(o, None, st); k = cabin(.62, -.05, -1.0, -1.75, .88, 1.32, .8, .58, (.62,)); k['cab'] = 1; c.surf(k); interior(c, .35, -1.0, .76, .5); common(c, W, 2.42, -2.36, .87, .6, .74, (.4, -.85), .14); b = c.b
    b.box((-.3, .86, .95), (.3, 1.02, 1.55), 'paint', '26282a', .05, bottom=True); [b.box((-.24, .9 + i * .035, 1.54), (.24, .915 + i * .035, 1.57), 'rust', 'c0c0c0', .004, bottom=True) for i in range(3)]
    [b.box((x - .03, .92, -2.2), (x + .03, 1.12, -2.08), 'paint', '26282a', .01, bottom=True) for x in (-.62, .62)]; b.box((-.86, 1.1, -2.32), (.86, 1.15, -2.0), 'paint', '26282a', .02, bottom=True)
    for sg in (1, -1): b.tube([(sg * .95, .3, .75), (sg * .97, .28, -.6), (sg * .97, .28, -.85)], .045, 9, 'rust', 'c4c4c0')
    c.fin(4.85, 1.88, 1.35, [1.52, -1.42], .34, .8)
def ambul():
    c = boxy('ambul', 'e8e6de', 5.2, 1.0, 2.35, (1.6, -1.5), .36, .8, 1.15, [(.55, 1.5), (-1.0, .1)], 'b8322a'); b = c.b; [c.strip([(sg * 3, 2.1, z), (sg * 3, .5, z)], (-sg, 0, 0), seg=10) for sg in (1, -1) for z in (.45, -1.1)]
    for sg in (1, -1): text(b, '03', sg * 1.0, 1.3, -1.8, .5, 'paint', 'b8322a', .02, 90 * sg); [c.patch((sg * 3, 1.72, -1.8), (0, 0, a), (0, h, 0), (-sg, 0, 0), 'paint', 'b8322a', .012, 1) for a, h in ((.22, .07), (.07, .22))]
    b.box((-.5, 2.35, .7), (.5, 2.42, .95), 'paint', '2a2c2e', .02, bottom=True); b.box((-.48, 2.42, .7), (-.08, 2.56, .95), RED, '3060ff', .04, bottom=True); b.box((.08, 2.42, .7), (.48, 2.56, .95), RED, '3060ff', .04, bottom=True); b.box((-.4, 2.35, -1.6), (.4, 2.47, -.7), 'paint', 'cfccc2', .05, bottom=True)
    c.fin(5.25, 2.02, 2.4, [1.6, -1.5], .36, .86)
def ice():
    c = boxy('ice', 'f0d8dc', 4.8, 1.0, 2.2, (1.45, -1.4), .34, .75, 1.12, [(.5, 1.4)], '6ab0b8'); b = c.b; b.box((.98, 1.15, -1.75), (1.0, 1.95, -.15), 'plain', '2c2a2c', .005, bottom=True); b.box((1.0, 1.06, -1.85), (1.3, 1.12, -.05), 'planks', 'c8a070', .02, bottom=True)
    n = 8
    for i in range(n): b.patch((1.02, 2.12, -.05 - i * .23), (0, 0, -.23), (.5, -.22, 0), 'fabric', 'e8e4da' if i % 2 else 'd05a6a', both=True); b.patch((1.52, 1.9, -.05 - i * .23), (0, 0, -.23), (0, -.1, 0), 'fabric', 'e8e4da' if i % 2 else 'd05a6a', both=True)
    text(b, 'МОРОЖЕНОЕ', -1.005, 1.55, -.85, .3, 'paint', 'b04a5a', .02, -90)
    with b.at(0, 2.2, -.4):
        b.cyl((0, 0, 0), (0, .9, 0), .05, .3, 14, 'planks', 'd8a860')
        for y, r, col in ((1.0, .34, 'f4ece0'), (1.32, .28, 'e8a0b0'), (1.58, .2, '8a5a40')): b.lathe([(0, y - r * .7), (r * .75, y - r * .6), (r, y - r * .1), (r * .85, y + r * .45), (r * .4, y + r * .8), (0, y + r * .85)], 'plain', col, 14)
        b.lathe([(0, 1.72), (.05, 1.74), (.05, 1.8), (0, 1.84)], 'paint', 'c0281e', 8)
    c.fin(4.85, 2.05, 2.2, [1.45, -1.4], .34, .84)

# ---------- дурацкое оружие ----------
def silly():
    W = lambda n, b, **k: (b.meta.update(noground=1, **k), b.done('w_' + n))
    b = B(); grip(b, -.12, .22, .014, 'plain', '2a2624')
    with b.at(0, .4, .0, 0, 1, 90): b.lathe([(0, -.018), (.14, -.02), (.175, .03), (.168, .03), (.135, -.008), (0, -.008)], 'rust', '3a3c40', 22)
    b.cyl((0, .2, 0), (0, .27, 0), .018, .024, 8, 'rust', '3a3c40'); W('pan', b)
    b = B()                                                                  # гитара: держат за гриф, деке — вперёд
    P = [(.0, .52), (.12, .54), (.17, .66), (.13, .77), (.12, .82), (.2, .93), (.22, 1.04), (.17, 1.16), (0, 1.2)]; O = [(z, y) for z, y in P] + [(-z, y) for z, y in P[-2:0:-1]]; n = len(O); c = (0, .92)
    for sg in (1, -1):
        V = [(sg * .045, y, z) for z, y in O] + [(sg * .05, c[1], 0)]; F = [((i + 1) % n, i, n) if sg > 0 else (i, (i + 1) % n, n) for i in range(n)]; f = np.cross(np.subtract(V[F[0][1]], V[F[0][0]]), np.subtract(V[F[0][2]], V[F[0][0]]))[0] * sg > 0
        b.add(V, [(sg, 0, 0)] * (n + 1), [(p[2], p[1]) for p in V], F if f else [q[::-1] for q in F], 'planks', 'c8823a')
    for i in range(n): (z0, y0), (z1, y1) = O[i], O[(i + 1) % n]; b.patch((-.045, y0, z0), (.09, 0, 0), (0, y1 - y0, z1 - z0), 'planks', '6a3a1e', both=True)
    b.box((-.014, -.14, -.024), (.03, .62, .024), 'planks', '4a2c1a', .008, bottom=True); b.cyl((.05, .84, 0), (.054, .84, 0), .055, seg=16, col='17100c'); b.box((.05, 1.02, -.06), (.062, 1.04, .06), 'planks', '2a1a10', .003, bottom=True); b.box((-.012, -.27, -.035), (.02, -.13, .035), 'planks', '2a1a10', .01, bottom=True)
    [b.cyl((.06, 1.03, z), (.034, -.2, z), .0012, seg=3, layer='paint', col='e0e0d8', caps=False) for z in (-.02, -.012, -.004, .004, .012, .02)]; [b.cyl((0, y, s * .035), (0, y, s * .06), .007, seg=6, layer='paint', col='d8d4c0') for y in (-.24, -.2, -.16) for s in (1, -1)]; W('guitar', b)
    b = B(); grip(b, -.12, .16, .02, 'planks', '6a4a30')                       # садовый гном на палке
    with b.at(0, .14, 0):
        b.lathe([(.075, 0), (.08, .02), (.05, .03), (.085, .06), (.095, .14), (.075, .2), (.05, .22)], 'paint', '3a6a9a', 14); b.lathe([(.05, .2), (.066, .24), (.062, .29), (.045, .31)], 'plain', 'e0a888', 14); b.lathe([(.07, .285), (.072, .3), (.05, .38), (.018, .47), (0, .5)], 'paint', 'c0322a', 14)
        for i in range(7): a = (i - 3) * .32; b.cyl((sin(a) * .05, .25, cos(a) * .05), (sin(a) * .06, .13 + abs(i - 3) * .02, cos(a) * .1), .026, .008, 6, 'fabric', 'f0ece0')
        b.cyl((0, .262, .06), (0, .258, .082), .013, seg=8, col='d88a70'); [b.cyl((s * .024, .277, .055), (s * .024, .277, .061), .006, seg=6, col='101010') for s in (1, -1)]; b.box((-.09, .1, -.09), (.09, .125, .09), 'plain', '2a2018', .02, bottom=True)
        for s in (1, -1): b.cyl((s * .08, .17, 0), (s * .1, .08, .06), .024, .02, 7, 'paint', '3a6a9a'); b.box((s * .035 - .025, -.01, -.03), (s * .035 + .025, .025, .08), 'plain', '3a2618', .012, bottom=True)
    W('gnome', b)
    b = B()                                                                  # мороженый тунец
    T = [(-.14, .012, .05), (-.08, .014, .022), (.0, .03, .036), (.12, .055, .075), (.3, .07, .1), (.48, .062, .088), (.62, .04, .055), (.7, .012, .015)]; m = 12; V, N = [], []
    for y, rx, rz in T:
        for i in range(m + 1): a = 2 * pi * i / m; V.append((rx * cos(a), y, rz * sin(a))); N.append((cos(a) / max(rx, .01), .3, sin(a) / max(rz, .01)))
    col = np.array([C('3a5670') if v[2] < -.01 else C('c8d4da') for v in V]); b.add(V, N, [(i % (m + 1) / m, v[1]) for i, v in enumerate(V)], [((j + 1) * (m + 1) + i, (j + 1) * (m + 1) + i + 1, j * (m + 1) + i + 1, j * (m + 1) + i) for j in range(len(T) - 1) for i in range(m)], 'paint', col)
    for q in ([(0, -.14, 0), (0, -.27, -.13), (0, -.17, -.02)], [(0, -.14, 0), (0, -.27, .13), (0, -.17, .02)], [(0, .36, -.09), (0, .18, -.17), (0, .24, -.08)], [(0, .22, .08), (0, .06, .15), (0, .12, .06)]): [b.add(q, [(s, 0, 0)] * 3, [(0, 0)] * 3, [(0, 1, 2)[::s]], 'paint', '2f4a62') for s in (1, -1)]
    [b.cyl((s * .034, .6, -.012), (s * .042, .6, -.012), .011, seg=8, col='101418') for s in (1, -1)]; [b.lathe([(0, 0)]) for _ in ()]
    for i in range(7): a = i * .9; b.box((.05 * cos(a) - .02, .15 + i * .06, .075 * sin(a) - .02), (.05 * cos(a) + .025, .2 + i * .06, .075 * sin(a) + .025), 'plain', 'e4f2f8', .012, bottom=True)
    W('tuna', b)
    b = B(); b.cyl((0, -.3, 0), (0, 1.15, 0), .02, seg=8, layer='rust', col='9a9a98')                 # знак «СТОП»
    O = [(.24 * cos(pi / 8 + i * pi / 4), .98 + .24 * sin(pi / 8 + i * pi / 4)) for i in range(8)]
    for sg, col in ((1, 'b8241c'), (-1, '8a8a88')): V = [(sg * .028, y, z) for z, y in O]; f = np.cross(np.subtract(V[1], V[0]), np.subtract(V[2], V[0]))[0] * sg > 0; b.add(V, [(sg, 0, 0)] * 8, [(p[2], p[1]) for p in V], [tuple(range(8))[::1 if f else -1]], 'paint', col)
    for i in range(8): (z0, y0), (z1, y1) = O[i], O[(i + 1) % 8]; b.patch((-.028, y0, z0), (.056, 0, 0), (0, y1 - y0, z1 - z0), 'paint', 'e0dcd0', both=True)
    text(b, 'СТОП', .029, .93, 0, .14, 'paint', 'f0ece4', .004, 90); W('sign', b)

# ---------- бронепоезд ----------
def train():
    b = B()                                                                  # снегоочиститель-таран: ставится перед паровозом
    for sg in (1, -1):
        G = [[(sg * x * (1 - t * .15), .2 + 1.5 * t, 1.5 * (1 - x / 1.5) + .25 * t * t) for x in np.linspace(0, 1.5, 5)] for t in np.linspace(0, 1, 5)]
        for j in range(4):
            for i in range(4): p = np.array(G[j][i]); u = np.array(G[j][i + 1]) - p; v = np.array(G[j + 1][i]) - p; b.patch(p, u, v, 'rust', 'a83a2a' if (i + j) % 2 else '8a8a86', both=True)
        [b.box((sg * x - .04, .2, 1.5 * (1 - x / 1.5) - .1), (sg * x + .04, 1.6, 1.5 * (1 - x / 1.5) + .06), 'rust', '5a5a58', .01, bottom=True) for x in (.4, .8, 1.2)]
    b.cyl((0, .2, 1.52), (0, 1.75, 1.77), .06, seg=10, layer='rust', col='5a5a58'); b.box((-1.3, .5, -.3), (1.3, .75, .25), 'rust', '4a4a48', .03, bottom=True); b.meta = dict(noground=1); b.done('t_ram')
    b = B()                                                                  # бронелисты на борт вагона, 12 м
    for i in range(6):
        z = -5.9 + i * 2; h = [2.1, 1.9, 2.2, 2.0, 2.15, 1.95][i]; b.box((-.02, 1.3, z), (.06, 1.3 + h, z + 1.86), 'rust', ['8a8a86', '7a6a5a', '94948e'][i % 3], .015, .9, bottom=True); [b.cyl((.06, 1.3 + y, z + q), (.08, 1.3 + y, z + q), .035, seg=7, layer='rust', col='5a5a58') for y in (.15, h - .15) for q in (.15, 1.7)]; b.box((.05, 1.3 + h * .55, z + .6), (.075, 1.3 + h * .68, z + 1.25), 'plain', '121314', .004, bottom=True)
    b.meta = dict(noground=1); b.done('t_plate')
    b = B()                                                                  # огневая точка на крышу: мешки и спарка
    for k in range(3):
        for i in range(14 - k):
            a = 2 * pi * (i + k * .5) / (14 - k)
            with b.at(1.15 * cos(a), k * .2, .95 * sin(a), 90 - math.degrees(a)): b.box((-.28, 0, -.13), (.28, .22, .13), 'fabric', ['a89a72', '988a64', 'b0a27c'][(i + k) % 3], .08, bottom=True)
    b.lathe([(.3, 0), (.3, .08), (.09, .14), (.08, .75), (.16, .8), (.16, .9), (0, .92)], 'rust', '5a5c5a', 14); b.box((-.24, .86, -.4), (.24, 1.1, .3), 'paint', '4a5446', .04, bottom=True); [b.cyl((x, 1.0, .3), (x, 1.0, 1.35), .032, seg=9, layer='paint', col='2a2c2e') for x in (-.13, .13)]; [b.cyl((x, 1.0, .3), (x, 1.0, .75), .055, seg=9, layer='paint', col='3a3e3c') for x in (-.13, .13)]; b.box((-.5, .95, .3), (.5, 1.5, .34), 'rust', '6a6c66', .01, bottom=True); b.box((.24, .8, -.25), (.44, 1.05, .1), 'paint', '6a7048', .02, bottom=True); b.meta = dict(noground=1); b.done('t_gun')
    b = B()                                                                  # жилой вагон: труба, антенна, верёвка с бельём, цветы
    b.cyl((.8, 0, -3), (.8, 1.1, -3), .11, seg=10, layer='rust', col='5a5a58'); b.lathe([(0, 0)]); b.box((.66, 1.1, -3.14), (.94, 1.16, -2.86), 'rust', '4a4a48', .01, bottom=True); b.cyl((-.8, 0, 4.6), (-.8, 2.6, 4.6), .025, seg=6, layer='rust', col='9a9a98'); [b.cyl((-.8 - w, y, 4.6), (-.8 + w, y, 4.6), .012, seg=5, layer='rust', col='9a9a98') for y, w in ((2.5, .5), (2.2, .4), (1.9, .3))]
    [b.cyl((0, 0, z), (0, 1.3, z), .03, seg=6, layer='bark', col='8a7050') for z in (-1.8, 2.6)]; b.cyl((0, 1.28, -1.8), (0, 1.28, 2.6), .008, seg=4, layer='plain', col='d8d0c0')
    for z, w, h, col in ((-1.5, .5, .6, 'd8d4c8'), (-.8, .4, .7, 'a84a3a'), (-.2, .6, .5, '5a7a94'), (.6, .35, .75, 'd8b85a'), (1.2, .5, .6, 'e0dcd0'), (1.9, .4, .5, '6a8a5a')): b.patch((0, 1.27, z), (0, 0, w), (.04, -h, 0), 'fabric', col, both=True)
    b.box((-.9, 0, -4.8), (-.3, .3, -3.8), 'planks', '8a6a48', .02, bottom=True); [b.lathe([(0, 0)]) for _ in ()]; [b.box((-.85 + (i % 2) * .28, .28, -4.7 + i * .16), (-.65 + (i % 2) * .28, .5 + .06 * (i % 3), -4.55 + i * .16), 'fabric', ['7f9a55', '5f7d44', 'c05a4a'][i % 3], .05, bottom=True) for i in range(6)]; b.meta = dict(noground=1); b.done('t_home')

# ---------- места ----------
def places():
    b = B(); b.box((-1.3, 0, -1.3), (1.3, .28, 1.3), 'concrete', '9a978c', .06); b.lathe([(.95, .28), (.98, .42), (.9, .46), (.85, .4), (0, .4)], 'rust', '6a6c68', 24)        # люк
    with b.at(0, .44, -.85, 0, 1, -62): b.lathe([(.88, -.05), (.92, 0), (.88, .1), (.5, .16), (0, .18)], 'rust', '7f8a72', 24); b.tube([(.26 * cos(a), .27, .26 * sin(a) + .85 - .85) for a in np.linspace(0, 2 * pi, 15)], .026, 6, 'rust', 'b8a040'); [b.cyl((0, .27, 0), (.26 * cos(a), .27, .26 * sin(a)), .018, seg=5, layer='rust', col='b8a040') for a in (0, 2.09, 4.19)]
    b.cyl((0, .405, 0), (0, .41, 0), .82, seg=22, col='050606'); [b.cyl((x, .1, .5), (x, .75, .62), .028, seg=6, layer='rust', col='c0a040') for x in (-.24, .24)]; b.cyl((-.24, .75, .62), (.24, .75, .62), .028, seg=6, layer='rust', col='c0a040'); b.cyl((-1.05, .28, 1.05), (-1.05, 1.3, 1.05), .03, seg=6, layer='rust', col='6a6a68'); b.box((-1.35, 1.0, 1.02), (-.75, 1.4, 1.06), 'paint', 'd0a83a', .01, bottom=True); text(b, 'НЕ ВХОДИТЬ', -1.05, 1.17, 1.065, .09, 'paint', '1a1a1a', .004); b.meta = dict(r=1.2); b.done('hatch')
    b = B(); b.box((-.5, 0, -.45), (.5, 1.35, .42), 'rust', '5a6a62', .05); b.box((-.43, .08, .4), (.43, 1.27, .5), 'paint', '6a7c72', .03, bottom=True); b.cyl((0, .8, .5), (0, .8, .54), .13, seg=20, layer='rust', col='b8b8b0'); b.cyl((0, .8, .54), (0, .8, .57), .05, seg=12, layer='rust', col='8a8a84'); [b.cyl((.2 + .11 * cos(a), .48, .56), (.2 - .11 * cos(a), .48 + .22 * sin(a), .56), .014, seg=6, layer='rust', col='c8c8c0') for a in (0, 1.05, 2.1)]; b.box((-.46, .2, .47), (-.42, .45, .53), 'rust', '4a4a48', .01, bottom=True); b.box((-.46, .9, .47), (-.42, 1.15, .53), 'rust', '4a4a48', .01, bottom=True); b.meta = dict(r=.6); b.done('safe')
    b = B(); n = 20                                                          # бойцовская яма: сетка, шины, прожекторы. Вход с +Z
    for i in range(n):
        a = 2 * pi * (i + .5) / n + pi / 2; 
        if i in (0, n - 1): continue
        x, z = 7 * cos(a), 7 * sin(a)
        with b.at(x, 0, z): b.cyl((0, 0, 0), (0, 2.3, 0), .05, seg=7, layer='rust', col='6a6660'); b.lathe([(.18, .02), (.34, 0), (.38, .06), (.38, .18), (.34, .24), (.18, .22), (.17, .1), (.18, .02)], 'plain', ['262627', 'a83a2a', 'd0ccc0'][i % 3], 12)
        if i < n - 2:
            a2 = 2 * pi * (i + 1.5) / n + pi / 2; p, q = np.array([x, 0, z]), np.array([7 * cos(a2), 0, 7 * sin(a2)]); b.patch(p + (0, .28, 0), q - p, (0, .95, 0), 'corrug', ['8a6a50', '7a8078', '96684a'][i % 3], both=True); [b.cyl(p + (0, y, 0), q + (0, y, 0), .012, seg=4, layer='rust', col='8a8a86') for y in (1.5, 1.8, 2.1)]
    for a in (.8, 2.35, 3.95, 5.5):
        x, z = 7.7 * cos(a), 7.7 * sin(a); b.cyl((x, 0, z), (x, 4.6, z), .08, .06, 8, 'rust', '5a5a58')
        with b.at(x, 4.5, z, -math.degrees(a) - 90, 1, 35): b.box((-.5, -.2, -.1), (.5, .2, .1), 'paint', '2a2c2e', .03, bottom=True); [b.cyl((k, 0, .1), (k, 0, .13), .15, seg=12, layer=LAMP, col='fff0c8') for k in (-.25, .25)]
    for sg in (1, -1): b.box((sg * 1.35 - .12, 0, 6.85), (sg * 1.35 + .12, 3.2, 7.1), 'planks', '6a4a30', .03)
    b.box((-1.7, 3.0, 6.8), (1.7, 3.7, 7.15), 'planks', '7a5636', .03, bottom=True); text(b, 'ЯМА', 0, 3.12, 7.16, .5, 'paint', 'c0281e', .03); b.meta = dict(r=7.4); b.done('arena')
    b = B()                                                                  # летний экран
    for x in (-4, -1.4, 1.4, 4): b.cyl((x, 0, -.5), (x, 5.6, 0), .1, seg=8, layer='bark', col='8a7050'); b.cyl((x, 0, -2.2), (x, 3.6, -.15), .07, seg=7, layer='bark', col='7a6248')
    b.box((-4.4, 1.6, 0), (4.4, 5.9, .12), 'planks', '4a4038', .03, bottom=True); b.box((-4.15, 1.8, .12), (4.15, 5.7, .15), 'fabric', 'f2f0e8', .01, bottom=True); b.box((-4.4, 5.9, -.05), (4.4, 6.0, .3), 'planks', '6a5a48', .02, bottom=True); b.meta = dict(box=[8.8, 1.2]); b.done('screen')
    b = B(); [b.cyl((.3 * cos(a), 0, .3 * sin(a)), (.05 * cos(a), .95, .05 * sin(a)), .022, seg=6, layer='rust', col='3a3c3e') for a in (.5, 2.6, 4.7)]; b.box((-.16, .95, -.35), (.16, 1.3, .3), 'paint', '4a5a54', .03, bottom=True); b.cyl((0, 1.15, .3), (0, 1.15, .52), .07, .085, 12, 'rust', 'a8a8a4'); b.cyl((0, 1.15, .52), (0, 1.15, .53), .07, seg=12, layer=LAMP, col='fff4d8')
    for z, y in ((-.28, 1.55), (.18, 1.6)): b.cyl((-.06, y, z), (.0, y, z), .24, seg=20, layer='rust', col='6a6e6c'); b.cyl((-.05, y, z), (-.01, y, z), .2, seg=18, col='1c1512')
    b.meta = dict(r=.4); b.done('projector')
    b = B(); b.box((-1.5, 0, -.5), (1.5, .95, .5), 'planks', '3f3448', .04); b.box((-1.6, .95, -.6), (1.6, 1.03, .6), 'planks', '5a4a62', .02, bottom=True); [b.cyl((x, 0, -.9), (x, 2.6, -.9), .05, seg=7, layer='bark', col='5a4a40') for x in (-1.5, 1.5)]; [b.cyl((x, 0, .7), (x, 2.3, .7), .05, seg=7, layer='bark', col='5a4a40') for x in (-1.5, 1.5)]            # лавка воспоминаний
    for i in range(6): b.patch((-1.7 + i * .5667, 2.65, -1.0), (.5667, 0, 0), (0, -.35, 1.9), 'fabric', '5a3a6a' if i % 2 else '3a2c4a', both=True)
    for i in range(9): x = -1.3 + i * .32; h = .2 + .06 * (i % 3); b.lathe([(0, 0)]); b.cyl((x, 1.03, -.1 + .22 * (i % 2)), (x, 1.03 + h, -.1 + .22 * (i % 2)), .09, seg=12, layer=LAMP, col=['a0e0ff', 'ffd090', 'e0a0ff', 'a0ffc0'][i % 4]); b.cyl((x, 1.03 + h, -.1 + .22 * (i % 2)), (x, 1.07 + h, -.1 + .22 * (i % 2)), .075, seg=10, layer='bark', col='a07a50')
    b.box((-.75, 1.5, -.95), (.75, 2.0, -.9), 'planks', '2a2030', .01, bottom=True); text(b, 'ПАМЯТЬ', 0, 1.66, -.895, .26, LAMP, 'd8b0ff', .02); b.meta = dict(box=[3.2, 1.8]); b.done('memstall')
    b = B(); b.box((-1.3, 0, -1), (1.3, .12, 1), 'concrete', '9a968c', .02); b.box((-1.2, .12, -.9), (1.2, 2.5, .9), 'paint', '5a8a94', .04, .9); b.box((-1.35, 2.5, -1.05), (1.35, 2.72, 1.15), 'paint', 'd8d4c4', .04, bottom=True); b.box((-1.0, 1.1, .88), (1.0, 2.1, .93), GLASS, '26323a', .01, bottom=True); b.box((-1.05, 1.0, .9), (1.05, 1.06, 1.2), 'rust', 'b8b8b4', .015, bottom=True); text(b, 'СОЮЗПЕЧАТЬ', 0, 2.55, 1.16, .16, 'paint', '9a2a22', .01)  # киоск
    for i in range(8): b.box((-.95 + i * .24, 1.15 + .42 * (i % 2), .935), (-.76 + i * .24, 1.42 + .42 * (i % 2), .945), 'paint', ['c8b890', 'b85a4a', '7a94a8', 'd8d0b8'][i % 4], .003, bottom=True)
    b.meta = dict(box=[2.6, 2.1], loot='store'); b.done('kiosk')
    b = B(); b.cyl((0, 1.25, -1.15), (0, 1.25, 1.15), .62, seg=24, layer='paint', col='d8a838', rings=3); [b.cyl((0, 1.25, z - .03), (0, 1.25, z + .03), .635, seg=24, layer='paint', col='b8862a') for z in (-.8, 0, .8)]; b.box((-.3, .45, -1.5), (.3, .62, 1.3), 'rust', '4a4a48', .03, bottom=True); b.cyl((0, .5, 1.3), (0, .45, 2.2), .04, seg=7, layer='rust', col='4a4a48'); b.lathe([(0, 0)])
    for sg in (1, -1):
        with b.at(sg * .7, .34, -.2, 0, 1, 0, -90 * sg): PR.tire(b, .34, .18)
        text(b, 'КВАС', sg * .62, 1.12, 0, .42, 'paint', '7a2a1e', .04, 90 * sg)
    b.box((-.35, .7, -1.75), (.35, .78, -1.15), 'rust', 'b8b8b4', .01, bottom=True); b.cyl((0, .95, -1.15), (0, .95, -1.35), .03, seg=7, layer='rust', col='c8b060'); [b.lathe([(0, 0)]) for _ in ()]; b.cyl((.2, .78, -1.5), (.2, .92, -1.5), .05, seg=9, layer=GLASS, col='a08050'); b.meta = dict(box=[1.7, 4.0], loot='food'); b.done('kvass')
    b = B()                                                                  # горка с домиком
    for x in (-.55, .55): [b.cyl((x, 0, z), (x, 2.7, z), .05, seg=7, layer='paint', col='b8443c') for z in (-1.1, 0)]; b.tube([(x * .8, 1.55, 0), (x * .8, .5, 1.7), (x * .8, .28, 2.4)], .04, 7, 'paint', '3a7a94'); b.tube([(x * .8, 0, -1.9), (x * .8, 1.5, -1.1)], .035, 7, 'paint', 'd8a838')
    b.box((-.6, 1.42, -1.15), (.6, 1.5, .05), 'planks', 'b08a58', .015, bottom=True); [b.patch((-.44, y0, z0), (.88, 0, 0), (0, y1 - y0, z1 - z0), 'rust', 'c8ccc8', both=True) for (y0, z0), (y1, z1) in (((1.5, 0), (.46, 1.7)), ((.46, 1.7), (.24, 2.4)))]; [b.box((-.44, y, -1.93 + y * .53), (.44, y + .05, -1.75 + y * .53), 'planks', 'b08a58', .01, bottom=True) for y in (.25, .55, .85, 1.15)]
    for sg in (1, -1): b.patch((sg * .75, 2.65, -1.3), (0, 0, 1.55), (-sg * .75, .5, 0), 'paint', '4a8a5a', both=True)
    b.meta = dict(box=[1.4, 4.2]); b.done('slide')

# ---------- протезы и личины ----------
def body_parts():
    b = B(); b.cyl((0, -.02, 0), (0, .1, 0), .052, .046, 12, 'fabric', '5a3a26'); b.cyl((0, .1, 0), (0, .13, 0), .05, seg=12, layer='rust', col='9a9a96'); b.tube([(0, .13, 0), (0, .2, 0), (.03, .26, 0), (.075, .28, 0), (.11, .25, 0), (.115, .2, 0), (.095, .17, 0)], .011, 7, 'rust', 'c8c8c4'); b.meta = dict(noground=1); b.done('p_hook')
    b = B(); b.cyl((0, -.02, 0), (0, .1, 0), .052, .046, 12, 'fabric', '3a3a3c'); b.cyl((0, .1, 0), (0, .15, 0), .045, seg=12, layer='rust', col='7a7a78'); blade(b, .14, .62, .055, .012, .3); b.meta = dict(noground=1); b.done('p_blade')
    b = B(); b.cyl((0, -.02, 0), (0, .09, 0), .054, .05, 12, 'paint', 'd8a83a'); b.box((-.045, .09, -.02), (.045, .18, .02), 'rust', 'a8aaa8', .012, bottom=True)
    for i, x in enumerate((-.033, -.011, .011, .033)): b.tube([(x, .18, 0), (x, .225, .008), (x, .262, .03)], .0095, 6, 'rust', 'c8cac8'); b.cyl((x - .01, .182, 0), (x + .01, .182, 0), .013, seg=7, layer='paint', col='3a3c3e')
    b.tube([(.045, .11, .01), (.075, .15, .03), (.07, .19, .05)], .0105, 6, 'rust', 'c8cac8'); b.cyl((0, .135, .02), (0, .135, .028), .016, seg=10, layer=LAMP, col='70e0ff'); b.meta = dict(noground=1); b.done('p_servo')
    b = B()                                                                  # череп оленя с рогами
    b.lathe([(.1, .1), (.125, .02), (.12, -.05)], 'plain', 'd8ceb4', 16); b.lathe([(0, .15), (.07, .14), (.1, .1)], 'plain', 'd8ceb4', 16); b.cyl((0, .02, .1), (0, -.12, .27), .075, .035, 10, 'plain', 'd8ceb4'); b.cyl((0, -.11, .255), (0, -.13, .28), .03, seg=8, col='2a1e18'); [b.cyl((s * .058, .01, .125), (s * .066, .01, .16), .026, seg=9, col='120c0a') for s in (1, -1)]
    for s in (1, -1):
        M_ = [(s * .06, .13, .02), (s * .16, .3, -.04), (s * .3, .42, -.08), (s * .36, .62, -.04), (s * .3, .78, .04)]; [b.cyl(p, q, .02 - i * .003, .017 - i * .003, 7, 'bark', 'b8a080') for i, (p, q) in enumerate(zip(M_[:-1], M_[1:]))]; [b.cyl(M_[i], np.array(M_[i]) + v, .012, .003, 6, 'bark', 'b8a080') for i, v in ((1, (s * .02, .14, .1)), (2, (s * .16, .1, .05)), (3, (s * .13, .1, -.03)))]
    b.meta = dict(noground=1); b.done('z_antler')
    b = B(); V = [(.112 * sin(a) * (1 - .15 * max(0, -t)), .055 + t * .075, .118 * cos(a) + .012) for t in np.linspace(-1, 1, 7) for a in np.linspace(-1.35, 1.35, 13)]                                   # заросшие глаза слепого: наплыв грибницы
    N = [norm((v[0], .1, v[2])) for v in V]; V = [np.array(v) + n * (.014 + .02 * R.random()) for v, n in zip(V, N)]; b.add(V, N, [(v[0] * 4, v[1] * 4) for v in V], [(j * 13 + i, j * 13 + i + 1, (j + 1) * 13 + i + 1, (j + 1) * 13 + i) for j in range(6) for i in range(12)], 'bark', 'c8b89a')
    for i in range(9): a = -1.2 + i * .3; y = R.uniform(-.0, .12); p = np.array([.12 * sin(a), y, .125 * cos(a) + .012]); b.cyl(p, p + (sin(a) * .05, .03, cos(a) * .05), .008, .02, 7, 'plain', 'd88a5a')
    for s in (1, -1): b.lathe([(0, 0)]); [b.patch((s * .11, .02, -.03), (s * .1 * cos(k), .06 * sin(k) + .1, -.05), (0, -.12, -.02), 'plain', 'b09a80', both=True) for k in (0., .5)]
    b.meta = dict(noground=1); b.done('z_blind')

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for f in (niva, muscle, ambul, ice, silly, train, places, body_parts): f(); print('OK', f.__name__, len(kit.OUT))
    print('tris', sum(len(f) - 2 for _, b in kit.OUT for f in b.f), sorted(((sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT), reverse=True)[:12])
    bake_and_save(a[0], 'fast' in a)
