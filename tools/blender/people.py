# Люди и зомби для «Пепла». Анатомия и скелет — MPFB (MakeHuman, результат CC0), одежда, волосы,
# раны, цвет и запекание — здесь. Складки и поры лепятся на плотной сетке и запекаются в карту нормалей лёгкой.
# Запуск: blender -b -P tools/blender/people.py -- <папка_вывода> <папка_превью|-> [имена...]
import bpy, bmesh, sys, math, os, glob
import numpy as np
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService

args = sys.argv[sys.argv.index('--') + 1:]
HDM = 'hd' in args[2:]; OUT, PREV, ONLY = args[0], args[1], [a for a in args[2:] if a != 'hd']      # hd — подробное тело hd_<имя>: форма складок и лица в самой сетке, атлас 2048
ATLAS = 1024
# Одежда и волосы из наборов MakeHuman (CC0), распакованы рядом с репозиторием
PACKS = {os.path.basename(p)[:-6]: p for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../blender-assets/**/*.mhclo'), recursive=True)}
def fields(path, *keys):
    d = {}
    for l in open(path, encoding='utf-8', errors='ignore'):
        w = l.split()
        if len(w) > 1 and w[0] in keys and w[0] not in d: d[w[0]] = ' '.join(w[1:])
    return d
def picture(path, gray=None, data=False):
    """Текстура набора, ужатая до 1024. gray — перевести в серое с такой средней яркостью: в игре её красит цвет одежды."""
    im = bpy.data.images.load(path, check_existing=False); W_, H_ = im.size
    if max(W_, H_) > 1024: im.scale(1024 * W_ // max(W_, H_), 1024 * H_ // max(W_, H_))
    if data: im.colorspace_settings.name = 'Non-Color'
    if gray:
        a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4); lum = a[:, :3] @ np.float32([.3, .59, .11]); on = (a[:, 3] > .5) & (lum > .02); m = np.median(lum[on]) if on.any() else .5
        g = np.clip(gray + (lum - m) * min(1.6, gray / max(m, .08)), .03, .97); a[:, :3] = g[:, None] * np.float32([1, .985, .95]); im.pixels.foreach_set(a.ravel()); im.update()
    im.pack(); return im
def dress(h, item, Z, dirt):
    """Надеть вещь набора: [(часть, сетка, материал запекания)]. item — имя или (имя, часть, яркость серого|None)"""
    n, part, gray = item; path = PACKS[n]; c = HumanService.add_mhclo_asset(path, h, asset_type='Clothes', subdiv_levels=0, material_type='NONE', set_up_rigging=True, interpolate_weights=True, import_subrig=False, import_weights=False)
    for m in list(c.modifiers): c.modifiers.remove(m)
    mw = c.matrix_world.copy(); c.parent = None; c.matrix_world = mw; activate(c); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); c.data.uv_layers[0].name = 'src'
    for k in list(c.data.color_attributes): c.data.color_attributes.remove(k)
    mm = os.path.join(os.path.dirname(path), fields(path, 'material').get('material') or next(f for f in os.listdir(os.path.dirname(path)) if f.endswith('.mhmat'))); f = fields(mm, 'diffuseTexture', 'normalmapTexture'); at = lambda p: os.path.join(os.path.dirname(mm), p)
    m = bpy.data.materials.new('own_' + n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    uv = N('ShaderNodeUVMap'); uv.uv_map = 'src'; t = N('ShaderNodeTexImage'); t.image = picture(at(f['diffuseTexture']), gray); L(uv.outputs[0], t.inputs[0]); col = t.outputs[0]; geo = N('ShaderNodeNewGeometry')
    def spots(col, scale, a, b, tint, k, stretch=1):
        mp = N('ShaderNodeVectorMath'); mp.operation = 'MULTIPLY'; mp.inputs[1].default_value = (1, 1, stretch); L(geo.outputs['Position'], mp.inputs[0]); no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = scale; no.inputs['Detail'].default_value = 6; L(mp.outputs[0], no.inputs['Vector'])
        r = N('ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = a, b, 0, k; L(no.outputs[0], r.inputs[0]); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(r.outputs[0], mx.inputs[0]); L(col, mx.inputs[6]); mx.inputs[7].default_value = (*rgb(tint), 1); return mx.outputs[2]
    if not part.startswith('hair'):
        col = spots(col, 7, .5, .72, '3a2d20', dirt) if Z else spots(col, 2.6, .42, .8, '5b4a36', dirt * .6)
        if Z: col = spots(spots(col, 6, .5, .72, '30100b', .85, .4), 16, .56, .74, '1c1512', .7)
    e = N('ShaderNodeEmission'); L(col, e.inputs[0]); ou = N('ShaderNodeOutputMaterial'); L(e.outputs[0], ou.inputs[0]); m['alpha'] = 0
    df = N('ShaderNodeBsdfDiffuse'); m['emit'], m['diff'], m['out'], m['tex'] = e.name, df.name, ou.name, t.name
    if 'normalmapTexture' in f and os.path.exists(at(f['normalmapTexture'])) and 'objnorm' not in f['normalmapTexture']:
        t2 = N('ShaderNodeTexImage'); t2.image = picture(at(f['normalmapTexture']), data=True); L(uv.outputs[0], t2.inputs[0]); nn = N('ShaderNodeNormalMap'); nn.uv_map = 'src'; L(t2.outputs[0], nn.inputs['Color']); L(nn.outputs[0], df.inputs['Normal'])
    c.data.materials.clear(); c.data.materials.append(m); return c
def islands(o):
    bm = bmesh.new(); bm.from_mesh(o.data); seen = np.full(len(bm.verts), -1); k = 0; bm.verts.ensure_lookup_table()
    for v in bm.verts:
        if seen[v.index] >= 0: continue
        st = [v]; seen[v.index] = k
        while st:
            for e in st.pop().link_edges:
                for w in e.verts:
                    if seen[w.index] < 0: seen[w.index] = k; st.append(w)
        k += 1
    bm.free(); return seen, k

# ---------- шум ----------
def _h(i, j, k, s):
    h = (i * 374761393 + j * 668265263 + k * 2147483647 + s * 144665) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffff) / 65535.
def noise(p, f=1., s=0):
    q = p * f; b = np.floor(q).astype(np.int64); t = q - b; t = t * t * (3 - 2 * t); r = 0
    for a in (0, 1):
        for c in (0, 1):
            for d in (0, 1):
                w = (t[:, 0] if a else 1 - t[:, 0]) * (t[:, 1] if c else 1 - t[:, 1]) * (t[:, 2] if d else 1 - t[:, 2])
                r = r + w * _h(b[:, 0] + a, b[:, 1] + c, b[:, 2] + d, s)
    return r
def fbm(p, f=1., s=0, o=4): return sum(noise(p, f * 2 ** i, s + i) * .5 ** i for i in range(o)) / sum(.5 ** i for i in range(o))
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ridge(n): return 1 - np.abs(n * 2 - 1)
rgb = lambda h: np.array([((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (0, 2, 4)])
def mix(c, col, m): return c * (1 - m[:, None]) + col * m[:, None]

# ---------- доступ к сетке ----------
def coords(o): a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def normals(o): a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('normal', a); return a.reshape(-1, 3)
def setco(o, c): o.data.vertices.foreach_set('co', c.ravel()); o.data.update()
def weight(o, *names):
    idx = {o.vertex_groups[n].index for n in names if n in o.vertex_groups}; w = np.zeros(len(o.data.vertices))
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in idx: w[v.index] += g.weight
    return w
def activate(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def modifier(o, t, **kw):
    m = o.modifiers.new('m', t)
    for k, v in kw.items(): setattr(m, k, v)
    activate(o); bpy.ops.object.modifier_apply(modifier=m.name)
def take(src, name, keep):
    """Копия части сетки: keep — маска вершин."""
    o = src.copy(); o.data = src.data.copy(); o.name = o.data.name = name; bpy.context.collection.objects.link(o)
    o.modifiers.clear(); o.parent = None
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep[v.index]], context='VERTS'); bm.to_mesh(o.data); bm.free()
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def cut(o, z, above=True, xmax=9):
    """Ровный срез по высоте (низ куртки, верх ботинок)."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    geom = [g for g in list(bm.verts) + list(bm.edges) + list(bm.faces) if all(abs(v.co.x) < xmax for v in (g.verts if hasattr(g, 'verts') else [g]))]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=above, clear_outer=not above); bm.to_mesh(o.data); bm.free()
def paint(o, col):
    a = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(col, 0, 1), np.ones(len(col))].astype(np.float32).ravel())

def mask_of(o, n):
    """Какие точки атласа занимает сетка (с запасом в 2 точки)"""
    M = np.zeros((n, n), bool); o.data.calc_loop_triangles(); uv = np.empty(len(o.data.loops) * 2); o.data.uv_layers['UVMap'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2) * n
    for t in o.data.loop_triangles:
        p = uv[list(t.loops)]; a, b = np.floor(p.min(0)).astype(int) - 2, np.ceil(p.max(0)).astype(int) + 2; a = np.clip(a, 0, n); b = np.clip(b, 0, n); X, Y = np.meshgrid(np.arange(a[0], b[0]) + .5, np.arange(a[1], b[1]) + .5)
        s = np.cross(p[1] - p[0], p[2] - p[0]); s = 1 if s > 0 else -1; ok = np.ones(X.shape, bool)
        for i in range(3): e = p[(i + 1) % 3] - p[i]; ok &= (e[0] * (Y - p[i][1]) - e[1] * (X - p[i][0])) * s / (np.hypot(*e) + 1e-6) > -2
        M[a[1]:b[1], a[0]:b[0]] |= ok
    return M.ravel()
def own_items(lo, own): return [(k, lo[k]) for k in own]

def build(name, S):
    if HDM: S = {**S, 'tris': S.get('tris', 1) * 2.7, 'atlas': 2048 if S.get('atlas', 1024) == 1024 else 1024}
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.armatures):
        for d in list(coll): coll.remove(d)
    Z = S.get('zombie', False); W = S.get('wear'); AT = S.get('atlas', ATLAS)
    macro = TargetService.get_default_macro_info_dict(); macro.update(S['macro']); macro['race'] = S.get('race', {'asian': .1, 'caucasian': .9, 'african': 0})
    h = HumanService.create_human(macro_detail_dict=macro, mask_helpers=False)
    TargetService.bake_targets(h)
    for t, w in S.get('targets', {}).items():
        p = TargetService.target_full_path(t)
        if p: TargetService.load_target(h, p, weight=w)
        else: print('NO TARGET', t)
    if S.get('targets'): TargetService.bake_targets(h)
    rig = HumanService.add_builtin_rig(h, 'game_engine'); h.modifiers.clear()
    J = {b.name: (np.array(b.head_local), np.array(b.tail_local)) for b in rig.data.bones}
    co = coords(h); grp = lambda g: weight(h, g) > 0
    body, tights = grp('body'), grp('helper-tights')
    eyeL = co[grp('helper-l-eye')].mean(0); H = eyeL.copy(); H[0] = 0      # центр лица
    def along(p, a, b):  # доля вдоль кости
        d = b - a; return ((p - a) @ d) / (d @ d)
    def limb(p, side, up, low, end):
        """Координата вдоль конечности: 0 — начало, 1 — сустав, 2 — конец."""
        a, m, e = J[f'{up}_{side}'][0], J[f'{low}_{side}'][0], J[f'{end}_{side}'][0]
        t1, t2 = along(p, a, m), along(p, m, e); return np.where(t2 > 0, 1 + t2, np.minimum(t1, 1))
    side = lambda p: np.where(p[:, 0] > 0, 1, 0)
    armT = lambda p: np.where(p[:, 0] > 0, limb(p, 'l', 'upperarm', 'lowerarm', 'hand'), limb(p, 'r', 'upperarm', 'lowerarm', 'hand'))
    legT = lambda p: np.where(p[:, 0] > 0, limb(p, 'l', 'thigh', 'calf', 'foot'), limb(p, 'r', 'thigh', 'calf', 'foot'))
    ARM = [f'{b}_{s}' for b in ('upperarm', 'lowerarm', 'hand') for s in 'lr']; LEG = [f'{b}_{s}' for b in ('thigh', 'calf', 'foot', 'ball') for s in 'lr']
    FING = [g.name for g in h.vertex_groups if g.name[:-5] in ('index', 'middle', 'ring', 'pinky', 'thumb')] + ['hand_l', 'hand_r']
    neckZ = J['neck_01'][0][2]; hipZ = J['thigh_l'][0][2]; footZ = J['foot_l'][0][2]
    wa, wl, wf, wh = weight(h, *ARM), weight(h, *LEG), weight(h, *FING), weight(h, 'head', 'neck_01')
    tA, tL = armT(co), legT(co)
    n1 = fbm(co, 9, 5); sleeve = S.get('sleeve', 2.); leg = S.get('leg', 2.)
    sl = np.where(co[:, 0] > 0, sleeve, S.get('sleeve2', sleeve)); lg = np.where(co[:, 0] > 0, leg, S.get('leg2', leg))
    rag = (n1 - .5) * 1.1 * Z
    pieces = []                                                               # (имя, базовая сетка, тройки, плотность, функция лепки+цвета)

    # --- кожа: голова, шея, кисти и всё, что не закрыто одеждой
    vneck = S.get('vneck', 0)
    openskin = (wh > .4) | ((co[:, 2] > neckZ - .075 - vneck) & (np.abs(co[:, 0]) < .1 + vneck)) | (wf > .3) | ((wa > .5) & (tA > sl - .35 - (.25 if Z else 0)) ) | ((wl > .5) & (tL > lg - .35) & (lg < 1.95) & (co[:, 2] > footZ + .05)) | (Z & (co[:, 2] > hipZ - .06) & (co[:, 2] < hipZ + .32) & (wa < .3))
    own = {}
    if W:
        hid = np.zeros(len(co), bool)
        for it in W:
            before = {g.name for g in h.vertex_groups}; c = dress(h, it, Z, S.get('dirt', .3)); h.modifiers.clear()
            for g in {g.name for g in h.vertex_groups} - before: hid |= weight(h, g) > 0
            nm = it[1]
            if S.get('split') == it[0]:                                       # рубашка и штаны одной вещью: делим по высоте кусков
                isl, n_ = islands(c); p = coords(c); up = np.zeros(len(p), bool)
                for i in range(n_): q = isl == i; up |= q & (p[q, 2].max() > hipZ + .22)
                dn = take(c, 'pants', ~up) if (~up).any() else None; c2 = take(c, 'jacket', up); bpy.data.objects.remove(c); c = c2
                if dn: own['pants'] = dn
            if S.get('lower') == it[0]:                                       # из костюма берём только низ
                isl, n_ = islands(c); p = coords(c); up = np.zeros(len(p), bool)
                for i in range(n_): q = isl == i; up |= q & (p[q, 2].max() > hipZ + .22)
                c2 = take(c, nm, ~up); bpy.data.objects.remove(c); c = c2
            c.name = c.data.name = nm; own[nm + ('2' if nm in own else '')] = c
        for nm, c in own.items():
            c.data.calc_loop_triangles(); k = len(c.data.loop_triangles); tr = {'jacket': 2300, 'pants': 1700, 'boots': 900}.get(nm, 2600 if nm.startswith('hair') else 900) * S.get('tris', 1)
            if k > tr: modifier(c, 'DECIMATE', ratio=tr / k)
            if not nm.startswith('hair'): c.data.polygons.foreach_set('use_smooth', [True] * len(c.data.polygons))
        if 'cover' in S:                                                      # вещь без списка скрытых вершин: прячем тело под ней сами
            torso = (co[:, 2] < neckZ - .07) & (co[:, 2] > hipZ - .05) & (wa < .5); hid |= torso | ((wa >= .5) & (tA < S['cover']) & (co[:, 2] < neckZ - .02)) | ((wl > .4) & (tL < S.get('coverleg', 0)))
        openskin = openskin & ~hid if S.get('sculpt') else ~hid
    skin = take(h, 'skin', body & openskin)
    toneB = rgb(S['skin'])
    lipsW = lambda o: weight(o, 'lips');
    def do_skin(o):
        p = coords(o); n = normals(o); q = p - H; ax = np.abs(q[:, 0]); front = ss(.02, -.02, q[:, 1]); head = ss(neckZ - .02, neckZ + .05, p[:, 2])
        c = np.tile(toneB, (len(p), 1)); f1, f2 = fbm(p, 28, 1), fbm(p, 260, 2, 2)
        c = c * (1 + (f1 - .5)[:, None] * .22 + (f2 - .5)[:, None] * .16)
        red = np.array([1.12, .8, .74]) if not Z else np.array([.86, .8, .84])
        nose = np.exp(-((q[:, 0] / .016) ** 2 + ((q[:, 2] + .035) / .016) ** 2)) * front * head
        cheek = np.exp(-(((ax - .042) / .02) ** 2 + ((q[:, 2] + .035) / .02) ** 2)) * front * head
        blush = np.clip(nose * .8 + cheek * .55 + weight(o, 'ears') * .7 + ss(.3, 1, weight(o, *FING)) * .25, 0, 1); c = mix(c, c * red, blush)
        lp = np.clip(lipsW(o), 0, 1); c = mix(c, rgb(S.get('lips', 'a8604f')) if not Z else rgb('4a2c2a'), lp * .75)
        eyeR = np.sqrt(((ax - eyeL[0]) / 1.25) ** 2 + q[:, 2] ** 2); c = mix(c, c * (.66 if not Z else .28), np.exp(-(eyeR / (.013 if not Z else .02)) ** 2) * front * head)
        # брови: дуга над глазом со штрихами
        bx = (ax - .012) / .036; by = .021 + .006 * np.sin(np.clip(bx, 0, 1) * 2.4) - .004 * bx; wd = .0052 * (1.15 - .75 * np.clip(bx, 0, 1))
        brow = ss(1, .45, np.abs(q[:, 2] - by) / wd) * ss(-.05, .06, bx) * ss(1.08, .9, bx) * front * head; brow *= .55 + .6 * noise(p * [420, 60, 160], 1, 3)
        hairC = rgb(S.get('brow', '2a1d14')); c = mix(c, hairC, np.clip(brow, 0, 1) * (1 if not Z else .5))
        if S.get('stubble'):
            jaw = ss(-.045, -.062, q[:, 2]) * ss(.045, -.01, q[:, 1]) * ss(neckZ + .035, neckZ + .075, p[:, 2]); must = np.exp(-(((q[:, 2] + .056) / .007) ** 2 + (ax / .026) ** 4)) * front
            st = np.clip(jaw + must, 0, 1) * (1 - lp) * (.6 + .5 * f2) * S['stubble']; c = mix(c, hairC * 1.4, np.clip(st, 0, .92))
            p = p + n * (st * .0022 * (.4 + f2))[:, None]
        c = mix(c, hairC * 1.3, ss(.3, 1, weight(o, 'scalp')) * S.get('scalp', .75) * (.7 + .4 * f2))
        nail = weight(o, 'fingernails'); c = mix(c, c * [1.12, 1.02, .98] if not Z else rgb('2a2420'), np.clip(nail, 0, 1))
        grime = ss(.5, .72, fbm(p, 16, 9)) * S.get('dirt', .3); c = mix(c, rgb('3b2c20'), grime)
        disp = (f2 - .5) * .0012 + (fbm(p, 90, 7, 2) - .5) * .0012
        if Z:
            v = ridge(fbm(p, 24, 21)); vein = ss(.93, .985, v); c = mix(c, rgb('2f3a3a'), vein * .55)
            rot = ss(.53, .7, fbm(p, 15, 31) * .75 + fbm(p, 80, 33, 2) * .25); c = mix(c, rgb('5a1712') * (.5 + fbm(p, 120, 4)[:, None]), rot * .55); disp -= rot * .0025
            mouth = np.exp(-(((q[:, 2] + .085) / .034) ** 2 + (ax / .035) ** 2)) * front * head; bl = ss(.32, .62, mouth * (.55 + .8 * fbm(p * [1, 1, .35], 70, 6))); c = mix(c, rgb('4a0d0a'), bl * .8)
            hd = ss(.4, 1, weight(o, *FING)) * ss(.42, .6, fbm(p, 22, 8)); c = mix(c, rgb('3a0a08'), hd * .8)
        setco(o, p + n * disp[:, None]); paint(o, c)
    pieces.append(('skin', skin, S.get('tris', 1) * 4600, 2, do_skin, .012))

    # --- глаза
    eyes = take(h, 'eyes', grp('helper-l-eye') | grp('helper-r-eye'))
    def do_eyes(o):
        p = coords(o); c = np.tile(rgb('d8d2c6' if not Z else 'b9b48e'), (len(p), 1))
        for s in (1, -1):
            e = eyeL * [s, 1, 1]; m = p[:, 0] * s > 0; r = np.hypot(p[:, 0] - e[0], p[:, 2] - e[2]); fr = p[:, 1] < e[1]
            c = mix(c, rgb(S.get('iris', '5a4630')) if not Z else rgb('d9d2a8'), ss(.0068, .0056, r) * m * fr); c = mix(c, rgb('0a0806') if not Z else rgb('5a1a12'), ss(.0032, .0022, r) * m * fr)
        paint(o, c)
    pieces.append(('eyes', eyes, 240 * (4 if HDM else 1), 3, do_eyes, .003))

    have = {it[1] for it in W or []}
    if not W or S.get('sculpt'):                                             # sculpt — чего нет в наборе вещей, лепим сами
        # --- ткань: складки там, где она сминается
        def folds(p, t, joint, amp, ang):
            """Поперечные складки у сустава: резкие гребни, вытянутые вокруг конечности."""
            q = np.c_[t * 7.5 + noise(p, 14, 40) * 1.1, ang * 1.1, p[:, 2] * 1.5]; r = ridge(fbm(q, 1, 41, 3)) ** 2.2
            return r * amp * (.25 + np.exp(-((t - joint) / .32) ** 2))
        def cloth(c0, p, wear, seed):
            f = fbm(p, 420, seed, 2); c = np.tile(rgb(c0), (len(p), 1)) * (.82 + .36 * f[:, None]); c = mix(c, c * 1.35, wear * .5)
            g = ss(.52, .75, fbm(p, 7, seed + 3)) * S.get('dirt', .3) * 1.1; c = mix(c, rgb('3a2d20'), g)
            if Z:
                b = ss(.5, .72, fbm(p * [1, 1, .4], 12, seed + 9) * .72 + fbm(p, 70, seed + 11, 2) * .28); c = mix(c, rgb('30100b') * (.6 + .9 * fbm(p, 26, seed + 12)[:, None]), b * .8); c = mix(c, c * .55, ss(.5, .8, fbm(p, 5, seed + 14)) * .6)
            return c
        # --- куртка
        jhem = hipZ + S.get('jhem', -.015); top = neckZ + S.get('collar', .045)
        jk = take(h, 'jacket', tights & ((wl < .75) | (co[:, 2] > jhem - .04)) & ~((wa > .5) & (tA > sl + rag * .6)) & (co[:, 2] < top + rag * .1) & ~((wa < .3) & Z & (co[:, 2] < jhem + .05 + rag * .35)))
        if not Z: cut(jk, jhem, True, .3)
        LOOSE = S.get('loose', 1)
        p = coords(jk); n = normals(jk); wA = weight(jk, *ARM); T = armT(p)
        off = .020 * LOOSE * (1 - wA) + .0125 * wA * LOOSE; off = off + .012 * ss(jhem + .16, jhem, p[:, 2]) * (1 - wA) + .006 * ss(1.6, 2, T) * wA
        off += .012 * ss(neckZ - .01, top, p[:, 2]) * (wA < .2)
        # грудь и спина висят, а не облегают
        setco(jk, p + n * off[:, None]); modifier(jk, 'SMOOTH', factor=.5, iterations=4)
        modifier(jk, 'SOLIDIFY', thickness=.007, offset=-1, use_rim_only=True)
        def do_jacket(o):
            p = coords(o); n = normals(o); w = weight(o, *ARM); T = armT(p); s = np.where(p[:, 0] > 0, 1, -1); m = np.where(p[:, 0:1] > 0, J['upperarm_l'][0], J['upperarm_r'][0])
            ang = np.arctan2(p[:, 1] - m[:, 1], p[:, 2] - m[:, 2]); d = folds(p, T, 1.0, .0085, ang) * w
            tz = (p[:, 2] - jhem) / .5; body_ = 1 - w; bang = np.arctan2(p[:, 0], -p[:, 1])
            q = np.c_[p[:, 2] * 15 + noise(p, 8, 50) * 1.6 + np.abs(p[:, 0]) * 7, bang * .8, p[:, 1] * 2]; d += body_ * ridge(fbm(q, 1, 51, 3)) ** 2 * .0085 * (.25 + np.exp(-((tz - .3) / .22) ** 2))
            d += (fbm(p, 9, 52) - .5) * .012; d += (fbm(p, 600, 53, 1) - .5) * .0007
            front = (p[:, 1] < 0) & (w < .4); dark = np.zeros(len(p)); x = np.abs(p[:, 0])
            style = S.get('jstyle', 'jacket')
            if style != 'shirt':
                z_ = ss(.006, .0035, x) * front; d += z_ * .003; dark += z_ * .75; fl = ss(.0035, .001, np.abs(x - .02)) * front; d -= fl * .002; dark += fl * .35
                for cz, hh in ((jhem + .15, .075), (neckZ - .16, .055)):                                                     # карманы
                    bx, bz = np.abs(x - .098), np.abs(p[:, 2] - cz); e = np.maximum(bx - .05, bz - hh); inn = ss(.002, -.003, e) * front; d += inn * .005
                    sm = ss(.0035, .001, np.abs(e + .006)) * front; d -= sm * .002; dark += sm * .4; flap = ss(.003, .001, np.abs(p[:, 2] - (cz + hh - .028))) * (e < 0) * front; d -= flap * .003; dark += flap * .5
            hem = ss(.0035, .001, np.abs(p[:, 2] - jhem - .028)) * (w < .4); cuff = ss(.012, .004, np.abs(T - 1.86)) * w; sh = ss(.0035, .001, np.abs(T - .06) * .26) * w; dark += (hem + cuff + sh) * .45; d -= (hem + cuff + sh) * .0025
            p2 = p + n * d[:, None]; c = cloth(S['jacket'], p, ss(.006, .012, d), 60); c = mix(c, c * .35, np.clip(dark, 0, 1))
            if S.get('stripe'):
                st = ss(.024, .02, np.abs(p[:, 2] - (neckZ - .21))) * (w < .5); c = mix(c, rgb(S['stripe']), st * .9)
            setco(o, p2); paint(o, c)
        if 'jacket' in have: bpy.data.objects.remove(jk)
        else: pieces.append(('jacket', jk, S.get('tris', 1) * 2700, 3, do_jacket, .032))

        # --- штаны
        bootTop = footZ + S.get('boot', .14)
        pn = take(h, 'pants', tights & (co[:, 2] < hipZ + .07) & (wa < .3) & (co[:, 2] > (bootTop - .045 if S.get('boots') else footZ + .02)) & ~((wl > .5) & (tL > lg + rag * .5)))
        p = coords(pn); n = normals(pn); T = legT(p); off = .010 + .013 * ss(.5, 1.6, T) * (T < 1.99) - .008 * ss(bootTop + .05, bootTop - .02, p[:, 2]) * (0 if Z else 1)
        setco(pn, p + n * off[:, None]); modifier(pn, 'SMOOTH', factor=.5, iterations=3); modifier(pn, 'SOLIDIFY', thickness=.006, offset=-1, use_rim_only=True)
        def do_pants(o):
            p = coords(o); n = normals(o); T = legT(p); cx = np.where(p[:, 0] > 0, 1, -1) * .15; ang = np.arctan2(p[:, 0] - cx, -p[:, 1])
            d = folds(p, T, 1.02, .008, ang) + folds(p, T, 1.75, .0105, ang + 3) + folds(p, T, .05, .006, ang) ; d *= .15 + .85 * ss(bootTop - .01, bootTop + .05, p[:, 2]) if S.get('boots') else 1; d += (fbm(p, 10, 71) - .5) * .008 + (fbm(p * [1, 1, .3], 700, 72, 1) - .5) * .0008
            dark = np.zeros(len(p)); seam = ss(.0035, .001, np.abs(np.abs(p[:, 0]) - np.abs(cx) - .0) ) * 0; dark += seam
            x = np.abs(p[:, 0]); e = np.maximum(np.abs(p[:, 1] - 0) - .055, np.abs(T - .52) * .44 - .085); out = (n[:, 0] * np.sign(p[:, 0]) > .5); inn = ss(.002, -.003, e) * out * (S.get('cargo', 1)); d += inn * .008; sm = ss(.0035, .001, np.abs(e + .006)) * out * S.get('cargo', 1); dark += sm * .5; d -= sm * .002
            knee = np.exp(-((T - 1.02) / .1) ** 2) * (n[:, 1] < -.3); c = cloth(S['pants'], p, np.clip(knee + ss(.006, .012, d) * .6, 0, 1), 80); c = mix(c, c * .4, np.clip(dark, 0, 1)); c = mix(c, rgb('46382a'), ss(1.2, 1.9, T) * fbm(p, 14, 83) * .75)
            setco(o, p + n * d[:, None]); paint(o, c)
        if 'pants' in have: bpy.data.objects.remove(pn)
        else: pieces.append(('pants', pn, S.get('tris', 1) * 1900, 3, do_pants, .022))

        # --- ботинки (у части зомби — босые ноги)
        if 'boots' in have: pass
        elif S.get('boots'):
            bt = take(h, 'boots', tights & (co[:, 2] < bootTop + .03) & (wl > .4)); cut(bt, bootTop, False)
            p = coords(bt); n = normals(bt); zf = p[:, 2] - p[:, 2].min(); off = .0175 + .006 * ss(.05, .0, zf) + .011 * ss(.09, .14, zf); p = p + n * off[:, None]; zmin = p[:, 2].min(); p[:, 2] = np.where(p[:, 2] < zmin + .012, zmin, p[:, 2]); p[:, 2] -= zmin; setco(bt, p)
            modifier(bt, 'SOLIDIFY', thickness=.008, offset=-1, use_rim_only=True)
            def do_boots(o):
                p = coords(o); n = normals(o); sole = ss(.026, .022, p[:, 2]); fy = J['foot_l'][0][1] - p[:, 1]; cx = np.where(p[:, 0] > 0, 1, -1) * (J['foot_l'][0][0] + .0 * fy)
                hor = np.c_[n[:, 0:2], np.zeros(len(p))]; d = np.zeros(len(p)); p2 = p + hor * (sole * .006)[:, None]; tr = sole * (np.sin(p[:, 1] * 420) > .2) * (p[:, 2] < .014); p2 -= hor * (tr * .003)[:, None]
                d += ridge(fbm(np.c_[p[:, 1] * 16, p[:, 0] * 4, p[:, 2] * 14], 1, 91, 3)) ** 2 * .004 * ss(.03, .06, p[:, 2]) + (fbm(p, 300, 92, 2) - .5) * .0008
                c = np.tile(rgb(S['boots']), (len(p), 1)) * (.7 + .6 * fbm(p, 60, 93)[:, None]); lx = np.abs(p[:, 0] - cx); lace = (lx < .02) * (n[:, 1] < .1) * (n[:, 2] > -.2) * (fy > -.0) * ss(.055, .07, p[:, 2]) * (np.sin(p[:, 2] * 330) > .3); d += lace * .003
                c = mix(c, rgb('a08c68'), lace * .8); c = mix(c, rgb('17130f'), sole); toe = ss(.0025, .001, np.abs(fy - .135)) * (p[:, 2] > .026); c = mix(c, c * .3, toe); c = mix(c, rgb('4d3c2b'), ss(.12, 0, p[:, 2]) * fbm(p, 25, 94) * .9)
                setco(o, p2 + n * d[:, None]); paint(o, c)
            pieces.append(('boots', bt, S.get('tris', 1) * 1200, 2, do_boots, .018))
        else:
            ft = take(h, 'feet', body & (co[:, 2] < footZ + .1) & (wl > .4)); pieces.append(('feet', ft, 1000, 2, do_skin, .008))

        # --- причёски: отдельные сетки, в игре включается одна
        def strands(o, col, axis, amp):
            p = coords(o); n = normals(o); q = p - H; a = np.arctan2(q[:, 0], q[:, 2] - .03) if axis == 'back' else np.arctan2(q[:, 0], q[:, 1] - .06)
            r = noise(np.c_[a * 26, q[:, 1] * (3 if axis == 'back' else 9), q[:, 2] * 5], 1, 101) * .6 + noise(np.c_[a * 70, q[:, 1] * 6, q[:, 2] * 9], 1, 102) * .4
            c = np.tile(rgb(col), (len(p), 1)) * (.35 + 1.25 * r[:, None]); setco(o, p + n * ((r - .5) * amp)[:, None]); paint(o, c)
        sc = weight(h, 'scalp')
        for st in S.get('hair', []):
            if st == 'short':
                hr = take(h, 'hair_short', body & (sc > .1)); p = coords(hr); n = normals(hr); q = p - H; edge = np.zeros(len(p), bool)
                bm = bmesh.new(); bm.from_mesh(hr.data); edge = np.array([v.is_boundary for v in bm.verts]); bm.free()
                vol = .010 + .017 * ss(.03, .10, q[:, 2]) + .008 * ss(.0, -.05, q[:, 1]) * ss(.05, .09, q[:, 2]) + (noise(p, 45, 7) - .5) * .008; vol[edge] = -.001
                setco(hr, p + n * vol[:, None]); modifier(hr, 'SMOOTH', factor=.4, iterations=1); pieces.append(('hair_short', hr, 1000, 3, lambda o: strands(o, S['hairc'], 'back', .006), .02))
            if st == 'long':
                hr = take(h, 'hair_long', grp('helper-hair') & (co[:, 2] > neckZ - .10) & ~((co[:, 1] < H[1] + .045) & (co[:, 2] < H[2] + .052))); hr.vertex_groups.clear(); hr.vertex_groups.new(name='head').add(list(range(len(hr.data.vertices))), 1, 'REPLACE'); modifier(hr, 'SOLIDIFY', thickness=.004, offset=1, use_rim_only=True)
                pieces.append(('hair_long', hr, 1700, 3, lambda o: strands(o, S['hairc'], 'down', .006), .02))
            if st in ('crop', 'mohawk'):
                m = body & (sc > (.25 if st == 'crop' else .1)); m &= (np.abs(co[:, 0]) < .03) if st == 'mohawk' else True
                hr = take(h, 'hair_' + st, m); p = coords(hr); n = normals(hr); q = p - H; bm = bmesh.new(); bm.from_mesh(hr.data); edge = np.array([v.is_boundary for v in bm.verts]); bm.free()
                vol = .0045 + .004 * ss(.05, .1, q[:, 2]) if st == 'crop' else .02 + .042 * ss(.04, .11, q[:, 2]) * ss(.032, .012, np.abs(q[:, 0])) + (noise(p, 60, 8) - .5) * .018; vol = np.where(edge, -.001, vol)
                setco(hr, p + n * vol[:, None]); modifier(hr, 'SMOOTH', factor=.3, iterations=1); pieces.append(('hair_' + st, hr, 650, 3, lambda o, k=.002 if st == 'crop' else .009: strands(o, S['hairc'], 'back', k), .02))
            if st == 'bob':
                hr = take(h, 'hair_bob', grp('helper-hair') & (co[:, 2] > H[2] - .095) & ~((co[:, 1] < H[1] + .045) & (co[:, 2] < H[2] + .052))); hr.vertex_groups.clear(); hr.vertex_groups.new(name='head').add(list(range(len(hr.data.vertices))), 1, 'REPLACE')
                p = coords(hr); q = p - H; w = ss(.05, -.08, q[:, 2]); p[:, 0] *= 1 + .1 * w; p[:, 1] += .012 * w * ss(0, .1, q[:, 1]); setco(hr, p); modifier(hr, 'SOLIDIFY', thickness=.004, offset=1, use_rim_only=True); pieces.append(('hair_bob', hr, 1000, 3, lambda o: strands(o, S['hairc'], 'down', .007), .02))
            if st == 'beard':
                q = co - H; ax = np.abs(q[:, 0]); lip = weight(h, 'lips'); m = body & (wh > .3) & (q[:, 2] > -.128) & (q[:, 1] < .06 + .55 * (q[:, 2] + .06)) & (lip < .05) & ((q[:, 2] < -.066 + .034 * ss(.03, .062, ax)) | ((np.abs(q[:, 2] + .058) < .011) & (ax < .04) & (q[:, 1] < .0)))
                hr = take(h, 'beard', m); p = coords(hr); n = normals(hr); q = p - H; bm = bmesh.new(); bm.from_mesh(hr.data); edge = np.array([v.is_boundary for v in bm.verts]); bm.free()
                vol = .006 + .016 * ss(-.06, -.1, q[:, 2]) * ss(.03, -.02, q[:, 1]) + (noise(p, 70, 9) - .5) * .002; vol = np.where(edge, -.0005, vol); setco(hr, p + n * vol[:, None] + np.c_[np.zeros(len(p)), np.zeros(len(p)), -.6 * np.maximum(vol - .008, 0)]); modifier(hr, 'SMOOTH', factor=.4, iterations=2); pieces.append(('beard', hr, 900, 3, lambda o: strands(o, S['hairc'], 'back', .006), .02))
            if st == 'hat':
                q = co - H; hr = take(h, 'hair_hat', body & (wh > .5) & (q[:, 2] > .035 + .35 * np.clip(-q[:, 1] - .0, -1, 0) * 0 - .25 * np.clip(q[:, 1], 0, .2)) ); p = coords(hr); n = normals(hr); q = p - H
                setco(hr, p + n * (.012 + .012 * ss(.07, .12, q[:, 2]))[:, None]); modifier(hr, 'SMOOTH', factor=.5, iterations=8); modifier(hr, 'SOLIDIFY', thickness=.008, offset=0, use_rim_only=True)
                def do_hat(o):
                    p = coords(o); n = normals(o); q = p - H; a = np.arctan2(q[:, 0], q[:, 1] - .06); rib = np.abs(np.sin(a * 34)); band = ss(.075, .068, q[:, 2] + .25 * q[:, 1]); kn = np.abs(np.sin(q[:, 2] * 520 + np.sin(a * 60)))
                    c = np.tile(rgb('6d7168'), (len(p), 1)) * (.5 + .6 * (rib * .7 + kn * .3)[:, None]); setco(o, p + n * (rib * .003 + band * .007 + kn * .0008)[:, None]); paint(o, c)
                pieces.append(('hair_hat', hr, 700, 3, do_hat, .02))

    # ---------- плотные копии: лепка и цвет ----------
    hi, lo = {}, {}
    for nm, base, tris, lv, fn, ext in pieces:
        a = base.copy(); a.data = base.data.copy(); a.name = nm + '_hi'; bpy.context.collection.objects.link(a); modifier(a, 'SUBSURF', levels=lv, render_levels=lv); fn(a); hi[nm] = a
        if HDM: b = a.copy(); b.data = a.data.copy(); bpy.context.collection.objects.link(b); bpy.data.objects.remove(base); b.name = nm; base = b
        b = base; mt = len(b.data.loop_triangles) if b.data.loop_triangles else 0; b.data.calc_loop_triangles(); mt = len(b.data.loop_triangles)
        if mt < tris * .8: modifier(b, 'SUBSURF', levels=1, render_levels=1); b.data.calc_loop_triangles(); mt = len(b.data.loop_triangles)
        if mt > tris: modifier(b, 'DECIMATE', ratio=tris / mt)
        b.data.polygons.foreach_set('use_smooth', [True] * len(b.data.polygons)); lo[nm] = b
        a.data.polygons.foreach_set('use_smooth', [True] * len(a.data.polygons))
    bpy.data.objects.remove(h); own = {('hair_own' if k == 'hair' else k): o for k, o in own.items()}; lo.update(own); HO = [k for k in own if k.startswith('hair')]
    # ---------- развёртка в один атлас ----------
    for nm, o in lo.items():
        if nm in own: src = o.data.uv_layers['src']; o['bake'] = o.data.materials[0].name; u = np.empty(len(o.data.loops) * 2); src.data.foreach_get('uv', u)
        o.data.materials.clear(); m = bpy.data.materials.new(nm); m.use_nodes = True; o.data.materials.append(m)
        for l in [l.name for l in o.data.uv_layers if nm not in own or l.name != 'src']: o.data.uv_layers.remove(o.data.uv_layers[l])
        l = o.data.uv_layers.new(name='UVMap'); o.data.uv_layers.active = l; l.active_render = True
        if nm in HO: l.data.foreach_set('uv', u)
        for ca in list(o.data.color_attributes): o.data.color_attributes.remove(ca)
    bpy.ops.object.select_all(action='DESELECT')
    for k, o in lo.items(): o.select_set(k not in HO)
    bpy.context.view_layer.objects.active = lo['skin']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.002); bpy.ops.object.mode_set(mode='OBJECT')
    for o in lo.values(): o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for nm, o in lo.items():
        k = 1. if nm in HO else {'skin': 1.35, 'eyes': 1.6}.get(nm, (1.1 if nm in ('hair_short', 'hair_long') else .75) if nm.startswith('hair') or nm == 'beard' else 1.); u = np.empty(len(o.data.loops) * 2); l = o.data.uv_layers['UVMap']; l.data.foreach_get('uv', u); l.data.foreach_set('uv', u * k)
    if HO:                                                    # пряди в наборе лежат стопкой: их укладываем отдельно, чтобы не слиплись с остальным
        for k in HO: lo[k].select_set(False)
        bpy.context.view_layer.objects.active = lo['skin']
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.003, rotate=True, scale=True); bpy.ops.object.mode_set(mode='OBJECT')
        def dens(o):
            o.data.calc_loop_triangles(); l = o.data.uv_layers['UVMap']; u = np.empty(len(o.data.loops) * 2); l.data.foreach_get('uv', u); u = u.reshape(-1, 2); t = np.array([list(t.loops) for t in o.data.loop_triangles]); p = u[t]; A = np.abs(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])).sum() / 2; return math.sqrt(A / sum(t.area for t in o.data.loop_triangles)), u, l
        d1 = dens(lo.get('jacket') or lo.get('suit') or lo['pants'])[0]
        for i, k in enumerate(HO): d2, u, l = dens(lo[k]); u = u * min(.55 / np.ptp(u, 0).max(), d1 / d2 * 1.1); l.data.foreach_set('uv', (u - u.min(0) + [3 + 2 * i, 0]).ravel()); lo[k].select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.003, rotate=True, scale=True, **({'merge_overlap': True} if HO else {})); bpy.ops.object.mode_set(mode='OBJECT')
    # ---------- запекание ----------
    sc_ = bpy.context.scene; sc_.render.engine = 'CYCLES'; sc_.cycles.device = 'CPU'; sc_.cycles.samples = 1; sc_.render.bake.margin = 6
    img = {k: bpy.data.images.new(k, AT, AT, alpha=(k == 'col'), float_buffer=False, is_data=(k != 'col')) for k in ('col', 'nrm', 'ao', 'alp')}
    em = bpy.data.materials.new('emit'); em.use_nodes = True; nt = em.node_tree; nt.nodes.clear(); at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'Col'; e = nt.nodes.new('ShaderNodeEmission'); ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(at.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], ou.inputs[0])
    for o in hi.values(): o.data.materials.clear(); o.data.materials.append(em)
    texn = {}
    for nm, o in lo.items(): t = o.data.materials[0].node_tree.nodes.new('ShaderNodeTexImage'); o.data.materials[0].node_tree.nodes.active = t; texn[nm] = t
    hairs = [k for k in lo if k.startswith('hair')]
    al = np.ones(AT * AT, np.float32)
    for nm, o in own_items(lo, own):                                          # вещь из набора: её же карты переносим в общий атлас
        for k, q in lo.items(): q.hide_render = k != nm and k.startswith('hair')
        for q in hi.values(): q.hide_render = True
        m = bpy.data.materials[o['bake']]; nt = m.node_tree; N_ = nt.nodes; t = N_.new('ShaderNodeTexImage'); final = o.data.materials[0]; texn[nm] = final.node_tree.nodes.active; o.data.materials[0] = m
        bpy.ops.object.select_all(action='DESELECT'); activate(o); ln = nt.links.new
        for key, typ, smp in (('col', 'EMIT', 1), ('alp', 'EMIT', 1), ('nrm', 'NORMAL', 1), ('ao', 'AO', 24)):
            if key == 'alp':
                if nm not in HO: continue
                ln(N_[m['tex']].outputs['Alpha'], N_[m['emit']].inputs[0])
            if key == 'col': ln(N_[m['emit']].outputs[0], N_[m['out']].inputs[0])                    # рубашка и штаны делят один материал
            if key == 'nrm': ln(N_[m['diff']].outputs[0], N_[m['out']].inputs[0])
            t.image = img[key]; N_.active = t; sc_.cycles.samples = smp; bpy.ops.object.bake(type=typ, use_selected_to_active=False, use_clear=False, margin=2 if key == 'alp' else 6)
        o.data.materials[0] = final; o.data.uv_layers.remove(o.data.uv_layers['src'])
    for nm in lo:
        if nm in own: continue
        ext = next(x[5] for x in pieces if x[0] == nm)
        for k, o in lo.items(): o.hide_render = k != nm and (k not in own or k in HO)     # иначе тень всех причёсок ляжет на лицо и спину
        for k, o in hi.items(): o.hide_render = k != nm and (k.startswith('hair') )
        bpy.ops.object.select_all(action='DESELECT'); hi[nm].select_set(True); lo[nm].select_set(True); bpy.context.view_layer.objects.active = lo[nm]
        for key, typ, smp in (('col', 'EMIT', 1), ('nrm', 'NORMAL', 1), ('ao', 'AO', 24)):
            texn[nm].image = img[key]; sc_.cycles.samples = smp
            bpy.ops.object.bake(type=typ, use_selected_to_active=True, cage_extrusion=ext, max_ray_distance=ext * 2.5, use_clear=False, margin=6)
    a = np.empty(AT * AT * 4, np.float32); img['col'].pixels.foreach_get(a); b = np.empty_like(a); img['ao'].pixels.foreach_get(b); a = a.reshape(-1, 4); b = b.reshape(-1, 4); a[:, :3] *= .35 + .65 * b[:, :3]; a[:, 3] = 1
    if HO:                                                    # прозрачны только места между прядями
        q = np.empty(AT * AT * 4, np.float32); img['alp'].pixels.foreach_get(q); q = q.reshape(-1, 4); used = np.any([mask_of(lo[k], AT) for k in HO], 0); a[:, 3] = np.where(used, np.clip(q[:, 0], 0, 1), 1)
    img['col'].pixels.foreach_set(a.ravel()); img['col'].update()
    n_ = np.empty(AT * AT * 4, np.float32); img['nrm'].pixels.foreach_get(n_); n_ = n_.reshape(-1, 4); n_[n_[:, :3].sum(1) < .3, :3] = .5, .5, 1; img['nrm'].pixels.foreach_set(n_.ravel()); img['nrm'].update()   # глубина ноздрей и век: лучи не попали, без этого она светится
    if AT < 1024: img['nrm'].scale(AT // 2, AT // 2)
    # ---------- готовые материалы ----------
    for i in ('col', 'nrm'): img[i].name = f'{name}_{i}'; img[i].pack()
    ROUGH = {'skin': .55, 'feet': .6, 'eyes': .15, 'boots': .6}
    for nm, o in lo.items():
        m = o.data.materials[0]; nt = m.node_tree; pr = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); texn[nm].image = img['col']; nt.links.new(texn[nm].outputs[0], pr.inputs['Base Color'])
        if nm in HO: nt.links.new(texn[nm].outputs[1], pr.inputs['Alpha'])
        t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = img['nrm']; nn = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t2.outputs[0], nn.inputs['Color']); nt.links.new(nn.outputs[0], pr.inputs['Normal']); pr.inputs['Roughness'].default_value = ROUGH.get(nm, .88)
        o.hide_render = nm.startswith('hair') and nm != (hairs or [nm])[0]; m.name = nm
        for g in [g for g in o.vertex_groups if g.name not in J]: o.vertex_groups.remove(g)
        o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig
    for o in hi.values(): bpy.data.objects.remove(o)
    tot = 0
    for o in lo.values(): o.data.calc_loop_triangles(); tot += len(o.data.loop_triangles)
    bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); rig.name = 'rig'
    for o in lo.values(): o.hide_set(False); o.select_set(True)
    f = os.path.join(OUT, ('hd_' if HDM else '') + name + '.glb')
    bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', use_selection=True, export_animations=False, export_image_format='WEBP', export_image_quality=82, export_vertex_color='NONE')
    print('DONE', name, 'tris', tot, 'KB', os.path.getsize(f) // 1024, 'parts', list(lo))
    if PREV != '-': preview(name, rig)

def preview(name, rig):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; rig.hide_render = True
    try: bpy.context.preferences.addons['cycles'].preferences.compute_device_type = 'CUDA'; [setattr(d, 'use', True) for d in bpy.context.preferences.addons['cycles'].preferences.devices]; sc.cycles.device = 'GPU'
    except Exception as e: print(e)
    w = bpy.data.worlds.get('w') or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); bg = nt.nodes.new('ShaderNodeBackground'); nt.links.new(bg.outputs[0], nt.nodes.new('ShaderNodeOutputWorld').inputs[0]); bg.inputs[0].default_value = (.55, .62, .7, 1); bg.inputs[1].default_value = .6
    s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 3.2; s.data.angle = .1; s.rotation_euler = (math.radians(48), 0, math.radians(-38)); sc.collection.objects.link(s)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
    from mathutils import Vector
    for tag, d, at, sz, rx, ry in (('full', (-.55, -1, .12), (0, -.03, .92), 1.95, 520, 720), ('back', (.6, 1, .35), (0, 0, .92), 1.95, 520, 720), ('face', (-.4, -1, .02), (0, -.05, max(v.co.z for v in rig.children[0].data.vertices) - .1), .42, 720, 720)):
        d = Vector(d).normalized(); at = Vector(at); cam.data.ortho_scale = sz; cam.location = at + d * 5; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sc.render.resolution_x, sc.render.resolution_y = rx, ry
        sc.render.filepath = f'{PREV}/{name}_{tag}.png'; bpy.ops.render.render(write_still=True)

E = 'expression/units/caucasian/'
CAST = {
    'hero_m': dict(macro=dict(gender=1, age=.5, muscle=.68, weight=.48, height=.55, proportions=.75), skin='c48e6c', jacket='b4b0a6', pants='a9a9a9', boots='4a3524', hairc='8c8078', brow='2b1d13', stubble=.55, hair=['hat', 'crop', 'mohawk', 'beard'], iris='4d6472', sculpt=1, wear=[('cortu_cargo_pants', 'pants', .6), ('toigo_ankle_boots_male', 'boots', None), ('short04', 'hair_short', .5), ('short02', 'hair_long', .5)]),
    'hero_f': dict(macro=dict(gender=0, age=.45, muscle=.6, weight=.42, height=.55, proportions=.8, cupsize=.4), skin='cf9b7b', lips='b0625a', jacket='b4b0a6', pants='a9a9a9', boots='4a3524', hairc='8c8078', brow='3a281b', hair=['hat'], iris='52633f', loose=.8, dirt=.22, sculpt=1, wear=[('cortu_cargo_pants', 'pants', .6), ('toigo_ankle_boots_female', 'boots', None), ('long01', 'hair_long', .5), ('bob02', 'hair_bob', .5), ('braid01', 'hair_short', .5)]),
    'trader': dict(macro=dict(gender=1, age=.82, muscle=.5, weight=.72, height=.5, proportions=.4), skin='b98062', jacket='5d6245', pants='4a4438', boots='2f251c', hairc='8b8781', brow='77716a', stubble=1.5, hair=['short'], iris='5b6b74', jhem=-.03, scalp=.4),
    'zombie_m': dict(zombie=1, macro=dict(gender=1, age=.6, muscle=.42, weight=.28, height=.6, proportions=.4), skin='8f927b', jacket='6b7078', pants='4a4a4e', boots='332a22', hairc='3a332b', hair=['short'], sleeve=1.35, sleeve2=.75, leg2=1.45, dirt=.75, jstyle='shirt', collar=0, tris=1., scalp=.5),
    'zombie_f': dict(zombie=1, macro=dict(gender=0, age=.55, muscle=.4, weight=.3, height=.5, proportions=.4), skin='9a9785', jacket='7d4a44', pants='4b5568', boots=None, hairc='4a3a2c', sculpt=1, wear=[('long01', 'hair_long', .5)], sleeve=.7, sleeve2=1.2, leg=1.5, dirt=.75, jstyle='shirt', collar=0, tris=1., loose=.7),
    'zombie_b': dict(zombie=1, macro=dict(gender=1, age=.62, muscle=.95, weight=.95, height=.92, proportions=.3), skin='84806c', jacket='a85f2a', stripe='c9c7a4', pants='3b3d3a', boots='241e1a', hairc='2b2520', hair=['short'], sleeve=.6, sleeve2=.45, dirt=.8, jstyle='jacket', collar=.01, tris=1., scalp=.6),
}
# Люди из наборной одежды. Часть, яркость серого: jacket и pants в игре красит цвет персонажа, None — цвет как есть
G_, P_ = .68, .6; tone = dict(african=0, asian=.1, caucasian=.9)
def man(age, muscle, weight, wear, **kw): return {**dict(macro=dict(gender=1, age=age, muscle=muscle, weight=weight, height=.55, proportions=.6), skin='c08c6c', dirt=.35, wear=wear, atlas=768, tris=.9), **kw}
def woman(age, muscle, weight, wear, **kw): return {**dict(macro=dict(gender=0, age=age, muscle=muscle, weight=weight, height=.5, proportions=.7, cupsize=.4), skin='cf9b7b', lips='b0625a', dirt=.25, wear=wear, atlas=768, tris=.9), **kw}
AFR = dict(race=dict(african=.9, asian=0, caucasian=.1), skin='6d4630', lips='6a3a34', brow='17100c'); ASN = dict(race=dict(african=0, asian=.9, caucasian=.1), skin='d0a47c', brow='1c1512')
CAST.update({
    'm_work': man(.55, .7, .6, [('male_worksuit01', 'jacket', G_), ('shoes03', 'boots', None), ('short02', 'hair', .5)], split='male_worksuit01', stubble=.7),
    'm_shirt': man(.4, .55, .45, [('male_casualsuit03', 'jacket', G_), ('shoes04', 'boots', None), ('short03', 'hair', .5)], split='male_casualsuit03', stubble=.3, **ASN),
    'm_coat': man(.72, .6, .62, [('male_casualsuit05', 'jacket', G_), ('shoes02', 'boots', None), ('short04', 'hair', .5)], split='male_casualsuit05', stubble=1.1),
    'm_suit': man(.6, .45, .8, [('toigo_male_suit_3', 'jacket', G_), ('toigo_ankle_boots_male', 'boots', None), ('short01', 'hair', .5)], split='toigo_male_suit_3', dirt=.2),
    'm_afro': man(.42, .75, .5, [('toigo_fisherman_sweater', 'jacket', G_), ('male_casualsuit03', 'pants', P_), ('shoes01', 'boots', None), ('afro01', 'hair', .5)], lower='male_casualsuit03', cover=1.7, **AFR),
    'f_dress': woman(.4, .45, .4, [('toigo_shift_dress', 'jacket', G_), ('toigo_ballet_flats', 'boots', None), ('bob02', 'hair', .5)]),
    'f_skirt': woman(.75, .45, .72, [('toigo_long_full_skirt', 'pants', P_), ('toigo_fisherman_sweater', 'jacket', G_), ('toigo_ballet_flats', 'boots', None), ('rehmanpolanski_hair_bun_brown', 'hair', .5)], cover=1.7, coverleg=1.3),
    'f_suit': woman(.5, .5, .5, [('toigo_female_suit', 'jacket', G_), ('toigo_mj_cloth_shoes', 'boots', None), ('ponytail01', 'hair', .5)], split='toigo_female_suit', **AFR),
    'm_old': man(.8, .5, .7, [('male_casualsuit06', 'jacket', G_), ('shoes02', 'boots', None)], split='male_casualsuit06', stubble=1.4, brow='8a857c', scalp=.3),
    'm_medic': man(.55, .5, .5, [('male_casualsuit02', 'jacket', G_), ('shoes04', 'boots', None), ('short02', 'hair', .5), ('joepal_medical_mouth_protection', 'mask', None)], split='male_casualsuit02', **ASN),
    'f_jeans': woman(.4, .5, .45, [('female_casualsuit01', 'jacket', G_), ('shoes05', 'boots', None), ('braid01', 'hair', .5)], split='female_casualsuit01'),
    'f_sport': woman(.45, .65, .4, [('female_sportsuit01', 'jacket', G_), ('shoes04', 'boots', None), ('cortu_straight_bangs', 'hair', .5)], split='female_sportsuit01', **ASN),
    'z_groom': man(.45, .45, .4, [('toigo_suit_with_jacket_and_bowtie', 'jacket', .3), ('toigo_ankle_boots_male', 'boots', None), ('short01', 'hair', .4)], split='toigo_suit_with_jacket_and_bowtie', zombie=1, skin='8a8f7c', dirt=.8, atlas=512, tris=.8),
    'z_jeans': woman(.45, .4, .35, [('female_casualsuit02', 'jacket', G_), ('shoes05', 'boots', None), ('long01', 'hair', .4)], split='female_casualsuit02', zombie=1, skin='9a9785', dirt=.8, atlas=512, tris=.8),
    'z_office': man(.6, .4, .35, [('toigo_male_suit_3', 'jacket', G_), ('toigo_ankle_boots_male', 'boots', None), ('short04', 'hair', .4)], split='toigo_male_suit_3', zombie=1, skin='8f927b', dirt=.8, atlas=512, tris=.7),
    'z_work': man(.65, .6, .7, [('male_worksuit01', 'jacket', G_), ('shoes03', 'boots', None), ('short03', 'hair', .4)], split='male_worksuit01', zombie=1, skin='8a8d74', dirt=.8, atlas=512, tris=.7),
    'z_dress': woman(.5, .4, .3, [('toigo_camisole_dress_with_full_skirt', 'jacket', G_), ('toigo_flats', 'boots', None), ('long01', 'hair', .4)], zombie=1, skin='9a9785', dirt=.8, atlas=512, tris=.7),
    'z_nana': woman(.95, .3, .6, [('toigo_long_full_skirt', 'pants', P_), ('toigo_fisherman_sweater', 'jacket', G_), ('toigo_ballet_flats', 'boots', None), ('rehmanpolanski_hair_bun_brown', 'hair', .6)], cover=1.7, coverleg=1.3, zombie=1, skin='9c9a88', dirt=.8, atlas=512, tris=.7),
})
# Второй набор тел (партия 5): жители в другой одежде и мертвецы, которых узнаёшь издалека
CAST.update({
    'm_polo': man(.38, .72, .42, [('namuhekam_male_polo_shirt', 'jacket', G_), ('cortu_cargo_pants', 'pants', P_), ('shoes04', 'boots', None), ('short01', 'hair', .5)], stubble=.5),
    'm_beard': man(.66, .75, .68, [('male_casualsuit04', 'jacket', G_), ('shoes03', 'boots', None), ('short02', 'hair', .5), ('rehmanpolanski_beard_viking', 'hair', .5)], split='male_casualsuit04'),
    'm_vest': man(.5, .5, .4, [('male_casualsuit01', 'jacket', G_), ('shoes01', 'boots', None), ('jujube_newsboy_cap', 'mask', None)], split='male_casualsuit01', stubble=.8, scalp=.3),
    'm_boss': man(.7, .55, .86, [('toigo_male_double-breasted_suit', 'jacket', G_), ('toigo_ankle_boots_male', 'boots', None), ('fedora01', 'mask', None)], split='toigo_male_double-breasted_suit', stubble=.6, dirt=.15, scalp=.3),
    'f_lady': woman(.62, .4, .5, [('female_elegantsuit01', 'jacket', G_), ('toigo_flats', 'boots', None), ('toigo_curled_under_bob', 'hair', .5)], split='female_elegantsuit01', dirt=.12),
    'f_tier': woman(.42, .5, .55, [('toigo_dress_with_tiered_skirt', 'jacket', G_), ('toigo_ankle_boots_female', 'boots', None), ('elvs_double_mh_braid', 'hair', .5)]),
    'f_harem': woman(.48, .55, .45, [('toigo_turtleneck_halter_top', 'jacket', G_), ('toigo_harem_pants', 'pants', P_), ('toigo_mj_cloth_shoes', 'boots', None), ('toigo_inverted_bob', 'hair', .5)], **ASN),
    'f_short': woman(.4, .7, .42, [('joepal_crude_t-shirt_female', 'jacket', G_), ('cortu_jeans_shorts', 'pants', P_), ('shoes05', 'boots', None), ('elvs_french_braid_variation', 'hair', .5)], **AFR),
    'z_biker': man(.5, .7, .55, [('male_casualsuit04', 'jacket', G_), ('shoes03', 'boots', None), ('culturalibre_motorcycle_helmet', 'mask', None)], split='male_casualsuit04', zombie=1, skin='8a8f7c', dirt=.8, atlas=512, tris=.7),
    'z_bag': man(.5, .35, .3, [('male_casualsuit01', 'jacket', G_), ('shoes01', 'boots', None), ('jujube_bag_on_head', 'mask', None)], split='male_casualsuit01', zombie=1, skin='8f927b', dirt=.8, atlas=512, tris=.7),
    'z_santa': man(.8, .5, .97, [('male_casualsuit02', 'suit', 1.), ('shoes02', 'boots', None), ('joepal_xmas_cap', 'mask', None), ('rehmanpolanski_beard_viking', 'hair', .95)], zombie=1, skin='8f8d7b', dirt=.7, atlas=512, tris=.75),
    'z_sport': woman(.4, .5, .35, [('female_sportsuit01', 'jacket', G_), ('shoes04', 'boots', None), ('ponytail01', 'hair', .4)], split='female_sportsuit01', zombie=1, skin='9a9785', dirt=.75, atlas=512, tris=.7),
    'z_kimono': woman(.55, .4, .35, [('mindfront_kimono', 'suit', None), ('toigo_flats', 'boots', None), ('rehmanpolanski_hair_bun_brown', 'hair', .3)], zombie=1, skin='a5a294', dirt=.7, atlas=512, tris=.75),
    'z_lady': woman(.6, .35, .35, [('female_elegantsuit01', 'jacket', G_), ('toigo_flats', 'boots', None), ('toigo_blunt_bob_with_bangs', 'hair', .4)], split='female_elegantsuit01', zombie=1, skin='97957f', dirt=.8, atlas=512, tris=.7),
    'z_bare': man(.45, .92, .5, [('cortu_jeans_shorts', 'pants', P_), ('learning_mma_fighting_gloves', 'mask', None), ('shoes04', 'boots', None), ('wdg_scruffy_beard', 'hair', .4)], zombie=1, skin='8b8d76', dirt=.95, atlas=512, tris=.8, scalp=.4),
    'z_big': woman(.6, .5, 1., [('toigo_dress_with_tiered_skirt', 'jacket', G_), ('toigo_flats', 'boots', None), ('toigo_curled_under_bob_with_bangs', 'hair', .4)], zombie=1, skin='9a957f', dirt=.85, atlas=512, tris=.75),
})
# Дети: рост и пропорции от возраста MakeHuman (.19 — около десяти лет, .3 — подросток), одежда та же, что у взрослых, по росту
def child(g, age, wear, **kw): return {**dict(macro=dict(gender=g, age=age, muscle=.5, weight=.5, height=.5, proportions=.6), skin='d6a486', dirt=.12, wear=wear, atlas=768, tris=.9, loose=.9), **kw}
CAST.update({
    'k_girl': child(.25, .19, [('male_casualsuit05', 'jacket', G_), ('shoes05', 'boots', None), ('ponytail01', 'hair', .5)], split='male_casualsuit05', lips='b8736a'),
    'k_teen': child(.1, .33, [('male_casualsuit05', 'jacket', G_), ('shoes02', 'boots', None), ('ponytail01', 'hair', .5)], split='male_casualsuit05', lips='b8736a', dirt=.3),
    'k_boy': child(.8, .17, [('male_casualsuit03', 'jacket', G_), ('shoes04', 'boots', None), ('short03', 'hair', .5)], split='male_casualsuit03'),
})
for k, v in CAST.items():
    if ONLY and k not in ONLY: continue
    build(k, v)
