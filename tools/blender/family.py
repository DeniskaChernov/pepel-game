# Двадцать четвёртый набор: семья героя. Накрытый стол, отцовское кресло, укрытые тела, жёлтый заяц, альбом, кассетник, рисунок с зарубками, жёлтая куртка на гвозде
# blender -b -P tools/blender/family.py -- C:/zombi-game/game/3d/kit24 [fast] [only имя…]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from express import *
from beasts import limb
YL = 'e8b83a'
def quilt(b, L, H, W, cols, seed, edge=.3):
    """Одеяло поверх лежащего: сетка по высоте тела, край ложится складками на пол. H(t) — высота от ног (0) к голове (1), W(t) — полуширина"""
    n, m, q = 44, 34, random.Random(seed); P = []
    for j in range(n + 1):
        t = j / n; z = (t - .5) * (L + .3); k = max(0, min(1, (t - .02) / .06)) * max(0, min(1, (.985 - t) / .05)); h, w = H(t) * (k * k * (3 - 2 * k)), W(t)
        for i in range(m + 1):
            u = i / m * 2 - 1; x = u * (w + edge); a = abs(x); e = max(0, a - w * .78) / (edge + w * .22); y = h * max(0, 1 - (a / (w * 1.08)) ** 2.6) ** .5 if a < w * 1.08 else 0
            f = .022 * sin(z * 17 + u * 3 + seed) * e + .014 * sin(z * 31 + seed * 2) * e + .008 * sin(x * 23 + z * 9); P.append((x + .02 * sin(z * 13 + seed), max(.012, y + .018 + f + .02 * e * (1 - e)), z))
    o = obj(P, [(j * (m + 1) + i, (j + 1) * (m + 1) + i, (j + 1) * (m + 1) + i + 1, j * (m + 1) + i + 1) for j in range(n) for i in range(m)])
    if o.data.polygons[n * m // 2].normal.y < 0: o.data.flip_normals()
    b.mesh(o, lambda c, k, _: ('fabric', cols[(int((c[0] + 5) / .19) * 3 + int((c[2] + 5) / .21) * 5) % len(cols)]), angle=70); bpy.data.objects.remove(o)
def bell(t, c, s, h): return h * math.exp(-((t - c) / s) ** 2)
def f_shroud():
    b = B(); quilt(b, 1.72, lambda t: .13 + bell(t, .05, .05, .1) + bell(t, .34, .13, .03) + bell(t, .66, .16, .09) + bell(t, .92, .055, .12), lambda t: .2 + bell(t, .66, .2, .08) - bell(t, .97, .06, .07), ['8a8478', '7e7a70', '8e897c', '86806f'], 3); b.done('f_shroud')
def f_quilt():
    b = B(); b.box((-.42, 0, -.75), (.42, .16, .75), 'fabric', '9a9484', .05, bottom=True); b.box((-.3, .15, .44), (.3, .25, .74), 'fabric', 'e4dccb', .045)
    with b.at(0, .14, -.06): quilt(b, 1.15, lambda t: .1 + bell(t, .06, .06, .05) + bell(t, .64, .18, .05) + bell(t, .92, .07, .07), lambda t: .14 + bell(t, .64, .2, .05), ['c86a5a', 'e0c078', '7a9ab0', 'e8dcc4', '8aa870', 'd89a6a'], 8, .2)
    b.done('f_quilt')
def rabbit(b, col=YL):
    lt = 'f4dc9a'; limb(b, [(.02, 0, .02, .02), (.05, 0, .062, .058), (.11, 0, .066, .06), (.17, .0, .045, .042), (.19, 0, .01, .01)], col, None, 'fabric'); b.cyl((0, .1, .05), (0, .1, .064), .036, .026, 12, 'fabric', lt)
    limb(b, [(.18, -.01, .02, .02), (.21, 0, .055, .05), (.25, .0, .056, .052), (.29, 0, .034, .034), (.3, 0, .004, .004)], col, None, 'fabric')
    for s in (1, -1):
        limb(b, [(.28, 0, .014, .01), (.33, 0, .024, .012), (.4, -.01 - .05 * (s > 0), .024, .012), (.45, -.02 - .12 * (s > 0), .006, .005)], col, None, 'fabric', 8, x=s * .026, lean=s * .035)
        limb(b, [(.15, .0, .01, .012), (.11, .03, .02, .022), (.06, .06, .02, .02), (.045, .07, .005, .005)], col, None, 'fabric', 8, x=s * .062, lean=s * .012); limb(b, [(.04, .0, .02, .022), (.03, .06, .03, .026), (.03, .13, .028, .03), (.03, .16, .006, .008)], col, None, 'fabric', 8, x=s * .042, lean=s * .02)
        b.cyl((s * .021, .245, .046), (s * .022, .246, .057), .0085, .006, 8, 'paint', '14100c')
    b.cyl((0, .225, .05), (0, .226, .062), .009, .004, 7, 'paint', 'a05048'); b.box((-.03, .125, .058), (.028, .16, .062), 'fabric', '7a9ab0', .004)
def f_rabbit(): b = B(); rabbit(b); b.done('f_rabbit')
def f_album():
    b = B(); b.box((-.24, 0, -.17), (.24, .012, .17), 'fabric', '6a3428', .006, bottom=True)
    for s in (1, -1):
        for i in range(4): b.box((s * .118 - .112, .012 + i * .005, -.155), (s * .118 + .112, .016 + i * .005, .155), 'plain', 'e8dcc0' if i < 3 else '3a3230', .002)
        for x, z, w, h, a in ((s * .07, -.07, .085, .065, 5 * s), (s * .16, .05, .075, .095, -7 * s), (s * .06, .08, .06, .05, 3)):
            with b.at(x, .034, z, a): b.box((-w / 2, 0, -h / 2), (w / 2, .002, h / 2), 'plain', 'f4eee0', .001); b.box((-w / 2 + .006, .002, -h / 2 + .006), (w / 2 - .006, .0028, h / 2 - .014), 'plain', ['a08a6a', '7a90a0', 'b09a70'][int(abs(x) * 99) % 3], .0005)
    b.done('f_album')
def f_tape():
    b = B(); b.box((-.15, 0, -.05), (.15, .17, .05), 'paint', '3a3c40', .016, bottom=True); b.box((-.075, .035, .048), (.075, .125, .054), 'plain', '1a1c1e', .004); b.box((-.062, .05, .052), (.062, .11, .057), 'plain', 'd8cfb8', .003); [b.cyl((x, .078, .056), (x, .078, .06), .014, seg=12, layer='plain', col='3a3430') for x in (-.03, .03)]
    [b.box((-.12 + i * .04, .168, -.02), (-.088 + i * .04, .182, .02), 'paint', 'b0382c' if i == 5 else '9a9c9e', .003) for i in range(6)]; [b.cyl((s * .112, .085, .05), (s * .112, .085, .055), .03, seg=16, layer='plain', col='2a2c2e') for s in (1, -1)]; b.tube([(-.14, .16, 0), (-.14, .23, 0), (.14, .23, 0), (.14, .16, 0)], .007, 6, 'rust', '8a8c8e'); b.done('f_tape')
def f_wall():
    b = B(); b.box((-.95, 0, -.02), (.95, 1.6, .02), 'plain', 'c2b8a2', .008, bottom=True); q = random.Random(4); k = 0
    for r in range(5):                                       # зарубки по пять: сто дней, последняя пятёрка не закончена
        for g in range(5):
            if r == 4 and g > 1: continue
            x, y = -.82 + g * .17, 1.38 - r * .17
            for i in range(4 if not (r == 4 and g == 1) else 3): b.box((x + i * .026, y - .05, .02), (x + i * .026 + .007, y + .05 + q.uniform(-.01, .01), .0225), 'plain', '3a3632', .001)
            if not (r == 4 and g == 1): b.tube([(x - .012, y - .035, .022), (x + .095, y + .04, .022)], .0035, 4, 'plain', '3a3632')
    b.box((.12, .52, .02), (.86, 1.46, .024), 'plain', 'f2ecdc', .002); C_ = lambda x, y, r, c: b.cyl((x, y, .023), (x, y, .026), r, seg=14, layer='plain', col=c)
    C_(.76, 1.36, .055, 'e8b030'); [b.tube([(.76 + cos(a) * .07, 1.36 + sin(a) * .07, .025), (.76 + cos(a) * .1, 1.36 + sin(a) * .1, .025)], .003, 4, 'plain', 'e8b030') for a in [i * .785 for i in range(8)]]
    for x, h, c in ((.27, .4, '4a6a94'), (.46, .24, YL), (.63, .36, 'b0504a')): y = .66; b.add([(x - .055, y + .1, .025), (x + .055, y + .1, .025), (x + .035, y + h, .025), (x - .035, y + h, .025)], [(0, 0, 1)] * 4, [(0, 0)] * 4, [(0, 1, 2, 3)], 'plain', c); C_(x, y + h + .04, .042, 'e8c0a0'); [b.tube([(x + s * .02, y + .1, .025), (x + s * .025, y, .025)], .005, 4, 'plain', '3a3632') for s in (1, -1)]; [b.cyl((x + s * .014, y + h + .047, .026), (x + s * .014, y + h + .047, .027), .005, seg=6, layer='plain', col='1a1614') for s in (1, -1)]
    for a, c in (((.31, .9), (.43, .82)), ((.5, .82), (.59, .88))): b.tube([(a[0], a[1], .026), (c[0], c[1], .026)], .005, 4, 'plain', 'e8c0a0')
    text(b, 'МЫ ЖДЁМ', .49, .555, .025, .075, 'plain', 'b0504a', .002); b.done('f_wall')
def f_table():
    b = B(); b.box((-.8, .7, -.45), (.8, .74, .45), 'planks', WD, .012, bottom=True); [b.box((x - .03, 0, z - .03), (x + .03, .71, z + .03), 'planks', DK, .008) for x in (-.7, .7) for z in (-.36, .36)]; b.box((-.84, .738, -.49), (.84, .75, .49), 'fabric', 'd8d0c0', .005)
    for s in (1, -1): b.patch((-.84, .742, s * .488), (1.68, 0, 0), (0, -.16, s * .02), 'fabric', 'd0c8b6', .3, both=True)
    for i in range(9): [b.box((-.78 + i * .19, .749, z), (-.7 + i * .19, .7515, z + .05), 'fabric', 'b0504a', .001) for z in (-.46, .41)]
    for x, z in ((-.48, .22), (.08, .26), (.52, .18)):
        with b.at(x, .752, z): b.lathe([(0, .004), (.07, .004), (.115, .02), (.118, .026), (.07, .012), (0, .012)], 'plain', 'eee8dc', 22); b.lathe([(.082, .0165), (.086, .018)], 'plain', '5a7a9a', 22); b.box((.135, 0, -.08), (.147, .004, .08), 'rust', 'b8babc', .002)
    with b.at(-.1, .752, -.16): b.lathe([(0, .0), (.13, 0), (.145, .02), (.145, .15), (.15, .155), (.138, .155), (.134, .02), (0, .02)], 'paint', 'c8c0b0', 24); b.lathe([(.133, .1), (0, .102)], 'plain', '6a4a2a', 20); b.tube([(.05, .12, 0), (.16, .24, -.02)], .006, 6, 'rust', 'a8aaac')
    with b.at(.46, .752, -.2): b.cyl((0, 0, 0), (0, .04, 0), .06, .05, 14, 'rust', '8a6a3a'); b.lathe([(.035, .04), (.055, .08), (.05, .13), (.03, .2)], 'plain', 'd8e0dc', 14); b.cyl((0, .06, 0), (0, .1, 0), .014, .003, 7, LAMP, 'ffc060')
    with b.at(-.55, .752, -.2, 20): b.box((-.1, 0, -.065), (.1, .012, .065), 'planks', 'b08a5a', .003); [b.box((-.08 + i * .036, .012, -.04), (-.05 + i * .036, .075, .04), 'plain', '7a4a28', .012) for i in range(4)]
    b.meta = dict(light=[.46, .95, -.2]); b.done('f_table')
def f_chair():
    b = B(); c = '7a5a44'; b.box((-.36, .16, -.34), (.36, .4, .34), 'fabric', c, .06, bottom=True); b.box((-.3, .38, -.26), (.3, .5, .36), 'fabric', shade(c, 1.12), .06)
    with b.at(0, .36, -.3, 0, 1, -10): b.box((-.36, 0, -.1), (.36, .78, .08), 'fabric', c, .08)
    for s in (1, -1): b.box((s * .4 - .09, .14, -.36), (s * .4 + .09, .62, .36), 'fabric', shade(c, .94), .06); [b.cyl((s * .34, 0, z), (s * .34, .16, z), .02, .03, 8, 'planks', DK) for z in (-.28, .28)]
    b.patch((-.3, .515, .02), (.6, .0, 0), (0, .012, .36), 'fabric', '5a6a70', .2, both=True); b.done('f_chair')
def f_coat():
    b = B(); b.box((-.35, 1.18, -.03), (.35, 1.26, 0), 'planks', WD, .008, bottom=True); b.cyl((0, 1.2, 0), (0, 1.22, .07), .008, seg=6, layer='rust', col='4a4a4a'); limb(b, [(1.2, .03, .03, .02), (1.13, .035, .13, .05), (1.0, .04, .15, .06), (.8, .045, .15, .062), (.66, .05, .165, .07), (.655, .05, .02, .02)], YL, None, 'fabric', 18)
    for s in (1, -1): limb(b, [(1.13, .035, .03, .03), (1.05, .035, .045, .045), (.86, .04, .04, .04), (.7, .045, .042, .042), (.695, .045, .01, .01)], YL, None, 'fabric', 10, x=s * .13, lean=s * .06); b.box((s * .075 - .035, .72, .1), (s * .075 + .035, .8, .122), 'fabric', 'c89428', .008)
    b.cyl((0, 1.12, .09), (0, .68, .122), .004, seg=5, layer='rust', col='9a9c9e'); b.done('f_coat')
def f_bundle():
    b = B(); limb(b, [(0, -.24, .01, .01), (0, -.22, .05, .045), (0, -.1, .075, .065), (.005, .05, .085, .075), (.01, .14, .07, .066), (.01, .19, .05, .05), (.01, .2, .02, .02)], 'e8e0d0', None, 'fabric', 16); b.cyl((0, .055, .15), (0, .072, .152), .045, .03, 14, 'plain', 'e0b090'); b.tube([(-.085, .02, .02), (0, .09, .02), (.085, .02, .02)], .009, 6, 'fabric', 'c86a7a'); b.done('f_bundle')
F = {k: v for k, v in list(globals().items()) if k.startswith('f_') and callable(v)}
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear()
    for k, f in F.items():
        if 'only' in a and k not in a: continue
        f(); print('OK', k)
    print('tris', [(sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT]); bake_and_save(a[0], 'fast' in a)
