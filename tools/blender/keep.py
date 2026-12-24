# Двадцать второй набор: хозяйство посёлка. Ледник, дровяник, сейф, котельная, мусорная площадка, тачка, чучело, памятник себе, гостевой двор, общий котёл, печатный станок, витрина, клетка, шар, тревога
# blender -b -P tools/blender/keep.py -- C:/zombi-game/game/3d/kit22 [fast] [only имя…]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from express import *
B_ = 'b06a4e'; RD = 'a84030'
def crate(b, x, y, z, w=.5, h=.4, d=.4, col=WD, ry=0):
    with b.at(x, y, z, ry):
        for i in range(3): b.box((-w / 2, .02 + i * h / 3, d / 2 - .02), (w / 2, (i + .88) * h / 3, d / 2), 'planks', col, .006); b.box((-w / 2, .02 + i * h / 3, -d / 2), (w / 2, (i + .88) * h / 3, -d / 2 + .02), 'planks', col, .006); [b.box((s * w / 2 - .01, .02 + i * h / 3, -d / 2), (s * w / 2 + .01, (i + .88) * h / 3, d / 2), 'planks', shade(col), .006) for s in (1, -1)]
        b.box((-w / 2, 0, -d / 2), (w / 2, .03, d / 2), 'planks', shade(col), .006)
def logs(b, x0, x1, z, h, l=.8, r=.075, seed=1):
    q = random.Random(seed); y = r
    while y < h:
        x = x0 + r + q.uniform(0, r)
        while x < x1 - r: k = r * q.uniform(.75, 1.1); b.cyl((x, y, z - l / 2 + q.uniform(-.04, .04)), (x, y, z + l / 2 + q.uniform(-.04, .04)), k, seg=9, layer='bark', col='8a6a4c', caps=False); [b.cyl((x, y, z + s * (l / 2 + .03)), (x, y, z + s * (l / 2 + .055)), k * .96, seg=9, layer='plain', col=q.choice(['d8b684', 'c8a474', 'e0c090'])) for s in (1, -1)]; x += r * 2.05
        y += r * 1.75
def icehouse():
    b = B(); o = blob(1.6, 7, .78, .1, 3, 1.15, 1.0)
    with b.at(0, -.15, -.75): b.mesh(o, lambda c, n, m: ('grass', '8a9a5a'), angle=60)
    bpy.data.objects.remove(o); 
    for s in (1, -1): b.box((s * .95 - .28, 0, .5), (s * .95 + .28, 1.55, 1.75), 'brick', 'b0a496', .04)
    b.box((-1.3, 1.5, .45), (1.3, 1.82, 1.85), 'planks', DK, .03, bottom=True); [b.box((-1.36 + i * .34, 1.8, .4), (-1.05 + i * .34, 1.86, 1.95), 'planks', [WD, shade(WD), DK][i % 3], .012, bottom=True) for i in range(8)]
    for i in range(4): b.box((-.66 + i * .33, .02, 1.35), (-.35 + i * .33, 1.5, 1.42), 'planks', ['6a7a84', '74848c'][i % 2], .01)
    [b.box((-.64, y, 1.42), (.64, y + .1, 1.46), 'rust', '4a4e50', .01) for y in (.3, 1.1)]; loop(b, .08, .0, .015, 'rust', '3a3a3a', 12, 6) if 0 else b.tube([(.38, .8, 1.47), (.38, .8, 1.55), (.38, .68, 1.55), (.38, .68, 1.47)], .016, 7, 'rust', '2a2c2e')
    b.cyl((0, 1.0, -.7), (0, 1.95, -.7), .13, .12, 14, 'rust', '7a7e80'); b.lathe([(0, 2.2), (.24, 2.02), (.22, 1.98), (.12, 1.99)], 'rust', '6a6e70', 14) if 0 else b.cyl((0, 2.02, -.7), (0, 2.16, -.7), .24, .02, 14, 'rust', '6a6e70')
    for x, y, z, k in ((1.75, 0, 1.6, .34), (1.45, 0, 2.0, .28), (1.68, .33, 1.72, .26)): b.box((x - k / 2, y, z - k / 2), (x + k / 2, y + k * .9, z + k / 2), 'plain', 'c4e4f0', .04)
    crate(b, -1.75, 0, 1.6, ry=14); b.box((-.5, 1.56, 1.86), (.5, 1.78, 1.9), 'plain', 'e8f0f0', .01, bottom=True); text(b, 'ЛЕДНИК', 0, 1.6, 1.902, .15, 'plain', '2a5a7a', .005); b.meta = dict(box=[4.0, 4.0]); b.done('icehouse')
def woodshed():
    b = B(); [post(b, x, z, 1.55 if z > 0 else 1.72, .06) for x in (-1.7, 0, 1.7) for z in (-.55, .55)]
    for x0, x1, h, s in ((-1.62, -.08, 1.25, 3), (.08, 1.62, .95, 5)): logs(b, x0, x1, 0, h, .85, .085, s)
    with b.at(0, 1.72, 0, 0, 1, 11): [b.box((-1.95 + i * .39, 0, -.95), (-1.58 + i * .39, .04, .95), 'corrug', ['8a7868', '94806c', '7a6a5c'][i % 3], .006, bottom=True) for i in range(10)]
    b.cyl((2.3, 0, .5), (2.3, .45, .5), .27, .25, 14, 'bark', '7a5c44'); b.cyl((2.3, .45, .5), (2.3, .47, .5), .24, seg=14, layer='planks', col='d8b684')
    with b.at(2.3, .47, .5, 25, 1, 0, 28): b.cyl((0, -.02, 0), (0, .72, 0), .018, seg=8, layer='planks', col='c8a070'); b.box((-.02, -.05, -.05), (.17, .1, .05), 'rust', '7a8084', .02, bottom=True)
    [b.cyl((2.0 + i * .13, .05, 1.0 + (i % 2) * .12), (2.25 + i * .12, .05, 1.25 - (i % 2) * .1), .05, seg=8, layer='bark', col='8a6a4c') for i in range(4)]; b.meta = dict(box=[4.0, 1.9]); b.done('woodshed')
