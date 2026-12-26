# Шестнадцатый набор: пёс, лиса, медведь, птицы, будки, тела, остовы машин, развалины и молодая поросль.
# blender -b -P tools/blender/ruin.py -- C:/zombi-game/game/3d/kit16 [fast]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, random, bpy
from kit import *
import kit, props
from beasts import limb, eye, save, FUR
from street import greens
from works import stone
from buildings import ivy, leaf, text
R = random.Random(161); sin, cos, pi, U = math.sin, math.cos, math.pi, R.uniform

# ---------- звери ----------
def dog():
    c, w, dk = 'b07a44', 'ecdcc0', '4a3424'
    b = B(); limb(b, [(.6, -.42, .01, .01), (.6, -.38, .085, .1), (.59, -.24, .115, .13), (.57, -.02, .115, .13), (.56, .18, .135, .18), (.6, .33, .11, .155), (.65, .42, .07, .1), (.66, .46, .01, .02)], c, w, seg=16)
    limb(b, [(.64, -.38, .03, .03), (.7, -.47, .038, .036), (.82, -.53, .034, .034), (.93, -.49, .024, .024), (.97, -.43, .004, .004)], c, w, tip=w); limb(b, [(.66, .0, .09, .02), (.68, -.2, .1, .02), (.68, -.34, .05, .01)], dk, seg=10)

    with b.at(0, .67, .4, 0, 1, 62): b.lathe([(.118, -.022), (.126, 0), (.118, .022)], 'fabric', 'b0382c', 18)
    b.cyl((0, .56, .5), (0, .53, .515), .022, seg=10, layer='rust', col='e0c060')
    h = B(); limb(h, [(-.06, -.1, .065, .1), (.0, .0, .095, .125), (.09, .1, .09, .105), (.15, .17, .055, .07), (.17, .2, .01, .02)], c, w)
    limb(h, [(.16, .08, .01, .02), (.18, .13, .08, .08), (.165, .22, .08, .075), (.13, .3, .046, .048), (.112, .39, .036, .036), (.108, .425, .004, .006)], c, w, tip='1a1614')
    for s in (1, -1): limb(h, [(.24, .14, .024, .016), (.26, .12, .036, .014), (.19, .12, .042, .012), (.12, .14, .028, .01), (.09, .15, .004, .004)], dk, x=s * .078, lean=s * .035, seg=9)
    [h.cyl((s * .04, .195, .27), (s * .048, .198, .283), .013, .007, 8, 'paint', '0c0a08') for s in (1, -1)]; h.cyl((0, .127, .415), (0, .128, .432), .02, .012, 9, 'plain', '0c0a08'); limb(h, [(.075, .36, .018, .006), (.05, .4, .02, .006), (.02, .415, .012, .004)], 'd06a68', seg=8)
    f = B(); limb(f, [(.07, -.02, .02, .05), (.0, 0, .05, .085), (-.18, .015, .036, .046), (-.32, 0, .026, .03), (-.46, 0, .024, .026), (-.52, .025, .03, .044), (-.535, .05, .022, .026)], c, None, tip=w, seg=10)
    r = B(); limb(r, [(.07, 0, .03, .06), (.0, .0, .064, .11), (-.16, .045, .046, .066), (-.28, -.05, .028, .034), (-.36, -.09, .023, .028), (-.5, -.045, .023, .027), (-.555, -.015, .03, .044), (-.57, .02, .022, .026)], c, None, tip=w, seg=10)
    save('dog', b, h, f, r, [[0, .65, .36], [.088, .535, .24], [.088, .57, -.27]])
def fox():
    c, w, dk = 'd8702c', 'f4ead8', '2a201a'
    b = B(); limb(b, [(.36, -.32, .01, .01), (.36, -.28, .062, .075), (.36, -.16, .08, .092), (.35, .02, .08, .09), (.35, .16, .085, .11), (.38, .26, .066, .09), (.41, .32, .01, .02)], c, w, seg=14)
    limb(b, [(.4, -.28, .025, .025), (.36, -.38, .05, .05), (.3, -.52, .085, .085), (.27, -.68, .075, .075), (.28, -.8, .035, .035), (.29, -.85, .004, .004)], c, w, tip=w)
    h = B(); limb(h, [(-.04, -.06, .045, .06), (.01, .02, .07, .075), (.06, .08, .068, .066), (.05, .14, .05, .048), (.025, .21, .022, .022), (.018, .26, .014, .014), (.016, .275, .003, .003)], c, w, tip='1a1614')
    for s in (1, -1): limb(h, [(.1, .06, .026, .012), (.155, .055, .022, .01), (.21, .05, .003, .003)], dk, w, x=s * .038, lean=s * .02, seg=8)
    eye(h, .032, .066, .155, .008)
    f = B(); limb(f, [(.04, -.01, .015, .03), (0, 0, .032, .05), (-.12, .01, .022, .028), (-.24, 0, .016, .018), (-.31, 0, .016, .018), (-.33, .02, .019, .028)], c, None, tip=dk, seg=9)
    r = B(); limb(r, [(.04, 0, .018, .04), (0, 0, .04, .066), (-.1, .03, .028, .04), (-.18, -.03, .018, .022), (-.26, -.04, .015, .018), (-.33, -.01, .016, .018), (-.345, .015, .019, .028)], c, None, tip=dk, seg=9)
    save('fox', b, h, f, r, [[0, .42, .24], [.055, .335, .17], [.055, .35, -.2]])
