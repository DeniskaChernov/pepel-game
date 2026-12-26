# Фасады (x_*, набор kit40) и уличная мебель (kit41): остановки, фонари, скамьи, урны, парковки, гаражный ряд.
# Фасадное висит на плоскости z=0 и смотрит в +z; крышное стоит на y=0. Расставляет js/facade.js
# blender -b --factory-startup -P tools/blender/facade.py -- папка x|street [fast]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
import rooms
from buildings import text
FAC, STR = {}, {}
def x(f):
    def run(): b = B(); f(b); b.meta = dict(noground=1); b.done('x_' + f.__name__); return b
    FAC[f.__name__] = run; return f
def st(name, **m):
    def deco(f):
        def run(): b = B(); f(b); b.meta = m; b.done(name); return b
        STR[name] = run; return f
    return deco
# ---------- фасад ----------
@x
def ac(b): bx(b, (-.42, -.28, .06), (.42, .28, .36), SATIN, 'd8dad4', .02); pipe(b, [(cos(a) * .2 - .12, sin(a) * .2, .37) for a in np.linspace(0, T2, 24, endpoint=False)], .012, 7, SATIN, '8a8e90', cl=True); [pipe(b, [(-.12 + cos(a) * .19, sin(a) * .19, .366), (-.12 - cos(a) * .19, -sin(a) * .19, .366)], .004, 5, SATIN, '8a8e90') for a in np.linspace(0, pi, 6)[:-1]]; [bx(b, (.14, -.2 + k * .05, .36), (.38, -.18 + k * .05, .37), 'plain', '3a3c3e', 0) for k in range(9)]; [bx(b, (s * .3 - .02, -.34, 0), (s * .3 + .02, -.28, .38), 'rust', '5a5c5e', .004) for s in (-1, 1)]; pipe(b, [(.42, -.1, .12), (.52, -.12, .08), (.5, .4, .03)], .016, 7, 'plain', 'e0ddd0', sm=1); pipe(b, [(-.3, -.28, .2), (-.32, -.9, .03)], .008, 6, 'plain', 'c8c4b4')
@x
def dish(b): pipe(b, [(0, 0, 0), (0, 0, .2), (0, .1, .26)], .018, 8, SATIN, '6a6e72', sm=1); smooth_dir(b, (0, .12, .28), (.35, .45, 1), [(0, 0), (.12, .015), (.26, .07), (.34, .13), (.35, .13), (.26, .085), (.1, .022)], SATIN, 'd8dad4', 34); pipe(b, [(.0, -.1, .4), (.14, .26, .72)], .009, 6, SATIN, '6a6e72'); soft(b, (.15, .28, .72), (.035, .035, .05), .5, 'plain', '3a3c3e', 10)
@x
def downpipe(b): pipe(b, [(0, 2.9, .22), (0, 2.75, .2), (0, 2.6, .07), (0, .3, .07), (0, .14, .1), (0, .08, .26)], .05, 12, SATIN, '8a8e90', sm=1); [pipe(b, [(-.06, y, .0), (-.058, y, .1), (0, y, .125), (.058, y, .1), (.06, y, .0)], .008, 6, 'rust', '5a5c5e', sm=1) for y in (.6, 1.5, 2.4)]; lathe(b, 0, 2.86, .22, [(.05, 0), (.1, .1), (.105, .16), (.09, .16)], SATIN, '8a8e90', 18)
@x
def doorlamp(b): bx(b, (-.05, -.08, 0), (.05, .08, .02), 'rust', '2a2c2e', .006); pipe(b, [(0, .02, .02), (0, .1, .12), (0, .08, .24), (0, .02, .27)], .011, 7, 'rust', '2a2c2e', sm=2); lathe(b, 0, -.13, .27, [(.13, 0), (.12, .03), (.03, .13), (.02, .16), (0, .165)], 'rust', '2a4a3a', 24); soft(b, (0, -.11, .27), (.035, .05, .035), .9, LAMP, 'ffdca0', 12)
@x
def flowerbox(b): bx(b, (-.5, -.12, .02), (.5, .08, .24), PL, '7a5636', .01); [bx(b, (s * .38 - .015, -.24, 0), (s * .38 + .015, -.12, .2), 'rust', '2a2c2e', .004) for s in (-1, 1)]; [([pipe(b, [(x_, .08, .13), (x_ + dx, .16 + h, .13 + dz)], .004, 4, 'plain', '4a7a3a')], soft(b, (x_ + dx, .17 + h, .13 + dz), (.035, .028, .035), .9, 'fabric', c, 8)) for x_, dx, dz, h, c in [(R.uniform(-.45, .45), R.uniform(-.05, .05), R.uniform(-.07, .1), R.uniform(0, .08), R.choice(('c83a2a', 'd8b040', 'd87a9a', 'e8e4d8', 'c83a2a'))) for _ in range(20)]]; [soft(b, (x_, .1, .13), (.07, .05, .08), .8, 'fabric', '4a6a34', 8) for x_ in np.linspace(-.42, .42, 7)]
@x
def awning(b): W_ = .8; [surf(b, lambda u, v, i=i: (-W_ + W_ * 2 / 8 * (i + u), .1 - .36 * v - .02 * np.sin(v * pi), .02 + .8 * v), (0, .5, 1), np.linspace(0, 1, 6), 'fabric', ('b83a2e', 'e8e0cc')[i % 2], (0, 1, .4), hem=.004, both=True) for i in range(8)]; [surf(b, lambda u, v, i=i: (-W_ + W_ * 2 / 8 * (i + u), -.26 - v * (.07 + .05 * np.sin(u * pi)), .82 + 0 * u), np.linspace(0, 1, 7), (0, 1), 'fabric', ('a83428', 'd8d0bc')[i % 2], (0, 0, 1), hem=.003, both=True) for i in range(8)]; [pipe(b, [(s * W_ * .96, -.42, .02), (s * W_ * .96, -.25, .8)], .012, 7, SATIN, '3a3c3e') for s in (-1, 1)]
@x
def laundry(b):
    for s in (-1, 1): pipe(b, [(s * .9, 0, 0), (s * .9, 0, .7)], .014, 7, 'rust', '5a5c5e')
    for z in (.3, .62):
        pipe(b, [(-.9, 0, z), (0, -.04, z), (.9, 0, z)], .003, 4, 'plain', 'd8d4c8', sm=1); x0 = -.8
        while x0 < .62: w = R.uniform(.16, .32); h = R.uniform(.28, .55); c = R.choice(('d8d4c8', '8a3a34', '4a6a8a', 'c8a860', '5a6a4a', 'e0dcd0')); surf(b, lambda u, v, x0=x0, w=w, h=h, z=z: (x0 + w * u, -.03 - h * v, z + .03 * np.sin(u * 6 + v * 4) * v), np.linspace(0, 1, 8), np.linspace(0, 1, 8), 'fabric', c, (0, 0, 1), hem=.003, both=True); x0 += w + .05
