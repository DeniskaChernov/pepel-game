# Восемнадцатый набор: плотный город. Пять зданий с комнатами (аптека, пекарня, почта, кинотеатр, сталинка), вывески на стены, мелочь улиц и дворов.
# blender -b -P tools/blender/city.py -- C:/zombi-game/game/3d/kit18
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, buildings as BL, floors as FL, random
from buildings import Bld, text, leaf
R = random.Random(118); sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians
NP, GOLD, INK = 'paint', 'ffd890', '23272a'

# ================= ЗДАНИЯ =================
def band(b, w, d, y, h=.22, out=.1, col='efe6d2'): b.box((-w / 2 - out, y, -d / 2 - out), (w / 2 + out, y + h, d / 2 + out), 'concrete', col, .03, 2.4, bottom=True)
def quoins(b, w, d, y0, y1, col='e8e0ce'):
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2):
            for i in range(int((y1 - y0) / .46)): k = .3 if i % 2 else .22; b.box((x - (k if x > 0 else .04), y0 + i * .46, z - (k if z > 0 else .04)), (x + (.04 if x > 0 else k), y0 + i * .46 + .42, z + (.04 if z > 0 else k)), 'concrete', col, .02, bottom=True)
def lintel(b, x, y0, y1, w, z, col='efe6d2'):      # наличник с сандриком
    for q in (-1, 1): b.box((x + q * (w / 2 + .09) - .08, y0 - .05, z), (x + q * (w / 2 + .09) + .08, y1 + .05, z + .07), 'concrete', col, .015, bottom=True)
    b.box((x - w / 2 - .26, y1 + .05, z), (x + w / 2 + .26, y1 + .22, z + .16), 'concrete', col, .025, bottom=True)
def balcony(b, x, y, z, w=2.4, out=1.1, col='2a3034'):
    b.box((x - w / 2, y - .14, z), (x + w / 2, y, z + out), 'concrete', 'd8d0bc', .02, bottom=True)
    for q in (-1, 1): b.box((x + q * (w / 2 - .3) - .08, y - .5, z), (x + q * (w / 2 - .3) + .08, y - .14, z + .6), 'concrete', 'd8d0bc', .03, bottom=True)
    for q in np.arange(-w / 2 + .05, w / 2, .17): b.cyl((x + q, y, z + out - .06), (x + q, y + .95, z + out - .06), .014, seg=5, layer=NP, col=col, caps=False)
    for q in (-1, 1):
        for k in np.arange(.15, out - .1, .19): b.cyl((x + q * (w / 2 - .05), y, z + k), (x + q * (w / 2 - .05), y + .95, z + k), .014, seg=5, layer=NP, col=col, caps=False)
    b.tube([(x - w / 2 + .05, y + .96, z), (x - w / 2 + .05, y + .96, z + out - .06), (x + w / 2 - .05, y + .96, z + out - .06), (x + w / 2 - .05, y + .96, z)], .028, 6, NP, col)

def pharm():
    s = Bld('pharm', 9.5, 8, 3.3, 'plaster', 'a9c4b4', 'plaster', 'dce8e0', 'tiles', 'd8e0dc', title='Аптека', kind='clinic'); s.fr = 'f2f0e6'; s.dc = '2f6a5a'
    s.shell([(2.2, 2.8, .6, 2.6, 'shop'), (5, 1.4, 0, 2.5, 'door'), (7.7, 2.4, .6, 2.6, 'shop')], [(2.4, 1.2, .9, 2.3, 'win'), (5.8, 1.2, .9, 2.3, 'broken')], [(2.4, 1.1, 1.2, 2.3, 'bars'), (7, 1.1, 0, 2.1, 'door')], [(4, 1.3, .9, 2.3, 'win')])
    w3 = [(x, 1.2, .8, 2.4, 'win') for x in (1.6, 4.75, 7.9)]; s2 = [(x, 1.2, .8, 2.4, 'win') for x in (2.4, 5.8)]; s.shell(w3, s2, w3, s2, 3.3, 3.1, s.r, False); r = s.r
    band(r, 9.5, 8, 3.18, .26); band(r, 9.5, 8, 6.25, .3, .22); quoins(r, 9.5, 8, 3.5, 6.2); [lintel(r, x - 4.75, 4.1, 5.7, 1.2, 4.0) for x in (1.6, 4.75, 7.9)]
    s.wall((-4.75, -1.4), (4.75, -1.4), [(7.2, 1, 0, 2.1, 'hole')], inner=True, th=.14); s.put(BL.counter, -1., .1, 0, 'cash', w=3., col='bcd2c4'); s.put(BL.shelf, -4.2, 1.2, 90, 'med', w=2.2, full=.8); s.put(BL.shelf, 4.2, .6, 270, 'med', w=2., full=.7); s.put(BL.benchseat, 3., 3.3, 180)
    s.slot('med', -3.8, -2.7, 0, 'med'); s.put(BL.locker, -1.6, -3.5, 0, 'med', n=3, col='8fb0a0'); s.put(BL.crates, .6, -3.3, 0, 'store'); s.put(BL.desk, 4., -3.4, 0, 'note'); [s.lamp(x, z, None, 'e8fff4') for x, z in ((-2.4, 1.6), (2.4, 1.6), (0, -2.6))]; s.clutter(8, 181)
    s.flat(6.55, 5, .4, seed=182); BL.sign(s, 'АПТЕКА', 3.6, 2.72, 4.02, .46, '1f5a48', 'd8ffe8', r, x=-2.); BL.awning(s, 1.6, 4.4, 2.75, 4.02, .95, '2f7a62', 'eef0e4')
    for sg in (1, -1):      # крест на кронштейне, светится с обеих сторон
        with r.at(4.95, 4.1, 3.5, 0): r.box((-.02, -.55, -.1 + sg * .0), (.9, .55, .1), NP, '1c4a3c', .04, bottom=True) if sg > 0 else None; r.box((.12, -.13, sg * .13 - .03), (.78, .13, sg * .13 + .03), LAMP, '6fffb8', .01, bottom=True); r.box((.32, -.4, sg * .13 - .03), (.58, .4, sg * .13 + .03), LAMP, '6fffb8', .01, bottom=True)
    BL.wallac(s, -3.2, 3.6, -4.0, 180, r); BL.downpipe(s, -4.65, 4.08, 6.2, r); BL.ivy(s.b, -4.77, .1, -1, 3.6, 2.8, 270, 24, 183); BL.finish(s, True, 6.65); return s

