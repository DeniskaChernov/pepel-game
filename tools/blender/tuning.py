# Тюнинг: детали машин в высоком качестве, набор kit35. Каждая лежит в своей системе крепления (место считает car.js по mt машины):
#   крыша  — начало в середине крыши, полуширина 0,6, длина 1,5; нос — у переднего бампера, полуширина 0,83; капот — на его поверхности;
#   борт   — длина 2,6 между арками, высота 0,65 от порога до пояса, наружу +x; окно — длина 2, высота 0,5; корма — у заднего бампера, назад −z; колесо — радиус 0,31
# blender -b --factory-startup -P tools/blender/tuning.py -- C:/zombi-game/game/3d/kit35 [fast]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coach, kit, numpy as np, math, bpy
from coach import *
from motor import smooth_dir
coach.HD = 1; coach.FINE = .8
BLK, GRY, YEL, REDP, OLV = '232528', '6e7276', 'd8a826', 'a82c20', '5c6a48'
LV = 1
def fin(b, n, **k):
    if LV > 1: LVL[n](b, LV); n += str(LV)
    np.isfinite(b.p).all() and np.isfinite(b.n).all() or print('NAN', n); b.meta = dict(noground=1, **k); b.done('u_' + n)
def weld(b, p, r=.012): soft(b, p, (r, r, r), 1, 'rust', '8a7a6a', 5)
def spring(b, x, y0, y1, z, r=.045, w=.009, n=7, col=REDP): pipe(b, [(x + cos(a) * r, y0 + (y1 - y0) * t, z + sin(a) * r) for t in np.linspace(0, 1, n * 14) for a in (t * n * 2 * pi,)], w, 8, SATIN, col)
def chain(b, P, r=.018, w=.006, col='9a9ea2'):
    P = [A(*p) for p in P]; L_ = sum(np.linalg.norm(c - a) for a, c in zip(P[:-1], P[1:])); n = int(L_ / (r * 1.7)); cum = np.cumsum([0] + [np.linalg.norm(c - a) for a, c in zip(P[:-1], P[1:])])
    for i in range(n):
        s = (i + .5) / n * L_; k = min(len(P) - 2, int(np.searchsorted(cum, s) - 1)); t = (s - cum[k]) / max(cum[k + 1] - cum[k], 1e-6); p = P[k] * (1 - t) + P[k + 1] * t; d = P[k + 1] - P[k]; d /= np.linalg.norm(d); h = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); v = np.cross(d, h); h, v = (h, v) if i % 2 else (v, h)
        pipe(b, [p + d * cos(a) * r + h * sin(a) * r * .6 for a in np.linspace(0, 2 * pi, 10, endpoint=False)], w, 6, 'rust', col, cl=True)

# ---------- нос ----------
def ram():
    b = B(); V = lambda u, v: (u * .92, -.2 + .52 * v, .1 + .3 * (1 - np.abs(u)) + .1 * np.sin(v * pi) * -1 + .06 * v)      # клин-отвал
    surf(b, V, np.concatenate([np.linspace(-1, 0, 26), np.linspace(0, 1, 26)[1:]]), np.linspace(0, 1, 16), SATIN, '4a4e50', (0, .1, 1), hem=.02); surf(b, lambda u, v: tuple(k - (0, 0, .025)[i] for i, k in enumerate(V(u, v))), np.linspace(-1, 1, 25), np.linspace(0, 1, 9), 'rust', '4a4642', (0, 0, -1), hem=0)
    for s in (-1, 1):
        for k in range(5): u = s * (.12 + k * .19); x, y, z = V(np.float64(u), np.float64(.02)); smooth_z(b, (x, y + .03, z - .02), [(.034, 0), (.03, .05), (.016, .13), (.001, .19)], SATIN, 'a8acb0')
        for k in range(8): u = s * (.06 + k * .115); x, y, z = V(np.float64(u), np.float64(.88)); bolt(b, x, y, z + .004, .014, rx=80)
        [pipe(b, [(s * .5, yy, -.14), (s * .5, yy + dy, .22)], .032, 16, 'rust', '3a3c3e') for yy, dy in ((-.05, .0), (.0, .16))]; box(b, (s * .5 - .06, -.12, -.2), (s * .5 + .06, .1, -.13), 'rust', '3a3c3e', .01)
        surf(b, lambda u, v: (s * (.12 + .74 * u), .02 + .05 * v + .1 * u * 0, .12 + .3 * (1 - (.13 + .8 * u)) - .1 * np.sin((.02 + .22 + .05 * v) / .52 * pi) + .008), np.linspace(0, 1, 24), (0, 1), 'plain', YEL, (0, 0, 1), hem=.004)
    pipe(b, [V(np.float64(u), np.float64(1.)) for u in np.linspace(-1, 1, 41)], .022, 14, SATIN, '5a5e60'); fin(b, 'ram')
def smooth_z(b, p, prof, layer, col, n=20):
    with b.at(p[0], p[1], p[2], 0, 1, 90): coach.smooth_y(b, prof, layer, col, n)
def tubes(b, L_, r, col=BLK, sm=2): [pipe(b, P, r, 18, SATIN, col, sm=sm) for P in L_]
def bull():
    b = B(); tubes(b, [[(-.62, -.14, .06), (-.66, .06, .15), (-.6, .4, .17), (.6, .4, .17), (.66, .06, .15), (.62, -.14, .06)]], .031); tubes(b, [[(-.64, .12, .155), (.64, .12, .155)], [(-.62, .26, .165), (.62, .26, .165)], [(-.28, -.1, .1), (-.28, .4, .17)], [(.28, -.1, .1), (.28, .4, .17)]], .022, sm=0); tubes(b, [[(s * .64, .3, .16), (s * .84, .28, .06), (s * .86, .06, .02), (s * .65, .02, .13)] for s in (-1, 1)], .024)
    [weld(b, (x, y, .16)) for x in (-.28, .28) for y in (.12, .26, .39)]; [box(b, (s * .28 - .05, -.16, -.1), (s * .28 + .05, -.02, .1), SATIN, BLK, .012) for s in (-1, 1)]; surf(b, lambda u, v: (u * .6, -.16 + .16 * v, .1 + .05 * v), np.linspace(-1, 1, 22), np.linspace(0, 1, 5), SATIN, '8a8e92', (0, 0, 1), (lambda P: np.min([np.hypot(P[..., 0] - x, P[..., 1] + .08) for x in np.arange(-.45, .5, .15)], 0) - .032,), hem=.008)
    [rlamp(b, s * .44, .19, .21, .072, 0, BLK) for s in (-1, 1)]; fin(b, 'bull')
def winch():
    b = B(); box(b, (-.42, -.13, -.02), (.42, -.09, .2), SATIN, BLK, .012); [soft(b, (s * .28, .0, .1), (.1, .09, .085), .35, SATIN, '3a3e42' if s < 0 else REDP, 28) for s in (-1, 1)]; pipe(b, [(-.18, .0, .1), (.18, .0, .1)], .05, 26, 'rust', '7a7e82'); [pipe(b, [(-.17 + i * .0125, .0, .1), (-.165 + i * .0125, .0, .1)], .066 + .004 * (i % 2), 26, 'rust', 'a8acb0') for i in range(28)]
    box(b, (-.16, -.08, .2), (.16, .05, .225), SATIN, '9a9ea2', .02); [pipe(b, [(-.12, y, .235), (.12, y, .235)], .016, 14, CHROME, CHR) for y in (-.05, .02)]; pipe(b, [(.04, .05, .14), (.02, -.01, .23), (.02, -.015, .3)], .008, 8, 'rust', 'a8acb0'); pipe(b, [(.02, -.02, .3), (.02, -.07, .31), (.06, -.12, .31), (.02, -.16, .31), (-.03, -.13, .31)], [.018, .018, .016, .013, .006], 14, 'rust', REDP, sm=0); [pipe(b, [(-.38, .05 - i * .03, .08), (-.36, .1 - i * .02, .0), (-.3, .12, -.12)], .009, 8, 'plain', c, sm=2) for i, c in enumerate(('a81e1a', '18191a'))]; [bolt(b, x, -.09, z, .013) for x in (-.38, .38) for z in (.02, .16)]; fin(b, 'winch')
def flame():
    b = B()
    for s in (-1, 1): smooth_z(b, (s * .36, .02, .02), [(.045, 0), (.05, .02), (.05, .26), (.06, .27), (.066, .3), (.06, .4), (.05, .41), (.034, .4), (.03, .3), (.001, .29)], SATIN, '4a4c50', 28); [smooth_z(b, (s * .36, .02, .06 + k * .045), [(.05, 0), (.06, .004), (.06, .012), (.05, .016)], 'rust', '7a7e82', 28) for k in range(4)]; pipe(b, [(s * .36, .085, .3), (s * .36, .11, .42), (s * .36, .08, .46)], .008, 8, 'rust', 'c8a040', sm=1); soft(b, (s * .36, .07, .465), (.014, .02, .014), 1, LAMP, 'ff9a30', 12); pipe(b, [(s * .36, -.03, .1), (s * .3, -.1, .02), (s * .12, -.1, -.06)], .016, 12, 'plain', '7a2a20', sm=2)
    soft(b, (0, -.02, .03), (.13, .1, .07), .3, SATIN, REDP, 28); disc(b, 0, .02, .1, [(.034, 0), (.038, .008), (.03, .012), (0, .012)], CHROME, CHR, 26); box(b, (-.002, .02, .112), (.002, .044, .115), 'plain', 'a81e1a', .001); fin(b, 'flame')
# ---------- капот ----------
def scoop():
    b = B(); f = lambda u, v: (u * (.24 - .05 * v), .13 * (1 - np.abs(u) ** 5) * (1 - .82 * np.abs(v) ** 1.6) + .004, .26 - .56 * v); surf(b, f, np.linspace(-1, 1, 41), np.linspace(0, 1, 26), 'paint', 'ffffff', (0, 1, 0), hem=.014); surf(b, lambda u, v: (u * .215, .012 + .1 * v, .245 + 0 * u), np.linspace(-1, 1, 5), (0, 1), 'plain', '0c0d0e', (0, 0, 1), hem=0); pipe(b, [(u * .24, .13 * (1 - abs(u) ** 5) + .004, .262) for u in np.linspace(-1, 1, 41)], .009, 10, CHROME, CHR); [pipe(b, [(-.21, .025 + k * .02, .25), (.21, .025 + k * .02, .25)], .003, 6, SATIN, 'a8acb0') for k in range(5)]; [pipe(b, [(-.2 + k * .025, .01, .249), (-.2 + k * .025, .12, .249)], .0022, 5, SATIN, 'a8acb0') for k in range(17)]; [bolt(b, s * .225, .012, .2 - k * .13, .009) for s in (-1, 1) for k in range(4)]; fin(b, 'scoop')
def superc():
    b = B(); box(b, (-.15, -.12, -.26), (.15, .02, .24), SATIN, '5a5e62', .02); soft(b, (0, .1, 0), (.15, .085, .24), .3, CHROME, 'c8ccd0', 34); [box(b, (-.153, .04, -.21 + k * .042), (.153, .165, -.198 + k * .042), CHROME, 'b0b4b8', .004) for k in range(11)]; [disc(b, 0, y, .26, [(r, -.03), (r + .006, -.026), (r + .006, .026), (r, .03), (r * .5, .034), (0, .034)], 'rust', '8a8e92', 34) for y, r in ((.1, .075), (-.06, .06))]; pipe(b, [(.078, .1, .26), (0, .178, .26), (-.078, .1, .26), (-.063, -.06, .26), (0, -.123, .26), (.063, -.06, .26)], .013, 8, 'plain', '18191a', cl=True)
    box(b, (-.12, .18, -.18), (.12, .22, .16), SATIN, '3a3c3e', .012)
    for k in range(3):
        with b.at(0, .22, -.11 + k * .1): coach.smooth_y(b, [(.05, 0), (.036, .05), (.04, .11), (.062, .15), (.066, .152), (.058, .146), (.034, .1), (0, .06)], CHROME, 'd8dce0', 26)
        [pipe(b, [(s * .14, .06, -.16 + k * .13), (s * .22, .0, -.16 + k * .13), (s * .24, -.12, -.16 + k * .13)], .024, 16, CHROME, CHR, sm=2) for s in (-1, 1)]
    soft(b, (0, .4, 0), (.15, .035, .2), .4, 'paint', 'ffffff', 26); [bolt(b, s * .11, .435, z, .012) for s in (-1, 1) for z in (-.12, .12)]; fin(b, 'super')
