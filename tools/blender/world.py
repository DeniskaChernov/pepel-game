# Четвёртый набор: производства, украшения, ориентиры большой карты, техника и доработки машин, оружие, шесть зданий.
# blender -b -P tools/blender/world.py -- C:/zombi-game/game/3d/kit4
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, random
import kit
from kit import *
import buildings as BL
from buildings import Bld, text
from props import tire, grip, leaf, rubble, Car, arches
import town as T
from more import bag
R = random.Random(33); WOOD, OAK, DARK, STEEL, IRON = T.WOOD, T.OAK, T.DARK, T.STEEL, T.IRON
sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians

def post(b, x, z, h, r=.08, col='a88a70', y=0): b.cyl((x, y, z), (x, y + h, z), r, r * .9, 8, 'bark', col)
def beam(b, p, q, t=.06, layer='planks', col='9a7e5c'): b.cyl(p, q, t, t, 6, layer, col)
def roof2(b, w, d, y, h, layer='shingle', col='7a5a48', t=.06):     # двускатный навес, конёк вдоль X
    for q in (1, -1): b.patch((-w / 2 * q, y, d / 2 * q), (w * q, 0, 0), (0, h, -d / 2 * q), layer, col, .8, both=True); b.box((-w / 2, y - t, d / 2 * q - .04), (w / 2, y + .02, d / 2 * q + .04), 'planks', '8a7258', .01, bottom=True)
    b.cyl((-w / 2 - .05, y + h, 0), (w / 2 + .05, y + h, 0), .07, seg=8, layer='bark', col='8a7058')
def logs(b, x, z, n=3, l=1.8, r=.13, ry=0):
    with b.at(x, 0, z, ry):
        for k in range(n):
            for i in range(n - k): b.cyl((-l / 2, r + k * r * 1.75, (i - (n - k - 1) / 2) * r * 2.05), (l / 2, r + k * r * 1.75, (i - (n - k - 1) / 2) * r * 2.05), r, r * .93, 9, 'bark', R.choice(['b89a80', 'a88a70', 'c8aa90'])); b.cyl((l / 2, r + k * r * 1.75, (i - (n - k - 1) / 2) * r * 2.05), (l / 2 + .006, r + k * r * 1.75, (i - (n - k - 1) / 2) * r * 2.05), r * .85, seg=9, layer='planks', col='e0c090')
def stack(b, x, z, w=.9, l=1.7, n=5, ry=0, col=None):
    with b.at(x, 0, z, ry):
        for k in range(n):
            for i in range(4): b.box((-l / 2 + R.uniform(-.05, .05), .06 + k * .09, -w / 2 + i * w / 4), (l / 2, .06 + k * .09 + .07, -w / 2 + (i + .92) * w / 4), 'planks', col or R.choice(['e0c090', 'd8b484', 'e8cc9c']), .008, bottom=True)
        [b.box((s_ * l * .35 - .04, 0, -w / 2), (s_ * l * .35 + .04, .06, w / 2), 'planks', '8a7258', .005) for s_ in (-1, 1)]
def bricks(b, x, z, col='b0603f', n=4, ry=0):
    with b.at(x, 0, z, ry):
        for k in range(n):
            for i in range(4):
                for j in range(3): b.box((-.42 + i * .215, k * .11, -.34 + j * .23), (-.42 + i * .215 + .2, k * .11 + .1, -.34 + j * .23 + .21), 'plain', C(col) if (i + j + k) % 3 else 'c07850', .012, bottom=True)

