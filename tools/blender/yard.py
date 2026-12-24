# Одиннадцатый набор: дворы и зима. Трамвай, ракета-лазалка, голубятня, выбивалка с ковром, бельё, колонка, песочница, ракушка, памятник, банкомат, стол козлятников, мангал, сани, снежная крепость.
# blender -b -P tools/blender/yard.py -- C:/zombi-game/game/3d/kit11 [fast]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, random
from kit import *
import kit
from buildings import text
R = random.Random(211); sin, cos, pi = math.sin, math.cos, math.pi
def loop(b, r, y, w, layer='paint', col='ffffff', n=20, seg=6): b.tube([(r * cos(a), y, r * sin(a)) for a in np.linspace(0, 2 * pi, n + 1)], w, seg, layer, col)
def sheet(b, x0, x1, y1, h, z, col, layer='fabric', wave=.05, n=8, m=5, ph=0., stripe=None):
    """Ткань на верёвке: волна растёт книзу."""
    f = lambda u, v: np.array([x0 + (x1 - x0) * u, y1 - h * v, z + wave * (.25 + v) * sin(u * 7 + ph + v * 1.3)])
    for i in range(n):
        for j in range(m): p = f(i / n, j / m); b.patch(p, f((i + 1) / n, j / m) - p, f(i / n, (j + 1) / m) - p, layer, stripe if stripe and j % 2 else col, both=True)

def rocket():
    b = B(); prof = [(.62, .0), (.86, .8), (.95, 1.7), (.9, 2.6), (.68, 3.4), (.36, 4.1)]; C3 = ['c8402f', 'e0b040', '3a74a0', '4a8a5a']
    for i in range(10): a = i * pi / 5; b.tube([(r * cos(a), y + .25, r * sin(a)) for r, y in prof], .026, 7, 'paint', C3[i % 4])
    for (r, y), c in zip(prof, ['3a74a0', 'e0b040', 'c8402f', 'e0b040', '3a74a0', 'c8402f']): loop(b, r, y + .25, .03, 'paint', c, 24, 7)
    b.lathe([(.38, 4.35), (.3, 4.62), (.12, 5.0), (0, 5.15)], 'paint', 'c8402f', 18); b.cyl((0, 5.1, 0), (0, 5.5, 0), .015, seg=6, layer='rust', col='9a9a98')
    P = [((.17 if i % 2 == 0 else .07) * cos(i * pi / 5 + pi / 2), 5.6 + (.17 if i % 2 == 0 else .07) * sin(i * pi / 5 + pi / 2), 0) for i in range(10)]
    for s in (1, -1): b.add(P + [(0, 5.6, .04 * s)], [(0, 0, s)] * 11, [(0, 0)] * 11, [((i, (i + 1) % 10, 10) if s > 0 else ((i + 1) % 10, i, 10)) for i in range(10)], 'paint', 'e8b83a')
    for y, r in ((1.05, .84), (2.85, .84)):
        for k in range(5): z = -.6 + k * .3; w = math.sqrt(max(.02, r * r - z * z)) - .06; b.box((-w, y, z - .13), (w, y + .04, z + .13), 'planks', 'b0885a', .01, bottom=True)
    for i in range(3):
        a = i * 2 * pi / 3 + .5
        with b.at(0, 0, 0, -math.degrees(a)): b.tube([(.8, 1.35, 0), (1.35, .75, 0), (1.6, 0, 0)], .035, 7, 'paint', 'c8402f'); b.patch((.82, .3, .012), (.62, 0, 0), (0, .85, 0), 'paint', 'd8d0bc', both=True); b.tube([(.82, .3, 0), (1.48, .3, 0)], .024, 6, 'paint', 'c8402f')
    for i in range(7): b.cyl((-.16, .35 + i * .3, .93), (.16, .35 + i * .3, .93), .016, seg=6, layer='rust', col='b0b0ac')
    b.meta = dict(r=1.05); b.done('rocketgym')
