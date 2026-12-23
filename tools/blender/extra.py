# Дополнительный набор: грибница, паровоз, сломанный путь, огнесмесь, стойка исследований.
# blender -b -P tools/blender/extra.py -- C:/zombi-game/game/3d/kit2
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import kit
from kit import *
R = __import__('random').Random(5)
def cap(b, x, y, z, r, col, tilt=0):
    with b.at(x, y, z, R.uniform(0, 360), 1, R.uniform(-tilt, tilt), R.uniform(-tilt, tilt)):
        b.lathe([(.02, -r * .12), (r * .55, -r * .2), (r * .97, -r * .1), (r, 0), (r * .86, r * .22), (r * .5, r * .42), (0, r * .5)], 'plain', col, 16)
        b.lathe([(r * .92, -r * .09), (r * .15, .01)], 'fabric', '8a7f74', 16)
def fungus(name, seed, big):
    R.seed(seed); b = B(); k = 1.5 if big else .7
    b.mesh(blob(k, seed, .55, .5, 2), lambda c, n, m: ('bark', '8f8a86') if n[1] < .75 else ('fabric', 'a39c96'), angle=180)
    for i in range(13 if big else 6):                      # корни-жгуты расходятся по земле
        a = i * 6.283 / (13 if big else 6) + R.uniform(-.2, .2); L = k * R.uniform(1.5, 2.7); w = R.uniform(-.5, .5)
        pts = [(math.cos(a + w * t) * (k * .5 + L * t), .16 * k * (1 - t) ** 1.5 + .05 * math.sin(t * 9 + i) * k, math.sin(a + w * t) * (k * .5 + L * t)) for t in np.linspace(0, 1, 9)]
        for p, q, t in zip(pts, pts[1:], np.linspace(1, .12, 8)): b.cyl(p, q, .13 * k * t, .13 * k * max(.08, t - .12), 7, 'bark', '7d7873', False)
    for i in range(9 if big else 5):                       # стебли со шляпками
        a = R.uniform(0, 6.28); d = R.uniform(0, .75) * k; h = R.uniform(.55, 1.9) * k * (1.25 - d / k); x, z = math.cos(a) * d, math.sin(a) * d; x2, z2 = x * 1.5, z * 1.5; y0 = .2 * k
        b.cyl((x, y0, z), (x2, y0 + h, z2), .1 * k * R.uniform(.6, 1.1), .05 * k, 9, 'fabric', 'b5aba0', False, 4, bend=(R.uniform(-.1, .1), 0, R.uniform(-.1, .1))); cap(b, x2, y0 + h, z2, k * R.uniform(.2, .46), R.choice(['6d5f66', '7a6a62', '594c55', '83736a']), 14)
    for i in range(16 if big else 6):                      # светящиеся споровые мешки
        a = R.uniform(0, 6.28); d = R.uniform(.45, 1.) * k; r = R.uniform(.05, .12) * k
        with b.at(math.cos(a) * d, .42 * k * (1.25 - d / k) + .06, math.sin(a) * d): b.lathe([(0, -r), (r * .8, -r * .6), (r, 0), (r * .7, r * .7), (0, r)], LAMP, 'a6c46a', 9)
    b.meta = dict(r=round(k * .95, 2)); b.done(name)
