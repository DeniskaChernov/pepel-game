# Тридцать третий набор: постройки посёлка. Ветряк, солнечные панели, коптильня, свинарник, аптекарский огород, снаряжатель патронов, столярка, КПП, часовня, изба-читальня, лазарет, пивоварня.
# blender -b --factory-startup -P tools/blender/ranch.py -- C:/zombi-game/game/3d/kit33 [fast]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, random
from kit import *
import kit
from buildings import text, table, chair, crates, barrel_, shelf, leaf, bed, medbed
R = random.Random(233); sin, cos, pi = math.sin, math.cos, math.pi; NP = 'paint'
LIGHT = dict(planks=1.45, bark=1.9, brick=1.25, shingle=1.2)      # дерево и кирпич в наборе тёмные: светлее в игре читаются лучше
def _add(s, P, N, UV, F, layer, col, o=B.add):
    o(s, P, N, UV, F, layer, np.minimum(1, np.asarray(kit.C(col)) * LIGHT.get(layer, 1)))
B.add = _add
def post(b, x, z, h, r=.08, col='8a6a48', y=0): b.cyl((x, y, z), (x, h, z), r, r * .9, 9, 'bark', col)
def beam(b, p, q, r=.06, col='8a6a48'): b.cyl(p, q, r, seg=8, layer='bark', col=col)
def roof(b, w, d, y, rise, layer='shingle', col='7a4a3a', z=0, trim='8a6a48'):      # двускатная крыша, конёк вдоль X
    for sg in (1, -1):
        with b.at(0, 0, z, 0 if sg > 0 else 180): b.patch((-w / 2, y, d / 2), (w, 0, 0), (0, rise, -d / 2), layer, col, .8); b.patch((-w / 2, y - .06, d / 2), (0, rise, -d / 2), (w, 0, 0), 'planks', '6a5038', 2); b.box((-w / 2, y - .1, d / 2 - .03), (w / 2, y + .03, d / 2 + .03), 'planks', trim, .01, bottom=True)
    b.cyl((-w / 2, y + rise + .02, z), (w / 2, y + rise + .02, z), .06, seg=7, layer='planks', col=trim)
def ends(b, w, d, y, rise, layer, col, z=0):      # фронтоны
    for sg in (1, -1): P = [(w / 2 * sg, y, z + d / 2), (w / 2 * sg, y + rise, z), (w / 2 * sg, y, z - d / 2)]; b.add(P, [(sg, 0, 0)] * 3, [(p[2] / 1.7, p[1] / 1.7) for p in P], [(0, 2, 1) if sg > 0 else (0, 1, 2)], layer, col)
def sack(b, x, y, z, ry=0, col='c8b48a', w=.3):
    with b.at(x, y, z, ry): b.lathe([(0, 0), (w * .8, .02), (w, .12), (w * .92, .34), (w * .5, .46), (w * .3, .5), (w * .42, .58), (0, .56)], 'fabric', col, 10)
def lampon(b, x, y, z, col='ffcf88'): b.cyl((x, y + .1, z), (x, y + .3, z), .012, seg=5, col='2a2c2e'); b.lathe([(0, 0)]); b.cyl((x, y, z), (x, y + .12, z), .06, .045, 8, LAMP, col); b.cyl((x, y + .12, z), (x, y + .16, z), .09, .03, 8, NP, '2f3336')
def stem(b, x, y, z, h, n, cell, k=.3, col='ffffff'):
    for i in range(n): a = i * 2.4; w = k * R.uniform(.8, 1.15); leaf(b, (x - cos(a) * w / 2, y + h * R.uniform(0, .5), z - sin(a) * w / 2), (cos(a) * w, 0, sin(a) * w), (0, w, 0), cell, col)

