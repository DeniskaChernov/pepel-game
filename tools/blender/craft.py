# Старые постройки посёлка, собранные заново: колодец, склад, лоток, лесопилка, поле, турель, рынок, мельница, ткацкий станок, памятник.
# blender -b --factory-startup -P tools/blender/craft.py -- C:/zombi-game/game/3d/kit36 [fast]. Старых тёзок из прежних наборов убирает kit.GONE
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, random
import kit
from kit import B, LAMP, GLASS, RED, bake_and_save
sin, cos, pi = math.sin, math.cos, math.pi; NP = 'paint'; R = random.Random(34)
LIGHT = dict(planks=1.42, bark=1.8, brick=1.2, shingle=1.2, fabric=1.05); _o = kit.B.add
def _add(s, P, N, UV, F, layer, col): _o(s, P, N, UV, F, layer, np.minimum(1, np.asarray(kit.C(col)) * LIGHT.get(layer, 1)))
def light(on): kit.B.add = _add if on else _o
W1, W2, W3 = '9c8464', '8a7456', 'b09c7a'
def log(b, p, q, r=.09, col=W2, r1=None): b.cyl(p, q, r, r1 or r * .94, 11, 'bark', col); [b.cyl(np.array(a) + np.array(d) * .002, np.array(a) + np.array(d) * .006, r * .82, seg=11, layer='planks', col='d8b080') for a, d in ((p, np.array(p, float) - q), (q, np.array(q, float) - p))]
def plank(b, x0, x1, y, z, h=.14, t=.03, col=W1): b.box((x0, y, z - t / 2), (x1, y + h, z + t / 2), 'planks', col, .008, bottom=True)
def nails(b, P, r=.012): [b.cyl((x, y, z), (x, y, z + .008), r, seg=6, layer='rust', col='5a5c60') for x, y, z in P]
def sack(b, x, y, z, ry=0, col='c8b48a', w=.28, tie='7a3f30'):
    with b.at(x, y, z, ry): b.lathe([(0, 0), (w * .82, .015), (w * 1.02, .1), (w * .98, .3), (w * .62, .43), (w * .26, .48)], 'fabric', col, 14); b.lathe([(w * .26, .47), (w * .3, .5), (w * .27, .52)], 'fabric', tie, 12); b.lathe([(w * .26, .52), (w * .46, .6), (w * .4, .585), (0, .53)], 'fabric', col, 12)
def crate(b, x, y, z, w=.8, h=.6, d=.6, ry=0, col=W1, open_=0):
    with b.at(x, y, z, ry):
        n = max(2, round(h / .17)); s = h / n
        for i in range(n):
            c = (col, W3, W2)[(i + int(x * 9)) % 3]; [b.box((-w / 2, i * s + .008, q * d / 2 - .014), (w / 2, (i + 1) * s - .008, q * d / 2 + .014), 'planks', c, .006, bottom=True) for q in (-1, 1)]; [b.box((q * w / 2 - .014, i * s + .008, -d / 2), (q * w / 2 + .014, (i + 1) * s - .008, d / 2), 'planks', c, .006, bottom=True) for q in (-1, 1)]
        [b.box((i * (w / 2) - .035, 0, j * (d / 2) - .035), (i * (w / 2) + .035, h + .01, j * (d / 2) + .035), 'planks', '6e5a42', .008, bottom=True) for i in (-1, 1) for j in (-1, 1)]; nails(b, [(i * (w / 2 - .02), k * s + s / 2, d / 2 + .034) for i in (-1, 1) for k in range(n)], .009)
        if not open_: m = max(3, round(d / .16)); [b.box((-w / 2 - .02, h, -d / 2 + k * d / m + .006), (w / 2 + .02, h + .03, -d / 2 + (k + 1) * d / m - .006), 'planks', (W3, col)[k % 2], .006, bottom=True) for k in range(m)]
        else: b.box((-w / 2 + .02, .02, -d / 2 + .02), (w / 2 - .02, h * .55, d / 2 - .02), 'plain', '2a2018', .01)
def fruit(b, x0, x1, z0, z1, y, col, r=.045, n=26, squash=1.):
    for i in range(n):
        x, z = R.uniform(x0, x1), R.uniform(z0, z1); e = 1 - max(abs((x - (x0 + x1) / 2) / (x1 - x0)), abs((z - (z0 + z1) / 2) / (z1 - z0))) * 1.5
        with b.at(x, y + max(0, e) * .07, z, R.uniform(0, 360), R.uniform(.85, 1.15)): b.lathe([(0, -r * squash), (r * .7, -r * .7 * squash), (r, 0), (r * .72, r * .7 * squash), (.004, r * .92 * squash)], 'plain', col, 8)
def cloth(b, x0, x1, z0, z1, y0, y1, cols, sag=.1, n=10, fringe=.2):
    """Полосатый навес: провисает между опорами, по краю фестоны"""
    m = 6
    for i in range(n):
        a, c = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; col = cols[i % len(cols)]
        for k in range(m):
            t0, t1 = k / m, (k + 1) / m; Y = lambda t: y0 + (y1 - y0) * t - sag * 4 * t * (1 - t); b.patch((a, Y(t0), z0 + (z1 - z0) * t0), (c - a, 0, 0), (0, Y(t1) - Y(t0), (z1 - z0) * (t1 - t0)), 'fabric', col, 1, both=True)
        k = 1 if z0 > z1 else -1; q = [(a, y0, z0), (c, y0, z0), (c, y0 - fringe * .62, z0 + .015 * k), ((a + c) / 2, y0 - fringe, z0 + .02 * k), (a, y0 - fringe * .62, z0 + .015 * k)]; [b.add(q, [(0, 0, s)] * 5, [(p[0], p[1]) for p in q], [(0, 1, 2, 3, 4)] if s < 0 else [(4, 3, 2, 1, 0)], 'fabric', col) for s in (1, -1)]
def lantern(b, x, y, z): b.cyl((x, y + .2, z), (x, y + .36, z), .006, seg=4, col='2a2c2e'); b.cyl((x, y, z), (x, y + .03, z), .06, seg=10, layer='rust', col='3a3c3e'); b.cyl((x, y + .03, z), (x, y + .15, z), .043, .05, 10, LAMP, 'ffcf88'); b.lathe([(0, 0)]); b.cyl((x, y + .15, z), (x, y + .21, z), .075, .02, 10, 'rust', '3a3c3e'); [b.cyl((x + cos(a) * .058, y + .03, z + sin(a) * .058), (x + cos(a) * .058, y + .16, z + sin(a) * .058), .005, seg=4, col='2a2c2e') for a in (0, 1.57, 3.14, 4.71)]
def shingles(b, w, y0, z0, y1, z1, col=('8a5a42', '7a4c38', '96684c'), rows=7):
    """Скат из отдельных дранок: ряд ложится на ряд"""
    dy, dz = (y1 - y0) / rows, (z1 - z0) / rows; L = math.hypot(dy, dz); a = math.degrees(math.atan2(dy, abs(dz))); s = 1 if z0 > 0 else -1
    for k in range(rows):
        x = -w / 2 - (k % 2) * .12
        while x < w / 2:
            t = R.uniform(.24, .38); x1 = min(w / 2, x + t); xa = max(-w / 2, x)
            if x1 - xa > .05:
                with b.at(0, y0 + dy * k, z0 + dz * k, 0 if s > 0 else 180, 1, a): m = (xa, x1) if s > 0 else (-x1, -xa); b.box((m[0] + .006, -.012 + R.uniform(0, .008), -L * 1.28), (m[1] - .006, .018 + R.uniform(0, .012), R.uniform(-.02, .03)), 'shingle', R.choice(col), 0, bottom=True)
            x += t

