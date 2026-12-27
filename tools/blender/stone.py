# Камни и вода: rock1..4 (валун, скала, плита, щебень; тёзки из 3d/kit убраны), pebble1..2 (галька у воды), lily1..2 (кувшинки), stones (брод), driftwood (коряга на берегу).
# blender -b -t 2 --factory-startup -P tools/blender/stone.py -- C:/zombi-game/game/3d/kit49
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, math, random, numpy as np
import kit
from kit import B, C, norm, bake_and_save
from herd import orb, mix
from fowl import feather, flipcheck
from mathutils import Vector, noise as nz
from math import sin, cos, pi
V = lambda *a: np.array(a, float); ND = dict(noground=1); LO = ''
def rock(b, r, seed, sq=(1, .8, 1), at=(0, 0, 0), sub=4, keep=1., col='8d887c', moss=.5, cuts=11, sink=.22, strata=0.):
    """Глыба: шар, обрубленный случайными плоскостями, со сколами, трещинами и слоями. Мох сверху, потёки воды по бокам, земля снизу"""
    q = random.Random(seed); D = [norm(V(q.gauss(0, 1), q.gauss(.15, .8), q.gauss(0, 1))) for _ in range(cuts)]; K = [q.uniform(.60, .92) for _ in D]; sh = Vector((seed * 3.1, seed * 1.7, 0)); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); crack = {}
    for v in bm.verts:
        u = norm(np.array(v.co[:])); d = [k / max(1e-3, u @ n) for n, k in zip(D, K) if u @ n > .05]; m = min(d + [1.05]); m = min(m, 1.05); p = Vector(u * m); f = nz.noise(p * 2.1 + sh); g = nz.noise(p * 5.5 + sh); c = abs(nz.noise(p * 1.7 + sh * 2)); cr = max(0, 1 - c / .045); m *= 1 + .07 * f + .035 * g + .012 * nz.noise(p * 14 + sh) - .07 * cr
        if strata: m *= 1 + strata * (((p.y * 6 + f) % 1) - .5) * .1
        c0 = u * m * V(*sq) * r; c0[1] = max(c0[1], -sink * r); crack[v.index] = cr; v.co = c0 + V(*at)
    me = bpy.data.meshes.new('r'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('r', me); bpy.context.collection.objects.link(o)
    if keep < 1: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = keep
    i0 = len(b.p); b.mesh(o, lambda c, n, m: ('concrete', col), angle=34); wd = len(b.c[i0]); base, dark, gr, wet = V(*C(col)[:3]), V(*C('4c473f')[:3]), V(*C('55642c')[:3]), V(*C('6d6a62')[:3])
    for i in range(i0, len(b.p)):
        p = np.array(b.p[i]); n = np.array(b.n[i]); l = Vector(((p - V(*at)) / r).tolist()); a = nz.noise(l * 2.4 + sh); k = base * (1 + .16 * a + .10 * nz.noise(l * 9 + sh)); c = max(0, 1 - abs(nz.noise(l * 1.7 + sh * 2)) / .06); k = k + (dark - k) * .55 * c
        s = max(0, nz.noise(Vector((l.x * 7, l.y * .8, l.z * 7)) + sh)) * (1 - abs(n[1])); k = k + (wet - k) * min(.6, s * 1.6); g = np.clip((n[1] - .35) * 1.7 + nz.noise(l * 3.1 + sh * 3) * 1.5 - 1 + moss, 0, 1); k = k + (gr * (1 + .3 * nz.noise(l * 12)) - k) * g * .85; h = np.clip(1 - p[1] / (r * .28), 0, 1); k = k * (1 - .34 * h); b.c[i] = list(np.clip(k, .02, 1)) + [1.] * (wd - 3)
    bpy.data.objects.remove(o)
def done(b, name, **m): b.meta = {**ND, **m}; b.done(name + LO)
def rocks():
    f = .28 if LO else 1
    b = B(); rock(b, .55, 3, (1.1, .84, .95), keep=.42 * f); done(b, 'rock1', r=.47)
    b = B(); rock(b, 1.0, 7, (1.2, .82, .95), keep=.6 * f, strata=1); rock(b, .42, 31, (1.1, .75, 1), (.98, 0, .55), 3, .8 * f); rock(b, .22, 41, (1, .7, 1.1), (-.92, 0, .72), 2, 1); done(b, 'rock2', r=.85)
    b = B(); rock(b, 1.7, 12, (1.1, 1.0, 1.15), keep=.8 * f, strata=1.6, cuts=14); rock(b, .7, 33, (1.1, .75, 1), (1.62, 0, .95), 3, 1 * f); rock(b, .42, 43, (1, .8, 1.1), (-1.5, 0, 1.25), 3, .6 * f); done(b, 'rock3', r=1.44)
    b = B()
    for i in range(3 if LO else 9): q = random.Random(i + 60); a = i * 2.4; w = .13 * math.sqrt(i) * 1.15; rock(b, q.uniform(.11, .22) * (1.5 if not i else 1), 60 + i, (1.1, .75, 1), (cos(a) * w, 0, sin(a) * w), 2, .8, moss=.2, cuts=8)
    done(b, 'rock4', r=.34)
def pebbles(name, seed, n):
    q = random.Random(seed); b = B()
    for i in range(n // 3 if LO else n):
        a = i * 2.4 + q.uniform(-.3, .3); w = 1.35 * math.sqrt((i + .5) / n); r = q.uniform(.03, .085) * (1.6 if q.random() < .1 else 1); c = ('7a7468', '5e6264', '4c4842', '84765e', '6a584c', '908a7c')[q.randrange(6)]; orb(b, (cos(a) * w, r * .25, sin(a) * w * .7), r, mix(c, '5a564e', q.random() * .3), 6, 'plain', (q.uniform(1, 1.5), .55, q.uniform(.8, 1.2)))
    done(b, name)
def lily(name, seed, n):
    q = random.Random(seed); b = B()
    for i in range(n):
        a = i * 2.4 + q.uniform(-.3, .3); w = .42 * math.sqrt(i) + q.uniform(0, .1); r = q.uniform(.17, .29); c = V(cos(a) * w, .015 + .004 * i, sin(a) * w); f0 = q.uniform(0, 6.28); m = 7 if LO else 14; P, K = [c], [mix('24441f', '4a6a2c', .5)]
        for j in range(m + 1): t = f0 + .25 + j / m * (6.283 - .5); e = r * (1 + .03 * sin(j * 2.1)); P.append(c + V(cos(t) * e, .012 + .012 * sin(j * 1.7), sin(t) * e)); K.append(mix('1c3a1a', '3a5e26', q.random() * .6))
        i0 = len(b.p); b.add(P, [(0, 1, 0)] * len(P), [(0, 0)] * len(P), [(0, j + 2, j + 1) for j in range(m)], 'plain', 'ffffff'); wd = len(b.c[i0]); b.c[i0:] = [list(np.asarray(k)[:3]) + [1.] * (wd - 3) for k in K]
        if i % 4 == 1:
            o = c + V(r * .2, .03, 0)
            for ring, (N, L, up) in enumerate(((8, .13, .35), (7, .10, .9), (5, .07, 1.8))): [feather(b, o, norm(V(cos(t), up, sin(t))), V(0, 1, 0), L, .05, 'f4e8ee' if seed % 2 else 'f6f2e6', 'e8a8c4' if seed % 2 else 'fffdf4', .3, False) for t in (j * 6.283 / N + ring * .4 for j in range(N if not LO else 5))]
            orb(b, o + V(0, .03, 0), .025, 'f0c030', 5, 'plain')
    flipcheck(b, 0, 0); done(b, name)
def driftwood():
    q = random.Random(9); b = B(); P = [V(-1.3, .10, .1), V(-.7, .16, 0), V(0, .13, .08), V(.7, .2, 0), V(1.25, .42, -.12)]; R = [.05, .10, .13, .11, .05]
    for i in range(4): b.cyl(P[i], P[i + 1], R[i], R[i + 1], 6 if LO else 10, 'bark', 'eee4d6', False, 2)
    for o, e, r in ((P[2], V(.25, .62, .4), .05), (P[1], V(-.95, .48, -.45), .045), (P[3], V(.95, .75, .3), .05), (P[3], V(1.1, .1, -.6), .04)): m = (o + e) / 2 + V(q.uniform(-.06, .06), .05, 0); b.cyl(o, m, r, r * .7, 6, 'bark', 'e4dacc', False); b.cyl(m, e, r * .7, .01, 5, 'bark', 'eee6da', False)
    done(b, 'driftwood')
def stump():
    """Пень: корни, кора, кольца на срезе, щепа по краю и грибы сбоку"""
    q = random.Random(2); b = B(); n = 9 if LO else 18; b.cyl((0, -.1, 0), (.01, .40, .01), .30, .235, n, 'bark', 'a88a70', False, 3)
    for i in range(6): a = i * 1.047 + q.uniform(-.2, .2); r = q.uniform(.5, .74); m = V(cos(a + .1) * .37, .05, sin(a + .1) * .37); b.cyl((cos(a) * .2, .14, sin(a) * .2), m, .085, .062, 7, 'bark', '9a7e66', False); b.cyl(m, (cos(a + .22) * r, -.08, sin(a + .22) * r), .062, .018, 6, 'bark', '9a7e66', False)
    R = (.235, .20, .195, .150, .145, .098, .092, .045) if not LO else (.235, .12)
    for i, r in enumerate(R): r2 = R[i + 1] if i + 1 < len(R) else 0; P = [V(.01 + cos(t) * w * (1 + .03 * sin(3 * t + i)), .402, .01 + sin(t) * w * (1 + .03 * sin(3 * t + i))) for w in (r, r2) for t in (j / n * 6.283 for j in range(n + 1))]; b.add(P, [(0, 1, 0)] * len(P), [(0, 0)] * len(P), [(j + n + 1, j + n + 2, j + 1, j) for j in range(n)], 'plain', ('d8b488', 'a87c50')[i % 2])
    if not LO:
        for i in range(7): a = q.uniform(0, 1.6); b.cyl((cos(a) * .215, .38, sin(a) * .215), (cos(a) * .22, .40 + q.uniform(.04, .13), sin(a) * .22), .022, .004, 4, 'plain', 'c8a070', caps=False)
        for a, y, r in ((2.5, .22, .10), (2.85, .13, .075), (2.2, .10, .06), (4.3, .26, .07)): o = V(cos(a) * .27, y, sin(a) * .27); orb(b, o, r, 'c87a3a', 9, 'plain', (1.1, .28, 1.1)); orb(b, o - V(0, r * .16, 0), r * .92, 'f0dcb8', 9, 'plain', (1.1, .2, 1.1))
        for i in range(9): a = i * .7; orb(b, (cos(a) * .25, q.uniform(.02, .3), sin(a) * .25), q.uniform(.05, .09), mix('4a6228', '6a8038', q.random()), 7, 'plain', (1, .8, 1))
    done(b, 'stump')
if __name__ == '__main__':
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
    for LO in ('', '_lo'): rocks(); pebbles('pebble1', 1, 60); pebbles('pebble2', 2, 42); lily('lily1', 3, 9); lily('lily2', 4, 6); driftwood(); stump()
    print({a: sum(len(f) - 2 for f in b.f) for a, b in kit.OUT}); bake_and_save(sys.argv[sys.argv.index('--') + 1], True, own=True)
