# Восьмой набор: мегаполис (небоскрёбы, метро, руины), пустыня, море, вулкан, военные и учёные, новое оружие, навеска на машины → 3d/kit8
# blender -b -P tools/blender/metro.py -- C:/zombi-game/game/3d/kit8
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, random
import kit
from kit import *
import buildings as BL, floors as F, town as T
from buildings import Bld, text
from world import post, beam
from beasts import limb
R = random.Random(88); sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians
STEEL, DARK, GUN, OLIVE, CONC = '9aa0a4', '2b2e30', '34383b', '5a6344', 'a8a49a'; WIN = BL.WIN
def one(name, fn, **meta): b = B(); fn(b); b.meta = meta or dict(noground=1); b.done(name)

# ================= НЕБОСКРЁБЫ =================
def ring(b, w, d, y, h, layer, col, out=.0, th=.3): 
    for a, c in (((-w - out, y, d - th), (w + out, y + h, d + out)), ((-w - out, y, -d - out), (w + out, y + h, -d + th)), ((-w - out, y, -d + th), (-w + th, y + h, d - th)), ((w - th, y, -d + th), (w + out, y + h, d - th))): b.box(a, c, layer, col, .03, 2., bottom=True)
def facade(b, w, d, y, h, bays, fr, glass, gone=.12, pier=None, open_=()):
    """Ярус: на каждой стороне bays окон. gone — доля выбитых, open_ — стороны без стены (видны перекрытия)."""
    for s, (L, D, ry) in enumerate(((w, d, 0), (d, w, 90), (w, d, 180), (d, w, 270))):
        if s in open_: continue
        with b.at(0, y, 0, ry):
            n = max(2, round(bays * L / w)); t = 2 * L / n
            for i in range(n):
                x = -L + i * t; q = R.random(); z0 = .35 if glass else .85; z1 = h - .3
                if q > gone: b.patch((x + .06, z0, D - .1), (t - .12, 0, 0), (0, z1 - z0, 0), WIN, (R.random(), .5, 1. if glass else .7), 9)
                else:
                    b.patch((x + .06, z0, D - .7), (t - .12, 0, 0), (0, z1 - z0, 0), 'plain', '0b0c0d', 9)
                    if q < gone * .4: b.add([(x + .06, z0, D - .1), (x + t * .5, z0, D - .1), (x + .06, z0 + (z1 - z0) * .6, D - .1)], [(0, 0, 1)] * 3, [(0, 0), (1, 0), (0, 1)], [(0, 1, 2)], WIN, (.1, .5, 1.))
                if not glass: b.box((x, 0, D - .22), (x + t, z0, D + .02), 'concrete', fr, .015, 2.4, bottom=True)
                b.box((x - .05, 0, D - .16), (x + .05, h, D + (.18 if pier else .05)), 'paint' if glass else 'concrete', pier or fr, .015, 3.)
            b.box((L - .05, 0, D - .16), (L + .05, h, D + .05), 'paint' if glass else 'concrete', pier or fr, .015, 3.)
def rebar(b, x, y, z, n, dx, dz):
    for i in range(n): q = R.uniform(.5, 1.5); p = (x + R.uniform(-1, 1), y, z + R.uniform(-1, 1)); b.tube([p, (p[0] + dx * q * .6, p[1] + R.uniform(-.1, .3), p[2] + dz * q * .6), (p[0] + dx * q, p[1] - R.uniform(0, .7), p[2] + dz * q)], .022, 5, 'rust', 'a8765a')
def slab(b, x0, z0, x1, z1, y, col='b4b0a6'): b.box((x0, y - .14, z0), (x1, y + .14, z1), 'concrete', col, .03, 2.4, bottom=True)
def lobby(s, doors, sides, cols=((-4, 0), (4, 0), (-4, -4.6), (4, -4.6))):
    s.shell(doors, sides, sides, sides)
    for x, z in cols: s.b.box((x - .35, .06, z - .35), (x + .35, s.h, z + .35), 'tiles', 'c8c2b4', .03); s.solid(x - .35, z - .35, x + .35, z + .35)
    s.put(BL.counter, 0, 1.6, 0, 'cash', w=3.4); s.put(BL.sofa, -s.w / 2 + 1.6, 3.4, 90, col='3f4a56'); s.put(BL.sofa, -s.w / 2 + 1.6, .8, 90, col='3f4a56'); s.put(BL.shelf, s.w / 2 - .7, 2.4, 270, 'home'); s.put(BL.locker, s.w / 2 - .5, -1.6, 270, 'tools'); s.put(BL.boxes, 1.8, -s.d / 2 + 1, 0, 'food')
    BL.rug(s, 0, s.d / 2 - 2.6, 4.2, 2.4, '3a4654'); s.slot('bed', -s.w / 2 + 1.3, -s.d / 2 + 1.6, 0, 'home'); s.slot('desk', s.w / 2 - 1.6, -s.d / 2 + .8, 0, 'note'); [s.lamp(x, z) for x in (-s.w * .28, s.w * .28) for z in (-s.d * .25, s.d * .25)]; s.clutter(22, 5)
def crown(b, w, d, y, kind):
    """Верх башни: обвал угла, арматура, антенна."""
    slab(b, -w, -d, w * .45, d, y); slab(b, w * .45, -d, w, -d * .1, y); rebar(b, w * .5, y, d * .5, 14, 1, 1); b.patch((-w + .1, y + .16, d - .1), (w * 1.35, 0, 0), (0, 0, -2 * d + .2), 'tar', 'b0aca4', 2)
    for x, z in ((-w + .3, -d + .3), (w - .3, -d + .3), (-w + .3, d - .3), (-w + .3, 0), (0, -d + .3)): h = R.uniform(1.2, 3.4); b.box((x - .28, y, z - .28), (x + .28, y + h, z + .28), 'concrete', 'b4b0a6', .04); rebar(b, x, y + h, z, 3, R.uniform(-.3, .3), .2)
    for i, (x, z) in enumerate(((-w * .5, -d * .4), (-w * .2, d * .3), (-w * .6, d * .5))):
        with b.at(x, y + .15, z, 90 * i): [BL.ac_unit, BL.vent, BL.hatch][i](b, R)
    if kind: b.cyl((-w * .3, y, -d * .5), (-w * .3, y + 9, -d * .5), .12, .05, 8, 'rust', 'c0504a'); [b.cyl((-w * .3 - .9 + j * .2, y + 3 + j * 1.6, -d * .5), (-w * .3 + .9 - j * .2, y + 3 + j * 1.6, -d * .5), .03, seg=5, layer='rust') for j in range(4)]; b.cyl((-w * .3, y + 9, -d * .5), (-w * .3, y + 9.25, -d * .5), .12, seg=8, layer=RED, col='ff4030')