@x
def ivy(b):
    for t in range(7):
        P = [A(R.uniform(-.9, .9), 0, .02)]
        for k in range(9): P.append(P[-1] + A(R.uniform(-.2, .2), R.uniform(.16, .36), R.uniform(-.004, .01)))
        pipe(b, P, .009, 5, 'bark', '5a4a34')
        for p in P[1:]:
            for _ in range(13): q_ = p + A(R.uniform(-.24, .24), R.uniform(-.2, .16), R.uniform(.01, .07)); L_ = R.uniform(.05, .1); a = R.uniform(-.6, .6); c = np.array(C('4a7034')) * R.uniform(.6, 1.35); V = [q_ + A(cos(t2 + a) * L_ * r, sin(t2 + a) * L_ * r, .012 * (1 - r)) for t2, r in ((1.57, 1), (2.6, .75), (3.6, .8), (4.7, 1.1), (5.8, .8), (6.8, .75))]; b.add([q_ + A(0, 0, .015)] + V, [(0, .3, 1)] * 7, [(0, 0)] * 7, [(0, i + 1, (i + 1) % 6 + 1) for i in range(6)], 'plain', tuple(np.minimum(c, 1)))
@x
def boards(b): [(lambda t, y, w: (b.at(0, y, .03 + .02 * (t > 0), 0, 1, 0, t).__enter__(), bx(b, (-w, -.08, 0), (w, .08, .03), PL, R.choice(('8a6a48', '9a7a54', '7a5c3e')), .006), [bolt(b, s * (w - .07), dy, .031, .01, 0, 90, '6a6c6e') for s in (-1, 1) for dy in (-.03, .03)]))(t, y, w) if 0 else None for t, y, w in ()]; [plank_(b, t, y, w) for t, y, w in ((4, -.34, .78), (-6, -.08, .8), (9, .2, .76), (-3, .46, .74), (52, .05, .85))]
def plank_(b, t, y, w):
    with b.at(0, y, .02 + (.032 if t > 40 else 0), 0, 1, 0, t): bx(b, (-w, -.075, 0), (w, .075, .03), PL, R.choice(('8a6a48', '9a7a54', '7a5c3e')), .006); [bolt(b, s * (w - .07), dy, .031, .009, 0, 90, '6a6c6e') for s in (-1, 1) for dy in (-.03, .03)]
@x
def bars(b): w, h = .62, .62; [pipe(b, [(x_, -h, .07), (x_, h, .07)], .011, 7, 'rust', '2c2e30') for x_ in np.linspace(-w, w, 8)]; [pipe(b, [(-w, y, .07), (w, y, .07)], .012, 7, 'rust', '2c2e30') for y in (-h, 0, h)]; [pipe(b, [(s * w, y, 0), (s * w, y, .07)], .012, 7, 'rust', '2c2e30') for s in (-1, 1) for y in (-h, h)]; [pipe(b, [(x_ + cos(a) * .06, sin(a) * .06, .07) for a in np.linspace(0, T2, 14, endpoint=False)], .007, 6, 'rust', '2c2e30', cl=True) for x_ in np.linspace(-w, w, 8)[1::2]]
def shut(name, col):
    def f(b): [(bx(b, (s * .78 - .2, -.62, .01), (s * .78 + .2, .62, .045), PL, col, .008), [bx(b, (s * .78 - .16, -.56 + k * .07, .045), (s * .78 + .16, -.52 + k * .07, .055), PL, tuple(np.array(C(col)) * .85), .003) for k in range(16)], [bx(b, (s * .57 - .03, y, .04), (s * .57 + .05, y + .03, .052), 'rust', '2a2c2e', .003) for y in (-.45, .4)]) for s in (-1, 1)]
    f.__name__ = name; x(f)
shut('shutter1', '3a6a5a'); shut('shutter2', '8a4a34'); shut('shutter3', '4a6a8a')
@x
def meter(b): bx(b, (-.18, -.24, 0), (.18, .24, .13), SATIN, '8a9088', .01); bx(b, (-.1, .02, .13), (.1, .16, .135), GLASS, '2a2c2e', .004); bx(b, (-.12, -.16, .13), (.0, -.05, .134), 'plain', 'd8b040', .001); pipe(b, [(-.08, .24, .05), (-.08, 1.3, .04)], .014, 7, SATIN, '6a6e72'); pipe(b, [(.06, .24, .05), (.06, .5, .04), (.7, .56, .04), (.72, 1.3, .04)], .009, 6, 'plain', '1c1c1e', sm=1); pipe(b, [(0, -.24, .05), (0, -1.1, .04)], .014, 7, SATIN, '6a6e72')
@x
def cam(b): bx(b, (-.05, -.06, 0), (.05, .06, .02), SATIN, 'd8dad4', .004); pipe(b, [(0, 0, .02), (0, .04, .16)], .012, 7, SATIN, 'a8acb0'); bx(b, (-.045, -.02, .1), (.045, .07, .36), SATIN, 'd8dad4', .012); disc(b, 0, .025, .36, [(.034, 0), (.03, .012), (0, .013)], GLASS, '14161a', 14); soft(b, (.03, .055, .365), (.006, .006, .005), 1, RED, 'ff3020', 8)
@x
def vent(b): bx(b, (-.22, -.16, 0), (.22, .16, .08), SATIN, 'a8a89c', .01); [bx(b, (-.18, -.12 + k * .05, .08), (.18, -.095 + k * .05, .1), SATIN, '7a7a70', .002) for k in range(5)]; surf(b, lambda u, v: (u * .16 + .03 * np.sin(v * 9), -.18 - .9 * v, .006 + 0 * u), np.linspace(-1, 1, 6), np.linspace(0, 1, 8), 'rust', '3a3028', (0, 0, 1), hem=0) if 0 else None
@x
def ladder(b): [pipe(b, [(s * .22, 0, .14), (s * .22, 3.0, .14), (s * .22, 3.4, .02)], .018, 7, 'rust', '6a5a4a') for s in (-1, 1)]; [pipe(b, [(-.22, .3 + k * .3, .14), (.22, .3 + k * .3, .14)], .012, 6, 'rust', '6a5a4a') for k in range(10)]; [pipe(b, [(s * .22, y, 0), (s * .22, y, .14)], .012, 6, 'rust', '6a5a4a') for s in (-1, 1) for y in (.5, 1.6, 2.7)]
def tag(name, t, size, col, tilt=-4):
    def f(b):
        with b.at(0, 0, .006, 0, 1, 0, tilt): L_ = t.split('|'); [text(b, l, 0, -i * size * 1.25, 0, size, 'plain', col, .002) for i, l in enumerate(L_)]; [surf(b, lambda u, v, x0=x0, y0=y0, h=h: (x0 + u * .012 * (1 - v * .5), y0 - h * v, .001 + 0 * u), (-1, 1), np.linspace(0, 1, 4), 'plain', col, (0, 0, 1), hem=0) for x0, y0, h in [(R.uniform(-.8, .8), -.02, R.uniform(.12, .4)) for _ in range(7)]]
    f.__name__ = name; x(f)