def bear():
    c, w, dk = '6a4a34', '7e5c42', '2e211a'
    b = B(); limb(b, [(.95, -.86, .02, .03), (.94, -.78, .24, .28), (.95, -.5, .34, .38), (.92, -.05, .36, .4), (.95, .35, .35, .43), (1.0, .66, .27, .34), (1.02, .84, .12, .16), (1.02, .88, .02, .02)], c, w, seg=18); limb(b, [(1.24, .5, .05, .04), (1.36, .3, .16, .1), (1.3, .05, .08, .04)], c, seg=10); limb(b, [(1.05, -.84, .05, .05), (1.02, -.92, .05, .05), (.98, -.95, .006, .006)], c)
    h = B(); limb(h, [(-.12, -.18, .19, .24), (0, .0, .22, .24), (.05, .16, .18, .18), (.07, .22, .02, .02)], c, w)
    limb(h, [(.08, .06, .02, .04), (.1, .12, .17, .165), (.07, .26, .155, .145), (.0, .38, .085, .085), (-.03, .5, .07, .07), (-.03, .56, .05, .05), (-.03, .57, .005, .005)], c, 'a08468', tip='1a1410')
    for s in (1, -1): limb(h, [(.2, .1, .05, .03), (.27, .1, .055, .03), (.32, .1, .01, .01)], c, dk, x=s * .125, lean=s * .02, seg=9)
    eye(h, .075, .1, .385, .013)
    f = B(); limb(f, [(.2, 0, .06, .1), (0, 0, .14, .19), (-.3, .02, .115, .13), (-.6, 0, .1, .11), (-.76, .03, .115, .13), (-.83, .09, .1, .13), (-.86, .1, .04, .05)], c, None, tip=dk, seg=12)
    r = B(); limb(r, [(.2, 0, .06, .12), (0, 0, .17, .24), (-.28, .04, .13, .16), (-.55, -.02, .1, .115), (-.76, .03, .115, .13), (-.84, .09, .1, .14), (-.87, .1, .04, .05)], c, None, tip=dk, seg=12)
    [q.cyl((x, -.84, .2), (x, -.88, .29), .014, .004, 5, 'paint', 'd8ccb0') for q in (f, r) for x in (-.06, -.02, .02, .06)]
    save('bear', b, h, f, r, [[0, 1.02, .72], [.24, .86, .46], [.23, .87, -.52]])
def kennels():
    WD, RF = ['a8825a', '9a7650', 'b28c64'], ['7a4a34', '6a5a44', '8a3a2c', '3f5a4a']
    for l in range(1, 5):
        b = B(); W, D, H = .5 + l * .06, .6 + l * .07, .72 + l * .07; b.box((-W - .06, 0, -D - .06), (W + .06, .1, D + .06), 'concrete' if l > 2 else 'planks', 'a8a294' if l > 2 else '6a5440', .02)
        wall = 'brick' if l > 2 else 'planks'; wc = 'c8866a' if l > 2 else 'a8825a'
        for s in (1, -1): b.box((s * W - .03, .1, -D), (s * W + .03, H, D), wall, wc, .012)
        b.box((-W, .1, -D - .03), (W, H, -D + .03), wall, wc, .012); hw = .23
        for s in (1, -1): b.box((s * hw, .1, D - .03), (s * W, H, D + .03), wall, wc, .012)
        b.box((-hw, .62, D - .03), (hw, H, D + .03), wall, wc, .012); b.box((-hw - .04, .58, D + .02), (hw + .04, .64, D + .06), 'planks', 'e8dcc0', .01, bottom=True); [b.box((s * hw - .025, .1, D + .02), (s * hw + .025, .62, D + .055), 'planks', 'e8dcc0', .008) for s in (1, -1)]
        b.box((-W + .03, .1, -D + .03), (W - .03, .13, D - .02), 'fabric', ['5a4a38', '7a3a30', '8a3a3a', 'a8322e'][l - 1], .01); b.box((-hw, .1, D - .3), (hw, .56, D - .28), 'plain', '14110f', .001)
        T, E = H + .42, H - .06
        for s in (1, -1):
            for zz in (D, -D): b.add([(-W, H - .01, zz + s * .001), (W, H - .01, zz + s * .001), (0, T - .03, zz + s * .001)], [(0, 0, s)] * 3, [(0, 0), (1, 0), (.5, .5)], [(0, 1, 2) if s > 0 else (2, 1, 0)], wall, wc)
            n = norm((s * (T - E), W + .14, 0)); q = 6
            for i in range(q): t0, t1 = i / q, (i + 1.12) / q; x0, x1 = s * (W + .14) * t0, s * (W + .14) * t1; y0, y1 = T - (T - E) * t0 + .03, T - (T - E) * t1 + .045; V = [(x0, y0, -D - .12), (x0, y0, D + .12), (x1, y1, D + .12), (x1, y1, -D - .12)]; b.add(V, [n] * 4, [(0, 0), (1, 0), (1, .2), (0, .2)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], 'shingle' if l > 1 else 'planks', RF[l - 1]); b.add([np.array(v) - n * .03 for v in V], [-n] * 4, [(0, 0), (1, 0), (1, .2), (0, .2)], [(3, 2, 1, 0) if s > 0 else (0, 1, 2, 3)], 'planks', '5a4636')
        b.cyl((0, T + .03, -D - .14), (0, T + .03, D + .14), .035, seg=8, layer='planks', col=RF[l - 1])
        with b.at(W + .35, 0, D - .1): b.lathe([(.17, 0), (.2, .05), (.15, .09), (.13, .04), (0, .035)], 'rust' if l < 3 else 'paint', 'a8acac' if l < 3 else 'c0503c', 16)
        if l > 1: b.box((-.2, .68, D + .04), (.2, .8, D + .06), 'planks', 'f0e6d0', .01, bottom=True); b.cyl((0, .74, D + .06), (0, .74, D + .07), .035, seg=8, layer='paint', col='a83a2c'); b.cyl((-W - .45, 0, D), (-W - .45, .5, D), .04, seg=8, layer='planks', col='8a6a4c'); b.tube([(-W - .45, .45, D), (-W - .3, .12, D + .2), (-W, .04, D + .35), (-.1, .03, D + .5)], .012, 5, 'rust', '9a9e9e')
        if l > 2: b.box((.12, T - .2, -D + .1), (.32, T + .35, -D + .3), 'brick', 'b87a60', .015); b.box((.09, T + .33, -D + .07), (.35, T + .39, -D + .33), 'concrete', '9a948a', .01); [b.cyl((x, .1, D + .75), (x, .5, D + .75), .025, seg=6, layer='planks', col='e8dcc0') for x in np.arange(-W - .5, W + .55, .22)]; b.box((-W - .55, .36, D + .74), (W + .55, .4, D + .76), 'planks', 'e8dcc0', .008, bottom=True)
        if l > 3: b.lathe([(.05, T + .06), (.07, T + .12), (.02, T + .2), (.045, T + .3), (0, T + .42)], 'paint', 'e8b030', 12); [b.lathe([(.0, 0)] * 2, 'plain', WD[0], 4) for _ in ()]; greens(b, -W - .3, .05, -D + .2, .32, 9, 10, flowers=('f0a0b0', 'ffd060')); greens(b, W + .35, .05, -D + .3, .3, 10, 10, flowers=('f0a0b0', 'ffd060')); text(b, 'БОСС', 0, .69, D + .07, .12, 'paint', 'a83a2c', .01)
        b.meta = dict(box=[round(W * 2 + .3, 2), round(D * 2 + .3, 2)]); b.done('kennel' + (str(l) if l > 1 else ''))

