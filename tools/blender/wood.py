# Деревья: ель с ярусами опущенных лап, берёза и дуб с кроной из согнутых гроздей. Карточек больше прежнего, но каждая мельче, поэтому краска на экране та же, а силуэт живой.
# blender -b -t 2 --factory-startup -P tools/blender/wood.py -- C:/zombi-game/game/3d/kit47
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, numpy as np
import kit
from kit import B, LEAF, norm, bake_and_save
from math import sin, cos, pi
V = lambda *a: np.array(a, float); TINT = [1, 1, 1]      # оттенок листвы вида
def bough(b, q, o, a, l, w, dr, v, lo=0):
    """Лапа: две половины с изломом книзу и узкая карточка поперёк, чтобы сбоку ветка не пропадала"""
    d = V(cos(a), 0, sin(a)); s = V(-d[2], 0, d[0]); mid = o + d * l * .5 + V(0, l * (.10 + dr * .25), 0); end = o + d * l + V(0, l * dr, 0); c = tuple(np.clip(np.array((v, v, v * .94)) * TINT, 0, 1)); n = [norm(V(0, .85, 0) + d * .6 + s * k) for k in (-.45, .45)]; tw = V(0, w * q.uniform(-.25, .25), 0)
    b.add([o - s * w * .5, o + s * w * .5, mid + s * w + tw, mid - s * w - tw, end + s * w * .72, end - s * w * .72], [n[0], n[1], n[1], n[0], n[1], n[0]], [(.14, 0), (.86, 0), (1, .5), (0, .5), (.9, 1), (.1, 1)], [(0, 3, 2, 1), (3, 5, 4, 2)], LEAF, c)
    if lo: return
    h = w * .62; k = tuple(np.array(c) * .82); b.add([o - V(0, h * .3, 0), o + V(0, h * .5, 0), end + V(0, h * .35, 0), end - V(0, h * .9, 0)], [norm(d * .4 + V(0, .6, 0) + s * .4)] * 4, [(.2, 0), (.8, 0), (.85, 1), (.15, 1)], [(0, 1, 2, 3)], LEAF, k)
def trunk(b, q, h, lean, r0, col, layer='bark'):
    b.cyl((0, -.3, 0), lean + V(0, h * .97, 0), r0, .018, 9, layer, col, False, 7, bend=(q.uniform(-.12, .12), 0, q.uniform(-.12, .12)))
    for i in range(5): a = i * 1.257 + q.random(); b.cyl((cos(a) * r0 * .5, .16, sin(a) * r0 * .5), (cos(a) * r0 * 2.7, -.14, sin(a) * r0 * 2.7), r0 * .5, r0 * .16, 6, layer, col, False)
def spruce(name, h, seed, wide=.25, lo=0):
    """lo — для вида деревни с высоты: ярусов вдвое меньше, лапы шире, поперечных карточек нет"""
    q = random.Random(seed); b = B(); lean = V(q.uniform(-.25, .25), 0, q.uniform(-.25, .25)); r0 = h * .021 + .06; trunk(b, q, h, lean, r0, 'a08a74'); y = h * .11; k = 0
    while y < h * .985:
        t = (y / h - .11) / .875; ln = h * wide * (1 - t) ** .9 + .18; n = max(3, round((8 - 4.4 * t) * (.62 if lo else 1))); a0 = k * .7 + q.uniform(-.2, .2); k += 1
        for i in range(n): a = a0 + 6.283 * i / n + q.uniform(-.22, .22); l = ln * q.uniform(.72, 1.12); bough(b, q, lean * y / h + V(0, y + q.uniform(-.08, .08), 0), a, l, (l * q.uniform(.30, .36) + .05) * (1.6 if lo else 1), -.20 - .30 * (1 - t) + .35 * t * t, q.uniform(.66, .98) * (.82 + .22 * t), lo)
        y += h * (.056 - .024 * t) * (1.7 if lo else 1)
    for i in range(4): a = i * 1.57; bough(b, q, lean * .98 + V(0, h * .955, 0), a, .34, .12, 1.3, 1.02)
    for i in range(7): a = q.uniform(0, 6.28); y = h * q.uniform(.045, .11); o = lean * y / h + V(0, y, 0); b.cyl(o, o + V(cos(a) * .7, -.12, sin(a) * .7) * q.uniform(.5, 1), .022, .005, 4, 'bark', '7a6a5c', False)   # сухие сучья внизу
    b.meta = dict(r=round(h * .021 + .1, 2), noground=1); b.done(name)
