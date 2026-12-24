# Двенадцатый набор: досуг и хитрая стройка. Баня, ворота, мяч, сцена, тараканий ипподром, мишень, танцпол, качели, батут, фанерный дом, кран.
# blender -b -P tools/blender/fun.py -- C:/zombi-game/game/3d/kit12 [fast]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, random
from kit import *
import kit
from buildings import text
from yard import loop, sheet
R = random.Random(77); sin, cos, pi = math.sin, math.cos, math.pi
def banya():
    b = B(); W, D, H = 1.9, 1.6, 2.15                                         # сруб из брёвен
    b.box((-W - .15, 0, -D - .15), (W + .15, .16, D + .15), 'concrete', '7a766c', .03)
    for i in range(10):
        y = .27 + i * .21; c = ['9a6f42', '8a6238', 'a57a4a'][i % 3]
        for s in (1, -1): b.cyl((-W - .22, y, s * D), (W + .22, y, s * D), .112, seg=10, layer='bark', col=c) if s < 0 else [b.cyl((x0, y, D), (x1, y, D), .112, seg=10, layer='bark', col=c) for x0, x1 in (((-W - .22, .35), (1.2, W + .22)) if y < 2.0 else ((-W - .22, W + .22),))]
        for s in (1, -1): b.cyl((s * W, y + .1, -D - .22), (s * W, y + .1, D + .22), .112, seg=10, layer='bark', col=c)
    b.box((.4, .16, D - .05), (1.15, 1.98, D + .03), 'planks', '6a4526', .02); b.box((.33, .16, D - .08), (.4, 2.05, D + .12), 'planks', 'c8a060', .01); b.box((1.15, .16, D - .08), (1.22, 2.05, D + .12), 'planks', 'c8a060', .01); b.cyl((.5, 1.05, D + .02), (.5, 1.05, D + .09), .03, seg=8, layer='rust', col='3a3a3a')
    b.box((-1.05, 1.1, D + .08), (-.45, 1.6, D + .13), 'planks', 'd8b070', .015); b.box((-1.0, 1.15, D + .11), (-.5, 1.55, D + .14), LAMP, 'ffb050', .005); b.box((-.765, 1.12, D + .13), (-.735, 1.58, D + .155), 'planks', 'd8b070', .004)
    for s in (1, -1): b.patch((-W - .45, 2.2, s * (D + .45)), (2 * W + .9, 0, 0), (0, 1.15, -s * (D + .45)), 'corrug', '6a7a58', both=True)
    for s in (1, -1): b.add([(s * W, 2.3, -D), (s * W, 2.3, D), (s * W, 3.28, 0)], [(s, 0, 0)] * 3, [(0, 0), (3.2, 0), (1.6, 1)], [(0, 1, 2) if s < 0 else (2, 1, 0)], 'planks', '8a6238')
    b.cyl((-1.1, 2.4, -.5), (-1.1, 4.0, -.5), .15, seg=14, layer='rust', col='5a5a58'); b.cyl((-1.1, 4.02, -.5), (-1.1, 4.14, -.5), .26, .05, 14, 'rust', '4a4a48')
    b.box((1.45, .16, D + .15), (2.0, .55, D + .55), 'planks', 'a07446', .02)
    with b.at(-1.6, .0, D + .5): b.lathe([(.36, 0), (.42, .4), (.38, .85), (.34, .85), (.36, .4), (0, .7)], 'planks', '9a7248', 18); [b.lathe([(r, y), (r + .012, y + .02), (r, y + .06)], 'rust', '4a4a48', 18) for r, y in ((.385, .12), (.415, .4), (.395, .7))]; b.cyl((0, .74, 0), (0, .75, 0), .34, seg=18, layer=GLASS, col='4a7a88')
    for x in (1.55, 1.85):                                                    # веники
        b.cyl((x, 1.9, D + .14), (x, 1.65, D + .16), .018, seg=6, layer='planks', col='9a7a50')
        for i in range(16): a = R.uniform(-.5, .5); l = R.uniform(.25, .45); b.patch((x, 1.66, D + .15), (sin(a) * l, -cos(a) * l, R.uniform(.0, .12)), (.05, .01, .02), 'fabric', ['5f7a3a', '6f8a44', '4f6a30'][i % 3], both=True)
    text(b, 'БАНЯ', -.35, 2.02, D + .16, .24, 'paint', 'e8dcc0', .02); b.meta = dict(box=[4.0, 3.5], smoke=[-1.1, 4.2, -.5], light=[-.75, 1.4, 2.2]); b.done('banya')