tag('tag1', 'ЖИВЫХ НЕТ', .3, 'a82c20'); tag('tag2', 'НЕ ОТКРЫВАЙ|ОН ВНУТРИ', .22, 'a82c20', 3); tag('tag3', 'ЛЁХА ЖИВ', .34, '2a3a5a', 5); tag('tag4', 'ЕДЫ НЕТ|ПУЛИ ЕСТЬ', .22, '1c1c1e', -2); tag('tag5', 'СЕРЫЙ ЛЕС ВИДИТ', .2, 'd8d4c8', 2); tag('tag6', 'ВЕРА, Я УШЁЛ К РЕКЕ', .17, '2a4a3a', -3); tag('tag7', 'ВОДА ТУТ', .26, '2a6aa0', 2); tag('tag8', 'ВЛАСТЬ ТРУПАМ', .24, 'c8a030', -5)
@x
def bills(b): [(b.at(x_, y, .004 + i * .001, 0, 1, 0, t).__enter__() and None) if 0 else bill_(b, x_, y, i, t, c) for i, (x_, y, t, c) in enumerate([(R.uniform(-.55, .55), R.uniform(-.3, .3), R.uniform(-9, 9), R.choice(('e0dcc8', 'd8c890', 'c8d0c8', 'd8b0a0', 'e8e4d8'))) for _ in range(11)])]
def bill_(b, x_, y, i, t, c):
    with b.at(x_, y, .004 + i * .0012, 0, 1, 0, t): w, h = R.uniform(.09, .15), R.uniform(.12, .2); surf(b, lambda u, v: (u * w, v * h, .012 * np.maximum(0, v * u - .5)), np.linspace(-1, 1, 6), np.linspace(-1, 1, 6), 'plain', c, (0, 0, 1), hem=0); [bx(b, (-w * .75, h * (.6 - k * .28), .0008), (w * R.uniform(.2, .75), h * (.6 - k * .28) + .012, .0014), 'plain', '2a2a2e', 0) for k in range(5)]; R.random() < .5 and bx(b, (-w * .5, -.02, .0008), (w * .5, h * .5, .0012), 'plain', '6a5a4a', 0)
@x
def bags(b): [soft(b, (x_ + R.uniform(-.03, .03), .1 + y * .17, .28 + R.uniform(-.03, .03) + z), (.25, .1, .16), .55, 'fabric', R.choice(('9a8a66', '8a7c5a', 'a89870')), 10, ry=R.uniform(-8, 8)) for y in range(4) for z in (0,) for x_ in np.arange(-.75 + (y % 2) * .24, .76 - (y % 2) * .2, .48)]
@x
def smear(b): [surf(b, lambda u, v, x0=x0, y0=y0, w=w, h=h: (x0 + w * u * (1 - .5 * v) + .03 * np.sin(v * 5), y0 - h * v, .004 + 0 * u), np.linspace(-1, 1, 6), np.linspace(0, 1, 8), 'plain', c, (0, 0, 1), hem=0) for x0, y0, w, h, c in ((0, .2, .09, .9, '4a0d0a'), (.14, .3, .05, .7, '5a120e'), (-.16, .1, .07, 1.0, '3a0a08'), (-.02, .35, .13, .25, '5a120e'))]; [(soft(b, (x_, y, .004), (.045, .05, .003), .9, 'plain', '4a0d0a', 10), [soft(b, (x_ + (k - 1.5) * .024, y + .085 - abs(k - 1.5) * .008, .004), (.009, .04, .003), .8, 'plain', '4a0d0a', 8) for k in range(4)]) for x_, y in ((.36, .3), (.3, .02), (-.4, .24))]
@x
def holes(b): [disc(b, R.gauss(0, .45), R.gauss(0, .3), 0, [(r * 2.2, .001), (r * 1.4, .006), (r, .002), (0, .001)], 'plain', c, 10) for r, c in [(R.uniform(.018, .035), '4a4642') for _ in range(22)]]
@x
def pennant(b): surf(b, lambda u, v: (-.35 + .7 * u, -1.5 * v - .12 * np.abs(u * 2 - 1) * (v > .9), .05 + .05 * np.sin(v * 7 + u * 2)), np.linspace(0, 1, 12), np.linspace(0, 1, 18), 'fabric', lambda p: 'd8c050' if math.hypot(p[0], (p[1] + .6)) < .17 and math.hypot(p[0], p[1] + .6) > .1 else '8a2a24', (0, 0, 1), hem=.004, both=True); pipe(b, [(-.42, .02, .05), (.42, .02, .05)], .014, 7, PL, W2); [pipe(b, [(s * .35, .02, .05), (s * .35, .02, 0)], .01, 6, 'rust', '2a2c2e') for s in (-1, 1)]
@x
def tarp(b): surf(b, lambda u, v: (-1.1 + 2.2 * u, .25 - 1.0 * np.abs(v) ** 1.2 - .1 * np.sin(u * pi) * v, .05 + 1.5 * v), np.linspace(0, 1, 16), np.linspace(0, 1, 12), 'fabric', '4a6a7a', (0, 1, .3), hem=.006, both=True); [pipe(b, [(s * 1.08, -.72, 1.52), (s * 1.1, -2.3, 1.56)], .02, 7, PL, W2) for s in (-1, 1)]
# на крышу
@x
def antenna(b): pipe(b, [(0, 0, 0), (0, 2.2, 0)], .018, 7, SATIN, '6a6e72'); pipe(b, [(-.5, 2.0, 0), (.5, 2.0, 0)], .01, 6, SATIN, '8a8e92'); [pipe(b, [(x_, 2.0, -h), (x_, 2.0, h)], .006, 5, SATIN, '8a8e92') for x_, h in zip(np.linspace(-.48, .48, 9), np.linspace(.42, .2, 9))]; pipe(b, [(0, 1.9, .0), (0, .1, .02)], .005, 5, 'plain', '1c1c1e'); [pipe(b, [(0, 1.3, 0), (cos(a) * .8, 0, sin(a) * .8)], .003, 4, 'rust', '6a6e72') for a in (.4, 2.5, 4.6)]
@x
def flue(b): lathe(b, 0, 0, 0, [(.13, 0), (.1, .05), (.09, .06), (.09, 1.1), (.11, 1.12)], 'rust', '5a5c5e', 18); lathe(b, 0, 1.2, 0, [(.19, 0), (.18, .02), (0, .14)], 'rust', '4a4c4e', 18); [pipe(b, [(cos(a) * .09, 1.1, sin(a) * .09), (cos(a) * .13, 1.21, sin(a) * .13)], .006, 5, 'rust', '4a4c4e') for a in (0, 2.1, 4.2)]
@x
def watertank(b): [cy(b, (sx * .5, 0, sz * .5), (sx * .42, .7, sz * .42), .035, l=SATIN, col='6a6e72', n=8) for sx in (-1, 1) for sz in (-1, 1)]; lathe(b, 0, .7, 0, [(0, 0), (.62, 0), (.64, .03), (.64, .95), (.6, 1.0), (.1, 1.16), (0, 1.17)], SATIN, '4a6a8a', 34); [pipe(b, [(cos(a) * .645, y, sin(a) * .645) for a in np.linspace(0, T2, 30, endpoint=False)], .012, 6, 'rust', '3a3c3e', cl=True) for y in (.9, 1.2, 1.5)]; pipe(b, [(.5, .74, 0), (.5, .1, .1)], .03, 8, 'rust', '6a4a38')
@x
def roofunit(b): bx(b, (-.7, .12, -.45), (.7, .9, .45), SATIN, 'a8aca8', .02); disc(b, -.3, .905, 0, [(.28, 0), (.29, .04), (.25, .05), (.24, .01), (0, .01)], SATIN, '6a6e72', 30, 0, 0); [bx(b, (.06, .2 + k * .08, .45), (.64, .24 + k * .08, .46), 'plain', '3a3c3e', 0) for k in range(8)]; pipe(b, [(.7, .5, 0), (1.1, .5, 0), (1.1, 0, 0)], .12, 12, SATIN, 'b8bcb8', sm=2); [bx(b, (s * .5 - .04, 0, -.4), (s * .5 + .04, .12, .4), SATIN, '4a4c4e', .004) for s in (-1, 1)]
@x
def pigeons(b): [(soft(b, (x_, .1, z), (.05, .055, .09), .9, 'plain', c, 10, ry=a), soft(b, (x_ + sin(a / 57.3) * .08, .18, z + cos(a / 57.3) * .08), (.03, .035, .035), .95, 'plain', c, 8), [pipe(b, [(x_ + s * .02, .06, z), (x_ + s * .02, 0, z)], .004, 4, 'plain', 'a85a3a') for s in (-1, 1)]) for x_, z, a, c in ((-.4, .1, 30, '6a7078'), (-.1, -.1, -60, '8a8e94'), (.25, .1, 100, '5a6068'), (.5, -.05, 10, 'd0d0cc'))]

