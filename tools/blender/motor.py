# Подкапотное. bay() — отсек: крылья изнутри, стаканы стоек, щит, рамка радиатора, навеска (вызывает coach.boxcar у подробных машин).
# mot(b, k) — сам мотор: 0 заводская рядная четвёрка, 1 она же на четырёх дросселях, 2 V8 с карбюратором, 3 V8 с двумя турбинами. Начало — середина дна отсека, перёд +z, верх около 0,5.
import sys, os, math, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coach
from coach import *
from coach import B, C
CAST, ALU, STEELD, HOSE, RST = '5a5c5e', 'b4b8ba', '35383a', '1b1c1e', '6e4c38'
B_ = lambda b, x, y, z, r=.008, ry=0, rx=0, c='9a9ea0': bolt(b, x, y, z, r, ry, rx, c)
def clamp_(b, p, d, r):      # хомут на шланге
    p, d = A(*p), A(*d); d = d / np.linalg.norm(d); pipe(b, [p - d * .006, p + d * .006], r + .003, 18, SATIN, 'c0c4c6')
def hose(b, P, r, col=HOSE, sm=2, cl=True, layer='plain', n=16):
    pipe(b, P, r, n, layer, col, sm=sm)
    if cl: a, c = A(*P[0]), A(*P[1]); e, f = A(*P[-1]), A(*P[-2]); clamp_(b, a + (c - a) * .18, c - a, r); clamp_(b, e + (f - e) * .18, f - e, r)
def pulley(b, x, y, z, r, col='7a7e80', spokes=5):
    disc(b, x, y, z, [(r * .3, -.022), (r * .86, -.022), (r, -.018), (r, -.014), (r * .9, -.006), (r * .9, .002), (r, .01), (r, .015), (r * .86, .018), (r * .8, .008), (r * .3, .006), (r * .26, .02), (0, .022)], SATIN, col, 40); B_(b, x, y, z + .02, r * .16, 0, 90)
    [disc(b, x + cos(a) * r * .56, y + sin(a) * r * .56, z + .0085, [(r * .15, 0), (0, .001)], 'plain', '141516', 12) for a in np.linspace(0, 2 * pi, spokes, endpoint=False)]
def belt_(b, C, z, w=.016):      # ремень вокруг шкивов: выпуклая оболочка окружностей (x, y, r)
    P = np.array([(x + cos(a) * r, y + sin(a) * r) for x, y, r in C for a in np.linspace(0, 2 * pi, 40, endpoint=False)]); idx = np.lexsort((P[:, 1], P[:, 0])); P = P[idx]; h = []
    for S in (P, P[::-1]):
        s = []
        for p in S:
            while len(s) > 1 and np.cross(s[-1] - s[-2], p - s[-2]) <= 0: s.pop()
            s.append(p)
        h += s[:-1]
    m = len(h); V, N, F = [], [], []; h = np.array(h)
    for i in range(m): t = h[(i + 1) % m] - h[i - 1]; n = A(t[1], -t[0]) / max(np.linalg.norm(t), 1e-9); V += [(h[i][0] + n[0] * .003, h[i][1] + n[1] * .003, z - w / 2), (h[i][0] + n[0] * .003, h[i][1] + n[1] * .003, z + w / 2)]; N += [(n[0], n[1], 0)] * 2
    b.add(V, N, [(0, 0)] * len(V), [(i * 2, (i * 2 + 2) % (2 * m), (i * 2 + 3) % (2 * m), i * 2 + 1) for i in range(m)], 'plain', '161718'); V2 = [(x - (n[0]) * .004, y - n[1] * .004, z_) for (x, y, z_), n in zip(V, N)]
    b.add([v for i in range(m) for v in (V[i * 2 + 1], V2[i * 2 + 1])], [(0, 0, 1)] * (2 * m), [(0, 0)] * (2 * m), [(i * 2, (i * 2 + 2) % (2 * m), (i * 2 + 3) % (2 * m), i * 2 + 1) for i in range(m)], 'plain', '101112')
def plug(b, p, d, tgt, col, r=.0055):      # свеча с проводом
    p, d = A(*p), A(*d); soft(b, p + d * .012, (.009, .009, .016), .7, 'plain', '202224', 10); pipe(b, [p, p + d * .035, p + d * .06 + A(0, .02, 0), (p + A(*tgt)) / 2 + A(0, .05, 0), A(*tgt) + A(0, .03, 0), tgt], r, 9, 'plain', col, sm=3)
def ribs(b, x0, x1, y0, y1, z0, z1, n, ax, col, layer='rust', t=.008):
    for k in np.linspace(0, 1, n): v = lerp(z0, z1, k); box(b, (x0, y0, v - t / 2), (x1, y1, v + t / 2), layer, col, .002) if ax == 'z' else box(b, (x0, v - t / 2, y0), (x1, v + t / 2, y1), layer, col, .002)