def bakery():
    s = Bld('bakery', 10.5, 8.5, 3.4, 'brick', 'e4c4b0', 'plaster', 'ecdcc0', 'tiles', 'd8c8a8', title='Пекарня', kind='food'); s.fr = 'f4e8d0'; s.dc = '7a3f22'
    s.shell([(2.6, 3.2, .7, 2.7, 'shop'), (5.6, 1.4, 0, 2.5, 'door'), (8.5, 2.4, .7, 2.7, 'shop')], [(3, 1.2, .9, 2.3, 'win'), (6.2, 1.2, .9, 2.3, 'win')], [(2.6, 1.1, 0, 2.1, 'door'), (7, 1.4, 1.2, 2.3, 'broken')], [(2.6, 1.2, .9, 2.3, 'win'), (6, 1.2, .9, 2.3, 'win')])
    f = [(x, 1.2, .7, 2.3, 'win') for x in (1.6, 5.25, 8.9)]; q = [(x, 1.2, .7, 2.3, 'win') for x in (2.6, 6)]; s.shell(f, q, f, q, 3.4, 3., s.r, False); r = s.r; band(r, 10.5, 8.5, 3.28, .24, .1, 'f0e2c4'); [lintel(r, x - 5.25, 4.1, 5.7, 1.2, 4.25, 'f0e2c4') for x in (1.6, 5.25, 8.9)]; balcony(r, 0, 4.0, 4.25)
    s.wall((-5.25, -1.2), (5.25, -1.2), [(3, 1, 0, 2.1, 'hole'), (7.4, 1.6, 1., 2.1, 'hole2')], inner=True, th=.14); s.put(BL.counter, 1.6, .5, 0, 'cash', w=3., col='b07a4a'); s.put(BL.coldcase, -4., .2, 90, 'food'); s.put(BL.table, -2.4, 2.8, 0, w=.9, d=.9, h=.75); [s.put(BL.chair, x, 2.8, a) for x, a in ((-3.3, 90), (-1.5, 270))]
    with s.b.at(3.6, .06, -3.1):      # печь с топкой
        b = s.b; b.box((-1.1, 0, -.8), (1.1, 1.9, .7), 'brick', 'c08468', .04, .6); b.box((-.5, .85, .7), (.5, 1.35, .76), NP, '1a1512', .02, bottom=True); b.box((-.42, .9, .72), (.42, 1.02, .78), LAMP, 'ff8a3a', .01, bottom=True); b.box((-1.18, 1.9, -.86), (1.18, 2.02, .78), 'concrete', 'b0a896', .03, bottom=True); b.cyl((0, 2., -.3), (0, 3.4, -.3), .2, seg=10, layer='rust')
    s.solid(2.5, -4., 4.7, -2.4); s.m['loot'].append([3.6, -1.9, 'food']); s.slot('stove', .9, -3.6, 0, 'food'); s.put(BL.shelf, -1.4, -3.8, 0, 'food', w=2., full=.8); s.put(BL.crates, -4.4, -3.4, 90, 'store'); [s.lamp(x, z, None, 'ffd090') for x, z in ((-2.6, 2), (2.2, 2), (2, -2.4), (-3, -2.4))]; s.clutter(6, 184)
    s.gable(2.3, 'shingle', '7a4636', .4, 6.4, chimney=2.6); band(r, 10.5, 8.5, 6.2, .22, .16, 'f0e2c4'); BL.sign(s, 'ПЕКАРНЯ «ХЛЕБ И ЗРЕЛИЩА»', 8.6, 2.78, 4.27, .42, '5a2c18', GOLD, r); BL.awning(s, -4.4, -1., 2.8, 4.27, 1., 'c8763a', 'f4e8d0'); BL.awning(s, 1.9, 4.6, 2.8, 4.27, 1., 'c8763a', 'f4e8d0')
    with r.at(5.3, 4.35, 3.7):      # крендель на кронштейне
        r.tube([(0, .7, 0), (1., .7, 0)], .025, 6, NP, INK); P = [(.55 + .4 * sin(t) * (1 + .25 * cos(2 * t)), .1 + .34 * cos(t) - (.18 if abs(sin(t)) < .3 and cos(t) > 0 else 0), 0) for t in np.linspace(0, 2 * pi, 25)]; r.tube(P, .075, 8, NP, 'c8843c'); r.tube([(.3, -.18, .03), (.55, .1, .06), (.78, .22, .03)], .065, 8, NP, 'c8843c'); r.tube([(.8, -.18, -.03), (.55, .1, -.06), (.32, .22, -.03)], .065, 8, NP, 'c8843c'); [r.cyl((x, .44, 0), (x, .7, 0), .01, seg=4, layer=NP, col=INK) for x in (.35, .75)]
    BL.downpipe(s, 5.1, 4.33, 6.2, r); BL.ivy(s.b, 5.27, .1, 1, 4, 3, 90, 26, 185); BL.finish(s, False, 6.5); return s

def post():
    s = Bld('post', 12, 8.5, 3.6, 'plaster', '8fa6c0', 'plaster', 'dfe2e0', 'tiles', 'c8c8c0', title='Почта', kind='shop'); s.fr = 'f0f0ea'; s.dc = '2c4a72'
    s.shell([(2.4, 2.6, .7, 2.8, 'shop'), (6, 1.7, 0, 2.6, 'door'), (9.6, 2.6, .7, 2.8, 'broken')], [(2.6, 1.3, .9, 2.5, 'win'), (6, 1.3, .9, 2.5, 'win')], [(2.6, 1.3, 1.2, 2.4, 'bars'), (6, 1.1, 0, 2.1, 'door'), (9.4, 1.3, 1.2, 2.4, 'bars')], [(4.2, 1.5, .9, 2.5, 'win')])
    s.wall((-6, -1.1), (6, -1.1), [(2.4, 1, 0, 2.1, 'hole'), (9.6, 1, 0, 2.1, 'hole')], inner=True, th=.14); [s.put(BL.counter, x, .5, 0, 'cash' if x < 0 else None, w=2.6, col='4a6a92') for x in (-1.6, 1.6)]; s.put(BL.locker, -5.4, 1.8, 90, 'home', n=5, col='4a6a92'); s.put(BL.table, 4.4, 2.6, 0, 'note', w=1.4, d=.7, h=.95); s.put(BL.benchseat, -3., 3.7, 180)
    s.slot('rack', -4.2, -3.6, 0, 'store'); s.slot('rack', -1.2, -3.6, 0, 'store'); s.put(BL.boxes, 1.8, -3.6, 0, 'home'); s.put(BL.crates, 3.4, -3.6, 0, 'tools'); s.put(BL.desk, 5.2, -2.2, 270, 'note'); [s.lamp(x, z, None, 'f0f4ff') for x, z in ((-3, 2), (3, 2), (-3, -2.4), (3, -2.4))]; s.clutter(18, 186)
    r = s.r; quoins(s.b, 12, 8.5, .24, 3.4, 'eceae0'); s.flat(3.6, 6, .5, seed=187); r.box((-2.2, 3.7, 3.9), (2.2, 5.5, 4.4), 'plaster', '8fa6c0', .03, .8, bottom=True); r.box((-2.4, 5.5, 3.8), (2.4, 5.72, 4.55), 'concrete', 'eceae0', .03, bottom=True)
    r.cyl((0, 4.75, 4.38), (0, 4.75, 4.47), .56, seg=24, layer=NP, col='2c3a4c'); r.cyl((0, 4.75, 4.46), (0, 4.75, 4.49), .48, seg=24, layer=LAMP, col='fff4d8'); r.box((-.025, 4.75, 4.49), (.025, 5.12, 4.51), 'plain', '1c1c1c', .003, bottom=True); r.box((0, 4.72, 4.49), (.28, 4.77, 4.51), 'plain', '1c1c1c', .003, bottom=True)
    BL.sign(s, 'ПОЧТА', 3.4, 2.92, 4.27, .5, '20406a', 'ffffff', s.b, x=-3.8 + .2); BL.sign(s, 'ТЕЛЕГРАФ', 3.4, 2.92, 4.27, .42, '20406a', 'ffffff', s.b, x=3.6)
    s.b.box((-1.6, 2.72, 4.25), (1.6, 2.84, 5.7), 'concrete', 'eceae0', .03, bottom=True); [s.b.lathe([(.16, .0), (.16, .1), (.11, .14), (.1, 2.55), (.15, 2.62), (.15, 2.72)], 'concrete', 'eceae0', 12) if 0 else s.b.cyl((x, .1, 5.45), (x, 2.72, 5.45), .11, .095, 12, 'concrete', 'eceae0') for x in (-1.4, 1.4)]
    with s.b.at(-5.2, 0, 4.7): s.b.box((-.3, .5, -.2), (.3, 1.35, .2), NP, '2c5a9a', .05, bottom=True); s.b.box((-.2, 1.1, .2), (.2, 1.16, .215), 'plain', '0c1420', .003, bottom=True); s.b.cyl((0, 0, 0), (0, .5, 0), .05, seg=8, layer=NP, col=INK); text(s.b, 'ПИСЬМА', 0, .78, .205, .13, NP, 'f0f0ea', .01)
    BL.downpipe(s, 5.85, 4.33, 3.5); BL.finish(s, True, 3.7); return s