# ---------- остановки ----------
def bench_(b, x0, x1, y, z, col=W1, leg='rust'): [bx(b, (x0, y, z + k * .1), (x1, y + .035, z + k * .1 + .085), PL, col, .006) for k in range(4)]; [bx(b, (x_ - .03, 0, z + .03), (x_ + .03, y, z + .36), leg if leg != PL else PL, '3a3c3e', .008) for x_ in np.linspace(x0 + .2, x1 - .2, 3)]
def slab(b, w, d, h=.12): bx(b, (-w, 0, -d), (w, h, d), 'concrete', 'b8b4a8', .02); [bx(b, (-w, h - .004, z), (w, h + .002, z + .02), 'concrete', '7a766c', 0) for z in np.linspace(-d, d, 5)[1:-1]]
def plaque(b, x_, y, z, t, col='2a5a8a', w=.36, h=.2): bx(b, (x_ - w, y - h, z - .015), (x_ + w, y + h, z), SATIN, col, .01); text(b, t, x_, y - h * .4, z + .001, h * .8, 'plain', 'f0ece0', .002)
def rubbish(b, P): [(soft(b, (x_, y, z), (.05, .035, .04), .7, 'plain', c, 8) if k else lathe(b, x_, y - .03, z, [(0, 0), (.025, 0), (.025, .09), (.01, .13), (0, .13)], 'plain', c, 10)) for x_, y, z, c, k in P]
@st('busstop', box=[4.4, .3, -.75])
def _stop1(b):      # стеклянная, со световым щитом
    slab(b, 2.3, .95); S_ = '3a4a54'
    for x_ in (-2.0, 0, 2.0): pipe(b, [(x_, .12, -.75), (x_, 2.5, -.75), (x_, 2.62, -.6), (x_, 2.66, .7)], .045, 12, SATIN, S_, sm=1)
    surf(b, lambda u, v: (u * 2.3, 2.7 + .05 * np.sin(v * pi), -.85 + 1.7 * v), np.linspace(-1, 1, 24), np.linspace(0, 1, 10), SATIN, '5a7a88', (0, 1, 0), hem=.05, both=True); bx(b, (-2.32, 2.6, .8), (2.32, 2.86, .88), SATIN, '2a5a8a', .02); text(b, 'ОСТАНОВКА', 0, 2.65, .882, .18, 'plain', 'f0ece0', .003)
    for x0, x1, br in ((-1.95, -.05, 0), (.05, 1.95, 1)):
        surf(b, lambda x_, y: (x_, y, -.76 + 0 * x_), sta(x0, x1, .07), sta(.42, 2.35, .07), GLASS, '5a7a80', (0, 0, 1), (lambda P: np.hypot(P[..., 0] - 1.2, P[..., 1] - 1.6) - .45 - .16 * np.sin(np.arctan2(P[..., 1] - 1.6, P[..., 0] - 1.2) * 7),) if br else (), hem=.006, both=True); [pipe(b, [(x0, y, -.76), (x1, y, -.76)], .016, 8, SATIN, S_) for y in (.42, 2.35)]
    surf(b, lambda z, y: (-2.02 + 0 * z, y, z), (-.7, 0, .5), (.42, 1.4, 2.3), GLASS, '5a7a80', (-1, 0, 0), hem=.006, both=True); bench_(b, -1.6, .3, .5, -.6)
    bx(b, (1.96, .3, -.6), (2.1, 2.2, .6), SATIN, '2c3034', .02); [surf(b, lambda z, y, s=s: (2.03 + s * .075, y, z), np.linspace(-.52, .52, 20), np.linspace(.42, 2.1, 26), LAMP, lambda p: 'e8dcc0' if p[1] < .8 else 'b83a2a' if abs(p[2]) < (2.0 - p[1]) * .4 else '4a7a8a', (s, 0, 0), hem=0) for s in (-1, 1)]
    bx(b, (-.75, 1.1, -.74), (.55, 1.95, -.72) if 0 else (-.25, 1.85, -.72), 'plain', 'e8e4d4', .004); [bx(b, (-.7, 1.75 - k * .07, -.72), (-.3 - .1 * (k % 3), 1.765 - k * .07, -.717), 'plain', '2a2a2e', 0) for k in range(8)]; lathe(b, -1.75, .12, .5, [(0, 0), (.16, 0), (.19, .5), (.2, .52), (.17, .52), (.15, .04)], 'rust', '4a5a4a', 20); rubbish(b, ((.6, .16, .2, 'd8d0b8', 1), (.9, .15, -.1, 'a83a2a', 1), (-.4, .15, .4, '3a5a3a', 0), (-1.5, .15, .2, 'c8a050', 1)))
    pipe(b, [(2.6, 0, .7), (2.6, 2.7, .7)], .035, 10, SATIN, '6a6e72'); plaque(b, 2.6, 2.5, .74, 'А', 'd8b030', .22, .22); plaque(b, 2.6, 2.0, .74, '7 13', '2a5a8a', .22, .13)