def tower(name, title, w, d, n, glass, fr, pier, cut, hint=''):
    s = Bld(name, w, d, 4.2, 'concrete' if not glass else 'tiles', fr, 'plaster', 'cfcabd', 'tiles', 'b8b2a6', .3, '7d7a74', title=title, kind='flats'); s.fr = '3a4046' if glass else 'c8c4b8'; s.dc = '3a4046'; nb = 6 if w > 15 else 5; st = w / nb
    wn = lambda L: [(st * (i + .5) * (L / w), 2., .35, 3.6, 'shop' if R.random() > .25 else 'broken') for i in range(nb)]; f = wn(w); m = nb // 2; f[m] = (f[m][0], 2.2, 0, 2.9, 'door'); f[0] = (f[0][0], 1.6, 0, 2.6, 'hole'); lobby(s, f, wn(d))
    b = s.r; W, D, h = w / 2, d / 2, 2.9; y = 4.2; b.box((-1.9, 3.1, D), (1.9, 3.3, D + 2.4), 'concrete', 'b8b4a8', .03, bottom=True) ; [b.cyl((x, .06, D + 2.1), (x, 3.1, D + 2.1), .09, seg=10, layer='paint', col='6a7074') for x in (-1.7, 1.7)]; top = n
    for i in range(n):
        k = cut(i); w1, d1 = W * k[0], D * k[1]; slab(b, -w1 - .12, -d1 - .12, w1 + .12, d1 + .12, y, 'c4c0b4'); wreck = i >= n - 3
        if wreck: facade(b, w1, d1, y + .14, h - .14, nb, fr, glass, .3 + .2 * (i - n + 3), pier, (0,) if i == n - 1 else ()); [b.box((x - .22, y, z - .22), (x + .22, y + h, z + .22), 'concrete', 'aaa69a', .03) for x in (-w1 * .4, w1 * .4) for z in (-d1 * .4, d1 * .4)]
        else: facade(b, w1, d1, y + .14, h - .14, nb, fr, glass, .16, pier)
        if R.random() < .4: BL.ivy(b, w1 + .1, y - 2, -d1 * .5, 4, 3.4, 90, 26, i)
        y += h
    crown(b, W * cut(n - 1)[0], D * cut(n - 1)[1], y, 1); s.b.done(name); s.r.done(name + '_roof'); s.nat = n; F.storey(s); return s
def towers():
    tower('sky1', 'Башня «Вертикаль»', 18, 18, 12, True, '8f9aa0', '5a666c', lambda i: (1, 1))
    tower('sky2', 'Высотка на проспекте', 20, 13, 10, False, 'c2bcae', None, lambda i: (1, 1))
    s = tower('sky3', 'Дом-пароход', 19, 19, 15, False, 'cbbfa4', 'b8ac92', lambda i: (1, 1) if i < 6 else (.78, .78) if i < 11 else (.55, .55))

# ================= РУИНЫ: стены рваные, крыши нет, внутри завалы =================
def ruin(name, w, d, ext, ec, seed):
    R.seed(seed); s = Bld(name, w, d, 3., ext, ec, 'plaster', 'bdb6a6', 'concrete', 'a8a296', .3, title='Разбитый дом', kind='flats'); s.fr = 'c8c2b4'; W, D = w / 2, d / 2; k = lambda: R.choice(['hole', 'broken', 'hole'])
    s.shell([(w * .5, 1.8, 0, 2.6, 'dopen'), (w * .18, 1.5, .8, 2.4, k()), (w * .8, 1.8, .4, 2.5, k())], [(d * .4, 2.6, 0, 3., 'hole')], [(w * .3, 1.4, .8, 2.3, k()), (w * .7, 1.4, .8, 2.3, k())], [(d * .5, 1.4, .8, 2.3, k())]); b = s.r
    for p, q in (((-W, D), (W, D)), ((W, D), (W, -D)), ((W, -D), (-W, -D)), ((-W, -D), (-W, D))):      # рваный верх: столбики разной высоты
        p, q = np.array(p), np.array(q); L = np.linalg.norm(q - p); u = (q - p) / L; n = int(L / .55); a = math.degrees(math.atan2(-u[1], u[0])); h = 1.4
        for i in range(n):
            h = max(0, min(3.4, h + R.uniform(-.8, .75))); c = p + u * (i + .5) * L / n
            if h > .15:
                with b.at(c[0], 3., c[1], a): b.box((-L / n / 2 - .01, 0, 0), (L / n / 2 + .01, h, .3), ext, ec, .02, 1.2)
    slab(b, -W + .3, -D + .3, W * .1, D * .2, 3.1); rebar(b, W * .1, 3.1, -D * .2, 9, 1, .2); rebar(b, -W * .4, 3.1, D * .2, 9, .1, 1); [b.box((x, 3.1, -D + .5), (x + .3, 5.6, -D + .8), 'concrete', 'aaa69a', .03) for x in (-W + .6, 0)]
    s.b.mesh if 0 else None
    for i in range(16): x, z = R.uniform(-W + 1, W - 1), R.uniform(-D + .8, -D * .1); q = R.uniform(.2, .6); s.b.box((x - q, .06, z - q * .7), (x + q, .06 + q * R.uniform(.5, 1.3), z + q * .7), R.choice([ext, 'concrete']), ec, .06)
    s.put(BL.boxes, W - 1.2, D - 1, 180, 'home'); s.put(BL.shelf, -W + .7, 0, 90, 'tools'); s.put(BL.fridge, -W + .8, D - .8, 180, 'food'); s.put(BL.sofa, W * .35, D - 1, 180, col='6a5a4a'); s.slot('bed', W - 1.2, -D + 1.6, 0, 'home'); s.lamp(0, 1); s.clutter(20, seed); BL.ivy(s.b, W + .02, .1, D - .5, 5, 3, 90, 34, seed); BL.ivy(b, -W + 1, 3, D + .05, 5, 2, 0, 26, seed + 1); s.b.done(name); b.done(name + '_roof')
def ruins(): ruin('ruin1', 13, 10, 'brick', 'cfa890', 5); ruin('ruin2', 16, 11, 'plaster', 'cabfa6', 9)

# ================= МЕТРО: павильон наверху, зал и тоннели внизу =================
def letter(b, x, y, z, k=1.):
    P = [(-.55, -.5), (-.42, .5), (0, -.05), (.42, .5), (.55, -.5)]
    with b.at(x, y, z, 0, k): b.tube([(a, c, 0) for a, c in P], .085, 8, RED, 'ff4a34'); b.tube([(a, c, -.25) for a, c in P], .085, 8, RED, 'ff4a34')