def skull():
    b = B(); bone, bd = 'e0d6bc', 'b8a888'; soft(b, (0, .15, -.03), (.105, .1, .13), .95, 'plaster', bone, 34, shape=lambda P: P * np.stack([1 - .14 * (P[:, 2] > .06), np.ones(len(P)), np.ones(len(P))], -1)); soft(b, (0, .075, .075), (.065, .055, .06), .8, 'plaster', bone, 24); [soft(b, (s * .042, .135, .092), (.03, .028, .022), .9, 'plain', '14100c', 18) for s in (-1, 1)]; soft(b, (0, .095, .13), (.014, .022, .012), .8, 'plain', '14100c', 12); [soft(b, (s * .085, .11, .05), (.02, .016, .045), .9, 'plaster', bd, 14) for s in (-1, 1)]
    [soft(b, (-.045 + i * .013, .038, .123 - abs(i - 3.5) * .004), (.0055, .012, .007), .5, 'plaster', 'd0c49c', 8) for i in range(8)]; soft(b, (0, .012, .07), (.055, .018, .055), .7, 'plaster', bd, 20); [soft(b, (-.045 + i * .013, .03, .118 - abs(i - 3.5) * .004), (.0055, .01, .006), .5, 'plaster', 'c8bc94', 8) for i in range(8)]
    for s in (-1, 1): pipe(b, [(s * .07, .2, -.02), (s * .2, .25, -.02), (s * .34, .2, .06), (s * .4, .26, .16), (s * .38, .34, .2)], [.032, .03, .026, .024, .022, .02, .018, .016, .013, .01, .008, .006, .004, .003] if 0 else .024, 16, 'plaster', '7a6a4a', sm=2); smooth_z(b, (s * .38, .34, .195), [(.022, 0), (.014, .05), (.001, .1)], 'plaster', '5a4a34')
    chain(b, [(-.3, .0, -.08), (-.12, .02, .1), (0, .005, .15), (.12, .02, .1), (.3, 0, -.08)]); fin(b, 'skull')
def engine():
    b = B(); soft(b, (0, .43, 0), (.12, .07, .31), .22, CHROME, 'c8ccd0', 34); [box(b, (-.1 + i * .045, .495, -.27), (-.08 + i * .045, .508, .27), SATIN, REDP, .004) for i in range(5)]; pipe(b, [(-W_, .52, -.1) for W_ in (.55,)] + [(-.3, .56, -.08), (.3, .56, -.08), (.55, .52, -.1)], .016, 14, SATIN, '2a5a9a', sm=1); soft(b, (.3, .4, .02), (.09, .09, .2), .45, SATIN, 'c8ccd0', 28); [pipe(b, [(.1, .36, -.2 + i * .13), (.2, .44, -.2 + i * .13), (.28, .4, -.18 + i * .12)], .028, 16, SATIN, 'd0d4d8', sm=2) for i in range(4)]
    with b.at(-.28, .26, .16): coach.smooth_y(b, [(.03, -.05), (.09, -.04), (.1, 0), (.09, .04), (.04, .06), (.034, .1), (0, .1)], 'rust', '9a9488', 34); pipe(b, [(-.28, .34, .16), (-.24, .48, .24), (-.05, .5, .36), (.2, .42, .34)], .032, 18, CHROME, CHR, sm=2); fin(b, 'engine')
# ---------- борта: x наружу, z вдоль 2,6, y 0…0,65 ----------
def plate():
    b = B(); bolts = lambda x, y0, y1, z0, z1, n, m: [(bolt(b, x, y0 + (y1 - y0) * i / m, z, .013, 90, 90, 'a8a090')) for z in (z0, z1) for i in range(m + 1)] + [bolt(b, x, y, z0 + (z1 - z0) * i / n, .013, 90, 90, 'a8a090') for y in (y0, y1) for i in range(1, n)]
    for z0, z1, y0, y1, c, t in ((-1.25, -.46, .06, .62, '6a6e70', 0), (-.42, .4, .03, .6, '7a7266', 1), (.44, 1.24, .08, .63, '62686c', 0)):
        surf(b, lambda z, y: (.035 + .012 * np.sin((y - y0) / (y1 - y0) * pi) + .003 * np.sin(z * 31 + y * 17), y, z), sta(z0, z1, .04), sta(y0, y1, .04), SATIN, c, (1, 0, 0), (neg(rbox(z0, z1, y0, y1, .05)),), (lambda P: np.abs(P[..., 1] - (y0 + y1) / 2) + (0 if t else 9),), hem=.022); bolts(.045, y0 + .045, y1 - .045, z0 + .05, z1 - .05, 5, 3)
    [box(b, (.045, .1, z - .02), (.075, .58, z + .02), 'rust', '4a4642', .006) for z in (-.44, .42)]; box(b, (.05, .42, -.2), (.06, .5, .2), 'plain', 'c8a028', .002); [box(b, (.058, .42, -.18 + k * .1), (.0605, .5, -.13 + k * .1), 'plain', '1c1d1f', .001) for k in range(4)]; fin(b, 'plate')
def heavy():
    b = B()
    for z0, z1 in ((-1.3, -.02), (.02, 1.3)):
        f = lambda z, y: (.07 + .07 * np.clip((y - .02) / .3, 0, 1) - .1 * np.clip((y - .4) / .28, 0, 1), y, z); surf(b, f, sta(z0, z1, .05), np.concatenate([sta(.0, .32, .04), sta(.33, .4, .035), sta(.41, .68, .04)]), SATIN, '505a4a', (1, .1, 0), hem=.03); [box(b, (.13, .1, z - .012), (.155, .4, z + .012), 'rust', '3e4638', .004) for z in np.linspace(z0 + .12, z1 - .12, 5)]
        [bolt(b, .142, .36, z, .015, 90, 90) for z in np.linspace(z0 + .08, z1 - .08, 9)]; [bolt(b, .08, .05, z, .015, 90, 90) for z in np.linspace(z0 + .08, z1 - .08, 9)]
    soft(b, (.16, .24, -.6), (.04, .1, .2), .35, 'fabric', '6a5e44', 24); [box(b, (.15, .16, -.6 + s * .1 - .012), (.205, .34, -.6 + s * .1 + .012), 'fabric', '2a261e', .004) for s in (-1, 1)]
    for k in range(3): pipe(b, [(.15, .12 + k * .09, .4), (.19, .12 + k * .09, .42), (.19, .12 + k * .09, .9), (.15, .12 + k * .09, .92)], .012, 10, 'rust', '3a3c3e', sm=1)
    fin(b, 'heavy')
def step():
    b = B(); pipe(b, [(.02, -.02, -1.1), (.16, -.05, -1.02), (.16, -.05, 1.02), (.02, -.02, 1.1)], .034, 20, SATIN, BLK, sm=2); surf(b, lambda z, x: (x, -.012 + 0 * z, z), sta(-1., 1., .02), sta(.03, .18, .02), SATIN, '7a7e82', (0, 1, 0), (lambda P: np.maximum(np.abs(((P[..., 2] * 25) % 1) - .5) - .24, np.abs(((P[..., 0] * 20) % 1) - .5) - .3),), hem=.01); [pipe(b, [(-.05, .06, z), (.1, -.05, z)], .02, 14, SATIN, BLK) for z in (-.8, 0, .8)]; [pipe(b, [(.03, .5, z - .14), (.08, .5, z - .12), (.08, .5, z + .12), (.03, .5, z + .14)], .013, 12, CHROME, CHR, sm=2) for z in (-.55, .55)]; fin(b, 'step')
def saw():
    b = B()
    for z0 in (-.72, .0, .72):
        n = 24; r = .23; box(b, (0, .1, z0 - .09), (.05, .3, z0 + .09), SATIN, BLK, .015); pipe(b, [(.04, .2, z0), (.2, .2, z0)], .03, 18, 'rust', '8a8e92')
        for s in (-1, 1):
            Q = [(r * (.86 if k % 3 == 0 else 1.0 if k % 3 == 1 else .93), k * 2 * pi / (n * 3)) for k in range(n * 3)]; V = [(.15 + s * .004, .2 + sin(a) * rr, z0 + cos(a) * rr) for rr, a in Q]; b.add(V, [(s, 0, 0)] * len(V), [(v[2], v[1]) for v in V], [tuple(range(len(V)))[::(-1 if s > 0 else 1)]], CHROME, 'c8ccd0')
            for k in range(6): a = k * pi / 3; [disc(b, 0, 0, 0, [(0, 0)]) if 0 else None]
        with b.at(.155, .2, z0, 90): disc(b, 0, 0, 0, [(.06, 0), (.062, .01), (.03, .02), (.026, .035), (0, .036)], 'rust', '3a3c3e', 28)
        b.lathe([(0, 0)]) if 0 else None; pipe(b, [(.05, .31, z0 - .16), (.17, .43, z0 - .13), (.17, .455, z0 + .0), (.17, .43, z0 + .13), (.05, .31, z0 + .16)], .014, 12, SATIN, YEL, sm=1)
    box(b, (0, .16, -.8), (.035, .24, .8), 'rust', '4a4c50', .008); pipe(b, [(.03, .3, -.7), (.05, .33, -.35), (.03, .3, 0), (.05, .33, .35), (.03, .3, .7)], .011, 10, 'plain', '18191a', sm=2); fin(b, 'saw')
def exh():
    b = B(); P = [(-.06, .02, .9), (.05, -.02, .78), (.09, -.03, .5), (.09, -.03, -.5), (.12, -.02, -.8), (.16, .02, -.94)]; pipe(b, P, .036, 24, CHROME, CHR, sm=2); surf(b, lambda z, a: (.09 + np.cos(a) * .058, -.03 + np.sin(a) * .058, z), sta(-.36, .36, .02), np.linspace(0, 2 * pi, 37), SATIN, 'b8bcc0', lambda P_: P_ - np.stack([np.full(P_.shape[:-1], .09), np.full(P_.shape[:-1], -.03), P_[..., 2]], -1), (lambda P_: np.maximum(np.abs(((P_[..., 2] * 22) % 1) - .5) * 2 - .55, np.abs(((np.arctan2(P_[..., 1] + .03, P_[..., 0] - .09) * 2.6) % 1) - .5) * 2 - .5),), hem=.006); [box(b, (.02, -.07, z - .02), (.1, .03, z + .02), 'rust', '4a4c50', .006) for z in (-.42, .42)]; pipe(b, [(.16, .02, -.93), (.19, .045, -1.02)], .046, 24, CHROME, CHR); fin(b, 'exh')
def tank():
    b = B(); soft(b, (.13, .0, 0), (.13, .13, .46), .5, SATIN, 'c8ccd0', 36); [surf(b, lambda a, z, z0=z0: (.13 + np.cos(a) * .136, np.sin(a) * .136, z0 + z), np.linspace(0, 2 * pi, 41), (-.02, .02), 'rust', '3a3c3e', lambda P: P - np.stack([np.full(P.shape[:-1], .13), 0 * P[..., 1], P[..., 2]], -1), hem=.006) for z0 in (-.26, .26)]; disc(b, .13, .13, .1, [(.035, 0), (.038, .02), (.03, .03), (0, .03)], 'rust', '2a2c2e', 28, 0, 0); pipe(b, [(.05, -.08, -.3), (-.05, -.1, -.4), (-.1, -.08, -.6)], .012, 10, 'plain', '18191a', sm=2); [box(b, (-.04, .06, z - .03), (.08, .13, z + .03), 'rust', '4a4c50', .008) for z in (-.26, .26)]; fin(b, 'tank')