# ================= ПРОИЗВОДСТВО =================
def works():
    b = B(); b.patch((-2.6, .03, 2.1), (5.2, 0, 0), (0, 0, -4.2), 'forest', 'a88a68', .6); q = random.Random(2)          # пшеничное поле
    for r_ in range(9):
        z = -1.85 + r_ * .46
        for i in range(24):
            x, h = -2.45 + i * .21 + q.uniform(-.05, .05), q.uniform(.62, .86); dx, dz = q.uniform(-.09, .09), q.uniform(-.06, .06); c = q.choice(['d8b050', 'c89a3c', 'e0c068', 'b89040']); b.cyl((x, 0, z), (x + dx, h, z + dz), .012, .008, 4, 'plain', c, False); b.lathe([(0, 0)]); b.cyl((x + dx, h - .02, z + dz), (x + dx * 1.5, h + .17, z + dz * 1.5), .032, .01, 5, 'fabric', c)
    for x in (-2.6, 2.6): [post(b, x, z, .8, .05) for z in (-2.1, 0, 2.1)]; beam(b, (x, .6, -2.1), (x, .6, 2.1), .03)
    with b.at(1.7, 0, .2, 20): post(b, 0, 0, 1.9, .05); beam(b, (-.6, 1.4, 0), (.6, 1.4, 0), .035); b.box((-.24, .85, -.1), (.24, 1.5, .1), 'fabric', '7a5a48', .06, .3, bottom=True); b.lathe([(0, 1.5), (.14, 1.56), (.16, 1.7), (.1, 1.82), (0, 1.84)], 'fabric', 'c8b080', 12); b.cyl((0, 1.78, 0), (0, 1.8, 0), .27, seg=16, layer='fabric', col='c8a050'); b.cyl((0, 1.8, 0), (0, 1.95, 0), .15, .12, 14, 'fabric', 'c8a050')
    b.meta = dict(box=[5, 4], flat=1); b.done('field')
    b = B(); a = B()                                         # ветряная мельница: корпус и крылья отдельно
    b.lathe([(1.75, 0), (1.7, .8), (1.5, .85), (1.42, 2.6), (1.2, 4.6), (1.32, 4.62), (1.3, 4.75)], 'concrete', 'b8ac98', 18, True); b.lathe([(1.52, .85), (1.24, 4.6)], 'plaster', 'e4dcc8', 18); b.lathe([(1.4, 4.75), (1.2, 5.3), (.75, 5.85), (.2, 6.1), (0, 6.12)], 'shingle', '7a4a38', 18)
    with b.at(0, 0, 1.55): b.box((-.45, 0, -.1), (.45, 1.7, .06), 'planks', '7a4a2c', .03); b.box((-.55, 1.65, -.2), (.55, 1.8, .16), 'planks', '5a3a24', .02, bottom=True); b.box((-.6, 0, .02), (.6, .12, .6), 'concrete', 'a8a294', .03)
    for y, an in ((2.4, 0), (3.6, 0), (2.4, 120), (3.4, 240)):
        with b.at(0, y, 0, an): z = 1.5 - y * .06; b.box((-.24, -.3, z - .12), (.24, .3, z + .02), 'planks', '5a3a24', .02, bottom=True); b.patch((-.18, -.24, z + .025), (.36, 0, 0), (0, .48, 0), WIN, (.9, .5, .6), 9)
    b.cyl((0, 5.15, .8), (0, 5.15, 1.75), .12, seg=10, layer='bark', col='7a6048')
    [bag(b, 1.5 + (i % 2) * .5, (i // 2) * .17, .9 + (i % 2) * .15, 20 + i * 7, 'd8c8a0') for i in range(5)]; bag(b, -1.6, 0, 1.0, 60, 'd8c8a0'); b.meta = dict(r=1.75, spin=['mill_v', 0, 5.15, 1.75]); b.done('mill')
    a.cyl((0, 0, -.05), (0, 0, .2), .2, .16, 12, 'bark', '7a6048')
    for i in range(4):
        with a.at(0, 0, .1, 0, 1, 0, i * 90): a.box((-.05, .1, -.03), (.05, 3.3, .03), 'planks', 'a08058', .01, bottom=True); [a.box((.05, .7 + k * .32, -.015), (.75, .73 + k * .32, .015), 'planks', 'a08058', .004, bottom=True) for k in range(9)]; a.box((.72, .68, -.015), (.75, 3.3, .015), 'planks', 'a08058', .004, bottom=True); a.patch((.06, .72, -.02), (.66, 0, 0), (0, 2.5, 0), 'fabric', 'e8dcc0', .6, both=True)
    a.meta = dict(noground=1); a.done('mill_v')
    b = B()                                                  # лесопилка под навесом
    [post(b, x, z, 2.5) for x in (-2.1, 0, 2.1) for z in (-1.2, 1.2)]; roof2(b, 4.9, 3.1, 2.5, .8, 'corrug', '8a6a50'); [beam(b, (x, 2.45, -1.2), (x, 2.45, 1.2)) for x in (-2.1, 0, 2.1)]
    b.box((-1.7, .55, -.4), (1.5, .72, .4), 'planks', '9a7e5c', .02, bottom=True); [b.box((x, 0, z), (x + .1, .55, z + .1), 'planks', '7a6248', .01) for x in (-1.6, -.1, 1.3) for z in (-.38, .28)]; b.cyl((.1, .74, -.02), (.1, .74, .02), .42, seg=30, layer='rust', col='d8dcdc'); [b.box((.1 + .42 * cos(k * .2094) - .02, .74 + .42 * sin(k * .2094) - .02, -.012), (.1 + .42 * cos(k * .2094) + .02, .74 + .42 * sin(k * .2094) + .02, .012), 'rust', 'e8ecec', .002, bottom=True) for k in range(30)]
    b.cyl((-1.6, .87, -.12), (-.25, .87, -.12), .15, .14, 10, 'bark', 'b89a80'); b.box((1.55, 0, -.35), (2., .75, .35), 'paint', 'c2782a', .05); b.cyl((1.75, .75, 0), (1.75, 1.25, 0), .05, seg=8, layer='rust', col='5a5450'); b.cyl((.15, .3, .3), (1.6, .35, .3), .03, seg=6, layer='plain', col='1c1d1e')
    logs(b, -1., 2.1, 3); stack(b, 1.3, 2.1); [b.patch((.4 + i * .1, .02 + i * .03, -1.0), (.8 - i * .2, 0, 0), (0, .02, -.6 + i * .1), 'plain', 'e0c490', 1) for i in range(3)]; b.lathe([(0, 0)]); b.cyl((.8, 0, -.95), (.8, .26, -.95), .5, .05, 12, 'forest', 'f0d8a0'); b.meta = dict(box=[4.6, 3.4]); b.done('sawmill')
    b = B()                                                  # печь для кирпича
    b.lathe([(1.3, 0), (1.32, .5), (1.2, 1.1), (.9, 1.65), (.5, 2.), (.42, 2.6), (.5, 2.62), (.5, 2.75), (.36, 2.75), (.34, 2.4)], 'brick', 'c88868', 20);
    with b.at(0, 0, 1.15): b.box((-.5, 0, -.3), (.5, .95, .2), 'brick', 'b07858', .05); b.box((-.3, .08, .15), (.3, .62, .215), 'plain', '1a1412', .02, bottom=True); b.patch((-.26, .1, .22), (.52, 0, 0), (0, .4, 0), LAMP, 'ff7a28', 1); b.box((-.38, .66, .14), (.38, .76, .28), 'concrete', 'a8a294', .02, bottom=True)
    bricks(b, 1.75, .3, n=5, ry=15); bricks(b, 1.7, -.65, n=3, ry=-10); logs(b, -1.75, .1, 3, 1.0, .09, 90); b.box((-1.4, 0, 1.2), (-.8, .28, 1.7), 'planks', '8a7258', .02); [b.box((-1.36 + i * .15, .28, 1.25), (-1.24 + i * .15, .36, 1.65), 'plain', 'a86a48', .01) for i in range(4)]; b.meta = dict(r=1.45, light=[0, .6, 1.7], smoke=[0, 2.8, 0]); b.done('kiln')
    b = B()                                                  # плавильня
    b.box((-1.5, 0, -1.1), (1.5, .2, 1.1), 'concrete', '8a867c', .05); b.lathe([(0, .2), (.95, .2), (1., .5), (.92, 1.9), (.6, 2.4), (.45, 2.5), (.42, 3.6), (.52, 3.62), (.52, 3.75), (.4, 3.75)], 'rust', '8a7a70', 20); [b.lathe([(r_, y), (r_ + .05, y + .03), (r_ + .05, y + .1), (r_, y + .13)], 'paint', '4a4e50', 20) for r_, y in ((.99, .5), (.96, 1.1), (.93, 1.7))]
    with b.at(0, .2, .9): b.box((-.32, .15, -.1), (.32, .6, .12), 'paint', '3a3d40', .03, bottom=True); b.patch((-.24, .2, .125), (.48, 0, 0), (0, .33, 0), LAMP, 'ff6a20', 1); b.box((-.09, .02, .1), (.09, .06, .95), 'rust', '6a5a50', .01, bottom=True); b.patch((-.05, .065, .95), (.1, 0, 0), (0, .02, -.85), LAMP, 'ffa040', 1)
    b.cyl((0, .0, 2.0), (0, .4, 2.0), .22, .3, 14, 'rust', '5a5450'); b.cyl((0, .36, 2.0), (0, .37, 2.0), .26, seg=14, layer=LAMP, col='ff9030'); [b.box((-1.9 + k * .12 * (j % 2), .02 + j * .11, .3 + k * .22), (-1.4 + k * .12 * (j % 2), .11 + j * .11, .3 + k * .22 + .17), 'rust', 'c8ccd0', .02, bottom=True) for j in range(3) for k in range(3)]; b.box((1.15, .2, -.5), (1.75, 1., .4), 'paint', '6a7a4a', .06); b.tube([(1.45, 1., -.1), (1.45, 1.5, -.1), (.9, 1.5, -.1)], .09, 10, 'rust', '8a8078'); b.meta = dict(r=1.6, light=[0, .9, 1.7], smoke=[0, 3.8, 0]); b.done('smelter')
    b = B()                                                  # ткацкий станок
    [b.box((x - .05, 0, z - .05), (x + .05, 1.7, z + .05), 'planks', OAK, .012) for x in (-.8, .8) for z in (-.55, .55)]; [b.box((-.85, y, z - .05), (.85, y + .1, z + .05), 'planks', '9a7050', .012, bottom=True) for y in (1.6, .3) for z in (-.55, .55)]; [b.box((x - .05, 1.6, -.6), (x + .05, 1.7, .6), 'planks', '9a7050', .012, bottom=True) for x in (-.8, .8)]; b.cyl((-.8, .85, .5), (.8, .85, .5), .08, seg=12, layer='planks', col='c8a070'); b.cyl((-.8, .85, -.5), (.8, .85, -.5), .1, seg=12, layer='fabric', col='e8dcc0'); b.patch((-.65, .86, .5), (1.3, 0, 0), (0, .06, -.55), 'fabric', 'b04a38', .3, both=True); b.patch((-.65, .92, -.05), (1.3, 0, 0), (0, .02, -.45), 'fabric', 'f0e8d4', .3, both=True); [b.patch((-.65, .87 + .055 * k / 3, .5 - k * .17), (1.3, 0, 0), (0, .007, -.05), 'fabric', 'e8c060', 1, both=True) for k in range(4)]; [b.box((-.7, y, -.06), (.7, y + .05, 0), 'planks', 'c8a070', .008, bottom=True) for y in (.7, 1.2)]; b.box((-.5, 0, .75), (.5, .45, 1.05), 'planks', 'a08058', .02)
    [b.cyl((1.15, k * .22, -.3 + j * .32), (1.15, k * .22 + .2, -.3 + j * .32), .13, seg=12, layer='fabric', col=c) for k, j, c in ((0, 0, 'b04a38'), (0, 1, '4a6a8a'), (1, .5, 'e0c068'), (0, 2, '6a8a5a'))]; b.meta = dict(box=[2.2, 1.6]); b.done('weaver')
    b = B()                                                  # перегонный куб
    b.box((-1.5, 0, -.8), (1.5, .16, .8), 'concrete', '9a968a', .04); b.box((-1.2, .16, -.5), (-.1, .65, .5), 'brick', 'b07858', .03); b.patch((-.95, .22, .505), (.6, 0, 0), (0, .3, 0), LAMP, 'ff7a28', 1)
    with b.at(-.65, .65, 0): b.lathe([(.5, 0), (.58, .3), (.55, .75), (.3, 1.05), (.12, 1.2), (.1, 1.45)], 'paint', 'c87a40', 20); [b.lathe([(.57, y), (.6, y + .03), (.57, y + .06)], 'paint', 'e0a060', 20) for y in (.1, .6)]
    b.tube([(-.65, 2.05, 0), (-.5, 2.25, 0), (-.1, 2.3, 0), (.5, 1.7, 0)], .05, 10, 'paint', 'c87a40'); P = [(.7 + .24 * cos(k * .7), 1.7 - k * .035, .24 * sin(k * .7)) for k in range(36)]; b.tube(P, .025, 6, 'paint', 'd89058'); b.cyl((.7, .3, 0), (.7, 1.75, 0), .36, seg=18, layer=GLASS, col='4a6a70'); [b.lathe([(0, 0)]) or b.cyl((.7, y, 0), (.7, y + .05, 0), .38, seg=18, layer='paint', col=IRON) for y in (.28, 1.72)]; b.cyl((1.25, .16, .35), (1.25, .6, .35), .18, seg=14, layer='paint', col='a93a2c'); b.cyl((1.25, .16, -.2), (1.25, .6, -.2), .18, seg=14, layer='paint', col='a93a2c'); b.meta = dict(box=[3, 1.6], light=[-.6, .6, 1.], smoke=[-.6, 2.4, 0]); b.done('still')
    b = B()                                                  # рынок: два прилавка под пёстрыми тентами
    for sx, c1, c2 in ((-1.7, 'c8463a', 'f0e6d0'), (1.7, '3f7a8a', 'f0e6d0')):
        with b.at(sx, 0, 0, -sx * 5):
            b.box((-1.3, 0, -.1), (1.3, .85, .6), 'planks', 'a07850', .03); b.box((-1.4, .85, -.2), (1.4, .92, .7), 'planks', 'c09a68', .015, bottom=True); [post(b, x, z, 2.3, .045, 'b89a78') for x in (-1.35, 1.35) for z in (-.9, .75)]
            for i in range(7): x = -1.5 + i * .43; b.patch((x, 2.2, 1.15), (.43, 0, 0), (0, .5, -2.2), 'fabric', c1 if i % 2 else c2, 1, both=True); b.patch((x, 1.98, 1.16), (.43, 0, 0), (0, .23, 0), 'fabric', c1 if i % 2 else c2, 1, both=True)
            for j in range(4):
                x = -1.05 + j * .7; b.box((x - .28, .92, -.05), (x + .28, 1.1, .5), 'planks', '8a6a48', .015); c = R.choice(['b8321f', 'c8862a', '7a9a3a', '8a5a8a', 'd8b040']); [b.lathe_at((x - .18 + (k % 4) * .12, 1.13 + (k // 8) * .06, .05 + (k // 4 % 2) * .2 + .04 * (k % 2)), .065, c) for k in range(11)]
            b.box((-1.2, 0, -.85), (-.7, .4, -.45), 'planks', '9a7a55', .02); b.cyl((.9, 0, -.7), (.9, .5, -.7), .22, .25, 14, 'planks', '8a6a48')
    b.cyl((-3., 2.5, -1.), (3., 2.5, -1.), .012, seg=4, col='2a2a2a'); [b.cyl((x, 2.36, -1.), (x, 2.46, -1.), .04, seg=8, layer=LAMP, col='ffd080') for x in np.arange(-2.7, 2.8, .6)]; b.meta = dict(box=[6.2, 2.2], light=[0, 2.2, .6]); b.done('market')

def beauty():
    b = B(); b.box((-1.1, 0, -1.1), (1.1, .25, 1.1), 'concrete', 'b0a898', .04); b.box((-.8, .25, -.8), (.8, .45, .8), 'concrete', 'a09888', .04, bottom=True); b.box((-.5, .45, -.5), (.5, 1.65, .5), 'concrete', '7a4a40', .04, bottom=True); b.box((-.6, 1.65, -.6), (.6, 1.8, .6), 'concrete', 'b0a898', .04, bottom=True); b.box((-.35, .9, .5), (.35, 1.3, .53), 'paint', 'c8a050', .01, bottom=True)
    BR = '6a7a5c'; [b.cyl((s_ * .13, 1.8, 0), (s_ * .1, 2.65, 0), .12, .13, 10, 'paint', BR) for s_ in (1, -1)]; [b.box((s_ * .14 - .1, 1.8, -.1), (s_ * .14 + .1, 1.9, .22), 'paint', BR, .04, bottom=True) for s_ in (1, -1)]; b.lathe([(0, 0)]);
    with b.at(0, 2.6, 0): b.lathe([(.24, 0), (.3, .1), (.26, .4), (.32, .72), (.2, .9), (.09, .95), (.09, 1.02), (.15, 1.1), (.16, 1.25), (.1, 1.36), (0, 1.38)], 'paint', BR, 14)
    b.tube([(.3, 3.38, 0), (.5, 3.7, .1), (.42, 4.15, .15)], .075, 9, 'paint', BR); b.tube([(-.3, 3.38, 0), (-.46, 3.0, .08), (-.3, 2.75, .25)], .075, 9, 'paint', BR); b.cyl((.42, 4.1, .15), (.42, 4.3, .15), .05, .1, 10, 'paint', 'c8a050'); b.lathe([(0, 0)]); b.cyl((.42, 4.3, .15), (.42, 4.5, .15), .1, .01, 10, LAMP, 'ffb050'); [b.lathe_at((R.uniform(-.9, .9), .3, .95 + R.uniform(-.08, .08)), .06, c) for c in ('d05a5a', 'e8d060', 'e8e4f0', 'd05a5a', 'c88ad0')]; b.meta = dict(r=1.2, light=[.4, 4.4, .5]); b.done('statue')
    b = B(); q = random.Random(5); [b.box((-.95 * cos(a * .5236) - .13, 0, .95 * sin(a * .5236) * .8 - .13), (-.95 * cos(a * .5236) + .13, .17, .95 * sin(a * .5236) * .8 + .13), 'concrete', q.choice(['b0a898', 'a09888', 'c0b8a8']), .06) for a in range(12)]; b.cyl((0, 0, 0), (0, .12, 0), .9, .8, 18, 'forest', '9a8068')
    for i in range(46): a, d = q.uniform(0, 6.28), .8 * math.sqrt(q.random()); x, z, h = d * cos(a), d * sin(a) * .85, q.uniform(.22, .42); b.cyl((x, .1, z), (x, h, z), .008, seg=4, layer='plain', col='5a7a3a', caps=False); c = q.choice(['d84a4a', 'f0d060', 'f0f0e8', 'c070c8', 'e88a40']); [b.patch((x - .03 * sin(k * 1.257), h, z + .03 * cos(k * 1.257)), (.06 * sin(k * 1.257), 0, -.06 * cos(k * 1.257)), (.085 * cos(k * 1.257), .03, .085 * sin(k * 1.257)), 'plain', c, 1, both=True) for k in range(5)]; b.cyl((x, h, z), (x, h + .025, z), .028, seg=6, layer='plain', col='e0a030')
    b.meta = dict(r=.9, flat=1); b.done('flowers')
    b = B(); b.lathe([(2.1, 0), (2.15, .4), (2.05, .5), (1.85, .5), (1.8, .12), (0, .12)], 'concrete', 'c0b8a8', 28); b.cyl((0, .3, 0), (0, .34, 0), 1.83, seg=28, layer=GLASS, col='2a5a68'); b.lathe([(.35, .1), (.25, .5), (.2, 1.), (.32, 1.05), (.95, 1.2), (1., 1.32), (.9, 1.3), (.2, 1.18)], 'concrete', 'd0c8b8', 24); b.cyl((0, 1.24, 0), (0, 1.26, 0), .88, seg=24, layer=GLASS, col='2a5a68'); b.lathe([(.16, 1.2), (.12, 1.7), (.2, 1.75), (.45, 1.85), (.42, 1.92), (.1, 1.85), (.08, 2.1), (0, 2.12)], 'concrete', 'd0c8b8', 20)
    for i in range(12):
        a = i * .5236; P = [(r_ * cos(a), y, r_ * sin(a)) for r_, y in ((.42, 1.9), (.62, 1.86), (.78, 1.65), (.88, 1.3))]; b.tube(P, .016, 4, GLASS, 'a0d0e0'); P = [(r_ * cos(a), y, r_ * sin(a)) for r_, y in ((.98, 1.32), (1.2, 1.25), (1.4, .9), (1.5, .36))]; b.tube(P, .02, 4, GLASS, 'a0d0e0')
    b.meta = dict(r=2.15, light=[0, 1.6, 1.2], water=1); b.done('fountain')
    b = B()                                                  # въездная арка
    for x in (-3.4, 3.4): b.box((x - .55, 0, -.55), (x + .55, 3.9, .55), 'brick', 'c09078', .05); b.box((x - .7, 0, -.7), (x + .7, .5, .7), 'concrete', 'a8a294', .05); b.box((x - .7, 3.9, -.7), (x + .7, 4.12, .7), 'concrete', 'b8b0a0', .04, bottom=True); b.cyl((x, 4.12, 0), (x, 4.5, 0), .1, seg=10, layer='paint', col=DARK); b.lathe([(0, 0)]); b.cyl((x, 4.5, 0), (x, 4.85, 0), .2, .16, 12, LAMP, 'ffd890')
    P = [(3.4 * cos(a), 4.1 + 1.5 * sin(a), 0) for a in np.linspace(0, pi, 19)]; b.tube(P, .09, 8, 'paint', '3a4448'); b.tube([(x * .93, y - .5, 0) for x, y, z in P], .06, 8, 'paint', '3a4448'); [beam(b, P[i], (P[i][0] * .93, P[i][1] - .5, 0), .03, 'paint', '3a4448') for i in range(1, 18)]; b.box((-1.9, 4.45, -.05), (1.9, 5.25, .05), 'planks', '6a4028', .03, bottom=True); [b.box((-1.8, y, .05), (1.8, y + .05, .075), 'paint', 'c8a050', .005, bottom=True) for y in (4.52, 5.13)]
    b.meta = dict(arch=1); b.done('arch')
    b = B(); b.lathe([(0, 0), (.3, 0), (.34, .05), (.3, .11), (.16, .14), (.14, .19), (0, .2)], 'paint', '5b6048', 18); [b.cyl((.22 * cos(i * 1.047), .11, .22 * sin(i * 1.047)), (.22 * cos(i * 1.047), .14, .22 * sin(i * 1.047)), .025, seg=7, layer='rust', col='c0c0bc') for i in range(6)]; b.cyl((0, .2, 0), (0, .22, 0), .05, seg=8, layer=LAMP, col='ff4030'); b.meta = dict(r=.3, flat=1); b.done('mine')
    b = B(); b.box((-.6, 0, -.4), (.6, .12, .4), 'concrete', '8a867c', .03); [b.cyl((x, .12, -.12), (x, 1., -.12), .2, seg=14, layer='paint', col='c2482a') or b.lathe([(0, 0)]) or b.cyl((x, 1., -.12), (x, 1.12, -.12), .2, .07, 14, 'paint', 'c2482a') for x in (-.26, .26)]; b.tube([(-.26, 1.14, -.12), (0, 1.25, 0), (.26, 1.14, -.12)], .03, 7, 'rust', '6a6e70'); b.tube([(0, 1.25, 0), (0, 1.1, .3), (0, .95, .62)], .05, 9, 'paint', DARK); b.cyl((0, .95, .6), (0, .88, .82), .06, .1, 12, 'rust', '5a5450'); b.cyl((0, .9, .78), (0, .89, .82), .05, seg=10, layer=LAMP, col='ff8030'); b.box((-.12, .5, .1), (.12, .72, .14), 'paint', 'e0b030', .01, bottom=True); b.meta = dict(r=.6, light=[0, 1., 1.]); b.done('flame')

# ================= ОРИЕНТИРЫ =================
def marks():
    b = B()                                                  # лёгкий двухмоторный самолёт с погнутой стойкой
    with b.at(0, 1.55, 0, 0, 1, -3, 4):
        N = 18; prof = [(-5.6, .16, .5), (-4.6, .34, .3), (-2.6, .72, .08), (0, .95, 0), (2.2, .95, -.02), (3.4, .78, -.1), (4.2, .45, -.2), (4.6, .12, -.25)]
        for (z0, r0, y0), (z1, r1, y1) in zip(prof[:-1], prof[1:]):
            P, Nn, UV = [], [], []
            for z, r_, y in ((z0, r0, y0), (z1, r1, y1)):
                for i in range(N + 1): a = 2 * pi * i / N; P.append((r_ * cos(a), y + r_ * sin(a), z)); Nn.append((cos(a), sin(a), (r0 - r1) / (z1 - z0))); UV.append((i / N * 2, z / 2.2))
            W = N + 1; b.add(P, Nn, UV, [(i, i + 1, W + i + 1, W + i)[::-1] for i in range(N)], 'paint', 'e0dcd0')
        [b.box((s_ * .955 - .02, .1 - 0, -1.8 + k * .8), (s_ * .955 + .01, .42, -1.4 + k * .8), GLASS, '1c2c34', .01, bottom=True) for s_ in (1, -1) for k in range(5)]; b.box((-.62, .35, 2.5), (.62, .72, 3.35), GLASS, '1c2c34', .12, bottom=True)
        for s_ in (1, -1):
            b.box((s_ * .6, -.35, -.7), (s_ * 6.4, -.2, .95), 'paint', 'd8d4c8', .07, 1.2, bottom=True); b.box((s_ * 4.6, -.19, -.68), (s_ * 5.2, -.185, .93), 'paint', 'c2482a', .001, bottom=True); b.cyl((s_ * 2.2, -.2, -.6), (s_ * 2.2, -.2, 1.7), .36, .32, 14, 'paint', 'e0dcd0'); b.cyl((s_ * 2.2, -.2, 1.7), (s_ * 2.2, -.2, 1.95), .14, .03, 10, 'paint', 'c2482a')
            for k in range(3):
                with b.at(s_ * 2.2, -.2, 1.78, 0, 1, 0, k * 120 + 20): b.box((-.07, .1, -.015), (.07, 1.05, .015), 'paint', DARK, .01, bottom=True)
            b.cyl((s_ * 2.2, -.5, .2), (s_ * 2.2, -1.25, .2), .05, seg=8, layer='rust', col=IRON); b.box((s_ * .1, .55, -5.5), (s_ * 2., .63, -4.6), 'paint', 'd8d4c8', .03, bottom=True);
        b.box((-.05, .5, -5.6), (.05, 2.1, -4.7), 'paint', 'e0dcd0', .04, bottom=True); b.box((-.06, 1.4, -5.6), (.06, 1.9, -4.7), 'paint', 'c2482a', .04, bottom=True)
    for x in (-2.2, 2.2):
        with b.at(x, .3, .2): tire(b, .3, .2)
    b.meta = dict(box=[2.4, 9.5], L=10, W=2.4); b.done('plane')
    b = B(); q = random.Random(9)                            # разбитый вертолёт
    with b.at(0, .75, 0, 0, 1, 6, 14):
        b.lathe([(0, 0)]); prof = [(-1.9, .5, .3), (-1., .95, .05), (.6, 1.05, 0), (1.8, .85, -.1), (2.5, .4, -.25), (2.65, .06, -.3)]
        for (z0, r0, y0), (z1, r1, y1) in zip(prof[:-1], prof[1:]):
            P, Nn, UV = [], [], []
            for z, r_, y in ((z0, r0, y0), (z1, r1, y1)):
                for i in range(17): a = 2 * pi * i / 16; P.append((r_ * cos(a), y + r_ * .95 * sin(a), z)); Nn.append((cos(a), sin(a), (r0 - r1) / (z1 - z0))); UV.append((i / 8, z / 2.2))
            gl = z0 >= 1.8; b.add(P, Nn, UV, [(i, i + 1, 17 + i + 1, 17 + i)[::-1] for i in range(16)], GLASS if gl else 'paint', '1c2c34' if gl else '5b6048')
        b.cyl((0, .35, -1.7), (0, .8, -5.4), .26, .12, 10, 'paint', '5b6048'); b.box((-.05, .5, -5.7), (.05, 1.9, -5.1), 'paint', '5b6048', .03, bottom=True); [b.box((s_ * 1.0 - .02, -.3, -.7), (s_ * 1.0 + .02, .6, .5), 'plain', '151515', .01, bottom=True) for s_ in (1, -1)]; b.box((-.45, .9, -.9), (.45, 1.35, .6), 'paint', '4b5038', .1, bottom=True); b.cyl((0, 1.35, -.1), (0, 1.75, -.1), .1, seg=10, layer='rust', col=IRON)
        for k, (l, dr) in enumerate(((3.9, -.35), (2.2, .1), (4.1, -.7), (1.1, .3))):
            with b.at(0, 1.7, -.1, k * 90 + 25): b.patch((.1, 0, -.14), (0, 0, .28), (l, dr, 0), 'paint', '2b2e30', 1, both=True)
    [b.box((q.uniform(-3, 3), 0, q.uniform(-3, 3)), (q.uniform(-3, 3), .05, q.uniform(-3, 3)), 'rust', '4a4a40', .01) if 0 else None for _ in range(5)]; b.meta = dict(box=[2.4, 5]); b.done('heli')
    b = B()                                                  # лодка
    n = 14
    for s_ in (1, -1):
        P, Nn, UV, F = [], [], [], []
        for i in range(n + 1):
            t = i / n; z = -1.7 + 3.6 * t; w = .72 * (1 - max(0, t - .45) ** 2 * 3.25); w = max(.01, w); up = .5 + .18 * t * t
            for k, (wx, y) in enumerate(((0, .02 + .16 * max(0, t - .7)), (w * .72, .1 + .1 * t), (w, up))): P.append((s_ * wx, y, z)); Nn.append((s_ * .8, -.5 if k < 2 else 0, 0)); UV.append((z / 1.7, k * .3))
        for i in range(n):
            for k in range(2): f = (i * 3 + k, i * 3 + k + 1, (i + 1) * 3 + k + 1, (i + 1) * 3 + k); F.append(f if s_ < 0 else f[::-1])
        b.add(P, Nn, UV, F, 'planks', '5a7a80'); b.add([(p[0] * .95, p[1] + .02, p[2]) for p in P], [(-a, -c, 0) for a, c, _ in Nn], UV, [f[::-1] for f in F], 'planks', 'a08860'); b.tube([P[i * 3 + 2] for i in range(n + 1)], .035, 6, 'planks', 'd8c8a8')
    b.box((-.72, .1, -1.72), (.72, .52, -1.64), 'planks', '5a7a80', .02, bottom=True); [b.box((-.62, .34, z), (.62, .39, z + .26), 'planks', 'b89a70', .01, bottom=True) for z in (-1.1, -.1)]; [b.cyl((s_ * .3, .42, -1.2), (s_ * .5, .55, 1.3), .022, seg=6, layer='planks', col='c8a878') for s_ in (1, -1)]; b.meta = dict(box=[1.4, 3.5]); b.done('boat')
    b = B()                                                  # секция причала 4 м вдоль Z
    [b.box((-1.05, .42, -2. + i * .25), (1.05, .49, -2. + i * .25 + .22), 'planks', R.choice(['a89880', '988870', 'b0a088']), .008, bottom=True) for i in range(16)]; [b.cyl((x, -2.6, z), (x, .85 if abs(z) > 1 else .42, z), .09, seg=9, layer='bark', col='7a6a58') for x in (-1., 1.) for z in (-1.8, 0, 1.8)]; [beam(b, (x, .36, -2), (x, .36, 2), .07) for x in (-.8, .8)]; b.meta = dict(flat=1); b.done('pier')
    b = B()                                                  # «Надежда»: рыболовный сейнер, нос к +Z, ватерлиния на y = 0
    n = 22; col = [('a03a2c', 'rust'), ('34627e', 'paint'), ('e8e2d2', 'paint')]
    def st(t):                                               # полуширина палубы, высота борта, острота днища
        w = 2.05 * min(1, (.72 + t * 1.6)) * (1 - max(0, (t - .55) / .45) ** 2.3); return max(.03, w), 1.15 + .9 * max(0, t - .45) ** 1.6 * 2.2 + .15 * max(0, .2 - t) * 3, max(0, (t - .6) / .4)
    Z = [-6.2 + 12.6 * i / n for i in range(n + 1)]; rows = []
    for i in range(n + 1): t = i / n; w, h, k = st(t); q = 1 - .55 * k; rows.append([(0, -.95 + .8 * k * k, Z[i] - .7 * k), (w * .62 * q, -.72 + .5 * k * k, Z[i] - .5 * k), (w * .93 * q, .06, Z[i] - .25 * k), (w, h - .28, Z[i]), (w * 1.03, h, Z[i] + .06 * k)])
    for s_ in (1, -1):
        for a, c in enumerate(((0, 0), (1, 0), (2, 1), (3, 2))):
            P, Nn, UV, F = [], [], [], []
            for i, r in enumerate(rows):
                for p in (r[a], r[a + 1]):
                    P.append((s_ * p[0], p[1], p[2])); d = rows[min(n, i + 1)][a][0] - rows[max(0, i - 1)][a][0]; Nn.append((s_, -.7 if a == 0 else -.25, -d * 1.1)); UV.append((p[2] / 2.2, p[1] / 2.2))
            for i in range(n): f = (i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); F.append(f if s_ > 0 else f[::-1])
            b.add(P, Nn, UV, F, col[c[1]][1], col[c[1]][0])
            if a == 3: b.add([(x * .95, y, z) for x, y, z in P], [(-x, 0, 0) for x, _, _ in Nn], UV, [f[::-1] for f in F], 'paint', 'c8c0ac')
        b.tube([(s_ * r[4][0], r[4][1] + .02, r[4][2]) for r in rows], .055, 6, 'planks', '8a5a38'); b.tube([(s_ * r[4][0] * .97, r[4][1] + .55, r[4][2]) for r in rows[13:]], .022, 5, 'paint', 'e8e2d2')
        for r in rows[13::2]: b.cyl((s_ * r[4][0] * .97, r[4][1], r[4][2]), (s_ * r[4][0] * .97, r[4][1] + .55, r[4][2]), .02, seg=5, layer='paint', col='e8e2d2')
        for z in (-3.8, -1.2): b.cyl((s_ * 2.16, .35, z - .1), (s_ * 2.16, .35, z + .1), .3, seg=14, layer='rust', col='2a2a2a'); b.cyl((s_ * 2.08, .6, z), (s_ * 1.98, 1.2, z), .02, seg=4, col='c8b088')
    b.box((-1.5, -.7, -6.22), (1.5, 1.45, -6.12), 'paint', '34627e', .05, bottom=True)   # корма
    for i in range(n - 1): w0, w1, y = st(i / n)[0] * .97, st((i + 1) / n)[0] * .97, .72 + .75 * max(0, i / n - .5); b.add([(-w0, y, Z[i]), (w0, y, Z[i]), (w1, y, Z[i + 1]), (-w1, y, Z[i + 1])], [(0, 1, 0)] * 4, [(-w0 / 2, Z[i] / 2), (w0 / 2, Z[i] / 2), (w1 / 2, Z[i + 1] / 2), (-w1 / 2, Z[i + 1] / 2)], [(0, 3, 2, 1)], 'planks', 'a08860')
    b.box((-1.35, .7, -4.6), (1.35, 2.75, -.9), 'paint', 'ece6d8', .06, .8, bottom=True); b.box((-1.5, 2.75, -4.8), (1.5, 2.85, -.6), 'paint', '8a5a38', .03, bottom=True)   # каюта
    b.box((-1.15, 2.85, -3.3), (1.15, 4.55, -1.), 'paint', 'ece6d8', .06, .8, bottom=True); b.box((-1.4, 4.55, -3.55), (1.4, 4.68, -.6), 'paint', '3a6a78', .04, bottom=True)   # рубка
    for x in (-.74, 0, .74): b.box((x - .33, 3.45, -1.02), (x + .33, 4.25, -.96), 'paint', '5a4030', .02, bottom=True); b.patch((x - .27, 3.52, -.955), (.54, 0, 0), (0, .66, 0), GLASS, 'a8c0c4', 9)
    for s_ in (1, -1):
        for z in (-2.8, -1.7): b.box((s_ * 1.13 - .03, 3.45, z - .36), (s_ * 1.13 + .03, 4.2, z + .36), 'paint', '5a4030', .02, bottom=True); b.patch((s_ * 1.165, 3.52, z + .3 * s_), (0, 0, -.6 * s_), (0, .6, 0), WIN, (.9, .5, .6), 9)
        for z in (-4., -3., -2.): b.cyl((s_ * 1.3, 1.85, z), (s_ * 1.39, 1.85, z), .22, seg=14, layer='paint', col='8a5a38'); b.cyl((s_ * 1.31, 1.85, z), (s_ * 1.4, 1.85, z), .15, seg=12, layer=WIN, col=(.9, .5, .6))
        with b.at(s_ * 1.42, 1.5, -1.3, 90 * s_): b.tube([(.3 * cos(k * .524), .3 * sin(k * .524), .04) for k in range(13)], .07, 6, 'paint', 'd8502c')   # спасательный круг
        text(b, 'НАДЕЖДА', s_ * 2.0, .5, 1.75, .42, 'paint', 'f0ece2', .02, 90 * s_ - 3 * s_)
        for z in (-4.6, -2.6, -.8): b.cyl((s_ * 1.42, 2.85, z), (s_ * 1.42, 3.45, z), .02, seg=5, layer='paint', col='e8e2d2')
        b.cyl((s_ * 1.42, 3.45, -4.6), (s_ * 1.42, 3.45, -.8), .024, seg=5, layer='paint', col='e8e2d2')
    b.box((-.4, .75, -.9), (.4, 2.45, -.84), 'planks', '6a4630', .03, bottom=True); b.cyl((0, 2.6, -.86), (0, 2.6, -.78), .1, seg=10, layer=LAMP, col='ffe0a0')
    b.cyl((0, 2.85, -4.1), (0, 4.5, -4.25), .42, .36, 16, 'rust', '2a3036'); b.cyl((0, 3.7, -4.17), (0, 4.1, -4.21), .43, .41, 16, 'paint', 'c8402e')   # труба
    b.cyl((0, .7, 1.5), (0, 7.2, 1.5), .11, .07, 10, 'planks', 'c8a878'); b.cyl((0, 1.6, 1.6), (0, 4.6, 4.9), .07, .05, 8, 'planks', 'c8a878'); b.cyl((0, 6.9, 1.5), (0, 4.6, 4.9), .016, seg=4, col='2a2a2a'); b.cyl((0, 7., 1.5), (0, 2.1, 6.2), .016, seg=4, col='2a2a2a'); b.cyl((0, 4.55, 4.85), (0, 2.6, 4.85), .02, seg=4, col='2a2a2a'); b.box((-.12, 2.35, 4.75), (.12, 2.6, 4.95), 'rust', 'c8862e', .03, bottom=True)
    [b.cyl((s_ * 1.9, 1.2, 1.1), (0, 6.6, 1.5), .016, seg=4, col='2a2a2a') for s_ in (1, -1)]; b.box((-.6, 5.6, 1.44), (.6, 5.68, 1.56), 'planks', 'c8a878', .02, bottom=True); b.cyl((0, 7.2, 1.5), (0, 7.4, 1.5), .09, seg=8, layer=LAMP, col='fff0c0')
    b.box((-.95, .72, 2.3), (.95, 1.15, 4.2), 'planks', '7a5a40', .05, bottom=True); [b.box((-1., 1.15, 2.3 + i * .48), (1., 1.22, 2.72 + i * .48), 'planks', R.choice(['a89070', '98805e']), .015, bottom=True) for i in range(4)]   # трюм
    b.box((.3, 1.22, 2.6), (.9, 1.75, 3.2), 'planks', 'b89a70', .03, bottom=True); b.box((-.8, 1.22, 3.1), (-.1, 1.65, 3.8), 'planks', '9a7a50', .03, bottom=True); bag(b, -.4, 1.22, 2.7, .5)
    b.cyl((-.55, 1.35, 5.1), (.55, 1.35, 5.1), .2, seg=12, layer='rust', col='5a5450'); [b.box((x - .06, .95, 4.95), (x + .06, 1.5, 5.25), 'rust', '7a4a38', .02, bottom=True) for x in (-.6, .6)]   # брашпиль
    [b.cyl((x, .75, z), (x, 1.5, z), .24, seg=14, layer='rust', col=c) for x, z, c in ((-1.2, .3, '3f6a94'), (-1.25, -.35, 'c8862e'), (1.2, -.2, '3f6a94'))]
    b.cyl((0, 1.45, 6.35), (0, 2.5, 6.5), .035, seg=6, layer='paint', col='e8e2d2'); b.meta = dict(box=[4.1, 12.6], light=[0, 7.3, 1.5]); b.done('ship')
    b = B(); w = B()                                         # колесо обозрения: опоры и колесо
    for z in (-1.1, 1.1):
        [beam(b, (s_ * 4.2, 0, z * 1.5), (0, 9.4, z), .17, 'paint', '6a8088') for s_ in (1, -1)]; beam(b, (-2.3, 4.2, z * 1.27), (2.3, 4.2, z * 1.27), .09, 'paint', '6a8088'); [b.box((s_ * 4.2 - .5, 0, z * 1.5 - .5), (s_ * 4.2 + .5, .3, z * 1.5 + .5), 'concrete', 'a09a8e', .05) for s_ in (1, -1)]
    b.cyl((0, 9.4, -1.3), (0, 9.4, 1.3), .28, seg=16, layer='paint', col='c2482a'); b.box((-2.2, 0, 2.3), (2.2, .25, 4.6), 'planks', '9a8060', .03); b.box((2.6, 0, 2.4), (4., 2.2, 3.9), 'siding', 'c8b050', .03); b.patch((2.75, 1., 3.92), (1.1, 0, 0), (0, .8, 0), WIN, (.5, .5, .6), 9); b.box((2.4, 2.2, 2.2), (4.2, 2.35, 4.1), 'paint', 'c2482a', .03, bottom=True); b.meta = dict(box=[8.6, 3.4], spin=['ferris_v', 0, 9.4, 0]); b.done('ferris')
    for z in (-.75, .75): P = [(8. * cos(a), 8. * sin(a), z) for a in np.linspace(0, 2 * pi, 33)]; w.tube(P, .07, 6, 'paint', '8aa0a8'); w.tube([(p[0] * .72, p[1] * .72, z) for p in P], .045, 5, 'paint', '8aa0a8'); [w.cyl((0, 0, z), (8 * cos(k * pi / 6), 8 * sin(k * pi / 6), z), .045, seg=5, layer='paint', col='8aa0a8') for k in range(12)]
    [w.cyl((8 * cos(k * pi / 6), 8 * sin(k * pi / 6), -.85), (8 * cos(k * pi / 6), 8 * sin(k * pi / 6), .85), .05, seg=6, layer='rust', col=IRON) for k in range(12)]; w.meta = dict(noground=1, cabins=12); w.done('ferris_v')
    b = B(); cc = 'd05a3a'; b.lathe([(0, -1.7), (.5, -1.68), (.72, -1.5), (.76, -1.05), (.74, -1.02), (.68, -1.02)], 'paint', 'ffffff', 16); b.lathe([(.85, -.18), (.6, .02), (.15, .16), (0, .17)], 'paint', 'ffffff', 16, True); [b.cyl((.68 * cos(k * 1.571 + .78), -1.05, .68 * sin(k * 1.571 + .78)), (.68 * cos(k * 1.571 + .78), -.15, .68 * sin(k * 1.571 + .78)), .02, seg=5, layer='rust', col='c0c0bc') for k in range(4)]; b.meta = dict(noground=1); b.done('ferris_c')
    b = B()                                                  # копёр шахты
    for x in (-1.6, 1.6):
        for z in (-1.4, 1.4): b.cyl((x * 1.25, 0, z * 1.3), (x * .6, 9.2, z * .5), .14, .11, 8, 'rust', '7a4a38')
    for y0, y1 in ((.4, 3.2), (3.2, 6.), (6., 9.)):
        k0, k1 = 1.25 - .65 * y0 / 9.2, 1.25 - .65 * y1 / 9.2; m0, m1 = 1.3 - .8 * y0 / 9.2, 1.3 - .8 * y1 / 9.2
        for z in (-1.4, 1.4): beam(b, (-1.6 * k0, y0, z * m0), (1.6 * k1, y1, z * m1), .05, 'rust', '7a4a38'); beam(b, (-1.6 * k1, y1, z * m1), (1.6 * k1, y1, z * m1), .06, 'rust', '7a4a38')
        for x in (-1.6, 1.6): beam(b, (x * k0, y0, -1.4 * m0), (x * k1, y1, 1.4 * m1), .05, 'rust', '7a4a38'); beam(b, (x * k1, y1, -1.4 * m1), (x * k1, y1, 1.4 * m1), .06, 'rust', '7a4a38')
    b.box((-1.5, 9.2, -1.2), (1.5, 9.35, 1.2), 'planks', '7a6048', .02, bottom=True)
    for z in (-.5, .5): b.cyl((0, 10.1, z - .06), (0, 10.1, z + .06), 1.05, seg=26, layer='rust', col='5a4a40'); b.cyl((0, 10.1, z - .08), (0, 10.1, z + .08), .2, seg=12, layer='paint', col='c2782a'); [b.box((s_ * .9 - .06, 9.35, z - .16), (s_ * .3 + .06, 10.1, z - .1), 'rust', '7a4a38', .01, bottom=True) for s_ in (1, -1)]; b.cyl((1.05, 10.1, z), (6.2, 1.2, z), .02, seg=4, col='2a2a2a'); b.cyl((-1.02, 10.1, z), (-.4, .4, z), .02, seg=4, col='2a2a2a')
    for s_ in (1, -1): b.cyl((5.6, 0, s_ * 1.), (.9, 8.6, s_ * .6), .13, .1, 8, 'rust', '7a4a38')
    b.box((-1.1, 0, -1.1), (1.1, .5, 1.1), 'concrete', '8a867c', .06); b.box((-.8, .5, -.8), (.8, 2.7, .8), 'rust', '5a5450', .03); b.box((-.6, .5, .78), (.6, 2.4, .84), 'plain', '141414', .01, bottom=True); b.meta = dict(box=[4, 3.6]); b.done('minehead')
    b = B()                                                  # маяк
    b.lathe([(3., 0), (3., .7), (2.6, .75)], 'concrete', 'a09a8e', 24)
    for i in range(6): y0, y1 = .7 + i * 2.1, .7 + (i + 1) * 2.1; r0, r1 = 2.3 - i * .17, 2.3 - (i + 1) * .17; b.lathe([(r0, y0), (r1, y1)], 'plaster', 'c8402e' if i % 2 else 'f0ece2', 26)
    b.lathe([(1.3, 13.3), (1.85, 13.5), (1.85, 13.65), (0, 13.65)], 'concrete', '8a867c', 24); [b.cyl((1.75 * cos(k * .349), 13.65, 1.75 * sin(k * .349)), (1.75 * cos(k * .349), 14.5, 1.75 * sin(k * .349)), .025, seg=5, layer='paint', col=DARK) for k in range(18)]; b.tube([(1.75 * cos(k * .349), 14.5, 1.75 * sin(k * .349)) for k in range(19)], .035, 6, 'paint', DARK); b.lathe([(1., 13.65), (1., 15.4)], GLASS, 'a8c8c8', 12); b.cyl((0, 13.9, 0), (0, 15., 0), .42, seg=14, layer=LAMP, col='fff0c0'); b.lathe([(1.2, 15.4), (.9, 15.9), (.2, 16.4), (.06, 17.1), (0, 17.1)], 'paint', 'c8402e', 20)
    with b.at(0, .7, 2.28): b.box((-.6, 0, -.25), (.6, 2.1, .1), 'planks', '5a3a24', .04); b.box((-.8, -.7, -.1), (.8, 0, .9), 'concrete', 'a09a8e', .05)
    for i, a in enumerate((60, 180, 300, 60)):
        with b.at(0, 3.4 + i * 2.6, 0, a): z = 2.12 - (2.7 + i * 2.6) / 2.1 * .17; b.box((-.28, -.4, z - .1), (.28, .4, z + .1), 'plaster', 'f0ece2', .02, bottom=True); b.patch((-.2, -.32, z + .105), (.4, 0, 0), (0, .64, 0), WIN, (.9, .5, .6), 9)
    b.meta = dict(r=2.9, light=[0, 14.4, 1.]); b.done('lighthouse')
    b = B()                                                  # опора ЛЭП
    for x in (-1, 1):
        for z in (-1, 1): b.cyl((x * 1.6, 0, z * 1.6), (x * .32, 13.4, z * .32), .08, .05, 6, 'rust', '8a9090'); b.box((x * 1.6 - .3, 0, z * 1.6 - .3), (x * 1.6 + .3, .3, z * 1.6 + .3), 'concrete', 'a09a8e', .04)
    for i in range(6):
        y0, y1 = .6 + i * 2.1, .6 + (i + 1) * 2.1; k0, k1 = 1.6 - 1.28 * y0 / 13.4, 1.6 - 1.28 * y1 / 13.4
        for s_ in (1, -1): beam(b, (-k0, y0, s_ * k0), (k1, y1, s_ * k1), .03, 'rust', '8a9090'); beam(b, (k0, y0, s_ * k0), (-k1, y1, s_ * k1), .03, 'rust', '8a9090'); beam(b, (s_ * k0, y0, -k0), (s_ * k1, y1, k1), .03, 'rust', '8a9090'); beam(b, (s_ * k0, y0, k0), (s_ * k1, y1, -k1), .03, 'rust', '8a9090')
    for y, l in ((10.2, 3.4), (12.6, 2.6)):
        beam(b, (-l, y, 0), (l, y, 0), .06, 'rust', '8a9090'); [beam(b, (s_ * l, y, 0), (s_ * .4, y + .8, 0), .035, 'rust', '8a9090') for s_ in (1, -1)]
        for s_ in (1, -1): [b.lathe([(0, 0)]) or b.cyl((s_ * l * .95, y - .18 - k * .14, 0), (s_ * l * .95, y - .1 - k * .14, 0), .09, .05, 9, 'paint', '6a4a3a') for k in range(5)]
    b.meta = dict(box=[3.4, 3.4]); b.done('pylon')
    b = B()                                                  # танк, застывший на въезде
    G = '5f6848'; b.box((-1.5, .55, -3.), (1.5, 1.35, 3.), 'paint', G, .16, 1.2, bottom=True); b.patch((-1.45, .75, 3.35), (2.9, 0, 0), (0, .62, -.75), 'paint', G, 1, both=True)
    for s_ in (1, -1):
        b.box((s_ * 1.2, .12, -3.2), (s_ * 1.85, .95, 3.2), 'rust', '4a4640', .3, .8); b.box((s_ * 1.1, 1.05, -3.1), (s_ * 1.95, 1.15, 3.2), 'paint', G, .03, bottom=True); [b.cyl((s_ * 1.84, .48, -2.5 + k * 1.), (s_ * 1.93, .48, -2.5 + k * 1.), .36, seg=16, layer='paint', col='4b5038') for k in range(6)]; [b.box((s_ * 1.18, .06 if abs(z) < 3 else .2, z), (s_ * 1.88, .16, z + .1), 'rust', '5a564e', .01, bottom=True) for z in np.arange(-3., 3., .24)]
    with b.at(0, 1.35, -.2, 24): b.lathe([(1.25, 0), (1.3, .3), (1., .75), (.4, .86), (0, .86)], 'paint', G, 22); b.cyl((0, .42, 1.1), (0, .62, 5.), .11, .09, 12, 'paint', G); b.cyl((0, .5, 2.9), (0, .53, 3.5), .16, seg=12, layer='paint', col=G); b.cyl((0, .615, 4.9), (0, .625, 5.02), .13, seg=12, layer='rust', col=DARK); b.cyl((.45, .75, -.2), (.45, .95, -.2), .3, seg=14, layer='paint', col='4b5038'); b.box((-.9, .1, -1.6), (.9, .55, -1.1), 'rust', '4a4640', .04, bottom=True); b.patch((-1.28, .3, .2), (.01, 0, .4), (.12, .2, 0), 'paint', 'c2482a', 1, both=True)
    b.meta = dict(box=[3.8, 6.6], L=6.6, W=3.8); b.done('tank')
    b = B()                                                  # строительный кран
    b.box((-1.6, 0, -1.6), (1.6, .5, 1.6), 'concrete', 'a09a8e', .06); Y0 = 'd8a030'
    for i in range(8):
        y0, y1 = .5 + i * 1.75, .5 + (i + 1) * 1.75; [b.cyl((x * .6, y0, z * .6), (x * .6, y1, z * .6), .06, seg=6, layer='paint', col=Y0) for x in (-1, 1) for z in (-1, 1)]
        for s_ in (1, -1): beam(b, (-.6, y0, s_ * .6), (.6, y1, s_ * .6), .035, 'paint', Y0); beam(b, (s_ * .6, y0, -.6), (s_ * .6, y1, .6), .035, 'paint', Y0); beam(b, (-.6, y1, s_ * .6), (.6, y1, s_ * .6), .035, 'paint', Y0)
    with b.at(0, 14.5, 0, 35):
        b.box((-.7, 0, -.7), (.7, .3, .7), 'paint', DARK, .04, bottom=True); b.box((.3, .3, .2), (1.4, 1.9, 1.4), 'paint', Y0, .06, bottom=True); b.patch((.45, .8, 1.41), (.85, 0, 0), (0, .8, 0), GLASS, '1c2c34', 1)
        for i in range(9): x0, x1 = -4. + i * 1.6, -4. + (i + 1) * 1.6; [b.cyl((x0, .4, z), (x1, .4, z), .05, seg=5, layer='paint', col=Y0) for z in (-.4, .4)]; b.cyl((x0, 1.3, 0), (x1, 1.3, 0), .05, seg=5, layer='paint', col=Y0); [beam(b, (x0, .4, z), (x0 + .8, 1.3, 0), .025, 'paint', Y0) for z in (-.4, .4)]; [beam(b, (x0 + .8, 1.3, 0), (x1, .4, z), .025, 'paint', Y0) for z in (-.4, .4)]
        b.box((-4.4, -.5, -.6), (-3., .5, .6), 'concrete', '8a867c', .05, bottom=True); b.cyl((0, .3, 0), (0, 3.4, 0), .08, seg=6, layer='paint', col=Y0); [b.cyl((0, 3.4, 0), (x, 1.3, 0), .02, seg=4, col='2a2a2a') for x in (-3.8, 5., 9.6)]; b.cyl((8., .4, 0), (8., -7., 0), .015, seg=4, col='2a2a2a'); b.box((7.1, -7.9, -.5), (8.9, -7.2, .5), 'planks', 'a08058', .02, bottom=True)
    b.meta = dict(box=[3.2, 3.2]); b.done('crane')
    b = B(); q = random.Random(12)                           # тюк сена, крест, качели — мелочи новых мест
    b.cyl((-.62, .62, 0), (.62, .62, 0), .62, seg=20, layer='fabric', col='d8b45a'); [b.cyl((s_ * .625, .62, 0), (s_ * .63, .62, 0), r_, seg=18, layer='fabric', col=c) for s_ in (1, -1) for r_, c in ((.58, 'c8a04a'), (.38, 'e0c070'), (.18, 'b89040'))]; [b.cyl((x, .62, 0), (x + .04, .62, 0), .628, seg=20, layer='fabric', col='8a7a50') for x in (-.35, .3)]; b.meta = dict(box=[1.3, 1.2]); b.done('hay')
    b = B(); b.box((-.05, 0, -.05), (.05, 1.25, .05), 'planks', '8a7a68', .01); b.box((-.38, .8, -.04), (.38, .9, .04), 'planks', '8a7a68', .01, bottom=True); b.box((-.4, 0, .1), (.4, .16, 1.5), 'forest', '8a7258', .08); [b.lathe_at((q.uniform(-.25, .25), .2, q.uniform(.2, .6)), .045, c) for c in ('e8e4d8', 'd05a5a', 'e8e4d8')]; b.meta = dict(r=.3); b.done('grave')
    b = B(); [b.cyl((x, 0, s_ * .75), (x, 2.1, 0), .045, seg=8, layer='paint', col='b8502e') for x in (-1.5, 1.5) for s_ in (1, -1)]; b.cyl((-1.5, 2.1, 0), (1.5, 2.1, 0), .05, seg=8, layer='paint', col='b8502e'); [b.box((x - .24, .5 + dy, z - .1), (x + .24, .54 + dy, z + .1), 'planks', 'a08058', .008, bottom=True) or [b.cyl((x + s_ * .2, .54 + dy, z), (x + s_ * .2, 2.1, 0), .01, seg=4, layer='rust', col='8a8a88') for s_ in (1, -1)] for x, z, dy in ((-.7, .12, 0), (.7, -.3, .04))]; b.meta = dict(box=[3.1, .6]); b.done('swing')

# ================= ТЕХНИКА =================
def park():
    """Парк: карусель с лошадками (крутится вокруг своей оси), американские горки, качающаяся лодка."""
    def ball(b, x, y, z, rx, ry, rz, layer, col, tilt=0, seg=12):
        P, N, UV, F = [], [], [], []; n = 8; t = math.radians(tilt)
        for j in range(n + 1):
            for i in range(seg + 1):
                a, h = 2 * pi * i / seg, pi * j / n - pi / 2; q = np.array([cos(h) * cos(a), sin(h), -cos(h) * sin(a)]); v = q * (rx, ry, rz); m = q / (rx, ry, rz); m /= np.linalg.norm(m); rot = lambda w: np.array([w[0], w[1] * cos(t) - w[2] * sin(t), w[1] * sin(t) + w[2] * cos(t)]); P.append(rot(v) + (x, y, z)); N.append(rot(m)); UV.append((i / seg, j / n))
        F = [(j * (seg + 1) + i, j * (seg + 1) + i + 1, (j + 1) * (seg + 1) + i + 1, (j + 1) * (seg + 1) + i) for j in range(n) for i in range(seg)]; b.add(P, N, UV, F, layer, col)
    def horse(b, coat, mane, sad):
        ball(b, 0, 1.12, 0, .2, .23, .52, 'paint', coat); ball(b, 0, 1.16, -.36, .2, .22, .24, 'paint', coat); ball(b, 0, 1.18, .34, .19, .23, .22, 'paint', coat)
        b.cyl((0, 1.22, .38), (0, 1.72, .68), .16, .1, 10, 'paint', coat); ball(b, 0, 1.74, .84, .085, .1, .25, 'paint', coat, 28); [b.cyl((s_ * .06, 1.84, .7), (s_ * .07, 1.97, .68), .035, .006, 6, 'paint', coat) for s_ in (1, -1)]
        b.tube([(0, 1.88, .66), (0, 1.72, .5), (0, 1.5, .38), (0, 1.36, .26)], .055, 7, 'fabric', mane); b.tube([(0, 1.24, -.56), (0, 1.16, -.76), (0, .86, -.84), (0, .7, -.78)], .06, 7, 'fabric', mane)
        for x, z, k, f in ((.11, .4, .3, .26), (-.11, .42, .12, .34), (.11, -.4, -.22, -.3), (-.11, -.38, -.1, -.34)): b.cyl((x, 1.02, z), (x, .72, z + k * .8), .075, .05, 8, 'paint', coat); b.cyl((x, .72, z + k * .8), (x, .42, z + f * .7), .048, .038, 8, 'paint', coat); b.cyl((x, .43, z + f * .7), (x, .35, z + f * .72), .05, .055, 8, 'paint', DARK)
        ball(b, 0, 1.31, -.02, .22, .08, .24, 'fabric', sad); b.cyl((0, 1.36, .2), (0, 1.46, .2), .03, seg=6, layer='paint', col=sad); b.tube([(.1, 1.7, .9), (.13, 1.5, .5), (.1, 1.4, .2)], .014, 5, 'fabric', sad); b.tube([(-.1, 1.7, .9), (-.13, 1.5, .5), (-.1, 1.4, .2)], .014, 5, 'fabric', sad)
    b = B(); w = B()
    b.lathe([(4.7, 0), (4.7, .22), (4.55, .3), (4.1, .3)], 'concrete', 'b8b0a0', 40); [b.box((-1.2, 0, 4.4 + i * .3), (1.2, .28 - i * .14, 4.75 + i * .3), 'planks', '9a8060', .02) for i in range(2)]
    b.box((-3.2, 0, 5.2), (-2., 2., 6.2), 'siding', 'c8b050', .03); b.box((-3.35, 2., 5.05), (-1.85, 2.14, 6.4), 'paint', 'c2482a', .03, bottom=True); b.patch((-3., 1., 6.22), (.8, 0, 0), (0, .7, 0), WIN, (.5, .5, .6), 9); b.meta = dict(box=[9.2, 9.2], spin=['carousel_v', 0, .3, 0], axis='y'); b.done('carousel')
    w.lathe([(0, -.02), (4.3, -.02), (4.35, .06), (4.3, .12), (0, .12)], 'planks', 'a88a60', 40); w.lathe([(.75, .12), (.75, .5), (.62, .6), (.55, 3.2), (.8, 3.5), (.8, 3.7)], 'paint', 'e8dcc0', 24)
    [w.patch((.63 * cos(a), .9, -.63 * sin(a)), (.5 * -sin(a + .4), 0, -.5 * cos(a + .4)), (0, 1.8, 0), WIN, (.4, .5, .55), 9) for a in np.linspace(0, 2 * pi, 7)[:-1]]
    for k in range(16):                                      # шатёр из красных и белых клиньев
        a0, a1 = 2 * pi * k / 16, 2 * pi * (k + 1) / 16; c = 'c2402c' if k % 2 else 'efe6d2'; pt = lambda r, y, a: np.array([r * cos(a), y, -r * sin(a)]); am = (a0 + a1) / 2
        for (r0, y0, r1, y1) in ((4.6, 3.45, 2.4, 4.35), (2.4, 4.35, .12, 5.7)):
            n = norm(np.array([(y1 - y0) * cos(am), r0 - r1, -(y1 - y0) * sin(am)])); w.add([pt(r0, y0, a0), pt(r0, y0, a1), pt(r1, y1, a1), pt(r1, y1, a0)], [n] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2, 3)], 'fabric', c); w.add([pt(r0, y0 - .03, a0), pt(r0, y0 - .03, a1), pt(r1, y1 - .03, a1), pt(r1, y1 - .03, a0)], [-n] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(3, 2, 1, 0)], 'fabric', c)
        w.cyl(pt(4.6, 3.45, a0), pt(4.6, 3.45, a1), .05, seg=6, layer='paint', col='d8a848'); w.lathe_at(pt(4.5, 3.25, am), .07, c) if hasattr(w, 'lathe_at') else None
        n = norm(np.array([cos(am), 0, -sin(am)])); p0, p1, p2 = pt(4.6, 3.45, a0), pt(4.6, 3.45, a1), pt(4.6, 2.98, am); w.add([p0, p2, p1], [n] * 3, [(0, 1), (.5, 0), (1, 1)], [(0, 1, 2)], 'fabric', 'e8c060' if k % 2 else 'c2402c'); w.add([p0, p2, p1], [-n] * 3, [(0, 1), (.5, 0), (1, 1)], [(2, 1, 0)], 'fabric', 'e8c060' if k % 2 else 'c2402c')
        w.cyl(pt(4.5, 3.42, am), pt(4.5, 3.32, am), .055, seg=8, layer=LAMP, col='ffe0a0')
    w.cyl((0, 5.65, 0), (0, 6.3, 0), .05, .03, 8, 'paint', 'd8a848'); ball(w, 0, 6.35, 0, .13, .13, .13, 'paint', 'd8a848')
    for k in range(10):
        a = 2 * pi * k / 10; r = 3.35 if k % 2 else 2.35; x, z = r * cos(a), -r * sin(a); y = .12 + (.35 if k % 3 == 0 else .1 if k % 3 == 1 else .22)
        w.cyl((x, .12, z), (x, 3.9, z), .03, seg=8, layer='paint', col='d8a848')
        with w.at(x, y, z, math.degrees(a) + 180, .92): horse(w, ['efe8d8', '8a5a3a', '3a3634', 'c8a070', 'b8b4ac'][k % 5], ['5a3a24', '2a2422', 'd8d0c0'][k % 3], ['c2402c', '3f6a94', '4f8a58', 'c8862e'][k % 4])
    w.meta = dict(noground=1); w.done('carousel_v')
    # горки: замкнутый путь, две трубы, шпалы, опоры
    b = B(); n = 84; pt = []
    for i in range(n):
        t = 2 * pi * i / n; x = 12.6 * cos(t); z = 5. * sin(t) * (1 + .22 * cos(2 * t)); h = 1. + 6.2 * max(0, math.exp(-((t - 1.9) / .62) ** 2)) + 3.6 * math.exp(-((t - 3.7) / .4) ** 2) + 2.4 * math.exp(-((t - 4.9) / .34) ** 2); pt.append(np.array([x, h, z]))
    for i in range(n):
        a, c, d = pt[i - 1], pt[i], pt[(i + 1) % n]; e = pt[(i + 2) % n]; f0 = norm(d - a); f1 = norm(e - c); up = np.array([0, 1., 0]); s0 = norm(np.cross(f0, up)); s1 = norm(np.cross(f1, up))
        for k in (.42, -.42): b.cyl(c + s0 * k, d + s1 * k, .06, seg=7, layer='paint', col='c8482e')
        b.cyl(c - up * .28, d - up * .28, .085, seg=7, layer='paint', col='8aa0a8'); b.cyl(c + s0 * .44, c - up * .28, .035, seg=5, layer='rust', col=IRON); b.cyl(c - s0 * .44, c - up * .28, .035, seg=5, layer='rust', col=IRON); b.cyl(c + s0 * .44, c - s0 * .44, .035, seg=5, layer='rust', col=IRON)
        if i % 6 == 0:
            g = c - up * .3
            if c[1] > 2.2: [b.cyl((g[0] + s0[0] * q, 0, g[2] + s0[2] * q), g, .09, .07, 8, 'paint', 'd8d2c4') for q in (.3 + c[1] * .16, -.3 - c[1] * .16)]; b.cyl((g[0] + s0[0] * (.15 + c[1] * .08), c[1] * .48, g[2] + s0[2] * (.15 + c[1] * .08)), (g[0] - s0[0] * (.15 + c[1] * .08), c[1] * .48, g[2] - s0[2] * (.15 + c[1] * .08)), .05, seg=6, layer='paint', col='d8d2c4')
            else: b.cyl((g[0], 0, g[2]), g, .09, .07, 8, 'paint', 'd8d2c4')
            b.cyl((g[0], 0, g[2]), (g[0], .12, g[2]), .26, seg=12, layer='concrete', col='a09a8e')
    for j, col in ((21, 'c8862e'), (23, '3f6a94'), (25, '3f6a94')):      # застывший на вершине поезд
        c, d = pt[j], pt[j + 1]; f = norm(d - c); yaw = math.degrees(math.atan2(f[0], f[2])); pit = -math.degrees(math.asin(f[1]))
        with b.at(c[0], c[1] + .1, c[2], yaw, 1, pit): b.box((-.5, .08, -.72), (.5, .3, .72), 'paint', col, .08, bottom=True); [b.box((s_ * .5 - .04, .25, -.72), (s_ * .5 + .04, .62, .72), 'paint', col, .03, bottom=True) for s_ in (1, -1)]; [b.box((-.44, .28, z - .1), (.44, .85, z), 'fabric', '3a3432', .04, bottom=True) for z in (-.5, .15)]; b.box((-.46, .25, .66), (.46, .66, .78), 'paint', col, .06, bottom=True); [b.cyl((s_ * .42, .02, z), (s_ * .52, .02, z), .1, seg=10, layer='rust', col=IRON) for s_ in (1, -1) for z in (-.5, .5)]
    b.box((-3.6, 0, 6.2), (3.6, .85, 8.2), 'planks', '9a8060', .03); [b.cyl((x, .85, z), (x, 3.3, z), .07, seg=8, layer='paint', col='d8d2c4') for x in (-3.3, 0, 3.3) for z in (6.5, 7.9)]; b.box((-4., 3.3, 5.9), (4., 3.42, 8.5), 'corrug', 'c2482a', .03, bottom=True); [b.box((3.6 + i * .3, 0, 6.6), (3.9 + i * .3, .7 - i * .17, 7.8), 'planks', '8a7050', .02) for i in range(4)]
    b.box((-2.2, 3.42, 8.3), (2.2, 4.2, 8.42), 'paint', '3a3d40', .03); text(b, 'ВИХРЬ', 0, 3.81, 8.43, .6, LAMP, 'ffd080', .03); b.meta = dict(box=[26, 11], light=[0, 3.1, 7.4]); b.done('coaster')

def wheel_at(b, x, y, z, r, w, a=-90):
    with b.at(x, y, z, 0, 1, 0, a): tire(b, r, w)
def moto():      # мотоцикл: едет вдоль +Z
    b = B(); ST, CH = '8a8e90', 'd4d8d8'
    for z in (-.74, .76):
        with b.at(0, .34, z, 0, 1, 0, -90):
            b.lathe([(.245, -.05), (.3, -.062), (.335, -.03), (.342, 0), (.335, .03), (.3, .062), (.245, .05), (.235, 0), (.245, -.05)], 'plain', '1c1c1e', 28); b.lathe([(.222, -.03), (.246, -.036), (.246, .036), (.222, .03), (.222, -.03)], 'rust', CH, 28); b.cyl((0, -.07, 0), (0, .07, 0), .04, seg=12, layer='rust', col=ST); b.cyl((0, .055, 0), (0, .062, 0), .12, seg=18, layer='rust', col='a8acac')
            for k in range(16): a = k * pi / 8; q = a + (.35 if k % 2 else -.35); b.cyl((cos(q) * .035, (.05 if k % 4 < 2 else -.05), sin(q) * .035), (cos(a) * .228, 0, sin(a) * .228), .0045, seg=4, layer='rust', col=CH, caps=False)
            for k in range(26): a = k * 2 * pi / 26; b.cyl((cos(a) * .337, (-1) ** k * .012, sin(a) * .337), (cos(a) * .35, (-1) ** k * .012, sin(a) * .35), .018, seg=5, layer='plain', col='161618')
    F = 'paint'
    for x in (-.075, .075):
        b.tube([(x, .34, .76), (x, .62, .655)], .03, 10, 'rust', ST); b.tube([(x, .6, .662), (x, .98, .52)], .02, 10, 'rust', CH)
        b.tube([(x * 1.2, .34, -.74), (x * 1.2, .38, -.2)], .022, 8, F, DARK); b.tube([(x * 1.5, .4, -.62), (x * 1.6, .78, -.45)], .017, 8, 'rust', CH)
        [b.cyl((x * 1.5 + (x * .1) * (k - 1.5) * .1, .44 + k * .04, -.6 + k * .02), (x * 1.6, .455 + k * .04, -.594 + k * .02), .034, seg=9, layer='rust', col=ST) for k in range(7)]
    b.box((-.12, .88, .5), (.12, .92, .6), 'rust', ST, .012, bottom=True); b.tube([(0, .93, .52), (0, .84, .38), (0, .78, .1), (0, .72, -.3)], .032, 9, F, DARK); b.tube([(0, .86, .46), (0, .5, .36), (0, .3, .26), (0, .27, -.1), (0, .36, -.26), (0, .72, -.3)], .026, 9, F, DARK); b.tube([(0, .74, -.3), (0, .82, -.7)], .022, 8, F, DARK)
    b.box((-.13, .28, -.2), (.13, .5, .22), 'rust', '7a7e80', .05, bottom=True); [b.cyl((sg * .13, .39, z), (sg * .165, .39, z), .085, .075, 14, 'rust', CH) for sg in (1, -1) for z in (-.1, .1)]
    for k in range(8): y = .5 + k * .03; r = .092 - .004 * k; b.cyl((0, y, .07 + k * .006), (0, y + .012, .07 + k * .006), r, r, 14, 'rust', '9a9e9e'); b.cyl((0, y, .07 + k * .006), (0, y + .03, .07 + k * .006), .062, seg=10, layer='rust', col='5a5e60')
    b.tube([(.05, .66, .16), (.09, .6, .28), (.12, .36, .3), (.15, .27, .12), (.16, .3, -.4)], .024, 10, 'rust', 'b89a70'); b.cyl((.16, .3, -.36), (.17, .36, -.98), .045, .05, 14, 'rust', CH); b.cyl((.17, .36, -.98), (.17, .361, -.99), .035, seg=12, layer='plain', col='08090a')
    prof = [(.52, .02, .82), (.46, .1, .845), (.34, .145, .86), (.18, .15, .855), (.04, .11, .83), (-.04, .05, .80)]; n = 14; V = [(cos(a) * w, y + sin(a) * h, z) for (z, w, y), h in zip(prof, (.02, .075, .1, .095, .06, .02)) for a in [k * 2 * pi / n for k in range(n)]]; m = len(prof); o = obj(V, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n)] + [tuple(range(n)), tuple(range((m - 1) * n, m * n))], 1); b.mesh(o, lambda c, n_, m_: ('paint', 'ffffff')); b.cyl((0, .94, .28), (0, .968, .28), .035, seg=14, layer='rust', col=CH)
    S = [(.02, .075, .85, .03), (-.12, .13, .84, .05), (-.32, .15, .85, .06), (-.5, .12, .885, .055), (-.72, .1, .91, .05), (-.86, .05, .92, .03)]; V = [(cos(a) * w, y + sin(a) * h, z) for z, w, y, h in S for a in [k * 2 * pi / n for k in range(n)]]; m = len(S); o = obj(V, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n)] + [tuple(range(n)), tuple(range((m - 1) * n, m * n))], 1); b.mesh(o, lambda c, n_, m_: ('fabric', '2a221c'))
    for z, a0, a1 in ((.76, 20, 150), (-.74, 15, 165)):           # крылья
        A = np.radians(np.linspace(a0, a1, 11)); P = [(x, .34 + sin(a) * .385 - abs(x) * .25, z - cos(a) * .385 * 1) for a in A for x in (-.075, 0, .075)]; N = [(x * 4, sin(a), -cos(a)) for a in A for x in (-.075, 0, .075)]; b.add(P, N, [(0, 0)] * len(P), [q for i in range(10) for k in (0, 1) for q in [(i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k + 3)]], 'paint', 'ffffff'); b.add([(x, y - .006, q) for x, y, q in P], [(-x, -y, -q) for x, y, q in N], [(0, 0)] * len(P), [(i * 3 + k + 3, i * 3 + k + 4, i * 3 + k + 1, i * 3 + k) for i in range(10) for k in (0, 1)], 'plain', '141516')
    b.tube([(-.36, 1.04, .3), (-.3, 1.07, .42), (-.1, 1.0, .53), (.1, 1.0, .53), (.3, 1.07, .42), (.36, 1.04, .3)], .014, 8, 'rust', CH); [b.cyl((s * .36, 1.04, .3), (s * .375, 1.02, .18), .02, seg=10, layer='plain', col='161616') or b.tube([(s * .31, 1.05, .4), (s * .4, 1.02, .28)], .006, 5, 'rust', CH) or b.tube([(s * .24, 1.05, .45), (s * .3, 1.2, .47)], .006, 5, 'rust', CH) or b.cyl((s * .31, 1.21, .478), (s * .312, 1.212, .462), .055, seg=14, layer='plain', col='202224') for s in (1, -1)]
    with b.at(0, .9, .62, 0, 1, 90): b.lathe([(0, -.09), (.05, -.08), (.085, -.02), (.095, .03), (.085, .04)], 'rust', CH, 18); b.lathe([(.086, .036), (.05, .052), (0, .056)], LAMP, 'fff2d0', 18)
    [b.cyl((x, .99, .57), (x, 1.02, .54), .035, seg=12, layer='plain', col='161819') for x in (-.045, .045)]; b.box((-.05, .84, -1.0), (.05, .9, -.93), RED, 'c0201a', .012, bottom=True); b.box((-.09, .68, -1.09), (.09, .8, -1.075), 'paint', 'e4e4de', .004, bottom=True); [b.cyl((s * .05, .87, -.95), (s * .16, .87, -.95), .008, seg=5, layer='rust', col=CH) or b.cyl((s * .16, .87, -.97), (s * .16, .87, -.93), .026, seg=10, layer='paint', col='e08a2a') for s in (1, -1)]
    for s in (1, -1): b.box((s * .15, .42, -.98), (s * .32, .74, -.5), 'fabric', '4a3422', .045, bottom=True); b.box((s * .146, .62, -.99), (s * .328, .76, -.49), 'fabric', '3a2818', .03, bottom=True); [b.box((s * .3, .56, z - .015), (s * .335, .7, z + .015), 'rust', 'b8a888', .005, bottom=True) for z in (-.86, -.62)]
    b.cyl((-.2, .98, -.82), (.2, .98, -.82), .075, seg=14, layer='fabric', col='55603c'); [b.cyl((x - .012, .98, -.82), (x + .012, .98, -.82), .08, seg=14, layer='fabric', col='2a2420') for x in (-.11, .11)]; b.tube([(-.1, .33, .05), (-.24, .3, .05)], .014, 7, 'rust', ST); b.tube([(.1, .33, .05), (.24, .3, .05)], .014, 7, 'rust', ST); b.tube([(-.06, .3, -.1), (-.26, .02, -.2)], .012, 6, 'rust', ST); b.box((-.07, .3, -.72), (-.058, .4, -.1), 'plain', '1a1a1a', .003, bottom=True)
    b.meta = dict(L=2.2, W=.8, H=1.2, wz=[], wr=.34, wx=.0, moto=1); b.done('car_moto')
