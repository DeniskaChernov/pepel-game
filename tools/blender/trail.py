# Пятнадцатый набор: мелочи леса, обочин и дворов, чтобы мир не был пустым.
# blender -b -P tools/blender/trail.py -- C:/zombi-game/game/3d/kit15 [fast]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, random
from kit import *
import kit
from buildings import text, leaf
from street import greens
from works import stone, ladder
R = random.Random(151); sin, cos, pi = math.sin, math.cos, math.pi
U = R.uniform
def bloom(b, x, z, h, r, col, eye, seed):
    """Цветок: стебель, лепестки, серединка"""
    q = random.Random(seed); t = (x + q.uniform(-.05, .05), h, z + q.uniform(-.05, .05)); b.cyl((x, 0, z), t, .006, .004, 3, 'grass', '7f9a55', caps=False)
    for i in range(6):
        a = i * pi / 3 + q.random(); d = np.array([cos(a), .25, sin(a)]) * r; w = np.array([-sin(a), 0, cos(a)]) * r * .42; c = np.array(t); b.add([c, c + d * .6 + w, c + d, c + d * .6 - w], [(0, 1, 0)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2, 3)], 'paint', col)
    with b.at(*t): b.lathe([(r * .28, -.003), (r * .2, .015), (0, .02)], 'paint', eye, 6)
def flowers():
    for n, (c1, c2, e) in enumerate((('f0ece0', 'e8dca8', 'e0a828'), ('a9b8ff', 'd0a4f4', 'e8d890'), ('ff6a50', 'ff9a62', '3a2a20'))):
        b = B(); greens(b, 0, -.08, 0, .36, 40 + n, 8, col=('b4cc80', '9cb868', 'c4d490'))
        for i in range(20): a, d = U(0, 6.28), U(.05, .8); bloom(b, d * cos(a), d * sin(a), U(.24, .5), U(.085, .125), R.choice([c1, c1, c2]), e, i + n * 50)
        b.done(f'bloom{n + 1}')
def fern():
    b = B()
    for i in range(11):
        a = i * 2 * pi / 11 + U(-.2, .2); L = U(.6, .95); D, W = np.array([cos(a), 0, sin(a)]), np.array([-sin(a), 0, cos(a)]); P = [D * L * t + (0, .62 * sin(t * 2.3) * L, 0) for t in (0, .35, .7, 1)]; w = [.05, .16, .12, .01]; col = R.choice(['7c9a4e', '6a8a44', '8fa85a'])
        for k in range(3):
            for s in (1, -1): b.add([P[k], P[k + 1], P[k + 1] + W * s * w[k + 1] - (0, .03, 0), P[k] + W * s * w[k] - (0, .03, 0)], [norm(D * .2 + (0, 1, 0) + W * s * .3)] * 4, [(0, k / 3), (0, (k + 1) / 3), (1, (k + 1) / 3), (1, k / 3)], [(0, 1, 2, 3)] if s < 0 else [(3, 2, 1, 0)], 'grass', col)
    b.done('fern')
def logs():
    b = B(); b.cyl((-1.9, .3, 0), (1.7, .24, .2), .34, .26, 14, 'bark', '8f7a66', rings=5, bend=(0, .08, .1)); b.cyl((-1.905, .3, 0), (-1.9, .3, 0), .29, seg=14, layer='planks', col='b89468'); b.cyl((.3, .4, .1), (.75, .95, .55), .08, .03, 7, 'bark', '8f7a66'); b.cyl((-.7, .4, 0), (-.95, .85, -.4), .07, .03, 7, 'bark', '8f7a66')
    for i in range(6): x = U(-1.6, 1.4); stone(b, x, .5, U(-.12, .16), U(.12, .24), i, '6f8a44')          # мох подушками
    for i in range(5): x = -1.3 + i * .5; b.cyl((x, .3 + .05 * (i % 2), .3), (x, .33 + .05 * (i % 2), .3), .11, .08, 9, 'paint', 'c88a4a')
    b.meta = dict(box=[3.6, .7]); b.done('logmoss')
    b = B()
    for i in range(13): a = U(0, 6.28); L = U(.5, 1.1); x, z = U(-.3, .3), U(-.3, .3); b.cyl((x - cos(a) * L / 2, .05 + i * .03, z - sin(a) * L / 2), (x + cos(a) * L / 2, .08 + i * .032, z + sin(a) * L / 2), .035, .018, 5, 'bark', R.choice(['8a7560', '75624e', '9a866e']))
    b.done('twigs')
