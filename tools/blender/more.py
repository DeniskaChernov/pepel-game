# Третий набор: укрепления, две машины, оружие, приметы мертвецов и жителей, мелкая мебель, три здания.
# blender -b -P tools/blender/more.py -- C:/zombi-game/game/3d/kit3
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, random
import kit
from kit import *
import buildings as BL
from buildings import Bld
from props import blade, grip, tire
import town as T
R = random.Random(21)
WOOD, OAK, DARK, STEEL, IRON = T.WOOD, T.OAK, T.DARK, T.STEEL, T.IRON

def coil(b, x0, x1, y, z, r=.2, n=None, t=.009):
    n = n or int((x1 - x0) / .16); P = [(x0 + (x1 - x0) * i / (n * 8), y + r * math.sin(i * .785), z + r * math.cos(i * .785)) for i in range(n * 8 + 1)]
    b.tube(P, t, 4, 'rust', 'b0b0ac')
    for p in P[::5]: b.box((p[0] - .025, p[1] - .004, p[2] - .012), (p[0] + .025, p[1] + .004, p[2] + .012), 'rust', 'd0d0cc', .001, bottom=True)
def bag(b, x, y, z, ry=0, col='a89a74', w=.3):
    with b.at(x, y, z, ry): b.box((-w, 0, -.16), (w, .17, .16), 'fabric', col, .075, .25, bottom=True); b.box((w - .03, .05, -.07), (w + .05, .12, .07), 'fabric', '8a7c5a', .025, bottom=True)