def safe():
    b = B(); b.box((-.95, 0, -.8), (.95, .14, .8), 'concrete', 'a8a69c', .03); b.box((-.62, .14, -.5), (.62, 1.62, .42), 'rust', '4c5a54', .05); b.box((-.54, .24, .42), (.54, 1.52, .5), 'rust', '5c6c64', .03)
    with b.at(.12, .92, .5, 0, 1, 90): loop(b, .17, .07, .02, 'rust', 'c8a850', 20, 7); [b.cyl((0, .07, 0), (.17 * cos(a), .07, .17 * sin(a)), .013, seg=6, layer='rust', col='c8a850') for a in (0, pi * 2 / 3, pi * 4 / 3)]; b.cyl((0, 0, 0), (0, .1, 0), .045, seg=12, layer='rust', col='d8b860')
    b.cyl((-.3, .92, .5), (-.3, .92, .545), .1, seg=20, layer='plain', col='e8e4d8'); b.cyl((-.3, .92, .545), (-.3, .92, .56), .05, seg=14, layer='plain', col='1e2022'); [b.cyl((s * .57, y, .36), (s * .57, y + .16, .36), .035, seg=10, layer='rust', col='3a4440') for s in (-1,) for y in (.35, 1.2)]
    [post(b, x, z, 2.02 if z > 0 else 2.16, .04, DK) for x in (-.88, .88) for z in (-.7, .7)]; 
    with b.at(0, 2.12, 0, 0, 1, 6): [b.box((-1.1 + i * .37, 0, -.95), (-.75 + i * .37, .03, .95), 'corrug', ['6a7a74', '748680'][i % 2], .006, bottom=True) for i in range(6)]
    b.box((-.5, 1.2, .5), (.0, 1.42, .508), 'plain', 'f0e4c4', .002, bottom=True); text(b, 'НЕ ЛЕЗЬ', -.25, 1.27, .509, .1, 'plain', 'a02a1c', .003); [b.box((.7 + i * .02, .15 + i * .05, .3), (.86, .19 + i * .05, .48), 'rust', 'd8b050', .006) for i in range(2)]; b.meta = dict(box=[2.0, 1.7]); b.done('strongbox')
def boiler():
    b = B(); b.box((-1.9, 0, -1.2), (1.9, .16, 1.2), 'concrete', 'a4a298', .03); b.box((-1.8, .16, -1.1), (1.8, 2.3, -.95), 'brick', B_, .02); b.box((-1.8, .16, -1.1), (-1.6, 2.3, .9), 'brick', B_, .02)
    b.cyl((-1.1, 1.05, 0), (1.0, 1.05, 0), .68, seg=26, layer='rust', col='6a5a50'); [b.cyl((x, 1.05, 0), (x + .07, 1.05, 0), .71, seg=26, layer='rust', col='4a4440') for x in (-1.0, -.1, .8)]; [b.box((x - .1, .16, -.5), (x + .1, .5, .5), 'brick', '8a5a48', .02) for x in (-.8, .7)]
    b.cyl((1.0, 1.05, 0), (1.1, 1.05, 0), .6, seg=26, layer='rust', col='5a4e48'); b.box((1.1, .8, -.24), (1.16, 1.2, .24), 'rust', '3a3634', .02, bottom=True); b.box((1.16, .86, -.17), (1.17, 1.1, .17), LAMP, 'ff8a3a', .002, bottom=True); [b.box((1.17, .86 + i * .06, -.17), (1.18, .88 + i * .06, .17), 'rust', '2a2624', .002, bottom=True) for i in range(4)]
    b.cyl((-.5, 1.6, 0), (-.5, 4.3, 0), .19, .16, 16, 'rust', '7a6a60'); [b.cyl((-.5, y, 0), (-.5, y + .06, 0), .215, seg=16, layer='rust', col='5a504a') for y in (2.0, 3.0, 4.0)]; b.cyl((-.5, 4.42, 0), (-.5, 4.6, 0), .3, .03, 16, 'rust', '5a504a'); [b.cyl((-.5 + .14 * cos(a), 4.28, .14 * sin(a)), (-.5 + .14 * cos(a), 4.44, .14 * sin(a)), .012, seg=5, layer='rust', col='4a4440') for a in (0, 2.1, 4.2)]
    for z, y, c in ((.35, 1.55, 'b8bcb8'), (-.35, 1.7, 'a8482e')): b.tube([(.4, y, z), (.4, 2.05, z), (.4, 2.05, 1.05), (.4, .35, 1.12), (1.3, .35, 1.12), (2.3, .35, 1.12)] if z > 0 else [(.1, y, z), (.1, 2.25, z), (.1, 2.25, 1.25), (.1, .6, 1.25), (1.3, .6, 1.25), (2.3, .6, 1.25)], .06, 10, 'rust', c)
    with b.at(.4, 1.1, 1.14, 0, 1, 90): loop(b, .12, .06, .016, 'rust', 'c83a2a', 16, 6); b.cyl((-.12, .06, 0), (.12, .06, 0), .01, seg=5, layer='rust', col='c83a2a'); b.cyl((0, .06, -.12), (0, .06, .12), .01, seg=5, layer='rust', col='c83a2a')
    b.cyl((-.95, 1.35, .62), (-.95, 1.35, .67), .11, seg=20, layer='plain', col='f0ece0'); b.box((-.956, 1.35, .672), (-.944, 1.43, .676), 'plain', 'c02a1c', .001, bottom=True)
    o = blob(.62, 11, .5, .3, 2)
    with b.at(1.75, .1, -.55): b.mesh(o, lambda c, n, m: ('gravel', '2c2a2c'), angle=50)
    bpy.data.objects.remove(o); [b.box((-1.95 + i * .43, 2.3, -1.3), (-1.55 + i * .43, 2.34, .1), 'corrug', ['7a6a5c', '86766a'][i % 2], .006, bottom=True) for i in range(5)]; b.box((-1.75, 1.6, -.94), (-1.72, 2.0, -.2), 'plain', 'e8dcb8', .004) ; b.meta = dict(box=[4.4, 2.7], light=[1.5, 1.0, .2]); b.done('boiler')