def lower(b, w=.13, L_=.29, top=.27):
    """Блок, поддон, картер сцепления, стартер, фильтр, подушки"""
    soft(b, (0, .17, 0), (w, .11, L_), .12, SATIN, CAST, 26); soft(b, (0, .05, -.02), (w * .85, .055, L_ * .95), .2, SATIN, '3a3c3e', 22); box(b, (-w - .012, .072, -L_), (w + .012, .082, L_), 'rust', '6a6c6e', .003); [B_(b, s * (w + .006), .082, z, .0075) for s in (-1, 1) for z in np.linspace(-L_ + .03, L_ - .03, 9)]
    for s in (-1, 1): ribs(b, s * w - .006, s * w + .006, .095, .25, -L_ + .05, L_ - .05, 9, 'z', '55575a', SATIN); [disc(b, s * (w + .001), .16, z, [(.024, 0), (.022, .004), (.017, .001), (0, .001)], 'rust', 'a8a49a', 20, 90 * s) for z in (-.14, 0, .14)]; soft(b, (s * (w + .03), .1, .08), (.045, .03, .05), .3, 'rust', '4a4c4e', 14); soft(b, (s * (w + .08), .07, .08), (.035, .04, .04), .5, 'plain', '1a1b1c', 14); box(b, (s * (w + .08) - .05, .0, .03), (s * (w + .08) + .05, .03, .13), SATIN, '3a3c3e', .006)
    disc(b, 0, .17, -L_ - .16, [(0, 0), (.09, 0), (.1, .02), (.15, .13), (.165, .15), (.165, .165)], SATIN, '7a7e80', 34); [B_(b, cos(a) * .155, .17 + sin(a) * .155, -L_ + .004, .009, 0, 90) for a in np.linspace(0, 2 * pi, 12, endpoint=False)]; [box(b, (cos(a) * .12 - .004, .17 + sin(a) * .12 - .004, -L_ - .13), (cos(a) * .12 + .004, .17 + sin(a) * .12 + .004, -L_), SATIN, '7a7e80', .001) for a in np.linspace(0, 2 * pi, 10)]
    pipe(b, [(w + .05, .13, -.25), (w + .05, .13, -.06)], .036, 22, 'rust', '35373a'); pipe(b, [(w + .05, .19, -.22), (w + .05, .19, -.12)], .018, 16, 'rust', '35373a'); pipe(b, [(w + .05, .19, -.12), (w + .05, .2, -.09), (w + .12, .22, -.05)], .006, 8, 'plain', 'a02a20', sm=1)      # стартер
    with b.at(-w - .03, .12, -.12, -90): disc(b, 0, 0, 0, [(.034, -.01), (.036, .0), (.036, .07), (.03, .08), (0, .083)], SATIN, 'd8d4c8', 28); [box(b, (cos(a) * .034 - .002, sin(a) * .034 - .002, .045), (cos(a) * .034 + .002, sin(a) * .034 + .002, .075), SATIN, 'b8b4a8', 0) for a in np.linspace(0, 2 * pi, 14, endpoint=False)]
    pipe(b, [(-w - .01, .1, .16), (-w - .03, .3, .17), (-w - .02, .42, .16)], .0045, 7, SATIN, '7a7e80', sm=1); pipe(b, [(-w - .02 + cos(a) * .014, .425 + sin(a) * .014, .16) for a in np.linspace(0, 2 * pi, 14, endpoint=False)], .003, 6, 'plain', 'd8a020', cl=True)      # щуп
def front(b, L_, alt=(.2, .24), pump=(0, .3), hi=1):
    """Привод: коленвал, помпа, генератор, ремень, вентилятор"""
    z = L_ + .035; soft(b, (0, .2, L_ + .01), (.11, .15, .016), .3, SATIN, '9a9ea0', 22); [B_(b, x, y, L_ + .026, .0075, 0, 90) for x, y in ((-.09, .08), (.09, .08), (-.095, .2), (.095, .2), (-.085, .32), (.085, .32))]; pulley(b, 0, .1, z, .068); pulley(b, *pump, z, .052); pulley(b, *alt, z, .034, '4a4c4e', 3); belt_(b, [(0, .1, .068), (*pump, .052), (*alt, .034)], z - .002)
    x, y = alt; disc(b, x, y, L_ - .1, [(0, 0), (.05, .002), (.062, .02), (.064, .05), (.062, .085), (.045, .1), (.02, .105), (0, .105)], SATIN, 'a8acae', 32); [box(b, (x + cos(a) * .05 - .003, y + sin(a) * .05 - .003, L_ - .03), (x + cos(a) * .056 + .003, y + sin(a) * .056 + .003, L_ + .004), 'plain', '202224', 0) for a in np.linspace(0, 2 * pi, 16, endpoint=False)]; [box(b, (x + cos(a) * .06 - .002, y + sin(a) * .06 - .002, L_ - .085), (x + cos(a) * .066 + .002, y + sin(a) * .066 + .002, L_ - .055), 'plain', '1a1b1c', 0) for a in np.linspace(0, 2 * pi, 20, endpoint=False)]
    pipe(b, [(x + .01, y + .065, L_ - .05), (x * .6, .36, L_ - .03)], .009, 8, 'rust', '6a6c6e'); hose(b, [(pump[0] - .06, pump[1], L_ - .01), (pump[0] - .13, pump[1] - .02, L_ + .02), (-.2, .16, L_ + .1)], .02, HOSE)
