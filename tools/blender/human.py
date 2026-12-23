# Лепит персонажа в Blender: гладкое тело из «скелета» (Skin + Subdivision), лицо, волосы, одежда,
# арматура с весами и анимации. Экспорт в glTF (.glb) для three.js.
# Запуск: blender -b -P tools/blender/human.py -- <out.glb> [zombie] [preview=<папка>]
import bpy, bmesh, sys, math
from mathutils import Vector, Quaternion

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0]
ZOMBIE = 'zombie' in argv
PREVIEW = next((a[8:] for a in argv if a.startswith('preview=')), None)
bpy.ops.wm.read_factory_settings(use_empty=True)
V = Vector

# ---------- 1. форма тела: цепочки точек (позиция, радиус по X, радиус по Y) ----------
A = math.radians(40)                      # A-поза рук
hunch = .05 if ZOMBIE else 0              # сутулость зомби
TORSO = [('pelvis', V((0, 0, .95)), .168, .12), ('waist', V((0, -.005, 1.1)), .148, .108), ('chest', V((0, -.015 - hunch * .3, 1.28)), .175, .125),
         ('upchest', V((0, -hunch * .6, 1.43)), .165, .11), ('neck', V((0, .01 - hunch, 1.5)), .055, .058),
         ('jaw', V((0, -.012 - hunch, 1.575)), .072, .085), ('skull', V((0, .005 - hunch, 1.665)), .097, .112), ('crown', V((0, .012 - hunch, 1.755)), .05, .06)]
def limb(start, direction, prof):
    d = direction.normalized(); return [(n, start + d * t, rx, ry) for n, t, rx, ry in prof]
pts = {n: (p, rx, ry) for n, p, rx, ry in TORSO}
edges = [(TORSO[k][0], TORSO[k + 1][0]) for k in range(len(TORSO) - 1)]
def chain(parent, items):
    prev = parent
    for n, p, rx, ry in items: pts[n] = (p, rx, ry); edges.append((prev, n)); prev = n
thin = .82 if ZOMBIE else 1
for s, S in ((1, 'L'), (-1, 'R')):
    up = pts['upchest'][0]
    sh = up + V((s * .175, .005, .015))
    chain('upchest', [('clav' + S, up + V((s * .08, 0, .01)), .07, .065), ('sh' + S, sh, .068 * thin, .066 * thin)])
    ad = V((s * math.sin(A), 0, -math.cos(A)))
    chain('sh' + S, limb(sh, ad, [('bic' + S, .12, .056 * thin, .058 * thin), ('el' + S, .29, .037, .037), ('fa' + S, .36, .042 * thin, .038 * thin),
                                   ('wr' + S, .53, .028, .022), ('palm' + S, .58, .04, .017), ('fing' + S, .66, .033, .012)]))
    hip = V((s * .095, 0, .92))
    ld = V((s * .01, -.012, -1))
    chain('pelvis', [('hip' + S, hip, .09, .09)])
    chain('hip' + S, limb(hip, ld, [('th' + S, .14, .095 * thin, .095 * thin), ('kn' + S, .41, .052, .055), ('calf' + S, .53, .058 * thin, .062 * thin),
                                   ('an' + S, .83, .036, .04)]))
    an = pts['an' + S][0]
    chain('an' + S, [('arch' + S, an + V((s * .005, -.08, -.045)), .043, .035), ('toe' + S, an + V((s * .01, -.17, -.06)), .042, .022)])
    chain('an' + S, [('heel' + S, an + V((0, .035, -.055)), .035, .03)])

names = list(pts)
me = bpy.data.meshes.new('Body'); me.from_pydata([pts[n][0] for n in names], [(names.index(a), names.index(b)) for a, b in edges], [])
body = bpy.data.objects.new('Body', me); bpy.context.collection.objects.link(body)
sk = body.modifiers.new('Skin', 'SKIN'); sk.branch_smoothing = 1; sk.use_smooth_shade = True
for k, n in enumerate(names):
    v = me.skin_vertices[0].data[k]; v.radius = (pts[n][1], pts[n][2]); v.use_root = n == 'pelvis'