def snork():
    b = B(); pipe(b, [(-.02, -.1, .28), (.06, .0, .12), (.06, .2, -.02), (.03, .86, -.34)], .036, 24, 'plain', '1c1d1f', sm=3); soft(b, (.03, .93, -.33), (.05, .06, .075), .5, 'plain', '1c1d1f', 28); [box(b, (-.02, .885 + k * .018, -.262), (.08, .893 + k * .018, -.252), 'plain', '3a3c3e', .002) for k in range(6)]; [box(b, (.0, y, z - .02), (.09, y + .03, z + .06), SATIN, '8a8e92', .006) for y, z in ((.3, -.1), (.66, -.26))]; fin(b, 'snork')
# ---------- окна: длина 2, высота 0,5 ----------
def grid():
    b = B(); w, h = 1., .5; pipe(b, [(.03, 0, -w), (.03, h, -w), (.03, h, w), (.03, 0, w)], .014, 12, SATIN, BLK, cl=True); [pipe(b, [(.03, 0, z), (.03, h, z)], .006, 8, SATIN, '3a3c40') for z in np.linspace(-w, w, 29)[1:-1]]; [pipe(b, [(.036, y, -w), (.036, y, w)], .006, 8, SATIN, '3a3c40') for y in np.linspace(0, h, 8)[1:-1]]; [box(b, (-.02, y - .02, z - .03), (.03, y + .02, z + .03), SATIN, BLK, .006) for y in (0, h) for z in (-.8, 0, .8)]; fin(b, 'grid')
def cage():
    b = B(); w, h = 1.05, .56; pipe(b, [(.05, -.04, -w), (.1, h * .5, -w * 1.0), (.05, h, -w * .94), (.05, h, w * .94), (.1, h * .5, w), (.05, -.04, w)], .024, 18, SATIN, '7a2a20', sm=1, cl=False); [pipe(b, [(.05, -.04, z), (.11, h * .5, z), (.05, h, z)], .02, 16, SATIN, '7a2a20', sm=2) for z in np.linspace(-w * .75, w * .75, 6)]; pipe(b, [(.105, h * .5, -w), (.105, h * .5, w)], .02, 16, SATIN, '7a2a20'); pipe(b, [(.05, -.04, -w), (.05, -.04, w)], .022, 16, SATIN, '7a2a20'); [weld(b, (.11, h * .5, z), .024) for z in np.linspace(-w * .75, w * .75, 6)]; fin(b, 'cage')
def gridf():
    b = B(); w, h = .62, .5; f = lambda x, y: (x, y, .05 * (1 - (x / w) ** 2)); pipe(b, [f(x, y) for x, y in [(-w, 0)] + [(x, 0) for x in np.linspace(-w, w, 9)[1:-1]] + [(w, 0), (w * .9, h)] + [(x, h) for x in np.linspace(w * .9, -w * .9, 9)[1:-1]] + [(-w * .9, h)]], .014, 12, SATIN, BLK, cl=True); [pipe(b, [f(x, 0), f(x * .92, h)], .006, 8, SATIN, '3a3c40') for x in np.linspace(-w, w, 19)[1:-1]]; [pipe(b, [f(x * (1 - .1 * y / h), y) for x in np.linspace(-w, w, 13)], .006, 8, SATIN, '3a3c40') for y in np.linspace(0, h, 8)[1:-1]]; fin(b, 'gridf')
# ---------- крыша: полуширина 0,6, длина 1,5 ----------
def feet(b, h=.06): [box(b, (x - .03, 0, z - .05), (x + .03, h, z + .05), SATIN, BLK, .01) for x in (-.55, .55) for z in (-.55, .55)]
def rackr():
    b = B(); feet(b); w, L_ = .6, .78; [pipe(b, [(-w, y, -L_), (w, y, -L_), (w, y, L_), (-w, y, L_)], r, 16, SATIN, BLK, cl=True) for y, r in ((.07, .018), (.2, .016), (.135, .01))]; [pipe(b, [(-w, .07, z), (w, .07, z)], .011, 12, SATIN, BLK) for z in np.linspace(-L_, L_, 15)]; [pipe(b, [(x, .07, z), (x, .2, z)], .012, 12, SATIN, BLK) for x in (-w, w) for z in np.linspace(-L_, L_, 6)]; [pipe(b, [(x, .07, z), (x, .2, z)], .012, 12, SATIN, BLK) for z in (-L_, L_) for x in (-.3, 0, .3)]
    bag(b, -.28, .08, -.45, (.27, .13, .2), '6a5a3a'); bag(b, .26, .08, -.5, (.26, .15, .18), '5a6a48', 14); jerry(b, .42, .08, .02, 90); jerry(b, .24, .08, .02, 90, '4a5a3a'); crate_(b, -.3, .08, .12, .46, .26, .4); tire_(b, .22, .19, .5, .27, .17, 0, 0, 90); pipe(b, [(-.52, .22, -.62), (-.28, .37, -.45), (.0, .3, -.4), (.26, .4, -.5), (.52, .22, -.3)], .008, 8, 'fabric', 'd8c08a', sm=2); pipe(b, [(-.5, .1, .62), (.5, .1, .7)], .016, 12, 'planks', 'b08c60'); box(b, (.42, .09, .62), (.52, .11, .8), SATIN, '7a7e82', .006); fin(b, 'rack')
def ring_(b, r=.27):
    with b.at(0, 0, 0): coach.smooth_y(b, [(r + .04, 0), (r + .04, .03), (r + .01, .045), (r, .07), (r - .04, .075), (r - .05, .03)], SATIN, '3a3e42', 56); [bolt(b, cos(a) * (r + .025), .03, sin(a) * (r + .025), .012) for a in np.linspace(0, 2 * pi, 13)[:-1]]
def mg(b, y, z, L_=.7, r=.018, col='2e3034', x=0):
    soft(b, (x, y, z - .02), (.045, .055, .2), .25, SATIN, col, 26); smooth_z(b, (x, y + .01, z + .15), [(r * 1.9, 0), (r * 1.9, L_ * .55), (r * 1.4, L_ * .56), (r, L_ * .58), (r, L_ * .92), (r * 1.7, L_ * .93), (r * 1.7, L_ * 1.02), (r * .6, L_ * 1.02), (r * .5, L_ * .95)], 'rust', col, 26); [box(b, (x - r * 2, y + .008, z + .19 + k * L_ * .06), (x + r * 2, y + .014 + r, z + .19 + k * L_ * .06 + .018), 'plain', '101112', .002) for k in range(7)]; box(b, (x - .006, y + .06, z + .08), (x + .006, y + .085, z + .1), SATIN, col, .002); box(b, (x - .012, y + .055, z - .16), (x + .012, y + .09, z - .13), SATIN, col, .003)
def shield_(b, y, z, w=.34, h=.3, col=OLV): surf(b, lambda u, v: (u * w, y - h * .4 + h * v, z - .1 * np.abs(u) ** 2 - .05 * v), np.linspace(-1, 1, 31), np.linspace(0, 1, 16), SATIN, col, (0, .1, 1), (lambda P: np.maximum(np.abs(P[..., 0]) - .055, np.abs(P[..., 1] - y) - .07),), hem=.014, both=True); [bolt(b, s * w * .8, y - h * .4 + h * k, z - .07 - .05 * k, .012, 0, 90) for s in (-1, 1) for k in (.12, .88)]
def belt(b, P, col='c8a040'):
    P = [A(*p) for p in P]; n = 26
    for i in range(n): t = i / (n - 1) * (len(P) - 1); k = min(len(P) - 2, int(t)); p = P[k] + (P[k + 1] - P[k]) * (t - k); b.cyl(p - A(0, 0, .035), p + A(0, 0, .03), .0085, seg=10, layer=SATIN, col=col); b.cyl(p + A(0, 0, .03), p + A(0, 0, .055), .0085, .002, 10, 'rust', 'a8643a')
def gun():
    b = B(); ring_(b); [pipe(b, [(s * .14, .07, -.04), (s * .06, .28, .0)], .018, 14, SATIN, BLK) for s in (-1, 1)]; soft(b, (0, .29, 0), (.07, .035, .07), .5, SATIN, BLK, 20); mg(b, .37, .06, .78, .02); shield_(b, .38, .22); box(b, (.08, .24, -.06), (.24, .4, .1), SATIN, OLV, .012); belt(b, [(.14, .41, .02), (.1, .45, .02), (.045, .38, .02)]); pipe(b, [(-.03, .33, -.2), (-.05, .24, -.27)], .014, 12, 'plain', '1c1d1f'); pipe(b, [(.03, .33, -.2), (.05, .24, -.27)], .014, 12, 'plain', '1c1d1f'); fin(b, 'gun')
def auto_():
    b = B(); ring_(b, .22); smooth_y(b, [(.09, .06), (.08, .2), (.11, .24), (.11, .28), (0, .28)], SATIN, '4a4e52', 34); soft(b, (0, .38, 0), (.15, .1, .18), .3, SATIN, 'd0d4d0', 32); [mg(b, .37, .1, .4, .014, x=s * .07) for s in (-1, 1)]; box(b, (-.05, .47, -.04), (.05, .53, .1), 'plain', '1c1d1f', .012); disc(b, 0, .5, .1, [(.028, 0), (.03, .008), (.02, .014), (0, .016)], CHROME, 'a84040', 24); smooth_z(b, (.03, .52, .098), [(.006, 0), (0, .004)], RED, 'ff3020', 10); [box(b, (s * .16 - .03, .3, -.1), (s * .16 + .03, .44, .08), SATIN, OLV, .01) for s in (-1, 1)]; pipe(b, [(-.08, .47, -.12), (-.08, .72, -.12)], .003, 6, 'plain', '1c1d1f'); soft(b, (.1, .485, -.1), (.018, .018, .018), 1, LAMP, '7fe8a0', 12); fin(b, 'auto')
def mini():
    b = B(); ring_(b); soft(b, (0, .16, -.02), (.11, .1, .13), .4, SATIN, '4a4e52', 28); soft(b, (0, .34, -.04), (.085, .085, .18), .35, SATIN, '3a3e42', 32); disc(b, 0, .34, .15, [(.08, 0), (.085, .02), (.08, .04), (0, .04)], 'rust', '6a6e72', 36)
    for i in range(6): a = i * pi / 3; smooth_z(b, (cos(a) * .045, .34 + sin(a) * .045, .18), [(.013, 0), (.013, .72), (.005, .72)], 'rust', '4a4c50', 16)
    [disc(b, 0, .34, z, [(.066, 0), (.068, .008), (.066, .016), (.02, .018)], 'rust', '7a7e82', 36) for z in (.3, .52, .8, .88)]; box(b, (.16, .1, -.22), (.44, .44, .12), SATIN, OLV, .02); [box(b, (.165, .16 + k * .09, .118), (.435, .175 + k * .09, .125), SATIN, '4a563a', .002) for k in range(3)]; belt(b, [(.3, .45, -.02), (.22, .5, -.02), (.13, .46, -.02), (.07, .38, -.02)]); pipe(b, [(-.05, .27, -.2), (-.12, .16, -.26), (-.05, .08, -.1)], .02, 14, 'plain', '18191a', sm=2); shield_(b, .35, .2, .3, .32); fin(b, 'mini')
def rocket():
    b = B(); ring_(b, .24); soft(b, (0, .16, 0), (.08, .1, .08), .5, SATIN, '4a4e52', 24)
    with b.at(0, .36, -.05, 0, 1, -10):
        [box(b, (x0, -.17, z), (x1, .17, z + .03), SATIN, OLV, .01) for x0, x1 in ((-.3, .3),) for z in (-.38, .36)]; [(smooth_z(b, (-.2 + i * .133, -.1 + j * .1, -.42), [(.045, 0), (.047, .01), (.047, .84), (.05, .85), (.044, .86), (.04, .7), (0, .7)], SATIN, '6a7a56', 24), smooth_z(b, (-.2 + i * .133, -.1 + j * .1, .3), [(.034, 0), (.034, .06), (.02, .12), (.001, .15)], SATIN, ('a82c20', 'd8a826')[(i + j) % 2], 18)) for i in range(4) for j in range(3)]
    pipe(b, [(-.12, .2, -.1), (-.24, .28, -.3)], .012, 10, 'plain', '18191a'); fin(b, 'rocket')