def carbfilter(b, x, y, z, r=.13, h=.055, col='26282a', lid=SATIN):
    coach_y = lambda P, l, c, n=60: smooth_at(b, x, y, z, P, l, c, n); coach_y([(r * .4, -.02), (r * .9, -.018), (r, -.008), (r, .012)], SATIN, col); coach_y([(r * .93, .012), (r * .93, h - .012)], 'fabric', 'c8b48a'); [box(b, (x + cos(a) * r * .93 - .0015, y + .012, z + sin(a) * r * .93 - .0015), (x + cos(a) * r * .95 + .0015, y + h - .012, z + sin(a) * r * .95 + .0015), 'plain', 'a8946a', 0) for a in np.linspace(0, 2 * pi, 48, endpoint=False)]
    coach_y([(r, h - .012), (r, h + .004), (r * .92, h + .012), (r * .6, h + .009), (r * .55, h + .016), (r * .3, h + .016), (0, h + .017)], lid, col, 64); smooth_at(b, x, y + h + .016, z, [(.014, 0), (.02, .004), (.014, .014), (0, .016)], SATIN, 'c0c4c6', 12)
def smooth_at(b, x, y, z, P, l, c, n=48):
    with b.at(x, y, z): coach.smooth_y(b, P, l, c, n)
def cover(b, c, w, h, L_, col, layer=SATIN, rz=0, fins=7, cap=.14):
    """Клапанная крышка с рёбрами, болтами и пробкой"""
    with b.at(c[0], c[1], c[2], 0, 1, 0, rz):
        soft(b, (0, 0, 0), (w, h, L_), .16, layer, col, 30); box(b, (-w - .01, -.012, -L_ - .008), (w + .01, .004, L_ + .008), layer, col, .004); [box(b, (-w * .72 + k * w * 1.44 / (fins - 1) - .003, h - .004, -L_ * .82), (-w * .72 + k * w * 1.44 / (fins - 1) + .003, h + .009, L_ * .5), layer, tuple(np.minimum(np.array(C(col)) * 1.25 + .05, 1)), .002) for k in range(fins)]
        [B_(b, s * (w + .003), .004, z, .0085) for s in (-1, 1) for z in np.linspace(-L_ * .92, L_ * .92, 5)]
    a = math.radians(rz); smooth_at(b, c[0] - sin(a) * h, c[1] + cos(a) * h, c[2] + L_ * .75, [(.026, -.01), (.028, .008), (.026, .02), (.02, .024), (0, .024)], 'plain', '1c1d1e', 24)