def tuft(b, c, out, s, q, cell, k):
    """Гроздь: карточка, согнутая пополам. Ребром её не видно никогда: одна половина всегда смотрит на камеру"""
    f = norm(out + V(q.uniform(-.55, .55), q.uniform(-.2, .6), q.uniform(-.55, .55))); u = norm(np.cross(V(0, 1, .01), f)); v = np.cross(f, u); t = q.uniform(0, 6.283); u, v = u * cos(t) + v * sin(t), v * cos(t) - u * sin(t); fold = f * s * q.uniform(.15, .24)
    A = [c - u * s / 2 - v * s / 2 - fold, c - v * s / 2 + fold * .4, c + u * s / 2 - v * s / 2 - fold]; P = A + [p + v * s for p in A]; b.add(P, [norm(out * 1.2 + V(0, .45, 0) + (p - c) / s * .7) for p in P], [(0, 0), (.5, 0), (1, 0), (0, 1), (.5, 1), (1, 1)], [(0, 1, 4, 3), (1, 2, 5, 4)], LEAF + cell, tuple(np.clip(np.array((k, k, k)) * TINT, 0, 1)))
def broad(name, h, seed, cell, layer, col, spread, n, droop=0., lo=0, fruit=None, weep=0):
    q = random.Random(seed); b = B(); top = V(q.uniform(-.4, .4), h * .60, q.uniform(-.4, .4)); twig = '6e5e50' if layer == 'birch' else col; r0 = h * .022 + .05; b.cyl((0, -.3, 0), top, r0, r0 * .26, 9, layer, col, False, 7, bend=(q.uniform(-.25, .25), 0, q.uniform(-.25, .25)))
    for i in range(5): a = i * 1.257 + q.random(); b.cyl((cos(a) * r0 * .5, h * .045, sin(a) * r0 * .5), (cos(a) * r0 * 2.6, -.12, sin(a) * r0 * 2.6), r0 * .5, r0 * .2, 6, layer, col, False)
    tips = []; C = V(top[0], h * .66, top[2])
    for i in range(12):
        a = i * 2.4 + q.uniform(-.3, .3); y = h * (.30 + .031 * i); o = top * (y / (h * .60)) if y < h * .60 else top; l = h * spread * q.uniform(.7, 1.05) * (1.1 - .035 * i); e = o + V(cos(a) * l, h * q.uniform(.12, .26), sin(a) * l); b.cyl(o, e, r0 * .34 * (1 - .045 * i), .012, 6, 'bark', twig, False, 3, bend=(0, h * .02, 0)); tips += [(e, 1.), (o * .35 + e * .65, .8)]
        for s in (1, -1) if not lo else (): d = V(cos(a + s * .8), .35, sin(a + s * .8)); m = o * .45 + e * .55; g = m + d * l * .45; b.cyl(m, g, r0 * .14, .006, 4, 'bark', twig, False); tips.append((g, .9))
    for i in range(n):
        if i < len(tips): c = tips[i][0]
        elif i < len(tips) + 16: a = i * 2.4; k = (i - len(tips)) / 16; c = C + V(cos(a) * h * spread * k * .75, h * (.31 - .10 * k * k), sin(a) * h * spread * k * .75)      # макушка закрыта всегда
        else: u = norm([q.gauss(0, 1), q.gauss(.2, .75), q.gauss(0, 1)]); c = C + u * V(h * spread * 1.05, h * .30, h * spread * 1.05) * q.uniform(.62, 1.0)
        out = norm((c - C) * V(1, 1.2, 1) + V(0, h * .06, 0)); s = h * q.uniform(.115, .165) * (1.55 if lo else 1); hh = np.clip((c[1] - h * .36) / (h * .6), 0, 1); tuft(b, c - V(0, droop * s * (1 - hh), 0), out, s, q, cell, .56 + .46 * hh)
        if droop and not lo and hh < .6 and q.random() < .5: tuft(b, c - V(0, s * .8, 0), out, s * .8, q, cell, .56 + .4 * hh)
    if fruit and not lo:
        for i in range(fruit[1]):
            u = norm([q.gauss(0, 1), q.gauss(.1, .6), q.gauss(0, 1)]); p = C + u * V(h * spread * 1.12, h * .30, h * spread * 1.12) * q.uniform(.9, 1.04)
            for j in range(fruit[3]): o = p + V(q.gauss(0, .05), q.gauss(0, .035), q.gauss(0, .05)) * (fruit[3] > 1); b.cyl(o - V(0, fruit[2], 0), o + V(0, fruit[2], 0), fruit[2] * .8, fruit[2] * .8, 5, 'paint', fruit[0])
    if weep:
        for i in range(int(n * weep)):      # ивовые плети: узкие карточки свисают почти до земли
            a = q.uniform(0, 6.283); w = q.uniform(.55, 1.1); o = C + V(cos(a) * h * spread * w, h * q.uniform(-.02, .16), sin(a) * h * spread * w); l = min(o[1] - .5, h * q.uniform(.32, .52)); d = V(cos(a), 0, sin(a)); u = V(-d[2], 0, d[0]) * h * (.055 if not lo else .09); sw = d * h * .04; k = q.uniform(.7, 1.0)
            P = [o - u, o + u, o + sw + u * .8 - V(0, l * .5, 0), o + sw - u * .8 - V(0, l * .5, 0), o + sw * 1.3 + u * .4 - V(0, l, 0), o + sw * 1.3 - u * .4 - V(0, l, 0)]; b.add(P, [norm(d + V(0, .5, 0))] * 6, [(.2, 1), (.8, 1), (.8, .5), (.2, .5), (.75, .02), (.25, .02)], [(0, 1, 2, 3), (3, 2, 4, 5)], LEAF + 1, tuple(np.clip(np.array((k, k, k)) * TINT, 0, 1)))
    b.meta = dict(r=round(r0 + .06, 2), noground=1); b.done(name)
