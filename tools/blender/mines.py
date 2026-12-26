# Двадцать девятый набор: рудник трёх ступеней, осёл, телега, волокуша, указатель пути, груз.
# blender -b -P tools/blender/mines.py -- C:/zombi-game/game/3d/kit29 [fast]
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from forge import *
import kit, beasts
from beasts import limb, eye, save
from buildings import text
from forge import cart, rails, roof_, stone, pole, beam, tube, block, turn, plate, pile
kit.OUT.clear(); Q = random.Random(29); ROCK = ['8a8378', '7e776c', '948d82']

def donkey():
    beasts.FUR[:] = [900, .03]; c, w, dk = '8d857c', 'd8d2c6', '3a322c'; b = B()
    limb(b, [(.98, -.62, .01, .01), (.98, -.57, .13, .15), (.97, -.36, .2, .22), (.92, -.05, .2, .215), (.95, .24, .18, .2), (1.03, .42, .13, .19), (1.1, .52, .03, .05)], c, w, seg=16); limb(b, [(1.02, -.58, .025, .03), (.86, -.66, .02, .02), (.62, -.67, .018, .018), (.55, -.67, .035, .035), (.42, -.67, .01, .01)], c, None, tip=dk, seg=8)
    limb(b, [(1.17, .34, .02, .02), (1.14, .1, .012, .018), (1.13, -.3, .012, .012)], dk, None, seg=6); h = B()
    limb(h, [(-.12, -.12, .08, .15), (.06, .02, .085, .14), (.26, .16, .07, .1), (.38, .23, .055, .06), (.42, .25, .01, .02)], c, w)
    limb(h, [(.42, .13, .01, .01), (.44, .19, .075, .085), (.38, .33, .066, .07), (.28, .47, .052, .055), (.21, .56, .052, .05), (.18, .6, .01, .014)], c, None, tip='e4ddd0'); [h.cyl((s * .03, .215, .595), (s * .034, .213, .607), .012, .01, 8, 'paint', '2a2220') for s in (1, -1)]
    limb(h, [(.52, .15, .018, .02), (.4, .06, .016, .035), (.22, -.04, .014, .035), (.05, -.12, .008, .02)], dk, None, seg=6)
    for s in (1, -1): limb(h, [(.49, .2, .018, .022), (.58, .17, .036, .018), (.72, .13, .03, .014), (.8, .12, .003, .003)], c, 'c8b8a8', x=s * .055, lean=s * .1, seg=9, tip=dk)
    eye(h, .058, .44, .31, .014)
    for y, z, r in ((.33, .4, .066), (.44, .25, .078)): h.lathe if 0 else tube(h, [(cos(a) * r, y + sin(a) * r * .7, z + sin(a) * r * .75) for a in np.linspace(0, 2 * pi, 13)], [.007] * 13, 5, 'fabric', '6a2a20', 0, 1)      # уздечка
    f = B(); limb(f, [(.1, -.02, .03, .07), (0, 0, .075, .11), (-.24, .02, .052, .062), (-.42, .015, .04, .042), (-.62, 0, .027, .03), (-.76, 0, .03, .034), (-.82, .02, .04, .045), (-.875, .025, .04, .046)], c, None, tip=dk, seg=10)
    r = B(); limb(r, [(.12, 0, .04, .1), (0, 0, .1, .16), (-.2, .04, .07, .1), (-.4, -.05, .042, .05), (-.48, -.09, .034, .042), (-.7, -.05, .026, .03), (-.82, -.02, .034, .04), (-.9, 0, .04, .046)], c, None, tip=dk, seg=10); save('donkey', b, h, f, r, [[0, 1.12, .44], [.115, .87, .32], [.12, .9, -.42]]); beasts.FUR[:] = [0, 0]
def wheel(b, x, y, z, r):
    turn(b, [(r - .06, -.03), (r - .005, -.035), (r, -.03), (r, .03), (r - .005, .035), (r - .06, .03), (r - .06, -.03)], (x, y, z), (1, 0, 0), 'planks', WOODD, 26); turn(b, [(r + .001, -.03), (r + .012, -.03), (r + .012, .03), (r + .001, .03)], (x, y, z), (1, 0, 0), 'rust', '5a5450', 26); turn(b, [(.02, -.09), (.07, -.08), (.075, 0), (.07, .08), (.02, .09)], (x, y, z), (1, 0, 0), 'planks', WOOD, 12)
    for k in range(8): a = k * pi / 4 + .2; beam(b, (x, y + cos(a) * .06, z + sin(a) * .06), (x, y + cos(a) * (r - .05), z + sin(a) * (r - .05)), .04, .05, WOOD, seed=k, seg=1)