def pavilion():
    s = Bld('metro', 9, 7, 3.6, 'slabs', 'c8c0b0', 'tiles', 'd8d2c4', 'tiles', 'a09a90', .3, title='Вход в метро', kind='metro'); s.fr = '6a5a40'; s.dc = '6a4a30'; s.shell([(2.6, 1.6, 0, 2.6, 'dopen'), (6.4, 1.6, 0, 2.6, 'dopen')], [(3.5, 3, .9, 2.9, 'shop')], [], [(3.5, 3, .9, 2.9, 'broken')])
    s.b.box((-1.9, .061, -3.1), (1.9, .075, .2), 'plain', '060708', .002)      # тёмный проём и ступени вниз
    for i in range(7): s.b.box((-1.9, .08 - i * .004, .2 - i * .45), (1.9, .10 - i * .004, .55 - i * .45), 'concrete', ('b8b4a8', '9a968c', '7c786e', '5c5850', '3e3a34', '24211d', '100f0d')[i], .01)
    for x in (-2, 2): s.b.box((x - .09, .06, -3.1), (x + .09, 1.05, .4), 'tiles', 'b8b0a0', .03); s.solid(x - .09, -3.1, x + .09, .4)
    s.b.box((-2, .06, -3.2), (2, 1.05, -3.05), 'tiles', 'b8b0a0', .03); s.put(lambda b: b.box((-.5, 0, -.35), (.5, 1.1, .35), 'paint', '4a6a7a', .05) or b.box((-.35, .7, .35), (.35, 1., .36), LAMP, 'ffd890', .002, bottom=True) or (.5, .35), 3.4, -1.8, 270, 'cash'); s.put(BL.benchseat, -3.5, -1.5, 90); s.lamp(-2.4, 1.6); s.lamp(2.4, 1.6); s.clutter(12, 3); b = s.r
    s.flat(3.6, 0, .4, seed=4); b.lathe([(3.1, 3.7), (3., 4.4), (2.2, 5.2), (0, 5.6)], 'concrete', 'bdb7a8', 22); [b.cyl((x, .06, 4.6), (x, 3.6, 4.6), .24, .2, 14, 'concrete', 'cfc8b8') for x in (-4.1, -1.4, 1.4, 4.1)]; b.box((-4.7, 3.5, 3.4), (4.7, 3.95, 5.), 'concrete', 'c4bdae', .05, bottom=True); letter(b, 0, 4.6, 5.02, .95); b.meta['light'] = [0, 4.4, 5.6]; s.b.done('metro'); b.done('metro_roof')
def rails(b, x0, x1, z):
    b.box((x0, .061, z - 1.5), (x1, .075, z + 1.5), 'gravel', '4a4640', .002); [b.box((x, .07, z - 1.05), (x + .24, .13, z + 1.05), 'planks', '4a3c30', .01) for x in np.arange(x0 + .3, x1 - .3, .75)]; [b.box((x0, .13, z + q - .035), (x1, .24, z + q + .035), 'rust', 'b8a89a', .01, 4, bottom=True) for q in (-.72, .72)]
def coach(b, L=15):
    b.box((-L / 2, .5, -1.25), (L / 2, 3.1, 1.25), 'paint', '3f6a8a', .18, 1.2, bottom=True); b.box((-L / 2 - .01, 1.05, -1.28), (L / 2 + .01, 1.25, 1.28), 'paint', 'd8d4c8', .02, bottom=True); b.box((-L / 2 + .1, 3.05, -1.05), (L / 2 - .1, 3.3, 1.05), 'paint', '8a8f8c', .1, bottom=True)
    for q in (1, -1):
        for i in range(4):
            x = -L / 2 + 2 + i * 3.6; b.box((x - .62, .62, q * 1.24 - .03), (x + .62, 2.75, q * 1.24 + .06), 'plain' if (i + q) % 3 == 0 else 'paint', '0b0c0d' if (i + q) % 3 == 0 else '35586f', .02, bottom=True)
            if i < 3:
                with b.at(x + 1.8, 0, 0, 0 if q > 0 else 180): b.patch((-.85, 1.45, 1.27), (1.7, 0, 0), (0, 1., 0), WIN, (.4, .5, 1.), 9)
    for x in (-L / 2 + 2, L / 2 - 2): [b.cyl((x + e, .42, -1.), (x + e, .42, 1.), .36, seg=16, layer='rust', col='5a5e60') for e in (-.8, .8)]
    for e in (-1, 1): b.box((e * L / 2 - .05, 1.5, -.9), (e * L / 2 + .05, 2.6, .9), 'plain', '14181b', .03, bottom=True); [b.cyl((e * L / 2, .95, z), (e * (L / 2 + .08), .95, z), .13, seg=12, layer=LAMP, col='fff0d0') for z in (-.85, .85)]
def subway():
    w, d = 46, 19; s = Bld('subway', w, d, 5., 'concrete', '6a665c', 'tiles', 'cfc8b8', 'tiles', 'b0a898', .4, title='Станция метро', kind='metro'); W, D = w / 2, d / 2; b = s.b
    s.shell([], [(3.6, 3.2, 0, 4., 'hole'), (w and d - 3.6, 3.2, 0, 4., 'hole')], [], [(3.6, 3.2, 0, 4., 'hole'), (d - 3.6, 3.2, 0, 4., 'hole')]); s.m['doors'] = [[-20.5, 0, 2]]
    for z in (-6.2, 6.2): rails(b, -W + .3, W - .3, z); [b.box((-W + .3, .06, z + q * 1.75 - .12), (W - .3, .4, z + q * 1.75 + .12), 'slabs', 'd8d0b8', .02, 3) for q in ((1,) if z < 0 else (-1,))]
    for x in np.arange(-17, 18, 5.6):      # колонны с арками и светильниками
        for z in (-3.1, 3.1):
            b.box((x - .55, .06, z - .5), (x + .55, .6, z + .5), 'tiles', '7a3f34', .05); b.box((x - .42, .6, z - .38), (x + .42, 4.2, z + .38), 'tiles', 'd8cdb4', .05); b.box((x - .62, 4.2, z - .55), (x + .62, 4.6, z + .55), 'concrete', 'cfc4aa', .06, bottom=True); s.solid(x - .55, z - .5, x + .55, z + .5); sg = 1 if z < 0 else -1
            b.cyl((x, 3.1, z + sg * .4), (x, 3.25, z + sg * .75), .04, seg=8, layer='paint', col='b8903a'); b.lathe
            with b.at(x, 3.35, z + sg * .8): b.lathe([(.04, -.12), (.19, 0), (.2, .16), (.1, .3)], LAMP, 'ffe2a8', 14)
    for x in (-14, -3, 8): s.m['lights'].append([x, 3.6, 0])
    s.m['lights'] += [[18, 3.4, 0], [-20, 3.4, 0]]
    for x in (-8.6, 8.2): s.put(BL.pew, x, .9, 0); s.put(BL.pew, x, -.9, 180)
    for x, ry, c in ((-13.6, 20, '6a5a3a'), (2.6, 200, '4a5a4a'), (14, 95, '6a4438')):      # палатки тех, кто жил внизу
        with b.at(x, .06, 0, ry): [b.patch((-1.1 * q, 0, 1.2 * q), (2.2 * q, 0, 0), (0, 1.5, -1.2 * q), 'fabric', c, 1, both=True) for q in (1, -1)]; [b.cyl((e, 0, 0), (e, 1.55, 0), .03, seg=6, layer='planks') for e in (-1.05, 1.05)]
        s.solid(x - 1.1, -1.1, x + 1.1, 1.1)
    s.put(BL.shelf, -19.4, 3.6, 0, 'tools'); s.put(BL.boxes, 5.4, 2.6, 180, 'food'); s.put(BL.crates, -5.2, -2.6, 0, 'home'); s.put(BL.locker, 19.5, -3.7, 0, 'tools'); s.put(BL.medbed, 17.6, 2.4, 90, 'med'); s.put(BL.table, -10.6, -2.4, 0); s.put(BL.furnace, 11.4, -.4, 0); s.put(BL.counter, 20.4, 1.6, 270, 'cash')
    with b.at(6, 0, -6.2): coach(b)
    s.solid(-1.6, -7.5, 13.6, -4.9); rs = [b.patch((-W + .41, .4, z), (0, 0, 0), (0, 0, 0), 'plain', '000000', 9) for z in ()]
    for q in (-1, 1):      # мозаика и название на путевых стенах
        with b.at(0, 0, q * (D - .42), 0 if q < 0 else 180):
            for i in range(15): x = -19.6 + i * 2.8; b.box((x - 1.2, 1.1, 0), (x + 1.2, 3.4, .05), 'tiles', ('7a3f34', 'b8903a', '3f5f6a')[i % 3], .02, 1.4, bottom=True); b.cyl((x, 2.25, .05), (x, 2.25, .09), .55, seg=24, layer='tiles', col='d8cdb4')
    for i in range(12): b.box((-22.3, i * .24, -1.5 + 0), (-22.3 + .34 + (12 - i) * .1, i * .24 + .24, 1.5), 'concrete', 'a8a294', .01)      # лестница наверх у западной стены
    s.solid(-22.6, -1.5, -21., 1.5); s.clutter(60, 8); r = s.r; r.box((-W, 5., -D), (W, 5.3, D), 'concrete', '4a4842', .05, 4, bottom=True); s.b.done('subway'); r.done('subway_roof')