def mot(b, k):
    if k < 2:
        L_ = .27; lower(b, .115, L_); soft(b, (0, .315, 0), (.125, .045, L_), .12, SATIN, 'a0a4a4', 24); ribs(b, -.13, .13, .285, .345, -L_ + .04, L_ - .04, 8, 'z', '8e9294', SATIN, .006); box(b, (-.125, .268, -L_), (.125, .274, L_), 'plain', '2a2624', .001); cover(b, (0, .372, 0), .088, .042, L_ * .95, '26282b' if not k else '7a1c16'); front(b, L_)
        Z = [-.2 + i * .133 for i in range(4)]
        if HD_TEXT: 
            from buildings import text
            with b.at(.0, .4145, -.12, 90, 1, -90): text(b, '1600' if not k else 'ПЕРУН', 0, -.012, 0, .035, SATIN, 'c8ccce', .003)
        # распределитель и провода
        dx, dz = -.15, .06; pipe(b, [(-.1, .24, dz), (dx - .02, .33, dz)], .026, 18, SATIN, '8a8e90'); soft(b, (dx - .025, .35, dz), (.036, .03, .036), .6, 'plain', '3a2420' if not k else 'a02a20', 18); [plug(b, (-.128, .315, z), (-1, .15, 0), (dx - .025 + cos(i * 1.57) * .02, .378, dz + sin(i * 1.57) * .02), '20201f' if not k else 'b02a20') for i, z in enumerate(Z)]; pipe(b, [(dx - .025, .38, dz), (dx - .08, .42, dz - .1), (-.36, .4, -.28), (-.4, .37, -.34)], .0055, 9, 'plain', '20201f', sm=2)
        # выпуск справа по ходу, впуск слева
        for i, z in enumerate(Z):
            box(b, (.12, .275, z - .035), (.132, .34, z + .035), 'rust', RST, .004); [B_(b, .132, .3075, z + s * .028, .007, 90, 90, '7a5a48') for s in (-1, 1)]
            if not k: pipe(b, [(.13, .3, z), (.19, .29, z), (.215, .25, z * .6), (.215, .2, z * .25 - .02)], .023, 16, 'rust', RST, sm=2)
            else: pipe(b, [(.13, .3, z), (.2, .31, z), (.245, .27, z * .8), (.245, .16, z * .4 - .04), (.22, .06, z * .15 - .12)], .021, 18, CHROME, 'c8b494' if i % 2 else 'b8a8a0', sm=2)
        if not k: pipe(b, [(.215, .215, -.03), (.21, .08, -.06), (.2, .02, -.2)], .032, 18, 'rust', RST, sm=1); surf(b, lambda u, v: (.236 + .012 * np.sin(v * 9), .17 + .15 * v, u), np.linspace(-.2, .19, 20), np.linspace(0, 1, 8), SATIN, '9a968e', (1, .3, 0), (lambda P: .012 * 0 + 1 + P[..., 0] * 0,), hem=.004); [B_(b, .244, y, z, .008, 90, 90) for y in (.2, .29) for z in (-.17, .16)]
        else: pipe(b, [(.22, .07, -.14), (.2, .02, -.3)], .034, 18, CHROME, 'b8a898')
        if not k:
            for z in Z: pipe(b, [(-.12, .33, z), (-.17, .37, z * .8), (-.17, .41, z * .4)], .02, 14, SATIN, 'a0a4a6', sm=1)
            soft(b, (-.17, .425, 0), (.035, .03, .1), .3, SATIN, 'a8acae', 18); soft(b, (-.175, .455, 0), (.04, .035, .055), .25, SATIN, 'b8b08a', 18); [B_(b, -.175 + sx_ * .03, .49, s * .042, .006) for s in (-1, 1) for sx_ in (-1, 1)]; carbfilter(b, -.12, .485, -.01, .125, .05, '2b2d30'); hose(b, [(-.18, .5, .1), (-.24, .5, .22), (-.32, .46, .3), (-.34, .4, .38)], .032, '1e1f21', 2)
            pipe(b, [(-.21, .455, .0), (-.25, .4, .05), (-.2, .2, .2)], .005, 7, 'plain', '26221f', sm=1)
        else:
            soft(b, (-.16, .335, 0), (.03, .028, .235), .2, SATIN, 'a8acae', 20)
            for z in Z: pipe(b, [(-.12, .33, z), (-.2, .37, z)], .028, 20, SATIN, 'b0b4b6'); smooth_dir(b, (-.2, .372, z), (-1, .75, 0), [(.029, 0), (.031, .025), (.031, .05), (.028, .055), (.028, .075), (.034, .1), (.045, .115), (.05, .117), (.047, .112), (.034, .098), (.026, .07), (.026, .03), (0, .028)], CHROME, 'd0d4d6'); pipe(b, [(-.185, .4, z - .035), (-.185, .4, z + .035)], .006, 8, 'rust', '8a8e90'); soft(b, (-.165, .37, z), (.011, .02, .011), .6, 'plain', '2a6a3a', 10)
            pipe(b, [(-.16, .395, -.24), (-.16, .395, .24)], .011, 14, CHROME, 'a02a30'); hose(b, [(-.16, .395, -.24), (-.18, .42, -.32), (-.35, .38, -.38)], .009, '2a4a8a')
        hose(b, [(-.02, .34, .27), (-.03, .38, .34), (.1, .4, .42), (.2, .38, .47)], .022, HOSE if not k else '1f4a9a', 2); pipe(b, [(.05, .42, -.2), (.1, .44, -.28), (.2, .4, -.36)], .011, 10, 'plain', HOSE, sm=2)
        return
    # V8
    L_ = .26; lower(b, .13, L_); front(b, L_, (.24, .3), (0, .29)); tw = k == 3; soft(b, (0, .3, 0), (.1, .06, L_ * .9), .2, SATIN, '6a6e70', 20); Z = [-.19 + i * .127 for i in range(4)]
    for s in (-1, 1):
        with b.at(s * .13, .3, s * .012, 0, 1, 0, -s * 42): soft(b, (0, .0, 0), (.075, .05, L_), .14, SATIN, '9a9ea0', 22); ribs(b, -.078, .078, -.035, .035, -L_ + .04, L_ - .04, 7, 'z', '888c8e', SATIN, .006)
        a = math.radians(-s * 42); cover(b, (s * .13 - sin(a) * .062, .3 + cos(a) * .062, s * .012), .062, .034, L_ * .94, '1f4a86' if not tw else '16181a', SATIN if not tw else SATIN, -s * 42, 6)
        for i, z in enumerate(Z):
            z = z + s * .012; plug(b, (s * .235, .29, z + .03), (s, .2, 0), (s * .03 + cos(i) * .02, .47 if not tw else .43, -.23 + sin(i) * .02), 'c8a020' if not tw else 'b02a20')
            if not tw: pipe(b, [(s * .22, .25, z), (s * .3, .25, z), (s * .345, .2, z * .8), (s * .34, .1, z * .4 - .06), (s * .31, .03, z * .1 - .16)], .021, 18, CHROME, 'c8b494' if i % 2 else 'b8a8a4', sm=2)
            else: pipe(b, [(s * .22, .25, z), (s * .29, .26, z), (s * .32, .28, z * .5 + .08), (s * .33, .3, .14)], .02, 16, 'rust', RST, sm=2)
    if not tw:
        for s in (-1, 1): [pipe(b, [(s * .02, .4, z * .6), (s * .07, .39, z), (s * .11, .34, z)], .019, 16, SATIN, 'b4b8ba', sm=1) for z in Z]
        box(b, (-.055, .385, -.1), (.055, .41, .1), SATIN, 'b4b8ba', .008); soft(b, (0, .43, 0), (.05, .035, .075), .22, SATIN, 'c0b27a', 20); [soft(b, (0, .432, s * .085), (.03, .026, .018), .3, SATIN, 'c0b27a', 14) for s in (-1, 1)]; carbfilter(b, 0, .462, 0, .155, .056, 'd4d8da', CHROME); pipe(b, [(0, .37, -.23), (0, .43, -.23)], .024, 16, SATIN, '8a8e90'); soft(b, (0, .45, -.23), (.036, .028, .036), .6, 'plain', 'a02a20', 18); hose(b, [(.02, .35, .26), (.03, .4, .33), (.12, .4, .42), (.2, .38, .47)], .023, 'a02a20', 2)
        return
    soft(b, (0, .425, -.01), (.085, .045, .2), .22, SATIN, '9aa0a4', 26); [box(b, (-.07 + i * .028 - .003, .462, -.17), (-.07 + i * .028 + .003, .477, .13), SATIN, 'c0c4c8', .001) for i in range(6)]; [pipe(b, [(s * .075, .42, z), (s * .11, .39, z), (s * .125, .34, z)], .02, 16, SATIN, 'a8aeb2', sm=1) for z in Z for s in (-1, 1)]; pipe(b, [(0, .37, -.23), (0, .41, -.23)], .024, 16, SATIN, '8a8e90'); soft(b, (0, .425, -.24), (.034, .024, .03), .6, 'plain', 'a02a20', 16)
    for s in (-1, 1):      # турбины по углам, трубы наддува к ресиверу
        c = A(s * .335, .33, .2); th = np.linspace(0, 1.75 * pi, 40); pipe(b, [c + A(0, cos(t) * (.05 + .004 * t), sin(t) * (.05 + .004 * t)) for t in th], [.02 + .004 * t for t in th], 18, 'rust', '7a5240'); c2 = c + A(-s * .0, 0, 0)
        with b.at(*(c + A(s * .03, 0, 0)), 90 * s): disc(b, 0, 0, 0, [(.045, -.03), (.047, 0), (.035, .012), (.035, .03), (.055, .04), (.075, .045)], SATIN, 'c8ccd0', 36)
        c3 = c + A(s * .085, 0, 0); pipe(b, [c3 + A(0, sin(t) * (.055 + .005 * t), cos(t) * (.055 + .005 * t)) for t in th], [.019 + .005 * t for t in th], 18, SATIN, 'c8ccd0'); 
        with b.at(*(c3 + A(s * .01, 0, 0)), 90 * s): disc(b, 0, 0, 0, [(.05, 0), (.052, .03), (.046, .036), (.04, .03), (.036, .005), (0, .004)], CHROME, 'd0d4d6', 34); [pipe(b, [(cos(t) * .012, sin(t) * .012, .012), (cos(t + .5) * .035, sin(t + .5) * .035, .018)], .003, 5, CHROME, 'e0e4e6') for t in np.linspace(0, 2 * pi, 9, endpoint=False)]; disc(b, 0, 0, .01, [(.012, 0), (.008, .018), (0, .02)], CHROME, 'd8a840', 14)
        hose(b, [c3 + A(0, .07, .02), c3 + A(-s * .02, .15, .06), (s * .2, .485, .24), (s * .07, .46, .22), (s * .04, .43, .17)], .029, 'c4c8cc', 3, True, CHROME, 22); clamp_(b, c3 + A(-s * .01, .12, .045), (0, 1, .4), .03); pipe(b, [c + A(0, -.05, 0), c + A(0, -.16, -.04), c + A(-s * .05, -.28, -.2)], .032, 18, 'rust', '6a4a38', sm=1); pipe(b, [c + A(s * .01, .04, 0), c + A(-s * .03, .1, -.04), (s * .16, .36, -.0)], .005, 7, CHROME, 'b8bcc0', sm=1)
        soft(b, c + A(s * .02, .09, -.07), (.022, .022, .03), .6, SATIN, 'a02a20', 14)
    hose(b, [(.02, .33, .26), (.03, .36, .36), (.14, .38, .43), (.2, .38, .47)], .023, '1f4a9a', 2)
