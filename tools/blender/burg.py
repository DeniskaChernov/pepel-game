# Тридцать второй набор: ещё одиннадцать зданий с комнатами. Супермаркет, тюрьма, мотель, автосервис, телецентр с вышкой, ферма, изба, дом с мансардой, банк, оружейный магазин, больница.
# blender -b -P tools/blender/burg.py -- C:/zombi-game/game/3d/kit32 [fast] [only имя…]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, buildings as BL, floors as FL, random
from buildings import Bld, text
from city import band, quoins, lintel, balcony
R = random.Random(232); sin, cos, pi = math.sin, math.cos, math.pi
NP, GOLD, INK, WHITE = 'paint', 'ffd890', '23272a', 'f2efe6'
def row(xs, w, y0, y1, k='win'): return [(x, w, y0, y1, k) for x in xs]
def lamps(s, L, c='ffe8c4'): [s.lamp(x, z, None, c) for x, z in L]
def wire(b, x0, z0, x1, z1, y, r=.26):      # спираль колючей проволоки
    L = math.hypot(x1 - x0, z1 - z0); n = int(L / .5); ux, uz = (x1 - x0) / L, (z1 - z0) / L
    P = [(x0 + ux * L * i / (n * 5) - uz * r * cos(i * pi / 2.5), y + r + r * sin(i * pi / 2.5), z0 + uz * L * i / (n * 5) + ux * r * cos(i * pi / 2.5)) for i in range(n * 5 + 1)]; [b.cyl(a, c, .016, seg=3, layer='rust', col='c8ccd0', caps=False) for a, c in zip(P, P[1:])]