# ---------- тела ----------
def man(b, coat, pants, skin='a89a88', arms=((-38, .5), (28, .5)), legs=(6, -10), hair='3a2e26', bone=False):
    """Лежит на спине головой к +Z: плоть без мультяшности, но и без анатомии."""
    limb(b, [(.09, -.06, .14, .09), (.11, .12, .155, .1), (.12, .32, .18, .115), (.12, .46, .17, .1), (.12, .54, .07, .06), (.12, .57, .02, .02)], coat, layer='fabric', seg=14)
    limb(b, [(.12, .54, .05, .05), (.12, .62, .05, .05), (.13, .66, .085, .09), (.13, .76, .095, .11), (.13, .85, .07, .08), (.13, .88, .01, .01)], skin, seg=12)
    if hair: limb(b, [(.15, .72, .09, .1), (.16, .82, .1, .1), (.14, .91, .05, .06), (.14, .93, .01, .01)], hair, layer='fabric', seg=10)
    for s, a in ((1, legs[0]), (-1, legs[1])):
        with b.at(s * .08, 0, -.05, 180 + a): limb(b, [(.1, -.05, .07, .08), (.1, .1, .088, .088), (.1, .42, .062, .062), (.09, .76, .045, .045), (.09, .8, .04, .04)], pants, layer='fabric', seg=10); limb(b, [(.08, .76, .045, .05), (.1, .84, .05, .07), (.17, .88, .045, .05), (.24, .88, .035, .03), (.26, .88, .005, .005)], '2a2420', seg=9)
    for s, (a, k) in ((1, arms[0]), (-1, arms[1])):
        with b.at(s * .17, 0, .45, 180 - s * a): limb(b, [(.12, -.03, .04, .05), (.11, .04, .055, .055), (.08, .28, .042, .042), (.06, .5, .034, .034)], coat, layer='fabric', seg=9); limb(b, [(.06, .48, .028, .028), (.045, .56, .038, .022), (.04, .64, .022, .014), (.04, .66, .003, .003)], skin, seg=8)
def stain(b, r, col='2e0f0c', z=.2, seed=1):
    q = random.Random(seed); n = 18; V = [(0, .012, z)] + [(cos(i * 2 * pi / n) * r * q.uniform(.7, 1.15), .012, z + sin(i * 2 * pi / n) * r * q.uniform(.7, 1.15)) for i in range(n)]; b.add(V, [(0, 1, 0)] * (n + 1), [(0, 0)] * (n + 1), [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)], 'plain', col)
def bodies():
    b = B(); stain(b, .55, seed=1); man(b, '5a6450', '3a4250'); b.box((.45, 0, .1), (.8, .22, .42), 'fabric', '6a5238', .07); b.done('body1')
    b = B(); stain(b, .45, seed=2); man(b, '8a3e34', '4a4438', arms=((80, .5), (70, .5)), legs=(24, -4), hair='6a4a2c'); b.box((-.62, 0, .55), (-.4, .05, .7), 'plain', '1c1e20', .015); b.done('body2')
    b = B(); stain(b, .5, seed=3); man(b, 'd0a83c', '2f3a48', arms=((15, .5), (140, .5)), legs=(-14, -28), hair=None); b.lathe([(0, 0)] * 2, 'plain', '000000', 3)
    with b.at(.5, 0, 1.0, 40, 1, 150): b.lathe([(.12, -.12), (.13, -.03), (.1, .05), (0, .09)], 'paint', 'e07a2a', 14)
    b.done('body3')
    b = B(); limb(b, [(.02, -1.0, .1, .03), (.1, -.85, .17, .11), (.13, -.3, .22, .15), (.15, .3, .26, .17), (.15, .7, .16, .16), (.05, .95, .1, .05), (.02, 1.0, .02, .02)], '2a2e30', layer='fabric', seg=16); b.box((-.012, .24, -.8), (.012, .33, .7), 'rust', 'b0b4b4', .004); [b.box((-.26, .02, z - .03), (.26, .2 + .1 * (z > 0), z + .03), 'fabric', '6a6e60', .02) for z in (-.55, .1, .6)]; b.done('bodybag')
    b = B(); sk = 'dcd2b8'; h = B()                             # скелет у стены: сидит
    b.lathe([(0, 0)] * 2, 'plain', sk, 3); b.tube([(0, .12, -.1), (0, .3, -.16), (0, .55, -.2), (0, .68, -.17)], .026, 7, 'paint', sk)
    for i in range(6): y = .36 + i * .055; w = .13 + .03 * sin(i * .6); b.tube([(cos(a) * w, y - .03 * sin(a), -.1 + sin(a) * .1) for a in np.linspace(-.6, pi + .6, 11)], .011, 5, 'paint', sk)
    limb(b, [(.1, -.16, .12, .05), (.13, -.08, .14, .06), (.1, -.0, .08, .04)], sk, layer='paint', seg=10)
    for s in (1, -1): b.tube([(s * .09, .1, -.05), (s * .16, .3, .3), (s * .15, .05, .66), (s * .17, .06, .8)], .024, 7, 'paint', sk); b.tube([(s * .15, .64, -.17), (s * .27, .4, -.1), (s * .24, .16, .1), (s * .22, .1, .2)], .018, 6, 'paint', sk)
    limb(b, [(.8, -.22, .02, .03), (.8, -.18, .075, .085), (.79, -.1, .08, .09), (.75, -.04, .055, .06), (.72, -.02, .04, .03), (.72, -.01, .01, .01)], sk, layer='paint', seg=12); [b.cyl((s * .032, .79, -.055), (s * .034, .79, -.025), .02, .017, 8, 'plain', '14100e') for s in (1, -1)]; b.box((-.2, .5, -.27), (.2, .7, -.21), 'fabric', '4a5a4a', .03); b.done('skelet')
    b = B(); stone(b, 0, .02, 0, .6, 3, '6a5a44'); [stone(b, .55 * cos(a), .05, .9 * sin(a), .12, i, '8a857a') for i, a in enumerate(np.linspace(0, 5.8, 11))]; b.box((-.05, 0, .88), (.05, 1.15, .96), 'planks', '7a6048', .012); b.box((-.32, .74, .9), (.32, .84, .95), 'planks', '7a6048', .012, bottom=True)
    with b.at(0, 1.13, .92, 0, 1, 14): b.lathe([(.14, -.05), (.15, .02), (.11, .1), (0, .14)], 'rust', '6a7058', 14)
    b.done('grave2')

