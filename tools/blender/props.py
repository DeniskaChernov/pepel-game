# Машины, природа, оружие, уличный реквизит, постройки игрока. Запуск всего набора:
# blender -b -P tools/blender/props.py -- 3d/kit [nobake]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, buildings as BL
from buildings import R, leaf, text, barrel_, junk
from mathutils import Vector
from mathutils.bvhtree import BVHTree

# ================= МАШИНЫ: кузов — сглаженная клетка + вырезанные арки, детали проецируются на поверхность =================
def body(L_, W, zs, belt, low=.3, tuck=.9, cr=.55):
    """zs: [(z, высота капота/борта, полуширина)] от носа (+) к корме."""
    V, F, n = [], [], 8
    for z, top, hw in zs:
        for x, y in ((0, low), (hw * tuck, low), (hw, low + .13), (hw * 1.0, (low + min(belt, top)) / 2 + .02), (hw * .985, min(belt, top) - .09), (hw * .9, top - .012), (hw * .45, top + .012), (0, top + .018)): V.append((x, y, z))
    m = len(zs); F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)]; F += [tuple(range(n)), tuple(range((m - 1) * n, m * n))]
    k = len(V); V += [(-x, y, z) for x, y, z in V]; F += [tuple(i + k for i in f[::-1]) for f in F]; o = obj(V, F); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); cl = bm.edges.layers.float.new('crease_edge'); hz = {round(z, 3): (t, h) for z, t, h in zs}
    for e in bm.edges:                                       # рёбра плеча, порога и торцов держат форму: без них кузов — обмылок
        (a, b_) = (v.co for v in e.verts); t, h = hz.get(round(a.z, 3), (0, 1)); along = abs(a.z - b_.z) > 1e-4
        if along and (abs(abs(a.x) - h * .9) < 1e-3 and abs(a.y - t + .012) < 1e-3 or abs(a.y - low) < 1e-3 and abs(a.x) > .1): e[cl] = cr
        elif not along and round(a.z, 3) in (round(zs[0][0], 3), round(zs[-1][0], 3)): e[cl] = .3
    bm.to_mesh(o.data); bm.free(); s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 2; o.data.materials.append(bpy.data.materials.new('p')); return o
def arches(o, zw, r, W):
    """Ниши под колёса. Булева операция Blender порой прибавляет цилиндр вместо выреза, поэтому итог проверяется, а решатели перебираются."""
    d = bpy.data.materials.new('dark'); o.data.materials.append(d); act(o)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    size = lambda me: (max(abs(v.co.x) for v in me.vertices), min(v.co.y for v in me.vertices))
    for z in zw:
        for sg in (1, -1):
            old, ok = o.data, False; X, Y = size(old)
            for sol, dz in (('EXACT', 0), ('MANIFOLD', 0), ('FLOAT', 0), ('EXACT', .007), ('MANIFOLD', .011)):
                o.data = old.copy(); bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=r, depth=.62, location=(sg * (W - .12), r * .84, z + dz), rotation=(0, math.pi / 2, 0)); c = bpy.context.object; c.data.materials.append(d); m = o.modifiers.new('b', 'BOOLEAN'); m.object = c
                try: m.solver = sol
                except TypeError: pass
                m.operation = 'DIFFERENCE'; bpy.context.view_layer.update(); act(o); bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(c); q = o.data; x, y = size(q)
                roof = any(abs(v.co.z - z) < r * .3 and v.co.y > r * 1.5 and v.co.x * sg > W - .3 and abs(math.hypot(v.co.z - z - dz, v.co.y - r * .84) - r) < .01 for v in q.vertices); ok = len(q.polygons) > 8 and x < X + .01 and y > Y - .01 and roof
                if ok: break
            if not ok: raise SystemExit(f'арка не вырезана: z={z} сторона={sg}')
    m = o.modifiers.new('t', 'TRIANGULATE'); m.min_vertices = 5      # вогнутый многоугольник с аркой нельзя резать веером
def act(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def cabin(z0, z1, z2, z3, y0, y1, hb, ht, pil=(.5,), rake=0):
    """Остекление: низ z0..z3 (перёд..зад), крыша z1..z2; pil — стойки по длине борта."""
    rows = [(0., 0), (.07, 0), (.89, 0), (1., 0), (1.05, .13), (1.07, .5)]; e = .035; cols = []
    side = [0, e] + [q for p in pil for q in (p - e * .8, p + e * .8)] + [1 - e, 1]
    for a in side: cols.append(('r', a))
    for a in (.05, .95): cols.append(('b', a))
    for a in side[::-1]: cols.append(('l', a))
    for a in (.05, .95): cols.append(('f', a))
    V, n = [], len(cols)
    for t, ins in rows:
        tt = min(t, 1); zf, zb, h = z0 + (z1 - z0) * tt, z3 + (z2 - z3) * tt, hb + (ht - hb) * tt; y = y0 + (y1 - y0) * t; cz = (zf + zb) / 2; k = 1 - ins
        for s_, a in cols:
            if s_ == 'r': x, z = h, zf + (zb - zf) * a
            elif s_ == 'l': x, z = -h, zf + (zb - zf) * a
            elif s_ == 'b': x, z = h - 2 * h * a, zb - .05 * math.sin(a * 3.14)
            else: x, z = -h + 2 * h * a, zf + .07 * math.sin(a * 3.14)
            V.append((x * k, y, cz + (z - cz) * k))
    F, M = [], []
    for j in range(len(rows) - 1):
        for i in range(n):
            i2 = (i + 1) % n; F.append((j * n + i, j * n + i2, (j + 1) * n + i2, (j + 1) * n + i)); a, b_ = cols[i], cols[i2]; gl = j == 1 and a[0] == b_[0] and (abs(b_[1] - a[1]) > .1); M.append(1 if gl else 2 if j == 1 else 0)
    V.append((0, rows[-1][0] * (y1 - y0) + y0 + .01, (z1 + z2) / 2)); c = len(V) - 1; F += [((len(rows) - 1) * n + i, (len(rows) - 1) * n + (i + 1) % n, c) for i in range(n)]; M += [0] * n; return obj(V, F, 1, mats=M)
class Car:
    def __init__(s, name, paint): s.b = B(); s.n, s.p = name, paint; s.t = []
    def surf(s, o, paint=None, col2=None):
        p = paint or s.p; s.b.mesh(o, lambda c, n, m: (GLASS, '26323a') if m == 1 and o.get('cab') else ('plain', '191a1b') if m == 1 else ('paint', '202224') if m == 2 and o.get('cab') else ('paint', col2(c, n) if col2 else p), angle=38); dg = bpy.context.evaluated_depsgraph_get(); s.t.append(BVHTree.FromObject(o, dg)); 
    def hit(s, o, d):
        best = None
        for t in s.t:
            h = t.ray_cast(Vector(o), Vector(d).normalized())
            if h[0] is not None and (best is None or h[3] < best[2]): best = (np.array(h[0]), np.array(h[1]), h[3])
        return best
    def strip(s, pts, d, w=.012, col='141516', layer='plain', off=.004, seg=8):
        """Шов/полоса, лежащая на поверхности кузова."""
        P = []
        for a, b_ in zip(pts[:-1], pts[1:]):
            for i in range(seg + (b_ is pts[-1])): P.append(np.array(a) + (np.array(b_) - np.array(a)) * i / seg)
        H = [s.hit(p, d) for p in P]
        for i in range(len(P) - 1):
            if H[i] is None or H[i + 1] is None: continue
            (p, n, _), (q, m, _) = H[i], H[i + 1]
            if np.linalg.norm(p - q) > .4: continue
            t = norm(np.cross(n, q - p)) * w / 2; V = [p + n * off - t, q + m * off - t, q + m * off + t, p + n * off + t]; f = np.cross(V[1] - V[0], V[2] - V[0]) @ n > 0; s.b.add(V, [n, m, m, n], [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2, 3) if f else (3, 2, 1, 0)], layer, col)
    def patch(s, c, u, v, d, layer, col, off=.006, n=4):
        """Накладка, облегающая кузов: фары, номера, полосы."""
        c, u, v = map(np.array, (c, u, v)); G, N = [], []
        for j in range(n + 1):
            for i in range(n + 1):
                h = s.hit(c + u * (i / n - .5) * 2 + v * (j / n - .5) * 2, d)
                if h is None: return
                G.append(h[0] + h[1] * off); N.append(h[1])
        W = n + 1; f = np.cross(G[1] - G[0], G[W] - G[0]) @ N[0] > 0; s.b.add(G, N, [(i / n, j / n) for j in range(n + 1) for i in range(n + 1)], [((j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i) if f else (j * W + i, (j + 1) * W + i, (j + 1) * W + i + 1, j * W + i + 1)) for j in range(n) for i in range(n)], layer, col)
    def fin(s, L_, W, H, wz, wr, wx, **k): import dress; dress.up(s, L_, W, wz, wr, wx); s.b.meta = dict(L=L_, W=W, H=H, wz=wz, wr=wr, wx=wx, **k); s.b.done('car_' + s.n)
