# Тринадцатый набор: подвалы, мосты, дома из автобуса и вагона, дерби, гонки, живой уголок, карточный стол.
# blender -b -P tools/blender/dig.py -- C:/zombi-game/game/3d/kit13 [fast]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, random
from kit import *
import kit
import buildings as BU
from buildings import Bld, text, shelf, wardrobe, table, chair, kitchen, rug, bed, crates, barrel_, finish
from beasts import limb, eye, save
import beasts
R = random.Random(131); sin, cos, pi = math.sin, math.cos, math.pi

def loop(b, p, q, sag, col, r): p, q = np.array(p, float), np.array(q, float); b.tube([p + (q - p) * t - (0, sag * 4 * t * (1 - t), 0) for t in np.linspace(0, 1, 7)], r, 6, 'fabric', col)      # верёвка с провисом
# ---------- подвал: комната в разрезе земли, 7,6 на 6 м ----------
def cellar():
    b = B(); W, D, H = 3.8, 3.0, 2.5
    b.patch((-W, 0, D), (2 * W, 0, 0), (0, 0, -2 * D), 'concrete', '8a857a', .9)
    for x0, z0, x1, z1 in ((-W, -D, W, -D), (-W, D, -W, -D)):                       # дальние стены кирпичные, с фундаментом
        u = np.array([x1 - x0, 0, z1 - z0], float); b.patch((x0, 0, z0), u, (0, H, 0), 'brick', 'b49a88', .75)
        for i in range(9): k = (i + .5) / 9; p = np.array([x0, 0, z0]) + u * k; n = np.array([0, 0, 1.]) if z0 == z1 else np.array([1., 0, 0]); q = p + n * .02; b.box(q - (.2, 0, .02 if z0 == z1 else .2), q + (.2, .34 + R.random() * .12, .1 if z0 == z1 else .2), 'concrete', '7c776e', .04)
    E = 44; soil = '3a2e24'; dk = '241d18'
    b.patch((-E, H, -D), (2 * E, 0, 0), (0, 0, -E), 'fabric', soil, 3); b.patch((-E, H, D), (E - W, 0, 0), (0, 0, -2 * D), 'fabric', soil, 3)     # грунт за дальними стенами
    b.patch((W, .32, E), (E, 0, 0), (0, 0, -E - D), 'fabric', dk, 3); b.patch((-E, .32, E), (E + W, 0, 0), (0, 0, D - E), 'fabric', dk, 3); b.patch((-E, H, D), (E - W, 0, 0), (0, -H + .32, .01), 'fabric', dk, 3); b.patch((W, .32, -D), (E, 0, 0), (0, H - .32, 0), 'fabric', dk, 3)
    for z in (1,): b.box((-W, 0, D), (W, .34, D + .24), 'brick', 'a08a7a', .02); b.box((W, 0, -D), (W + .24, .34, D + .24), 'brick', 'a08a7a', .02)
    for i in range(46):                                                               # камни и корни в срезе
        x, z = R.uniform(-9, 9), R.uniform(-9, -D - .3); o = blob(R.uniform(.08, .3), i, .6, .3, 1); b.M[:3, 3] = (x, H, z); b.mesh(o, lambda c, n, m: ('concrete', '6a6258'), angle=60); bpy.data.objects.remove(o); b.M = np.eye(4)
    for i in range(3): x = -2.6 + i * 2.6; b.box((x - .09, H - .2, -D), (x + .09, H, -D + 1.1), 'planks', '6a4c32', .02, bottom=True); b.box((x - .08, 0, -D + .02), (x + .08, H - .2, -D + .18), 'planks', '6a4c32', .02)
    b.tube([(-W + .15, 2.1, -D + .14), (W - .1, 2.1, -D + .14)], .055, 8, 'rust', '9a6a4a'); b.tube([(-W + .12, 1.9, -D + .2), (-W + .12, 1.9, D)], .04, 8, 'rust', '8a8a86'); [b.cyl((x, 2.1, -D + .05), (x, 2.1, -D + .2), .085, seg=9, layer='rust', col='6a4a38') for x in (-2.2, 0.4, 2.9)]
    with b.at(3.0, 0, -2.0):                                                          # лестница наверх
        for i in range(8): b.box((-.55, i * .3, -.62 - i * .02 + .0), (.55, i * .3 + .06, .9 - i * .21), 'planks', '8a6844', .012, bottom=True)
        [b.box((s * .6 - .05, 0, -.7), (s * .6 + .05, 2.5, -.6), 'planks', '6a4c32', .012) for s in (1, -1)]
    for x, z in ((-1.6, -2.7), (1.3, -2.7)): b.cyl((x, 1.95, z), (x, 1.75, z + .14), .02, seg=6, layer='rust', col='5a5a58'); b.cyl((x, 1.62, z + .16), (x, 1.75, z + .16), .06, .035, 10, LAMP, 'ffc878')
    b.meta = dict(noground=1); b.done('cellar')
