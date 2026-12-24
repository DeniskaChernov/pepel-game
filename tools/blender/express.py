# Двадцать первый набор: поезд без остановки (шесть вагонов в разрезе, дверь) и ворота «Спасение здесь»
# blender -b -P tools/blender/express.py -- C:/zombi-game/game/3d/kit21 [fast] [only имя…]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tribe import *
L2, D2 = 4.45, 1.6                                     # полудлина и полуширина вагона
def shell(b, wall, floor, fl='planks', trim='3a3e42', win=5, glass='9fc0cc'):
    n = 18
    for i in range(n): x = -L2 + i * L2 * 2 / n; b.box((x, -.08, -D2), (x + L2 * 2 / n - .012, 0, D2), fl, floor if i % 3 else shade(floor), .008)
    b.box((-L2, -.34, -D2 + .1), (L2, -.08, D2 - .1), 'rust', '34363a', .03, bottom=True); b.box((-L2, 0, D2 - .06), (L2, .32, D2 + .02), 'paint', wall, .02); b.box((-L2, .32, D2 - .08), (L2, .37, D2 + .04), 'rust', trim, .012, bottom=True)
    w = 2 * L2 / win; b.box((-L2, 0, -D2 - .03), (L2, .95, -D2 + .05), 'paint', wall, .015); b.box((-L2, 1.85, -D2 - .03), (L2, 2.45, -D2 + .05), 'paint', wall, .015); b.box((-L2, 2.42, -D2 - .1), (L2, 2.5, -D2 + .14), 'rust', trim, .02, bottom=True)
    for i in range(win + 1): x = -L2 + i * w; b.box((max(-L2, x - .22), .95, -D2 - .03), (min(L2, x + .22), 1.85, -D2 + .05), 'paint', wall, .012)
    for i in range(win): x = -L2 + i * w + .22; b.box((x, .95, -D2 - .01), (x + w - .44, 1.85, -D2 + .01), 'plain', glass, .003); b.box((x - .03, .92, -D2 + .04), (x + w - .41, .96, -D2 + .12), 'rust', trim, .008, bottom=True); b.box((x + w / 2 - .24, .95, -D2), (x + w / 2 - .2, 1.85, -D2 + .04), 'rust', trim, .006)
    for s in (1, -1):
        for z0, z1 in ((-D2, -.55), (.55, D2)): b.box((s * L2 - .05, 0, z0), (s * L2 + .05, 2.4 if s < 0 and z0 < 0 else .5, z1), 'paint', wall, .015)
        for z in (-.55, .55): b.box((s * L2 - .07, 0, z - .05), (s * L2 + .07, 2.2, z + .05), 'rust', trim, .012)
        b.box((s * L2 - .07, 2.12, -.6), (s * L2 + .07, 2.24, .6), 'rust', trim, .012, bottom=True); b.box((s * L2 - .02 + s * .05, -.1, -.5), (s * L2 + s * .32, -.04, .5), 'rust', '6a6e70', .01, bottom=True)
    for cx in (-2.9, 2.9):
        b.box((cx - 1.1, -.72, D2 - .5), (cx + 1.1, -.44, D2 - .32), 'rust', '2a2c30', .03, bottom=True)
        for x in (-.7, .7):
            for z in (D2 - .3, -D2 + .3): b.cyl((cx + x, -.72, z - .06), (cx + x, -.72, z + .06), .4, seg=22, layer='rust', col='4a4a4c'); b.cyl((cx + x, -.72, z - .08), (cx + x, -.72, z + .1), .12, seg=12, layer='rust', col='7a7a78')