# ================= ПУСТЫНЯ =================
def adobe():
    s = Bld('adobe', 9, 7.5, 3, 'plaster', 'dcbf92', 'plaster', 'e4cfa8', 'planks', 'b89a72', .34, 'b89c74', title='Глинобитный дом', kind='home'); s.fr = '3f6f7a'; s.dc = '3f6f7a'; s.shell([(3, 1, 0, 2.1, 'door'), (6.6, 1, .95, 2, 'win')], [(3.7, .9, 1, 1.9, 'win')], [(5, .9, 1, 1.9, 'broken')], [(4, .9, 1, 1.9, 'win')]); s.slot('bed', 3.4, -2.2, 0, 'home'); s.slot('stove', -3.7, -3, 0, 'food'); s.slot('desk', -.6, -3, 0, 'note'); s.put(BL.sofa, 2.6, 2.6, 180, col='8a4a34'); s.put(BL.wardrobe, -4., .6, 90, 'home'); s.put(BL.crates, -.8, 2.6, 180, 'tools'); BL.rug(s, .6, .4, 3.4, 2.4, '9a3f2e'); s.lamp(0, 0); s.lamp(3, -1); s.clutter(6); s.flat(3, 0, .5, 'd8c09a', 3); b = s.r
    [b.cyl((x, 2.75, 3.6), (x, 2.75, 4.3), .08, seg=8, layer='bark', col='b89a78') for x in np.arange(-3.9, 4., 1.1)]
    with b.at(2.2, 3.1, -1.6): b.lathe([(1.7, 0), (1.72, .5), (1.3, 1.25), (.6, 1.7), (0, 1.82)], 'plaster', 'e4cfa8', 24)
    for i in range(4): b.patch((-1.9 + i * .9, 2.5, 5.6), (.9, 0, 0), (0, .35, -1.9), 'fabric', ('b8482e', 'e8d8b8')[i % 2], 1, both=True)
    [b.cyl((x, 0, 5.55), (x, 2.5, 5.55), .05, seg=7, layer='bark', col='b89a78') for x in (-1.9, 1.7)]; BL.finish(s, True)
def cactus(b, h, arms):
    def stem(P, r):
        b.tube(P, r, 12, 'plain', '5f7f4a'); b.lathe
        with b.at(*P[-1]): b.lathe([(r, 0), (r * .8, r * .5), (0, r * .75)], 'plain', '6a8a52', 12)
        for i in range(8):
            a = i * pi / 4; b.tube([(p[0] + cos(a) * r, p[1], p[2] + sin(a) * r) for p in P], .02, 4, 'plain', 'a8b888')
    stem([(0, -.1, 0), (0, h * .5, .02), (0, h, 0)], .2)
    for y, a, l in arms: q = (cos(a), sin(a)); stem([(q[0] * .15, y, q[1] * .15), (q[0] * .5, y + .05, q[1] * .5), (q[0] * .62, y + .25, q[1] * .62), (q[0] * .62, y + l, q[1] * .62)], .13)
def palm(b, h, seed):
    q = random.Random(seed); lean = q.uniform(.6, 1.3); P = [(lean * (t * t), h * t, 0) for t in np.linspace(0, 1, 8)]
    for i in range(7): b.cyl(P[i], P[i + 1], .2 - i * .012, .165 - i * .012, 10, 'bark', 'b8a07c')
    x, y = P[-1][:2]
    for i in range(11):
        a = i * 2 * pi / 11 + q.uniform(-.15, .15); L = q.uniform(1.9, 2.6); dr = q.uniform(.5, 1.3); up = q.uniform(.3, .7); pt = [np.array((x + cos(a) * L * t, y + up * sin(t * 2.4) - dr * t * t, sin(a) * L * t)) for t in np.linspace(0, 1, 7)]; sd = np.array((-sin(a), 0, cos(a)))
        for j in range(6):
            w0, w1 = [.42 * sin(pi * (.12 + .82 * t)) for t in (j / 6, (j + 1) / 6)]
            for g in (1, -1): V = [pt[j], pt[j + 1], pt[j + 1] + sd * g * w1 - (0, w1 * .45, 0), pt[j] + sd * g * w0 - (0, w0 * .45, 0)]; N = [(0, 1, 0)] * 4; b.add(V, N, [(0, 0)] * 4, [(0, 1, 2, 3)], 'plain', '6f8f3e' if j % 2 else '7f9f48'); b.add(V, N, [(0, 0)] * 4, [(3, 2, 1, 0)], 'plain', '5f7f36')
    [b.lathe and b.cyl((x + cos(k) * .16, y - .22, sin(k) * .16), (x + cos(k) * .17, y - .02, sin(k) * .17), .1, .07, 9, 'paint', '6a4a2a') for k in (0, 2.1, 4.2)]
def pump(b):
    b.box((-1.1, 0, -3), (1.1, .25, 3), 'concrete', 'a8a294', .05); [beam(b, (q * .8, .2, z), (q * .15, 3.4, .1), .08, 'rust', 'b8683a') for q in (-1, 1) for z in (-1., 1.2)]
    with b.at(0, 3.5, .1, 0, 1, -8): b.box((-.16, -.18, -2.6), (.16, .22, 2.4), 'rust', 'c8783e', .04, bottom=True); b.lathe; b.box((-.18, -.9, 2.3), (.18, .5, 2.9), 'rust', 'b8683a', .16, bottom=True)
    b.cyl((0, .2, 2.75), (0, 3.2, 2.75), .035, seg=7, layer='rust', col='8a8f8c'); b.cyl((0, 0, 2.75), (0, .8, 2.75), .16, seg=12, layer='rust', col='6a6e70'); b.cyl((-.3, 1.1, -2.2), (.3, 1.1, -2.2), .75, seg=22, layer='rust', col='8a5a3a'); [beam(b, (q * .34, 1.1, -2.2), (q * .2, 3.2, -2.4), .05, 'rust', '6a6e70') for q in (-1, 1)]; b.box((-.5, .25, -1.7), (.5, 1.05, -.7), 'rust', '6a7a5a', .06)