def well():
    b = B(); r0, r1 = .92, .66
    for k in range(5):      # кольца из камней
        y = k * .17; n = 13
        for i in range(n):
            a = (i + (k % 2) * .5) / n * 360
            with b.at(sin(math.radians(a)) * .79, y, cos(math.radians(a)) * .79, a + R.uniform(-3, 3)): b.box((-.185, .004, -.13), (.185, .165, .12 + R.uniform(-.015, .03)), 'concrete', R.choice(('a8a296', '96907f', 'b4ac9c', '8a867c')), .035, 1.1, bottom=True)
    b.lathe([(.68, .1), (.68, .86)], 'concrete', '4a4a44', 22); b.cyl((0, .34, 0), (0, .35, 0), .66, seg=22, layer=GLASS, col='1c3a4a')
    for i in range(12):      # деревянный обод
        a = i * 30
        with b.at(sin(math.radians(a)) * .8, .85, cos(math.radians(a)) * .8, a): b.box((-.215, 0, -.15), (.215, .06, .15), 'planks', (W1, W3)[i % 2], .012, bottom=True)
    for s in (-1, 1): log(b, (s * .98, 0, 0), (s * .98, 2.1, 0), .075); b.box((s * .98 - .13, 0, -.13), (s * .98 + .13, .14, .13), 'concrete', '8e887c', .03); b.tube([(s * .98, 1.75, 0), (s * .8, 2.05, .3)], .035, 7, 'bark', W2); b.tube([(s * .98, 1.75, 0), (s * .8, 2.05, -.3)], .035, 7, 'bark', W2)
    log(b, (-1.2, 1.52, 0), (1.14, 1.52, 0), .055, W3); [b.lathe([(0, 0)]) for _ in ()]; b.cyl((-.4, 1.52, 0), (.4, 1.52, 0), .1, seg=12, layer='bark', col=W1)
    for i in range(9): b.lathe([(0, 0)]) if 0 else b.cyl((-.2 + i * .045, 1.52, 0), (-.165 + i * .045, 1.52, 0), .118, seg=12, layer='fabric', col=('c8b078', 'b89e68')[i % 2])
    b.tube([(1.14, 1.52, 0), (1.26, 1.52, 0), (1.27, 1.25, .1), (1.42, 1.25, .1)], .022, 7, 'rust', '6a6c70'); b.cyl((1.36, 1.25, .1), (1.5, 1.25, .1), .032, seg=9, layer='planks', col=W3)
    b.cyl((0, .95, .1), (0, 1.5, .1), .011, seg=5, layer='fabric', col='c8b078')      # ведро
    with b.at(0, .68, .1): b.lathe([(.001, 0), (.11, 0), (.15, .26), (.158, .27), (.14, .265), (.105, .02), (0, .02)], 'rust', '9aa0a4', 14); [b.lathe([(.12 + .13 * y, y - .012), (.128 + .13 * y, y), (.12 + .13 * y, y + .012)], 'rust', '5a5e62', 14) for y in (.07, .19)]; b.cyl((0, .2, 0), (0, .205, 0), .13, seg=12, layer=GLASS, col='2a4a5a'); b.tube([(-.15, .26, 0), (-.1, .4, 0), (0, .45, 0), (.1, .4, 0), (.15, .26, 0)], .008, 5, 'rust', '4a4c50')
    for s in (1, -1): shingles(b, 2.7, 1.98, .78 * s, 2.56, 0, rows=5)
    log(b, (-1.38, 2.6, 0), (1.38, 2.6, 0), .05, W2); [b.patch((q * 1.3, 2.02, -.7), (0, 0, 1.4), (0, 0, 0.001), 'planks', W2) for q in ()]
    for q in (-1, 1): P = [(q * 1.3, 2., -.7), (q * 1.3, 2.54, 0), (q * 1.3, 2., .7)]; b.add(P, [(q, 0, 0)] * 3, [(p[2] / 1.7, p[1] / 1.7) for p in P], [(0, 1, 2) if q < 0 else (2, 1, 0)], 'planks', W1); b.add(P, [(-q, 0, 0)] * 3, [(p[2] / 1.7, p[1] / 1.7) for p in P], [(2, 1, 0) if q < 0 else (0, 1, 2)], 'planks', W2)
    with b.at(-.75, 0, .95, 20): b.box((-.3, 0, -.14), (.3, .05, .14), 'planks', W1, .01); [b.box((x - .04, .05, -.12), (x + .04, .24, .12), 'planks', W2, .01) for x in (-.22, .22)]; b.box((-.34, .24, -.15), (.34, .29, .15), 'planks', W3, .012, bottom=True)
    with b.at(-.72, .29, .95): b.lathe([(.001, 0), (.09, 0), (.12, .2), (.112, .195), (.085, .02), (0, .02)], 'rust', '8a5a3a', 12)
    for i in range(9): a = R.uniform(0, 6.28); x, z = cos(a) * R.uniform(1., 1.2), sin(a) * R.uniform(1., 1.2); [b.tube([(x, 0, z), (x + cos(q) * .05, .12, z + sin(q) * .05), (x + cos(q) * .12, .2, z + sin(q) * .12)], .007, 3, 'fabric', '6a8a3a') for q in (0, 1.6, 3.2, 4.8)]
    b.meta = dict(r=.9); b.done('well')