def box_(b, x, y0, z0, z1, n=3, h=.13):
    for i in range(n):
        [beam(b, (s * x, y0 + .06 + i * (h + .012), z0), (s * x, y0 + .06 + i * (h + .012), z1), .035, h, Q.choice([WOOD, '94785a', '8a6e50']), seed=i * 3 + s, seg=1) for s in (1, -1)]; [beam(b, (-x, y0 + .06 + i * (h + .012), z), (x, y0 + .06 + i * (h + .012), z), .035, h, Q.choice([WOOD, '94785a']), seed=i * 5 + 40, seg=1) for z in (z0, z1)]
def dcart():
    b = B(); [wheel(b, s * .72, .52, -.15, .52) for s in (1, -1)]; beam(b, (-.72, .52, -.15), (.72, .52, -.15), .07, .07, WOODD, seed=1, seg=1); [beam(b, (x, .66, -1.05), (x, .66, .75), .19, .04, Q.choice([WOOD, '94785a']), seed=int(x * 10) + 9, seg=1) for x in (-.4, -.2, 0, .2, .4)]
    box_(b, .52, .68, -1.05, .75, 3); [beam(b, (s * .42, .6, -.9), (s * .36, .86, 2.35), .06, .07, WOODD, seed=s + 5) for s in (1, -1)]; [beam(b, (s * .55, .6, z), (s * .57, 1.18, z), .05, .06, WOODD, seed=8, seg=1) for s in (1, -1) for z in (-.95, .65)]; block(b, (-.46, 1.02, .5), (.46, 1.07, .78), 'planks', WOOD, .01); b.meta = dict(noground=1); b.done('ln_cart')
def sled():
    b = B(); [tube(b, [(s * .5, .08, -1.1), (s * .5, .05, 0), (s * .5, .06, 1.0), (s * .48, .2, 1.35), (s * .46, .48, 1.5)], [.045, .05, .05, .045, .035], 8, 'bark', '9a7a5a', .05, s + 2) for s in (1, -1)]; [beam(b, (-.55, .14, z), (.55, .14, z), .09, .07, WOODD, seed=int(z * 5) + 9, seg=1) for z in (-.95, -.3, .35, .95)]
    [beam(b, (x, .2, -1.05), (x, .2, 1.05), .2, .035, Q.choice([WOOD, '94785a']), seed=int(x * 10) + 7, seg=1) for x in (-.42, -.21, 0, .21, .42)]; box_(b, .52, .2, -1.05, 1.0, 2); beam(b, (-.46, .46, 1.49), (.46, .46, 1.49), .05, .05, WOODD, seed=3, seg=1); [tube(b, [(s * .4, .44, 1.48), (s * .33, .7, 2.0), (s * .28, .92, 2.6)], [.016] * 3, 5, 'fabric', 'b89c6c', 0, 1) for s in (1, -1)]; b.meta = dict(noground=1); b.done('ln_sled')
def load():       # груз: белый, цвет даёт руда
    b = B(); [stone(b, Q.uniform(.1, .2), 200 + i, .85, keep=.1, at=(Q.uniform(-.36, .36), .02 + Q.uniform(0, .16), Q.uniform(-.75, .75)), col=Q.choice(['ffffff', 'e0e0e0', 'f0ece8']), moss=0, sub=2) for i in range(26)]; b.meta = dict(noground=1); b.done('ln_load')