def shade(c, k=.88): return ''.join('%02x' % int(int(c[i:i + 2], 16) * k) for i in (0, 2, 4))
def lamp(b, x, z=-1.2, y=2.1, col='ffd89a'): b.cyl((x, y + .3, z), (x, y + .06, z), .008, seg=5, layer='rust', col='2a2a2a'); b.cyl((x, y - .02, z), (x, y + .08, z), .15, .05, 14, 'rust', '4a5a50'); b.cyl((x, y - .06, z), (x, y - .015, z), .055, .07, 10, LAMP, col)
def bed(b, x, y, z, col, l=1.75, w=.62): b.box((x, y, z), (x + l, y + .05, z + w), 'planks', DK, .01, bottom=True); b.box((x + .03, y + .05, z + .03), (x + l - .03, y + .15, z + w - .03), 'fabric', '8a8474', .04, bottom=True); b.box((x + .45, y + .1, z + .01), (x + l - .02, y + .2, z + w), 'fabric', col, .045, bottom=True); b.box((x + .05, y + .14, z + .1), (x + .38, y + .23, z + w - .1), 'fabric', 'b8b0a0', .04, bottom=True)
def tail():
    b = B(); shell(b, '5a4a3e', '6a5644', win=4, glass='4a5458')
    for i, x in enumerate((-4.2, -2.2, 1.0)):
        for j, y in enumerate((.3, 1.15, 1.95)): bed(b, x, y, -1.52, ['6a4a3a', '4a5a4a', '5a5468', '7a6440', '4a4a54'][(i * 2 + j) % 5])
        for q in (x, x + 1.75): b.cyl((q, 0, -.88), (q, 2.3, -.88), .035, seg=8, layer='rust', col='5a5a58')
    rag(b, (-.35, 2.3, -.9), 1.2, .9, '7a6a58'); b.cyl((-.45, 2.32, -.9), (1.0, 2.32, -.9), .012, seg=5, layer='rust', col='3a3a3a')
    with b.at(3.4, 0, -.9): b.cyl((0, .1, 0), (0, .75, 0), .3, .28, 16, 'rust', '4a4038'); b.cyl((0, .75, 0), (0, .8, 0), .33, seg=16, layer='rust', col='3a3430'); b.cyl((0, .8, -.1), (0, 2.6, -.1), .06, seg=10, layer='rust', col='3a3430'); b.box((-.12, .25, .25), (.12, .45, .31), LAMP, 'ff9a4a', .02, bottom=True); b.lathe([(.0, .8), (.17, .8), (.2, .95), (.19, 1.02), (.17, 1.0), (0, .96)], 'rust', '6a6e70', 14)
    for x, z in ((-3.4, 1.1), (-1.3, 1.15), (.6, 1.2), (3.6, 1.1)): b.box((x, 0, z - .2), (x + .5, .34, z + .2), 'planks', WD, .015, bottom=True); bowl(b, x + .25, .34, z, 'c8a878')
    for i in range(9): b.box((-.28 + i * .1, 1.2, -1.545), (-.262 + i * .1, 1.42, -1.54), 'plain', 'd8d0c0', .001)
    text(b, 'ХВОСТ ТОЖЕ ПОЕЗД', .28, 1.62, -1.54, .11, 'plain', 'd8d0c0', .003); lamp(b, 0); lamp(b, 2.6, .6, 2.2) if 0 else None; b.meta = dict(light=[0, 1.9, -.6]); b.done('r_tail')
def bars():
    b = B(); shell(b, '66706c', '5a6062', 'rust', win=3)
    for i, x in enumerate((-3.4, -1.9)):
        with b.at(x, 0, -.8): b.cyl((0, .25, 0), (0, 1.35, 0), .6, .6, 24, 'rust', 'a8acac'); b.lathe([(.6, 1.35), (.64, 1.38), (.6, 1.42), (.54, 1.36), (.54, 1.24), (0, 1.22)], 'rust', 'b8bcbc', 24); b.lathe([(.53, 1.24), (0, 1.25)], 'plain', '3a2418', 20); [b.cyl((sin(a) * .5, 0, cos(a) * .5), (sin(a) * .5, .3, cos(a) * .5), .04, seg=7, layer='rust', col='5a5e60') for a in (.8, 2.4, 3.9, 5.5)]
        for j in range(16):
            a, r = U(0, 6.28), U(0, .46)
            with b.at(x + sin(a) * r, 1.262, -.8 + cos(a) * r, U(0, 360)): b.box((-.02, 0, -.04), (.02, .018, .04), 'plain', '7a3a1c', .009, bottom=True)
        b.tube([(x + .5, 1.1, -.8), (x + .75, 1.1, -.8), (x + .75, 1.0, -.8)], .05, 9, 'rust', '8a8e90')
    b.box((-.7, .75, -1.25), (3.9, .82, -.5), 'rust', '3a3c40', .015, bottom=True); [b.box((x, 0, z), (x + .07, .76, z + .07), 'rust', '6a6e70', .01) for x in (-.6, 1.6, 3.75) for z in (-1.22, -.6)]
    for i in range(11): b.box((-.5 + i * .38, .82, -1.02), (-.26 + i * .38, .91, -.74), 'plain', '2a1812' if i % 4 else '40261a', .02, bottom=True)
    b.box((-.8, .7, -1.3), (-.2, 1.5, -.45), 'paint', 'b86a2c', .04); b.box((-.7, 1.05, -.46), (-.3, 1.35, -.43), 'plain', '1a1a1c', .01)
    b.box((1.0, 1.2, -1.545), (3.4, 1.62, -1.52), 'plain', 'f0e4c4', .01, bottom=True); text(b, 'БАТОНЧИК: ЭТО БЕЛОК', 2.2, 1.35, -1.515, .13, 'plain', '8a2a1c', .003)
    for x in (2.2, 2.9): b.box((x, 0, .75), (x + .55, .42, 1.25), 'planks', 'a88858', .015, bottom=True); [b.box((x + .06 + j * .16, .4, .82), (x + .18 + j * .16, .48, 1.16), 'plain', '2a1812', .015, bottom=True) for j in range(3)]
    lamp(b, -2.6); lamp(b, 1.6); b.meta = dict(light=[0, 1.9, -.6]); b.done('r_bars')