def tractor():      # трактор вроде МТЗ: узкий капот, кабина-фонарь, крылья дугой
    b = B(); PT, D2 = 'ffffff', '2a2c2e'
    def hood(z0, z1, w, y0, y1, r): b.box((-w, y0, z0), (w, y1, z1), 'paint', PT, r, .4, bottom=True)
    hood(.1, 1.95, .34, .98, 1.5, .1); b.box((-.3, .62, -.2), (.3, 1.0, 1.85), 'rust', '4a4e50', .05, bottom=True); b.box((-.29, 1.02, 1.94), (.29, 1.44, 1.985), 'plain', '161819', .02, bottom=True); [b.box((-.27, y, 1.98), (.27, y + .018, 2.0), 'rust', 'a0a4a4', .004, bottom=True) for y in np.arange(1.07, 1.42, .055)]
    for s in (1, -1):
        b.cyl((s * .27, 1.3, 1.96), (s * .27, 1.3, 2.03), .085, .09, 16, 'rust', 'c6cacb'); b.cyl((s * .27, 1.3, 2.03), (s * .27, 1.3, 2.036), .075, seg=16, layer=LAMP, col='fff2d0')
        [b.box((s * .335, 1.16, z), (s * .347, 1.38, z + .035), 'plain', '1a1c1e', .004, bottom=True) for z in np.arange(1.15, 1.8, .075)]; b.box((s * .338, 1.03, .25), (s * .35, 1.09, 1.85), 'paint', 'c8322a', .004, bottom=True)
        wheel_at(b, s * .98, .78, -.85, .78, .42, -90 * s); wheel_at(b, s * .72, .46, 1.42, .46, .26, -90 * s); b.cyl((s * .3, .78, -.85), (s * .86, .78, -.85), .13, .1, 12, 'rust', '5a5e60'); b.cyl((s * .2, .52, 1.42), (s * .62, .46, 1.42), .06, seg=10, layer='rust', col='5a5e60')
        A = np.radians(np.linspace(-12, 128, 15)); c = lambda a, q: (.82 + sin(a) * q, -.85 + cos(a) * q); O, I = [], []      # крыло
        for a in A:
            for x in (.62, 1.24): y, z = c(a, .9); O.append((s * x, y, z)); I.append((s * x, y - sin(a) * .03, z - cos(a) * .03))
        F = [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(14)]; N = [(0, sin(a), cos(a)) for a in A for _ in (0, 1)]; b.add(O, N, [(0, 0)] * 30, F, 'paint', PT); b.add(I, [(0, -n[1], -n[2]) for n in N], [(0, 0)] * 30, F, 'plain', '1a1c1e'); b.tube([O[i * 2 + 1] for i in range(15)], .022, 7, 'paint', PT)
        b.box((s * .5, .5, .05), (s * .86, .54, .4), 'rust', '5a5e60', .01, bottom=True); b.tube([(s * .82, .54, .38), (s * .82, .8, .3)], .014, 6, 'rust', '5a5e60')
        for x, z in ((.56, .1), (.58, -.55), (.56, -1.35)): b.tube([(s * x, 1.15, z), (s * (x - .02), 2.36, z * .9 - .03)], .034, 8, 'paint', D2)
        b.add([(s * .57, 1.2, .08), (s * .57, 1.2, -1.33), (s * .55, 2.3, -1.24), (s * .55, 2.3, .06)], [(s, 0, 0)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2, 3)], kit.CLEAR, '26323a'); b.box((s * .52, 1.0, -1.36), (s * .6, 1.2, .12), 'paint', PT, .025, bottom=True); b.box((s * .6, 1.68, -.5), (s * .625, 1.71, -.38), 'rust', 'b4b8b8', .008, bottom=True)
        b.tube([(s * .55, 2.1, .1), (s * .8, 2.12, .2), (s * .82, 1.95, .2)], .012, 6, 'paint', D2); b.box((s * .74, 1.72, .19), (s * .9, 2.02, .23), 'paint', D2, .015, bottom=True); b.cyl((s * .46, 2.46, .18), (s * .46, 2.46, .27), .075, seg=12, layer='paint', col=D2); b.cyl((s * .46, 2.46, .27), (s * .46, 2.46, .276), .062, seg=12, layer=LAMP, col='fff2d0')
    b.add([(-.53, 1.5, .115), (.53, 1.5, .115), (.52, 2.3, .07), (-.52, 2.3, .07)], [(0, 0, 1)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2, 3)], kit.CLEAR, '26323a'); b.add([(-.53, 1.25, -1.37), (.53, 1.25, -1.37), (.52, 2.3, -1.27), (-.52, 2.3, -1.27)], [(0, 0, -1)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(3, 2, 1, 0)], kit.CLEAR, '26323a')
    b.box((-.56, .95, .04), (.56, 1.5, .14), 'paint', PT, .03, bottom=True); b.box((-.56, .9, -1.42), (.56, 1.25, -1.32), 'paint', PT, .03, bottom=True); b.box((-.66, 2.34, -1.42), (.66, 2.46, .2), 'paint', PT, .06, .4, bottom=True); b.box((-.4, 2.45, -1.0), (.3, 2.6, -.4), 'fabric', '55603c', .06, bottom=True); b.box((-.41, 2.45, -.74), (.31, 2.61, -.69), 'fabric', '2a2620', .008, bottom=True)
    b.box((-.5, .85, -1.3), (.5, 1.0, .05), 'plain', '202224', .02, bottom=True); b.box((-.24, 1.05, -.95), (.24, 1.2, -.5), 'fabric', '3a342e', .05, bottom=True); b.box((-.22, 1.2, -1.02), (.22, 1.7, -.9), 'fabric', '3a342e', .05, bottom=True)
    b.cyl((.2, 1.48, 1.3), (.2, 2.05, 1.3), .055, seg=12, layer='rust', col='7a6a5c'); b.cyl((.2, 1.62, 1.3), (.2, 1.92, 1.3), .08, seg=12, layer='rust', col='5a5450'); b.tube([(.2, 2.04, 1.3), (.2, 2.2, 1.3), (.2, 2.28, 1.22)], .045, 10, 'rust', '7a6a5c'); b.cyl((-.2, 1.48, 1.0), (-.2, 1.72, 1.0), .05, seg=12, layer='rust', col='8a8e90'); b.cyl((-.2, 1.72, 1.0), (-.2, 1.8, 1.0), .09, .075, 14, 'plain', '1a1c1e')
    b.box((-.38, .5, 1.96), (.38, .82, 2.14), 'rust', '6a4a38', .03, bottom=True); [b.box((x - .05, .48, 2.12), (x + .05, .84, 2.2), 'rust', '5a5e60', .015, bottom=True) for x in (-.27, -.09, .09, .27)]; b.tube([(-.3, .55, -1.35), (-.34, .45, -1.75)], .03, 7, 'rust', '6a6e70'); b.tube([(.3, .55, -1.35), (.34, .45, -1.75)], .03, 7, 'rust', '6a6e70'); b.cyl((-.42, .45, -1.75), (.42, .45, -1.75), .03, seg=8, layer='rust', col='6a6e70'); [b.box((s * .85 - .08, 1.5, -1.62), (s * .85 + .08, 1.58, -1.58), RED, 'c0201a', .01, bottom=True) for s in (1, -1)]
    b.meta = dict(L=3.9, W=2.4, H=2.5, wz=[], wr=.78, wx=.86); b.done('car_tractor')