# ================= УКРЕПЛЕНИЯ (секция 3 м вдоль X) =================
def defence():
    b = B(); q = random.Random(3)
    for k in range(5):                                      # каменная стена: неровные блоки в шахматном порядке
        x = -1.5 - (.28 if k % 2 else 0)
        while x < 1.45:
            w = q.uniform(.45, .72); a, c = max(-1.5, x), min(1.5, x + w)
            if c - a > .1: d = .2 + q.uniform(-.025, .03); b.box((a + .008, k * .42, -d), (c - .008, k * .42 + .41, d), 'concrete', q.choice(['b8aa96', 'a89c8a', 'c4b8a4', '9c9284', 'b0a08c']), .05, .5, bottom=k > 0)
            x += w
    b.box((-1.5, .02, -.15), (1.5, 2.08, .15), 'concrete', '6a6258', .01); [b.box((x, 2.1, -.24), (x + .46, 2.42, .24), 'concrete', 'c0b4a0', .04, bottom=True) for x in (-1.48, -.74, 0, .74)]; b.box((-1.5, 2.06, -.27), (1.5, 2.14, .27), 'concrete', 'a89c8a', .03, bottom=True); b.meta = dict(box=[3, .5]); b.done('swall')
    b = B()                                                 # стальная стена с подпорками и колючей проволокой
    for i in range(3): b.box((-1.5 + i, .1, -.05), (-.505 + i, 2.55, .05), 'corrug', ['8a9498', '7a8488', '94a0a4'][i], .015, .6); b.box((-1.48 + i, 1.05, .05), (-.52 + i, 1.2, .08), 'paint', 'c2782a', .01, bottom=True)
    for x in (-1.45, -.5, .5, 1.45): b.box((x - .06, 0, -.1), (x + .06, 2.75, .1), 'rust', '6a6e70', .015); b.box((x - .16, 0, -.2), (x + .16, .12, .2), 'concrete', 'a09a8e', .03); b.cyl((x, 1.9, -.08), (x, .05, -.85), .035, seg=7, layer='rust', col='7a7672'); [b.cyl((x, y, .1), (x, y, .12), .022, seg=6, layer='rust', col='c0c0bc') for y in (.4, 1.1, 1.8, 2.4)]; b.cyl((x, 2.75, 0), (x, 3.05, .22), .018, seg=6, layer='rust', col='6a6e70')
    coil(b, -1.5, 1.5, 2.95, .1, .19); b.box((-1.5, .3, .05), (1.5, .38, .09), 'rust', '5a5e60', .01, bottom=True); b.box((-1.5, 2.2, .05), (1.5, 2.28, .09), 'rust', '5a5e60', .01, bottom=True); b.meta = dict(box=[3, .4]); b.done('mwall')
    b = B()                                                 # стальные ворота
    for sg in (1, -1):
        b.box((sg * 1.5 - .14, 0, -.16), (sg * 1.5 + .14, 3., .16), 'concrete', 'a8a294', .04); b.cyl((sg * 1.5, 3., 0), (sg * 1.5, 3.14, 0), .1, seg=12, layer='paint', col='2b3034'); b.cyl((sg * 1.5, 3.14, 0), (sg * 1.5, 3.26, 0), .08, .05, 12, LAMP, 'ffb040')
        with b.at(sg * 1.36, 0, 0, 0 if sg < 0 else 180): b.box((0, .12, -.04), (1.33, 2.5, .04), 'corrug', '6f7c74', .012, .6, bottom=True); [b.box((0, y, .04), (1.33, y + .1, .08), 'rust', '5a5e60', .01, bottom=True) for y in (.15, 1.25, 2.38)]; b.cyl((.05, .25, .07), (1.28, 2.38, .07), .03, seg=6, layer='rust', col='5a5e60'); b.box((1.12, 1.05, .05), (1.26, 1.4, .12), 'paint', 'c2782a', .02, bottom=True)
    b.meta = dict(gate=1); b.done('mgate')
    b = B()                                                 # спираль колючей проволоки на козлах
    for x in (-1.3, 0, 1.3): [b.cyl((x, 0, sg * .38), (x, 1.02, -sg * .16), .032, seg=6, layer='bark', col='a08a70') for sg in (1, -1)]
    b.cyl((-1.5, .68, 0), (1.5, .68, 0), .03, seg=6, layer='bark', col='a08a70'); coil(b, -1.5, 1.5, .34, 0, .3); coil(b, -1.5, 1.5, .84, 0, .24); b.meta = dict(box=[3, .7]); b.done('wire')
    b = B()                                                 # ежи и колья
    b.cyl((-1.25, .55, 0), (1.25, .55, 0), .085, .075, 9, 'bark', 'a08468')
    for i in range(9):
        x = -1.12 + i * .28; sg = 1 if i % 2 else -1; b.cyl((x, 0, -sg * .5), (x, 1.08, sg * .46), .05, .045, 8, 'bark', '9a7e60'); b.cyl((x, 1.08, sg * .46), (x, 1.3, sg * .655), .045, .004, 8, 'planks', 'e0c8a0')
    for x in (-.84, .28, .84): [b.cyl((x - .03 + k * .03, .47, 0), (x - .03 + k * .03, .63, 0), .1, seg=8, layer='fabric', col='b8a070') for k in range(3)]
    b.meta = dict(box=[2.5, 1.0]); b.done('spikes')
    b = B()                                                 # бруствер из мешков дугой
    for k in range(5):
        n = 6 if k % 2 else 5
        for i in range(n):
            a = (i - (n - 1) / 2) * .36; bag(b, math.sin(a) * 1.55, k * .155, math.cos(a) * 1.55 - 1.15, math.degrees(a) + R.uniform(-5, 5), R.choice(['a89a74', 'b0a27c', '9c8f6c', 'b8ab86']), .27)
    b.box((.55, .76, .02), (.8, .92, .22), 'paint', '5b6048', .015, bottom=True); b.meta = dict(box=[2.7, .7]); b.done('sandbags')
    b = B()                                                 # автоматическая турель
    for i in range(3): a = i * 2.094 + .5; b.cyl((0, .75, 0), (math.sin(a) * .62, .03, math.cos(a) * .62), .045, .035, 8, 'paint', IRON); b.cyl((math.sin(a) * .62, 0, math.cos(a) * .62), (math.sin(a) * .62, .05, math.cos(a) * .62), .1, seg=10, layer='rust', col='6a6e70')
    b.cyl((0, .7, 0), (0, .95, 0), .13, .1, 14, 'paint', DARK); b.box((-.24, .02, -.24), (.24, .3, .24), 'paint', '4f6a4a', .03); b.box((.02, .1, .24), (.18, .2, .25), LAMP, '80ffb0', .002, bottom=True); b.meta = dict(r=.55); b.done('turret')
    b = B(); b.box((-.2, -.02, -.3), (.2, .3, .26), 'paint', '5f7a58', .05, bottom=True); b.box((-.22, .06, -.1), (.22, .12, .1), 'paint', 'c2782a', .01, bottom=True)
    for x in (-.09, .09): b.cyl((x, .14, .24), (x, .14, .82), .032, seg=10, layer='paint', col=DARK); b.cyl((x, .14, .74), (x, .14, .86), .045, seg=10, layer='rust', col='5a5e60'); b.cyl((x, .14, .86), (x, .14, .863), .025, seg=8, col='050505')
    b.box((.2, -.04, -.2), (.42, .26, .12), 'paint', '5b6048', .03, bottom=True); [b.cyl((.12 + k * .035, .27 + .03 * math.sin(k), -.02), (.12 + k * .035, .27 + .03 * math.sin(k), .06), .012, seg=6, layer='paint', col='d0a048') for k in range(6)]
    b.cyl((0, .3, 0), (0, .38, 0), .05, seg=10, layer='paint', col=DARK); b.cyl((0, .38, .0), (0, .42, .0), .04, seg=10, layer=RED, col='ff4020'); b.cyl((-.13, .24, .26), (-.13, .24, .29), .045, seg=12, layer=LAMP, col='ff6040'); b.meta = dict(noground=1); b.done('turret_top')
    b = B(); b.cyl((0, 0, 0), (0, .3, 0), .16, .12, 12, 'concrete', 'a8a294'); b.cyl((0, .3, 0), (0, 3.9, 0), .06, .045, 10, 'paint', '3a4448'); b.tube([(0, 3.85, 0), (0, 4.15, .12), (0, 4.25, .45), (0, 4.2, .75)], .035, 8, 'paint', '3a4448')
    b.box((-.16, 4.1, .55), (.16, 4.19, 1.05), 'paint', '3a4448', .035, bottom=True); b.box((-.12, 4.08, .6), (.12, 4.1, 1.), LAMP, 'ffe2b0', .002, bottom=True)
    with b.at(0, 4.15, -.12, 0, 1, 35): b.box((-.42, 0, -.3), (.42, .04, .3), 'paint', '1a2c4a', .01, bottom=True); [b.box((x, .04, -.29), (x + .012, .043, .29), 'paint', 'a0b0c0', .001, bottom=True) for x in (-.21, 0, .21)]
    b.box((-.1, 1., .05), (.1, 1.35, .14), 'paint', '5a666c', .02, bottom=True); b.meta = dict(r=.18, light=[0, 3.7, .8]); b.done('lantern')
    b = B()                                                 # доска объявлений
    for x in (-.8, .8): b.cyl((x, 0, 0), (x, 2.05, 0), .06, .05, 8, 'bark', 'a88a70')
    b.box((-.85, .85, -.03), (.85, 1.8, .03), 'planks', OAK, .015, bottom=True); [b.patch((x, y, .035), (w, 0, 0), (0, w * 1.3, 0), 'fabric', c, 2) for x, y, w, c in ((-.7, 1.1, .3, 'e8e2d0'), (-.32, 1.25, .26, 'f0d890'), (.02, 1., .36, 'e8e2d0'), (.46, 1.2, .28, 'e0b0a0'), (-.6, .92, .16, 'c8d8d0'))]; b.box((-1., 1.95, -.22), (1., 2.02, .3), 'planks', '7a5a3c', .02, bottom=True); b.meta = dict(box=[1.8, .3]); b.done('board')
    b = B(); b.box((-1.7, -.35, -2.), (1.7, .045, 2.), 'gravel', 'b0a698', .02, 1.5); q = random.Random(8)      # полотно дороги: плиты и бордюр
    for i in range(3):
        for k in range(4): b.box((-1.45 + i * .98, .02, -1.98 + k), (-.51 + i * .98, .07 + q.uniform(-.006, .006), -1.02 + k), 'slabs', q.choice(['c8c0b4', 'bcb4a8', 'd0c8bc', 'b4aca0']), .015, .5)
    [b.box((x - .09, .0, -2.), (x + .09, .13, 2.), 'concrete', 'b8b0a4', .025) for x in (-1.6, 1.6)]; b.meta = dict(flat=1); b.done('road')
    b = B()                                                 # груз с парашютом
    b.box((-.6, .1, -.6), (.6, 1.1, .6), 'planks', 'b59a70', .03, bottom=True); [b.box((x - .05, .05, -.64), (x + .05, 1.14, .64), 'fabric', '4a5a3a', .015, bottom=True) for x in (-.35, .35)]; b.box((-.66, 0, -.66), (.66, .1, .66), 'planks', '7a6248', .01); b.box((-.2, .4, .6), (.2, .8, .615), 'paint', 'c8463a', .004, bottom=True); b.box((-.05, .45, .615), (.05, .75, .62), 'paint', 'f0ece0', .001, bottom=True); b.box((-.15, .55, .615), (.15, .65, .621), 'paint', 'f0ece0', .001, bottom=True)
    b.mesh(blob(1.5, 7, .22, .5, 2, 1.3, .9), lambda c, n, m: ('fabric', 'd8763a' if int((c[0] + 9) * 1.4) % 2 else 'e8e0cc') if c[1] > -.2 else None, angle=180) if 0 else None
    for i in range(10):
        a0, a1 = i * .628, (i + 1) * .628; r0 = 1.5 + .18 * math.sin(i * 2.3); r1 = 1.5 + .18 * math.sin((i + 1) * 2.3); c = 'd8763a' if i % 2 else 'e8e0cc'; o = (1.5, .32, -1.2); p0, p1 = np.array((o[0] + math.sin(a0) * r0, .03, o[2] + math.cos(a0) * r0)), np.array((o[0] + math.sin(a1) * r1, .03, o[2] + math.cos(a1) * r1)); m0, m1 = (p0 + o) / 2 + (0, .16, 0), (p1 + o) / 2 + (0, .16, 0)
        b.add([p0, p1, m1, m0], [(0, 1, 0)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2, 3)], 'fabric', c); b.add([m0, m1, o], [(0, 1, 0)] * 3, [(0, 0), (1, 0), (.5, 1)], [(0, 1, 2)], 'fabric', c); b.cyl(tuple(p0), (.4, 1.1, -.4), .006, seg=3, layer='plain', col='d8d0c0', caps=False)
    b.meta = dict(box=[1.3, 1.3]); b.done('airdrop')
    b = B()                                                 # телефонная будка
    b.box((-.45, 0, -.45), (.45, .1, .45), 'concrete', 'a8a294', .02); [b.box((x, .1, z), (x + .07, 2.3, z + .07), 'paint', 'b03a2c', .012) for x in (-.45, .38) for z in (-.45, .38)]; b.box((-.5, 2.3, -.5), (.5, 2.5, .5), 'paint', 'b03a2c', .04, bottom=True); b.box((-.4, 2.33, .5), (.4, 2.46, .51), LAMP, 'fff0d0', .002, bottom=True)
    for o, u in (((-.4, .1, -.42), (.8, 0, 0)), ((-.42, .1, .4), (0, 0, -.8)), ((.42, .1, -.4), (0, 0, .8))): b.patch(o, u, (0, 2.2, 0), GLASS, '5a7a80', 9, both=True)
    b.box((-.2, 1.15, -.4), (.2, 1.7, -.26), 'paint', '3a4448', .02, bottom=True); b.cyl((.03, 1.42, -.26), (.03, 1.42, -.245), .09, seg=16, layer='paint', col='c8ccc8'); b.box((-.17, 1.28, -.26), (-.11, 1.62, -.2), 'plain', '1a1c1e', .02, bottom=True); b.tube([(-.14, 1.28, -.22), (-.16, .95, -.18), (-.05, .9, -.2), (0, 1.15, -.25)], .01, 5, 'rust', 'b0b0b0'); b.meta = dict(box=[1., 1.]); b.done('booth')

