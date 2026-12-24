# Доводка машин: общие детали по кузову (расширители арок, бамперы, фары, ручки, дворники, грязь снизу) и обвес выживших для каждой модели.
# Вызывается из props.Car.fin, поэтому касается всех, кто собран через Car. Колёса — props.tire
import math, random
import numpy as np
from kit import *

RUB, STEEL, RUSTY, CHROME = '17181a', '4a4e50', '7a5a44', 'c6cacb'
def at_front(c, x, y, s=1):
    h = c.hit((x, y, 9 * s), (0, 0, -s)); return None if h is None else h[0][2]
def side(c, y, z, s):
    h = c.hit((5 * s, y, z), (-s, 0, 0)); return None if h is None else h[0][0]
def top(c, x, z):
    h = c.hit((x, 9, z), (0, -1, 0)); return None if h is None else h[0][1]

def flares(c, wz, wr, wx, W):
    """Резиновая губа над колесом повторяет борт."""
    R = wr + .1
    for sg in (1, -1):
        for z0 in wz:
            P = []
            for i in range(13):
                a = math.radians(8 + i * 164 / 12); y, z = wr * .95 + math.sin(a) * R, z0 + math.cos(a) * R; x = side(c, y + .03, z, sg); P.append((sg * W * .5 if x is None else x, y, z))
            c.b.tube(P, .034, 7, 'plain', RUB)
            c.b.box((sg * (wx - .1), .16, z0 - wr - .16), (sg * (wx + .12), wr + .05, z0 - wr - .13), 'plain', RUB, .008, bottom=True)