def dove():
    b = B(); [b.cyl((x, 0, z), (x, 1.9, z), .075, seg=8, layer='bark', col='7a6248') for x in (-.85, .85) for z in (-.7, .7)]; b.box((-1.1, 1.85, -.95), (1.1, 1.97, .95), 'planks', '6a5238', .02, bottom=True)
    b.box((-1.0, 1.97, -.85), (1.0, 3.3, -.1), 'planks', '4f86a0', .02); b.box((-1.02, 1.97, -.1), (1.02, 2.05, .85), 'planks', '6a5238', .015, bottom=True)
    for x in np.linspace(-1, 1, 11): b.cyl((x, 2.0, .82), (x, 3.25, .82), .008, seg=4, layer='rust', col='9aa09c')
    for y in np.linspace(2.1, 3.2, 6): b.cyl((-1, y, .82), (1, y, .82), .007, seg=4, layer='rust', col='9aa09c'); [b.cyl((s, y, -.1), (s, y, .82), .007, seg=4, layer='rust', col='9aa09c') for s in (-1, 1)]
    for s in (1, -1): b.patch((-1.2 * s, 3.25, 1.0 * s), (2.4 * s, 0, 0), (0, .75, -1.02 * s), 'corrug', 'a8402f', both=True)
    for s in (1, -1): b.add([(s * 1.0, 3.3, -.85), (s * 1.0, 3.3, .8), (s * 1.0, 3.95, 0)], [(s, 0, 0)] * 3, [(0, 0), (1.6, 0), (.8, .7)], [(0, 1, 2) if s < 0 else (2, 1, 0)], 'planks', '4f86a0')
    for i in range(3): b.cyl((-.6 + i * .6, 2.75, -.1), (-.6 + i * .6, 2.75, -.085), .13, seg=14, layer='plain', col='15181a'); b.box((-.75 + i * .6, 2.55, -.1), (-.45 + i * .6, 2.59, .1), 'planks', 'c8b088', .008, bottom=True)
    [b.cyl((x, 0, 1.25), (x, 2.0, .9), .03, seg=6, layer='planks', col='9a7a50') for x in (-.25, .25)]; [b.cyl((-.25, .3 + i * .33, 1.2 - i * .058), (.25, .3 + i * .33, 1.2 - i * .058), .02, seg=6, layer='planks', col='9a7a50') for i in range(5)]
    for x, y, z, a, c in ((-.5, 2.59, .05, 20, 'e4e4e0'), (.1, 2.05, .4, 120, '8a949c'), (.6, 2.05, .55, 220, 'd8d8d4'), (.3, 4.02, 0, 80, '6f7a84'), (-.6, 4.02, 0, 260, 'e4e4e0')):
        with b.at(x, y + .07, z, a): b.lathe([(0, -.06), (.05, -.045), (.065, 0), (.045, .05), (0, .07)], 'plain', c, 10); b.cyl((0, .03, .03), (0, .11, .07), .032, .024, 8, 'plain', '5a7a78'); b.lathe([(0, 0)]); b.cyl((0, .115, .07), (0, .112, .115), .024, .004, 7, 'plain', c); b.patch((-.03, .0, -.04), (.06, 0, 0), (0, -.03, -.14), 'plain', '5a646c', both=True)
    b.meta = dict(box=[2.1, 1.9]); b.done('dovecote')