@st('busstop2', box=[4.4, .3, -.75])
def _stop2(b):      # бетонная, с мозаикой
    slab(b, 2.35, .95); K = 'c8c0ac'
    f = lambda u, v: (u * 2.2, 2.35 + .5 * np.sin((u * .5 + .5) * pi) - .1 * v, -.9 + 2.0 * v); surf(b, f, np.linspace(-1, 1, 34), np.linspace(0, 1, 9), 'concrete', K, (0, 1, 0), hem=.14, both=True)
    mos = lambda p: ('2a6a8a', '4a9ab0', 'd8a030', 'c8482a', 'e8e0cc', '3a7a4a')[(0 if p[1] < .9 + .25 * math.sin(p[0] * 5) else 1 if p[1] < 1.2 + .2 * math.sin(p[0] * 4 + 1) else 2 if math.hypot(p[0] + .7, p[1] - 1.9) < .34 else 3 if math.hypot(p[0] + .7, p[1] - 1.9) < .5 and int(math.atan2(p[1] - 1.9, p[0] + .7) * 5) % 2 else 5 if abs(p[0] - 1) < (2.2 - p[1]) * .28 else 4)]
    bx(b, (-2.1, .12, -.88), (2.1, 2.42, -.72), 'concrete', K, .02); surf(b, lambda x_, y: (x_, y, -.71 + .004 * np.sign(np.sin(x_ * 80) * np.sin(y * 80))), sta(-2.0, 2.0, .05), sta(.3, 2.35, .05), 'tiles', mos, (0, 0, 1), hem=0); [surf(b, lambda z, y, s=s: (s * 2.1 + s * .06 * np.sin(z * 0), y, z), sta(-.85, .6 if s < 0 else .1, .2), sta(.12, 2.4, .3), 'concrete', K, (s, 0, 0), hem=.14, both=True) for s in (-1, 1)]
    [bx(b, (x_ - .15, .12, -.6), (x_ + .15, .5, -.25), 'concrete', K, .02) for x_ in (-1.4, 0, 1.4)]; [bx(b, (-1.7, .5, -.64 + k * .11), (1.7, .54, -.54 + k * .11), PL, W1, .008) for k in range(4)]; text(b, 'СЕВЕРНАЯ', 0, 2.5, 1.12, .24, 'plain', 'b83a2a', .02); rubbish(b, ((1.2, .16, .3, 'd8d0b8', 1), (-1.0, .15, .5, '6a4a2a', 0), (.3, .15, .1, '3a5a3a', 0)))
@st('busstop3', box=[4.4, .3, -.75])
def _stop3(b):      # деревянная, с крышей на два ската
    slab(b, 2.2, .9, .08); [bx(b, (sx * 1.9 - .06, .08, z - .06), (sx * 1.9 + .06, 2.3, z + .06), PL, W2, .01) for sx in (-1, 1) for z in (-.7, .7)]; [bx(b, (-1.9, .3 + k * .17, -.74 + R.uniform(-.008, .008)), (1.9, .46 + k * .17, -.7), PL, R.choice((W1, W3, '8a6a4a')), .006) for k in range(11) if k != 6]; [bx(b, (s * 1.93 - .02, .3 + k * .17, -.7), (s * 1.93 + .02, .46 + k * .17, .2), PL, R.choice((W1, '8a6a4a')), .006) for s in (-1, 1) for k in range(6)]
    for s in (-1, 1):
        for k in range(7): y = 2.28 + (6 - k) * .095; z = s * (.06 + k * .155); [bx(b, (x_, y, z - .09), (x_ + .29, y + .035, z + .09), PL, R.choice(('6a5a48', '5a4c3e', '7a6a54')), .006) for x_ in np.arange(-2.2, 2.0, .3)]
    [surf(b, lambda u, v, s=s: (u * 2.18, 2.87 - .62 * v, s * 1.05 * v), (-1, 0, 1), np.linspace(0, 1, 4), 'tar', '6a6258', (0, 1, s * .5), hem=0, both=True) for s in (-1, 1)]
    bx(b, (-2.2, 2.24, -.04), (2.2, 2.34, .04), PL, W2, .01); bench_(b, -1.6, 1.6, .46, -.6, W1, PL); bx(b, (-.7, 2.02, .72), (.7, 2.3, .76), PL, '5a6a5a', .01); text(b, 'ДАЧНАЯ', 0, 2.08, .762, .17, 'plain', 'e8dcc0', .004); lathe(b, 1.6, .08, .45, [(0, 0), (.14, 0), (.17, .24), (.15, .24)], 'rust', '6a6e72', 18); [pipe(b, [(1.6 + dx, .3, .45 + dz), (1.6 + dx * 2, .5, .45 + dz * 2)], .006, 4, 'plain', '4a7a3a') for dx, dz in ((.04, .02), (-.05, .03), (.0, -.06), (.06, -.04))]; [soft(b, (1.6 + dx, .5, .45 + dz), (.035, .03, .035), .9, 'fabric', c, 8) for dx, dz, c in ((.08, .04, 'c83a2a'), (-.1, .06, 'd8b040'), (0, -.12, 'e8e4d8'), (.12, -.08, 'd87a9a'))]