HD_TEXT = 1
def smooth_dir(b, p, d, prof, layer, col, n=30):
    d = A(*d); d /= np.linalg.norm(d); p = A(*p); h = np.cross(d, (0, 0, 1.)); h /= np.linalg.norm(h); v = np.cross(d, h); pr = np.array(prof, float); g = np.gradient(pr, axis=0); nr, nx = g[:, 1], -g[:, 0]; l = np.maximum(np.hypot(nr, nx), 1e-9); P, N = [], []
    for (r, x), a, c in zip(pr, nr / l, nx / l):
        for k in range(n + 1): t = 2 * pi * k / n; o = h * cos(t) + v * sin(t); P.append(p + d * x + o * r); N.append(o * a + d * c)
    W = n + 1; F = [(i * W + k, i * W + k + 1, (i + 1) * W + k + 1, (i + 1) * W + k) for i in range(len(pr) - 1) for k in range(n)]; P, N = np.array(P), np.array(N); f = max(F[::7], key=lambda f: np.linalg.norm(np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])))
    if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) @ (N[f[0]] + N[f[2]]) < 0: F = [f[::-1] for f in F]
    b.add(P, N, [(0, 0)] * len(P), F, layer, col)

def bay(b, z0, z1, y, W, wz, wr, col, edge):
    """Отсек: z0 — щит, z1 — рамка радиатора, y — верх, W — полуширина кузова, edge(z) — край проёма капота (x, y)"""
    L_ = z1 - z0; f = y - .5; ya, Ra = wr * .97, wr + .08; dim = tuple(np.array(C(col)) * .8); xi = min(W * .64, W - .27)      # xi — внутренняя стенка у колеса
    box(b, (-W * .8, f - .02, z0), (W * .8, f, z1 + .06), 'plain', '1b1a19', .004); [box(b, (s * W * .42 - .045, f, z0 + .02), (s * W * .42 + .045, f + .07, z1), 'rust', '34322f', .01) for s in (-1, 1)]; box(b, (-W * .5, f, z0 + L_ * .36), (W * .5, f + .05, z0 + L_ * .5), 'rust', '34322f', .012)
    prof = lambda v, z: None
    for s in (-1, 1):      # брызговик крыла: полка, скруглённый край, стенка; над колесом стенка ближе к мотору
        def fn(z, v, s=s):
            ex, ey = edge(z); k = np.exp(-(np.clip(np.abs(z - wz) - .2, 0, 9) / .13) ** 2); xw = W * .8 * (1 - k) + xi * k; top = ey - .035 - .05 * k * 0; a = np.clip(v / .22, 0, 1); c = np.clip((v - .22) / .16, 0, 1); d = np.clip((v - .38) / .62, 0, 1); x = ex + (xw + .035 - ex) * a - .035 * np.sin(c * pi / 2); yy = top - .012 * a - .035 * (1 - np.cos(c * pi / 2)) - d * (top - .047 - f); return s * x, yy, z
        surf(b, fn, sta(z0, z1 + .05, .035), np.concatenate([np.linspace(0, .22, 5), np.linspace(.24, .38, 6), np.linspace(.42, 1, 12)]), 'paint', col, (-s * .6, 1, 0), hem=0, grime=0); [pipe(b, [fn(np.float64(z), np.float64(v)) for v in np.linspace(.4, .98, 9)], .009, 8, 'paint', dim) for z in (z0 + .1, z0 + L_ * .45, z1 - .1) if abs(z - wz) > .12]; [B_(b, *fn(np.float64(z), np.float64(.1)), .009) for z in np.linspace(z0 + .06, z1, 7)]
        if z0 + .06 < wz < z1 + .02:      # опорный стакан стойки
            ex, ey = edge(wz); smooth_at(b, s * (xi + .085), ey - .085, wz, [(.115, -.12), (.105, -.02), (.09, .035), (.082, .045), (.05, .047), (.045, .04), (.02, .04)], 'paint', col, 44); smooth_at(b, s * (xi + .085), ey - .043, wz, [(.05, 0), (.045, .012), (.022, .016), (.02, .026), (0, .028)], 'plain', '232426', 26); B_(b, s * (xi + .085), ey - .017, wz, .012); [B_(b, s * (xi + .085) + cos(a) * .066, ey - .04, wz + sin(a) * .066, .01) for a in (.5, 2.6, 4.7)]
    # щит моторного отсека с шумкой
    surf(b, lambda x, v: (x, lerp(y + .02, f, v), z0 + .012 + .05 * np.exp(-((v - .75) / .12) ** 2) * np.exp(-(x / .2) ** 2)), sta(-W * .86, W * .86, .05), np.linspace(0, 1, 16), 'paint', col, (0, 0, 1), hem=0); surf(b, lambda x, v: (x, y - .1 - .3 * v, z0 + .022 + .004 * np.cos(x * 60) * np.cos(v * 24)), sta(-W * .55, W * .55, .02), np.linspace(0, 1, 22), 'plain', '232425', (0, 0, 1), hem=.006); [disc(b, x, yy, z0 + .028, [(.012, 0), (.01, .005), (0, .006)], 'plain', '101112', 10) for x in (-W * .45, 0, W * .45) for yy in (y - .14, y - .36)]
    # рамка радиатора, радиатор, замок
    r = z1 - .02; ey = edge(z1)[1]; box(b, (-W * .8, ey - .075, r - .03), (W * .8, ey - .045, z1 + .1), 'paint', col, .008); [box(b, (s * W * .62 - .02, f, r - .02), (s * W * .62 + .02, ey - .06, r + .03), 'paint', col, .006) for s in (-1, 1)]; [disc(b, x, ey - .0445, z1 + .04, [(.018, 0), (.014, .002), (0, .001)], 'plain', '101112', 14, 0, 0) for x in np.arange(-W * .6, W * .62, W * .2)]; box(b, (-.05, ey - .05, r + .0), (.05, ey - .025, r + .07), 'rust', '6a6c6e', .005); pipe(b, [(-.02, ey - .03, r + .05), (0, ey - .012, r + .05), (.02, ey - .03, r + .05)], .005, 8, 'rust', 'a8acae', sm=1); pipe(b, [(-.05, ey - .035, r + .03), (-.3, ey - .05, r - .02), (-W * .72, ey - .07, z0 + .2), (-W * .6, y - .1, z0 + .03)], .004, 6, 'plain', '1a1b1c', sm=2)
    if L_ < .32: return
    rw = min(.36, W * .5); box(b, (-rw, f + .06, r - .055), (rw, ey - .1, r - .025), 'plain', '1a1b1c', .003); [box(b, (-rw + .01, lerp(f + .08, ey - .13, i / 25), r - .061), (rw - .01, lerp(f + .08, ey - .13, i / 25) + .004, r - .054), SATIN, '5a5e60', 0) for i in range(26)]; soft(b, (0, ey - .095, r - .042), (rw + .015, .024, .026), .25, 'plain', '222426', 22); smooth_at(b, rw * .55, ey - .075, r - .045, [(.022, 0), (.026, .006), (.026, .014), (.01, .018), (0, .018)], SATIN, 'b8bcbe', 20)
    fr = min(.17, (ey - f) * .36); fy_ = (f + ey) / 2 - .02; pipe(b, [(cos(a) * (fr + .012), fy_ + sin(a) * (fr + .012), r - .085) for a in np.linspace(0, 2 * pi, 40, endpoint=False)], .012, 10, 'plain', '1c1d1f', cl=True); box(b, (-rw + .02, fy_ - .012, r - .075), (-fr, fy_ + .012, r - .06), 'plain', '1c1d1f', .003); box(b, (fr, fy_ - .012, r - .075), (rw - .02, fy_ + .012, r - .06), 'plain', '1c1d1f', .003)
    for i in range(7):
        with b.at(0, fy_, r - .085, 0, 1, 0, i * 360 / 7): soft(b, (.012, fr * .56, 0), (.032, fr * .42, .006), .5, 'plain', '2a2c2e', 14, ry=24)
    disc(b, 0, fy_, r - .11, [(0, 0), (.035, 0), (.04, .01), (.04, .03), (.03, .04), (0, .042)], 'plain', '26282a', 26)
    k = min(1., L_ / 1.0); sh = lambda z: edge(z)[1] - .05
    # аккумулятор на полке, минус и плюс
    bz = z0 + .2; bx = W * .8 - .12; by_ = y - .3
    if abs(bz - wz) < .24: bz = min(z1 - .2, wz + .33) if z1 - wz > .5 else z0 + .13; bx = W * .5 if abs(bz - wz) < .2 else bx
    box(b, (bx - .1, by_ - .015, bz - .14), (bx + .1, by_, bz + .14), 'rust', '3a3c3e', .004); soft(b, (bx, by_ + .085, bz), (.082, .085, .118), .1, 'plain', '1d1e20', 20); box(b, (bx - .084, by_ + .15, bz - .12), (bx + .084, by_ + .172, bz + .12), 'plain', '2c2e31', .004); box(b, (bx - .05, by_ + .05, bz + .117), (bx + .05, by_ + .13, bz + .1205), 'plain', 'd8a020', .001); [smooth_at(b, bx - .03, by_ + .172, bz - .075 + i * .03, [(.01, 0), (.01, .004), (0, .005)], 'plain', '3a3c40', 12) for i in range(6)]
    for s, c in ((-1, '1a1b1c'), (1, 'a02a20')): p = A(bx + .045, by_ + .172, bz + s * .085); smooth_at(b, *p, [(.011, 0), (.009, .018), (0, .018)], 'rust', '9a9a9a', 14); box(b, p + A(-.014, .008, -.014), p + A(.014, .022, .014), 'rust', '8a8c8e', .003); pipe(b, [p + A(0, .015, 0), p + A(-.02, .05, s * .03), p + A(-.16, -.02, s * .05), p + A(-.22, -.2, s * .02)], .009, 10, 'plain', c, sm=2)
    pipe(b, [(bx - .09, by_, bz), (bx - .09, by_ + .18, bz), (bx + .09, by_ + .18, bz), (bx + .09, by_, bz)], .005, 7, 'rust', '6a6c6e', sm=0)
    # вакуумник, бачки, катушка, омыватель, реле
    disc(b, -W * .5, y - .16, z0 + .02, [(0, 0), (.1, 0), (.112, .012), (.112, .035), (.1, .05), (.07, .065), (.035, .07), (0, .072)], SATIN, '26282a', 44); pipe(b, [(-W * .5, y - .16, z0 + .08), (-W * .5, y - .16, z0 + .2)], .019, 16, 'rust', '8a8c8e'); soft(b, (-W * .5, y - .115, z0 + .14), (.032, .03, .055), .4, 'plain', 'd8d0b8', 18); smooth_at(b, -W * .5, y - .087, z0 + .14, [(.02, 0), (.02, .012), (0, .013)], 'plain', '202224', 18); [pipe(b, [(-W * .5 + .02, y - .16, z0 + .1 + i * .035), (-W * .5 + .08, y - .19, z0 + .12 + i * .03), (-W * .3, y - .34, z0 + .05), (-W * .3, f + .1, z0 + .1)], .0035, 6, 'rust', '9a8a5a', sm=2) for i in range(3)]
    tz = z0 + L_ * .72; ox = W * .8 - .1; ox = ox if abs(tz - wz) > .3 else xi - .03; ty = y - .16
    soft(b, (-ox, ty, z1 - .16), (.055, .085, .1), .32, 'plain', 'd4d8cc', 24); soft(b, (-ox, ty - .035, z1 - .16), (.0565, .05, .1015), .32, 'plain', '8ab49a', 20); smooth_at(b, -ox, ty + .083, z1 - .17, [(.024, -.004), (.026, .012), (.02, .018), (0, .018)], 'plain', '1c1d1f', 20); hose(b, [(-ox + .03, ty + .06, z1 - .1), (-ox + .12, ty + .08, z1 - .06), (-rw * .5, ey - .1, r - .06)], .009, HOSE)
    if W > .7: soft(b, (ox, ty, z1 - .15), (.05, .08, .08), .3, 'plain', 'c8d0d8', 22); soft(b, (ox, ty - .03, z1 - .15), (.0515, .05, .0815), .3, 'plain', '3a7ab0', 18); smooth_at(b, ox, ty + .078, z1 - .15, [(.02, 0), (.022, .01), (0, .012)], 'plain', '2050a0', 18)
    with b.at(W * .22, y - .17, z0 + .03): pipe(b, [(0, 0, .02), (0, .11, .02)], .024, 20, SATIN, '3a5a8a'); soft(b, (0, .12, .02), (.018, .018, .018), .7, 'plain', '1a1b1c', 12); box(b, (-.03, .03, 0), (.03, .05, .03), 'rust', '7a7c7e', .004)
    box(b, (-W * .22 - .09, y - .1, z0 + .025), (-W * .22 + .07, y - .04, z0 + .085), 'plain', '1c1d1f', .008); [box(b, (-W * .22 - .08 + i * .037, y - .04, z0 + .035), (-W * .22 - .052 + i * .037, y - .018, z0 + .075), 'plain', ('3a3c40', '8a8c8e', '3a3c40', 'c8a040')[i], .003) for i in range(4)]
    for s in (-1, 1):      # жгут проводов по крылу со скобами
        P = [A(s * (edge(z)[0] - .055), edge(z)[1] - .052, z) for z in np.linspace(z0 + .05, z1 - .02, 14)]; pipe(b, P, .0085, 9, 'plain', '191a1b'); [pipe(b, [p + A(s * .012, -.008, 0), p + A(0, .011, 0), p + A(-s * .012, -.008, 0)], .003, 6, 'rust', '7a7c7e', sm=1) for p in P[1::3]]; pipe(b, [P[-1], P[-1] + A(-s * .05, -.03, .03), P[-1] + A(-s * .1, -.12, .06)], .006, 7, 'plain', '191a1b', sm=1)
    pipe(b, [(W * .74, float(edge(z)[1]) - .035, z) for z in np.linspace(z1 - .02, z0 + .2, 6)], .0045, 7, 'rust', '4a4c4e')      # упор капота
