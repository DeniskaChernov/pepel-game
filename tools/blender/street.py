# Девятый набор: мелочь городских улиц — клумбы, столбики, гидрант, светофор, столик кафе, велосипеды.
# blender -b -P tools/blender/street.py -- C:/zombi-game/game/3d/kit9
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, random
from kit import *
import buildings as BL
R = random.Random(91); sin, cos, pi = math.sin, math.cos, math.pi

def greens(b, x, y, z, r, seed, n=12, col=('7f9a55', '5f7d44', '93a865'), flowers=None):
    """Куст из карточек листвы, сверху цветы"""
    q = random.Random(seed)
    for _ in range(n):
        u = norm([q.gauss(0, 1), abs(q.gauss(.3, .6)), q.gauss(0, 1)]); c = u * np.array([r, r * .8, r]) * q.uniform(.3, .75) + (x, y + r * .3, z); s = r * q.uniform(.8, 1.2)
        f = norm(u + np.array([q.uniform(-.4, .4) for _ in range(3)])); a = norm(np.cross((0, 1, .01), f)); v = np.cross(f, a); BL.leaf(b, c - a * s / 2 - v * s / 2, a * s, v * s, 2, q.choice(col), np.tile(norm(u + (0, .5, 0)), (4, 1)))
    for _ in range(9 if flowers else 0):
        u = norm([q.gauss(0, 1), abs(q.gauss(.7, .4)), q.gauss(0, 1)]); p = np.array([x, y + r * .3, z]) + u * r * .85
        with b.at(*p): b.lathe([(0, -.02), (.035, 0), (.03, .02), (0, .03)], 'paint', q.choice(flowers), 6)
def planters():
    b = B(); b.box((-1.1, 0, -.42), (1.1, .1, .42), 'concrete', '8f8b82', .02); b.box((-1.05, .1, -.38), (1.05, .56, .38), 'concrete', 'c2bdb0', .035); b.box((-1.12, .52, -.45), (1.12, .62, .45), 'concrete', 'd0cbbe', .03, bottom=True); b.box((-1.0, .56, -.33), (1.0, .635, .33), 'gravel', '5a4632', .01)
    for i in range(4): greens(b, -.75 + i * .5, .6, R.uniform(-.06, .06), .34, i + 3, 11, flowers=[None, ['d8b04a', 'e4e0d0'], None, ['b8443c', 'd8909a']][i])
    b.done('planter')
    b = B(); b.lathe([(.36, 0), (.42, .06), (.5, .5), (.56, .54), (.56, .62), (.48, .62), (.46, .56), (0, .57)], 'concrete', 'bdb8ab', 18); b.cyl((0, .5, 0), (.05, 1.9, .03), .055, .035, 8, 'bark', '8a7a68', rings=3, bend=(.05, 0, .04)); greens(b, .05, 1.75, .03, .72, 41, 26, ('6f8f4a', '55743c', '84994f')); greens(b, 0, .56, 0, .34, 42, 7); b.done('tub')
def bollard():
    b = B(); b.lathe([(.13, 0), (.13, .05), (.085, .09), (.075, .72), (.095, .75), (.095, .8), (.075, .83), (.08, .9), (.045, .98), (0, .99)], 'paint', '33383b', 14); b.cyl((0, .58, 0), (0, .67, 0), .081, seg=14, layer='paint', col='d8d2c0'); b.done('bollard')
def hydrant():
    b = B(); c = 'b8382a'; b.lathe([(.2, 0), (.2, .05), (.13, .07), (.12, .5), (.16, .52), (.16, .57), (.13, .6), (.1, .7), (.04, .76), (.04, .82), (0, .83)], 'paint', c, 14)
    for d in ((1, 0), (-1, 0), (0, 1)): p = np.array([d[0], 0, d[1]]); b.cyl(p * .1 + (0, .4, 0), p * .21 + (0, .4, 0), .06, seg=10, layer='paint', col=c); b.cyl(p * .21 + (0, .4, 0), p * .25 + (0, .4, 0), .072, seg=8, layer='paint', col='c8b050')
    b.done('hydrant')
def signal():
    b = B(); b.lathe([(.16, 0), (.16, .1), (.075, .22), (.06, 3.9), (0, 3.95)], 'paint', '474d50', 12); b.cyl((0, 3.7, 0), (0, 3.95, 2.6), .045, .035, 8, 'paint', '474d50')
    for y, z in ((2.35, .0), (2.95, 2.5)):
        with b.at(.0 if z else .13, y, z):
            b.box((-.15, 0, -.13), (.15, .92, .13), 'paint', '23272a', .035, bottom=True)
            for i, (l, k) in enumerate((('2c4a38', .16), ('6a5a28', .46), ('7a2a22', .76))):
                b.cyl((0, k, .13), (0, k, .14), .09, seg=14, layer='plain', col=l); P = [(.105 * cos(a), k + .105 * sin(a)) for a in np.linspace(-.2, pi + .2, 9)]
                for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]): b.patch((x0, y0, .13), (x1 - x0, y1 - y0, 0), (0, 0, .13), 'paint', '1d2022', both=True)
    b.box((-.14, .9, .06), (.14, 1.3, .2), 'paint', 'b8a038', .03, bottom=True); b.done('signal')