def sign():
    b = B(); pole(b, (0, -.1, 0), (.03, 2.35, 0), .07, .055, 3, 9, 3, cap=(2,)); n = 0
    for y, a, col in ((2.0, 12, '9a7c5a'), (1.68, 190, 'a98a66')):
        with b.at(0, y, 0, a): plate(b, [(.08, -.12), (.95, -.12), (1.12, 0), (.95, .12), (.08, .12)], .035, 'planks', col, .006, 1, x=.07) if 0 else beam(b, (0, 0, .07), (1.0, 0, .07), .035, .24, col, seed=int(y * 7), seg=1); text(b, ('РУДНИК', 'ДОМОЙ')[n], .5, -.06, .1, .15, 'paint', '2a2220', .004)
        n += 1
    [stone(b, .16, 60 + i, .7, at=(cos(i * 1.7) * .22, 0, sin(i * 1.7) * .22), col=ROCK[i % 3], moss=.6, sub=2) for i in range(4)]; b.meta = dict(r=.2); b.done('ln_sign')

def hill(b, s=1.):      # склон с жилой: общий для трёх ступеней, чтобы место узнавалось
    for i, (x, z, r, f) in enumerate(((-2.6, -2.4, 2.1, 1.0), (2.5, -2.5, 2.2, .95), (0, -3.6, 2.7, 1.25), (-1.35, -2.7, 1.5, 1.7), (1.5, -2.8, 1.5, 1.65), (-4.2, -1.6, 1.3, .7), (4.2, -1.5, 1.25, .75), (0, -2.6, 1.3, 2.35))): stone(b, r, 300 + i, f, 1, .95, 16, .34, (x, 0, z), ROCK[i % 3], .8)
    b.patch((-1.05, 0, -1.62), (2.1, 0, 0), (0, 2.35, 0), 'plain', '050506', 3)
def mouth(b, metal=0):
    for z in (-1.55, -.75):
        if metal: [block(b, (s * 1.1 - .09, 0, z - .1), (s * 1.1 + .09, 2.45, z + .1), 'rust', '7a5a48', .01) for s in (1, -1)]; block(b, (-1.35, 2.42, z - .11), (1.35, 2.62, z + .11), 'rust', '7a5a48', .01)
        else: [pole(b, (s * 1.18, -.1, z), (s * 1.0, 2.4, z), .14, .12, int(z * 10) + s + 40, 9, 2) for s in (1, -1)]; pole(b, (-1.4, 2.48, z), (1.4, 2.5, z), .15, .14, int(z * 7) + 45, 9, 2, cap=(0, 2))
    [beam(b, (x, 2.68, -1.9), (x, 2.68, -.5), .3, .05, Q.choice([WOOD, '8a6e50']), seed=int(x * 10)) for x in (-1.1, -.75, -.4, -.05, .3, .65, 1.0)]
def heap(b, x, z, n, s=1.): [stone(b, Q.uniform(.14, .3) * s, 400 + i + int(x * 10), .8, keep=.14, at=(x + Q.gauss(0, .5 * s), .02 + .1 * (i % 4), z + Q.gauss(0, .42 * s)), col=Q.choice(['ffffff', 'e6e2dc', 'd8d4ce']), moss=0, sub=2) for i in range(n)]
def tools_(b, x, z):
    with b.at(x, 0, z, 0, 1, -18): haft(b, 0, 1.0, .02, 'b8905e'); plate(b, [(-.34, .85), (-.1, .95), (.1, .95), (.34, .85), (.1, 1.0), (-.1, 1.0)], .035, 'rust', '6a6d70', .003)
    with b.at(x + .35, 0, z + .05, 30, 1, -14): haft(b, 0, 1.05, .018, 'b8905e'); plate(b, [(-.12, -.02), (.12, -.02), (.13, .22), (0, .3), (-.13, .22)], .012, 'rust', '7a7470', .003)
def lamp(b, x, y, z): b.cyl((x, y, z), (x, y + .2, z), .06, .06, 10, LAMP, 'ffb45a'); b.cyl((x, y + .2, z), (x, y + .27, z), .08, .02, 10, 'rust', '4a4846')
def shed(b, x, z, ry, col='8a6e50', layer='planks'):
    with b.at(x, 0, z, ry):
        for s in (1, -1): [beam(b, (s * 1.1, .15 + i * .3, -.8), (s * 1.1, .15 + i * .3, .8), .05, .29, Q.choice([WOOD, '94785a', col]), layer, seed=i, seg=1) for i in range(7)]
        [beam(b, (-1.1, .15 + i * .3, -.8), (1.1, .15 + i * .3, -.8), .05, .29, Q.choice([WOOD, '94785a', col]), layer, seed=i + 9, seg=1) for i in range(7)]; [pole(b, (s * 1.1, 0, .8), (s * 1.1, 2.35, .8), .07, .06, s + 9, 8, 2) for s in (1, -1)]; roof_(b, -1.3, 1.3, 1.1, -1.05, 2.4, 2.05, 5, seed=4)
        block(b, (-.95, 0, -.7), (.2, .85, -.2), 'planks', '9a7a52', .01); block(b, (.35, 0, -.65), (.95, .55, -.1), 'planks', 'a8895c', .01); [turn(b, [(0, 0), (.13, 0), (.15, .25), (.13, .28), (0, .28)], (-.7 + i * .35, .85, -.45), (0, 1, 0), 'rust', c, 12) for i, c in enumerate(('6a4a3a', '4a5a5a', '7a6a4a'))]