def green():
    b = B(); shell(b, 'd4d8cc', '7a7468', 'concrete', '5a7a5a', 5, 'b8dce0')
    for z0, z1, y in ((-1.5, -.85, .55), (1.0, 1.5, .4)):
        for x in (-4.0, -1.9, .2, 2.3):
            b.box((x, 0, z0), (x + 1.75, y, z1), 'planks', '9a7a50', .02, bottom=True); b.box((x + .05, y - .06, z0 + .05), (x + 1.7, y + .02, z1 - .05), 'plain', '3a2a1c', .02)
            for i in range(5):
                px, pz, h = x + .2 + i * .33, (z0 + z1) / 2 + U(-.12, .12), U(.45, .95) if z0 < 0 else U(.18, .32); b.cyl((px, y, pz), (px + U(-.05, .05), y + h, pz), .012, .008, 6, 'plain', '4a7a34')
                for k in range(9 if z0 < 0 else 6): a, q, l = U(0, 6.28), y + h * U(.25, 1), U(.13, .22); b.patch((px, q, pz), (sin(a) * l, l * .4, cos(a) * l), (cos(a) * l * .5, .02, -sin(a) * l * .5), 'plain', ['4a8a34', '5fa044', '3a7430'][k % 3], both=True)
                for k in range(3 if z0 < 0 else 1): a = U(0, 6.28); q = y + h * U(.3, .85); b.cyl((px + sin(a) * .08, q - .035, pz + cos(a) * .08 + .04), (px + sin(a) * .08, q + .035, pz + cos(a) * .08 + .04), .045, .03, 9, 'plain', ['d8402c', 'e8a030', 'd8402c'][(i + k) % 3])
    b.cyl((-4.3, 2.25, -1.15), (4.3, 2.25, -1.15), .03, seg=8, layer='rust', col='8a8e90')
    for x in (-3.1, -1, 1.1, 3.2): b.box((x - .5, 2.1, -1.25), (x + .5, 2.16, -1.05), LAMP, 'e8b0f0', .01, bottom=True)
    b.meta = dict(light=[0, 1.9, -.6]); b.done('r_green')