# ================= МАШИНЫ =================
def cars():
    b = B(); P = lambda *p: b.tube(list(p), .038, 8, 'paint', 'd0782a')      # багги: рама из труб
    for sg in (1, -1):
        P((sg * .42, .5, 1.75), (sg * .55, .62, .9), (sg * .62, .75, -.2), (sg * .55, .8, -1.5)); P((sg * .42, .42, 1.75), (sg * .6, .38, .8), (sg * .62, .38, -.9), (sg * .5, .5, -1.6)); P((sg * .55, .62, .9), (sg * .56, 1.1, .65), (sg * .52, 1.72, .1), (sg * .52, 1.72, -.65), (sg * .55, .8, -1.45)); P((sg * .62, .75, -.2), (sg * .52, 1.72, -.65)); P((sg * .42, .42, 1.75), (sg * .42, .5, 1.75))
        for z in (1.35, -1.25): b.cyl((sg * .4, .42, z), (sg * .8, .38, z), .035, seg=8, layer='rust', col='6a6e70'); b.cyl((sg * .45, .85, z - .1), (sg * .72, .42, z), .05, .05, 10, 'paint', 'c8b030'); b.cyl((sg * .48, .78, z - .1), (sg * .68, .48, z), .065, seg=10, layer='rust', col='a0a4a4')
        with b.at(sg * .28, .42, -.2): b.box((-.21, 0, -.22), (.21, .14, .26), 'fabric', '2b2f31', .05, .2, bottom=True); b.box((-.21, .08, -.34), (.21, .78, -.2), 'fabric', '2b2f31', .06, .2, bottom=True); b.box((-.1, .8, -.32), (.1, .95, -.22), 'fabric', '2b2f31', .04, bottom=True)
        b.cyl((sg * .3, .72, 1.72), (sg * .3, .72, 1.82), .1, seg=16, layer='paint', col=DARK); b.cyl((sg * .3, .72, 1.82), (sg * .3, .72, 1.83), .085, seg=16, layer=LAMP, col='fff2d0'); b.cyl((sg * .2, 1.8, .08), (sg * .2, 1.8, .16), .08, seg=14, layer='paint', col=DARK); b.cyl((sg * .2, 1.8, .16), (sg * .2, 1.8, .165), .068, seg=14, layer=LAMP, col='fff2d0'); b.box((sg * .45 - .06, .78, -1.62), (sg * .45 + .06, .86, -1.58), RED, 'c0201a', .003, bottom=True)
    for z, y, w in ((.9, .62, .55), (.65, 1.1, .56), (.1, 1.72, .52), (-.65, 1.72, .52), (-1.5, .8, .55), (1.75, .5, .42), (1.75, .42, .42)): P((-w, y, z), (w, y, z))
    b.box((-.58, .34, -1.), (.58, .4, .95), 'rust', '7a7e80', .015, bottom=True); b.box((-.5, .5, .75), (.5, .66, 1.7), 'paint', 'd0782a', .06, .4, bottom=True); b.box((-.38, .4, -1.6), (.38, .92, -.95), 'rust', '8a8e90', .05, bottom=True); [b.cyl((x, .92, z), (x, 1.02, z), .05, seg=8, layer='rust', col='b0b4b4') for x in (-.2, .2) for z in (-1.4, -1.15)]; [b.tube([(sg * .3, .7, -1.55), (sg * .5, .75, -1.75), (sg * .5, 1.1, -1.85)], .045, 8, 'rust', '9a9ea0') for sg in (1, -1)]
    b.tube([(.28, .75, .72), (.28, .98, .38)], .02, 6, 'rust', '5a5e60'); T_ = [(.28 + .16 * math.cos(a), 1. + .14 * math.sin(a), .36 + .06 * math.sin(a)) for a in np.linspace(0, 6.283, 15)]; b.tube(T_, .018, 6, 'plain', '1a1c1e'); b.box((-.35, 1.76, -.6), (.35, 1.86, -.2), 'fabric', '6a6a48', .05, bottom=True)
    b.meta = dict(L=3.6, W=1.7, H=1.9, wz=[1.35, -1.25], wr=.4, wx=.8); b.done('car_buggy')
    b = B(); G, G2 = '5f6a4c', '4c563e'                                       # броневик: рубленый корпус со скосами
    V = [(sg * w, y, z) for sg in (1, -1) for w, y, z in ((.95, .55, 2.45), (1.02, 1.05, 2.6), (.98, 1.3, 1.3), (.78, 2.05, .75), (.78, 2.05, -2.2), (1.02, 1.25, -2.65), (.95, .55, -2.55), (1.08, 1.2, 0.0))]
    F = [(0, 1, 9, 8), (1, 2, 10, 9), (2, 3, 11, 10), (3, 4, 12, 11), (4, 5, 13, 12), (5, 6, 14, 13), (6, 0, 8, 14), (0, 1, 2, 7), (7, 2, 3), (7, 3, 4), (7, 4, 5), (0, 7, 5, 6), (8, 15, 10, 9), (15, 11, 10), (15, 12, 11), (15, 13, 12), (8, 14, 13, 15)]
    o = obj(V, F); m = o.modifiers.new('b', 'BEVEL'); m.width = .035; m.segments = 2; b.mesh(o, lambda c, n, m: ('paint', G if n[1] > -.3 else '2b2e2a'), angle=30)
    for sg in (1, -1):
        for z in (1.75, -1.6): b.box((sg * .82, .95, z - .62), (sg * 1.18, 1.08, z + .62), 'paint', G2, .03, bottom=True); [b.box((sg * .98, .78, z + q * .56 - .05), (sg * 1.16, 1.0, z + q * .56 + .05), 'paint', G2, .02, bottom=True) for q in (1, -1)]
        for z in (.35, -.6, -1.5): b.box((sg * .88, 1.5, z - .16), (sg * .99, 1.68, z + .16), 'paint', '2b3034', .02, bottom=True)
        b.box((sg * 1.02, .62, -.75), (sg * 1.1, 1.12, .85), 'paint', G, .02, bottom=True); b.cyl((sg * 1.1, 1., -.55), (sg * 1.14, 1., -.3), .02, seg=6, layer='rust', col='a0a4a4'); b.cyl((sg * .7, 1.08, 2.5), (sg * .7, 1.08, 2.62), .11, seg=16, layer='paint', col=DARK); b.cyl((sg * .7, 1.08, 2.62), (sg * .7, 1.08, 2.63), .09, seg=16, layer=LAMP, col='fff2d0'); b.box((sg * .8 - .08, 1.0, -2.68), (sg * .8 + .08, 1.12, -2.6), RED, 'c0201a', .004, bottom=True); b.tube([(sg * .85, 2.1, .5), (sg * .85, 2.2, .5), (sg * .85, 2.2, -2.), (sg * .85, 2.1, -2.)], .02, 6, 'rust', '5a5e60')
        b.box((sg * .42 - .3, 1.52, 1.02), (sg * .42 + .3, 1.75, 1.12), GLASS, '26323a', .01, bottom=True); b.box((sg * .42 - .34, 1.76, .98), (sg * .42 + .34, 1.82, 1.2), 'paint', G2, .015, bottom=True)
    b.box((-1.05, .5, 2.5), (1.05, .8, 2.85), 'rust', '6a6e70', .04, bottom=True); [b.cyl((x, .55, 2.83), (x, .66, 3.12), .05, .008, 7, 'rust', 'a0a4a4') for x in np.arange(-.9, .95, .3)]; b.box((-.35, 2.0, -1.1), (.35, 2.12, -.4), 'paint', G2, .03, bottom=True)
    with b.at(0, 2.1, -.2): b.cyl((0, -.05, 0), (0, .12, 0), .5, seg=22, layer='paint', col=G2); b.lathe([(.44, .12), (.4, .42), (.28, .5), (0, .5)], 'paint', G, 18, True); b.cyl((0, .28, .35), (0, .3, 1.35), .045, .035, 10, 'paint', DARK); b.cyl((0, .3, 1.25), (0, .3, 1.42), .055, seg=10, layer='rust', col='5a5e60')
    b.box((-.7, 1.3, -2.85), (-.1, 1.75, -2.55), 'paint', '7a2f26', .05, bottom=True); 
    with b.at(.42, 1.45, -2.72, 0, 1, 90): tire(b, .4, .22)
    b.add([(-.13, 1.62, .97), (.13, 1.62, .97), (0, 1.84, .88)], [(0, .5, 1)] * 3, [(0, 0)] * 3, [(0, 1, 2)], 'paint', 'e8a040'); b.meta = dict(L=5.6, W=2.3, H=2.7, wz=[1.75, -1.6], wr=.5, wx=.92); b.done('car_armor')