def ore1():
    b = B(); hill(b); mouth(b); heap(b, -2.1, .9, 16); tools_(b, 1.55, -.5); lamp(b, .8, 2.1, -.62); [beam(b, (-.45 + i * .3, .03, 0), (-.45 + i * .3, .03, 2.2), .26, .05, WOODD, seed=i, seg=1) for i in range(4)]
    with b.at(1.7, 0, 1.3, 40): forge_cart2(b)
    b.meta = dict(box=[6.6, 4.2, -2.2], light=[.8, 2.2, 0]); b.done('ore_1')
def ore2():
    b = B(); hill(b); mouth(b); heap(b, -2.6, 1.2, 26, 1.2); rails(b, -1.4, 3.2); cart(b, 0, .13, 1.6, 0, 'ore', 5); tools_(b, 1.55, -.5); lamp(b, .8, 2.1, -.62); lamp(b, -.8, 2.1, -.62); shed(b, 3.6, 1.0, -70)
    for sx in (1, -1): [beam(b, (sx * 1.6, 0, z), (sx * .4, 5.2, -1.9 + (z + 1.9) * .25), .16, .16, WOODD, seed=int(z * 3) + sx) for z in (-3.2, -.6)]; beam(b, (sx * 1.08, 2.3, -2.6), (sx * 1.08, 2.3, -1.2), .1, .12, WOODD, seed=6); beam(b, (sx * .72, 3.9, -2.25), (sx * .72, 3.9, -1.5), .1, .12, WOODD, seed=7)
    block(b, (-.6, 5.1, -2.25), (.6, 5.26, -1.55), 'planks', WOODD, .015); turn(b, [(.1, -.06), (.55, -.06), (.62, -.09), (.62, -.04), (.57, 0), (.62, .04), (.62, .09), (.55, .06), (.1, .06)], (0, 5.65, -1.9), (1, 0, 0), 'rust', '6d5f56', 22); [beam(b, (s * .16, 5.2, -1.9), (s * .16, 5.8, -1.9), .07, .16, WOODD, seed=3, seg=1) for s in (1, -1)]; tube(b, [(0, 6.25, -1.8), (0, 5.0, -1.29), (0, 2.6, -1.25)], [.018] * 3, 5, 'rust', '4a4846', 0, 1)
    b.meta = dict(box=[6.6, 4.2, -2.2], light=[.8, 2.2, 0]); b.done('ore_2')