def anthill():
    b = B(); b.lathe([(.75, -.03), (.62, .1), (.42, .36), (.2, .58), (.06, .66), (0, .67)], 'forest', 'a07a50', 16)
    for i in range(26): a, t = U(0, 6.28), U(.1, .9); r = .68 * (1 - t); b.cyl((r * cos(a), t * .62 + .02, r * sin(a)), (r * cos(a) + U(-.14, .14), t * .62 + U(.02, .08), r * sin(a) + U(-.14, .14)), .008, seg=3, layer='bark', col='b89468', caps=False)
    b.done('anthill')
def stand():
    b = B(); H = 3.1
    for x in (-1, 1):
        for z in (-1, 1): b.cyl((x * .85, 0, z * .85), (x * .62, H + 1.9, z * .62), .07, .055, 8, 'bark', '9a7f62')
    for y in (.9, 2.0):
        for s in (1, -1): k = .8 - y * .05; b.cyl((-k, y, s * k), (k, y + .8, s * k), .035, seg=6, layer='bark', col='8a7056'); b.cyl((s * k, y, -k), (s * k, y + .8, k), .035, seg=6, layer='bark', col='8a7056')
    [b.box((-.8 + i * .27, H, -.8), (-.56 + i * .27, H + .06, .8), 'planks', R.choice(['94744e', '7f6444', 'a58460']), .01, bottom=True) for i in range(6)]
    for s in (1, -1): b.box((-.74, H + .1, s * .7 - .02), (.74, H + .8, s * .7 + .02), 'planks', '86694a', .01)
    b.box((-.72, H + .1, -.7), (-.68, H + .8, .7), 'planks', '7a5f42', .01);
    for s in (1, -1): b.patch((-.95 * s, H + 1.8, s * .95), (1.9 * s, 0, 0), (0, .45, -s * .95), 'shingle', '6a6a58', both=True)
    ladder(b, 0, .85, H, .5, .7); b.meta = dict(r=1.0); b.done('stand')
def camp():
    b = B()
    for i in range(9): a = i * 2 * pi / 9; stone(b, .42 * cos(a), .06, .42 * sin(a), .12, i, '7a756a')
    [b.cyl((.3 * cos(a), .05, .3 * sin(a)), (-.05 * cos(a), .2, -.05 * sin(a)), .045, .03, 6, 'bark', '2c2622') for a in (0, 1.3, 2.6, 3.9, 5.2)]
    for s in (1, -1): b.cyl((s * .62, 0, 0), (s * .6, .95, 0), .025, seg=6, layer='bark', col='8a7056')
    b.cyl((-.66, .93, 0), (.66, .93, 0), .018, seg=6, layer='rust', col='8a8a84'); b.lathe([(.02, .4), (.15, .42), (.18, .5), (.17, .64), (.19, .66), (.15, .66), (0, .6)], 'rust', '4a4c4c', 14); b.tube([(-.17, .64, 0), (-.1, .84, 0), (0, .9, 0), (.1, .84, 0), (.17, .64, 0)], .008, 5, 'rust', '6a6a66')
    b.cyl((-1.4, .2, -.7), (-1.0, .2, .8), .19, .18, 11, 'birch', 'e0d8c8'); b.cyl((.9, .18, -1.0), (1.5, .18, .3), .17, .16, 11, 'bark', '8f7a66'); b.box((.55, 0, .85), (.95, .06, 1.15), 'fabric', '7a3a30', .02); b.lathe([(.05, 0), (.05, .12), (.045, .13)], 'rust', 'b84a34', 10)
    b.meta = dict(r=.6); b.done('camp')
