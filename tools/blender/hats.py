# Головные уборы по мерке головы (z_*) и мебель для сцен. Начало координат — M.wear.head из anim.js: лоб y=0, центр головы z=-0,02, полуширина 0,083, полудлина 0,105, макушка 0,085 (с волосами 0,095)
# blender -b --factory-startup -P tools/blender/hats.py -- C:/zombi-game/game/3d/kit38 [fast]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, random
import coach, kit
from coach import *
from kit import B, C
coach.HD = 1; coach.FINE = .5; T2 = 2 * pi
def ell(t, a=.094, c=.117, z=-.02): return a * np.cos(t), z + c * np.sin(t)
def crown(b, y0, h, a, c, col, layer='fabric', p=2.3, seams=(), n=56, m=16, z=-.02, lean=0, bump=None, lining='2a2622'):
    """Тулья: овал, сходящийся к макушке. p — полнота"""
    def f(t, v, o=0.): k = (1 - np.clip(v, 0, 1) ** p) ** (1 / p); e = (bump(t, v) if bump else 0) - o; return (a + e) * k * np.cos(t), y0 + h * v + e * v, z + (c + e) * k * np.sin(t) - lean * v
    [pipe(b, [f(np.float64(t), np.float64(v), -.0006) for v in np.linspace(0, .97, 18)], .0012, 6, 'plain', tuple(np.array(C(col)) * .45)) for s_ in seams for t in (s_, s_ + pi)]; seams = ()
    sd = tuple((lambda P, s=s: np.where(P[..., 1] > y0 - 1, np.abs((P[..., 0]) * math.sin(s) - (P[..., 2] - z + lean * (P[..., 1] - y0) / h) * math.cos(s) * a / c), 9)) for s in seams)
    out = lambda P: P - A(0, y0, z); vs = np.concatenate([np.linspace(0, .8, m), np.linspace(.84, 1, 9)]); surf(b, f, np.linspace(0, T2, n), vs, layer, col, out, (), sd, hem=0, deep=.0016); surf(b, lambda t, v: f(t, v, .004), np.linspace(0, T2, 28), np.linspace(0, .97, 8), 'plain', lining, lambda P: A(0, y0 + .03, z) - P, hem=0); pipe(b, [(*np.array(f(np.float64(t), np.float64(0.)))[:1], y0, float(f(np.float64(t), np.float64(0.))[2])) for t in np.linspace(0, T2, 40, endpoint=False)], .0028, 8, layer, col, cl=True)
    return f
def visor(b, y, w0, col, L_=.075, drop=.018, layer='fabric', a=.094, c=.117, z=-.02, st=1):
    """Козырёк: полумесяц от висков, края опущены"""
    def f(u, v, o=0.): t = pi / 2 + u * w0; x, zz = ell(t, a - .002, c - .002, z); k = v * L_ * np.sqrt(np.maximum(0, 1 - np.abs(u) ** 2.6)); return x * (1 + .1 * v), y - o - drop * v ** 1.3 - .022 * np.abs(u) ** 2 * (.35 + .65 * v), zz + k
    U, V = np.linspace(-1, 1, 45), np.linspace(0, 1, 13); surf(b, f, U, V, layer, col, (0, 1, .2), hem=0); surf(b, lambda u, v: f(u, v, .004), U, V, layer, tuple(np.array(C(col)) * .6), (0, -1, 0), hem=0); pipe(b, [f(np.float64(u), np.float64(1.), .002) for u in U], .0026, 8, layer, col)
    if st: [pipe(b, [tuple(np.array(f(np.float64(u), np.float64(v))) + (0, .0008, 0)) for u in np.linspace(-.86, .86, 30)], .0005, 4, 'plain', tuple(np.minimum(np.array(C(col)) * 1.5 + .03, 1))) for v in (.25, .4, .55, .7, .85)]