def storage():
    b = B(); [b.box((-1.12, 0, z - .06), (1.12, .1, z + .06), 'planks', '6e5a42', .012, bottom=True) for z in (-.42, 0, .42)]; [b.box((-1.14 + i * .19, .1, -.5), (-.97 + i * .19, .135, .5), 'planks', (W1, W3, W2)[i % 3], .008, bottom=True) for i in range(12)]; Y = .135
    crate(b, -.62, Y, -.08, .86, .66, .66, 3, 'a89070'); crate(b, -.68, Y + .69, -.1, .62, .48, .52, -9, W3); crate(b, .28, Y, -.18, .72, .5, .5, -4, W1, 1)
    for i in range(7):      # банки в открытом ящике
        with b.at(.02 + (i % 4) * .17, Y + .3, -.3 + (i // 4) * .2): b.lathe([(0, 0), (.062, 0), (.066, .01), (.062, .02), (.062, .17), (.066, .18), (.058, .19), (0, .185)], 'rust', 'c0c4c8', 12); b.lathe([(.0635, .035), (.0635, .15)], 'plain', ('c8503c', 'd8a23a', '4a7a5a')[i % 3], 12)
    sack(b, .22, Y, .32, 10, w=.25); sack(b, -.3, Y, .36, 60, 'b8a078', .22); sack(b, -.05, Y + .02, .34, 0, 'd4c29a', .2)
    with b.at(.86, Y, -.12):      # бочка с обручами
        b.lathe([(0, 0), (.24, 0), (.285, .2), (.3, .4), (.285, .6), (.24, .8), (.225, .8), (.225, .77), (0, .77)], 'planks', '9c7048', 18); [b.lathe([(r - .002, y - .025), (r + .012, y - .02), (r + .012, y + .02), (r - .002, y + .025)], 'rust', '5a5c60', 18) for r, y in ((.262, .1), (.294, .27), (.294, .53), (.262, .7))]; b.cyl((0, .77, .12), (0, .81, .12), .03, seg=8, layer='planks', col=W2)
    b.tube([(-1.05 + cos(a) * .13, Y + .06 + i * .004, .34 + sin(a) * .13) for i, a in enumerate(np.arange(0, 6.28 * 4, .5))], .018, 5, 'fabric', 'c8b078')      # бухта верёвки
    [b.tube([(x, Y, .5), (x, Y + 1.45, .1 - .6)], .02, 6, 'bark', W2) for x in ()]
    with b.at(-.68, Y + 1.2, -.1, -9): b.box((-.24, 0, -.16), (.18, .16, .14), 'fabric', '5a6a48', .05); b.tube([(-.1, .16, 0), (-.03, .22, 0), (.04, .16, 0)], .012, 5, 'fabric', '3a4630'); lantern(b, .26, 0, .02)
    with b.at(.95, Y, .34, 24): b.box((-.17, 0, -.1), (.17, .34, .1), NP, '7a3a2e', .03); b.cyl((.09, .34, 0), (.09, .4, 0), .03, seg=9, layer='rust', col='3a3c3e'); b.tube([(-.12, .34, 0), (-.12, .4, 0), (.02, .4, 0), (.02, .34, 0)], .012, 5, NP, '7a3a2e'); [b.tube([(-.13, .06, q * .102), (.13, .28, q * .102)], .008, 4, NP, '5a2a22') for q in (-1, 1)]
    b.meta = dict(box=[2.2, 1]); b.done('storage')
def counter(b, w, d, h, col=W1, dark=W2):
    n = round(w / .2); [b.box((-w / 2 + i * w / n + .005, .06, d / 2 - .03), (-w / 2 + (i + 1) * w / n - .005, h - .05, d / 2), 'planks', (col, dark, W3)[(i * 7) % 3], .007, bottom=True) for i in range(n)]; [b.box((q * (w / 2 - .02) - .015, .06, -d / 2), (q * (w / 2 - .02) + .015, h - .05, d / 2), 'planks', dark, .007, bottom=True) for q in (-1, 1)]; [b.box((x - .045, 0, z - .045), (x + .045, h - .04, z + .045), 'planks', '6e5a42', .01) for x in (-w / 2, w / 2) for z in (-d / 2, d / 2)]
    [b.box((-w / 2 - .08, h - .04, -d / 2 - .05 + k * (d + .14) / 4 + .004), (w / 2 + .08, h, -d / 2 - .05 + (k + 1) * (d + .14) / 4 - .004), 'planks', (W3, col)[k % 2], .008, bottom=True) for k in range(4)]
def tray(b, x, y, z, w, d, col, r=.045, n=24, sq=1., tilt=14):
    with b.at(x, y, z, 0, 1, tilt): [b.box((-w / 2, 0, q * d / 2 - .01), (w / 2, .1, q * d / 2 + .01), 'planks', W3, .005, bottom=True) for q in (-1, 1)]; [b.box((q * w / 2 - .01, 0, -d / 2), (q * w / 2 + .01, .1, d / 2), 'planks', W3, .005, bottom=True) for q in (-1, 1)]; b.box((-w / 2, 0, -d / 2), (w / 2, .03, d / 2), 'planks', W2, .004); fruit(b, -w / 2 + .05, w / 2 - .05, -d / 2 + .05, d / 2 - .05, .07, col, r, n, sq)
def scales(b, x, y, z):
    with b.at(x, y, z): b.box((-.1, 0, -.07), (.1, .035, .07), NP, '3a5a6a', .012); b.cyl((0, .03, 0), (0, .3, 0), .014, seg=8, layer='rust', col='c8a24a'); b.tube([(-.17, .27, 0), (0, .31, 0), (.17, .27, 0)], .009, 6, 'rust', 'c8a24a'); [b.cyl((q * .17 + i * .05, .13, 0), (q * .17, .27, 0), .003, seg=3, col='c8a24a') for q in (-1, 1) for i in (-1, 1)]; [b.lathe([(0, 0)]) for _ in ()]; [b.cyl((q * .17, .12, 0), (q * .17, .135, 0), .06, .075, 12, 'rust', 'c8a24a') for q in (-1, 1)]
def stall():
    b = B(); w = 2.4
    [log(b, (x, 0, z), (x, h, z), .05, W2) for x in (-1.36, 1.36) for z, h in ((.86, 2.2), (-.86, 2.62))]; [log(b, (-1.46, y, z), (1.46, y, z), .035, W3) for y, z in ((2.18, .86), (2.6, -.86))]; [log(b, (x, 2.18, .9), (x, 2.62, -.9), .032, W3) for x in (-1.36, 1.36)]; [b.tube([(x, 1.75, .86), (x * .82, 2.16, .86)], .026, 6, 'bark', W2) for x in (-1.36, 1.36)]
    cloth(b, -1.6, 1.6, 1.08, -1.02, 2.2, 2.68, ('e8dcc0', '2f7a78'), .1, 12, .24); 
    with b.at(0, 0, .3): counter(b, w, .72, .92); [tray(b, x, .93, .02, .5, .5, c, r, n, q) for x, c, r, n, q in ((-.92, 'c8442e', .05, 26, .9), (-.36, 'd8a83a', .042, 34, 1.3), (.2, '5a8a3a', .06, 16, .9))]; scales(b, .72, .92, .02); b.box((.92, .92, -.2), (1.16, 1.02, .04), 'rust', '4a5a4a', .012); [b.cyl((.98 + i * .06, 1.02, -.08), (.98 + i * .06, 1.026, -.08), .022, seg=10, layer='rust', col='d8b048') for i in range(3)]
    [plank(b, -1.3, 1.3, y, -.84, .16, .03, (W1, W2, W3)[k % 3]) for k, y in enumerate((.3, .5, .7))]; b.box((-1.2, 1.2, -.86), (1.2, 1.24, -.6), 'planks', W1, .01, bottom=True)
    for i, c in enumerate(('8a5a3a', '4a7a8a', 'c8a24a', '7a8a4a', 'b86a4a', '5a6a8a')):      # банки на полке
        with b.at(-1. + i * .4, 1.24, -.73): b.lathe([(0, 0), (.06, 0), (.07, .02), (.07, .15), (.045, .19), (.045, .21), (0, .21)], GLASS, c, 12); b.lathe([(.05, .205), (.052, .235), (0, .24)], 'rust', 'b8a060', 12)
    [b.tube([(x, 2.5, -.6), (x, 2.12, -.6)], .006, 4, 'fabric', 'c8b078') or [b.lathe([(0, 0)]) for _ in ()] or b.cyl((x, 2.14, -.6), (x, 1.82, -.6), .035, .05, 9, 'fabric', c) for x, c in ((-.8, '8a4a34'), (-.6, '7a3f30'), (-.4, '9a5a40'))]; lantern(b, .95, 1.78, .7)
    crate(b, 1.12, 0, -.45, .5, .36, .42, 8, W3, 1); fruit(b, .92, 1.32, -.6, -.3, .32, 'a8743a', .06, 18); sack(b, .55, 0, -.5, 20, w=.24)
    with b.at(-1.62, 0, .9, 24): b.box((-.02, 0, -.28), (.02, .8, .28), 'planks', '2e3a34', .01, bottom=True); [b.box((.022, .2 + i * .14, -.2), (.026, .24 + i * .14, .2 - (i % 2) * .12), 'plain', 'e8e4d8', .002, bottom=True) for i in range(4)]
    b.meta = dict(box=[2.9, 1.8], light=[0, 2.0, .4]); b.done('stall')
def sawmill():
    b = B(); P = [(x, z) for x in (-2.25, 0, 2.25) for z in (-1.5, 1.35)]; [log(b, (x, 0, z), (x, 2.62 if z > 0 else 2.62, z), .085) for x, z in P]; [b.box((x - .15, 0, z - .15), (x + .15, .12, z + .15), 'concrete', '9a9488', .03) for x, z in P]; [log(b, (-2.6, 2.62, z), (2.6, 2.62, z), .075, W3) for z in (-1.5, 1.35)]
    for x in (-2.25, -.75, .75, 2.25): log(b, (x, 2.66, -1.9), (x, 3.42, -.07), .05, W1); log(b, (x, 2.66, 1.75), (x, 3.42, -.07), .05, W1); b.tube([(x, 2.62, -.07), (x, 3.42, -.07)], .035, 6, 'bark', W2) if abs(x) > 1 else None
    for s in (1, -1): shingles(b, 5.2, 2.66, 1.83 * s - .07, 3.48, -.07, ('9a7a58', '8a6a4a', 'a88862'), 7)
    log(b, (-2.66, 3.52, -.07), (2.66, 3.52, -.07), .055, W2); [b.tube([(x, 2.1, z), (x + (.42 if x <= 0 else -.42), 2.58, z)], .036, 6, 'bark', W2) for x, z in P]
    # станина, каретка, диск
    [b.box((-1.95, .5, z - .07), (1.95, .64, z + .07), 'rust', '5a6a5a', .012, bottom=True) for z in (-.32, .32)]; [b.box((x - .06, 0, z - .06), (x + .06, .5, z + .06), 'rust', '5a6a5a', .01) for x in (-1.8, -.6, .6, 1.8) for z in (-.32, .32)]; [b.cyl((x, .66, -.42), (x, .66, .42), .035, seg=9, layer='rust', col='a8acb0') for x in np.arange(-1.8, 1.81, .45)]
    n = 30; D = [(cos(i * pi / n) * (.44 if i % 2 else .49), .74 + sin(i * pi / n) * (.44 if i % 2 else .49)) for i in range(n * 2)]
    for q in (-1, 1): V = [(.2 + x, y, .008 * q) for x, y in D]; b.add(V, [(0, 0, q)] * len(V), [(x, y) for x, y in D], [tuple(range(len(V))) if q > 0 else tuple(range(len(V)))[::-1]], 'rust', 'd0d4d8')
    b.cyl((.2, .74, -.06), (.2, .74, .06), .1, seg=14, layer='rust', col='6a6c70'); log(b, (-1.7, .9, 0), (.05, .9, 0), .2, 'a88860'); b.box((.05, .72, -.2), (.06, 1.08, .2), 'planks', 'e0b880', .004); [b.box((.35, .7 + k * .055, -.2), (1.75, .745 + k * .055, .18), 'planks', ('dcb47c', 'd0a870')[k % 2], .005, bottom=True) for k in range(4)]
    b.box((-.05, .02, .55), (.62, .52, 1.05), NP, 'b8622e', .05); b.cyl((.62, .3, .8), (.72, .3, .8), .17, seg=16, layer='rust', col='4a4c50'); b.cyl((-.05, .34, .8), (-.12, .34, .8), .13, seg=14, layer='rust', col='3a3c3e'); [b.box((.02 + k * .1, .52, .62), (.07 + k * .1, .58, .98), 'rust', '3a3c3e', .01) for k in range(6)]; b.tube([(.1, .5, .62), (.1, 1.1, .6), (.12, 1.2, .55)], .035, 8, 'rust', '6a4a3a'); b.tube([(.67, .47, .8), (.24, .84, .07)], .012, 5, 'plain', '1c1e20'); b.tube([(.67, .13, .8), (.24, .64, .07)], .012, 5, 'plain', '1c1e20')
    for k, (y, m) in enumerate(((0, 5), (.27, 4), (.51, 3))): [log(b, (-1.6 + R.uniform(-.06, .06), .15 + y, 2.0 + i * .3 + k * .15 - .1), (.5 + R.uniform(-.06, .06), .15 + y, 2.0 + i * .3 + k * .15 - .1), .145, R.choice((W2, 'a08058', '7e6040'))) for i in range(m - 1)] if y < .5 else [log(b, (-1.5, .15 + y, 2.35), (.4, .15 + y, 2.35), .14, W2)]
    with b.at(1.75, 0, -.95, 0): [b.box((-.85, .06 + k * .06, -.42 + j * .22), (.55, .105 + k * .06, -.22 + j * .22), 'planks', ('e0bc88', 'd2aa74', 'dcb47c')[(k + j) % 3], .005, bottom=True) for k in range(9) for j in range(4)]; [b.box((x, 0, -.45), (x + .07, .06, .5), 'planks', W2, .008) for x in (-.7, .3)]
    for i in range(70): a, q = R.uniform(0, 6.28), R.uniform(0, 1) ** .6; b.lathe([(0, 0)]) if 0 else None
    with b.at(.25, 0, -.85): b.lathe([(0, .34), (.12, .29), (.34, .14), (.6, .02), (.66, 0)], 'gravel', 'e8c890', 16)      # опилки
    with b.at(-2.2, 1.5, 1.45): b.tube([(-.05, .3, 0), (.0, .33, 0), (.05, .3, 0)], .008, 4, 'rust', '4a4c50'); b.cyl((0, -.45, 0), (0, .32, 0), .017, seg=7, layer='planks', col=W3); b.box((-.02, .16, -.02), (.15, .3, .02), 'rust', 'a8acb0', .006, bottom=True)
    lantern(b, 0, 2.2, 1.35); b.meta = dict(box=[4.6, 3.4]); b.done('sawmill')
def field():
    b = B(); [b.box((-2.4, 0, -1.88 + i * .42), (2.4, .1, -1.6 + i * .42), 'gravel', ('6a4c34', '5e432e')[i % 2], .08, .8) for i in range(10)]; b.box((-2.5, -.01, -2.), (2.5, .035, 2.), 'gravel', '4e3826', .02, .8)
    for i in range(10):      # пшеница: стебель, лист, колос
        for j in range(25):
            x, z = -2.3 + j * .19 + R.uniform(-.06, .06), -1.74 + i * .42 + R.uniform(-.05, .05); h = R.uniform(.72, 1.02); a = R.uniform(0, 6.28); dx, dz = cos(a) * .1, sin(a) * .1; c = R.choice(('d8b45a', 'c8a04a', 'e0c070')); b.tube([(x, .06, z), (x + dx * .3, h * .6, z + dz * .3), (x + dx, h, z + dz)], .009, 3, 'fabric', 'b8a04a')
            with b.at(x + dx, h - .02, z + dz, R.uniform(0, 360), 1, 16): b.lathe([(0, 0), (.03, .03), (.042, .1), (.03, .19), (.0, .28)], 'fabric', c, 5)
            u = R.uniform(0, 6.28); b.add([(x, h * .35, z), (x + cos(u) * .1, h * .66, z + sin(u) * .1), (x + cos(u) * .045, h * .5, z + sin(u) * .045 + .02)], [(0, 1, 0)] * 3, [(0, 0), (.5, 1), (1, 0)], [(0, 1, 2), (2, 1, 0)], 'fabric', '9aa044') if j % 2 else None
    C4 = [(-2.6, -2.1), (2.6, -2.1), (2.6, 2.1), (-2.6, 2.1)]
    for (x0, z0), (x1, z1) in zip(C4, C4[1:] + C4[:1]):
        n = 4; [log(b, (x0 + (x1 - x0) * i / n, 0, z0 + (z1 - z0) * i / n), (x0 + (x1 - x0) * i / n + R.uniform(-.03, .03), .8 + R.uniform(-.05, .08), z0 + (z1 - z0) * i / n), .04, W2) for i in range(n)]
        if z0 == z1 == 2.1: continue
        [b.tube([(x0, y + R.uniform(-.03, .03), z0), ((x0 + x1) / 2, y + R.uniform(-.05, .02), (z0 + z1) / 2), (x1, y, z1)], .026, 6, 'bark', W3) for y in (.36, .66)]
    with b.at(1.35, 0, -.6, -30):      # пугало
        log(b, (0, 0, 0), (0, 1.75, 0), .035, W2); log(b, (-.62, 1.32, 0), (.62, 1.32, 0), .028, W2); b.lathe([(.05, .75), (.2, .78), (.19, 1.05), (.23, 1.3), (.1, 1.42), (.04, 1.45)], 'fabric', '6a4a7a', 14); [b.cyl((q * .16, 1.33, 0), (q * .52, 1.3, 0), .085, .075, 9, 'fabric', '6a4a7a') for q in (-1, 1)]; [b.cyl((q * .5 + q * i * .02, 1.3 + (i - 2) * .02, 0), (q * .7, 1.3 + (i - 2) * .06, (i - 2) * .02), .006, seg=3, layer='fabric', col='e0c070') for q in (-1, 1) for i in range(5)]
        b.lathe([(0, 1.44), (.09, 1.47), (.125, 1.57), (.1, 1.69), (0, 1.74)], 'fabric', 'd8c49a', 14); [b.cyl((q * .045, 1.6, .108), (q * .045, 1.6, .122), .017, seg=8, col='1c1a18') for q in (-1, 1)]; b.tube([(-.05, 1.53, .112), (0, 1.51, .125), (.05, 1.535, .112)], .006, 4, 'plain', '3a2a20'); b.lathe([(.26, 1.68), (.27, 1.695), (.115, 1.72), (.1, 1.86), (0, 1.88)], 'fabric', 'c8a24a', 18); b.box((-.04, 1.0, .19), (.06, 1.12, .22), 'fabric', 'c8503c', .006)
        [b.cyl((q * .1, .3, 0), (q * .09, .8, 0), .075, .09, 9, 'fabric', '4a5a7a') for q in (-1, 1)]
    b.meta = dict(box=[5, 4], flat=1); b.done('field')
def turret():
    b = B(); b.cyl((0, 0, 0), (0, .05, 0), .56, seg=8, layer='rust', col='5a5e54')
    for i in range(8):      # мешки кольцом
        for k in range(2):
            a = (i + k * .5) * 45
            if k and i in (0, 7): continue
            with b.at(sin(math.radians(a)) * .52, .03 + k * .15, cos(math.radians(a)) * .52, a + R.uniform(-5, 5)): b.box((-.22, 0, -.11), (.22, .16, .11), 'fabric', R.choice(('b8a47c', 'a8966e', 'c4b088')), .07, .5, bottom=True)
    b.lathe([(.2, .05), (.17, .1), (.1, .16), (.085, .62), (.14, .7), (.17, .72), (.17, .8), (0, .8)], NP, '4a5646', 16); [b.cyl((sin(a) * .15, .05, cos(a) * .15), (sin(a) * .15, .075, cos(a) * .15), .02, seg=6, layer='rust', col='9a9ea2') for a in np.arange(0, 6.28, 1.047)]
    for a in (30, 150, 270):
        with b.at(0, 0, 0, a): b.tube([(0, .5, .09), (0, .22, .32), (0, .05, .4)], .028, 7, NP, '4a5646'); b.cyl((0, .04, .4), (0, .07, .4), .06, seg=10, layer='rust', col='5a5c60')
    b.lathe([(.12, .8), (.12, .9), (.09, .95), (0, .95)], 'rust', '7a7e82', 14); b.meta = dict(r=.55); b.done('turret')
    t = B(); t.box((-.17, -.03, -.26), (.17, .22, .22), NP, '55644e', .035); t.box((-.19, .02, -.2), (-.17, .17, .16), NP, '46543f', .008, bottom=True); t.box((-.12, .22, -.2), (.12, .26, .1), NP, '46543f', .015)
    for x in (-.07, .07): t.cyl((x, .1, .2), (x, .1, .5), .036, seg=12, layer='rust', col='3a3c40'); [t.lathe([(0, 0)]) for _ in ()]; [t.cyl((x, .1, .26 + k * .045), (x, .1, .282 + k * .045), .046, seg=12, layer='rust', col='4a4c50') for k in range(5)]; t.cyl((x, .1, .5), (x, .1, .76), .02, seg=10, layer='rust', col='2e3034'); t.cyl((x, .1, .76), (x, .1, .86), .032, .034, 10, 'rust', '4a4c50'); [t.box((x - .036, .092, .78 + k * .025), (x + .036, .108, .792 + k * .025), 'plain', '101214', .002, bottom=True) for k in range(3)]
    t.box((.19, -.05, -.14), (.42, .16, .12), NP, '6a7a5a', .02); t.box((.2, .16, -.13), (.41, .175, .11), NP, '5a684c', .006); t.box((.25, .06, .122), (.37, .11, .126), 'plain', 'e0d8b8', .002, bottom=True)
    for i in range(9): u = i / 8; t.cyl((.24 - u * .1, .175 + sin(u * pi) * .1, .02), (.24 - u * .1, .175 + sin(u * pi) * .1, .1), .011, seg=7, layer='rust', col='d8b048')
    t.box((-.05, .26, -.06), (.05, .34, .08), NP, '2e3230', .015); t.cyl((0, .3, .08), (0, .3, .1), .028, seg=14, layer=GLASS, col='7a2a2a'); t.cyl((0, .3, .1), (0, .3, .104), .012, seg=8, layer=RED, col='ff3020'); t.cyl((.1, .26, -.18), (.1, .42, -.18), .004, seg=4, col='1c1e20'); t.cyl((-.12, .26, -.16), (-.12, .3, -.16), .022, seg=8, layer=LAMP, col='7fe8a0'); t.tube([(-.1, 0, -.26), (-.12, -.12, -.3), (0, -.2, -.12)], .014, 5, 'plain', '1c1e20')
    t.meta = {}; t.done('turret_top')
def market():
    b = B()
    for s, cols, items in ((-1, ('e8dcc0', 'c8442e'), (('7a4a8a', .05), ('d8a83a', .042), ('c8442e', .05))), (1, ('e8dcc0', '2f7a78'), (('5a8a3a', .06), ('c8843a', .055), ('8a3a4a', .034)))):
        with b.at(s * 1.62, 0, 0):
            [log(b, (x, 0, z), (x, h, z), .048, W2) for x in (-1.42, 1.42) for z, h in ((.82, 2.1), (-.82, 2.5))]; [log(b, (-1.52, y, z), (1.52, y, z), .034, W3) for y, z in ((2.08, .82), (2.48, -.82))]; cloth(b, -1.62, 1.62, 1.06, -.98, 2.1, 2.55, cols, .1, 11, .23)
            with b.at(0, 0, .34): counter(b, 2.5, .66, .88); [tray(b, -.85 + k * .56, .89, .02, .5, .48, c, r, 24, 1) for k, (c, r) in enumerate(items)]
            [plank(b, -1.38, 1.38, y, -.8, .15, .03, (W1, W2, W3)[k % 3]) for k, y in enumerate((.25, .45))]; [b.box((-1.3, .95 + k * .4, -.86), (1.3, .985 + k * .4, -.62), 'planks', W1, .008, bottom=True) for k in (0, 1)]; lantern(b, s * 1.05, 1.68, .6)
            if s < 0:      # хлеб, сыр, связки
                scales(b, .92, .88, .36)
                for k in range(6):
                    with b.at(-1.1 + k * .42, .985, -.74, k * 30): b.box((-.13, 0, -.07), (.13, .11, .07), 'gravel', 'c88a4a', .05)
                [b.cyl((x, 1.385, -.74), (x, 1.47, -.74), .12, seg=16, layer='plain', col='e8c04a') for x in (-.9, -.5, .3)]
            else:      # ткани, кувшины
                [b.cyl((-1.1 + k * .2, 1.06, -.84), (-1.1 + k * .2, 1.06, -.6), .075, seg=12, layer='fabric', col=c) for k, c in enumerate(('c8503c', '4a7a9a', 'd8b45a', '6a8a5a', '8a5a8a'))]
                for k, c in enumerate(('b8683c', 'a85a34', 'c87a4a')):
                    with b.at(-.7 + k * .55, 1.385, -.74): b.lathe([(0, 0), (.06, 0), (.1, .1), (.09, .2), (.04, .25), (.055, .3), (.04, .295), (0, .26)], 'plaster', c, 14)
                b.box((.8, .88, .2), (1.08, 1.0, .44), 'rust', '4a5a4a', .012)
    [sack(b, x, 0, z, a, c, .25) for x, z, a, c in ((-2.9, .75, 0, 'c8b48a'), (-2.55, 1., 40, 'b8a078'), (.0, -.3, 10, 'd4c29a'))]; crate(b, 2.85, 0, .95, .62, .36, .44, -14, W3, 1); fruit(b, 2.62, 3.08, .8, 1.1, .33, 'c8743a', .06, 22); crate(b, .02, 0, .95, .5, .32, .4, 9, W1, 1); fruit(b, -.17, .21, .8, 1.1, .29, '6a9a3a', .065, 14)
    b.tube([(-3.05, 2.08, .84), (-1.6, 1.86, 1.), (0, 2.12, .9), (1.6, 1.86, 1.), (3.05, 2.08, .84)], .008, 4, 'plain', '2a2c2e')      # гирлянда флажков
    for k in range(16): x = -2.8 + k * .373; y = 2.1 - .2 * abs(sin((x + 3.05) / 3.05 * pi)); q = [(x - .08, y, .97), (x + .08, y, .97), (x, y - .17, .98)]; [b.add(q, [(0, 0, s)] * 3, [(p[0], p[1]) for p in q], [(2, 1, 0) if s > 0 else (0, 1, 2)], 'fabric', ('d8a83a', 'c8442e', '4a7a9a', '6a9a4a')[k % 4]) for s in (1, -1)]
    b.meta = dict(box=[6.2, 2.2], light=[0, 2., .6]); b.done('market')
def mill():
    b = B(); n = 12
    for k in range(5):      # каменный цоколь
        for i in range(16):
            a = (i + (k % 2) * .5) / 16 * 360; r = 1.62 - k * .02
            with b.at(sin(math.radians(a)) * r, k * .26, cos(math.radians(a)) * r, a): b.box((-.34, .005, -.22), (.34, .255, .12 + R.uniform(-.02, .03)), 'concrete', R.choice(('a8a296', '96907f', 'b4ac9c', '8a867c')), .04, 1.2, bottom=True)
    b.lathe([(1.45, 1.2), (1.7, 1.28), (1.7, 1.34), (1.5, 1.36)], 'planks', W1, 24)
    Y = [1.34, 2.2, 3.1, 4., 4.75]; RR = [1.5, 1.4, 1.3, 1.2, 1.12]      # тёсаный восьмерик с нахлёстом
    for q in range(8):
        a0, a1 = q * 45 + 22.5, q * 45 + 67.5; m = 15
        for i in range(m):
            t0, t1 = i / m, (i + 1) / m; y0, y1 = 1.34 + 3.4 * t0, 1.34 + 3.4 * t1; r = lambda t: 1.52 - .42 * t; w = 2 * r((t0 + t1) / 2) * sin(math.radians(22.5)); am = (a0 + a1) / 2; ap = r((t0 + t1) / 2) * cos(math.radians(22.5))
            with b.at(sin(math.radians(am)) * ap, y0, cos(math.radians(am)) * ap, am, 1, -5): b.box((-w / 2, -.02, -.03), (w / 2, y1 - y0 + .015, .03 + (i % 2) * .006), 'planks', ('a48058', '96724c', 'b08c62')[(i + q * 2) % 3], .008, 1.4, bottom=True)
        aa = math.radians(a0); b.tube([(sin(aa) * 1.54, 1.34, cos(aa) * 1.54), (sin(aa) * 1.12, 4.76, cos(aa) * 1.12)], .055, 6, 'planks', '6e5a42')
    b.lathe([(1.1, 4.7), (1.3, 4.78), (1.3, 4.86), (1.15, 4.9)], 'planks', '6e5a42', 24); b.lathe([(1.22, 4.88), (1.2, 5.1), (.98, 5.55), (.6, 5.92), (.2, 6.08), (0, 6.1)], 'shingle', '7a4c38', 24); [b.lathe([(1.215 - k * k * .021, 4.9 + k * .17), (1.245 - k * k * .021, 4.9 + k * .17), (1.21 - k * k * .021, 4.98 + k * .17)], 'shingle', ('8a5a42', '6e4432')[k % 2], 24) for k in range(6)]; b.cyl((0, 6.08, 0), (0, 6.35, 0), .05, .02, 8, 'rust', '4a4c50')
    with b.at(0, 0, 0): b.box((-.42, 0, 1.4), (.42, 1.95, 1.62), 'planks', '6e5a42', .02); [b.box((-.36 + i * .18, .04, 1.62), (-.19 + i * .18, 1.86, 1.66), 'planks', (W1, W3)[i % 2], .006, bottom=True) for i in range(4)]; [b.box((-.37, y, 1.655), (.37, y + .07, 1.68), 'rust', '3a3c3e', .006, bottom=True) for y in (.4, 1.45)]; b.cyl((.26, .95, 1.66), (.26, .95, 1.73), .03, seg=8, layer='rust', col='9a9ea2'); b.box((-.7, 0, 1.66), (.7, .14, 2.05), 'concrete', '9a9488', .03); b.patch((-.6, 2.05, 1.62), (1.2, 0, 0), (0, -.16, .5), 'shingle', '8a5a42', 1, both=True)
    for a, y in ((0, 3.05), (90, 2.7), (-90, 3.5), (180, 3.)):      # окна со ставнями
        with b.at(sin(math.radians(a)) * (1.43 - (y - 1.34) * .12), y, cos(math.radians(a)) * (1.43 - (y - 1.34) * .12), a, 1.45): b.box((-.24, -.3, -.08), (.24, .3, .02), 'planks', 'e0d4b8', .012); b.box((-.18, -.24, .02), (.18, .24, .028), kit.WIN, 'ffffff', .002, bottom=True); b.box((-.015, -.24, .028), (.015, .24, .042), 'planks', 'e0d4b8', .004, bottom=True); b.box((-.18, -.015, .028), (.18, .015, .042), 'planks', 'e0d4b8', .004, bottom=True); [b.box((q * .25 if q > 0 else -.44, -.3, .0), (.44 if q > 0 else -.25, .3, .03), 'planks', '3f6a6a', .008, bottom=True) for q in (-1, 1)]
    b.cyl((0, 5.15, .7), (0, 5.15, 1.62), .13, seg=14, layer='planks', col='6e5a42'); b.cyl((0, 5.15, 1.1), (0, 5.15, 1.18), .19, seg=14, layer='rust', col='4a4c50')
    sack(b, 1.15, 0, 1.75, 10, 'e0d4b4', .3); sack(b, 1.65, 0, 1.35, 50, 'd4c6a0', .28); sack(b, -1.25, 0, 1.7, 0, 'e0d4b4', .28)
    with b.at(-1.95, .42, .75, 70, 1, 78): b.lathe([(.12, -.09), (.42, -.09), (.44, -.07), (.44, .07), (.42, .09), (.12, .09), (.12, -.09)], 'concrete', 'a8a296', 22)      # старый жёрнов
    b.meta = dict(r=1.75, spin=['mill_v', 0, 5.15, 1.75]); b.done('mill')
    v = B(); v.cyl((0, 0, -.05), (0, 0, .2), .19, .15, 14, 'rust', '4a4c50')
    for i in range(4):
        with v.at(0, 0, .06, 0, 1, 0, i * 90 + 8):
            v.box((-.055, 0, -.04), (.055, 3.25, .04), 'planks', '7e6040', .012, bottom=True); v.box((-.5, .75, -.015), (-.46, 3.2, .015), 'planks', W1, .006, bottom=True); v.box((.2, .75, -.015), (.24, 3.2, .015), 'planks', W1, .006, bottom=True); [v.box((-.5, .75 + k * .245, -.012), (.24, .785 + k * .245, .012), 'planks', W3, .005, bottom=True) for k in range(11)]
            v.patch((-.47, .82, -.02), (.42, 0, .02), (0, 2.35 - (i == 2) * .7, 0), 'fabric', ('e8dcc0', 'e0d0ac', 'd8c8a4', 'e8dcc0')[i], .6, both=True)
    v.meta = dict(noground=1); v.done('mill_v')
def weaver():
    b = B(); [b.box((-1.05, 0, -.75), (1.05, .05, .75), 'planks', W2, .015)]; X, Z = .82, .52; [b.box((x - .055, .05, z - .055), (x + .055, 1.72, z + .055), 'planks', W1, .012) for x in (-X, X) for z in (-Z, Z)]; [b.box((-X - .1, y, z - .045), (X + .1, y + .1, z + .045), 'planks', W3, .012, bottom=True) for y, z in ((1.62, -Z), (1.62, Z), (.42, -Z))]; [b.box((x - .045, y, -Z), (x + .045, y + .09, Z), 'planks', W3, .012, bottom=True) for x in (-X, X) for y in (1.55, .5, .84)]
    b.cyl((-X, .93, -Z - .05), (X, .93, -Z - .05), .075, seg=14, layer='fabric', col='e8dcc0'); b.cyl((-X, .82, Z + .02), (X, .82, Z + .02), .085, seg=14, layer='fabric', col='c8503c')      # навой и вал с готовым полотном
    for i in range(46): x = -.72 + i * .032; b.cyl((x, .97, -Z), (x, .95, .12), .0045, seg=3, layer='fabric', col='f0e8d4', caps=False)
    n = 14
    for i in range(n): z0 = .12 + i * .03; b.patch((-.74, .955 - i * .003, z0 + .03), (1.48, 0, 0), (0, .003, -.03), 'fabric', ('c8503c', 'e8dcc0', '2f6a7a', 'd8a83a', 'e8dcc0')[i % 5], 1, both=True)
    [b.box((-.78, .62, z - .012), (.78, .65, z + .012), 'planks', W2, .004, bottom=True) or b.box((-.78, 1.22, z - .012), (.78, 1.25, z + .012), 'planks', W2, .004, bottom=True) or [b.cyl((-.72 + i * .045, .65, z), (-.72 + i * .045, 1.22, z), .003, seg=3, layer='fabric', col='d8ccb0', caps=False) for i in range(33)] for z in (-.12, -.02)]; [b.cyl((x, 1.25, z), (x, 1.62, -.07), .005, seg=4, layer='fabric', col='c8b078') for x in (-.6, .6) for z in (-.12, -.02)]; b.cyl((-X, 1.63, -.07), (X, 1.63, -.07), .03, seg=9, layer='planks', col=W2)
    b.box((-.8, .8, .06), (.8, .84, .1), 'planks', W3, .008, bottom=True); b.box((-.8, 1.1, .06), (.8, 1.14, .1), 'planks', W3, .008, bottom=True); [b.box((x - .025, .84, .065), (x + .025, 1.62, .095), 'planks', W2, .006, bottom=True) for x in (-.78, .78)]; [b.box((-.3 + k * .22, .1, -.1), (-.16 + k * .22, .14, .62), 'planks', W1, .008, bottom=True) for k in range(3)]
    with b.at(.1, .965, .2, 12): b.lathe([(0, 0)]) if 0 else b.box((-.13, 0, -.025), (.13, .035, .025), 'planks', 'c8843a', .015)
    b.box((-.62, .42, .82), (.62, .47, 1.08), 'planks', W3, .012, bottom=True); [b.box((x - .03, 0, .85), (x + .03, .42, 1.05), 'planks', W2, .01) for x in (-.52, .52)]
    with b.at(1.05, 0, .55): b.lathe([(0, 0), (.2, 0), (.25, .16), (.26, .3), (.24, .3), (.22, .16), (0, .05)], 'planks', 'c8a060', 16)      # корзина с клубками
    for i, c in enumerate(('c8503c', '2f6a7a', 'd8a83a', 'e8dcc0', '6a8a4a')):
        with b.at(1.05 + cos(i * 1.26) * .11, .3 + (i == 4) * .08, .55 + sin(i * 1.26) * .11): b.lathe([(0, -.075), (.05, -.055), (.078, 0), (.05, .055), (0, .075)], 'fabric', c, 12)
    [b.cyl((-1.02, .05 + k * .16, -.45 + (k % 2) * .06), (-1.02, .05 + k * .16, -.05 + (k % 2) * .06), .08, seg=12, layer='fabric', col=c) for k, c in enumerate(('4a6a8a', 'b8683c', '6a8a5a'))]
    b.meta = dict(box=[2.2, 1.6]); b.done('weaver')
def statue():
    b = B(); [b.box((-w, y, -w), (w, y + .16, w), 'slabs', c, .025, 1.6) for w, y, c in ((1.1, 0, 'a8a296'), (.92, .16, 'b4ac9c'))]; b.box((-.62, .32, -.5), (.62, .95, .42), 'slabs', '8e887c', .03, 1.4)
    V = [(-.46, .95, -.36), (.46, .95, -.36), (.46, .95, .16), (-.46, .95, .16), (-.34, 3.7, -.26), (.34, 4.25, -.26), (.34, 4.25, .06), (-.34, 3.7, .06)]; o = kit.obj(V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]); m = o.modifiers.new('b', 'BEVEL'); m.width = .03; m.segments = 2; b.mesh(o, lambda c, n, m: ('concrete', 'c0b8a8'), angle=30); bpy.data.objects.remove(o)      # расколотая стела
    b.tube([(-.2, 3.78, .09), (-.05, 3.3, .12), (-.16, 2.9, .13), (.04, 2.4, .15)], .012, 4, 'plain', '3a3832')
    for k in range(9):      # имена на бронзовых табличках
        y = 1.2 + k * .17; w = .3 - k * .008; b.box((-w, y, .165 - k * .008), (w, y + .12, .185 - k * .009), 'rust', '9a7a3a', .008, bottom=True); [b.box((-w + .03 + i * .085, y + .035, .187 - k * .009), (-w + .03 + i * .085 + R.uniform(.04, .07), y + .06, .19 - k * .009), 'plain', '3a2c14', .001, bottom=True) for i in range(6)]
    b.box((-.09, 2.95, .1), (.09, 3.5, .13), 'rust', 'c8a24a', .01, bottom=True); b.box((-.2, 3.22, .1), (.2, 3.36, .13), 'rust', 'c8a24a', .01, bottom=True)
    with b.at(0, .95, .28): b.lathe([(0, 0), (.1, 0), (.07, .06), (.16, .14), (.21, .22), (.2, .235), (.15, .17), (0, .13)], 'rust', '9a7a3a', 20); [b.lathe([(0, .16)]) if 0 else b.cyl((cos(a) * r, .16, sin(a) * r), (cos(a) * r * .3, .16 + h, sin(a) * r * .3), .05, .004, 7, LAMP, c) for a, r, h, c in ((0, .06, .34, 'ffb040'), (2, .07, .26, 'ff8a2a'), (4, .06, .3, 'ffd070'))]
    for q, z in ((-.78, .72), (.78, .72), (-.45, .86), (.45, .86)):      # свечи в банках
        with b.at(q, .32, z): b.lathe([(0, 0), (.055, 0), (.058, .12), (.05, .12), (.048, .02), (0, .02)], GLASS, 'c87a4a', 12); b.cyl((0, .02, 0), (0, .08, 0), .03, seg=9, layer='plain', col='f0e8d4'); b.cyl((0, .08, 0), (0, .12, 0), .012, .002, 6, LAMP, 'ffd070')
    with b.at(.02, .34, .66, 0, 1, -62): n = 18; [b.cyl((cos(i / n * 6.28) * .27, sin(i / n * 6.28) * .27, 0), (cos((i + 1.3) / n * 6.28) * .29, sin((i + 1.3) / n * 6.28) * .29, .02), .055, .02, 6, 'fabric', ('3f6a34', '4f7a3a')[i % 2]) for i in range(n)]; [b.lathe([(0, 0)]) if 0 else b.cyl((cos(a) * .27, sin(a) * .27, .04), (cos(a) * .27, sin(a) * .27, .075), .045, .03, 8, 'fabric', 'c8303c') for a in np.arange(.3, 6.28, .9)]; b.patch((-.08, -.34, .06), (.16, 0, 0), (0, -.28, .01), 'fabric', 'c8303c', 1, both=True)
    with b.at(.62, .32, .5, 24, 1, -8): b.lathe([(0, .2), (.09, .185), (.145, .12), (.16, .03), (.185, 0), (.17, 0), (.14, .03), (0, .15)], NP, '4a5a40', 18)      # каска
    with b.at(-.66, .32, .42, -30): b.box((-.13, 0, -.07), (-.02, .06, .17), 'fabric', '3a2c22', .025); b.box((-.12, .05, -.07), (-.03, .26, .03), 'fabric', '3a2c22', .025); b.box((.03, 0, -.05), (.14, .06, .19), 'fabric', '3a2c22', .025); b.box((.04, .05, -.05), (.13, .26, .05), 'fabric', '3a2c22', .025)
    b.meta = dict(r=1.2, light=[0, 1.5, .6]); b.done('statue')
ALL = dict(kit=(well, storage, stall), kit3=(turret,), kit4=(sawmill, field, market, mill, weaver, statue))
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear(); light(1); [f() for L in ALL.values() for f in L]; light(0); bake_and_save(a[0], 'fast' in a, own=True)
