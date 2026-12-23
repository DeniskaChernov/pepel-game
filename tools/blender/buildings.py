# Здания с проёмами, комнатами и мебелью. Каждая функция создаёт части: X (стены, пол, мебель), X_roof (крыша и верхние этажи).
from kit import *
import random
R = random.Random(5)

# вид мебели: половина ширины и глубины
SLOT = dict(bed=(.5, 1.05), stove=(.4, .4), desk=(.8, .42), bench=(1., .4), med=(.6, 1.05), rack=(1.3, .52), arms=(1., .27), radio=(.9, .45), map=(1.1, .75), council=(1.7, .85), train=(.95, .7), lab=(1.1, .42), mach=(1.2, .7))

class Bld:
    def __init__(s, name, w, d, h, ext, ec, inn='plaster', ic='d9d2c2', floor='planks', fc='b9a58c', th=.24, base='7d7a74', title='', kind='home'):
        s.name, s.w, s.d, s.h, s.th = name, w, d, h, th; s.b, s.r = B(), B(); s.ext, s.ec, s.inn, s.ic = ext, ec, inn, ic
        s.m = dict(w=w, d=d, h=h, walls=[], doors=[], loot=[], lights=[], spots=[], title=title, kind=kind); s.b.meta = s.m; s.r.meta = {'with': [name]}; s.m['with'] = [name + '_roof']
        s.b.patch((-w / 2 + .02, .06, d / 2 - .02), (w - .04, 0, 0), (0, 0, -d + .04), floor, fc, .9)
        for a, b_ in (((-w / 2 - .12, 0, d / 2), (w / 2 + .12, .22, d / 2 + .12)), ((-w / 2 - .12, 0, -d / 2 - .12), (w / 2 + .12, .22, -d / 2)), ((-w / 2 - .12, 0, -d / 2), (-w / 2, .22, d / 2)), ((w / 2, 0, -d / 2), (w / 2 + .12, .22, d / 2))): s.b.box(a, b_, 'concrete', base, .03)
    def solid(s, x0, z0, x1, z1): s.m['walls'].append([round(min(x0, x1), 2), round(min(z0, z1), 2), round(max(x0, x1), 2), round(max(z0, z1), 2)])
    def shell(s, front=(), right=(), back=(), left=(), y0=0, h=None, b=None, coll=True, ext=None, ec=None):
        w, d = s.w / 2, s.d / 2
        for p, q, ops in (((-w, d), (w, d), front), ((w, d), (w, -d), right), ((w, -d), (-w, -d), back), ((-w, -d), (-w, d), left)): s.wall(p, q, ops, y0, h or s.h, b, coll, ext, ec)
    def wall(s, p, q, ops=(), y0=0, h=None, b=None, coll=True, ext=None, ec=None, inner=False, th=None):
        """ops: (центр вдоль стены, ширина, низ, верх, вид)."""
        b = b or s.b; h = h or s.h; th = th or s.th; ext, ec = (s.inn, s.ic) if inner else (ext or s.ext, ec or s.ec); p, q = np.array([p[0], 0, p[1]], float), np.array([q[0], 0, q[1]], float); ln = np.linalg.norm(q - p); u = (q - p) / ln; Y = np.array([0, 1., 0]); n = np.cross(u, Y); ox = p @ u
        def at(a, y, k=0.): return p + u * a + Y * (y0 + y) - n * k
        def piece(a0, a1, z0, z1):
            if a1 - a0 < .01 or z1 - z0 < .01: return
            b.patch(at(a0, z0), u * (a1 - a0), Y * (z1 - z0), ext, ec, .75, (ox + a0, y0 + z0)); b.patch(at(a1, z0, th), -u * (a1 - a0), Y * (z1 - z0), s.inn, s.ic, .75, (-ox - a1, y0 + z0))
        ops = sorted((c - w_ / 2, c + w_ / 2, z0, min(z1, h), k) for c, w_, z0, z1, k in ops); cur = 0
        def coll_(a0, a1):
            if coll and a1 - a0 > .02: A, Z = at(a0, 0), at(a1, 0, th); s.solid(A[0], A[2], Z[0], Z[2])
        cc = 0
        for a0, a1, z0, z1, k in ops:
            piece(cur, a0, 0, h); piece(a0, a1, 0, z0); piece(a0, a1, z1, h); cur = a1; jl, jc = ('planks', '8a7a66') if ext in ('siding', 'planks') else (ext, ec)
            b.patch(at(a0, z0, th), n * th, Y * (z1 - z0), jl, jc, 1); b.patch(at(a1, z0), -n * th, Y * (z1 - z0), jl, jc, 1); b.patch(at(a0, z1, th), u * (a1 - a0), n * th, jl, jc, 1); 
            if z0 > 0: b.patch(at(a0, z0), u * (a1 - a0), -n * th, jl, jc, 1)
            if k in ('door', 'gate', 'hole', 'dopen'): coll_(cc, a0); cc = a1
            s.fill(b, at, u, Y, n, a0, a1, z0, z1, k, th)
            if k in ('door', 'gate', 'dopen') and coll and not inner: m = at((a0 + a1) / 2, 0); s.m['doors'].append([round(m[0], 2), round(m[2], 2), round(a1 - a0, 2)])
        piece(cur, ln, 0, h); coll_(cc, ln); b.patch(at(0, h), u * ln, -n * th, 'concrete', '8b877e', 1)
    def fill(s, b, at, u, Y, n, a0, a1, z0, z1, k, th):
        M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = u, Y, n, at(0, 0); o = b.M; b.M = o @ M; w, h = a1 - a0, z1 - z0; fr = getattr(s, 'fr', 'e8e4da'); f = .06
        try:
            if k in ('win', 'shop', 'broken', 'bars'):
                zc = -th * .45; lit = R.random()
                if k != 'broken' or R.random() < .5: b.patch((a0, z0, zc), (w, 0, 0), (0, h, 0), WIN, (lit, .5, 1. if k == 'shop' else .6), 9); b.patch((a1, z0, zc - .012), (-w, 0, 0), (0, h, 0), WIN, (lit, .5, 1. if k == 'shop' else .6), 9)
                for q in ((a0, z0, a1, z0 + f), (a0, z1 - f, a1, z1), (a0, z0, a0 + f, z1), (a1 - f, z0, a1, z1)): b.box((q[0], q[1], zc - .04), (q[2], q[3], zc + .05), 'paint', fr, .012)
                nx = max(1, round(w / (1.3 if k == 'shop' else .75)))
                for i in range(1, nx): x = a0 + w * i / nx; b.box((x - .025, z0, zc - .03), (x + .025, z1, zc + .04), 'paint', fr, .01)
                if k != 'shop' and h > 1: b.box((a0, z0 + h * .68, zc - .03), (a1, z0 + h * .68 + .045, zc + .04), 'paint', fr, .01)
                if z0 > .3: b.box((a0 - .08, z0 - .06, -.02), (a1 + .08, z0, .09), 'concrete', 'b0aba0', .015)
                if k == 'broken':
                    for i in range(R.randint(2, 4)):
                        y = z0 + h * (.12 + .24 * i) + R.uniform(-.05, .05)
                        with b.at((a0 + a1) / 2, y, .05, 0, 1, 0, R.uniform(-9, 9)): b.box((-w / 2 - .14, -.075, -.02), (w / 2 + .14, .075, .02), 'planks', '9c8468', .006)
                if k == 'bars':
                    for i in range(int(w / .16)): x = a0 + .08 + i * .16; b.cyl((x, z0, .03), (x, z1, .03), .011, seg=5, layer='rust', col='8a8a8a', caps=False)
            if k in ('door', 'dopen'):
                for q in ((a0 - .07, z0, a0 + .02, z1 + .07), (a1 - .02, z0, a1 + .07, z1 + .07), (a0, z1 - .02, a1, z1 + .07)): b.box((q[0], q[1], -th - .02), (q[2], q[3], .03), 'paint', getattr(s, 'dc', '6b4a33'), .012)
                with b.at(a0 + .03, z0 + .08, -th, 0 if k == 'door' and False else 98): b.box((0, 0, -.045), (w - .07, h - .12, 0), 'planks' if s.kindwood() else 'paint', getattr(s, 'dc', '6b4a33'), .01); b.cyl((w - .2, h * .45, -.09), (w - .2, h * .45, .05), .025, seg=6, layer='paint', col='c9c2a8')
                b.box((a0 - .1, 0, .0), (a1 + .1, .1, .75), 'concrete', 'a5a198', .02)
            if k == 'gate':
                b.box((a0 - .12, z0, -.02), (a0, z1 + .15, .08), 'rust', 'b8b8b8', .01); b.box((a1, z0, -.02), (a1 + .12, z1 + .15, .08), 'rust', 'b8b8b8', .01); b.box((a0 - .12, z1, -.05), (a1 + .12, z1 + .32, .16), 'corrug', '9aa0a4', .03)
        finally: b.M = o
    def kindwood(s): return s.ext in ('siding', 'planks')
    # ---------- мебель (локально: лицом к +Z), возвращает коллизию и тайник
    def put(s, fn, x, z, ry=0, loot=None, sx=None, sz=None, **k):
        with s.b.at(x, .06, z, ry): e = fn(s.b, **k)
        hx, hz = e; a = math.radians(ry); c, q = abs(math.cos(a)), abs(math.sin(a)); X, Z = hx * c + hz * q, hx * q + hz * c; s.solid(x - X, z - Z, x + X, z + Z)
        if loot: s.m['loot'].append([round(x + math.sin(a) * (hz + .45), 2), round(z + math.cos(a) * (hz + .45), 2), loot])
    def slot(s, t, x, z, ry=0, loot=None):
        """Место под улучшаемую мебель: сами модели f_<вид><уровень> лежат в town.py и ставятся игрой."""
        s.m.setdefault('furn', []).append([t, x, z, ry]); s.put(lambda b: SLOT[t], x, z, ry, loot)
    def lamp(s, x, z, y=None, col='ffd9a0', b=None):
        y = y or s.h - .12
        with s.b.at(x, y, z): s.b.cyl((0, 0, 0), (0, .12, 0), .012, seg=5, col='333333', caps=False); s.b.lathe([(.02, 0), (.17, -.1), (.17, -.12)], 'paint', '4a4a48', 10); s.b.cyl((0, -.13, 0), (0, -.1, 0), .12, seg=10, layer=LAMP, col=col)
        s.m['lights'].append([x, round(y - .25, 2), z])
    def clutter(s, n, seed=0):
        q = random.Random(seed + len(s.name)); W, D = s.w / 2 - .7, s.d / 2 - .7
        for _ in range(n):
            x, z, a = q.uniform(-W, W), q.uniform(-D, D), q.uniform(0, 360)
            with s.b.at(x, .065, z, a):
                t = q.random()
                if t < .45: s.b.patch((-.1, .002, .14), (.2, 0, 0), (0, 0, -.28), 'fabric', q.choice(['d8d4c4', 'c9c1a8', 'b8b4a8']), 2)
                elif t < .7: s.b.cyl((0, .03, 0), (.09, .03, 0), .03, seg=7, layer='paint', col=q.choice(['a33b2c', '3f6f8a', 'b8a040', '8f9296']))
                else: s.b.box((-.09, 0, -.05), (.09, .05, .05), 'brick', 'b08070', .01)
    # ---------- крыши
    def gable(s, rise, layer='shingle', col='8a5b48', over=.45, y=None, axis='x', chimney=None):
        b = s.r; y = s.h if y is None else y; w, d = s.w / 2 + over, s.d / 2 + over
        with b.at(0, y, 0, 0 if axis == 'x' else 90):
            if axis != 'x': w, d = d, w
            W0, D0 = (s.w / 2, s.d / 2) if axis == 'x' else (s.d / 2, s.w / 2); k = rise / D0; lo = -over * k; sl = math.hypot(d, rise - lo)
            for sg in (1, -1):
                with b.at(0, 0, 0, 0 if sg > 0 else 180): b.patch((-w, lo, d), (2 * w, 0, 0), (0, rise - lo, -d), layer, col, .8); b.patch((-w, lo - .09, d), (0, rise - lo, -d), (2 * w, 0, 0), 'planks', '8a7a66', 2); b.patch((-w, lo - .1, d), (2 * w, 0, 0), (0, .1, 0), 'paint', getattr(s, 'fr', 'e8e4da'), 2); s.gutter(b, w, lo, d)
            for sg in (1, -1):
                X = W0 * sg; tri = [(X, 0, D0), (X, rise, 0), (X, 0, -D0)]; t = TILE[s.ext]; b.add(tri, [(sg, 0, 0)] * 3, [(p[2] / t, p[1] / t) for p in tri], [(0, 2, 1) if sg > 0 else (0, 1, 2)], s.ext, s.ec)
                for z in (1, -1): q0 = np.array([w * sg, lo - .1, d * z]); q1 = np.array([w * sg, rise - .1, 0]); e = q1 - q0; b.patch(q0 if sg * z > 0 else q1, e if sg * z > 0 else -e, (0, .17, 0), 'paint', getattr(s, 'fr', 'e8e4da'), 2, both=True)
                b.cyl((X + .02 * sg, rise * .5, 0), (X + .05 * sg, rise * .5, 0), .25, seg=12, layer=WIN, col=(R.random(), .5, .6)); 
            b.cyl((-w, rise + .01, 0), (w, rise + .01, 0), .07, seg=6, layer='paint', col='77706a')
            if chimney is not None: b.box((chimney - .32, rise * .3, -1.0), (chimney + .32, rise + .75, -.4), 'brick', 'd8c8bc', .02); b.box((chimney - .38, rise + .75, -1.06), (chimney + .38, rise + .85, -.34), 'concrete', '8a867d', .02); b.cyl((chimney, rise + .85, -.7), (chimney, rise + 1.1, -.7), .11, seg=8, layer='rust')
    def gutter(s, b, w, y, d): b.cyl((-w, y - .05, d + .05), (w, y - .05, d + .05), .055, seg=6, layer='paint', col='8a8d8f')
    def flat(s, y=None, stuff=6, par=.55, col='ffffff', seed=1, b=None):
        b = b or s.r; y = s.h if y is None else y; w, d, q = s.w / 2, s.d / 2, random.Random(seed); b.patch((-w, y + .08, d), (s.w, 0, 0), (0, 0, -s.d), 'tar', col, .9); b.patch((-w, y - .02, -d), (s.w, 0, 0), (0, 0, s.d), 'plaster', 'c9c4b8', 2)
        for a, c in (((-w - .05, y, d - .22), (w + .05, y + par, d + .05)), ((-w - .05, y, -d - .05), (w + .05, y + par, -d + .22)), ((-w - .05, y, -d + .22), (-w + .22, y + par, d - .22)), ((w - .22, y, -d + .22), (w + .05, y + par, d - .22))): b.box(a, c, s.ext, s.ec, .02, .9, top=('concrete', 'b5b0a5'), bottom=True)
        for i in range(stuff):
            x, z = q.uniform(-w + 1.1, w - 1.1), q.uniform(-d + 1.1, d - 1.1)
            with b.at(x, y + .08, z, q.choice([0, 90, 0, 7])): [ac_unit, vent, hatch, roofpipe, junk, skylight][i % 6](b, q)