def flat(b, z0, z1, y, W, wz, wr, col, edge):
    """Вагонная компоновка: под крышкой только бачки и печка"""
    z1 = z1 + .08; z0 = z0 - .1; box(b, (-W * .82, y - .3, z0), (W * .82, y - .26, z1), 'plain', '1c1b1a', .004); [box(b, (-W * .84, y - .3, z), (W * .84, y - .02, z + .015), 'paint', col, .003) for z in (z0, z1 - .015)]
    for x, c, cap in ((-W * .5, 'd4d8cc', '1c1d1f'), (W * .5, 'c8d0d8', '2050a0')): soft(b, (x, y - .16, (z0 + z1) / 2), (.09, .08, min(.07, (z1 - z0) * .4)), .3, 'plain', c, 22); smooth_at(b, x, y - .082, (z0 + z1) / 2, [(.024, 0), (.026, .012), (0, .016)], 'plain', cap, 18)
    box(b, (-W * .22, y - .26, z0 + .02), (W * .22, y - .1, z1 - .02), 'plain', '26282a', .02); pipe(b, [(-W * .4, y - .18, (z0 + z1) / 2), (-W * .3, y - .1, (z0 + z1) / 2), (-W * .2, y - .16, (z0 + z1) / 2)], .014, 10, 'plain', HOSE, sm=2)