def loco():
    b = B(); K, D_, G = '2b2f31', '7a2f26', 'a08a5a'
    b.box((-1.2, .95, -4.6), (1.2, 1.25, 4.7), 'rust', '4a4644', .03, 2, bottom=True); b.cyl((0, 2.15, -1.2), (0, 2.15, 4.2), .92, seg=26, layer='paint', col=K, rings=5); b.cyl((0, 2.15, 4.2), (0, 2.15, 4.42), .92, .8, 26, 'paint', '3a3f42'); b.cyl((0, 2.15, 4.42), (0, 2.15, 4.47), .55, seg=20, layer='rust', col='8a8a86')
    for z in (-.6, 1.0, 2.6, 4.0): b.cyl((0, 2.15, z - .05), (0, 2.15, z + .05), .955, seg=26, layer='rust', col=G)
    b.lathe([(0, 0)]); 
    with b.at(0, 2.95, 3.3): b.lathe([(.26, 0), (.22, .2), (.2, .75), (.34, 1.05), (.36, 1.15), (.27, 1.15), (.18, .7)], 'rust', '5a5450', 18)
    for z, r in ((1.7, .34), (.3, .3)):
        with b.at(0, 2.95, z): b.lathe([(r, 0), (r, .3), (r * .7, .5), (0, .58)], 'paint', K, 18)
    b.box((-1.35, 1.25, -4.4), (1.35, 3.55, -1.3), 'paint', D_, .05, .9, bottom=True); b.box((-1.55, 3.55, -4.7), (1.55, 3.72, -1.0), 'paint', K, .06, bottom=True)
    for sg in (1, -1): b.box((sg * 1.35 - .02, 2.25, -3.7), (sg * 1.35 + .02, 3.2, -2.1), 'plain', '15181a', .01, bottom=True); b.box((sg * 1.36 - .03, 2.15, -3.8), (sg * 1.36 + .03, 2.25, -2.0), 'rust', G, .01, bottom=True); b.box((sg * 1.0 - .28, 1.25, -1.2), (sg * 1.0 + .28, 1.42, 4.3), 'rust', '6a6660', .02, 1.5, bottom=True)
    for z in (-3.4, -1.2, .3, 1.8):
        for sg in (1, -1):
            b.cyl((sg * .74, .62, z), (sg * .88, .62, z), .6, seg=24, layer='paint', col=D_); b.cyl((sg * .88, .62, z), (sg * .93, .62, z), .14, seg=12, layer='rust', col='a0a09a')
            for q in range(8): a = q * .785; b.cyl((sg * .9, .62 + math.sin(a) * .14, z + math.cos(a) * .14), (sg * .9, .62 + math.sin(a) * .52, z + math.cos(a) * .52), .03, seg=5, layer='rust', col='5a5450')
    for z in (3.3, 4.1): [b.cyl((sg * .74, .4, z), (sg * .86, .4, z), .38, seg=18, layer='paint', col=D_) for sg in (1, -1)]
    for sg in (1, -1): b.box((sg * .96 - .03, .56, -1.3), (sg * .96 + .03, .68, 2.0), 'rust', 'b0aca0', .01, bottom=True); b.cyl((sg * 1.02, .8, 2.5), (sg * 1.02, .8, 3.5), .3, seg=16, layer='paint', col=K)
    for i in range(9): b.cyl((-1.1 + i * .275, .75, 4.7), ((-1.1 + i * .275) * .75, .18, 5.45), .04, seg=6, layer='rust', col='8a3a2c')
    b.box((-1.2, .7, 4.6), (1.2, .95, 4.8), 'paint', D_, .03, bottom=True); b.cyl((0, 3.15, 4.05), (0, 3.15, 4.35), .24, seg=16, layer='rust', col='8a8a86'); b.cyl((0, 3.15, 4.35), (0, 3.15, 4.37), .2, seg=16, layer=LAMP, col='ffe6b0')
    with b.at(0, 2.15, 4.48):
        for q in range(5):                                 # пятиконечная звезда на дымовой коробке
            a = math.pi / 2 + q * 1.2566; p = lambda t, r: (math.cos(t) * r, math.sin(t) * r, .03); b.add([(0, 0, .07), p(a - .628, .17), p(a, .42), p(a + .628, .17)], [(0, 0, 1)] * 4, [(0, 0)] * 4, [(0, 1, 2), (0, 2, 3)], 'paint', 'b8352a')
    b.box((-1.3, 1.0, -7.7), (1.3, 2.7, -4.95), 'paint', K, .05, .9, bottom=True); b.mesh(blob(1.1, 9, .4, .4, 2), lambda c, n, m: ('plain', '1b1b1c'), angle=40) if 0 else None
    for i in range(30): x, z = R.uniform(-1.0, 1.0), R.uniform(-7.4, -5.2); r = R.uniform(.12, .24); b.box((x - r, 2.6, z - r), (x + r, 2.72 + r, z + r), 'concrete', '2a2a2b', .06, bottom=True)
    for z in (-7.0, -5.7): [b.cyl((sg * .74, .45, z), (sg * .86, .45, z), .43, seg=18, layer='paint', col=D_) for sg in (1, -1)]
    b.box((-.9, .5, -7.3), (.9, 1.0, -5.3), 'rust', '4a4644', .03, bottom=True); b.meta = dict(box=[2.9, 12.6], light=[0, 3, 8]); b.done('loco')