# ---------- техника на крыше
def ac_unit(b, q):
    b.box((-.75, .12, -.5), (.75, .95, .5), 'paint', 'b9bcb8', .03); b.box((-.8, 0, -.4), (-.6, .12, .4), 'rust'); b.box((.6, 0, -.4), (.8, .12, .4), 'rust'); b.cyl((-.32, .95, 0), (-.32, 1.02, 0), .3, seg=14, layer='paint', col='6b6e6e'); b.cyl((-.32, 1.02, 0), (-.32, 1.03, 0), .25, seg=14, col='1c1d1e'); b.cyl((.36, .95, 0), (.36, 1.02, 0), .3, seg=14, layer='paint', col='6b6e6e'); b.cyl((.36, 1.02, 0), (.36, 1.03, 0), .25, seg=14, col='1c1d1e')
    for i in range(6): b.box((-.65, .24 + i * .1, .5), (.65, .28 + i * .1, .52), 'plain', '5c5f60', .003)
    b.tube([(.75, .3, .2), (1.2, .3, .2), (1.2, -.05, .2)], .05, 6, 'rust', 'a8a8a8')
def vent(b, q):
    b.cyl((0, 0, 0), (0, .7, 0), .2, seg=12, layer='rust', col='c8c8c8'); b.lathe([(.05, .72), (.33, .74), (.3, .86), (.02, 1.02)], 'rust', 'c8c8c8', 12); b.cyl((.7, 0, .3), (.7, .45, .3), .1, seg=8, layer='rust', col='a8a8a8'); b.lathe([(0, .5)], 'rust')
def hatch(b, q): b.box((-.5, 0, -.5), (.5, .38, .5), 'paint', '8a8f8a', .03); b.box((-.56, .38, -.56), (.56, .46, .56), 'rust', 'a8a49c', .02); b.cyl((-.2, .5, .45), (.2, .5, .45), .02, seg=6, col='444444')
def roofpipe(b, q): b.tube([(-1.1, .14, 0), (1.1, .14, 0), (1.1, .14, .8)], .08, 8, 'rust', 'b8b0a8'); [b.box((x - .05, 0, -.15), (x + .05, .07, .15), 'planks') for x in (-.8, 0, .8)]
def junk(b, q):
    for i in range(5):
        with b.at(q.uniform(-.6, .6), .03 + i * .035, q.uniform(-.5, .5), q.uniform(0, 180)): b.box((-.65, 0, -.08), (.65, .035, .08), 'planks', 'b09a80', .005, bottom=True)
    with b.at(.5, .12, .4, 30, 1, 0, 8): b.box((-.6, 0, -.45), (.6, .03, .45), 'corrug', 'c08a70', .005, bottom=True)
def skylight(b, q): b.box((-.7, 0, -.45), (.7, .25, .45), 'paint', '9da19c', .02); b.patch((-.6, .262, .36), (1.2, 0, 0), (0, 0, -.72), WIN, (R.random(), .5, .9), 9)

# ---------- мебель
def shelf(b, h=1.7, w=1.2, full=.8, col='9aa3a8'):
    for x in (-w / 2, w / 2 - .04):
        for z in (-.2, .16): b.box((x, 0, z), (x + .04, h, z + .04), 'paint', col, .004)
    for i in range(4):
        y = .12 + i * (h - .2) / 3; b.box((-w / 2, y, -.2), (w / 2, y + .03, .2), 'paint', col, .005, bottom=True)
        if i < 3:
            x = -w / 2 + .1
            while x < w / 2 - .12:
                if R.random() < full:
                    k, c = R.random(), R.choice(['b5462f', '3f6b8a', 'c9a23f', '7f8f4a', 'd8d2c0', '8a5a7a', 'c26a2e'])
                    if k < .4: b.cyl((x, y + .03, R.uniform(-.08, .1)), (x, y + .17, 0), .05, seg=8, layer='paint', col=c); x += .13
                    elif k < .7: b.box((x - .05, y + .03, -.12), (x + .1, y + .28, .1), 'paint', c, .008); x += .19
                    else: b.box((x - .05, y + .03, -.14), (x + .2, y + .22, .12), 'fabric', 'b0926a', .008); x += .29
                else: x += .15
    return w / 2, .22
def rack(b, w=2.6, h=3.2):
    for x in (-w / 2, w / 2 - .09):
        for z in (-.5, .42): b.box((x, 0, z), (x + .09, h, z + .08), 'paint', '3f6f9f', .006)
        for i in range(4): b.cyl((x + .04, .2 + i * .7, -.46), (x + .04, .85 + i * .7, .46), .015, seg=5, layer='paint', col='3f6f9f', caps=False)
    for i in range(3):
        y = .25 + i * 1.05
        for z in (-.5, .42): b.box((-w / 2, y - .1, z), (w / 2, y, z + .07), 'paint', 'd07a2a', .006, bottom=True)
        for x in (-.68, .62):
            b.box((x - .55, y, -.48), (x + .55, y + .09, .48), 'planks', 'c8ab84', .008)
            if R.random() < .85:
                q = R.random()
                if q < .5: [b.box((x - .5 + j * .5, y + .09 + k * .3, -.4), (x - .02 + j * .5, y + .38 + k * .3, .4), 'fabric', R.choice(['b48f60', 'c49c68', 'a5825a']), .01) for j in range(2) for k in range(R.randint(1, 2))]
                elif q < .75: [barrel_(b, x + dx, y + .09, 0, R.choice(['3f6b8a', '8a3b2c', '6b7a4a']), .24, .68) for dx in (-.27, .27)]
                else: b.box((x - .5, y + .09, -.4), (x + .5, y + .6, .4), 'planks', 'a08a66', .01)
    return w / 2, .5