def common(c, W, zf, zr, belt, hy=.62, ry=.72, doors=(), lw=.17, grille=True, plate='А 041 УЕ'):
    b = c.b
    for sg in (1, -1):
        c.patch((sg * (W - .27), hy, zf + 1), (lw, 0, 0), (0, .075, 0), (0, 0, -1), LAMP, 'fff2d0'); c.patch((sg * (W - .22), ry, zr - 1), (.14, 0, 0), (0, .08, 0), (0, 0, 1), RED, 'c0201a')
        for z in doors: c.strip([(sg * 2, belt + .02, z), (sg * 2, .36, z)], (-sg, 0, 0))
        if len(doors) > 1: c.strip([(sg * 2, .36, doors[0]), (sg * 2, .36, doors[-1])], (-sg, 0, 0), seg=14)
        for a, z in zip(doors[:-1], doors[1:]):
            h = c.hit((sg * 2, belt - .12, z + .16), (-sg, 0, 0))
            if h: b.box((h[0][0] - .02, belt - .14, z + .1), (h[0][0] + .02, belt - .11, z + .25), 'paint', '2a2c2e', .008, bottom=True)
        b.box((sg * W * .96, belt + .02, doors[0] - .26 if doors else .5), (sg * (W * .96 + .2), belt + .15, doors[0] - .16 if doors else .6), 'paint', c.p, .035, bottom=True)
        b.box((sg * (W * .5), .2, zr + .35), (sg * (W * .5) + .06, .26, zr - .02), 'rust', '888888', .015, bottom=True) if sg > 0 else None
    if grille:
        c.patch((0, hy, zf + 1), (W - .5, 0, 0), (0, .065, 0), (0, 0, -1), 'plain', '1a1b1c', n=6); [c.strip([(-W + .52, hy + y, zf + 1), (W - .52, hy + y, zf + 1)], (0, 0, -1), .008, '8f9294', off=.012) for y in (-.03, .0, .03)]
    c.patch((0, .42, zf + 1), (.24, 0, 0), (0, .05, 0), (0, 0, -1), 'paint', 'e4e4de', .02); c.patch((0, ry, zr - 1), (.24, 0, 0), (0, .05, 0), (0, 0, 1), 'paint', 'e4e4de', .012)
    c.strip([(-W + .1, belt - .03 if False else .5, zf + 1), (W - .1, .5, zf + 1)], (0, 0, -1), .035, '2a2c2e', off=.012, seg=14); c.strip([(-W + .1, .5, zr - 1), (W - .1, .5, zr - 1)], (0, 0, 1), .035, '2a2c2e', off=.012, seg=14); b.box((-W + .15, .24, zr + .1), (W - .15, .34, zf - .1), 'plain', '161718', .02, 3, bottom=True)
def interior(c, z0, z1, W, y=.55):
    b = c.b; b.box((-W + .12, y + .3, z0 - .12), (W - .12, y + .5, z0 + .12), 'plain', '26282a', .05, bottom=True)
    for z in (z0 - .75, z1 + .45):
        for x in (-.36, .36): b.box((x - .24, y - .1, z - .2), (x + .24, y + .12, z + .25), 'fabric', '4a4640', .05, .4, bottom=True); b.box((x - .22, y + .05, z - .3), (x + .22, y + .68, z - .18), 'fabric', '4a4640', .05, .4, bottom=True)
def sedan(name, paint, police=False, wagon=False, col2=None):
    c = Car(name, paint); W = .86; zs = [(2.2, .60, .70), (2.16, .72, .78), (1.9, .80, .84), (1.3, .87, .865), (.85, .93, .87), (0, .94, .875), (-1.2, .95, .87), (-1.7, .95, .85), (-2.05, .92, .80), (-2.13, .78, .74)]
    o = body(4.3, W, zs, .92); arches(o, (1.36, -1.3), .37, W); c.surf(o, None, col2); k = cabin(1.0, .3, -1.85 if wagon else -.95, -2.05 if wagon else -1.65, .90, 1.42, .78, .60, (.46, .8) if wagon else (.52,)); k['cab'] = 1; c.surf(k); interior(c, .75, -1.1, .74); common(c, W, 2.2, -2.13, .9, doors=(.72, -.32, -1.18)); c.strip([(-.78, 2, 1.02), (.78, 2, 1.02)], (0, -1, 0), seg=14); [c.strip([(sg * .74, 2, 1.0), (sg * .68, 2, 2.05)], (0, -1, 0)) for sg in (1, -1)]
    if police:
        b = c.b; b.box((-.55, 1.45, -.35), (.55, 1.5, -.15), 'paint', '2a2c2e', .01, bottom=True); b.box((-.55, 1.5, -.36), (-.06, 1.61, -.14), RED, '3050ff', .03, bottom=True); b.box((.06, 1.5, -.36), (.55, 1.61, -.14), RED, 'ff3020', .03, bottom=True)
        for sg in (1, -1): text(b, 'ПОЛИЦИЯ', sg * .885, .56, -.28, .2, 'paint', '23407a', .01, 90 * sg)
    c.fin(4.35, 1.76, 1.45, [1.36, -1.3], .31, .74)
def uaz():      # свой внедорожник игрока: багажник на крыше, кенгурятник, запаска
    c = Car('uaz', '6a7550'); W = .9; zs = [(1.98, .66, .76), (1.95, .95, .84), (1.6, 1.04, .87), (.9, 1.08, .89), (.6, 1.12, .9), (-.5, 1.12, .9), (-1.7, 1.12, .9), (-2.0, 1.1, .88), (-2.04, .7, .84)]; o = body(4.1, W, zs, 1.1, .42, .94); arches(o, (1.28, -1.22), .46, W); c.surf(o); k = cabin(.78, .52, -1.9, -2.0, 1.07, 1.78, .84, .76, (.42, .74)); k['cab'] = 1; c.surf(k); interior(c, .5, -1.3, .8, .75); common(c, W, 1.98, -2.04, 1.08, .8, .85, (.62, -.3, -1.15), .12); b = c.b
    b.tube([(-.62, .5, 2.0), (-.62, 1.0, 2.22), (.62, 1.0, 2.22), (.62, .5, 2.0)], .035, 8, 'rust', '6a6a6a'); b.tube([(-.62, .75, 2.12), (.62, .75, 2.12)], .03, 8, 'rust', '6a6a6a'); b.box((-.88, .48, 1.92), (.88, .66, 2.12), 'rust', '7a7a78', .04, bottom=True); b.box((-.85, .48, -2.16), (.85, .64, -2.02), 'rust', '7a7a78', .04, bottom=True)
    for x in (-.72, .72): b.cyl((x, 1.86, -1.75), (x, 1.86, .4), .02, seg=6, layer='rust', col='5a5a5a'); [b.cyl((x, 1.76, z), (x, 1.97, z), .018, seg=6, layer='rust', col='5a5a5a') for z in (-1.7, -.6, .35)]; b.cyl((x, 1.97, -1.75), (x, 1.97, .4), .018, seg=6, layer='rust', col='5a5a5a')
    [b.cyl((-.74, 1.86, z), (.74, 1.86, z), .016, seg=6, layer='rust', col='5a5a5a') for z in np.arange(-1.7, .5, .35)]; b.box((-.6, 1.88, -1.5), (.05, 2.12, -.8), 'fabric', '8a7a52', .08, .3, bottom=True); b.box((.15, 1.88, -1.55), (.55, 2.25, -1.25), 'paint', 'a83a2a', .05, bottom=True); b.cyl((-.55, 1.98, .05), (.5, 1.98, .05), .11, seg=10, layer='fabric', col='6a6a4a')
    for x in (-.5, -.17, .17, .5): b.cyl((x, 2.02, .42), (x, 2.02, .52), .09, seg=12, layer='paint', col='222426'); b.cyl((x, 2.02, .52), (x, 2.02, .525), .075, seg=12, layer=LAMP, col='fff2d0')
    with b.at(.25, 1.0, -2.2, 0, 1, 90): tire(b, .36, .2)
    c.fin(4.3, 1.86, 2.0, [1.28, -1.22], .38, .78)
def pickup():
    c = Car('pickup', 'c9a13a'); W = .92; zs = [(2.6, .68, .78), (2.55, .9, .86), (2.2, .98, .9), (1.4, 1.03, .91), (1.1, 1.06, .92), (-.6, 1.06, .92), (-2.3, 1.05, .91), (-2.5, 1.03, .89), (-2.55, .7, .84)]; o = body(5.2, W, zs, 1.04, .4, .94); arches(o, (1.7, -1.55), .45, W); c.surf(o); k = cabin(1.2, .65, -.45, -.62, 1.02, 1.68, .85, .7, (.52,)); k['cab'] = 1; c.surf(k); interior(c, .9, -.7, .8, .7); common(c, W, 2.6, -2.55, 1.02, .78, .8, (1., .05, -.75), .15); b = c.b
    b.box((-.8, 1.072, -2.45), (.8, 1.078, -.75), 'plain', '17181a', .001, bottom=True); [b.box((x0, 1.02, -2.52), (x1, 1.16, -.68), 'paint', 'c9a13a', .03, bottom=True) for x0, x1 in ((-.92, -.8), (.8, .92))]; b.box((-.92, 1.02, -2.56), (.92, 1.16, -2.44), 'paint', 'c9a13a', .03, bottom=True); b.box((-.85, 1.05, -.74), (.85, 1.6, -.66), 'rust', '8a8a8a', .02, bottom=True) if 0 else None; b.box((-.6, 1.08, -1.6), (.0, 1.45, -1.0), 'planks', 'b59a70', .015); 
    with b.at(.4, 1.08, -1.8): tires_(b)
    c.fin(5.2, 1.86, 1.75, [1.7, -1.55], .38, .8)
def tires_(b):
    for i in range(2):
        with b.at(0, i * .2, 0): b.lathe([(.18, .02), (.3, 0), (.34, .05), (.34, .15), (.3, .2), (.18, .18), (.17, .1), (.18, .02)], 'plain', '262627', 14)