# ================= ОРУЖИЕ =================
def guns():
    W = lambda n, b, **k: (b.meta.update(noground=1, **k), b.done('w_' + n)); G = '26282b'
    b = B(); grip(b, -.24, .02, .017, 'fabric', '2a2a34'); [b.cyl((0, y, 0), (0, y + .018, 0), .0185, seg=8, layer='fabric', col='b8a070') for y in np.arange(-.22, 0, .045)]; b.cyl((0, .02, 0), (0, .035, 0), .042, seg=16, layer='rust', col='c8a050'); blade(b, .035, .78, .032, .007, .1, 'dfe4e8', .07); W('katana', b)
    b = B(); grip(b, -.25, .68, .02, 'planks', 'b08a58'); b.box((-.05, .6, -.13), (.05, .74, .13), 'rust', '8a9094', .02, bottom=True); [b.box((-.055, .595, sg * .13 - .02), (.055, .745, sg * .13 + .02), 'paint', 'c0c4c6', .012, bottom=True) for sg in (1, -1)]; b.cyl((0, -.25, 0), (0, -.1, 0), .025, seg=9, layer='fabric', col='2a2a2a'); W('sledge', b)
    b = B(); b.box((-.018, .02, -.12), (.018, .075, .2), 'paint', '34373b', .008, bottom=True); b.cyl((0, .05, .2), (0, .05, .3), .011, seg=9, layer='paint', col=G); b.cyl((0, .05, .27), (0, .05, .33), .018, seg=10, layer='paint', col=G)
    with b.at(0, .02, -.05, 0, 1, 14): b.box((-.015, -.11, -.022), (.015, .01, .024), 'plain', '2a2624', .007, bottom=True)
    b.box((-.013, -.17, .08), (.013, .02, .125), 'paint', G, .005, bottom=True); b.tube([(0, .06, -.12), (0, .07, -.3), (0, -.04, -.32)], .008, 6, 'rust', '6a6e70'); b.tube([(0, .015, -.02), (0, -.025, -.005), (0, -.025, .04), (0, .015, .05)], .004, 5, 'paint', G); b.box((-.004, .075, .15), (.004, .1, .165), 'paint', G, .001, bottom=True); W('smg', b, gun=1, two=.14, muzzle=.34)
    b = B(); b.box((-.02, .02, -.12), (.02, .08, .2), 'paint', '34373b', .009, bottom=True); b.cyl((0, .055, .2), (0, .055, .56), .011, seg=9, layer='paint', col=G); b.cyl((0, .085, .18), (0, .085, .38), .009, seg=8, layer='paint', col=G); b.box((-.024, .025, .2), (.024, .075, .38), 'planks', '9a5f34', .012, bottom=True); b.box((-.018, -.045, -.42), (.018, .05, -.12), 'planks', '9a5f34', .014, bottom=True); b.cyl((0, .055, .53), (0, .055, .6), .017, .014, 9, 'paint', G)
    with b.at(0, .02, -.06, 0, 1, 18): b.box((-.015, -.11, -.02), (.015, .01, .024), 'planks', '7a4826', .008, bottom=True)
    [b.box((-.013, .02 - (k + 1) * .04, .08 + k * k * .006), (.013, .025 - k * .04, .135 + k * k * .006), 'rust', '6a4a3a', .004, bottom=True) for k in range(5)]; b.box((-.004, .06, .5), (.004, .12, .515), 'paint', G, .001, bottom=True); W('ak', b, gun=1, two=.28, muzzle=.62)
    b = B(); b.box((-.018, .02, -.12), (.018, .07, .22), 'paint', '3a4034', .008, bottom=True); b.cyl((0, .055, .22), (0, .055, .78), .013, .011, 10, 'paint', G); b.cyl((0, .055, .76), (0, .055, .88), .02, seg=12, layer='paint', col=G); b.box((-.02, -.05, -.44), (.02, .05, -.12), 'paint', '5b6048', .02, bottom=True); b.box((-.022, .015, .1), (.022, .05, .44), 'paint', '5b6048', .014, bottom=True)
    b.cyl((0, .12, -.06), (0, .12, .16), .018, seg=12, layer='paint', col=G); b.cyl((0, .12, .14), (0, .12, .2), .021, .028, 12, 'paint', G); b.cyl((0, .12, -.1), (0, .12, -.05), .024, .019, 12, 'paint', G); b.cyl((0, .12, .2), (0, .12, .202), .024, seg=12, layer=GLASS, col='6a90b0'); [b.box((-.008, .068, z), (.008, .105, z + .025), 'paint', G, .002, bottom=True) for z in (-.02, .1)]; [b.cyl((0, .03, .42), (sg * .07, -.14, .46), .007, seg=6, layer='paint', col=G) for sg in (1, -1)]
    with b.at(0, .02, -.06, 0, 1, 18): b.box((-.015, -.11, -.02), (.015, .01, .024), 'plain', '2a2624', .008, bottom=True)
    b.box((-.012, -.06, .02), (.012, .02, .09), 'paint', G, .005, bottom=True); W('sniper', b, gun=1, two=.3, muzzle=.9)