def bumper(c, W, s, y=.45, col=STEEL, r=.062):
    P = []
    for i in range(9):
        x = (i / 8 - .5) * 2 * (W / 2 - .06); z = at_front(c, x * .97, y + .06, s); P.append((x, y, (z if z is not None else P[-1][2] if P else 0) + s * .07))
    c.b.tube(P, r, 8, 'paint', col); q = P[len(P) // 2]
    for x in (-.45, .45): c.b.box((x * W / 1.8 - .03, y - .05, q[2] - s * .16), (x * W / 1.8 + .03, y + .05, q[2]), 'rust', '6a6e70', .01, bottom=True)
def lamps(c, W, y, s=1, r=.085, dx=None):
    for sg in (1, -1):
        x = sg * (dx or W / 2 - .24); z = at_front(c, x, y, s)
        if z is None: continue
        c.b.cyl((x, y, z - s * .03), (x, y, z + s * .035), r * 1.22, r * 1.12, 18, 'rust', CHROME); c.b.cyl((x, y, z + s * .03), (x, y, z + s * .045), r, r * .92, 18, LAMP if s > 0 else RED, 'fff2d0' if s > 0 else 'c0201a')
        c.b.box((x + sg * r * 1.3, y - .035, z - s * .05), (x + sg * r * 2.1, y + .035, z + s * .02), 'paint', 'e08a2a', .01, bottom=True)
def handles(c, W, y, zs):
    for sg in (1, -1):
        for z in zs:
            x = side(c, y, z, sg)
            if x is not None: c.b.box((x - sg * .01, y - .015, z - .09), (x + sg * .035, y + .02, z + .09), 'rust', 'b4b8b8', .01, bottom=True)
def wipers(c, y0, y1, x=.3):
    for sg in (-1, .35): c.strip([(sg * x - .12, y0, 9), (sg * x + .2, y1, 9)], (0, 0, -1), .022, '101112', off=.02, seg=6)
def dirt(c):
    """Снизу грязь, на крыше и капоте выгоревшая краска: только на окрашенном металле."""
    b = c.b; Lp = {L('paint'), L('corrug')}
    for i, (p, l) in enumerate(zip(b.p, b.l)):
        if l not in Lp: continue
        q = b.c[i]; k = max(0, min(1, (.78 - p[1]) / .5)); k = k * k * .62 + .05 * math.sin(p[0] * 9 + p[2] * 7); k = max(0, min(.62, k)); b.c[i] = [q[j] * (1 - k) + (.36, .29, .2)[j] * k for j in range(3)]

# --- обвес выживших
def jerry(b, x, y, z, col='8a3226', ry=0):
    with b.at(x, y, z, ry): b.box((-.17, 0, -.085), (.17, .42, .085), 'paint', col, .035, bottom=True); b.box((-.1, .42, -.02), (.1, .47, .02), 'paint', col, .01); b.cyl((.12, .4, 0), (.15, .47, 0), .025, seg=8, layer='rust', col='8a8e90'); b.box((-.12, .1, .083), (.12, .32, .092), 'paint', '5a2018', .004, bottom=True)
def spare(b, x, y, z, r=.33, flat=True):
    from props import tire
    if flat:
        with b.at(x, y, z): tire(b, r, .2)
    else:
        with b.at(x, y, z, 0, 1, 90): tire(b, r, .2)
def rack(b, w, y, z0, z1, h=.16, col='2e3234'):
    for x in (-w, w):
        b.cyl((x, y + h, z0), (x, y + h, z1), .02, seg=7, layer='paint', col=col); b.cyl((x, y + .03, z0), (x, y + .03, z1), .018, seg=7, layer='paint', col=col); [b.cyl((x, y - .06, z), (x, y + h, z), .017, seg=6, layer='paint', col=col) for z in np.linspace(z0, z1, 4)]
    for z in (z0, z1): b.cyl((-w, y + h, z), (w, y + h, z), .02, seg=7, layer='paint', col=col)
    [b.cyl((-w, y + .03, z), (w, y + .03, z), .014, seg=6, layer='paint', col=col) for z in np.linspace(z0, z1, 7)]
def bags(b, y, L_):
    for k, x0, x1, z0, z1, h, c in L_: b.box((x0, y, z0), (x1, y + h, z1), k, c, .06 if k == 'fabric' else .025, bottom=True); z = (z0 + z1) / 2; b.box((x0 - .012, y, z - .025), (x1 + .012, y + h + .012, z + .025), 'fabric', '2a2620', .008, bottom=True)
def bull(c, W, y0, y1, z, col='2c3032'):
    b = c.b
    for y in np.linspace(y0, y1, 3): b.tube([(-W, y, z - .16), (-W * .8, y, z), (W * .8, y, z), (W, y, z - .16)], .034, 8, 'paint', col)
    for x in (-W * .62, -W * .2, W * .2, W * .62): b.cyl((x, y0 - .06, z), (x, y1 + .05, z), .03, seg=8, layer='paint', col=col)
def grid(c, y0, y1, z0, z1, n=5, col='34383a'):
    """Сварная решётка на окнах борта."""
    for sg in (1, -1):
        X = max(abs(side(c, y, z, sg) or 0) for y in (y0, y1) for z in (z0, z1)) + .035
        for z in np.linspace(z0, z1, n): c.b.cyl((sg * X, y0, z), (sg * X, y1, z), .012, seg=5, layer='rust', col=col)
        for y in (y0, (y0 + y1) / 2, y1): c.b.cyl((sg * X, y, z0), (sg * X, y, z1), .014, seg=5, layer='rust', col=col)
def sheet(c, y0, y1, z0, z1, n=2, col='8a7a68'):
    """Приваренные листы на борту с заклёпками."""
    r = random.Random(int(z0 * 91) + 7)
    for sg in (1, -1):
        for i in range(n):
            a, b_ = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n - .03; X = (abs(side(c, (y0 + y1) / 2, (a + b_) / 2, sg) or .9)) + .012; dy = r.uniform(-.04, .04); c.b.box((sg * X, y0 + dy, a), (sg * (X + .025), y1 + dy, b_), 'rust', col if i % 2 else 'a08a70', .006, bottom=True)
            for z in (a + .06, b_ - .06):
                for y in (y0 + dy + .06, y1 + dy - .06): c.b.cyl((sg * (X + .02), y, z), (sg * (X + .04), y, z), .016, seg=6, layer='rust', col='c0c0bc')
def spots(b, y, z, xs, r=.085):
    for x in xs: b.cyl((x, y, z - .05), (x, y, z + .05), r * 1.1, seg=14, layer='paint', col='1c1e20'); b.cyl((x, y, z + .05), (x, y, z + .058), r * .92, seg=14, layer=LAMP, col='fff2d0'); b.cyl((x, y - r * 1.5, z), (x, y, z), .016, seg=6, layer='paint', col='1c1e20')
def antenna(b, x, y, z, h=1.1): b.tube([(x, y, z), (x, y + h * .6, z - .05), (x + .03, y + h, z - .16)], .009, 5, 'plain', '1a1c1e'); b.cyl((x, y - .02, z), (x, y + .06, z), .022, seg=7, layer='rust', col='8a8e90')

def sedan(c): b = c.b; rack(b, .52, 1.46, -.85, .22, .13); bags(b, 1.5, [('fabric', -.45, .1, -.8, -.25, .22, '6a5a3e'), ('planks', -.42, .02, -.15, .18, .18, '8a6a48')]); spare(b, .3, 1.5, -.15, .27); antenna(b, .6, .95, -1.6, .8)
def wagon(c): b = c.b; rack(b, .54, 1.46, -1.7, .2, .15); bags(b, 1.5, [('planks', -.48, .1, -1.6, -.95, .3, '7a5c40'), ('fabric', -.45, .45, -.85, -.3, .24, '55603c'), ('fabric', .16, .48, -1.6, -1.0, .2, '7a4a34')]); jerry(b, .1, 1.5, 0); grid(c, .99, 1.32, -1.75, -.95)
def police(c): b = c.b; bull(c, .62, .42, .84, 2.36); antenna(b, -.5, .95, -1.75, 1.2); spots(b, 1.12, .92, (-.72,), .07); grid(c, .99, 1.3, -.85, -.35, 4)
def pickup(c):
    b = c.b; bull(c, .7, .45, .98, 2.76); P = [(-.8, 1.05, -.8), (-.72, 1.82, -.86), (.72, 1.82, -.86), (.8, 1.05, -.8)]; b.tube(P, .042, 9, 'paint', '1e2022'); [b.tube([(x * .9, 1.8, -.86), (x, 1.1, -1.75)], .034, 8, 'paint', '1e2022') for x in (-.8, .8)]; spots(b, 1.94, -.84, (-.48, -.16, .16, .48)); sheet(c, .62, .95, -.5, .75, 2); antenna(b, .84, 1.05, 1.3, 1.1); jerry(b, -.55, 1.1, -2.2, '55603c'); jerry(b, -.15, 1.1, -2.2)
def uaz(c):
    b = c.b; b.tube([(.86, .95, 1.1), (.97, 1.1, 1.02), (.97, 1.35, .82), (.9, 1.85, .56), (.9, 2.08, .5)], .04, 9, 'plain', '1c1e20'); b.cyl((.9, 2.05, .46), (.9, 2.1, .6), .065, seg=12, layer='plain', col='1c1e20'); jerry(b, -.98, .62, -1.72, '55603c', 90)
    b.cyl((-.96, .85, -.9), (-.96, .85, .1), .016, seg=7, layer='planks', col='9a7a50'); b.box((-.99, .74, .1), (-.94, .96, .34), 'rust', '8a8e90', .012, bottom=True); b.box((-.22, .56, 2.12), (.22, .74, 2.34), 'rust', '5a5e60', .03, bottom=True); b.cyl((-.16, .65, 2.26), (.16, .65, 2.26), .07, seg=12, layer='rust', col='b0a890'); b.tube([(0, .6, 2.32), (.02, .5, 2.36), (.06, .47, 2.33)], .014, 6, 'rust', 'b8bcbc'); sheet(c, .55, .85, -.45, .55, 2, '6a6a4c')
def van(c):
    b = c.b; rack(b, .8, 2.2, -2.1, 1.0, .16); bags(b, 2.24, [('fabric', -.7, .0, -1.9, -1.1, .3, '55603c'), ('planks', .1, .7, -1.95, -1.3, .34, '8a6a48'), ('fabric', -.7, .65, -.9, -.35, .22, '8a5a38')]); spare(b, .3, 2.24, .25, .3); jerry(b, -.45, 2.24, .3); sheet(c, .5, .95, -.75, .95, 3)
    for x in (.42, .78): b.cyl((x, .6, -2.5), (x, 2.3, -2.5), .02, seg=7, layer='rust', col='9a9e9e')
    [b.cyl((.42, y, -2.5), (.78, y, -2.5), .016, seg=6, layer='rust', col='9a9e9e') for y in np.arange(.75, 2.2, .28)]; bull(c, .7, .42, .85, 2.66); antenna(b, -.7, 2.15, .9, .9)
def truck(c):   # кабина стоит в своих координатах, сдвиг делают после
    b = c.b; bull(c, .85, .42, 1.15, 1.36); spots(b, 2.52, .45, (-.7, -.35, .35, .7))
    for sg in (1, -1): b.cyl((sg * .98, .8, -.92), (sg * .98, 2.7, -.92), .07, seg=12, layer='rust', col='9a9e9e'); b.cyl((sg * .98, 1.3, -.92), (sg * .98, 2.2, -.92), .095, seg=12, layer='rust', col='6a6e70'); b.cyl((sg * .98, 2.68, -.92), (sg * .98, 2.84, -1.02), .075, .08, 12, 'rust', '7a7e80'); b.cyl((sg * .92, .62, -2.4), (sg * .92, .62, -1.35), .24, seg=18, layer='rust', col='8a8e90'); [b.box((sg * .7, .28, z), (sg * 1.14, .84, z + .035), 'plain', '1a1c1e', .012, bottom=True) for z in (-4.42,)]
def niva(c): b = c.b; bull(c, .6, .45, .85, 1.98); t = top(c, 0, -.4) or 1.6; rack(b, .56, t + .05, -1.1, .2, .14); bags(b, t + .08, [('fabric', -.5, .1, -1.0, -.4, .24, '55603c')]); jerry(b, .3, t + .09, -.7); spots(b, t + .27, .26, (-.36, -.12, .12, .36), .07); b.tube([(.8, .85, 1.0), (.88, 1.0, .95), (.84, 1.6, .5), (.84, 1.78, .46)], .034, 8, 'plain', '1c1e20')
def muscle(c):
    b = c.b; t = top(c, 0, 1.35) or .85; b.box((-.26, t - .04, .95), (.26, t + .16, 1.65), 'rust', '9a9e9e', .03, bottom=True); [b.cyl((x, t + .14, z), (x, t + .27, z), .075, .09, 12, 'rust', CHROME) for x in (-.12, .12) for z in (1.12, 1.3, 1.48)]; b.box((-.2, t + .27, 1.02), (.2, t + .33, 1.58), 'paint', 'a83226', .02, bottom=True)
    for sg in (1, -1): b.tube([(sg * .9, .42, 1.0), (sg * 1.0, .34, .8), (sg * 1.0, .32, -.8), (sg * 1.03, .34, -1.0)], .05, 9, 'rust', 'b8bcbc'); [b.box((sg * 1.0 - .015, .26, z), (sg * 1.0 + .07 * sg, .4, z + .05), 'rust', '6a6e70', .01, bottom=True) for z in np.arange(-.6, .7, .22)]
    y = top(c, 0, -2.1) or .95; b.box((-.8, y + .2, -2.36), (.8, y + .25, -2.0), 'paint', '1e2022', .015, bottom=True); [b.box((x - .02, y - .02, -2.24), (x + .02, y + .21, -2.12), 'paint', '1e2022', .006, bottom=True) for x in (-.5, .5)]; grid(c, 1.0, 1.24, -.5, .1, 4)
def ambul(c): b = c.b; bull(c, .72, .42, .9, 2.8); sheet(c, .5, .92, -.9, .4, 2, 'a09080'); antenna(b, .7, 2.3, .8, .9); jerry(b, -1.04, .62, -2.1, '55603c', 90)
def ice(c): bull(c, .68, .42, .85, 2.6); sheet(c, .48, .85, -.6, .8, 2, 'b08a90')
def wear(c, W, z, wz, low):
    """Следы жизни: дыры от пуль, трещины на стекле, вмятые заплаты, лючок бака, молдинг, глушитель, стяжки, насечки на двери."""
    b = c.b; r = random.Random(sum(map(ord, c.n))); mid = (z[0] + z[-1]) / 2 if len(z) > 1 else z[0] - .9; y0 = .6 if low else .78
    for sg in (1, -1):
        c.strip([(sg * 5, y0, z[0] - .5), (sg * 5, y0, (z[-1] + .5) if len(z) > 1 else mid - .3)], (-sg, 0, 0), .05, '1a1c1e', off=.016, seg=12)
        for k in range(5 if sg > 0 else 3):      # пулевые отверстия с облупленной краской
            y, zz = r.uniform(.5, 1.0), mid + r.uniform(-.75, .75); h = c.hit((5 * sg, y, zz), (-sg, 0, 0))
            if h is None: continue
            p, n = h[0], h[1]; b.cyl(p - n * .01, p + n * .004, .034, .03, 9, 'rust', 'a8acac'); b.cyl(p, p + n * .007, .015, .013, 8, 'plain', '08090a')
        for k in range(4): c.strip([(sg * 5, y0 + .1, mid - .3 + k * .05), (sg * 5, y0 + .27, mid - .29 + k * .05)], (-sg, 0, 0), .014, 'e8e4d4', off=.008, seg=2)
        if sg > 0: c.strip([(5, y0 + .11, mid - .34), (5, y0 + .26, mid - .1)], (-1, 0, 0), .014, 'e8e4d4', off=.01, seg=3)
        x = side(c, y0 + .22, z[-1] + .5 if len(z) > 1 else mid, sg)
        if x is not None and sg < 0: b.cyl((x + .012, y0 + .22, z[-1] + .5 if len(z) > 1 else mid), (x - .012, y0 + .22, z[-1] + .5 if len(z) > 1 else mid), .075, .07, 14, 'rust', '8e9294')
    f = [(-.36, .06), (.3, -.04)]
    for i, (x0, dy) in enumerate(f):          # паутина трещин на лобовом
        y = (1.16 if low else 1.42) + dy; h = c.hit((x0 * W / 1.8, y, 9), (0, 0, -1))
        if h is None: continue
        for k in range(7):
            a = k * .9 + r.random() * .4; q = .1 + r.random() * .13; c.strip([(x0 * W / 1.8, y, 9), (x0 * W / 1.8 + math.cos(a) * q, y + math.sin(a) * q * .7, 9)], (0, 0, -1), .007, 'b8c4c8', off=.008, seg=3)
    if len(z) > 1: b.tube([(-.5, .27, z[-1] + .2), (-.5, .24, z[-1] - .35), (-.52, .27, z[-1] - .9)], .034, 8, 'rust', '7a6a5c'); b.cyl((-.5, .25, z[-1] - .2), (-.5, .24, z[-1] - .55), .075, seg=10, layer='rust', col='6a5e54')
KITS = dict(sedan=sedan, wagon=wagon, police=police, pickup=pickup, uaz=uaz, van=van, truck=truck, niva=niva, muscle=muscle, ambul=ambul, ice=ice)

def up(c, L_, W, wz, wr, wx):
    if c.n not in KITS: return dirt(c)
    cab = c.n == 'truck'; z = [w - 2.1 for w in wz] if cab else wz; low = c.n in ('sedan', 'wagon', 'police', 'muscle')
    if cab: z = z[:1]
    flares(c, z, wr, wx, W); bumper(c, W * (.9 if cab else .94), 1, .4 if low else .5)
    if not cab: bumper(c, W * .92, -1, .42 if low else .52)
    y = dict(sedan=.62, wagon=.62, police=.62, muscle=.64, uaz=.86, niva=.72, pickup=.84).get(c.n, .86); lamps(c, W, y, 1, .075 if low else .095)
    if c.n not in ('truck', 'van', 'ambul', 'ice'): handles(c, W, .8 if low else .92, (.05, -.8) if c.n in ('sedan', 'wagon', 'police', 'uaz') else (.1,))
    if low: wipers(c, .98, 1.24)
    elif c.n in ('van', 'ambul', 'ice', 'truck'): wipers(c, 1.3, 1.62, .4)
    else: wipers(c, 1.16, 1.5)
    KITS[c.n](c); wear(c, W, z, wz, low); dirt(c)