def boxy(name, paint, L_, W, H, wz, wr, nose, front_h, rows, stripe=None, sign_=None, lights=None, cargo=None):
    """Фургоны, автобус, грузовик: скруглённый кузов с лентой окон."""
    c = Car(name, paint); f, r = L_ / 2, -L_ / 2; low = .42; V, F, M = [], [], []; prof = [(f, low), (f + .02, front_h * .75), (f - nose * .35, front_h), (f - nose, H - .18), (f - nose - .25, H), (r + .12, H), (r, H - .2), (r, low)]
    o = obj([(x * q, y, z) for x in (1, -1) for z, y in prof for q in (W * (1 if y < H * .6 else .95),)], [tuple(range(8)), tuple(range(15, 7, -1))] + [(i, i + 8, (i + 1) % 8 + 8, (i + 1) % 8) for i in range(8)]); m = o.modifiers.new('b', 'BEVEL'); m.width = .11; m.segments = 3; m.limit_method = 'ANGLE'; m.angle_limit = .5; act(o); bpy.ops.object.modifier_apply(modifier='b'); o.data.materials.append(bpy.data.materials.new('p')); arches(o, wz, wr * 1.22, W); c.surf(o); b = c.b
    y0, y1 = front_h + .06, H - .32
    for sg in (1, -1):
        for z0, z1 in rows: c.patch((sg * 3, (y0 + y1) / 2, (z0 + z1) / 2), (0, 0, (z1 - z0) / 2), (0, (y1 - y0) / 2, 0), (-sg, 0, 0), GLASS, '26323a', n=6); [c.strip([(sg * 3, y, z0), (sg * 3, y, z1)], (-sg, 0, 0), .03, '1c1d1e', off=.01, seg=3) for y in (y0, y1)]
        if stripe: c.strip([(sg * 3, front_h - .22, f - .25), (sg * 3, front_h - .22, r + .15)], (-sg, 0, 0), .16, stripe, 'paint', seg=24)
        b.box((sg * W, front_h + .1, f - nose - .1), (sg * (W + .22), front_h + .5, f - nose), 'paint', '2a2c2e', .04, bottom=True)
    zz = f - nose * .67; c.patch((0, (y0 + y1) / 2 + .02, f + 2), (W * .84, 0, 0), (0, (y1 - y0) / 2, 0), (0, 0, -1), GLASS, '26323a', n=5); c.patch((0, (y0 + y1) / 2, r - 2), (W * .7, 0, 0), (0, (y1 - y0) / 2.4, 0), (0, 0, 1), GLASS, '26323a', n=2) if not cargo else None
    for sg in (1, -1): c.patch((sg * (W - .28), .85, f + 1), (.16, 0, 0), (0, .09, 0), (0, 0, -1), LAMP, 'fff2d0'); c.patch((sg * (W - .18), .95, r - 1), (.08, 0, 0), (0, .16, 0), (0, 0, 1), RED, 'c0201a')
    c.patch((0, .85, f + 1), (W - .55, 0, 0), (0, .1, 0), (0, 0, -1), 'plain', '1a1b1c'); b.box((-W + .04, .4, f - .08), (W - .04, .6, f + .1), 'paint', '3a3c3e', .05, bottom=True); b.box((-W + .04, .4, r - .08), (W - .04, .58, r + .05), 'paint', '3a3c3e', .04, bottom=True); c.patch((0, .5, f + 1), (.25, 0, 0), (0, .05, 0), (0, 0, -1), 'paint', 'e4e4de', .12, n=1); return c
def vehicles():
    sedan('sedan', 'ffffff'); sedan('police', 'e4e6e8', True, col2=lambda c, n: '2a4a80' if .5 < c[1] < .72 and abs(c[2]) < 1.9 else 'e4e6e8'); sedan('wagon', 'ffffff', wagon=True); uaz(); pickup()
    c = boxy('van', 'd8d6cc', 4.9, .98, 2.15, (1.5, -1.45), .34, .75, 1.12, [(.5, 1.2), (-.75, .35), (-2.1, -.95)], '7a3a2a'); [c.strip([(sg * 3, 2., z), (sg * 3, .5, z)], (-sg, 0, 0), seg=10) for sg in (1, -1) for z in (.42, -.85)]; c.fin(4.95, 1.98, 2.15, [1.5, -1.45], .34, .84)
    c = boxy('bus', 'd6b24a', 10.2, 1.24, 2.95, (3.3, -2.9), .48, .45, 1.35, [(3.5, 4.4)] + [(z, z + 1.25) for z in np.arange(-4.7, 2.2, 1.38)], '4a5a4a'); b = c.b; b.box((-.7, 2.95, -3), (.7, 3.15, -1), 'paint', 'c8a848', .05); b.box((-.8, 2.55, 5.05 - .45), (.8, 2.85, 4.75), 'plain', '161718', .02, bottom=True); text(b, '7 ВОКЗАЛ', 0, 2.6, 4.78, .22, LAMP, 'ffb040', .02); [c.strip([(3, 2.5, z), (3, .5, z)], (-1, 0, 0), .03, seg=10) for z in (3.55, 4.45, 3.98)]; c.fin(10.3, 2.5, 3.1, [3.3, -2.9], .48, 1.06)
    c = boxy('truck', '4a6a8a', 2.3, 1.1, 2.35, (.25,), .46, .5, 1.35, [(-.55, .55)], None, cargo=1); b = c.b; b.box((-.42, .55, -5.2), (.42, .8, -1.1), 'rust', '5a5a5a', .03, 3, bottom=True); b.box((-1.2, .85, -5.4), (1.2, 3.1, -1.25), 'corrug', 'c8ccc8', .04, .9, bottom=True); [b.box((x, .85, -5.44), (x + .05, 3.1, -5.38), 'rust', '9a9a9a', .01, bottom=True) for x in (-.03, -1.18, 1.13)]; [b.cyl((x, .75, -2.1), (x, .75, -1.35), .26, seg=12, layer='rust', col='8a8a8a') for x in (-.95, .95)]
    for q in (1, -1): text(b, 'СЕВЕРТРАНС', 1.205 * q, 1.8, -3.3, .48, 'paint', '2f4a6a', .01, 90 * q)
    c.fin(7.6, 2.4, 3.1, [2.35, -1.7], .46, .98)
    c.b.p = [(x, y, z + 2.1) for x, y, z in c.b.p]
    for nm, r, w in (('wheel', .31, .2), ('wheel_big', .46, .28)):
        b = B()
        with b.at(0, 0, 0, 0, 1, 0, -90): tire(b, r, w)
        b.meta = dict(r=r, noground=1); b.done(nm)
def tire(b, r, w):
    """Шина с грунтозацепами и штампованный диск."""
    h = w / 2; b.lathe([(r * .62, -h), (r * .9, -h), (r * .965, -h * .72), (r * .965, h * .72), (r * .9, h), (r * .62, h)], 'plain', '232324', 22)
    for i in range(18):
        for sg in (1, -1):
            a = (i + (.5 if sg > 0 else 0)) / 18 * 2 * math.pi; ca, sa = math.cos(a), math.sin(a); t = np.array([-sa, 0, ca]) * r * .085; q = np.array([ca, 0, sa]); y0, y1 = sg * h * .06, sg * h * .92
            V = [q * r * k + np.array([0, y, 0]) + t * s_ for k, y in ((.955, y0), (1.0, y0), (.985, y1), (.9, y1)) for s_ in (-1, 1)]
            for f in ((2, 3, 5, 4), (0, 1, 3, 2), (4, 5, 7, 6), (0, 2, 4, 6), (1, 7, 5, 3)):
                n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); o = sum(V[i_] for i_ in f) / 4 - (q * r * .93 + np.array([0, sg * h * .5, 0])); g = f if n @ o > 0 else f[::-1]; b.add([V[i_] for i_ in g], [n if n @ o > 0 else -n] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2, 3)], 'plain', '1c1c1d')
    b.lathe([(r * .62, h), (r * .6, h * .86), (r * .56, h * .5), (r * .36, h * .3), (r * .2, h * .62), (.02, h * .66)], 'rust', 'b4b6b6', 20); b.lathe([(.02, -h * .7), (r * .2, -h * .45), (r * .58, -h * .5), (r * .62, -h)], 'rust', '8a8c8c', 16)
    for i in range(5): a = i * 1.2566; b.cyl((math.cos(a) * r * .28, h * .4, math.sin(a) * r * .28), (math.cos(a) * r * .28, h * .7, math.sin(a) * r * .28), .018, seg=6, layer='rust', col='5a5a5a')
    for i in range(6): a = i * 1.0472 + .4; b.cyl((math.cos(a) * r * .46, h * .3, math.sin(a) * r * .46), (math.cos(a) * r * .46, h * .44, math.sin(a) * r * .46), r * .055, seg=8, layer='plain', col='141414')