def yard():
    b = B()                                                                  # выбивалка, ковёр с оленями и хлопушка
    [b.cyl((x, 0, 0), (x, 2.05, 0), .04, seg=8, layer='rust', col='5a7a6a') for x in (-1.3, 1.3)]; b.cyl((-1.3, 2.05, 0), (1.3, 2.05, 0), .035, seg=8, layer='rust', col='5a7a6a'); b.cyl((-1.3, 1.0, 0), (1.3, 1.0, 0), .025, seg=8, layer='rust', col='5a7a6a')
    for s, h in ((.05, 1.45), (-.05, .8)): sheet(b, -.95, .95, 2.09, h, s, '8a2f2a', wave=.025, n=10, m=6)
    for h0, w, c in ((.1, .82, 'c8a04a'), (.18, .72, '3a2a4a'), (.27, .62, 'b8563a')): b.patch((-w, 2.09 - 1.45 + h0, .066 + (.27 - h0) * -.02 + h0 * .04), (2 * w, 0, 0), (0, 1.38 - 2 * h0 + .1, 0), 'fabric', c)
    for s in (1, -1): b.box((s * .25 - .12, 1.2, .079), (s * .25 + .12, 1.32, .083), 'fabric', 'e0d0a8', .002); [b.box((s * .25 + k - .012, 1.06, .079), (s * .25 + k + .012, 1.21, .083), 'fabric', 'e0d0a8', .001) for k in (-.09, .09)]; b.box((s * .37 - .03, 1.3, .079), (s * .37 + .03, 1.46, .083), 'fabric', 'e0d0a8', .002)
    b.cyl((1.05, .0, .25), (1.18, .75, .06), .014, seg=6, layer='planks', col='c8a060'); [b.tube([(1.18, .75, .06), (1.18 + k, .9, .04), (1.2, 1.04, .02)], .01, 5, 'planks', 'c8a060') for k in (-.1, .1)]; b.meta = dict(box=[2.7, .3]); b.done('carpet')
    b = B()                                                                  # бельё
    for x in (-2.2, 2.2): b.cyl((x, 0, 0), (x, 2.3, 0), .05, seg=8, layer='rust', col='6a7a80'); b.cyl((x, 2.2, -.6), (x, 2.2, .6), .03, seg=7, layer='rust', col='6a7a80')
    for z in (-.5, 0, .5): b.tube([(x, 2.21 - .12 * (1 - (x / 2.2) ** 2), z) for x in np.linspace(-2.2, 2.2, 9)], .006, 4, 'plain', 'd8d4c8')
    sheet(b, -1.9, -.4, 2.12, 1.3, .5, 'e8e4d8', ph=1); sheet(b, .0, 1.1, 2.1, 1.15, .5, 'a8bcc8', ph=2, stripe='e4e0d4'); sheet(b, -1.2, .3, 2.1, 1.35, -.5, 'd8c0b0', ph=3); sheet(b, .7, 1.8, 2.14, .9, -.5, 'c8d0b0', ph=.5, stripe='8aa078')
    for x, c in ((-1.5, 'b8483a'), (-.2, 'e8e8e4'), (1.0, '3a5a7a')):         # майки и трусы
        sheet(b, x - .24, x + .24, 2.08, .62, 0, c, wave=.02, n=5, m=4); [sheet(b, x + s * .24 - .1 * (s < 0) * 1.6, x + s * .24 + .1 * (s > 0) * 1.6, 2.07, .2, 0, c, wave=.01, n=2, m=2) for s in (1, -1)]
    sheet(b, .25, .62, 2.09, .34, 0, 'd8506a', wave=.02, n=5, m=3, stripe='f0e8e0'); b.lathe([(0, 0)]); b.cyl((1.7, 0, .1), (1.7, .28, .1), .2, .26, 14, 'paint', '4a86a8'); b.meta = dict(r=.1); b.done('laundry')
    b = B()                                                                  # водоразборная колонка
    b.cyl((0, 0, 0), (0, .05, 0), .55, .5, 18, 'concrete', '9a968c'); b.lathe([(.16, .05), (.17, .1), (.12, .16), (.115, .95), (.15, 1.0), (.15, 1.06), (.12, 1.1), (.1, 1.2), (.04, 1.27), (0, 1.28)], 'paint', '3a6a94', 18); b.tube([(0, .85, .1), (0, .87, .24), (0, .82, .32), (0, .72, .33)], .035, 9, 'paint', '3a6a94'); b.tube([(0, 1.12, -.08), (0, 1.2, -.2), (0, 1.1, -.42), (0, 1.02, -.5)], .02, 7, 'rust', '7a7a78')
    b.cyl((0, .05, .33), (0, .32, .33), .13, .17, 14, 'rust', 'a8b0b0'); b.cyl((0, .27, .33), (0, .275, .33), .155, seg=14, layer=GLASS, col='4a7078'); b.tube([(.17, .32, .33), (.1, .2, .5), (-.1, .2, .5), (-.17, .32, .33)], .006, 5, 'rust', '6a6a68'); b.meta = dict(r=.3); b.done('pump')
    b = B()                                                                  # песочница с грибком
    for k in range(4):
        with b.at(0, 0, 0, k * 90): b.box((-1.4, 0, 1.28), (1.4, .3, 1.4), 'planks', ['c8503a', 'd8a83a', '4a86a0', '5a8a4a'][k], .02); b.box((-1.45, .3, 1.2), (1.45, .35, 1.48), 'planks', 'b08a5a', .015, bottom=True)
    b.box((-1.28, 0, -1.28), (1.28, .16, 1.28), 'gravel', 'd8bc84', .02); [b.lathe([(0, 0)]) for _ in ()]
    for x, z, r in ((.6, .5, .4), (-.55, -.6, .32)):
        with b.at(x, .14, z): b.lathe([(r, 0), (r * .55, .14), (0, .22)], 'gravel', 'dcc08a', 14)
    b.cyl((0, 0, 0), (0, 2.0, 0), .11, .09, 12, 'paint', 'e8e0cc'); b.lathe([(1.15, 1.85), (1.18, 1.92), (1.0, 2.22), (.6, 2.45), (0, 2.55)], 'paint', 'c0382c', 26); b.lathe([(0, 1.98), (1.15, 1.85)], 'paint', 'e0d8c4', 26)
    for i in range(13): a = i * 2.4; r = [.95, .62, .3][i % 3]; y = {.95: 2.27, .62: 2.445, .3: 2.52}[r]; n_ = norm((cos(a) * r * .6, 1, sin(a) * r * .6)); p = np.array([cos(a) * r, y, sin(a) * r]); b.cyl(p - n_ * .03, p + n_ * .012, .1, .09, 10, 'paint', 'f0ece0')
    b.cyl((.75, .16, -.3), (.75, .34, -.3), .09, .12, 12, 'paint', '3a8ac0'); b.box((-.7, .16, .5), (-.45, .24, .62), 'paint', 'd84a3a', .02); b.meta = dict(r=.15); b.done('sandbox')
