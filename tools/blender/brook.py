# Вода и трава: рыбы, рак, лягушка, крыса, бабочки, стрекоза, кузнечик, паук, паутина, муравейник, гнёзда. Собирается вместе с птицами (fowl.py) в 3d/kit44
import math, random, numpy as np
from math import sin, cos, pi
from kit import B, C
import fowl
from fowl import V, mix, ss, loft, ball, flipcheck
M_ = dict(noground=1)

def fin(b, pts, col, tip, n=V(1, 0, 0), th=.0):
    """Плавник: веер от корня pts[0..] к краю; виден с обеих сторон"""
    root, edge = pts; k = len(edge); P = [V(*p) for p in root] + [V(*p) for p in edge]; m = len(root); F = [(min(m - 1, i * m // k), m + i, m + i + 1) for i in range(k - 1)] + [(i, i + 1, m + min(k - 1, (i + 1) * k // m)) for i in range(m - 1)]
    for sg in (1, -1):
        n0 = len(b.p); b.add(P, [n * sg] * len(P), [(0, 0)] * len(P), F if sg > 0 else [f[::-1] for f in F], 'plain', 'ffffff'); b.c[n0:] = [list(np.asarray(C(col if i < m else tip))[:3]) + [1.] * (len(b.c[n0]) - 3) for i in range(len(P))]
# длина, высота и толщина в долях длины, цвета спины/бока/брюха, рисунок
FISH = dict(
 carp=dict(L=.30, h=.40, w=.17, back='7a5a20', side='d8a43c', belly='f0d890', fin='a86a28', tip='c88a3c'),
 pike=dict(L=.75, h=.16, w=.12, back='3a4a24', side='6a7c3a', belly='e4e0c0', fin='8a5a2c', tip='b06a30', spot='c8c878', snout=1),
 perch=dict(L=.32, h=.30, w=.16, back='3c4a26', side='8a9a4a', belly='f0ecd4', fin='c8402a', tip='e0502c', bars='232c18', spiky=1),
 catfish=dict(L=1.15, h=.17, w=.17, back='1c1e1c', side='34362e', belly='a8a28c', fin='26261f', tip='3a382e', whisk=1),
 bream=dict(L=.45, h=.46, w=.11, back='5a5648', side='b8a878', belly='ece4c8', fin='4a463c', tip='6a6454'),
 mutant=dict(L=.42, h=.34, w=.20, back='2c4a2a', side='78b848', belly='d8f090', fin='8a3a7a', tip='c860b0', spot='c8ff60', three=1))
def fish(k, q):
    r = random.Random(k); L, H, W = q['L'], q['h'] * q['L'] / 2, q['w'] * q['L'] / 2; f = lambda t: max(.02, sin(pi * min(1, t ** .72)) ** .8 * (1 - .10 * t)) if not q.get('snout') else max(.03, min(1, (t / .30) ** .8) * (1 - max(0, t - .72) / .34) ** .8)
    if q.get('whisk'): f = lambda t: max(.03, min(1, (t / .10) ** .5) * (1 - ss(.25, 1.05, t) * .92))
    def skin(t, u, a=0.):
        c = mix(q['belly'], q['side'], ss(-.75, -.2, u)); c = mix(c, q['back'], ss(.25, .85, u))
        if q.get('bars') and .22 < t < .9 and u > -.4 and sin(t * 44) > .35: c = mix(c, q['bars'], .8)
        if q.get('spot') and r.random() < .22 and abs(u) < .8: c = mix(c, q['spot'], .7)
        c = mix(c, q['back'], .5) if .205 < t < .235 and abs(u) < .7 else c; return np.asarray(c)[:3] * r.uniform(.90, 1.08)
    # t: 0 — нос, 1 — хвост; половины стыкуются на .56
    def half(a, z, n): T = np.linspace(a, z, n); return [(0, L * (.5 - t)) for t in T], [(W * f(t), H * f(t)) for t in T], T
    b = B(); P, R, T = half(.0, .60, 15); loft(b, P, R, lambda i, u: skin(i * .60, u), 16); f0 = len(b.f); ez = L * (.5 - (.10 if not q.get('snout') else .17)); et = .5 - ez / L; ew = W * f(et)
    for s in (1, -1):
        rr = max(.006, L * .022); p = V(s * ew * .86, H * f(et) * .32, ez); ball(b, p, rr, 'e8d060' if k != 'mutant' else 'ff5a3a', 10); ball(b, p + V(s * rr * .55, 0, 0), rr * .68, '0a0a0a', 8)
        z = L * .24; fin(b, ([(s * W * .8, -H * .35, z), (s * W * .8, -H * .55, z)], [(s * (W + L * .10), -H * .35, z - L * .06), (s * (W + L * .11), -H * .6, z - L * .09), (s * (W + L * .06), -H * .8, z - L * .09)]), q['fin'], q['tip'], V(0, 1, 0))
        fin(b, ([(s * W * .4, -H * .9, L * .08), (s * W * .4, -H * .9, L * .03)], [(s * W * .7, -H * 1.35, L * .02), (s * W * .7, -H * 1.3, -L * .04)]), q['fin'], q['tip'])
        if q.get('whisk'): b.tube([(s * W * .7, -H * .1, L * .47), (s * W * 1.6, H * .3, L * .55), (s * W * 2.3, H * .1, L * .42)], L * .004, 5, 'plain', '2a2a24'); b.tube([(s * W * .3, -H * .6, L * .47), (s * W * .5, -H * 1.2, L * .52)], L * .003, 5, 'plain', '8a8470')
    if q.get('three'): ball(b, V(0, H * f(.14) * 1.0, L * .36), L * .034, 'ff5a3a', 10); ball(b, V(0, H * f(.14) * 1.0 + L * .024, L * .372), L * .022, '0a0a0a', 8); fin(b, ([(0, H * .8, L * .30), (0, H * .8, L * .22)], [(L * .05, H * 1.7, L * .24), (L * .03, H * 1.5, L * .16)]), q['fin'], q['tip'])
    zs = np.linspace(.08, -.10, 8) if not q.get('snout') else np.linspace(-.12, -.24, 6); hh = lambda z: H * f(.5 - z) * .9
    if q.get('spiky'): zs = np.linspace(.16, -.10, 9)
    fin(b, ([(0, hh(z), L * z) for z in zs], [(0, hh(z) + L * (.10 if q.get('spiky') else .075) * (1 - .5 * i / len(zs)) * (1 if not q.get('spiky') or i % 2 else .6), L * (z - .03)) for i, z in enumerate(zs)]), q['back'], q['fin']); flipcheck(b, 0, 0); b.meta = dict(noground=1, len=L); b.done('fi_' + k + '_b')
    b = B(); P, R, T = half(.54, .98, 10); piv = L * (.5 - .57); P = [(y, z - piv) for y, z in P]; loft(b, P, R, lambda i, u: skin(.54 + i * .44, u), 16); z1 = L * -.48 - piv; h1 = H * .2
    E = [(0, H * 1.0, z1 - L * .17), (0, H * .62, z1 - L * .12), (0, H * .18, z1 - L * .085), (0, -H * .18, z1 - L * .085), (0, -H * .62, z1 - L * .12), (0, -H * 1.0, z1 - L * .17)]
    if q.get('whisk'): E = [(0, y * .8, z1 - L * .09 - abs(y) * .0) for y in np.linspace(H, -H, 6)]
    fin(b, ([(0, h1, z1 + L * .02), (0, -h1, z1 + L * .02)], E), q['fin'], q['tip']); fin(b, ([(0, -hh(-z) * .95, L * -z - piv) for z in (.16, .22, .28)], [(0, -hh(-z) - L * .07, L * (-z - .04) - piv) for z in (.16, .22, .28)]), q['fin'], q['tip'])
    flipcheck(b, 0, 0); b.meta = dict(noground=1, hz=round(piv, 4)); b.done('fi_' + k + '_t')
def crab():
    b = B(); r = random.Random(5); col = lambda t, u: np.asarray(mix('8a5a3a', '4a2c1c', ss(-.2, .7, u)))[:3] * r.uniform(.88, 1.08) * (.78 if int(t * 12) % 2 and t > .45 else 1)
    loft(b, [(.016, z) for z in np.linspace(.065, -.075, 15)], [(.019 * w, .015 * w) for w in (.15, .5, .8, .95, 1, 1, .95, .9, .86, .8, .74, .68, .6, .5, .3)], col, 14)
    for s in (1, -1):
        b.tube([(s * .013, .016, .04), (s * .036, .024, .062), (s * .03, .02, .092)], .0055, 7, 'plain', '7a4a2e')
        with b.at(s * .03, .019, .108, ry=s * -8): fowl.loft(b, [(0, z) for z in np.linspace(-.02, .034, 7)], [(.011 * w, .008 * w) for w in (.5, .9, 1, .9, .7, .45, .1)], col, 9); b.cyl((s * -.009, 0, .004), (s * -.004, 0, .032), .004, .001, 6, 'plain', '5a3420')
        for i in range(4): z = .025 - i * .017; b.tube([(s * .014, .014, z), (s * .034, .022, z - .002), (s * .046, .001, z - .008)], .0021, 5, 'plain', '6a4028')
        b.tube([(s * .006, .022, .062), (s * .02, .04, .10), (s * .045, .036, .135)], .0011, 4, 'plain', '8a5a3a'); ball(b, V(s * .008, .026, .058), .0034, '0a0a0a', 7)
    for i in range(5): a = (i - 2) * .42; fowl.feather(b, V(0, .012, -.07), V(sin(a), -.1, -cos(a)), V(0, 1, 0), .034, .02, '6a4028', '8a5a3a')
    flipcheck(b, 0, 0); b.meta = M_; b.done('fi_crab')
def frog():
    b = B(); r = random.Random(6); col = lambda t, u: np.asarray(mix('d8d8a0', mix('4a8a34', '2c5a20', .6 if r.random() < .25 else 0), ss(-.35, .1, u)))[:3] * r.uniform(.92, 1.06)
    loft(b, [(.022 + .020 * ss(.1, .8, t), -.045 + .09 * t) for t in np.linspace(0, 1, 11)], [(.026 * w, .017 * w) for w in (.25, .6, .85, 1, 1.05, 1.05, 1, .95, .85, .65, .2)], col, 14)
    for s in (1, -1):
        p = V(s * .016, .056, .026); ball(b, p, .0082, '5a9a3c', 9); ball(b, p + V(s * .003, .002, .003), .0068, 'e8c030', 9); ball(b, p + V(s * .0055, .003, .005), .0042, '0a0a0a', 7)
        b.tube([(s * .02, .024, -.03), (s * .046, .026, .004), (s * .036, .006, -.036), (s * .05, .002, .0)], .0072, 8, 'plain', '3e7a2c'); b.tube([(s * .021, .028, .022), (s * .036, .014, .03), (s * .034, .001, .042)], .0045, 7, 'plain', '4a8a34')
        for a in (-.5, 0, .5): b.cyl((s * .05, .002, 0), (s * .05 + sin(a) * .018, .0015, cos(a) * .018), .0022, .0012, 5, 'plain', '3e7a2c'); b.cyl((s * .034, .001, .042), (s * .034 + sin(a) * .01, .001, .042 + cos(a) * .01), .0018, .001, 5, 'plain', '4a8a34')
    flipcheck(b, 0, 0); b.meta = M_; b.done('fi_frog')
def rat():
    b = B(); r = random.Random(7); col = lambda t, u: np.asarray(mix('a89888', mix('5a4c40', '3c3028', r.random() * .7), ss(-.5, .1, u)))[:3] * r.uniform(.92, 1.06)
    loft(b, [(.045 + .022 * sin(t * pi) - .01 * t, -.10 + .24 * t) for t in np.linspace(0, 1, 17)], [(.036 * w, .042 * w) for w in (.25, .7, .95, 1.1, 1.15, 1.12, 1.02, .92, .84, .78, .76, .78, .76, .64, .46, .3, .1)], col, 16)
    for s in (1, -1):
        ball(b, V(s * .020, .064, .10), .0052, '0a0a0a', 8); fowl.feather(b, V(s * .018, .074, .078), V(s * .7, 1, -.2), V(0, .2, 1), .026, .026, 'c89a8a', '8a6a5c')
        for z, l in ((.055, .03), (-.055, .042)): b.cyl((s * .024, .034, z), (s * .03, .008, z + .008), .013 if l > .04 else .009, .005, 8, 'plain', '4a3c32'); b.cyl((s * .03, .004, z), (s * .031, .003, z + l), .0045, .002, 6, 'plain', 'c89a8a')
        for a in (-.3, 0, .3): b.cyl((s * .008, .042, .128), (s * .045, .042 + a * .04, .132), .0005, .0003, 3, 'plain', 'd8d0c4')
    ball(b, V(0, .040, .143), .0055, 'c88078', 7); b.tube([(0, .038, -.095), (.006, .018, -.14), (.018, .007, -.19), (.004, .005, -.25), (-.016, .005, -.30)], .0045, 7, 'plain', 'c08c80'); flipcheck(b, 0, 0); b.meta = M_; b.done('fi_rat')
def bugs():
    for i, (a, c, d) in enumerate((('e8762a', '201812', 'f8f0e0'), ('f4e04a', '3a3420', 'e88a28'), ('f6f6f2', '4a4a48', 'c8c8c4'), ('3a78d8', '14203c', 'a8d0f8'))):   # крыло бабочки справа, корень в нуле, лежит в плоскости XZ
        b = B()
        for O in ([(0, .012), (.035, .062), (.075, .074), (.088, .052), (.072, .018), (.030, -.002)], [(0, .0), (.030, .004), (.062, .004), (.070, -.024), (.050, -.052), (.022, -.040)]):
            P = [V(x, 0, z) for x, z in O]; cen = sum(P) / len(P); Q = [cen] + [cen + (p - cen) * .62 for p in P] + P; n = len(P); F = [(0, 1 + i_, 1 + (i_ + 1) % n) for i_ in range(n)] + [(1 + i_, 1 + n + i_, 1 + n + (i_ + 1) % n, 1 + (i_ + 1) % n) for i_ in range(n)]; K = [C(d)] + [mix(a, d, .25)] * n + [mix(a, c, .85)] * n
            for sg in (1, -1): n0 = len(b.p); b.add(Q, [(0, sg, 0)] * len(Q), [(0, 0)] * len(Q), F, 'plain', 'ffffff'); b.c[n0:] = [list(np.asarray(k)[:3]) + [1.] * (len(b.c[n0]) - 3) for k in K]
        flipcheck(b, 0, 0); b.meta = M_; b.done(f'bug_fly{i + 1}')
    b = B(); loft(b, [(.004, z) for z in np.linspace(.035, -.04, 9)], [(.0055 * w, .0055 * w) for w in (.4, 1, .6, 1.1, 1, .7, .8, .7, .2)], lambda t, u: C('2a2018')[:3], 8); [b.tube([(s * .002, .006, .034), (s * .014, .012, .058)], .0007, 4, 'plain', '2a2018') for s in (1, -1)]; flipcheck(b, 0, 0); b.meta = M_; b.done('bug_body')
    b = B(); loft(b, [(0, z) for z in np.linspace(.035, -.09, 13)], [(.0075 * w, .0075 * w) for w in (.7, 1.25, .8, 1.3, 1.3, .7, .5, .5, .5, .5, .5, .55, .3)], lambda t, u: np.asarray(mix('1c6a8a', '2ab0a0', .5 + .5 * sin(t * 60)))[:3], 9); [ball(b, V(s * .007, .003, .032), .0062, '6a3a1c', 8) for s in (1, -1)]
    for s in (1, -1):
        for z, a in ((.006, .1), (-.006, -.28)): fowl.feather(b, V(s * .003, .008, z), V(s, 0, a), V(0, 1, 0), .085, .019, 'cfe4ea', 'eaf6fa')
    flipcheck(b, 0, 0); b.meta = M_; b.done('bug_dragon')
    b = B(); loft(b, [(.012 + .004 * t, .028 - .06 * t) for t in np.linspace(0, 1, 9)], [(.006 * w, .008 * w) for w in (.6, 1.1, 1.1, 1.1, 1, .9, .8, .6, .2)], lambda t, u: np.asarray(mix('a8b850', '5a8a2c', ss(-.3, .3, u)))[:3], 9)
    for s in (1, -1): b.tube([(s * .006, .012, -.002), (s * .012, .034, -.024), (s * .015, .001, -.044)], .0021, 6, 'plain', '4a7a26'); [b.tube([(s * .005, .010, z), (s * .016, .012, z + .004), (s * .02, .0, z + .006)], .001, 4, 'plain', '5a8a2c') for z in (.018, .008)]; b.tube([(s * .002, .018, .027), (s * .01, .03, .062)], .0005, 3, 'plain', '3a5a1c')
    flipcheck(b, 0, 0); b.meta = M_; b.done('bug_hop')
    b = B(); ball(b, V(0, .02, -.012), .017, '2c2420', 10); ball(b, V(0, .018, .012), .010, '3a2e26', 9)
    for s in (1, -1):
        for i in range(4): a = -.9 + i * .6; b.tube([(s * .006, .018, .012), (s * .04 * cos(a), .042, .012 + .04 * sin(a)), (s * .075 * cos(a), .0, .012 + .075 * sin(a))], .0015, 5, 'plain', '2a2018')
        ball(b, V(s * .004, .023, .020), .0018, 'd83a28', 5)
    flipcheck(b, 0, 0); b.meta = M_; b.done('bug_spider')
    b = B(); r = random.Random(3); R_ = [(a + r.uniform(-.05, .05), r.uniform(.8, 1.)) for a in np.linspace(0, pi / 2, 7)]; at = lambda i, k: V(cos(R_[i][0]) * R_[i][1] * k, sin(R_[i][0]) * R_[i][1] * k, .22 * k * sin(R_[i][0] * 2))   # паутина в углу: лежит между двумя стенами
    for i in range(7): b.cyl(at(i, .0), at(i, 1), .0016, .001, 3, 'plain', 'd8d8d4', caps=False)
    for k in np.linspace(.14, .95, 10): [b.cyl(at(i, k), (at(i, k) + at(i + 1, k)) / 2 * .965, .0011, .0011, 3, 'plain', 'c8c8c4', caps=False) or b.cyl((at(i, k) + at(i + 1, k)) / 2 * .965, at(i + 1, k), .0011, .0011, 3, 'plain', 'c8c8c4', caps=False) for i in range(6)]
    b.meta = M_; b.done('bug_web')
    b = B(); r = random.Random(8); n = 22; P = []; F = []; K = []
    for j in range(9):
        t = j / 8
        for i in range(n): a = i / n * 2 * pi; w = .62 * (1 - t) ** .8 * (1 + .10 * sin(a * 3 + 1) + r.uniform(-.05, .05)); P.append((cos(a) * w, .42 * ss(0, 1, t) ** .8, -sin(a) * w)); K.append(list(np.asarray(mix('6a4a2c', '9a7444', r.random()))[:3]) + [1.])
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(8) for i in range(n)]; Q = np.array(P); b.add(P, [V(p[0], .5, p[2]) / max(.1, np.linalg.norm(V(p[0], .5, p[2]))) for p in P], [(0, 0)] * len(P), F, 'plain', 'ffffff'); b.c[-len(P):] = [k[:len(b.c[-1])] for k in K]
    for i in range(150): a = r.uniform(0, 2 * pi); t = r.random(); w = .62 * (1 - t) ** .8; p = V(cos(a) * w, .42 * ss(0, 1, t) ** .8 + .006, sin(a) * w); d = V(r.uniform(-1, 1), r.uniform(-.3, .5), r.uniform(-1, 1)); d = d / np.linalg.norm(d); b.cyl(p - d * .04, p + d * .04, .0035, .002, 4, 'plain', r.choice(('5a3a1c', '8a6236', 'a8824c', '3a2a18')))
    b.meta = {}; b.done('bug_hill')
def nests():
    def cup(b, r):
        for i in range(260): a = r.uniform(0, 2 * pi); t = r.random(); w = .07 + .085 * t + r.uniform(-.008, .008); y = .015 + .075 * t; d = V(-sin(a), r.uniform(-.35, .35), cos(a)) + V(cos(a), 0, sin(a)) * r.uniform(-.4, .4); d = d / np.linalg.norm(d); p = V(cos(a) * w, y, sin(a) * w); l = r.uniform(.04, .085); b.cyl(p - d * l, p + d * l, .0032, .0018, 4, 'plain', r.choice(('6a4e2e', '8a6a40', '4a3420', 'a88a58')))
        b.lathe([(.001, .02), (.06, .022), (.10, .05), (.125, .085)], 'plain', '4a3826', 14); b.lathe([(.14, .085), (.12, .03), (.05, .004), (.001, .0)], 'plain', '5a4228', 14)
    r = random.Random(1); b = B(); cup(b, r); [ball(b, V(cos(a) * .036, .048, sin(a) * .036), .026, c, 10) for a, c in ((0, 'a8c8c8'), (1.6, 'b4d0cc'), (3.2, 'a0c0c4'), (4.7, 'b0ccc8'))]; b.meta = M_; b.done('nest_egg')
    r = random.Random(1); b = B(); cup(b, r)
    for a in (.4, 2.5, 4.6):
        x, z = cos(a) * .04, sin(a) * .04; ball(b, V(x, .06, z), .034, '8a7a6a', 10); ball(b, V(x * 1.1, .108, z * 1.1), .022, 'a08a7a', 10)
        for s in (1, -1): ball(b, V(x * 1.1 + s * .014, .114, z * 1.1 + .013), .005, '0a0a0a', 6)
        b.cyl((x * 1.1, .118, z * 1.1), (x * 1.25, .152, z * 1.25), .014, .017, 8, 'plain', 'e8b030', caps=False); b.cyl((x * 1.1, .118, z * 1.1), (x * 1.22, .146, z * 1.22), .010, .013, 8, 'plain', 'e05038')
    b.meta = M_; b.done('nest_kid')
def all():
    for k, q in FISH.items(): fish(k, q)
    crab(); frog(); rat(); bugs(); nests()