def cars():
    moto(); tractor()
    # автобус: округлый кузов, окна и полосы облегают его поверхность
    c = Car('bus', 'e8e0cc'); W_ = 1.2; V = [(sg * w, y, z) for z, w, t in ((3.55, 1.12, 2.62), (-3.5, 1.16, 2.7)) for sg, y in ((1, .42), (1, t), (-1, t), (-1, .42))]
    o = obj(V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); m = o.modifiers.new('rnd', 'BEVEL'); m.width = .34; m.segments = 5; bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.modifier_apply(modifier='rnd')
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 1.12, 0), plane_no=(0, 1, 0)); bm.to_mesh(o.data); bm.free()     # граница двух красок
    arches(o, (2.25, -1.95), .52, W_); c.surf(o, None, lambda p_, n_: '2f6f7a' if p_[1] < 1.12 else 'e8e0cc'); b = c.b
    c.patch((0, 1.95, 5), (.98, 0, 0), (0, .46, 0), (0, 0, -1), GLASS, '26323a', n=8); c.patch((0, 1.95, -5), (.8, 0, 0), (0, .36, 0), (0, 0, 1), GLASS, '26323a', n=8); c.strip([(0, 1.5, 5), (0, 2.4, 5)], (0, 0, -1), .05, 'e8e0cc', 'paint', .014)
    for sg in (1, -1):
        for k, z in enumerate((2.3, 1.32, .34, -.64, -1.62, -2.6)):
            if sg < 0 and k in (0, 4): c.patch((sg * 3, 1.5, z), (0, 0, .4), (0, .92, 0), (-sg, 0, 0), GLASS, '2c3a42', n=6); [c.strip([(sg * 3, .6, z + q_), (sg * 3, 2.42, z + q_)], (-sg, 0, 0), .05, '2a2c2e', 'paint', .012) for q_ in (-.42, 0, .42)]
            else: c.patch((sg * 3, 1.86, z), (0, 0, .43), (0, .36, 0), (-sg, 0, 0), GLASS, '26323a', n=4); c.strip([(sg * 3, 2.08, z - .4), (sg * 3, 2.08, z + .4)], (-sg, 0, 0), .025, 'c8c4b8', 'paint', .012)
        c.strip([(sg * 3, 1.12, 3.3), (sg * 3, 1.12, -3.25)], (-sg, 0, 0), .06, 'd8a038', 'paint', .01, 20); c.strip([(sg * 3, 1.02, 3.3), (sg * 3, 1.02, -3.25)], (-sg, 0, 0), .025, 'f0e8d4', 'paint', .01, 20)
        c.patch((sg * .82, .86, 5), (.17, 0, 0), (0, .13, 0), (0, 0, -1), LAMP, 'fff2d0', .02); c.patch((sg * .86, .95, -5), (.1, 0, 0), (0, .15, 0), (0, 0, 1), RED, 'c0201a', .02)
        b.tube([(sg * 1.05, 2.3, 3.4), (sg * 1.32, 2.32, 3.62), (sg * 1.36, 2.1, 3.62)], .018, 6, 'paint', DARK); b.box((sg * 1.36 - .1, 1.72, 3.6), (sg * 1.36 + .1, 2.12, 3.66), 'paint', DARK, .03, bottom=True)
        for z in (2.25, -1.95): b.cyl((sg * 1.02, .48, z), (sg * .7, .48, z), .1, seg=8, layer='rust', col='3a3d40')
    c.patch((0, .86, 5), (.5, 0, 0), (0, .12, 0), (0, 0, -1), 'plain', '1a1b1c', n=6); [c.strip([(-.48, .86 + y, 5), (.48, .86 + y, 5)], (0, 0, -1), .014, 'b0b4b4', off=.016) for y in (-.07, 0, .07)]
    for z0, z1 in ((3.5, 3.72), (-3.68, -3.46)): b.box((-1.12, .4, z0), (1.12, .62, z1), 'rust', 'b8bcbc', .06, bottom=True)
    b.box((-.62, 2.5, 3.42), (.62, 2.74, 3.56), 'paint', '22262a', .03, bottom=True); text(b, '7 РАССВЕТ', 0, 2.62, 3.57, .16, LAMP, 'ffb040', .004)
    b.box((-.45, 2.68, -.6), (.45, 2.86, .5), 'paint', 'd8d0bc', .05, bottom=True); [b.cyl((x, 2.95, z), (x, 2.95, z + 1.5), .025, seg=6, layer='rust', col='5a5e60') for x in (-.8, .8) for z in (-2.7,)]; [b.cyl((-.8, 2.95, z), (.8, 2.95, z), .022, seg=6, layer='rust', col='5a5e60') for z in (-2.7, -2.2, -1.7, -1.2)]; [b.cyl((x, 2.66, z), (x, 2.95, z), .02, seg=6, layer='rust', col='5a5e60') for x in (-.8, .8) for z in (-2.7, -1.2)]
    b.box((-.7, 2.96, -2.6), (-.05, 3.3, -1.9), 'planks', '8a6a48', .03, bottom=True); b.box((.05, 2.96, -2.5), (.7, 3.22, -1.4), 'fabric', '5f7048', .09, bottom=True)
    b.tube([(.45, .32, -2.4), (.45, .3, -3.62)], .04, 7, 'rust', '6a5a50'); b.box((-1., .3, -3.2), (1., .5, 3.2), 'plain', '161718', .02, 3, bottom=True); c.fin(7.2, 2.4, 2.9, [2.25, -1.95], .47, 1.)
    # доработки: ставятся по размерам машины. Начало координат — середина бампера, крыши, борта
    b = B(); b.box((-.95, .25, 0), (.95, .8, .1), 'rust', '6a6e70', .03, bottom=True); [b.cyl((x, .28 + .1 * (i % 2), .08), (x, .34 + .1 * (i % 2), .52), .05, .008, 7, 'rust', 'a8acac') for i, x in enumerate(np.arange(-.84, .9, .24))]; [b.cyl((x, .3, .05), (x, 1.05, .02), .04, seg=8, layer='rust', col='5a5e60') for x in (-.6, .6)]; b.cyl((-.6, 1.05, .02), (.6, 1.05, .02), .04, seg=8, layer='rust', col='5a5e60'); b.meta = dict(noground=1); b.done('m_ram')
    b = B(); [b.cyl((x, .1, -.8), (x, .1, .8), .025, seg=6, layer='paint', col=DARK) for x in (-.6, -.3, 0, .3, .6)]; [b.cyl((-.62, .1 + k * .14, z), (.62, .1 + k * .14, z), .025, seg=6, layer='paint', col=DARK) for z in (-.8, .8) for k in (0, 1)]; [b.cyl((x, .24, -.8), (x, .24, .8), .022, seg=6, layer='paint', col=DARK) for x in (-.62, .62)]; b.box((-.5, .13, -.65), (.1, .4, .1), 'planks', '8a6a48', .02, bottom=True); b.box((.15, .13, -.6), (.5, .5, -.2), 'paint', 'a93a2c', .05, bottom=True); b.box((-.45, .13, .2), (.5, .38, .7), 'fabric', '6a7050', .1, .3, bottom=True); [b.cyl((x, .3, .82), (x, .3, .88), .08, seg=12, layer=LAMP, col='fff0d0') for x in (-.45, -.15, .15, .45)]; b.meta = dict(noground=1); b.done('m_rack')
    b = B(); b.box((0, .3, -.85), (.05, .85, .85), 'corrug', '6a7074', .01, .6, bottom=True); [b.cyl((.04, y, z), (.065, y, z), .025, seg=6, layer='rust', col='c0c0bc') for y in (.36, .79) for z in np.arange(-.75, .8, .3)]; b.box((0, .88, -.6), (.04, 1.2, .5), 'rust', '5a5e60', .01, bottom=True); b.box((.03, 1.0, -.45), (.05, 1.06, .35), 'plain', '0c0c0c', .002, bottom=True); b.meta = dict(noground=1); b.done('m_plate')
    b = B(); b.cyl((0, 0, 0), (0, .3, 0), .22, .16, 14, 'paint', DARK); b.box((-.13, .3, -.35), (.13, .52, .3), 'paint', '4b5038', .03, bottom=True); b.cyl((0, .42, .3), (0, .42, 1.05), .035, seg=9, layer='rust', col='2b2e30'); b.cyl((0, .42, .95), (0, .42, 1.1), .05, seg=9, layer='rust', col='3a3d40'); b.box((.14, .3, -.15), (.36, .5, .1), 'paint', '5f6848', .02, bottom=True); b.box((-.42, .28, .1), (.42, .85, .14), 'rust', '5a5e60', .02, bottom=True) if 0 else [b.box((s_ * .12, .25, .12), (s_ * .5, .8, .16), 'rust', '5a5e60', .02, bottom=True) for s_ in (1, -1)]; b.meta = dict(noground=1); b.done('m_gun')