def dump():
    b = B(); b.box((-1.9, 0, -1.0), (1.9, .08, 1.0), 'concrete', '9a988e', .02); b.box((-1.9, .08, -1.0), (1.9, 1.35, -.92), 'corrug', '6a8a74', .01); [b.box((s * 1.86 - .04, .08, -1.0), (s * 1.86 + .04, 1.35, .3), 'corrug', '6a8a74', .01) for s in (1, -1)]
    for i, (x, c, tl) in enumerate(((-1.15, '4a7a54', 0), (.0, '3a6a8a', 62), (1.15, 'b88a34', 0))):
        b.lathe([(0, 0)]) if 0 else None; b.box((x - .44, .22, -.6), (x + .44, 1.0, .12), 'rust', c, .05); b.box((x - .5, .96, -.66), (x + .5, 1.03, .18), 'rust', shade(c, .8), .02, bottom=True)
        with b.at(x, 1.03, -.64, 0, 1, -tl * .55): b.box((-.49, 0, 0), (.49, .05, .82), 'rust', shade(c, .9), .02, bottom=True)
        for s in (1, -1): [b.cyl((x + s * .34, .15, z - .03), (x + s * .34, .15, z + .03), .07, seg=12, layer='plain', col='1e1e20') for z in (-.5, .02)]
    for x, z, k, c, s in ((-.6, .62, .3, '26282c', 1), (-.1, .72, .24, '2a2c34', 2), (.65, .6, .33, '1e2024', 3), (.05, -.2, .3, '2e3036', 4)):
        o = blob(k, 30 + s, .85, .22, 2)
        with b.at(x, (.08 if z > 0 else 1.0) + k * .5, z): b.mesh(o, lambda c_, n, m, c=c: ('fabric', c), angle=70); b.cyl((0, k * .7, 0), (.02, k * 1.05, 0), k * .16, k * .3, 7, 'fabric', c)
        bpy.data.objects.remove(o)
    [b.cyl((1.3 + i * .16, .1, .7 + (i % 2) * .14), (1.36 + i * .16, .3, .7 + (i % 2) * .14), .035, .02, 9, 'plain', ['4a8a5a', '8a6a3a', 'c8d0d0'][i]) for i in range(3)]; b.box((-1.78, 1.36, -.96), (-.54, 1.68, -.92), 'plain', 'e8e4d4', .01, bottom=True); text(b, 'НЕ БРОСАЙ МИМО', -1.16, 1.47, -.918, .115, 'plain', '2a4a34', .004); b.meta = dict(box=[3.9, 2.1]); b.done('dump')
def barrow():
    b = B()
    with b.at(-.75, 0, 0, 14):
        b.cyl((-.05, .2, .78), (.05, .2, .78), .2, seg=20, layer='plain', col='222224'); b.cyl((-.06, .2, .78), (.06, .2, .78), .11, seg=16, layer='rust', col='b8b0a0')
        for s in (1, -1): b.tube([(s * .08, .2, .78), (s * .22, .36, .35), (s * .27, .46, -.5), (s * .3, .62, -1.0)], .022, 8, 'rust', '5a7a8a'); b.tube([(s * .24, .4, -.05), (s * .26, .02, -.22), (s * .26, .4, -.42)], .018, 7, 'rust', '5a7a8a'); b.cyl((s * .3, .615, -.98), (s * .31, .67, -1.14), .03, seg=9, layer='plain', col='2a2a2a')
        P = [(-.22, .42, -.42), (.22, .42, -.42), (.2, .42, .3), (-.2, .42, .3)]; Q = [(-.4, .78, -.6), (.4, .78, -.6), (.36, .78, .62), (-.36, .78, .62)]
        for i in range(4): p, q, r_, t = map(np.array, (P[i], P[(i + 1) % 4], Q[(i + 1) % 4], Q[i])); b.add([p, q, r_, t], [norm(np.cross(q - p, t - p))] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'rust', '4a8a6a')
        b.box((-.24, .4, -.44), (.24, .44, .32), 'rust', '4a8a6a', .01, bottom=True); b.tube([(-.4, .78, -.6), (.4, .78, -.6), (.36, .78, .62), (-.36, .78, .62), (-.4, .78, -.6)], .018, 7, 'rust', '3a6a54'); o = blob(.36, 9, .5, .4, 2, .9, 1.4)
        with b.at(0, .74, 0): b.mesh(o, lambda c, n, m: ('gravel', 'a0805c'), angle=40)
        bpy.data.objects.remove(o)
    with b.at(.75, 0, 0, -8):
        for s in (1, -1): b.cyl((s * .62 - .04, .48, .0), (s * .62 + .04, .48, .0), .06, seg=12, layer='rust', col='4a4a4a'); b.tube([(s * .62, .48 + .46 * sin(a), .46 * cos(a)) for a in np.linspace(0, 2 * pi, 25)], .035, 7, 'planks', DK); [b.cyl((s * .62, .48, 0), (s * .62, .48 + .45 * sin(a), .45 * cos(a)), .018, seg=6, layer='planks', col=WD) for a in np.linspace(0, 2 * pi, 9)[:-1]]
        [b.box((-.52 + i * .21, .52, -.85), (-.33 + i * .21, .56, .85), 'planks', [WD, shade(WD)][i % 2], .008, bottom=True) for i in range(5)]
        for s in (1, -1): [b.box((s * .53 - .015, .6 + k * .16, -.85), (s * .53 + .015, .72 + k * .16, .85), 'planks', [WD, shade(WD)][k], .008) for k in range(2)]; [b.box((s * .55 - .02, .5, z - .03), (s * .55 + .02, .92, z + .03), 'planks', DK, .008) for z in (-.8, 0, .8)]; b.box((s * .42 - .025, .5, .8), (s * .42 + .025, .55, 2.0), 'planks', DK, .012, bottom=True)
        b.cyl((-.5, .52, 1.92), (.5, .52, 1.92), .022, seg=8, layer='planks', col=WD); crate(b, -.2, .56, -.45, .5, .4, .5, 'c8a474', 6); crate(b, .22, .56, .3, .44, .35, .5, WD, -5); o = blob(.24, 21, 1.1, .12, 2)
        with b.at(-.22, .74, .35): b.mesh(o, lambda c, n, m: ('fabric', 'c4a878'), angle=70)
        bpy.data.objects.remove(o)
    b.meta = dict(box=[3.0, 2.6]); b.done('barrow')