@st('tramstop', box=[3.9, 1.8])
def _tram(b):
    slab(b, 1.95, .9); R_ = 'a82c22'; [cy(b, (sx * 1.7, .12, z), (sx * 1.7, 2.45, z), .05, l=SATIN, col=R_, n=14) for sx in (-1, 1) for z in (-.65, .65)]; [pipe(b, [(sx * 1.7, 2.1, .65), (sx * 1.45, 2.4, .65)], .02, 7, SATIN, R_) for sx in (-1, 1)]; surf(b, lambda u, v: (u * 1.95, 2.45 + .16 * np.cos(v * pi / 2) , -.9 + 1.85 * v), np.linspace(-1, 1, 20), np.linspace(0, 1, 12), SATIN, 'e0dccc', (0, 1, 0), hem=.05, both=True); bx(b, (-1.95, 2.34, .9), (1.95, 2.64, .97), SATIN, R_, .02); text(b, 'ТРАМВАЙ 13', 0, 2.41, .972, .2, 'plain', 'f0ece0', .003)
    surf(b, lambda x_, y: (x_, y, -.66 + 0 * x_), sta(-1.65, .1, .1), sta(.45, 2.2, .1), GLASS, '5a7a80', (0, 0, 1), hem=.006, both=True); [pipe(b, [(-1.65, y, -.66), (.1, y, -.66)], .014, 8, SATIN, R_) for y in (.45, 2.2)]; bx(b, (.25, .9, -.7), (1.6, 2.15, -.64), SATIN, 'd8dad4', .012); text(b, 'МАРШРУТ', .92, 2.0, -.636, .09, 'plain', '1c1c1e', .002); pipe(b, [(.38, 1.82 - k * .16, -.632) if 0 else (.4 + .26 * (k % 2) + .1 * k, 1.8 - k * .14, -.63) for k in range(6)], .008, 6, 'plain', R_); [disc(b, .4 + .26 * (k % 2) + .1 * k, 1.8 - k * .14, -.632, [(.022, 0), (.018, .008), (0, .009)], 'plain', 'f0ece0', 12) for k in range(6)]; bench_(b, -1.45, -.05, .5, -.5); lathe(b, 1.35, .12, .3, [(0, 0), (.17, 0), (.19, .55), (.2, .58), (.17, .58), (.15, .04)], 'rust', '4a5a4a', 20); bx(b, (-1.6, 2.2, .2), (-1.2, 2.4, .3), 'plain', '141618', .02); text(b, '13', -1.4, 2.24, .302, .12, LAMP, 'ff9a30', .003); rubbish(b, ((.5, .16, .3, 'd8d0b8', 1), (.1, .15, -.2, '3a5a3a', 0)))
