# Новый год: гирлянды, шары, мишура, венок, сосульки, звезда, снеговик с автоматом, растяжка, свечи, колпак, мешок, салат, сапог.
# Мигание: у гирлянд и шаров по две сетки, A и B, горят по очереди. blender -b -t 2 --factory-startup -P tools/blender/feast.py -- C:/zombi-game/game/3d/kit46
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, numpy as np
import kit
from kit import B, C, LAMP, bake_and_save
from buildings import text
from herd import orb, V, mix, unit
from math import sin, cos, pi
COL = ('ff4030', 'ffc030', '40c860', '4090ff', 'e060e0'); OFF = {'ff4030': '6a1c16', 'ffc030': '6a4c14', '40c860': '1c5a2c', '4090ff': '1c3c70', 'e060e0': '5c2460'}
def bulb(b, p, col, on, r=.048): b.cyl((p[0], p[1] + r * .9, p[2]), (p[0], p[1] + r * 1.9, p[2]), r * .42, r * .5, 6, 'paint', '1c3020'); orb(b, p, r, col if on else OFF[col], 8, LAMP if on else 'paint', (.85, 1.2, .85))
def string(n='ny_str', L=1., k=5, sag=.07):
    for v, s in enumerate('AB'):
        b = B(); P = [(-L / 2 + L * i / 10, -sag * sin(pi * i / 10), 0) for i in range(11)]; b.tube(P, .006, 5, 'paint', '1a2a1c')
        for i in range(k): x = -L / 2 + L * (i + .5) / k; bulb(b, (x, -sag * sin(pi * (i + .5) / k) - .07, .0), COL[i % 5], i % 2 == v)
        b.meta = dict(noground=1); b.done(n + s)
def balls():
    """Шары, бусы и звезда на стройочную ёлку: конус радиусом 1.55 внизу, высотой 5.7"""
    for v, s in enumerate('AB'):
        b = B(); r = random.Random(3 + v)
        for i in range(46):
            t = .10 + .80 * (i + v * .5) / 46; a = i * 2.4 + v; y = .75 + t * 4.6; w = 1.72 * (1 - t) ** .9 + .10; p = (cos(a) * w, y, sin(a) * w); c = COL[(i + v) % 5]
            if i % 3 == 0: orb(b, p, .085, c, 12, 'paint'); b.cyl((p[0], y + .08, p[2]), (p[0], y + .13, p[2]), .02, .016, 6, 'rust', 'd0c080')
            else: bulb(b, p, c, i % 2 == v, .045)
        if not v:
            P = []
            for i in range(150): t = i / 149; a = t * 6.28 * 5.5; w = 1.75 * (1 - t) ** .9 + .12; P.append((cos(a) * w, .7 + t * 4.6 - .05 * abs(sin(i * .9)), sin(a) * w))
            b.tube(P, .02, 5, 'paint', 'e8c84a')
        star(b, (0, 5.95, 0), .32, v == 0); b.meta = dict(noground=1); b.done('ny_tree' + s)
def star(b, c, R, on=True):
    c = V(*c); n = 10; P = [c + V(sin(i * pi / 5) * R * (1 if i % 2 == 0 else .42), cos(i * pi / 5) * R * (1 if i % 2 == 0 else .42), 0) for i in range(n)]
    for z in (1, -1): t = c + V(0, 0, R * .24 * z); [b.add([t, P[i], P[(i + 1) % n]], [unit(np.cross(P[i] - t, P[(i + 1) % n] - t)) * (1 if np.cross(P[i] - t, P[(i + 1) % n] - t)[2] * z > 0 else -1)] * 3, [(0, 0)] * 3, [(0, 1, 2) if np.cross(P[i] - t, P[(i + 1) % n] - t)[2] * z > 0 else (0, 2, 1)], LAMP if on else 'paint', 'ffd040' if on else 'c89020') for i in range(n)]