def sosna(name, h, seed, lo=0):
    """Сосна: голый рыжий ствол, крона облаками на макушке"""
    q = random.Random(seed); b = B(); lean = V(q.uniform(-.5, .5), 0, q.uniform(-.5, .5)); r0 = h * .021 + .06; m = lean * .5 + V(0, h * .45, 0); b.cyl((0, -.3, 0), m, r0, r0 * .72, 9, 'bark', '8a6a54', False, 5); b.cyl(m, lean + V(0, h * .95, 0), r0 * .72, .03, 8, 'bark', 'd08a54', False, 5)
    for i in range(5): a = i * 1.257 + q.random(); b.cyl((cos(a) * r0 * .5, .16, sin(a) * r0 * .5), (cos(a) * r0 * 2.7, -.14, sin(a) * r0 * 2.7), r0 * .5, r0 * .16, 6, 'bark', '8a6a54', False)
    for i in range(4): a = q.uniform(0, 6.28); y = h * q.uniform(.34, .58); o = lean * y / h + V(0, y, 0); b.cyl(o, o + V(cos(a), .15, sin(a)) * q.uniform(.4, .9), .03, .008, 4, 'bark', '9a7a64', False)
    for i in range(9 if not lo else 7):
        t = i / 8; a = i * 2.4 + q.uniform(-.3, .3); y = h * (.62 + .35 * t); o = lean * y / h + V(0, y, 0); l = h * .20 * (1 - t * .72) * q.uniform(.8, 1.1) + .15; e = o + V(cos(a) * l, l * q.uniform(.12, .35), sin(a) * l); b.cyl(o, e, r0 * .3 * (1 - t * .5), .015, 5, 'bark', 'c08050', False)
        for j in range(15 if not lo else 7): bough(b, q, e + V(q.uniform(-.35, .35), q.uniform(-.3, .3), q.uniform(-.35, .35)) * (l * .45 + .3), j * 2.4 + q.uniform(-.3, .3), l * .26 + .52, (.27 if not lo else .6), q.uniform(.05, .75), q.uniform(.78, 1.05), lo)
        for j in range(5): bough(b, q, e + V(q.uniform(-.4, .4), .15, q.uniform(-.4, .4)), q.uniform(0, 6.28), .55, .28, q.uniform(.8, 1.4), 1.04, lo)
    b.meta = dict(r=round(r0 + .04, 2), noground=1); b.done(name)
if __name__ == '__main__':
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; kit.OUT.clear(); 
    for lo in (0, 1):
        x = '_lo' if lo else ''; spruce('pine1' + x, 11, 1, .25, lo); spruce('pine2' + x, 14, 2, .235, lo); spruce('pine3' + x, 8, 3, .27, lo); f = .42 if lo else 1
        broad('birch1' + x, 9, 4, 1, 'birch', 'f0ece2', .235, int(118 * f), .5, lo); broad('birch2' + x, 11, 5, 1, 'birch', 'f0ece2', .215, int(134 * f), .6, lo); broad('oak1' + x, 9, 6, 2, 'bark', 'b8a690', .39, int(175 * f), 0., lo)
        sosna('sosna1' + x, 13, 21, lo); broad('aspen1' + x, 10, 22, 1, 'bark', 'b8c0a4', .185, int(120 * f), .2, lo)
        TINT[:] = [1.12, 1.10, .74]; spruce('larch1' + x, 12, 23, .20, lo); TINT[:] = [1.16, 1.10, .80]; broad('maple1' + x, 9.5, 24, 2, 'bark', '9a8a78', .33, int(165 * f), 0., lo); TINT[:] = [.96, 1.04, .92]; broad('rowan1' + x, 5.6, 25, 1, 'bark', '8a7c70', .27, int(92 * f), .2, lo, ('d8401c', 34, .035, 5))
        TINT[:] = [.98, 1.04, .90]; broad('willow1' + x, 8, 26, 1, 'bark', '7c6c5a', .36, int(80 * f), .3, lo, None, 1.15); TINT[:] = [1.05, 1.08, .92]; broad('apple1' + x, 4.6, 27, 2, 'bark', '8a7a6a', .40, int(96 * f), 0., lo, ('c83020', 40, .06, 1)); TINT[:] = [1, 1, 1]
    print({a: sum(len(f) - 2 for f in b.f) for a, b in kit.OUT}); bake_and_save(sys.argv[sys.argv.index('--') + 1], True, own=True)