def goal():
    b = B(); W, H = 2.2, 2.1; w = 'e8e8e2'
    [b.cyl((s * W, 0, 0), (s * W, H, 0), .055, seg=10, layer='paint', col=w) for s in (1, -1)]; b.cyl((-W - .05, H, 0), (W + .05, H, 0), .055, seg=10, layer='paint', col=w)
    for s in (1, -1): b.tube([(s * W, H, 0), (s * W, H - .15, -.7), (s * W, 0, -1.2)], .028, 7, 'rust', '9a9a96'); b.cyl((s * W, .03, 0), (s * W, .03, -1.2), .025, seg=6, layer='rust', col='9a9a96')
    b.cyl((-W, .03, -1.2), (W, .03, -1.2), .025, seg=6, layer='rust', col='9a9a96'); P = [(H, 0), (H - .15, -.7), (0, -1.2)]; back = lambda x, v: (x, *(np.interp(v, [0, .3, 1], [p[0] for p in P]), np.interp(v, [0, .3, 1], [p[1] for p in P])))
    for x in np.linspace(-W, W, 19): b.tube([back(x, v) for v in (0, .3, 1)], .006, 3, 'plain', 'd8d8d4')
    for v in np.linspace(.08, .95, 11): b.tube([back(-W, v), back(W, v)], .006, 3, 'plain', 'd8d8d4')
    for s in (1, -1): [b.tube([(s * W, y, 0), (s * W, y, -1.2 + y * .4)], .005, 3, 'plain', 'd8d8d4') for y in np.linspace(.3, 1.8, 6)]
    b.box((-W, 0, -.04), (W, .012, .05), 'paint', 'f0f0ea', .002, bottom=True); b.meta = dict(flat=1, box=[4.5, 1.3]); b.done('goal')
    b = B(); o = blob(.16, 3, .97, .0, 2); b.M[:3, 3] = (0, .16, 0); b.mesh(o, lambda c, n, m: ('plain', 'f0ece2'), angle=80); bpy.data.objects.remove(o); b.M = np.eye(4); g = (1 + 5 ** .5) / 2
    for v in [(0, s1, s2 * g) for s1 in (1, -1) for s2 in (1, -1)] + [(s1, s2 * g, 0) for s1 in (1, -1) for s2 in (1, -1)] + [(s2 * g, 0, s1) for s1 in (1, -1) for s2 in (1, -1)]: n = norm(v); p = np.array([0, .16, 0]) + n * .147; b.cyl(p, p + n * .016, .052, .048, 5, 'plain', '22242a')
    b.meta = dict(noground=1); b.done('ball')