def cinema():
    s = Bld('cinema', 16, 13, 4.6, 'plaster', 'c89a86', 'plaster', '8a4a44', 'planks', '7a4a34', title='Кинотеатр', kind='shop'); s.fr = '3a3034'; s.dc = '6a2420'
    s.shell([(2.6, 2.6, .5, 3, 'shop'), (6.2, 1.7, 0, 2.6, 'door'), (9.8, 1.7, 0, 2.6, 'door'), (13.4, 2.6, .5, 3, 'shop')], [(2.6, 1.4, .9, 2.6, 'win'), (10.6, 1.2, 0, 2.2, 'door')], [(4, 1.4, 2.4, 3.4, 'win'), (12, 1.4, 2.4, 3.4, 'broken')], [(10.4, 1.4, .9, 2.6, 'win')])
    s.wall((-8, 2.4), (8, 2.4), [(4, 1.5, 0, 2.4, 'hole'), (12, 1.5, 0, 2.4, 'hole')], inner=True, th=.16); b = s.b
    s.put(BL.counter, 0, 3.7, 0, 'cash', w=3., col='6a2420'); s.put(BL.coldcase, -7.2, 4.6, 90, 'food'); s.put(BL.benchseat, 6.2, 3., 0)
    b.box((-6.2, .06, -6.2), (6.2, .7, -4.6), 'planks', '5a3a28', .03, 1.2); b.patch((-4.8, 1.1, -6.15), (9.6, 0, 0), (0, 3.1, 0), 'fabric', 'e8e4da', 1.2); s.solid(-6.2, -6.26, 6.2, -4.6)      # сцена и экран
    for q in (-1, 1):
        for i in range(7): x = q * (4.9 + i * .2); b.box((x - .11, .7, -6.1), (x + .11, 4.4, -5.92 + .08 * (i % 2)), 'fabric', '7a221e' if i % 2 else '8a2a24', .06, 1.2, bottom=True)
    b.box((-6.4, 4.05, -6.1), (6.4, 4.5, -5.8), 'fabric', '8a2a24', .05, 1.2, bottom=True)
    for j, z in enumerate((-2.9, -1.7, -.5, .7)):
        for q in (-1, 1):
            for i in range(6):
                x = q * (1.25 + i * .78)
                if (i * 7 + j * 3 + q) % 11 == 0: continue
                b.box((x - .3, .3, z - .28), (x + .3, .46, z + .24), 'fabric', '7a2a26', .05, .5, bottom=True); b.box((x - .3, .4, z + .16), (x + .3, 1.05, z + .3), 'fabric', '86302a', .06, .5, bottom=True); b.box((x - .37, .06, z - .2), (x - .32, .62, z + .26), 'planks', '3a2820', .01)
            s.solid(q * .9, z - .3, q * 5.6, z + .32)
    s.m['loot'] += [[0, -3.9, 'note'], [-6.8, -3, 'home'], [6.8, -1, 'food']]; s.slot('rack', 6.4, -3.9, 270, 'store'); [s.lamp(x, z, None, 'ffc080') for x, z in ((-4.5, 4.4), (4.5, 4.4), (-4, -1), (4, -1))]; s.clutter(22, 188)
    r = s.r; s.flat(4.6, 8, .7, seed=189); r.box((-5.4, 4.6, 5.7), (5.4, 8.1, 6.62), 'plaster', 'd8ac94', .05, 1, bottom=True); r.box((-5.6, 8.1, 5.6), (5.6, 8.35, 6.75), 'concrete', 'efe2d0', .04, 2, bottom=True)
    for x in (-5, -4.4, -3.8, 3.8, 4.4, 5): r.box((x - .12, 4.6, 6.6), (x + .12, 8.1, 6.75), 'concrete', 'efe2d0', .03, 1, bottom=True)
    text(r, 'КОСМОС', 0, 6.35, 6.68, 1.35, LAMP, 'ff7a5a', .14); r.lathe([(0, 0)], 'plain') if 0 else None
    for a in range(5): t = pi / 2 + a * 2 * pi / 5; u = t + pi / 5; v = t - pi / 5; P = [(2.75 + 0 + .0, 0, 0)]      # звезда над козырьком
    S = [(.55 * (1 if i % 2 == 0 else .42) * cos(pi / 2 + i * pi / 5), .55 * (1 if i % 2 == 0 else .42) * sin(pi / 2 + i * pi / 5)) for i in range(10)]
    for x in (0,):
        for i in range(10): p, q = S[i], S[(i + 1) % 10]; r.add([(x, 9., 6.4), (x + p[0], 8.95 + p[1], 6.32), (x + q[0], 8.95 + q[1], 6.32)], [(0, 0, 1)] * 3, [(0, 0), (1, 0), (0, 1)], [(0, 1, 2)], LAMP, 'ffc860'); r.add([(x, 8.95, 6.24), (x + p[0], 8.95 + p[1], 6.32), (x + q[0], 8.95 + q[1], 6.32)], [(0, 0, -1)] * 3, [(0, 0), (1, 0), (0, 1)], [(0, 2, 1)], LAMP, 'ffc860')
    r.cyl((0, 8.3, 6.28), (0, 8.8, 6.28), .04, seg=6, layer=NP, col=INK)
    b.box((-4.6, 3.35, 6.5), (4.6, 4.15, 8.6), NP, '5a1e1c', .06, 1.4, bottom=True); b.box((-4.45, 3.5, 8.58), (4.45, 4.02, 8.64), LAMP, 'fff0d0', .01, bottom=True); text(b, 'СЕГОДНЯ: КОНЕЦ СВЕТА · ВХОД СВОБОДНЫЙ', 0, 3.67, 8.67, .36, 'plain', '2a1210', .03)      # афиша-козырёк
    for i in range(23): x = -4.4 + i * .4; b.cyl((x, 3.28, 8.45), (x, 3.36, 8.45), .05, seg=6, layer=LAMP, col=('ffd070', 'ff9a50')[i % 2])
    for x in (-4.3, 4.3): b.cyl((x, 0, 8.3), (x, 3.36, 8.3), .08, seg=10, layer=NP, col='3a3034')
    for x, c, t in ((-7.3, '3a5a7a', 'ЗОРИ'), (7.3, '7a5a2a', 'ФАРШ')): b.box((x - .52, .8, 6.5), (x + .52, 2.5, 6.6), NP, INK, .02, bottom=True); b.box((x - .44, .88, 6.58), (x + .44, 2.42, 6.62), 'fabric', c, .01, bottom=True); text(b, t, x, 1.05, 6.63, .26, 'plain', 'f0e0c0', .01); b.cyl((x, 1.85, 6.6), (x, 1.85, 6.635), .26, seg=16, layer='plain', col='e8c890')
    BL.downpipe(s, -7.9, 6.58, 4.5); BL.ivy(b, 8.02, .1, -2, 5, 4, 90, 34, 190); BL.finish(s, True, 4.7); return s