def scare():
    b = B(); post(b, 0, 0, 2.05, .04); b.cyl((-.85, 1.5, 0), (.85, 1.52, 0), .03, seg=8, layer='planks', col=WD); o = blob(.27, 13, 1.35, .14, 3, 1.05, .8)
    with b.at(0, 1.22, 0): b.mesh(o, lambda c, n, m: ('fabric', '8a4a3a' if int(c[1] * 9) % 2 else '5a4a5a'), angle=70)
    bpy.data.objects.remove(o)
    for s in (1, -1): b.cyl((s * .2, 1.5, 0), (s * .72, 1.5, 0), .1, .085, 12, 'fabric', '8a4a3a'); [b.cyl((s * .72, 1.5, 0), (s * U(.86, .98), 1.5 + U(-.1, .08), U(-.08, .08)), .007, .003, 4, 'planks', 'e0c070') for i in range(9)]
    for i in range(16): a = i / 16 * 2 * pi; b.cyl((.2 * cos(a), .95, .15 * sin(a)), (.27 * cos(a), U(.6, .75), .2 * sin(a)), .012, .003, 4, 'planks', 'd8b868')
    b.lathe([(0, 1.62), (.09, 1.64), (.17, 1.74), (.18, 1.86), (.14, 1.98), (0, 2.02)], 'fabric', 'dcc49a', 18); [b.cyl((s * .06, 1.86, .155), (s * .062, 1.86, .185), .024, seg=10, layer='plain', col='1e1a18') for s in (1, -1)]; b.tube([(-.08, 1.755, .155), (-.04, 1.735, .17), (0, 1.75, .175), (.04, 1.73, .17), (.08, 1.755, .155)], .006, 5, 'plain', '2a1e18')
    b.cyl((0, 1.95, 0), (0, 1.965, 0), .3, .29, 20, 'fabric', '6a5a3a'); b.cyl((0, 1.96, 0), (0, 2.16, 0), .16, .12, 16, 'fabric', '6a5a3a'); b.cyl((0, 1.97, 0), (0, 2.01, 0), .166, seg=16, layer='fabric', col=RD); b.tube([(.6, 1.4, .02), (.62, 1.1, .05), (.6, 1.02, .02)], .006, 5, 'rust', '4a4a4a'); [b.cyl((x, .94, .03), (x, 1.06, .03), .05, seg=12, layer='rust', col='b8bcb8') for x in (.6,)]
    for x, z in ((-.5, .3), (.45, -.3), (.35, .45)): [b.patch((x, .02, z), (.12 * cos(a), .16, .12 * sin(a)), (.07 * -sin(a), .0, .07 * cos(a)), 'plain', '6a9a4a', both=True) for a in np.linspace(0, 5.5, 6)]
    b.meta = dict(box=[1.2, .8]); b.done('scarecrow')
def hero():
    b = B(); b.box((-.9, 0, -.9), (.9, .22, .9), 'slabs', 'b0aca0', .03); b.box((-.7, .22, -.7), (.7, 1.3, .7), 'slabs', 'c4c0b2', .04); b.box((-.78, 1.3, -.78), (.78, 1.44, .78), 'slabs', 'b0aca0', .03); g = '8a7a4a'
    with b.at(0, 1.44, 0):
        for s in (1, -1): b.cyl((s * .13, .06, 0 if s > 0 else -.12), (s * .11, .85, 0), .075, .105, 14, 'paint', g); b.box((s * .13 - .07, 0, -.1 + (0 if s > 0 else -.12)), (s * .13 + .07, .1, .2 + (0 if s > 0 else -.12)), 'paint', g, .04, bottom=True)
        b.lathe([(0, .78), (.18, .8), (.2, .95), (.17, 1.1), (.23, 1.35), (.2, 1.48), (.07, 1.54), (0, 1.55)], 'paint', g, 20); b.cyl((0, 1.5, 0), (0, 1.62, 0), .06, seg=12, layer='rust', col=g); b.lathe([(0, 1.6), (.08, 1.62), (.115, 1.72), (.12, 1.82), (.08, 1.92), (0, 1.95)], 'paint', g, 18); b.box((-.1, 1.8, -.12), (.1, 1.96, .02), 'paint', shade(g), .05, bottom=True); b.box((-.018, 1.72, .1), (.018, 1.79, .15), 'paint', g, .012, bottom=True)
        b.tube([(.22, 1.42, 0), (.42, 1.62, .1), (.55, 1.98, .26)], .058, 10, 'paint', g); b.cyl((.55, 1.98, .26), (.58, 2.08, .3), .05, .035, 9, 'paint', g); b.tube([(-.22, 1.42, 0), (-.42, 1.15, .02), (-.2, .98, .14)], .058, 10, 'paint', g)
        with b.at(.58, 2.1, .3, 0, 1, 25): b.cyl((0, -.1, 0), (0, .3, 0), .016, seg=8, layer='rust', col=g); b.lathe([(0, .3), (.07, .33), (.1, .4), (.085, .42), (0, .4)], 'paint', g, 14)
        [b.patch((-.2 + i * .1, 1.42, -.2), (.1, 0, -.02), (U(-.05, .05), -1.1, -.22 - U(0, .08)), 'paint', shade(g, .8), both=True) for i in range(4)]
    b.box((-.5, .6, .7), (.5, 1.05, .715), 'paint', 'c8a850', .004, bottom=True); text(b, 'СПАСИТЕЛЮ', 0, .86, .717, .11, 'rust', '3a2a1a', .004); text(b, 'ОТ СПАСИТЕЛЯ', 0, .7, .717, .09, 'rust', '3a2a1a', .004); [b.cyl((s * .6, .22, .8), (s * .6, .42, .8), .06, .08, 12, 'plain', 'b8644a') for s in (1, -1)]; [blobs(b, s * .6, .5, .8, .13, 50 + s) for s in (1, -1)]
    b.meta = dict(box=[1.8, 1.8]); b.done('selfie')