# ---------- остовы: не чинятся и не едут ----------
RU = ['6a4a38', '7d5842', '54402f', '8a664a', '3a322c', '46403a']
def shell(b, kind, dent=0, seed=1, burnt=True, paint=None):
    """Кузов без стёкол: ржавчина и копоть пятнами, крыша может быть вмята."""
    from mathutils import noise as nz, Vector
    if kind == 'van': c = props.boxy('tmp', '8a8478', 4.9, .98, 2.15, (1.5, -1.45), .34, .75, 1.12, [(.5, 1.2), (-.75, .35), (-2.1, -.95)]); kit.OUT[:] = [q for q in kit.OUT if q[0] != 'tmp']; q = c.b
    zs = [(2.2, .60, .70), (2.16, .72, .78), (1.9, .80, .84), (1.3, .87, .865), (.85, .93, .87), (0, .94, .875), (-1.2, .95, .87), (-1.7, .95, .85), (-2.05, .92, .80), (-2.13, .78, .74)]; W = .86
    o = props.body(4.3, W, zs, .92); props.arches(o, (1.36, -1.3), .37, W); k = props.cabin(1.0, .3, -.95, -1.65, .90, 1.42, .78, .60, (.52,))
    for ob in (o, k):
        for v in ob.data.vertices:
            if dent and v.co.y > .7: d = max(0, 1 - math.hypot(v.co.x, (v.co.z + .2) / 1.7) / 1.1) * dent; v.co.y -= d * (v.co.y - .5) * .9
            v.co += Vector((nz.noise(v.co * 2.1), nz.noise(v.co * 2.3 + Vector((5, 0, 0))), nz.noise(v.co * 1.9 + Vector((0, 7, 0))))) * (.05 + dent * .05)
    i0 = len(b.p); ly = 'paint' if paint else 'rust'; b.mesh(o, lambda c, n, m: ('plain', '141210') if m == 1 else (ly, 'ffffff'), angle=40); b.mesh(k, lambda c, n, m: None if m == 1 else (ly, 'ffffff'), angle=40); M = np.linalg.inv(b.M)
    for i in range(i0, len(b.p)):                               # цвет по вершинам, плавно: по граням выходят «пиксели»
        if b.l[i] != kit.L(ly): continue
        c = (M @ np.array([*b.p[i], 1]))[:3]; v = nz.noise(Vector((c[0] * 1.7 + seed * 9, c[1] * 2.1, c[2] * 1.3))) + .5 * nz.noise(Vector((c[0] * 6, c[1] * 5 + seed, c[2] * 5))); t = min(1, max(0, (v + .75) / 1.4)); q = np.array(kit.C(RU[2])) * (1 - t) + np.array(kit.C(RU[3])) * t; so = min(1, max(0, (-v - .12) * 4)) if burnt else 0; q = q * (1 - so) + np.array(kit.C(RU[4])) * so * .8
        if paint: w = min(1, max(0, (v + .2) * 6)); q = q * (1 - w) + np.array(kit.C(paint)) * w
        b.c[i] = q.tolist()
    b.box((-.74, .34, -1.6), (.74, .4, 1.2), 'rust', '3a302a', .01, bottom=True); [b.box((x - .22, .4, z - .2), (x + .22, .52, z + .2), 'rust', '4a3c32', .03, bottom=True) or b.tube([(x - .2, .5, z - .2), (x - .2, 1.0, z - .32), (x + .2, 1.0, z - .32), (x + .2, .5, z - .2)], .018, 6, 'rust', '5a4a3c') for x in (-.36, .36) for z in (.2, -.75)]
    b.tube([(-.36 + .17 * cos(a), .92 + .15 * sin(a), .62) for a in np.linspace(0, 6.283, 13)], .014, 5, 'rust', '2a2622')