def mesa(b, seed, k):
    q = random.Random(seed); y = 0; r = 2.6 * k
    for i in range(6): h = q.uniform(.5, 1.) * k; r2 = r * q.uniform(.82, .97); b.lathe([(r, y), (r * 1.03, y + h * .4), (r2, y + h), (r2 * .9, y + h)], 'gravel', ('c87a4a', 'b8683e', 'd89a68', 'a85a38')[i % 4], 11, False); y += h; r = r2
    b.lathe([(r * .92, y), (r * .5, y + .12), (0, y + .16)], 'gravel', 'd8a878', 11)
def bones(b):
    for i in range(6): x = -1.1 + i * .42; h = .95 - abs(i - 2.5) * .14; [b.tube([(x, .06, 0), (x + .04, h * .7, q * h * .55), (x + .1, h, q * .12)], .04, 7, 'plain', 'e0d6bc') for q in (1, -1)]
    b.tube([(-1.5, .1, 0), (0, .16, .03), (1.6, .1, 0)], .07, 8, 'plain', 'd8ceb4'); limb(b, [(.2, -.1, .1, .12), (.28, .2, .2, .2), (.2, .5, .12, .1), (.14, .75, .06, .05)], 'e4dac0', None, 'plain', 14, x=1.9)
def desert():
    adobe(); one('cactus1', lambda b: cactus(b, 2.8, [(1.1, .3, 1.1), (1.5, 3.3, .8)]), r=.35); one('cactus2', lambda b: cactus(b, 1.7, [(.7, 1.8, .7)]), r=.3); one('palm1', lambda b: palm(b, 5.6, 2), r=.28); one('palm2', lambda b: palm(b, 4.2, 7), r=.26); one('pumpjack', pump, box=[2.2, 6]); one('mesa1', lambda b: mesa(b, 3, 1.), r=2.4); one('mesa2', lambda b: mesa(b, 8, 1.7), r=4.2); one('bones', bones, r=0)

# ================= МОРЕ, ВУЛКАН, ЛУГ =================
def lounge(b): [b.box((-.32, .28 + max(0, -z) * .35, z), (.32, .33 + max(0, -z) * .35, z + .14), 'planks', 'c8a878', .01, bottom=True) for z in np.arange(-.9, .9, .18)]; [b.box((x, 0, z), (x + .05, .3, z + .05), 'planks', 'a88a60', .005) for x in (-.3, .25) for z in (-.5, .7)]; b.cyl((.75, 0, 0), (.75, 2.3, 0), .03, seg=7, layer='planks', col='e8e0d0'); [b.patch((.75, 2.35, 0), (cos(a) * 1.2, -.45, sin(a) * 1.2), (cos(a + pi / 4) * 1.2 - cos(a) * 1.2, 0, sin(a + pi / 4) * 1.2 - sin(a) * 1.2), 'fabric', ('d8482e', 'f0e8d8')[i % 2], 9, both=True) for i, a in enumerate(np.arange(0, 6.2, pi / 4))] if 0 else [b.add([(.75, 2.35, 0), (.75 + cos(a) * 1.25, 1.95, sin(a) * 1.25), (.75 + cos(a + pi / 4) * 1.25, 1.95, sin(a + pi / 4) * 1.25)], [(0, 1, 0)] * 3, [(0, 0), (1, 0), (0, 1)], [(2, 1, 0)], 'fabric', ('d8482e', 'f0e8d8')[i % 2]) for i, a in enumerate(np.arange(0, 6.2, pi / 4))]
def basalt(b, seed):
    q = random.Random(seed)
    for i in range(22): a, r = q.uniform(0, 6.28), q.uniform(0, 1.5); h = (2.6 - r * 1.1) * q.uniform(.7, 1.1); b.cyl((cos(a) * r, -.1, sin(a) * r), (cos(a) * r, h, sin(a) * r), .3, .29, 6, 'gravel', q.choice(['3e3c3e', '4a4648', '2e2c30']))
def fumarole(b): b.lathe([(1.1, 0), (.8, .3), (.42, .62), (.3, .66), (.2, .4), (.0, .2)], 'gravel', '4a4042', 16); b.cyl((0, .3, 0), (0, .34, 0), .22, seg=12, layer=RED, col='ff6a20'); [b.box((cos(a) * .9 - .12, 0, sin(a) * .9 - .12), (cos(a) * .9 + .12, .2, sin(a) * .9 + .12), 'gravel', 'c8b84a', .06) for a in (0, 1.3, 2.9, 4.4)]
def totem(b): b.cyl((0, 0, 0), (0, 3.2, 0), .22, .16, 10, 'bark', '4a3a34'); [b.box((-.5 + i * .06, .9 + i * .75, -.12), (.5 - i * .06, 1.3 + i * .75, .2), 'planks', ('7a2f26', '3a3436', 'a8482c')[i], .05, bottom=True) for i in range(3)]; [b.cyl((q * .2, 1.14 + i * .75, .2), (q * .2, 1.14 + i * .75, .23), .07, seg=9, layer=RED, col='ff7a30') for q in (-1, 1) for i in range(3)]; b.tube([(-.7, 3.3, 0), (-.4, 2.9, 0), (0, 3.1, 0), (.4, 2.9, 0), (.7, 3.3, 0)], .06, 7, 'plain', 'e0d6bc')
def wildfl(b, cols, seed):
    q = random.Random(seed)
    for i in range(26):
        a, r = q.uniform(0, 6.28), q.uniform(0, .75); x, z, h = cos(a) * r, sin(a) * r, q.uniform(.22, .5); b.cyl((x, 0, z), (x + q.uniform(-.05, .05), h, z), .008, .005, 4, 'plain', '5f7f3a', caps=False); c = q.choice(cols)
        for k in range(5): t = k * 1.257; b.add([(x, h, z), (x + cos(t - .35) * .06, h + .02, z + sin(t - .35) * .06), (x + cos(t) * .085, h + .03, z + sin(t) * .085), (x + cos(t + .35) * .06, h + .02, z + sin(t + .35) * .06)], [(0, 1, 0)] * 4, [(0, 0)] * 4, [(3, 2, 1, 0)], 'plain', c)
        b.cyl((x, h, z), (x, h + .03, z), .022, .014, 6, 'plain', 'e8b83a')