def stalin():
    s = Bld('stalin', 16, 10, 3.4, 'plaster', 'd8b27a', 'plaster', 'e0d6c0', 'planks', 'a8845c', title='Сталинка', kind='flats'); s.fr = 'f4ecd8'; s.dc = '4a3020'; W3 = (2, 5, 11, 14); k = lambda: R.choice(['win', 'win', 'win', 'broken']); sd = lambda: [(x, 1.3, .85, 2.4, k()) for x in (2.6, 7.4)]
    s.shell([(3.2, 3.6, .55, 2.7, 'shop'), (8, 1.7, 0, 2.7, 'door'), (12.8, 3.6, .55, 2.7, 'shop')], sd(), [(x, 1.4, .85, 2.4, k()) for x in W3], sd()); r = s.r
    for i in range(1, 4):
        y = 3.4 + 3.1 * (i - 1); s.shell([(x, 1.35, .75, 2.4, k()) for x in (2, 4.8, 8, 11.2, 14)], sd(), [(x, 1.35, .75, 2.4, k()) for x in (2, 4.8, 8, 11.2, 14)], sd(), y, 3.1, r, False); band(r, 16, 10, y - .12, .22 if i > 1 else .34, .1 if i > 1 else .2)
        for x in (2, 4.8, 8, 11.2, 14): lintel(r, x - 8, y + .75, y + 2.4, 1.35, 5.0) if i < 3 else r.box((x - 8.8, y + 2.42, 5.), (x - 7.2, y + 2.56, 5.09), 'concrete', 'efe6d2', .02, bottom=True)
        for x in ((-3.2, 3.2) if i != 2 else (0,)): balcony(r, x, y + .1, 5.0, 2.3)
    top = 3.4 + 9.3; band(r, 16, 10, top - .1, .4, .34); quoins(r, 16, 10, 3.8, top - .3)
    for x in np.arange(-7.7, 7.8, .7): r.box((x - .1, top - .34, 5.0), (x + .1, top - .08, 5.26), 'concrete', 'efe6d2', .02, bottom=True)
    for x in (-6.6, -1.45, 1.45, 6.6): r.box((x - .22, 3.7, 5.), (x + .22, top - .3, 5.1), 'concrete', 'e8dcc0', .02, 1.6, bottom=True)
    s.flat(top + .3, 9, .45, seed=191); r.box((-3, top + .3, 4.2), (3, top + 1.9, 4.9), 'plaster', 'd8b27a', .04, 1, bottom=True); r.box((-3.2, top + 1.9, 4.1), (3.2, top + 2.1, 5.02), 'concrete', 'efe6d2', .03, 2, bottom=True); text(r, '1953', 0, top + .85, 4.92, .75, 'concrete', 'f4ecd8', .08)
    s.wall((-1.8, 4.76), (-1.8, -4.76), [(6.4, 1, 0, 2.1, 'hole')], inner=True, th=.14); s.wall((1.8, -4.76), (1.8, 4.76), [(3, 1, 0, 2.1, 'hole')], inner=True, th=.14)
    for i in range(11): s.b.box((-1.6, i * .17, -2.2 - i * .23), (-.1, .17 + i * .17, -1.96 - i * .23), 'concrete', 'b0aca4', .012)
    s.solid(-1.6, -4.8, -.1, -1.9); s.put(BL.shelf, -7.4, 1., 90, 'home', w=2.4, full=.6); s.put(BL.shelf, -4.8, 1., 90, 'food', w=2.4, full=.5); s.put(BL.counter, -3.4, -1.6, 0, 'cash', w=2.2); s.put(BL.crates, -6.8, -4., 0, 'store'); s.slot('bench', -4.2, -4.2, 0, 'tools')
    s.put(BL.sofa, 4.6, 4., 180, col='5a6a4a'); s.put(BL.table, 4.6, 2.5, 0, w=1.2, d=.7, h=.45); s.put(BL.wardrobe, 7.4, 2.2, 270, 'home'); s.wall((1.9, -.4), (8, -.4), [(3.2, 1, 0, 2.1, 'hole')], inner=True, th=.14); s.slot('bed', 6.9, -3.4, 0, 'home'); s.slot('bed', 5.6, -3.4, 0); s.put(BL.kitchen, 3.4, -4.3, 0, 'food'); s.slot('stove', 7.4, -.9 + .0, 270) if 0 else None; BL.rug(s, 4.6, 2.4, 3, 2, '7a3a30'); s.put(BL.desk, 2.5, 4., 180, 'note')
    [s.lamp(x, z) for x, z in ((0, 2), (-5, 2), (-5, -2), (5, 2), (5, -2.4))]; s.clutter(16, 192); BL.sign(s, 'ЛОМБАРД', 3.4, 2.66, 5.12, .36, '3a2a4a', GOLD, s.b, x=-4.8); BL.sign(s, 'РЮМОЧНАЯ', 3.4, 2.66, 5.12, .36, '5a2420', GOLD, s.b, x=4.8)
    for x in (-6.4, 3.3): BL.wallac(s, x, 7.1, 4.98, 0, r)
    BL.downpipe(s, -7.85, 5.1, top, r); BL.downpipe(s, 7.85, 5.1, top, r); BL.ivy(s.b, -8.02, .1, 1, 6, 3.2, 270, 36, 193); BL.finish(s, True, top + .4); return s