def barrel_(b, x, y, z, col, r=.3, h=.88):
    with b.at(x, y, z): b.lathe([(0, 0), (r, 0), (r, h * .3), (r * 1.04, h * .32), (r, h * .34), (r, h * .64), (r * 1.04, h * .66), (r, h * .68), (r, h), (r * .93, h), (r * .92, h - .02), (0, h - .02)], 'paint', col, 14); b.cyl((r * .5, h - .02, 0), (r * .5, h + .015, 0), .04, seg=7, col='333333')
def counter(b, w=2.4, col='8a6a4a'): b.box((-w / 2, 0, -.3), (w / 2, .95, .3), 'planks', col, .02); b.box((-w / 2 - .05, .95, -.36), (w / 2 + .05, 1.0, .36), 'paint', '5a5f60', .015, bottom=True); b.box((w / 2 - .7, 1.0, -.18), (w / 2 - .3, 1.18, .16), 'paint', '2b2d30', .03); b.box((w / 2 - .62, 1.2, -.05), (w / 2 - .38, 1.36, .0), 'paint', '3a3d40', .01, bottom=True); return w / 2, .34
def fridge(b, col='d6d6cf'): b.box((-.36, .05, -.34), (.36, 1.85, .32), 'paint', col, .05); b.box((-.35, 1.22, .32), (.35, 1.235, .33), 'plain', '444444', .002, bottom=True); [b.box((-.3, y, .32), (-.27, y + .3, .37), 'paint', '8c8f90', .008, bottom=True) for y in (.8, 1.3)]; return .38, .36
def coldcase(b, w=2.2): b.box((-w / 2, 0, -.4), (w / 2, 2., -.3), 'paint', 'b8bcbc', .02); b.box((-w / 2, 0, -.3), (w / 2, .35, .4), 'paint', 'b8bcbc', .03); b.box((-w / 2, 1.9, -.3), (w / 2, 2.05, .3), 'paint', '3f6b8a', .02, bottom=True); [b.box((-w / 2 + .05, y, -.3), (w / 2 - .05, y + .02, .25), 'paint', '9aa', .004, bottom=True) if 0 else b.box((-w / 2 + .05, y, -.3), (w / 2 - .05, y + .02, .25), 'paint', '99a0a0', .004, bottom=True) for y in (.8, 1.25, 1.6)]; b.patch((-w / 2 + .1, 1.88, .2), (w - .2, 0, 0), (0, -.02, .05), LAMP, 'cfe4ff', 9); return w / 2, .42
def bed(b, w=1., col='6b7a8a', metal=False):
    c = 'b8bcbc' if metal else 'a08060'; ly = 'paint' if metal else 'planks'
    for x in (-w / 2, w / 2 - .06):
        for z in (-1., .94): b.box((x, 0, z), (x + .06, .75 if z < 0 else .5, z + .06), ly, c, .012)
    b.box((-w / 2, .25, -1.), (w / 2, .33, 1.), ly, c, .01, bottom=True); b.box((-w / 2, .5, -1.0), (w / 2, .75, -.95), ly, c, .01, bottom=True); b.box((-w / 2 + .03, .33, -.95), (w / 2 - .03, .52, .95), 'fabric', 'e0dacb', .07, .4, bottom=True); b.box((-w / 2 - .01, .40, -.35), (w / 2 + .01, .56, .97), 'fabric', col, .08, .4, bottom=True); b.box((-w / 2 + .12, .5, -.9), (w / 2 - .12, .66, -.52), 'fabric', 'f0ebe0', .075, .3, bottom=True); return w / 2, 1.
def table(b, w=1.3, d=.8, h=.75, col='a5825a'):
    b.box((-w / 2, h - .05, -d / 2), (w / 2, h, d / 2), 'planks', col, .015, bottom=True); [b.box((x, 0, z), (x + .06, h - .05, z + .06), 'planks', col, .01) for x in (-w / 2 + .05, w / 2 - .11) for z in (-d / 2 + .05, d / 2 - .11)]
    b.cyl((.2, h, .1), (.2, h + .1, .1), .04, seg=8, layer='paint', col='d8d2c4'); b.cyl((-.2, h, 0), (-.2, h + .02, 0), .12, seg=12, layer='paint', col='e4e0d6'); return w / 2, d / 2
def chair(b, col='8a6a48'): [b.box((x, 0, z), (x + .04, .45, z + .04), 'planks', col, .006) for x in (-.2, .16) for z in (-.2, .16)]; b.box((-.21, .45, -.21), (.21, .49, .21), 'planks', col, .012, bottom=True); [b.box((x, .49, -.2), (x + .04, .95, -.16), 'planks', col, .006, bottom=True) for x in (-.2, .16)]; b.box((-.2, .72, -.2), (.2, .92, -.17), 'planks', col, .01, bottom=True); return .22, .22
def sofa(b, col='6b4a42'): b.box((-.95, .08, -.4), (.95, .42, .4), 'fabric', col, .07, .4, bottom=True); b.box((-.95, .3, -.42), (.95, .88, -.16), 'fabric', col, .09, .4); [b.box((x, .1, -.4), (x + .2, .62, .42), 'fabric', col, .07, .4, bottom=True) for x in (-1.02, .82)]; [b.box((x, .4, -.18), (x + .8, .54, .4), 'fabric', col, .06, .3, bottom=True) for x in (-.81, .01)]; return 1.02, .42
def wardrobe(b, col='8f6f4e'): b.box((-.55, .04, -.28), (.55, 2., .28), 'planks', col, .02); b.box((-.6, 2., -.32), (.6, 2.08, .33), 'planks', col, .015, bottom=True); b.box((-.006, .08, .28), (.006, 1.96, .286), 'plain', '2b2018', .001, bottom=True); [b.cyl((x, 1., .28), (x, 1., .33), .02, seg=6, layer='paint', col='c9b070') for x in (-.07, .07)]; return .56, .3
def stove(b): b.box((-.3, 0, -.3), (.3, .88, .3), 'paint', 'd2d0c8', .02); b.box((-.24, .2, .3), (.24, .58, .315), 'plain', '1d1e20', .01, bottom=True); [b.cyl((x, .88, z), (x, .9, z), .09, seg=10, col='222222') for x in (-.14, .14) for z in (-.13, .13)]; [b.cyl((x, .74, .3), (x, .74, .33), .025, seg=7, col='222222') for x in (-.18, -.06, .06, .18)]; return .31, .31
def kitchen(b, w=1.6): b.box((-w / 2, 0, -.3), (w / 2, .86, .28), 'planks', 'c8c0a8', .015); b.box((-w / 2, .86, -.3), (w / 2, .9, .31), 'paint', '6f6b63', .01, bottom=True); b.box((-w / 2, 1.4, -.3), (w / 2, 2.05, .02), 'planks', 'c8c0a8', .015, bottom=True); b.box((-.25, .885, -.18), (.25, .91, .18), 'paint', '9a9e9e', .008, bottom=True); b.tube([(0, .9, -.2), (0, 1.15, -.2), (0, 1.15, -.02)], .015, 6, 'paint', 'b8bcbc'); return w / 2, .31
def toilet(b): b.lathe([(.12, 0), (.1, .2), (.2, .38), (.21, .41), (.13, .4), (.05, .25)], 'paint', 'e4e4de', 12); b.box((-.2, .38, -.36), (.2, .8, -.18), 'paint', 'e4e4de', .04, bottom=True); return .22, .36
def desk(b): b.box((-.8, .7, -.4), (.8, .75, .4), 'planks', '7f6a50', .012, bottom=True); b.box((-.78, 0, -.38), (-.38, .7, .36), 'planks', '7f6a50', .01); b.box((.72, 0, -.38), (.78, .7, .36), 'planks', '7f6a50', .01); b.box((-.1, .76, -.25), (.38, 1.12, -.2), 'paint', '26282b', .015, bottom=True); b.box((.08, .75, -.24), (.2, .8, -.2), 'paint', '26282b', .005); b.box((-.08, .75, .05), (.35, .775, .2), 'paint', '333639', .006); b.patch((-.6, .756, .15), (.21, 0, 0), (0, 0, -.3), 'fabric', 'e8e4d8', 2); return .8, .4
def locker(b, n=3, col='5f7a72'):
    w = .4 * n
    for i in range(n): x = -w / 2 + .4 * i; b.box((x + .005, .05, -.24), (x + .395, 1.85, .24), 'paint', col, .015); [b.box((x + .1, 1.55 + j * .05, .24), (x + .3, 1.57 + j * .05, .245), 'plain', '22282a', .001, bottom=True) for j in range(3)]; b.box((x + .32, .95, .24), (x + .35, 1.07, .27), 'paint', '9a9e9e', .005, bottom=True)
    return w / 2, .25
def workbench(b): b.box((-1., .82, -.36), (1., .9, .36), 'planks', '9a7a55', .015, bottom=True); [b.box((x, 0, z), (x + .09, .82, z + .09), 'planks', '7a6145', .01) for x in (-.95, .86) for z in (-.32, .23)]; b.box((-.95, .3, -.3), (.95, .34, .3), 'planks', '7a6145', .01, bottom=True); b.box((-.95, .9, -.36), (.95, 1.75, -.32), 'planks', '85694a', .01, bottom=True); b.box((.55, .9, .05), (.75, 1.08, .33), 'rust', '7f96a8', .03); b.box((.5, 1., .1), (.8, 1.06, .16), 'rust', '7f96a8', .01, bottom=True); [b.box((-.8 + i * .22, 1.2, -.32), (-.76 + i * .22, 1.5, -.3), 'paint', c, .006, bottom=True) for i, c in enumerate(('b5462f', '8f9296', 'c9a23f', '8f9296', '3f6b8a', '8f9296'))]; b.box((-.6, .9, -.1), (-.15, 1.08, .15), 'paint', 'b5462f', .02); b.box((-.7, .34, -.2), (-.2, .62, .2), 'planks', 'a08a66', .01); return 1., .38
def crates(b): b.box((-.5, 0, -.45), (.45, .8, .45), 'planks', 'b59a70', .015); b.box((-.4, .8, -.35), (.3, 1.4, .35), 'planks', 'a88c62', .015); [b.box((-.52, y, .44), (.47, y + .09, .47), 'planks', '8f7550', .005, bottom=True) for y in (.02, .69)]; return .5, .47
def boxes(b): b.box((-.45, 0, -.35), (.1, .42, .3), 'fabric', 'b48f60', .01); b.box((.14, 0, -.3), (.55, .34, .25), 'fabric', 'c49c68', .01); b.box((-.35, .42, -.25), (.15, .75, .2), 'fabric', 'a5825a', .01); b.box((-.12, .751, -.25), (-.06, .753, .2), 'plain', 'd8c8a0', .0005, bottom=True); return .52, .36
def medbed(b): e = bed(b, .9, '7fa39a', True); b.cyl((.62, 0, -.8), (.62, 1.9, -.8), .015, seg=6, layer='paint', col='c8cccc'); b.cyl((.62, 1.55, -.8), (.62, 1.8, -.8), .05, seg=8, layer='paint', col='d8e4e8'); b.cyl((.62, 0, -.8), (.62, .04, -.8), .2, seg=10, layer='paint', col='9a9e9e'); return .55, 1.
def curtain(b, w=2.):
    b.cyl((-w / 2, 1.95, 0), (w / 2, 1.95, 0), .015, seg=5, layer='paint', col='b8bcbc'); n = 22
    for i in range(n): x0, x1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; z0, z1 = .06 * math.sin(i * 1.7), .06 * math.sin((i + 1) * 1.7); b.patch((x0, .3, z0), (x1 - x0, 0, z1 - z0), (0, 1.62, 0), 'fabric', 'a9c4bc', 2, both=True)
    return w / 2, .05
