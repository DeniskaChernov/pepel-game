# Построитель сеток мира: стены с проёмами, скруглённые тела, трубы, лофты. Координаты игры: X вправо, Y вверх, +Z — фасад.
# Вершина несёт слой текстурной ленты (см. tools/textures.py) и цвет; затенение (AO) запекает Cycles в альфу цвета.
import bpy, bmesh, math, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from pack import pack, mend
import numpy as np

LAYERS = ['plain', 'brick', 'plaster', 'planks', 'siding', 'corrug', 'shingle', 'tar', 'concrete', 'tiles', 'rust', 'bark', 'asphalt', 'slabs', 'grass', 'forest', 'gravel', 'fabric', 'paint', 'birch']
TILE = dict(plain=2, brick=2, plaster=3.4, planks=1.7, siding=1.7, corrug=1.7, shingle=2.6, tar=5, concrete=4.5, tiles=1.7, rust=1.6, bark=1.1, asphalt=4, slabs=3.4, grass=4, forest=4, gravel=3, fabric=1, paint=2.2, birch=1.2)
WIN, LAMP, RED, LEAF, GLASS, CLEAR, CHROME, SATIN = 100, 101, 102, 110, 104, 103, 105, 106      # окно (светится ночью), лампа, красный огонь, листва (110+n), стекло машины
def L(n): return n if isinstance(n, int) else LAYERS.index(n)
def C(h):
    if not isinstance(h, str): return tuple(h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def norm(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-9)

class B:
    """Одна деталь (одна сетка в игре)."""
    def __init__(s): s.p, s.n, s.uv, s.c, s.l, s.f = [], [], [], [], [], []; s.M = np.eye(4); s.meta = {}
    def at(s, x=0, y=0, z=0, ry=0, k=1, rx=0, rz=0):
        a, b, c = math.radians(ry), math.radians(rx), math.radians(rz); Y = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); X = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
        m = np.eye(4); m[:3, :3] = Y @ X @ Z * k; m[:3, 3] = (x, y, z); o = s.M; s2 = _At(s, o); s.M = o @ m; return s2
    def add(s, P, N, UV, F, layer, col):
        P, N = np.asarray(P, float), np.asarray(N, float); i = len(s.p); R = s.M[:3, :3]; P = P @ R.T + s.M[:3, 3]; N = N @ R.T; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        s.p += P.tolist(); s.n += N.tolist(); s.uv += np.asarray(UV, float).tolist(); c = np.asarray(C(col) if isinstance(col, str) else col, float); s.c += (np.tile(c, (len(P), 1)) if c.ndim == 1 else c).tolist(); s.l += [L(layer)] * len(P); s.f += [[a + i for a in f] for f in F]
    # --- плоский лоскут с сеткой: o — угол, u и v — векторы сторон
    def patch(s, o, u, v, layer, col, step=.8, uvo=None, both=False):
        o, u, v = map(lambda q: np.asarray(q, float), (o, u, v)); lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if lu < 1e-4 or lv < 1e-4: return
        nu, nv = max(1, math.ceil(lu / step)), max(1, math.ceil(lv / step)); n = norm(np.cross(u, v)); t = TILE.get(layer, 1) if isinstance(layer, str) else 0; P, UV = [], []
        a = uvo if uvo is not None else ((o @ norm(u)), (o @ norm(v)))
        for j in range(nv + 1):
            for i in range(nu + 1): P.append(o + u * i / nu + v * j / nv); UV.append(((a[0] + lu * i / nu) / t, (a[1] + lv * j / nv) / t) if t else (i / nu, j / nv))
        w = nu + 1; F = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(nv) for i in range(nu)]; s.add(P, np.tile(n, (len(P), 1)), UV, F, layer, col)
        if both: s.add(P, np.tile(-n, (len(P), 1)), UV, [f[::-1] for f in F], layer, col)
    # --- коробка со скруглёнными рёбрами
    def box(s, a, b, layer='plain', col='ffffff', r=.02, step=1.2, top=None, bottom=False):
        a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float); r = min(r, *((b - a) / 2.05)); ax = np.eye(3)
        for d in range(3):
            for sg in (1, -1):
                if d == 1 and sg < 0 and not bottom and a[1] < .02: continue
                i, j = (d + 1) % 3, (d + 2) % 3
                if sg < 0: i, j = j, i
                if d == 1: i, j = (2, 0) if sg > 0 else (0, 2)
                o = a + r; o[d] = b[d] if sg > 0 else a[d]; u = ax[i] * (b[i] - a[i] - 2 * r); v = ax[j] * (b[j] - a[j] - 2 * r)
                if d == 0: o2, u2, v2 = (o + v, -v, u) if sg > 0 else (o, u, v); u, v, o = (-ax[2] * (b[2] - a[2] - 2 * r), ax[1] * (b[1] - a[1] - 2 * r), np.array([b[0], a[1] + r, b[2] - r])) if sg > 0 else (ax[2] * (b[2] - a[2] - 2 * r), ax[1] * (b[1] - a[1] - 2 * r), np.array([a[0], a[1] + r, a[2] + r]))
                if d == 2: u, v, o = (ax[0] * (b[0] - a[0] - 2 * r), ax[1] * (b[1] - a[1] - 2 * r), np.array([a[0] + r, a[1] + r, b[2]])) if sg > 0 else (-ax[0] * (b[0] - a[0] - 2 * r), ax[1] * (b[1] - a[1] - 2 * r), np.array([b[0] - r, a[1] + r, a[2]]))
                s.patch(o, u, v, (top[0] if top and d == 1 and sg > 0 else layer), (top[1] if top and d == 1 and sg > 0 else col), step)
        if r < .004: return
        for d in range(3):                                     # фаски
            i, j = (d + 1) % 3, (d + 2) % 3
            for si in (1, -1):
                for sj in (1, -1):
                    if a[1] < .02 and not bottom and ((i == 1 and si < 0) or (j == 1 and sj < 0)): continue
                    q = np.zeros((4, 3)); lo, hi = a[d] + r, b[d] - r; ci = b[i] if si > 0 else a[i]; cj = b[j] if sj > 0 else a[j]
                    q[0, d] = q[3, d] = lo; q[1, d] = q[2, d] = hi; q[0:2, i] = ci; q[0:2, j] = cj - sj * r; q[2:4, i] = ci - si * r; q[2:4, j] = cj; N = np.zeros((4, 3)); N[0:2, i] = si; N[2:4, j] = sj; t = TILE.get(layer, 1) if isinstance(layer, str) else 1
                    s.add(q, N, [(lo / t, 0), (hi / t, 0), (hi / t, r / t), (lo / t, r / t)], [(3, 2, 1, 0) if si * sj > 0 else (0, 1, 2, 3)], layer, col)
        if r < .02: return
        for sx in (1, -1):                                     # уголки
            for sy in (1, -1):
                if a[1] < .02 and not bottom and sy < 0: continue
                for sz in (1, -1):
                    e = np.array((sx, sy, sz)); q = np.where(e > 0, b, a); V = [q - e * r * (1 - ax[k]) for k in range(3)]; s.add(V, [ax[k] * e[k] for k in range(3)], [(0, 0), (.05, 0), (0, .05)], [(0, 1, 2) if sx * sy * sz > 0 else (2, 1, 0)], layer, col)
    # --- труба/цилиндр/конус
    def cyl(s, p0, p1, r0, r1=None, seg=10, layer='plain', col='ffffff', caps=True, rings=1, bend=None):
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); r1 = r0 if r1 is None else r1; d = p1 - p0; ln = np.linalg.norm(d); d = d / ln; h = np.array([1., 0, 0]) if abs(d[0]) < .8 else np.array([0, 0, 1.]); u = norm(np.cross(h, d)); v = np.cross(d, u); t = TILE.get(layer, 1) if isinstance(layer, str) else 1; P, N, UV, F = [], [], [], []
        for k in range(rings + 1):
            w = k / rings; r = r0 + (r1 - r0) * w; c = p0 + d * ln * w + (np.asarray(bend) * 4 * w * (1 - w) if bend is not None else 0); cr = max(1, round(2 * math.pi * max(r0, r1) / t))
            for i in range(seg + 1): a = 2 * math.pi * i / seg; n = u * math.cos(a) + v * math.sin(a); P.append(c + n * r); N.append(n + d * (r0 - r1) / ln); UV.append((i / seg * cr, ln * w / t))
        W = seg + 1; F = [(k * W + i, k * W + i + 1, (k + 1) * W + i + 1, (k + 1) * W + i) for k in range(rings) for i in range(seg)]; s.add(P, N, UV, F, layer, col)
        if caps:
            for c, r, sg in ((p1, r1, 1), (p0, r0, -1)):
                if r < .005: continue
                P = [c + (u * math.cos(2 * math.pi * i / seg) + v * math.sin(2 * math.pi * i / seg)) * r for i in range(seg)]; s.add(P, [d * sg] * seg, [(math.cos(6.283 * i / seg) * r / t, math.sin(6.283 * i / seg) * r / t) for i in range(seg)], [tuple(range(seg)) if sg > 0 else tuple(range(seg))[::-1]], layer, col)
    def tube(s, pts, r, seg=6, layer='plain', col='ffffff'):
        for a, b in zip(pts[:-1], pts[1:]): s.cyl(a, b, r, r, seg, layer, col, caps=True)
    # --- тело вращения: профиль [(радиус, высота)]
    def lathe(s, prof, layer='plain', col='ffffff', seg=14, smooth=True):
        t = TILE.get(layer, 1) if isinstance(layer, str) else 1
        for (r0, y0), (r1, y1) in zip(prof[:-1], prof[1:]):
            dl = math.hypot(r1 - r0, y1 - y0)
            if dl < 1e-6: continue
            nr, ny = (y1 - y0) / dl, (r0 - r1) / dl; P, N, UV = [], [], []
            for r, y in ((r0, y0), (r1, y1)):
                for i in range(seg + 1): a = 2 * math.pi * i / seg; P.append((r * math.cos(a), y, -r * math.sin(a))); N.append((nr * math.cos(a), ny, -nr * math.sin(a))); UV.append((i / seg * max(1, round(6.28 * max(r0, r1) / t)), (y + r) / t))
            W = seg + 1; s.add(P, N, UV, [(i, i + 1, W + i + 1, W + i) for i in range(seg)], layer, col)
    # --- готовая сетка Blender (после Subsurf/Boolean): fn(центр грани, нормаль) -> (слой, цвет) либо None
    def mesh(s, o, fn, uvt=None, smooth=True, angle=50):
        dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh(); co = np.array([v.co[:] for v in me.vertices]); fn_ = [np.array(f.normal[:]) for f in me.polygons]; adj = [[] for _ in co]
        for i, f in enumerate(me.polygons):
            for v in f.vertices: adj[v].append(i)
        ca = math.cos(math.radians(angle)); G = {}; ar = [f.area for f in me.polygons]
        for i, f in enumerate(me.polygons):
            q = fn(np.array(f.center[:]), fn_[i], f.material_index)
            if q is None: continue
            idx = []
            for v in f.vertices:
                n = sum((fn_[j] * ar[j] for j in adj[v] if fn_[j] @ fn_[i] > ca), np.zeros(3)) if smooth else fn_[i]; n = norm(n if np.linalg.norm(n) > 1e-9 else fn_[i]); idx.append((v, tuple(np.round(n, 2)), n))
            G.setdefault((q[0], q[1] if isinstance(q[1], str) else tuple(q[1])), []).append((idx, fn_[i]))
        for (ly, cl), fs in G.items():
            P, N, UV, F, seen = [], [], [], [], {}; t = uvt or (TILE.get(ly, 1) if isinstance(ly, str) else 1)
            for idx, fnm in fs:
                a = int(np.argmax(np.abs(fnm))); f = []
                for v, kn, n in idx:
                    k = (v, kn, a)
                    if k not in seen: seen[k] = len(P); P.append(co[v]); N.append(n); c = co[v]; UV.append((c[2] / t, c[1] / t) if a == 0 else (c[0] / t, c[2] / t) if a == 1 else (c[0] / t, c[1] / t))
                    f.append(seen[k])
                F.append(f)
            s.add(P, N, UV, F, ly, cl)
        o.evaluated_get(dg).to_mesh_clear()
    def done(s, name): OUT.append((name, s)); return s