def stage():
    b = B(); b.box((-2.6, 0, -1.7), (2.6, .5, 1.7), 'planks', '4a3a2c', .02, .8, bottom=True)
    for i in range(17): x = -2.6 + i * .306; b.box((x + .008, .5, -1.74), (x + .298, .56, 1.74), 'planks', ['a87a48', '9a6e40', 'b48450'][i % 3], .006, bottom=True)
    [b.box((-.6, i * .19, 1.7 + (1 - i) * .28), (.6, .19 + i * .19, 1.98 + (1 - i) * .28), 'planks', '7a5a3a', .01) for i in range(2)]
    [b.cyl((s * 2.4, .5, z), (s * 2.4, 3.5, z), .05, seg=8, layer='rust', col='5a6064') for s in (1, -1) for z in (-1.55, 1.5)]; [b.cyl((-2.4, 3.5, z), (2.4, 3.5, z), .04, seg=8, layer='rust', col='5a6064') for z in (-1.55, 1.5)]
    b.patch((-2.7, 3.75, -1.75), (5.4, 0, 0), (0, -.25, 3.6), 'fabric', '9a2f2c', both=True); sheet(b, -2.35, 2.35, 3.45, 2.8, -1.5, '7a2430', wave=.09, n=26, m=4)
    text(b, 'ПОЙ ИЛИ УМРИ', 0, 2.75, -1.36, .36, LAMP, 'ffd070', .02)
    for s in (1, -1):
        b.box((s * 2.0 - .3, .56, .7), (s * 2.0 + .3, 1.65, 1.2), 'plain', '1e2024', .03); [b.cyl((s * 2.0, y, 1.2), (s * 2.0, y, 1.22), r, seg=18, layer='plain', col='3a3c42') for y, r in ((.86, .22), (1.35, .15))]; [b.cyl((s * 2.0, y, 1.22), (s * 2.0, y, 1.23), r * .35, seg=12, layer='rust', col='8a8a86') for y, r in ((.86, .22), (1.35, .15))]
    b.cyl((0, .56, .9), (0, .6, .9), .19, seg=16, layer='plain', col='26282c'); b.cyl((0, .6, .9), (0, 1.95, .9), .015, seg=7, layer='rust', col='9a9a98'); b.cyl((0, 1.95, .9), (0, 2.03, 1.02), .022, .028, 9, 'plain', '2a2a2c'); b.cyl((0, 2.03, 1.02), (0, 2.08, 1.095), .042, .034, 10, 'rust', 'b8b8b4')
    for i in range(9): x = -2.2 + i * .55; b.cyl((x, 3.45, 1.5), (x, 3.3, 1.54), .06, .075, 9, 'plain', '2a2c30'); b.cyl((x, 3.29, 1.54), (x, 3.27, 1.545), .065, seg=10, layer=LAMP, col=['ff6a50', 'ffd060', '60d0ff', '80ff90'][i % 4])
    b.meta = dict(box=[5.2, 3.5], light=[0, 3.0, 1.4]); b.done('stage')
def roach():
    b = B(); [b.cyl((x, 0, z), (x, .74, z), .05, seg=8, layer='planks', col='6a4a2c') for x in (-1.15, 1.15) for z in (-.42, .42)]; b.box((-1.3, .74, -.55), (1.3, .8, .55), 'planks', '2f6a48', .015, bottom=True)
    for i in range(5): z = -.5 + i * .25; b.box((-1.28, .8, z - .012), (1.28, .9, z + .012), 'planks', 'd8c088', .004)
    b.box((1.02, .802, -.49), (1.08, .806, .49), 'paint', 'f0f0ea', .001); [b.box((1.02 + (i % 2) * .03, .806, -.49 + i * .049), (1.05 + (i % 2) * .03, .809, -.441 + i * .049), 'plain', '1a1a1a', .0005) for i in range(20)]
    for i, (x, c) in enumerate(((-.6, '5a2f1a'), (.2, '6a3a1e'), (-.1, '4a2414'), (.55, '7a4422'))):
        with b.at(x, .815, -.375 + i * .25, 90, 1.5):
            b.box((-.022, 0, -.05), (.022, .022, .045), 'paint', c, .011); b.box((-.015, .002, .045), (.015, .018, .066), 'paint', '2a140a', .007)
            [b.tube([(s * .02, .012, z), (s * .05, .016, z + d), (s * .065, 0, z + d * 1.7)], .0025, 3, 'plain', '3a1c0e') for s in (1, -1) for z, d in ((-.03, -.02), (0, 0), (.028, .02))]; [b.tube([(s * .008, .014, .062), (s * .03, .03, .11), (s * .045, .02, .15)], .0015, 3, 'plain', '3a1c0e') for s in (1, -1)]; b.box((-.009, .0215, -.02), (.009, .024, .0), 'plain', ['e0483a', '4a90d0', 'e8c840', '70b050'][i], .001)
    [b.cyl((s * 1.2, .8, -.5), (s * 1.2, 1.95, -.5), .02, seg=6, layer='planks', col='8a6a40') for s in (1, -1)]; b.box((-1.3, 1.55, -.53), (1.3, 1.98, -.49), 'planks', 'b8402f', .012); text(b, 'ИППОДРОМ', 0, 1.65, -.485, .26, 'paint', 'f0dca0', .01)
    b.box((1.5, 0, -.3), (1.95, .5, .3), 'planks', '8a6a42', .02); b.meta = dict(box=[2.7, 1.2]); b.done('roach')
