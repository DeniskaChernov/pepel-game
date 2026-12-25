# Бесшовные текстуры мира (цвет + нормали) одной лентой: слой = квадрат 512. Запуск: python tools/textures.py 3d/tex [превью.png]
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; S = 512; R = np.random.default_rng(7)
Y, X = np.mgrid[0:S, 0:S] / S
def vn(fx, fy=None, seed=0, x=X, y=Y):
    fy = fy or fx; g = np.random.default_rng(seed * 977 + fx * 31 + fy).random((fy, fx)); a, b = (x % 1) * fx, (y % 1) * fy
    i, j = np.floor(a).astype(int), np.floor(b).astype(int); t, u = a - i, b - j; t = t * t * (3 - 2 * t); u = u * u * (3 - 2 * u); I, J = (i + 1) % fx, (j + 1) % fy; i %= fx; j %= fy
    return (g[j, i] * (1 - t) + g[j, I] * t) * (1 - u) + (g[J, i] * (1 - t) + g[J, I] * t) * u
def fb(f, o=5, seed=0, fy=None, **k): return sum(vn(f * 2 ** i, (fy or f) * 2 ** i, seed + i, **k) * .5 ** i for i in range(o)) / sum(.5 ** i for i in range(o))
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def cells(n, seed=0, jit=.9):
    """Периодический Вороной: F1, F2, номер ячейки."""
    g = np.random.default_rng(seed); px, py = g.random((n, n)) * jit, g.random((n, n)) * jit; a, b = X * n, Y * n; i, j = a.astype(int), b.astype(int); F1 = np.full((S, S), 9.); F2 = F1.copy(); I = np.zeros((S, S), int)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            ii, jj = i + di, j + dj; d = np.hypot(ii + px[jj % n, ii % n] - a, jj + py[jj % n, ii % n] - b); k = (jj % n) * n + ii % n
            m = d < F1; F2 = np.where(m, F1, np.minimum(F2, d)); I = np.where(m, k, I); F1 = np.where(m, d, F1)
    return F1, F2, I
hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def flat(h): return np.tile(hx(h), (S, S, 1))
def mx(c, h, m): return c * (1 - m[..., None]) + (hx(h) if isinstance(h, str) else h) * m[..., None]
def cracks(n, seed, w=.02): f1, f2, _ = cells(n, seed); return ss(w, 0, f2 - f1 + (fb(16, 3, seed) - .5) * .06) * ss(.42, .6, fb(4, 3, seed + 5))
L = []                                                     # имя, цвет, высота, сила нормали
def add(n, c, h, k=1.): L.append((n, np.clip(c, 0, 1), h, k))
f, g = fb(4, 6, 1), fb(32, 4, 2)
add('plain', flat('ffffff') * (.9 + .16 * (g - .5) + .12 * (f - .5))[..., None], g * .3, .5)
# кирпич
rows, cols = 16, 8; ry = Y * rows; rw = ry.astype(int); rx = X * cols + (rw % 2) * .5; cl = rx.astype(int) % cols; wx, wy = rx % 1, ry % 1; wob = (fb(32, 3, 3) - .5) * .05
e = np.minimum(np.minimum(wx, 1 - wx) * 2, np.minimum(wy, 1 - wy)) + wob; b = ss(.05, .13, e); t = R.random((rows, cols))[rw, cl]
c = mx(flat('a9a196') * (.75 + .4 * g)[..., None], hx('8f5a45') * (.7 + .55 * t[..., None]) * (.8 + .4 * g[..., None]), b); c = mx(c, '4a4038', ss(.55, .8, f) * .45); add('brick', c, b * .7 + g * .25, 1.6)
# штукатурка с облезшими местами
p = ss(.69, .705, fb(5, 6, 11)); c = flat('d9d4c8') * (.9 + .16 * fb(8, 5, 12))[..., None]; c = mx(c, c * .6, cracks(5, 13, .015)); brk = L[1][1]; c = mx(c, brk * 1.0, p); c = mx(c, c * .72, ss(.6, .9, fb(3, 5, 14, fy=9)) * .5); add('plaster', c, (1 - p) * .8 + g * .12 - cracks(5, 13, .015) * .4, 1.5)
# доски пола
n = 8; rx = X * n; k = rx.astype(int); w = rx % 1; off = R.random(n)[k]; seam = ss(.0, .035, np.minimum(w, 1 - w)); yy = (Y + off) * 2; endj = ss(0, .012, np.minimum(yy % 1, 1 - yy % 1)); gr = fb(64, 4, 21, fy=4, y=(Y + off) % 1); t = R.random((n, 3))[k, yy.astype(int) % 3]
c = flat('8d6c4b') * (.62 + .45 * t + .5 * (gr - .5))[..., None]; c = mx(c, '3a2a1c', 1 - seam * endj); c = mx(c, '4b3d30', ss(.5, .8, f) * .5); add('planks', c, seam * endj * .8 + gr * .3, 1.4)
# сайдинг/вагонка (горизонтальные доски)
n = 8; ry = Y * n; k = ry.astype(int); w = ry % 1; gr = fb(4, 5, 31, fy=64); t = R.random(n)[k]; pe = ss(.56, .62, fb(7, 5, 32)); c = flat('d8d3c6') * (.8 + .15 * t + .3 * (gr - .5))[..., None]; c = mx(c, hx('6e5a45') * (.7 + .6 * gr[..., None]), pe); c = mx(c, c * .35, ss(.08, .0, w)); add('siding', c, w * .9 + gr * .15 - pe * .12, 1.8)
# профлист
n = 16; w = X * n % 1; pr = ss(.12, .28, w) * ss(.88, .72, w); ru = ss(.62, .95, fb(4, 6, 41, fy=9)) * .55; c = flat('c3c7c8') * (.78 + .22 * pr + .2 * (f - .5))[..., None]; c = mx(c, hx('7a452a') * (.7 + .6 * g[..., None]), ru); add('corrug', c, pr * 1.2 - ru * .05, 2.6)
# черепица/шифер
n = 8; ry = Y * n; k = ry.astype(int); rx = X * n + (k % 2) * .5; q = rx.astype(int) % n; w, v = rx % 1, ry % 1; t = R.random((n, n))[k, q]; c = flat('b9b2a8') * (.62 + .38 * t + .35 * (g - .5))[..., None]; ed = ss(0, .05, np.minimum(w, 1 - w)) * ss(0, .1, v); c = mx(c, c * .3, 1 - ed); mo = ss(.58, .75, fb(6, 5, 51)); c = mx(c, '5d6a3c', mo * .6); add('shingle', c, v * .9 * ed + g * .15 + mo * .1, 2.)
# рубероид плоской крыши
w = X * 4 % 1; sm = ss(.03, .0, np.abs(w - .5)); pt = ss(.6, .64, fb(5, 5, 61)); c = flat('6f6c66') * (.72 + .5 * (fb(6, 6, 62)))[..., None] * (.85 + .3 * g[..., None]); c = mx(c, '4a4743', sm * .7); c = mx(c, '8c857a', pt * .6); pud = ss(.62, .75, fb(3, 5, 63)); c = mx(c, '3b3b3a', pud * .6); add('tar', c, sm * .3 + g * .4, 1.)
# бетон стен
ps = np.minimum(np.abs((X * 2 % 1) - .5) , 9); jn = np.maximum(ss(.012, 0, np.minimum(X * 2 % 1, 1 - X * 2 % 1)), ss(.012, 0, np.minimum(Y * 2 % 1, 1 - Y * 2 % 1))); cr = cracks(4, 71, .018); st = fb(12, 5, 72, fy=2); c = flat('aaa69d') * (.7 + .5 * fb(6, 6, 73) * (.6 + .8 * st))[..., None]; c = mx(c, '3a3834', np.clip(jn * .7 + cr, 0, 1)); add('concrete', c, g * .3 - jn * .8 - cr * .8, 1.2)
# кафель
n = 8; w, v = X * n % 1, Y * n % 1; t = R.random((n, n))[(Y * n).astype(int), (X * n).astype(int)]; b = ss(.02, .06, np.minimum(np.minimum(w, 1 - w), np.minimum(v, 1 - v))); c = flat('cfd2cb') * (.84 + .14 * t)[..., None]; c = mx(flat('77736a'), c, b); c = mx(c, '5a4f40', ss(.5, .8, f) * .55); c = mx(c, '4a463f', (t > .95) * b); add('tiles', c, b * .6 - (t > .95) * .4, 1.)
# ржавый металл
ru = fb(6, 6, 81); c = mx(flat('6e5647') * (.7 + .6 * g[..., None]), '8a4b27', ss(.45, .7, ru)); c = mx(c, '4b525a', ss(.52, .36, ru)); add('rust', c, ru * .6 + g * .3, 1.)
# кора сосны
f1, f2, i = cells(9, 91); xx = np.clip((f2 - f1) * 1.6, 0, 1); gr = fb(24, 4, 92, fy=6); c = flat('6b5240') * (.45 + .75 * xx * (.6 + .8 * gr))[..., None]; c = mx(c, '8d5f3f', ss(.5, .8, fb(4, 4, 93)) * .5); add('bark', c, xx * .9 + gr * .3, 2.4)
# асфальт
f1, f2, i = cells(64, 101); st = R.random(4096)[i]; c = flat('5c5d60') * (.72 + .28 * st + .3 * (fb(4, 6, 102) - .3))[..., None]; cr = np.maximum(cracks(5, 103, .022), cracks(9, 104, .03) * ss(.5, .65, fb(3, 4, 105))); c = mx(c, '2a2a2b', cr); c = mx(c, '7a766d', ss(.62, .72, fb(5, 5, 106)) * .4); add('asphalt', c, st * .22 - cr * .8, 1.1)
# тротуарные плиты
n = 4; w, v = X * n % 1, Y * n % 1; k, q = (Y * n).astype(int), (X * n).astype(int); t = R.random((n, n))[k, q]; jo = ss(.03, .008, np.minimum(np.minimum(w, 1 - w), np.minimum(v, 1 - v)) + (g - .5) * .02); cr = cracks(6, 111, .03); c = flat('b3aa9b') * (.68 + .22 * t + .4 * (fb(8, 5, 112) - .4))[..., None]; c = mx(c, '4b463a', np.clip(jo + cr, 0, 1)); mo = ss(.6, .7, fb(6, 5, 113)); c = mx(c, '6b6d43', mo * .55); add('slabs', c, t * .35 - (jo + cr) * .7 + g * .15, 1.4)
# трава, лесная подстилка, гравий
bl = np.zeros((S, S)); im = Image.new('L', (S, S), 60); d = ImageDraw.Draw(im)
for _ in range(9000):
    x, y = R.random(2) * S; a = R.normal(-1.57, .7); l = R.uniform(7, 19); v = int(R.uniform(70, 255))
    for ox in (-S, 0, S):
        for oy in (-S, 0, S): d.line((x + ox, y + oy, x + ox + np.cos(a) * l, y + oy + np.sin(a) * l), fill=v, width=2)