# ================= ПРИМЕТЫ: начало координат — центр головы или грудь, лицо по +Z =================
def wear():
    O = lambda n, b: (b.meta.update(noground=1), b.done('z_' + n))
    b = B(); b.lathe([(.135, -.02), (.142, .03), (.135, .09), (.1, .14), (.05, .162), (0, .167)], 'paint', '2a3238', 20); b.box((-.12, -.03, .1), (.12, .03, .15), 'paint', '1d2326', .02, bottom=True)
    P, N, F = [], [], []
    for i in range(13): a = -1.15 + i * .1917; P += [(math.sin(a) * .155, .05, math.cos(a) * .165), (math.sin(a) * .16, -.13, math.cos(a) * .175)]; N += [(math.sin(a), .1, math.cos(a))] * 2
    F = [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(12)]; b.add(P, N, [(0, 0)] * 26, F, GLASS, '5a7078'); b.add(P, -np.array(N), [(0, 0)] * 26, [f[::-1] for f in F], GLASS, '5a7078'); O('helm', b)
    b = B(); b.box((-.2, -.2, .06), (.2, .2, .2), 'fabric', '2a3238', .06, .1, bottom=True); b.box((-.2, -.2, -.2), (.2, .22, -.06), 'fabric', '2a3238', .06, .1, bottom=True); [b.box((x, .14, -.14), (x + .07, .25, .14), 'fabric', '222a2e', .025, .1, bottom=True) for x in (-.17, .1)]; b.box((-.15, .02, .195), (.15, .09, .21), 'fabric', 'd8d4c8', .004, bottom=True); [b.box((x, -.16, .18), (x + .1, -.04, .24), 'fabric', '384248', .02, bottom=True) for x in (-.17, -.05, .07)]; O('vest', b)
    b = B()
    for sg in (1, -1):
        with b.at(sg * .11, -.24, -.24): b.lathe([(0, 0), (.08, .01), (.1, .05), (.1, .4), (.07, .47), (.03, .5), (.03, .54), (0, .54)], 'paint', 'c0502a', 14); [b.cyl((0, y, 0), (0, y + .025, 0), .104, seg=14, layer='rust', col='5a5450') for y in (.1, .32)]; b.cyl((0, .54, 0), (0, .57, 0), .035, seg=8, layer='rust', col='c0a050')
    b.tube([(.11, .32, -.24), (.2, .38, -.1), (.2, .2, .1)], .018, 7, 'plain', '1c1e20'); O('tank', b)
    b = B(); q = random.Random(6)
    for i in range(13):
        a = q.uniform(-2.6, 2.6); e = q.uniform(.1, 1.3); d = np.array([math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e) * .9 - .1]); p = d * .1 + (0, .02, 0); h = q.uniform(.05, .15); e_ = p + d * h; b.cyl(p, e_, .02, .012, 7, 'fabric', 'c0b4a4', False)
        with b.at(*e_, math.degrees(math.atan2(d[0], d[2])), 1, math.degrees(math.acos(max(-1, min(1, d[1]))))): r = q.uniform(.03, .065); b.lathe([(.01, -r * .1), (r, -r * .1), (r * .85, r * .3), (r * .4, r * .5), (0, r * .55)], 'fabric', q.choice(['8a6a5a', '7a5a62', '9a7a5a']), 10)
    for i in range(7):
        a = q.uniform(-2.4, 2.4); e = q.uniform(0, 1.2); p = np.array([math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)]) * .13
        with b.at(*p): b.lathe([(0, -.025), (.025, 0), (0, .025)], LAMP, 'b8e060', 8, True)
    O('spore', b)
    b = B(); [b.lathe([(0, 0)]) or b.cyl((sg * .07, 0, .1), (sg * .2, .06, .34), .02, .12, 14, 'paint', 'c8b030', False) or b.cyl((sg * .2, .06, .34), (sg * .07, 0, .1), .118, .018, 14, 'plain', '1a1c1e', False) for sg in (1, -1)]; b.tube([(-.1, .02, .06), (0, .08, 0), (.1, .02, .06)], .02, 6, 'rust', '7a7e80'); O('horn', b)
    b = B(); b.lathe([(.118, .02), (.122, .05), (.11, .1), (.06, .135), (0, .14)], 'fabric', '3f5a78', 18); b.box((-.08, .02, .09), (.08, .035, .2), 'fabric', '34495f', .007, bottom=True); O('cap', b)
    b = B(); b.lathe([(.128, .02), (.13, .06), (.112, .115), (.06, .15), (0, .158)], 'paint', 'e8b030', 20); b.lathe([(.155, .02), (.128, .03)], 'paint', 'e8b030', 20); b.box((-.012, .06, -.12), (.012, .17, .12), 'paint', 'e8b030', .01, bottom=True); O('hard', b)
    b = B(); b.lathe([(.124, .0), (.128, .03), (.124, .055)], 'fabric', '7a3a34', 18); b.lathe([(.12, .05), (.112, .1), (.07, .15), (0, .165)], 'fabric', '8a4a40', 18); b.at(0, .175, 0); b.lathe([(0, -.03), (.03, 0), (0, .03)], 'fabric', 'e0d8c8', 9); b.M = np.eye(4); O('beanie', b)
    b = B(); b.lathe([(.21, .02), (.2, .035), (.125, .05), (.12, .1), (.08, .14), (0, .145)], 'planks', 'e0c078', 22); b.lathe([(.12, .045), (.21, .015)], 'planks', 'b09050', 22); b.cyl((0, .05, 0), (0, .075, 0), .126, seg=20, layer='fabric', col='8a3a2c', caps=False); O('straw', b)
    b = B(); b.lathe([(.118, .03), (.122, .05), (.118, .1), (.1, .125), (0, .13)], 'fabric', 'e8ecec', 18); b.box((-.025, .06, .115), (.025, .075, .128), 'paint', 'c8463a', .002, bottom=True); b.box((-.0075, .0425, .115), (.0075, .0925, .128), 'paint', 'c8463a', .002, bottom=True); O('medic', b)
    b = B(); [b.tube([(sg * .035 + .028 * math.cos(a), .0 + .024 * math.sin(a), .118) for a in np.linspace(0, 6.283, 13)], .004, 5, 'plain', '1a1c1e') or b.cyl((sg * .063, 0, .118), (sg * .085, .005, .0), .003, seg=4, col='1a1c1e') for sg in (1, -1)]; b.cyl((-.01, .005, .12), (.01, .005, .12), .003, seg=4, col='1a1c1e'); O('glasses', b)