# ---------- фонари: у каждого города свои ----------
@st('lamp2', r=.16, light=[0, 5.8, 1.5])
def _lamp2(b): lathe(b, 0, 0, 0, [(.2, 0), (.2, .3), (.13, .42), (.09, .5), (.075, 5.6), (.0, 5.62)], 'concrete', 'b0aa9c', 14); pipe(b, [(0, 5.3, 0), (0, 5.75, .3), (0, 5.9, 1.4)], .04, 10, SATIN, '6a6e72', sm=2); soft(b, (0, 5.9, 1.55), (.13, .07, .34), .6, SATIN, '7a7e82', 16); soft(b, (0, 5.85, 1.58), (.1, .05, .24), .7, LAMP, 'ffe6b0', 14); bx(b, (-.07, .9, .09), (.07, 1.25, .1), SATIN, '4a4c4e', .004); surf(b, lambda u, v: (.2 * u, 1.8 + .5 * v, .1 + .01 * np.sin(u * 5)), np.linspace(-1, 1, 6), (0, 1), 'plain', 'd8d0b8', (0, 0, 1), hem=0, both=True)
@st('lamp3', r=.16, light=[0, 5.1, 1.0])
def _lamp3(b): cy(b, (0, 0, 0), (0, 5.6, 0), .13, .09, 'bark', '8a7456', 14); pipe(b, [(0, 5.2, 0), (0, 5.45, .5), (0, 5.35, 1.0)], .022, 8, 'rust', '3a3c3e', sm=2); lathe(b, 0, 5.1, 1.0, [(.26, 0), (.25, .03), (.06, .16), (.04, .25), (0, .26)], SATIN, '3a5a4a', 24); soft(b, (0, 5.1, 1.0), (.06, .09, .06), .9, LAMP, 'ffd890', 12); bx(b, (-.4, 5.3, -.04), (.4, 5.4, .04), PL, W2, .01); [lathe(b, s * .32, 5.4, 0, [(.03, 0), (.04, .05), (.025, .09), (.035, .12), (0, .13)], 'plain', 'd8d4c8', 12) for s in (-1, 1)]; [pipe(b, [(.12 * s, .4 + k * .35, .06), (.2 * s, .42 + k * .35, .08)], .008, 5, 'rust', '4a4c4e') for k, s in enumerate((1, -1, 1, -1))]
@st('lamp4', r=.16, light=[0, 4.6, .7])
def _lamp4(b): K = '1f2a28'; lathe(b, 0, 0, 0, [(.24, 0), (.24, .12), (.18, .18), (.2, .3), (.12, .5), (.08, .7), (.07, 1.2), (.1, 1.26), (.07, 1.32), (.05, 3.9), (.09, 3.98), (.05, 4.06), (.04, 4.5), (0, 4.52)], 'rust', K, 24); [(pipe(b, [(0, 4.1, 0), (0, 4.45, s * .35), (0, 4.3, s * .62), (0, 4.42, s * .7)], .024, 9, 'rust', K, sm=2), lathe(b, 0, 4.42, s * .7, [(.05, 0), (.1, .06), (.17, .34), (.18, .36), (.03, .52), (0, .6)], 'rust', K, 18), soft(b, (0, 4.6, s * .7), (.12, .14, .12), .8, LAMP, 'ffe0a0', 16)) for s in (-1, 1)]; [pipe(b, [(cos(a) * .2, .12, sin(a) * .2), (cos(a) * .14, .5, sin(a) * .14)], .016, 7, 'rust', K) for a in np.linspace(0, T2, 9)[:-1]]
# ---------- скамьи и урны ----------
@st('bench2', r=.55)
def _bench2(b): [(bx(b, (s * .62 - .09, 0, -.22), (s * .62 + .09, .4, .24), 'concrete', 'a8a498', .02), pipe(b, [(s * .62, .4, -.16), (s * .62, .86, -.28)], .024, 8, 'rust', '2a2c2e')) for s in (-1, 1)]; [bx(b, (-.82, .4, -.2 + k * .11), (.82, .44, -.11 + k * .11), PL, W1, .008) for k in range(4)]; [bx(b, (-.82, .56 + k * .14, -.24 - k * .035), (.82, .66 + k * .14, -.21 - k * .035), PL, W3, .008) for k in range(2)]
@st('bench3', r=.55)
def _bench3(b): K = '24302c'; [(pipe(b, [(s * .7, 0, .22), (s * .72, .2, .2), (s * .7, .42, .24), (s * .74, .62, .2), (s * .72, .64, -.1), (s * .7, .9, -.26)], .022, 9, 'rust', K, sm=2), pipe(b, [(s * .7, .42, .24), (s * .7, .4, -.14), (s * .7, 0, -.24)], .022, 9, 'rust', K, sm=1)) for s in (-1, 1)]; [bx(b, (-.78, .42, -.14 + k * .095), (.78, .45, -.065 + k * .095), PL, '7a4a30', .008) for k in range(4)]; [bx(b, (-.78, .54 + k * .11, -.17 - k * .035), (.78, .62 + k * .11, -.145 - k * .035), PL, '7a4a30', .008) for k in range(4)]
@st('bin2')
def _bin2(b): lathe(b, 0, 0, 0, [(.1, 0), (.12, .06), (.16, .1), (.24, .2), (.27, .5), (.3, .66), (.27, .68), (.24, .5), (.2, .2)], 'concrete', 'b0aa9c', 24); [soft(b, (R.uniform(-.14, .14), .62, R.uniform(-.14, .14)), (.09, .07, .09), .7, 'plain', c, 8) for c in ('d8d0b8', 'a83a2a', '3a5a7a', 'c8a050', '2a2a2e')]
@st('bin3')
def _bin3(b): [pipe(b, [(s * .24, 0, 0), (s * .24, .8, 0)], .016, 8, SATIN, '3a4a44') for s in (-1, 1)]; lathe(b, 0, .2, 0, [(0, 0), (.17, 0), (.2, .5), (.21, .52), (.18, .52), (.16, .04)], SATIN, '4a6a54', 24); pipe(b, [(cos(a) * .2, .72, sin(a) * .2) for a in np.linspace(0, T2, 26, endpoint=False)], .012, 7, SATIN, '3a4a44', cl=True); [soft(b, (R.uniform(-.1, .1), .7, R.uniform(-.1, .1)), (.08, .06, .08), .7, 'plain', c, 8) for c in ('d8d0b8', 'c8a050', '6a2a3a')]
# ---------- парковки ----------
def pk(b, k):
    surf(b, lambda x_, z: (x_, .02 + .006 * np.sin(x_ * 3) * np.sin(z * 2.4), z), np.linspace(-3.25, 3.25, 40), np.linspace(-3, 3, 38), 'asphalt', 'b0b0b0', (0, 1, 0), hem=.03); [bx(b, (x_ - .06, .02, -2.85), (x_ + .06, .034, 2.85), 'plain', 'd8d4c8', .002) for x_ in (-3.1, 0, 3.1)]; bx(b, (-3.1, .02, -2.9), (3.1, .034, -2.78), 'plain', 'd8d4c8', .002)
    for x_ in (-1.55, 1.55): bx(b, (x_ - .85, .02, -2.55), (x_ + .85, .14, -2.38), 'concrete', 'c8b040', .03); [bx(b, (x_ - .85 + i * .34, .022, -2.553), (x_ - .7 + i * .34, .143, -2.376), 'plain', '1c1c1e', .02) for i in range(5)]; soft(b, (x_ + .2, .03, .2), (.36, .006, .28), .9, 'plain', '14120f', 14); text(b, 'Р', x_, 0, 0, 0, 'plain', 'd8d4c8') if 0 else None
    pipe(b, [(-3.05, 0, -2.85), (-3.05, 2.4, -2.85)], .035, 10, SATIN, '6a6e72'); plaque(b, -3.05, 2.15, -2.81, 'P', '2a5aa0', .24, .26); tire_(b, 2.95, .1, -2.75, .3, .2, 0, 0, 90); lathe(b, 2.95, .2, -2.75, [(0, 0), (.12, 0), (.12, .4), (.05, .44), (0, .44)], SATIN, 'b83428', 20); [lathe(b, x_, .02, z, [(.17, 0), (.17, .02), (.12, .03), (.03, .5), (0, .5)], 'plain', 'd8602a', 20) or lathe(b, x_, .24, z, [(.083, 0), (.062, .1)], 'plain', 'f0ece0', 18) for x_, z in ((-2.9, 2.8), (2.9, 2.85))]
    if k > 1:
        K = '4a5a64'; [(cy(b, (x_, 0, z), (x_, 2.55 + (.35 if z < 0 else 0), z), .06, l=SATIN, col=K, n=12), bx(b, (x_ - .14, 0, z - .14), (x_ + .14, .04, z + .14), SATIN, K, .006), pipe(b, [(x_, 2.1, z), (x_, 2.6 + (.2 if z < 0 else 0), z * .72)], .03, 8, SATIN, K)) for x_ in (-3.1, 0, 3.1) for z in (-2.6, 2.4)]; surf(b, lambda u, v: (u * 3.4, 2.98 - .42 * v + .025 * np.abs(np.sin(u * 40)), -3.0 + 6.0 * v), np.linspace(-1, 1, 121), np.linspace(0, 1, 7), SATIN, '6a8a94', (0, 1, 0), hem=.03, both=True); [bx(b, (-3.3, 2.86 - .42 * v, -3.0 + 6.0 * v - .04), (3.3, 2.95 - .42 * v, -3.0 + 6.0 * v + .04), SATIN, K, .008) for v in (.08, .5, .92)]; [(bx(b, (x_ - .3, 2.62, -.1), (x_ + .3, 2.68, .1), SATIN, 'd8dad4', .008), bx(b, (x_ - .26, 2.605, -.06), (x_ + .26, 2.625, .06), LAMP, 'eaf2ff', .004)) for x_ in (-1.55, 1.55)]
    if k > 2:
        [bx(b, (s * 3.2 - .03, .1 + i * .3, -2.6), (s * 3.2 + .03, .36 + i * .3, 1.2), PL, W1, .006) for s in (-1, 1) for i in range(4)]
        with b.at(-2.2, 0, -2.75): rackjunk_(b)
        with b.at(2.0, 0, -2.78): bx(b, (-.6, .02, 0), (.6, .9, .5), SATIN, 'a82c22', .015); [drawer(b, -.58, .58, y, y + .2, .5, 'b83a2e', 'd8dad4') for y in (.06, .28, .5, .7)]; bx(b, (-.64, .9, -.02), (.64, .95, .54), SATIN, '3a3c3e', .01)
        bx(b, (-.16, .1, -2.75), (.16, 1.5, -2.5), SATIN, '3a5a7a', .03); bx(b, (-.1, 1.1, -2.5), (.1, 1.35, -2.49), LAMP, '7ad8a0', .004); pipe(b, [(.1, .9, -2.5), (.4, .5, -2.3), (.5, .15, -1.9), (.3, .06, -1.5)], .02, 8, 'plain', '1c1c1e', sm=2)