def school():
    b = B(); shell(b, 'c8b484', '9a7448', win=3)
    for x in (-3.2, -1.7, -.2):
        for z in (-.95, .85):
            b.box((x - .3, .52, z - .32), (x + .3, .56, z + .32), 'planks', 'b88a54', .012, bottom=True); [b.box((x + q - .02, 0, z + s * .28 - .02), (x + q + .02, .53, z + s * .28 + .02), 'rust', '4a6a5a', .006) for q in (-.26, .26) for s in (1, -1)]
            b.box((x - .66, .3, z - .22), (x - .4, .34, z + .22), 'planks', 'a87a48', .01, bottom=True); b.box((x - .67, .34, z - .22), (x - .63, .66, z + .22), 'planks', 'a87a48', .01); b.box((x - .1, .56, z - .1), (x + .12, .58, z + .08), 'plain', ['d8402c', '3a6a9a', 'e8c04a'][int(x * 2) % 3], .004, bottom=True)
    b.box((1.0, .95, -1.55), (3.9, 2.05, -1.5), 'planks', '7a5430', .02); b.box((1.08, 1.02, -1.5), (3.82, 1.98, -1.485), 'plain', '23483c', .004); text(b, 'МАШИНА ВЕЧНА', 2.45, 1.62, -1.48, .2, 'plain', 'f0f0e4', .003); text(b, 'КТО НЕ ДУЕТ, ТОТ НЕ ЕСТ', 2.45, 1.3, -1.48, .11, 'plain', 'e8d890', .003)
    b.box((1.7, .72, -.7), (3.1, .78, -.1), 'planks', '8a5a34', .015, bottom=True); [b.box((x, 0, -.66), (x + .4, .72, -.14), 'planks', '7a4e2c', .015) for x in (1.75, 2.65)]; b.cyl((2.0, .78, -.4), (2.0, .92, -.4), .05, .04, 10, 'plain', 'd8402c'); b.cyl((2.8, .78, -.4), (2.8, .82, -.4), .07, seg=12, layer='rust', col='c8a050'); b.cyl((2.8, .82, -.4), (2.8, .94, -.4), .06, .02, 12, 'rust', 'c8a050')
    for i, x in enumerate((-4.0, -2.4, -.6)): b.box((x, 1.95, -1.54), (x + .7, 2.35, -1.52), 'plain', ['e8e0c8', 'f0d8a8', 'd8e4e8'][i], .004, bottom=True); b.cyl((x + .35, 2.15, -1.52), (x + .35, 2.15, -1.512), .13, seg=14, layer='plain', col=['d8402c', '3a6a9a', '4a8a34'][i])
    lamp(b, -1.8, 0); lamp(b, 2.4, .2); b.meta = dict(light=[0, 1.9, -.3]); b.done('r_school')
def salon():
    b = B(); shell(b, '6a2430', '5a3420', 'planks', 'c8a050', 4, 'd8c8a0'); b.box((-4.3, 0, -.5), (4.3, .015, .5), 'fabric', 'a02a34', .005); [b.box((-4.3, .012, z - .04), (4.3, .02, z + .04), 'fabric', 'e0b85a', .003) for z in (-.44, .44)]
    for i in range(4):
        x = -L2 + (i + .5) * 2 * L2 / 4
        for s in (1, -1):
            for k in range(4): b.cyl((x + s * (.72 + k * .07), .75, -1.46), (x + s * (.72 + k * .07), 2.1, -1.46), .045, seg=8, layer='fabric', col='b8323c' if k % 2 else '9a2830')
    for x in (-3.4, -1.6):
        with b.at(x, 0, -1.0): b.cyl((0, .74, 0), (0, .78, 0), .42, seg=24, layer='fabric', col='f4eee0'); b.cyl((0, .5, 0), (0, .75, 0), .5, .42, 24, 'fabric', 'ece4d4'); b.cyl((0, 0, 0), (0, .5, 0), .05, seg=9, layer='rust', col='c8a050'); candle(b, 0, 0, .78, .22, .016); [b.cyl((q, .78, .15), (q, .8, .15), .11, seg=14, layer='plain', col='ffffff') for q in (-.2, .2)]; b.box((-.27, .8, .1), (-.13, .85, .2), 'fabric', '8a4a24', .03, bottom=True)
        for q in (-.72, .72):
            with b.at(x + q, 0, -1.0): b.cyl((0, .4, 0), (0, .47, 0), .2, seg=16, layer='fabric', col='a02a34'); [b.cyl((sin(a) * .16, 0, cos(a) * .16), (sin(a) * .15, .41, cos(a) * .15), .015, seg=6, layer='rust', col='c8a050') for a in (.8, 2.4, 3.9, 5.5)]
    with b.at(2.4, 0, -.85):
        b.box((-.85, .62, -.6), (.85, .92, .1), 'paint', '16120f', .03); b.box((-.85, .6, .1), (.85, .68, .38), 'paint', '16120f', .02, bottom=True); b.box((-.76, .68, .13), (.76, .7, .34), 'plain', 'f6f2e6', .003); [b.box((-.72 + i * .072, .7, .13), (-.69 + i * .072, .715, .25), 'plain', '16120f', .002) for i in range(21) if i % 7 not in (2, 6)]; [b.cyl((q, 0, z), (q, .62, z), .045, .06, 10, 'paint', '16120f') for q in (-.75, .75) for z in (-.5, .28)]
        b.box((-.8, .93, -.55), (.8, .96, .05), 'paint', '1e1814', .01, bottom=True); candle(b, -.6, -.1, .96, .18, .014); candle(b, .6, -.1, .96, .14, .014); b.box((-.2, .96, -.3), (.2, 1.2, -.26), 'plain', 'f4eedc', .005, bottom=True)
    for x in (-2.5, 1.2):
        b.cyl((x, 2.95, 0), (x, 2.55, 0), .012, seg=5, layer='rust', col='c8a050')
        with b.at(x, 2.3, 0): b.lathe([(0, .26), (.05, .2), (.03, .1), (.09, .04), (0, -.04)], 'rust', 'd8b050', 14); [(b.tube([(0, .06, 0), (sin(a) * .2, -.02, cos(a) * .2), (sin(a) * .34, .08, cos(a) * .34)], .012, 6, 'rust', 'd8b050'), b.cyl((sin(a) * .34, .08, cos(a) * .34), (sin(a) * .34, .2, cos(a) * .34), .016, .012, 7, LAMP, 'ffe6a8')) for a in np.arange(0, 6.28, 6.283 / 6)]
    b.meta = dict(light=[0, 2.0, 0]); b.done('r_salon')