# ================= МЕЛКАЯ МЕБЕЛЬ d_*: спинкой к −Z =================
def phone(b, x, y, z, ry=0, col='b03a2c'):
    with b.at(x, y, z, ry):
        b.box((-.1, 0, -.08), (.1, .055, .08), 'plain', col, .02, bottom=True); b.box((-.07, .05, -.06), (.07, .085, .02), 'plain', col, .02, bottom=True); b.cyl((0, .055, .045), (0, .066, .05), .04, seg=16, layer='paint', col='e8e4d8'); b.cyl((0, .066, .05), (0, .069, .051), .016, seg=10, layer='plain', col=col); b.box((-.11, .095, -.045), (.11, .12, -.01), 'plain', '1a1c1e', .012, bottom=True); [b.box((sg * .09 - .025, .08, -.05), (sg * .09 + .025, .115, 0), 'plain', '1a1c1e', .012, bottom=True) for sg in (1, -1)]; b.tube([(-.1, .09, -.03), (-.15, .02, .02), (-.13, .01, .08), (-.09, .02, .06)], .005, 4, 'plain', '1a1c1e')
def decor():
    O = lambda n, b: b.done('d_' + n)
    b = B(); b.box((-.24, 0, -.2), (.24, .34, .2), 'planks', 'a88c62', .012); b.box((-.2, .06, .2), (.2, .3, .205), 'plain', '3a2c1c', .001, bottom=True); T.candle(b, -.1, .34, 0); b.cyl((.1, .34, .03), (.1, .43, .03), .035, seg=10, layer='paint', col='8a9a9a'); O('night1', b)
    b = B(); [b.box((x, 0, z), (x + .04, .5, z + .04), 'planks', OAK, .008) for x in (-.24, .2) for z in (-.2, .16)]; b.box((-.25, .22, -.21), (.25, .5, .2), 'planks', '8a5f3a', .015, bottom=True); [b.box((-.21, y, .2), (.21, y + .11, .215), 'planks', '9a6c44', .008, bottom=True) or b.cyl((0, y + .055, .215), (0, y + .055, .235), .014, seg=8, layer='paint', col='c8a050') for y in (.245, .37)]; b.box((-.27, .5, -.22), (.27, .53, .22), 'planks', OAK, .01, bottom=True); T.deskLamp(b, -.12, .53, -.05, 'c8b080')
    b.cyl((.1, .59, 0), (.1, .59, .035), .055, seg=16, layer='paint', col='b03a2c'); b.cyl((.1, .59, .035), (.1, .59, .038), .045, seg=16, layer='paint', col='f0ece0'); [b.cyl((.1 + sg * .035, .65, .018), (.1 + sg * .045, .67, .018), .02, seg=8, layer='paint', col='c8a050') for sg in (1, -1)]; O('night2', b)
    b = B(); b.box((-.28, .08, -.22), (.28, .52, .22), 'paint', '2f3a42', .025, bottom=True); [b.cyl((x, 0, z), (x, .08, z), .018, seg=8, layer='paint', col='c8a050') for x in (-.22, .22) for z in (-.16, .16)]; [b.box((-.25, y, .22), (.25, y + .19, .232), 'paint', '3f5058', .01, bottom=True) or b.box((-.08, y + .09, .232), (.08, y + .105, .25), 'paint', 'c8a050', .004, bottom=True) for y in (.1, .31)]; b.box((-.3, .52, -.24), (.3, .55, .24), 'planks', '7a4a2c', .012, bottom=True); phone(b, .1, .55, .05, -12, '2f5a6a'); b.lathe([(0, 0)]); b.cyl((-.16, .55, -.08), (-.16, .75, -.08), .03, .02, 10, 'paint', 'c8a050'); b.cyl((-.16, .74, -.08), (-.16, .94, -.08), .12, .08, 16, 'fabric', 'f0e0b8', False); b.cyl((-.16, .78, -.08), (-.16, .88, -.08), .05, seg=10, layer=LAMP, col='ffdca0'); O('night3', b)
    b = B(); b.box((-.35, .72, -.22), (.35, .76, .22), 'planks', OAK, .012, bottom=True); [b.cyl((x, 0, z), (x * .9, .72, z * .9), .02, .026, 8, 'planks', '6a4428') for x in (-.3, .3) for z in (-.17, .17)]; phone(b, -.05, .76, 0); T.paper(b, .22, .765, .03, 12); O('phone', b)
    b = B(); q = random.Random(2)
    b.lathe([(0, 0), (.15, 0), (.2, .34), (.22, .36), (.19, .36), (.17, .3), (0, .3)], 'brick', 'd89070', 16)
    for i in range(16): a = i * 2.4; h = q.uniform(.4, 1.); r = q.uniform(.12, .42); s_ = q.uniform(.24, .4); b.cyl((0, .3, 0), (math.sin(a) * r, .3 + h, math.cos(a) * r), .01, .005, 4, 'plain', '4a6a34', False); BL.leaf(b, (math.sin(a) * r - math.cos(a) * s_ / 2, .24 + h, math.cos(a) * r + math.sin(a) * s_ / 2), (math.cos(a) * s_, 0, -math.sin(a) * s_), (math.sin(a) * s_ * .7, s_ * .7, math.cos(a) * s_ * .7), 2, 'c8f0a8')
    b.meta = {}; O('plant', b)
    b = B(); b.box((-.55, .0, -.28), (.55, .5, .2), 'planks', '7a5233', .015); [b.box((x, .06, .2), (x + .5, .44, .21), 'planks', '8a6240', .008, bottom=True) for x in (-.52, .02)]; b.box((-.36, .5, -.24), (.36, 1.02, .12), 'planks', '5a3a24', .03, bottom=True); b.box((-.31, .56, .12), (.18, .97, .15), 'plain', '16181a', .04, bottom=True); b.patch((-.27, .6, .153), (.41, 0, 0), (0, .33, 0), LAMP, '90b8d0', 9); [b.cyl((.27, y, .12), (.27, y, .15), .03, seg=10, layer='paint', col='c8c0a8') for y in (.7, .82)]; [b.cyl((0, 1.02, -.08), (sg * .25, 1.42, -.1), .005, seg=4, layer='rust', col='c0c0c0') for sg in (1, -1)]; O('tv', b)
    b = B(); b.box((-.33, .04, -.32), (.33, 1.7, .3), 'paint', 'd8e4e0', .06, .5); b.box((-.31, 1.2, .3), (.31, 1.66, .34), 'paint', 'e4eeea', .03, bottom=True); b.box((-.31, .1, .3), (.31, 1.17, .34), 'paint', 'e4eeea', .03, bottom=True); [b.box((.2, y, .34), (.24, y + .28, .38), 'paint', 'b8bfc2', .01, bottom=True) for y in (.8, 1.28)]; [b.patch((x, y, .342), (.09, 0, 0), (0, .11, 0), 'fabric', c, 2) for x, y, c in ((-.2, 1.0, 'f0d060'), (-.05, .92, 'e8a090'), (-.22, 1.45, 'a8d0e0'))]; O('fridge', b)
    b = B(); b.box((-.75, .12, -.36), (.75, .42, .38), 'fabric', '4f6a5a', .07, .3, bottom=True); b.box((-.75, .3, -.42), (.75, .92, -.2), 'fabric', '4f6a5a', .09, .3, bottom=True); [b.box((x - .1, .15, -.38), (x + .1, .62, .38), 'fabric', '476050', .08, .3, bottom=True) for x in (-.75, .75)]; [b.box((x + .01, .4, -.24), (x + .62, .54, .37), 'fabric', '5a7866', .06, .25, bottom=True) for x in (-.64, .01)]; [b.cyl((x, 0, z), (x, .13, z), .03, seg=8, layer='planks', col='3a2a1c') for x in (-.65, .65) for z in (-.3, .3)]
    with b.at(-.45, .6, -.1, 20, 1, -20): b.box((-.17, -.05, -.05), (.17, .25, .05), 'fabric', 'd8a050', .05, .15, bottom=True)
    O('sofa', b)
    b = B(); b.box((-.35, 0, -.17), (.35, 1.9, .15), 'planks', '6a4428', .012); [b.box((-.31, y, -.12), (.31, y + .33, .155), 'plain', '1d150e', .002, bottom=True) or T.books(b, -.3, .3 if k % 2 else .1, y + .01, .05) for k, y in enumerate((.1, .47, .84, 1.21, 1.55))]; O('books', b)

