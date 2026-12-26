# Каменоломня, которая уходит под землю, и делянка: колышки, грядка под саженец, вывеска. Яму в рельефе вырезает W.dig(), стены и пандус рисует модель.
# blender -b --factory-startup -P tools/blender/delve.py -- C:/zombi-game/game/3d/kit42 [fast]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, random, numpy as np
import kit
from kit import B, LAMP, bake_and_save
from forge import beam, pole, tube, stone, block, plate, turn, rope, haft, cart2, mk, put, WOOD, WOODD
from math import sin, cos, pi, atan2, degrees
HW, Z0, Z1, ZB, DEEP = 1.45, 2.3, -1.15, -2.1, 2.35      # полуширина, край пандуса, его низ, задняя стена, глубина. HW, Z0, ZB повторены в data.js (DIG)
STONE = ['cfc8b9', 'bdb5a6', 'dcd4c5', 'b0a89a', 'c6bba6']

def rough(b, x, y, z, w, h, d, ry, seed, col):
    q = random.Random(seed)
    with b.at(x, y, z, ry):
        V = [(sx * w / 2 * q.uniform(.92, 1.03), sy * h * q.uniform(.95, 1.03), sz * d / 2 * q.uniform(.9, 1.05)) for sy in (0, 1) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o = mk(V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], .045, 2); put(b, o, 'asphalt', col, 30, .6, .3, .18, ground=0, seed=seed)

def wall(b, along, fixed, lo, hi, face, floor, seed):
    """Кладка из ломаного камня: ряды от пола пандуса до земли, внутрь смотрит неровная грань"""
    q = random.Random(seed); y = -DEEP
    while y < -.02:
        h = min(q.uniform(.34, .5), -y); p = lo + q.uniform(-.25, 0)
        while p < hi:
            w = q.uniform(.5, .95); a, e = max(p, lo), min(p + w, hi); p += w
            if e - a < .12 or floor((a + e) / 2) > y + h: continue
            t = q.uniform(.24, .36); c = q.choice(STONE); m = (a + e) / 2
            rough(b, *((fixed + face * .02 + face * -t / 2, y, m) if along == 'z' else (m, y, fixed + face * .02 + face * -t / 2)), *((t, h * .99, (e - a) * .985) if along == 'z' else ((e - a) * .985, h * .99, t)), 0, q.randrange(9999), c)
        y += h

