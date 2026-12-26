# Сжатие для сети: вершины и индексы разностями по байтовым слоям, потом gzip. Втрое меньше простого gzip.
# python tools/pack.py  — перепаковать наборы 3d/kit* и персонажей 3d/models/*.glb. Повторный запуск безвреден.
import gzip, glob, json, os
import numpy as np
def _zz(a):
    d = a.astype(np.int32).astype(np.uint16).astype(np.int16); z = ((d << 1) ^ (d >> 15)).astype(np.uint16)
    return np.concatenate([(z & 255).astype(np.uint8), (z >> 8).astype(np.uint8)]).tobytes()
def pack(vb, ib):
    """vb: вершины по 20 байт, ib: индексы. Разжимает unpack() в js/gfx.js"""
    v = np.frombuffer(vb, '<u2').reshape(-1, 10).astype(np.int32); i = np.frombuffer(ib, '<u2').astype(np.int32)
    return gzip.compress(_zz(np.diff(v, axis=0, prepend=0).T.reshape(-1)) + _zz(np.diff(i, prepend=0)), 9, mtime=0)
def mend(P, N, tri):
    """Разворачивает треугольники, обход которых спорит с нормалями: с изнанки их не видно, и вместо фаски сквозит щель. Возвращает маску"""
    a, b, c = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]; n = np.cross(b - a, c - a); m = N[tri].sum(1); bad = (n * m).sum(1) < -.25 * np.linalg.norm(n, axis=1) * np.linalg.norm(m, axis=1); tri[bad] = tri[bad][:, ::-1]; return bad
def unpack(raw, vbytes):
    a = np.frombuffer(raw, np.uint8); m = (len(a) - vbytes) // 2; n = vbytes // 2
    def f(q, k): z = q[:k].astype(np.int32) | q[k:].astype(np.int32) << 8; return (z >> 1) ^ -(z & 1)
    return np.cumsum(f(a[:vbytes], n).reshape(10, -1), axis=1).astype(np.uint16).T.copy(), np.cumsum(f(a[vbytes:], m)).astype(np.uint16)
def repair(d):
    """Чинит обход граней в готовом наборе; затенение вывернутых граней берётся у соседей в той же точке"""
    m = json.load(open(d + '/kit.json', encoding='utf-8')); v, ix = unpack(gzip.open(d + '/kit.bin.gz').read(), m['vbytes']); assert pack(v.tobytes(), ix.tobytes())[10:] == open(d + '/kit.bin.gz', 'rb').read()[10:], d + ': распаковка не сошлась'; V = v.tobytes(); V = np.frombuffer(V, dtype=[('p', '<u2', 3), ('l', '<u2'), ('n', 'i1', 4), ('uv', '<i2', 2), ('c', 'u1', 4)]).copy(); I = bytearray(ix.tobytes()); tot = 0
    for q in m['parts'].values():
        r = V[q['vo'] // 20:q['vo'] // 20 + q['v']]; t = '<u4' if q['i32'] else '<u2'; tri = np.frombuffer(I, t, q['i'], q['io']).reshape(-1, 3).copy(); bad = mend(r['p'] / 65535 * np.array(q['sz']), r['n'][:, :3].astype(float), tri); tot += bad.sum()
        if not bad.any(): continue
        I[q['io']:q['io'] + q['i'] * (4 if q['i32'] else 2)] = tri.astype(t).tobytes(); w = np.zeros(q['v'], bool); w[tri[bad]] = 1; w[tri[~bad]] = 0; best = {}
        for k in np.where(~w)[0]: p = r['p'][k].tobytes(); best[p] = max(best.get(p, 0), r['c'][k, 3])
        for k in np.where(w)[0]: r['c'][k, 3] = max(r['c'][k, 3], best.get(r['p'][k].tobytes(), 200))
    if tot: open(d + '/kit.bin.gz', 'wb').write(pack(V.tobytes(), bytes(I)))
    print(d, 'развёрнуто', tot)
def drop(d, names):
    """Убирает детали из готового набора вместе с их вершинами"""
    m = json.load(open(d + '/kit.json', encoding='utf-8')); hit = [n for n in m['parts'] if n in names]
    if not hit: return
    v, ix = unpack(gzip.open(d + '/kit.bin.gz').read(), m['vbytes']); V, I, D, J, vo, io, out = v.tobytes(), ix.tobytes(), [], [], 0, 0, {}
    for n, q in m['parts'].items():
        if n in names: continue
        a = V[q['vo']:q['vo'] + q['v'] * 20]; b = I[q['io']:q['io'] + q['i'] * (4 if q['i32'] else 2)]; b += b'\0' * (-len(b) % 4); out[n] = {**q, 'vo': vo, 'io': io}; D.append(a); J.append(b); vo += len(a); io += len(b)
    open(d + '/kit.bin.gz', 'wb').write(pack(b''.join(D), b''.join(J))); json.dump({**m, 'vbytes': vo, 'parts': out}, open(d + '/kit.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(d, 'убрано', hit)
if __name__ == '__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '3d'))
    for f in glob.glob('kit*/kit.json'):
        m = json.load(open(f, encoding='utf-8')); g = f.replace('.json', '.bin.gz')
        if m.get('pk'): continue
        b = gzip.open(g).read(); open(g, 'wb').write(pack(b[:m['vbytes']], b[m['vbytes']:])); m['pk'] = 1; json.dump(m, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(g, os.path.getsize(g))
    for f in glob.glob('kit*/kit.json'): repair(os.path.dirname(f))
    for f in glob.glob('models/*.glb'): open(f + '.gz', 'wb').write(gzip.compress(open(f, 'rb').read(), 9, mtime=0)); os.remove(f); print(f + '.gz', os.path.getsize(f + '.gz'))