def axes():
    b = B(); [b.cyl((s * .75, 0, -.35), (s * .55, 2.1, 0), .05, seg=8, layer='bark', col='7a5c38') for s in (1, -1)]; b.cyl((-.62, 1.95, 0), (.62, 1.95, 0), .05, seg=8, layer='bark', col='7a5c38'); [b.cyl((s * .6, 0, .3), (s * .56, 1.4, .02), .04, seg=8, layer='bark', col='7a5c38') for s in (1, -1)]
    b.cyl((0, 1.3, -.04), (0, 1.3, .16), .66, seg=30, layer='bark', col='8a6438'); [b.cyl((0, 1.3, .16 + i * .002), (0, 1.3, .163 + i * .002), r, seg=30, layer='paint', col=c) for i, (r, c) in enumerate(((.6, 'd8b888'), (.46, 'c03a30'), (.33, 'e8dcc0'), (.2, 'c03a30'), (.09, 'f0d050')))]
    for x, y, a in ((.32, 1.62, 20), (-.2, 1.05, -35)):
        with b.at(x, y, .2, 0, 1, 25, a): b.box((-.02, -.09, -.06), (.02, .09, .12), 'rust', 'a8aeb0', .006); b.cyl((0, 0, .06), (0, -.1, .6), .018, seg=7, layer='planks', col='b88a50')
    b.box((-.6, 0, 3.0), (.6, .02, 3.1), 'paint', 'e8e0d0', .003); b.meta = dict(box=[1.6, .7]); b.done('axes')
def disco():
    b = B(); N = 7; s = .72; W = N * s / 2; b.box((-W - .15, 0, -W - .15), (W + .15, .1, W + .15), 'rust', '3a3e44', .02); C = ['ff5070', '50c0ff', 'ffd040', '80f080', 'c070ff', 'ff9040']
    for i in range(N):
        for j in range(N): b.box((-W + i * s + .02, .1, -W + j * s + .02), (-W + (i + 1) * s - .02, .125, -W + (j + 1) * s - .02), LAMP, C[(i * 2 + j * 3 + i * j) % 6], .005, bottom=True)
    P = W + .05
    for x, z in ((-P, -P), (P, -P)): b.cyl((x, 0, z), (x, 3.6, z), .06, seg=9, layer='rust', col='6a7076')
    b.tube([(-P, 3.6, -P), (0, 4.1, -P * .4), (P, 3.6, -P)], .05, 8, 'rust', '6a7076'); b.cyl((0, 4.08, -P * .4), (0, 3.62, -P * .4), .012, seg=5, layer='rust', col='9a9a98')
    q = random.Random(3)
    for i in range(9):
        t0, t1 = pi * i / 9, pi * (i + 1) / 9
        for j in range(16):
            a0, a1 = 2 * pi * j / 16, 2 * pi * (j + .92) / 16; f = lambda t, a: np.array([sin(t) * cos(a) * .32, 3.3 + cos(t) * .32, sin(t) * sin(a) * .32 - P * .4]); p = f(t0, a0); b.patch(p, f(t0, a1) - p, f(t1 - .02, a0) - p, LAMP if q.random() < .25 else 'rust', q.choice(['e8eef4', 'c8d4e0', 'ffffff']), both=True)
    for x in (-P + .1, P - .1): b.box((x - .35, .1, -P - .7), (x + .35, 1.5, -P - .15), 'plain', '1c1e22', .03); [b.cyl((x, y, -P - .15), (x, y, -P - .13), r, seg=18, layer='plain', col='44464e') for y, r in ((.5, .27), (1.1, .18))]
    b.meta = dict(flat=1, box=[5.3, 5.3], light=[0, 2.6, 0]); b.done('disco')