def lights():
    b = B(); feet(b, .05); pipe(b, [(-.62, .03, .66), (-.58, .09, .68), (.58, .09, .68), (.62, .03, .66)], .02, 16, SATIN, BLK, sm=1); [(rlamp(b, x, .17, .7, .082, 0, BLK), smooth_z(b, (x, .17, .6), [(.03, 0), (.07, .02), (.095, .07), (.098, .1)], SATIN, BLK, 30), pipe(b, [(x, .09, .68), (x, .075, .68)], .012, 8, 'rust', '8a8e92')) for x in (-.45, -.15, .15, .45)]; box(b, (-.5, .29, .66), (.5, .36, .73), SATIN, BLK, .012); [soft(b, (-.47 + k * .0495, .325, .735), (.02, .024, .006), .4, LAMP, 'f4f8ff', 10) for k in range(20)]; [pipe(b, [(s * .5, .09, .67), (s * .5, .32, .68)], .012, 10, SATIN, BLK) for s in (-1, 1)]; fin(b, 'lights')
def loud():
    b = B(); feet(b, .05); box(b, (-.56, .05, -.24), (.56, .42, .2), 'plain', '1e1f22', .02); [box(b, (-.57, y, z), (.57, y + .02, z + .02), CHROME, CHR, .004) for y in (.045, .405) for z in (-.245, .185)]
    for x, r in ((-.38, .15), (.38, .15), (0, .13)): disc(b, x, .235, .2, [(r * 1.08, 0), (r * 1.1, .012), (r, .016), (r * .9, .01), (r * .86, .018), (r * .74, .004), (r * .3, -.03), (r * .28, -.012), (0, .004)], 'plain', '2c2d31', 48); disc(b, x, .235, .21, [(r * 1.09, 0), (r * 1.1, .008), (r * 1.02, .01)], CHROME, CHR, 48); [bolt(b, x + cos(a) * r * 1.05, .235 + sin(a) * r * 1.05, .214, .008, 0, 90) for a in np.linspace(0, 6.28, 9)[:-1]]
    [pipe(b, [(-.54, .08 + k * .045, .222), (.54, .08 + k * .045, .222)], .0025, 5, SATIN, '4a4c50') for k in range(8)]; [smooth_z(b, (s * .19, .33, .2), [(.04, 0), (.044, .008), (.02, .012), (.0, .02)], CHROME, 'c8a040', 22) for s in (-1, 1)]; pipe(b, [(.3, .05, -.25), (.36, .02, -.4), (.5, .01, -.6)], .01, 8, 'plain', '18191a', sm=2); fin(b, 'loud')
def solar():
    b = B(); feet(b, .05)
    for z0 in (-.39, .39): box(b, (-.56, .05, z0 - .36), (.56, .085, z0 + .36), SATIN, 'c8ccd0', .008); surf(b, lambda x, z: (x, .088 + 0 * x, z0 + z), np.linspace(-.53, .53, 3), np.linspace(-.33, .33, 3), GLASS, '1c3a6a', (0, 1, 0), hem=0); [box(b, (-.53, .0885, z0 - .33 + k * .11 - .0015), (.53, .0895, z0 - .33 + k * .11 + .0015), SATIN, 'a8b8c8', .0005) for k in range(7)]; [box(b, (-.53 + k * .118 - .0015, .0885, z0 - .33), (-.53 + k * .118 + .0015, .0895, z0 + .33), SATIN, 'a8b8c8', .0005) for k in range(10)]
    pipe(b, [(.5, .06, 0), (.62, .04, -.1), (.63, -.05, -.3)], .009, 8, 'plain', '18191a', sm=2); fin(b, 'solar')
def tent():
    b = B(); box(b, (-.62, .02, -.75), (.62, .08, .75), SATIN, '4a4e52', .015); box(b, (-.6, .08, -.73), (.6, .16, .73), 'fabric', 'b8b0a0', .04); F = 'c86a2a'
    f = lambda u, v: (.62 * np.sign(u) * np.abs(u) ** .8, .12 + .78 * np.maximum(1 - np.abs(u) ** 1.7, 0) - .03 * np.sin(v * pi * 3) ** 2 * (1 - np.abs(u)), -.73 + 1.46 * v); surf(b, f, np.linspace(-1, 1, 41), np.linspace(0, 1, 37), 'fabric', F, (0, 1, 0), (lambda P: np.hypot(P[..., 2] - .2, (P[..., 1] - .5) * 1.1) - .0,), hem=.0, both=True)
    for z, s in ((-.73, -1), (.73, 1)): surf(b, lambda u, v: (.62 * np.sign(u) * np.abs(u) ** .8, .12 + .78 * np.maximum(1 - np.abs(u) ** 1.7, 0) * v, z + 0 * u), np.linspace(-1, 1, 33), np.linspace(0, 1, 9), 'fabric', 'a85622', (0, 0, s), (lambda P: np.maximum(np.abs(P[..., 0]) - .2, np.abs(P[..., 1] - .42) - .26) if s > 0 else P[..., 1] * 0 + 1,), hem=.004, both=True)
    [pipe(b, [(.62 * np.sign(u) * abs(u) ** .8, .125 + .785 * max(1 - abs(u) ** 1.7, 0), z) for u in np.linspace(-1, 1, 33)], .011, 10, SATIN, 'c8ccd0') for z in (-.73, 0, .73)]; surf(b, lambda u, v: (u * .3, .72 - .3 * np.abs(v) ** 1.4, .73 + .42 * v), np.linspace(-1, 1, 13), np.linspace(0, 1, 11), 'fabric', F, (0, 1, 0), hem=.0, both=True); [pipe(b, [(s * .29, .43, 1.13), (s * .36, .1, .8)], .007, 7, SATIN, 'c8ccd0') for s in (-1, 1)]; [pipe(b, [(.64, .06, .3 + s * .15), (.8, -1.3, .3 + s * .15)], .014, 10, SATIN, 'c8ccd0') for s in (-1, 1)]; [pipe(b, [(.655 + k * .032, -.06 - k * .27, .15), (.655 + k * .032, -.06 - k * .27, .45)], .012, 9, SATIN, 'c8ccd0') for k in range(5)]; bag(b, -.3, .16, -.5, (.22, .07, .13), '4a5a7a'); fin(b, 'tent')
# ---------- корма ----------
def sparew():
    b = B(); tire_(b, -.18, .42, -.16, .32, .2, 90); disc(b, -.18, .42, -.27, [(.19, 0), (.18, .02), (.1, .02), (.08, .035), (0, .036)], SATIN, 'b8bcc0', 44, 180); [bolt(b, -.18 + cos(a) * .13, .42 + sin(a) * .13, -.292, .014, 180, 90) for a in np.linspace(0, 6.28, 6)[:-1]]; [pipe(b, [(-.18 + s * .16, .06, 0), (-.18 + s * .16, .06, -.1), (-.18 + s * .1, .74, -.1), (-.18 + s * .1, .74, 0)], .018, 14, SATIN, BLK, sm=1) for s in (-1, 1)]; [jerry(b, .3 + k * .2, .14, -.14, 90, c) for k, c in enumerate((REDP, OLV))]; [box(b, (.2, y, -.33 if y < .2 else -.32), (.62, y + .025, .0), SATIN, BLK, .006) for y in (.11, .34)]; fin(b, 'spare')
def spoil():
    b = B(); surf(b, lambda u, a: (u * .84, .24 + .05 * np.abs(u) ** 3 + .022 * np.sin(a) + .012 * np.cos(a), .0 + .13 * np.cos(a)), np.linspace(-1, 1, 45), np.linspace(0, 2 * pi, 25), 'paint', '22252a', lambda P: A(0, 0, 0) + P - np.stack([P[..., 0], .24 + .05 * np.abs(P[..., 0] / .84) ** 3, 0 * P[..., 2]], -1), hem=0); [surf(b, lambda y, z, s=s: (s * .84 + 0 * y, y, z), np.linspace(.16, .4, 13), np.linspace(-.17, .17, 13), 'paint', 'a82c20', (s, 0, 0), (neg(rbox(-.17, .17, .17, .39, .06)),), hem=.012, both=True) for s in (-1, 1)]; [pipe(b, [(s * .5, 0, .08), (s * .5, .12, .06), (s * .5, .235, .0)], .02, 14, SATIN, BLK, sm=1) for s in (-1, 1)]; [box(b, (s * .5 - .06, -.01, .02), (s * .5 + .06, .01, .16), SATIN, BLK, .006) for s in (-1, 1)]; fin(b, 'spoil')
def nitro():
    b = B()
    for s in (-1, 1):
        with b.at(s * .12, .1, .26, 0, 1, -90): smooth_y(b, [(0, 0), (.06, .004), (.082, .03), (.082, .4), (.07, .45), (.03, .49), (.028, .53), (0, .53)], SATIN, '2a62b0', 44)
        disc(b, s * .12, .1, -.29, [(.03, 0), (.034, .02), (.02, .05), (0, .05)], CHROME, 'c8a040', 24, 180); [surf(b, lambda a, z, z0=z0: (s * .12 + np.cos(a) * .088, .1 + np.sin(a) * .088, z0 + z), np.linspace(0, 2 * pi, 37), (-.018, .018), CHROME, CHR, lambda P: P - np.stack([np.full(P.shape[:-1], s * .12), np.full(P.shape[:-1], .1), P[..., 2]], -1), hem=.004) for z0 in (.12, -.08)]
    pipe(b, [(-.12, .1, -.35), (-.06, .12, -.4), (.06, .12, -.4), (.12, .1, -.35)], .01, 10, CHROME, CHR, sm=2); pipe(b, [(0, .12, -.4), (0, .2, -.3), (.0, .2, .3)], .01, 10, 'plain', '2a62b0', sm=2); box(b, (-.24, -.01, -.16), (.24, .02, .22), SATIN, BLK, .01); fin(b, 'nitro')
# ---------- колёса: радиус 0,31, наружу +x ----------
def blade():
    b = B(); disc(b, 0, 0, 0, [(.0, 0)]) if 0 else None
    with b.at(.1, 0, 0, 90): disc(b, 0, 0, 0, [(.12, 0), (.122, .02), (.05, .04), (.03, .16), (.012, .24), (0, .25)], SATIN, '7a7e82', 40)
    for i in range(6):
        with b.at(.14, 0, 0, 0, 1, i * 60):
            P = np.array([(0, .05), (.03, .1), (.036, .22), (.02, .34), (-.012, .4), (-.02, .3), (-.03, .18), (-.028, .08)]); n = len(P)
            for s in (-1, 1): V = [(.012 * s * (.2 + .8 * (abs(z) < .03)), y, z) for z, y in P]; b.add(V, [(s, 0, 0)] * n, [(z, y) for z, y in P], [tuple(range(n))[::(1 if s < 0 else -1)]], CHROME, 'd0d4d8')
            bolt(b, .014, .08, 0, .012, 90, 90)
    fin(b, 'blade')
def spike():
    b = B()
    with b.at(.09, 0, 0, 90): disc(b, 0, 0, 0, [(.19, -.01), (.2, .0), (.19, .02), (.08, .03), (0, .03)], SATIN, '3a3c40', 48)
    for i in range(10): a = i * pi / 5; coach.smooth(b, [(0, 0)], 6, 'plain', BLK) if 0 else None; [b.cyl((.1, sin(a) * .15, cos(a) * .15), (.13, sin(a) * .15, cos(a) * .15), .024, seg=18, layer='rust', col='6a6e72'), b.cyl((.13, sin(a) * .15, cos(a) * .15), (.29, sin(a) * .15, cos(a) * .15), .02, .001, 18, CHROME, 'c8ccd0')]
    fin(b, 'spike')
def chainw():
    b = B(); r = .325; [chain(b, [(s * .085, sin(a) * r * .93, cos(a) * r * .93) for a in np.linspace(0, 2 * pi, 40)], .016, .005) for s in (-1, 1)]; [chain(b, [(-.085, sin(a) * r * .95, cos(a) * r * .95), (-.05, sin(a + .06) * r * 1.03, cos(a + .06) * r * 1.03), (.05, sin(a - .06) * r * 1.03, cos(a - .06) * r * 1.03), (.085, sin(a) * r * .95, cos(a) * r * .95)], .016, .0055) for a in np.linspace(0, 2 * pi, 13)[:-1]]; fin(b, 'chain')
