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
if __name__ == '__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '3d'))
    for f in glob.glob('kit*/kit.json'):
        m = json.load(open(f, encoding='utf-8')); g = f.replace('.json', '.bin.gz')
        if m.get('pk'): continue
        b = gzip.open(g).read(); open(g, 'wb').write(pack(b[:m['vbytes']], b[m['vbytes']:])); m['pk'] = 1; json.dump(m, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(g, os.path.getsize(g))
    for f in glob.glob('models/*.glb'): open(f + '.gz', 'wb').write(gzip.compress(open(f, 'rb').read(), 9, mtime=0)); os.remove(f); print(f + '.gz', os.path.getsize(f + '.gz'))