# ================= ОРУЖИЕ =================
def guns():
    b = B(); b.lathe([(0, -.07), (.035, -.06), (.045, 0), (.035, .06), (.018, .075)], 'paint', '4f5a3a', 12); [b.lathe([(.044 - abs(y) * .1, y), (.049 - abs(y) * .1, y + .006), (.044 - abs(y) * .1, y + .012)], 'paint', '3f4a2e', 12) for y in (-.03, -.005, .02)]; b.cyl((0, .07, 0), (0, .11, 0), .015, seg=8, layer='rust', col='c0c0bc'); b.box((-.008, .0, .035), (.008, .11, .055), 'rust', 'b0b0ac', .003, bottom=True); b.meta = dict(noground=1); b.done('w_grenade')
    b = B(); b.cyl((0, .03, -.1), (0, .03, .55), .025, seg=9, layer='rust', col='5a5e60'); b.cyl((0, .03, .5), (0, .03, .68), .035, .05, 12, 'rust', '3a3d40'); b.cyl((0, .0, .62), (0, .0, .66), .018, seg=8, layer=LAMP, col='ff8030'); b.box((-.02, -.14, -.12), (.02, .02, -.05), 'planks', '5a3a24', .01, bottom=True); b.box((-.02, -.12, .22), (.02, .02, .27), 'planks', '5a3a24', .01, bottom=True); b.cyl((0, -.07, -.02), (0, -.07, .2), .055, seg=14, layer='paint', col='c2482a'); b.tube([(0, .0, -.1), (0, -.12, -.28), (-.05, -.2, -.35)], .018, 7, 'plain', '1c1c1c'); b.meta = dict(noground=1); b.done('w_flamer')
    b = B(); P = [(0, .72 * sin(a), .22 * cos(a) - .16) for a in np.linspace(-1.35, 1.35, 13)]; b.tube(P, .017, 7, 'planks', '7a4a2c'); b.cyl(P[0], P[-1], .004, seg=4, col='e8e0d0'); b.cyl((0, -.09, .06), (0, .09, .06), .024, seg=8, layer='fabric', col='4a3424'); b.cyl((0, .02, -.1), (0, .02, .5), .006, seg=5, layer='planks', col='c8a878'); b.cyl((0, .02, .5), (0, .02, .56), .014, .001, 6, 'rust', 'c0c4c4'); b.meta = dict(noground=1); b.done('w_bow')