def cap():
    b = B(); col = '35506e'; f = crown(b, .004, .1, .0945, .1175, col, 'plain', p=2.5, seams=[i * pi / 3 for i in range(3)], lean=.006); visor(b, .008, 1.12, '2a3f58', layer='plain'); soft(b, (0, .1045, -.026), (.007, .004, .007), .8, 'fabric', col, 12)
    [disc(b, *f(np.float64(t), np.float64(.62)), [(.0036, 0), (.0034, .0012), (.0018, .001), (0, .0002)], 'plain', '1c2836', 12, 90 - math.degrees(t), 50) for t in np.arange(6) * pi / 3 + pi / 6]; pipe(b, [(*ell(t, .0965, .1195)[:1], .012, ell(t, .0965, .1195)[1]) for t in np.linspace(-pi / 2 - .42, -pi / 2 + .42, 14)], .0035, 8, 'fabric', '22364c'); box(b, (-.008, .006, -.1415), (.008, .018, -.138), 'rust', 'a8a490', .001)
    p = np.array(f(np.float64(pi / 2), np.float64(.34))); surf(b, lambda u, v: tuple(np.array(x) for x in ((.024 * u), p[1] - .014 + .028 * v, p[2] + .002 - .004 * u * u - .011 * v)), np.linspace(-1, 1, 11), np.linspace(0, 1, 7), 'fabric', 'c8a040', (0, .2, 1), hem=.002); b.meta = dict(noground=1); b.done('z_cap')
def beanie():
    b = B(); col = '6a5a44'; r = lambda t, v: .0016 * np.cos(t * 44) * (1 - v ** 6) + .0012 * np.sin(v * 60); crown(b, -.002, .118, .095, .118, col, p=2.1, bump=r, n=177, m=34, lean=.012); rr = lambda t: .0026 * np.abs(np.cos(t * 26))
    surf(b, lambda t, v: ((.0995 + .006 * np.sin(v * pi) + rr(t)) * np.cos(t), -.008 + .042 * v, -.02 + (.1225 + .006 * np.sin(v * pi) + rr(t)) * np.sin(t)), np.linspace(0, T2, 157), np.linspace(0, 1, 9), 'fabric', '584a38', lambda P: (P - A(0, .01, -.02)) * A(1, 0, 1), hem=.004, both=True); soft(b, (0, .122, -.034), (.024, .022, .024), 1, 'fabric', '8a7858', 16, shape=lambda P: P * (1 + .09 * np.sin(P[:, :1] * 700) * np.cos(P[:, 1:2] * 600 + P[:, 2:] * 500))); b.meta = dict(noground=1); b.done('z_beanie')
def hard():
    b = B(); Y = 'd8a024'; f = crown(b, .012, .1, .106, .131, Y, SATIN, p=2.35, m=20, bump=lambda t, v: .004 * np.exp(-(np.cos(t) / .16) ** 2) * (v > -1), lining='d8d4c8'); visor(b, .016, 1.25, Y, .042, .006, SATIN, .107, .132, st=0); [pipe(b, [np.array(f(np.float64(pi / 2), np.float64(v))) + (x, .001, 0) for v in np.linspace(.25, .999, 12)] + [np.array(f(np.float64(-pi / 2), np.float64(v))) + (x, .001, 0) for v in np.linspace(.999, .3, 12)], .003, 8, SATIN, Y) for x in (-.022, 0, .022)]
    pipe(b, [(*ell(t, .109, .134)[:1], .014, ell(t, .109, .134)[1]) for t in np.linspace(0, T2, 48, endpoint=False)], .0042, 8, SATIN, Y, cl=True); [box(b, (s * .108 - .003, .024, -.035), (s * .108 + .003, .05, -.005), 'plain', '2a2c2e', .001) for s in (-1, 1)]; [pipe(b, [(s * .1, .014, .01), (s * .094, -.05, .02), (s * .05, -.125, .045), (0, -.137, .05)], .0022, 6, 'fabric', '2a2c2e', sm=2) for s in (-1, 1)]; b.meta = dict(noground=1); b.done('z_hard')