def fir(b, p, d, L, r, col=None):
    d = unit(V(*d)); p = V(*p); u = unit(np.cross(d, V(.3, 1, .2))); w = np.cross(d, u)
    for i in range(int(L * 260)): t = r.random() * L; a = r.uniform(0, 6.28); n = u * cos(a) + w * sin(a); q = p + d * t; b.cyl(q, q + (d * .7 + n) * r.uniform(.045, .075), .0035, .001, 3, 'plain', col or r.choice(('1e4a26', '2a5c30', '173c1e')), caps=False)
def wreath():
    b = B(); r = random.Random(2)
    for i in range(26): a = 6.283 * i / 26; fir(b, (cos(a) * .24, sin(a) * .24, .03), (-sin(a), cos(a), 0), .075, r)
    for i in range(9): a = 6.283 * i / 9 + .2; orb(b, (cos(a) * .24, sin(a) * .24, .085), .024, ('d02a20', 'e8c040')[i % 2], 10)
    for s in (1, -1): b.cyl((0, -.25, .09), (s * .13, -.20, .10), .02, .045, 8, 'fabric', 'c0241c'); b.cyl((0, -.25, .09), (s * .07, -.42, .09), .018, .03, 6, 'fabric', 'a81e18')
    orb(b, (0, -.25, .1), .032, 'c0241c', 10, 'fabric'); b.meta = dict(noground=1); b.done('ny_wreath')
def ice():
    b = B(); r = random.Random(5)
    for i in range(13): x = -.48 + i * .08; l = r.uniform(.08, .30); b.cyl((x, 0, 0), (x + r.uniform(-.01, .01), -l, 0), r.uniform(.014, .024), .001, 7, kit.CLEAR if 0 else 'paint', 'd8ecf8', caps=False)
    for i in range(4): orb(b, (-.36 + i * .24, -.03, .02), .018, 'a8dcff', 7, LAMP)
    b.meta = dict(noground=1); b.done('ny_ice')
def tinsel():
    b = B(); r = random.Random(6)
    for i in range(130): x = r.uniform(-.5, .5); y = -.08 * sin((x + .5) * pi); a = r.uniform(0, 6.28); d = V(r.uniform(-.3, .3), cos(a), sin(a)); p = V(x, y, 0); b.cyl(p, p + d * r.uniform(.04, .07), .005, .002, 3, 'paint', r.choice(('e8c84a', 'f0dc80', 'd8a830', 'fff0b0')), caps=False)
    b.meta = dict(noground=1); b.done('ny_tinsel')