sub = body.modifiers.new('Sub', 'SUBSURF'); sub.levels = sub.render_levels = 2
bpy.context.view_layer.objects.active = body; body.select_set(True)
for m in ('Skin', 'Sub'): bpy.ops.object.modifier_apply(modifier=m)

# ---------- 2. материалы ----------
def mat(name, col, rough=.8):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    m.diffuse_color = (*col, 1); return m
srgb = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (0, 2, 4))
M = [mat('Skin', srgb('8a9478' if ZOMBIE else 'd9a07c'), .6), mat('Jacket', srgb('4a4f45' if ZOMBIE else 'a8532b')), mat('Pants', srgb('3b3a36' if ZOMBIE else '2f3b52')),
     mat('Boots', srgb('2a2420')), mat('Hair', srgb('3a2a1e'), .9), mat('Eyes', srgb('d8d0c0' if ZOMBIE else '1b1612'), .3), mat('Blood', srgb('5a1610'), .5)]
SKIN, JACKET, PANTS, BOOTS, HAIR, EYES, BLOOD = range(7)
def setmat(o, idx):
    for m in M: o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = idx

# ---------- 3. лицо, волосы, ремень (отдельные детали) ----------
hx = pts['skull'][0]
def blob(name, loc, scale, idx, seg=16):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + 2, radius=1)
    for v in bm.verts: v.co = V((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2])) + loc
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); setmat(o, idx); return o
parts = [blob('Nose', hx + V((0, -.108, -.03)), (.016, .022, .026), SKIN, 12)]
for s in (1, -1):
    parts.append(blob('Eye', hx + V((s * .036, -.094, .0)), (.014, .008, .009), EYES, 12))
    parts.append(blob('Brow', hx + V((s * .036, -.1, .022)), (.021, .008, .005), HAIR, 10))
    parts.append(blob('Ear', hx + V((s * .095, .01, -.01)), (.012, .025, .032), SKIN, 12))
if not ZOMBIE:
    hair = blob('Hair', hx + V((0, .014, .02)), (.106, .121, .104), HAIR, 28)
    bm = bmesh.new(); bm.from_mesh(hair.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < hx.z - .01 + (v.co.y - hx.y) * -.35 and v.co.y < hx.y + .05 or v.co.z < hx.z - .06], context='VERTS')
    bm.to_mesh(hair.data); bm.free(); parts.append(hair)
bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.055, major_segments=40, minor_segments=8, location=(0, 0, .99))
belt = bpy.context.object; belt.name = 'Belt'; belt.scale = (.17, .124, .22); bpy.ops.object.transform_apply(scale=True); setmat(belt, BOOTS); parts.append(belt)

# одежда на теле — по зонам
setmat(body, SKIN)
bm = bmesh.new(); bm.from_mesh(body.data)
neckZ = pts['neck'][0].z - .03
import random; random.seed(3)
for f in bm.faces:
    c = f.calc_center_median(); lat = abs(c.x); i = PANTS
    if c.z > neckZ or lat > .43 and c.z < 1.15: i = SKIN                   # голова, шея, кисти
    elif c.z > .99 or lat > .17 and c.z > 1.0: i = JACKET                  # куртка с рукавами
    elif c.z < .1: i = BOOTS
    if ZOMBIE and i in (JACKET, PANTS) and random.random() < .05: i = BLOOD
    f.material_index = i
bm.to_mesh(body.data); bm.free()
bpy.ops.object.select_all(action='DESELECT')
for o in parts + [body]: o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join(); bpy.ops.object.shade_smooth()

# ---------- 4. арматура ----------
arm_d = bpy.data.armatures.new('Rig'); rig = bpy.data.objects.new('Rig', arm_d); bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
P = lambda n: pts[n][0]
BONES = [('Hips', P('pelvis') - V((0, 0, .05)), P('waist'), None), ('Spine', P('waist'), P('chest'), 'Hips'), ('Chest', P('chest'), P('upchest'), 'Spine'),
         ('Neck', P('upchest'), P('neck') + V((0, 0, .04)), 'Chest'), ('Head', P('neck') + V((0, 0, .04)), P('crown') + V((0, 0, .05)), 'Neck')]