def cafe():
    b = B(); b.lathe([(.26, 0), (.26, .04), (.04, .08), (.03, .72)], 'paint', '3a3e40', 14); b.cyl((0, .72, 0), (0, .755, 0), .42, seg=22, layer='planks', col='a07c54'); b.cyl((0, .7, 0), (0, 2.3, 0), .022, seg=7, layer='paint', col='c8c4b8')
    n = 8
    for i in range(n):
        a, c = 2 * pi * i / n, 2 * pi * (i + 1) / n; o = np.array([0, 2.42, 0]); p, q = np.array([1.25 * cos(a), 1.98, 1.25 * sin(a)]), np.array([1.25 * cos(c), 1.98, 1.25 * sin(c)]); N = norm(np.cross(q - o, p - o)); N = N if N[1] > 0 else -N; col = 'b8493a' if i % 2 else 'd8cfba'
        for sg in (1, -1): b.add([o, p, q], [N * sg] * 3, [(0, 0), (1, 0), (1, 1)], [(0, 2, 1) if sg > 0 else (0, 1, 2)], 'fabric', col)
        b.patch(p, q - p, (0, -.13, 0), 'fabric', col, both=True)
    for ang, fall in ((20, 0), (150, 0), (260, 1)):
        with b.at(.95 * sin(math.radians(ang)), .22 if fall else 0, .95 * cos(math.radians(ang)), ang + 180, 1, -90 if fall else 0):
            b.cyl((0, .43, 0), (0, .47, 0), .2, seg=14, layer='planks', col='9a7850')
            for x, z in ((-.15, -.13), (.15, -.13), (-.13, .15), (.13, .15)): b.cyl((x * 1.25, 0, z * 1.25), (x, .44, z), .013, seg=6, layer='paint', col='3a3e40')
            b.tube([(-.17, .44, -.13), (-.17, .82, -.21), (0, .88, -.24), (.17, .82, -.21), (.17, .44, -.13)], .013, 6, 'paint', '3a3e40')
    b.meta = dict(noground=1); b.done('cafe')
def bikes():
    b = B()
    for x in (-.75, 0, .75): b.tube([(x, 0, -.35), (x, .6, -.35), (x, .75, -.2), (x, .75, .2), (x, .6, .35), (x, 0, .35)], .025, 7, 'paint', '8f9698')
    def ring(z, tilt=0):
        P = [(0, .34 + .32 * cos(a), z + .32 * sin(a)) for a in np.linspace(0, 2 * pi, 19)]; b.tube(P, .02, 5, 'plain', '1e1f20')
        for i in range(9): a = i * pi / 4.5; b.cyl((0, .34, z), (0, .34 + .31 * cos(a), z + .31 * sin(a)), .004, seg=3, layer='paint', col='a8acac', caps=False)
    for x, c, r in ((-.6, '3f6a8a', 9), (.16, 'a8442e', -7)):
        with b.at(x, 0, .1, 0, 1, 0, r):
            ring(-.52); ring(.52); T = lambda p, r_=.018: b.tube([(0, y, z) for y, z in p], r_, 6, 'paint', c); T([(.34, -.52), (.4, -.08), (.82, .38), (.84, -.2), (.4, -.08)]); T([(.34, -.52), (.84, -.2), (.92, -.22)], .014); T([(.34, .52), (.98, .36)])
            b.cyl((-.24, .99, .34), (.24, .99, .34), .014, seg=6, col='26282a'); b.box((-.06, .92, -.34), (.06, .96, -.12), 'plain', '2a2420', .02, bottom=True); b.cyl((-.03, .4, -.08), (.03, .4, -.08), .08, seg=12, layer='paint', col='6a6e70')
    b.done('bikes')
def boxes():
    b = B(); b.box((-.42, 0, -.22), (.42, .1, .22), 'concrete', '9a968c', .015); b.box((-.4, .1, -.2), (.4, 1.25, .2), 'paint', '6f7f78', .025); b.box((-.44, 1.25, -.24), (.44, 1.31, .24), 'paint', '5f6e68', .02, bottom=True); b.box((-.01, .16, .2), (.01, 1.2, .206), 'plain', '2c3230', .002)
    for i in range(5): b.box((-.32, .3 + i * .06, .2), (-.08, .33 + i * .06, .212), 'plain', '37403c', .003)
    b.box((.06, .7, .2), (.09, .82, .225), 'paint', 'b8bcb8', .006); b.box((-.28, .85, .2), (-.12, 1.02, .207), 'paint', 'd0a83a', .003); b.done('powerbox')
    b = B(); b.lathe([(.05, 0), (.05, .55)], 'paint', '3f4548', 8); b.lathe([(.17, .42), (.23, .46), (.27, 1.02), (.28, 1.04), (.24, 1.05), (.2, .6), (0, .58)], 'paint', '4d6a58', 16); b.cyl((0, .7, 0), (0, .9, 0), .2, seg=10, layer='fabric', col='3a3a3c')
    for i in range(6): a = i * 1.1; b.box((cos(a) * .1 - .05, .9, sin(a) * .1 - .05), (cos(a) * .1 + .06, 1.05 + .03 * (i % 3), sin(a) * .1 + .05), 'fabric', ['d8d0bc', '8a5a3a', 'b0b4b0'][i % 3], .02)
    b.done('bin')
if __name__ == '__main__': [f() for f in (planters, bollard, hydrant, signal, cafe, bikes, boxes)]; bake_and_save(sys.argv[sys.argv.index('--') + 1])