def reed(b): [b.tube([(cos(a) * r, 0, sin(a) * r), (cos(a) * r * 1.1, .8, sin(a) * r * 1.1), (cos(a) * r * 1.35, h, sin(a) * r * 1.35)], .012, 4, 'plain', '7a8a4a') or b.cyl((cos(a) * r * 1.35, h - .1, sin(a) * r * 1.35), (cos(a) * r * 1.36, h + .16, sin(a) * r * 1.36), .032, seg=7, layer='plain', col='6a4a2e') for a, r, h in [(R.uniform(0, 6.28), R.uniform(.05, .5), R.uniform(1.2, 1.8)) for _ in range(16)]]
def buoy(b): b.lathe([(.0, -.3), (.55, -.2), (.62, .1), (.4, .3), (.16, 1.3), (.1, 1.4)], 'paint', 'c8402e', 16); b.lathe([(.5, .22), (.52, .28), (.36, .42)], 'paint', 'f0ece0', 16); b.cyl((0, 1.4, 0), (0, 1.62, 0), .09, seg=10, layer=RED, col='ffd060')
def nature():
    one('lounge', lounge, r=.7); one('basalt1', lambda b: basalt(b, 3), r=1.5); one('basalt2', lambda b: basalt(b, 11), r=1.5); one('fumarole', fumarole, r=.9, light=[0, .9, 0]); one('totem', totem, r=.4, light=[0, 1.8, .6]); one('wild1', lambda b: wildfl(b, ['e8e4d8', 'e8c04a', 'f0f0e8'], 3)); one('wild2', lambda b: wildfl(b, ['8a5ac8', 'd86a9a', '5a7ad8'], 6)); one('reed', reed); one('buoy', buoy, r=.6, light=[0, 1.7, 0])

# ================= ВОЕННЫЕ И УЧЁНЫЕ =================
def radar(b): b.box((-1.3, 0, -1.3), (1.3, 1.3, 1.3), 'paint', OLIVE, .08); b.cyl((0, 1.3, 0), (0, 2.5, 0), .25, .2, 14, 'rust', '7a8074'); b.box((-.02, .1, 1.3), (.8, 1.2, 1.34), 'paint', '4a5238', .02)
def dish(b):
    with b.at(0, 3.1, 0, 0, 1, -35):
        P, N, F_ = [], [], []; n, m = 24, 5
        for j in range(m + 1):
            r = 1.9 * j / m
            for i in range(n): a = 2 * pi * i / n; P.append((cos(a) * r, sin(a) * r, .28 * (j / m) ** 2 * 1.9)); N.append((-cos(a) * .4, -sin(a) * .4, .9))
        for j in range(m):
            for i in range(n): k = (i + 1) % n; F_.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
        b.add(P, N, [(p[0], p[1]) for p in P], F_, 'paint', 'd8d8cc'); b.add([(p[0], p[1], p[2] - .03) for p in P], -np.array(N), [(p[0], p[1]) for p in P], [f[::-1] for f in F_], 'paint', '8a9084'); [beam(b, (cos(a) * 1.6, sin(a) * 1.6, .4), (0, 0, 1.5), .025, 'rust', '6a6e70') for a in (.5, 2.6, 4.7)]; b.box((-.1, -.1, 1.4), (.1, .1, 1.65), 'paint', '4a4d50', .02, bottom=True)
def missile(b):
    for z in (-2.2, -.6, 1.4): [b.cyl((q * 1.1, .5, z), (q * .75, .5, z), .5, seg=18, layer='plain', col='1c1c1c') for q in (-1, 1)]
    b.box((-1.05, .75, -3), (1.05, 1.15, 3.2), 'paint', OLIVE, .08, bottom=True); b.box((-1.05, 1.15, 1.7), (1.05, 2.4, 3.2), 'paint', '66704c', .12, bottom=True); b.patch((-.9, 1.65, 3.21), (1.8, 0, 0), (0, .6, 0), WIN, (.1, .5, .8), 9)
    with b.at(0, 1.5, -2.6, 0, 1, -28):
        b.box((-.8, -.1, -.2), (.8, .1, 4.2), 'rust', '5a6048', .03, bottom=True)
        for x in (-.42, .42): b.lathe; b.cyl((x, .42, -.2), (x, .42, 3.6), .3, seg=16, layer='paint', col='d8d6c8'); b.cyl((x, .42, 3.6), (x, .42, 4.5), .3, .03, 16, 'paint', 'c2482a'); [b.box((x - .02 + cos(a) * .3, .42 + sin(a) * .3 - .02, -.2), (x + .02 + cos(a) * .62, .42 + sin(a) * .62 + .02, .35), 'paint', '8a8f84', .01, bottom=True) for a in (.8, 2.35, 3.9, 5.5)]
def tentmil(b):
    n = 12
    for i in range(n): a0, a1 = pi * i / n, pi * (i + 1) / n; b.patch((cos(a0) * 2.3, sin(a0) * 2.2, 3.4), (0, 0, -6.8), ((cos(a1) - cos(a0)) * 2.3, (sin(a1) - sin(a0)) * 2.2, 0), 'fabric', '66704c', 1.2, both=True)
    P = [(cos(pi * i / n) * 2.3, sin(pi * i / n) * 2.2, -3.4) for i in range(n + 1)]; b.add(P, [(0, 0, -1)] * (n + 1), [(p[0], p[1]) for p in P], [tuple(range(n + 1))[::-1]] if 0 else [tuple(range(n + 1))], 'fabric', '5a6344'); b.box((-2.3, .01, -3.4), (2.3, .05, 3.4), 'planks', '8a7a5a', .01); [b.box((x, .05, z), (x + .75, .5, z + 1.8), 'fabric', '4a5238', .06) for x in (-2, 1.25) for z in (-3, -.8)]; b.box((-.5, .05, -2.9), (.5, .75, -2.2), 'paint', '4b5038', .03); b.cyl((0, 2.05, 0), (0, 1.85, 0), .1, seg=10, layer=LAMP, col='ffe0a8')
def pod(b):
    b.lathe([(2.1, 0), (2.15, .5), (1.85, 1.35), (1.1, 1.95), (0, 2.15)], 'paint', 'e4e6e2', 26); b.cyl((0, .5, 2.0), (0, .5, 2.75), .85, seg=20, layer='paint', col='c8ccca') ; b.cyl((0, .55, 2.75), (0, .55, 2.78), .68, seg=18, layer=WIN, col=(.95, .5, 1.)); [b.cyl((cos(a) * 1.93, 1.05, sin(a) * 1.93), (cos(a) * 1.98, 1.07, sin(a) * 1.98), .3, seg=16, layer=WIN, col=(.92, .5, 1.)) for a in (0, pi, 3.9, 5.5)]; b.lathe([(2.17, .62), (2.2, .72), (2.12, .82)], 'paint', 'e07a2a', 26); b.cyl((.8, 1.8, -.4), (.8, 3.3, -.4), .025, seg=5, layer='rust'); b.cyl((.8, 3.3, -.4), (.8, 3.4, -.4), .06, seg=8, layer=RED, col='40ffb0')
