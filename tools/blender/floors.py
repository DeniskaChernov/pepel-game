# Верхние этажи и наряд зданий по уровням → 3d/kit7. Берёт размеры, стены и окна у готовых зданий, сами здания не переделывает.
# X_fl — этаж (ставится на высоту стен, крыша поднимается), X_up4 — нарядный фасад, X_up5 — гирлянды, стяги и мачта на крыше.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, buildings as BL, town, more, world, random
from buildings import Bld
R = random.Random(21); GOT = {}
i0, sh0, wl0 = Bld.__init__, Bld.shell, Bld.wall
def init(s, *a, **k): i0(s, *a, **k); s.nat = 1; s.front = None; GOT[s.name] = s
def shell(s, front=(), right=(), back=(), left=(), y0=0, *a, **k):
    if y0 > 1: s.nat += 1
    elif s.front is None: s.front = list(front)
    return sh0(s, front, right, back, left, y0, *a, **k)
LOW = dict(warehouse=1, hangar=1, factory=1, barn=1)      # цехам вместо этажа — световой пояс
NONE = ('church', 'gas', 'bunker')
OFFICE = ('police', 'lab', 'clinic', 'hall', 'school', 'station', 'firest', 'garage', 'shop', 'diner', 'bar')

def spread(L, step, edge=1.5): n = max(1, int((L - edge) / step)); return [L / 2 + (i - (n - 1) / 2) * step for i in range(n)]
def storey(o):
    low = o.name in LOW; H = 1.5 if low else 2.9; w, d = o.w / 2, o.d / 2; R.seed(len(o.name) * 7 + int(o.w * 10))
    s = Bld(o.name + '_fl', o.w, o.d, H, o.ext, o.ec, o.inn, o.ic, 'planks' if o.name not in LOW else 'concrete', 'b08e64', o.th, 'a9a398'); s.fr = getattr(o, 'fr', 'e8e4da'); s.b.meta = dict(walls=s.m['walls'], loot=s.m['loot'], lights=s.m['lights'], sh=H, nat=o.nat, noground=1)
    y0, y1 = (.35, 1.15) if low else (.8, 2.2); win = lambda L, st=2.5: [(c, 1.35, y0, y1, 'win') for c in spread(L, st)]
    f = win(o.w)
    if not low:
        k = min(range(len(f)), key=lambda i: abs(f[i][0] - o.w / 2)); f[k] = (f[k][0], 1.5, .12, 2.25, 'win'); x = f[k][0] - w; col = R.choice(['7f9a94', 'a86a4a', 'b8b09a', '6a7a8a']); b = s.b      # балкон
        b.box((x - 1.5, -.06, d), (x + 1.5, .1, d + 1.35), 'concrete', 'b4afa3', .03, bottom=True); [b.box((x + q, -.5, d), (x + q + .1, -.04, d + .9), 'planks', '7a5f45', .02, bottom=True) for q in (-1.3, 1.2)]
        for a, c in (((x - 1.5, .1, d + 1.27), (x + 1.5, .16, d + 1.33)), ((x - 1.5, .98, d + 1.24), (x + 1.5, 1.06, d + 1.36)), ((x - 1.5, .98, d), (x - 1.42, 1.06, d + 1.3)), ((x + 1.42, .98, d), (x + 1.5, 1.06, d + 1.3))): b.box(a, c, 'planks', '8a6a48', .015, bottom=True)
        for i in range(9): q = x - 1.4 + i * .35; b.box((q - .025, .1, d + 1.28), (q + .025, 1., d + 1.32), 'planks', 'e0dccf', .006)
        for sx in (-1.46, 1.44): [b.box((x + sx, .1, d + .2 + i * .25), (x + sx + .03, 1., d + .24 + i * .25), 'planks', 'e0dccf', .006) for i in range(5)]
        with b.at(x - 1.05, .1, d + 1.): pot(b, col)
    s.shell(f, win(o.d), win(o.w), win(o.d))
    if low: s.b.done(s.name); return
    out, s.b = s.b, B(); s.b.meta = dict(noground=1)      # начинка отдельной деталью: рисуется, только когда герой на этаже
    big = o.w >= 9; pz = -.2
    if big: s.wall((-w, pz), (w, pz), [(o.w * .3, .95, 0, 2.1, 'hole'), (o.w * .72, .95, 0, 2.1, 'hole')], inner=True, th=.14); s.wall((.3, -d + .24), (.3, pz), [], inner=True, th=.14)
    for i in range(11): s.b.box((-w + .3, i * .2 + .06, -d + 3. - i * .24), (-w + 1.35, i * .2 + .26, -d + 3.26 - i * .24), 'planks', '9a7a54', .012)      # лестница выше
    s.solid(-w + .3, -d + .3, -w + 1.35, -d + 3.2); s.b.box((-w + 1.35, .06, -d + .3), (-w + 1.42, 1.0, -d + 3.2), 'planks', '7a5a3a', .012)
    if o.name == 'barracks': [s.put(BL.bed, x, z, r, 'home' if x > 5 else None, metal=True) for x in (-4.4, -1.6, 1.8, 4., 6.2) for z, r in ((d - 1.4, 180),)]; [s.put(BL.bed, x, -d + 1.4, 0, metal=True) for x in (2., 4.2, 6.2)]; s.put(BL.locker, -1.4, -d + .6, 0, 'tools')
    elif o.name in OFFICE:
        for x in ([-w * .5, w * .1, w * .62] if big else [0]): s.put(BL.desk, x, d - 1.5, 180, 'cash' if x > 2 else None); s.put(BL.chair, x, d - .75, 0)
        s.put(BL.shelf, -w * .3, -d + .55, 0, 'tools'); s.put(BL.locker, w * .55, -d + .6, 0, 'home'); s.put(BL.table, w * .5, -d * .42 if big else 0, 0); s.put(BL.wardrobe, w - .6, d * .45, 270, 'home')
    else:
        s.put(BL.sofa, -w * .45, d - .8, 180, col=R.choice(['56684a', '7a5a3a', '5a4a6a', '8a4a3a'])); s.put(BL.table, -w * .45, d - 2., 0, w=1.1, d=.6, h=.45); s.put(BL.wardrobe, w - .6, d * .5, 270, 'home')
        s.put(BL.bed, w * .5, -d + 1.35, 0, 'home', col=R.choice(['6b7a8a', '7a4a42', '5a6a4a']));
        if big: s.put(BL.bed, w * .84, -d + 1.35, 0); s.put(BL.kitchen, w * .3, pz + .45, 0, 'food'); s.put(BL.desk, -w * .28, -d + .8, 0, 'cash')
    BL.rug(s, -w * .4, d * .5, 2.4, 1.6, R.choice(['7a4a42', '4a5a6a', '6a4438'])); s.lamp(0, d * .5); s.lamp(w * .5, -d * .5); s.clutter(5, 9); s.b.done(o.name + '_fi'); out.done(s.name)