def picnic():
    b = B(); [b.box((-.95, .74, -.38 + i * .2), (.95, .79, -.2 + i * .2), 'planks', R.choice(['a08058', '8a6c48', '94784f']), .01, bottom=True) for i in range(4)]
    for s in (1, -1):
        [b.box((-.95, .43, s * .78 - .14 + i * .15), (.95, .47, s * .78 - .01 + i * .15), 'planks', '8a6c48', .01, bottom=True) for i in range(2)]
        b.cyl((s * .7, 0, -.75), (s * .7, .74, .25), .045, seg=6, layer='planks', col='6f5438'); b.cyl((s * .7, 0, .75), (s * .7, .74, -.25), .045, seg=6, layer='planks', col='6f5438'); b.cyl((s * .7, .4, -.85), (s * .7, .4, .85), .04, seg=6, layer='planks', col='6f5438')
    b.lathe([(.03, .79), (.12, .8), (.14, .82)], 'paint', 'd8d4c8', 12)
    with b.at(.4, .84, .1, 30, 1, 90): b.lathe([(.04, 0), (.045, .02), (.045, .18), (.018, .25), (.018, .3), (0, .3)], 'plain', '3f6a48', 10)
    b.meta = dict(box=[1.9, 1.7]); b.done('picnic')
def scare():
    b = B(); b.cyl((0, 0, 0), (0, 1.95, 0), .045, seg=7, layer='planks', col='8a6a48'); b.cyl((-.85, 1.4, 0), (.85, 1.46, 0), .035, seg=7, layer='planks', col='8a6a48')
    b.lathe([(.36, .72), (.3, .95), (.24, 1.3), (.28, 1.48), (.1, 1.56)], 'fabric', '6a4a3a', 12); [b.cyl((s * .22, 1.43, 0), (s * .72, 1.42, 0), .1, .12, 9, 'fabric', '6a4a3a') for s in (1, -1)]
    with b.at(0, 1.78, 0): b.mesh(blob(.19, 3, .95, .08, 2), lambda c, n, m: ('fabric', 'c8a870'))
    b.lathe([(.36, 1.88), (.37, 1.9), (.18, 1.93), (.15, 2.12), (0, 2.16)], 'fabric', '4a4236', 14); [b.box((s * .07 - .022, 1.8, .165), (s * .07 + .022, 1.845, .19), 'plain', '14110f', .005) for s in (1, -1)]; b.tube([(-.08, 1.7, .18), (0, 1.67, .19), (.08, 1.71, .18)], .008, 4, 'plain', '14110f')
    for s in (1, -1): [b.cyl((s * .76, 1.42, 0), (s * U(.86, .98), 1.42 + U(-.16, .08), U(-.1, .1)), .008, seg=3, layer='grass', col='d8b868', caps=False) for _ in range(7)]
    b.done('scare')
def tires():
    b = B(); T = lambda r=.33, w=.1: b.lathe([(r * .55, -w), (r * .92, -w), (r, -w * .6), (r, w * .6), (r * .92, w), (r * .55, w), (r * .5, 0), (r * .55, -w)], 'plain', '232425', 18)
    for x, y, z, a in ((0, .1, 0, 0), (.06, .3, .03, 0)):
        with b.at(x, y, z, a): T()
    with b.at(.55, .3, .1, 20, 1, 0, 72): T()
    b.done('tires')
def case():
    b = B(); c = '7a4a34'
    with b.at(0, 0, 0, 12): b.box((-.36, 0, -.24), (.36, .14, .24), 'fabric', c, .03); b.box((-.33, .12, -.21), (.33, .15, .21), 'fabric', 'c8b48c', .005)
    with b.at(0, .14, -.27, 12, 1, -72): b.box((-.36, 0, 0), (.36, .1, .46), 'fabric', c, .03, bottom=True)
    for x, z, a, k in ((.1, .02, 20, 'b8443c'), (-.15, .06, 60, '4a6a8a'), (.55, .4, 40, 'd8d0bc'), (-.6, .35, 110, '6a7a4a')):
        with b.at(x, .14 if abs(x) < .3 else 0, z, a): b.box((-.16, 0, -.1), (.16, .05, .1), 'fabric', k, .02)
    b.box((.2, 0, .55), (.36, .02, .67), 'paint', 'e8e0cc', .004); b.done('case')