def pew(b): b.box((-1.1, .38, -.2), (1.1, .44, .2), 'planks', '8a6540', .012, bottom=True); b.box((-1.1, .44, -.24), (1.1, .95, -.2), 'planks', '8a6540', .012, bottom=True); [b.box((x, 0, -.24), (x + .06, .7, .22), 'planks', '7a5836', .01) for x in (-1.1, 1.04)]; return 1.1, .25
def altar(b): b.box((-1.1, 0, -.4), (1.1, .95, .4), 'planks', '6a4a2c', .03); b.box((-1.2, .95, -.45), (1.2, 1.02, .45), 'fabric', 'b8a878', .02, bottom=True); [(b.cyl((x, 1.02, 0), (x, 1.25, 0), .03, seg=7, layer='paint', col='e8dcc0'), b.cyl((x, 1.26, 0), (x, 1.32, 0), .012, seg=5, layer=LAMP, col='ffb050')) for x in (-.8, -.5, .5, .8)]; return 1.1, .42
def lift(b): [b.box((x, 0, -.2), (x + .3, 2.7, .2), 'paint', 'c2402c', .02) for x in (-1.6, 1.3)]; b.box((-1.6, 2.6, -.12), (1.6, 2.75, .12), 'paint', 'c2402c', .02, bottom=True); [b.box((x, .5, z), (x + .9, .58, z + .1), 'paint', '4a4a4a', .01, bottom=True) for x in (-1.3, .4) for z in (-.7, .6)]; return 1.62, .22
def tires(b):
    for i in range(4):
        with b.at(R.uniform(-.05, .05), .02 + i * .22, R.uniform(-.05, .05)): b.lathe([(.2, .02), (.31, 0), (.35, .05), (.35, .17), (.31, .22), (.2, .2), (.19, .11), (.2, .02)], 'plain', '262627', 14)
    return .35, .35
def bars_cell(b, w=2.6):
    for i in range(int(w / .13)): x = -w / 2 + i * .13; b.cyl((x, 0, 0), (x, 2.5, 0), .014, seg=5, layer='rust', col='9a9a9a', caps=False)
    [b.box((-w / 2, y, -.025), (w / 2, y + .05, .025), 'rust', '9a9a9a', .006, bottom=True) for y in (.05, 1.2, 2.45)]; return w / 2, .05
def benchseat(b): [b.box((-.9 + i * .47, .42, -.22), (-.48 + i * .47, .47, .2), 'paint', '3f6b8a', .02, bottom=True) or b.box((-.9 + i * .47, .5, -.26), (-.48 + i * .47, .9, -.22), 'paint', '3f6b8a', .02, bottom=True) for i in range(4)]; b.box((-.9, .36, -.04), (.95, .42, .02), 'paint', '55595a', .01, bottom=True); [b.box((x, 0, -.2), (x + .05, .38, .16), 'paint', '55595a', .01) for x in (-.7, .7)]; return .95, .28
def furnace(b): b.cyl((0, .1, 0), (0, .95, 0), .28, seg=14, layer='rust', col='8a8078'); b.cyl((0, .95, 0), (0, 2.6, 0), .07, seg=8, layer='rust', col='8a8078'); b.box((-.12, .3, .24), (.12, .55, .3), 'rust', '5a5450', .015, bottom=True); b.patch((-.08, .33, .302), (.16, 0, 0), (0, .16, 0), LAMP, 'ff7a2a', 9); return .3, .3
def rug(s, x, z, w, d, col): s.b.box((x - w / 2, .06, z - d / 2), (x + w / 2, .075, z + d / 2), 'fabric', col, .006); s.b.box((x - w / 2 + .15, .07, z - d / 2 + .15), (x + w / 2 - .15, .08, z + d / 2 - .15), 'fabric', tuple(c * .7 for c in C(col)), .004)

def text(b, t, x, y, z, size, layer=LAMP, col='ffffff', depth=.05, ry=0):
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = size; c.extrude = depth / 2; c.align_x = 'CENTER'; c.resolution_u = 2; o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o)
    with b.at(x, y, z, ry): b.mesh(o, lambda c_, n, m: (layer, col) if n[2] > .5 or abs(n[2]) < .5 and layer != LAMP else ('plain', '2a2a2c') if n[2] > -.5 else None, smooth=False)
    bpy.data.objects.remove(o)
def sign(s, t, w, y, z, size=.5, bg='2b3a48', col='ffd890', b=None, x=0, ry=0):
    b = b or s.b
    with b.at(x, 0, z, ry): b.box((-w / 2, y, 0), (w / 2, y + size * 1.7, .14), 'paint', bg, .03, .8, bottom=True); [b.cyl((q, y + size * .8, -.1), (q, y + size * .8, .02), .03, seg=5, col='444444') for q in (-w / 2 + .2, w / 2 - .2)]; text(b, t, 0, y + size * .42, .15, size, LAMP, col)
def awning(s, x0, x1, y, z, out=1.2, c1='b8442e', c2='d8d0c0', b=None):
    b = b or s.b; n = max(2, round((x1 - x0) / .4))
    for i in range(n): a, c = x0 + (x1 - x0) * i / n, (x1 - x0) / n; b.patch((a, y - .45, z + out), (c, 0, 0), (0, .45, -out), 'fabric', c1 if i % 2 else c2, 2, both=True); b.patch((a, y - .65, z + out), (c, 0, 0), (0, .2, 0), 'fabric', c1 if i % 2 else c2, 2, both=True)
def downpipe(s, x, z, h, b=None): (b or s.b).tube([(x, h, z), (x, .3, z), (x, .1, z + .2)], .05, 7, 'paint', '9a9d9e')
def wallac(s, x, y, z, ry=0, b=None):
    with (b or s.b).at(x, y, z, ry): q = b or s.b; q.box((-.4, 0, .05), (.4, .55, .4), 'paint', 'd2d2ca', .03, bottom=True); q.cyl((-.08, .28, .4), (-.08, .28, .415), .2, seg=14, col='3a3d3e')
def ivy(b, x, y, z, w, h, ry=0, n=16, seed=1):
    q = random.Random(seed)
    with b.at(x, y, z, ry):
        for _ in range(n):
            a, c, s_ = q.uniform(-w / 2, w / 2), q.uniform(0, h) * q.uniform(.4, 1), q.uniform(.35, .7); t = q.uniform(-.25, .25); leaf(b, (a - s_ / 2, c - s_ / 2, q.uniform(.03, .12)), (s_, 0, t * .3), (0, s_, t * .4), 2)
def leaf(b, o, u, v, cell, col='ffffff', N=None):
    """Карточка листвы: клетка атласа 0 хвоя, 1 берёза, 2 куст, 3 трава."""
    o, u, v = (np.asarray(k, float) for k in (o, u, v)); n = norm(np.cross(u, v)) if N is None else N; n = np.asarray(n, float); n = np.tile(n, (4, 1)) if n.ndim == 1 else n; b.add([o, o + u, o + u + v, o + v], n, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2, 3)], LEAF + cell, col)

def upgrades(s, flat=True, roofy=None):
    """Видимые улучшения: 2 — свет, мешки, ставни, бочка; 3 — вышка с прожектором, солнечные панели, флаг."""
    n, w, d = s.name, s.w / 2, s.d / 2; dx, dz, dw = s.m['doors'][0]; a, c = B(), B(); a.meta = {'with': [n]}; c.meta = {'with': [n, n + '_roof']}
    for sg in (-1, 1):
        for r_ in range(3):
            for i in range(4 - r_ % 2):
                with a.at(dx + sg * (dw / 2 + .5 + .42 * i + .2 * (r_ % 2)), r_ * .17, dz + 1.05, R.uniform(-6, 6)): a.box((-.23, 0, -.15), (.23, .2, .15), 'fabric', R.choice(['a89a74', '9c8f6c', 'b0a27c']), .07, .3)
        with a.at(dx + sg * (dw / 2 + .35), 2.45, dz): a.box((-.06, -.05, 0), (.06, .05, .3), 'paint', '3a3d40', .01, bottom=True); a.lathe([(.03, .02), (.13, -.06), (.13, -.09)], 'paint', '3a3d40', 10) if 0 else a.cyl((0, -.08, .3), (0, .04, .3), .13, .05, 10, 'paint', '3a3d40'); a.cyl((0, -.1, .3), (0, -.08, .3), .1, seg=10, layer=LAMP, col='ffd090')
    barrel_(a, -w - .55, 0, d - 1.2, '3f6b8a'); barrel_(a, -w - .55, 0, d - 1.95, '3f6b8a'); a.box((-w - .95, 0, -d + .5), (-w - .3, .85, -d + 1.6), 'paint', 'c98a2a', .05); a.cyl((-w - .6, .85, -d + .7), (-w - .6, 1.15, -d + .7), .04, seg=6, layer='rust'); s.m['lights2'] = [[round(dx, 2), 2.3, round(dz + .8, 2)]]
    y = roofy or s.h + .1
    if flat:
        for i in range(min(4, int(s.w / 2.4))):
            with c.at(-w + 1.5 + i * 2.1, y, -d + 1.6, 0, 1, 28): c.box((-.95, .3, -.6), (.95, .35, .6), 'paint', '8f9698', .01, bottom=True); c.patch((-.9, .355, .55), (1.8, 0, 0), (0, 0, -1.1), GLASS, '1c2f55', 9); [c.box((x, -.1, z), (x + .05, .3, z + .05), 'rust') for x in (-.7, .65) for z in (-.4, .4)]
        X, Z = w - 1.6, d - 1.6; [c.box((X + i - .07, y, Z + j - .07), (X + i + .07, y + 2.6, Z + j + .07), 'planks', '9a8060', .015) for i in (-1, 1) for j in (-1, 1)]; c.box((X - 1.15, y + .9, Z - 1.15), (X + 1.15, y + 1., Z + 1.15), 'planks', 'a58a66', .015, bottom=True); [c.box((X - 1.1, y + 1. + k * .22, Z + j), (X + 1.1, y + 1.18 + k * .22, Z + j + .05), 'planks', '9a8060', .01, bottom=True) for k in range(4) for j in (1.02, -1.07)]; [c.box((X + j, y + 1. + k * .22, Z - 1.), (X + j + .05, y + 1.18 + k * .22, Z + 1.), 'planks', '9a8060', .01, bottom=True) for k in range(4) for j in (1.02, -1.07)]
        with c.at(X, y + 2.6, Z): c.patch((-1.4, 0, 1.4), (2.8, 0, 0), (0, .5, -1.4), 'corrug', 'a8a8a8', 1, both=True); c.patch((1.4, 0, -1.4), (-2.8, 0, 0), (0, .5, 1.4), 'corrug', 'a8a8a8', 1, both=True)
        c.cyl((X, y + 2., Z + 1.1), (X, y + 2.12, Z + 1.35), .16, .2, 12, 'paint', '3a3d40'); c.cyl((X, y + 2.12, Z + 1.35), (X, y + 2.13, Z + 1.37), .18, seg=12, layer=LAMP, col='fff0d0')
    fx = -w + .5; c.cyl((fx, y - .3, d - .4), (fx, y + 3.6, d - .4), .035, seg=7, layer='paint', col='9a9d9e')
    for i in range(6): z0, z1 = .07 * math.sin(i * 1.1), .07 * math.sin((i + 1) * 1.1); c.patch((fx + .04 + i * .2, y + 2.6, d - .4 + z0), (.2, 0, z1 - z0), (0, .85, 0), 'fabric', 'e07a2a', 2, both=True)
    a.done(n + '_up2'); c.done(n + '_up3')