def wagon():   # заменяет вагон основного набора: у того крыша вывернута
    b = B(); b.box((-1.45, 1.1, -6.2), (1.45, 1.4, 6.2), 'rust', '5a5450', .03, 2, bottom=True); b.box((-1.45, 1.4, -6.2), (1.45, 3.9, 6.2), 'planks', '8a4a3a', .04, .9, bottom=True); b.lathe([(0, 0)]); [b.patch((sg * 1.5, 3.85, -6.25 * sg), (-1.5 * sg, .45, 0), (0, 0, 12.5 * sg), 'corrug', '8a8a88', 1.2) for sg in (1, -1)]; [b.box((sg * 1.45, 1.5, -1.2), (sg * 1.52, 3.7, 1.2), 'corrug', '9a5a48', .02, bottom=True) for sg in (1, -1)]
    for z in (-4.6, -3.2, 3.2, 4.6): [b.cyl((x - .06, .46, z), (x + .06, .46, z), .44, seg=18, layer='rust', col='7a7a78') for x in (-.76, .76)]; b.box((-.85, .4, z - .2), (.85, 1.1, z + .2), 'rust', '4a4644', .03, bottom=True)
    b.meta = dict(box=[2.9, 12.4], loot='store'); b.done('wagon')
def broken():
    R.seed(4); b = B()
    for z in np.arange(-5.8, 6, .65):
        if R.random() < .45: continue
        with b.at(R.uniform(-.25, .25), R.uniform(-.02, .06), z, R.uniform(-22, 22), 1, 0, R.uniform(-5, 5)): b.box((-1.43, -.02, 0), (1.43, .1, .24), 'planks', '54483c', .02, 2)
    b.tube([(-.76, .17, -6), (-.8, .17, -3.4), (-1.1, .3, -1.9), (-1.6, .75, -.7)], .05, 6, 'rust', 'b08a78'); b.tube([(.76, .17, 6), (.74, .17, 3), (.9, .22, 1.2), (1.3, .16, .2)], .05, 6, 'rust', 'b08a78'); b.tube([(-.76, .17, 6), (-.76, .17, 4)], .05, 6, 'rust', 'b08a78')
    b.done('rail_broken')
def small():
    b = B(); b.lathe([(0, -.09), (.034, -.088), (.036, -.07), (.036, .04), (.03, .075), (.013, .105), (.013, .16), (0, .162)], 'plain', '4a6a3a', 14); b.cyl((0, .15, 0), (.01, .2, .005), .014, .022, 7, 'fabric', 'd8ccb0'); b.box((-.037, -.045, -.037), (.037, .02, .037), 'fabric', 'c8b890', .03); b.meta = dict(noground=1); b.done('w_flask')
    b = B(); b.lathe([(0, .02), (.1, .0), (.115, .08), (.1, .17), (.05, .2), (0, .2)], 'fabric', '5b6048', 16); b.cyl((0, .1, .09), (0, .08, .19), .045, .05, 14, 'rust', '6a6c6a')
    for sg in (1, -1): b.cyl((sg * .05, .14, .085), (sg * .055, .145, .115), .032, seg=14, layer='plain', col='15191b')
    b.meta = dict(noground=1); b.done('w_mask')
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
fungus('myc', 3, True); fungus('myc_s', 8, False); loco(); wagon(); broken(); small()
import town; town.town()
a = sys.argv[sys.argv.index('--') + 1:]; 
if 'nobake' in a: sys.exit(print('tris', sum(len(f) - 2 for _, b in kit.OUT for f in b.f), sorted(((sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT), reverse=True)[:24]))
bake_and_save(a[0], 'fast' in a)