# ================= ВЫВЕСКИ НА СТЕНУ: стена в плоскости z = 0, торчат в +z =================
def blades():
    for i, (t, bg, c) in enumerate((('24 ЧАСА', '1c2a44', '7ad8ff'), ('ПИВО', '4a2a12', 'ffb84a'), ('ОТЕЛЬ', '3a1a34', 'ff7ac8'), ('ЛОМБАРД', '2a2a1a', 'ffe070'), ('БАНЯ', '16382e', '7affc0'))):
        b = B(); b.meta = dict(noground=1); n = len(t.replace(' ', '')); H = n * .42 + .3; b.box((-.09, 0, .22), (.09, H, .82), NP, bg, .035, .8, bottom=True)
        for y in (.25, H - .25): b.box((-.03, y - .03, 0), (.03, y + .03, .24), NP, INK, .008, bottom=True)
        for ry, x in ((90, .1), (-90, -.1)):
            for j, ch in enumerate(t.replace(' ', '')): text(b, ch, x, H - .52 - j * .42, .52, .4, LAMP, c, .03, ry)
            q = 1 if ry > 0 else -1; b.tube([(x + q * .012, .06, .27), (x + q * .012, H - .06, .27), (x + q * .012, H - .06, .77), (x + q * .012, .06, .77), (x + q * .012, .06, .27)], .012, 5, LAMP, c)
        b.done(f'blade{i + 1}')
    b = B(); b.meta = dict(noground=1)      # объявления: пропал кот, ищу людей
    for x, y, a, w, h, c in ((-.9, .1, 4, .6, .82, 'e0d6bc'), (-.2, .3, -5, .5, .7, 'd8dcd0'), (.45, .02, 2, .7, .9, 'c86a4a'), (1.15, .3, -8, .42, .6, 'e0d6bc'), (-1.5, .35, 9, .42, .56, 'c8c0a4')):
        with b.at(x, y, .015, 0, 1, 0, a): b.box((-w / 2, 0, 0), (w / 2, h, .012), 'fabric', c, .003, bottom=True); b.box((-w * .3, h * .45, .012), (w * .3, h * .84, .016), 'plain', '4a443a' if c != 'c86a4a' else '2a1410', .001, bottom=True); [b.box((-w * .36, h * (.1 + .1 * k), .012), (w * (.36 - .1 * (k % 2)), h * (.14 + .1 * k), .015), 'plain', '5a5448', .001, bottom=True) for k in range(3)]
    b.done('posters')
    b = B(); b.meta = dict(noground=1); c = (NP, '4a4038')      # пожарная лестница на два этажа
    for y in (0, 2.9):
        b.box((-1.5, y, .02), (1.5, y + .05, 1.1), 'rust', '9a8a7a', .01, 1, bottom=True); [b.cyl((x, y, 1.06), (x, y + 1., 1.06), .018, seg=5, layer=c[0], col=c[1]) for x in np.arange(-1.48, 1.5, .37)]; b.tube([(-1.48, y + 1., .05), (-1.48, y + 1., 1.06), (1.48, y + 1., 1.06), (1.48, y + 1., .05)], .022, 6, *c); [b.cyl((x, y - .6, .02), (x, y, .95), .025, seg=6, layer=c[0], col=c[1]) for x in (-1.3, 1.3)]
    for q in (.35, .85): b.cyl((-1.1, .05, q), (1.1, 2.9, q), .03, seg=6, layer=c[0], col=c[1])
    for i in range(1, 12): t = i / 12; b.box((-1.1 + 2.2 * t - .1, .05 + 2.85 * t, .35), (-1.1 + 2.2 * t + .1, .08 + 2.85 * t, .85), 'rust', '8a7a6a', .005, bottom=True)
    [b.cyl((x, -2.0, .75), (x, .05, .75), .02, seg=6, layer=c[0], col=c[1]) for x in (-1.3, -.9)]; [b.cyl((-1.3, -1.9 + i * .3, .75), (-.9, -1.9 + i * .3, .75), .014, seg=5, layer=c[0], col=c[1]) for i in range(7)]; b.done('fireesc')