def ore3():
    b = B(); hill(b); mouth(b, 1); heap(b, -3.4, 1.6, 34, 1.3); rails(b, -1.4, 3.6); cart(b, 0, .13, 1.0, 0, 'ore', 5); cart(b, 0, .13, 2.75, 0, 'ore', 6); lamp(b, .8, 2.2, -.62); lamp(b, -.8, 2.2, -.62)
    P = lambda s, y: (s * (1.75 - y * .2), y, 0)                       # стальной копёр
    for z0, z1 in ((-3.4, -2.3), (-.4, -1.5)):
        for s in (1, -1): beam(b, (s * 1.75, 0, z0), (s * .55, 6.6, z1), .16, .16, '8a4a3a', 'rust', seg=1, warp=0)
        for y0, y1 in ((.2, 2.2), (2.2, 4.2), (4.2, 6.2)): k0, k1 = y0 / 6.6, y1 / 6.6; f = lambda s, k: (s * (1.75 - 1.2 * k), k * 6.6, z0 + (z1 - z0) * k); (beam(b, f(1, k0), f(-1, k1), .07, .07, '7a5548', 'rust', seg=1, warp=0), beam(b, f(-1, k0), f(1, k1), .07, .07, '7a5548', 'rust', seg=1, warp=0)) if y0 > 2.5 or z0 < -2 else 0; beam(b, f(-1, k1), f(1, k1), .09, .09, '7a5548', 'rust', seg=1, warp=0)
    for s in (1, -1):
        for y in (2.2, 4.2, 6.2): k = y / 6.6; beam(b, (s * (1.75 - 1.2 * k), y, -3.4 + 1.1 * k), (s * (1.75 - 1.2 * k), y, -.4 - 1.1 * k), .09, .09, '7a5548', 'rust', seg=1, warp=0)
    block(b, (-.8, 6.55, -2.5), (.8, 6.7, -1.3), 'rust', '5a5450', .01); [turn(b, [(.1, -.06), (.68, -.05), (.76, -.09), (.76, -.04), (.7, 0), (.76, .04), (.76, .09), (.68, .05), (.1, .06)], (s * .3, 7.25, -1.9), (1, 0, 0), 'rust', '6d5f56', 26) for s in (1, -1)]; block(b, (-1.0, 7.95, -2.7), (1.0, 8.03, -1.1), 'corrug', '6a7a7a', .01); [beam(b, (s * .75, 6.6, z), (s * .75, 7.98, z), .08, .08, '5a5450', 'rust', seg=1, warp=0) for s in (1, -1) for z in (-2.4, -1.4)]
    tube(b, [(-3.2, .4, 1.0), (-1.6, 1.6, .2)], [.02, .02], 5, 'rust', '4a4846', 0, 1); block(b, (2.6, 0, .0), (4.6, 2.3, 2.2), 'corrug', '5c7480', .02); block(b, (2.45, 2.28, -.15), (4.75, 2.42, 2.35), 'corrug', '8a5a44', .02); block(b, (2.9, .0, 2.2), (3.7, 1.95, 2.24), 'rust', '3a4448', .01); b.box((3.9, 1.05, 2.2), (4.4, 1.6, 2.23), LAMP, 'ffd890', .005); tube(b, [(4.2, 2.3, .4), (4.2, 3.4, .4)], [.09, .09], 9, 'rust', '4a4644', 0, 1)
    # транспортёр из отвала в бункер
    for s in (1, -1): beam(b, (-3.3, .5, 1.6 + s * .3), (-5.2, 2.6, 1.6 + s * .3), .06, .14, 'c9a13a', 'paint', seg=1, warp=0)
    beam(b, (-3.3, .56, 1.6), (-5.2, 2.66, 1.6), .56, .03, '1e1e20', 'plain', seg=1, warp=0, up=(1, 1, 0)); [stone(b, .13, 500 + i, .8, at=(-3.5 - i * .38, .72 + i * .42, 1.6), col='e6e2dc', moss=0, sub=2) for i in range(5)]
    plate(b, [(-.35, 1.0), (.35, 1.0), (.85, 2.4), (-.85, 2.4)], 1.5, 'rust', '7c6a5c', .012, 1, x=-5.6) if 0 else None
    with b.at(-5.7, 0, 1.6, 90): plate(b, [(-.35, 1.1), (.35, 1.1), (.85, 2.3), (-.85, 2.3)], 1.5, 'rust', '7c6a5c', .012, 1); [beam(b, (sx * .55, 0, sz * .6), (sx * .55, 1.6, sz * .6), .1, .1, '5a5450', 'rust', seg=1, warp=0) for sx in (1, -1) for sz in (1, -1)]
    text(b, 'РУДНИК', -.62, 2.44, -.63, .22, 'paint', 'f0e8d8', .01); b.meta = dict(box=[6.6, 4.2, -2.2], light=[.8, 2.3, 0]); b.done('ore_3')
from forge import cart2 as forge_cart2
a = sys.argv[sys.argv.index('--') + 1:]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for f in (donkey, dcart, sled, load, sign, ore1, ore2, ore3): f(); print('OK', f.__name__)
print('tris', [(n, sum(len(f) - 2 for f in b.f)) for n, b in kit.OUT]); bake_and_save(a[0], 'fast' in a)