def cart():
    b = B(); m = 'a8aeb0'; g = lambda y, w0, z0, z1: [(-w0, y, z0), (w0, y, z0), (w0, y, z1), (-w0, y, z1), (-w0, y, z0)]
    with b.at(0, .27, 0, 0, 1, 0, 78):
        for y, w, a, c in ((.35, .2, -.3, .32), (.5, .22, -.34, .36), (.66, .24, -.38, .4), (.82, .26, -.42, .44)): b.tube(g(y, w, a, c), .009, 4, 'rust', m)
        for i in range(8): z = -.3 + i * .62 / 7; k = z * 1.36 + .02; [b.cyl((s * .2, .35, z), (s * .26, .82, k), .005, seg=3, layer='rust', col=m, caps=False) for s in (1, -1)]; b.cyl((-.2, .35, z), (.2, .35, z), .005, seg=3, layer='rust', col=m, caps=False)
        for s in (1, -1): b.tube([(s * .2, .35, -.3), (s * .2, .14, -.36), (s * .2, .12, .34)], .013, 5, 'rust', m); [b.cyl((s * .2 - .015, .06, z), (s * .2 + .015, .06, z), .06, seg=10, layer='plain', col='26282a') for z in (-.33, .32)]
        b.cyl((-.26, .95, -.52), (.26, .95, -.52), .018, seg=7, layer='paint', col='c23a2c'); [b.cyl((s * .26, .82, -.42), (s * .26, .95, -.52), .01, seg=4, layer='rust', col=m) for s in (1, -1)]
    b.done('cart')
def pram():
    b = B(); c = '3f5a6a'
    for s in (1, -1):
        b.cyl((s * .24, .3, -.28), (s * .24, .62, .3), .014, seg=5, layer='rust', col='b0b4b4'); b.cyl((s * .24, .3, .28), (s * .24, .62, -.2), .014, seg=5, layer='rust', col='b0b4b4')
        for z in (-.3, .3): b.tube([(s * .28, .17 + .16 * cos(a), z + .16 * sin(a)) for a in np.linspace(0, 2 * pi, 13)], .014, 5, 'plain', '202224'); [b.cyl((s * .28, .17, z), (s * .28, .17 + .15 * cos(a), z + .15 * sin(a)), .004, seg=3, layer='rust', col='b0b4b4', caps=False) for a in np.linspace(0, 5.2, 6)]
    b.box((-.21, .5, -.36), (.21, .74, .3), 'fabric', c, .06, bottom=True); P = [(.0 + .36 * sin(a), .74 + .3 * cos(a)) for a in np.linspace(-1.55, .5, 7)]
    for (z0, y0), (z1, y1) in zip(P, P[1:]): b.patch((-.21, y0, z0 - .02), (.42, 0, 0), (0, y1 - y0, z1 - z0), 'fabric', '4a6a7c', both=True)
    b.tube([(-.2, .7, .3), (-.2, .98, .55), (.2, .98, .55), (.2, .7, .3)], .013, 6, 'rust', 'c0c4c4'); b.done('pram')
def bed():
    b = B()
    with b.at(0, .02, 0, 0, 1, 2, 3): b.box((-.45, 0, -.95), (.45, .2, .95), 'fabric', 'b0a48c', .06); [b.box((-.455, .06, z), (.455, .205, z + .1), 'fabric', '7a8a9a', .01) for z in (-.7, -.2, .3)]; b.box((-.25, .19, .1), (.2, .206, .6), 'paint', '6a3a28', .004)
    b.done('mattress')
def rails():
    b = B(); [b.box((x - .05, 0, -.05), (x + .05, .72, .05), 'rust', '8a8a84', .01) for x in (-1.5, 0, 1.5)]; Y = [(.42, .05), (.48, .12), (.55, .07), (.62, .12), (.7, .05)]
    for (y0, z0), (y1, z1) in zip(Y, Y[1:]): b.patch((-2, y0, z0), (4, 0, 0), (0, y1 - y0, z1 - z0), 'rust', 'b4b6b0', both=True)
    [b.box((x, .52, .1), (x + .12, .6, .125), 'paint', 'c84a34', .005) for x in (-1.7, -.2, 1.3)]; b.meta = dict(box=[4, .3]); b.done('guard')
def bags():
    b = B()
    for i, (x, z, r, c) in enumerate(((0, 0, .3, '26282a'), (.42, .12, .25, '2c3a34'), (.15, .38, .22, '26282a'), (-.36, .2, .2, '34364a'))):
        with b.at(x, r * .72, z): b.mesh(blob(r, i + 5, .85, .22, 2), lambda k, n, m, c=c: ('fabric', c))
        b.cyl((x, r * 1.35, z), (x + .03, r * 1.75, z), .02, .06, 6, 'fabric', c)
    b.done('bags')
    b = B()
    for y in (0, .15):
        with b.at(0, y, 0, y * 60): [b.box((-.6, .0, z - .05), (.6, .1, z + .05), 'planks', '7a6248', .008) for z in (-.42, 0, .42)]; [b.box((-.6 + i * .2, .1, -.5), (-.45 + i * .2, .13, .5), 'planks', R.choice(['a08864', '8a7252', '94805c']), .005, bottom=True) for i in range(6)]
    b.done('pallet')