def straw():
    b = B(); S = 'd0b070'; crown(b, .01, .092, .097, .12, S, p=4.2, n=100, m=26, bump=lambda t, v: .0012 * np.sin(v * 95) + .0008 * np.sin(t * 60 + v * 30), lining='a88c50'); w = lambda t, v: ((.097 + .1 * v) * np.cos(t), .012 - .012 * v + .016 * v * v * np.cos(2 * t) + .0012 * np.sin(v * 80), -.02 + (.12 + .1 * v) * np.sin(t))
    surf(b, w, np.linspace(0, T2, 90), np.linspace(0, 1, 30), 'fabric', S, (0, 1, 0), hem=0, both=True); pipe(b, [w(np.float64(t), np.float64(1.)) for t in np.linspace(0, T2, 80, endpoint=False)], .003, 8, 'fabric', 'b89858', cl=True); surf(b, lambda t, v: (.0995 * np.cos(t), .014 + .024 * v, -.02 + .1225 * np.sin(t)), np.linspace(0, T2, 60), (0, .5, 1), 'fabric', '8a3428', lambda P: (P - A(0, .02, -.02)) * A(1, 0, 1), hem=.002, both=True)
    R_ = random.Random(3); [pipe(b, [w(np.float64(t), np.float64(1.)), np.array(w(np.float64(t), np.float64(1.))) + (cos(t) * .02 + R_.uniform(-.01, .01), R_.uniform(-.006, .008), sin(t) * .02)], .0007, 4, 'plain', S) for t in [R_.uniform(0, T2) for _ in range(26)]]; b.meta = dict(noground=1); b.done('z_straw')
def medic():
    b = B(); W_ = 'eceae2'; crown(b, .016, .072, .095, .118, W_, 'plain', p=3.6, lining='c8c4b8'); surf(b, lambda t, v: ((.0975 + .004 * v) * np.cos(t), .008 + (.03 + .022 * np.maximum(0, np.sin(t)) ** 2) * v, -.02 + (.1205 + .004 * v) * np.sin(t)), np.linspace(0, T2, 60), np.linspace(0, 1, 6), 'plain', W_, lambda P: (P - A(0, .02, -.02)) * A(1, 0, 1), hem=.003, both=True); z = -.02 + .126; box(b, (-.005, .026, z - .002), (.005, .054, z + .002), 'plain', 'b8261c', .0006); box(b, (-.014, .035, z - .002), (.014, .045, z + .002), 'plain', 'b8261c', .0006); b.meta = dict(noground=1); b.done('z_medic')
def beret():
    b = B(); K = '3a4a34'; f = lambda t, v: ((.094 + .034 * np.sin(np.clip(v * 1.15, 0, 1) * pi) ** .8 * (1 + .35 * np.cos(t))) * (1 - v ** 5) * np.cos(t) + .016 * v, .03 + .056 * v ** .7 - .022 * np.maximum(0, np.cos(t)) * np.sin(v * pi), -.026 + (.117 + .024 * np.sin(np.clip(v * 1.15, 0, 1) * pi) ** .8) * (1 - v ** 5) * np.sin(t)); surf(b, f, np.linspace(0, T2, 64), np.linspace(0, 1, 24), 'plain', K, lambda P: P - A(0, .04, -.02), hem=0); surf(b, lambda t, v: (.0955 * np.cos(t), .008 + .024 * v, -.02 + .1185 * np.sin(t)), np.linspace(0, T2, 60), (0, .5, 1), 'plain', '1c1d1b', lambda P: (P - A(0, .02, -.02)) * A(1, 0, 1), hem=.003, both=True); pipe(b, [(.016, .086, -.026), (.018, .098, -.024)], .0025, 6, 'plain', K); disc(b, -.045, .046, .088, [(.013, 0), (.012, .003), (.006, .004), (0, .004)], CHROME, 'c8a040', 18, -20); b.meta = dict(noground=1); b.done('z_beret')