def tank_sp(b): b.cyl((0, .1, 0), (0, .35, 0), .55, seg=18, layer='rust', col='5a6466'); b.cyl((0, .35, 0), (0, 1.9, 0), .44, seg=20, layer=LAMP, col='66d8a0'); b.cyl((0, 1.9, 0), (0, 2.2, 0), .55, .4, 18, 'rust', '5a6466'); limb(b, [(.6, 0, .12, .1), (1., 0, .2, .16), (1.4, .0, .14, .13), (1.66, .02, .12, .13)], '5a7a5a', None, 'plain', 12) if 0 else [b.tube([(sin(k) * .2, .5, cos(k) * .2), (sin(k + 1) * .26, 1.1, cos(k + 1) * .26), (sin(k + 2.2) * .12, 1.75, cos(k + 2.2) * .12)], .05, 7, 'plain', '3a5a44') for k in (0, 2, 4.1)]
def hats():
    def hood(b):
        with b.at(0, .1, .0): b.lathe([(.12, -.17), (.145, -.08), (.155, .03), (.13, .12), (.06, .175), (0, .185)], 'fabric', 'e0b83a', 18)
        b.box((-.085, .045, .115), (.085, .17, .16), WIN, (.95, .5, 1.), .03, .2, bottom=True); b.cyl((-.05, .0, .13), (-.06, -.02, .2), .036, seg=12, layer='paint', col='2b2e30'); b.cyl((.05, .0, .13), (.06, -.02, .2), .036, seg=12, layer='paint', col='2b2e30')
    one('z_hood', hood); one('z_beret', lambda b: b.lathe([(.115, .13), (.15, .15), (.145, .19), (.08, .22), (0, .222)], 'fabric', '7a2f2c', 18))
    def nvg(b): b.lathe([(.125, .07), (.138, .1), (.13, .17), (.07, .225), (0, .235)], 'paint', '4b5038', 18); [b.cyl((q * .035, .1, .13), (q * .035, .1, .21), .024, seg=10, layer='paint', col='1c1e20') for q in (-1, 1)]; b.cyl((-.035, .1, .211), (-.035, .1, .214), .02, seg=10, layer=LAMP, col='70ff90'); b.cyl((.035, .1, .211), (.035, .1, .214), .02, seg=10, layer=LAMP, col='70ff90')
    one('z_nvg', nvg)
def army(): one('radar', radar, box=[2.6, 2.6], **{'with': ['radar_v']}); one('radar_v', dish); one('missile', missile, box=[2.3, 6.6]); one('tentmil', tentmil, box=[4.6, 6.8]); one('pod', pod, r=2.2, light=[0, 1.6, 2.6]); one('specimen', tank_sp, r=.55, light=[0, 1.4, .7]); hats()

# ================= ОРУЖИЕ: ствол вдоль +Z, рукоять в нуле =================
def grip(b, col='2b2420', z=0): b.box((-.017, -.12, z - .035), (.017, .01, z + .02), 'planks', col, .01, bottom=True)
def guns():
    def revolver(b): grip(b, '6a4228', -.02); b.box((-.014, .0, -.05), (.014, .06, .07), 'rust', '8a9094', .008, bottom=True); b.cyl((0, .035, .0), (0, .035, .06), .028, seg=12, layer='rust', col='a0a6aa'); b.cyl((0, .048, .06), (0, .048, .24), .012, seg=9, layer='rust', col='a8aeb2'); b.box((-.006, .06, .06), (.006, .075, .23), 'rust', '8a9094', .003, bottom=True)
    def lmg(b): grip(b, DARK); b.box((-.03, 0, -.12), (.03, .09, .34), 'paint', GUN, .012, bottom=True); b.cyl((0, .06, .34), (0, .06, .88), .018, seg=9, layer='rust', col='5a5e60'); b.cyl((0, .06, .4), (0, .06, .62), .03, seg=9, layer='paint', col=GUN); b.box((-.075, -.16, .08), (.03, .0, .22), 'paint', OLIVE, .015, bottom=True); b.box((-.025, -.03, -.4), (.025, .07, -.12), 'paint', DARK, .02, bottom=True); [b.cyl((q * .02, .03, .7), (q * .14, -.18, .8), .009, seg=6, layer='rust') for q in (-1, 1)]; b.tube([(0, .1, .0), (0, .15, .05), (0, .15, .15), (0, .1, .2)], .01, 6, 'paint', DARK)
    def mini(b): grip(b, DARK, -.05); b.box((-.06, -.03, -.22), (.06, .1, .16), 'paint', OLIVE, .03, bottom=True); b.cyl((0, .03, .16), (0, .03, .26), .07, seg=14, layer='rust', col='5a5e60'); [b.cyl((cos(a) * .042, .03 + sin(a) * .042, .24), (cos(a) * .042, .03 + sin(a) * .042, .82), .013, seg=8, layer='rust', col='8a9094') for a in np.arange(0, 6.2, pi / 3)]; [b.cyl((0, .03, z), (0, .03, z + .025), .064, seg=14, layer='rust', col='5a5e60') for z in (.48, .78)]; b.tube([(-.05, .09, .1), (-.03, .2, .06), (.03, .2, -.06), (.05, .09, -.1)], .014, 7, 'paint', DARK); b.cyl((-.1, -.06, -.1), (.1, -.06, -.1), .07, seg=14, layer='paint', col='4b5038')
    def rpg(b): grip(b, '6a4228'); grip(b, '6a4228', .2); b.cyl((0, .06, -.5), (0, .06, .55), .032, seg=12, layer='paint', col=OLIVE); b.cyl((0, .06, -.2), (0, .06, .15), .042, seg=12, layer='planks', col='7a5232'); b.cyl((0, .06, -.62), (0, .06, -.5), .06, .034, 12, 'rust', '5a5e60'); b.lathe; b.cyl((0, .06, .55), (0, .06, .7), .034, .07, 14, 'paint', '6a7444'); b.cyl((0, .06, .7), (0, .06, .95), .07, .012, 14, 'paint', '6a7444'); b.box((-.05, .09, .02), (-.03, .15, .12), 'paint', DARK, .005, bottom=True)
    def tesla(b): grip(b, DARK); b.box((-.03, .0, -.2), (.03, .09, .25), 'paint', 'd8d8cc', .02, bottom=True); [b.lathe and b.cyl((0, .045, z), (0, .045, z + .02), .055, seg=16, layer='rust', col='c8803a') for z in np.arange(.28, .58, .05)]; b.cyl((0, .045, .25), (0, .045, .62), .022, seg=10, layer=LAMP, col='66d0ff'); [b.tube([(cos(a) * .02, .045 + sin(a) * .02, .6), (cos(a) * .07, .045 + sin(a) * .07, .7), (cos(a) * .015, .045 + sin(a) * .015, .8)], .007, 6, 'rust', 'c0c4c4') for a in (.5, 2.6, 4.7)]; b.cyl((-.045, .06, -.05), (.045, .06, -.05), .035, seg=12, layer=LAMP, col='66d0ff')
    def saw(b): b.box((-.06, -.06, -.16), (.06, .12, .14), 'paint', 'd86a2a', .03, bottom=True); b.tube([(-.05, .12, .1), (-.05, .2, .06), (.05, .2, .06), (.05, .12, .1)], .012, 7, 'paint', DARK); b.tube([(0, .1, -.16), (0, .06, -.28), (0, -.04, -.26), (0, -.04, -.16)], .016, 7, 'paint', DARK); b.box((-.008, -.01, .14), (.008, .08, .72), 'rust', 'b8bcbc', .02, bottom=True); [b.box((-.013, y, z), (.013, y + .02, z + .025), 'rust', '4a4d50', .004, bottom=True) for z in np.arange(.15, .72, .045) for y in (-.022, .076)]
    def scythe(b): b.tube([(0, -.55, .02), (0, .2, -.03), (0, .95, .03)], .017, 8, 'planks', 'a88860'); b.tube([(0, .95, .03), (0, 1.0, .25), (0, .9, .52), (0, .72, .7)], .008, 5, 'rust', '6a6e70'); P = [(0, .97, .04), (0, 1.02, .25), (0, .93, .52), (0, .72, .72), (0, .84, .5), (0, .91, .25), (0, .88, .04)]; b.add(P, [(1, 0, 0)] * 7, [(p[2], p[1]) for p in P], [(0, 1, 5, 6), (1, 2, 4, 5), (2, 3, 4)], 'rust', 'd0d4d4'); b.add(P, [(-1, 0, 0)] * 7, [(p[2], p[1]) for p in P], [(6, 5, 1, 0), (5, 4, 2, 1), (4, 3, 2)], 'rust', 'd0d4d4')
    def molotov(b): b.lathe([(0, -.1), (.034, -.1), (.036, .02), (.014, .07), (.014, .12)], 'paint', '6a8a5a', 12); b.box((-.012, .11, -.012), (.014, .19, .014), 'fabric', 'e0d8c4', .006, bottom=True); b.cyl((0, .18, 0), (0, .22, 0), .014, .002, 7, LAMP, 'ff8a30')
    def mine(b): b.lathe([(.18, 0), (.19, .03), (.17, .07), (.07, .085), (.06, .1), (0, .1)], 'paint', OLIVE, 20); b.cyl((0, .1, 0), (0, .115, 0), .03, seg=10, layer=RED, col='ff4030')
    def dmr(b): grip(b, DARK); b.box((-.022, 0, -.1), (.022, .08, .3), 'paint', 'a89a72', .012, bottom=True); b.box((-.02, -.05, -.42), (.02, .06, -.1), 'paint', 'a89a72', .02, bottom=True); b.cyl((0, .05, .3), (0, .05, .78), .014, seg=9, layer='rust', col='3a3d40'); b.box((-.02, -.12, .06), (.02, .0, .13), 'paint', DARK, .008, bottom=True); b.cyl((0, .115, .0), (0, .115, .2), .02, seg=12, layer='paint', col=DARK); b.cyl((0, .05, .76), (0, .05, .92), .024, seg=10, layer='paint', col=DARK)
    for n, f in dict(revolver=revolver, lmg=lmg, minigun=mini, rpg=rpg, tesla=tesla, chainsaw=saw, scythe=scythe, molotov=molotov, dmr=dmr).items(): one('w_' + n, f)
    one('landmine', mine, r=0)