def finish(s, flat=True, roofy=None): s.b.done(s.name); s.r.done(s.name + '_roof'); upgrades(s, flat, roofy)

# ================= ТИПЫ =================
def hut():      # хижина лесника
    s = Bld('hut', 6.4, 5.2, 2.6, 'planks', 'a88f70', 'planks', 'c0a684', title='Хижина лесника', kind='home'); s.fr = '7a5f45'; s.shell([(1.6, .95, 0, 2.05, 'door'), (4.6, 1.1, .9, 1.9, 'win')], [(2.6, 1, .9, 1.9, 'win')], [(3.2, 1, 1, 1.9, 'broken')], [(2.2, 1, .9, 1.9, 'win')])
    for y in np.arange(.15, 2.6, .26):   # брёвна по углам
        for x in (-3.2, 3.2):
            for z in (-2.6, 2.6): s.b.cyl((x - .28, y, z), (x + .28, y, z), .12, seg=7, layer='bark', col='c8b49a'); 
    s.slot('bed', 2.4, -1.25, 0, 'home'); s.slot('desk', -.2, -1.85, 0); s.put(chair, -.2, -.85, 180); s.slot('stove', -2.5, -1.9, 0); s.put(wardrobe, -2.7, .2, 90, 'note'); s.put(crates, 2.5, 1.9, 180, 'tools'); rug(s, .4, .7, 2., 1.4, '8a4a3a'); s.lamp(0, 0, 2.5); s.clutter(5); s.gable(1.9, 'shingle', '7a6a5a', .55, chimney=-2.4)
    s.b.box((-3.1, 0, 2.7), (0, .14, 3.9), 'planks', 'a08868', .02); [s.b.cyl((x, 0, 3.8), (x, 2.4, 3.8), .07, seg=8, layer='bark', col='c8b49a') for x in (-3., -.1)]; s.r.patch((-3.5, 2.05, 4.2), (3.9, 0, 0), (0, .5, -1.5), 'shingle', '7a6a5a', 1, both=True); finish(s, False)
def house():    # деревянный дом с верандой
    s = Bld('house', 10, 8, 2.8, 'siding', 'c9d2c6', title='Жилой дом', kind='home'); s.dc = '7a3b2a'; s.shell([(2.6, 1, 0, 2.1, 'door'), (5.4, 1.4, .85, 2.1, 'win'), (8.2, 1.4, .85, 2.1, 'win')], [(2, 1.3, .85, 2.1, 'broken'), (5.8, 1.3, .85, 2.1, 'win')], [(2.4, 1.3, .85, 2.1, 'win'), (7, 1, 1.3, 2., 'win')], [(2.6, 1.3, .85, 2.1, 'win')])
    s.wall((-5, -.4), (-.6, -.4), [(3.6, .9, 0, 2.05, 'hole')], inner=True, th=.14); s.wall((.6, -3.8), (.6, .4), [(3.3, .9, 0, 2.05, 'hole')], inner=True, th=.14); s.wall((.6, .4), (5, .4), [(1., .9, 0, 2.05, 'hole')], inner=True, th=.14)
    s.put(sofa, 2.9, 1.0, 0, col='56684a'); s.put(table, 2.9, 2.5, 0, w=1.1, d=.6, h=.45); s.put(wardrobe, 4.55, 3.2, 270, 'home'); s.put(kitchen, -3.6, -3.4, 0, 'food'); s.put(fridge, -2.2, -3.4, 0, 'food'); s.slot('stove', -4.3, -1.2, 90); s.slot('desk', -2.4, -1.5, 90); s.put(chair, -1.6, -1.5, 270); s.slot('bed', 4.2, -2.6, 0, 'home'); s.slot('bed', 2.9, -2.6, 0); s.put(wardrobe, 1.1, -2.8, 90, 'home'); s.put(boxes, -4.2, 3.2, 90, 'tools'); rug(s, 2.8, 2.3, 2.6, 1.8, '7a4a42'); rug(s, 2.3, -1.6, 1.4, 1.6, '4a5a6a'); s.lamp(-2.5, -2); s.lamp(2.6, 2); s.lamp(2.8, -1.8); s.clutter(9)
    s.gable(2.5, 'shingle', '7d4f42', chimney=2.6); s.b.box((-5, 0, 4.1), (-.6, .18, 5.7), 'planks', 'a89a86', .02); [s.b.box((x - .06, .18, 5.5), (x + .06, 2.35, 5.62), 'planks', 'e0dccf', .012) for x in (-4.9, -2.9, -.75)]; s.r.patch((-5.3, 2.25, 6.), (5., 0, 0), (0, .62, -1.95), 'shingle', '7d4f42', 1); s.r.patch((-5.3, 2.2, 4.1), (5., 0, 0), (0, 0, 1.9), 'planks', 'b0a896', 2)
    for i in range(9): x = -4.85 + i * .24; s.b.box((x, .18, 5.53), (x + .04, .95, 5.58), 'planks', 'e0dccf', .006)
    s.b.box((-4.9, .95, 5.5), (-2.9, 1.02, 5.61), 'planks', 'e0dccf', .01, bottom=True); downpipe(s, 5.08, 4.1, 2.7); ivy(s.b, 5.02, .1, 1.5, 3., 2.2, 90, 26, 3); finish(s, False)
def brickhouse():   # кирпичный дом
    s = Bld('brickhouse', 9, 9, 3, 'brick', 'd8b8a4', title='Кирпичный дом', kind='home'); s.dc = '3f5a4a'; s.shell([(4.5, 1.1, 0, 2.15, 'door'), (1.8, 1.6, .85, 2.2, 'win'), (7.2, 1.6, .85, 2.2, 'broken')], [(2.4, 1.3, .85, 2.2, 'win'), (6.6, 1.3, .85, 2.2, 'win')], [(2.4, 1.3, .85, 2.2, 'win'), (6.6, 1.2, .85, 2.2, 'win')], [(4.5, 1.3, .85, 2.2, 'win')])
    s.wall((-4.5, .6), (4.5, .6), [(3.3, .95, 0, 2.1, 'hole'), (6.6, .95, 0, 2.1, 'hole')], inner=True, th=.14); s.wall((-.1, -4.26), (-.1, .5), [], inner=True, th=.14)
    s.put(sofa, -2.6, 3.7, 180, col='7a5a3a'); s.put(table, -2.6, 2.3, 0, w=1.2, d=.6, h=.45); s.slot('desk', 3.3, 3.8, 180, 'note'); s.put(wardrobe, 4.1, 1.4, 270, 'home'); s.put(kitchen, -3.2, -3.9, 0, 'food', w=2.); s.slot('stove', -1.6, -3.8, 0, 'food'); s.put(table, -2.9, -1.4, 0); s.put(chair, -2.9, -.7, 180); s.slot('bed', 3.6, -3.2, 0, 'home'); s.slot('bed', 1., -3.2, 0); s.put(boxes, 3.7, -.2, 180, 'tools'); rug(s, -2.6, 2.3, 2.6, 1.8, '6a4438'); s.lamp(-2.5, 2.4); s.lamp(2.6, 2.4); s.lamp(-2.4, -2); s.lamp(2.3, -2); s.clutter(8, 3); s.gable(2.8, 'corrug', 'a5523f', .4, axis='z', chimney=1.2); awning(s, -1., 1., 2.75, 4.5, 1., '56707a', '56707a'); downpipe(s, -4.6, 4.6, 2.9); ivy(s.b, -4.52, .1, -2, 3.5, 2.6, 270, 26, 8); finish(s, False)