def blobs(b, x, y, z, r, seed, col='c84a6a', lay='fabric'):
    o = blob(r, seed, .8, .4, 2)
    with b.at(x, y, z): b.mesh(o, lambda c, n, m: (lay, col if n[1] > .1 or lay != 'fabric' else '5a7a44'), angle=40)
    bpy.data.objects.remove(o)
def inn():
    b = B(); b.box((-2.3, 0, -1.4), (2.3, .14, 1.4), 'planks', DK, .02); [post(b, x, z, 2.3 if z < 0 else 2.0, .07, DK, .1) for x in (-2.2, 0, 2.2) for z in (-1.3, 1.3)]
    for i in range(9): b.box((-2.28 + i * .51, .14, -1.36), (-1.79 + i * .51, 2.2, -1.3), 'planks', [WD, shade(WD), 'b4926a'][i % 3], .01)
    b.box((-2.28, .14, -1.36), (-2.22, 2.1, 1.0), 'planks', WD, .01); [b.box((x, .14, -.62 if x else -.62), (x + .05, 1.6, 1.0), 'planks', shade(WD), .01) for x in (0,)]
    with b.at(0, 2.24, 0, 0, 1, 8): [b.box((-2.6 + i * .435, 0, -1.7), (-2.18 + i * .435, .05, 1.75), 'shingle', ['8a4a3a', '94543f', '7e4436'][i % 3], .01, bottom=True) for i in range(12)]
    for i, (x, c) in enumerate(((-1.95, '5a7a9a'), (.25, 'a8604a'))): bed(b, x, .3, -1.2, c); bed(b, x, 1.15, -1.2, ['6a8a5a', 'b89a4a'][i]); [b.box((x + q - .03, .14, -.62), (x + q + .03, 1.5, -.56), 'planks', DK, .01) for q in (0, 1.75)]
    b.box((-.95, .75, .35), (.95 - .3, .8, .95), 'planks', WD, .012, bottom=True); [b.box((x, .14, .4), (x + .06, .76, .9), 'planks', DK, .01) for x in (-.9, .52)]; candle(b, -.5, .6, .8); bowl(b, .1, .8, .62); b.cyl((.38, .8, .75), (.38, .95, .75), .05, seg=12, layer='plain', col='c8a878')
    b.cyl((2.3, .1, 1.5), (2.3, 2.9, 1.5), .05, seg=9, layer='planks', col=DK); b.cyl((2.3, 2.7, 1.5), (3.05, 2.7, 1.5), .03, seg=8, layer='planks', col=DK); [b.cyl((x, 2.7, 1.5), (x, 2.5, 1.5), .008, seg=5, layer='rust', col='3a3a3a') for x in (2.5, 2.95)]; b.box((2.38, 2.02, 1.48), (3.08, 2.5, 1.53), 'plain', 'd8b878', .015, bottom=True); text(b, 'НОЧЛЕГ', 2.73, 2.29, 1.532, .13, 'plain', '5a2a1a', .004); text(b, 'без зубов', 2.73, 2.12, 1.532, .085, 'plain', '5a2a1a', .003)
    lamp(b, 1.5, .9, 1.75); lamp(b, -1.4, .9, 1.75); b.meta = dict(box=[4.7, 3.0], light=[0, 1.7, 1.2]); b.done('inn')