# ================= НАВЕСКА НА МАШИНЫ =================
def mods():
    def ringm(b): b.cyl((0, 0, 0), (0, .28, 0), .24, .18, 16, 'paint', DARK)
    def m_auto(b): ringm(b); [b.box((x - .06, .3, -.3), (x + .06, .46, .2), 'paint', GUN, .02, bottom=True) or b.cyl((x, .4, .2), (x, .4, .85), .02, seg=8, layer='rust', col='5a5e60') or b.box((x - .05, .12, -.05), (x + .05, .3, .1), 'paint', OLIVE, .015, bottom=True) for x in (-.18, .18)]; b.box((-.12, .28, -.2), (.12, .4, 0), 'rust', '5a5e60', .02, bottom=True); b.cyl((0, .5, -.05), (0, .5, .1), .05, seg=12, layer=RED, col='ff4030')
    def m_mini(b): ringm(b); b.box((-.16, .3, -.4), (.16, .56, .15), 'paint', OLIVE, .04, bottom=True); [b.cyl((cos(a) * .075, .43 + sin(a) * .075, .12), (cos(a) * .075, .43 + sin(a) * .075, 1.05), .022, seg=8, layer='rust', col='8a9094') for a in np.arange(0, 6.2, pi / 3)]; [b.cyl((0, .43, z), (0, .43, z + .05), .115, seg=16, layer='rust', col='5a5e60') for z in (.14, .55, .98)]; b.box((.18, .28, -.3), (.48, .62, .05), 'paint', '4b5038', .03, bottom=True)
    def m_flame(b): ringm(b); b.cyl((0, .42, -.3), (0, .42, .7), .06, seg=12, layer='rust', col='6a6e70'); b.cyl((0, .42, .68), (0, .42, .95), .07, .11, 14, 'rust', '3a3d40'); b.cyl((0, .36, .9), (0, .36, .96), .025, seg=8, layer=LAMP, col='ff8030'); [b.cyl((q * .26, .3, -.55), (q * .26, .3, .1), .12, seg=14, layer='paint', col='c2482a') for q in (-1, 1)]
    def m_rocket(b):
        ringm(b); b.box((-.42, .32, -.45), (.42, .82, .45), 'paint', OLIVE, .04, bottom=True)
        for i in range(4):
            for j in range(2): x, y = -.3 + i * .2, .45 + j * .24; b.cyl((x, y, .44), (x, y, .47), .085, seg=14, layer='plain', col='101214'); b.cyl((x, y, .3), (x, y, .52), .06, .01, 12, 'paint', 'c2482a')
    def m_cage(b): [b.cyl((.0, .78, z), (.0, 1.42, z), .02, seg=7, layer='rust', col='6a6e70') for z in np.arange(-.9, 1., .22)]; [b.cyl((0, y, -.95), (0, y, .95), .025, seg=7, layer='rust', col='5a5e60') for y in (.78, 1.1, 1.42)]
    def m_heavy(b): b.box((0, .22, -1.15), (.11, .95, 1.15), 'corrug', '5a6048', .03, .7, bottom=True); b.box((.1, .34, -.95), (.18, .82, -.1), 'rust', '6a7054', .03, bottom=True); b.box((.1, .34, .1), (.18, .82, .95), 'rust', '6a7054', .03, bottom=True); [b.cyl((.17, y, z), (.21, y, z), .03, seg=7, layer='rust', col='c0c0bc') for y in (.4, .76) for z in (-.86, -.2, .2, .86)]
    def m_lights(b): b.cyl((-.62, .1, 0), (.62, .1, 0), .03, seg=8, layer='rust', col='3a3d40'); [b.cyl((x, .17, -.05), (x, .17, .07), .1, .115, 16, 'paint', DARK) or b.cyl((x, .17, .07), (x, .17, .08), .1, seg=16, layer=LAMP, col='fff2d0') for x in (-.48, -.16, .16, .48)]
    def m_blade(b): [b.cyl((0, sin(a) * .16, cos(a) * .16), (.34, sin(a) * .05, cos(a) * .05), .03, .006, 7, 'rust', 'b8bcbc') for a in np.arange(0, 6.2, pi / 3)]; b.cyl((0, 0, 0), (.05, 0, 0), .2, seg=16, layer='rust', col='5a5e60')
    for f in (m_auto, m_mini, m_flame, m_rocket, m_cage, m_heavy, m_lights, m_blade): one(f.__name__, f)

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; Bld.__init__, Bld.shell = F.i0, F.sh0; kit.OUT.clear()
    for f in (towers, ruins, pavilion, subway, desert, nature, army, guns, mods): f(); print('OK', f.__name__, len(kit.OUT))
    bake_and_save(a[0], 'fast' in a)