def shop():
    s = Bld('shop', 12, 9, 3.6, 'plaster', 'd8cfb8', 'plaster', 'd4d8d0', 'tiles', 'd8d8d0', title='Магазин', kind='shop'); s.fr = '4a5558'; s.dc = '4a5558'
    s.shell([(2.6, 3.6, .5, 2.7, 'shop'), (6, 1.6, 0, 2.5, 'door'), (9.4, 3.6, .5, 2.7, 'shop')], [(6.6, 1.1, 0, 2.2, 'door')], [(3, 1.2, 1.8, 2.5, 'bars'), (9, 1.2, 1.8, 2.5, 'bars')], [(3, 1.2, 1.4, 2.5, 'broken')]); s.wall((-6, -2.2), (6, -2.2), [(9.6, 1, 0, 2.1, 'hole')], inner=True, th=.14)
    for x in (-4.3, -2.2, 2.0): s.put(shelf, x, .9, 90, 'food' if x < 0 else 'home', w=2.4, full=.7); s.put(shelf, x + .46, .9, 270, None, w=2.4, full=.6)
    s.put(counter, 4.6, 2.2, 270, 'cash'); s.put(coldcase, -4.5, -1.75, 0, 'food'); s.put(coldcase, -2., -1.75, 0, 'food'); s.slot('rack', -4.2, -3.7, 0, 'store'); s.slot('rack', -1.2, -3.7, 0, 'store'); s.put(boxes, 1.5, -3.9, 0, 'store'); s.put(crates, 5.3, -3.9, 0, 'store'); [s.lamp(x, z) for x, z in ((-3.4, 1.4), (.6, 1.6), (4.2, .6), (-1, -3.2))]; s.clutter(16, 2)
    s.flat(stuff=8, seed=4); sign(s, 'МАГАЗИН «ВЕСНА»', 7.4, 3.0, 4.52, .55, '7a2f26', 'ffd890', s.b); awning(s, -5.6, -1.4, 2.95, 4.52, 1.1); awning(s, 1.4, 5.6, 2.95, 4.52, 1.1); wallac(s, 6., 2.3, 1.8, 90); downpipe(s, -5.8, 4.55, 3.5); ivy(s.b, -6.02, .1, 1, 4, 2.8, 270, 30, 5); finish(s, True, s.h + .1)
def gas():      # заправка: навес, колонки, магазинчик
    s = Bld('gas', 9, 6.5, 3.4, 'tiles', 'e0ded2', 'plaster', 'd0d4d0', 'tiles', 'ccccc4', title='Заправка', kind='gas'); s.fr = s.dc = '3a4448'; s.shell([(2.6, 3.4, .5, 2.6, 'shop'), (5.4, 1.4, 0, 2.4, 'door'), (7.6, 1.8, .5, 2.6, 'shop')], [(3.2, 1.2, 1.2, 2.3, 'broken')], [(2, 1, 0, 2.1, 'door'), (6, 1.2, 1.7, 2.4, 'bars')], [(3.2, 1.6, 1, 2.4, 'win')])
    s.put(shelf, -3., .3, 90, 'food', w=2.2); s.put(shelf, -1.4, .3, 90, 'home', w=2.2); s.put(counter, 3., .9, 270, 'cash'); s.put(coldcase, -2.6, -2.75, 0, 'food'); s.slot('desk', .6, -2.6, 0, 'note'); s.put(shelf, 4., -1.6, 270, 'tools', w=1.4); s.lamp(-2.2, .4); s.lamp(2, .6); s.clutter(8, 5); s.flat(stuff=4, seed=9); sign(s, 'СЕВЕРНАЯ', 5, 2.75, 3.27, .5, '24435a', 'fff0d0')
    b = s.r; [s.b.box((x - .22, 0, z - .22), (x + .22, 4.7, z + .22), 'paint', 'd8d6cc', .05) or s.solid(x - .22, z - .22, x + .22, z + .22) for x in (-3.6, 3.6) for z in (8.5,)]
    c = B(); c.meta = {'with': ['gas']}; c.box((-6.5, 4.7, 5.4), (6.5, 5.35, 11.6), 'paint', 'e0ded4', .08, 1, top=('tar', 'ffffff'), bottom=True); c.box((-6.53, 4.85, 5.37), (6.53, 5.1, 11.63), 'paint', 'c2402c', .02, bottom=True); [c.box((x - .5, 4.66, z - .2), (x + .5, 4.7, z + .2), LAMP, 'fff4dc', .001, 9, bottom=True) for x in (-4, 0, 4) for z in (7, 10)]; text(c, 'СЕВЕРНАЯ  АИ-95', 0, 4.93, 11.66, .42, LAMP, 'fff4dc')
    with c.at(3.2, 5.4, 8, 20): junk(c, R)
    c.done('gas_canopy'); s.m['lights'] += [[-3, 4.3, 8.5], [3, 4.3, 8.5]]
    for x in (-3.6, 3.6):
        s.b.box((x - .7, 0, 6.6), (x + .7, .16, 10.4), 'concrete', 'b0aba0', .05)
        for z in (7.2, 9.8):
            with s.b.at(x, .16, z): s.b.box((-.34, 0, -.24), (.34, 1.55, .24), 'paint', 'c2402c', .05); s.b.box((-.38, 1.5, -.28), (.38, 1.8, .28), 'paint', 'e8e6dc', .05, bottom=True); [s.b.patch((-.24 * q, 1.0, .245 * q), (.48 * q, 0, 0), (0, .35, 0), LAMP, '9fd0c0', 9) for q in (1, -1)]; s.b.tube([(.36, 1.1, 0), (.55, .5, 0), (.5, .3, .1), (.4, .9, .15)], .018, 5, 'plain', '222222'); s.b.box((.34, .85, .08), (.42, 1.1, .16), 'plain', '222222', .02, bottom=True)
            s.solid(x - .4, z - .3, x + .4, z + .3)
    finish(s, True, s.h + .1)
def clinic():
    s = Bld('clinic', 14, 9, 3.3, 'tiles', 'dfe6e0', 'plaster', 'd2ddd6', 'tiles', 'dce0dc', title='Медпункт', kind='clinic'); s.fr = 'dfe6e0'; s.dc = '4f8a78'; f = [(2, 1.6, .8, 2.3, 'win'), (4.6, 1.6, .8, 2.3, 'broken'), (7, 1.8, 0, 2.4, 'door'), (9.6, 1.6, .8, 2.3, 'win'), (12.2, 1.6, .8, 2.3, 'win')]; sd = [(2.4, 1.4, .8, 2.3, 'win'), (6.6, 1.4, .8, 2.3, 'win')]; bk = [(x, 1.4, .8, 2.3, 'win') for x in (2, 5, 9, 12)]
    s.shell(f, sd, bk, sd); s.shell([(x, 1.6, .8, 2.3, 'win') for x in (2, 4.6, 7, 9.6, 12.2)], sd, bk, sd, 3.3, 3.2, s.r, False); s.r.box((-7.06, 3.2, -4.56), (7.06, 3.42, 4.56), 'paint', '4f8a78', .02, 2, bottom=True)
    s.wall((-7, .3), (7, .3), [(2.6, 1, 0, 2.1, 'hole'), (7, 1.6, 0, 2.2, 'hole'), (11.6, 1, 0, 2.1, 'hole')], inner=True, th=.14); s.wall((-2.2, -4.26), (-2.2, .2), [], inner=True, th=.14); s.wall((2.2, .2), (2.2, -4.26), [], inner=True, th=.14)
    s.put(counter, 0, 1.4, 0, 'cash', w=2.6, col='b8c8bc'); s.put(benchseat, -4.6, 1.0, 0); s.put(benchseat, 4.6, 1.0, 0); s.put(locker, 6.4, 2.6, 270, 'med', col='8fa8a0'); [s.slot('med', x, -3.1, 0, 'med' if x in (-6., 6.) else None) for x in (-6., -3.6, 3.6, 6.)]; s.put(curtain, -4.8, -3.1, 90); s.put(curtain, 4.8, -3.1, 90); s.put(desk, 0, -3.5, 0, 'note'); s.put(locker, -1.4, -1., 90, 'med', n=2, col='8fa8a0'); s.put(shelf, 1.75, -1.6, 270, 'med', w=1.4); [s.lamp(x, z, None, 'e8f4ff') for x, z in ((0, 2.6), (-4.6, 2.4), (4.6, 2.4), (-4.6, -2), (4.6, -2), (0, -2))]; s.clutter(12, 7)
    s.flat(6.5, 9, seed=12); sign(s, 'БОЛЬНИЦА', 4.6, 2.75, 4.56, .5, '2f6a5a', 'e8fff4'); s.b.box((-1.7, 2.6, 4.5), (1.7, 2.72, 6.4), 'concrete', 'c0c4be', .03, bottom=True); [s.b.cyl((x, 0, 6.2), (x, 2.6, 6.2), .08, seg=9, layer='paint', col='dfe6e0') for x in (-1.5, 1.5)]
    with s.r.at(-5.4, 4.2, 4.56): s.r.box((-.6, -.2, 0), (.6, .2, .12), LAMP, '6fe0b0', .02, bottom=True); s.r.box((-.2, -.6, 0), (.2, .6, .12), LAMP, '6fe0b0', .02, bottom=True)
    wallac(s, 2.9, 4., 4.5, 0, s.r); wallac(s, -7., 4.1, 1, 270, s.r); downpipe(s, 6.8, 4.55, 6.4, s.r); finish(s, True, 6.6)
def garage():
    s = Bld('garage', 12, 9, 4, 'corrug', '8fa0a8', 'corrug', 'b8bcbc', 'concrete', 'b0aca4', title='Автомастерская', kind='garage'); s.dc = '9a4a2a'; s.shell([(2.6, 3.4, 0, 3.1, 'gate'), (6.6, 3.4, 0, 3.1, 'gate'), (10.4, 1, 0, 2.1, 'door')], [(4.5, 2.4, 1.6, 2.7, 'win')], [(3, 1.8, 1.8, 2.7, 'win'), (8.6, 1.8, 1.8, 2.7, 'broken')], [(4.5, 2.4, 1.6, 2.7, 'win')])
    s.wall((2.9, 4.26), (2.9, .4), [(2.6, 1, 0, 2.1, 'hole')], inner=True, th=.14); s.wall((2.9, .4), (6, .4), [], inner=True, th=.14); s.put(desk, 4.8, 1.1, 0, 'cash'); s.put(lift, -3.4, .4, 0); s.slot('bench', -3.8, -3.8, 0, 'tools'); s.slot('bench', -.8, -3.8, 0, 'tools'); s.put(shelf, 5.5, -1.6, 270, 'tools', w=2.2, h=2.); s.put(shelf, 5.5, -3.4, 270, 'store', w=1.4, h=2.); [s.put(tires, x, z) for x, z in ((2.2, -4.), (1.4, -4.), (-5.5, 3.6))]; barrel_(s.b, 3.3, .06, -3.9, '3f6b8a'); barrel_(s.b, 4., .06, -3.9, '8a3b2c'); s.solid(3., -4.3, 4.3, -3.6); s.b.patch((-1.3, .066, 2.5), (1.6, 0, 0), (0, 0, -1.6), 'tar', '4a4a4a', 2); [s.lamp(x, z) for x, z in ((-3.4, 1), (.6, 0), (4.4, 2.4), (3.6, -2))]; s.clutter(8, 11)
    s.gable(1.5, 'corrug', '8a9298', .3); sign(s, 'АВТОСЕРВИС', 5.4, 3.35, 4.66, .48, '2b2f33', 'ffb860', x=-1.4); s.b.box((6.02, 2.8, -2), (6.7, 3.4, -1), 'paint', 'b8bcb8', .04, bottom=True); ivy(s.b, 6.02, .1, 2.4, 2.4, 3, 90, 18, 15); finish(s, False)