def kettle():
    b = B()
    for i in range(12): a = i / 12 * 2 * pi; r = .62; blobs(b, r * cos(a), .06, r * sin(a), .13, 70 + i, '9a968a', 'concrete')
    for a in (0, 2.1, 4.2): b.cyl((.9 * cos(a), 0, .9 * sin(a)), (.05 * cos(a), 2.25, .05 * sin(a)), .04, .03, 9, 'planks', DK)
    b.cyl((0, 2.15, 0), (0, 1.25, 0), .012, seg=6, layer='rust', col='3a3a3a'); [b.cyl((.38 * cos(a), .1, .38 * sin(a)), (.05 * cos(a), .34, .05 * sin(a)), .05, .04, 8, 'bark', '4a3628') for a in np.linspace(0, 5.3, 6)]; [blobs(b, .12 * cos(a), .16, .12 * sin(a), .09, 90 + int(a * 3), 'ffa040', LAMP) for a in (0, 2, 4)]
    b.lathe([(0, .42), (.3, .45), (.52, .62), (.56, .85), (.48, 1.02), (.53, 1.06), (.5, 1.07), (.44, 1.0)], 'rust', '3a3a3e', 28); b.lathe([(.47, .98), (0, 1.0)], 'plain', 'a8683a', 24); [blobs(b, x, 1.0, z, .06, 40 + i, c, 'plain') for i, (x, z, c) in enumerate(((.2, .1, 'd87a3a'), (-.15, .22, '6a9a4a'), (-.1, -.2, 'e0c080'), (.25, -.15, 'b84a3a')))]; b.tube([(-.5, 1.04, 0), (-.3, 1.22, 0), (0, 1.27, 0), (.3, 1.22, 0), (.5, 1.04, 0)], .016, 7, 'rust', '2a2a2e'); b.cyl((.2, .96, .1), (.55, 1.5, .32), .017, seg=7, layer='planks', col='c8a070')
    for i, (x, z, a) in enumerate(((-1.7, .3, 80), (1.6, .6, -70), (.1, 1.75, 0))):
        with b.at(x, 0, z, a): b.box((-.7, .36, -.15), (.7, .42, .15), 'planks', WD, .012, bottom=True); [b.box((s * .55 - .05, 0, -.12), (s * .55 + .05, .36, .12), 'planks', DK, .01) for s in (1, -1)]; bowl(b, .2 - i * .2, .42, 0)
    b.box((-1.5, 0, -1.3), (-1.42, 1.5, -1.22), 'planks', DK, .01); b.box((-.7, 0, -1.3), (-.62, 1.5, -1.22), 'planks', DK, .01); b.box((-1.6, .8, -1.22), (-.52, 1.55, -1.18), 'plain', '2c3a34', .01, bottom=True); text(b, 'СЕГОДНЯ:', -1.06, 1.33, -1.178, .13, 'plain', 'e8e4d4', .003); text(b, 'ЕСТЬ', -1.06, 1.08, -1.178, .19, 'plain', 'f0d070', .003); b.meta = dict(box=[3.4, 3.2], light=[0, .4, 0]); b.done('kettle')
def press():
    b = B(); b.box((-1.1, 0, -.7), (1.1, .1, .7), 'planks', DK, .015); [b.box((s * .62 - .09, .1, -.2), (s * .62 + .09, 1.75, .2), 'rust', '3a4448', .03) for s in (1, -1)]; b.box((-.75, 1.7, -.22), (.75, 1.95, .22), 'rust', '4a565a', .04, bottom=True); b.box((-.5, .72, -.65), (.5, .84, .65), 'rust', '5a666a', .02, bottom=True); b.box((-.42, .84, -.55), (.42, .865, .1), 'plain', 'f0ead8', .004, bottom=True)
    b.cyl((0, 1.3, 0), (0, 1.72, 0), .07, seg=14, layer='rust', col='c8a850'); b.box((-.45, 1.12, -.35), (.45, 1.3, .35), 'rust', '4a565a', .03, bottom=True); b.cyl((0, 1.5, 0), (.95, 1.55, .35), .025, .02, 9, 'rust', '8a9094'); b.lathe([(0, 0)]) if 0 else b.cyl((.95, 1.55, .35), (1.05, 1.555, .39), .05, seg=12, layer='planks', col=RD); [b.box((s * .4 - .05, .1, z - .05), (s * .4 + .05, .72, z + .05), 'rust', '3a4448', .015) for s in (1, -1) for z in (-.5, .5)]
    text(b, 'ПРАВДА', 0, .3 + .57, -.4, .001) if 0 else None; [b.box((-.36, .866, -.5 + i * .06), (.36 if i % 4 else .1, .868, -.475 + i * .06), 'plain', '3a3a3a', .001, bottom=True) for i in range(9)]
    for i in range(7): b.box((-1.0 + U(-.02, .02), .1 + i * .035, .3), (-.68 + U(-.02, .02), .132 + i * .035, .66), 'plain', ['f0ead8', 'e4dcc4'][i % 2], .003, bottom=True)
    b.cyl((1.35, 0, -.4), (1.35, 1.6, -.4), .03, seg=8, layer='planks', col=DK); b.cyl((-1.35, 0, -.4), (-1.35, 1.6, -.4), .03, seg=8, layer='planks', col=DK); b.cyl((-1.35, 1.58, -.4), (1.35, 1.58, -.4), .006, seg=4, layer='rust', col='2a2a2a')
    for i, x in enumerate((-1.18, -.95)): sheet(b, x, x + .2, 1.57, .3, -.4, 'f0ead8', 'plain', .015, 3, 3, i)
    for i, x in enumerate((.82, 1.06)): sheet(b, x, x + .2, 1.57, .3, -.4, 'f4eedc', 'plain', .015, 3, 3, i)
    b.cyl((.85, .1, .35), (.85, .42, .35), .15, seg=16, layer='rust', col='26282a'); b.cyl((.85, .42, .35), (.85, .425, .35), .12, seg=16, layer='plain', col='0c0c10'); b.meta = dict(box=[2.6, 1.5]); b.done('press')
