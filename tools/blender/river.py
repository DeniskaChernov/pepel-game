# Двадцать третий набор: плотина, баржа-лавка, мостки по крышам, колонки на машину, клановый столб
# blender -b -P tools/blender/river.py -- C:/zombi-game/game/3d/kit23 [fast] [only имя…]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from keep import *
def dam():
    b = B()
    with b.at(0, -1.33, 0):
        for i in range(6): x = -4.1 + i * 1.64; b.box((x - .22, -2.6, -.62), (x + .22, 1.15, .62), 'concrete', 'a8a498', .05); b.box((x - .3, 1.12, -.72), (x + .3, 1.24, .72), 'concrete', '96928a', .03, bottom=True)
        for i in range(5):
            x = -3.28 + i * 1.64; h = [.75, .75, .3, .75, .75][i]
            for k in range(6): y = -2.5 + k * .55; b.box((x - .62, y, -.12), (x + .62, min(y + .52, h), .04), 'planks', [WD, shade(WD), '7a6048'][(i + k) % 3], .012, bottom=True) if y < h - .1 else None
            b.cyl((x, h, -.04), (x, 1.9, -.04), .03, seg=8, layer='rust', col='5a5e60')
            with b.at(x, 1.9, -.04): loop(b, .2, .0, .022, 'rust', ['b8442e', 'c8a040'][i % 2], 18, 7); [b.cyl((-.2 * cos(a), 0, -.2 * sin(a)), (.2 * cos(a), 0, .2 * sin(a)), .012, seg=6, layer='rust', col='5a5e60') for a in (0, pi / 2)]
        b.box((-4.5, 1.24, .1), (4.5, 1.32, .95), 'planks', '9a7a58', .015, bottom=True); [b.box((-4.5 + i * .45, 1.325, .1), (-4.08 + i * .45, 1.36, .97), 'planks', [WD, shade(WD), DK][i % 3], .008, bottom=True) for i in range(20)]
        [b.cyl((x, 1.3, .9), (x, 2.2, .9), .03, seg=8, layer='rust', col='6a6e70') for x in (-4.4, -2.2, 0, 2.2, 4.4)]; [b.cyl((-4.4, y, .9), (4.4, y, .9), .022, seg=8, layer='rust', col='6a6e70') for y in (1.75, 2.18)]
        # будка с турбиной
        b.box((2.7, 1.2, -1.6), (4.6, 2.95, -.2), 'brick', B_, .03, bottom=True); b.box((2.5, 2.95, -1.8), (4.8, 3.05, 0), 'rust', '5a5450', .02, bottom=True); b.box((3.3, 1.7, -.2), (4.0, 2.4, -.17), 'rust', '2c3032', .01, bottom=True); b.box((3.36, 1.76, -.17), (3.94, 2.34, -.16), LAMP, 'ffd28a', .002, bottom=True)
        [b.cyl((x, -2.4, z), (x, 1.2, z), .11, seg=10, layer='concrete', col='9a968c') for x in (2.9, 4.4) for z in (-1.45,)]
        # колесо
        with b.at(0, -.3, .75, 0, 1, 90): [loop(b, r, y, .035, 'rust', '6e5a48', 30, 7) for r in (1.25, .6) for y in (0, .62)]
        for i in range(12):
            a = i * pi / 6; c, s = cos(a), sin(a); [b.cyl((.1 * c, -.3 + .1 * s, z), (1.25 * c, -.3 + 1.25 * s, z), .022, seg=6, layer='rust', col='7a6450') for z in (.76, 1.36)]
            with b.at(1.1 * c, -.3 + 1.1 * s, 1.06, 0, 1, 0, a * 180 / pi): b.box((-.2, -.02, -.32), (.2, .02, .32), 'planks', shade(WD) if i % 2 else WD, .008, bottom=True)
        b.cyl((0, -.3, .55), (0, -.3, 1.6), .07, seg=12, layer='rust', col='4a4e50'); b.box((-1.5, 1.42, .97), (1.0, 1.72, 1.0), 'plain', 'e8e0c8', .006, bottom=True); text(b, 'ТОК ЕСТЬ. РЫБЫ НЕТ', -.25, 1.5, 1.002, .17, 'plain', '2a4a6a', .004)
        for s in (1, -1): b.box((s * 4.75 - .4, -2.6, -.9), (s * 4.75 + .4, 1.3, .9), 'concrete', '9c988e', .08)
    b.meta = dict(flat=1, box=[9.4, 2.2], light=[3.65, .7, .4]); b.done('dam')