def warehouse():    # большой цех, как на референсе: ворота, стеллажи, техника на крыше
    s = Bld('warehouse', 22, 13, 5.4, 'corrug', '5f6a74', 'corrug', 'a8b0b4', 'concrete', 'a8a49c', title='Склад', kind='warehouse'); s.fr = '3a4044'; s.dc = 'c2782a'; s.shell([(3.6, 4, 0, 3.9, 'gate'), (9.4, 4, 0, 3.9, 'gate'), (15.2, 4, 0, 3.9, 'gate'), (19.4, 1.1, 0, 2.2, 'door')], [(3.4, 2.6, 3.3, 4.4, 'win'), (9, 3.6, 0, 3.6, 'gate')], [(x, 2.6, 3.3, 4.4, 'win') for x in (3, 7.5, 12, 16.5)], [(4, 2.6, 3.3, 4.4, 'win'), (9, 2.6, 3.3, 4.4, 'broken')])
    for x in (-9., -6.2, -3.4, -.6, 2.2): s.slot('rack', x, -5.7, 0, 'store')
    for x in (-9., -5.6): s.put(rack, x, -2.2, 0, 'store'); s.put(rack, x, -1.1, 180, None)
    s.put(crates, 9.6, -5.4, 0, 'store'); s.put(crates, 8.2, -5.6, 0, 'tools'); s.put(boxes, 9.8, 3.6, 270, 'home'); s.put(workbench, 6.6, -5.9, 0, 'tools'); s.put(desk, 9.6, 5.5, 180, 'cash'); [barrel_(s.b, x, .06, z, c) for x, z, c in ((-10.3, 1.8, '3f6b8a'), (-10.3, 2.6, 'c2782a'), (-9.6, 1.9, '3f6b8a'))]; s.solid(-10.7, 1.4, -9.2, 3.)
    with s.b.at(.8, .06, -1.6, 30):        # погрузчик
        b = s.b; b.box((-.55, .25, -1.), (.55, .95, .7), 'paint', 'd89a2a', .08); b.box((-.5, .95, -.9), (.5, 1.2, -.2), 'paint', '33363a', .06, bottom=True); [b.cyl((x, .95, z), (x * .9, 2.1, z * .8), .03, seg=6, layer='paint', col='2b2d30') for x in (-.5, .5) for z in (-.85, .6)]; b.box((-.52, 2.1, -.75), (.52, 2.15, .55), 'paint', '2b2d30', .02, bottom=True); [b.box((x, .05, .7), (x + .1, 2.4, .8), 'paint', '2b2d30', .01) for x in (-.4, .3)]; [b.box((x, .06, .8), (x + .12, .11, 1.8), 'rust', '9a9a9a', .01, bottom=True) for x in (-.36, .24)]
        for x in (-.6, .42):
            for z in (-.7, .4): b.cyl((x, .26, z), (x + .18, .26, z), .26, seg=14, col='222222')
    s.solid(.0, -2.7, 1.7, -.4)
    for x in np.arange(-8.25, 11, 5.5): s.b.box((x - .1, 4.9, -6.4), (x + .1, 5.3, 6.4), 'paint', 'c2782a', .02, 3, bottom=True); [s.b.box((x - .14, 0, z - .14), (x + .14, 5., z + .14), 'paint', '6a7074', .02) for z in (-6.3, 6.15)]
    [s.lamp(x, z, 4.8) for x in (-7.4, -1.6, 4.2, 9.) for z in (-3.6, 2.6)]; s.clutter(16, 21); s.flat(stuff=14, par=.4, col='8a9098', seed=33)
    with s.r.at(-7, s.h, -3): s.r.cyl((0, 0, 0), (0, 2.6, 0), .3, seg=14, layer='rust', col='a8a8a8'); s.r.cyl((1, 0, 0), (1, 2.2, 0), .22, seg=14, layer='rust', col='a8a8a8'); s.r.tube([(0, 1.4, 0), (3.2, 1.4, 0), (3.2, .1, 0)], .16, 10, 'rust', '8a8a8a')
    sign(s, 'СКЛАД №2', 4.4, 4.25, 6.52, .55, 'c2782a', 'fff0d8', x=-1.6); [s.b.box((x - .28, 3.95 + .32, 6.56), (x + .28, 4.42, 6.95), 'paint', '2b2d30', .03, bottom=True) or s.b.box((x - .22, 4.24, 6.6), (x + .22, 4.27, 6.9), LAMP, 'ffc880', .001, 9, bottom=True) for x in (-7.4, 4.2)]; downpipe(s, -10.8, 6.55, 5.3); downpipe(s, 10.8, 6.55, 5.3); ivy(s.b, -11.02, .1, -2, 6, 3.6, 270, 40, 27); finish(s, True, s.h + .1)
def flats(name='flats', fl=3, ext='brick', ec='cfa890', seed=1):   # многоэтажка: первый этаж — подъезд и две квартиры
    s = Bld(name, 15, 9.5, 3, ext, ec, title='Многоэтажка', kind='flats'); R.seed(seed); s.fr = 'dcd8cc'; s.dc = '4a4038'; wx = (1.7, 4.6, 10.4, 13.3); k = lambda: R.choice(['win', 'win', 'win', 'broken']); W = lambda y0=.85: [(x, 1.5, y0, 2.25, k()) for x in wx]; sd = lambda: [(2.6, 1.3, .85, 2.25, k()), (6.8, 1.3, .85, 2.25, k())]
    s.shell(W() + [(7.5, 1.5, 0, 2.3, 'door')], sd(), W(), sd())
    for i in range(1, fl):
        y = 3 * i; s.shell(W() + [(7.5, 1.1, .7, 2.3, 'win')], sd(), W(), sd(), y, 3, s.r, False); s.r.box((-7.56, y - .1, -4.81), (7.56, y + .1, 4.81), 'concrete', 'b8b2a6', .02, 2.5, bottom=True)
        for x in (-2.9, 2.9):      # балконы
            if R.random() < .85:
                s.r.box((x - 1.2, y - .02, 4.75), (x + 1.2, y + .12, 5.95), 'concrete', 'b0aca0', .02, bottom=True); c = R.choice(['7f9a94', 'a86a4a', 'b8b09a', '6a7a8a']); s.r.box((x - 1.2, y + .12, 5.87), (x + 1.2, y + 1.05, 5.93), 'corrug', c, .01, bottom=True); [s.r.box((x + q, y + .12, 4.75), (x + q + .06, y + 1.05, 5.9), 'corrug', c, .01, bottom=True) for q in (-1.2, 1.14)]
                if R.random() < .5: [s.r.patch((x - .9 + j * .5, y + 1.1, 5.4), (.42, 0, 0), (0, .6, .02), 'fabric', R.choice(['b8b4a8', '8a5a5a', '5a6a8a']), 2, both=True) for j in range(4)]; s.r.cyl((x - 1.1, y + 1.7, 5.4), (x + 1.1, y + 1.7, 5.4), .008, seg=4, col='888888')
    s.wall((-1.7, 4.5), (-1.7, -4.5), [(3.4, .95, 0, 2.1, 'hole')], inner=True, th=.14); s.wall((1.7, -4.5), (1.7, 4.5), [(5.6, .95, 0, 2.1, 'hole')], inner=True, th=.14)
    s.wall((-7.5, -.3), (-1.8, -.3), [(4.2, .95, 0, 2.1, 'hole')], inner=True, th=.14); s.wall((1.8, -.3), (7.5, -.3), [(1.5, .95, 0, 2.1, 'hole')], inner=True, th=.14)
    for i in range(10): s.b.box((-1.5, i * .17, -2.2 - i * .24), (.0, .17 + i * .17, -1.95 - i * .24), 'concrete', 'b0aca4', .012)
    s.solid(-1.5, -4.6, 0, -1.9); s.put(locker, 1.3, -3.4, 270, 'home', n=2, col='6a7a72')
    s.put(sofa, -4.8, .25, 0, col='5a4a6a'); s.put(table, -4.8, 1.7, 0, w=1.1, d=.6, h=.45); s.put(wardrobe, -7., 3.6, 90, 'home'); s.put(kitchen, -5.8, -4.1, 0, 'food'); s.slot('stove', -4.5, -4., 0, 'food'); s.put(table, -5.4, -1.8, 0, w=1.); s.put(toilet, -2.3, -4., 0); s.slot('bed', 6.7, 3.1, 180, 'home'); s.slot('bed', 5.6, 3.1, 180); s.put(wardrobe, 2.55, 3.9, 180, 'home'); s.slot('desk', 4.1, 3.9, 180, 'note'); s.put(kitchen, 5.6, -4.1, 0, 'food'); s.put(fridge, 7., -2.8, 270, 'food'); s.put(table, 4.2, -1.9, 0); s.put(boxes, 2.4, -3.9, 0, 'tools'); rug(s, -4.8, 1.7, 2.8, 1.9, '6a3a3a'); rug(s, 4.4, 1.8, 2, 1.4, '3a5a5a')
    [s.lamp(x, z) for x, z in ((0, 1.5), (-4.6, 2), (-4.6, -2.2), (4.6, 2), (4.6, -2.2))]; s.clutter(14, seed); s.flat(3 * fl, 8, seed=seed + 40); s.b.box((-1.4, 2.5, 4.75), (1.4, 2.62, 6.3), 'concrete', 'a8a49a', .03, bottom=True); [s.b.box((x, 0, 6.05), (x + .16, 2.5, 6.2), 'concrete', 'a8a49a', .02) for x in (-1.35, 1.19)]
    for i in range(4): wallac(s, R.choice([-6.6, -4.4, 4.4, 6.6]), 3 * R.randint(1, fl - 1) + .1, 4.75, 0, s.r)
    with s.r.at(-4, 3 * fl + .1, 0): s.r.cyl((0, 0, 0), (0, 3, 0), .03, seg=6, layer='rust'); [s.r.cyl((-.6 + i * .1, 2. + i * .25, 0), (.6 - i * .1, 2. + i * .25, 0), .012, seg=4, layer='rust') for i in range(4)]
    downpipe(s, -7.4, 4.85, 3 * fl, s.r); downpipe(s, 7.4, 4.85, 3 * fl, s.r); ivy(s.r, 7.52, 3, 1, 5, 2.6, 90, 30, seed); ivy(s.b, 7.52, .1, 1, 6, 3, 90, 36, seed + 2); finish(s, True, 3 * fl + .1); R.seed(seed + 5)