def engine():
    b = B(); shell(b, 'c4c8c8', '8a8e90', 'rust', '4a6a8a', 2, 'c8e4f0')
    with b.at(1.6, 1.05, -.55, 90):
        b.cyl((0, 0, -1.7), (0, 0, 1.9), .72, seg=30, layer='rust', col='d0d4d4'); [b.cyl((0, 0, z), (0, 0, z + .12), .8, seg=30, layer='rust', col='c8a050') for z in (-1.7, -.7, .4, 1.75)]; b.cyl((0, 0, -1.95), (0, 0, -1.7), .3, .6, 24, 'rust', '9aa0a4'); b.cyl((0, 0, -1.97), (0, 0, -1.94), .24, seg=20, layer=LAMP, col='ffb860')
        for a in (.4, 1.4, 2.7): b.tube([(sin(a) * .7, cos(a) * .7, -1.2), (sin(a) * .95, cos(a) * .95, -.8), (sin(a) * .95, cos(a) * .95, 1.0), (sin(a) * .7, cos(a) * .7, 1.4)], .05, 9, 'rust', 'b87440')
    [b.box((x - .1, 0, -1.2), (x + .1, .5, .1), 'rust', '5a6266', .02) for x in (.2, 1.6, 3.0)]
    b.box((-3.9, 0, -1.5), (-1.4, .9, -.95), 'paint', '4a6a8a', .03); b.box((-3.9, .9, -1.5), (-1.4, 1.02, -.9), 'rust', 'b8bcbc', .02, bottom=True)
    for i in range(6): b.cyl((-3.6 + i * .4, 1.3, -1.52), (-3.6 + i * .4, 1.3, -1.46), .14, seg=18, layer='rust', col='c8a050'); b.cyl((-3.6 + i * .4, 1.3, -1.46), (-3.6 + i * .4, 1.3, -1.45), .115, seg=18, layer='plain', col='f4eedc'); a = U(-1, 2); b.cyl((-3.6 + i * .4, 1.3, -1.445), (-3.6 + i * .4 + sin(a) * .09, 1.3 + cos(a) * .09, -1.445), .007, seg=4, layer='plain', col='c0281c')
    for i in range(4): b.cyl((-3.5 + i * .55, 1.0, -1.1), (-3.5 + i * .55, 1.35, -1.0 + U(-.1, .1)), .018, seg=7, layer='rust', col='8a8e90'); b.cyl((-3.5 + i * .55, 1.33, -1.02), (-3.5 + i * .55, 1.42, -1.0), .035, seg=9, layer='plain', col=['d8402c', '2a2a2c', 'e8c04a', '2a2a2c'][i])
    with b.at(-2.6, 0, .3, 180): b.box((-.35, .42, -.3), (.35, .56, .35), 'fabric', '7a2c24', .05, bottom=True); b.box((-.35, .5, -.4), (.35, 1.35, -.24), 'fabric', '7a2c24', .06); [b.box((s * .4 - .06, .56, -.3), (s * .4 + .06, .76, .3), 'fabric', '6a241e', .04, bottom=True) for s in (1, -1)]; b.cyl((0, 0, 0), (0, .42, 0), .09, seg=12, layer='rust', col='5a5e60'); b.cyl((0, 0, 0), (0, .05, 0), .32, seg=20, layer='rust', col='5a5e60')
    lamp(b, -2.6, -.6); b.meta = dict(light=[0, 1.9, -.6]); b.done('r_engine')