def swings():
    b = B(); [b.tube([(s * 1.6, 0, z), (s * 1.6, 2.5, 0)], .045, 8, 'paint', '3a7a9a') for s in (1, -1) for z in (-.9, .9)]; b.cyl((-1.75, 2.5, 0), (1.75, 2.5, 0), .05, seg=9, layer='paint', col='d8a83a'); [b.cyl((s * 1.6, .9, -.58), (s * 1.6, .9, .58), .03, seg=7, layer='paint', col='3a7a9a') for s in (1, -1)]
    [b.box((-.85 - .06 + k * 1.7, 2.42, -.06), (-.85 + .06 + k * 1.7, 2.58, .06), 'rust', '5a5a58', .01) for k in (0, 1)]; b.meta = dict(flat=1, box=[3.5, 1.9]); b.done('swings')
    b = B(); [b.cyl((s * .24, 0, 0), (s * .24, -1.95, 0), .012, seg=5, layer='rust', col='8a8a86') for s in (1, -1)]; b.box((-.3, -2.0, -.14), (.3, -1.95, .14), 'planks', 'b8402f', .012, bottom=True); b.meta = dict(noground=1); b.done('swing_seat')
def tramp():
    b = B(); b.lathe([(.86, .3), (.92, .34), (.98, .3), (.92, .26), (.86, .3)], 'paint', '3a6ab0', 28); b.cyl((0, .31, 0), (0, .322, 0), .76, seg=28, layer='fabric', col='23262c'); [b.tube([(.74 * cos(a), .315, .74 * sin(a)), (.9 * cos(a), .3, .9 * sin(a))], .012, 5, 'rust', 'b8b8b4') for a in np.linspace(0, 2 * pi, 25)[:-1]]
    [b.tube([(.92 * cos(a), .3, .92 * sin(a)), (.95 * cos(a), .02, .95 * sin(a))], .035, 7, 'rust', '6a6e72') for a in np.linspace(0, 2 * pi, 7)[:-1]]
    [b.box((.86 * cos(a) - .05, .34, .86 * sin(a) - .05), (.86 * cos(a) + .05, .35, .86 * sin(a) + .05), 'paint', 'e8c03a', .002) for a in np.linspace(0, 2 * pi, 13)[:-1]]; b.patch((-.2, .324, .12), (.4, 0, 0), (0, 0, -.06), 'paint', 'e8c03a'); b.meta = dict(flat=1, r=.95); b.done('tramp')
def facade():
    b = B(); W = 3.0; b.box((-W, 0, -.04), (W, 2.9, .04), 'planks', 'c8b078', .01, .7); b.add([(-W - .3, 2.8, .05), (W + .3, 2.8, .05), (0, 4.5, .05)], [(0, 0, 1)] * 3, [(0, 0), (4, 0), (2, 1.6)], [(0, 1, 2)], 'planks', 'a8402f'); b.add([(-W - .3, 2.8, -.05), (W + .3, 2.8, -.05), (0, 4.5, -.05)], [(0, 0, -1)] * 3, [(0, 0), (4, 0), (2, 1.6)], [(2, 1, 0)], 'planks', '9a7a50')
    b.box((-.5, 0, .04), (.45, 2.05, .055), 'paint', '5a3a24', .002); b.cyl((.3, 1.0, .055), (.3, 1.0, .075), .045, seg=10, layer='paint', col='e8c03a')
    for x in (-1.85, 1.75): b.box((x - .6, 1.0, .04), (x + .6, 2.1, .052), 'paint', 'f0ead8', .002); b.box((x - .52, 1.08, .05), (x + .52, 2.02, .06), 'paint', '6ab0d8', .002); b.box((x - .03, 1.08, .06), (x + .03, 2.02, .066), 'paint', 'f0ead8', .001); b.box((x - .52, 1.52, .06), (x + .52, 1.58, .066), 'paint', 'f0ead8', .001)
    b.cyl((1.75, 1.62, .068), (1.75, 1.62, .07), .15, seg=14, layer='paint', col='e8b890'); [b.cyl((1.75 + s * .055, 1.66, .07), (1.75 + s * .055, 1.66, .073), .018, seg=8, layer='plain', col='1a1a1a') for s in (1, -1)]; b.tube([(1.68, 1.57, .072), (1.75, 1.54, .072), (1.82, 1.57, .072)], .008, 4, 'paint', 'c0302a')
    for i in range(9): x = -2.8 + i * .7 + (.2 if i > 3 else 0); b.cyl((x, 0, .1), (x, .32, .1), .01, seg=4, layer='paint', col='4a7a3a'); b.cyl((x, .33, .09), (x, .33, .11), .07, seg=8, layer='paint', col=['e85070', 'f0d050', 'e8e8f0'][i % 3])
    text(b, 'ТУТ ЖИВУТ ЛЮДИ', 0, 2.32, .06, .3, 'paint', 'c0302a', .008); [b.box((x - .05, 0, -1.0), (x + .05, .08, -.04), 'planks', '8a6a42', .01) for x in (-2.2, 0, 2.2)]; [b.tube([(x, .05, -.95), (x, 2.2, -.06)], .04, 6, 'planks', '8a6a42') for x in (-2.2, 0, 2.2)]
    b.meta = dict(box=[6.0, .4]); b.done('facade')