def police():
    s = Bld('police', 14, 10, 3.4, 'concrete', 'c0c4c6', 'plaster', 'c4ccd0', 'tiles', 'b8bcbc', title='Отделение полиции', kind='police'); s.fr = '3a4650'; s.dc = '2f4a6a'; f = [(2, 1.6, 1, 2.3, 'bars'), (4.6, 1.6, 1, 2.3, 'bars'), (7, 1.7, 0, 2.4, 'door'), (9.6, 1.6, 1, 2.3, 'bars'), (12.2, 1.6, 1, 2.3, 'bars')]; sd = [(2.6, 1.4, 1.2, 2.3, 'bars'), (7, 1.4, 1.2, 2.3, 'bars')]; s.shell(f, sd, [(3, 1.4, 1.4, 2.3, 'bars'), (11, 1, 0, 2.1, 'door')], sd)
    s.wall((-7, -.2), (7, -.2), [(3, 1, 0, 2.1, 'hole'), (11, 1, 0, 2.1, 'hole')], inner=True, th=.14); s.wall((0, -4.76), (0, -.3), [], inner=True, th=.14); s.put(counter, 0, 1.6, 0, 'cash', w=3, col='6a7a8a'); s.put(benchseat, -5.2, 4.3, 180); s.put(desk, -5.4, 1.2, 0, 'home'); s.put(desk, 5.2, 1.2, 0, 'note'); s.put(locker, 6.4, 3.4, 270, 'arms', col='3f5668'); s.slot('arms', .6, -2.4, 90, 'arms'); s.put(rack, 3.6, -4.2, 0, 'arms', h=2.6); s.put(bars_cell, -5.4, -2.3, 0); s.put(bars_cell, -2.1, -2.3, 0, w=1.6); s.put(bed, -6., -3.7, 0, None, w=.8, metal=True); s.put(toilet, -.6, -4.3, 0); [s.lamp(x, z, None, 'e8f0ff') for x, z in ((-4, 2.4), (0, 2.8), (4.4, 2.4), (3.4, -2.4), (-3.6, -1.4))]; s.clutter(12, 31)
    s.flat(stuff=7, seed=52); sign(s, 'ПОЛИЦИЯ', 4.4, 2.75, 5.02, .55, '1f3a62', 'e8f0ff'); 
    with s.r.at(5, s.h, -3): [s.r.cyl((x, 0, z), (0, 6, 0), .04, seg=5, layer='rust', col='c86a4a') for x in (-.5, .5) for z in (-.5, .5)]; [s.r.cyl((-.5 + .08 * i, i, -.5 + .08 * i), (.5 - .08 * i, i, .5 - .08 * i), .02, seg=4, layer='rust', col='c86a4a') for i in range(6)]; s.r.cyl((0, 6, 0), (0, 6.15, 0), .07, seg=8, layer=RED, col='ff3020')
    finish(s, True, s.h + .1)
def church():
    s = Bld('church', 8, 13, 4.6, 'plaster', 'e4e0d2', 'plaster', 'ddd4be', 'planks', 'a88a66', title='Церковь', kind='church'); s.fr = '6a5a48'; s.dc = '5a3a26'; w = [(x, 1, 1.4, 3.5, 'win') for x in (2.4, 5.2, 8, 10.8)]; s.shell([(4, 1.7, 0, 2.7, 'door')], w, [(4, 1.4, 1.8, 3.8, 'win')], w)
    for z in (1.8, .2, -1.4, -3.): s.put(pew, -2.1, z, 180); s.put(pew, 2.1, z, 180)
    s.put(altar, 0, -5.4, 0, 'note'); s.put(crates, 3.2, 5.4, 180, 'food'); s.b.box((-.9, .06, -4.6), (.9, .075, 6.2), 'fabric', '8a2f2a', .005, 1); s.lamp(0, 2.5, 4.4); s.lamp(0, -3, 4.4); s.clutter(6, 41); s.gable(3.4, 'corrug', '5a7a6a', .4, axis='z'); b = s.r
    with b.at(0, 0, 4.9): 
        for sx, sz, ry in ((0, 1.62, 0), (1.62, 0, 90), (0, -1.62, 180), (-1.62, 0, 270)):
            with b.at(0, 0, 0, ry): b.patch((-1.6, 4.4, 1.6), (3.2, 0, 0), (0, 5.4, 0), 'plaster', 'e4e0d2', .9); b.box((-.45, 7.6, 1.56), (.45, 9.2, 1.62), 'plain', '1e1c1a', .02, bottom=True); b.box((-.6, 7.45, 1.56), (.6, 7.58, 1.72), 'concrete', 'c0bab0', .02, bottom=True)
        b.box((-1.8, 9.7, -1.8), (1.8, 9.95, 1.8), 'concrete', 'c0bab0', .04, bottom=True); b.lathe([(1.7, 9.95), (1.25, 10.6), (1.35, 11.1), (1.3, 11.7), (.95, 12.4), (.4, 13.1), (.12, 13.7), (.05, 14.2)], 'paint', '3f7a6a', 20); b.box((-.04, 14.1, -.04), (.04, 15.3, .04), 'paint', 'd8b050', .01, bottom=True); b.box((-.35, 14.75, -.035), (.35, 14.83, .035), 'paint', 'd8b050', .01, bottom=True)
    [s.b.box((-1.6, 0, 6.5 + .4 * i), (1.6, .3 - .1 * i, 6.9 + .4 * i), 'concrete', 'b0aca0', .02) for i in range(3)] if 0 else None; ivy(s.b, -4.02, .1, 3, 4, 3, 270, 26, 44); finish(s, False)
def station():
    s = Bld('station', 18, 8, 4, 'plaster', 'd8b88a', 'plaster', 'd8ccb0', 'tiles', 'c8bca4', title='Вокзал', kind='station'); s.fr = 'e8e0cc'; s.dc = '5a4030'; ww = lambda xs: [(x, 1.4, .9, 3., R.choice(['win', 'win', 'broken'])) for x in xs]; s.shell(ww((2, 4.6, 13.4, 16)) + [(9, 2.2, 0, 3., 'door')], ww((4,)), ww((2, 4.6, 13.4, 16)) + [(9, 2.2, 0, 3., 'dopen')], ww((4,)))
    s.wall((-3.6, 3.76), (-3.6, -3.76), [(2.2, 1, 0, 2.1, 'hole')], inner=True, th=.14); s.wall((3.6, -3.76), (3.6, 3.76), [(5, 1, 0, 2.1, 'hole')], inner=True, th=.14); s.put(benchseat, -1.6, 0, 90); s.put(benchseat, 1.6, 0, 270); s.put(counter, -4.4, .6, 90, 'cash', w=2.6); s.put(desk, -7.6, -3., 0, 'note'); s.put(locker, -8.4, 1.4, 90, 'home', n=4); s.slot('rack', 8.2, -1.2, 270, 'store'); s.put(crates, 7.8, 3, 180, 'store'); s.put(boxes, 5.2, -3.3, 0, 'store'); s.put(workbench, 5.6, 3.5, 180, 'tools'); [s.lamp(x, 0) for x in (-6.4, 0, 6.2)]; s.clutter(12, 61)
    s.gable(2.4, 'corrug', '7a4a3a', .5); b = s.r
    with b.at(0, 4, 0): b.box((-2.2, 0, -4.2), (2.2, 2.6, 4.2), 'plaster', 'd8b88a', .03, .9, bottom=True); b.box((-2.4, 2.6, -4.4), (2.4, 2.85, 4.4), 'concrete', 'c0b8a8', .03, 2, bottom=True); [b.cyl((0, 1.6, 4.2 * q), (0, 1.6, 4.28 * q), .6, seg=20, layer=LAMP, col='fff0d0') for q in (1, -1)]; b.box((-.03, 1.6, 4.28), (.03, 2.05, 4.31), 'plain', '222222', .005, bottom=True); b.box((-.02, 1.58, 4.28), (.32, 1.63, 4.31), 'plain', '222222', .005, bottom=True)
    sign(s, 'СЕВЕРСК', 4, 3.05, 4.02, .5, '6a3a2a', 'fff0d0'); sign(s, 'СЕВЕРСК', 4, 3.05, -4.02, .5, '6a3a2a', 'fff0d0', ry=180); finish(s, False)
def barn():
    s = Bld('barn', 9, 11, 3.6, 'planks', 'b0563c', 'planks', 'a08a70', 'gravel', 'c0a884', title='Амбар', kind='farm'); s.fr = 'e0d8c8'; s.shell([(4.5, 3.2, 0, 3.1, 'gate')], [(3, 1, 1.5, 2.4, 'win'), (8, 1, 1.5, 2.4, 'broken')], [(4.5, 1.1, 0, 2.2, 'dopen')], [(5.5, 1, 1.5, 2.4, 'win')])
    for x, z, y in ((-3.4, -4.2, 0), (-3.4, -2.6, 0), (-2.2, -4.2, 0), (-3.4, -3.4, .75), (3.4, -4.2, 0)):
        with s.b.at(x, .06 + y, z, 90): s.b.cyl((-.7, .55, 0), (.7, .55, 0), .55, seg=16, layer='gravel', col='ffe08a')
    s.solid(-4.2, -5, -1.6, -1.8); s.solid(2.7, -5, 4.2, -3.4); s.put(crates, 3.6, 0, 270, 'food'); s.slot('bench', 3.9, 3., 270, 'tools'); s.put(boxes, -3.7, 3.8, 90, 'food'); [s.b.box((x - .1, 0, z - .1), (x + .1, 3.6, z + .1), 'planks', '8a7a64', .015) for x in (-1.6, 1.6) for z in (-2., 2.)]; s.lamp(0, 0, 3.4); s.clutter(4, 71); s.gable(3.2, 'corrug', '9a6a58', .4, axis='z'); finish(s, False)
def all_buildings():
    hut(); house(); brickhouse(); shop(); gas(); clinic(); garage(); warehouse(); flats('flats', 3, 'brick', 'cfa890', 1); flats('panel', 4, 'concrete', 'c8c4b8', 7); police(); church(); station(); barn()