def starpole(): b = B(); b.cyl((0, 0, 0), (0, .7, 0), .03, .025, 8, 'rust', '5a5a5a'); star(b, (0, 1.1, 0), .48); b.meta = dict(noground=1); b.done('ny_star')
def snowgun():
    b = B(); r = random.Random(9)
    for y, R in ((.42, .50), (1.12, .37), (1.62, .26)): orb(b, (0, y, 0), R, 'eef4fa', 22, 'plain', (1, .94, 1))
    for s in (1, -1): orb(b, (s * .09, 1.68, .225), .026, '14100e', 8); b.cyl((s * .33, 1.24, .02), (s * .42, 1.02, .34), .022, .016, 6, 'bark', '5a4028')
    b.cyl((0, 1.60, .24), (.02, 1.58, .46), .03, .004, 8, 'paint', 'e87a28'); [orb(b, (sin(a) * .13, 1.50 - cos(a) * .035, .222), .014, '1a1614', 6) for a in np.linspace(-.9, .9, 6)]; [orb(b, (0, y, .37 - (y - 1.1) ** 2 * .6), .022, '1a1614', 7) for y in (1.0, 1.14, 1.28)]
    b.lathe([(.0, 1.80), (.27, 1.80), (.285, 1.86), (.27, 1.95), (.2, 2.02), (0, 2.05)], 'paint', '4a5a34', 20); b.lathe([(.275, 1.80), (.30, 1.82), (.275, 1.85)], 'paint', '3a4a28', 20); star(b, (0, 1.91, .285), .055, 0)
    for i in range(60): a = i / 60 * 6.283; b.cyl((cos(a) * .27, 1.40 + .02 * sin(a * 3), sin(a) * .27), (cos(a + .12) * .27, 1.40 + .02 * sin(a * 3 + .4), sin(a + .12) * .27), .045, .045, 6, 'fabric', 'b02a22' if i // 5 % 2 else 'e8e0d0', caps=False)
    b.cyl((.18, 1.38, .22), (.24, .98, .36), .05, .04, 7, 'fabric', 'b02a22')
    # автомат: из палок, трубы и надежды
    b.box((-.52, 1.00, .36), (.10, 1.09, .42), 'planks', '7a5232', .015); b.cyl((-.5, 1.06, .39), (-1.0, 1.10, .39), .018, .018, 8, 'rust', '5a5c60'); b.box((-.30, .80, .365), (-.20, 1.01, .415), 'rust', '4a4c50', .01); b.box((.08, .94, .365), (.36, 1.08, .415), 'planks', '6a4426', .02); b.cyl((-.06, 1.00, .39), (-.02, .86, .39), .018, .02, 6, 'planks', '6a4426')
    b.meta = dict(r=.55); b.done('snowgun')
def banner():
    b = B(); W = 3.0
    for s in (1, -1): b.cyl((s * W, 0, 0), (s * W, 3.25, 0), .07, .055, 10, 'bark', '7a5c3c'); b.cyl((s * W, 3.2, 0), (s * W, 3.35, 0), .09, .02, 8, 'plain', 'eef4fa')
    n = 30; P, F = [], []
    for j in range(2):
        for i in range(n + 1): x = -W + 2 * W * i / n; P.append((x, 3.0 - j * .75 - .16 * (1 - (x / W) ** 2), .05 * sin(i * .8 + j)))
    F = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]; [b.add(P, [(0, 0, g)] * len(P), [(0, 0)] * len(P), F if g < 0 else [f[::-1] for f in F], 'fabric', 'b8261e') for g in (1, -1)]
    for z, ry in ((.085, 0), (-.085, 180)): text(b, 'С НОВЫМ, ЕЩЁ ЖИВЫМ ГОДОМ!', 0, 2.42, z, .335, 'paint', 'f8f0dc', .02, ry)
    b.meta = dict(box=[6.2, .3]); b.done('nybanner')
def poles():
    b = B(); W = 2.4
    for s in (1, -1): b.cyl((s * W, 0, 0), (s * W, 2.9, 0), .06, .05, 9, 'bark', '7a5c3c')
    b.meta = dict(box=[5.0, .3]); b.done('nygar')
def candles():
    b = B(); b.box((-.24, 0, -.05), (.24, .02, .05), 'planks', '7a5232', .01)
    for x, h in ((-.15, .12), (0, .17), (.15, .10)): b.cyl((x, .02, 0), (x, .02 + h, 0), .022, .02, 9, 'plain', 'f0e6cc'); orb(b, (x, .045 + h, 0), .016, 'ffb040', 7, LAMP, (.7, 1.6, .7))
    b.meta = dict(noground=1); b.done('ny_candle')