class _At:
    def __init__(s, b, o): s.b, s.o = b, o
    def __enter__(s): return s.b
    def __exit__(s, *a): s.b.M = s.o
OUT = []

# ---------- вспомогательные тела Blender ----------
def obj(verts, faces, sub=0, crease=None, mats=None):
    me = bpy.data.meshes.new('t'); me.from_pydata([tuple(v) for v in verts], [], faces); me.update(); o = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o)
    if mats:
        for i in range(max(mats) + 1): me.materials.append(None)
        me.polygons.foreach_set('material_index', mats)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if sub: m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = sub
    return o
def blob(r, seed, flat=.7, rough=.35, sub=2, sx=1., sz=1.):
    """Гладкий камень/куча: икосфера с шумом."""
    from mathutils import noise as nz, Vector
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub + 1, radius=1)
    for v in bm.verts:
        d = v.co.normalized(); k = 1 + rough * nz.fractal(d * 1.3 + Vector((seed * 7.1, 0, 0)), 1, 2, 4) + rough * .35 * nz.noise(d * 4 + Vector((0, seed * 3.3, 0))); q = d * r * k; q.y = q.y * flat; q.x *= sx; q.z *= sz
        if q.y < -r * .3: q.y = -r * .3
        v.co = q
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('b', me); bpy.context.collection.objects.link(o); return o