def wrecks():
    b = B()
    with b.at(0, -.24, 0, 0, 1, 1.2, 1.5): shell(b, 'sedan', .35, 1)
    stone(b, 0, 0, 0, .1, 1, '1c1a18'); stain(b, 2.6, '1a1714', 0, 5); b.meta = dict(box=[1.8, 4.3]); b.done('wr_burnt')
    b = B()
    with b.at(0, -.25, 0, 0, 1, -1, -1.5): shell(b, 'sedan', .95, 2, False, 'a8a498')
    greens(b, .3, .62, 1.3, .45, 3, 10); greens(b, -.6, .1, -2.3, .5, 4, 12); leaf(b, (-1.2, 0, .8), (.8, 0, .1), (0, .7, 0), 3); b.meta = dict(box=[1.8, 4.3]); b.done('wr_crush')
    b = B(); 
    with b.at(0, 1.42, 0, 0, 1, 2, 176): shell(b, 'sedan', .1, 3, False, '8a4a3c'); [b.__class__ and _wheel(b, sg * .74, .36, z) for sg in (1, -1) for z in (1.36, -1.3)]; b.tube([(-.1, .3, 1.9), (-.1, .28, -1.9)], .05, 7, 'rust', '4a3e34')
    stain(b, 1.1, '1c1a16', 1.6, 6); b.meta = dict(box=[1.9, 4.3]); b.done('wr_flip')
    b = B()                                                    # автобус на боку, выбитые окна
    with b.at(0, 1.2, 0, 0, 1, 0, 88):
        W, H, D = 1.2, 2.7, 4.7
        b.box((-W, -.0, -D), (W, .35, D), 'rust', '5a4a3c', .05, bottom=True)
        for sg in (1, -1):
            b.box((sg * W - .04, .35, -D), (sg * W + .04, 1.2, D), 'rust', 'a88a4a', .02, bottom=True); b.box((sg * W * .97 - .05, 2.1, -D), (sg * W * .97 + .05, H, D), 'rust', 'b09450', .03, bottom=True); [b.box((sg * W * .98 - .045, 1.2, z - .07), (sg * W * .98 + .045, 2.1, z + .07), 'rust', '8a7040', .01, bottom=True) for z in np.linspace(-D + .07, D - .07, 8)]
        b.box((-W, H - .06, -D), (W, H, D), 'rust', '9a8450', .03, bottom=True); [b.box((-W, .35, z - .05), (W, 1.1, z + .05), 'rust', 'a08448', .02, bottom=True) for z in (D, -D)]; [b.box((x - .05, 1.1, z - .05), (x + .05, H, z + .05), 'rust', '7a6440', .01, bottom=True) for x in (-W + .05, W - .05) for z in (D, -D)]
        for i in range(6):
            for x in (-.75, .75): z = -3.6 + i * 1.3; b.box((x - .36, .75, z - .22), (x + .36, .88, z + .22), 'fabric', '4a3a34', .04, bottom=True); b.box((x - .36, .85, z - .3), (x + .36, 1.5, z - .2), 'fabric', '54423a', .04, bottom=True)
        [_wheel(b, sg * 1.08, .1, z, .46) for sg in (1, -1) for z in (3.1, -2.9)]
    greens(b, 1.2, 0, 3.4, .6, 11, 14); greens(b, -1.5, 0, -2.6, .7, 12, 16); [b.box((x, 0, z), (x + .3, .02, z + .24), GLASS, '5a7078', .004) for x, z in ((1.7, .4), (1.6, 1.5), (-1.8, -.6))]; b.meta = dict(box=[2.7, 9.4]); b.done('wr_bus')
    b = B()                                                    # вертолёт: упал и остался
    with b.at(0, .1, 0, 0, 1, 7, 13):
        limb(b, [(1.1, 2.6, .05, .05), (1.1, 2.4, .5, .5), (1.2, 1.6, .9, .85), (1.3, .4, 1.0, 1.0), (1.4, -.9, .85, .85), (1.65, -2.0, .4, .4), (1.8, -3.6, .24, .24), (1.95, -5.2, .15, .16), (2.0, -5.4, .02, .02)], '5a6448', '46503a', 'rust', 22); b.box((-.75, .9, 1.35), (.75, 1.75, 2.22), 'plain', '16181a', .3, bottom=True); [b.box((s * .95, .75, -.5), (s * 1.02, 1.85, .7), 'plain', '121416', .02, bottom=True) for s in (1, -1)]
        b.add([(0, 1.9, -5.0), (0, 1.9, -5.6), (0, 3.0, -6.0), (0, 3.0, -5.6)], [(1, 0, 0)] * 4, [(0, 0)] * 4, [(0, 1, 2, 3)], 'rust', '5a6448'); b.add([(0, 1.9, -5.0), (0, 1.9, -5.6), (0, 3.0, -6.0), (0, 3.0, -5.6)], [(-1, 0, 0)] * 4, [(0, 0)] * 4, [(3, 2, 1, 0)], 'rust', '5a6448'); b.cyl((0, 2.2, -.1), (0, 2.75, -.1), .13, seg=10, layer='rust', col='5a5e60'); b.box((-.2, 2.7, -.3), (.2, 2.82, .1), 'rust', '4a4e50', .03, bottom=True)
        b.box((-.16, 2.74, -.1), (.16, 2.79, 4.6), 'rust', '3a3e40', .01, bottom=True); b.box((-3.1, 2.74, -.25), (0, 2.79, .06), 'rust', '3a3e40', .01, bottom=True); b.tube([(-1.1, .1, 1.9), (-1.1, .02, 1.5), (-1.1, .02, -1.2)], .05, 7, 'rust', '4a4e50'); text(b, '03', 1.0, 1.2, -1.2, .5, 'paint', 'e0dcc8', .02, 90)
    with b.at(2.2, .06, 2.4, 40, 1, 4): b.box((-.16, 0, -2), (.16, .05, 2), 'rust', '3a3e40', .01)
    stain(b, 3.2, '1c1a16', 0, 9); greens(b, 1.6, 0, -1.8, .6, 13, 14); b.meta = dict(box=[2.6, 6.5]); b.done('wr_heli')
    b = B()                                                    # танк с распахнутым люком: стрелять нечем
    G, G2 = '6a6e4e', '555a40'
    b.box((-1.05, .45, -2.9), (1.05, 1.15, 2.7), 'rust', G, .12, bottom=True); b.add([(-1.5, 1.15, 2.2), (1.5, 1.15, 2.2), (1.3, .7, 3.15), (-1.3, .7, 3.15)], [(0, .8, .6)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(3, 2, 1, 0)], 'rust', G)
    for s in (1, -1):
        b.box((s * 1.02, .95, -3.0), (s * 1.62, 1.2, 2.9), 'rust', G2, .04, bottom=True); [b.cyl((s * 1.08, .42, z), (s * 1.55, .42, z), .36, seg=18, layer='rust', col='5a5e4a') or b.cyl((s * 1.55, .42, z), (s * 1.58, .42, z), .14, seg=10, layer='rust', col='8a8a76') for z in np.linspace(-2.2, 2.2, 6)]
        for i in range(26): z = -2.9 + i * .23; b.box((s * 1.1, .0, z), (s * 1.58, .06, z + .18), 'rust', '4a4640', .01); b.box((s * 1.1, .8, z), (s * 1.58, .86, z + .18), 'rust', '4a4640', .01, bottom=True)
    with b.at(0, 1.18, -.2, 24): b.lathe([(1.15, 0), (1.12, .3), (.86, .62), (0, .7)], 'rust', G, 20); b.cyl((0, .34, 1.0), (0, .12, 4.3), .1, .075, 14, 'rust', G2); b.cyl((0, .13, 4.2), (0, .1, 4.5), .105, .105, 14, 'rust', '4a4e3c'); b.cyl((-.35, .62, -.2), (-.35, .8, -.2), .32, seg=16, layer='rust', col=G2); b.box((.1, .66, -.6), (.65, .78, -.05), 'rust', G2, .04)
    with b.at(-.45, 1.95, -.95, 0, 1, -70): b.cyl((0, 0, 0), (0, .06, 0), .32, seg=16, layer='rust', col=G)
    ivy(b, 0, .5, 3.0, 2.2, 1.0, 0, 14, 5); greens(b, -1.4, 0, -3.2, .6, 14, 14); greens(b, .3, 1.85, -.2, .4, 15, 9, flowers=('ffd060', 'f0f0e8')); b.meta = dict(box=[3.3, 6.2]); b.done('wr_tank')