def boxes():
    b = B()
    for x, z, y, s, a, c in ((0, 0, 0, .5, 8, 'b08a5c'), (.55, .1, 0, .4, -14, 'a07c50'), (.05, .04, .5, .38, 24, 'bc9668'), (-.45, .4, 0, .3, 50, 'a8835a')):
        with b.at(x, y, z, a): b.box((-s / 2, 0, -s / 2), (s / 2, s, s / 2), 'plain', c, .012); b.box((-.03, s, -s / 2), (.03, s + .004, s / 2), 'paint', 'd8c8a0', .001)
    b.done('boxes')
def post():
    b = B(); b.box((-.05, 0, -.05), (.05, .9, .05), 'rust', '4a4e52', .01); b.box((-.26, .75, -.18), (.26, 1.35, .18), 'paint', '2f5a92', .05, bottom=True); b.box((-.2, 1.16, .175), (.2, 1.21, .19), 'plain', '101214', .004); text(b, 'ПОЧТА', 0, .95, .185, .12, 'paint', 'e8e4d8', .004); b.done('mailbox')
    b = B(); b.box((-.48, 0, -.4), (.48, 1.95, .38), 'paint', 'b8382c', .04); b.box((-.4, .62, .375), (.2, 1.75, .395), GLASS, '3a4a50', .01); [b.box((-.38, .7 + i * .26, .39), (.18, .72 + i * .26, .4), 'rust', 'a0a4a4', .002) for i in range(4)]
    for i in range(4): [b.cyl((-.3 + j * .13, .73 + i * .26, .4), (-.3 + j * .13, .87 + i * .26, .4), .035, seg=7, layer='paint', col=R.choice(['e0a030', 'd8d4c8', '3f7a52', '4a6ab0'])) for j in range(4) if R.random() < .55]
    b.box((.26, 1.1, .378), (.4, 1.5, .4), 'plain', '1e2224', .006); b.box((-.38, .2, .375), (.38, .42, .395), 'plain', '16181a', .01); text(b, 'ГАЗИРОВКА', 0, 1.8, .385, .1, 'paint', 'f0e8d0', .004); b.meta = dict(box=[1, .8]); b.done('vending')
def booth():
    b = B(); c = 'b04a34'
    for x in (-.45, .45):
        for z in (-.45, .45): b.box((x - .04, 0, z - .04), (x + .04, 2.2, z + .04), 'paint', c, .008)
    b.box((-.52, 2.2, -.52), (.52, 2.42, .52), 'paint', c, .04, bottom=True); text(b, 'ТЕЛЕФОН', 0, 2.26, .53, .12, 'paint', 'f0e8d0', .004); b.box((-.5, 0, -.5), (.5, .06, .5), 'concrete', '8a867c', .01)
    b.patch((-.41, .1, -.45), (.82, 0, 0), (0, 2.05, 0), 'paint', '8a9a94', both=True)
    for s in (1, -1): b.patch((s * .45, 1.1, -.41), (0, 0, .82), (0, 1.0, 0), GLASS, '6a8080', both=True); b.patch((s * .45, .1, -.41), (0, 0, .82), (0, .95, 0), 'paint', c, both=True)
    b.box((-.2, 1.1, -.44), (.2, 1.65, -.3), 'plain', '2a2c2e', .02); b.tube([(-.12, 1.2, -.3), (-.16, .8, -.15), (-.05, .55, -.05)], .012, 5, 'plain', '1c1c1c'); b.cyl((-.05, .42, -.05), (-.03, .58, -.04), .03, seg=7, layer='plain', col='1c1c1c'); b.meta = dict(r=.55); b.done('phonebox')

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear()
    for f in (flowers, fern, logs, anthill, stand, camp, picnic, scare, tires, case, cart, pram, bed, rails, bags, boxes, post, booth): f(); print('OK', f.__name__, len(kit.OUT))
    print('tris', sorted(((sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT), reverse=True))
    bake_and_save(a[0], 'fast' in a)