def rackjunk_(b): [pipe(b, [(sx_ * .7, 0, z), (sx_ * .7, 1.5, z)], .02, 7, SATIN, '3a5a7a') for sx_ in (-1, 1) for z in (.04, .46)]; [pipe(b, [(-.7, y, z), (.7, y, z)], .016, 7, SATIN, '3a5a7a') for y in (.2, .85) for z in (.08, .42)]; [tire_(b, x_, y + .3, .25, .3, .2, 0) for y in (.24, .89) for x_ in (-.5, -.24, .02, .28, .54)]
for k_, n_ in ((1, 'parking'), (2, 'parking2'), (3, 'parking3')): st(n_, flat=1, box=[6.4, 6])(lambda b, k_=k_: pk(b, k_))
@st('garages')
def _garages(b):
    for i, (c, r_, op, lab) in enumerate((('6a8a9a', '7a9aa8', 0, 'ТУТ НИЧЕГО НЕТ'), ('a85a3a', '9a6a4a', 1, ''), ('4a6a4a', '5a7a58', 0, 'НЕ КУРИТЬ'))):
        x0 = -4.8 + i * 3.2; x1 = x0 + 3.15; cx = (x0 + x1) / 2; bx(b, (x0, 0, -2.6), (x1, .08, 2.6), 'concrete', 'a8a498', .01); wall = lambda P, Q, o: surf(b, lambda u, y: (P[0] + (Q[0] - P[0]) * u + o[0] * .018 * np.sin(u * 110), y, P[1] + (Q[1] - P[1]) * u + o[2] * .018 * np.sin(u * 110)), np.linspace(0, 1, 90), (.08, 1.1, 2.15), SATIN, c, o, hem=.01, both=True)
        wall((x0, -2.6), (x1, -2.6), (0, 0, -1)); wall((x0, -2.6), (x0, 2.6), (-1, 0, 0)); wall((x1, -2.6), (x1, 2.6), (1, 0, 0)); surf(b, lambda u, v: (x0 - .04 + (3.23) * u, 2.14 + .36 * (1 - np.abs(u * 2 - 1)), -2.7 + 5.4 * v + 0 * u), np.linspace(0, 1, 25), np.linspace(0, 1, 60), SATIN, r_, (0, 1, 0), hem=.02, both=True); bx(b, (x0, 2.0, 2.52), (x1, 2.2, 2.62), SATIN, c, .01); [bx(b, (x_ - .06, .08, 2.5), (x_ + .06, 2.1, 2.62), SATIN, r_, .01) for x_ in (x0 + .07, x1 - .07)]
        for s in (-1, 1):
            a = (74 if s < 0 else -62) if op else 0; hx = cx + s * 1.44
            with b.at(hx, 0, 2.58, a * 1): w = 1.42; bx(b, (min(0, -s * w), .12, -.03), (max(0, -s * w), 1.98, .03), SATIN, c, .01); [bx(b, (min(0, -s * w) + .06, y, .03), (max(0, -s * w) - .06, y + .05, .05), SATIN, r_, .004) for y in (.3, 1.05, 1.8)]; [bx(b, (-s * .03 - .03, y, -.04), (-s * .03 + .03, y + .14, .06), 'rust', '3a3c3e', .006) for y in (.35, 1.6)]
        if not op: bx(b, (cx - .1, .98, 2.62), (cx + .1, 1.06, 2.66), 'rust', '4a4c4e', .006); soft(b, (cx, .92, 2.67), (.05, .06, .025), .5, SATIN, 'c8a040', 12); text(b, lab, cx, 1.45, 2.64, .15, 'plain', 'e0dccc', .003)
        else:
            tire_(b, cx + .9, .3, -1.6, .3, .2, 0); tire_(b, cx + .7, .3, -1.7, .3, .2, 0)
            with b.at(cx - .4, 0, -2.45): bx(b, (-.8, .78, 0), (.8, .84, .6), PL, W3, .01); [bx(b, (s * .7 - .04, 0, .05), (s * .7 + .04, .78, .5), PL, W2, .006) for s in (-1, 1)]; bx(b, (-.6, .84, .1), (-.2, 1.1, .4), 'rust', '7a2a20', .01); [pipe(b, [(.1 + i * .12, .86, .2), (.14 + i * .12, .86, .42)], .01, 7, SATIN, '9a9ea2') for i in range(4)]
            with b.at(cx, 1.5, -2.55): rooms_tools(b)
    [soft(b, (x_, .05, z), (.2, .1, .16), .7, 'gravel', '9a948a', 8) for x_, z in ((-4.4, 2.9), (1.8, 3.0), (4.6, 2.8))]; pipe(b, [(3.4, .02, 2.9), (3.5, .5, 3.0), (3.3, .9, 3.1)], .012, 5, 'plain', '5a7a3a', sm=1); tire_(b, 2.1, .1, 3.2, .3, .2, 0, 0, 90)
def rooms_tools(b): bx(b, (-.5, -.3, 0), (.5, .3, .02), PL, W3, .006); [pipe(b, [(x_, -.2, .03), (x_, .12, .03)], .01, 7, SATIN, '9a9ea2') for x_ in (-.4, -.3, -.2)]; [(cy(b, (x_, -.15, .03), (x_, .12, .03), .012, l=PL, col='b8743a', n=8), bx(b, (x_ - .05, .1, .02), (x_ + .05, .15, .05), SATIN, '5a5e62', .004)) for x_ in (0, .15)]; bx(b, (.25, -.1, .02), (.46, .1, .03), SATIN, 'b8bcc0', .002)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; D = FAC if 'x' in a else STR; pick = [k for k in D if 'only' not in a or k in a]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear(); n = 0
    for k in pick:
        try: b = D[k](); n += len(b.p); print(k, len(b.p), '' if np.isfinite(b.p).all() else 'NAN')
        except Exception as e: import traceback; print('Error', k, traceback.format_exc()[-300:])
    bake_and_save(a[0], 'fast' in a, own=True)