def wturb():
    b = B(); b.box((-.75, 0, -.75), (.75, .22, .75), 'concrete', 'a8a498', .05); H = 8.4; q = lambda y: .55 - .36 * y / H; n = 6
    for k in range(n):
        y0, y1 = .2 + (H - .2) * k / n, .2 + (H - .2) * (k + 1) / n; a, c = q(y0), q(y1); A = [(i * a, y0, j * a) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; Q = [(i * c, y1, j * c) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4): b.cyl(A[i], Q[i], .04, seg=6, layer='rust', col='a8acb0', caps=False); b.cyl(A[i], Q[(i + 1) % 4], .02, seg=5, layer='rust', col='9a9ea2', caps=False); b.cyl(Q[i], Q[(i + 1) % 4], .02, seg=5, layer='rust', col='9a9ea2', caps=False)
    b.box((-.24, H, -.5), (.24, H + .42, .5), NP, 'd8a23a', .08, bottom=True); b.cyl((0, H + .21, .5), (0, H + .21, .72), .1, seg=12, layer='rust', col='5a5e62'); b.cyl((0, H + .21, -.5), (0, H + .21, -1.5), .035, seg=7, layer='rust', col='8a8e92'); b.box((-.02, H - .15, -2.1), (.02, H + .75, -1.4), 'corrug', 'c8432c', .01, bottom=True)
    b.box((.62, .2, .3), (1.25, 1.05, .8), NP, '4a6a5a', .05); [b.box((.66, .35 + k * .12, .8), (1.21, .4 + k * .12, .815), 'plain', '20282a', .004, bottom=True) for k in range(4)]; b.cyl((.93, .95, .8), (.93, .95, .83), .06, seg=10, layer=LAMP, col='7fe8a0'); b.tube([(.9, .9, .3), (.5, 1.2, .3), (.32, 3, .3), (.2, H, .2)], .022, 5, 'plain', '1c1e20')
    [b.tube([(x, 5.6, z), (x * 9, .05, z * 9)], .01, 4, 'rust', 'c0c4c8') for x, z in ((.3, .3), (-.3, .3), (0, -.35))]; [b.box((x - .1, 0, z - .1), (x + .1, .22, z + .1), 'concrete', '9a968c', .02) for x, z in ((2.7, 2.7), (-2.7, 2.7), (0, -3.15))]
    b.meta = dict(r=.95, spin=['wturb_v', 0, H + .21, .74]); b.done('wturb')
    a = B(); a.lathe([(0, 0)]); a.cyl((0, 0, -.05), (0, 0, .16), .16, .1, 14, NP, 'e8e4da')
    for i in range(3):
        with a.at(0, 0, .04, 0, 1, 0, i * 120):
            P = [(.07, .08), (.17, .5), (.13, 1.4), (.05, 2.35)]
            for (w0, y0), (w1, y1) in zip(P, P[1:]): a.patch((-w0 * .4, y0, .05), (w0 * 1.4, 0, -w0 * .7), (0, y1 - y0, 0), NP, 'f0ece2' if y1 < 2 else 'c8432c', .5, both=True)
    a.meta = dict(noground=1); a.done('wturb_v')
def solar():
    b = B()
    for z in (-1.25, .85):
        [b.cyl((x, 0, z), (x, .5, z), .035, seg=7, layer='rust', col='9a9ea2') or b.cyl((x, 0, z - .75), (x, 1.05, z - .75), .035, seg=7, layer='rust', col='9a9ea2') for x in (-1.9, 0, 1.9)]
        for i in range(3):
            with b.at(-1.4 + i * 1.4, .78, z - .38, 0, 1, 35): b.box((-.66, -.02, -.5), (.66, .03, .5), 'rust', 'b8bcc0', .01, bottom=True); b.patch((-.62, .036, .46), (1.24, 0, 0), (0, 0, -.92), GLASS, '16284e' if (i + z) % 2 < 1 else '1c3260', 9); [b.box((-.62, .037, k * .23 - .005), (.62, .042, k * .23 + .005), NP, 'a8b4c0', .001) for k in (-1, 0, 1)]; [b.box((k * .31 - .005, .037, -.46), (k * .31 + .005, .042, .46), NP, 'a8b4c0', .001) for k in (-1, 0, 1)]
    b.box((2.15, 0, -.5), (2.75, 1.1, .4), NP, '5a6a72', .04); b.cyl((2.45, .85, .4), (2.45, .85, .43), .07, seg=10, layer=LAMP, col='7fe8a0'); b.box((2.25, .3, .4), (2.65, .6, .415), 'plain', '1c2224', .004, bottom=True); b.tube([(2.2, .2, 0), (1.9, .06, 0), (0, .05, -.1), (-1.8, .05, 0)], .022, 5, 'plain', '1c1e20')
    b.cyl((-2.4, 0, .9), (-2.4, .3, .9), .15, .18, 12, NP, '4a7a9a'); b.cyl((-2.4, .1, .9), (-2.52, 1.2, .8), .018, seg=6, layer='planks', col='b8946a'); b.meta = dict(box=[4.9, 3.6]); b.done('solar')
def smokehse():
    b = B(); w, d, h = 1.9, 1.7, 2.1; b.box((-w / 2, 0, -d / 2), (w / 2, h, d / 2), 'brick', 'b87a62', .04, .8); b.box((-w / 2 - .08, 0, -d / 2 - .08), (w / 2 + .08, .25, d / 2 + .08), 'concrete', '8f8a80', .04); roof(b, w + .5, d + .6, h, .75, 'corrug', '6a4238'); ends(b, w, d, h, .75, 'brick', 'b87a62')
    b.box((-.42, .25, d / 2), (.42, 1.85, d / 2 + .08), 'planks', '5a4030', .015, bottom=True); [b.box((-.44, y, d / 2 + .06), (.44, y + .07, d / 2 + .1), 'rust', '3a3c3e', .008, bottom=True) for y in (.5, 1.5)]; b.cyl((.3, 1.05, d / 2 + .08), (.3, 1.05, d / 2 + .16), .035, seg=8, layer='rust', col='8a8e92')
    b.cyl((-.5, h + .3, -.3), (-.5, h + 1.7, -.3), .15, seg=12, layer='rust', col='5a5450'); b.lathe([(0, 0)]); b.cyl((-.5, h + 1.72, -.3), (-.5, h + 1.85, -.3), .24, .04, 12, 'rust', '4a4642')
    [post(b, x, 1.6, 1.9, .05) for x in (1.3, 2.9)]; beam(b, (1.2, 1.85, 1.6), (3., 1.85, 1.6), .04)      # рыба и окорока на просушке
    for i in range(6):
        x = 1.45 + i * .26; b.cyl((x, 1.62, 1.6), (x, 1.85, 1.6), .006, seg=4, col='c8b890', caps=False)
        if i % 3 == 2: b.lathe([(0, 0)]); b.cyl((x, 1.3, 1.6), (x, 1.62, 1.6), .1, .035, 9, 'fabric', '8a3f30')
        else: b.box((x - .035, 1.2, 1.56), (x + .035, 1.62, 1.64), 'rust', 'b8a878', .03, bottom=True); b.box((x - .07, 1.12, 1.59), (x + .07, 1.22, 1.61), 'rust', 'a89868', .02, bottom=True)
    for k, y in enumerate((0, .2, .4)): [b.cyl((-2.1, .12 + y, z + .12 * (k % 2)), (-1.25, .12 + y, z + .12 * (k % 2)), .11, seg=8, layer='bark', col='a08660') for z in np.arange(-.6, .7 - k * .12, .24)]
    barrel_(b, 1.45, 0, -.2, '6a4a34', .3, .8); b.meta = dict(box=[2.4, 2.2], smoke=[-.5, h + 1.95, -.3]); b.done('smokehse')
def pig(b, x, z, ry, k=1., col='e0a898', lie=0):
    with b.at(x, 0 if not lie else -.16 * k, z, ry, k):
        M = b.M.copy(); T = np.eye(4); T[:3, 3] = (0, .42, 0); b.M = M @ T; o = blob(.33, 3, .85, .05, 2, .85, 1.55); b.mesh(o, lambda c, n, m: ('fabric', col), angle=80); bpy.data.objects.remove(o); b.M = M
        b.cyl((0, .46, .42), (0, .42, .68), .19, .13, 12, 'fabric', col); b.cyl((0, .4, .66), (0, .39, .76), .085, .08, 12, 'fabric', 'd08a7a'); [b.cyl((q * .03, .4, .757), (q * .03, .4, .765), .014, seg=6, col='6a3a34') for q in (-1, 1)]; [b.patch((q * .06, .55, .5), (q * .13, .02, -.02), (q * .03, .13, .06), 'fabric', 'd08a7a', 1, both=True) for q in (-1, 1)]; [b.cyl((q * .09, .5, .63), (q * .095, .505, .645), .016, seg=6, col='1a1210') for q in (-1, 1)]
        [b.cyl((q * .17, 0, zz), (q * .17, .3, zz), .05, .075, 7, 'fabric', col) for q in (-1, 1) for zz in (-.32, .3)]; b.tube([(0, .5, -.5), (.05, .56, -.56), (-.02, .6, -.6), (.04, .64, -.58)], .015, 5, 'fabric', 'd08a7a')
def pigsty():
    b = B(); W, Dd = 2.6, 2.1
    with b.at(0, 0, -1.2): b.box((-1.7, 0, -.85), (1.7, 1.35, -.75), 'planks', '8a6a48', .02); [b.box((x, 0, -.85), (x + .1, 1.35, .75), 'planks', '8a6a48', .02) for x in (-1.75, 1.65)]; b.box((-1.7, 0, .68), (-.5, 1.35, .75), 'planks', '9a7a55', .02); b.box((.5, 0, .68), (1.7, 1.35, .75), 'planks', '9a7a55', .02); roof(b, 3.9, 2.3, 1.35, .7, 'corrug', '8a5a48'); ends(b, 3.4, 1.55, 1.35, .7, 'planks', '9a7a55'); b.box((-1.6, .01, -.7), (1.6, .06, .65), 'forest', 'd8bc70', .02)
    b.box((-W, 0, -.4), (W, .035, Dd), 'gravel', '5a4632', .02); [b.lathe([(0, 0)]) for _ in ()]
    for x0, z0, x1, z1 in ((-W, -.5, -W, Dd), (W, Dd, W, -.5), (-W, Dd, .9, Dd), (1.9, Dd, W, Dd)):
        L = math.hypot(x1 - x0, z1 - z0); n = max(1, round(L / 1.2)); [post(b, x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n, .95, .055) for i in range(n + 1)]; a = -math.degrees(math.atan2(z1 - z0, x1 - x0))
        with b.at(x0, 0, z0, a): [b.box((0, y, -.02), (L, y + .12, .02), 'planks', ('a08058', '8e6f4c')[k % 2], .008, bottom=True) for k, y in enumerate((.2, .48, .74))]
    with b.at(.9, 0, Dd, -28): [b.box((.03, y, -.02), (.97, y + .1, .02), 'planks', 'b08c60', .008, bottom=True) for y in (.22, .7)]; [b.box((x, .15, .02), (x + .09, .88, .05), 'planks', 'a08058', .008, bottom=True) for x in (.08, .82)]
    b.box((-2.3, 0, .1), (-1.9, .28, 1.4), 'planks', '7a5a3c', .02); b.box((-2.26, .24, .14), (-1.94, .26, 1.36), 'gravel', 'b89a5a', .01); pig(b, -.9, .7, 60); pig(b, .6, .5, -140, .95, 'd89a8a'); pig(b, 1.5, 1.3, 20, .5, 'e8b4a4'); pig(b, .2, 1.4, 100, .5); sack(b, 2.15, .03, -.2); b.box((-1.15, .42, Dd + .06), (.55, .78, Dd + .09), 'planks', 'e8dcc0', .01, bottom=True); text(b, 'НЕ ГЛАДИТЬ', -.3, .52, Dd + .095, .2, 'plain', '5a2a20', .006); b.meta = dict(box=[5.2, 4.2]); b.done('pigsty')
def herbbed():
    b = B()
    for i, (x, z, c, col) in enumerate(((-1.35, .9, 2, 'ffffff'), (0, .9, 0, 'd8f0c0'), (1.35, .9, 2, 'c8e0ff'), (-1.35, -.4, 0, 'ffe8c0'), (0, -.4, 2, 'e8ffd0'))):
        b.box((x - .55, 0, z - .5), (x + .55, .34, z + .5), 'planks', ('9a7a55', '8a6a48')[i % 2], .02); b.box((x - .49, .3, z - .44), (x + .49, .36, z + .44), 'gravel', '5a4432', .02); [stem(b, x - .34 + p * .34, .34, z - .28 + q * .28, .1, 4, c, .34, col) for p in range(3) for q in range(3)]
        b.box((x + .3, .34, z + .4), (x + .34, .74, z + .43), 'planks', 'c8b48a', .004); b.box((x + .18, .6, z + .42), (x + .46, .78, z + .45), 'planks', 'e8dcc0', .006, bottom=True); text(b, ('МЯТА', 'ЗВЕРОБОЙ', 'ШАЛФЕЙ', 'РОМАШКА', 'НЕ ТО')[i], x + .32, .65, z + .452, .065, 'plain', '3a2c1c', .003)
    [post(b, x, -1.35, 2., .05) for x in (.75, 2.1)]; [beam(b, (.65, y, -1.35), (2.2, y, -1.35), .03) for y in (1.3, 1.85)]      # пучки сушатся
    for i in range(10): x = .85 + (i % 5) * .28; y = 1.85 if i < 5 else 1.3; b.cyl((x, y - .32, -1.35), (x, y - .02, -1.35), .1, .02, 7, 'fabric', ('8a9a4a', 'a8a050', '7a8a5a', 'b88a6a', '6a8a4a')[i % 5])
    b.box((1., .0, -.75), (1.9, .06, .1), 'planks', '8a6a48', .01); table_ = [b.box((.95, .7, -.75), (1.95, .76, -.05), 'planks', 'a08058', .012, bottom=True)]; [b.box((x, 0, z), (x + .06, .7, z + .06), 'planks', '7a5a3c', .008) for x in (.98, 1.86) for z in (-.72, -.14)]
    [b.lathe([(0, 0)]) or b.cyl((x, .76, z), (x, .76 + h, z), .05, seg=9, layer=GLASS, col=c) for x, z, h, c in ((1.1, -.5, .2, '5a8a5a'), (1.25, -.6, .26, '8a5a3a'), (1.42, -.45, .16, '4a7a9a'), (1.6, -.6, .22, 'a88a3a'))]; b.cyl((1.72, .76, -.3), (1.72, .88, -.3), .07, .1, 12, 'concrete', 'd8d4c8'); b.cyl((1.72, .84, -.3), (1.82, 1.02, -.24), .022, seg=7, layer='concrete', col='e8e4d8')
    b.meta = dict(box=[3.9, 3.1]); b.done('herbbed')
def cartr():
    b = B(); [post(b, x, z, 2.3, .07) for x in (-1.6, 1.6) for z in (-1., 1.)]; b.patch((-1.9, 2.15, 1.35), (3.8, 0, 0), (0, .45, -2.7), 'corrug', '6a7a5a', .8, both=True); [beam(b, (x, 2.22, 1.05), (x, 2.55, -1.05), .045) for x in (-1.6, 0, 1.6)]
    b.box((-1.5, .82, -.95), (1.5, .92, -.25), 'planks', '9a7a55', .015, bottom=True); [b.box((x, 0, z), (x + .1, .82, z + .1), 'planks', '7a5a3c', .01) for x in (-1.45, -.05, 1.35) for z in (-.92, -.38)]; b.box((-1.5, .3, -.9), (1.5, .36, -.3), 'planks', '8a6a48', .01, bottom=True)
    for x, c in ((-1., 'c8432c'), (.35, '3f6b8a')):      # прессы
        b.box((x - .12, .92, -.72), (x + .12, 1., -.42), 'rust', '4a4e52', .02, bottom=True); [b.cyl((x + q * .08, 1., -.57), (x + q * .08, 1.42, -.57), .02, seg=7, layer='rust', col='b8bcc0') for q in (-1, 1)]; b.box((x - .13, 1.4, -.65), (x + .13, 1.52, -.49), NP, c, .03, bottom=True); b.cyl((x, 1.12, -.57), (x, 1.4, -.57), .025, seg=8, layer='rust', col='d0d4d8'); b.tube([(x + .1, 1.46, -.5), (x + .3, 1.62, -.2), (x + .32, 1.7, -.05)], .018, 6, 'rust', '8a8e92'); b.cyl((x + .32, 1.7, -.05), (x + .33, 1.74, .02), .035, seg=8, layer=NP, col='1c1e20')
    [b.cyl((-.5 + (i % 8) * .07, .92, -.8 + (i // 8) * .07), (-.5 + (i % 8) * .07, 1.01, -.8 + (i // 8) * .07), .022, .016, 7, NP, 'd8a84a') for i in range(32)]; [b.cyl((.75 + (i % 5) * .08, .92, -.78 + (i // 5) * .08), (.75 + (i % 5) * .08, 1.02, -.78 + (i // 5) * .08), .03, seg=8, layer=NP, col=('c8432c', '3f7a4a')[i // 10]) for i in range(20)]
    with b.at(-1.1, .36, -.6): b.box((-.25, 0, -.18), (.25, .24, .18), NP, '5a6a4a', .015); 
    [sack(b, x, 0, z, 0, '8a7a58', .24) for x, z in ((1.2, .5), (.75, .75))]; barrel_(b, -1.2, 0, .5, '7a2a22', .27, .8); b.box((-1.05, 1.72, 1.18), (1.05, 2.02, 1.22), 'planks', '3a3228', .01, bottom=True); text(b, 'НЕ КУРИТЬ. СОВСЕМ', 0, 1.8, 1.23, .17, 'plain', 'f0c050', .006); lampon(b, 0, 1.95, -.5); b.meta = dict(box=[3.5, 2.4], light=[0, 1.9, -.4]); b.done('cartr')
def joinery():
    b = B(); w, d = 4.2, 3.; [post(b, x, z, 2.5, .09) for x in (-2, 0, 2) for z in (-1.35, 1.35)]; roof(b, w + .7, d + .6, 2.5, .95, 'shingle', '6a5a48'); [beam(b, (x, 2.46, -1.35), (x, 2.46, 1.35)) for x in (-2, 0, 2)]; b.box((-2., 0, -1.42), (2., 2.4, -1.33), 'planks', '8a6a48', .015); b.box((-2.05, 0, -1.4), (-1.96, 2.4, .2), 'planks', '8a6a48', .015)
    b.box((-1.6, .78, -.55), (.5, .9, .15), 'planks', 'c09a68', .015, bottom=True); [b.box((x, 0, z), (x + .11, .78, z + .11), 'planks', '7a5a3c', .01) for x in (-1.55, .34) for z in (-.52, .02)]; b.box((-1.3, .9, -.4), (.2, .95, -.15), 'planks', 'e0bc80', .008, bottom=True)      # верстак и доска под рубанком
    b.box((-.5, .95, -.36), (-.18, 1.03, -.19), 'planks', '7a4a2c', .02, bottom=True); b.cyl((-.42, 1.03, -.275), (-.42, 1.13, -.25), .022, seg=7, layer='planks', col='5a3420'); [b.tube([(-.05 + i * .07, .96, -.2), (-.02 + i * .07, 1.0, -.16), (.01 + i * .07, .97, -.13)], .008, 4, 'planks', 'f0d8a0') for i in range(4)]
    b.box((.4, .75, .1), (.62, .95, .32), 'rust', '3f5a7a', .02, bottom=True); [b.box((-1.7 + k * .34, 1.5, -1.32), (-1.62 + k * .34, 1.95, -1.28), 'rust', 'b8bcc0', .01, bottom=True) or b.box((-1.72 + k * .34, 1.35, -1.33), (-1.6 + k * .34, 1.52, -1.27), 'planks', '7a4a2c', .012, bottom=True) for k in range(6)]
    for k in range(3):      # готовые стулья стопкой и шкаф
        with b.at(1.3, k * .16, .55, 8 * k): chair(b, ('b0804c', '9a6c40', 'c08e58')[k])
    with b.at(1.4, 0, -.85): b.box((-.5, 0, -.3), (.5, 1.75, .3), 'planks', 'a87848', .02); [b.box((x - .22, .1, .3), (x + .22, 1.62, .33), 'planks', 'c08e58', .015, bottom=True) for x in (-.24, .24)]; [b.cyl((x, .9, .33), (x, .9, .37), .025, seg=8, layer=NP, col='d8a84a') for x in (-.05, .05)]
    [b.box((-2.4 - (k % 2) * .02, .05 + k * .09, -.9), (-2.12, .12 + k * .09, 1.5), 'planks', ('c8a070', 'b89060')[k % 2], .008, bottom=True) for k in range(6)]; b.lathe([(0, 0)]); b.cyl((-.6, 0, .75), (-.6, .22, .75), .5, .06, 12, 'forest', 'f0d8a0'); lampon(b, -.5, 2.05, -.2)
    text(b, 'МЕБЕЛЬ ПО ЛЮБВИ', 0, 2.62, 1.68, .24, NP, 'f0dca0', .02); b.meta = dict(box=[4.5, 3.1], light=[-.5, 2., 0]); b.done('joinery')
def kpp():
    b = B(); w = 1.7
    with b.at(-1.6, 0, 0):      # будка
        b.box((-.85, 0, -.85), (.85, .1, .85), 'concrete', '9a968c', .02); b.box((-.8, .1, -.8), (.8, 1., .8), 'planks', '4a6a5a', .02); [b.box((x, 1., z), (x + .1, 2.2, z + .1), 'planks', '3a5446', .01) for x in (-.8, .7) for z in (-.8, .7)]; [b.patch(o, u, (0, 1.05, 0), WIN, (.8, .5, .8), 9, both=True) for o, u in (((-.7, 1.05, .76), (1.4, 0, 0)), ((.76, 1.05, .7), (0, 0, -1.4)), ((-.7, 1.05, -.76), (1.4, 0, 0)))]
        b.box((-1.05, 2.2, -1.05), (1.05, 2.32, 1.05), NP, '3a4438', .03, bottom=True); b.box((-.7, 2.32, .85), (.7, 2.66, .95), NP, 'c8432c', .02, bottom=True); text(b, 'СТОЙ', 0, 2.38, .96, .26, LAMP, 'fff0d8', .02); [b.cyl((q * .55, 2.3, -.5), (q * .55, 2.5, -.5), .09, seg=9, layer=LAMP, col=c) for q, c in ((-1, 'ff5a40'), (1, '5a9aff'))]
    b.box((-.55, 0, -.2), (-.2, 1., .2), 'concrete', 'b0aca0', .04); b.box((-.62, .55, .25), (-.12, .95, .55), 'rust', '4a4e52', .04, bottom=True)      # противовес
    for i in range(8): b.box((-.45 + i * .5, .98, -.05), (.05 + i * .5, 1.1, .05), NP, ('e8e4da', 'c8432c')[i % 2], .01, bottom=True)
    b.box((3.4, 0, -.12), (3.6, .98, .12), 'concrete', 'b0aca0', .03); [b.cyl((x, .55, .03), (x, .97, .03), .008, seg=4, col='8a8e92', caps=False) for x in np.arange(.2, 3.4, .35)]
    for j in range(4): [b.box((1.4 + i * .56 + .28 * (j % 2), j * .19, .92), (1.94 + i * .56 + .28 * (j % 2), .21 + j * .19, 1.28), 'fabric', ('a89a74', '9c8f6c', 'b0a27c')[(i + j) % 3], .085, .3) for i in range(4 - j // 2)]
    b.cyl((-2.9, 0, .9), (-2.9, 4.2, .9), .04, seg=7, layer='rust', col='b8bcc0'); b.patch((-2.86, 3.3, .9), (1.1, 0, .06), (0, .75, 0), 'fabric', 'e07a2a', .4, both=True); b.meta = dict(box=[2.1, 1.9], light=[-1.6, 2.1, 0]); b.done('kpp')
def chapel():
    b = B(); w, d, h = 2.4, 2.4, 2.5; b.box((-1.45, 0, -1.45), (1.45, .22, 1.9), 'concrete', 'a8a294', .04)
    for i, y in enumerate(np.arange(.34, h, .23)): c = ('c0a078', 'b0906a')[i % 2]; [b.cyl((-1.4, y, z), (1.4, y, z), .12, seg=9, layer='bark', col=c) for z in ((-1.2,) if y < 2.0 else (-1.2, 1.2))]; [b.cyl((x, y + .11, -1.4), (x, y + .11, 1.4), .12, seg=9, layer='bark', col=c) for x in (-1.2, 1.2)]; [b.cyl((x0, y, 1.2), (x1, y, 1.2), .12, seg=9, layer='bark', col=c) for x0, x1 in ((-1.4, -.5), (.5, 1.4))] if y < 2. else 0
    b.box((-.5, .22, 1.08), (.5, 2.02, 1.14), 'plain', '1a120c', .01, bottom=True); b.box((-.46, .3, .9), (.46, 1.7, 1.12), LAMP, 'c87a30', .01, bottom=True) if 0 else b.patch((-.44, .5, 1.15), (.88, 0, 0), (0, 1.3, 0), WIN, (.95, .5, .9), 9); [b.box((q * .5 - .06, .22, 1.2), (q * .5 + .06, 2.1, 1.36), 'planks', 'f0ece0', .015, bottom=True) for q in (-1, 1)]; b.box((-.62, 2.05, 1.2), (.62, 2.2, 1.4), 'planks', 'f0ece0', .02, bottom=True)
    roof(b, 3.2, 3.3, h, 1.3, 'shingle', '5a4a3a', 0, 'f0ece0')
    with b.at(0, 0, 0, 90): pass
    for sg in (1, -1): P = [(-1.2, h, 1.2 * sg), (1.2, h, 1.2 * sg), (0, h + .0, 1.2 * sg)]
    ends(b, 2.4, 2.6, h, 1.2, 'planks', 'b0906a'); b.box((-.42, h + 1., -.42), (.42, h + 1.75, .42), 'planks', 'c8a878', .02, bottom=True)
    with b.at(0, h + 1.75, 0): b.lathe([(.36, 0), (.42, .06), (.62, .3), (.66, .52), (.5, .82), (.24, 1.06), (.08, 1.28), (.05, 1.42), (0, 1.42)], 'shingle', 'b8985a', 18); b.box((-.03, 1.4, -.03), (.03, 2.2, .03), NP, 'e8c04a', .008, bottom=True); b.box((-.26, 1.82, -.025), (.26, 1.88, .025), NP, 'e8c04a', .008, bottom=True); b.box((-.14, 2.0, -.025), (.14, 2.05, .025), NP, 'e8c04a', .008, bottom=True)
    [post(b, x, 1., 2.1, .06) for x in (2.0, 3.0)]; beam(b, (1.9, 2.05, 1.), (3.1, 2.05, 1.), .05); b.cyl((2.5, 1.9, 1.), (2.5, 2.04, 1.), .02, seg=5, layer='rust', col='4a4642'); 
    with b.at(2.5, 1.42, 1.): b.lathe([(.26, 0), (.24, .06), (.17, .2), (.14, .36), (.08, .46), (0, .48)], NP, 'c89a3a', 16); b.cyl((0, -.1, 0), (0, .2, 0), .03, seg=6, layer='rust', col='3a3632')
    for i in range(7): b.cyl((-2.1 + (i % 4) * .16, 0, 1.2 + (i // 4) * .2), (-2.1 + (i % 4) * .16, .1 + .05 * (i % 3), 1.2 + (i // 4) * .2), .025, seg=6, layer='plain', col='f0e8d0'); b.cyl((-2.1 + (i % 4) * .16, .11 + .05 * (i % 3), 1.2 + (i // 4) * .2), (-2.1 + (i % 4) * .16, .17 + .05 * (i % 3), 1.2 + (i // 4) * .2), .012, .002, 5, LAMP, 'ffc860')
    b.meta = dict(box=[2.9, 2.9], light=[0, 1.6, 1.5]); b.done('chapel')
def book(b, x, y, z, h, c, ry=0): b.box((x, y, z), (x + .05, y + h, z + .17), 'fabric', c, .004, bottom=True)
def library():
    b = B(); w, d, h = 3.6, 2.4, 2.4; b.box((-w / 2, 0, -d / 2), (w / 2, .16, d / 2 + .5), 'planks', '8a6a48', .02); b.box((-w / 2, .16, -d / 2), (w / 2, h, -d / 2 + .1), 'planks', '5a7a8a', .015); [b.box((x, .16, -d / 2), (x + .1, h, d / 2), 'planks', '5a7a8a', .015) for x in (-w / 2, w / 2 - .1)]; b.box((-w / 2, .16, d / 2 - .1), (-.6, .8, d / 2), 'planks', '5a7a8a', .015); b.box((.6, .16, d / 2 - .1), (w / 2, .8, d / 2), 'planks', '5a7a8a', .015); [b.box((x - .05, .16, d / 2 - .1), (x + .05, h, d / 2), 'planks', 'f0ece0', .01) for x in (-w / 2 + .05, -.6, .6, w / 2 - .05)]
    roof(b, w + .7, d + .9, h, 1., 'shingle', 'a8483a', 0, 'f0ece0'); ends(b, w, d, h, .9, 'planks', '5a7a8a'); C_ = ['a83a30', '3f6b8a', 'c9a23f', '5a7a4a', '7a4a6a', 'd8d0b8', '3a3a44', 'c26a2e']
    for y in (.3, .78, 1.26, 1.74):      # полки во всю стену
        b.box((-w / 2 + .1, y - .04, -d / 2 + .1), (w / 2 - .1, y, -d / 2 + .34), 'planks', 'b8925c', .006, bottom=True); x = -w / 2 + .14
        while x < w / 2 - .2: b.box((x, y, -d / 2 + .12), (x + R.uniform(.035, .07), y + R.uniform(.24, .38), -d / 2 + .3), 'fabric', R.choice(C_), .004, bottom=True); x += R.uniform(.06, .085) if R.random() < .93 else .22
    with b.at(-1.05, .16, .35, 90): b.box((-.3, 0, -.3), (.3, .4, .3), 'fabric', '8a4a30', .06); b.box((-.3, .3, -.36), (.3, 1.05, -.2), 'fabric', '9a5638', .06, bottom=True); [b.box((q * .34 - .06, .1, -.3), (q * .34 + .06, .6, .3), 'fabric', '9a5638', .04, bottom=True) for q in (-1, 1)]
    b.cyl((-.35, .16, .3), (-.35, .62, .3), .03, seg=7, layer='planks', col='6a4428'); b.cyl((-.35, .62, .3), (-.35, .66, .3), .26, seg=16, layer='planks', col='a07448'); [b.box((-.5, .66 + k * .05, .2), (-.24, .705 + k * .05, .38), 'fabric', C_[k], .004, bottom=True) for k in range(4)]; lampon(b, .3, 1.8, .2)
    with b.at(1.5, .16, .2, -90): b.box((-.5, 0, -.25), (.5, .75, .2), 'planks', '9a7248', .015); b.box((-.2, .75, -.1), (.1, .8, .12), 'fabric', 'f0e8d0', .004, bottom=True)
    b.box((-1.5, h + .1, d / 2 + .36), (1.5, h + .52, d / 2 + .42), 'planks', '3a5060', .015, bottom=True); text(b, 'ЧИТАЛЬНЯ', 0, h + .2, d / 2 + .43, .27, NP, 'f8e8b8', .015); b.box((2., 0, .9), (2.06, 1.2, .96), 'planks', '6a4a30', .008); b.box((1.75, .7, .96), (2.35, 1.2, 1.), NP, 'f4ecd8', .01, bottom=True); text(b, 'ТИШЕ', 2.05, .98, 1.01, .13, 'plain', '5a2a20', .004); text(b, 'ОНИ СЛЫШАТ', 2.05, .8, 1.01, .08, 'plain', '5a2a20', .004); b.meta = dict(box=[3.8, 2.9], light=[0, 1.9, .4]); b.done('library')
def medtent():
    b = B(); w, d = 4.4, 3.4; H, S = 2.5, 1.45; b.box((-w / 2, 0, -d / 2), (w / 2, .06, d / 2), 'planks', '9a8468', .01); [post(b, 0 if 0 else x, 0, H, .045, 'a08058') for x in (-w / 2 + .05, w / 2 - .05)]
    for sg in (1, -1):
        with b.at(0, 0, 0, 0 if sg > 0 else 180):
            b.patch((-w / 2 - .15, S, d / 2 + .1), (w + .3, 0, 0), (0, H - S, -d / 2 - .1), 'fabric', 'c8ccb8', .5, both=True)
            if sg < 0: b.patch((-w / 2, .05, d / 2), (w, 0, 0), (0, S - .03, .06), 'fabric', 'bcc0aa', .5, both=True)
            else: [b.patch((x, .05, d / 2), (1.2, 0, 0), (0, S - .03, .06), 'fabric', 'bcc0aa', .5, both=True) for x in (-w / 2, w / 2 - 1.2)]
        X = sg * w / 2; P = [(X, .05, d / 2), (X, S, d / 2 + .06), (X, H, 0), (X, S, -d / 2 - .06), (X, .05, -d / 2)]
        for s2 in (1, -1): b.add(P, [(s2, 0, 0)] * 5, [(p[2], p[1]) for p in P], [(0, 4, 3, 2, 1)] if s2 > 0 else [(0, 1, 2, 3, 4)], 'fabric', 'c0c4b0')
        [b.tube([(sg * w / 2, S, z), (sg * (w / 2 + .9), .02, z * 1.25)], .01, 4, 'plain', 'd8d0b8') for z in (-1.6, 1.6)]
    for a, c in (((-.13, .42), (.13, 1.12)), ((-.35, .64), (.35, .9))):      # красный крест на скате
        k = (H - S) / (d / 2 + .1); L = math.hypot(1, k)
        with b.at(0, S + .03, d / 2 + .1, 0, 1, math.degrees(math.atan2(-1, k)) + 0): b.box((a[0] * 1.3 - 1.2, a[1] * 1.3 - .1, .0), (c[0] * 1.3 - 1.2, c[1] * 1.3 - .1, .02), NP, 'c8302a', .004, bottom=True)
    for x in (-1.3, .1, 1.4):
        with b.at(x, .06, -.55): bed(b, .8, ('7fa39a', 'a8a890', '7fa39a')[int(x + 2) % 3], True)
    b.cyl((-.6, .06, -.9), (-.6, 1.7, -.9), .014, seg=5, layer='rust', col='c8ccce'); b.box((-.66, 1.45, -.92), (-.54, 1.68, -.88), GLASS, 'e0c8a0', .01, bottom=True); b.box((1.2, .06, .8), (1.9, .5, 1.3), NP, 'e8ece8', .03); b.box((1.5, .505, .95), (1.6, .51, 1.15), NP, 'c8302a', .002, bottom=True); b.box((1.45, .505, 1.), (1.65, .511, 1.1), NP, 'c8302a', .002, bottom=True); lampon(b, 0, 1.95, .3, 'e8fff0'); b.meta = dict(box=[4.5, 3.5], light=[0, 1.9, .3]); b.done('medtent')
def brewhse():
    b = B(); [post(b, x, z, 2.4, .09) for x in (-2., 2.) for z in (-1.3, 1.3)]; roof(b, 4.9, 3.5, 2.4, 1., 'shingle', '6a4a30'); [beam(b, (x, 2.36, -1.3), (x, 2.36, 1.3)) for x in (-2., 2.)]; b.box((-2., 0, -1.38), (2., 2.3, -1.28), 'planks', '7a5a3c', .015)
    with b.at(-1.1, 0, -.4): b.lathe([(.62, 0), (.62, .4), (.55, .42)], 'brick', 'a86a52', 16); b.lathe([(.5, .42), (.6, .6), (.62, 1.), (.5, 1.35), (.22, 1.55), (.12, 1.75), (.1, 2.0), (0, 2.02)], NP, 'c87a40', 20); b.lathe([(.625, .8), (.64, .82), (.625, .84)], NP, 'e0a060', 20); b.box((-.22, .05, .55), (.22, .32, .64), 'plain', '140f0c', .02, bottom=True); b.patch((-.18, .07, .645), (.36, 0, 0), (0, .2, 0), LAMP, 'ff7a28', 1)
    b.tube([(-1.1, 1.95, -.4), (-.6, 2.05, -.4), (-.1, 1.6, -.4), (0, 1.2, -.4)], .045, 8, NP, 'c87a40')
    for i in range(3): x = .15 + i * .66; b.cyl((x, .34, -1.05), (x, .34, -.2), .3, seg=16, layer='planks', col='8a5a34'); [b.cyl((x, .34, z), (x, .34, z + .05), .308, seg=16, layer='rust', col='4a4c4e') for z in (-1., -.65, -.3)]; b.cyl((x, .22, -.2), (x, .22, -.08), .025, seg=6, layer=NP, col='d8a84a')
    for i in range(2): x = .48 + i * .66; b.cyl((x, .9, -1.05), (x, .9, -.2), .3, seg=16, layer='planks', col='966238'); [b.cyl((x, .9, z), (x, .9, z + .05), .308, seg=16, layer='rust', col='4a4c4e') for z in (-1., -.65, -.3)]
    b.box((-.9, .9, .85), (1.9, 1., 1.35), 'planks', 'a07448', .015, bottom=True); b.box((-.85, 0, .9), (1.85, .9, 1.28), 'planks', '8a6038', .015)
    for x in (-.5, .1, .95, 1.5): b.cyl((x, 1., 1.1), (x, 1.17, 1.1), .06, seg=10, layer=GLASS, col='e8a030'); b.cyl((x, 1.17, 1.1), (x, 1.21, 1.1), .065, .05, 10, 'plain', 'fff8e8'); b.tube([(x + .05, 1.04, 1.1), (x + .11, 1.06, 1.1), (x + .11, 1.13, 1.1), (x + .05, 1.15, 1.1)], .01, 4, GLASS, 'e8d8b0')
    [sack(b, -1.75 + i * .1, 0, .5 + i * .5, 0, 'd8c49a', .27) for i in range(2)]; [b.cyl((x, .0, 1.85), (x, .5, 1.85), .13, .17, 10, 'planks', '7a5230') for x in (-.2, .7, 1.5)]; b.box((-1.7, 2.45, 1.7), (1.7, 2.9, 1.76), 'planks', '3a2a1c', .015, bottom=True); text(b, 'ПИВО ВМЕСТО НОВОСТЕЙ', 0, 2.57, 1.77, .22, NP, 'f0c860', .012); lampon(b, .5, 1.95, .6); b.meta = dict(box=[4.4, 3.2], light=[.4, 1.9, .5], smoke=[-1.1, 3.4, -.4]); b.done('brewhse')

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear(); [f() for f in (wturb, solar, smokehse, pigsty, herbbed, cartr, joinery, kpp, chapel, library, medtent, brewhse)]
    bake_and_save(a[0], 'fast' in a)