# ================= ЗДАНИЯ =================
def houses():
    s = Bld('school', 17, 10, 3.5, 'brick', 'd8a880', 'plaster', 'dfe6d8', 'planks', 'a88058', title='Школа', kind='school'); s.fr = 'f2ecdc'; s.dc = '3f5a6a'; wx = (2., 4.9, 12.1, 15.); f = lambda y0=.9: [(x, 1.9, y0, 2.7, R.choice(['win', 'win', 'broken'])) for x in wx]; sd = [(2.8, 1.6, .9, 2.7, 'win'), (7.2, 1.6, .9, 2.7, 'win')]
    s.shell(f() + [(8.5, 1.8, 0, 2.6, 'door')], sd, f() + [(8.5, 1.4, 1.2, 2.7, 'win')], sd); s.shell(f(.8) + [(8.5, 2., .6, 2.6, 'win')], sd, f(.8), sd, 3.6, 3.2, s.r, False); s.r.box((-8.6, 3.42, -5.1), (8.6, 3.62, 5.1), 'concrete', 'd0c8b4', .03, 2, bottom=True)
    s.wall((-1.8, 4.76), (-1.8, -4.76), [(3.2, 1.1, 0, 2.2, 'hole')], inner=True, th=.14); s.wall((1.8, -4.76), (1.8, 4.76), [(6.3, 1.1, 0, 2.2, 'hole')], inner=True, th=.14); b = s.b
    b.box((-8.2, 1., -4.72), (-4.8, 2.3, -4.66), 'plain', '2f5a48', .01, bottom=True); b.box((-8.3, .92, -4.74), (-4.7, 1., -4.6), 'planks', 'a07850', .01, bottom=True); [b.patch((-7.9 + i * .8, 1.9 - (i % 2) * .3, -4.655), (.55, 0, 0), (0, .03, 0), 'plain', 'e8e8e0', 1) for i in range(4)]
    for x in (-7.2, -5.6, -4.0):
        for z in (-1.4, .4, 2.2): b.box((x - .5, .7, z - .25), (x + .5, .76, z + .25), 'planks', 'c8a070', .01, bottom=True); [b.box((x + q_ * .42 - .03, .06, z - .2), (x + q_ * .42 + .03, .7, z + .2), 'paint', '4a6a5a', .01) for q_ in (1, -1)]; s.solid(x - .5, z - .25, x + .5, z + .25)
    s.slot('desk', -2.9, -3.9, 0, 'note'); s.slot('lab', 4.2, -4.3, 0, 'med'); s.slot('lab', 6.8, -4.3, 0); s.slot('desk', 7.4, 1.2, 270, 'cash'); s.put(BL.shelf, 3.4, 4.2, 180, 'home', w=2.2); s.put(BL.shelf, 6.2, 4.2, 180, 'home', w=2.2); s.put(BL.locker, 0, -4.4, 0, 'store', n=4, col='6a8a9a'); s.put(BL.benchseat, -1.2, .4, 90); [s.lamp(x, z, None, 'fff0d0') for x, z in ((-5.5, -2), (-5.5, 2.2), (0, 1.4), (5., -2), (5., 2.2))]; s.clutter(10, 91); s.r.box((-8.7, 6.8, -5.2), (8.7, 7., 5.2), 'concrete', 'd0c8b4', .04, 2, bottom=True); s.gable(1.7, 'corrug', '5a6a78', .4, 7.); BL.sign(s, 'ШКОЛА', 3.4, 2.85, 5.05, .5, '2f4a5a', 'ffffff'); [s.r.box((x - .16, 3.62, 5.), (x + .16, 6.8, 5.12), 'plaster', 'f2ecdc', .02, bottom=True) for x in (-8.3, -3.4, 3.4, 8.3)]; BL.downpipe(s, 8.3, 5.1, 6.7, s.r); BL.ivy(s.b, -8.52, .1, -2, 5, 4, 270, 30, 12); BL.finish(s, False, 7.)

    s = Bld('firest', 15, 11, 4.4, 'brick', 'c86a50', 'plaster', 'd8d4c8', 'concrete', 'a8a49c', title='Пожарная часть', kind='police'); s.fr = 'f0ece0'; s.dc = 'e8e4d8'; s.shell([(3., 3.8, 0, 3.7, 'gate'), (7.4, 3.8, 0, 3.7, 'gate'), (11.4, 1.1, 0, 2.2, 'door'), (13.4, 1.4, 1., 2.5, 'win')], [(3, 1.5, 1.2, 2.7, 'win'), (8, 1.5, 1.2, 2.7, 'win')], [(x, 1.8, 2., 3.4, 'win') for x in (3, 7.5, 12)], [(3, 1.8, 2., 3.4, 'win'), (8, 1.8, 2., 3.4, 'win')]); s.wall((2.6, -5.26), (2.6, 5.26), [(6.8, 1.1, 0, 2.2, 'hole')], inner=True, th=.16)
    s.slot('arms', -3.2, -5.1, 0, 'arms'); s.put(BL.locker, -6.9, -2.6, 90, 'tools', n=4, col='b8402c'); s.put(BL.workbench, .6, -5., 0, 'tools'); s.slot('bed', 6.7, -3.9, 0, 'home'); s.slot('bed', 5.2, -3.9, 0); s.slot('stove', 3.4, -4.9, 0, 'food'); s.slot('radio', 5., 4.6, 180, 'note'); s.slot('train', 5.8, .6, 0); b = s.b; b.lathe([(0, 0)]); [b.tube([(-7.2, 2. - k * .0, -4.4 + k * 1.1 + .25 * cos(a)) if 0 else (-7.15 + .06, 1.7 + .3 * sin(a), -4.4 + k * .8 + .3 * cos(a)) for a in np.linspace(0, 6.28, 13)], .05, 7, 'fabric', 'd8d0b8') for k in range(2)]; [s.lamp(x, z, 4.2) for x, z in ((-5.2, 0), (-1., 0), (5., -2.4), (5., 2.6))]; s.clutter(6, 97); s.flat(stuff=4, seed=71, par=.5); r = s.r
    r.box((4.2, 4.4, -4.8), (7., 10.6, -2.), 'brick', 'c86a50', .04, .9); r.box((4., 10.6, -5.), (7.2, 10.85, -1.8), 'concrete', 'd0c8b4', .04, bottom=True); [r.box((x, 10.85, z), (x + .2, 12.4, z + .2), 'brick', 'c86a50', .02) for x in (4.2, 6.8) for z in (-4.8, -2.2)]; [r.patch((5.6 - 1.7 * q_, 12.4, -3.4 + 1.7 * q_), (3.4 * q_, 0, 0), (0, .9, -1.7 * q_), 'corrug', '5a4a44', 1, both=True) for q_ in (1, -1)]; [r.patch((4.7 + k * 1., 8.2, -1.98), (.6, 0, 0), (0, 1.5, 0), WIN, (.5, .5, .6), 9) for k in range(2)]; r.lathe([(0, 0)]);
    with r.at(5.6, 11.6, -3.4): r.lathe([(.36, -.4), (.3, -.1), (.14, .1), (0, .12)], 'paint', 'c8a050', 14, True)
    BL.sign(s, 'ПОЖАРНАЯ ЧАСТЬ', 7.4, 4.0, 5.55, .55, 'b03a2c', 'ffffff'); BL.finish(s, True, 4.5)

    s = Bld('hangar', 20, 16, 5.2, 'corrug', '8a949a', 'corrug', 'a8b0b4', 'concrete', '9a968c', title='Ангар', kind='warehouse'); s.fr = '4a5054'; s.dc = 'c2782a'; s.shell([(10, 11, 0, 4.7, 'gate'), (18.4, 1.1, 0, 2.2, 'door')], [(4, 2.4, 2.4, 3.8, 'win'), (12, 2.4, 2.4, 3.8, 'win')], [(5, 2.4, 2.4, 3.8, 'win'), (15, 2.4, 2.4, 3.8, 'win')], [(4, 2.4, 2.4, 3.8, 'win'), (12, 2.4, 2.4, 3.8, 'win')]); r = s.r; n = 14
    for i in range(n):                                       # арочная крыша
        a0, a1 = pi * i / n, pi * (i + 1) / n; p0, p1 = (10.3 * cos(a0), 5.2 + 4.2 * sin(a0)), (10.3 * cos(a1), 5.2 + 4.2 * sin(a1)); r.patch((p0[0], p0[1], 8.3), (0, 0, -16.6), (p1[0] - p0[0], p1[1] - p0[1], 0), 'corrug', '9aa4a8' if i % 3 else 'a86a48', 1.4, both=True)
        for z in (8., -8.): r.patch((min(p0[0], p1[0]), 5.2, z), (abs(p0[0] - p1[0]), 0, 0), (0, min(p0[1], p1[1]) - 5.2, 0), 'corrug', '8a949a', 1.4, both=True)
    s.slot('bench', -9.3, -4., 90, 'tools'); s.slot('bench', -9.3, 1., 90, 'tools'); s.slot('rack', -4.6, -7.2, 0, 'store'); s.slot('rack', 0, -7.2, 0, 'store'); s.slot('rack', 4.6, -7.2, 0, 'store'); s.put(BL.crates, 8.6, -6.6, 0, 'store'); s.put(BL.crates, 8.8, -3.4, 270, 'store'); s.put(BL.desk, 8.9, 2., 270, 'note'); [BL.barrel_(s.b, x, .06, z, c) for x, z, c in ((8.8, 5., 'c2782a'), (8.8, 5.8, '3f6b8a'), (8.1, 5.6, 'c2782a'))]; s.solid(7.7, 4.6, 9.2, 6.2); [s.lamp(x, z, 5.) for x in (-5, 0, 5) for z in (-4, 3)]; BL.sign(s, 'АНГАР 2', 3.6, 6.4, 8.1, .7, '4a5054', 'ffd070', s.r); s.clutter(8, 101); BL.finish(s, False, 7.4)

    s = Bld('bar', 11, 8.4, 3.2, 'planks', '7a5a40', 'planks', '9a7650', 'planks', '7a5838', title='Бар «Чёрный ход»', kind='food'); s.fr = '3a2a20'; s.dc = '8a2a24'; s.shell([(2.2, 1.6, .9, 2.3, 'win'), (5.5, 1.3, 0, 2.3, 'door'), (8.8, 1.6, .9, 2.3, 'win')], [(4.2, 1.6, .9, 2.3, 'win')], [(8.6, 1., 0, 2.1, 'door')], [(4.2, 1.6, .9, 2.3, 'win')]); b = s.b
    b.box((-4.6, .06, -2.1), (1.6, 1.08, -1.5), 'planks', '5a3a24', .03, 1); b.box((-4.75, 1.08, -2.25), (1.75, 1.15, -1.35), 'planks', '8a5a34', .02, 2, bottom=True); s.solid(-4.75, -2.25, 1.75, -1.35); s.put(BL.shelf, -3.2, -3.8, 0, 'food', w=2.4); s.put(BL.shelf, -.4, -3.8, 0, 'food', w=2.4)
    [b.cyl((x, .06, -.9), (x, .74, -.9), .05, seg=8, layer='rust', col=IRON) or b.cyl((x, .74, -.9), (x, .84, -.9), .2, seg=14, layer='fabric', col='7a2f2a') for x in (-4., -2.8, -1.6, -.4, .8)]; [b.lathe([(0, 0)]) or b.cyl((-4.2 + i * .55, 1.15, -1.9), (-4.2 + i * .55, 1.38, -1.9), .035, .02, 8, GLASS, c) for i, c in enumerate(('3a5a2a', '7a4a1c', '3a5a2a', 'a0b0b0', '7a4a1c'))]
    for x, z in ((-3.6, 1.6), (-.6, 2.2), (3.2, 1.2)): b.cyl((x, .06, z), (x, .74, z), .07, seg=9, layer='bark', col='7a6048'); b.cyl((x, .74, z), (x, .8, z), .5, seg=20, layer='planks', col='8a5a34'); s.solid(x - .5, z - .5, x + .5, z + .5); [s.put(BL.chair, x + dx, z, ry) for dx, ry in ((-.85, 90), (.85, 270))]
    s.slot('stove', 4.6, -3.6, 0, 'food'); s.slot('radio', 4.7, 2.6, 270, 'cash'); [s.lamp(x, z, None, 'ff9a50') for x, z in ((-3, .8), (0, 1.8), (3.4, .6), (-1.6, -2.8))]; s.clutter(8, 103); s.gable(1.6, 'corrug', '5a4038', .6); r = s.r; r.box((-2.4, 3.15, 4.35), (2.4, 3.95, 4.5), 'planks', '2a201a', .03, bottom=True); BL.sign(s, 'ЧЁРНЫЙ ХОД', 4.2, 3.3, 4.52, .52, '2a201a', 'ff5a40', r); [s.b.box((x - .08, 0, 5.4), (x + .08, 2.5, 5.56), 'planks', '5a4030', .02) for x in (-4.6, 4.6)]; r.patch((-5.2, 2.45, 5.8), (10.4, 0, 0), (0, .55, -1.7), 'corrug', '5a4038', 1, both=True); s.b.box((-5., 0, 4.25), (5., .13, 5.7), 'planks', '7a5a40', .02, 1); BL.finish(s, False)

    s = Bld('town', 9, 9, 3.1, 'plaster', 'c8b48c', 'plaster', 'e6dcc8', 'planks', 'a87a50', title='Городской дом', kind='home'); s.fr = 'f4efe4'; s.dc = '3f5a4a'; w3 = [(1.8, 1.2, .8, 2.4, 'win'), (7.2, 1.2, .8, 2.4, 'win')]; s2 = [(2.6, 1.2, .8, 2.4, 'win'), (6.4, 1.2, .8, 2.4, 'win')]; s.shell(w3 + [(4.5, 1.3, 0, 2.4, 'door')], s2, w3, s2)
    for i in (1, 2): s.shell([(x, 1.2, .7, 2.3, 'win') for x in (1.8, 4.5, 7.2)], s2, [(x, 1.2, .7, 2.3, 'win') for x in (1.8, 4.5, 7.2)], s2, 3.1 * i, 3.1, s.r, False); s.r.box((-4.62, 3.1 * i - .12, -4.62), (4.62, 3.1 * i + .1, 4.62), 'concrete', 'f0e8d4', .03, 2, bottom=True)
    s.wall((-4.5, -.4), (4.5, -.4), [(4.5, 1.1, 0, 2.2, 'hole')], inner=True, th=.14); s.slot('bed', -3.4, -3.1, 0, 'home'); s.slot('bed', -1.8, -3.1, 0); s.slot('bed', 3.4, -3.1, 0, 'home'); s.slot('bed', 1.9, -3.1, 0); s.slot('stove', -3.9, .3, 90, 'food'); s.slot('desk', 3.8, 1.2, 270, 'note'); s.put(BL.sofa, 2.6, 3.8, 180, col='4a5a6a'); s.put(BL.table, -2.6, 2.4, 0, w=1.3, d=.8, h=.75); [s.put(BL.chair, x, 2.4, ry) for x, ry in ((-3.6, 90), (-1.6, 270))]; BL.rug(s, .6, 1.8, 2.6, 2., '7a3a34'); [s.lamp(x, z, None, 'ffdca8') for x, z in ((-2.4, 2), (2.4, 2), (-2.4, -2.4), (2.4, -2.4))]; s.clutter(5, 107); r = s.r
    r.box((-4.8, 9.3, -4.8), (4.8, 9.5, 4.8), 'concrete', 'f0e8d4', .04, 2, bottom=True); s.gable(2.6, 'shingle', '8a4a38', .35, 9.5, chimney=2.2)
    for i in (1, 2): y = 3.1 * i; r.box((-1.2, y - .02, 4.5), (1.2, y + .1, 5.4), 'concrete', 'd8d0bc', .02, bottom=True); [r.cyl((x, y + .1, 5.32), (x, y + 1., 5.32), .018, seg=5, layer='paint', col='2a3034') for x in np.arange(-1.1, 1.15, .18)]; r.cyl((-1.12, y + 1., 5.32), (1.12, y + 1., 5.32), .03, seg=6, layer='paint', col='2a3034'); [leaf(r, (-1. + k * .4, y + .1, 5.25), (.4, 0, 0), (0, .35, .1), 1, 'c0ff90') for k in range(5)]
    BL.awning(s, -1.2, 1.2, 2.6, 4.5, .9, '3f5a4a', 'f0e8d4'); BL.downpipe(s, 4.3, 4.6, 9.2, r); BL.finish(s, False, 9.5)

    s = Bld('dacha', 7, 6.4, 2.6, 'siding', '8fb0a0', 'planks', 'c8a880', title='Дача', kind='home'); s.fr = 'f4efe4'; s.dc = 'c8803a'; s.shell([(1.8, 1.4, .8, 2., 'win'), (5., 1., 0, 2.05, 'door')], [(3.2, 1.4, .8, 2., 'win')], [(2.2, 1.2, .8, 2., 'win'), (5.2, .9, 1.2, 2., 'win')], [(3.2, 1.4, .8, 2., 'broken')]); s.slot('bed', -2.7, -2.0, 0, 'home'); s.slot('bed', -1.2, -2.0, 0); s.slot('stove', 2.9, -2.5, 270, 'food'); s.slot('desk', 1.1, -2.6, 0, 'tools'); s.put(BL.table, -1.8, 1.4, 0, w=1.1, d=.7, h=.72); s.put(BL.chair, -1.8, 2.2, 180); BL.rug(s, .6, .4, 2.2, 1.6, 'a05a3a'); s.lamp(-1, .4); s.lamp(1.8, .2); s.clutter(4, 109); s.gable(2.3, 'corrug', 'a8583a', .5, axis='z', chimney=1.6); s.b.box((-3.4, 0, 3.3), (3.4, .16, 5.1), 'planks', 'b09a78', .02, 1); [s.b.box((x - .06, .16, 4.94), (x + .06, 2.3, 5.06), 'planks', 'f4efe4', .01, bottom=True) for x in (-3.3, 0, 3.3)]; s.r.patch((-3.7, 2.25, 5.3), (7.4, 0, 0), (0, .4, -2.), 'corrug', 'a8583a', 1, both=True); [s.b.box((x, .16, 4.98), (x + .05, .9, 5.02), 'planks', 'f4efe4', .005) for x in np.arange(-3.2, .0, .16)]; s.b.box((-3.3, .9, 4.94), (0, .97, 5.06), 'planks', 'f4efe4', .01, bottom=True); BL.finish(s, False)

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear()
    for f in (works, beauty, marks, park, cars, guns, houses): f(); print('OK', f.__name__, len(kit.OUT))
    if 'only' in a: kit.OUT[:] = [q for q in kit.OUT if q[0] in a]
    if 'nobake' in a: sys.exit(print('tris', sum(len(f) - 2 for _, b in kit.OUT for f in b.f), sorted(((sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT), reverse=True)[:30]))
    bake_and_save(a[0], 'fast' in a)