def barge():
    b = B(); n = 48; w = lambda x: .35 + 1.65 * max(0, 1 - abs(x / 5.25) ** 3.4) ** .6
    for i in range(n):
        x0, x1 = -5.2 + i * 10.4 / n, -5.2 + (i + 1) * 10.4 / n; q = w((x0 + x1) / 2); [b.box((x0, y, -q + d), (x1, y + .3, q - d), 'planks', c, 0, bottom=True) for y, d, c in ((-.5, .26, '6a3e30'), (-.2, .1, '7a4a38'), (.1, .02, '84503c'))]; b.box((x0, .4, -q + .02), (x1 - .012, .47, q - .02), 'planks', [WD, shade(WD)][i // 2 % 2], 0)
    for y, r, c in ((.7, .075, 'c8b48a'), (.42, .06, 'a8482e')):
        for s in (1, -1): b.tube([(-5.2 + k * .26, y, s * w(-5.2 + k * .26)) for k in range(41)], r, 8, 'planks', c)
        for e in (1, -1): b.cyl((e * 5.2, y, -w(5.2)), (e * 5.2, y, w(5.2)), r, seg=8, layer='planks', col=c)
    [b.cyl((x, .42, s * w(x)), (x, .7, s * w(x)), .04, seg=7, layer='planks', col=DK) for x in (-4.6, -3.4, -2.2, -1, .2, 1.4, 2.6, 3.8, 4.8) for s in (1, -1)]
    for a, y in ((.0, -.1),): [b.cyl((x, .1, s * 2.05), (x, .1, s * 2.22), .3, seg=16, layer='plain', col='242426') for x in (-2.6, 0, 2.6) for s in (1, -1)]
    b.box((-3.9, .48, -1.2), (-1.5, 2.35, 1.2), 'planks', '4f7a74', .03); b.box((-4.1, 2.35, -1.4), (-1.3, 2.47, 1.4), 'planks', 'd8c8a0', .03, bottom=True); [b.box((x, 1.3, 1.2), (x + .7, 1.95, 1.23), LAMP if x > -3 else 'plain', 'ffd89a' if x > -3 else '9cc0cc', .004, bottom=True) for x in (-3.6, -2.5)]; [b.box((x - .05, 1.25, 1.21), (x + .75, 1.3, 1.29), 'planks', 'f0e4c4', .008, bottom=True) for x in (-3.6, -2.5)]
    b.cyl((-3.4, 2.47, -.7), (-3.4, 3.5, -.7), .13, seg=14, layer='rust', col='3a3c3e'); b.cyl((-3.4, 3.5, -.7), (-3.4, 3.6, -.7), .19, seg=14, layer='rust', col='b8442e')
    [post(b, x, z, 2.5, .05) for x in (-.6, 3.0) for z in (-1.35, 1.35)] if 0 else [b.cyl((x, .48, z), (x, 2.3 + (z > 0) * -.25, z), .045, seg=8, layer='planks', col=DK) for x in (-.6, 3.0) for z in (-1.4, 1.4)]
    with b.at(1.2, 2.2, 0, 0, 1, 5): [b.box((-2.05 + i * .41, 0, -1.7), (-1.64 + i * .41, .05, 1.8), 'fabric', ['c8503a', 'f0e4c8'][i % 2], .01, bottom=True) for i in range(10)]
    b.box((-.4, .48, .85), (2.8, 1.2, 1.4), 'planks', 'b8905c', .02); b.box((-.5, 1.2, .75), (2.9, 1.27, 1.5), 'planks', WD, .015, bottom=True)
    q = random.Random(7)
    for i in range(8): x = -.25 + i * .39; k = i % 4; b.lathe([(0, 1.27), (.09, 1.27), (.1, 1.4), (.05, 1.5), (.05, 1.56), (0, 1.56)], 'plain', q.choice(['6a9a5a', 'c8803a', '5a7a9a']), 12) if 0 else None; (b.cyl((x, 1.27, 1.1), (x, 1.47, 1.1), .08, seg=12, layer='plain', col=['b8c0c0', 'd8a03a', '7aa05a', 'c85a3a'][k]) if k % 2 == 0 else b.box((x - .11, 1.27, 1.0), (x + .11, 1.45, 1.22), 'plain', ['', 'd8b070', '', '8a6a9a'][k], .03))
    crate(b, .3, .48, -.9, .8, .6, .6, WD, 8); crate(b, 1.3, .48, -.95, .7, .5, .6, DK, -6); crate(b, .8, 1.08, -.9, .6, .45, .5, WD, 20); b.cyl((2.4, .48, -.8), (2.4, 1.3, -.8), .32, seg=18, layer='rust', col='3f6a8a'); [b.cyl((2.4, y, -.8), (2.4, y + .05, -.8), .34, seg=18, layer='rust', col='2c4a62') for y in (.7, 1.0)]
    b.box((-.3, .62, 1.41), (2.7, 1.08, 1.43), 'plain', 'f0e4c4', .004, bottom=True); text(b, 'ЛАВКА «НА ПЛАВУ»', 1.2, .74, 1.432, .27, 'plain', '8a2a20', .005)
    b.cyl((4.3, .48, 0), (4.3, 3.6, 0), .05, .03, 10, 'planks', DK); b.box((4.3, 2.95, -.01), (5.2, 3.5, .01), 'fabric', 'd8a030', .003, bottom=True); lamp(b, -1.35, 1.9, 1.3) if 0 else None; b.cyl((-1.2, 2.0, 1.0), (-1.2, 2.22, 1.0), .09, seg=12, layer=LAMP, col='ffcf80')
    b.meta = dict(box=[10.2, 4.0], light=[1.2, 1.9, 1.6]); b.done('barge')
def catwalk():
    b = B()
    for x in (-1.3, 1.3):
        for z in (-.8, .8): b.cyl((x, 0, z), (x, 4.0, z), .085, .07, 10, 'bark', '8a6a4c')
        b.cyl((x, .3, -.8), (x, 2.9, .8), .045, seg=8, layer='planks', col=DK); b.cyl((x, .3, .8), (x, 2.9, -.8), .045, seg=8, layer='planks', col=DK)
    for z in (-.8, .8): b.cyl((-1.3, 2.86, z), (1.3, 2.86, z), .07, seg=10, layer='bark', col='7a5c44'); b.cyl((-1.3, .6, z), (1.3, 2.6, z), .04, seg=8, layer='planks', col=DK) if z < 0 else None
    for i in range(12): b.box((-1.7 + i * .285, 2.93, -1.05 + (i % 3) * .03), (-1.44 + i * .285, 3.0, 1.05 - (i % 2) * .04), 'planks', [WD, shade(WD), 'b8905c', DK][i % 4], .01, bottom=True)
    for z in (-.86, .86): [b.cyl((-1.65, y, z), (1.65, y, z), .03, seg=8, layer='planks', col=WD) for y in (3.45, 3.9)]
    [b.box((x - .5, 3.05, -.93), (x + .5, 3.75, -.89), 'corrug', c, .008, bottom=True) for x, c in ((-.95, '8a7060'), (.35, '6a7a74'))]
    for s in (-1, 1): b.cyl((-.62 + s * .22, 0, 1.75), (-.62 + s * .22, 3.55, 1.0), .035, seg=8, layer='planks', col='b8905c')
    [b.cyl((-.88, .3 + i * .36, 1.75 - (.3 + i * .36) * .211), (-.36, .3 + i * .36, 1.75 - (.3 + i * .36) * .211), .026, seg=8, layer='planks', col='c8a070') for i in range(9)]
    [b.box((x, 3.0, .35), (x + .5, 3.17, .7), 'fabric', 'b0a078', .07) for x in (.1, .55)]; b.box((.32, 3.16, .36), (.82, 3.32, .7), 'fabric', 'a4946c', .07); b.cyl((1.3, 4.0, .8), (1.3, 4.6, .8), .03, seg=8, layer='planks', col=DK); b.cyl((1.3, 4.35, .8), (1.3, 4.55, .8), .08, seg=12, layer=LAMP, col='ffcf80')
    b.meta = dict(box=[2.9, 1.9], light=[1.3, 4.4, .8]); b.done('catwalk')
def m_loud():
    b = B(); b.box((-.62, 0, -.3), (.62, .06, .3), 'rust', '3a3e42', .015, bottom=True)
    for s in (1, -1):
        b.box((s * .34 - .26, .06, -.26), (s * .34 + .26, .62, .2), 'paint', '26282c', .04)
        with b.at(s * .34, .3, .2, 0, 1, 90): b.cyl((0, 0, 0), (0, .03, 0), .19, seg=24, layer='rust', col='9aa0a4'); b.lathe([(.17, .035), (.1, .015), (.05, .02), (0, .035)], 'plain', '1a1a1c', 24)
        b.cyl((s * .34, .54, .2), (s * .34, .54, .225), .045, seg=14, layer='rust', col='c8a040')
    with b.at(0, .8, -.02, 0, 1, 90): b.lathe([(.04, -.3), (.05, -.05), (.09, .12), (.2, .3), (.22, .31), (.19, .28), (.06, .1), (0, .05)], 'paint', 'c8402c', 22)
    b.cyl((0, .06, -.1), (0, .78, -.1), .03, seg=8, layer='rust', col='5a5e60'); b.meta = dict(light=[0, .5, .4]); b.done('m_loud')
def kinpole():
    b = B(); b.cyl((0, 0, 0), (0, .25, 0), 1.0, .9, 20, 'concrete', 'a09a8e'); [b.box((cos(a) * .8 - .16, .2, sin(a) * .8 - .14), (cos(a) * .8 + .16, .42, sin(a) * .8 + .14), 'concrete', ['8e887c', 'b0a89a'][i % 2], .06) for i, a in enumerate([k * pi / 4 for k in range(8)])]
    b.cyl((0, .2, 0), (0, 4.4, 0), .16, .1, 14, 'bark', '8a6a4c'); [b.cyl((0, y, 0), (0, y + .1, 0), .19, seg=14, layer='paint', col=c) for y, c in ((.9, 'b8442e'), (1.7, 'd8a838'), (2.5, '3f6a8a'), (3.3, '5a8a5a'))]
    for y, a, c, w in ((1.3, 20, 'b8442e', 1.1), (2.1, 110, 'd8a838', 1.0), (2.9, 200, '3f6a8a', .95), (3.7, 290, '5a8a5a', .85)):
        with b.at(0, y, 0, a): b.cyl((0, .18, 0), (w + .15, .18, 0), .03, seg=8, layer='planks', col=DK); b.box((.18, -.42, -.012), (w + .1, .16, .012), 'fabric', c, .004, bottom=True); b.cyl((w * .55, -.13, -.02), (w * .55, -.13, .02), .15, seg=20, layer='plain', col='f0e4c8')
    b.lathe([(0, 4.4), (.2, 4.42), (.24, 4.6), (.16, 4.82), (.05, 4.95), (0, 5.0)], 'rust', 'd8a838', 16); b.box((-.7, .42, .82), (.7, .8, .88), 'plain', 'f0e4c4', .01, bottom=True); text(b, 'ТУТ НАШИ', 0, .53, .882, .2, 'plain', '3a2a20', .004); b.meta = dict(box=[1.9, 1.9]); b.done('kinpole')
F = dict(dam=dam, barge=barge, catwalk=catwalk, m_loud=m_loud, kinpole=kinpole)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear()
    for k, f in F.items():
        if 'only' in a and k not in a: continue
        f(); print('OK', k)
    print('tris', [(sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT]); bake_and_save(a[0], 'fast' in a)