def shell():
    b = B(); P = [(-1.35, 0), (-1.35, 1.35), (-1.2, 1.75), (-.8, 1.98), (.8, 1.98), (1.2, 1.75), (1.35, 1.35), (1.35, 0)]
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]): b.patch((x0, y0, -2.6), (0, 0, 5.2), (x1 - x0, y1 - y0, 0), 'corrug', '7a8a84', both=True)
    c = (0, .9); b.add([(x, y, -2.6) for x, y in P] + [(0, .9, -2.6)], [(0, 0, -1)] * 9, [(x, y) for x, y in P] + [c], [(i, i + 1, 8) for i in range(7)] + [(7, 0, 8)], 'corrug', '6a7a74')
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):                            # поднятая передняя створка
        a = lambda x, y, z: np.array([x * 1.03, 1.2 + (y - 1.2) * .5 + z * .35, 2.6 - (1.98 - y) * .55 + z]); p = a(x0, y0, 0); b.patch(p, a(x1, y1, 0) - p, a(x0, y0, .5) - p, 'rust', '8a5a3a', both=True)
    b.box((-1.2, 0, -2.5), (1.2, .04, 2.5), 'concrete', '7a766c', .01); [b.box((s * 1.25 - .06, 0, 2.5), (s * 1.25 + .06, 1.7, 2.6), 'rust', '5a5a56', .015) for s in (1, -1)]
    [b.box((-1.2, .3 + i * .5, -2.45), (.4, .35 + i * .5, -1.9), 'planks', '8a6a48', .01, bottom=True) for i in range(3)]; [b.cyl((-1.0 + i * .28, .35 + (i % 3) * .5, -2.2), (-1.0 + i * .28, .58 + (i % 3) * .5, -2.2), .1, seg=12, layer='rust', col=['a8483a', '4a6a8a', 'c8a84a', '6a8a5a', 'b8b8b4'][i]) for i in range(5)]
    for i in range(3): b.lathe([(0, 0)]); b.cyl((.85, .04 + i * .2, -2.0), (.85, .22 + i * .2, -2.0), .32, seg=18, layer='plain', col='1c1c1e')
    text(b, 'НЕ СТАВИТЬ', 0, 1.0, -2.61, .3, 'paint', 'e8e0cc', .01, 180); b.meta = dict(box=[2.75, 5.3], loot='car'); b.done('shellbox')