def mast(b, x, z, y0, y1, w0, w1, c1='c8432c', c2='e8e4dc', step=2.2):      # решётчатая мачта
    n = int((y1 - y0) / step); q = lambda k: w0 + (w1 - w0) * k / n
    for k in range(n):
        a, c, ya, yb, col = q(k) / 2, q(k + 1) / 2, y0 + k * step, y0 + (k + 1) * step, c1 if k % 2 else c2; A = [(x + i * a, ya, z + j * a) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; Q = [(x + i * c, yb, z + j * c) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4): b.cyl(A[i], Q[i], .075, seg=6, layer=NP, col=col, caps=False); b.cyl(A[i], Q[(i + 1) % 4], .035, seg=4, layer=NP, col=col, caps=False); b.cyl(Q[i], Q[(i + 1) % 4], .035, seg=4, layer=NP, col=col, caps=False)
def dish(b, x, y, z, ry, r=.8, col='e4e6e2'):
    with b.at(x, y, z, ry, 1, 58): b.lathe([(.05 * r, 0), (.55 * r, .12 * r), (r, .42 * r), (.97 * r, .45 * r), (.52 * r, .17 * r), (.02, .05)], NP, col, 20); b.cyl((0, .05, 0), (0, .75 * r, 0), .025, seg=5, layer=NP, col=INK); b.cyl((0, .7 * r, 0), (0, .85 * r, 0), .07, seg=8, layer=NP, col=INK)
def porch(s, x0, x1, dep, y, col='a88f70', post='e8e4da', roof='6a4a3a', b=None):      # крыльцо со столбами, перилами и навесом
    z = s.d / 2; s.b.box((x0, 0, z + .1), (x1, .18, z + dep), 'planks', col, .02); n = max(2, round((x1 - x0) / 2.2) + 1)
    for i in range(n): x = x0 + .1 + (x1 - x0 - .2) * i / (n - 1); s.b.box((x - .06, .18, z + dep - .18), (x + .06, y, z + dep - .06), 'planks', post, .015); [s.b.box((x + q * .0 - .05, y - .32 + abs(q) * .0, z + dep - .16), (x + .05, y - .02, z + dep - .5), 'planks', post, .01, bottom=True) for q in (0,)]
    s.r.patch((x0 - .3, y - .02, z + dep + .25), (x1 - x0 + .6, 0, 0), (0, .6, -dep - .2), 'shingle', roof, 1, both=True); s.b.box((x0, y - .06, z + dep - .2), (x1, y + .06, z + dep - .04), 'planks', post, .015, bottom=True)
def rail(b, x0, z0, x1, z1, y, h=.95, col='e0dccf', st=.24):
    L = math.hypot(x1 - x0, z1 - z0); n = max(1, int(L / st))
    for i in range(n + 1): x, z = x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n; b.box((x - .02, y, z - .02), (x + .02, y + h, z + .02), 'planks', col, .004)
    b.tube([(x0, y + h, z0), (x1, y + h, z1)], .045, 6, 'planks', col)
def cart(b):      # тележка из магазина
    b.box((-.24, .42, -.36), (.24, .46, .34), 'rust', 'c8ccd0', .008, bottom=True)
    for x in (-.25, .25): [b.cyl((x, .46 + k * .1, -.38), (x, .5 + k * .1, .38), .009, seg=4, layer='rust', col='d0d4d6', caps=False) for k in range(4)]; [b.cyl((x, .44, z), (x, .84, z), .011, seg=3, layer='rust', col='d0d4d6', caps=False) for z in np.linspace(-.36, .36, 4)]
    for z in (-.38, .38): [b.cyl((x, .44, z), (x, .84, z), .009, seg=4, layer='rust', col='d0d4d6', caps=False) for x in np.linspace(-.22, .22, 5)]
    b.cyl((-.26, .98, -.5), (.26, .98, -.5), .02, seg=7, layer=NP, col='c8432c'); [b.tube([(x, .84, -.38), (x, .98, -.5)], .013, 5, 'rust', 'd0d4d6') for x in (-.24, .24)]; [b.cyl((x, .1, z), (x, .42, z * .8), .013, seg=5, layer='rust', col='c0c4c8') for x in (-.2, .2) for z in (-.3, .3)]; [b.cyl((x - .015, .07, z), (x + .015, .07, z), .07, seg=9, col='26282a') for x in (-.2, .2) for z in (-.3, .3)]
    return .3, .5

def super_():
    s = Bld('super', 24, 15, 4.6, 'corrug', 'd8dcd8', 'plaster', 'dfe2de', 'tiles', 'd4d8d4', title='Супермаркет', kind='shop'); s.fr = s.dc = '2f6a4a'
    s.shell([(4, 5.6, .35, 3.1, 'shop'), (9.4, 2, 0, 2.7, 'door'), (13, 2, 0, 2.7, 'door'), (18.6, 6.4, .35, 3.1, 'broken')], [(3.4, 3, .6, 2.8, 'shop'), (12, 3.2, 0, 3.4, 'gate')], [(4, 1.1, 0, 2.2, 'door'), (9, 1.6, 2.6, 3.5, 'bars'), (18, 1.6, 2.6, 3.5, 'bars')], [(5, 2.4, 2.4, 3.5, 'win'), (10.6, 2.4, 2.4, 3.5, 'broken')])
    s.wall((-12, -3.6), (12, -3.6), [(4, 1.6, 0, 2.4, 'hole'), (17, 1.6, 0, 2.4, 'hole')], inner=True, th=.16); b = s.b
    for i, x in enumerate((-9.6, -6.6, -3.6, 5.2)): s.put(BL.shelf, x, -.3, 90, ('food', 'food', 'home', 'home')[i], w=4.2, full=(.5, .3, .45, .35)[i]); s.put(BL.shelf, x + .46, -.3, 270, None, w=4.2, full=.22)
    for i, x in enumerate((-7.5, -4.4, 2.9)): s.put(BL.counter, x, 4.4, 90, 'cash', w=2.2, col='2f6a4a'); b.box((x - .1, 1.0, 5.3), (x + .1, 2.5, 5.4), NP, INK, .01, bottom=True); b.box((x - .22, 2.5, 5.2), (x + .22, 2.9, 5.5), LAMP, '9fe8b0' if i < 2 else 'ff8a6a', .02, bottom=True)
    s.put(BL.coldcase, -1.2, -3.1, 0, 'food'); s.put(BL.coldcase, 1.2, -3.1, 0, 'food'); s.put(BL.coldcase, 9.4, -3.1, 0, 'food'); s.put(BL.coldcase, 11.5, .4, 270, 'food', w=3.4)
    with b.at(9., .06, 3.4):      # пирамида банок, которую кто-то всё-таки сложил
        for k in range(5): [b.cyl((x, k * .24, z), (x, k * .24 + .22, z), .1, seg=7, layer=NP, col=('c8432c', 'e8c04a')[(k + i) % 2]) for i, x in enumerate(np.linspace(-(4 - k) * .11, (4 - k) * .11, 5 - k)) for z in np.linspace(-(4 - k) * .11, (4 - k) * .11, 5 - k)]
    s.solid(8.4, 2.8, 9.6, 4.); s.m['loot'].append([9, 4.7, 'food'])
    for x, z, a in ((-10.6, 5.6, 80), (-1.2, 2.6, 30), (7, 5.8, -50)): s.put(cart, x, z, a)
    s.slot('rack', -9.6, -6.9, 0, 'store'); s.slot('rack', -4.4, -6.9, 0, 'store'); s.slot('rack', -1.4, -6.9, 0, 'store'); s.put(BL.crates, 3., -6.6, 0, 'food'); s.put(BL.boxes, 8, -4.6, 180, 'home'); s.put(BL.desk, 11., -6.8, 0, 'note'); lamps(s, ((-8, 4.6), (0, 4.6), (8, 4.6), (-8, 0), (0, 0), (8, 0), (-6, -5.6), (6, -5.6)), 'eef6ff'); s.clutter(34, 301)
    r = s.r; s.flat(4.6, 14, .7, seed=302); r.box((-12.12, 3.5, 7.42), (12.12, 4.5, 7.66), NP, '2f6a4a', .03, 1.4, bottom=True); r.box((-6.6, 4.5, 7.3), (6.6, 6.3, 7.62), NP, '2f6a4a', .06, 1.4, bottom=True); text(r, 'ПОЛНАЯ ЧАША', 0, 4.95, 7.68, 1.0, LAMP, 'fff0c8', .1); text(b, 'СКИДКИ ДО КОНЦА СВЕТА', 5.8, 3.72, 7.7, .5, 'plain', 'f0ece0', .02); text(b, 'ПРОДУКТЫ 24 ЧАСА', -7, 3.72, 7.7, .5, 'plain', 'f0ece0', .02)
    b.box((-3.8, 2.9, 7.6), (2.6, 3.06, 9.8), NP, 'd8dcd8', .03, 1.4, bottom=True); [b.cyl((x, 0, 9.5), (x, 2.9, 9.5), .08, seg=10, layer=NP, col='2f6a4a') or s.solid(x - .1, 9.4, x + .1, 9.6) for x in (-3.6, 2.4)]
    for k in range(5):
        with b.at(6.4 + k * .28, 0, 8.6 + k * .02, 90 + (12 if k == 4 else 0)): cart(b)
    s.solid(6., 8.2, 8, 9.); [b.tube([(x, 0, z), (x, .9, z), (x + 2.4, .9, z), (x + 2.4, 0, z)], .03, 6, NP, 'c8a23f') for x in (5.8,) for z in (8.15, 9.05)]
    for x in (-10.5, 10.9): BL.wallac(s, x, 3.4, -7.5, 180, b)
    BL.finish(s, True, 4.75); return s

def prison():
    s = Bld('prison', 24, 14, 3.4, 'concrete', 'b8b2a4', 'plaster', '9fb0a4', 'concrete', '9a968c', th=.36, title='Тюрьма', kind='police'); s.fr = '4a5054'; s.dc = '3a4a54'; W = (2.4, 5.4, 8.4, 15.6, 18.6, 21.6)
    s.shell([*row(W, 1., 1.6, 2.6, 'bars'), (12, 2.2, 0, 2.6, 'door')], [(4, 1., 1.6, 2.6, 'bars'), (10, 1.1, 0, 2.2, 'door')], row((2, 5, 8, 11, 14, 17, 20, 22.6), .9, 1.7, 2.5, 'bars'), row((4, 10), 1., 1.6, 2.6, 'bars')); b, r = s.b, s.r
    s.shell(row((*W, 12), 1., 1.2, 2.3, 'bars'), row((4, 10), 1., 1.2, 2.3, 'bars'), row((2, 5, 8, 11, 14, 17, 20, 22.6), .9, 1.3, 2.2, 'bars'), row((4, 10), 1., 1.2, 2.3, 'bars'), 3.4, 3.1, r, False); band(r, 24, 14, 3.28, .24, .1, '8f8a7e')
    s.wall((-12, -2.2), (12, -2.2), [(x, 1.0, 0, 2.1, 'hole') for x in (1.6, 4.9, 8.2, 14.4, 17.7, 21.)], inner=True, th=.18)      # коридор и шесть камер
    for x in (-8.8, -5.5, -2.2, 1.1, 4.4, 7.7): s.wall((x, -6.6), (x, -2.2), [], inner=True, th=.16)
    for i, x in enumerate((-10.4, -7.1, -3.8, 2.4, 5.7, 9.)):      # решётки, нары, параши
        for k in range(6): b.cyl((x - .42 + k * .16, .06, -2.28), (x - .42 + k * .16, 2.1, -2.28), .018, seg=5, layer='rust', col='6a6e70', caps=False) if i in (1, 4) else None
        if i in (1, 4): s.solid(x - .5, -2.36, x + .5, -2.2)
        s.put(BL.bed, x - .75, -5.4, 0, ('home', None, 'note', 'home', None, 'home')[i], w=.8, col='6b7466', metal=True); s.put(BL.toilet, x + .9, -6.1, 0)
        with b.at(x - .75, 1.15, -5.4): b.box((-.42, 0, -.95), (.42, .1, .95), 'fabric', '7a7468', .03, bottom=True); [b.cyl((q, -1.05, z), (q, .1, z), .025, seg=6, layer='rust', col='5a5e60') for q in (-.42, .42) for z in (-.95, .95)]
        for k in range(int(R.uniform(9, 26))): b.box((x + .2 + k * .045 + .06 * (k // 5), 1.35 - .25 * (k // 15), -6.63), (x + .212 + k * .045 + .06 * (k // 5), 1.52 - .25 * (k // 15), -6.625), 'plain', '3a3a34', .001)      # зарубки дней
    s.wall((-3, 6.6), (-3, 1.2), [(3.6, 1, 0, 2.1, 'hole')], inner=True, th=.16); s.wall((3, 1.2), (3, 6.6), [(2, 1, 0, 2.1, 'hole')], inner=True, th=.16); s.wall((-12, 1.2), (-3, 1.2), [(7.6, 1.1, 0, 2.1, 'hole')], inner=True, th=.16); s.wall((3, 1.2), (12, 1.2), [(1.8, 1.1, 0, 2.1, 'hole')], inner=True, th=.16)
    s.put(BL.counter, 1.6, 4.6, 270, 'note', w=2., col='4a5a62'); s.slot('arms', -8.6, 1.7, 0, 'arms'); s.put(BL.locker, -11.3, 4., 90, 'arms', n=5); s.put(BL.locker, -5, 6.2, 180, 'med', n=3); s.put(BL.desk, -7.6, 4.2, 0, 'cash'); s.put(BL.table, 6., 4.6, 0, w=2.4, d=.8); s.put(BL.table, 9.4, 4.6, 0, w=2.4, d=.8); [s.put(BL.benchseat, x, z, a) for x in (6, 9.4) for z, a in ((5.5, 180), (3.7, 0))]; s.put(BL.shelf, 11.5, 3, 270, 'food', w=1.8); s.slot('stove', 11.3, 1.7 + .1, 270, 'food')
    for y, z in ((3.0, -.5),): [b.box((x - .6, y, z - .06), (x + .6, y + .05, z + .06), LAMP, 'e8f0ff', .01, bottom=True) for x in (-9, -4.5, 0, 4.5, 9)]
    s.m['lights'] += [[x, 2.9, -.5] for x in (-9, -4.5, 0, 4.5, 9)]; lamps(s, ((-7.5, 4), (0, 4), (7.5, 4)), 'e8f0ff'); s.clutter(26, 303)
    s.flat(6.5, 7, .9, seed=304); [wire(r, *q, 7.35) for q in ((-12, 7, 12, 7), (12, 7, 12, -7), (12, -7, -12, -7), (-12, -7, -12, 7))]
    for x, z in ((-10.6, 5.6), (10.6, -5.6)):      # караульные вышки
        with r.at(x, 6.5, z):
            r.box((-1.2, 0, -1.2), (1.2, 2.2, 1.2), 'concrete', 'b8b2a4', .05, 1.2); r.box((-1.45, 2.2, -1.45), (1.45, 2.36, 1.45), 'concrete', '8f8a7e', .03, bottom=True); [r.box((i * 1.2 - .07, 2.36, j * 1.2 - .07), (i * 1.2 + .07, 4.1, j * 1.2 + .07), NP, '3a4a54', .01) for i in (-1, 1) for j in (-1, 1)]
            for a in range(4):
                with r.at(0, 0, 0, a * 90): r.box((-1.2, 2.36, 1.16), (1.2, 3.1, 1.24), 'corrug', '6a767c', .01, bottom=True); r.patch((-1.1, 3.1, 1.2), (2.2, 0, 0), (0, .95, 0), WIN, (.8, .5, .9), 9, both=True)
            r.lathe([(1.95, 4.05), (1.9, 4.15), (0, 5.)], 'corrug', '5a4a44', 4, False); r.cyl((0, 3.3, 1.3), (0, 3.42, 1.7), .16, .2, 12, NP, INK); r.cyl((0, 3.42, 1.7), (0, 3.425, 1.72), .18, seg=12, layer=LAMP, col='fff4d8')
    BL.sign(s, 'ИК №9 «ТИХАЯ ГАВАНЬ»', 7.6, 2.75, 7.02, .46, '2c3840', 'e8e4d8', b); r.box((-7, 5.6, 7.0), (7, 6.35, 7.08), NP, 'a02c24', .02, 1.4, bottom=True); text(r, 'НА СВОБОДУ С ЧИСТОЙ СОВЕСТЬЮ', 0, 5.78, 7.1, .5, 'plain', 'f4ecd8', .02)
    for sg in (-1, 1): b.box((sg * 1.5, 0, 7.1), (sg * 1.8, 2.7, 9.2), 'concrete', 'a8a296', .04, 1.2); s.solid(sg * 1.5, 7.1, sg * 1.8, 9.2); wire(b, sg * 1.65, 7.1, sg * 1.65, 9.2, 2.72, .2)
    BL.finish(s, True, 6.65); return s

def motel():
    s = Bld('motel', 25, 8, 3, 'plaster', 'd8b48a', 'plaster', 'd8ccb4', 'planks', 'a07a58', title='Мотель', kind='flats'); s.fr = 'f0e8d4'; s.dc = '2f7a78'; b, r = s.b, s.r; X = (3, 7.8, 12.6, 17.4, 22.2)
    s.shell([*[(x - 1, 1, 0, 2.15, 'door') for x in X], *[(x + .9, 1.5, .8, 2.1, R.choice(['win', 'win', 'broken'])) for x in X]], [(4, 1.3, .9, 2.1, 'win')], row([x + .6 for x in X], .8, 1.4, 2.1), [(4, 1.3, .9, 2.1, 'win')]); s.m['doors'].insert(0, s.m['doors'].pop(2))
    s.shell([*[(x - 1, 1, .02, 2.1, 'dopen') for x in X], *[(x + .9, 1.5, .8, 2.1, 'win') for x in X]], [(4, 1.3, .8, 2.1, 'win')], row([x + .6 for x in X], .8, 1.3, 2.), [(4, 1.3, .8, 2.1, 'win')], 3.15, 2.8, r, False)
    for x in (-7.1, -2.3, 2.5, 7.3): s.wall((x, -3.76), (x, 3.76), [], inner=True, th=.14)
    for i, x in enumerate(X):      # номера: кровать, тумба, телевизор, санузел за перегородкой
        c = x - 12.5; s.wall((c - 2.2 + (.1 if i == 0 else 0), -1.6), (c + 2.3, -1.6), [(3.4, .9, 0, 2.1, 'hole')], inner=True, th=.12); s.put(BL.toilet, c - 1.4, -3.2, 0); b.box((c + .9, .06, -3.7), (c + 2.1, .55, -2.9), NP, 'e8ecea', .06); s.solid(c + .9, -3.7, c + 2.1, -2.9)
        if i == 2: s.put(BL.counter, c + .6, 1.4, 0, 'cash', w=2.4, col='2f7a78'); s.put(BL.shelf, c + .2, -1.2, 0, 'note', w=1.8, full=.3); s.put(BL.sofa, c - 1.75, 1., 90, col='2f7a78'); continue
        s.slot('bed', c + 1.5, -.3, 0, 'home'); s.put(BL.wardrobe, c + 2., 2.9, 270, ('home', 'tools', None, 'home', 'med')[i]) if i != 3 else s.put(BL.desk, c + 1.7, 2.6, 270, 'note'); s.put(BL.table, c - .3, -1.1, 0, w=.7, d=.5, h=.6); b.box((c - .58, .72, -1.3), (c - .02, 1.14, -.94), NP, '2a2c30', .04, bottom=True); b.patch((c - .53, .77, -.935), (.42, 0, 0), (0, .32, 0), WIN, (.7, .4, .8), 9)
        BL.rug(s, c + .1, .9, 1.8, 1.3, ('7a3a30', '3a5a6a', '', '6a5a3a', '4a6a4a')[i])
    lamps(s, [(x - 12.5, 1.2) for x in X], 'ffd09a'); s.clutter(16, 305); s.flat(5.95, 7, .45, seed=306); band(r, 25, 8, 3.0, .15, .06, 'f0e8d4')
    r.box((-12.6, 3.0, 4.), (12.6, 3.15, 5.7), 'concrete', 'c8beaa', .02, 1.4, bottom=True); rail(r, -12.5, 5.62, 9.6, 5.62, 3.15, col='2f7a78', st=.3); rail(r, -12.5, 4.1, -12.5, 5.6, 3.15, col='2f7a78', st=.3); r.box((-12.6, 5.85, 4.), (12.6, 6., 5.8), 'concrete', 'c8beaa', .02, 1.4, bottom=True)
    for x in (-12.4, -7.1, -2.3, 2.5, 7.3, 12.4): b.box((x - .09, 0, 5.5), (x + .09, 3.0, 5.68), 'planks', 'f0e8d4', .015); r.box((x - .07, 3.15, 5.52), (x + .07, 5.86, 5.66), 'planks', 'f0e8d4', .012); s.solid(x - .1, 5.48, x + .1, 5.7)
    for i in range(12): b.box((9.8 + i * .22, .02 + i * .26, 4.55), (10.06 + i * .22, .08 + i * .26, 5.45), 'concrete', 'b0a898', .01, bottom=True)
    s.solid(10.2, 4.5, 12.5, 5.5); b.tube([(9.8, .95, 5.5), (12.4, 4.1, 5.5)], .035, 6, NP, '2f7a78'); [text(b, str(i + 1), x - 13.5, 2.22, 4.05, .3, NP, GOLD, .03) for i, x in enumerate(X) if i != 2]; BL.sign(s, 'ПОРТЬЕ', 1.8, 2.5, 4.05, .3, '1f5250', GOLD, b, x=-.6)
    with r.at(-10.2, 0, 7.4):      # неоновый столб со стрелкой
        [r.cyl((x, 0, 0), (x, 8.6, 0), .09, seg=8, layer=NP, col='4a4e52') for x in (-.9, .9)]; r.box((-1.9, 5.2, -.2), (1.9, 6.7, .2), NP, '7a2430', .08, 1.2, bottom=True); r.box((-1.5, 4.3, -.14), (1.5, 5.05, .14), NP, 'f0e8d4', .04, bottom=True)
        for sg in (1, -1):
            with r.at(0, 0, 0, 0 if sg > 0 else 180):
                text(r, 'МОТЕЛЬ', 0, 5.62, .24, .86, LAMP, 'ff9ab0', .06); text(r, 'МЕСТА ЕСТЬ', 0, 4.72, .16, .32, 'plain', '3a2420', .02); text(r, 'ГОСТЕЙ НЕТ', 0, 4.4, .16, .26, 'plain', 'a02c24', .02)
                P = [(-1.9, 7.1), (.9, 7.1), (.9, 6.85), (1.9, 7.4), (.9, 7.95), (.9, 7.7), (-1.9, 7.7), (-1.9, 7.1)]; r.tube([(x * sg if 0 else x, y, .05) for x, y in P], .045, 6, LAMP, 'ffd070')
    [s.solid(-10.2 + x - .1, 7.3, -10.2 + x + .1, 7.5) for x in (-.9, .9)]; BL.downpipe(s, 12.6, 4.1, 5.9, r); BL.finish(s, True, 6.05); return s

def carserv():
    s = Bld('carserv', 17, 10, 4.3, 'corrug', 'c8a23f', 'corrug', 'c8ccca', 'concrete', 'a4a098', title='Шиномонтаж', kind='garage'); s.fr = '2b2f33'; s.dc = '2b2f33'; b, r = s.b, s.r
    s.shell([(2.8, 3.8, 0, 3.4, 'gate'), (7.4, 3.8, 0, 3.4, 'gate'), (12, 3.8, 0, 3.4, 'gate'), (15.6, 1.1, 0, 2.2, 'door')], [(3, 2, 1., 2.6, 'shop'), (7.6, 1.4, 1.6, 2.6, 'win')], row((3, 8.5, 14), 2, 2.2, 3.2), [(5, 2.6, 2., 3.1, 'broken')])
    s.wall((5.6, 4.76), (5.6, .2), [(3.2, 1.1, 0, 2.1, 'hole')], inner=True, th=.14); s.wall((5.6, .2), (8.5, .2), [], inner=True, th=.14); s.put(BL.lift, -5.7, .3, 0); s.put(BL.lift, 3.5, .3, 0); s.put(BL.counter, 7.4, 1.4, 0, 'cash', w=1.8, col='c8a23f'); s.put(BL.benchseat, 7.9, 3.6, 270)
    for z in (-2., 2.6): b.box((-1.95, .061, z - .02), (-.25, .068, z + .02), NP, 'e8c04a', .001)      # смотровая яма
    b.patch((-1.9, .064, 2.5), (1.6, 0, 0), (0, 0, -4.4), 'plain', '14120f', 9); [b.box((x - .05, .06, -2.), (x + .05, .1, 2.6), NP, 'e8c04a', .01, bottom=True) for x in (-1.95, -.25)]
    s.slot('bench', -6.6, -4.4, 0, 'tools'); s.slot('bench', -3.6, -4.4, 0, 'tools'); s.put(BL.shelf, -.8, -4.6, 0, 'tools', w=2.2, h=2.1); s.put(BL.shelf, 1.8, -4.6, 0, 'store', w=2.2, h=2.1); s.put(BL.shelf, 8.1, -2.4, 270, 'tools', w=2.6, h=2.1); [s.put(BL.tires, x, z) for x, z in ((4.4, -4.3), (5.3, -4.3), (6.2, -4.3), (-7.9, 2.9))]; BL.barrel_(b, 7.9, .06, -4.4, '3f6b8a'); s.solid(7.6, -4.7, 8.3, -4.1)
    lamps(s, ((-5.7, 1), (-1.1, 1), (3.5, 1), (7.2, 2.6), (3.5, -3)), 'f0f4ff'); s.clutter(10, 307); s.flat(4.3, 6, .5, seed=308); r.box((-8.6, 3.55, 4.98), (8.6, 4.75, 5.2), NP, '2b2f33', .04, 1.4, bottom=True); text(r, 'ШИНОМОНТАЖ', -2.6, 3.86, 5.24, .86, LAMP, 'ffd070', .08); text(r, '24 ЧАСА', 5.7, 3.92, 5.24, .6, LAMP, 'ff7a5a', .06)
    with b.at(10.1, 0, 3.4):      # человек из покрышек
        T = lambda y, x, r0, w, a=0: [b.cyl((x - w * sin(a), y - w * cos(a), 0), (x + w * sin(a), y + w * cos(a), 0), r0, seg=16, layer='tar', col='4a4a4c') or b.cyl((x - w * sin(a) * 1.01, y - w * cos(a) * 1.01, 0), (x + w * sin(a) * 1.01, y + w * cos(a) * 1.01, 0), r0 * .55, seg=12, col='141414')]
        [T(.14 + k * .27, 0, .42 - .012 * k, .125) for k in range(5)]; [T(1.52 + k * .2, 0, .27, .09) for k in range(2)]; b.box((-.13, 1.6, .24), (-.05, 1.7, .29), 'plain', 'f4f0e4', .01, bottom=True); b.box((.05, 1.6, .24), (.13, 1.7, .29), 'plain', 'f4f0e4', .01, bottom=True); b.box((-.12, 1.46, .24), (.12, 1.5, .28), 'plain', 'c8432c', .01, bottom=True)
        for sg in (-1, 1): [T(1.2 + k * .1 * (1.6 if sg > 0 else -1.2), sg * (.52 + k * .19), .16, .08, pi / 2) for k in range(3)]
        b.box((-.55, .1, .5), (.55, .7, .54), 'planks', 'e8dcc0', .01, bottom=True); text(b, 'КОЛЁСА ЕСТЬ', 0, .46, .55, .14, 'plain', INK, .005); text(b, 'СОВЕСТИ НЕТ', 0, .22, .55, .14, 'plain', 'a02c24', .005)
    s.solid(9.6, 2.9, 10.6, 4.); [b.cyl((8.9 + i * .0, .13 + i * .25, -1), (8.9, .37 + i * .25, -1), .42, seg=16, layer='tar', col='4a4a4c') for i in range(5)]; s.solid(8.5, -1.4, 9.3, -.6)
    BL.downpipe(s, -8.6, 5.08, 4.2); BL.finish(s, True, 4.4); return s

def tvcen():
    s = Bld('tvcen', 14, 10, 3.5, 'plaster', 'c4ccd0', 'plaster', 'ccd2d4', 'tiles', 'b8c0c4', title='Телецентр', kind='lab'); s.fr = '2f3a44'; s.dc = '2f4a6a'; b, r = s.b, s.r; W = (2, 4.6, 9.4, 12)
    s.shell([(2.8, 3.6, .5, 2.6, 'shop'), (7, 1.8, 0, 2.5, 'door'), (11.2, 3.6, .5, 2.6, 'shop')], row((2.6, 7), 1.4, .9, 2.3), [(3, 1.2, 1.4, 2.4, 'bars'), (11, 1.1, 0, 2.1, 'door')], row((3, 7.4), 1.4, .9, 2.3))
    s.shell(row((*W, 7), 1.7, .7, 2.3), row((2.6, 7), 1.7, .7, 2.3), row((*W, 7), 1.7, .7, 2.3), row((3, 7.4), 1.7, .7, 2.3), 3.5, 3.1, r, False); r.box((-7.1, 3.36, -5.1), (7.1, 3.66, 5.1), NP, '2f4a6a', .03, 2, bottom=True)
    s.wall((-7, .8), (7, .8), [(3, 1.2, 0, 2.2, 'hole'), (11.4, 1.1, 0, 2.1, 'hole')], inner=True, th=.14); s.wall((2.4, .8), (2.4, -4.76), [(3.8, 1, 0, 2.1, 'hole')], inner=True, th=.14)
    s.put(BL.counter, 0, 2.2, 0, 'cash', w=2.4, col='2f4a6a'); s.put(BL.sofa, -5.6, 2.6, 90, col='3a5a7a'); s.put(BL.sofa, 5.9, 2.8, 270, col='3a5a7a')
    b.box((-6.6, .06, -4.7), (.6, .2, -2.6), 'planks', '4a5a7a', .02, 1.2); b.patch((-6.5, .2, -4.7), (7, 0, 0), (0, 2.7, 0), 'fabric', '2c4a86', 1.2); text(b, 'НОВОСТИ', -3, 1.95, -4.66, .7, LAMP, 'e8f0ff', .03)      # студия
    s.put(BL.desk, -3, -3.4, 0, 'note')
    for x, z, a in ((-5, -.7, 160), (-1.2, -.6, 200)):
        with b.at(x, .06, z, a):      # камера на треноге
            [b.cyl((0, 1.15, 0), (.42 * cos(k * 2.1), 0, .42 * sin(k * 2.1)), .022, seg=5, layer=NP, col=INK) for k in range(3)]; b.box((-.14, 1.15, -.3), (.14, 1.45, .26), NP, '3a3e44', .03, bottom=True); b.cyl((0, 1.3, .26), (0, 1.3, .5), .08, .1, 10, NP, INK); b.box((-.2, 1.42, -.42), (.06, 1.62, -.2), NP, INK, .02, bottom=True)
        s.solid(x - .3, z - .3, x + .3, z + .3)
    for x in (-6.2, .2):
        b.cyl((x, .06, -1.8), (x, 2.4, -1.8), .025, seg=6, layer=NP, col=INK)
        with b.at(x, 2.35, -1.8, 180 - x * 6, 1, 25): b.box((-.3, -.2, 0), (.3, .2, .1), NP, INK, .02, bottom=True); b.patch((-.27, -.17, .11), (.54, 0, 0), (0, .34, 0), LAMP, 'fff6e0', 9)
    s.slot('radio', 6.4, -3.4, 270, 'tools'); s.slot('lab', 4.4, -4.5, 0, 'tools'); s.put(BL.locker, 3, -1.8, 90, 'tools', n=4, col='4a6a8a'); s.put(BL.shelf, 5.8, .2, 180, 'store', w=1.6)
    lamps(s, ((-4, 3), (4, 3), (-3, -1), (4.8, -2)), 'e8f2ff'); s.clutter(12, 309); s.flat(6.6, 5, .5, seed=310); mast(r, 3.4, -1.4, 6.7, 33.1, 3., .7); r.cyl((3.4, 33.1, -1.4), (3.4, 38, -1.4), .07, .03, 6, NP, 'c8ccce'); [r.cyl((3.4, y, -1.4), (3.4, y + .22, -1.4), .13, seg=8, layer=RED, col='ff4a30') for y in (20, 38)]
    dish(r, 2.1, 17, -.4, 30, .9); dish(r, 4.6, 21.5, -.9, 80, .75); dish(r, -4.4, 7.3, 1.8, 20, 1.6); r.cyl((-4.4, 6.7, 1.8), (-4.4, 7.4, 1.8), .12, seg=8, layer=NP, col=INK); dish(r, -1.8, 7.2, -2.6, -30, 1.1); r.cyl((-1.8, 6.7, -2.6), (-1.8, 7.3, -2.6), .1, seg=8, layer=NP, col=INK)
    r.box((-4, 5.35, 5.02), (4, 6.45, 5.3), NP, '2f4a6a', .04, 1.4, bottom=True); text(r, 'СЕВЕРСК-ТВ', 0, 5.6, 5.34, .72, LAMP, 'cfe6ff', .07); BL.downpipe(s, -6.9, 5.08, 6.4, r); BL.wallac(s, 6., 4.3, 5., 0, r); BL.finish(s, True, 6.75); return s

def farmst():
    s = Bld('farmst', 12, 9, 2.9, 'siding', 'd8d2c0', title='Фермерский дом', kind='farm'); s.fr = 'f4f0e6'; s.dc = '8a2f24'; b, r = s.b, s.r
    s.shell([(2.4, 1.4, .8, 2.1, 'win'), (5, 1.4, .8, 2.1, 'broken'), (7.6, 1.1, 0, 2.1, 'door'), (10.2, 1.4, .8, 2.1, 'win')], row((2.6, 6.4), 1.3, .8, 2.1), [(2.4, 1, 0, 2.1, 'door'), (6, 1.3, .9, 2.1, 'win'), (9.6, 1.3, .9, 2.1, 'win')], row((2.6, 6.4), 1.3, .8, 2.1))
    s.wall((-6, -.6), (6, -.6), [(3, 1, 0, 2.05, 'hole'), (9, 1, 0, 2.05, 'hole')], inner=True, th=.14); s.wall((0, -4.26), (0, -.7), [], inner=True, th=.14); s.put(BL.sofa, -4.8, 2.4, 90, col='6a7a4a'); s.put(BL.table, -2.4, 2.2, 0, w=1.8, d=.9); [s.put(BL.chair, -2.4, z, a) for z, a in ((1.4, 0), (3., 180))]; s.put(BL.furnace, 4.9, .2, 0); s.put(BL.wardrobe, .4, 3.9, 180, 'home')
    s.put(BL.kitchen, -4.6, -3.9, 0, 'food', w=2.); s.slot('stove', -2.9, -3.8, 0, 'food'); s.put(BL.fridge, -1., -3.8, 0, 'food'); s.slot('bed', 4.8, -3.1, 0, 'home'); s.slot('bed', 1.2, -3.1, 0, 'home'); s.put(BL.crates, 5.2, 3.6, 180, 'tools'); s.put(BL.desk, -5., .3 + .0, 90, 'note') if 0 else None; s.m['loot'].append([-2.4, 3.5, 'note']); BL.rug(s, -3.4, 2.2, 3.4, 2.2, '7a4a3a')
    for i in range(7): b.cyl((-5.6 + i * .16, 1.9, -.75), (-5.6 + i * .16, 1.55 - .06 * (i % 3), -.75), .035, .05, 6, 'fabric', ('c8a86a', 'a84a34', '7a8a4a')[i % 3])      # лук, перец и травы сушатся
    lamps(s, ((-3, 1.6), (3, 1.6), (-3, -2.6), (3, -2.6))); s.clutter(9, 311); s.gable(2.6, 'corrug', '9a4434', .5, chimney=3.4); porch(s, -5.8, 5.8, 2.1, 2.5, 'b09a7a', 'f4f0e6', '9a4434'); rail(b, -5.7, 6.5, .8, 6.5, .18, .8, 'f4f0e6'); rail(b, 2.6, 6.5, 5.7, 6.5, .18, .8, 'f4f0e6'); s.solid(-5.8, 6.4, .8, 6.6); s.solid(2.6, 6.4, 5.8, 6.6)
    with b.at(-4.2, .18, 5.4, 20):      # кресло-качалка
        b.box((-.26, .4, -.26), (.26, .45, .26), 'planks', '8a5a38', .01, bottom=True); [b.box((x - .02, .45, -.3), (x + .02, 1.1, -.25), 'planks', '8a5a38', .005) for x in (-.22, -.11, 0, .11, .22)]
        for x in (-.26, .26): b.tube([(x, .1, -.5), (x, .03, -.2), (x, .03, .2), (x, .1, .5)], .025, 5, 'planks', '6a4428'); b.cyl((x, .05, .2), (x, .65, .22), .022, seg=5, layer='planks', col='6a4428'); b.cyl((x, .05, -.2), (x, .42, -.22), .022, seg=5, layer='planks', col='6a4428'); b.box((x - .03, .65, -.26), (x + .03, .69, .28), 'planks', '8a5a38', .008, bottom=True)
    r.cyl((-3.4, 5.4, 0), (-3.4, 6.6, 0), .025, seg=6, layer='rust', col='4a4c4e'); r.box((-4., 6.3, -.02), (-2.8, 6.36, .02), 'rust', '4a4c4e', .004, bottom=True); r.box((-3.65, 6.58, -.015), (-3.2, 6.8, .015), 'rust', '3a3c3e', .03, bottom=True); r.box((-3.3, 6.75, -.015), (-3.1, 6.98, .015), 'rust', '3a3c3e', .03, bottom=True); r.box((-3.85, 6.7, -.015), (-3.6, 7.0, .015), 'rust', '3a3c3e', .04, bottom=True)      # флюгер-петух
    with b.at(7.7, 0, -1.6): b.lathe([(0, 0), (1.35, 0), (1.35, 5.4)], 'corrug', 'c4c8c8', 20); b.lathe([(1.42, 5.35), (1.36, 5.5), (.5, 6.5), (.2, 6.6), (0, 6.6)], 'corrug', '9a4434', 20); [b.lathe([(1.37, y), (1.4, y + .04), (1.37, y + .08)], 'rust', '9a9ea0', 20) for y in (1, 2, 3, 4, 5)]; [b.box((-.2, .3 + k * .32, 1.36), (.2, .34 + k * .32, 1.5), 'rust', '7a7e80', .005, bottom=True) for k in range(16)]
    s.solid(6.4, -2.9, 9., -.3); BL.barrel_(b, -6.6, 0, 3.4, '3f6b8a'); s.solid(-6.95, 3.05, -6.25, 3.75); BL.downpipe(s, -6.08, 4.6, 2.8); BL.ivy(b, 6.02, .1, 2.6, 2.4, 2.4, 90, 20, 312); BL.finish(s, False); return s

def carved(b, x, y0, y1, w, z, col, trim='f4f0e6'):      # резной наличник со ставнями
    for q in (-1, 1): b.box((x + q * (w / 2 + .07) - .07, y0 - .08, z), (x + q * (w / 2 + .07) + .07, y1 + .08, z + .05), 'planks', trim, .01, bottom=True); b.box((x + q * (w / 2 + .36) - .21, y0, z), (x + q * (w / 2 + .36) + .21, y1, z + .045), 'planks', col, .01, bottom=True); [b.box((x + q * (w / 2 + .36) - .14, yy, z + .04), (x + q * (w / 2 + .36) + .14, yy + .36, z + .06), 'planks', trim, .02, bottom=True) for yy in (y0 + .1, y1 - .46)]
    b.box((x - w / 2 - .2, y0 - .16, z), (x + w / 2 + .2, y0 - .04, z + .12), 'planks', trim, .015, bottom=True); n = 7
    for i in range(n): X = x - w / 2 - .1 + (w + .2) * (i + .5) / n; k = 1 - abs(i - 3) / 3.6; b.box((X - (w + .2) / n / 2, y1 + .06, z), (X + (w + .2) / n / 2, y1 + .16 + .26 * k, z + .06), 'planks', trim, .02, bottom=True)
    b.cyl((x, y1 + .24, z + .05), (x, y1 + .24, z + .08), .08, seg=10, layer='planks', col=col); b.box((x - w / 2 - .22, y1 + .03, z), (x + w / 2 + .22, y1 + .09, z + .14), 'planks', trim, .01, bottom=True)
def izba():
    s = Bld('izba', 8, 7, 2.7, 'planks', '9a7a58', 'planks', 'b89a74', 'planks', 'b08a60', title='Изба', kind='home'); s.fr = 'f4f0e6'; s.dc = '3a6a8a'; b, r = s.b, s.r; F = (1.6, 4, 6.4)
    s.shell(row(F, .85, .9, 2., 'win'), [(2., .85, .9, 2., 'win'), (5.2, 1., 0, 2.05, 'door')], [(4, .8, 1.1, 1.9, 'broken')], [(3.5, .85, .9, 2., 'win')])
    for i, y in enumerate(np.arange(.16, 2.7, .27)):      # сруб: брёвна и выпуски
        for z in (3.5, -3.5):
            if .75 < y < 2.05 and z > 0: E = [(-4.3, -2.95), (-1.8, -.6), (.6, 1.8), (2.95, 4.3)]
            elif 1. < y < 1.95 and z < 0: E = [(-4.3, -.5), (.5, 4.3)]
            else: E = [(-4.3, 4.3)]
            [b.cyl((x0, y, z), (x1, y, z), .145, seg=9, layer='bark', col=('b8946a', 'a88660')[i % 2]) for x0, x1 in E]
        for x in (-4, 4): [b.cyl((x, y + .1, z0), (x, y + .1, z1), .145, seg=9, layer='bark', col=('a88660', 'b8946a')[i % 2]) for z0, z1 in ([(-3.8, -.5), (.5, 3.8)] if x < 0 and .75 < y < 1.9 else [(-3.8, -2.25), (-1.15, 1.05), (1.95, 3.8)] if x > 0 and .75 < y < 1.9 else [(-3.8, -2.25), (-1.15, 3.8)] if x > 0 and y < 2 else [(-3.8, 3.8)])]
    [carved(b, x - 4, .9, 2., .85, 3.62, '3a6a8a') for x in F]
    with b.at(4.13, 0, 0, 90): carved(b, -1.5, .9, 2., .85, 0, '3a6a8a')
    s.wall((-.6, -3.26), (-.6, -.2), [], inner=True, th=.14)
    with b.at(-2.6, .06, -2.2):      # русская печь
        b.box((-1.1, 0, -1.), (1.1, 1.35, 1.), 'plaster', 'f0ece0', .05, .8); b.box((-1.1, 1.35, -1.), (.1, 1.9, 1.), 'plaster', 'f0ece0', .05, .8, bottom=True); b.box((.3, 1.35, -.6), (.9, 2.62, .4), 'plaster', 'f0ece0', .04, .8, bottom=True); b.box((.35, .55, .98), (.95, 1.1, 1.03), 'plain', '14100d', .03, bottom=True); b.box((.42, .58, 1.), (.88, .68, 1.05), LAMP, 'ff8a3a', .01, bottom=True); b.box((-.95, 1.9, -.9), (0, 2., .9), 'fabric', '8a3a30', .04, bottom=True); [b.box((-1.02 + i * .3, .3, 1.), (-.84 + i * .3, .48, 1.03), 'tiles', '4a7aa0', .01, bottom=True) for i in range(4)]
    s.solid(-3.75, -3.26, -1.45, -1.15); s.m['loot'].append([-2.2, -.7, 'food']); s.slot('bed', 3.1, -2.2, 0, 'home'); s.put(BL.wardrobe, .2, -3., 0, 'home'); s.put(BL.table, -1.6, 2., 0, w=1.5, d=.85); [s.put(BL.chair, x, z, a) for x, z, a in ((-1.6, 1.2, 0), (-2.8, 2., 90))]; s.put(BL.crates, 3.2, 2.8, 180, 'tools'); BL.rug(s, .8, .4, 2.6, 1.6, 'a03a30')
    b.box((-3.72, 1.95, 2.6), (-3.2, 2., 3.2), 'planks', '7a5a3a', .01, bottom=True); b.box((-3.6, 2., 2.75), (-3.55, 2.4, 3.05), 'planks', 'c8a24a', .01, bottom=True); s.m['loot'].append([-2.9, 2.7, 'note'])      # красный угол
    with b.at(-1.9, .82, 2.): b.lathe([(0, 0), (.1, 0), (.07, .05), (.15, .2), (.16, .32), (.1, .4), (.05, .46), (0, .46)], NP, 'd8a84a', 12)      # самовар
    lamps(s, ((-1.4, 1.6), (2.2, -.8))); s.clutter(5, 313); s.gable(2.4, 'shingle', '7a3f34', .55, axis='z', chimney=None); r.box((-2.5, 3.9, -2.4), (-1.9, 5.5, -1.8), 'brick', 'd8c8bc', .02); r.box((-2.58, 5.5, -2.48), (-1.82, 5.62, -1.72), 'concrete', '8a867d', .02, bottom=True)
    for sg in (1, -1):      # конёк, причелины с резьбой
        z = 4.1 * sg; r.tube([(0, 4.95, z), (0, 5.35, z + .12 * sg), (0, 5.62, z + .1 * sg)], .09, 7, 'planks', 'f4f0e6'); r.box((-.07, 5.5, z), (.07, 5.72, z + .42 * sg), 'planks', 'f4f0e6', .04, bottom=True); [r.box((-.05 + q * .05, 5.7, z + .02 * sg), (-.01 + q * .05, 5.84, z + .1 * sg), 'planks', 'f4f0e6', .01, bottom=True) for q in (0, 1)]
        for q in (-1, 1): [r.cyl((q * (.35 + k * .4), 5.0 - k * .232 - .3, z - .02 * sg), (q * (.35 + k * .4), 5.0 - k * .232 - .3, z + .02 * sg), .11, seg=8, layer='planks', col='f4f0e6') for k in range(11)]
        r.box((-.42, 3.35, 3.54 * sg), (.42, 4.15, 3.62 * sg), 'planks', 'f4f0e6', .02, bottom=True); r.patch((-.3 * sg, 3.45, 3.63 * sg), (.6 * sg, 0, 0), (0, .58, 0), WIN, (.8, .5, .7), 9)
    with b.at(4.1, 0, -1.7, 90): b.box((-1., 0, 0), (1., .2, 1.4), 'planks', 'a08868', .02); b.box((-.8, 0, 1.4), (.8, .1, 1.75), 'planks', 'a08868', .02); [b.box((x - .06, .2, 1.25), (x + .06, 2.3, 1.37), 'planks', 'f4f0e6', .015) for x in (-.9, .9)]; b.patch((-1.2, 2.15, 1.6), (2.4, 0, 0), (0, .55, -1.55), 'shingle', '7a3f34', 1, both=True); b.box((-.95, 2.2, 1.24), (.95, 2.34, 1.38), 'planks', 'f4f0e6', .02, bottom=True)
    b.box((-3.6, .4, 3.75), (-1., .46, 4.15), 'planks', '8a6a48', .015, bottom=True); [b.cyl((x, 0, 3.95), (x, .4, 3.95), .09, seg=8, layer='bark', col='a88660') for x in (-3.3, -1.3)]; s.solid(-3.6, 3.7, -1, 4.2)
    BL.finish(s, False); return s

def mansard():
    s = Bld('mansard', 9.5, 8.5, 2.9, 'siding', 'e0c078', title='Дом с мансардой', kind='home'); s.fr = 'f8f4ea'; s.dc = '5a3a28'; b, r = s.b, s.r
    s.shell([(2.2, 1.7, .7, 2.2, 'win'), (5.2, 1.1, 0, 2.15, 'door'), (7.8, 1.5, .7, 2.2, 'win')], row((2.4, 6), 1.3, .8, 2.1), [(2.6, 1.3, .9, 2.1, 'win'), (7, 1.3, .9, 2.1, 'broken')], row((2.4, 6), 1.3, .8, 2.1))
    s.wall((-4.75, -.5), (4.75, -.5), [(2.6, 1, 0, 2.05, 'hole'), (7.2, 1, 0, 2.05, 'hole')], inner=True, th=.14); s.wall((.2, -4.), (.2, -.6), [], inner=True, th=.14); s.put(BL.sofa, -3.8, 1.6, 90, col='4a6a7a'); s.put(BL.table, -2., 1.8, 0, w=1., d=.6, h=.45); s.put(BL.wardrobe, 4.3, 1., 270, 'home'); s.put(BL.shelf, 4.35, 2.8, 270, 'home', w=1.4, full=.5); s.put(BL.desk, -3.4, 3.7, 180, 'note') if 0 else None
    s.put(BL.kitchen, -3.4, -3.8, 0, 'food'); s.slot('stove', -1.7, -3.7, 0, 'food'); s.put(BL.fridge, -.5, -3.7, 0, 'food'); s.slot('bed', 3.6, -2.9, 0, 'home'); s.slot('bed', 1.2, -2.9, 0); s.put(BL.boxes, -4., -1.4, 90, 'tools'); s.m['loot'].append([-2, 2.6, 'note']); BL.rug(s, -2.2, 1.8, 2.6, 2, '4a5a4a'); lamps(s, ((-2.2, 1.6), (2.4, 1.6), (-2.2, -2.2), (2.6, -2.2))); s.clutter(7, 314)
    y0, w, d, G = 2.9, 4.75, 4.25, '3f6a52'; A, Bq, Cq = (d + .45, y0 - .12), (d - .75, y0 + 2.45), (0, y0 + 3.55)      # мансардная крыша: крутой низ, пологий верх
    for sg in (1, -1):
        with r.at(0, 0, 0, 0 if sg > 0 else 180):
            r.patch((-w - .35, A[1], A[0]), (2 * w + .7, 0, 0), (0, Bq[1] - A[1], Bq[0] - A[0]), 'shingle', G, .8); r.patch((-w - .35, Bq[1], Bq[0]), (2 * w + .7, 0, 0), (0, Cq[1] - Bq[1], -Bq[0]), 'shingle', G, .8); r.box((-w - .38, A[1] - .14, A[0] - .06), (w + .38, A[1] + .02, A[0] + .04), NP, 'f8f4ea', .02, bottom=True); r.box((-w - .37, Bq[1] - .07, Bq[0] - .06), (w + .37, Bq[1] + .06, Bq[0] + .07), NP, 'f8f4ea', .02, bottom=True); s.gutter(r, w + .35, A[1], A[0])
            for x in (-2.3, 2.3):      # слуховые окна
                z = d - .1; r.box((x - .8, y0 + .3, z - 1.2), (x + .8, y0 + 1.9, z + .12), 'siding', 'e0c078', .02, .9); r.patch((x - .55, y0 + .6, z + .135), (1.1, 0, 0), (0, 1.05, 0), WIN, (R.random(), .5, .7), 9); [r.box((x + q - .04, y0 + .52, z + .12), (x + q + .04, y0 + 1.73, z + .18), NP, 'f8f4ea', .01, bottom=True) for q in (-.57, 0, .57)]; [r.box((x - .62, y, z + .12), (x + .62, y + .08, z + .18), NP, 'f8f4ea', .01, bottom=True) for y in (y0 + .52, y0 + 1.65)]
                for q in (-1, 1): r.patch((x, y0 + 2.35, z + .3) if q > 0 else (x - 1.05, y0 + 1.8, z + .3), (1.05, -.55 * q, 0), (0, 0, -1.5), 'shingle', G, 1, both=True)
                tri = [(x - .8, y0 + 1.9, z + .12), (x + .8, y0 + 1.9, z + .12), (x, y0 + 2.32, z + .12)]; r.add(tri, [(0, 0, 1)] * 3, [(0, 0), (1, 0), (.5, .4)], [(0, 1, 2)], 'siding', 'e0c078')
    for sg in (1, -1):
        X = w * sg; P = [(X, y0, d), (X, y0 + 2.4, d - .75), (X, y0 + 3.5, 0), (X, y0 + 2.4, -d + .75), (X, y0, -d)]; r.add(P, [(sg, 0, 0)] * 5, [(p[2] / 1.7, p[1] / 1.7) for p in P], [(0, 4, 3, 2, 1)] if sg > 0 else [(0, 1, 2, 3, 4)], 'siding', 'e0c078')
        with r.at(X, 0, 0, 90 * sg): r.patch((-.65, y0 + .7, .03), (1.3, 0, 0), (0, 1.2, 0), WIN, (R.random(), .5, .7), 9); [r.box((q - .05, y0 + .6, .02), (q + .05, y0 + 2., .08), NP, 'f8f4ea', .01, bottom=True) for q in (-.68, 0, .68)]; [r.box((-.75, y, .02), (.75, y + .1, .1), NP, 'f8f4ea', .01, bottom=True) for y in (y0 + .56, y0 + 1.93)]
    r.box((1.6, y0 + 2.6, -1.4), (2.3, y0 + 4.3, -.7), 'brick', 'c89a86', .02); r.box((1.52, y0 + 4.3, -1.48), (2.38, y0 + 4.42, -.62), 'concrete', '8a867d', .02, bottom=True); porch(s, -1., 2.1, 1.5, 2.45, 'a88f70', 'f8f4ea', G); BL.downpipe(s, 4.85, 4.4, 2.8); BL.ivy(b, -4.77, .1, .5, 3., 2.6, 270, 22, 315); BL.finish(s, False); return s

def bank():
    s = Bld('bank', 13, 10, 4.2, 'plaster', 'd8d0bc', 'plaster', 'd0c8b4', 'tiles', 'c8b89a', title='Банк', kind='shop'); s.fr = '3a3428'; s.dc = '5a3a24'; b, r = s.b, s.r
    s.shell([(2.4, 1.5, .9, 3.1, 'bars'), (6.5, 1.8, 0, 2.8, 'door'), (10.6, 1.5, .9, 3.1, 'bars')], row((2.8, 7), 1.3, .9, 3., 'bars'), [(2.6, 1.1, 0, 2.1, 'door'), (9.6, 1.1, 2.2, 3.1, 'bars')], row((3, 7.2), 1.3, .9, 3., 'bars')); quoins(b, 13, 10, .24, 4.)
    s.wall((-6.5, -1.2), (6.5, -1.2), [(2, 1.1, 0, 2.1, 'hole'), (9.6, 1.5, 0, 2.2, 'hole')], inner=True, th=.2); s.wall((.9, -4.76), (.9, -1.3), [], inner=True, th=.2)
    for x in (-3.8, -1.2, 1.4): s.put(BL.counter, x, .9, 0, 'cash', w=2.4, col='7a5230'); b.patch((x - 1.2, 1.05, .9), (2.4, 0, 0), (0, .95, 0), GLASS, '9fb8b8', 9, both=True); [b.box((x + q - .03, 1., .86), (x + q + .03, 2.05, .94), NP, 'c8a24a', .01, bottom=True) for q in (-1.2, 0, 1.2)]; b.box((x - 1.23, 2., .85), (x + 1.23, 2.1, .95), NP, 'c8a24a', .01, bottom=True)
    with b.at(3.1, .06, -1.42):      # дверь хранилища: распахнута, как и надежды вкладчиков
        with b.at(.9, 0, 0, 62): b.cyl((-.85, 1.12, -.14), (-.85, 1.12, .14), 1.02, seg=26, layer='rust', col='b8bcc0'); b.cyl((-.85, 1.12, .14), (-.85, 1.12, .2), .3, seg=16, layer=NP, col='c8a24a'); [b.cyl((-.85, 1.12, .2), (-.85 + .62 * cos(k * pi / 3), 1.12 + .62 * sin(k * pi / 3), .2), .035, seg=6, layer=NP, col='c8a24a') for k in range(6)]
    for i in range(3): s.put(BL.locker, 1.6 + i * 1.5, -4.4, 0, 'cash', n=4, col='8a9298')
    s.put(BL.shelf, 6., -2.8, 270, 'cash', w=2., full=.25); [b.box((4.2 + .16 * (k % 3), .06 + .07 * (k // 3), -2.8), (4.34 + .16 * (k % 3), .12 + .07 * (k // 3), -2.5), NP, 'e8b83a', .012) for k in range(8)]; s.put(BL.desk, -4.4, -3.4, 0, 'note'); s.put(BL.wardrobe, -1.2, -4.4, 0, 'home'); s.put(BL.sofa, -5.6, 3., 90, col='5a3a2a'); s.put(BL.benchseat, 5.6, 3., 270); BL.rug(s, 0, 3., 2.2, 3, '7a2a24')
    lamps(s, ((-3.6, 2.6), (3.6, 2.6), (-3.4, -3), (3.6, -3)), 'ffe0a8'); s.clutter(18, 316); s.flat(4.2, 5, .6, seed=317); band(r, 13, 10, 4.1, .3, .22, 'eae2ce')
    for x in (-3.9, -1.7, 1.7, 3.9):      # портик
        with b.at(x, 0, 6.6): b.box((-.42, 0, -.42), (.42, .34, .42), 'concrete', 'e0d8c4', .03); b.lathe([(.36, .34), (.36, .42), (.3, .5), (.29, 1.6), (.25, 3.6), (.32, 3.7), (.34, 3.8)], 'concrete', 'eae2ce', 16); b.box((-.4, 3.8, -.4), (.4, 4., .4), 'concrete', 'e0d8c4', .02, bottom=True)
        s.solid(x - .35, 6.25, x + .35, 6.95)
    b.box((-4.8, 0, 5.1), (4.8, .12, 7.3), 'concrete', 'c8c0ac', .03, 1.4); b.box((-5.2, 0, 7.3), (5.2, .06, 7.8), 'concrete', 'c8c0ac', .02, 1.4); r.box((-4.8, 4., 4.8), (4.8, 4.7, 7.2), 'concrete', 'e0d8c4', .04, 1.4, bottom=True)
    P = [(-5., 4.7, 7.3), (5., 4.7, 7.3), (0, 6.3, 7.3)]; r.add(P, [(0, 0, 1)] * 3, [(-1, 0), (1, 0), (0, .4)], [(0, 1, 2)], 'plaster', 'eae2ce')
    for q in (-1, 1): r.patch((0, 6.42, 7.5) if q > 0 else (-5.25, 4.72, 7.5), (5.25, -1.7 * q, 0), (0, 0, -2.9), 'corrug', '5a6a5c', 1, both=True)
    text(r, 'БАНК «НАДЁЖНЫЙ»', 0, 4.17, 7.22, .5, NP, '7a5a24', .05); r.cyl((0, 5.35, 7.3), (0, 5.35, 7.38), .42, seg=20, layer=NP, col='c8a24a'); text(r, '%', 0, 5.12, 7.4, .5, 'plain', '3a2c14', .03); BL.finish(s, True, 4.35); return s

def gunshop():
    s = Bld('gunshop', 10, 8, 3.3, 'brick', 'a8806c', 'planks', 'b0946c', 'planks', '8a6a48', title='Оружейный магазин', kind='police'); s.fr = s.dc = '2f3a2c'; b, r = s.b, s.r
    s.shell([(2.4, 2.8, .7, 2.5, 'bars'), (5, 1.2, 0, 2.3, 'door'), (7.7, 2.8, .7, 2.5, 'bars')], [(5.4, 1.2, 1.2, 2.3, 'bars')], [(2.6, 1.1, 0, 2.1, 'door')], [(4, 1.2, 1.2, 2.3, 'bars')])
    s.wall((-5, -1.8), (5, -1.8), [(7.6, 1, 0, 2.1, 'hole')], inner=True, th=.14); s.put(BL.counter, -1.6, .2, 0, 'cash', w=4., col='6a4a2c'); s.put(BL.shelf, -4.4, 2., 90, 'arms', w=2.2, full=.5, col='6a5a40'); s.put(BL.shelf, 4.4, 1.6, 270, 'tools', w=2.6, full=.6, col='6a5a40'); s.slot('arms', -3.4, -1.45, 0, 'arms')
    for k in range(4):      # ружья на стене
        y = 1.25 + k * .36; b.box((-1.9, y, -1.76), (-.9, y + .05, -1.7), 'rust', '3a3c3e', .01, bottom=True); b.box((-.95, y - .06, -1.77), (-.45, y + .08, -1.69), 'planks', '6a4024', .02, bottom=True)
    with b.at(3.4, 2.5, -1.72):      # голова лося
        b.lathe([(.0, 0)], 'plain') if 0 else None; b.box((-.3, -.4, 0), (.3, .4, .05), 'planks', '5a3a22', .03, bottom=True); b.tube([(0, 0, .05), (0, .1, .35), (0, 0, .6)], .13, 8, 'bark', '7a5a40'); b.box((-.11, -.2, .5), (.11, .08, .82), 'bark', '7a5a40', .05, bottom=True)
        for q in (-1, 1): b.tube([(q * .1, .2, .4), (q * .4, .45, .4), (q * .75, .5, .4)], .035, 6, 'planks', 'c8b48a'); [b.tube([(q * x, .46, .4), (q * (x + .05), .75, .45)], .025, 5, 'planks', 'c8b48a') for x in (.4, .56, .72)]
    s.slot('bench', -3.4, -3.5, 0, 'arms'); s.put(BL.locker, 4.4, -2.9, 270, 'arms', n=3, col='4a5a44'); s.put(BL.crates, 1.4, -3.4, 0, 'arms'); s.put(BL.desk, -.8 + .0, -3.4, 0, 'note') if 0 else s.m['loot'].append([-1.6, .95, 'note']); lamps(s, ((-2.4, 2), (2.4, 2), (0, -2.8))); s.clutter(8, 318); s.flat(3.3, 5, .7, seed=319)
    BL.sign(s, 'ОХОТА · РЫБАЛКА · АПОКАЛИПСИС', 8.4, 2.72, 4.06, .42, '2f3a2c', 'e8d890', r); r.cyl((3.9, 3.3, 3.2), (3.9, 6., 3.2), .07, seg=8, layer=NP, col='3a4034')
    for sg in (1, -1):      # рыба в прицеле
        with r.at(3.9, 5.7, 3.2, 0 if sg > 0 else 180): r.tube([(.95 * cos(t), .95 * sin(t), .08) for t in np.linspace(0, 2 * pi, 25)], .035, 6, LAMP, 'ff7a5a'); [r.tube([(a * .6, c * .6, .08), (a * 1.15, c * 1.15, .08)], .025, 5, LAMP, 'ff7a5a') for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))]; r.tube([(-.45, .15, .08), (-.2, -.1, .08), (.15, -.18, .08), (.48, 0, .08), (.15, .18, .08), (-.2, .1, .08), (-.45, -.15, .08), (-.45, .15, .08)], .03, 6, LAMP, '9fd8ff')
    b.box((-5.4, 0, 4.2), (-4.2, .5, 4.9), 'fabric', 'a89a74', .1, .3); b.box((-5.2, .5, 4.3), (-4.3, .8, 4.8), 'fabric', 'b0a27c', .1, .3); s.solid(-5.4, 4.2, -4.2, 4.9); BL.downpipe(s, 4.9, 4.08, 3.2); BL.ivy(b, -5.02, .1, -.5, 3., 2.8, 270, 20, 320); BL.finish(s, True, 3.4); return s

def hosp():
    s = Bld('hosp', 22, 12, 3.4, 'tiles', 'e4e8e2', 'plaster', 'd4e0da', 'tiles', 'd8e0dc', title='Больница', kind='clinic'); s.fr = 'f0f2ec'; s.dc = '3a7a8a'; b, r = s.b, s.r; F = (2, 5, 8, 14, 17, 20); S = (3, 6, 9); q = lambda: R.choice(['win', 'win', 'win', 'broken'])
    s.shell([*[(x, 1.8, .8, 2.4, q()) for x in F], (11, 2.4, 0, 2.6, 'door')], [(x, 1.5, .8, 2.4, 'win') for x in (3, 9)], [*[(x, 1.5, .9, 2.3, 'win') for x in (2, 5, 8, 14, 17)], (20, 1.2, 0, 2.2, 'door')], [(x, 1.5, .8, 2.4, 'win') for x in (3, 9)])
    for i in range(1, 4):
        y = 3.4 + 3.1 * (i - 1); s.shell([(x, 1.8, .7, 2.3, q()) for x in (*F, 11)], [(x, 1.5, .7, 2.3, 'win') for x in S], [(x, 1.5, .7, 2.3, q()) for x in (*F, 11)], [(x, 1.5, .7, 2.3, 'win') for x in S], y, 3.1, r, False); r.box((-11.06, y - .1, -6.06), (11.06, y + .14, 6.06), NP, '3a7a8a', .02, 2, bottom=True)
    s.wall((-11, 1.4), (11, 1.4), [(3, 1.1, 0, 2.1, 'hole'), (11, 2.2, 0, 2.4, 'hole'), (19, 1.1, 0, 2.1, 'hole')], inner=True, th=.14); s.wall((-11, -1.4), (11, -1.4), [(3, 1.3, 0, 2.1, 'hole'), (11, 1.3, 0, 2.1, 'hole'), (18.6, 1.3, 0, 2.1, 'hole')], inner=True, th=.14)
    for x in (-3.6, 3.6): s.wall((x, -5.76), (x, -1.5), [], inner=True, th=.14); s.wall((x, 1.5), (x, 5.76), [(1.6, 1.1, 0, 2.1, 'hole')], inner=True, th=.14)
    s.put(BL.counter, 0, 2.6 + .4, 0, 'cash', w=2.6, col='bcd2cc'); [s.put(BL.benchseat, x, 5.2, 180) for x in (-2.6,)]; [s.slot('med', x, -4.4, 0, l) for x, l in ((-9.6, 'med'), (-7.2, None), (-4.8, 'home'), (5., None), (7.4, 'med'), (9.8, None))]; [s.put(BL.curtain, x, -4.2, 90) for x in (-8.4, -6., 6.2, 8.6)]
    with b.at(0, .06, -3.9):      # операционная
        b.box((-.4, .75, -1.), (.4, .9, 1.), 'fabric', '6a9a94', .05, bottom=True); b.cyl((0, 0, 0), (0, .75, 0), .16, seg=12, layer=NP, col='c8ccce'); b.box((-.4, 0, -.5), (.4, .08, .5), NP, 'c8ccce', .02); b.patch((-.3, .905, .7), (.6, 0, 0), (0, 0, -.9), 'fabric', '7a1f1a', 1)
        b.cyl((0, 2.5, 0), (0, 3.3, 0), .03, seg=6, layer=NP, col='c8ccce'); b.lathe([(.05, 2.6), (.5, 2.45), (.52, 2.4), (.05, 2.42)], NP, 'e8ecec', 18); [b.cyl((.28 * cos(k * 2 * pi / 5), 2.37, .28 * sin(k * 2 * pi / 5)), (.28 * cos(k * 2 * pi / 5), 2.41, .28 * sin(k * 2 * pi / 5)), .09, seg=8, layer=LAMP, col='f0fbff') for k in range(5)]
    s.solid(-.5, -5., .5, -2.9); s.put(BL.locker, 3., -4.8, 270, 'med', n=3, col='8fb0a8'); s.put(BL.shelf, -3.1, -4.6, 90, 'med', w=1.8, full=.5); s.put(BL.desk, -8.4, 4.4, 180, 'note'); s.put(BL.locker, -10.4, 3., 90, 'med', n=3, col='8fb0a8'); s.put(BL.shelf, -5., 1.8, 0, 'med', w=2., full=.6); s.put(BL.desk, 8.4, 4.6, 180, 'home'); s.put(BL.medbed, 5.2, 3.8, 0); s.put(BL.wardrobe, 10.4, 3.4, 270, 'home')
    for x in (-7, 0, 7): b.box((x - .7, 3.2, -.06), (x + .7, 3.25, .06), LAMP, 'f0f8ff', .01, bottom=True); s.m['lights'].append([x, 3.1, 0])
    lamps(s, ((-7.4, 3.6), (0, 4.2), (7.4, 3.6), (-7.2, -3.6), (7.4, -3.6)), 'eef8ff'); s.clutter(24, 321); T = 3.4 + 9.3; s.flat(T, 11, .6, seed=322); r.box((-4.2, T + .6, 5.6), (4.2, T + 1.9, 5.95), NP, '3a7a8a', .05, 1.4, bottom=True); text(r, 'БОЛЬНИЦА', 0, T + .85, 6., 1.05, LAMP, 'e8fbff', .09)
    with r.at(-8.6, 9.6, 6.03): r.box((-.95, -.3, 0), (.95, .3, .14), LAMP, 'ff5a4a', .02, bottom=True); r.box((-.3, -.95, 0), (.3, .95, .14), LAMP, 'ff5a4a', .02, bottom=True)
    b.box((-3.4, 2.85, 6.), (3.4, 3.05, 9.4), 'concrete', 'e0e4de', .04, 1.4, bottom=True); [b.cyl((x, 0, 9.1), (x, 2.85, 9.1), .1, seg=10, layer=NP, col='e8ecea') or s.solid(x - .12, 9., x + .12, 9.2) for x in (-3.1, 3.1)]; b.box((-1.7, 2.5, 9.38), (1.7, 2.86, 9.46), NP, 'c8432c', .02, bottom=True) ; text(b, 'ПРИЁМНЫЙ ПОКОЙ', 0, 2.57, 9.48, .24, 'plain', 'f8f4ea', .01)
    r.cyl((5.6, T + .12, -1), (5.6, T + .16, -1), 2.7, seg=32, layer='tar', col='8a8e90'); r.box((4.6, T + .16, -2), (4.95, T + .18, 0), NP, 'e8e4da', .004, bottom=True); r.box((6.25, T + .16, -2), (6.6, T + .18, 0), NP, 'e8e4da', .004, bottom=True); r.box((4.95, T + .16, -1.17), (6.25, T + .18, -.83), NP, 'e8e4da', .004, bottom=True)
    for x, y in ((-3.3, 5.), (9.4, 8.), (3.2, 11.2)): BL.wallac(s, x, y, 6., 0, r)
    BL.downpipe(s, -10.9, 6.08, T, r); BL.downpipe(s, 10.9, 6.08, T, r); BL.finish(s, True, T + .1); return s

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear(); Bld.__init__, Bld.shell = FL.init, FL.shell; H = [f() for f in (super_, prison, motel, carserv, tvcen, farmst, izba, mansard, bank, gunshop, hosp)]; Bld.__init__, Bld.shell = FL.i0, FL.sh0
    for o in H: FL.storey(o); FL.dress(o)
    if 'only' in a: K = a[a.index('only') + 1:]; kit.OUT[:] = [q for q in kit.OUT if any(q[0] == k or q[0].startswith(k + '_') for k in K)]
    bake_and_save(a[0], 'fast' in a)
