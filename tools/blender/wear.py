# Набор kit17: снаряжение людей и примет мертвецов. Координаты — позиция покоя мужской модели минус её кость (REF), в игре детали
# сливаются в одну сетку на скелете (Actor.outfit в js/anim.js), поэтому стоят один вызов отрисовки на человека.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
P0 = dict(pelvis=(0, .972, .006), spine_03=(0, 1.189, -.025), neck_01=(0, 1.541, .014), head=(0, 1.64, .047), calf_l=(.152, .519, .03), thigh_l=(.1, .95, .02), upperarm_l=(.205, 1.436, .021), lowerarm_l=(.376, 1.238, .019), hand_l=(.512, 1.109, .211))
def part(name, bone, fn, side=1):
    b = B(); p = np.array(P0[bone.replace('_r', '_l')], float); p[0] *= side
    with b.at(*(-p)): fn(b)
    b.meta = dict(bone=bone, noground=1); b.done('o_' + name)
def strap(b, P, C_, w, t, layer, col, close=False):
    """Ремень по точкам P: C_ — ось, от которой наружу; w — ширина вдоль up, t — толщина."""
    P = [np.array(p, float) for p in P]; n = len(P); R = []
    for i, p in enumerate(P):
        a, c = P[(i - 1) % n if close else max(0, i - 1)], P[(i + 1) % n if close else min(n - 1, i + 1)]; d = norm(c - a); q = p - np.array(C_(p) if callable(C_) else C_, float); o = norm(q - d * (q @ d)); u = np.cross(d, o); R.append((p, o, u))
    V, N, F = [], [], []; m = n if close else n - 1
    for i in range(m):
        (p, o, u), (p2, o2, u2) = R[i], R[(i + 1) % n]
        for q in ((p + o * t + u * w, p + o * t - u * w, p2 + o2 * t - u2 * w, p2 + o2 * t + u2 * w, o, o2), (p + o * t + u * w, p2 + o2 * t + u2 * w, p2 + u2 * w, p + u * w, u, u2), (p + o * t - u * w, p - u * w, p2 - u2 * w, p2 + o2 * t - u2 * w, -u, -u2)):
            a = np.cross(q[1] - q[0], q[2] - q[0]); k = len(V); V += q[:4]; e = [q[4], q[4], q[5], q[5]] if q[4] is o else [q[4], q[5], q[5], q[4]]; N += e; F.append((k, k + 1, k + 2, k + 3) if a @ (q[4] + q[5]) > 0 else (k + 3, k + 2, k + 1, k))
    b.add(V, N, [(0, 0), (0, .1), (.1, .1), (.1, 0)] * (len(V) // 4), F, layer, col)
def ring(cx, y, cz, rx, rz, n=26, tilt=0, tz=0): return [(cx + math.cos(a) * rx, y + math.cos(a) * rx * tilt + math.sin(a) * rz * tz, cz + math.sin(a) * rz) for a in [i / n * 2 * math.pi for i in range(n)]]
def pouch(b, x, y, z, a, w=.045, h=.075, d=.035, col='5a5238', flap='4a4430'):
    with b.at(x, y, z, a): b.box((-w, -h, 0), (w, h * .55, d), 'fabric', col, .012, bottom=True); b.box((-w - .003, h * .1, -.002), (w + .003, h * .62, d + .007), 'fabric', flap, .01, bottom=True); b.cyl((0, h * .22, d + .004), (0, h * .22, d + .012), .008, seg=8, layer='rust', col='c0b890')
def on(a, y, rx=.2, rz=.152, cz=.034): return math.sin(a) * rx, y, cz + math.cos(a) * rz, math.degrees(math.atan2(math.sin(a) / rx, math.cos(a) / rz))
def belt(b, pk=((.55, .046, '5a5238'), (-.5, .046, '5a5238'), (1.35, .055, '4c4a40'), (-2.3, .06, '4a4238')), kn=True):
    y = 1.0; strap(b, ring(0, y, .034, .193, .146), (0, y, .034), .026, .012, 'fabric', '3a2c1e', True); b.box((-.03, y - .026, .18), (.03, y + .026, .196), 'rust', 'b8b09a', .006, bottom=True); b.box((-.018, y - .014, .19), (.018, y + .014, .2), 'plain', '1e1a16', .003, bottom=True)
    for a, w, c in pk: x, yy, z, r = on(a, y - .02); pouch(b, x, yy, z, r, w, .07, .036, c)
    if kn:
        x, yy, z, r = on(2.0, y - .02)
        with b.at(x, yy, z, r, 1, 0, 8): b.box((-.02, -.2, 0), (.02, .02, .022), 'fabric', '2a2018', .008, bottom=True); b.cyl((0, .02, .012), (0, .13, .012), .015, .013, 9, 'planks', '6a4a30'); b.box((-.026, .012, .0), (.026, .026, .024), 'rust', 'a0a4a4', .004, bottom=True)
def flask(b):
    belt(b, ((.6, .044, '4a4c3a'), (-.6, .05, '6a4a34')), False); x, y, z, r = on(-1.45, .98)
    with b.at(x, y - .09, z, r): b.lathe([(0, .0), (.045, .0), (.052, .02), (.052, .1), (.03, .125), (.018, .13), (.018, .15), (0, .15)], 'paint', '4e5a3c', 14)
def holster(b):
    x, z = .213, .04; strap(b, ring(.12, .80, .034, .108, .106, 18), (.12, .80, .034), .014, .008, 'fabric', '2a2622', True); strap(b, ring(.125, .70, .034, .104, .102, 18), (.125, .70, .034), .014, .008, 'fabric', '2a2622', True); strap(b, [(.2, .99, .05), (.222, .9, .05), (.226, .84, .05)], (.1, .9, .04), .018, .008, 'fabric', '2a2622')
    b.box((x, .68, z - .04), (x + .032, .85, z + .045), 'fabric', '33291f', .012, bottom=True); b.box((x + .004, .84, z - .03), (x + .026, .9, z + .012), 'plain', '1c1c1e', .008, bottom=True); b.box((x + .006, .845, z + .0), (x + .024, .868, z + .045), 'rust', '6a6e70', .004, bottom=True)
def knee(sg):
    def f(b):
        cx = .152 * sg; b.add(*dome(cx, .525, .098, .058, .085, .034), 'plain', '26282a')
        for y in (.57, .478): strap(b, ring(cx, y, .022, .08, .086, 18), (cx, y, .022), .011, .006, 'fabric', '1e1e20', True)
        [b.cyl((cx + x, .525 + y, .125 - abs(x) * .3), (cx + x, .525 + y, .134 - abs(x) * .3), .007, seg=7, layer='rust', col='9a9e9e') for x in (-.032, .032) for y in (-.045, .045)]
    return f
def dome(cx, cy, cz, rx, ry, rz, n=9):
    P, N, UV, F = [], [], [], []
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n * 2 - 1, j / n * 2 - 1; q = max(0, 1 - (u * u) ** 1.6 * .9 - (v * v) ** 1.6 * .9) ** .5; P.append((cx + u * rx, cy + v * ry, cz + q * rz)); N.append(norm((u * .9, v * .7, .7))); UV.append((i / n * .1, j / n * .1))
    W = n + 1; return P, N, UV, [(j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i) for j in range(n) for i in range(n)]
def scarf(col, c2):
    def f(b):
        r = random.Random(5)
        for k, (y, rx, rz, t) in enumerate(((1.50, .105, .1, .034), (1.535, .094, .092, .031), (1.565, .083, .084, .025))):
            P = [np.array(p) + (0, r.uniform(-.007, .007), .018 * max(0, math.sin(i / 20 * 6.283))) for i, p in enumerate(ring(0, y, .024, rx, rz, 20, .06 * (-1) ** k))]; P.append(P[0]); b.tube(P, t, 9, 'fabric', col if k != 1 else c2)
        strap(b, [(.055, 1.5, .135), (.07, 1.42, .165), (.072, 1.33, .178), (.066, 1.24, .182)], (.06, 1.36, 0), .036, .014, 'fabric', col); [b.cyl((.036 + i * .012, 1.245, .188), (.036 + i * .012, 1.212, .19), .003, seg=4, layer='fabric', col=c2) for i in range(6)]
    return f
def bandol(b):
    P = ring(0, 1.29, .032, .19, .152, 30, -.75); strap(b, P, lambda p: (0, p[1], .032), .024, .01, 'fabric', '4a3524', True)
    for i in range(16, 29):
        i %= 30; p = np.array(P[(29 - i + 8) % 30]); o = norm((p[0], 0, p[2] - .032)); q = p + o * .018; b.cyl(q - (0, .028, 0), q + (0, .012, 0), .0085, seg=7, layer='paint', col='a83226'); b.cyl(q + (0, .012, 0), q + (0, .026, 0), .009, seg=7, layer='rust', col='d0a850')
def rig(b):
    C0 = lambda p: (0, p[1], .032)
    strap(b, ring(0, 1.2, .034, .192, .15), C0, .05, .012, 'fabric', '4a4c3a', True)
    for sg in (1, -1): strap(b, [(sg * .1, 1.2, .185), (sg * .115, 1.34, .182), (sg * .122, 1.43, .13), (sg * .12, 1.475, .05), (sg * .11, 1.44, -.05), (sg * .09, 1.33, -.105), (sg * .05, 1.2, -.12)], (sg * .05, 1.32, .03), .021, .011, 'fabric', '3c3e30')
    for x in (-.105, -.035, .035, .105): b.box((x - .031, 1.14, .176 - abs(x) * .22), (x + .031, 1.265, .222 - abs(x) * .22), 'fabric', '565840', .01, bottom=True); b.box((x - .022, 1.255, .184 - abs(x) * .22), (x + .022, 1.288, .212 - abs(x) * .22), 'plain', '1c1d1e', .004, bottom=True)
    b.box((.09, 1.345, .168), (.142, 1.44, .2), 'plain', '1a1c1e', .008, bottom=True); b.cyl((.13, 1.44, .184), (.136, 1.6, .18), .0045, seg=6, layer='plain', col='101112'); b.box((.1, 1.375, .2), (.132, 1.4, .203), LAMP, '9fd0a8', .001)
    b.cyl((-.115, 1.36, .19), (-.115, 1.44, .19), .014, seg=9, layer='plain', col='26282a'); b.cyl((-.115, 1.44, .19), (-.115, 1.455, .19), .019, seg=9, layer='rust', col='9a9e9e')
def pad(b):
    for i, (y, w) in enumerate(((1.50, .066), (1.455, .075), (1.405, .078))):
        P = [(.2 + math.sin(a) * w + .015 * i, y + math.cos(a) * .012, .021 + -math.cos(a) * w) for a in np.linspace(.1, 3.04, 9)]; strap(b, P, (.17, y, .021), .032, .014, 'plain', '202224')
    for a in (.7, 1.57, 2.4): d = np.array((math.sin(a), .35, -math.cos(a))); p = np.array((.2, 1.475, .021)) + d * .07; b.cyl(p, p + norm(d) * .055, .012, .001, 8, 'rust', 'b8b0a0')
    strap(b, [(.2, 1.44, .1), (.08, 1.4, .165), (-.06, 1.33, .19), (-.17, 1.25, .11)], (0, 1.33, .03), .014, .008, 'fabric', '3a2c1e')
def wrap(col, blood):
    def f(b):
        a, c = np.array((.40, 1.215, .05)), np.array((.488, 1.135, .175)); d = c - a; h = norm(np.cross(d, (0, 1, 0))); u = norm(np.cross(h, d)); P = []
        for i in range(66): w = i / 65; t = w * 2 * math.pi * 6.5; r = .05 - .011 * w; P.append(a + d * w + h * math.cos(t) * r + u * math.sin(t) * r)
        strap(b, P, lambda p: a + d * max(0, min(1, (p - a) @ d / (d @ d))), .0125, .007, 'fabric', col)
        if blood: m = a + d * .4 + u * .05; b.cyl(m - u * .012, m + u * .009, .024, .02, 9, 'fabric', '6a1410')
    return f
def gasmask(b):
    b.add(*dome(0, 1.70, .148, .066, .1, .052, 11), 'plain', '22241f')
    for sg in (1, -1):
        b.cyl((sg * .034, 1.735, .165), (sg * .04, 1.737, .206), .029, .027, 14, 'plain', '14150f'); b.cyl((sg * .04, 1.737, .204), (sg * .0405, 1.737, .209), .023, .022, 14, GLASS, '3a4a40')
        strap(b, [(sg * .06, 1.73, .165), (sg * .096, 1.735, .09), (sg * .098, 1.74, .02), (sg * .05, 1.745, -.045), (0, 1.747, -.055)], (0, 1.735, .05), .009, .005, 'fabric', '1c1c1a')
    b.cyl((0, 1.655, .185), (0, 1.642, .232), .03, .034, 14, 'rust', '6a6e5c'); b.cyl((0, 1.642, .232), (0, 1.634, .262), .038, .038, 14, 'paint', '55603c'); b.cyl((0, 1.634, .262), (0, 1.633, .266), .03, .03, 14, 'plain', '14150f')
def goggles(b):
    strap(b, ring(0, 1.80, .055, .1, .112, 22, 0, .12), (0, 1.8, .055), .014, .006, 'fabric', '3a2c1e', True)
    for sg in (1, -1): b.cyl((sg * .036, 1.812, .155), (sg * .039, 1.824, .186), .031, .028, 14, 'rust', '8a7a5a'); b.cyl((sg * .039, 1.824, .185), (sg * .0393, 1.8255, .189), .023, .022, 14, GLASS, 'c8863a')
def bandana(col):
    def f(b):
        n = 14; P, N, UV, F = [], [], [], []
        for j, (y, r, k) in enumerate(((1.715, .083, .1), (1.68, .088, .106), (1.64, .084, .098), (1.595, .07, .078), (1.555, .04, .05))):
            for i in range(n + 1): a = (i / n - .5) * 2.7; x, z = math.sin(a) * r, .055 + math.cos(a) * k; P.append((x, y + (0 if j < 4 else abs(a) * .03), z + .008 + .003 * math.sin(i * 2.1 + j))); N.append(norm((math.sin(a), -.15 * j, math.cos(a)))); UV.append((i * .03, j * .05))
        W = n + 1; F = [(j * W + i, (j + 1) * W + i, (j + 1) * W + i + 1, j * W + i + 1) for j in range(4) for i in range(n)]; b.add(P, N, UV, F, 'fabric', col); b.box((-.02, 1.695, -.058), (.02, 1.725, -.04), 'fabric', col, .006, bottom=True)
    return f
def tools_(b):
    belt(b, ((-.55, .055, '6a4a2c'), (.5, .05, '6a4a2c')), False); x, y, z, r = on(1.4, .96)
    with b.at(x, y, z + .01, r, 1, 0, 6): b.cyl((0, -.19, .014), (0, .05, .014), .012, seg=8, layer='planks', col='8a6a44'); b.box((-.05, .04, 0), (.04, .072, .03), 'rust', '8a8e90', .006, bottom=True)
    x, y, z, r = on(-1.5, .95)
    with b.at(x, y, z, r): b.lathe([(.022, -.02), (.045, -.02), (.045, .025), (.022, .025), (.022, -.02)], 'paint', 'c8a030', 16)
def bedroll(b):
    b.cyl((-.17, 1.03, -.17), (.17, 1.03, -.17), .066, seg=16, layer='fabric', col='55603c'); [b.cyl((x - .013, 1.03, -.17), (x + .013, 1.03, -.17), .07, seg=16, layer='fabric', col='2a2620') for x in (-.1, .1)]
    for sg in (1, -1): b.cyl((sg * .17, 1.03, -.17), (sg * .173, 1.03, -.17), .04, seg=12, layer='fabric', col='3c4430')
# --- приметы мертвецов
def stuck(b): b.tube([(-.05, 1.36, .19), (-.09, 1.4, .33), (-.1, 1.41, .52)], .014, 8, 'rust', '8a7a68'); b.tube([(-.03, 1.33, -.09), (.0, 1.30, -.26)], .013, 8, 'rust', '8a7a68'); b.cyl((-.052, 1.363, .165), (-.055, 1.365, .186), .034, .026, 9, 'fabric', '4a0c0a')
def arrows(b):
    for x, y, z, d in ((.07, 1.36, -.09, (.12, .1, -.5)), (-.06, 1.27, -.1, (-.2, .02, -.5)), (.12, 1.3, .15, (.3, .15, .42))):
        a = np.array((x, y, z)); e = a + np.array(d); b.cyl(a, e, .006, seg=6, layer='planks', col='c0a878'); n = norm(e - a); [b.box(e - n * .09 - np.array(q), e - n * .01 + np.array(q), 'fabric', 'c83a2a', .001, bottom=True) for q in ((.016, .001, .001), (.001, .016, .001))]
def ribs(b):
    b.add(*dome(.06, 1.29, .145, .085, .09, .03, 8), 'fabric', '3a0a08')
    for i in range(5): y = 1.35 - i * .032; b.tube([(.0, y + .012, .178), (.05, y + .004, .19), (.1, y - .01, .172), (.135, y - .022, .13)], .0085, 6, 'plain', 'd8ccb0')
def tie(b): b.box((-.02, 1.475, .125), (.02, 1.505, .15), 'fabric', '7a2420', .008, bottom=True); strap(b, [(0, 1.48, .142), (.012, 1.4, .176), (.03, 1.31, .186), (.02, 1.22, .19)], (0, 1.35, .02), .027, .006, 'fabric', '8a2a24')
def badge(b): strap(b, [(-.07, 1.5, .1), (-.04, 1.38, .178), (0, 1.28, .19), (.04, 1.38, .178), (.07, 1.5, .1)], (0, 1.38, .0), .007, .004, 'fabric', '2a5a9a'); b.box((-.032, 1.18, .186), (.032, 1.275, .194), 'plain', 'e4e4de', .003, bottom=True); b.box((-.025, 1.235, .193), (.005, 1.265, .196), 'plain', '6a5a4a', .001, bottom=True)
def cuffs(b): b.cyl((.488, 1.128, .182), (.5, 1.118, .2), .043, seg=12, layer='rust', col='a0a4a4'); [b.cyl((.512, 1.085 - i * .028, .2), (.512, 1.066 - i * .028, .2), .011 - .003 * (i % 2), seg=7, layer='rust', col='8a8e90') for i in range(9)]

if __name__ == '__main__':
    part('belt', 'pelvis', belt); part('flask', 'pelvis', flask); part('tools', 'pelvis', tools_); part('bedroll', 'pelvis', bedroll); part('holster', 'thigh_l', holster)
    part('knee_l', 'calf_l', knee(1)); part('knee_r', 'calf_r', knee(-1), -1); part('scarf', 'neck_01', scarf('8a3a30', '6a2a24')); part('scarf2', 'neck_01', scarf('5a6a4a', '46543a')); part('bandol', 'spine_03', bandol); part('rig', 'spine_03', rig)
    part('pad', 'upperarm_l', pad); part('wrap', 'lowerarm_l', wrap('d8d0bc', False)); part('bloody', 'lowerarm_l', wrap('c8bca4', True)); part('gasmask', 'head', gasmask); part('goggles', 'head', goggles); part('bandana', 'head', bandana('9a2f28')); part('bandana2', 'head', bandana('2c3034'))
    part('stuck', 'spine_03', stuck); part('arrows', 'spine_03', arrows); part('ribs', 'spine_03', ribs); part('tie', 'spine_03', tie); part('badge', 'spine_03', badge); part('cuffs', 'hand_l', cuffs)
    import sys as _s; a = _s.argv[_s.argv.index('--') + 1:]; bake_and_save(a[0], 'fast' in a)