def lining(b, f, zc, W, col, yb):
    """Изнанка капота: рама жёсткости с окнами и шумкой. f(u, v, o) — точка под поверхностью на глубине o"""
    U = lambda P: None
    cells = [(-.72, -.08, .1, .86), (.08, .72, .1, .86)]
    surf(b, lambda u, v: f(u, v, .012), np.linspace(-.9, .9, 40), np.linspace(.03, .93, 30), 'plain', '26272a', (0, -1, 0), hem=0)
    for t in (.012, .045):
        pass
    fr = lambda u, v: np.min([np.maximum(np.abs(u - (a + c) / 2) - (c - a) / 2, np.abs(v - (d + e) / 2) - (e - d) / 2) for a, c, d, e in cells], 0)
    def lay(u, v): k = np.clip(fr(u, v) / .05, 0, 1); k = k * k * (3 - 2 * k); e = np.clip((.93 - np.abs(u)) / .05, 0, 1) * np.clip((v - .02) / .04, 0, 1) * np.clip((.95 - v) / .03, 0, 1); return f(u, v, .014 + .03 * k * e)
    surf(b, lay, np.linspace(-.93, .93, 90), np.linspace(.02, .95, 66), 'paint', tuple(np.array(C(col)) * .82), (0, -1, 0), (), hem=0)
if __name__ == '__main__':
    import sys, kit
    kit.OUT.clear()
    for k in range(4): b = B(); mot(b, k); print(k, len(b.p), np.isfinite(b.p).all()); b.meta = dict(noground=1); b.done('u_mot%d' % k)
    bake_and_save(sys.argv[sys.argv.index('--') + 1], True, own=True)