# ================= ПРИРОДА =================
def sph(p, c, up=.35): v = norm(np.asarray(p) - np.asarray(c)); return norm(v + np.array([0, up, 0]))
def pine(name, h, seed):
    q = BL.random.Random(seed); b = B(); lean = np.array([q.uniform(-.3, .3), 0, q.uniform(-.3, .3)]); b.cyl((0, -.3, 0), lean + (0, h * .96, 0), h * .021 + .06, .02, 9, 'bark', 'b89a80', False, 6, bend=(q.uniform(-.1, .1), 0, q.uniform(-.1, .1)))
    for i in range(5): a = i * 1.26 + q.random(); b.cyl((math.cos(a) * .12, .12, math.sin(a) * .12), (math.cos(a) * .5, -.12, math.sin(a) * .5), .09, .03, 6, 'bark', 'a88a70', False)
    y = h * .16
    while y < h * .97:
        t = (y / h - .16) / .84; ln = h * .27 * (1 - t) ** .85 + .25; n = max(4, round(7 - 2.5 * t)); a0 = q.random() * 6
        for i in range(n):
            a = a0 + 6.283 * i / n + q.uniform(-.25, .25); l = ln * q.uniform(.75, 1.1); d = np.array([math.cos(a), 0, math.sin(a)]); s_ = np.array([-d[2], 0, d[0]]); o = lean * y / h + (0, y, 0); dr = -.28 - .25 * (1 - t); mid = o + d * l * .5 + (0, l * dr * .3, 0); end = o + d * l + (0, l * dr, 0); w = l * .42; v = q.uniform(.72, 1.05); c = (v, v, v * .95)
            nn = [norm(np.array([0, .75, 0]) + d * .7 + s_ * k) for k in (-.5, .5)]; P = [o - s_ * w * .55, o + s_ * w * .55, mid + s_ * w, mid - s_ * w, end + s_ * w * .75, end - s_ * w * .75]; b.add(P, [nn[0], nn[1], nn[1], nn[0], nn[1], nn[0]], [(.12, 0), (.88, 0), (1, .5), (0, .5), (.9, 1), (.1, 1)], [(0, 3, 2, 1), (3, 5, 4, 2)], LEAF, c)
        y += h * (.075 - .03 * t)
    b.meta = dict(r=round(h * .021 + .1, 2), noground=1); fix_leaf(b); b.done(name)
def fix_leaf(b): pass
def broad(name, h, seed, cell, barkl, bc, spread=.36, cards=46):
    q = BL.random.Random(seed); b = B(); top = np.array([q.uniform(-.5, .5), h * .62, q.uniform(-.5, .5)]); r = h * .024 + .05; b.cyl((0, -.3, 0), top, r, r * .45, 9, barkl, bc, False, 6, bend=(q.uniform(-.25, .25), 0, q.uniform(-.25, .25))); C_ = np.array([top[0], h * .7, top[2]]); tips = []
    for i in range(5): a = i * 1.257 + q.random(); b.cyl((math.cos(a) * r * .5, h * .045, math.sin(a) * r * .5), (math.cos(a) * r * 2.6, -.12, math.sin(a) * r * 2.6), r * .5, r * .2, 6, barkl, bc, False)   # корни
    for i in range(9): a = i * 2.4 + q.uniform(-.3, .3); y = h * (.34 + .032 * i); o = top * (y / (h * .62)); e = o + np.array([math.cos(a) * h * spread * q.uniform(.6, .95), h * q.uniform(.14, .3), math.sin(a) * h * spread * q.uniform(.6, .95)]); b.cyl(o, e, r * .42, .02, 6, barkl, bc, False, 3, bend=(0, h * .02, 0)); tips.append(e); tips.append((o + e) / 2 + (0, .4, 0))
    for i in range(cards):
        if i < len(tips): c = tips[i]
        else: u = norm([q.gauss(0, 1), q.gauss(.25, .8), q.gauss(0, 1)]); c = C_ + u * np.array([h * spread, h * .27, h * spread]) * q.uniform(.55, .98)
        s_ = h * q.uniform(.17, .25); f = norm(sph(c, C_ - (0, h * .15, 0), .2) + np.array([q.uniform(-.5, .5) for _ in range(3)])); u = norm(np.cross((0, 1, 0), f)); v = np.cross(f, u); t = q.uniform(0, 6.28); u, v = u * math.cos(t) + v * math.sin(t), v * math.cos(t) - u * math.sin(t); o = c - u * s_ / 2 - v * s_ / 2; k = .62 + .42 * np.clip((c[1] - h * .4) / (h * .55), 0, 1); N = np.array([sph(o + x, C_ - (0, h * .2, 0)) for x in (0, u * s_, (u + v) * s_, v * s_)]); leaf(b, o, u * s_, v * s_, cell, (k, k, k), N)
    b.meta = dict(r=round(r + .06, 2), noground=1); b.done(name)
def deadtree(name, h, seed):
    q = BL.random.Random(seed); b = B()
    def br(o, d, l, r, n):
        e = o + d * l; b.cyl(o, e, r, r * .55, 7 if n > 1 else 5, 'bark', '8a8078', False, 2, bend=np.array([q.uniform(-.06, .06) for _ in range(3)]) * l)
        if n: [br(o + d * l * q.uniform(.5, 1), norm(d + np.array([q.gauss(0, .55), q.uniform(-.1, .5), q.gauss(0, .55)])), l * q.uniform(.5, .72), r * .5, n - 1) for _ in range(3)]
    br(np.array([0, -.2, 0]), norm([q.uniform(-.1, .1), 1, q.uniform(-.1, .1)]), h * .5, h * .028 + .04, 3); b.meta = dict(r=.25); b.done(name)
def bush(name, r, seed, berries=False):
    q = BL.random.Random(seed); b = B()
    for i in range(15 if not berries else 12):
        u = norm([q.gauss(0, 1), abs(q.gauss(.3, .6)), q.gauss(0, 1)]); c = u * np.array([r, r * .75, r]) * q.uniform(.35, .8) + (0, r * .28, 0); s_ = r * q.uniform(.75, 1.15); f = norm(u + np.array([q.uniform(-.4, .4) for _ in range(3)])); a = norm(np.cross((0, 1, .01), f)); v = np.cross(f, a); k = .62 + .4 * np.clip(c[1] / r, 0, 1); o = c - a * s_ / 2 - v * s_ / 2; leaf(b, o, a * s_, v * s_, 2, (k, k, k), np.array([sph(o + x, (0, -.2, 0)) for x in (0, a * s_, (a + v) * s_, v * s_)]))
    if berries:
        for i in range(34): u = norm([q.gauss(0, 1), abs(q.gauss(.4, .6)), q.gauss(0, 1)]); p = u * np.array([r, r * .8, r]) * q.uniform(.72, .95) + (0, r * .25, 0); b.lathe_at(p, .035, 'b3202a')
    b.meta = dict(noground=1); b.done(name)
def ball(b, p, r, col, layer='paint'):
    with b.at(*p): b.lathe([(0, -r), (r * .75, -r * .65), (r, 0), (r * .75, r * .65), (0, r)], layer, col, 7)
B.lathe_at = ball
def nature():
    pine('pine1', 11, 1); pine('pine2', 14, 2); pine('pine3', 8, 3); broad('birch1', 9, 4, 1, 'birch', 'f0ece2', .26, 58); broad('birch2', 11, 5, 1, 'birch', 'f0ece2', .24, 66); broad('oak1', 9, 6, 2, 'bark', 'b8a690', .4, 84); deadtree('dead1', 8, 7); deadtree('dead2', 6, 8); bush('bush1', .8, 1); bush('bush2', 1.2, 2); bush('berry', .75, 3, True)
    for i, (r, fl) in enumerate(((.55, .75), (1.0, .7), (1.7, .8), (.4, .6))):
        b = B(); o = blob(r, i + 1, fl); b.mesh(o, lambda c, n, m: ('concrete', '6f7a4a') if n[1] > .82 and c[1] > r * .35 else ('concrete', '9a958a'), angle=180); b.meta = dict(r=round(r * .85, 2)); b.done(f'rock{i + 1}')
    b = B(); b.cyl((0, -.1, 0), (0, .42, 0), .27, .22, 12, 'bark', 'b89a80', False); b.cyl((0, .42, 0), (0, .425, 0), .22, seg=12, layer='planks', col='e0c090'); [b.cyl((math.cos(a) * .2, .08, math.sin(a) * .2), (math.cos(a) * .55, -.1, math.sin(a) * .55), .08, .03, 6, 'bark', 'a88a70', False) for a in (0, 1.4, 2.7, 4., 5.2)]; b.done('stump')
    b = B(); b.cyl((-2.2, .22, 0), (2.2, .2, .15), .24, .17, 10, 'bark', 'a08a78', True, 4); b.cyl((.6, .3, 0), (1., .9, -.4), .06, .02, 6, 'bark', 'a08a78'); b.cyl((-.8, .35, 0), (-1.1, .8, .5), .05, .02, 6, 'bark', 'a08a78'); b.meta = dict(r=.9); b.done('log')
    b = B()
    for i in range(3): a = i * 2.09; ln = .32; d = np.array([math.cos(a), 0, math.sin(a)]); leaf(b, -d * ln, d * 2 * ln, (0, .62, 0), 3, 'ffffff', (0, 1, 0))
    b.meta = dict(noground=1); b.done('grass')
    b = B()
    for i in range(7):
        a, r = i * 2.4, .06 + .05 * i; x, z, h = math.cos(a) * r, math.sin(a) * r, .1 + .07 * ((i * 7) % 3); b.cyl((x, 0, z), (x, h, z), .018, seg=6, layer='plain', col='e8dcc4'); 
        with b.at(x, h, z): b.lathe([(.065, -.02), (.06, .015), (.03, .045), (0, .05)], 'plain', 'a5482f' if i % 2 else 'b8864a', 9)
    b.done('mushroom')
def rubble(name, r, seed):
    q = BL.random.Random(seed); b = B(); o = blob(r, seed, .28, .5, 2); b.mesh(o, lambda c, n, m: ('gravel', 'c8b8a4'), angle=60)
    for i in range(int(16 * r)):
        a, d = q.random() * 6.28, r * q.uniform(.1, 1.25); 
        with b.at(math.cos(a) * d, max(0, .24 * r * (1 - d / r)) + .02, math.sin(a) * d, q.uniform(0, 360), 1, q.uniform(-22, 22), q.uniform(-22, 22)):
            t = q.random()
            if t < .35: b.box((-.12, -.05, -.06), (.12, .06, .06), 'brick', 'd0a090', .012, bottom=True)
            elif t < .6: s_ = q.uniform(.15, .4); b.box((-s_, -.06, -s_ * .7), (s_, .07, s_ * .7), 'concrete', 'b8b4aa', .03, bottom=True)
            elif t < .85: b.box((-q.uniform(.4, .8), -.02, -.05), (q.uniform(.4, .8), .02, .05), 'planks', 'a08870', .006, bottom=True)
            else: b.cyl((-.5, 0, 0), (.5, .2, 0), .018, seg=5, layer='rust')
    b.meta = dict(r=round(r * .8, 2)); b.done(name)