for S in 'LR':
    BONES += [('Shoulder' + S, P('upchest'), P('sh' + S), 'Chest'), ('UpperArm' + S, P('sh' + S), P('el' + S), 'Shoulder' + S),
              ('ForeArm' + S, P('el' + S), P('wr' + S), 'UpperArm' + S), ('Hand' + S, P('wr' + S), P('fing' + S), 'ForeArm' + S),
              ('UpLeg' + S, P('hip' + S), P('kn' + S), 'Hips'), ('Leg' + S, P('kn' + S), P('an' + S), 'UpLeg' + S), ('Foot' + S, P('an' + S), P('toe' + S), 'Leg' + S)]
eb = arm_d.edit_bones
for n, h, t, par in BONES:
    b = eb.new(n); b.head, b.tail = h, t; b.roll = 0
    if par: b.parent = eb[par]; b.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')

# веса: каждая вершина — к 2 ближайшим костям, плавно (без «тепловых» весов: работает без интерфейса)
def seg_dist(p, a, b):
    ab = b - a; t = max(0, min(1, (p - a).dot(ab) / ab.length_squared)); return (a + ab * t - p).length
segs = {n: (h, t) for n, h, t, _ in BONES}
groups = {n: body.vertex_groups.new(name=n) for n in segs}
side_ok = lambda n, x: not (n.endswith('L') and x < -.04 or n.endswith('R') and x > .04)
for v in body.data.vertices:
    p = v.co; ds = sorted((seg_dist(p, *segs[n]), n) for n in segs if side_ok(n, p.x))
    if p.z > pts['neck'][0].z + .03: ds = [(0, 'Head')]
    elif .95 < p.z < 1.03 and abs(p.x) < .2: ds = [(0, 'Hips')]   # пояс жёстко на тазе
    best = ds[:2]; w = [1 / (d + .01) ** 4 for d, _ in best]; tot = sum(w)
    for (d, n), wi in zip(best, w): groups[n].add([v.index], wi / tot, 'REPLACE')
body.parent = rig; body.modifiers.new('Armature', 'ARMATURE').object = rig

# ---------- 5. анимации ----------
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='POSE')
pb = rig.pose.bones
for b in pb: b.rotation_mode = 'QUATERNION'
def rest_q(n): return rig.data.bones[n].matrix_local.to_quaternion()
def pose(n, axis, deg):
    """Поворот кости вокруг оси в пространстве персонажа (X — вбок, Y — назад, Z — вверх)."""
    q = Quaternion(V(axis), math.radians(deg)); r = rest_q(n); pb[n].rotation_quaternion = r.inverted() @ q @ r
def combo(n, *rots):
    q = Quaternion()
    for axis, deg in rots: q = Quaternion(V(axis), math.radians(deg)) @ q
    r = rest_q(n); pb[n].rotation_quaternion = r.inverted() @ q @ r
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
ARMDOWN = 72 if not ZOMBIE else 0   # опустить руки из A-позы
def base():
    for b in pb: b.rotation_quaternion = Quaternion(); b.location = V()
    for S, s in (('L', 1), ('R', -1)):
        if ZOMBIE: combo('UpperArm' + S, (Y, s * 45), (X, -80))
        else: combo('UpperArm' + S, (Y, s * 45))
    if ZOMBIE: pose('Spine', X, -12); pose('Neck', X, 10)
def key(f):
    for b in pb:
        b.keyframe_insert('rotation_quaternion', frame=f); b.keyframe_insert('location', frame=f)
def clip(name, frames, fn, loop=True):
    act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act
    for f in frames:
        base(); fn(f / frames[-1]); key(f)
    tr = rig.animation_data.nla_tracks.new(); tr.name = name; tr.strips.new(name, 1, act); rig.animation_data.action = None
    return act