def showcase():
    b = B()
    for j, (x, w) in enumerate(((-1.05, 1.0), (.0, .9), (1.05, 1.0))):
        b.box((x - w / 2, 0, -.35), (x + w / 2, .75, .35), 'planks', ['6a4a3a', '5a4238', '6a4a3a'][j], .02); b.box((x - w / 2 - .03, .75, -.38), (x + w / 2 + .03, .8, .38), 'planks', 'b89a6a', .01, bottom=True); [b.box((x + s * (w / 2 - .02) - .012, .8, z - .012), (x + s * (w / 2 - .02) + .012, 1.4, z + .012), 'rust', 'c8a850', .003) for s in (1, -1) for z in (-.33, .33)]; b.box((x - w / 2, 1.4, -.35), (x + w / 2, 1.43, .35), 'rust', 'c8a850', .006, bottom=True); b.box((x - .22, .5, .35), (x + .22, .64, .36), 'plain', 'f0e8d0', .003, bottom=True); [b.box((x - .17, .6 - i * .035, .361), (x + (.15 - i * .05), .612 - i * .035, .363), 'plain', '4a4a4a', .001, bottom=True) for i in range(3)]
    b.lathe([(0, 0)]) if 0 else None; b.cyl((-1.05, .8, 0), (-1.05, .84, 0), .16, seg=16, layer='plain', col='f0f0ec'); b.lathe([(.11, .84), (.14, .9), (.17, 1.0), (.16, 1.02), (.1, .9), (0, .88)], 'plain', 'f0f0ec', 18) if 0 else None
    with b.at(-1.05, .84, 0): b.lathe([(0, 0), (.1, .0), (.13, .08), (.18, .2), (.165, .21), (.1, .1), (0, .07)], 'plain', 'f2f2ee', 20); b.box((-.1, .12, -.28), (.1, .42, -.16), 'plain', 'e8e8e4', .03, bottom=True)
    with b.at(0, .8, 0, 20): b.cyl((0, 0, 0), (0, .02, 0), .14, seg=16, layer='planks', col=DK); b.box((-.05, .02, -.04), (.05, .3, .04), 'plain', '2a2c30', .015); b.box((-.035, .16, .04), (.035, .27, .046), 'plain', '8ac0a0', .003); [b.box((-.03 + (i % 3) * .022, .05 + (i // 3) * .03, .04), (-.016 + (i % 3) * .022, .07 + (i // 3) * .03, .048), 'plain', 'd8d8d0', .002) for i in range(9)]; b.cyl((.035, .3, 0), (.035, .42, 0), .008, seg=6, layer='plain', col='1a1a1a')
    with b.at(1.05, .8, 0, -15): blobs(b, 0, .16, 0, .15, 5, 'e8c83a', 'plain'); blobs(b, .02, .34, .05, .1, 6, 'e8c83a', 'plain'); b.cyl((.02, .33, .13), (.02, .33, .22), .045, .02, 9, 'plain', 'e07a2a'); [b.cyl((.02 + s * .04, .37, .13), (.02 + s * .04, .37, .15), .013, seg=8, layer='plain', col='1a1a1a') for s in (1, -1)]
    b.box((-1.5, 1.75, -.42), (1.5, 2.15, -.36), 'plain', '3a2a3a', .02, bottom=True); text(b, 'МУЗЕЙ ГЛУПОСТЕЙ', 0, 1.89, -.358, .2, 'plain', 'f0d070', .006); [b.box((s * 1.45 - .04, 0, -.44), (s * 1.45 + .04, 1.8, -.38), 'planks', DK, .01) for s in (1, -1)]; b.meta = dict(box=[3.2, 1.0]); b.done('showcase')
def jail():
    b = B(); b.box((-1.7, 0, -1.3), (1.7, .16, 1.3), 'concrete', 'a4a298', .03); b.box((-1.65, .16, -1.25), (1.65, 2.35, -1.05), 'brick', B_, .02); b.box((-1.65, .16, -1.25), (-1.45, 2.35, 1.2), 'brick', B_, .02); b.box((-1.85, 2.35, -1.45), (1.85, 2.5, 1.45), 'concrete', '9a988e', .03, bottom=True); [b.box((x - .06, .16, 1.08), (x + .06, 2.35, 1.2), 'rust', '4a4e52', .015) for x in (-.35, .55, 1.58)]
    [b.cyl((x, .16, 1.14), (x, 2.35, 1.14), .022, seg=8, layer='rust', col='5a5e62') for x in np.arange(-1.35, 1.5, .155) if abs(x + .35) > .07 and abs(x - .55) > .07]; [b.cyl((1.58, .16, z), (1.58, 2.35, z), .022, seg=8, layer='rust', col='5a5e62') for z in np.arange(-.95, 1.05, .16)]; [b.box((-1.45, y, 1.1), (1.6, y + .06, 1.18), 'rust', '4a4e52', .01, bottom=True) for y in (.7, 1.7)]; b.box((.38, 1.1, 1.17), (.56, 1.34, 1.24), 'rust', '6a6250', .015, bottom=True)
    bed(b, -1.4, .45, -1.0, '7a7a6a'); [b.box((x, .16, -.95), (x + .06, .46, -.45), 'rust', '4a4a4a', .008) for x in (-1.38, .25)]; b.cyl((1.15, .16, -.7), (1.15, .5, -.7), .15, .18, 14, 'rust', '7a8a90'); [b.box((-.2 + i * .07, 1.4, -1.045), (-.185 + i * .07, 1.62, -1.04), 'plain', 'e8e0d0', .001) for i in range(9)]; b.box((-1.2, 2.56, 1.35), (1.2, 2.86, 1.4), 'plain', 'e8e4d4', .01, bottom=True); text(b, 'ПОДУМАЙ', 0, 2.63, 1.402, .19, 'plain', '2a2a34', .005); b.meta = dict(box=[3.6, 2.9]); b.done('jail')
def balloon():
    b = B(); n = 16; cols = ['c84a3a', 'e8d8b0', 'c84a3a', 'd8a040']; prof = [(.42, 3.0), (.75, 3.5), (1.35, 4.3), (1.85, 5.3), (1.98, 6.2), (1.75, 7.1), (1.2, 7.75), (.5, 8.08), (.0, 8.13)]
    for i in range(n):
        a0, a1 = i / n * 2 * pi, (i + 1) / n * 2 * pi; bul = lambda a, r: (r * cos(a), r * sin(a))
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            P = [(r0 * cos(a0), y0, r0 * sin(a0)), (r0 * cos(a1), y0, r0 * sin(a1)), (r1 * cos(a1), y1, r1 * sin(a1)), (r1 * cos(a0), y1, r1 * sin(a0))]; dy = norm((y1 - y0, r0 - r1)); N = [(cos(a) * dy[0], dy[1], sin(a) * dy[0]) for a in (a0, a1, a1, a0)]; b.add(P, N, [(i * .4, y0), (i * .4 + .4, y0), (i * .4 + .4, y1), (i * .4, y1)], [(3, 2, 1, 0), (0, 1, 2, 3)] if r0 < .8 else [(3, 2, 1, 0)], 'fabric', cols[i % 4])
        if i % 2 == 0: b.tube([(r * 1.004 * cos(a0), y, r * 1.004 * sin(a0)) for r, y in prof[:-1]], .012, 5, 'fabric', '5a4a34')
    for i in range(8): a = i / 8 * 2 * pi; b.cyl((.42 * cos(a), 3.02, .42 * sin(a)), (.52 * (1 if cos(a) > 0 else -1) * min(1, abs(cos(a)) * 1.4), 1.02, .52 * (1 if sin(a) > 0 else -1) * min(1, abs(sin(a)) * 1.4)), .009, seg=5, layer='fabric', col='6a5a40')
    b.box((-.56, .12, -.56), (.56, .18, .56), 'planks', DK, .02, bottom=True); [[b.box((-.56, .18 + k * .1, s * .54 - .025), (.56, .265 + k * .1, s * .54 + .025), 'planks', ['b8925c', 'a8824e'][k % 2], .018) for s in (1, -1)] + [b.box((s * .54 - .025, .18 + k * .1, -.54), (s * .54 + .025, .265 + k * .1, .54), 'planks', ['a8824e', 'b8925c'][k % 2], .018) for s in (1, -1)] for k in range(8)]; b.tube([(-.56, 1.0, -.56), (.56, 1.0, -.56), (.56, 1.0, .56), (-.56, 1.0, .56), (-.56, 1.0, -.56)], .045, 8, 'fabric', '7a4a34')
    b.cyl((0, 2.0, 0), (0, 2.3, 0), .13, .09, 14, 'rust', '7a8084'); b.cyl((0, 2.3, 0), (0, 2.75, 0), .07, .01, 9, LAMP, 'ffb050'); [b.cyl((s * .5, 1.0, s * .5), (0, 2.05, 0), .012, seg=5, layer='rust', col='4a4a4a') for s in (1, -1)]
    for s, z in ((1, .3), (-1, -.3), (1, -.35), (-1, .3)): b.cyl((s * .6, .75, z), (s * .6, .95, z), .02, seg=5, layer='fabric', col='5a4a34'); blobs(b, s * .66, .62, z, .13, 60 + int(z * 10) + s, 'c8a878')
    for s in (1, -1): b.cyl((s * .56, .2, s * .5), (s * 2.0, .02, s * 1.3), .012, seg=5, layer='fabric', col='6a5a40'); b.cyl((s * 2.0, 0, s * 1.3), (s * 2.08, .3, s * 1.35), .03, seg=7, layer='planks', col=DK)
    b.meta = dict(box=[1.4, 1.4], light=[0, 2.4, 0]); b.done('balloon')
def alarm():
    b = B(); b.box((-.6, 0, -.6), (.6, .12, .6), 'concrete', 'a4a298', .03); [b.cyl((x * .42, .1, z * .42), (x * .12, 3.3, z * .12), .035, .028, 9, 'rust', '6a7276') for x in (1, -1) for z in (1, -1)]
    for i in range(4): y0, y1 = .3 + i * .75, 1.05 + i * .75; k0, k1 = .42 - .3 * y0 / 3.3, .42 - .3 * y1 / 3.3; [b.cyl((-k0 * s, y0, k0), (k1 * s, y1, k1), .014, seg=6, layer='rust', col='7a8286') for s in (1, -1)]; [b.cyl((k0, y0, -k0 * s), (k1, y1, k1 * s), .014, seg=6, layer='rust', col='7a8286') for s in (1, -1)]
    b.cyl((0, 3.3, 0), (0, 3.45, 0), .26, seg=16, layer='rust', col='4a5256')
    for a in (0, 120, 240):
        with b.at(0, 3.62, 0, a, 1, 90): b.lathe([(.05, .1), (.07, .28), (.13, .45), (.27, .62), (.29, .63), (.25, .58), (.1, .4), (.0, .3)], 'paint', 'd84a34', 22)
    b.cyl((0, 3.45, 0), (0, 3.85, 0), .1, seg=14, layer='rust', col='3a4246'); b.cyl((0, 3.85, 0), (0, 4.02, 0), .09, .07, 14, LAMP, 'ff4a34'); b.box((-.2, 1.0, .33), (.2, 1.5, .42), 'paint', 'd8b83a', .02, bottom=True); b.cyl((0, 1.22, .42), (0, 1.22, .47), .11, seg=20, layer='paint', col='c82a1e'); text(b, 'ОРАТЬ СЮДА', 0, 1.42, .421, .055, 'plain', '1a1a1a', .002); b.meta = dict(box=[1.3, 1.3], light=[0, 4, 0]); b.done('alarm')
F = dict(icehouse=icehouse, woodshed=woodshed, strongbox=safe, boiler=boiler, dump=dump, barrow=barrow, scarecrow=scare, selfie=hero, inn=inn, kettle=kettle, press=press, showcase=showcase, jail=jail, balloon=balloon, alarm=alarm)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear()
    for k, f in F.items():
        if 'only' in a and k not in a: continue
        f(); print('OK', k)
    print('tris', [(sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT]); bake_and_save(a[0], 'fast' in a)