def helm():
    b = B(); K = '4a5440'; f = lambda t, v: ((.112 + .014 * (1 - v) ** 3) * (1 - np.clip(v, 0, 1) ** 2.4) ** (1 / 2.4) * np.cos(t), -.028 + .026 * np.maximum(0, np.sin(t)) * (1 - v) + .142 * v, -.02 + (.136 + .014 * (1 - v) ** 3) * (1 - np.clip(v, 0, 1) ** 2.4) ** (1 / 2.4) * np.sin(t)); surf(b, f, np.linspace(0, T2, 64), np.concatenate([np.linspace(0, .84, 20), np.linspace(.87, 1, 9)]), SATIN, K, lambda P: P - A(0, .02, -.02), hem=0); surf(b, lambda t, v: tuple(np.array(x) * (.965 if i != 1 else 1) for i, x in enumerate(f(t, v * .97))), np.linspace(0, T2, 30), np.linspace(0, 1, 9), 'plain', '26261f', lambda P: A(0, .02, -.02) - P, hem=0); pipe(b, [f(np.float64(t), np.float64(0.)) for t in np.linspace(0, T2, 60, endpoint=False)], .0036, 8, SATIN, K, cl=True)
    pipe(b, [np.array(f(np.float64(t), np.float64(.2))) * A(1.012, 1, 1.012) for t in np.linspace(0, T2, 50, endpoint=False)], .004, 8, 'fabric', '2c3026', cl=True); [box(b, (x - .016, .006, .114), (x + .016, .034, .121), 'fabric', '5a5a3a', .003) for x in (-.05,)]; [pipe(b, [(s * .112, -.02, -.01), (s * .1, -.075, .012), (s * .05, -.13, .045), (0, -.14, .05)], .003, 7, 'fabric', '2a2820', sm=2) for s in (-1, 1)]; [bolt(b, *f(np.float64(t), np.float64(.12)), .004, 90 - math.degrees(t), 90) for t in (0, pi, 1.0, 2.14)]; b.meta = dict(noground=1); b.done('z_helm')
def stool():
    """Кухонный табурет: сиденье со скруглением, точёные ножки, проножки, вязаный кружок"""
    b = B(); H = .405; R_ = random.Random(2); W1, W2 = 'a07a4e', '8a6540'; [b.box((-.18 + i * .121, H - .035, -.18), (-.18 + i * .121 + .117, H, .18), 'planks', ('a07a4e', '96704a', 'a8825a')[i], .012, .4, bottom=True) for i in range(3)]; [box(b, (-.15, H - .1, s * .15 - .011), (.15, H - .035, s * .15 + .011), 'planks', W2, .006) for s in (-1, 1)]; [box(b, (s * .15 - .011, H - .1, -.15), (s * .15 + .011, H - .035, .15), 'planks', W2, .006) for s in (-1, 1)]
    for sx_ in (-1, 1):
        for sz in (-1, 1): b.cyl((sx_ * .175, 0, sz * .175), (sx_ * .148, H - .03, sz * .148), .017, .022, 18, 'planks', W1); [smooth_at_ring(b, sx_ * (.175 - .027 * t), H * t, sz * (.175 - .027 * t)) for t in (.3, .34, .72)]
    [pipe(b, [(-.165, y, s * .165), (.165, y, s * .165)], .012, 14, 'planks', W2) for s, y in ((-1, .16), (1, .2))]; [pipe(b, [(s * .165, y, -.165), (s * .165, y, .165)], .012, 14, 'planks', W2) for s, y in ((-1, .24), (1, .24))]
    [pipe(b, [(cos(a) * r, H + .006 + .0025 * (k % 2), sin(a) * r) for a in np.linspace(0, T2, 48, endpoint=False)], .0085, 8, 'fabric', c, cl=True) for k, (r, c) in enumerate(zip(np.arange(.008, .16, .0155), ('a83a2c', 'd8b04a', '4a6a8a', 'c8bca0', 'a83a2c', '5a7a4a', 'd8b04a', 'c8bca0', '7a3a5a', 'a83a2c')))]; b.meta = dict(box=[.4, .4]); b.done('f_stool')
def smooth_at_ring(b, x, y, z):
    with b.at(x, y, z): coach.smooth_y(b, [(.018, -.008), (.025, 0), (.018, .008)], 'planks', '8a6540', 18)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear()
    for f in (cap, beanie, hard, straw, medic, beret, helm, stool): f(); print('OK', f.__name__, len(kit.OUT[-1][1].p), np.isfinite(kit.OUT[-1][1].p).all())
    bake_and_save(a[0], 'fast' in a, own=True)
