# Двадцать пятый набор: кухня людоедов. Крюки, разделочный стол, обувь, вывеска, кольца, ведро, наполовину откинутый плед. Только взрослые
# blender -b -P tools/blender/horror.py -- C:/zombi-game/game/3d/kit25 [fast] [only имя…]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from family import *
SK, FL, FD, BN = 'b09a88', '6e1c18', '3a0c0a', 'd8ccb0'
def hand(b, y, z, x=0, col=SK, s=1):
    """Кисть вниз от запястья: ладонь и пальцы"""
    limb(b, [(y, z, .024, .018), (y - .04, z, .036, .018), (y - .09, z, .038, .016), (y - .1, z, .01, .01)], col, None, 'plain', 10, x=x)
    for i in range(4): b.tube([(x - .026 + i * .018, y - .085, z), (x - .028 + i * .019, y - .13, z + .008), (x - .028 + i * .019, y - .165 + abs(i - 1.5) * .008, z + .022)], .0085, 6, 'plain', col)
    b.tube([(x + s * .03, y - .03, z), (x + s * .055, y - .07, z + .012), (x + s * .058, y - .1, z + .02)], .0095, 6, 'plain', col)
def cut(b, y, z, rx, x=0, up=1):
    """Срез: мясо, жир по краю, кость"""
    b.cyl((x, y, z), (x, y + up * .012, z), rx, rx * .96, 16, 'plain', 'b89a78'); b.cyl((x, y + up * .008, z), (x, y + up * .018, z), rx * .88, rx * .8, 16, 'plain', FL); b.cyl((x, y + up * .012, z), (x, y + up * .035, z), rx * .27, rx * .24, 9, 'plain', BN)
def hung(b, x, seed, pants='3c4450', arms=1, head=1, apron=None):
    """Тело вниз головой на крюке: ступни связаны вверху"""
    q = random.Random(seed); lean = q.uniform(-.03, .03)
    for s in (1, -1): limb(b, [(2.02, .05, .03, .06), (1.96, .0, .045, .05), (1.62, -.01, .062, .066), (1.3, 0, .088, .094), (1.2, 0, .1, .1)], pants, None, 'fabric', 12, x=x + s * .075); limb(b, [(2.1, .1, .03, .02), (2.06, .06, .042, .05), (1.98, -.02, .04, .045)], SK, None, 'plain', 10, x=x + s * .06)
    b.tube([(x - .13, 2.0, .03), (x, 2.03, .09), (x + .13, 2.0, .03), (x, 1.98, -.06), (x - .13, 2.0, .03)], .012, 6, 'fabric', 'a89468')
    limb(b, [(1.28, 0, .15, .1), (1.18, 0, .165, .115), (.98, .01, .15, .1), (.8, .015, .17, .115), (.68, .01, .17, .1), (.62, 0, .1, .07), (.6, 0, .05, .045)], apron or SK, None, 'fabric' if apron else 'plain', 18, x=x)
    if not apron:                                                  # вскрыт от паха до груди
        limb(b, [(1.16, .09, .01, .03), (1.1, .095, .038, .03), (.95, .09, .05, .03), (.8, .1, .042, .03), (.72, .1, .008, .02)], FD, None, 'plain', 12, x=x); [b.tube([(x - .05, .82 + i * .05, .108), (x, .83 + i * .05, .122), (x + .05, .82 + i * .05, .108)], .006, 5, 'plain', BN) for i in range(4)]
    if head: limb(b, [(.62, 0, .05, .05), (.54, 0, .05, .05), (.5, .01, .07, .085), (.42, .015, .078, .098), (.33, .0, .07, .085), (.29, 0, .02, .02)], '8a5a4c', None, 'plain', 14, x=x); limb(b, [(.44, -.03, .08, .08), (.35, -.02, .082, .095), (.27, -.01, .05, .06), (.2, 0, .01, .01)], '3a2e26', None, 'fabric', 10, x=x)
    else: cut(b, .575, 0, .056, x, -1)
    for s in (1, -1):
        if arms or s > 0: limb(b, [(.72, 0, .045, .05), (.6, .02, .046, .046), (.42, .03, .036, .036), (.2, .04, .026, .024), (.14, .04, .022, .018)], '9c6e5e', None, 'plain', 10, x=x + s * .172, lean=s * lean); hand(b, .15, .04, x + s * .172, '7a4238', s)
        else: limb(b, [(.72, 0, .045, .05), (.6, .02, .046, .046), (.55, .02, .044, .044)], SK, None, 'plain', 10, x=x + s * .172); cut(b, .55, .02, .044, x + s * .172, -1)
    for i in range(7): a = q.uniform(0, 6.28); y = q.uniform(.5, 1.2); b.tube([(x + cos(a) * .155, y, sin(a) * .1), (x + cos(a) * .16, y - q.uniform(.1, .3), sin(a) * .105)], .005, 4, 'plain', '4a100c')
    b.tube([(x, 2.38, .02), (x, 2.12, .02), (x + .04, 2.02, .06), (x + .01, 1.97, .1)], .011, 6, 'rust', '8a8c8e')