def lift():
    b = B(); spring(b, -.1, .02, .3, 0, .05, .011, 6, YEL); pipe(b, [(-.1, -.02, 0), (-.1, .14, 0)], .024, 18, CHROME, CHR); pipe(b, [(-.1, .14, 0), (-.1, .34, 0)], .034, 20, SATIN, '2a5a9a'); pipe(b, [(-.02, -.06, .03), (-.4, -.0, .16)], .022, 14, SATIN, REDP); pipe(b, [(-.02, -.06, -.03), (-.4, -.0, -.16)], .022, 14, SATIN, REDP); fin(b, 'lift')
# ---------- вторая и третья ступени: базовая деталь плюс новое железо ----------
def spk(b, p, d, L_=.12, r=.02, col='a8acb0'): p, d = A(*p), A(*d); d /= np.linalg.norm(d); b.cyl(p, p + d * L_, r, .001, 16, CHROME, col); b.cyl(p - d * .012, p + d * .008, r * 1.35, seg=16, layer='rust', col='5a5c5e')
def lamp_(b, x, y, z, r=.05, ry=0): rlamp(b, x, y, z, r, ry, BLK); smooth_z(b, (x, y, z - .07), [(.02, 0), (r * .8, .02), (r * 1.15, .06)], SATIN, BLK, 24) if not ry else None
def ledbar(b, w, y, z, h=.03): box(b, (-w, y - h, z - .04), (w, y + h, z), SATIN, BLK, .008); [(box(b, (x - .021, y - h * .75, z), (x + .021, y + h * .75, z + .006), LAMP, 'f4f6ff', .003)) for x in np.arange(-w + .035, w - .02, .05)]; [box(b, (-w, y - h + k * h * .45, z - .055), (w, y - h + k * h * .45 + .005, z - .04), SATIN, '3a3c40', .001) for k in range(5)]
def brick(b, x, y, z, w=.1, h=.07, d=.05, col='6a6a4a'): box(b, (x, y - h, z - w), (x + d, y + h, z + w), SATIN, col, .012); [bolt(b, x + d, y + a * h * .7, z + c * w * .78, .009, 90, 90) for a in (-1, 1) for c in (-1, 1)]; box(b, (x + d - .002, y - h * .35, z - w * .5), (x + d + .003, y + h * .35, z + w * .5), SATIN, tuple(np.array(C(col)) * .7), .002)
def wire(b, P, r=.022, n=8):      # колючая проволока
    P = [A(*p) for p in P]; pipe(b, P, .003, 5, 'rust', '8a7a6a'); L_ = sum(np.linalg.norm(c - a) for a, c in zip(P[:-1], P[1:])); m = int(L_ * n); T = np.linspace(0, len(P) - 1.001, m * 14); Q = [P[int(t)] + (P[int(t) + 1] - P[int(t)]) * (t - int(t)) for t in T]; pipe(b, [q_ + A(0, cos(k * .45), sin(k * .45)) * r for k, q_ in enumerate(Q)], .0028, 5, 'rust', '9a9ea0')
    for t in np.linspace(0, len(P) - 1.001, m * 2): q_ = P[int(t)] + (P[int(t) + 1] - P[int(t)]) * (t - int(t)); [b.cyl(q_, q_ + A(*d) * .03, .0025, .0005, 5, 'rust', 'a8acae') for d in ((0, .8, .5), (.5, -.6, .4), (-.6, .2, -.7))]
def l_ram(b, lv):
    for s in (-1, 1): surf(b, lambda u, v, s=s: (s * (.92 + .16 * u), -.16 + .5 * v, .16 - .42 * u + .04 * np.sin(v * pi)), np.linspace(0, 1, 14), np.linspace(0, 1, 12), SATIN, '4a4e50', (s * .7, 0, 1), hem=.02, both=True); [bolt(b, s * .95, y, .13, .015, 90 * s, 90) for y in (-.1, .05, .2)]; pipe(b, [(s * .72, -.05, -.16), (s * .84, .1, .06)], .024, 16, CHROME, CHR); pipe(b, [(s * .66, -.12, -.24), (s * .75, -.02, -.1)], .036, 18, SATIN, YEL)
    pipe(b, [(-.9, .33, .1), (-.5, .42, .24), (0, .44, .36), (.5, .42, .24), (.9, .33, .1)], .026, 18, SATIN, BLK, sm=2); [pipe(b, [(x, .3, .36 - abs(x) * .26), (x, .42, .34 - abs(x) * .24)], .016, 12, SATIN, BLK) for x in (-.6, -.3, 0, .3, .6)]
    if lv > 2: [spk(b, (x, .44 - abs(x) * .06, .36 - abs(x) * .26), (x * .15, .35, 1), .2, .026) for x in np.linspace(-.8, .8, 9)]; [spk(b, (x, .05, .42 - abs(x) * .28), (x * .2, .05, 1), .26, .034, '8a8e90') for x in (-.62, -.31, 0, .31, .62)]; chain(b, [(-.8, .25, .2), (-.4, .14, .36), (0, .2, .45), (.4, .14, .36), (.8, .25, .2)], .026, .009)
def l_bull(b, lv):
    tubes(b, [[(s * .62, .3, .16), (s * .8, .36, .02), (s * .92, .34, -.3)] for s in (-1, 1)] + [[(s * .62, -.02, .12), (s * .86, .0, .0), (s * .95, .02, -.3)] for s in (-1, 1)] + [[(s * .92, .34, -.3), (s * .95, .02, -.3)] for s in (-1, 1)], .026); ledbar(b, .4, .47, .17); [lamp_(b, s * .62, .47, .16, .062) for s in (-1, 1)]
    if lv > 2:
        tubes(b, [[(-.6, .4, .17), (-.5, .62, .0), (.5, .62, .0), (.6, .4, .17)], [(-.3, .4, .17), (-.26, .62, .0)], [(.3, .4, .17), (.26, .62, .0)]], .026); [[pipe(b, [(s * (.36 + i * .05), .04, .175), (s * (.36 + i * .05), .37, .185)], .005, 7, SATIN, BLK) for i in range(6)] + [pipe(b, [(s * .34, .06 + i * .055, .18), (s * .63, .06 + i * .055, .18)], .005, 7, SATIN, BLK) for i in range(6)] for s in (-1, 1)]; [spk(b, (x, -.06, .16), (0, -.1, 1), .17, .024) for x in np.linspace(-.55, .55, 7)]
def l_winch(b, lv):
    box(b, (-.2, .1, .02), (.2, .24, .17), SATIN, '2a2d31', .02); [bolt(b, x, .24, z, .011) for x in (-.16, .16) for z in (.05, .14)]; box(b, (-.12, .14, .17), (.12, .2, .176), 'plain', 'd8a826', .002); pipe(b, [(.1, .24, .08), (.2, .32, .05), (.34, .2, .02)], .009, 9, 'plain', '18191a', sm=2); tubes(b, [[(-.46, -.12, .05), (-.46, .3, .1), (.46, .3, .1), (.46, -.12, .05)]], .024)
    if lv > 2: pipe(b, [(-.4, .38, .08), (.4, .38, .08)], .045, 24, 'rust', '7a7e82'); [pipe(b, [(-.38 + i * .02, .38, .08), (-.37 + i * .02, .38, .08)], .062 + .005 * (i % 2), 24, 'rust', 'b8a878') for i in range(38)]; [soft(b, (s * .44, .38, .08), (.035, .09, .09), .35, SATIN, REDP, 20) for s in (-1, 1)]; pipe(b, [(.1, .34, .13), (.1, .1, .24), (.1, -.05, .28), (.15, -.11, .28), (.1, -.17, .28), (.04, -.13, .28)], [.012, .012, .02, .018, .016, .008], 14, 'rust', YEL, sm=0)
def l_flame(b, lv):
    for s in (-1, 1):
        smooth_z(b, (s * .54, .05, .0), [(.04, 0), (.044, .24), (.06, .3), (.052, .36), (.03, .3), (0, .3)], SATIN, '4a4c50', 26); pipe(b, [(s * .54, .05, .02), (s * .46, .1, -.06), (s * .2, .06, 0)], .012, 9, 'rust', 'b87a3a', sm=2); pipe(b, [(s * .36, .1, .36), (s * .4, .13, .42), (s * .36, .06, .46)], .005, 7, CHROME, CHR, sm=1)
        if lv > 2: smooth_z(b, (s * .3, .24, -.02), [(.07, 0), (.075, .06), (.07, .3), (.1, .4), (.11, .48), (.095, .5), (.07, .42), (.05, .3), (0, .3)], SATIN, '7a2018', 34); [spk(b, (s * .3 + cos(a) * .095, .24 + sin(a) * .095, .44), (cos(a), sin(a), 1.2), .1, .013) for a in np.linspace(0, 2 * pi, 8, endpoint=False)]; soft(b, (s * .3, .24, -.1), (.1, .1, .14), .6, SATIN, REDP, 24); [pipe(b, [(s * .3 + cos(a) * .1, .24 + sin(a) * .1, -.1 + z) for a in np.linspace(0, 2 * pi, 24, endpoint=False)], .007, 7, CHROME, CHR, cl=True) for z in (-.06, .06)]
def l_scoop(b, lv):
    f = lambda u, v: (u * .16, .13 + .09 * (1 - np.abs(u) ** 4) * (1 - .6 * np.abs(v) ** 1.6), .3 - .5 * v); surf(b, f, np.linspace(-1, 1, 31), np.linspace(0, 1, 22), 'paint', 'ffffff', (0, 1, 0), hem=.014); surf(b, lambda u, v: (u * .15, .13 + .08 * v * (1 - np.abs(u) ** 4), .295 + 0 * u), np.linspace(-1, 1, 21), np.linspace(0, 1, 6), 'plain', '101112', (0, 0, 1), hem=0); [pipe(b, [(-.14, .14 + k * .02, .298), (.14, .14 + k * .02, .298)], .003, 6, CHROME, CHR) for k in range(4)]
    if lv > 2:
        for s in (-1, 1):
            smooth_z(b, (s * .085, .3, -.14), [(.07, 0), (.075, .02), (.075, .3), (.09, .36), (.1, .38), (.092, .385), (.07, .34), (.0, .3)], CHROME, 'd8dce0', 36); disc(b, s * .085, .3, .2, [(.068, 0), (0, .002)], SATIN, YEL, 26); pipe(b, [(s * .085 - .07, .3, .205), (s * .085 + .07, .3, .205)], .006, 8, 'rust', '6a6c6e')
        box(b, (-.18, .2, -.1), (.18, .24, .12), SATIN, BLK, .012)
def l_super(b, lv):
    for s in (-1, 1): [smooth_dir(b, (s * .09, .3, -.15 + k * .1), (s * .5, 1, 0), [(.03, 0), (.032, .06), (.045, .12), (.052, .128), (.044, .12), (.028, .05), (0, .04)], CHROME, 'd8dce0', 26) for k in range(4)]; pipe(b, [(s * .16, .1, .2), (s * .2, .1, .3)], .02, 14, SATIN, REDP)
    disc(b, 0, .1, .26, [(.03, 0), (.075, .005), (.085, .02), (.085, .05), (.075, .06), (.03, .055), (0, .06)], SATIN, 'a8acb0', 40); disc(b, 0, -.14, .26, [(.03, 0), (.055, .005), (.062, .02), (.062, .05), (.05, .06), (0, .06)], SATIN, 'a8acb0', 36)
    from motor import belt_; belt_(b, [(0, .1, .086), (0, -.14, .063)], .295, .03)
    if lv > 2: soft(b, (0, .56, 0), (.17, .09, .23), .28, CHROME, 'c8ccd0', 34); [box(b, (-.173, .5, -.2 + k * .04), (.173, .625, -.19 + k * .04), CHROME, 'b0b4b8', .003) for k in range(11)]; box(b, (-.13, .64, -.17), (.13, .7, .17), SATIN, '7a1c16', .015); surf(b, lambda u, v: (u * .16, .7 + .12 * (1 - np.abs(u) ** 5) * (1 - .7 * v ** 2), .24 - .42 * v), np.linspace(-1, 1, 31), np.linspace(0, 1, 18), 'paint', 'ffffff', (0, 1, 0), hem=.014, both=True); [disc(b, x, .755, .1, [(.035, 0), (.03, .003), (0, .004)], SATIN, REDP, 22) for x in (-.09, 0, .09)]