def _wheel(b, x, y, z, r=.31):
    with b.at(x, y, z, 0, 1, 0, -90): props.tire(b, r, r * .6)

# ---------- развалины ----------
def broken(b, x0, x1, z, H, layer, col, seed, t=.24, win=()):
    """Стена с рваным верхом и проёмами: столбики по 0.5 м"""
    q = random.Random(seed); n = max(2, int(abs(x1 - x0) / .5)); w = (x1 - x0) / n; h = H * q.uniform(.5, .9)
    for i in range(n):
        h = max(.35, min(H, h + q.uniform(-.8, .75))); a = x0 + i * w; gap = [g for g in win if g[0] <= i < g[1]]; y0 = 0
        if gap: g = gap[0]; b.box((a, 0, z - t / 2), (a + w, min(h, g[2]), z + t / 2), layer, col, .015); y0 = g[3]
        if h > y0 + .15: b.box((a, y0, z - t / 2), (a + w, h, z + t / 2), layer, col, .015, bottom=y0 > 0)
def heap(b, x, z, r, seed, n=14, brick=.45):
    q = random.Random(seed); o = blob(r, seed, .3, .5, 2); M = b.M.copy(); T = np.eye(4); T[:3, 3] = (x, 0, z); b.M = M @ T; b.mesh(o, lambda c, k, m: ('gravel', 'b0a090'), angle=60); b.M = M
    for i in range(n):
        a, d = q.random() * 6.28, r * q.uniform(.1, 1.3)
        with b.at(x + cos(a) * d, max(0, .28 * r * (1 - d / r)) + .02, z + sin(a) * d, q.uniform(0, 360), 1, q.uniform(-30, 30), q.uniform(-30, 30)):
            v = q.random()
            if v < brick: b.box((-.13, -.05, -.07), (.13, .07, .07), 'brick', 'd0a090', .012, bottom=True)
            elif v < .8: s = q.uniform(.15, .45); b.box((-s, -.06, -s * .7), (s, .08, s * .7), 'concrete', 'b0aca2', .03, bottom=True)
            else: L_ = q.uniform(.6, 1.2); b.box((-L_, -.04, -.06), (L_, .04, .06), 'planks', '7a6450', .01, bottom=True)