def fits():
    b = B()                                                                           # склад: стеллажи с банками, мешки
    for x in (-2.9, -1.4, .1):
        with b.at(x, 0, -2.6): shelf(b, 1.9, 1.35, 1.)
    with b.at(-3.4, 0, .4, 90): shelf(b, 1.9, 1.9, 1.)
    for i in range(9):
        with b.at(-2.9 + (i % 3) * .56 + R.uniform(-.04, .04), (i // 3) * .24, 1.7 + R.uniform(-.05, .05), R.uniform(-9, 9)): b.box((-.27, 0, -.2), (.27, .27, .2), 'fabric', R.choice(['b8a47c', 'a8946c', 'c4b088']), .09, .3)
    for i in range(3): barrel_(b, 2.9 - (i % 2) * .7, 0, 1.6 + (i // 2) * .7, ['3f6b8a', '9a4a32', '5a7a4a'][i])
    b.meta = dict(noground=1); b.done('cel_store')
    b = B()                                                                           # грибная ферма
    for x, z, ry in ((-2.4, -2.5, 0), (-.2, -2.5, 0), (-3.3, .1, 90), (-1.1, .9, 0)):
        with b.at(x, 0, z, ry):
            for y in (.35, 1.05):
                if y > 1 and z > 0: continue
                b.box((-.95, y, -.36), (.95, y + .2, .36), 'planks', '7a5a3a', .015, bottom=True); b.box((-.9, y + .18, -.31), (.9, y + .23, .31), 'fabric', '2e221a', .02)
                for i in range(26): px, pz, h, r = R.uniform(-.82, .82), R.uniform(-.25, .25), R.uniform(.06, .15), R.uniform(.03, .065); b.cyl((px, y + .2, pz), (px, y + .2 + h, pz), r * .35, r * .3, 7, 'plain', 'e8e0cc'); b.cyl((px, y + .2 + h, pz), (px, y + .2 + h + r * .8, pz), r, r * .35, 10, 'plain', R.choice(['d8c4a0', 'c8a878', 'b88a5a', 'e8dcc4']))
            [b.box((s * .9 - .03, 0, k * .33 - .03), (s * .9 + .03, 1.35 if z < 0 else .4, k * .33 + .03), 'planks', '6a4c32', .008) for s in (1, -1) for k in (1, -1)]
    for i in range(7): x = -2.6 + i * .5; b.cyl((x, 2.3, -2.4), (x + .5, 2.3, -2.4), .03, seg=7, layer=LAMP, col='c070ff')
    b.meta = dict(noground=1); b.done('cel_mush')
    b = B()                                                                           # самогонный аппарат
    with b.at(-1.9, 0, -1.9):
        b.lathe([(.5, 0), (.56, .1), (.56, .16)], 'brick', '9a7a68', 16); b.lathe([(.44, .3), (.5, .4), (.52, .9), (.44, 1.15), (.2, 1.32), (.12, 1.4)], 'paint', 'c07a3c', 26); [b.lathe([(r, y - .02), (r + .015, y), (r, y + .02)], 'rust', '8a5228', 24) for r, y in ((.51, .5), (.515, .86))]
        b.tube([(0, 1.38, 0), (0, 1.75, 0), (.25, 1.95, 0), (.9, 1.8, .1), (1.25, 1.5, .1)], .05, 10, 'paint', 'c88444'); b.cyl((1.25, .5, .1), (1.25, 1.45, .1), .3, seg=18, layer='rust', col='9aa0a2'); K = [(1.25 + .23 * cos(k * .5), 1.5 - k * .022, .1 + .23 * sin(k * .5)) for k in range(44)]; b.tube(K, .022, 6, 'paint', 'd08a48'); b.tube([(1.5, .62, .2), (1.72, .6, .28), (1.76, .5, .3)], .02, 6, 'paint', 'd08a48');
        with b.at(1.78, 0, .32): b.lathe([(.11, 0), (.13, .05), (.13, .3), (.05, .4), (.05, .47)], 'paint', 'b8d0c4', 14)
        b.cyl((0, .1, .3), (0, .3, .2), .1, .03, 8, LAMP, 'ff9030')
    for i in range(14):
        with b.at(-3.35 + (i % 2) * .3, 0, -.6 + (i // 2) * .32): b.lathe([(.1, 0), (.12, .04), (.12, .3), (.05, .4), (.05, .46)], 'paint', ['a8c4b4', '7a9a78', 'c0b088'][i % 3], 12); b.cyl((0, .46, 0), (0, .5, 0), .045, seg=8, layer='planks', col='8a6440')
    with b.at(.9, 0, .8): table(b, 1.4, .8); [b.cyl((x, .76, z), (x, .85, z), .035, .045, 9, 'paint', 'd0dcd8') for x, z in ((-.4, .1), (-.2, -.2), (.3, .15))]; b.box((.1, .76, -.25), (.35, .82, -.05), 'fabric', '6a4a2c', .02)
    text(b, 'СВОЁ', -.2, 1.3, -2.96, .4, 'paint', 'e8c060', .02); b.meta = dict(noground=1); b.done('cel_still')
    b = B()                                                                           # убежище: двухъярусные койки
    for x in (-2.9, -.6):
        with b.at(x, 0, -1.95):
            for y in (0, 1.15):
                with b.at(0, y, 0): b.box((-.45, .32, -.95), (.45, .5, .95), 'fabric', ['6a7a5a', '7a5a4a'][y > 1], .05, .3, bottom=True); b.box((-.42, .5, -.92), (.42, .58, -.55), 'fabric', 'd8d4c8', .04); b.box((-.48, .27, -.98), (.48, .33, .98), 'planks', '7a5a3c', .01, bottom=True)
            [b.box((s * .46 - .035, 0, k * .95 - .035), (s * .46 + .035, 1.9, k * .95 + .035), 'planks', '6a4c32', .01) for s in (1, -1) for k in (1, -1)]
    with b.at(-1.6, 0, .9): table(b, 1.3, .8); b.cyl((.1, .76, 0), (.1, .92, 0), .05, seg=9, layer='rust', col='8a8a86'); b.cyl((.1, .92, 0), (.1, .99, 0), .02, .005, 6, LAMP, 'ffb040'); b.box((-.4, .76, -.15), (-.15, .78, .15), 'fabric', 'd8d0b8', .004)
    for x, z in ((-2.6, .9), (-.7, 1.0)):
        with b.at(x, 0, z, 90): chair(b)
    b.box((-3.7, 1.2, -.3), (-3.62, 2.0, .9), 'fabric', 'c8b890', .01); [b.box((-3.62, 1.3 + R.random() * .55, z), (-3.61, 1.42 + R.random() * .5, z + .14), 'paint', c, .002) for z, c in ((-.2, 'd86a4a'), (.05, '4a8ab8'), (.35, 'e8c040'), (.6, '6aa860'))]
    b.meta = dict(noground=1); b.done('cel_bunk')
    b = B()                                                                           # вход: наклонный люк у стены дома
    b.box((-.75, 0, -.9), (-.62, .75, .5), 'brick', '9a8474', .02); b.box((.62, 0, -.9), (.75, .75, .5), 'brick', '9a8474', .02); b.box((-.75, 0, .5), (.75, .3, .64), 'brick', '9a8474', .02); b.box((-.75, 0, -1.0), (.75, 1.0, -.88), 'brick', '9a8474', .02)
    for s in (1, -1):
        o = np.array([s * .01, .32, .56]); u = np.array([s * .6, 0, 0]); v = np.array([0, .62, -1.42]); b.patch(o, u, v, 'planks', '7a4a2c', .5, both=True)
        for k in (.18, .8): p = o + v * k + (0, .02, 0); b.box(p - (0 if s > 0 else .56, .01, .05), p + (.56 if s > 0 else 0, .03, .05), 'rust', '4a4a48', .006)
        b.tube([o + v * .45 + u * .12 + (0, .02, 0), o + v * .45 + u * .12 + (0, .09, 0), o + v * .56 + u * .12 + (0, .09, 0), o + v * .56 + u * .12 + (0, .02, 0)], .014, 5, 'rust', '8a8a86')
    b.meta = dict(flat=1, box=[1.5, 1.7]); b.done('cel_door')

# ---------- мост и пристань: верх настила на y=0, сваи уходят в воду ----------
def deck(b, x0, x1, z0, z1, cols, along='x'):
    n = max(1, round((x1 - x0) / .25))
    for i in range(n): a = x0 + (x1 - x0) * i / n; e = R.uniform(-.05, .05); b.box((a + .012, -.09, z0 + e), (a + (x1 - x0) / n - .012, R.uniform(-.006, .006), z1 + e), 'planks', R.choice(cols), .008, bottom=True)
def bridge():
    P = ['a88a62', '9a7c56', 'b4966c', '8e7250']; b = B(); deck(b, -1.5, 1.5, -1.75, 1.75, P)
    [b.box((-1.5, -.3, z - .1), (1.5, -.09, z + .1), 'planks', '6a4c32', .015, bottom=True) for z in (-1.4, 0, 1.4)]; [b.cyl((x, -4.6, z), (x, .1 if abs(z) < 1 else .02, z), .13, .11, 10, 'bark', '6a5440') for x in (0,) for z in (-1.5, 1.5)]; b.tube([(0, -.6, -1.5), (0, -2.0, 1.5)], .05, 6, 'planks', '6a4c32'); b.tube([(0, -2.0, -1.5), (0, -.6, 1.5)], .05, 6, 'planks', '6a4c32')
    for z in (-1.7, 1.7):
        [b.box((x - .05, -.2, z - .05), (x + .05, .95, z + .05), 'planks', '7a5a3c', .012) for x in (-1.42, 0, 1.42)]; b.box((-1.5, .93, z - .06), (1.5, 1.01, z + .06), 'planks', '9a7a52', .012, bottom=True)
        loop(b, (-1.42, .55, z), (0, .55, z), .1, '9a8a68', .018); loop(b, (0, .55, z), (1.42, .55, z), .1, '9a8a68', .018)
    b.meta = dict(noground=1, flat=1, box=[3, 3.5]); b.done('bridge')
    b = B(); 
    for i in range(32): z = -4 + i * .25; e = R.uniform(-.06, .06); b.box((-1.3 + e, -.08, z + .012), (1.3 + e, R.uniform(-.006, .006), z + .238), 'planks', R.choice(P), .008, bottom=True)
    [b.box((x - .09, -.28, -4), (x + .09, -.08, 4), 'planks', '6a4c32', .015, bottom=True) for x in (-1., 1.)]
    for z in (-3.6, -1.2, 1.2, 3.7): [b.cyl((s * 1.32, -4.6, z), (s * 1.32, .55 if z > 0 else .08, z), .12, .1, 10, 'bark', '6a5440') for s in (1, -1)]
    for s in (1, -1): loop(b, (s * 1.32, .5, 1.2), (s * 1.32, .5, 3.7), .22, 'b8a880', .025)
    with b.at(-.75, 0, 3.0, 20): b.lathe([(.16, 0), (.2, .3), (.19, .3), (.15, .03)], 'rust', '9aa0a2', 14); [b.tube([(-.05 + i * .05, .2, 0), (-.03 + i * .06, .36, .02), (.02 + i * .05, .4, .06)], .03, 7, 'paint', '8aa0a8') for i in range(3)]
    with b.at(.8, 0, 2.6, -30): chair(b)
    b.cyl((1.2, .0, 3.9), (1.2, 2.2, 3.9), .035, seg=7, layer='planks', col='7a5a3c'); b.box((1.1, 1.85, 3.82), (1.3, 2.12, 3.98), LAMP, 'ffc060', .03)
    with b.at(-1.42, -.35, -1.9, 90, 1, 0, 0): [b.tube([(.42 * cos(a), .42 * sin(a), 0) for a in np.linspace(0, 2 * pi, 15)], .11, 9, 'plain', '22242a')]
    b.meta = dict(noground=1, flat=1, box=[2.6, 8], light=[1.2, 1.9, 3.9]); b.done('jetty')

# ---------- дома из автобуса и вагона ----------
def body(s, col, band, wheels, r=.55):
    """Крыша дугой, юбка, полоса, колёса и сварные швы поверх коробки дома"""
    w, d, h = s.w / 2, s.d / 2, s.h; b = s.b; a = np.linspace(0, pi, 11); P = [(d * cos(t) * 1.03, h - .02 + sin(t) * r) for t in a]
    for (z0, y0), (z1, y1) in zip(P[:-1], P[1:]): s.r.add([(-w - .04, y0, z0), (w + .04, y0, z0), (w + .04, y1, z1), (-w - .04, y1, z1)], [norm((0, y0 - h + .3, z0))] * 2 + [norm((0, y1 - h + .3, z1))] * 2, [(0, 0), (4, 0), (4, .3), (0, .3)], [(0, 1, 2, 3)], 'paint', col)
    for sx in (1, -1): V = [(sx * (w + .03), h - .03, 0)] + [(sx * (w + .03), y, z) for z, y in P]; s.r.add(V, [(sx, 0, 0)] * len(V), [(p[2], p[1]) for p in V], [(0, i, i + 1) if sx < 0 else (0, i + 1, i) for i in range(1, len(V) - 1)], 'paint', col)
    for x in np.linspace(-w + .6, w - .6, 7): [s.r.box((x - .025, y - .01, z - .03), (x + .025, y + .02, z + .03), 'paint', band, .004) for z, y in P[1:-1]]
    for z in (d + .015, -d - .015): b.box((-w, .3, z - .012), (w, .52, z + .012), 'paint', band, .004)
    for x in wheels:
        for z in (1, -1): b.cyl((x, .3, z * (d - .05)), (x, .3, z * (d + .13)), .46, seg=22, layer='plain', col='1e2024'); b.cyl((x, .3, z * (d + .13)), (x, .3, z * (d + .15)), .25, seg=16, layer='rust', col='8a8c8e')
def porch(s, x0, x1, col):
    b, d = s.b, s.d / 2; b.box((x0, 0, d + .1), (x1, .16, d + 1.9), 'planks', 'a08058', .015); [b.cyl((x, 0, d + 1.8), (x, 2.25, d + 1.8), .045, seg=8, layer='planks', col='7a5a3c') for x in (x0 + .1, x1 - .1)]; s.r.patch((x0 - .1, 2.2, d + 1.95), (x1 - x0 + .2, 0, 0), (0, .3, -1.9), 'fabric', col, .6, both=True)
    for i in range(7): x = x0 + (x1 - x0) * (i + .5) / 7; s.r.cyl((x, 2.2, d + 1.93), (x, 2.12, d + 1.93), .035, seg=7, layer=LAMP, col=['ffcf70', 'ff8060', '80d0ff'][i % 3])
def pots(b, x, z, n):
    for i in range(n):
        with b.at(x + i * .42, 0, z): b.lathe([(.12, 0), (.16, .24), (.14, .24)], 'brick', 'b8683c', 12); [b.cyl((0, .22, 0), (cos(a) * .12, .42 + .06 * sin(a * 3), sin(a) * .12), .008, seg=4, layer='paint', col='4a7a3a') or b.cyl((cos(a) * .12, .42 + .06 * sin(a * 3), sin(a) * .12), (cos(a) * .13, .47 + .06 * sin(a * 3), sin(a) * .13), .045, .03, 8, 'paint', ['e85070', 'f0d050', 'f0f0f0'][i % 3]) for a in np.linspace(0, 6.28, 6)[:-1]]
def bushome():
    s = Bld('bushome', 10.5, 3.6, 2.35, 'paint', 'd8a43c', 'planks', 'c8b090', 'planks', 'a8825a', th=.14, title='Дом из автобуса', kind='home'); s.fr = '3a3e42'; s.dc = '9a4a32'
    s.shell([(1.5, 1.6, .95, 2.05, 'win'), (4.0, 1.05, 0, 2.05, 'door'), (6.3, 1.6, .95, 2.05, 'win'), (8.5, 1.6, .95, 2.05, 'win')], [(1.8, 2.6, .9, 2.1, 'shop')], [(1.6, 1.5, .95, 2.05, 'win'), (4.2, 1.5, .95, 2.05, 'broken'), (7.0, 1.5, .95, 2.05, 'win'), (9.2, 1.2, .95, 2.05, 'win')], [(1.8, 1.6, 1.0, 2.05, 'win')])
    body(s, 'd8a43c', '8a3a2a', (-3.2, 3.6)); s.slot('bed', -4.3, -.7, 0, 'home'); s.slot('stove', -.1, -1.35, 0); s.put(kitchen, 1.35, -1.35, 0, 'food', w=1.3); s.slot('desk', 3.0, -1.25, 0, 'home'); s.put(wardrobe, -2.9, -1.35, 0, 'home'); rug(s, .8, .35, 2.4, 1.1, '9a3a34'); s.lamp(-2.6, 0); s.lamp(1.6, 0)
    b = s.b; w, d = s.w / 2, s.d / 2                                                 # морда автобуса: фары, решётка, бампер, маршрут
    [b.cyl((w + .02, .68, z * 1.3), (w + .1, .68, z * 1.3), .17, seg=16, layer='rust', col='a8aaac') or b.cyl((w + .1, .68, z * 1.3), (w + .11, .68, z * 1.3), .14, seg=16, layer=LAMP, col='fff0c0') for z in (1, -1)]; b.box((w, .22, -1.75), (w + .2, .44, 1.75), 'rust', '8a8c8e', .04, bottom=True); [b.box((w + .01, .58 + i * .07, -.8), (w + .04, .61 + i * .07, .8), 'rust', '4a4c50', .006, bottom=True) for i in range(4)]
    s.r.box((w - .05, 2.36, -.9), (w + .12, 2.68, .9), 'plain', '1a1c20', .02); text(s.r, '13 ДОМОЙ', w + .125, 2.43, 0, .24, LAMP, 'ffb040', .01, 90)
    porch(s, -2.6, .3, 'b8443a'); pots(b, 1.4, d + .5, 4); s.r.cyl((-.1, 2.6, -1.1), (-.1, 3.7, -1.1), .09, seg=10, layer='rust', col='5a5a58'); s.r.cyl((-.1, 3.72, -1.1), (-.1, 3.8, -1.1), .16, .03, 10, 'rust', '4a4a48'); s.r.box((-3.6, 2.8, -.6), (-1.4, 3.05, .6), 'planks', '8a6844', .02); [s.r.box((-3.4 + i * .7, 3.05, -.45), (-2.85 + i * .7, 3.4, .4), 'fabric', c, .05) for i, c in enumerate(('6a7a8a', '8a5a3a', '5a6a4a'))]
    finish(s, True, 2.95)
def wagonhome():
    s = Bld('wagonhome', 12.5, 3.8, 2.5, 'planks', '4f7a62', 'planks', 'd0b894', 'planks', '9a7450', th=.16, title='Дом из вагона', kind='home'); s.fr = 'e8dcc0'; s.dc = 'b8562c'
    s.shell([(1.6, 1.1, .95, 2.0, 'win'), (3.6, 1.1, .95, 2.0, 'win'), (6.2, 1.1, 0, 2.05, 'door'), (8.8, 1.1, .95, 2.0, 'win'), (10.9, 1.1, .95, 2.0, 'win')], [(1.9, 1.0, .95, 2.0, 'win')], [(2., 1.1, .95, 2.0, 'win'), (4.4, 1.1, .95, 2.0, 'win'), (8.2, 1.1, .95, 2.0, 'broken'), (10.6, 1.1, .95, 2.0, 'win')], [(1.9, 1.0, .95, 2.0, 'win')])
    body(s, '6a4a3c', 'd8b050', (), .5); s.wall((-2.0, -1.74), (-2.0, 1.74), [(2.6, .9, 0, 2.0, 'hole')], inner=True, th=.1); s.slot('bed', -5.2, -.75, 0, 'home'); s.slot('bed', -3.7, -.75, 0); s.put(wardrobe, -2.7, -1.42, 0, 'home'); s.slot('stove', .1, -1.42, 0); s.put(kitchen, 1.6, -1.4, 0, 'food', w=1.5); s.slot('desk', 4.6, -1.3, 0); s.put(table, 3.9, .75, 0, 'home'); rug(s, .8, .35, 2.2, 1.1, '3a5a7a'); s.lamp(-3.8, 0); s.lamp(1.4, 0); s.lamp(4.8, 0)
    b = s.b; w, d = s.w / 2, s.d / 2
    for x in (-4.4, -3.4, 3.4, 4.4): [b.cyl((x, .28, z * (d - .02)), (x, .28, z * (d + .1)), .4, seg=22, layer='rust', col='5a5450') or b.cyl((x, .28, z * (d + .1)), (x, .28, z * (d + .16)), .12, seg=12, layer='rust', col='8a7a6a') for z in (1, -1)]
    [b.box((-w - 1.0, -.02, z - .04), (w + 1.0, .1, z + .04), 'rust', '7a5a48', .01) for z in (d - .1, -d + .1)]; [b.cyl((sx * w, .55, z), (sx * (w + .45), .55, z), .07, seg=9, layer='rust', col='5a5450') or b.cyl((sx * (w + .45), .55, z), (sx * (w + .52), .55, z), .2, seg=14, layer='rust', col='6a605a') for sx in (1, -1) for z in (.9, -.9)]
    text(b, 'ПЛАЦКАРТ «НАДЕЖДА»', -3.4, 2.12, d + .02, .24, 'paint', 'e8d090', .015); porch(s, -.6, 2.0, '4a6a8a'); pots(b, 2.9, d + .5, 5); s.r.cyl((.1, 2.7, -1.0), (.1, 3.8, -1.0), .1, seg=10, layer='rust', col='5a5a58'); s.r.cyl((.1, 3.82, -1.0), (.1, 3.92, -1.0), .18, .04, 10, 'rust', '4a4a48'); [s.r.cyl((x, 2.95, 0), (x, 3.15, 0), .16, seg=12, layer='rust', col='7a7a76') for x in (-4, -2, 3, 5)]
    finish(s, True, 3.0)

# ---------- дерби и гонки ----------
def tires(b, x, z, n=3, col='22242a'):
    for i in range(n):
        with b.at(x + R.uniform(-.05, .05), .13 + i * .25, z + R.uniform(-.05, .05)): b.tube([(.36 * cos(a), 0, .36 * sin(a)) for a in np.linspace(0, 2 * pi, 15)], .125, 8, 'paint' if i % 2 else 'plain', 'd8d4cc' if i % 2 else col)
def derby():
    b = B(); [b.cyl((s * 2.6, 0, 0), (s * 2.6, 4.3, 0), .11, seg=10, layer='rust', col='6a6e72') for s in (1, -1)]; b.box((-2.8, 3.3, -.08), (2.8, 4.3, .08), 'planks', '8a2a20', .02, bottom=True); text(b, 'ДЕРБИ', 0, 3.5, .085, .72, 'paint', 'f4d870', .02); text(b, 'последний на ходу', 0, 3.36, .085, .16, 'paint', 'f4e8d0', .01)
    for i in range(9): x = -2.6 + i * .65; b.cyl((x, 4.32, .1), (x, 4.42, .1), .055, seg=8, layer=LAMP, col=['ff5040', 'ffd050'][i % 2])
    for s in (1, -1): tires(b, s * 3.4, .1, 4); tires(b, s * 4.2, .3, 3)
    with b.at(3.4, 1.05, .1, 20, 1, 0, 14): b.box((-.42, 0, -.04), (.42, .7, .04), 'paint', 'c8ccc8', .05); b.cyl((0, .35, .04), (0, .35, .06), .1, seg=10, layer='rust', col='8a8a86')
    b.meta = dict(arch=1, light=[0, 4.0, .5]); b.done('derby'); b = B(); tires(b, 0, 0, 3); b.meta = dict(noground=1, r=.5); b.done('tirestack')
def start():
    b = B(); [b.cyl((s * 3.5, 0, 0), (s * 3.5, 4.4, 0), .1, seg=10, layer='paint', col='d8d8d2') for s in (1, -1)]; b.box((-3.7, 3.5, -.06), (3.7, 4.4, .06), 'planks', '1e2024', .015, bottom=True)
    for i in range(24):
        for j in range(2):
            if (i + j) % 2: b.box((-3.6 + i * .3, 3.52 + j * .1, .06), (-3.3 + i * .3, 3.62 + j * .1, .068), 'paint', 'f0f0ea', .001)
    text(b, 'СТАРТ', 0, 3.8, .065, .5, 'paint', 'ffcf50', .02); [b.cyl((x, 3.3, .1), (x, 3.3, .18), .14, seg=14, layer=LAMP, col=c) for x, c in ((-.5, 'ff4030'), (0, 'ffc040'), (.5, '60e060'))]; [tires(b, s * 3.5, .7, 2) for s in (1, -1)]
    b.meta = dict(arch=1, light=[0, 3.6, .4]); b.done('startline')
    b = B(); [b.cyl((s * 3.2, 0, 0), (s * 3.2, 3.0, 0), .05, seg=8, layer='paint', col='e8e4dc') for s in (1, -1)]
    for s in (1, -1):
        for i in range(5): z0, z1 = .06 * sin(i * 1.2), .06 * sin((i + 1) * 1.2); b.patch((s * 3.2 + s * i * .2, 2.2, z0), (s * .2, 0, z1 - z0), (0, .75, 0), 'fabric', 'e8562c' if i % 2 else 'f0ece0', 2, both=True)
    b.tube([(-3.2, 2.95, 0), (0, 2.7, 0), (3.2, 2.95, 0)], .012, 5, 'fabric', 'd8d0b8'); [b.patch((x, 2.72 + .03 * abs(x), 0), (.3, 0, 0), (.15, -.32, 0), 'fabric', ['e8562c', 'f0c040', '4a9ad0'][i % 3], 2, both=True) for i, x in enumerate(np.arange(-2.8, 2.7, .45))]
    b.meta = dict(noground=1); b.done('checkpoint')

# ---------- живой уголок ----------
def petbox():
    b = B(); W = 2.6
    for x0, z0, x1, z1 in ((-W, W, -.6, W), (.6, W, W, W), (W, W, W, -W), (-W, W, -W, -W), (-W, -W, W, -W)):
        p, q = np.array([x0, 0, z0]), np.array([x1, 0, z1]); L = np.linalg.norm(q - p); n = max(2, round(L / .28)); u = (q - p) / L
        for i in range(n + 1): c = p + u * L * i / n; b.box(c - (.045, 0, .045), c + (.045, .72 + .05 * sin(i * 2.1), .045), 'planks', ['d8c8a0', 'c8b488', 'e0d0a8'][i % 3], .012)
        for y in (.25, .55): a, e = p + (0, y, 0), q + (0, y + .06, 0); b.box(np.minimum(a, e) - .02, np.maximum(a, e) + .02, 'planks', 'a88a5c', .008, bottom=True)
    with b.at(-1.2, 0, -1.5):                                                        # сарайчик
        for i in range(6): y = i * .22; [b.box((-1.1, y, z), (1.1, y + .21, z + .06), 'planks', ['a4623c', '96562f', 'b06a42'][i % 3], .008) if z < 0 else [b.box((x0, y, z), (x1, y + .21, z + .06), 'planks', ['a4623c', '96562f', 'b06a42'][i % 3], .008) for x0, x1 in ((-1.1, -.3), (.35, 1.1))] for z in (-.75, .7)]; [b.box((x, y, -.75), (x + .06, y + .21, .76), 'planks', ['a4623c', '96562f', 'b06a42'][i % 3], .008) for x in (-1.1, 1.04)]
        for s in (1, -1): b.patch((-1.3, 1.25, s * .95), (2.6, 0, 0), (0, .6, -s * .95), 'shingle', '6a5a50', both=True)
        for x in (-1.1, 1.1): b.add([(x, 1.3, -.75), (x, 1.3, .76), (x, 1.82, 0)], [(np.sign(x), 0, 0)] * 3, [(0, 0), (1.5, 0), (.75, .5)], [(0, 1, 2) if x < 0 else (2, 1, 0)], 'planks', 'a4623c')
        b.box((-.25, .06, .2), (.3, .1, .75), 'fabric', 'd8b860', .02)
    for i in range(60): x, z = R.uniform(-1.9, -.4), R.uniform(-1.8, -.4); a = R.uniform(0, 6.3); b.cyl((x, .02, z), (x + .2 * cos(a), .05, z + .2 * sin(a)), .008, seg=3, layer='fabric', col=R.choice(['e0c060', 'd0a848', 'c89a40']))
    b.box((1.0, 0, .9), (2.0, .22, 1.35), 'planks', '7a5a3c', .02); b.box((1.05, .2, .95), (1.95, .235, 1.3), GLASS, '4a7a90', .004); b.cyl((1.8, 0, -1.6), (1.8, 1.75, -1.6), .04, seg=8, layer='planks', col='7a5a3c'); b.cyl((1.45, 1.75, -1.6), (2.15, 1.75, -1.6), .025, seg=8, layer='planks', col='8a6a44')
    b.box((-2.3, .95, W - .02), (-.75, 1.3, W + .03), 'planks', '5a7a4a', .01, bottom=True); text(b, 'ЖИВЫЕ', -1.52, 1.02, W + .035, .22, 'paint', 'f4ecd0', .01); [b.box((x, 0, W - .03), (x + .06, 1.0, W + .02), 'planks', '7a5a3c', .01) for x in (-2.2, -.9)]
    b.meta = dict(flat=1, box=[5.4, 5.4]); b.done('petbox')
def parrot():
    b = B(); limb(b, [(.0, -.24, .01, .01), (.08, -.16, .05, .03), (.2, -.03, .1, .1), (.32, .02, .09, .09), (.4, .05, .075, .075), (.47, .07, .05, .05), (.5, .08, .005, .005)], '3aa050', 'e8c840', seg=14, layer='paint')
    for s in (1, -1): limb(b, [(.34, .0, .02, .03), (.22, -.06, .03, .075), (.08, -.16, .02, .04), (.0, -.24, .004, .006)], '2a70b8', None, 'paint', 8, 'e04838', x=s * .1)
    limb(b, [(.41, .11, .03, .035), (.4, .16, .025, .035), (.36, .19, .012, .02), (.33, .185, .002, .003)], '2a2a2c', None, 'paint', 8); [b.cyl((s * .055, .43, .09), (s * .072, .43, .1), .022, seg=10, layer='paint', col='f4f4ee') or b.cyl((s * .072, .43, .1), (s * .078, .43, .1), .01, seg=8, layer='plain', col='101010') for s in (1, -1)]
    [b.cyl((s * .035, .13, .0), (s * .035, .02, .02), .012, seg=6, layer='paint', col='8a7a5a') for s in (1, -1)]; b.meta = dict(noground=1); b.done('parrot')
def cat():
    c, w, dk = 'd08a48', 'f0e4d0', 'a8602c'
    b = B(); limb(b, [(.3, -.25, .01, .01), (.3, -.21, .055, .07), (.31, -.08, .07, .085), (.3, .06, .068, .08), (.32, .18, .06, .075), (.35, .24, .035, .05), (.36, .26, .005, .01)], c, w, seg=14); limb(b, [(.33, -.22, .02, .02), (.38, -.32, .022, .022), (.5, -.38, .022, .022), (.62, -.36, .02, .02), (.68, -.32, .014, .014), (.69, -.31, .002, .002)], c, None, tip=dk, seg=9)
    [b.box((-.05, .375, z), (.05, .392, z + .025), 'fabric', dk, .008) for z in (-.16, -.08, 0, .08)]
    h = B(); limb(h, [(-.02, -.07, .04, .05), (.02, .0, .072, .07), (.03, .05, .075, .066), (.015, .1, .045, .042), (.005, .125, .025, .022), (.0, .135, .003, .003)], c, w, seg=14)
    for s in (1, -1): h.add([(s * .02, .075, .0), (s * .07, .055, .01), (s * .058, .135, -.005), (s * .045, .06, -.03)], [(s * .3, .3, 1), (s, .2, .5), (0, 1, 0), (0, .3, -1)], [(0, 0), (1, 0), (.5, 1), (.5, 0)], [(0, 1, 2), (1, 3, 2), (3, 0, 2), (2, 1, 0)], 'fabric', c); h.cyl((s * .034, .045, .088), (s * .042, .046, .1), .015, .012, 9, LAMP, '9ad050'); h.cyl((s * .038, .045, .099), (s * .043, .046, .103), .004, .008, 5, 'plain', '101010'); [h.cyl((s * .02, .0, .12), (s * .1, .01 + k * .012, .11), .0015, seg=3, layer='plain', col='f0f0ea') for k in (-1, 0, 1)]
    h.cyl((0, .012, .13), (0, .014, .14), .01, .006, 6, 'paint', 'd07a78')
    f = B(); limb(f, [(.03, 0, .02, .03), (0, 0, .032, .042), (-.1, .005, .022, .026), (-.21, 0, .016, .018), (-.25, .015, .02, .026), (-.262, .025, .01, .012)], c, None, tip=w, seg=9); r = B(); limb(r, [(.03, 0, .02, .04), (0, 0, .038, .056), (-.09, .02, .028, .036), (-.16, -.03, .017, .02), (-.23, -.01, .016, .018), (-.255, .01, .02, .028), (-.265, .02, .008, .01)], c, None, tip=w, seg=9); save('cat', b, h, f, r, [[0, .42, .27], [.05, .27, .15], [.05, .27, -.16]])
def goat():
    c, w, dk = 'bdb29c', 'd8d0c0', '5a4a3c'
    b = B(); limb(b, [(.66, -.46, .01, .01), (.66, -.42, .11, .13), (.66, -.22, .16, .18), (.62, .02, .17, .2), (.65, .24, .14, .18), (.72, .38, .08, .12), (.74, .42, .01, .02)], c, w, seg=16); limb(b, [(.74, -.42, .025, .02), (.84, -.48, .03, .02), (.9, -.47, .004, .004)], c, None, tip=dk, seg=8); [b.cyl((s * .04, .5, -.24), (s * .045, .42, -.23), .02, .012, 8, 'paint', 'e8b0a0') for s in (1, -1)]; b.cyl((0, .54, -.24), (0, .47, -.24), .08, .06, 12, 'paint', 'ecc0b0')
    h = B(); limb(h, [(-.12, -.1, .06, .1), (0, 0, .07, .1), (.12, .06, .065, .08), (.17, .12, .065, .066), (.13, .22, .045, .046), (.1, .28, .034, .034), (.095, .3, .004, .004)], c, w, seg=14, tip='b8a090')
    for s in (1, -1): h.tube([(s * .03, .2, .07), (s * .045, .32, .02), (s * .06, .38, -.07), (s * .075, .37, -.15)], .018, 7, 'bark', '8a7a62'); limb(h, [(.17, .08, .02, .015), (.15, .07, .03, .014), (.11, .06, .004, .004)], c, 'd8a898', x=s * .075, lean=s * .1, seg=7); h.cyl((s * .05, .175, .15), (s * .064, .178, .155), .017, .014, 8, 'paint', 'e8c050'); h.box((s * .064 - .003, .174, .145), (s * .064 + .003, .181, .167), 'plain', '101010', .001)
    limb(h, [(.07, .25, .025, .02), (-.02, .25, .02, .018), (-.12, .23, .003, .003)], dk, None, seg=7)
    f = B(); limb(f, [(.08, 0, .03, .06), (0, 0, .055, .08), (-.18, .01, .034, .04), (-.34, 0, .024, .026), (-.5, 0, .022, .024), (-.55, .01, .028, .034)], c, None, tip=dk, seg=9); r = B(); limb(r, [(.08, 0, .03, .07), (0, 0, .07, .1), (-.17, .03, .042, .05), (-.31, -.04, .026, .028), (-.5, -.01, .022, .024), (-.55, .0, .028, .034)], c, None, tip=dk, seg=9); save('goat', b, h, f, r, [[0, .76, .38], [.09, .56, .24], [.09, .56, -.28]])
def hen():
    c, w, dk = 'b85a30', 'd88850', '3a2a34'
    b = B(); limb(b, [(.34, -.2, .01, .01), (.3, -.14, .07, .07), (.24, -.02, .105, .1), (.24, .08, .09, .1), (.3, .13, .05, .07), (.33, .15, .005, .01)], c, w, seg=14)
    for i in range(6): a = (i - 2.5) * .3; b.tube([(sin(a) * .03, .3, -.14), (sin(a) * .08, .42 - abs(a) * .04, -.24), (sin(a) * .11, .46 - abs(a) * .08, -.31)], .018, 5, 'fabric', dk)
    h = B(); limb(h, [(-.06, -.03, .045, .05), (.0, .0, .04, .04), (.07, .02, .036, .036), (.11, .035, .03, .03), (.13, .04, .003, .003)], c, None, seg=11); h.cyl((0, .085, .06), (0, .075, .1), .016, .002, 6, 'paint', 'e8b040'); [h.cyl((0, .12 + .008 * (i % 2), .05 - i * .022), (0, .155 + .01 * (i % 2), .048 - i * .022), .014, .006, 6, 'paint', 'd8302a') for i in range(4)]; h.cyl((0, .06, .065), (0, .02, .07), .014, .01, 6, 'paint', 'd8302a'); [h.cyl((s * .028, .095, .05), (s * .034, .095, .052), .008, seg=7, layer='plain', col='101010') for s in (1, -1)]
    f = B(); f.cyl((0, .03, 0), (0, -.06, .005), .026, .012, 8, 'fabric', c); f.cyl((0, -.05, .005), (0, -.15, .0), .008, seg=6, layer='paint', col='e0a838'); [f.cyl((0, -.15, 0), (sin(a) * .05, -.158, cos(a) * .05), .006, .003, 5, 'paint', 'e0a838') for a in (-.5, 0, .5, 3.1)]
    r = B(); limb(r, [(.05, .06, .01, .02), (.03, .0, .02, .06), (.03, -.1, .014, .045), (.05, -.17, .003, .006)], 'a04c28', None, 'fabric', 8); save('hen', b, h, f, r, [[0, .34, .12], [.045, .16, .02], [.1, .24, .0]])

# ---------- карточный стол ----------
def cards():
    b = B(); b.cyl((0, 0, 0), (0, .06, 0), .34, .3, 18, 'planks', '5a3a24'); b.cyl((0, .06, 0), (0, .72, 0), .07, .09, 12, 'planks', '6a4428'); b.cyl((0, .72, 0), (0, .78, 0), .72, .75, 28, 'planks', '7a4c2c'); b.cyl((0, .78, 0), (0, .786, 0), .66, seg=28, layer='fabric', col='2c6a48')
    for i in range(12):
        a = (i % 6 - 2.5) * .14 + (0 if i < 6 else pi)
        with b.at(.5 * sin(a), .787 + i * .0006, .5 * cos(a), math.degrees(a)): b.box((-.045, 0, -.065), (.045, .003, .065), 'paint', 'b83a30' if i < 6 else '2a5a9a', .001); b.box((-.035, .003, -.055), (.035, .0035, .055), 'paint', 'f0e0c0' if i % 2 else 'e8a090', .0004)
    for i in range(4):
        with b.at(-.12 + i * .08, .788 + i * .001, .02 * (i % 2), 12 * i - 20): b.box((-.05, 0, -.07), (.05, .003, .07), 'paint', 'f6f2e8', .001); b.box((-.02, .003, -.02), (.02, .0036, .02), 'paint', 'd0302a' if i % 2 else '1a1a1e', .0004)
    b.cyl((.45, .786, -.25), (.45, .9, -.25), .04, .045, 12, 'paint', 'c8d8d4'); b.box((-.5, .786, -.3), (-.38, .83, -.18), 'planks', '6a4a2c', .01)
    for s in (1, -1):
        with b.at(0, 0, s * 1.05, 0 if s < 0 else 180): b.cyl((0, .42, 0), (0, .48, 0), .23, seg=18, layer='fabric', col='8a3a30'); [b.tube([(cos(a) * .12, .42, sin(a) * .12), (cos(a) * .22, 0, sin(a) * .22)], .022, 6, 'planks', '6a4a2c') for a in np.linspace(.78, 7.06, 5)[:-1]]
    b.meta = dict(r=.85); b.done('cardtable')

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear()
    for f in (cellar, fits, bridge, bushome, wagonhome, derby, start, petbox, parrot, cat, goat, hen, cards): beasts.FUR[:] = dict(cat=[3600, .022], goat=[1500, .05]).get(f.__name__, [0, 0]); f(); print('OK', f.__name__, len(kit.OUT))
    print('tris', sorted(((sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT), reverse=True))
    bake_and_save(a[0], 'fast' in a)