def monument():
    b = B(); G = '8a8680'; b.box((-1.3, 0, -1.3), (1.3, .2, 1.3), 'concrete', '9a968e', .03); b.box((-1.0, .2, -1.0), (1.0, .4, 1.0), 'concrete', '8e8a82', .03); b.box((-.55, .4, -.55), (.55, 2.3, .55), 'concrete', G, .04, .8); b.box((-.68, 2.3, -.68), (.68, 2.48, .68), 'concrete', G, .03, bottom=True)
    S = '6f7a70'; b.lathe([(.2, 2.48), (.5, 2.6), (.52, 2.75), (.42, 2.95), (.2, 3.06), (.13, 3.12), (.125, 3.22)], 'rust', S, 20)
    b.lathe([(.12, 3.18), (.2, 3.26), (.245, 3.42), (.24, 3.58), (.16, 3.72), (0, 3.77)], 'rust', S, 20); b.box((-.035, 3.4, .22), (.035, 3.52, .3), 'rust', S, .015); b.box((-.12, 3.32, .19), (.12, 3.37, .255), 'rust', '5a645a', .02); [b.box((s * .1 - .055, 3.53, .2), (s * .1 + .055, 3.56, .255), 'rust', '5a645a', .012) for s in (1, -1)]; [b.box((s * .245 - .02, 3.4, -.04), (s * .245 + .02, 3.54, .04), 'rust', S, .015) for s in (1, -1)]
    [b.box((s * .02 - .02 + s * .1, 2.72, .4), (s * .02 + .02 + s * .16, 2.95, .47), 'rust', '5a645a', .01) for s in (1, -1)]
    with b.at(.02, 3.66, -.01, 20, 1, 7, 5): b.box((-.26, 0, -.26), (.26, .035, .26), 'plain', 'c85a20', .01, bottom=True); b.lathe([(.2, .035), (.15, .22)], 'plain', 'e06a24', 18); b.lathe([(.15, .22), (.105, .38)], 'plain', 'f0ece4', 18); b.lathe([(.105, .38), (.05, .6), (.035, .61), (0, .61)], 'plain', 'e06a24', 18)
    text(b, 'ПЕРВОМУ', 0, 1.62, .56, .2, 'paint', 'd8b860', .015); text(b, 'ДИРЕКТОРУ', 0, 1.38, .56, .16, 'paint', 'd8b860', .015); text(b, 'ВЕРНИ ДЕНЬГИ', 0, .85, .56, .12, 'paint', 'c0302a', .008)
    for x, c in ((-.6, 'b8443c'), (-.45, 'd8d0c0'), (-.52, 'd8909a')): b.cyl((x, .41, .75), (x + .25, .43, .85), .008, seg=4, col='4a6a3a'); b.lathe([(0, 0)]); b.cyl((x + .25, .42, .85), (x + .3, .44, .87), .02, .045, 8, 'fabric', c)
    b.meta = dict(box=[2.6, 2.6]); b.done('monument')
def cone():
    b = B()                                                                  # дорожный конус на голову
    with b.at(0, .05, 0, 25, .92, -4, 3): b.box((-.2, 0, -.2), (.2, .03, .2), 'plain', 'c85a20', .01, bottom=True); b.lathe([(.145, .03), (.115, .16)], 'plain', 'e06a24', 18); b.lathe([(.115, .16), (.085, .28)], 'plain', 'f0ece4', 18); b.lathe([(.085, .28), (.04, .47), (.028, .48), (0, .48)], 'plain', 'e06a24', 18)
    b.meta = dict(noground=1); b.done('z_cone')