def l_skull(b, lv):
    bone = 'd8ccb0'; [soft(b, (0, .05, -.14 - k * .075), (.03, .035, .028), .6, 'plaster', bone, 16) for k in range(6)]; [pipe(b, [(0, .06, -.15 - k * .075), (s * .09, .08 + .01 * k, -.17 - k * .075), (s * (.17 - .012 * k), .02, -.12 - k * .075)], [.014, .013, .01, .008, .006, .004, .003], 9, 'plaster', bone, sm=1) for k in range(5) for s in (-1, 1)]
    if lv > 2: [(soft(b, (s * .26, .07, .02), (.06, .058, .075), .95, 'plaster', bone, 24), [soft(b, (s * .26 + e * .024, .078, .085), (.014, .014, .012), .8, 'plain', '140c08', 12) for e in (-1, 1)], [box(b, (s * .26 - .028 + i * .012, .02, .08), (s * .26 - .019 + i * .012, .035, .092), 'plaster', 'c8bc98', .002) for i in range(5)], spk(b, (s * .26, .12, .0), (s * .3, 1, -.2), .14, .018)) for s in (-1, 1)]; [soft(b, (s * .042, .165, .09), (.017, .015, .008), .8, LAMP, 'ff5a20', 14) for s in (-1, 1)]; [pipe(b, [(s * .05, .235, -.06), (s * .05, .29, -.06)], .016, 12, 'plaster', 'e8e0c8') for s in (-1, 1)]
def l_plate(b, lv):
    [box(b, (.06, .1, z - .17), (.085, .3, z + .17), SATIN, '55595c', .01) for z in (-.85, 0, .84)]; [bolt(b, .086, y, z + e * .14, .012, 90, 90) for z in (-.85, 0, .84) for y in (.13, .27) for e in (-1, 1)]; pipe(b, [(.05, .02, -1.28), (.1, .0, -1.2), (.1, .0, 1.2), (.05, .02, 1.28)], .026, 16, SATIN, BLK, sm=1); [box(b, (.04, .6, z), (.07, .74, z + .34), SATIN, '6a6e70', .012) for z in (-1.0, -.17, .66)]
    if lv > 2: [brick(b, .09, .46, z, .11, .075, .06, '5c5f45') for z in np.arange(-1.1, 1.2, .245)]; [spk(b, (.1, .2, z), (1, .1, 0), .15, .022) for z in (-1.15, -.43, .43, 1.15)]
def l_heavy(b, lv):
    for z in np.arange(-1.12, 1.2, .32): brick(b, .14, .2, z, .14, .1, .055, '5a5f42')
    pipe(b, [(.16, -.04, -1.25), (.16, -.04, 1.25)], .034, 18, SATIN, '3a3e34'); surf(b, lambda z, y: (.17 + .01 * np.sin(z * 20), y, z), sta(-1.28, 1.28, .04), sta(-.2, -.04, .03), 'plain', '1c1d1f', (1, 0, 0), (lambda P: np.abs(((P[..., 2] + 5) % .32) - .16) - .006,), hem=.01, both=True)
    if lv > 2:
        [brick(b, .05, .54, z, .14, .08, .07, '6a6a48') for z in np.arange(-1.12, 1.2, .32)]; pipe(b, [(.2, .4, -1.2), (.26, .4, -1.1), (.26, .4, 1.1), (.2, .4, 1.2)], .02, 14, SATIN, '2a2d28', sm=1); [spk(b, (.24, .4, z), (1, .15, 0), .2, .028) for z in np.linspace(-1., 1., 7)]
def l_step(b, lv):
    pipe(b, [(.02, .06, -1.0), (.2, .05, -.92), (.2, .05, .92), (.02, .06, 1.0)], .024, 16, SATIN, BLK, sm=2); [pipe(b, [(.17, -.05, z), (.2, .05, z)], .014, 10, SATIN, BLK) for z in np.linspace(-.8, .8, 6)]; [soft(b, (.15, -.0, z), (.012, .012, .035), .5, LAMP, 'ffb040', 12) for z in (-.6, 0, .6)]
    if lv > 2: [pipe(b, [(.1, -.04, z), (.26, .1, z - .1), (.26, .1, z - .3), (.1, -.04, z - .4)], .024, 16, SATIN, REDP, sm=1) for z in (.95, .4, -.15, -.7)]; surf(b, lambda z, x: (x, .0 + 0 * z, z), sta(-1., 1., .03), sta(.04, .24, .03), SATIN, '9a9ea2', (0, 1, 0), (lambda P: np.hypot(((P[..., 2] + 5) % .08) - .04, ((P[..., 0] + 5) % .06) - .03) - .016,), hem=.01, both=True)
def l_saw(b, lv):
    def bar(z, y, L_, d):      # шина цепной пилы
        dx = A(1, 0, 0); o = A(.1, y, z); e = A(.35, d, 0); e /= np.linalg.norm(e); P = []
        w = .035; n = np.cross(e, (0, 0, 1.)); n /= np.linalg.norm(n); up = A(0, 0, 1.); [P.append(o + e * t + up * w * s) for t, s in ((0, 1), (L_, 1))]; C1 = [o + e * L_ + e * w * sin(a) + up * w * cos(a) for a in np.linspace(0, pi, 9)]; Q = [o + up * w] + C1 + [o - up * w]
        for s in (1, -1): b.add([q_ + n * .005 * s for q_ in Q], [n * s] * len(Q), [(0, 0)] * len(Q), [tuple(range(len(Q)))[::(1 if np.cross(Q[1] - Q[0], Q[2] - Q[0]) @ (n * s) > 0 else -1)]], CHROME, 'c8ccd0')
        chain(b, Q, .011, .004, '4a4c4e'); [b.cyl(q0 + (q1 - q0) * t, q0 + (q1 - q0) * t + (q0 - o - e * ((q0 - o) @ e)) * .5, .006, .001, 6, 'rust', 'a8acae') for q0, q1 in ((Q[0], Q[1]), (Q[-2], Q[-1])) for t in np.linspace(.05, .95, 14)]; soft(b, o - e * .04, (.05, .06, .08), .4, SATIN, 'd86a1a', 20)
    [bar(z, .42, .32, .05) for z in (-.36, .36)]; pipe(b, [(.03, .4, -.9), (.05, .4, .9)], .02, 12, SATIN, BLK)
    if lv > 2: [bar(z, .1, .42, -.03) for z in (-.95, .95)]; [spk(b, (.03, .3, z), (1, .2, 0), .2, .026) for z in (-1.1, -.55, .18, .55, 1.1)]; pipe(b, [(.02, .56, -1.1), (.08, .58, -.6), (.08, .58, .6), (.02, .56, 1.1)], .022, 14, SATIN, REDP, sm=1)
def l_exh(b, lv):
    P = [(-.06, .1, .9), (.05, .07, .78), (.09, .06, .5), (.09, .06, -.5), (.12, .07, -.78), (.17, .12, -.92)]; pipe(b, P, .034, 24, CHROME, CHR, sm=2); [pipe(b, [(.05 + .002 * k, y - .045, z), (.13, y - .01, z), (.13, y + .02, z)], .006, 8, 'rust', '3a3c3e') for k in range(1) for z in (-.4, .4) for y in (.0, .06)]; surf(b, lambda z, a: (.09 + np.cos(a) * .055, .06 + np.sin(a) * .055, z), sta(-.36, .36, .02), np.linspace(-.9, 1.2, 12), SATIN, 'b8bcc0', (1, .3, 0), (lambda P: np.hypot(((P[..., 2] + 5) % .05) - .025, ((P[..., 1] + 5) % .04) - .02) - .009,), hem=.005)
    if lv > 2:
        for i in range(3): z = -.7 + i * .16; pipe(b, [(.1, .02, z + .1), (.12, .1, z), (.12, .5, z - .02), (.12, .78 + i * .05, z - .04), (.16, .86 + i * .05, z - .1)], .034, 22, CHROME, 'd0c4a8', sm=1); surf(b, lambda y, a, z=z: (.12 + np.cos(a) * .046, y, z - .02 + np.sin(a) * .046), sta(.2, .62, .02), np.linspace(-1.3, 1.3, 14), SATIN, '9a9ea2', (1, 0, 0), (lambda P: np.abs(((P[..., 1] + 5) % .05) - .025) - .009,), hem=.004)
def l_tank(b, lv):
    soft(b, (.13, .27, 0), (.1, .1, .4), .5, SATIN, REDP, 32); [surf(b, lambda a, z, z0=z0: (.13 + np.cos(a) * .106, .27 + np.sin(a) * .106, z0 + z), np.linspace(0, 2 * pi, 37), (-.018, .018), 'rust', '3a3c3e', lambda P: P - A(.13, .27, 0) * A(1, 1, 0), hem=.004) for z0 in (-.22, .22)]; disc(b, .13, .37, .25, [(.03, 0), (.032, .02), (0, .024)], CHROME, CHR, 24, 0, 0)
    if lv > 2: [jerry(b, .15, .38, z, 90, c) for z, c in ((-.3, '7a2a20'), (-.1, '4a5a3a'), (.1, '7a2a20'))]; pipe(b, [(.05, .44, -.42), (.27, .44, -.42), (.27, .44, .22), (.05, .44, .22)], .011, 9, 'rust', '3a3c3e'); pipe(b, [(.2, .16, .4), (.26, .1, .46), (.2, .0, .42)], .014, 10, 'plain', '1a1b1c', sm=2)
def l_snork(b, lv):
    with b.at(.03, 1.0, -.33): smooth_y(b, [(.05, -.02), (.05, .02), (.1, .03), (.11, .05), (.11, .16), (.1, .18), (.12, .19), (.12, .205), (.06, .24), (0, .245)], CLEAR if 0 else SATIN, '3a4a52', 40); [pipe(b, [(cos(a) * .112, .05, sin(a) * .112), (cos(a + .3) * .112, .16, sin(a + .3) * .112)], .004, 6, SATIN, '6a8a9a') for a in np.linspace(0, 2 * pi, 18, endpoint=False)]
    if lv > 2: pipe(b, [(-.02, -.02, .36), (.1, .06, .2), (.1, .24, .06), (.09, .9, -.24)], .03, 20, SATIN, 'c8ccd0', sm=3); soft(b, (.09, .95, -.22), (.05, .05, .07), .5, SATIN, 'c8ccd0', 24); [pipe(b, [(-.02, y, z), (.11, y + .01, z + .06)], .009, 8, SATIN, BLK) for y, z in ((.4, -.1), (.65, -.22))]
def l_grid(b, lv):
    w, h = 1., .5; [pipe(b, [(.05, y, -w), (.05, y, w)], .012, 10, SATIN, BLK) for y in (.12, .25, .38)]; [pipe(b, [(.05, .02, z), (.05, h - .02, z)], .012, 10, SATIN, BLK) for z in np.linspace(-w, w, 9)]
    if lv > 2: [surf(b, lambda z, y, a=a, c=c: (.075 + 0 * z, y, z), sta(a, c, .04), sta(.0, h, .03), SATIN, '5a5e60', (1, 0, 0), (neg(lambda P, m=(a + c) / 2, g=(c - a) / 2: np.maximum(np.abs(P[..., 2] - m) - g + .02, np.abs(P[..., 1] - h / 2) - h / 2 + .01)), lambda P, m=(a + c) / 2, g=(c - a) / 2: np.maximum(np.abs(P[..., 2] - m) - g * .7, np.abs(P[..., 1] - .32) - .035)), hem=.016, both=True) for a, c in ((-w, -.04), (.04, w))]; [bolt(b, .076, y, z, .012, 90, 90) for y in (.05, .45) for z in np.linspace(-.92, .92, 9)]