# ================= УЛИЦА =================
def street():
    b = B(); b.lathe([(.78, 0), (.78, .18), (.68, .22), (.68, 2.5), (.8, 2.56), (.84, 2.7), (.74, 2.78), (.5, 3.05), (.16, 3.25), (.07, 3.4), (0, 3.55)], 'concrete', 'b8b0a0', 22)      # афишная тумба
    for i, (a, y, w, h, c) in enumerate(((0, .5, 34, 1.5, 'b8483a'), (48, .7, 30, 1.2, 'd8cda8'), (98, .45, 38, 1.7, '3f6a7a'), (150, .8, 30, 1.1, 'c89a3a'), (196, .5, 36, 1.5, 'd8d4c8'), (248, .6, 34, 1.4, '6a4a6a'), (300, .5, 34, 1.6, 'c8c0a4'))):
        n = 5; T = [rad(a - w / 2 + w * j / n) for j in range(n + 1)]; P = [(.69 * sin(t), yy, .69 * cos(t)) for yy in (y, y + h) for t in T]; b.add(P, [(sin(t), 0, cos(t)) for _ in (0, 1) for t in T], [(j / n, k) for k in (0, 1) for j in range(n + 1)], [(j, j + 1, j + n + 2, j + n + 1) for j in range(n)], 'fabric', c)
        for y0, y1, k, q in ((.42, .86, .6, '3a302a'), (.26, .32, .7, '4a4038'), (.15, .2, .5, '4a4038')): T = [rad(a - w * k / 2 + w * k * j / n) for j in range(n + 1)]; b.add([(.694 * sin(t), y + h * yy, .694 * cos(t)) for yy in (y0, y1) for t in T], [(sin(t), 0, cos(t)) for _ in (0, 1) for t in T], [(0, 0)] * (2 * n + 2), [(j, j + 1, j + n + 2, j + n + 1) for j in range(n)], 'plain', q)
    b.meta = dict(r=.8); b.done('tumba')
    for nm, t, bg, wall, bad in (('kiosk1', 'ГАЗЕТЫ', '24507a', '8fa8b8', 0), ('kiosk2', 'ШАУРМА', 'a8321e', 'd8a24a', 1)):
        b = B(); b.box((-1.5, 0, -1.05), (1.5, .14, 1.05), 'concrete', '8f8b82', .03); b.box((-1.4, .14, -.95), (1.4, .95, .95), 'corrug', wall, .03, .8); b.box((-1.4, .95, -.95), (1.4, 2.35, -.88), 'corrug', wall, .02, .8, bottom=True); [b.box((x - .05, .95, z - .05), (x + .05, 2.35, z + .05), NP, 'e0dccf', .012, bottom=True) for x in (-1.35, 1.35) for z in (-.9, .9)]
        b.box((-1.62, 2.35, -1.15), (1.62, 2.5, 1.35), NP, 'e0dccf', .04, 1, bottom=True); b.box((-1.5, 2.5, .8), (1.5, 3.0, .95), NP, bg, .03, .9, bottom=True); text(b, t, 0, 2.62, .96, .34, LAMP, GOLD, .03); b.box((-1.5, .95, .9), (1.5, 1.02, 1.3), 'planks', 'a8845c', .015, bottom=True)
        for q in (-1, 1): b.patch((1.35 * q, .95, .9 * q), (0, 0, -1.8 * q), (0, 1.4, 0), WIN, (.3, .5, .6), 2)
        if bad:      # ставня сорвана, вертел на месте
            with b.at(-.75, 2.3, .92, 0, 1, 0, -14): b.box((0, -.95, -.02), (1.3, 0, .02), 'corrug', '9aa0a4', .008, bottom=True)
            b.cyl((.75, 1.02, .2), (.75, 1.85, .2), .012, seg=6, layer=NP, col='c0c4c4'); b.lathe([(0, 0)], 'plain') if 0 else None
            with b.at(.75, 1.12, .2): b.lathe([(.05, 0), (.13, .05), (.2, .4), (.17, .55), (.04, .6)], 'fabric', '8a4a24', 12)
            with b.at(2.05, 0, 1.2, 25): [b.patch((-.35, 0, .28 * q), (.7, 0, 0), (0, .95, -.24 * q), NP, '2a2a28', 2, both=True) for q in (1, -1)]; text(b, 'МЯСО', 0, .55, .17, .2, NP, 'e8e0c8', .01); text(b, 'СВЕЖЕЕ', 0, .32, .23, .15, NP, 'e8e0c8', .01)
        else:
            for i in range(6): b.box((-1.25 + i * .43, 1.02, .55), (-.9 + i * .43, 1.5 - .08 * (i % 2), .6), 'fabric', ['d8d0bc', 'b84a3a', '4a6a8a', 'c8b06a', 'd8d8d0', '6a8a5a'][i], .004, bottom=True)
            for i in range(9): b.box((R.uniform(-1.4, 1), .15 if 0 else 0, R.uniform(1.15, 1.9)), (R.uniform(1.1, 1.4), .012, 2.), 'fabric', 'd0c8b0', .001) if 0 else None
        b.meta = dict(box=[3., 2.1]); b.done(nm)
    b = B(); b.box((-.7, 0, -.16), (.7, .1, .16), 'concrete', '8f8b82', .015); [b.box((x - .04, .1, -.05), (x + .04, .55, .05), NP, INK, .01) for x in (-.5, .5)]; b.box((-.68, .55, -.11), (.68, 2.45, .11), NP, INK, .04, .8, bottom=True)      # рекламный щит с подсветкой
    for q in (1, -1):
        with b.at(0, 0, 0, 0 if q > 0 else 180): b.box((-.6, .64, .1), (.6, 2.36, .118), LAMP, 'e8f0f4' if q > 0 else 'ffe0b0', .004, .8, bottom=True); text(b, 'ЖИЗНЬ' if q > 0 else 'КРЕДИТ', 0, 2.0, .122, .25, 'plain', 'b8321e' if q > 0 else '1f3a5a', .01); text(b, 'НАЛАДИТСЯ' if q > 0 else 'ДО КОНЦА', 0, 1.75, .122, .17, 'plain', '2a2a2c', .01); text(b, '' if q > 0 else 'СВЕТА', 0, 1.52, .122, .17, 'plain', '2a2a2c', .01) if q < 0 else None; b.cyl((0, 1.15, .118), (0, 1.15, .126), .3, seg=20, layer='plain', col='e0a83a' if q > 0 else 'c84a34'); [b.cyl((x, 1.23, .126), (x, 1.23, .132), .035, seg=8, layer='plain', col='2a2a2c') for x in (-.1, .1)]; b.tube([(-.14, 1.06, .13), (-.05, 1.0 if q > 0 else 1.08, .13), (.05, 1.0 if q > 0 else 1.08, .13), (.14, 1.06, .13)], .014, 5, 'plain', '2a2a2c')
    b.meta = dict(box=[1.4, .34]); b.done('adbox')
    b = B(); b.lathe([(.2, 0), (.2, .12), (.09, .3), (.06, .5), (.05, 2.9), (.09, 2.95), (0, 3.)], NP, '26382f', 12); b.cyl((0, 3.25, -.13), (0, 3.25, .13), .36, seg=22, layer=NP, col='26382f')      # уличные часы
    for q in (1, -1): b.cyl((0, 3.25, q * .13), (0, 3.25, q * .145), .3, seg=22, layer=LAMP, col='fff0d0'); b.box((-.012, 3.25, q * .15 - .004), (.012, 3.48, q * .15 + .004), 'plain', '1a1a1a', .001, bottom=True); b.box((-.012, 3.09, q * .15 - .004), (.012, 3.25, q * .15 + .004), 'plain', '1a1a1a', .001, bottom=True)
    b.meta = dict(r=.22); b.done('clock')
    b = B(); q = random.Random(7)      # свалка: неделю не вывозили, потом некому
    for i in range(16):
        a, d = q.uniform(0, 6.28), q.uniform(0, 1.1); y = .36 if i % 3 == 0 else 0; d = d * .45 if y else .35 + d * .8; x, z = d * cos(a) * 1.3, d * sin(a) * .8
        with b.at(x, y, z, q.uniform(0, 360), q.uniform(.8, 1.25)): b.lathe([(.05, 0), (.26, .03), (.31, .2), (.24, .4), (.08, .5), (.05, .56), (.09, .62)], 'fabric', q.choice(['26282c', '2c2e30', '1f2326', '3a4a5a', '40403a']), 9)
    for i in range(6):
        with b.at(q.uniform(-1.5, 1.5), .02, q.uniform(-1, 1.1), q.uniform(0, 360), 1, q.uniform(-14, 14)): b.box((-.24, 0, -.18), (.24, .3, .18), 'planks' if i % 2 else 'fabric', q.choice(['b08a5a', 'a07c50', 'c09a68']), .01)
    with b.at(.2, 0, -1.25, 6, 1, 16): b.box((-.95, 0, -.09), (.95, 1.25, .09), 'fabric', '9a8a78', .06, .5, bottom=True)
    for i in range(12): b.cyl((q.uniform(-1.8, 1.8), .035, q.uniform(-1.3, 1.4)), (q.uniform(-1.8, 1.8), .035, q.uniform(-1.3, 1.4)), .0, seg=3) if 0 else None
    b.meta = dict(box=[3., 1.8]); b.done('garbage')
    b = B()      # баррикада из мебели
    for x, y, z, ry, rx, rz, a, c in ((-1.7, 0, 0, 8, 0, 6, (.95, 1.75, .45), '7a5434'), (-.6, 0, .1, -10, 0, -4, (1.1, .75, .6), '9a7248'), (-.5, .76, .05, 14, 0, 176, (1., .7, .55), '8a6440'), (.75, 0, -.05, 5, -8, 0, (.9, 1.9, .5), '6a4a34'), (1.85, 0, .1, -16, 0, 0, (1., .8, .6), 'a87a4c')):
        with b.at(x, y + (.72 if rz > 90 else 0), z, ry, 1, rx, rz):
            w, h, d = a; b.box((-w / 2, h - .06, -d / 2), (w / 2, h, d / 2), 'planks', c, .012, bottom=True); [b.box((sx * (w / 2 - .035) - .035, 0, -d / 2), (sx * (w / 2 - .035) + .035, h - .06, d / 2), 'planks', c, .01, bottom=True) for sx in (-1, 1)]; b.box((-w / 2 + .04, .08, -d / 2 + .02), (w / 2 - .04, h - .08, -d / 2 + .05), 'planks', c, .004, bottom=True)
            for k in range(1, 3): b.box((-w / 2 + .05, h * k / 3, -d / 2 + .04), (w / 2 - .05, h * k / 3 + .03, d / 2 - .02), 'planks', c, .005, bottom=True)
    for i, (x0, y0, x1, y1) in enumerate(((-2.4, .5, .3, 1.15), (-.2, 1.2, 2.4, .7), (-1.1, .25, 1.6, .45))): b.tube([(x0, y0, .42), (x1, y1, .46)], .055, 5, 'planks', 'b0905f')
    for x in (-2.1, -.1, 1.4): b.tube([(x, .05, 1.25), (x + .15, .95, .3)], .045, 7, 'bark', '9a8468')
    for i in range(5): x = -2.1 + i * .75; b.tube([(x + .3 * sin(t) * .5 + t * .06, 1.45 + .17 * cos(t), .5 + .17 * sin(t)) for t in np.linspace(0, 12.5, 26)], .008, 4, 'rust', 'a0a0a0')
    b.meta = dict(box=[5., 1.]); b.done('roadjunk')
    b = B(); b.lathe([(.11, 0), (.1, .5), (.0, .52)], 'concrete', 'a8a498', 9)      # упавший столб с проводами
    with b.at(.0, .32, 0, 0, 1, 0, -87): b.cyl((0, 0, 0), (0, 6.4, 0), .12, .08, 9, 'concrete', 'a8a498'); b.box((-.05, 5.7, -.8), (.05, 5.82, .8), 'planks', '7a6248', .01, bottom=True); [b.cyl((-.02, 5.76, z), (-.2, 5.76, z), .04, .03, 7, NP, 'dfe4e4') for z in (-.65, 0, .65)]
    for z in (-.65, 0, .65): b.tube([(5.75, .2, z), (5.2, .06, z * 1.5 + .2), (4.1, .03, z * 2.1), (3., .03, z * 1.7 + .5), (2.2, .03, z * 2.6)], .014, 5, 'plain', '1a1a1c')
    b.meta = dict(box=[1., .5]); b.done('polefall')
    b = B(); b.lathe([(.44, .012), (.46, .02), (.34, .024), (.33, .006), (.0, .006)], NP, '55524c', 20); b.cyl((0, .006, 0), (0, .012, 0), .33, seg=20, layer='plain', col='0a0a0a')      # открытый люк
    with b.at(.78, .03, .3, 20, 1, 4): b.cyl((0, 0, 0), (0, .05, 0), .36, seg=20, layer='rust', col='8a8680'); [b.box((-.24, .05, -.2 + i * .1), (.24, .06, -.16 + i * .1), 'rust', '6a6660', .002) for i in range(5)]
    for a in (0, 120, 240):
        with b.at(.75 * sin(rad(a)), 0, .75 * cos(rad(a)), a): b.box((-.17, 0, -.17), (.17, .03, .17), 'plain', '2a2a2a', .005); b.cyl((0, .03, 0), (0, .55, 0), .12, .025, 10, NP, 'd8632a'); b.cyl((0, .26, 0), (0, .36, 0), .083, .064, 10, NP, 'e8e4d8')
    b.meta = dict(noground=1); b.done('manhole')

