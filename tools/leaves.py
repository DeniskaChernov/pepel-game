# Листва для карточек: python tools/leaves.py → 3d/tex/leaves.webp (2×2 по 512: еловая лапа, берёзовая гроздь, дубовая гроздь, трава).
# Трава остаётся из textures.py. Рисуется вдвое крупнее и сжимается; слои идут от тёмных нижних к светлым верхним, поэтому у ветки есть объём
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = np.random.default_rng(12); D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '3d', 'tex', 'leaves.webp'); S = 1024
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float); u = R.uniform
def col(a, b, k, v): c = (hx(a) * (1 - k) + hx(b) * k) * v; return tuple(int(np.clip(q, 0, 255)) for q in c) + (255,)
def spruce(d):
    """Лапа: ось снизу вверх, на ней ветки с короткими отростками. Каждая ветка рисуется целиком, от тени к свету, поэтому ветки читаются порознь"""
    def path(x, y, a, l, bend):
        n = max(5, int(l / 9)); P = []
        for i in range(n + 1): P.append((x, y, a, i / n)); x += np.cos(a) * l / n; y += np.sin(a) * l / n; a += bend / n + u(-.02, .02)
        return P
    def needles(P, q, fat):
        for ly, (lo, hi, vm, g) in enumerate(((.0, .25, .42, 1.25), (.15, .55, .80, 1.05), (.45, 1., 1.12, .8))):
            for i in range(len(P) - 1):
                (x0, y0, a, t), (x1, y1, _, _) = P[i], P[i + 1]
                for k in range(fat):
                    f = u(); x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
                    for s in (-1, 1): b = a + s * u(.45, 1.1); r = q * g * u(.75, 1.15) * (1.1 - .45 * t); d.line((x, y, x + np.cos(b) * r, y + np.sin(b) * r), fill=col('24391f', '7a9450', np.clip(u(lo, hi) * (.5 + .7 * t), 0, 1), vm * u(.88, 1.12)), width=[5, 3, 3][ly])
    ax = path(512, 1018, -1.571, 960, u(-.05, .05)); d.line([(p[0], p[1]) for p in ax], fill=col('3a2a1c', '5a4430', .5, .8), width=15); m = 12
    for j in range(m):
        t = (j + .2) / m; px, py, pa, _ = ax[int(t * (len(ax) - 1))]; l = (430 * (1 - t) ** .85 + 75)
        for s in (-1, 1):
            B = path(px, py, pa + s * (1.02 - .42 * t) + u(-.06, .06), l * u(.86, 1.06), -s * u(.2, .5)); d.line([(p[0], p[1]) for p in B], fill=col('33251a', '4e3a28', .5, .7), width=7); needles(B, 19, 3)
            for i in range(2, len(B) - 2, 4):
                x, y, a, q = B[i]
                for e in (-1, 1): needles(path(x, y, a + e * .62, (l * .17 + 12) * (1 - q * .75), 0), 15, 2)
    needles(ax[int(len(ax) * .10):], 17, 3)
def clump(cols, n, r0, r1, round_, gap):
    def leaf(d, x, y, a, r, c, v):
        ca, sa = np.cos(a), np.sin(a); T = lambda p, q: (x + ca * p * r - sa * q * r, y + sa * p * r + ca * q * r); d.polygon([T(-1, 0), T(-.55, .34 * round_), T(.05, .46 * round_), T(.6, .26), T(1.08, 0), T(.6, -.26), T(.05, -.46 * round_), T(-.55, -.34 * round_)], fill=col(c[0], c[1], u(), v)); d.line([T(-1.25, 0), T(.8, 0)], fill=col(c[0], c[1], .8, v * 1.12), width=2)
    def fn(d):
        sp = []; m = 34
        for i in range(m):   # побеги из середины: длинные и короткие, край живой
            a = 6.283 * i / m + u(-.16, .16); l = 455 * (u(.62, 1.0) if i % 3 else u(.4, .7)); x, y = 512 + R.normal(0, 60), 512 + R.normal(0, 60); k = u(-.55, .55); P = []
            for q in np.linspace(0, 1, 16): P.append((x + np.cos(a + k * q) * l * q, y + np.sin(a + k * q) * l * q, a + k * q, q))
            sp.append(P)
        for P in sp: d.line([(p[0], p[1]) for p in P], fill=col('3a2c1e', '5a4632', u(), .75), width=6)
        for i in range(n):
            t = i / n; P = sp[R.integers(m)]; x, y, a, q = P[R.integers(len(P))]; w = 46 * (1.15 - .6 * q); x += R.normal(0, w); y += R.normal(0, w); r = u(r0, r1)
            if np.hypot(x - 512, y - 512) > 490 - r or u() < gap * (1 - t) * .3: continue
            leaf(d, x, y, a + R.normal(0, .75), r, cols[R.integers(len(cols))], (.42 + .66 * t) * u(.86, 1.14) * (1.06 - .16 * (y - 512) / 512))
    return fn
def card(fn, bg): m = Image.new('RGBA', (S, S), tuple(bg) + (0,)); fn(ImageDraw.Draw(m)); return m.resize((512, 512), Image.LANCZOS)
A = Image.open(D).convert('RGBA'); A.load()
A.paste(card(spruce, (50, 72, 42)), (0, 0)); A.paste(card(clump([('566e30', '7f8e42'), ('627a34', '929648'), ('485f2a', '6e823a')], 3100, 13, 22, .92, .5), (88, 106, 50)), (512, 0)); A.paste(card(clump([('3c5426', '60783a'), ('465f2a', '6c8040'), ('334a28', '506e36')], 2500, 17, 29, 1.12, .4), (70, 92, 46)), (0, 512))
A.save(D, quality=90, method=6, exact=True); print(A.size, os.path.getsize(D) // 1024, 'КБ')