def l_cage(b, lv):
    w, h = 1.05, .56; wire(b, [(.12, h + .02, z) for z in np.linspace(-w * .94, w * .94, 9)], .03); pipe(b, [(.12, .14, -w), (.12, .14, w)], .02, 14, SATIN, '7a2a20')
    if lv > 2: wire(b, [(.13, .26, z) for z in np.linspace(-w, w, 9)], .034); [spk(b, (.1, h * .52, z), (1, .3, 0), .22, .024) for z in np.linspace(-.9, .9, 7)]; [pipe(b, [(.05, -.04, z), (.13, h * .5, z + .2), (.05, h, z + .4)], .018, 12, SATIN, BLK) for z in (-.95, -.2, .55)]
def l_gridf(b, lv):
    w, h = .62, .5; f = lambda x, y, o=0: (x, y, .05 * (1 - (x / w) ** 2) + .03 + o); [pipe(b, [f(x, y) for x in np.linspace(-w * .95, w * .95, 11)], .012, 10, SATIN, BLK) for y in (.13, .26, .39)]
    if lv > 2: surf(b, lambda x, y: f(x, y, .02), sta(-w * .94, w * .94, .03), sta(.0, h, .025), SATIN, '5a5e60', (0, 0, 1), (lambda P: np.minimum(*[np.maximum(np.abs(P[..., 0] - s * .3) - .2, np.abs(P[..., 1] - .3) - .035) for s in (-1, 1)]),), hem=.016, both=True); [bolt(b, *f(x, y, .02), .012, 0, 90) for x in np.linspace(-.52, .52, 7) for y in (.06, .44)]
def l_rack(b, lv):
    ledbar(b, .5, .16, .86); [pipe(b, [(.64, .02, -.7 + s * .14), (.66, .22, -.7 + s * .14), (.9, -.55, -.7 + s * .14)], .014, 10, SATIN, 'c8ccd0', sm=1) for s in (-1, 1)]; [pipe(b, [(.69 + k * .035, .12 - k * .11, -.84), (.69 + k * .035, .12 - k * .11, -.56)], .011, 9, SATIN, 'c8ccd0') for k in range(6)]; box(b, (-.56, .22, -.1), (.1, .46, .3), 'plain', '2a2d31', .03); [box(b, (x, .3, .3), (x + .05, .38, .315), CHROME, CHR, .004) for x in (-.45, -.06)]
    if lv > 2: tire_(b, .3, .42, .5, .3, .19, 0, 0, 90); [pipe(b, [(s * .6, .2, -.78), (s * .62, .5, -.76), (s * .62, .5, .3), (s * .6, .2, .5)], .018, 14, SATIN, REDP, sm=1) for s in (-1, 1)]; [(pipe(b, [(-.58, .54, -.7), (-.58, .54, .2)], .015, 10, 'planks', '8a6844'), soft(b, (-.58, .54, .3), (.09, .012, .12), .5, SATIN, '5a5e60', 18))]; bag(b, .1, .3, -.5, (.34, .15, .2), '7a5a3a'); [lamp_(b, s * .56, .6, .3, .055) for s in (-1, 1)]
def l_gun(b, lv):
    [(box(b, (s * .3 - .06, .16, -.2), (s * .3 + .06, .34, .08), SATIN, OLV, .012), [box(b, (s * .3 - .062, .2 + k * .05, -.19), (s * .3 + .062, .208 + k * .05, .07), SATIN, '3c4632', .002) for k in range(3)]) for s in (-1, 1)]; surf(b, lambda u, v: (.36 * np.sign(u) * np.minimum(1, np.abs(u) * 1.4), .24 + .34 * v, .24 - .42 * np.clip(np.abs(u) * 1.4 - 1, 0, 1)), np.linspace(-1, 1, 31), np.linspace(0, 1, 9), SATIN, OLV, lambda P: P * A(1, 0, 1) + A(0, 0, .3), (lambda P: np.maximum(np.abs(P[..., 0]) - .07, np.abs(P[..., 1] - .4) - .09),), hem=.016, both=True)
    if lv > 2: [mg(b, .42, .08, .84, .02, x=s * .1) for s in (-1, 1)]; belt(b, [(.12, .4, 0), (.2, .44, -.04), (.28, .34, -.06)]); belt(b, [(-.12, .4, 0), (-.2, .44, -.04), (-.28, .34, -.06)]); surf(b, lambda u, v: (u * .38, .62 + .03 * (1 - u * u), .24 - .6 * v), np.linspace(-1, 1, 17), np.linspace(0, 1, 9), SATIN, OLV, (0, 1, 0), hem=.016, both=True); [pipe(b, [(s * .34, .24, -.3), (s * .34, .62, -.32)], .016, 12, SATIN, BLK) for s in (-1, 1)]; soft(b, (.0, .53, .06), (.022, .022, .09), .4, 'plain', '1a1b1c', 18)
def l_auto(b, lv):
    [mg(b, .5, .08, .44, .014, x=s * .07) for s in (-1, 1)]; [(pipe(b, [(s * .2, .3, -.05), (s * .2, .3, .05)], .075, 30, SATIN, OLV), disc(b, s * .2, .3, .05, [(.06, 0), (.05, .006), (0, .006)], SATIN, '3c4632', 26)) for s in (-1, 1)]; pipe(b, [(.0, .57, -.06), (0, .72, -.06)], .01, 9, 'rust', '6a6c6e'); soft(b, (0, .73, -.06), (.05, .028, .05), .5, SATIN, 'd0d4d0', 20)
    if lv > 2: [mg(b, .43, .1, .5, .016, x=s * .2) for s in (-1, 1)]; [box(b, (s * .2 - .05, .33, -.16), (s * .2 + .05, .53, .06), SATIN, OLV, .014) for s in (-1, 1)]; disc(b, 0, .74, .0, [(.001, 0), (.05, .006), (.09, .03), (.095, .035), (.05, .012), (0, .008)], SATIN, 'd0d4d0', 34, 0, 90); [soft(b, (s * .04, .4, .19), (.016, .016, .01), .8, RED, 'ff3020', 12) for s in (-1, 1)]
def l_mini(b, lv):
    pipe(b, [(-.3, .2, -.12), (-.3, .2, .12)], .15, 40, SATIN, OLV); [pipe(b, [(-.3 + cos(a) * .152, .2 + sin(a) * .152, z) for a in np.linspace(0, 2 * pi, 32, endpoint=False)], .008, 8, SATIN, '3c4632', cl=True) for z in (-.11, 0, .11)]; belt(b, [(-.24, .34, 0), (-.16, .42, -.02), (-.08, .36, -.04)]); shield_(b, .4, .26, .3, .26)
    if lv > 2:
        for i in range(6): a = i * pi / 3; smooth_z(b, (cos(a) * .045, .56 + sin(a) * .045, .1), [(.013, 0), (.013, .72), (.005, .72)], 'rust', '4a4c50', 16)
        soft(b, (0, .56, -.1), (.085, .085, .18), .35, SATIN, '7a1c16', 30); [disc(b, 0, .56, z, [(.066, 0), (.068, .008), (.066, .016), (.02, .018)], 'rust', '7a7e82', 36) for z in (.22, .5, .74)]; [box(b, (s * .1 - .012, .28, -.16), (s * .1 + .012, .6, .02), SATIN, BLK, .005) for s in (-1, 1)]
def l_rocket(b, lv):
    def pod(x, col):
        with b.at(x, .36, -.05, 0, 1, -10): box(b, (-.11, -.13, -.36), (.11, .13, .34), SATIN, col, .014); [(disc(b, -.05 + i * .1, -.075 + j * .075, .34, [(.033, 0), (.036, .012), (.03, .016), (.028, -.06), (0, -.06)], SATIN, '2a2c2e', 22), soft(b, (-.05 + i * .1, -.075 + j * .075, .33), (.022, .022, .035), .9, SATIN, REDP, 14)) for i in range(2) for j in range(3)]
    [pod(s * .44, OLV) for s in (-1, 1)]; pipe(b, [(-.44, .24, -.05), (.44, .24, -.05)], .026, 14, SATIN, BLK)
    if lv > 2: [pod(s * .44, '6a6a48') if 0 else None for s in (1,)]; pipe(b, [(0, .5, -.3), (0, .74, -.32)], .02, 14, SATIN, BLK); disc(b, 0, .78, -.3, [(.001, 0), (.09, .01), (.15, .05), (.155, .058), (.09, .02), (0, .012)], SATIN, 'd0d4d0', 40); pipe(b, [(0, .78, -.28), (0, .78, -.16)], .006, 7, CHROME, CHR); soft(b, (0, .78, -.15), (.014, .014, .014), 1, RED, 'ff3020', 12); [(soft(b, (s * .2, .62, .0), (.05, .05, .3), .5, SATIN, 'd8d4c8', 24), spk(b, (s * .2, .62, .28), (0, 0, 1), .14, .045, 'a82c20'), [box(b, (s * .2 - .09, .617, -.3), (s * .2 + .09, .623, -.2), SATIN, REDP, .002)]) for s in (-1, 1)]
def l_lights(b, lv):
    ledbar(b, .52, .3, .7); [lamp_(b, s * .62, .3, .69, .06) for s in (-1, 1)]; pipe(b, [(-.58, .09, .68), (-.58, .36, .66), (.58, .36, .66), (.58, .09, .68)], .016, 14, SATIN, BLK, sm=1)
    if lv > 2:
        [(disc(b, s * .3, .5, .55, [(.13, -.2), (.15, -.14), (.155, .06), (.165, .08), (.155, .1), (.145, .08)], SATIN, BLK, 40), disc(b, s * .3, .5, .61, [(.145, 0), (.12, .012), (0, .02)], LAMP, 'fff8e0', 36), pipe(b, [(s * .3 - .17, .5, .52), (s * .3 - .17, .34, .56), (s * .3 + .17, .34, .56), (s * .3 + .17, .5, .52)], .013, 10, SATIN, BLK)) for s in (-1, 1)]; [soft(b, (s * .56, .43, .62), (.05, .045, .05), .5, RED if s < 0 else LAMP, 'ff3020' if s < 0 else '5a9aff', 20) for s in (-1, 1)]
def l_loud(b, lv):
    def horn(x, y, z, r=.13): smooth_z(b, (x, y, z), [(.03, 0), (.034, .06), (.05, .12), (.09, .2), (r, .26), (r * 1.05, .265), (r * .96, .262), (.08, .19), (.03, .1), (0, .1)], SATIN, 'd8d4c8', 40); soft(b, (x, y, z - .02), (.05, .05, .06), .5, SATIN, 'a8a498', 20)
    [horn(s * .4, .56, -.1) for s in (-1, 1)]; pipe(b, [(-.5, .44, 0), (.5, .44, 0)], .016, 12, SATIN, BLK)
    if lv > 2: box(b, (-.24, .43, -.24), (.24, .82, .16), 'plain', '1e1f22', .02); disc(b, 0, .62, .16, [(.19, 0), (.195, .012), (.175, .016), (.16, .008), (.15, .018), (.12, .002), (.05, -.03), (.045, -.01), (0, .006)], 'plain', '2c2d31', 50); disc(b, 0, .62, .17, [(.18, 0), (.17, .004)], CHROME, 'c8a040', 50); [horn(s * .4, .84, -.12, .15) for s in (-1, 1)]; [pipe(b, [(s * .4, .5, -.06), (s * .4, .8, -.08)], .016, 12, SATIN, BLK) for s in (-1, 1)]; [box(b, (s * .2 - .012, .46 + k * .06, .162), (s * .2 + .012, .49 + k * .06, .166), LAMP, ('5aff6a', '5aff6a', '5aff6a', 'ffd040', 'ff4030')[k], .001) for k in range(5) for s in (-1, 1)]