def pot(b, col='a5603f', k=1.):
    b.lathe([(.12 * k, 0), (.17 * k, .26 * k), (.19 * k, .28 * k), (.15 * k, .28 * k)], 'paint', col, 12); b.cyl((0, .22 * k, 0), (0, .25 * k, 0), .15 * k, seg=10, layer='gravel', col='5a4636')
    for i in range(7): a = i * .9; BL.leaf(b, (math.cos(a) * .1 - .22, .2 * k, math.sin(a) * .1), (.44 * k, 0, .1 * math.sin(a)), (.08 * math.cos(a), .5 * k, .08 * math.sin(a)), 2)
def blooms(b, x0, x1, y, z, n):
    for i in range(n): x = R.uniform(x0, x1); q = R.uniform(.05, .16); b.cyl((x, y, z + R.uniform(-.06, .06)), (x + .01, y + q, z + R.uniform(-.04, .08)), .034, .02, 6, 'paint', R.choice(['e0704a', 'e8c04a', 'd86a8a', 'f0ece0', '9a7ad0']))
def dress(o):
    w, d = o.w / 2, o.d / 2; b, c = B(), B(); b.meta = {'with': []}; c.meta = {'noground': 1}; dx, dz, dw = o.m['doors'][0]; R.seed(4)
    for c0, w_, z0, z1, k in o.front:      # ящики с цветами под окнами
        x = c0 - w
        if k not in ('win', 'broken', 'shop', 'bars') or z0 < .3: continue
        b.box((x - w_ / 2, z0 - .3, d + .02), (x + w_ / 2, z0 - .08, d + .32), 'planks', '8a5f3e', .02, bottom=True); blooms(b, x - w_ / 2 + .06, x + w_ / 2 - .06, z0 - .1, d + .17, int(w_ * 7)); [BL.leaf(b, (x - w_ / 2 + j * .3, z0 - .16, d + .2 + .04 * (j % 2)), (.4, 0, 0), (0, .3, .03), 2) for j in range(int(w_ / .3))]
    top = o.h - .25
    if abs(dz) > d - .4:
        sg = 1 if dz > 0 else -1
        with b.at(dx, 0, d * sg, 0 if sg > 0 else 180):      # козырёк, фонари, кадки, дорожка
            y = min(2.75, top)
            for i in range(6): b.patch((-dw / 2 - .5 + i * (dw + 1) / 6, y - .35, 1.15), ((dw + 1) / 6, 0, 0), (0, .45, -1.1), 'fabric', ('c2603a', 'efe6d2')[i % 2], 1, both=True)
            b.cyl((-dw / 2 - .5, y - .35, 1.15), (dw / 2 + .5, y - .35, 1.15), .025, seg=6, layer='paint', col='4a4d50')
            for q in (-1, 1):
                with b.at(q * (dw / 2 + .55), 0, .55): pot(b, 'a5603f', 1.5)
                b.box((q * (dw / 2 + .32) - .07, 1.75, .03), (q * (dw / 2 + .32) + .07, 2.02, .2), 'paint', '3a3d40', .02, bottom=True); b.cyl((q * (dw / 2 + .32), 1.6, .13), (q * (dw / 2 + .32), 1.76, .13), .06, .075, 8, LAMP, 'ffc878')
            for i in range(5): b.box((-dw / 2 + .05, .02, .85 + i * .5), (dw / 2 - .05, .06, 1.27 + i * .5), 'slabs', 'c8c0b0', .02)
    for q in (-1, 1):      # клумбы за штакетником по углам фасада
        x0 = q * (w - .9); 
        if abs(x0 - dx) < dw / 2 + 1.2: continue
        b.box((x0 - .9, 0, d + .35), (x0 + .9, .14, d + 1.15), 'gravel', '6a5442', .05); blooms(b, x0 - .8, x0 + .8, .14, d + .75, 14); [BL.leaf(b, (x0 - .85 + j * .28, .08, d + .55 + .2 * (j % 3)), (.42, 0, 0), (0, .36, .04), 2) for j in range(6)]
        for i in range(8): b.box((x0 - .92 + i * .26 - .045, 0, d + 1.22), (x0 - .92 + i * .26 + .045, .5, d + 1.25), 'planks', 'f0ece0', .01)
        b.box((x0 - .97, .3, d + 1.19), (x0 + .97, .36, d + 1.22), 'planks', 'f0ece0', .008, bottom=True)
    for sx in (-1, 1): [b.box((sx * w - .11 + .02 * sx, .2 + i * .42, d - .1), (sx * w + .11 + .02 * sx, .56 + i * .42, d + .06), 'concrete', 'ded8c8', .025) for i in range(int((o.h - .3) / .42))]      # рустовка углов
    b.done(o.name + '_up4')
    y = o.h; e = .55      # высшая отделка: огни по карнизу, стяги, мачта
    for a, q in (((-w - e, d + e), (w + e, d + e)), ((w + e, d + e), (w + e, -d - e)), ((-w - e, -d - e), (-w - e, d + e))):
        L = math.hypot(q[0] - a[0], q[1] - a[1]); n = int(L / .8); P = [(a[0] + (q[0] - a[0]) * i / n, y - .1 - .13 * (i % 2), a[1] + (q[1] - a[1]) * i / n) for i in range(n + 1)]
        c.tube(P, .012, 4, 'paint', '2a2c2e'); [c.cyl((p[0], p[1] - .13, p[2]), (p[0], p[1] - .02, p[2]), .055, .03, 6, LAMP, ('ffd27a', 'ff9a5a', 'ffe9b0')[i % 3]) for i, p in enumerate(P)]
    for sx in (-1, 1):
        X = sx * (w - .55); c.cyl((X - .42, y - .3, d + .22), (X + .42, y - .3, d + .22), .03, seg=6, layer='paint', col='d8a84a'); c.patch((X - .36, y - 2.3, d + .2), (.72, 0, 0), (0, 2., .02), 'fabric', 'b8432e', 1.4, both=True); c.patch((X - .3, y - 1.65, d + .235), (.6, 0, 0), (0, .6, .01), 'fabric', 'e8b04a', 1, both=True); c.box((X - .36, y - 2.36, d + .19), (X + .36, y - 2.3, d + .24), 'paint', 'd8a84a', .01, bottom=True)
    X, Z = -w + .5, -d + .5; c.cyl((X, y - .3, Z), (X, y + 5.4, Z), .06, .025, 8, 'paint', 'c8ccce'); c.cyl((X, y + 5.4, Z), (X, y + 5.55, Z), .07, seg=8, layer=RED, col='ff5a40'); [c.cyl((X - .7 + i * .12, y + 3.2 + i * .5, Z), (X + .7 - i * .12, y + 3.2 + i * .5, Z), .018, seg=5, layer='paint', col='c8ccce') for i in range(4)]
    with c.at(X, y + 2.6, Z + .15, 20, 1, 62): c.lathe([(.05, 0), (.35, .08), (.55, .24), (.53, .25), (.33, .11), (.02, .04)], 'paint', 'e4e6e2', 16)
    c.done(o.name + '_up5')