bl = np.asarray(im.filter(ImageFilter.GaussianBlur(.6))) / 255.; tn = fb(5, 5, 121); c = flat('54602f') * (.45 + .85 * bl)[..., None]; c = mx(c, hx('8a8248') * (.5 + .7 * bl[..., None]), ss(.5, .72, tn) * .6); c = mx(c, '4b3b27', ss(.66, .8, fb(7, 5, 122)) * .7); add('grass', c, bl * .7, 1.3)
im = Image.new('RGB', (S, S), (74, 58, 41)); d = ImageDraw.Draw(im); pal = ['7a5a36', '5d4527', '94713f', '4a3a26', '6b6a3a', '8a6a4a']
for _ in range(5200):
    x, y = R.random(2) * S; a = R.random() * 6.28; l = R.uniform(4, 15); q = tuple(int(z * 255 * R.uniform(.6, 1.1)) for z in hx(pal[R.integers(6)]))
    for ox in (-S, 0, S):
        for oy in (-S, 0, S): d.line((x + ox, y + oy, x + ox + np.cos(a) * l, y + oy + np.sin(a) * l), fill=q, width=int(R.integers(1, 4)))
q = np.asarray(im.filter(ImageFilter.GaussianBlur(.5))) / 255.; c = q * (.7 + .6 * fb(5, 5, 131))[..., None]; c = mx(c, '46502a', ss(.55, .75, fb(6, 5, 132)) * .5); add('forest', c, c.mean(2) * 1.5, 1.2)
f1, f2, i = cells(28, 141); st = R.random(784)[i]; dm = ss(0, .35, f2 - f1); c = flat('8f8472') * (.4 + .45 * dm + .35 * st)[..., None]; c = mx(c, '5f4d37', ss(.4, .62, fb(5, 5, 142)) * .75); add('gravel', c, dm * (1 - ss(.4, .62, fb(5, 5, 142)) * .7), 1.7)
# ткань, крашеный металл, береста
wv = (np.sin(X * 6.2832 * 64) * np.sin(Y * 6.2832 * 64) + 1) / 2; c = flat('d8d4cc') * (.7 + .25 * wv + .25 * (f - .5))[..., None]; add('fabric', c, wv * .5 + fb(6, 4, 151) * 1.2, 1.)
ru = ss(.68, .74, fb(6, 6, 161)); sc = ss(.75, .85, fb(4, 4, 162, fy=48)); c = flat('ffffff') * (.86 + .2 * (fb(8, 5, 163) - .4))[..., None]; c = mx(c, hx('6e3d22') * (.7 + .6 * g[..., None]), ru); c = mx(c, '55504a', sc * .35); add('paint', c, -ru * .3 + g * .05, .8)
ln = ss(.66, .74, vn(10, 48, 171)) * ss(.35, .55, vn(20, 24, 172)); c = flat('ddd8cb') * (.8 + .25 * fb(8, 4, 173))[..., None]; c = mx(c, '2b2622', ln); add('birch', c, -ln * .5 + g * .1, 1.)
def nrm(h, k):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k * 3; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k * 3; n = np.dstack([-dx, dy, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
N = len(L); col = np.concatenate([l[1] for l in L]); Image.fromarray((col * 255).astype(np.uint8)).save(f'{OUT}/world_col.webp', quality=84, method=6)
nm = np.concatenate([np.asarray(Image.fromarray((nrm(l[2], l[3]) * 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS)) for l in L]); Image.fromarray(nm).save(f'{OUT}/world_nrm.webp', quality=88, method=6)
print(N, [l[0] for l in L])

# --- листва: карточки с прозрачностью (2×2 по 512): хвоя, берёза, куст, трава
A = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
def card(fn, bg):
    m = Image.new('RGBA', (1024, 1024), bg + (0,)); fn(ImageDraw.Draw(m)); return m.resize((512, 512), Image.LANCZOS)
sh = lambda h, v: tuple(int(np.clip(z * 255 * v, 0, 255)) for z in hx(h)) + (255,)
def pine(d):   # еловая лапа: ось снизу вверх, веточки с иглами
    def twig(x, y, a, l, w):
        n = int(l / 5)
        for i in range(n):
            t = i / n; px, py = x + np.cos(a) * l * t, y + np.sin(a) * l * t
            for s in (-1, 1):
                b = a + s * R.uniform(.55, .95); q = 34 * (1 - .55 * t) * R.uniform(.7, 1.1); d.line((px, py, px + np.cos(b) * q, py + np.sin(b) * q), fill=sh('3f5a34', R.uniform(.5, 1.15)), width=4)
        d.line((x, y, x + np.cos(a) * l, y + np.sin(a) * l), fill=sh('5a4330', .9), width=w)
    for i in range(13):
        t = i / 13; y = 1000 - 930 * t
        for s in (-1, 1): twig(512, y, -1.57 + s * (1.05 - .35 * t), 430 * (1 - t * .85) * R.uniform(.85, 1.05), 6)
    twig(512, 1010, -1.57, 960, 12)
def leaves(col, n, r0, r1, spread, tw=17):
    def fn(d):   # ветка с боковыми побегами: край рваный, внутри просветы
        tips = []
        for t in range(tw):
            a = 6.283 * t / tw + R.uniform(-.2, .2); l = R.uniform(330, 480) if t % 2 else R.uniform(180, 330); x0, y0 = 512 + R.normal(0, 40), 512 + R.normal(0, 40); k = R.uniform(-.7, .7)
            for q in np.linspace(.18, 1, 12): b = a + k * q; tips.append((x0 + np.cos(b) * l * q, y0 + np.sin(b) * l * q, b, 1.25 - .75 * q)); 
            d.line([(x0 + np.cos(a + k * q) * l * q, y0 + np.sin(a + k * q) * l * q) for q in np.linspace(0, .95, 8)], fill=sh('4e3e2e', .8), width=6)
        for i in range(n):
            x, y, b, s_ = tips[R.integers(len(tips))]; x += R.normal(0, 34 * s_ + 8); y += R.normal(0, 34 * s_ + 8); r = R.uniform(r0, r1); b += R.normal(0, .8); u, v = np.cos(b), np.sin(b); w = r * .5; k = .4 + .65 * i / n + R.uniform(-.12, .16)
            if not (r < x < 1024 - r and r < y < 1024 - r): continue
            d.polygon([(x - u * r, y - v * r), (x - u * r * .2 - v * w, y - v * r * .2 + u * w), (x + u * r, y + v * r), (x - u * r * .2 + v * w, y - v * r * .2 - u * w)], fill=sh(col[R.integers(len(col))], k))
    return fn
def tuft(d):
    for i in range(120):
        x = R.normal(512, 150); a = R.normal(0, .33); h = R.uniform(420, 960); w = R.uniform(7, 14); k = .5 + .6 * i / 120; tx = x + np.sin(a) * h; q = R.choice(['6b7a3a', '7f8443', '9a8f55', '56682f'])
        d.polygon([(x - w, 1024), (x + (tx - x) * .4 - w * .7, 1024 - h * .55), (tx, 1024 - h), (x + (tx - x) * .4 + w * .7, 1024 - h * .55), (x + w, 1024)], fill=sh(q, k * R.uniform(.8, 1.15)))
for i, (fn, bg) in enumerate(((pine, (52, 74, 43)), (leaves(['5f7038', '6f7a3a', '536434', '8a8440'], 2900, 11, 20, 1., 21), (88, 100, 50)), (leaves(['4c6130', '586b38', '3f5228'], 2700, 13, 23, 1., 21), (72, 92, 46)), (tuft, (110, 116, 62)))): A.paste(card(fn, bg), ((i % 2) * 512, (i // 2) * 512))
A.save(f'{OUT}/leaves.webp', quality=88, method=6, exact=True)
if len(sys.argv) > 2:
    w = Image.new('RGB', (7 * 256, 4 * 256), (90, 100, 110))
    for i, l in enumerate(L): w.paste(Image.fromarray((l[1] * 255).astype(np.uint8)).resize((256, 256)), (i % 7 * 256, i // 7 * 256))
    a = A.resize((512, 512)); w.paste(a, (6 * 256 - 256, 2 * 256), a); w.save(sys.argv[2])