def door():
    b = B(); b.box((-.04, .02, -.5), (.04, 2.1, .5), 'rust', '7a8084', .02, bottom=True); [b.box((-.06, y, -.42), (.06, y + .07, .42), 'rust', '5a6064', .012, bottom=True) for y in (.3, .95, 1.75)]; b.cyl((.05, 1.25, 0), (.1, 1.25, 0), .16, seg=18, layer='rust', col='a03024'); b.cyl((-.1, 1.25, 0), (-.05, 1.25, 0), .16, seg=18, layer='rust', col='a03024'); b.box((-.05, 1.5, -.2), (.05, 1.66, .2), LAMP, 'ff6a4a', .01, bottom=True); b.done('r_door')
def haven():
    b = B()
    for s in (1, -1):
        b.box((s * 2.3 - .28, 0, -.28), (s * 2.3 + .28, 3.3, .28), 'brick', 'd8c8a8', .03); b.box((s * 2.3 - .36, 3.3, -.36), (s * 2.3 + .36, 3.42, .36), 'concrete', 'c8c4b8', .02, bottom=True); b.cyl((s * 2.3, 3.42, 0), (s * 2.3, 3.62, 0), .12, .16, 14, 'rust', '4a4a4c'); b.cyl((s * 2.3, 3.62, 0), (s * 2.3, 3.86, 0), .15, .08, 14, LAMP, 'fff0c0')
        for i in range(13): x = s * (2.75 + i * .27); b.box((x - .06, 0, -.05), (x + .06, 1.75 + .06 * (i % 2), .02), 'planks', ['f4f0e4', 'ece4d0'][i % 2], .012); 
        b.box((min(s * 2.6, s * 6.1), .45, -.09), (max(s * 2.6, s * 6.1), .55, -.04), 'planks', 'd8d0bc', .01, bottom=True); b.box((min(s * 2.6, s * 6.1), 1.3, -.09), (max(s * 2.6, s * 6.1), 1.4, -.04), 'planks', 'd8d0bc', .01, bottom=True)
        for i in range(5): x = s * (3 + i * .7); b.box((x - .2, .3, .03), (x + .2, .5, .25), 'planks', WD, .01, bottom=True); [(b.cyl((x + q, .5, .14), (x + q, .72, .14 + U(-.03, .03)), .01, seg=5, layer='plain', col='4a8a34'), b.cyl((x + q, .7, .12), (x + q, .73, .17), .05, seg=9, layer='plain', col=['e85a7a', 'f0c040', 'ffffff'][(i + j) % 3])) for j, q in enumerate((-.12, 0, .12))]
    b.box((-2.5, 2.75, -.08), (2.5, 3.4, .08), 'plain', 'fdf8ea', .03, bottom=True); text(b, 'СПАСЕНИЕ ЗДЕСЬ', 0, 2.93, .085, .36, 'plain', '2c7a4a', .006); b.box((-2.5, 2.68, -.1), (2.5, 2.75, .1), 'paint', '2c7a4a', .01, bottom=True); b.box((-2.5, 3.4, -.1), (2.5, 3.47, .1), 'paint', '2c7a4a', .01, bottom=True)
    text(b, 'ВЫХОДА НЕТ', 0, 2.95, -.085, .14, 'plain', 'a02a1c', .004)
    for i in range(18): x = -2.2 + i * .26; b.cyl((x, 2.62 - .1 * sin(i / 17 * pi * 3) ** 2, .12), (x, 2.56 - .1 * sin(i / 17 * pi * 3) ** 2, .12), .03, .015, 7, LAMP, ['ffd890', 'ff9a7a', '9ae0b0'][i % 3])
    with b.at(1.7, 3.75, 0, 20): b.cyl((0, -.3, 0), (0, .05, 0), .03, seg=7, layer='rust', col='5a5e60'); b.cyl((0, .05, -.05), (0, .05, .4), .06, .24, 16, 'rust', '8a9094')
    b.meta = dict(light=[0, 3.2, .8]); b.done('r_haven')
F = dict(tail=tail, bars=bars, green=green, school=school, salon=salon, engine=engine, door=door, haven=haven)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear()
    for k, f in F.items():
        if 'only' in a and k not in a: continue
        f(); print('OK', k)
    print('tris', [(sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT]); bake_and_save(a[0], 'fast' in a)