def small():
    b = B(); b.box((-.45, 0, -.35), (.45, .7, .35), 'paint', '3a6a4a', .03); b.box((-.45, .7, -.35), (.45, 1.95, .02), 'paint', 'd8d8d0', .03); b.box((-.47, 1.75, -.36), (.47, 2.05, .12), 'paint', '3a6a4a', .03, bottom=True); text(b, 'БАНК', 0, 1.82, .125, .16, LAMP, 'e8f4d8', .01)   # банкомат
    b.box((-.26, 1.2, .02), (.26, 1.6, .035), GLASS, '1c3a34', .005); text(b, 'НЕТ ДЕНЕГ', 0, 1.42, .037, .07, LAMP, '70ffb0', .003); b.patch((-.4, .98, .02), (.8, 0, 0), (0, -.25, .33), 'rust', 'a8aca8'); [b.box((-.1 + i % 3 * .075, .93 - i // 3 * .045, .09 + i // 3 * .06), (-.05 + i % 3 * .075, .955 - i // 3 * .045, .13 + i // 3 * .06), 'plain', '3a3c3e', .006, bottom=True) for i in range(12)]
    b.box((-.25, .45, .35), (.25, .52, .37), 'plain', '111315', .004); b.box((-.2, .47, .36), (-.02, .475, .5), 'fabric', '7a9a7a', .001, bottom=True); b.tube([(.45, 1.2, .0), (.7, .9, .15), (.55, .3, .2), (.65, 0, .4)], .02, 6, 'plain', '1a1a1a'); b.cyl((.62, .02, .3), (.95, .9, .12), .022, seg=7, layer='rust', col='a83a2a'); b.meta = dict(box=[.95, .75]); b.done('atm')
    b = B(); b.box((-.5, .72, -.4), (.5, .78, .4), 'planks', '8a6a48', .015, bottom=True); [b.cyl((x, 0, 0), (x, .72, 0), .06, seg=8, layer='rust', col='4a5a54') for x in (-.3, .3)]                                                                              # стол во дворе
    for i in range(8):
        for j in range(8): b.box((-.24 + i * .06, .78, -.24 + j * .06), (-.18 + i * .06, .786, -.18 + j * .06), 'planks', 'e0cc9c' if (i + j) % 2 else '4a2f20', .0005)
    for i, (x, z) in enumerate(((-.21, -.15), (-.09, -.21), (.03, -.09), (.15, -.21), (-.15, .15), (.09, .09), (.21, .21), (-.03, .21), (.03, .03))): b.lathe([(0, 0)]); b.cyl((x, .786, z), (x, .84 + .02 * (i % 3), z), .02, .011, 9, 'planks', 'e8dcb8' if i < 4 else '2a1c16'); b.cyl((x, .83 + .02 * (i % 3), z), (x, .86 + .02 * (i % 3), z), .015, .013, 8, 'planks', 'e8dcb8' if i < 4 else '2a1c16')
    for s in (1, -1): b.box((-.65, .42, s * .75 - .16), (.65, .47, s * .75 + .16), 'planks', ['', '4a7a5a', '4a7a5a'][s], .015, bottom=True); [b.box((x - .04, 0, s * .75 - .12), (x + .04, .42, s * .75 + .12), 'concrete', '8e8a80', .015) for x in (-.45, .45)]
    b.cyl((.4, .78, .3), (.4, .98, .3), .035, seg=12, layer=GLASS, col='4a6a3a'); b.cyl((.4, .98, .3), (.4, 1.07, .3), .035, .013, 10, GLASS, '4a6a3a'); [b.cyl((x, .78, z), (x, .86, z), .028, .034, 10, GLASS, 'b8c8c8') for x, z in ((.4, -.3), (-.42, .28))]; b.meta = dict(box=[1.3, 1.9]); b.done('chess')
    b = B(); [b.cyl((x, 0, z), (x * .92, .72, z * .9), .015, seg=6, layer='rust', col='4a4a48') for x in (-.42, .42) for z in (-.17, .17)]; [b.box(p, q, 'rust', '5a4a40', .008, bottom=True) for p, q in (((-.45, .72, -.18), (.45, .74, .18)), ((-.45, .74, -.18), (.45, .92, -.165)), ((-.45, .74, .165), (.45, .92, .18)), ((-.45, .74, -.18), (-.435, .92, .18)), ((.435, .74, -.18), (.45, .92, .18)))]   # мангал
    for i in range(34): x, z = R.uniform(-.4, .4), R.uniform(-.13, .13); s = R.uniform(.018, .035); b.box((x - s, .74, z - s), (x + s, .78 + s, z + s), LAMP if i % 3 == 0 else 'gravel', 'ff7030' if i % 3 == 0 else '3a3634', .008)
    for i in range(5):
        x = -.32 + i * .16; b.cyl((x, .935, -.36), (x, .935, .3), .005, seg=5, layer='rust', col='c8c8c4')
        for j in range(5): z = -.13 + j * .062; b.box((x - .026, .912, z - .022), (x + .026, .96, z + .022), 'fabric', ['9a5030', '7a3a24', 'b06a3a', 'd8c8b0'][(i + j * 2) % 4], .014, bottom=True)
    b.meta = dict(r=.45, light=[0, .9, .1]); b.done('grill')
    b = B()                                                                  # сани с мешками
    for s in (1, -1): b.tube([(s * .38, .32, 1.15), (s * .38, .1, 1.12), (s * .38, .035, .9), (s * .38, .03, -1.0)], .028, 7, 'planks', '9a6a40'); [b.cyl((s * .38, .03, z), (s * .34, .34, z), .022, seg=6, layer='planks', col='8a5a38') for z in (-.8, -.1, .6)]
    for i in range(6): b.box((-.38 + i * .13, .34, -1.05), (-.27 + i * .13, .37, .95), 'planks', ['b08050', 'a07446'][i % 2], .008, bottom=True)
    b.tube([(-.38, .32, 1.15), (0, .38, 1.22), (.38, .32, 1.15)], .024, 7, 'planks', '9a6a40'); b.tube([(-.3, .34, 1.17), (-.1, .15, 1.9), (0, .1, 2.2), (.1, .15, 1.9), (.3, .34, 1.17)], .012, 5, 'fabric', 'c8b080')
    for x, z, y, k, c in ((-.15, -.65, .36, 1, 'a89468'), (.17, -.1, .36, .92, '9a8458'), (-.12, .4, .36, .85, 'b0a078'), (.02, -.4, .66, .8, 'a08c60')):
        with b.at(x, y, z, 70 * x + 20, k): b.lathe([(0, 0), (.2, .02), (.25, .14), (.21, .28), (.07, .36), (.09, .42), (.03, .43), (0, .42)], 'fabric', c, 14)
    b.meta = dict(box=[.9, 2.2]); b.done('sled')
    b = B(); q = random.Random(9)                                             # снежная крепость
    for r_ in range(4):
        for i in range(13 - r_):
            a = pi * (.02 + (i + .5 * (r_ % 2)) / 12.5); rr = 2.1; w = .5
            if r_ == 3 and i % 2: continue
            with b.at(cos(a) * rr, r_ * .33, sin(a) * -rr, math.degrees(a) + 90 + q.uniform(-3, 3)): b.box((-w / 2, 0, -.2), (w / 2, .345, .2), 'plaster', ['e6eef4', 'dce6ee', 'f0f4f8'][q.randrange(3)], .07)
    for i in range(5): a = q.uniform(.4, 2.7); r = q.uniform(.4, 1.5); o = blob(.13, 40 + i, .95, .05, 1); b.M[:3, 3] = (cos(a) * r, .11, -sin(a) * r); b.mesh(o, lambda c, n, m: ('plaster', 'f0f4f8'), angle=80); bpy.data.objects.remove(o)
    b.M = np.eye(4); b.cyl((0, 1.2, -2.1), (0, 2.7, -2.1), .025, seg=7, layer='planks', col='9a7a50'); sheet(b, .02, .85, 2.65, .5, -2.1, 'c0382c', wave=.06, n=6, m=3); b.meta = dict(noground=1); b.done('snowfort')
def tram():
    b = B(); L_, Wd = 5.6, 1.22; RED_, CR = 'b8362a', 'e4d8b8'
    b.box((-Wd, .45, -L_), (Wd, 1.32, L_), 'paint', RED_, .08, .8, bottom=True); b.box((-Wd - .01, 1.28, -L_ - .01), (Wd + .01, 1.38, L_ + .01), 'paint', CR, .02, bottom=True); b.box((-Wd + .02, 2.3, -L_ + .02), (Wd - .02, 2.72, L_ - .02), 'paint', CR, .1, .8, bottom=True); b.box((-.9, 2.72, -L_ + .5), (.9, 2.84, L_ - .5), 'rust', '8a8a82', .05)
    b.box((-Wd + .1, .8, -L_ + .1), (Wd - .1, .86, L_ - .1), 'planks', '5a4a3a', .01)
    Z = np.linspace(-L_ + .02, L_ - .02, 9)
    for s in (1, -1):
        for i, z in enumerate(Z): b.box((s * (Wd - .06) - .05, 1.36, z - .06), (s * (Wd - .06) + .05, 2.34, z + .06), 'paint', CR, .015)
        for i in range(8):
            z0, z1 = Z[i] + .08, Z[i + 1] - .08; door = s > 0 and i in (0, 4, 7)
            if door: b.box((s * Wd - .03, .5, z0 + .05), (s * Wd + .025, 2.3, z1 - .05), 'paint', '8a3026', .02); [b.box((s * Wd - .01, 1.3, (z0 + z1) / 2 + k * .3 - .2), (s * Wd + .032, 2.15, (z0 + z1) / 2 + k * .3 + .2), GLASS, '20303a', .008) for k in (1, -1)]
            elif (i * 3 + (s > 0)) % 4: b.box((s * (Wd - .07) - .008, 1.38, z0), (s * (Wd - .07) + .008, 2.3, z1), GLASS, '2a3e48', .004)
        b.box((s * Wd - .012, .72, -L_ + .2), (s * Wd + .014, .8, L_ - .2), 'paint', CR, .004)
        for i in range(7): z = -4.4 + i * 1.4; b.box((s * .95 - .22, .86, z - .2), (s * .95 + .15, 1.2, z + .2), 'fabric', '7a3a30', .03); b.box((s * .95 - .22, 1.2, z - .22), (s * .95 + .15, 1.75, z - .14), 'fabric', '7a3a30', .03)
        with b.at(s * (Wd + .015), 1.02, -1.2, 90 * s): text(b, 'СЕВЕРСК', 0, 0, 0, .2, 'paint', CR, .006)
    for e in (1, -1):
        b.box((-Wd + .12, 1.42, e * L_ - .03), (Wd - .12, 2.28, e * L_ + .02), GLASS, '1e2c34', .02); b.box((-.5, 2.36, e * L_ - .03), (.5, 2.64, e * L_ + .035), 'plain', '16181a', .01); text(b, '13', 0, 2.41, e * (L_ + .038), .2, LAMP, 'ffc060', .005, 0 if e > 0 else 180); b.box((-1.0, .38, e * L_ - .1), (1.0, .56, e * L_ + .16), 'rust', '3a3c3e', .04, bottom=True)
        for s in (1, -1): b.cyl((s * .85, .98, e * L_), (s * .85, .98, e * (L_ + .05)), .12, seg=16, layer=LAMP if s * e > 0 else GLASS, col='fff0c8' if s * e > 0 else '4a4a48')
        b.cyl((0, .98, e * L_), (0, .98, e * (L_ + .06)), .16, seg=18, layer='paint', col=CR)
        with b.at(0, 0, e * 3.2):
            b.box((-.95, .3, -1.1), (.95, .55, 1.1), 'rust', '2e3032', .05, bottom=True)
            for z in (-.75, .75): [b.cyl((s * .78 - .05, .33, z), (s * .78 + .05, .33, z), .33, seg=18, layer='rust', col='5a4a40') for s in (1, -1)]
    b.tube([(-.6, 2.84, .3), (-.45, 3.35, -.5), (-.6, 3.9, .4)], .022, 6, 'rust', '4a4a48'); b.tube([(.6, 2.84, .3), (.45, 3.35, -.5), (.6, 3.9, .4)], .022, 6, 'rust', '4a4a48'); b.cyl((-.8, 3.92, .4), (.8, 3.92, .4), .03, seg=7, layer='rust', col='4a4a48')
    b.meta = dict(box=[2.5, 11.3], loot='home'); b.done('tram')

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for f in (rocket, dove, yard, shell, monument, cone, small, tram): f(); print('OK', f.__name__, len(kit.OUT))
    print('tris', sorted(((sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT), reverse=True))
    bake_and_save(a[0], 'fast' in a)