def ruins():
    b = B()                                                    # угол кирпичного дома
    b.box((-3, -.1, -2.6), (3, .06, 2.6), 'concrete', '9a948a', .03); broken(b, -3, 3, -2.5, 3.4, 'brick', 'c89880', 3, win=((3, 5, .9, 2.2), (8, 10, .9, 2.2)))
    with b.at(-2.9, 0, 0, 90): broken(b, -2.5, 2.5, 0, 3.2, 'brick', 'c89880', 5, win=((4, 6, .9, 2.2),))
    broken(b, .8, 3, 2.5, 1.3, 'brick', 'c89880', 7); heap(b, .6, -.8, 1.7, 4, 26); heap(b, -1.6, 1.3, 1.1, 6, 14); [b.box((-2.6 + i * 1.5, 2.0 - i * .5, -2.3), (-2.45 + i * 1.5, 2.15 - i * .5, 1.2), 'planks', '5a4636', .02, bottom=True) for i in range(2)]; ivy(b, -2.7, 0, 1.0, 2.2, 2.4, 90, 22, 8); ivy(b, 1.4, 0, -2.32, 2.4, 2.2, 0, 22, 9); greens(b, 2.3, .05, 1.2, .55, 21, 14); b.meta = dict(box=[6, 5]); b.done('derel1')
    b = B()                                                    # печная труба на пожарище
    b.box((-2.6, -.1, -2.1), (2.6, .12, 2.1), 'concrete', '7a746c', .03); b.box((-.55, .1, -.5), (.55, 1.5, .4), 'brick', 'a07a68', .03); b.box((-.36, 1.45, -.36), (.36, 4.3, .24), 'brick', 'a07a68', .03); b.box((-.44, 4.25, -.44), (.44, 4.45, .32), 'brick', '8a6656', .03); b.box((-.3, .3, .38), (.3, .85, .42), 'plain', '100e0c', .01, bottom=True)
    for x, z, h in ((-2.4, -1.9, 2.2), (2.4, -1.9, 1.3), (-2.4, 1.9, .9), (2.4, 1.9, 1.8), (0, -1.9, 1.5)): b.cyl((x, 0, z), (x + .05, h, z), .11, .07, 8, 'bark', '1e1a18')
    for i in range(12):
        with b.at(U(-2, 2), .2, U(-1.6, 1.6), U(0, 360), 1, U(-14, 14)): b.box((-U(.6, 1.4), -.06, -.07), (U(.6, 1.4), .06, .07), 'bark', R.choice(['1e1a18', '2a2420', '16130f']), .015, bottom=True)
    heap(b, 1.4, .8, .8, 12, 9); b.tube([(-1.9, .55, .9), (-1.9, .95, .9), (-1.9, .95, 1.7), (-1.9, .55, 1.7)], .025, 7, 'rust', '7a5a44'); b.box((-2.0, .45, .2), (-1.2, .52, 1.7), 'rust', '6a4e3c', .01, bottom=True); greens(b, 2.2, .1, -.9, .5, 22, 12); b.meta = dict(box=[5.2, 4.2]); b.done('derel2')
    b = B()                                                    # обрушенный подъезд панельки
    for f in range(3):
        y = f * 2.7; X1 = (3.6, 2.2, .6)[f]; b.box((-3.6, y + 2.5, -2.4), (X1, y + 2.7, 1.6 - f * .8), 'concrete', 'a8a296', .04, bottom=True); broken(b, -3.6, X1, -2.4, 2.5, 'concrete', 'c4bcae', 30 + f, win=()) if f == 2 else None
        if f < 2: broken_full(b, -3.6, X1, y, -2.4, 2.5, f)
        b.box((-3.7, y, -2.4), (-3.5, y + 2.5, 1.6 - f * .8), 'concrete', 'b8b0a2', .03)
        for i in range(4): x = -3.2 + i * 1.3; (x < X1) and b.tube([(x, y + 2.6, 1.6 - f * .8), (x + .1, y + 2.5, 2.0 - f * .8), (x + .3, y + 2.1, 2.2 - f * .8)], .014, 5, 'rust', '7a5a44')
    b.box((-3.0, 2.7, -1.9), (-1.6, 3.15, -1.2), 'fabric', '6a4a42', .08); b.box((-.6, 2.7, -2.2), (.2, 4.4, -1.8), 'planks', '7a5c40', .02); b.box((-2.8, 5.4, -2.2), (-1.9, 5.9, -1.4), 'paint', 'd0ccc0', .05); heap(b, 1.6, 1.0, 2.0, 14, 34, .15); heap(b, -1.4, 2.0, 1.2, 15, 14, .15)
    with b.at(2.6, .9, 1.6, 20, 1, 28, 12): b.box((-1.4, -.1, -1.2), (1.4, .1, 1.2), 'concrete', 'b0a89c', .03, bottom=True)
    ivy(b, -3.75, 0, -.4, 2.4, 4.6, -90, 30, 16); greens(b, 3.4, 0, 2.2, .7, 23, 16); greens(b, -.2, 2.7, .3, .4, 24, 8); b.meta = dict(box=[7.4, 5]); b.done('derel3')
    b = B()                                                    # деревянный дом, сложенный временем
    b.box((-2.8, -.1, -2.2), (2.8, .15, 2.2), 'planks', '6a5846', .03); broken(b, -2.8, 2.8, -2.1, 2.6, 'siding', 'a89a86', 41, .14, win=((3, 5, .8, 2.0),))
    with b.at(2.7, 0, 0, 90): broken(b, -2.1, 2.1, 0, 2.4, 'siding', 'a89a86', 43, .14)
    with b.at(-.7, 1.05, .1, 6, 1, 0, 27):
        b.box((-2.4, 0, -2.5), (2.3, .08, 2.4), 'shingle', '6a5a50', .02, bottom=True); [b.box((x, -.12, -2.5), (x + .1, 0, 2.4), 'planks', '5a4a3c', .01, bottom=True) for x in np.arange(-2.2, 2.2, .85)]
    b.box((1.6, .15, 1.0), (2.2, .6, 1.5), 'fabric', '7a5a4a', .05); greens(b, -2.6, 0, 2.2, .7, 25, 16); greens(b, 1.2, .1, 1.7, .5, 26, 12, flowers=('d0a4f4', 'f0ece0')); ivy(b, 2.8, 0, .4, 2.2, 1.8, 90, 16, 17); b.meta = dict(box=[5.6, 4.4]); b.done('derel4')
    b = B()                                                    # баррикада: мебель, мешки, рельс
    for i in range(5): b.box((-1.9 + i * .78, 0, -.3), (-1.2 + i * .78, .26, .22), 'fabric', R.choice(['9a8a68', '8a7c5c', 'a89874']), .1); (i < 4) and b.box((-1.5 + i * .78, .24, -.26), (-.82 + i * .78, .48, .18), 'fabric', R.choice(['9a8a68', '8a7c5c', 'a89874']), .1, bottom=True)
    with b.at(1.1, .45, .2, 15, 1, 0, 20): b.box((-.7, 0, -.3), (.7, 1.0, .1), 'planks', '7a5c40', .02, bottom=True)
    for x in (-1.3, .1): b.cyl((x - .7, .1, .9), (x + .3, 1.25, -.2), .05, .02, 7, 'bark', '8a7056'); b.cyl((x + .3, .1, .9), (x - .5, 1.3, -.2), .05, .02, 7, 'bark', '8a7056')
    b.tube([(-1.9, .8, .3), (-.9, .95, .5), (.1, .75, .4), (1.0, 1.0, .5), (1.9, .8, .3)], .016, 5, 'rust', '7a7e7e'); b.meta = dict(box=[4, 1.2]); b.done('barrier')
    b = B(); P = [(2.6, .02), (2.1, .2), (1.7, .16), (1.2, -.1), (.6, -.24), (0, -.28)]; b.lathe([(r, y + .28) for r, y in P], 'gravel', '5a5048', 22); [stone(b, 2.1 * cos(a) + U(-.3, .3), .4, 2.1 * sin(a) + U(-.3, .3), U(.12, .28), i, '6a645c') for i, a in enumerate(np.linspace(0, 6, 14))]; b.meta = dict(noground=1); b.done('crater')