def debris(name, seed):
    q = BL.random.Random(seed); b = B()
    for i in range(16):
        with b.at(q.gauss(0, .8), .01, q.gauss(0, .8), q.uniform(0, 360), 1, 0, q.uniform(-4, 4)):
            t = q.random()
            if t < .3: b.patch((-.1, .008, .14), (.2, 0, 0), (0, 0, -.28), 'fabric', q.choice(['d8d4c4', 'c9c1a8', 'b0aa98']), 2)
            elif t < .5: b.box((-.55, 0, -.06), (.55, .03, .06), 'planks', 'a58c70', .005)
            elif t < .7: s_ = q.uniform(.06, .17); b.box((-s_, 0, -s_), (s_, s_, s_ * .8), 'concrete', 'b0aca0', .02)
            elif t < .85: b.cyl((-.06, .035, 0), (.06, .035, 0), .035, seg=7, layer='paint', col=q.choice(['a33b2c', '3f6f8a', '8f9296']))
            else: b.box((-.12, 0, -.06), (.12, .07, .06), 'brick', 'd0a090', .012)
    b.meta = dict(noground=0); b.done(name)

# ================= УЛИЦА =================
def street():
    b = B(); b.box((-.16, 0, -.16), (.16, .3, .16), 'concrete', '9a968c', .03); b.cyl((0, .3, 0), (0, 6.2, 0), .075, .05, 8, 'rust', '9aa0a0', False); b.tube([(0, 6.15, 0), (0, 6.5, .5), (0, 6.6, 1.3)], .035, 6, 'rust', '9aa0a0'); b.box((-.13, 6.52, 1.1), (.13, 6.64, 1.75), 'paint', '6a6e70', .04, bottom=True); b.box((-.1, 6.5, 1.2), (.1, 6.52, 1.68), LAMP, 'ffd9a0', .001, bottom=True); b.meta = dict(r=.16, light=[0, 6.2, 1.4]); b.done('lamp')
    b = B(); b.cyl((0, -.2, 0), (0, 8, 0), .15, .1, 9, 'bark', '9a8a78', False, 2); b.box((-1.1, 7.2, -.07), (1.1, 7.34, .07), 'planks', '8a7a66', .015, bottom=True); b.box((-.8, 6.6, -.06), (.8, 6.72, .06), 'planks', '8a7a66', .015, bottom=True); [b.lathe_at((x, 7.42, 0), .07, 'd8e0dc') for x in (-1., -.4, .4, 1.)]; b.cyl((.25, 5.6, 0), (.25, 6.4, 0), .2, seg=10, layer='rust', col='9a9a9a'); b.meta = dict(r=.2); b.done('pole')
    b = B(); b.cyl((0, 0, 0), (0, 2.5, 0), .03, seg=7, layer='rust', col='a0a0a0'); b.cyl((0, 2.15, .02), (0, 2.15, .05), .32, seg=8, layer='paint', col='b8281e'); b.box((-.2, 2.1, .05), (.2, 2.2, .06), 'plain', 'f0f0ea', .002, bottom=True); b.meta = dict(r=.06); b.done('sign_stop')
    b = B(); [b.cyl((x, 0, 0), (x, 3.2, 0), .05, seg=7, layer='rust', col='a0a0a0') for x in (-1.4, 1.4)]; b.box((-1.8, 2., .04), (1.8, 3.3, .1), 'paint', '2a5a8a', .02, bottom=True); text(b, 'СЕВЕРСК  2', 0, 2.8, .105, .32, 'plain', 'f0f0ea', .01); text(b, 'ЗАРЕЧНЫЙ  1', 0, 2.25, .105, .32, 'plain', 'f0f0ea', .01); b.done('sign_road')
    b = B(); [b.box((-.8, .42, z), (.8, .46, z + .11), 'planks', 'a07a50', .012, bottom=True) for z in (-.2, -.06, .08)]; [b.box((-.8, y, -.27), (.8, y + .11, -.23), 'planks', 'a07a50', .012, bottom=True) for y in (.6, .76)]; [b.box((x, 0, -.26), (x + .07, .9 if 0 else .85, -.2), 'rust', '4a4c4e', .01) or b.box((x, 0, -.2), (x + .07, .42, .18), 'rust', '4a4c4e', .01) for x in (-.7, .63)]; b.meta = dict(r=.55); b.done('bench')
    b = B(); b.box((-1., .15, -.6), (1., 1.25, .6), 'paint', '4a6a4a', .05, .7, bottom=True); [b.cyl((x, .1, z - .05), (x, .1, z + .05), .1, seg=8, col='222222') for x in (-.8, .8) for z in (-.5, .5)]; b.patch((-1.02, 1.27, .62), (2.04, 0, 0), (0, .25, -1.3), 'paint', '3f5a3f', 1, both=True)
    for i in range(5):
        with b.at(-1.5 + i * .55 % 2.4, .22, .95 + (i % 2) * .3, i * 50): b.lathe([(0, -.22), (.26, -.18), (.32, 0), (.22, .2), (.06, .28), (.09, .36), (0, .33)], 'fabric', '2a2c30', 9)
    b.meta = dict(r=.95, loot='trash', box=[2, 1.2]); b.done('dumpster')
    b = B(); [barrel_(b, x, 0, z, c) for x, z, c in ((0, 0, '8a4a2c'), (.65, .1, '3f5f7a'), (.3, .6, '8a4a2c'))]
    with b.at(-.6, .3, .5, 30, 1, 90): barrel_(b, 0, -.4, 0, '6a6a4a')
    b.meta = dict(r=.75); b.done('barrels')
    b = B(); o = obj([(x, y, z) for x in (-1.2, 1.2) for y, z in ((0, .32), (.12, .32), (.35, .14), (.85, .09), (.85, -.09), (.35, -.14), (.12, -.32), (0, -.32))], [tuple(range(8)), tuple(range(15, 7, -1))] + [(i, i + 8, (i + 1) % 8 + 8, (i + 1) % 8) for i in range(8)]); m = o.modifiers.new('b', 'BEVEL'); m.width = .025; m.segments = 2; b.mesh(o, lambda c, n, m: ('concrete', 'c0bcb0'), angle=40); [b.box((x, .55, .1), (x + .3, .68, .125), 'paint', 'c2402c', .004, bottom=True) for x in (-1., -.4, .2, .75)]; b.meta = dict(box=[2.4, .65]); b.done('jersey')
    b = B(); b.box((-3.03, .02, -1.22), (3.03, 2.58, 1.22), 'corrug', 'ffffff', .03, .9); [b.box((x, 0, z), (x + .12, 2.62, z + .12), 'rust', 'b0b0b0', .01) for x in (-3.06, 2.94) for z in (-1.25, 1.13)]; [b.box((3.03, .3, z), (3.08, 2.3, z + .04), 'rust', '9a9a9a', .008, bottom=True) for z in (-.8, -.3, .3, .8)]; [b.box((-3.06, y, z), (3.06, y + .12, z + .12), 'rust', 'b0b0b0', .01, bottom=True) for y in (0.01, 2.5) for z in (-1.25, 1.13)]; b.meta = dict(box=[6.1, 2.5], loot='store'); b.done('container')
    b = B(); p = [(x, 0, 0) for x in (-1.5, 1.5)]; [b.cyl((x, 0, 0), (x, 1.9, 0), .035, seg=7, layer='rust', col='9a9a9a') for x in (-1.5, 1.5)]; b.cyl((-1.5, 1.85, 0), (1.5, 1.85, 0), .025, seg=6, layer='rust', col='9a9a9a'); b.cyl((-1.5, .1, 0), (1.5, .1, 0), .02, seg=6, layer='rust', col='9a9a9a')
    for i in range(-14, 26): 
        for sg in (1, -1):
            x0 = -1.5 + i * .16; x1 = x0 + sg * 1.75 if sg > 0 else x0 + 1.75; a, c = (x0, .1), (x0 + 1.75, 1.85); 
            if sg < 0: a, c = (x0, 1.85), (x0 + 1.75, .1)
            t0, t1 = max(0, (-1.5 - a[0]) / 1.75), min(1, (1.5 - a[0]) / 1.75)
            if t1 > t0: b.cyl((a[0] + 1.75 * t0, a[1] + (c[1] - a[1]) * t0, 0), (a[0] + 1.75 * t1, a[1] + (c[1] - a[1]) * t1, 0), .006, seg=3, layer='rust', col='b0b4b4', caps=False)
    b.meta = dict(box=[3, .1]); b.done('fence_net')
    b = B(); [b.box((-1.5 + i * .25, .05, -.012), (-1.28 + i * .25, 1.15 + .06 * math.sin(i * 2.3), .012), 'planks', R.choice(['b09a80', 'a08a70', 'c0aa90']), .006, bottom=True) for i in range(12)]; [b.box((-1.5, y, -.06), (1.5, y + .08, -.015), 'planks', '8a7660', .008, bottom=True) for y in (.3, .85)]; b.box((-1.56, 0, -.1), (-1.46, 1.2, 0), 'planks', '8a7660', .012); b.meta = dict(box=[3, .12]); b.done('fence_wood')
    b = B(); [b.cyl((x, 0, 0), (x, 5.2, 0), .1, seg=9, layer='rust', col='8a8a8a') for x in (-2, 2)]; b.box((-3.2, 3.2, .1), (3.2, 6.2, .25), 'paint', 'c8a848', .03, .9, bottom=True); text(b, 'ПЕПЕЛ-7', 0, 4.9, .26, .85, 'plain', '3a2f28', .01); text(b, 'вернём тайгу за один сезон', 0, 4.1, .26, .4, 'plain', '5a4a3a', .01); b.box((-3.3, 3.05, .0), (3.3, 3.2, .4), 'rust', '6a6a6a', .02, bottom=True); b.meta = dict(box=[4.2, .3]); b.done('billboard')
    b = B(); b.box((-2.2, 0, -.9), (2.2, .14, .9), 'concrete', 'b0aca0', .03); [b.box((x, .14, -.8), (x + .08, 2.5, -.72), 'paint', '4a6a7a', .01) for x in (-2.1, 0, 2.02)]; b.patch((-2.05, .6, -.76), (4.1, 0, 0), (0, 1.7, 0), GLASS, '5a7a88', 9, both=True); b.box((-2.35, 2.5, -1.), (2.35, 2.62, .9), 'corrug', '5a7a8a', .02, bottom=True); b.box((-1.5, .5, -.6), (1.5, .56, -.2), 'planks', 'a07a50', .012, bottom=True); [b.box((x, .14, -.5), (x + .08, .5, -.3), 'rust', '4a4c4e', .01) for x in (-1.3, 1.2)]; b.box((-1.15, 2.6, .7), (1.15, 3.02, .78), 'paint', '2b4a5e', .02, bottom=True); text(b, 'ОСТАНОВКА', 0, 2.7, .79, .3, LAMP, 'ffe0a0', .02); text(b, 'ОСТАНОВКА', 0, 2.7, .69, .3, LAMP, 'ffe0a0', .02, 180); b.meta = dict(box=[4.4, .3, -.75]); b.done('busstop')
    b = B(); [b.box((-2.6, -.02, z), (2.6 if 0 else 2.6, .1, z + .24), 'planks', '6a5a4a', .02, 2) for z in np.arange(-5.8, 6, .65)] ; [b.box((x - .04, .1, -6), (x + .04, .25, 6), 'rust', 'b8aca0', .012, 3) for x in (-.76, .76)]; b.p = [(x * .55 if abs(x) > 1.2 else x, y, z) for x, y, z in b.p]; b.done('rail')
    b = B(); b.box((-1.45, 1.1, -6.2), (1.45, 1.4, 6.2), 'rust', '5a5450', .03, 2, bottom=True); b.box((-1.45, 1.4, -6.2), (1.45, 3.9, 6.2), 'planks', '8a4a3a', .04, .9, bottom=True); b.lathe([(0, 0)]); [b.patch((sg * 1.5, 3.85, -6.25 * sg), (0, 0, 12.5 * sg), (-1.5 * sg, .45, 0), 'corrug', '8a8a88', 1.2) for sg in (1, -1)]; [b.box((sg * 1.45, 1.5, -1.2), (sg * 1.52, 3.7, 1.2), 'corrug', '9a5a48', .02, bottom=True) for sg in (1, -1)]
    for z in (-4.6, -3.2, 3.2, 4.6): [b.cyl((x - .06, .46, z), (x + .06, .46, z), .44, seg=18, layer='rust', col='7a7a78') for x in (-.76, .76)]; b.box((-.85, .4, z - .2), (.85, 1.1, z + .2), 'rust', '4a4644', .03, bottom=True)
    b.meta = dict(box=[2.9, 12.4], loot='store'); b.done('wagon')
    b = B(); b.cyl((0, 0, 0), (0, 0.001, 0), .1); [b.cyl((math.cos(a) * 1.9, 0, math.sin(a) * 1.9), (math.cos(a) * 1.5, 11, math.sin(a) * 1.5), .09, seg=7, layer='rust', col='a0a4a4') for a in (.78, 2.35, 3.92, 5.5)]; [b.cyl((math.cos(a) * r, y, math.sin(a) * r), (math.cos(a + 1.571) * r, y2, math.sin(a + 1.571) * r), .035, seg=5, layer='rust', col='a0a4a4', caps=False) for y, y2, r in ((1, 5, 1.75), (5, 1, 1.75), (5, 9.5, 1.6), (9.5, 5, 1.6), (5, 5, 1.7)) for a in (.78, 2.35, 3.92, 5.5)]
    with b.at(0, 11, 0): b.lathe([(0, -.9), (1.2, -.4), (2.1, .2), (2.1, 3.2), (2.2, 3.25), (.15, 4.3), (0, 4.3)], 'rust', 'c0c8c8', 24)
    b.cyl((0, 0, 0), (0, 10.4, 0), .16, seg=8, layer='rust', col='9a9a9a'); b.meta = dict(r=2.); b.done('watertower')
    b = B(); [b.cyl((-6 + 4 * i, -.3, 0), (-6 + 4 * i, 3.2, 0), .28, seg=10, layer='concrete', col='a8a49a') for i in range(4)] if 0 else None; b.lathe([(0, 0), (1.9, 0), (1.95, 6.5), (1.8, 7.1), (0, 7.5)], 'rust', 'b8bcbc', 26); [b.cyl((math.cos(a) * 1.96, .2, math.sin(a) * 1.96), (math.cos(a) * 1.96, 6.6, math.sin(a) * 1.96), .035, seg=5, layer='rust', col='8a8a8a') for a in (.6, .85)]; [b.cyl((math.cos(.6) * 1.96, y, math.sin(.6) * 1.96), (math.cos(.85) * 1.96, y, math.sin(.85) * 1.96), .02, seg=4, layer='rust', col='8a8a8a') for y in np.arange(.4, 6.6, .4)]; [b.lathe([(1.95, y), (2.02, y + .05), (1.95, y + .1)], 'rust', '8a8a8a', 26) for y in (1.6, 3.4, 5.2)]; b.meta = dict(r=2.); b.done('silo')