sin = lambda t: math.sin(t * math.tau)
def walk(amp, knee, armamp, bob, lean):
    def fn(t):
        for S, s in (('L', 1), ('R', -1)):
            ph = t if S == 'L' else t + .5
            pose('UpLeg' + S, X, -amp * sin(ph)); pose('Leg' + S, X, knee * max(0, sin(ph + .25)) + 5)
            pose('Foot' + S, X, -8 * sin(ph))
            if not ZOMBIE: combo('UpperArm' + S, (Y, s * 45), (X, armamp * sin(ph))); pose('ForeArm' + S, X, -20 - 10 * max(0, -sin(ph)))
            else: combo('UpperArm' + S, (Y, s * 45), (X, -80 + 8 * sin(ph))); pose('ForeArm' + S, X, -10)
        pose('Spine', X, -lean - (12 if ZOMBIE else 0)); pb['Hips'].location = V((0, -bob * abs(math.cos(t * math.tau)), 0))
        pose('Hips', Z, 6 * sin(t)); pose('Chest', Z, -8 * sin(t))
    return fn
clip('Idle', range(1, 62, 6), lambda t: (pose('Chest', X, 2 * sin(t)), pose('Head', Z, 6 * sin(t * 1)), pose('Spine', X, -12 if ZOMBIE else 0)))
if ZOMBIE:
    clip('Walk', range(1, 42, 4), walk(18, 30, 0, .02, 6))
    clip('Run', range(1, 26, 3), walk(32, 55, 0, .04, 16))
    clip('Attack', range(1, 22, 3), lambda t: [combo('UpperArm' + S, (Y, s * 45), (X, -80 - 35 * sin(t / 2))) for S, s in (('L', 1), ('R', -1))] and pose('Spine', X, -12 - 20 * sin(t / 2)))
else:
    clip('Walk', range(1, 34, 4), walk(26, 40, 22, .03, 3))
    clip('Run', range(1, 22, 3), walk(42, 75, 45, .06, 12))
    def attack(t):  # замах правой рукой сверху вниз
        a = -150 if t < .45 else -150 + (t - .45) / .55 * 190
        combo('UpperArmR', (Y, -30), (X, a)); pose('ForeArmR', X, -40 if t < .45 else -10)
        pose('Spine', Z, 25 * (1 - t) - 10); pose('Chest', X, -10 * sin(t / 2))
    clip('Attack', range(1, 20, 3), attack, False)
    clip('Shoot', range(1, 14, 4), lambda t: (combo('UpperArmR', (Y, -10), (X, -85 + 10 * sin(t / 2))), pose('ForeArmR', X, -5)), False)
clip('Hit', range(1, 14, 4), lambda t: (pose('Spine', X, 18 * sin(t / 2)), pose('Head', X, 20 * sin(t / 2))), False)
def death(t):
    e = min(1, t * 1.4); pose('Hips', X, 85 * e * e); pb['Hips'].location = V((0, -.75 * e * e, 0)); pose('Spine', X, 10 * e); pose('Head', X, 25 * e)
    for S in 'LR': pose('UpLeg' + S, X, -20 * e); pose('Leg' + S, X, 30 * e)
clip('Death', range(1, 42, 5), death, False)
bpy.ops.object.mode_set(mode='OBJECT')
base()  # поза покоя для превью

# ---------- 6. превью и экспорт ----------
if PREVIEW:
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x, sc.render.resolution_y = 500, 700
    sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'
    bpy.ops.object.camera_add(location=(1.5, -3.4, 1.15), rotation=(math.radians(86), 0, math.radians(24))); sc.camera = bpy.context.object
    for act, fr in (('Idle', 1), ('Walk', 9), ('Run', 7), ('Attack', 10)):
        if act not in bpy.data.actions: continue
        for t in rig.animation_data.nla_tracks: t.mute = t.name != act
        sc.frame_set(fr); sc.render.filepath = f'{PREVIEW}/{"z" if ZOMBIE else "h"}_{act}.png'; bpy.ops.render.render(write_still=True)
    for t in rig.animation_data.nla_tracks: t.mute = False
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_apply=True, export_animation_mode='NLA_TRACKS',
                          export_yup=True, export_texcoords=False)
print('EXPORTED', OUT, 'verts', len(body.data.vertices), 'actions', [a.name for a in bpy.data.actions])