def g_hooks():
    b = B(); [b.cyl((s * 1.35, 0, -.05), (s * 1.35, 2.42, -.05), .04, seg=10, layer='rust', col='5a5450') for s in (1, -1)]; b.cyl((-1.42, 2.4, 0), (1.42, 2.4, 0), .035, seg=10, layer='rust', col='6a625a'); [b.box((s * 1.35 - .16, 0, -.3), (s * 1.35 + .16, .03, .2), 'rust', '4a4642', .008) for s in (1, -1)]
    hung(b, -.86, 3); hung(b, -.1, 5, '5a5044', 0, 0); hung(b, .72, 9, '33333a', 1, 1, '6a7a5a')
    for x, r, sd in ((-.86, .4, 4), (-.1, .48, 6), (.72, .3, 8)):
        q = random.Random(sd); n = 20; V = [(x, .013, 0)] + [(x + cos(i * 2 * pi / n) * r * q.uniform(.7, 1.15), .013, sin(i * 2 * pi / n) * r * .8 * q.uniform(.7, 1.15)) for i in range(n)]; b.add(V, [(0, 1, 0)] * (n + 1), [(0, 0)] * (n + 1), [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)], 'plain', '2a0806')
    b.done('g_hooks')
def g_block():
    b = B(); b.box((-.95, .74, -.42), (.95, .88, .42), 'planks', '7a5a40', .02, bottom=True); [b.box((x - .05, 0, z - .05), (x + .05, .75, z + .05), 'planks', DK, .01) for x in (-.82, .82) for z in (-.32, .32)]; q = random.Random(12)
    for x, z, r in ((-.45, .05, .34), (.3, -.05, .36), (.62, .16, .2)): n = 16; V = [(x, .8825, z)] + [(x + cos(i * 2 * pi / n) * r * q.uniform(.6, 1.1), .8825, max(-.41, min(.41, z + sin(i * 2 * pi / n) * r * q.uniform(.6, 1)))) for i in range(n)]; b.add(V, [(0, 1, 0)] * (n + 1), [(0, 0)] * (n + 1), [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)], 'plain', '3a0a08')
    with b.at(-.55, .925, .02, 24, 1, 90): limb(b, [(.36, 0, .05, .05), (.2, 0, .044, .044), (0, 0, .032, .03), (-.06, 0, .024, .02)], SK, None, 'plain', 12); cut(b, .36, 0, .05); hand(b, -.05, 0)
    with b.at(-.1, .93, -.2, -65, 1, 90): limb(b, [(.4, 0, .058, .058), (.24, 0, .06, .066), (.05, 0, .038, .04), (0, .0, .04, .045)], SK, None, 'plain', 12); cut(b, .4, 0, .058); limb(b, [(0, .0, .04, .045), (-.05, .03, .042, .07), (-.07, .13, .04, .03), (-.075, .18, .03, .018), (-.075, .2, .005, .005)], SK, None, 'plain', 10)
    for i in range(12): a, r = q.uniform(0, 6.28), q.uniform(0, .15); b.box((.32 + cos(a) * r - .05, .88 + (i // 5) * .045, .02 + sin(a) * r - .04), (.32 + cos(a) * r + .05, .93 + (i // 5) * .045, .02 + sin(a) * r + .035), 'plain', [FL, '7a2420', '581411'][i % 3], .02)
    with b.at(.02, .87, .2, 14, 1, 22): b.box((-.004, 0, -.12), (.004, .2, .12), 'rust', 'b0b2b4', .002); b.box((-.018, .13, .11), (.018, .165, .26), 'planks', '4a3020', .01, bottom=True)
    with b.at(.74, .88, -.18): b.cyl((0, 0, 0), (0, .16, 0), .05, .04, 12, 'rust', '8e9294'); b.cyl((0, .2, -.1), (0, .2, .13), .06, seg=14, layer='rust', col='9a9ea0'); b.cyl((0, .24, -.05), (0, .33, -.05), .045, .09, 14, 'rust', '9a9ea0'); b.cyl((0, .2, .13), (0, .2, .15), .062, seg=14, layer='rust', col='7a7e80'); [b.tube([(cos(i) * .03, .2 + sin(i) * .03, .15), (cos(i) * .034, .17 + sin(i) * .03, .21), (cos(i) * .036, .06, .23)], .009, 5, 'plain', FL) for i in range(6)]; b.tube([(0, .2, -.1), (0, .2, -.15), (.12, .2, -.15), (.12, .2, -.2)], .012, 6, 'rust', '8a8c8e')
    b.done('g_block')
def g_shoes():
    b = B(); q = random.Random(31)
    for i in range(30):
        a, r = q.uniform(0, 6.28), q.uniform(0, 1) ** .6 * .55; y = max(0, .26 - r * .45) * q.uniform(.3, 1)
        with b.at(cos(a) * r, y + .01, sin(a) * r, q.uniform(0, 360), 1, q.uniform(-35, 35) if y > .05 else 0):
            c = ['3a2a20', '1c1c1e', '6a4a30', '8a3a34', '4a5a70', 'b0a890'][i % 6]; h = [.09, .2, .08][i % 3]; b.box((-.045, 0, -.13), (.045, .022, .15), 'plain', '15120f', .01); limb(b, [(.02, .05, .042, .09), (.06, .02, .044, .09), (.09, -.04, .04, .065), (h + .03, -.07, .038, .045), (h + .035, -.07, .03, .036)], c, None, 'fabric', 10)
    b.done('g_shoes')
def g_sign():
    b = B(); b.box((-.62, .0, -.02), (.62, .86, .02), 'planks', '3a2a1e', .014, bottom=True); b.box((-.56, .05, .018), (.56, .81, .026), 'plain', '1e2a24', .006)
    for t, y, s, c in (('СЕГОДНЯ', .66, .1, 'e8e4d4'), ('ПИРОЖКИ С КОЛЕЙ', .48, .083, 'e8e4d4'), ('ЗАВТРА: С ОЛЕЙ', .32, .075, 'c8c4b4'), ('В ДОЛГ НЕ ЕДИМ', .13, .07, 'c86a5a')): text(b, t, 0, y, .027, s, 'plain', c, .002)
    b.done('g_sign')
def g_rings():
    b = B(); b.box((-.3, 0, -.015), (.3, .5, 0), 'planks', '5a4434', .01, bottom=True)
    for i in range(7):
        x = -.24 + i * .08; b.cyl((x, .42, 0), (x, .425, .04), .005, seg=5, layer='rust', col='6a6a6a')
        for k in range(1 + (i * 5) % 4): y = .398 - k * .036; b.tube([(x + cos(a) * .017, y + sin(a) * .017, .028 + k * .002) for a in [j * .524 for j in range(13)]], .0035, 6, 'rust', 'e0b048' if (i + k) % 3 else 'c8ccd0')
        if i % 2 == 0: b.box((x - .032, .1, .0), (x + .032, .19, .004), 'plain', 'e0d8c0', .001); b.box((x - .022, .125, .004), (x + .022, .178, .006), 'plain', '7a6a58', .001)
    b.done('g_rings')
def g_bucket():
    b = B(); b.lathe([(0, .0), (.13, 0), (.17, .3), (.178, .305), (.165, .3), (.128, .02)], 'rust', '9a9e9c', 20); b.lathe([(.155, .21), (0, .215)], 'plain', '32090a', 18); b.tube([(-.17, .3, 0), (-.12, .42, .06), (.12, .42, .06), (.17, .3, 0)], .006, 5, 'rust', '6a6c6e')
    with b.at(.04, .5, .02, 30, 1, 180): hand(b, .34, 0); limb(b, [(.33, 0, .024, .02), (.42, 0, .028, .026)], SK, None, 'plain', 9)
    for x, z, a in ((-.06, .04, 14), (-.02, -.08, -20)):
        with b.at(x, .16, z, 0, 1, a): b.cyl((0, 0, 0), (0, .3, 0), .012, seg=7, layer='plain', col=BN); [b.cyl((s * .012, .29, 0), (s * .012, .325, 0), .017, .013, 8, 'plain', BN) for s in (1, -1)]
    b.done('g_bucket')
def g_half():
    b = B(); quilt(b, .92, lambda t: .12 + bell(t, .08, .07, .09) + bell(t, .6, .2, .03) + bell(t, .95, .05, .03), lambda t: .2 + bell(t, .95, .1, .06), ['8a8478', '7e7a70', '8e897c', '6a4a44'], 5); b.done('g_half')
def g_stump():
    b = B(); q = random.Random(5); b.lathe([(.05, -.03), (.056, 0), (.05, .012), (.03, .02), (0, .016)], 'plain', '5a1210', 18)
    for i in range(22):
        a = i * 2.4 + q.uniform(-.2, .2); r = q.uniform(.022, .05); h = q.uniform(.02, .045); k = q.uniform(.85, 1.25); c = [FL, FD, '8a2a20'][i % 3]; w = q.uniform(.009, .014)
        m = (cos(a) * r * k, .008 + h * .55, sin(a) * r * k); b.cyl((cos(a) * r, -.004, sin(a) * r), m, w, w * .7, 7, 'plain', c); b.cyl(m, (cos(a + .3) * r * k, .008 + h, sin(a + .3) * r * k), w * .7, .001, 7, 'plain', c)
    b.cyl((.004, 0, 0), (.006, .06, .004), .016, .013, 9, 'plain', BN); b.cyl((.006, .058, .004), (.006, .064, .004), .008, .008, 7, 'plain', FD); b.done('g_stump')
F = {k: v for k, v in list(globals().items()) if k.startswith('g_') and callable(v)}
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear()
    for k, f in F.items():
        if 'only' in a and k not in a: continue
        f(); print('OK', k)
    print('tris', [(sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT]); bake_and_save(a[0], 'fast' in a)