# ---------- запись ----------
GONE = set('quarry busstop tramstop parking garages z_cap z_beanie z_hard z_straw z_medic z_beret z_helm car_armor car_sedan car_wagon car_police car_muscle car_uaz car_niva car_pickup car_tow car_van car_ambul car_ice car_truck car_bus wheel wheel_big well storage stall turret turret_top sawmill field market mill mill_v weaver statue bear_b bear_f bear_h bear_r boar_b boar_f boar_h boar_r cat_b cat_f cat_h cat_r deer_b deer_f deer_h deer_r dog_b dog_f dog_h dog_r donkey_b donkey_f donkey_h donkey_r fox_b fox_f fox_h fox_r goat_b goat_f goat_h goat_r hare_b hare_f hare_h hare_r hen_b hen_f hen_h hen_r parrot wolf_b wolf_f wolf_h wolf_r birch1 birch2 oak1 pine1 pine2 pine3 bush1 bush2 fern cattail rock1 rock2 rock3 rock4 stump sapling1 sapling2 basalt1 basalt2 mesa1 mesa2 fumarole totem palm1 palm2 o_apron_d o_apron_u o_apronb_d o_apronb_u o_platok o_platok2 o_badge o_bandana o_bandana2 o_bandol o_belt o_bloody o_chain o_cuffs o_flask o_gasmask o_holster o_knee_l o_knee_r o_pad o_patch o_rope o_satchel_u o_scarf o_scarf2 o_tie o_tools o_wire o_wrap'.split())      # их собирают coach.py и craft.py
def bake_and_save(path, fast=False, own=False):
    if not own: OUT[:] = [q for q in OUT if q[0] not in GONE]
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 20; sc.render.bake.target = 'VERTEX_COLORS'
    w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = 2.2; objs = []
    mat = bpy.data.materials.new('m'); mat.use_nodes = True
    for i, (name, b) in enumerate(OUT):
        P = np.array(b.p); me = bpy.data.meshes.new(name); me.from_pydata([(x, -z, y) for x, y, z in P.tolist()], [], b.f); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(mat); objs.append(o); o.location.x = 0; b.obj = o
    bpy.context.view_layer.update(); D, I, meta, vo, io_ = [], [], {}, 0, 0
    for name, b in OUT:
        leafy = min(b.l) >= LEAF; ao = np.ones(len(b.p))
        if not leafy and not fast:
            grp = b.meta.get('with', [])                       # с чем вместе затенять
            for n2, b2 in OUT: b2.obj.hide_render = not (n2 == name or n2 in grp)
            me = b.obj.data; at = me.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = at; bpy.ops.object.select_all(action='DESELECT'); b.obj.hide_set(False); b.obj.select_set(True); bpy.context.view_layer.objects.active = b.obj
            g = None
            if not b.meta.get('noground'):
                bpy.ops.mesh.primitive_plane_add(size=90, location=(0, 0, -.02)); g = bpy.context.object; bpy.ops.object.select_all(action='DESELECT'); b.obj.select_set(True); bpy.context.view_layer.objects.active = b.obj
            bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); a = np.empty(len(b.p) * 4); at.data.foreach_get('color', a); ao = np.clip(a.reshape(-1, 4)[:, 0], 0, 1) ** .8
            if g: bpy.data.objects.remove(g)
            lay = np.array(b.l); ao[lay >= 100] = np.maximum(ao[lay >= 100], .8)
        P, N, UV, Cc, Ll = map(np.array, (b.p, b.n, b.uv, b.c, b.l)); lo, hi = P.min(0), P.max(0); sz = np.maximum(hi - lo, 1e-3); tri = np.array([(f[0], f[i], f[i + 1]) for f in b.f for i in range(1, len(f) - 1)], np.uint32)
        mend(P, N, tri); us = max(1, math.ceil(np.abs(UV).max())); rec = np.zeros(len(P), dtype=[('p', '<u2', 3), ('l', '<u2'), ('n', 'i1', 4), ('uv', '<i2', 2), ('c', 'u1', 4)])
        rec['p'] = np.round((P - lo) / sz * 65535); rec['l'] = Ll; rec['n'][:, :3] = np.round(N * 127); rec['uv'] = np.round(UV / us * 32767); rec['c'][:, :3] = np.round(np.clip(Cc, 0, 1) * 255); rec['c'][:, 3] = np.round(ao * 255)
        wide = len(P) > 65535; ib = tri.astype('<u4' if wide else '<u2').tobytes(); vb = rec.tobytes(); ib += b'\0' * (-len(ib) % 4)
        m = {k: v for k, v in b.meta.items() if k not in ('with', 'noground')}; meta[name] = dict(v=len(P), vo=vo, i=tri.size, io=io_, i32=int(wide), lo=lo.round(4).tolist(), sz=sz.round(4).tolist(), us=us, **m); D.append(vb); I.append(ib); vo += len(vb); io_ += len(ib)
    os.makedirs(path, exist_ok=True); open(f'{path}/kit.bin.gz', 'wb').write(pack(b''.join(D), b''.join(I))); json.dump(dict(pk=1, vbytes=vo, parts=meta), open(f'{path}/kit.json', 'w', encoding='utf-8'), allow_nan=False, ensure_ascii=False, separators=(',', ':'))
    print('KIT parts', len(meta), 'verts', sum(m['v'] for m in meta.values()), 'tris', sum(m['i'] for m in meta.values()) // 3, 'gz KB', os.path.getsize(f'{path}/kit.bin.gz') // 1024)