# ================= ПОСТРОЙКИ ИГРОКА =================
def camp():
    b = B()
    for i in range(9): a = i * .698; r = .13 + .03 * (i % 3); o = blob(r, i + 20, .8, .3, 1); o.location = (math.cos(a) * .52, .05, math.sin(a) * .52); bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.matrix_world.identity(); o.location = (0, 0, 0); bpy.context.view_layer.update(); b.mesh(o, lambda c, n, m: ('concrete', '8a867c'), angle=180)
    for i in range(6): a = i * 1.047; b.cyl((math.cos(a) * .42, .04, math.sin(a) * .42), (math.cos(a + .2) * .05, .5, math.sin(a + .2) * .05), .055, .04, 7, 'bark', '8a7060')
    b.cyl((0, .005, 0), (0, .03, 0), .42, seg=14, col='1f1a17'); b.cyl((0, .03, 0), (0, .06, 0), .2, .12, 10, LAMP, 'ff7a28'); b.meta = dict(r=.6, light=[0, .9, 0], fire=1); b.done('fire')
    b = B(); n = 12
    for sg in (1, -1):
        for i in range(n):
            z0, z1 = -1.4 + 2.8 * i / n, -1.4 + 2.8 * (i + 1) / n; s0, s1 = (.05 * math.sin(3.14 * i / n), .05 * math.sin(3.14 * (i + 1) / n)); P = [(sg * 1.25, 0, z0), (sg * 1.25, 0, z1), (sg * (.62 - s1), .8 - s1, z1), (sg * (.62 - s0), .8 - s0, z0), (0, 1.62 - s1 * 1.6, z1), (0, 1.62 - s0 * 1.6, z0)]; N = norm((sg * .8, .6, 0)); f = [(0, 3, 2, 1), (3, 5, 4, 2)]; f = [q[::-1] for q in f] if sg > 0 else f; f = [q[::-1] for q in f]; b.add(P, [N] * 6, [(p[2], p[1]) for p in P], f, 'fabric', '6f7a4e'); b.add(P, [-N] * 6, [(p[2], p[1]) for p in P], [q[::-1] for q in f], 'fabric', '5f6a44')
    P = [(-1.25, 0, -1.4), (1.25, 0, -1.4), (0, 1.62, -1.4)]; b.add(P, [(0, 0, -1)] * 3, [(p[0], p[1]) for p in P], [(0, 2, 1)], 'fabric', '6f7a4e'); b.add(P, [(0, 0, 1)] * 3, [(p[0], p[1]) for p in P], [(0, 1, 2)], 'fabric', '5f6a44'); [b.patch((sg * 1.25, 0, 1.4), (-sg * .45, 0, .25), (-sg * .8 , 1.62, -.25), 'fabric', '667048', 3, both=True) for sg in (1, -1)]; b.box((-.95, .02, -1.2), (-.1, .16, .9), 'fabric', '8a5a42', .06, .4); b.box((.2, .02, -1.2), (.95, .16, .9), 'fabric', '4f6078', .06, .4); b.cyl((0, 1.6, -1.45), (0, 1.6, 1.45), .025, seg=6, layer='bark'); [b.cyl((x, .0, z), (x * .55, .0 + .35, z * .9), .01, seg=4, col='d8d0b8') for x in (-1.7, 1.7) for z in (-1.4, 1.4)]; b.meta = dict(box=[2.4, 2.8]); b.done('tent')
    b = B(); [b.cyl((-1.5 + i * .25, 0, .03 * math.sin(i * 2)), (-1.5 + i * .25, 2.1 + .12 * math.sin(i * 1.7), .03 * math.sin(i * 2)), .13, seg=8, layer='bark', col=R.choice(['b89a80', 'a88a70', 'c8aa90']), caps=False) for i in range(13)]; [b.cyl((-1.5 + i * .25, 2.1 + .12 * math.sin(i * 1.7), .03 * math.sin(i * 2)), (-1.5 + i * .25, 2.42 + .12 * math.sin(i * 1.7), .03 * math.sin(i * 2)), .13, .01, 8, 'planks', 'd8b890', False) for i in range(13)]; [b.cyl((-1.55, y, -.15), (1.55, y, -.15), .06, seg=7, layer='bark', col='9a8068') for y in (.6, 1.6)]; b.meta = dict(box=[3, .35]); b.done('wall')
    b = B(); [b.cyl((x, 0, 0), (x, 2.7, 0), .16, seg=9, layer='bark', col='b89a80') for x in (-1.5, 1.5)]; b.cyl((-1.6, 2.6, 0), (1.6, 2.6, 0), .1, seg=8, layer='bark', col='b89a80')
    with b.at(-1.35, 0, 0, -75): [b.box((i * .26, .12, -.04), (i * .26 + .23, 2.1, .04), 'planks', 'a08a70', .01, bottom=True) for i in range(5)]; [b.box((0, y, .04), (1.3, y + .1, .08), 'planks', '7a6a56', .01, bottom=True) for y in (.4, 1.6)]
    with b.at(1.35, 0, 0, 75): [b.box((-i * .26 - .23, .12, -.04), (-i * .26, 2.1, .04), 'planks', 'a08a70', .01, bottom=True) for i in range(5)]; [b.box((-1.3, y, .04), (0, y + .1, .08), 'planks', '7a6a56', .01, bottom=True) for y in (.4, 1.6)]
    b.meta = dict(gate=1); b.done('gate')
    b = B(); [b.cyl((x * 1.35, 0, z * 1.35), (x, 4., z), .12, .1, 8, 'bark', 'b89a80') for x in (-1, 1) for z in (-1, 1)]; [b.cyl((x * 1.25, 1, z * 1.25), (x * 1.05, 3.4, -z * 1.05), .05, seg=6, layer='bark', col='a88a70') for x in (-1, 1) for z in (-1, 1)]; b.box((-1.4, 4., -1.4), (1.4, 4.12, 1.4), 'planks', 'a88a66', .02, bottom=True); [b.box((-1.4, y, z), (1.4, y + .14, z + .05), 'planks', 'a08a70', .01, bottom=True) for y in (4.3, 4.55, 4.8) for z in (-1.4, 1.35)]; [b.box((x, y, -1.4), (x + .05, y + .14, 1.4), 'planks', 'a08a70', .01, bottom=True) for y in (4.3, 4.55, 4.8) for x in (-1.4, 1.35)]; [b.cyl((x, 4.1, z), (x, 6.1, z), .06, seg=7, layer='bark') for x in (-1.3, 1.3) for z in (-1.3, 1.3)]; [b.patch((-1.7 * q, 6., 1.7 * q), (3.4 * q, 0, 0), (0, .8, -1.7 * q), 'corrug', 'b0a090', 1, both=True) for q in (1, -1)]; [b.cyl((x, .1, 1.75), (x, 4.1, 1.3), .04, seg=6, layer='bark') for x in (-.25, .25)]; [b.cyl((-.25, y, 1.75 - y * .11), (.25, y, 1.75 - y * .11), .03, seg=5, layer='bark') for y in np.arange(.4, 4, .4)]; b.box((.9, 5., 1.3), (1.2, 5.25, 1.5), 'paint', '3a3d40', .03, bottom=True); b.box((.94, 5.04, 1.5), (1.16, 5.21, 1.51), LAMP, 'fff0d0', .001, bottom=True); b.meta = dict(box=[2.6, 2.6], light=[1, 5, 2.4]); b.done('tower')
    b = B(); 
    for k in range(3):
        z = -1.2 + k * 1.2; b.box((-1.9, 0, z - .42), (1.9, .24, z + .42), 'planks', '8a7258', .02); b.box((-1.82, .2, z - .35), (1.82, .28, z + .35), 'forest', 'a88a70', .02, .5, bottom=True)
        for i in range(8):
            x = -1.6 + i * .46
            if k == 0: [leaf(b, (x - .2, .26, z + j), (.4, 0, 0), (0, .5, 0), 3, 'c0ffa0', (0, 1, 0)) for j in (-.1, .1)]
            elif k == 1:
                with b.at(x, .36, z): b.lathe([(0, -.1), (.13, -.06), (.17, .03), (.12, .12), (0, .15)], 'plain', '7a9a4a', 9)
            else: b.cyl((x, .26, z), (x, 1.0, z), .012, seg=4, layer='bark'); leaf(b, (x - .22, .4, z), (.44, 0, 0), (0, .6, 0), 2, 'ffffff', (0, .6, .8)); b.lathe_at((x + .08, .62, z + .1), .05, 'c8321f'); b.lathe_at((x - .1, .8, z + .08), .05, 'c8321f')
    b.meta = dict(box=[3.8, 3.4]); b.done('farm')
    b = B(); b.lathe([(.62, 0), (.8, 0), (.82, .75), (.62, .75), (.6, .1)], 'brick', 'a8a49a', 18); b.cyl((0, .1, 0), (0, .3, 0), .6, seg=16, layer=GLASS, col='1a3038'); [b.box((x - .06, 0, -.06), (x + .06, 2., .06), 'planks', '9a8066', .012) for x in (-.8, .8)]; b.cyl((-.8, 1.5, 0), (.8, 1.5, 0), .07, seg=8, layer='bark'); [b.patch((-1.05 * q, 1.9, .8 * q), (2.1 * q, 0, 0), (0, .5, -.8 * q), 'shingle', '8a6a58', 1, both=True) for q in (1, -1)]; b.cyl((0, .9, 0), (0, 1.45, 0), .012, seg=4, col='c8b890'); b.lathe_at((0, .85, 0), .02, '333333'); b.cyl((0, .62, 0), (0, .88, 0), .11, .14, 10, 'planks', '8a7258'); b.meta = dict(r=.9); b.done('well')
    b = B(); BL.workbench(b); b.meta = dict(box=[2, .75]); b.done('workbench')
    b = B(); BL.crates(b); 
    with b.at(1.05, 0, .1, 15): BL.crates(b)
    b.meta = dict(box=[2.2, 1]); b.done('storage')
    b = B(); b.box((-.7, .1, -.4), (.7, .95, .4), 'paint', 'c98a2a', .06, bottom=True); b.box((-.75, 0, -.45), (.75, .12, .45), 'rust', '4a4a4a', .02); b.box((-.5, .95, -.25), (.1, 1.05, .25), 'paint', '2a2c2e', .03, bottom=True); b.tube([(.5, .95, 0), (.5, 1.35, 0), (.5, 1.4, -.2)], .04, 7, 'rust', '6a6a6a'); [b.box((-.5, .3 + i * .1, .4), (.1, .34 + i * .1, .41), 'plain', '1c1d1e', .002, bottom=True) for i in range(5)]; b.box((.3, .5, .4), (.55, .75, .42), LAMP, '80ffb0', .005, bottom=True); b.meta = dict(box=[1.5, .9]); b.done('generator')
    b = B()
    for i in range(3):
        a = i * 2.09
        for k in range(3): b.cyl((math.cos(a + k * .0) * 0, .0, 0), (0, .001, 0), .001) if 0 else None
    for x in (-.9, 0, .9):
        for a in (35, -35, 90):
            with b.at(x, .5, 0, 12 * x, 1, a): b.cyl((0, -.75, 0), (0, .75, 0), .05, .04, 7, 'bark', 'b09278', True)
    b.cyl((-1.3, .5, 0), (1.3, .5, 0), .05, seg=7, layer='bark', col='b09278'); b.meta = dict(box=[2.4, .8]); b.done('barricade')
    b = B(); b.cyl((0, 0, 0), (0, 3.6, 0), .06, .04, 7, 'bark', 'b89a80'); [b.patch((.05 + i * .22, 2.55, .06 * math.sin(i * 1.2)), (.22, 0, .06 * (math.sin((i + 1) * 1.2) - math.sin(i * 1.2))), (0, .9, 0), 'fabric', 'd8702a', 2, both=True) for i in range(6)]; b.box((-.35, 0, -.35), (.35, .22, .35), 'concrete', 'a8a49a', .04); b.meta = dict(r=.35); b.done('flag')
    b = B(); b.box((-1.3, 0, -.5), (1.3, .95, .5), 'planks', '9a7a55', .02); b.box((-1.4, .95, -.6), (1.4, 1.02, .6), 'planks', 'b08a60', .015, bottom=True); [b.box((x, 0, z), (x + .08, 2.5, z + .08), 'planks', '8a7258', .012) for x in (-1.45, 1.37) for z in (-.9, .75)]
    for i in range(8): b.patch((-1.6 + i * .4, 2.35, 1.1), (.4, 0, 0), (0, .45, -2.2), 'fabric', '3f6a78' if i % 2 else 'd8d0bc', 1, both=True)
    [b.lathe_at((-1. + i * .16, 1.1, .1 + (i % 3) * .13), .07, c) for i, c in enumerate(('b8321f', 'c8862a', 'b8321f', '7a9a3a', 'c8862a', 'b8321f', '7a9a3a'))]; b.box((.4, 1.02, -.3), (.95, 1.3, .3), 'fabric', 'b48f60', .01); b.meta = dict(box=[2.9, 1.8], light=[0, 2.2, .4]); b.done('stall')