def broken_full(b, x0, x1, y, z, H, f):
    n = int((x1 - x0) / 1.2); w = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * w
        if i % 2: b.box((a, y, z - .1), (a + w, y + .9, z + .1), 'concrete', 'c4bcae', .015, bottom=y > 0); b.box((a, y + 2.1, z - .1), (a + w, y + H, z + .1), 'concrete', 'c4bcae', .015, bottom=True); b.box((a + .05, y + .9, z - .04), (a + w * .5, y + 2.1, z), 'planks', '8a7458', .01, bottom=True) if (i + f) % 4 == 1 else None
        else: b.box((a, y, z - .1), (a + w, y + H, z + .1), 'concrete', 'c4bcae' if (i + f) % 3 else 'a8b0a8', .015, bottom=y > 0)

# ---------- поросль ----------
def green():
    for n in (1, 2):                                           # бурьян: высокие стебли с листьями
        b = B(); q = random.Random(70 + n)
        for i in range(9):
            a, d, h = q.random() * 6.28, q.uniform(.05, .6), q.uniform(.7, 1.35); x, z = cos(a) * d, sin(a) * d; t = (x + q.uniform(-.2, .2), h, z + q.uniform(-.2, .2)); b.cyl((x, 0, z), t, .012, .006, 4, 'grass', '8a9a58', caps=False)
            for k in range(4): p = np.array([x, 0, z]) * (1 - k / 4.5) + np.array(t) * (k / 4.5); u = q.random() * 6.28; s = .34 * (1 - k * .13); leaf(b, p + (-cos(u) * s / 2, 0, -sin(u) * s / 2), (cos(u) * s, 0, sin(u) * s), (0, s * .85, 0), 2, q.choice(['9cb060', '86a050', 'b0b868']), np.tile(norm((sin(u) * .3, 1, cos(u) * .3)), (4, 1)))
            b.lathe([(0, 0)] * 2, 'plain', '000000', 3) if False else None
            with b.at(*t): b.lathe([(.0, -.02), (.04, .0), (.03, .05), (0, .08)], 'paint', ('b070c8', 'e8d070')[n - 1], 7)
        b.done(f'weed{n}')
    for n, (cell, h, c) in enumerate(((1, 2.4, 'a8c070'), (2, 1.9, '8aa858'))):   # молодое деревце
        b = B(); q = random.Random(80 + n); b.cyl((0, 0, 0), (.1, h, .05), .04, .015, 7, 'birch' if n == 0 else 'bark', 'e0d8c8' if n == 0 else '8a7460', rings=3, bend=(.06, 0, .04))
        for i in range(20):
            a, y = q.random() * 6.28, h * q.uniform(.38, 1.02); r = .75 * (1.1 - y / h * .7) * q.uniform(.4, 1); p = np.array((cos(a) * r, y, sin(a) * r)); s = q.uniform(.45, .7); f = norm((cos(a), .5, sin(a))); u = norm(np.cross((0, 1, .01), f)); v = np.cross(f, u); leaf(b, p - u * s / 2 - v * s / 2, u * s, v * s, cell, c, np.tile(norm(p - (0, h * .55, 0) + (0, .4, 0)), (4, 1))); (i % 4 == 0) and b.cyl((.05, y * .85, .02), tuple(p), .012, .005, 4, 'bark', '8a7460', caps=False)
        b.done(f'sapling{n + 1}')
    b = B()                                                    # шиповник
    greens(b, 0, 0, 0, .95, 91, 30, col=('7f9a55', '6a8a48', '93a865'), flowers=('f08aa0', 'f4b0c0', 'e86a80')); greens(b, .7, 0, .3, .6, 92, 16, flowers=('f08aa0', 'f4b0c0')); b.done('rosebush')
    b = B(); q = random.Random(95)                             # рогоз у воды
    for i in range(12):
        a, d, h = q.random() * 6.28, q.uniform(0, .5), q.uniform(1.1, 1.8); x, z = cos(a) * d, sin(a) * d; t = np.array((x + q.uniform(-.12, .12), h, z + q.uniform(-.12, .12))); b.cyl((x, 0, z), tuple(t), .012, .007, 5, 'grass', '9aa860', caps=False); (i % 2) and b.cyl(tuple(t - (0, .02, 0)), tuple(t + (0, .2, 0)), .034, .03, 8, 'fabric', '6a4228')
        u = q.random() * 6.28; w = np.array((cos(u), 0, sin(u))) * .025; e = np.array((x + sin(u) * .35, h * .8, z + cos(u) * .35)); m = np.array((x + sin(u) * .1, h * .55, z + cos(u) * .1)); o = np.array((x, 0, z))
        for s in (1, -1): b.add([o - w, o + w, m + w, m - w, e], [(0, .8, .6 * s)] * 5, [(0, 0)] * 5, [(0, 1, 2, 3), (3, 2, 4)] if s > 0 else [(3, 2, 1, 0), (4, 2, 3)], 'grass', '8a9e54')
    b.done('cattail')

if __name__ == '__main__':
    kit.OUT.clear()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    a = sys.argv[sys.argv.index('--') + 1:]
    for f in (dog, fox, bear, kennels, bodies, wrecks, ruins, green): FUR[:] = dict(dog=[1500, .05], fox=[2600, .045], bear=[420, .11]).get(f.__name__, [0, 0]); f(); print('OK', f.__name__, len(kit.OUT))
    if 'only' in a: kit.OUT[:] = [q for q in kit.OUT if q[0] in a]
    print('tris', sorted(((sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT), reverse=True)); bake_and_save(a[0], 'fast' in a)