# ================= ДВОР =================
def yards():
    b = B()      # бельё на верёвке
    for x in (-2.6, 2.6): b.cyl((x, 0, 0), (x, 2.3, 0), .05, .045, 8, 'rust', '8a9496'); b.cyl((x, 2.25, -.6), (x, 2.25, .6), .03, seg=7, layer='rust', col='8a9496')
    q = random.Random(12)
    for z in (-.5, 0, .5):
        L = [(x, 2.25 - .16 * (1 - (x / 2.6) ** 2), z) for x in np.linspace(-2.6, 2.6, 9)]; b.tube(L, .008, 4, 'plain', 'd0ccc0'); x = -2.2
        while x < 1.9:
            w, h = q.choice([(.9, 1.15), (.5, .7), (.42, .85), (1.1, 1.3)]); y = 2.25 - .16 * (1 - ((x + w / 2) / 2.6) ** 2); c = q.choice(['d8d4c8', '8a4a44', '4a6484', 'c8a85a', 'b8c4c0', '6a7a5a']); n = 4
            for j in range(n):
                o, u = (x + w * j / n, y - h * q.uniform(.96, 1), z + .05 * sin(j * 1.7)), (w / n, 0, .05 * (sin((j + 1) * 1.7) - sin(j * 1.7)))
                b.patch(o, u, (0, y - o[1], z - o[2] + (0 if j == 0 else 0)), 'fabric', c, 2, both=True)
            x += w + q.uniform(.12, .7)
    b.meta = dict(noground=1); b.done('laundry2')
    b = B(); b.box((-1.7, 0, -1.4), (1.7, .16, 1.4), 'concrete', '8f8b82', .03); b.box((-1.55, .16, -1.25), (1.55, 2.7, 1.25), 'brick', 'd0c4b8', .02, .8); b.box((-1.75, 2.7, -1.45), (1.75, 2.88, 1.45), 'concrete', 'a8a498', .03, 1, bottom=True)      # трансформаторная будка
    for x in (-.72, .02): b.box((x, .2, 1.24), (x + .7, 2.2, 1.29), NP, '5a6a5e', .015, .8, bottom=True); [b.box((x + .12, 1.65 + k * .1, 1.29), (x + .58, 1.7 + k * .1, 1.305), 'plain', '2c342e', .002, bottom=True) for k in range(4)]
    b.add([(.12, 1.05, 1.3), (.62, 1.05, 1.3), (.37, 1.48, 1.3)], [(0, 0, 1)] * 3, [(0, 0), (1, 0), (0, 1)], [(0, 1, 2)], NP, 'e0b83a'); b.add([(.4, 1.38, 1.306), (.29, 1.22, 1.306), (.38, 1.22, 1.306), (.33, 1.09, 1.306), (.46, 1.27, 1.306), (.38, 1.27, 1.306)], [(0, 0, 1)] * 6, [(0, 0)] * 6, [(0, 1, 2), (0, 2, 5), (5, 2, 3), (5, 3, 4)], 'plain', '1a1a1a'); text(b, 'НЕ ВЛЕЗАЙ', 1.12, 1.55, 1.27, .15, NP, 'c83a24', .01) if 0 else text(b, 'УБЬЁТ', -.37, 1.12, 1.292, .17, NP, 'f4ece0', .012)
    for x in (-.8, 0, .8): b.lathe([(0, 0)], 'plain') if 0 else b.cyl((x, 2.88, -.9), (x, 3.25, -.9), .06, .04, 8, NP, 'b8a890')
    b.meta = dict(box=[3.2, 2.6]); b.done('trafo')
    b = B(); b.box((-1.5, 0, -1.5), (1.5, .24, -1.38), 'planks', 'b8483a', .02); b.box((-1.5, 0, 1.38), (1.5, .24, 1.5), 'planks', '3f6a8a', .02); b.box((-1.5, 0, -1.38), (-1.38, .24, 1.38), 'planks', 'd8a83a', .02); b.box((1.38, 0, -1.38), (1.5, .24, 1.38), 'planks', '5a8a4a', .02); b.patch((-1.38, .12, 1.38), (2.76, 0, 0), (0, 0, -2.76), 'plaster', 'd8b47a', .5)      # песочница-грибок
    b.cyl((0, .1, 0), (0, 2.1, 0), .06, seg=9, layer='planks', col='e0d8c4'); b.lathe([(1.15, 1.95), (1.05, 2.12), (.7, 2.4), (.3, 2.55), (0, 2.6)], NP, 'b83a2c', 20); b.lathe([(0, 2.02), (1.15, 1.95)], NP, 'e8dcc4', 20)
    for i in range(7): a = i * .9 + .3; r_ = .45 + .32 * (i % 2); y = 2.6 - .3 * (r_ / 1.0) ** 1.6; b.cyl((r_ * cos(a), y - .09, r_ * sin(a)), (r_ * 1.02 * cos(a), y - .005, r_ * 1.02 * sin(a)), .1, seg=9, layer=NP, col='f0ece0')
    b.lathe([(.09, .12), (.12, .32), (.115, .32), (.08, .14)], NP, '3a7ab8', 9) if 0 else None
    with b.at(.8, .12, .7, 30): b.lathe([(.09, 0), (.13, .2), (.115, .2), (.08, .02)], NP, '3a7ab8', 10)
    b.meta = dict(box=[3., 3.]); b.done('sandpit')
    b = B()      # гаражи-ракушки в ряд
    for i, (c, op) in enumerate((('7a8a94', 0), ('8a5a44', 1), ('5a7060', 0))):
        x = -3.3 + i * 3.3; W = 1.55; b.box((x - W, 0, -2.6), (x - W + .06, 2.2, 2.4), 'corrug', c, .01, 1); b.box((x + W - .06, 0, -2.6), (x + W, 2.2, 2.4), 'corrug', c, .01, 1); b.box((x - W, 0, -2.6), (x + W, 2.2, -2.54), 'corrug', c, .01, 1)
        for q in (1, -1): b.patch((x - W * 1.05 * q, 2.18, 2.6 * q if 0 else (2.5 if q > 0 else -2.7)), (W * 2.1 * q, 0, 0), (0, .4, -2.6 * q), 'corrug', c, 1, both=True)
        for zz, n in ((2.4, 1), (-2.6, -1)): b.add([(x - W, 2.18, zz), (x + W, 2.18, zz), (x, 2.2, zz)], [(0, 0, n)] * 3, [(0, 0), (1, 0), (0, 1)], [(0, 1, 2) if n > 0 else (0, 2, 1)], 'corrug', c)
        if op:
            with b.at(x - W + .05, 0, 2.42, -110): b.box((0, .05, -.03), (1.45, 2.12, .03), 'corrug', c, .01, .8)
            with b.at(x + W - .05, 0, 2.42, 100): b.box((-1.45, .05, -.03), (0, 2.12, .03), 'corrug', c, .01, .8)
            for k in range(3):
                with b.at(x + .7, k * .22, -1.6): b.lathe([(.2, .02), (.33, .02), (.36, .1), (.33, .2), (.2, .2), (.2, .02)], 'plain', '222224', 16)
            b.box((x - 1.3, 0, -2.4), (x - .2, .9, -1.9), 'planks', '8a6a48', .02)
        else:
            for q in (-1, 1): b.box((x + (q - 1) * .73 + .01, .05, 2.4), (x + (q + 1) * .73 - .01, 2.12, 2.46), 'corrug', c, .012, .8, bottom=True)
            b.box((x - .1, 1., 2.46), (x + .1, 1.2, 2.52), 'rust', 'b0a890', .02, bottom=True)
    text(b, 'ТУТ НИЧЕГО НЕТ', -3.3, 1.45, 2.47, .24, NP, 'e8e0cc', .01); b.meta = dict(box=[9.7, 5.]); b.done('garages')