def crane():
    b = B(); Y = 'd8a02c'; b.box((-1.3, 0, -1.3), (1.3, .35, 1.3), 'concrete', '8a867c', .04); [b.box((x - .35, .35, -.9), (x + .35, .95, -.2), 'concrete', '9a968c', .03) for x in (-.75, .75)]; H = 9.0; h = .38
    def truss(p0, p1, n, h, up):
        p0, p1, up = map(np.array, (p0, p1, up)); d = p1 - p0; s = np.cross(norm(d), up)
        K = [up * a * h + s * c * h for a, c in ((1, 1), (1, -1), (-1, -1), (-1, 1))]; [b.cyl(p0 + k, p1 + k, .035, seg=6, layer='paint', col=Y) for k in K]
        for i in range(n):
            a, c = p0 + d * i / n, p0 + d * (i + 1) / n
            for j in range(4): k, m = K[j], K[(j + 1) % 4]; b.cyl(a + k, c + m, .018, seg=4, layer='paint', col=Y); b.cyl(a + k, a + m, .018, seg=4, layer='paint', col=Y)
    truss((0, .35, 0), (0, H, 0), 11, h, (0, 0, 1)); b.box((-.6, H, -.6), (.6, H + .25, .6), 'rust', '5a5e62', .03); b.box((.42, H - 1.2, .1), (1.3, H - .05, 1.0), 'paint', Y, .05, bottom=True); b.box((.5, H - .85, 1.0), (1.22, H - .2, 1.02), GLASS, '2a4450', .01); b.box((1.3, H - .85, .2), (1.32, H - .2, .9), GLASS, '2a4450', .01)
    truss((0, H + .55, .3), (0, H + .55, 7.2), 9, .26, (0, 1, 0)); truss((0, H + .55, -.3), (0, H + .55, -2.8), 3, .26, (0, 1, 0)); b.box((-.6, H - .25, -3.0), (.6, H + .7, -2.1), 'concrete', '8e8a80', .04)
    [b.cyl((0, H + .2, 0), (s * 0, H + 2.2, 0), .05, seg=6, layer='paint', col=Y) for s in (1,)]; b.cyl((0, H + 2.2, 0), (0, H + .8, 5.6), .018, seg=4, layer='rust', col='4a4a48'); b.cyl((0, H + 2.2, 0), (0, H + .8, -2.6), .018, seg=4, layer='rust', col='4a4a48')
    b.cyl((0, H + .3, 5.2), (0, 5.2, 5.2), .014, seg=4, layer='rust', col='3a3a3a'); b.box((-.12, 5.0, 5.1), (.12, 5.3, 5.3), 'paint', 'c0382c', .03); b.tube([(0, 5.0, 5.2), (.1, 4.85, 5.2), (0, 4.72, 5.2), (-.1, 4.82, 5.2)], .025, 6, 'rust', '4a4a48'); b.box((-.8, 4.2, 4.85), (.8, 4.4, 5.55), 'planks', 'b88a50', .02, bottom=True); [b.cyl((x, 4.4, 5.2), (0, 4.75, 5.2), .01, seg=4, layer='rust', col='3a3a3a') for x in (-.7, .7)]
    b.box((-.22, H + .2, .55), (.22, H + .45, .7), LAMP, 'fff0c0', .02); b.meta = dict(r=1.25, light=[0, 7.5, 2.5]); b.done('towercrane')

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for f in (banya, goal, stage, roach, axes, disco, swings, tramp, facade, crane): f(); print('OK', f.__name__, len(kit.OUT))
    print('tris', sorted(((sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT), reverse=True))
    bake_and_save(a[0], 'fast' in a)