def scaffold():
    b = B(); b.meta = dict(noground=1); st = ('paint', '9aa0a2')
    for x in (-1.2, 1.2):
        for z in (-.35, .45): b.cyl((x, 0, z), (x, 2.24, z), .032, seg=8, layer=st[0], col=st[1])
        b.cyl((x, 1.05, -.35), (x, 1.05, .45), .022, seg=6, layer=st[0], col=st[1]); b.cyl((x, 2.05, -.35), (x, 2.05, .45), .022, seg=6, layer=st[0], col=st[1])
    for y in (.5, 1.05, 2.05): b.cyl((-1.2, y, .45), (1.2, y, .45), .022, seg=6, layer=st[0], col='b8863a' if y < 2 else st[1])
    b.cyl((-1.2, .1, .47), (1.2, 2., .47), .018, seg=6, layer=st[0], col=st[1])
    for i in range(3): b.box((-1.28, 2.08, -.34 + i * .27), (1.28 - .06 * (i % 2), 2.13, -.1 + i * .27), 'planks', ('b08e64', 'a07a50', 'b89a70')[i], .01, bottom=True)
    b.done('scaf'); b = B(); b.r = 1.1
    for l in range(4):
        for i in range(4 - l // 2):
            for j in range(3): x, y, z = -.7 + i * .29 + l * .03, l * .14, -.35 + j * .17 + (l % 2) * .03; b.box((x, y, z), (x + .26, y + .125, z + .14), 'brick' if 0 else 'paint', R.choice(['a5563c', 'b0604a', '96482f']), .012, bottom=l > 0)
    for i in range(6): b.box((-.8 + R.uniform(-.05, .05), .02 + i * .06, .5 + (i % 3) * .2), (1.1 + R.uniform(-.1, .1), .07 + i * .06, .67 + (i % 3) * .2), 'planks', R.choice(['b08e64', 'c0a074']), .01, bottom=True)
    b.lathe([(.34, 0), (.4, .3), (.44, .62), (.41, .62), (.37, .3), (.3, .08)], 'paint', '4a5054', 16); b.done('scaf_pile')
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; Bld.__init__, Bld.shell = init, shell
    BL.all_buildings(); town.hall(); town.barracks(); town.factory(); town.laboratory(); more.houses(); world.houses(); Bld.__init__, Bld.shell = i0, sh0; kit.OUT.clear()
    for n, o in GOT.items():
        if n not in NONE: storey(o)
        dress(o)
    scaffold(); print('OK', len(GOT), [(n, o.nat) for n, o in GOT.items() if o.nat > 1], 'tris', sum(len(f) - 2 for _, b in kit.OUT for f in b.f)); bake_and_save(a[0], 'fast' in a)