# ================= ТРАМВАЙНАЯ ЛИНИЯ: рельсы вдоль z, ось пути x = 0 =================
def tramline():
    b = B(); H = 6.
    for i in range(12):      # плиты между рельсами; часть просела
        z = -H + i; q = R.uniform(-.006, .006); b.box((-1.16, -.03, z + .02), (1.16, .026 + q, z + .98), 'slabs', R.choice(('8a857a', '7c786e', '938d80')), .01, 1.4)
    for s in (1, -1):
        x = s * .76; b.box((x - .11, -.03, -H), (x + .11, .032, H), 'plain', '1c1e20', .004); b.box((x - .045, .0, -H), (x + .045, .062, H), 'rust', 'a8a49c', .008); b.box((x - s * .085 - .012, .0, -H), (x - s * .085 + .012, .05, H), 'rust', '7a746c', .004)
    b.meta = dict(noground=1); b.done('tramrail')
    b = B(); W_ = 5.3         # столб стоит в x = 0, рука тянется в +x до оси пути
    b.cyl((0, 0, 0), (0, .5, 0), .16, seg=14, layer='concrete', col='9a968c'); b.cyl((0, .4, 0), (0, 5.3, 0), .085, .06, seg=12, layer='paint', col='4a5a52'); b.cyl((0, 5.3, 0), (0, 5.42, 0), .08, .02, seg=12, layer='paint', col='4a5a52')
    b.tube([(0, 4.42, 0), (W_ + .3, 4.42, 0)], .034, 7, 'paint', '4a5a52'); b.tube([(0, 5.2, 0), (W_ * .72, 4.46, 0)], .016, 5, 'rust', '6a6a66'); b.tube([(0, 3.9, 0), (.9, 4.4, 0)], .024, 6, 'paint', '4a5a52')
    for x in (W_, .55): b.cyl((x, 4.06, 0), (x, 4.42, 0), .014, seg=6, layer='rust', col='5a5a58'); [b.cyl((x, 4.14 + k * .07, 0), (x, 4.18 + k * .07, 0), .05, seg=10, layer='tiles', col='d8dcd4') for k in range(3)]
    b.box((-.02, 1.7, .08), (.24, 2.05, .11), 'paint', 'd8b83a', .006, bottom=True); b.meta = dict(r=.2); b.done('trampole')
    b = B(); GL = '6a8a92'    # павильон: открыт в +z
    b.box((-1.9, 0, -.85), (1.9, .1, .85), 'concrete', '8f8a80', .02)
    for x in (-1.75, 1.75):
        for z in (-.72, .62): b.box((x - .04, .1, z - .04), (x + .04, 2.42, z + .04), 'paint', 'b8362a', .01)
        b.box((x - .012, .35, -.66), (x + .012, 2.1, .56 if x < 0 else -.1), GLASS, GL, .003)
    b.box((-1.7, .35, -.735), (-.1, 2.1, -.71), GLASS, GL, .003); b.box((-1.9, 2.42, -.92), (1.9, 2.52, .92), 'paint', 'e4d8b8', .02, bottom=True); b.box((-1.95, 2.36, .88), (1.95, 2.66, .94), 'paint', 'b8362a', .012, bottom=True); text(b, 'ТРАМВАЙ 13', 0, 2.43, .945, .2, 'paint', 'fff0d0', .006)
    b.box((.1, .7, -.74), (1.6, 1.9, -.7), 'paint', 'd8d0b8', .006, bottom=True); [b.box((.25, 1.65 - k * .16, -.695), (.25 + R.uniform(.6, 1.2), 1.7 - k * .16, -.69), 'plain', INK, .001) for k in range(6)]
    [b.box((-1.5, .5, -.58 + k * .16), (.2, .54, -.46 + k * .16), 'planks', 'a07a4c', .008, bottom=True) for k in range(3)]; [b.box((x - .03, .1, -.55), (x + .03, .5, -.12), 'rust', '3a3c3e', .008) for x in (-1.3, 0)]
    b.cyl((1.4, .1, .3), (1.4, .72, .3), .17, .2, seg=14, layer='rust', col='5a6a5c'); b.meta = dict(box=[3.9, 1.8]); b.done('tramstop')

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear(); Bld.__init__, Bld.shell = FL.init, FL.shell; H = [f() for f in (pharm, bakery, post, cinema, stalin)]; Bld.__init__, Bld.shell = FL.i0, FL.sh0
    for o in H: FL.storey(o); FL.dress(o)
    for f in (blades, street, yards, tramline): f(); print('OK', f.__name__, len(kit.OUT))
    if 'only' in a: kit.OUT[:] = [q for q in kit.OUT if q[0] in a]
    bake_and_save(a[0], 'fast' in a)