def hat():
    """Колпак: опушка, красный конус, заломленный набок, помпон. Оси шапок: ноль у лба, верх +Y"""
    b = B(); r = random.Random(4); a, c, z0 = .100, .124, -.02
    P, N, K = [], [], []; m, n = 14, 28
    for j in range(m + 1):
        t = j / m; w = max(.09, (1 - t) ** .85); y = .02 + .27 * t ** .82; off = V(.10 * t ** 2.2, 0, -.05 * t ** 2)
        for i in range(n + 1): q = 6.2832 * i / n; P.append(V(cos(q) * a * w * 1.02, y + .006 * sin(q * 5 + j), z0 + sin(q) * c * w * 1.02) + off); N.append(unit(V(cos(q), .45, sin(q))))
    W = n + 1; b.add(P, N, [(p[0] * 3, p[1] * 3) for p in P], [(j * W + i, (j + 1) * W + i, (j + 1) * W + i + 1, j * W + i + 1) for j in range(m) for i in range(n)], 'fabric', 'b8201c')
    for i in range(520): q = r.uniform(0, 6.283); y = r.uniform(-.012, .035); p = V(cos(q) * a * 1.03, y, z0 + sin(q) * c * 1.03); d = unit(V(cos(q), r.uniform(-.5, .5), sin(q)) + V(r.uniform(-.5, .5), 0, r.uniform(-.5, .5))); b.cyl(p, p + d * r.uniform(.016, .03), .005, .0015, 3, 'plain', r.choice(('f4f2ec', 'e8e4da', 'ffffff')), caps=False)
    e = P[-1]; orb(b, e, .026, 'f4f2ec', 10, 'plain')
    for i in range(150): d = unit(V(r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))); b.cyl(e + d * .018, e + d * .04, .004, .001, 3, 'plain', 'f8f6f0', caps=False)
    b.meta = dict(noground=1); b.done('z_nyhat')
def stuff():
    b = B(); r = random.Random(1); b.lathe([(0, 0), (.22, .02), (.30, .16), (.29, .34), (.20, .47), (.10, .53), (.15, .60), (.13, .62)], 'fabric', 'a8322a', 20); b.lathe([(.095, .52), (.115, .54), (.095, .56)], 'fabric', 'e8c84a', 14); b.meta = dict(noground=1); b.done('ny_sack')
    b = B(); b.lathe([(.05, 0), (.09, .0), (.16, .05), (.20, .12), (.19, .125), (.14, .06), (0, .05)], 'paint', 'e8e4da', 22); [b.box((x - .012, y, z - .012), (x + .012, y + .022, z + .012), 'plain', c, .003) for x, y, z, c in [(r.gauss(0, .06), .09 + r.uniform(0, .05), r.gauss(0, .06), r.choice(('f0e0a0', 'e8985a', '7ab04a', 'f4f0e4', 'd87a6a'))) for _ in range(170)]]; orb(b, (0, .10, 0), .15, 'f0ead4', 16, 'plain', (1, .30, 1)); b.meta = dict(noground=1); b.done('olivier')
    b = B(); b.cyl((0, .06, 0), (0, .42, -.02), .062, .078, 12, 'fabric', '2a2420'); orb(b, (0, .055, .09), .062, '241e1a', 12, 'fabric', (.9, .85, 2.0)); b.box((-.05, 0, -.06), (.05, .02, .20), 'paint', '141210', .008); b.meta = dict(noground=1); b.done('ny_boot')
    b = B(); b.cyl((0, -.28, 0), (0, .10, 0), .006, .006, 6, 'rust', '6a6a6a'); b.cyl((0, .10, 0), (0, .42, 0), .012, .012, 7, 'rust', '4a4a4c'); [b.cyl((0, .40, 0), V(0, .40, 0) + unit(V(r.gauss(0, 1), r.gauss(0, 1) + .4, r.gauss(0, 1))) * r.uniform(.05, .13), .004, .001, 3, LAMP, 'ffe080', caps=False) for _ in range(34)]; b.meta = dict(noground=1); b.done('sparkler')
if __name__ == '__main__':
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; kit.OUT.clear(); string(); balls(); wreath(); ice(); tinsel(); starpole(); snowgun(); banner(); poles(); candles(); hat(); stuff(); print({a: sum(len(f) - 2 for f in b.f) for a, b in kit.OUT}); bake_and_save(sys.argv[sys.argv.index('--') + 1], True, own=True)