def l_solar(b, lv):
    for s in (-1, 1):
        with b.at(s * .56, .09, 0, 0, 1, 0, s * 24): box(b, (0 if s > 0 else -.4, 0, -.72), (.4 if s > 0 else 0, .03, .72), SATIN, 'c8ccd0', .006); surf(b, lambda x, z: (x, .0325 + 0 * x, z), (s * .02, s * .2, s * .38), (-.7, 0, .7), GLASS, '1c3a6a', (0, 1, 0), hem=0); [pipe(b, [(s * .02, .0335, z), (s * .38, .0335, z)], .0022, 4, SATIN, 'c8ccd0') for z in np.linspace(-.6, .6, 9)]
    box(b, (-.2, .09, -.12), (.2, .2, .12), SATIN, '2a2d31', .02); [soft(b, (-.14 + k * .05, .2, .08), (.01, .006, .01), .7, LAMP, '5aff6a', 10) for k in range(4)]
    if lv > 2: pipe(b, [(0, .1, -.55), (0, .95, -.55)], .02, 14, SATIN, 'c8ccd0'); soft(b, (0, .97, -.52), (.05, .05, .13), .6, SATIN, 'e8e8e4', 24); [pipe(b, [(0, .97, -.4), (cos(a) * .2, .97 + sin(a) * .2, -.38), (cos(a) * .42, .97 + sin(a) * .42, -.4)], [.018, .03, .03, .026, .02, .012, .004], 10, SATIN, 'e8e8e4', sm=1) for a in (.4, .4 + 2 * pi / 3, .4 + 4 * pi / 3)]; surf(b, lambda z, y: (0 * z, .97 + y * (.4 + .6 * z), -.62 - .3 * z), np.linspace(0, 1, 8), np.linspace(-.16, .16, 6), SATIN, REDP, (1, 0, 0), hem=.004, both=True)
def l_tent(b, lv):
    surf(b, lambda u, v: (.62 + .95 * v, .62 - .2 * v - .05 * np.sin(v * pi) + .03 * np.cos(u * 12) * v, u * .72), np.linspace(-1, 1, 33), np.linspace(0, 1, 13), 'fabric', '7a8a5a', (0, 1, 0), hem=.01, both=True); [pipe(b, [(1.56, .42, z), (1.6, -1.2, z)], .013, 10, SATIN, 'c8ccd0') for z in (-.7, .7)]; [pipe(b, [(1.56, .42, z), (1.95, -1.2, z * 1.25)], .003, 4, 'fabric', 'd8d4c8') for z in (-.7, .7)]
    if lv > 2: pipe(b, [(-.3, .6, -.4), (-.3, 1.25, -.4)], .045, 22, 'rust', '4a4c4e'); disc(b, -.3, 1.25, -.4, [(.03, 0), (.09, .02), (.09, .035), (0, .09)], 'rust', '4a4c4e', 26, 0, 0); pipe(b, [(.0, .9, .73), (0, 1.5, .75)], .009, 8, SATIN, 'c8ccd0'); surf(b, lambda u, v: (.0 + .42 * u, 1.48 - .24 * v + .03 * np.sin(u * 5), .75 + .05 * np.sin(u * 7)), np.linspace(0, 1, 18), np.linspace(0, 1, 9), 'fabric', 'a82c20', (0, 0, 1), hem=0, both=True); [(pipe(b, [(x, .56, .78), (x, .5, .78)], .003, 4, 'fabric', '2a2a2a'), soft(b, (x, .47, .78), (.02, .028, .02), .8, LAMP, 'ffc060', 12)) for x in np.linspace(-.4, .4, 6)]
def l_spare(b, lv):
    tire_(b, .3, .42, -.16, .32, .2, 90); disc(b, .3, .42, -.27, [(.19, 0), (.18, .02), (.1, .02), (.08, .035), (0, .036)], SATIN, 'b8bcc0', 44, 180); box(b, (-.5, .02, -.3), (.6, .06, -.04), SATIN, BLK, .01)
    if lv > 2: box(b, (-.5, .78, -.3), (.6, 1.02, -.06), SATIN, REDP, .02); [box(b, (x, .88, -.315), (x + .06, .95, -.3), CHROME, CHR, .004) for x in (-.38, .42)]; pipe(b, [(-.58, .2, -.2), (-.58, 1.15, -.18)], .016, 12, 'planks', '8a6844'); soft(b, (-.58, 1.22, -.18), (.08, .1, .014), .5, SATIN, '5a5e60', 18); pipe(b, [(.68, .2, -.2), (.68, 1.1, -.18)], .016, 12, 'planks', '8a6844'); soft(b, (.74, 1.12, -.18), (.09, .06, .014), .4, SATIN, '7a7e82', 18)
def l_spoil(b, lv):
    wing = lambda y, z0, c, w=.88, ch=.17: surf(b, lambda u, a: (u * w, y + .02 * np.sin(a) + .02 * np.cos(a), z0 + ch * np.cos(a)), np.linspace(-1, 1, 41), np.linspace(0, 2 * pi, 25), 'paint', c, lambda P: P - np.stack([P[..., 0], np.full(P.shape[:-1], y), np.full(P.shape[:-1], z0)], -1), hem=0)
    wing(.46, -.06, 'ffffff'); [box(b, (s * .88 - .01, .16, -.26), (s * .88 + .01, .56, .14), SATIN, BLK, .006) for s in (-1, 1)]; [pipe(b, [(s * .4, .02, .05), (s * .4, .46, -.04)], .02, 14, SATIN, 'c8ccd0') for s in (-1, 1)]
    if lv > 2: wing(.74, -.14, '7a1c16', .94, .2); [box(b, (s * .94 - .01, .4, -.38), (s * .94 + .01, .88, .1), SATIN, 'a82c20', .006) for s in (-1, 1)]; [pipe(b, [(s * .4, .46, -.04), (s * .4, .73, -.12)], .02, 14, SATIN, 'c8ccd0') for s in (-1, 1)]; [pipe(b, [(s * .4, .25, 0), (s * .7, .7, -.12)], .009, 8, CHROME, CHR) for s in (-1, 1)]
def l_nitro(b, lv):
    def bot(x, y, c):
        with b.at(x, y, .26, 0, 1, -90): smooth_y(b, [(0, 0), (.06, .004), (.082, .03), (.082, .4), (.07, .45), (.03, .49), (.028, .53), (0, .53)], SATIN, c, 40)
        disc(b, x, y, -.29, [(.03, 0), (.034, .02), (.02, .05), (0, .05)], CHROME, 'c8a040', 24, 180)
    bot(0, .24, '2a62b0'); disc(b, .16, .27, -.3, [(.045, 0), (.048, .012), (.042, .016), (0, .017)], CHROME, CHR, 30, 180); disc(b, .16, .27, -.3165, [(.04, 0), (0, .001)], 'plain', 'e8e4d8', 28, 180)
    if lv > 2: bot(-.24, .24, 'a02a20'); bot(.24, .24, 'a02a20') if 0 else None; bot(-.12, .38, 'a02a20'); bot(.12, .38, 'a02a20'); tubes(b, [[(-.36, 0, z), (-.36, .5, z), (.36, .5, z), (.36, 0, z)] for z in (-.12, .16)], .018); pipe(b, [(-.12, .38, -.35), (0, .42, -.42), (.12, .38, -.35)], .01, 10, CHROME, CHR, sm=2)
def l_blade(b, lv):
    for i in range(6):
        with b.at(.2, 0, 0, 0, 1, i * 60 + 30): [spk(b, (0, .1, 0), (.5, 1, 0), .3, .02)]
    if lv > 2:
        for i in range(3):
            with b.at(.26, 0, 0, 0, 1, i * 120): P = [(0, .04), (.05, .12), (.09, .26), (.08, .38), (.02, .48), (-.06, .54), (-.0, .44), (.03, .34), (.03, .2), (-.02, .08)]; n = len(P); [b.add([(.01 * s, y, z) for z, y in P], [(s, 0, 0)] * n, [(0, 0)] * n, [(0, 1, 8, 9)[::d], (1, 2, 7, 8)[::d], (2, 3, 6, 7)[::d], (3, 4, 5, 6)[::d]], CHROME, 'd8dce0') for s, d in ((-1, 1), (1, -1))]
        with b.at(.1, 0, 0, 90): disc(b, 0, 0, .14, [(.05, 0), (.052, .02), (.03, .03), (.02, .2), (.0, .26)], SATIN, REDP, 30)
def l_spike(b, lv):
    for i in range(10): a = (i + .5) * pi / 5; spk(b, (.1, sin(a) * .21, cos(a) * .21), (1, sin(a) * .5, cos(a) * .5), .16, .018)
    if lv > 2: spk(b, (.12, 0, 0), (1, 0, 0), .5, .06); [spk(b, (.11, sin(a) * .07, cos(a) * .07), (1, sin(a) * .25, cos(a) * .25), .36, .024, '8a8e90') for a in np.linspace(0, 2 * pi, 6, endpoint=False)]
def l_chain(b, lv):
    r = .33; [box(b, (-.09, 0, 0), (-.09, 0, 0)) if 0 else None]
    for a in np.linspace(0, 2 * pi, 18, endpoint=False):
        with b.at(0, 0, 0, 0, 1, -math.degrees(a)): [spk(b, (x, r, 0), (0, 1, 0), .035, .012) for x in (-.06, 0, .06)]
    if lv > 2:
        for a in np.linspace(0, 2 * pi, 16, endpoint=False):
            with b.at(0, 0, 0, 0, 1, -math.degrees(a)): box(b, (-.13, r - .005, -.03), (.13, r + .018, .03), 'rust', '4a4c4e', .005); box(b, (-.13, r + .015, -.006), (.13, r + .05, .006), 'rust', '6a6c6e', .002); [box(b, (s * .13 - .008, r - .1, -.02), (s * .13 + .008, r + .01, .02), 'rust', '4a4c4e', .003) for s in (-1, 1)]
def l_lift(b, lv):
    spring(b, -.1, .02, .32, .13, .04, .009, 7, REDP); pipe(b, [(-.1, -.02, .13), (-.1, .36, .13)], .022, 16, CHROME, CHR); pipe(b, [(-.15, .1, .02), (-.15, .28, .02)], .026, 16, SATIN, 'c8ccd0'); pipe(b, [(-.1, .3, 0), (-.15, .28, .02)], .009, 8, 'plain', '1a1b1c')
    if lv > 2: spring(b, -.1, .02, .34, -.13, .04, .009, 7, '2a62b0'); pipe(b, [(-.1, -.02, -.13), (-.1, .38, -.13)], .022, 16, CHROME, CHR); [pipe(b, [(-.02, -.06, z), (-.7, .02, z * .3)], .026, 14, SATIN, 'c8ccd0') for z in (.22, -.22)]; [soft(b, (-.02, -.06, z), (.035, .035, .035), .8, SATIN, YEL, 16) for z in (.22, -.22)]
LVL = {f.__name__[2:]: f for f in (l_ram, l_bull, l_winch, l_flame, l_scoop, l_super, l_skull, l_plate, l_heavy, l_step, l_saw, l_exh, l_tank, l_snork, l_grid, l_cage, l_gridf, l_rack, l_gun, l_auto, l_mini, l_rocket, l_lights, l_loud, l_solar, l_tent, l_spare, l_spoil, l_nitro, l_blade, l_spike, l_chain, l_lift)}
ALL = [ram, bull, winch, flame, scoop, superc, skull, plate, heavy, step, saw, exh, tank, snork, grid, cage, gridf, rackr, gun, auto_, mini, rocket, lights, loud, solar, tent, sparew, spoil, nitro, blade, spike, chainw, lift]
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear()
    if 'lv' in a:      # ступени II и III, набор kit37
        for LV in (2, 3): [(f(), print('OK', f.__name__, LV, len(kit.OUT[-1][1].p), 'NAN' if not np.isfinite(kit.OUT[-1][1].p).all() else '')) for f in ALL if 'only' not in a or f.__name__ in a]; wheel('hd_wheel_mud%d' % LV, .31, (.27, .3)[LV - 2], 'dark', (22, 18)[LV - 2], (.03, .042)[LV - 2], (.58, .54)[LV - 2]) if 'only' not in a else None
        bake_and_save(a[0], 'fast' in a, own=True); sys.exit()
    for f in ALL: f(); print('OK', f.__name__, len(kit.OUT[-1][1].p))
    import motor
    for k in range(4): b = B(); motor.mot(b, k); b.meta = dict(noground=1); b.done('u_mot%d' % k)
    wheel('hd_wheel_mud', .31, .235, 'dark', 26, .022, .6); bake_and_save(a[0], 'fast' in a, own=True)