def quarry():
    b = B(); q = random.Random(4); run = Z0 - Z1; fl = lambda z: -DEEP * min(1, max(0, (Z0 - z) / run)); an = degrees(atan2(DEEP, run))
    [wall(b, 'z', s * HW, ZB, Z0, -s, fl, 11 + s) for s in (1, -1)]; wall(b, 'x', ZB, -HW, HW, 1, lambda x: -DEEP, 23)
    # за кладкой земля: чтобы в щели не было видно неба
    for s in (1, -1): b.add([(s * (HW + .1), 0, Z0), (s * (HW + .1), 0, ZB - .1), (s * (HW + .1), -DEEP - .1, ZB - .1), (s * (HW + .1), -DEEP - .1, Z0)], [(-s, 0, 0)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'gravel', '3a2e22')
    b.add([(-HW, 0, ZB - .1), (HW, 0, ZB - .1), (HW, -DEEP, ZB - .1), (-HW, -DEEP, ZB - .1)], [(0, 0, 1)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'gravel', '3a2e22')
    # пандус и площадка внизу
    b.patch((-HW - .05, 0, Z0 + .05), (0, -DEEP, -run - .05), (2 * HW + .1, 0, 0), 'gravel', '9a8a74', .4); b.patch((-HW - .05, 0, Z0 + .05), (2 * HW + .1, 0, 0), (0, -DEEP, -run - .05), 'gravel', '9a8a74', .4)
    b.patch((-HW - .05, -DEEP, Z1), (2 * HW + .1, 0, 0), (0, 0, ZB - Z1 - .05), 'gravel', '84765f', .4)
    # штольня: крепь и темнота
    b.patch((-.62, -DEEP, ZB + .2), (1.24, 0, 0), (0, 1.8, 0), 'plain', '030304', 3); [pole(b, (s * .72, -DEEP - .1, ZB + .3), (s * .64, -DEEP + 1.84, ZB + .3), .11, .1, 40 + s, 9, 2) for s in (1, -1)]; pole(b, (-.98, -DEEP + 1.9, ZB + .3), (.98, -DEEP + 1.92, ZB + .3), .12, .11, 45, 9, 2, cap=(0, 2))
    [beam(b, (-.55 + i * .22, -DEEP + 2.04, ZB - .05), (-.55 + i * .22, -DEEP + 2.02, ZB + .46), .19, .05, q.choice([WOOD, '8a6e50']), seed=i) for i in range(6)]
    # рельсы вниз и вагонетка на подъёме
    n = 9
    with b.at(-.42, .03, Z0, 0, 1, -an):
        L = (run ** 2 + DEEP ** 2) ** .5; [beam(b, (-.44, .03, -L * (i + .5) / n), (.44, .03, -L * (i + .5) / n), .14, .07, WOODD, seed=i, seg=1) for i in range(n)]; [block(b, (s * .28 - .022, .07, -L), (s * .28 + .022, .13, 0), 'rust', '8a7466', .006) for s in (1, -1)]
        with b.at(0, .1, -L * .5): cart_(b, 9)
    # ступени для людей справа
    for i in range(8): z = Z0 - run * (i + .5) / 8; block(b, (.35, fl(z) - .06, z - .2), (1.36, fl(z) + .1, z + .2), 'planks', q.choice([WOOD, '94795a', '86694a']), .012, 1)
    # венец из брёвен по краю и каменные блоки
    for s in (1, -1): pole(b, (s * (HW + .14), .07, ZB - .1), (s * (HW + .14), .08, Z0 - .25), .1, .09, 60 + s, 8, 3)
    pole(b, (-HW - .3, .08, ZB - .16), (HW + .3, .09, ZB - .14), .1, .1, 66, 8, 3); [pole(b, (s * (HW + .18), -.1, z), (s * (HW + .18), .95, z), .05, .045, int(z * 9) + s, 7, 1) for s in (1, -1) for z in (ZB + .1, ZB + 1.35, ZB + 2.6)]
    [tube(b, [(s * (HW + .18), y, ZB + .1), (s * (HW + .18), y - .05, ZB + .75), (s * (HW + .18), y, ZB + 1.35), (s * (HW + .18), y - .06, ZB + 2.), (s * (HW + .18), y, ZB + 2.6)], [.016] * 5, 5, 'fabric', 'b89c6c', 0, 1) for s in (1, -1) for y in (.86, .5)]
    for i, (x, y, z, w, h, d) in enumerate(((-2.12, 0, .35, .62, .5, .85), (-2.1, 0, -.6, .6, .46, .8), (-2.12, .48, -.1, .55, .42, .8), (-2.1, 0, 1.3, .6, .42, .7))): rough(b, x, y, z, w, h, d, q.uniform(-6, 6), 80 + i, STONE[i % 5])
    # журавль с блоком над ямой
    X, Z = HW + .52, -1.35; pole(b, (X, 0, Z), (X, 2.75, Z), .1, .085, 3, 9, 3); beam(b, (X, 2.62, Z), (.35, 3.1, Z + .5), .1, .12, WOODD, seed=4); beam(b, (X, 1.7, Z), (1.05, 2.86, Z + .32), .07, .08, WOODD, seed=5); beam(b, (X, 2.62, Z), (X + .45, 2.45, Z - .18), .1, .12, WOODD, seed=6, seg=1); [beam(b, (X, .5, Z), (X + dx, 0, Z + dz), .07, .08, WOODD, seed=7, seg=1) for dx, dz in ((.42, 0), (0, .6), (0, -.5))]
    P = (.37, Z + .49); tube(b, [(P[0], 3.05, P[1]), (P[0], .62, P[1])], [.013, .013], 5, 'fabric', 'b89c6c', 0, 1); turn(b, [(.03, -.03), (.09, -.03), (.07, 0), (.09, .03), (.03, .03)], (P[0], 3.05, P[1]), (0, 0, 1), 'rust', '5a5856', 12)
    with b.at(P[0], .15, P[1], 14): block(b, (-.32, 0, -.22), (.32, .38, .22), 'asphalt', 'b8b2a5', .03, 2, wear=.5); [rope(b, (x, .19, 0), (1, 0, 0), .3, .03, 2, .014) for x in (-.17, .17)]; tube(b, [(-.17, .4, 0), (0, .5, 0), (.17, .4, 0)], [.013] * 3, 5, 'fabric', 'b89c6c', 0, 1)
    # фонарь у штольни, кирка, щебень
    b.cyl((.98, -DEEP + 1.45, ZB + .36), (.98, -DEEP + 1.61, ZB + .36), .05, .05, 10, LAMP, 'ffb45a'); b.cyl((.98, -DEEP + 1.61, ZB + .36), (.98, -DEEP + 1.67, ZB + .36), .07, .02, 10, 'rust', '4a4846')
    with b.at(HW + .5, .02, 1.2, 40, 1, 0, 74): haft(b, 0, .85, .02, 'b8905e'); plate(b, [(-.32, .74), (-.1, .84), (.1, .84), (.32, .74), (.1, .89), (-.1, .89)], .035, 'rust', '6a6d70', .003)
    [stone(b, q.uniform(.08, .2), 130 + i, .75, keep=.15, at=(s * q.uniform(HW + .3, HW + .75), 0, q.uniform(.2, 2.2)), col=q.choice(STONE), moss=0, sub=2) for i, s in enumerate([1, 1, 1, 1, 1, -1, -1, 1, 1, -1])]
    b.meta = dict(box=[4.9, 5.0], light=[.98, -.9, -1.5]); b.done('quarry')
def cart_(b, seed):
    plate(b, [(-.38, .26), (.38, .26), (.48, .68), (-.48, .68)], .62, 'rust', '7c6a5c', .012, 1, var=.25); block(b, (-.2, .14, -.42), (.2, .26, .42), 'rust', '4a4744', .008); [turn(b, [(.05, -.04), (.14, -.035), (.14, .01), (.17, .012), (.17, .03), (.05, .035)], (sx * .28, .13, sz * .28), (sx, 0, 0), 'rust', '6a6662', 14) for sx in (1, -1) for sz in (1, -1)]
    q = random.Random(seed); [stone(b, q.uniform(.1, .17), seed + i, .8, keep=.12, at=(q.uniform(-.2, .2), .66 + q.uniform(0, .1), q.uniform(-.24, .24)), col=q.choice(STONE), moss=0, sub=2) for i in range(9)]

def stake():
    b = B(); pole(b, (0, -.15, 0), (.02, .92, 0), .035, .03, 5, 7, 1, layer='planks', col='c8a878'); b.cyl((.017, .74, 0), (.018, .84, 0), .04, .039, 8, 'paint', 'b8402c'); b.patch((.05, .72, .0), (.24, -.05, .05), (0, .12, 0), 'fabric', 'c8462e', .1, both=True); b.done('gv_stake')
def bed():
    """Лунка под саженец: рыхлая земля, колышек с подвязкой"""
    b = B(); b.lathe([(.56, -.04), (.52, .0), (.38, .055), (.2, .1), (0, .11)], 'gravel', '5c422c', 14); q = random.Random(8); [stone(b, q.uniform(.03, .06), 20 + i, .7, keep=.2, at=(cos(i * 1.1) * q.uniform(.2, .45), .05, sin(i * 1.1) * q.uniform(.2, .45)), col='6b4e36', moss=0, sub=1) for i in range(6)]
    pole(b, (.17, 0, .05), (.17, .78, .05), .016, .014, 9, 6, 1, layer='planks', col='c8a878'); tube(b, [(.17, .55, .05), (.05, .56, .03), (0, .54, 0)], [.008] * 3, 4, 'fabric', 'b8402c', 0, 1); b.done('gv_bed')
def sign():
    b = B(); [pole(b, (s * .55, -.15, 0), (s * .55, 1.35, 0), .045, .04, 7 + s, 8, 2) for s in (1, -1)]; [block(b, (-.74, .84 + i * .2, .035), (.74, 1.03 + i * .2, .065), 'planks', ('d8b48a', 'c8a47a', 'd0ac82')[i], .008) for i in range(3)]
    for x, h in ((-.4, .26), (-.1, .34), (.2, .22), (.45, .3)):      # ёлочки краской
        for k in range(3): y = .92 + k * h * .28; w = .1 - k * .025; b.add([(x - w, y, .07), (x + w, y, .07), (x, y + h * .42, .07)], [(0, 0, 1)] * 3, [(0, 0), (1, 0), (.5, 1)], [(0, 1, 2)], 'paint', '2f5a34')
    b.done('gv_sign')

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear(); [f() for f in (quarry, stake, bed, sign)]; print('tris', [(n, sum(len(f) - 2 for f in b.f)) for n, b in kit.OUT]); bake_and_save(a[0], 'fast' in a, own=True)