# ================= ОРУЖИЕ: рукоять в начале координат, древко вдоль +Y; у огнестрела ствол вдоль +Z =================
def blade(b, y0, y1, w, th, tip=.12, col='c8ccd0', curve=0.):
    n = 8; P, N, F = [], [], []
    for i in range(n + 1):
        t = i / n; y = y0 + (y1 - y0) * t; k = w * (1 if t < 1 - tip else max(.05, (1 - t) / tip) ** .6); cx = curve * t * t; P += [(0, y, cx - k * .5 + (w - k) * .0), (th / 2, y, cx - k * .1), (0, y, cx + k * .5), (-th / 2, y, cx - k * .1)]; N += [(0, .2, -1), (1, 0, .1), (0, .2, 1), (-1, 0, .1)]
    for i in range(n): F += [(i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + (j + 1) % 4, i * 4 + (j + 1) % 4) for j in range(4)]
    F = [f[::-1] for f in F]; b.add(P, N, [(p[2], p[1]) for p in P], F, 'paint', col)
def grip(b, y0, y1, r, layer='planks', col='6a4a30'): b.cyl((0, y0, 0), (0, y1, 0), r, r * .9, 9, layer, col)
def weapons():
    W = lambda n, b, **k: (b.meta.update(noground=1, **k), b.done('w_' + n))
    b = B(); grip(b, -.12, .62, .026, 'bark', 'c0a080'); b.cyl((0, .4, 0), (0, .72, 0), .03, .05, 9, 'bark', 'c0a080'); W('club', b)
    b = B(); grip(b, -.14, .5, .02); o = blob(.1, 5, 1.2, .25, 1, .5, 1.2); b.at(0, .46, .05); b.mesh(o, lambda c, n, m: ('concrete', '8a867e'), angle=180); b.M = np.eye(4); [b.cyl((-.05, .4 + i * .03, -.02), (.05, .42 + i * .03, .04), .03, seg=6, layer='fabric', col='b0946a') for i in range(3)]; W('axe', b)
    b = B(); b.cyl((0, -.7, 0), (0, 1.15, 0), .018, seg=8, layer='bark', col='c0a080'); blade(b, 1.1, 1.42, .07, .02, .7, 'a8a49c'); b.cyl((0, 1.05, 0), (0, 1.16, 0), .028, seg=8, layer='fabric', col='b0946a'); W('spear', b)
    b = B(); grip(b, -.07, .06, .017, 'plain', '2a2624'); b.box((-.015, .06, -.035), (.015, .075, .035), 'rust', 'a0a0a0', .004, bottom=True); blade(b, .07, .27, .034, .006, .35); W('knife', b)
    b = B(); b.cyl((0, -.12, 0), (0, -.1, 0), .032, seg=10, layer='planks', col='a87a4a'); b.cyl((0, -.1, 0), (0, .3, 0), .016, .024, 10, 'planks', 'b88a58'); b.cyl((0, .3, 0), (0, .72, 0), .024, .037, 10, 'planks', 'b88a58'); [b.cyl((0, .45 + (i % 6) * .045, 0), (math.cos(i * 1.9) * .075, .46 + (i % 6) * .045, math.sin(i * 1.9) * .075), .004, seg=4, layer='rust', col='b0b0b0') for i in range(13)]; W('nailbat', b)
    b = B(); grip(b, -.1, .06, .02, 'plain', '2a2420'); blade(b, .06, .56, .06, .006, .18, curve=.05); W('machete', b)
    b = B(); grip(b, -.16, .66, .02, 'paint', 'b8a070'); b.box((-.018, .55, -.09), (.018, .68, .09), 'paint', 'b52a1e', .008, bottom=True); P = [(0, .5, .2), (0, .73, .2)]; b.add([(.016, .57, .08), (.016, .66, .08), (0, .75, .21), (0, .48, .21), (-.016, .57, .08), (-.016, .66, .08)], [(1, 0, .2), (1, 0, .2), (.6, 0, 1), (.6, 0, 1), (-1, 0, .2), (-1, 0, .2)], [(0, 0)] * 6, [(0, 1, 2, 3), (4, 3, 2, 5), (1, 5, 2), (0, 3, 4)], 'paint', 'd0d4d6'); b.cyl((0, .61, -.08), (0, .6, -.2), .02, .003, 6, 'paint', 'd0d4d6'); W('fireaxe', b)
    b = B(); b.cyl((0, -.14, 0), (0, .5, 0), .016, seg=8, layer='rust', col='8a5a4a'); b.tube([(0, .5, 0), (0, .58, .03), (0, .6, .1)], .016, 7, 'rust', '8a5a4a'); b.box((-.02, -.18, -.01), (.02, -.13, .04), 'rust', '8a5a4a', .006, bottom=True); W('crowbar', b)
    G = '26282b'
    b = B(); b.box((-.014, .03, -.05), (.014, .065, .15), 'paint', '3a3d42', .006, bottom=True); b.box((-.013, .005, -.03), (.013, .032, .11), 'paint', G, .005, bottom=True)
    with b.at(0, .01, -.025, 0, 1, 14): b.box((-.015, -.11, -.022), (.015, .01, .025), 'plain', '4a3022', .007, bottom=True)
    b.tube([(0, .005, .02), (0, -.03, .03), (0, -.03, .055), (0, .005, .062)], .004, 5, 'paint', G); b.cyl((0, .048, .15), (0, .048, .156), .007, seg=8, col='0a0a0a'); b.box((-.003, .065, .13), (.003, .074, .14), 'paint', G, .001, bottom=True); W('pistol', b, gun=1, muzzle=.16)
    b = B(); [b.cyl((x, .05, .06), (x, .05, .52), .013, seg=9, layer='paint', col='3a3d42') for x in (-.013, .013)]; b.box((-.022, .015, -.05), (.022, .066, .08), 'rust', '7a7c80', .008, bottom=True); b.box((-.022, .008, .1), (.022, .038, .32), 'planks', '7a5030', .01, bottom=True)
    with b.at(0, .02, -.05, 0, 1, 24): b.box((-.018, -.13, -.03), (.018, .03, .025), 'planks', '7a5030', .012, bottom=True)
    b.tube([(0, .015, .0), (0, -.025, .015), (0, -.025, .05), (0, .015, .06)], .004, 5, 'paint', G); W('shotgun', b, gun=1, two=.22, muzzle=.54)
    b = B(); b.box((-.02, .02, -.1), (.02, .075, .22), 'paint', '3a3d42', .008, bottom=True); b.cyl((0, .055, .22), (0, .055, .6), .011, seg=8, layer='paint', col='2f3236'); b.box((-.02, .03, .22), (.02, .07, .42), 'planks', '7a5030', .01, bottom=True); b.box((-.018, -.02, -.4), (.018, .055, -.1), 'planks', '7a5030', .012, bottom=True)
    with b.at(0, .02, -.06, 0, 1, 18): b.box((-.014, -.1, -.02), (.014, .01, .022), 'planks', '6a4428', .008, bottom=True)
    with b.at(0, .02, .12, 0, 1, -14): b.box((-.013, -.17, -.03), (.013, .01, .03), 'paint', G, .006, bottom=True)
    b.box((-.003, .066, .57), (.003, .1, .59), 'paint', G, .001, bottom=True); W('rifle', b, gun=1, two=.3, muzzle=.62)
    b = B(); b.box((-.018, .0, -.32), (.018, .05, .34), 'planks', '7a5a3a', .01, bottom=True); [b.tube([(0, .045, .3), (sg * .18, .045, .27), (sg * .32, .045, .16)], .012, 6, 'rust', '6a6a6a') or b.cyl((sg * .32, .045, .16), (0, .055, -.02), .002, seg=3, col='d8d0c0') for sg in (1, -1)]; b.cyl((0, .058, -.02), (0, .058, .36), .005, seg=5, layer='planks', col='d0b080'); b.box((-.014, -.09, -.12), (.014, .0, -.08), 'planks', '6a4a2c', .008, bottom=True); W('crossbow', b, gun=1, two=.2, muzzle=.36)
    b = B(); b.box((-.17, -.24, -.15), (.17, .26, .06), 'fabric', '6a6a48', .07, .12, bottom=True); b.box((-.13, -.2, -.22), (.13, .02, -.13), 'fabric', '5a5a3c', .04, .1, bottom=True); b.cyl((-.17, .28, -.05), (.17, .28, -.05), .07, seg=9, layer='fabric', col='8a6a4a'); [b.box((x, -.1, .05), (x + .04, .2, .075), 'fabric', '4a4a34', .008, bottom=True) for x in (-.13, .09)]; W('backpack', b)
    b = B(); b.box((-.2, 0, -.14), (.2, .26, .14), 'fabric', '8a7a5a', .08, .15); b.box((-.06, .25, -.03), (.06, .31, .03), 'fabric', '6a5a40', .02, bottom=True); W('bag', b)

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for f in (BL.all_buildings, vehicles, nature, street, camp, weapons): f(); print('OK', f.__name__, len(kit.OUT))
    [rubble(f'rubble{i}', r, i + 3) for i, r in ((1, .9), (2, 1.6), (3, 2.4))]; [debris(f'debris{i}', i) for i in (1, 2, 3)]
    import forge; forge.redo()
    if 'nobake' in a: sys.exit(print('tris', sum(len(f) - 2 for _, b in kit.OUT for f in b.f), 'verts', sum(len(b.p) for _, b in kit.OUT), sorted(((sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT), reverse=True)[:14]))
    bake_and_save(a[0], 'fast' in a)