# ================= ЗДАНИЯ =================
def houses():
    s = Bld('diner', 13, 8, 3.4, 'tiles', 'e8dcc8', 'plaster', 'e8d8c0', 'tiles', 'd0a898', title='Закусочная', kind='food'); s.fr = 'b03a2c'; s.dc = 'b03a2c'; s.shell([(2.6, 3.8, .8, 2.7, 'shop'), (6.5, 1.5, 0, 2.5, 'door'), (10.4, 3.8, .8, 2.7, 'shop')], [(4, 3.4, .8, 2.7, 'shop')], [(3, 1.1, 1.5, 2.5, 'win'), (10.6, 1.1, 0, 2.1, 'door')], [(4, 3.4, .8, 2.7, 'shop')]); s.wall((-6.5, -1.6), (6.5, -1.6), [(10.6, 1.1, 0, 2.2, 'hole'), (5., 3.2, 1.05, 2.1, 'hole2')], inner=True, th=.14)
    b = s.b; b.box((-4.3, .06, -.95), (1.4, 1.02, -.5), 'corrug', 'c8ccc8', .02, 1); b.box((-4.4, 1.02, -1.05), (1.5, 1.09, -.4), 'planks', '7a4a2c', .02, 2, bottom=True); s.solid(-4.4, -1.05, 1.5, -.4); s.m['loot'].append([-1.5, .3, 'food'])
    for x in np.arange(-3.9, 1.2, .95): b.cyl((x, .06, 0), (x, .1, 0), .17, seg=14, layer='rust', col='b0b4b4'); b.cyl((x, .1, 0), (x, .66, 0), .03, seg=8, layer='paint', col='c8ccc8'); b.cyl((x, .66, 0), (x, .74, 0), .18, seg=16, layer='fabric', col='b03a2c')
    for x in (-5., -2.6, 2.6, 5.):
        for sg in (1, -1):
            with b.at(x + sg * .72, .06, 2.7, -sg * 90): b.box((-.62, 0, -.2), (.62, .45, .28), 'fabric', 'b03a2c', .05, .4); b.box((-.62, .3, -.28), (.62, 1.05, -.14), 'fabric', 'c04a38', .05, .4, bottom=True)
        b.box((x - .33, .78, 2.05), (x + .33, .83, 3.35), 'planks', 'e8e0d0', .015, bottom=True); b.cyl((x, .06, 2.7), (x, .78, 2.7), .05, seg=10, layer='paint', col='c8ccc8'); b.cyl((x + .1, .83, 3.2), (x + .1, .97, 3.2), .03, seg=8, layer='paint', col='c8463a'); s.solid(x - 1., 2.05, x + 1., 3.35)
    s.slot('stove', -4.8, -3.4, 0, 'food'); s.slot('stove', -3.7, -3.4, 0); s.put(BL.fridge, -1.6, -3.5, 0, 'food'); s.put(BL.shelf, .4, -3.6, 0, 'food', w=1.8); s.slot('rack', 5.8, -2.9 + .0, 270, 'store') if 0 else s.put(BL.crates, 5.6, -3.2, 270, 'store'); s.put(BL.desk, 2.4, -3.4, 0, 'cash'); [s.lamp(x, z, None, 'ffd8a0') for x, z in ((-3.8, 2.4), (0, 1.4), (3.8, 2.4), (-3, -2.6), (3, -2.6))]; s.clutter(7, 31); s.flat(stuff=5, seed=33, par=.5); BL.sign(s, 'ЗАКУСОЧНАЯ', 6., 3.0, 4.06, .6, 'b03a2c', 'ffe8b0', s.r); BL.awning(s, -6.2, -2., 2.85, 4.04, 1.1); BL.awning(s, 2., 6.2, 2.85, 4.04, 1.1)
    r = s.r; r.cyl((5.2, 3.4, 2.6), (5.2, 6.4, 2.6), .1, seg=10, layer='paint', col='3a4448'); r.box((4.1, 5.2, 2.5), (6.3, 6.6, 2.7), 'paint', 'b03a2c', .08, bottom=True); [r.box((x, 6.55 - .0, 2.52), (x + .1, 6.68, 2.68), LAMP, 'ffd070', .004, bottom=True) for x in np.arange(4.2, 6.2, .3)]
    for sg in (1, -1):                                       # кружка кофе из светящихся трубок
        z = 2.6 + sg * .13; r.tube([(4.8, 5.45, z), (4.75, 6.1, z), (5.55, 6.1, z), (5.5, 5.45, z), (4.8, 5.45, z)], .03, 6, LAMP, 'ffe8c0'); r.tube([(5.53, 5.95, z), (5.85, 5.9, z), (5.8, 5.6, z), (5.5, 5.62, z)], .028, 6, LAMP, 'ffe8c0'); [r.tube([(x, 6.2, z), (x + .07, 6.3, z), (x, 6.42, z)], .02, 5, LAMP, 'ff9060') for x in (4.95, 5.25)]
    BL.finish(s, False, 3.9)
    s = Bld('bunker', 10, 8, 2.9, 'concrete', 'b0ac9c', 'concrete', 'b8b4a8', 'concrete', '8a867a', th=.45, title='Бункер', kind='police'); s.fr = '3a4034'; s.dc = '4a5a3e'; s.shell([(2., 1.8, 1.25, 1.7, 'bars'), (5, 1.4, 0, 2.2, 'door'), (8., 1.8, 1.25, 1.7, 'bars')], [(4, 2., 1.25, 1.7, 'bars')], [], [(4, 2., 1.25, 1.7, 'bars')]); s.wall((1.3, 3.55), (1.3, -3.55), [(3., 1.1, 0, 2.1, 'hole')], inner=True, th=.2)
    s.slot('bed', -4., -2.4, 0, 'home'); s.slot('bed', -2.6, -2.4, 0); s.slot('arms', -.2, -3.2, 0, 'arms'); s.slot('radio', 2.7, -3., 0, 'note'); s.slot('rack', 4.0, 1.4, 270, 'store'); s.slot('stove', -4., 1.8, 90, 'food'); s.put(BL.table, -1.6, 1.3, 0, w=1.6, d=.8, h=.75, col='6a7060'); [s.lamp(x, z, None, 'ffe0b0') for x, z in ((-2.4, 0), (3., -.6))]; s.clutter(6, 41); r = s.r
    r.box((-5.3, 2.9, -4.3), (5.3, 3.5, 4.3), 'concrete', 'a8a494', .12, 1.2, bottom=True); r.box((-4.6, 3.5, -3.6), (4.6, 3.75, 3.6), 'grass', '8a9a6a', .1, 1.2, bottom=True)
    for i in range(12): a = (i - 5.5) * .2; bag(r, math.sin(a) * 3.6, 3.5 + (i % 2) * .12, 3.2 + math.cos(a) * .6, math.degrees(a) * .5, R.choice(['a89a74', 'b0a27c', '9c8f6c']))
    with r.at(2.6, 3.75, -1.2): r.cyl((0, 0, 0), (0, .5, 0), .55, seg=20, layer='paint', col='5f6a4c'); r.lathe([(.56, .5), (.5, .8), (.25, .95), (0, .97)], 'paint', '5f6a4c', 18, True); r.cyl((0, .62, .4), (0, .7, 1.7), .05, .04, 10, 'paint', DARK)
    [r.cyl((-3.4 + k * .5, 3.75, -2.4), (-3.4 + k * .5, 6. + k * .7, -2.4), .025, .01, 6, 'paint', '3a4034') for k in range(2)]
    for sg in (1, -1): s.b.box((sg * 5.0, 0, 4.0), (sg * 1.3, .9, 5.3), 'concrete', 'a8a494', .15, 1); s.solid(sg * 5., 4., sg * 1.3, 5.3)
    BL.sign(s, 'БУНКЕР 7', 2.6, 2.5, 4.05, .34, '3a4034', 'e8d890', r); BL.finish(s, True, 3.6)
    s = Bld('villa', 12, 9.5, 3.2, 'plaster', 'f0ece2', 'plaster', 'ece6da', 'planks', 'b08858', title='Коттедж', kind='home'); s.fr = '2f3a42'; s.dc = '7a4a2c'; s.shell([(2.6, 3.4, .3, 2.7, 'shop'), (6.4, 1.3, 0, 2.4, 'door'), (9.8, 2.6, .8, 2.5, 'win')], [(3, 2.2, .8, 2.5, 'win'), (7, 1.6, .8, 2.5, 'win')], [(2.5, 1.6, .9, 2.4, 'win'), (9, 1.6, .9, 2.4, 'win')], [(3, 2.6, .3, 2.7, 'shop'), (7.2, 1.4, .8, 2.5, 'win')]); s.shell([(4.4, 4.4, .3, 2.5, 'shop'), (9.8, 2., .8, 2.3, 'win')], [(4.7, 2.6, .8, 2.3, 'win')], [(3, 1.6, .8, 2.3, 'win'), (9, 1.6, .8, 2.3, 'win')], [(4.7, 3., .3, 2.5, 'shop')], 3.3, 2.8, s.r, False)
    s.wall((-6, -.3), (6, -.3), [(5.2, 1.2, 0, 2.2, 'hole')], inner=True, th=.14); s.wall((.6, -.3), (.6, -4.6), [(1., 1., 0, 2.2, 'hole')], inner=True, th=.14); s.slot('bed', -4.8, -3.3, 0, 'home'); s.slot('bed', -2.9, -3.3, 0); s.slot('bed', 4.6, -3.3, 0, 'home'); s.slot('bed', 2.9, -3.3, 0); s.slot('stove', 5.4, 1., 270, 'food'); s.slot('desk', 5.2, 3.6, 270, 'note') if 0 else s.slot('desk', 3.4, .25, 0, 'cash'); s.put(BL.sofa, -4.9, 2.2, 90, 'home', col='5a6a78'); s.put(BL.table, -2.6, 2.2, 0, w=1.4, d=.8, h=.5, col='7a4a2c'); BL.rug(s, -3.2, 2.2, 3.6, 2.4, '7a4a3a'); [s.lamp(x, z, None, 'ffe0b0') for x, z in ((-3.2, 2.2), (3.4, 2.4), (-3.8, -2.2), (3.8, -2.2))]
    r = s.r; r.box((-6.1, 3.15, -4.85), (6.1, 3.32, 4.85), 'planks', '8a5f3a', .02, 2, bottom=True); r.box((-6.6, 6.1, -5.3), (6.6, 6.35, 5.5), 'concrete', 'd8d4c8', .04, 1.5, bottom=True); r.box((-6.3, 6.35, -5.), (6.3, 6.42, 5.2), 'tar', '8a8e90', .02, 1.5, bottom=True); r.box((-6.2, 3.3, 4.75), (.4, 3.42, 6.3), 'planks', 'a88058', .02, 1, bottom=True); [r.cyl((x, 3.4, 6.2), (x, 4.35, 6.2), .02, seg=6, layer='paint', col='2f3a42') for x in np.arange(-6.1, .5, .32)]; r.cyl((-6.1, 4.35, 6.2), (.35, 4.35, 6.2), .035, seg=8, layer='planks', col='8a5f3a'); [s.b.box((x - .09, 0, 6.05), (x + .09, 3.3, 6.23), 'planks', '8a5f3a', .02) for x in (-6., .2)]
    for i in range(4):
        with r.at(-3.6 + i * 2.3, 6.45, -1., 0, 1, 18): r.box((-1., .1, -.9), (1., .16, .9), 'paint', '1a2c4a', .01, bottom=True); [r.box((x, .16, -.88), (x + .015, .165, .88), 'paint', '8aa0b8', .001, bottom=True) for x in (-.5, 0, .5)]
    s.b.box((-6., 0, 4.75), (.4, .12, 6.3), 'planks', 'a88058', .02, 1); BL.downpipe(s, 5.9, 4.8, 6.1, r); BL.wallac(s, 6., 2.2, -1., 90); BL.finish(s, False, 6.4)

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear()
    for f in (defence, cars, guns, wear, decor, houses): f(); print('OK', f.__name__, len(kit.OUT))
    if 'nobake' in a: sys.exit(print('tris', sum(len(f) - 2 for _, b in kit.OUT for f in b.f), sorted(((sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT), reverse=True)[:24]))
    bake_and_save(a[0], 'fast' in a)
