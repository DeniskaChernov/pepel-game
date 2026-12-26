# Дальние версии тяжёлых деталей: <имя>_lo → 3d/kit43. blender -b -t 2 --factory-startup -P lod.py -- папка [имя…]
# Берёт готовые наборы, а не скрипты моделей: цвет, слой и запечённое затенение остаются какими были.
import bpy, bmesh, gzip, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import pack, np, TILE
from pack import unpack
from mathutils.bvhtree import BVHTree

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '3d')
WANT = [('kit38', r'z_', lambda n: min(1500, max(900, n * .07))), ('kit38', r'f_stool$', lambda n: 1500), ('kit2', r'myc_s$', lambda n: 700),
        ('kit36', r'(field|mill|sawmill|well|storage)$', lambda n: n * .22), ('kit41', r'parking|garages', lambda n: n * .22), ('kit42', r'quarry$', lambda n: n * .25)]
REC = [('p', '<u2', 3), ('l', '<u2'), ('n', 'i1', 4), ('uv', '<i2', 2), ('c', 'u1', 4)]

def load(d):
    m = json.load(open(f'{HERE}/{d}/kit.json', encoding='utf-8')); v, ix = unpack(gzip.open(f'{HERE}/{d}/kit.bin.gz').read(), m['vbytes']); V, I = v.tobytes(), ix.tobytes()
    return {n: (np.frombuffer(V, REC, q['v'], q['vo']), np.frombuffer(I, '<u4' if q['i32'] else '<u2', q['i'], q['io']).reshape(-1, 3).astype(int), q) for n, q in m['parts'].items()}

def weld(P, N, L):
    """Сшивает расщеплённые вершины. Разные слои и две стороны одного листа остаются врозь: иначе слои смешаются, а лист станет неразборным"""
    at, to, rep = {}, np.empty(len(P), int), []
    for i, k in enumerate(zip(*np.round(P * 5000).astype(int).T.tolist(), L.tolist())):
        for g in at.setdefault(k, []):
            if all(N[j] @ N[i] > -.5 for j in g[1]): g[1].append(i); to[i] = g[0]; break
        else: at[k].append((len(rep), [i])); to[i] = len(rep); rep.append(i)
    return to, np.array(rep)

def solid(P, F, L, UV, C, goal):
    """Звено цепи и дырчатый кожух не жмутся и съедают всё, что отпущено соседям: труба выходит в три грани. Если таких кусков много, их заменяют выпуклые оболочки"""
    r = list(range(len(P)))
    def top(a):
        while r[a] != a: r[a] = r[r[a]]; a = r[a]
        return a
    for a, b, c in F.tolist(): r[top(b)] = top(a); r[top(c)] = top(a)
    S = np.array([top(a) for a in F[:, 0].tolist()]); all_ = np.linalg.norm(np.ptp(P, axis=0)); hard = []; o = np.argsort(S, kind='stable'); need = 0
    for T in np.split(o, np.where(np.diff(S[o]))[0] + 1):
        E, n = np.unique(np.sort(np.concatenate([F[T][:, q] for q in ([0, 1], [1, 2], [2, 0])]), axis=1), axis=0, return_counts=True); chi = len(np.unique(F[T])) - len(E) + len(T); size = np.linalg.norm(np.ptp(P[F[T].ravel()], axis=0)) / all_
        if len(T) > 24 and (chi < 0 and size < .55 or chi == 0 and (n > 1).all() and size < .2): hard.append(T); need += 16 - 8 * chi
    if need < goal * .3: return P, F, L, UV, C
    out = [[P], [np.delete(F, np.concatenate(hard), 0)], [L], [np.delete(UV, np.concatenate(hard), 0)], [np.delete(C, np.concatenate(hard), 0)]]; at = len(P)
    for T in hard:
        v = np.unique(F[T]); bm = bmesh.new(); [bm.verts.new(p) for p in P[v]]; h = bmesh.ops.convex_hull(bm, input=bm.verts[:]); bm.verts.index_update(); f = np.array([[q.index for q in g.verts] for g in bm.faces]); bm.free(); near = {k: (t, j) for t in T for j, k in enumerate(F[t])}; w = [[near[k] for k in q] for q in v[f].tolist()]; t, j = np.moveaxis(np.array(w), 2, 0)
        out[0].append(P[v]); out[1].append(f + at); out[2].append(L[v]); out[3].append(UV[t, j]); out[4].append(C[t, j]); at += len(v)
    return [np.concatenate(q) for q in out]

def slim(P, F, L, UV, C, goal):
    """Сжатие рёбер по всей детали сразу: плоское и мелкое уходит первым. Мера в конце лога — насколько старые вершины отошли от новой сетки, в процентах размера"""
    me = bpy.data.meshes.new('t'); me.from_pydata(P.tolist(), [], F.tolist())
    for l in range(int(L.max()) + 1): me.materials.append(None)
    me.polygons.foreach_set('material_index', L[F[:, 0]]); me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', C.ravel()); me.uv_layers.new(name='u').data.foreach_set('uv', UV.ravel())
    o = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, goal / len(F)); d.use_collapse_triangulate = True
    r = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return r

def lite(rec, F, q, goal, knit):
    P = rec['p'] / 65535 * np.array(q['sz']) + np.array(q['lo']); N = rec['n'][:, :3] / 127; to, rep = weld(P, N, rec['l']); f = to[F]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); _, one = np.unique(np.sort(f, axis=1), axis=0, return_index=True); m = np.zeros(len(f), bool); m[one] = 1; ok &= m
    me = slim(*solid(P[rep], f[ok], rec['l'][rep].astype(int), (rec['uv'] / 32767 * q['us'])[F[ok]], (rec['c'] / 255)[F[ok]], goal), goal); t = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons]); far = np.array([t.find_nearest(p)[3] for p in P[rep][::3].tolist()]) / np.linalg.norm(q['sz']) * 100; me.set_sharp_from_angle(angle=math.radians(75 if knit else 50)); k = len(me.loops)
    def get(d, a, w, t=float): x = np.empty(k * w, t); d.foreach_get(a, x); return x.reshape(k, w)
    vi = get(me.loops, 'vertex_index', 1, np.int32)[:, 0]; X = np.array([v.co[:] for v in me.vertices])[vi]; ly = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', ly)
    nn, uv, c = get(me.corner_normals, 'vector', 3), get(me.uv_layers['u'].data, 'uv', 2), get(me.color_attributes['c'].data, 'color', 4); bpy.data.meshes.remove(me)
    if knit: a = np.abs(np.cross(X[1::3] - X[::3], X[2::3] - X[::3])).argmax(1).repeat(3); uv = np.where((a == 0)[:, None], X[:, [2, 1]], np.where((a == 1)[:, None], X[:, [0, 2]], X[:, :2])) / TILE['fabric']      # от сжатия рёбер вязка мнётся, поэтому рисунок ложится заново
    lo, sz = X.min(0), np.maximum(np.ptp(X, axis=0), 1e-3); us = max(1, math.ceil(np.abs(uv).max())); r = np.zeros(k, REC); snap = lambda x, st, hi: np.clip(np.round(x / st) * st, -hi, hi)      # издалека точность не видна, а круглые числа жмутся вдвое лучше
    r['p'] = snap((X - lo) / sz * 65535, np.maximum(1, np.round(65535 * sz.max() / 1000 / sz)), 65535); r['l'] = np.repeat(ly, 3); r['n'][:, :3] = snap(nn * 127, 9, 127); r['uv'] = snap(uv / us * 32767, max(1, 32767 // (us * 64)), 32767); r['c'] = snap(np.clip(c, 0, 1) * 255, [3, 3, 3, 8], 255)
    u, ix = np.unique(r, return_inverse=True); first = np.full(len(u), k); np.minimum.at(first, ix, np.arange(k)); o = np.argsort(first); back = np.empty(len(u), int); back[o] = np.arange(len(u))      # порядок обхода, а не сортировки: так набор жмётся лучше
    return u[o], back[ix].reshape(-1, 3), dict(lo=lo.round(4).tolist(), sz=sz.round(4).tolist(), us=us), far

if __name__ == '__main__':
    out, *only = sys.argv[sys.argv.index('--') + 1:]; D, I, meta, vo, io, src = [], [], {}, 0, 0, {}
    for d, rx, goal in WANT:
        for n, (rec, F, q) in src.setdefault(d, load(d)).items():
            if not re.match(rx, n) or only and n not in only: continue
            r, f, m, far = lite(rec, F, q, goal(len(F)), d == 'kit38'); assert set(r['l']) <= set(rec['l']), n; ib = f.astype('<u2').tobytes(); assert len(r) < 65536, n; ib += b'\0' * (-len(ib) % 4)
            meta[n + '_lo'] = dict(v=len(r), vo=vo, i=f.size, io=io, i32=0, **m); D.append(r.tobytes()); I.append(ib); vo += r.nbytes; io += len(ib); print(f'LOD {n} {len(F)} -> {len(f)} слоёв {len(set(r["l"]))}/{len(set(rec["l"]))} отход {np.percentile(far, 95):.2f} {far.max():.2f}', flush=True)
    os.makedirs(out, exist_ok=True); open(f'{out}/kit.bin.gz', 'wb').write(pack(b''.join(D), b''.join(I))); json.dump(dict(pk=1, vbytes=vo, parts=meta), open(f'{out}/kit.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print('KIT', len(meta), 'КБ', os.path.getsize(f'{out}/kit.bin.gz') // 1024)
