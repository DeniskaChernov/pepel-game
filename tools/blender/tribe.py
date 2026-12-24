# Двадцатый набор: приметы дорожных кланов. Полка с сапогами, стол людоедов, весы, самолётные кресла, костяные подвески, свечи, мойка, колокол, лежбище сонных, алтарь розетки, трофеи, шатёр, манекены, контора, штаб детей, гробы, дверь, клетка, логово орды.
# blender -b -P tools/blender/tribe.py -- C:/zombi-game/game/3d/kit20 [fast] [only имя…]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, random
from kit import *
import kit
from buildings import text
from yard import sheet, loop
R = random.Random(2020); U = R.uniform; sin, cos, pi = math.sin, math.cos, math.pi; WD, DK, IR = 'a8845c', '7a5c40', '5a5e60'
def post(b, x, z, h, r=.05, col=WD, y=0): b.cyl((x, y, z), (x + U(-.02, .02), y + h, z), r, r * .88, 9, 'planks', col)
def rag(b, p, w, h, col, n=5):
    for i in range(n): b.patch((p[0] + w * i / n, p[1] - h * U(.7, 1), p[2]), (w / n * .96, 0, 0), (0, h * .95, 0), 'fabric', col, both=True)
def candle(b, x, z, y=0, h=.12, r=.022): b.lathe([(0, 0)]) if 0 else None; b.cyl((x, y, z), (x, y + h, z), r, r * .92, 9, 'plain', 'f0e4c4'); b.cyl((x, y, z), (x, y + .012, z), r * 1.9, r * 1.3, 9, 'plain', 'e4d4ae'); b.lathe_at = 0; b.cyl((x, y + h, z), (x, y + h + .045, z), .011, .002, 7, LAMP, 'ffd890')
def bone(b, p0, p1, r=.014):
    b.cyl(p0, p1, r, r * .85, 7, 'plain', 'e0d6be'); d = norm(np.array(p1) - p0)
    for p in (p0, p1):
        for s in (1, -1):
            c = np.array(p) + np.array([d[1], -d[0], 0]) * r * .9 * s
            with b.at(*c): b.lathe([(0, -r * 1.2), (r * 1.1, -r * .5), (r * 1.1, r * .5), (0, r * 1.2)], 'plain', 'e0d6be', 7)
def skull(b, x, y, z, ry=0, k=1):
    with b.at(x, y, z, ry, k):
        b.lathe([(0, .19), (.05, .18), (.085, .14), (.092, .095), (.076, .05), (.05, .03), (0, .03)], 'plain', 'e4dac2', 14); b.box((-.045, -.02, .02), (.045, .045, .085), 'plain', 'dcd0b4', .015, bottom=True)
        for s in (1, -1): b.cyl((s * .034, .09, .06), (s * .034, .09, .095), .022, seg=10, layer='plain', col='201a16')
        b.cyl((0, .055, .07), (0, .055, .098), .01, seg=6, layer='plain', col='201a16'); [b.box((-.034 + i * .014, .004, .083), (-.024 + i * .014, .022, .089), 'plain', 'f0e8d4', .002, bottom=True) for i in range(5)]
def boot(b, x, y, z, k, col, ry=0):
    with b.at(x, y, z, ry, k):
        b.box((-.045, 0, -.09), (.045, .022, .17), 'plain', '1c1a18', .009, bottom=True); b.box((-.042, .02, -.02), (.042, .085, .165), 'fabric', col, .034, bottom=True); b.lathe([(.04, .02), (.049, .05), (.047, .16), (.056, .3), (.05, .305), (.042, .25)], 'fabric', col, 12); [b.cyl((-.03, .1 + i * .035, .044), (.03, .1 + i * .035, .044), .004, seg=5, layer='bark', col='d8c8a0') for i in range(4)]
def boots():
    b = B()
    for x in (-1.25, 0, 1.25): [post(b, x, z, 1.05 if z < 0 else .5, .03) for z in (-.2, .2)]
    for y, z in ((.16, .08), (.62, -.1)): [b.box((-1.3, y, z - .15 + i * .1), (1.3, y + .03, z - .06 + i * .1), 'planks', WD, .008, bottom=True) for i in range(3)]
    C_ = ['3a2c22', '6a4a30', '2a2e34', 'c84a5a', '5a6a4a', '1e1c1c', '8a6a4a', '4a5a74']
    for r, y, z in ((0, .19, .0), (1, .65, -.14)):
        for i in range(8): x = -1.12 + i * .32; k = [1, .8, 1.12, .55, .95, 1.05, .6, .9][(i + r * 3) % 8]; [boot(b, x + s * .058 * k, y, z, k, C_[(i * 3 + r) % 8], U(-9, 9)) for s in (1, -1)]
    b.box((-.62, .98, -.23), (.62, 1.22, -.19), 'plain', 'f0e4c4', .01, bottom=True); text(b, 'РАЗУВАЙТЕСЬ', 0, 1.055, -.188, .115, 'plain', 'a02a1c', .004); b.meta = dict(box=[2.7, .6]); b.done('t_boots')
def bowl(b, x, y, z, soup='a8643c'): 
    with b.at(x, y, z): b.lathe([(0, .01), (.05, 0), (.085, .05), (.095, .06), (.085, .062), (.075, .048)], 'plain', 'e4dcc8', 14); b.lathe([(.078, .05), (0, .052)], 'plain', soup, 12); b.cyl((.05, .05, .02), (.16, .1, .05), .006, seg=5, layer='rust', col='c0c4c6')
def table():
    b = B()
    for i in range(5): b.box((-1.7, .72, -.44 + i * .178), (1.7, .765, -.272 + i * .178), 'planks', [WD, 'b8946a', '9c7850'][i % 3], .01, bottom=True)
    for x in (-1.35, 1.35): [b.cyl((x, 0, s * .4), (x, .74, -s * .2), .045, seg=8, layer='planks', col=DK) for s in (1, -1)]
    b.cyl((-1.35, .3, 0), (1.35, .3, 0), .03, seg=8, layer='planks', col=DK); sheet(b, -.55, .55, .78, .0, 0, 'e8e0cc') if 0 else b.box((-.5, .766, -.44), (.5, .772, .44), 'fabric', 'c84a40', .003, bottom=True)
    for i in range(5): b.box((-.5 + i * .22, .773, -.44), (-.42 + i * .22, .775, .44), 'fabric', 'f0e6d2', .001)
    for s in (1, -1):
        b.box((-1.6, .42, s * .82 - .13), (1.6, .465, s * .82 + .13), 'planks', WD, .01, bottom=True); [b.box((x - .04, 0, s * .82 - .11), (x + .04, .43, s * .82 + .11), 'planks', DK, .01) for x in (-1.2, 1.2)]
        for i in range(5): bowl(b, -1.35 + i * .67, .77, s * .28)
    with b.at(0, .77, 0): b.lathe([(0, .0), (.15, 0), (.21, .08), (.215, .2), (.19, .27), (.205, .285), (.185, .285), (.17, .25)], 'rust', '3a3a3c', 20); b.lathe([(.18, .24), (0, .246)], 'plain', '9a5030', 18); [b.cyl((s * .2, .2, 0), (s * .27, .23, 0), .016, seg=7, layer='rust', col='3a3a3c') for s in (1, -1)]; b.cyl((.04, .24, .03), (.17, .5, .1), .012, seg=7, layer='planks', col='d0ac78'); bone(b, (-.09, .25, .04), (-.02, .34, .09), .016)
    for x in (-.9, .85): candle(b, x, 0, .766, .16)
    b.meta = dict(box=[3.4, 1.0]); b.done('t_table')
def scale():
    b = B(); b.box((-.6, 0, -.45), (.6, .13, .45), 'rust', '6a7276', .02); b.patch((-.54, .134, .4), (1.08, 0, 0), (0, 0, -.8), 'rust', 'b0b4b2'); b.box((-.1, .12, -.62), (.1, 1.3, -.44), 'paint', '3f7a68', .03, bottom=True)
    b.cyl((0, 1.55, -.52), (0, 1.55, -.42), .3, seg=28, layer='paint', col='3f7a68'); b.cyl((0, 1.55, -.42), (0, 1.55, -.405), .265, seg=28, layer='plain', col='f4eedc'); [b.box((-.006 + .22 * sin(a) , 1.55 + .22 * cos(a) - .014, -.405), (.006 + .22 * sin(a), 1.55 + .22 * cos(a) + .014, -.398), 'plain', '2a2826', .001) for a in [i * pi / 6 for i in range(12)]]; b.cyl((0, 1.55, -.396), (.13, 1.69, -.396), .009, .003, 6, 'paint', 'c83a2a'); b.cyl((0, 1.55, -.4), (0, 1.55, -.385), .022, seg=10, layer='rust', col='3a3a3a')
    text(b, 'ДО 200 КГ', 0, 1.36, -.415, .05, 'paint', '2a2826', .003)
    for s in (1, -1): post(b, 1.1 if s > 0 else 2.5, -.3, 2.1, .06, DK)
    b.cyl((1.0, 2.05, -.3), (2.6, 2.05, -.3), .035, seg=8, layer='rust', col=IR)
    for i, x in enumerate((1.35, 1.7, 2.1)):
        b.tube([(x, 2.05, -.3), (x, 1.88, -.3), (x + .05, 1.8, -.3), (x, 1.75, -.3), (x - .05, 1.8, -.3)], .009, 6, 'rust', 'a8acac')
        with b.at(x, 1.04 + i * .12, -.3, i * 40): b.lathe([(0, 0), (.06, .02), (.12, .14), (.13, .32), (.085, .52), (.04, .68), (.03, .72), (0, .73)], 'fabric', ['c87a6a', 'b86450', 'd08a78'][i], 14); b.cyl((0, .7, 0), (0, .77, 0), .022, seg=8, layer='plain', col='ece2ca'); [b.lathe([(r - .002, y - .01), (r + .008, y), (r - .002, y + .01)], 'bark', 'dcc89c', 14) for y, r in ((.2, .124), (.38, .118))]
    b.box((1.0, 0, .1), (2.6, .85, .6), 'planks', 'c4a47c', .02); b.box((.95, .85, .05), (2.65, .92, .65), 'planks', 'e0c8a0', .015, bottom=True); b.box((1.3, .921, .2), (1.62, .95, .5), 'planks', 'd8bc90', .01, bottom=True); b.box((1.4, .95, .3), (1.6, .955, .41), 'plain', 'd4d8d8', .002, bottom=True); b.cyl((1.4, .957, .355), (1.27, .962, .33), .014, seg=7, layer='planks', col='5a3a28'); b.patch((1.75, .1, .605), (.7, 0, 0), (0, .5, 0), 'paint', 'f0e6cc'); text(b, 'СВИНИНА', 2.1, .3, .607, .13, 'paint', 'b02a20', .003)
    b.meta = dict(box=[1.3, 1.1]); b.done('t_scale')
def seats():
    b = B(); bl = '46688c'
    for z in (-.62, .62):
        for i in range(3):
            with b.at(-.56 + i * .56, 0, z): b.box((-.24, .36, -.22), (.24, .5, .27), 'fabric', bl, .05, bottom=True); 
            with b.at(-.56 + i * .56, .48, z - .2, 0, 1, -12): b.box((-.235, 0, -.07), (.235, .72, .05), 'fabric', bl, .05, bottom=True); b.box((-.17, .55, .045), (.17, .75, .075), 'fabric', 'e8e4d8', .012, bottom=True)
            b.tube([(-.56 + i * .56 - .2, .5, z + .02), (-.56 + i * .56, .53, z + .06), (-.56 + i * .56 + .2, .5, z + .02)], .014, 5, 'fabric', '2a2c30'); b.box((-.56 + i * .56 - .03, .525, z + .045), (-.56 + i * .56 + .03, .55, z + .085), 'rust', 'd0d4d6', .006, bottom=True)
        for i in range(4): b.box((-.86 + i * .56, .5, z - .16), (-.8 + i * .56, .62, z + .2), 'plain', '34383c', .015, bottom=True)
        for x in (-.6, .6): b.box((x - .03, 0, z - .2), (x + .03, .37, z + .2), 'rust', 'a0a6aa', .01)
    [b.box((x - .04, 0, -.95), (x + .04, .03, .95), 'rust', '8a9094', .008) for x in (-.6, .6)]; b.meta = dict(box=[1.8, 1.9]); b.done('t_seats')
def chimes():
    b = B(); b.cyl((0, 0, 0), (.08, 2.1, 0), .1, .05, 9, 'bark', '6a5a4a', rings=4, bend=(.08, 0, .04)); T = [((.08, 2.0, 0), (1.05, 2.5, .15)), ((.07, 1.75, 0), (-.95, 2.35, -.1)), ((.08, 2.08, 0), (.2, 2.8, -.5))]
    for a, c in T: b.cyl(a, c, .042, .014, 7, 'bark', '6a5a4a')
    for x, y, z, l in ((.55, 2.23, .08, .5), (.8, 2.36, .12, .75), (.98, 2.45, .14, .4), (-.45, 2.05, -.05, .65), (-.7, 2.19, -.08, .45), (-.9, 2.3, -.1, .8)):
        b.cyl((x, y, z), (x, y - l, z), .004, seg=4, layer='bark', col='c0a878'); bone(b, (x - .09, y - l, z), (x + .09, y - l - .03, z)); bone(b, (x + .02, y - l * .6, z), (x + .035, y - l * .6 - .16, z), .01)
    skull(b, .085, 1.42, .1, 0, 1.15); skull(b, -.04, .0, .3, 20); skull(b, .2, .0, .26, -30, .9); rag(b, (-.1, 1.4, .09), .34, .4, '7a3a34', 4); [bone(b, (cos(a) * .35, .03, sin(a) * .35), (cos(a) * .6, .035, sin(a) * .6 + .06), .018) for a in (.3, 1.9, 3.6, 5)]
    b.meta = dict(r=.16); b.done('t_chimes')
def candles():
    b = B(); [b.box((-.7 + i * .28, .0, -.4), (-.44 + i * .28, .34 if i % 2 else .3, .1), 'planks', [WD, DK][i % 2], .012) for i in range(5)]; b.box((-.75, .33, -.42), (.75, .375, .14), 'planks', 'b8946a', .01, bottom=True)
    for i in range(26): x, z = U(-.68, .68), U(-.36, .08); candle(b, x, z, .375, U(.05, .22), U(.016, .028))
    for i in range(14): a = U(0, pi); r = U(.65, 1.0); candle(b, cos(a) * r, .1 + sin(a) * r * .7, 0, U(.05, .16), .024)
    b.box((-.52, .5, -.5), (.52, 1.65, -.45), 'planks', '3e4c5c', .015, bottom=True); [post(b, s * .46, -.52, .6, .03) for s in (1, -1)]
    for i in range(4):
        for j in range(3): b.box((-.44 + i * .23, .62 + j * .3, -.45), (-.27 + i * .23, .84 + j * .3, -.445), 'plain', ['f0dca0', 'e8c8b0', 'd4e0d0', 'f4ead0'][(i + j * 2) % 4], .002, bottom=True); b.box((-.42 + i * .23, .74 + j * .3, -.445), (-.29 + i * .23, .76 + j * .3, -.443), 'plain', '8a4a40', .001)
    b.meta = dict(box=[1.5, .7], light=[0, .6, 0]); b.done('t_candles')
def wash():
    b = B(); w = 'f0f2ee'
    for x in (-1.3, 1.3): [b.cyl((x, 0, z), (x, 2.3, z), .035, seg=8, layer='rust', col='c8d0d0') for z in (-.8, .8)]
    for z in (-.8, .8): b.tube([(1.3 * cos(a), 2.3 + .55 * sin(a), z) for a in np.linspace(0, pi, 9)], .03, 7, 'rust', 'c8d0d0')
    A = np.linspace(0, pi, 9)
    for a0, a1 in zip(A[:-1], A[1:]): p, q = np.array((1.31 * cos(a0), 2.3 + .56 * sin(a0), .82)), np.array((1.31 * cos(a1), 2.3 + .56 * sin(a1), .82)); b.patch(p, q - p, (0, 0, -1.64), 'fabric', w, both=True)
    for s in (1, -1): b.patch((s * 1.31, .1, -.8), (0, 0, 1.6), (0, 2.2, 0), 'fabric', 'e4eae8', both=True)
    for i in range(5): b.box((-1.1 + i * .22, .7, .3), (-.92 + i * .22, 2.35, .31), 'plain', 'dce8e8', .003, bottom=True)
    b.box((-.15, .72, -.5), (1.15, .8, .05), 'plain', 'f8faf6', .02, bottom=True); [b.box((x, 0, -.45), (x + .06, .73, 0), 'rust', 'b0b8b8', .01) for x in (-.1, 1.04)]
    for x in (.18, .78):
        with b.at(x, .62, -.22): b.lathe([(.05, .0), (.17, .06), (.21, .19), (.235, .2), (.235, .185)], 'plain', 'ffffff', 18); b.lathe([(.2, .17), (0, .172)], 'plain', '9cc4d0', 16)
        b.tube([(x, .8, -.42), (x, 1.05, -.42), (x, 1.08, -.32), (x, 1.02, -.28)], .014, 7, 'rust', 'd8dcdc')
    [b.box((-.02 + i * .17, .8, -.02), (.08 + i * .17, .84, .04), 'plain', ['e8c0a0', 'c0dcb8', 'e4d490'][i % 3], .012, bottom=True) for i in range(3)]; b.box((-.62, .02, -.6), (-.3, .5, -.28), 'paint', '4a8ac0', .03); b.cyl((-.46, .5, -.44), (-.46, .56, -.44), .05, seg=10, layer='paint', col='f0f0f0'); text(b, 'ХЛОР', -.46, .24, -.278, .08, 'paint', 'ffffff', .003)
    b.box((-.8, 2.42, .83), (.8, 2.7, .86), 'plain', 'ffffff', .01, bottom=True); text(b, 'ЧИСТЫЕ РУКИ', 0, 2.5, .862, .13, 'paint', '3a7ab0', .004); b.meta = dict(r=.1); b.done('t_wash')
def bell():
    b = B()
    for s in (1, -1): [b.box((s * 1.0 - .09, 0, z - .09), (s * 1.0 + .09, 2.7, z + .09), 'planks', DK, .02) for z in (-.45, .45)]; b.box((s * 1.0 - .07, 2.1, -.5), (s * 1.0 + .07, 2.25, .5), 'planks', WD, .015, bottom=True); b.cyl((s * 1.0, .3, -.42), (s * 1.0, 1.9, .42), .04, seg=7, layer='planks', col=WD)
    b.box((-1.25, 2.6, -.13), (1.25, 2.84, .13), 'planks', DK, .025, bottom=True)
    for s in (1, -1): b.patch((-1.45 * s, 2.86, s * .72), (2.9 * s, 0, 0), (0, .5, -.72 * s), 'shingle', '8a6a50', both=True)
    with b.at(0, 1.42, 0):
        b.lathe([(.55, 0), (.57, .04), (.53, .12), (.44, .3), (.37, .55), (.34, .8), (.26, .95), (.1, 1.02), (0, 1.03)], 'rust', 'd8a04c', 28); b.lathe([(0, .9), (.3, .8), (.4, .3), (.52, .06), (.55, 0)], 'rust', '5c4420', 28); [b.lathe([(r, y - .014), (r + .018, y), (r, y + .014)], 'rust', 'f0c070', 28) for y, r in ((.16, .505), (.62, .357), (.7, .35))]
        b.cyl((0, .9, 0), (.05, -.06, 0), .02, seg=7, layer='rust', col='3a3a3a'); b.lathe([(0, 1.0), (.05, 1.02), (.05, 1.2), (0, 1.2)], 'rust', '3a3a3a', 10)
        with b.at(.05, -.08, 0): b.lathe([(0, -.08), (.07, -.03), (.07, .04), (0, .09)], 'rust', '3a3a3a', 12)
    b.tube([(.05, 1.3, 0), (.12, .9, .1), (.1, .45, .12)], .013, 6, 'bark', 'd8c090'); rag(b, (-.95, 1.9, .46), .5, .7, '8a3a34'); b.meta = dict(r=.35); b.done('t_bell')
def sleep():
    b = B()
    for i in range(6):
        a = i * pi / 3 + .3
        with b.at(cos(a) * 1.55, 0, sin(a) * 1.55, -math.degrees(a) + 90): b.box((-.36, 0, -.85), (.36, .11, .85), 'fabric', ['8a7a9c', '6a7a8c', '9c8a7a'][i % 3], .05); b.box((-.27, .1, -.82), (.27, .22, -.5), 'fabric', 'dcd4c4', .055, bottom=True); b.box((-.38, .1, -.25), (.38, .16, .87), 'fabric', ['5a4a6c', '4a5a6c', '6c5a4a'][i % 3], .03, bottom=True)
    b.lathe([(.32, 0), (.3, .06), (.12, .12), (.1, .2), (.24, .34), (.28, .5), (.22, .68), (.09, .8), (.08, .95), (.11, .97), (.07, 1.0)], GLASS, '6a8a7a', 20); b.lathe([(.23, .36), (.26, .5), (.24, .56), (0, .57)], 'plain', '8aa86a', 18)
    for i in range(9): a = U(0, 6.28); r = U(.03, .18); h = U(.08, .2); b.cyl((cos(a) * r, .55, sin(a) * r), (cos(a) * r, .55 + h, sin(a) * r), .01, seg=5, layer='plain', col='d8e0b0'); 
    for i in range(6): a = i * pi / 3 + .3; b.tube([(cos(a) * .1, .88, sin(a) * .1), (cos(a) * .5, 1.0, sin(a) * .5), (cos(a) * .8, .35, sin(a) * .8), (cos(a) * 1.05, .2, sin(a) * 1.05)], .012, 6, 'fabric', 'a08cb0')
    b.meta = dict(r=.35); b.done('t_sleep')
def socket():
    b = B(); b.cyl((0, 0, 0), (0, .3, 0), 1.0, .92, 8, 'concrete', 'b0aca0'); b.cyl((0, .3, 0), (0, .5, 0), .72, .66, 8, 'concrete', 'c0bcb0'); b.box((-.12, .5, -.12), (.12, 1.2, .12), 'concrete', 'a8a498', .02, bottom=True)
    b.box((-.72, 1.1, -.12), (.72, 2.54, .1), 'plain', 'f4f0e4', .09, bottom=True); b.cyl((0, 1.82, .09), (0, 1.82, .135), .53, .5, 32, 'plain', 'fffcf2'); b.cyl((0, 1.82, .13), (0, 1.82, .138), .44, seg=32, layer='plain', col='dcd6c6'); [b.cyl((s * .17, 1.82, .13), (s * .17, 1.82, .145), .075, seg=16, layer='plain', col='1a1816') for s in (1, -1)]; [b.box((-.06, 1.82 + s * .4 - .03, .13), (.06, 1.82 + s * .4 + .03, .16), 'rust', 'd8b060', .008, bottom=True) for s in (1, -1)]
    for i in range(11):
        a = i / 10 * pi; x, y = .98 * cos(a), 1.75 + 1.05 * sin(a); b.cyl((x * .8, 1.75 + (y - 1.75) * .8, 0), (x, y, 0), .012, seg=6, layer='rust', col=IR)
        with b.at(x, y, 0): b.lathe([(0, -.05), (.045, -.02), (.05, .02), (.025, .06), (0, .07)], LAMP, ['ffd880', 'ff9a70', '9ad8ff'][i % 3], 12)
    for s in (1, -1): b.tube([(s * .5, 1.15, -.1), (s * .9, .7, 0), (s * 1.0, .32, .2), (s * 1.4, .02, .4), (s * 2.0, .02, .3)], .022, 7, 'plain', '22242a')
    for a in (.6, 1.2, 1.9, 2.5): candle(b, cos(a) * .8, sin(a) * .8, .3, .13)
    b.meta = dict(r=.95, light=[0, 1.9, .6]); b.done('t_socket')
def trophy():
    b = B(); [post(b, x, 0, 2.5, .06, DK) for x in (-1.45, 1.45)]; [b.box((-1.5, .6 + i * .29, -.03), (1.5, .88 + i * .29, .03), 'planks', [WD, '94744e'][i % 2], .01, bottom=True) for i in range(6)]
    for i in range(3):
        for j in range(2):
            x, y = -1.0 + i * 1.0, 1.05 + j * .72; b.cyl((x, y + .1, .03), (x, y + .1, .06), .25, .23, 18, 'planks', '5c3a24'); b.box((x - .2, y - .26, .03), (x + .2, y - .15, .05), 'rust', 'e0b860', .006, bottom=True); b.box((x - .15, y - .215, .05), (x + .15, y - .2, .053), 'plain', '3a2a18', .001)
            if (i, j) == (2, 0): continue
            if (i + j) % 2: skull(b, x, y + .03, .1, 0, 1.2)
            else: b.lathe([(0, 0)]) if 0 else [b.tube([(x + s * .04, y + .1, .07), (x + s * .16, y + .28, .16), (x + s * .13, y + .42, .2)], .015, 6, 'plain', 'd4c4a0') for s in (1, -1)]; [b.cyl((x + s * .15, y + .27, .155), (x + s * .26, y + .36, .2), .011, .004, 6, 'plain', 'd4c4a0') for s in (1, -1)]; b.box((x - .055, y + .0, .055), (x + .055, y + .15, .12), 'plain', 'e0d6be', .025, bottom=True)
    b.box((-.95, 2.36, .28), (.95, 2.68, .32), 'plain', 'e8dcb8', .01, bottom=True); text(b, 'СЕЗОН ОТКРЫТ', 0, 2.43, .322, .17, 'plain', '5a2a18', .005); b.patch((-1.7, 2.62, .28), (3.4, 0, 0), (0, .22, -.62), 'corrug', '6a7a5c', both=True); b.box((.6, 0, .35), (1.4, .42, .75), 'planks', '6a7a50', .02); b.cyl((.75, .46, .55), (1.75, .5, .5), .02, seg=8, layer='rust', col='34383a'); b.box((.5, .42, .52), (.95, .5, .57), 'planks', '6a4428', .015, bottom=True); b.meta = dict(box=[3.0, .4]); b.done('t_trophy')
def circus():
    b = B(); n = 16; r0, h0, h1 = 4.0, 2.4, 5.4; c1, c2 = 'd84a3c', 'f4ead4'
    for i in range(n):
        a0, a1 = 2 * pi * i / n, 2 * pi * (i + 1) / n; m = (a0 + a1) / 2; col = c1 if i % 2 else c2; p = lambda a, r, y: np.array((cos(a) * r, y, sin(a) * r)); P = [(r0 + .25, h0 - .12), (2.7, 3.3), (1.3, 4.35), (.12, h1)]
        for (ra, ya), (rb, yb) in zip(P[:-1], P[1:]):
            q = [p(a0, ra, ya), p(a0, rb, yb), p(a1, rb, yb), p(a1, ra, ya)]; N = norm(np.cross(q[1] - q[0], q[3] - q[0])); N = N if N[1] > 0 else -N; b.add(q, [N] * 4, [(0, 0), (0, 1), (1, 1), (1, 0)], [(0, 1, 2, 3)], 'fabric', col); b.add(q, [-N] * 4, [(0, 0), (0, 1), (1, 1), (1, 0)], [(3, 2, 1, 0)], 'fabric', col)
        if not 2.6 < i + .5 < 5.4: b.patch(p(a1, r0, 0), p(a0, r0, 0) - p(a1, r0, 0), (0, h0, 0), 'fabric', col, both=True)
        i != 4 and b.cyl(p(a0, r0, 0), p(a0, r0, h0), .045, seg=7, layer='planks', col='e8d8b4'); q = p(m, r0 + .25, h0 - .32); u = p(a0, r0 + .25, h0 - .1); v = p(a1, r0 + .25, h0 - .1); b.add([u, v, q], [p(m, 1, 0)] * 3, [(0, 0), (1, 0), (.5, 1)], [(0, 1, 2)], 'fabric', 'e8b84a'); b.add([u, v, q], [-p(m, 1, 0)] * 3, [(0, 0), (1, 0), (.5, 1)], [(2, 1, 0)], 'fabric', 'e8b84a')
        if i % 2 == 0 and i != 4: b.cyl(p(a0, r0, h0 - .1), p(a0, r0 + 1.3, 0), .009, seg=4, layer='bark', col='d8c8a0')
    b.cyl((0, 0, 0), (0, h1 + .9, 0), .08, .05, 9, 'planks', 'e8d8b4'); b.add([(0, h1 + .85, 0), (0, h1 + .4, 0), (.8, h1 + .62, 0)], [(0, 0, 1)] * 3, [(0, 0), (0, 1), (1, .5)], [(0, 1, 2)], 'fabric', 'e8b84a'); b.add([(0, h1 + .85, 0), (0, h1 + .4, 0), (.8, h1 + .62, 0)], [(0, 0, -1)] * 3, [(0, 0), (0, 1), (1, .5)], [(2, 1, 0)], 'fabric', 'e8b84a')
    b.cyl((0, 0, 0), (0, .32, 0), .75, .68, 20, 'paint', '3a6a9c'); b.lathe([(.7, .3), (.73, .34), (.7, .36), (0, .36)], 'paint', 'f0c84a', 20)
    b.box((-1.35, 2.45, 4.02), (1.35, 3.0, 4.1), 'planks', '2e4a6a', .02, bottom=True); text(b, 'ЦИРК', 0, 2.56, 4.105, .36, 'paint', 'f8d870', .01); [b.cyl((x, 0, 4.05), (x, 3.05, 4.05), .06, seg=8, layer='planks', col='e8d8b4') for x in (-1.35, 1.35)]
    b.meta = dict(r=.8); b.done('t_circus')
def manneq():
    b = B()
    def fig(x, z, col, ry=0, head=True, coat=None):
        with b.at(x, 0, z, ry):
            b.cyl((0, 0, 0), (0, .04, 0), .2, .18, 16, 'planks', DK); b.cyl((0, .04, 0), (0, .85, 0), .02, seg=8, layer='rust', col=IR); b.lathe([(.0, .8), (.13, .82), (.165, .92), (.12, 1.1), (.155, 1.3), (.17, 1.42), (.1, 1.52), (.05, 1.56), (.048, 1.63), (.06, 1.65), (0, 1.67)], 'fabric', col, 16)
            if coat: b.lathe([(.26, .55), (.2, .85), (.185, .95), (.135, 1.1), (.175, 1.3), (.195, 1.43), (.12, 1.53)], 'fabric', coat, 16); [b.cyl((s * .17, 1.42, 0), (s * .3, 1.02, .05), .058, .045, 9, 'fabric', coat) for s in (1, -1)]; [b.box((-.1 + k * .05, .9 + (k % 3) * .16, .16), (-.03 + k * .05, .96 + (k % 3) * .16, .21), 'fabric', 'c0a888', .006, bottom=True) for k in range(4)]; [b.cyl((-.02, 1.05 + k * .09, .15), (.04, 1.07 + k * .09, .165), .005, seg=4, layer='bark', col='f0e4c8') for k in range(5)]
            if head: 
                with b.at(0, 1.6, 0): b.lathe([(.045, 0), (.05, .04), (.08, .08), (.092, .14), (.09, .2), (.07, .255), (.035, .285), (0, .29)], 'fabric', col, 18)
    fig(-1.2, 0, 'dcc8a4', 15); fig(-.5, -.35, 'c89c84', -10, True, '6a5848'); fig(1.25, -.2, 'd4bc98', -25, False, '4a5444')
    b.box((-.1, .7, .1), (1.1, .75, .65), 'planks', WD, .01, bottom=True); [b.box((x, 0, z), (x + .06, .71, z + .06), 'planks', DK, .01) for x in (-.06, 1.0) for z in (.14, .55)]
    b.box((.3, .75, .28), (.72, .8, .46), 'planks', '6a4428', .01, bottom=True); b.box((.6, .8, .32), (.7, 1.02, .42), 'plain', '1c1c1e', .02, bottom=True); b.box((.34, .96, .33), (.68, 1.04, .41), 'plain', '1c1c1e', .025, bottom=True); b.box((.34, .84, .35), (.4, .98, .39), 'plain', '1c1c1e', .01, bottom=True); b.cyl((.37, .8, .37), (.37, .86, .37), .004, seg=5, layer='rust', col='d0d0d0'); b.cyl((.7, .93, .37), (.73, .93, .37), .075, seg=18, layer='rust', col='c8a860')
    b.box((-.05, .752, .2), (.3, .762, .6), 'fabric', '8a9a7a', .004, bottom=True); [b.cyl((.85 + i * .08, .75, .55), (.85 + i * .08, .83, .55), .025, seg=9, layer='fabric', col=['c84a40', '3a6a9c', 'e8c860'][i]) for i in range(3)]; b.meta = dict(box=[1.3, .7]); b.done('t_manneq')
def desk():
    b = B(); w = '9c7048'; b.box((-.9, .72, -.4), (.9, .78, .4), 'planks', w, .012, bottom=True); [b.box((x, 0, -.36), (x + .45, .72, .36), 'planks', '8a6040', .012) for x in (-.87, .42)]; [b.box((x + .04, .08 + i * .21, .36), (x + .41, .26 + i * .21, .375), 'planks', w, .006, bottom=True) for x in (-.87, .42) for i in range(3)]; [b.box((x + .18, .16 + i * .21, .375), (x + .27, .18 + i * .21, .395), 'rust', 'd8b868', .004, bottom=True) for x in (-.87, .42) for i in range(3)]
    for x, z, n in ((-.6, .05, 22), (-.6, -.2, 34), (.55, -.15, 28), (.2, .12, 5)):
        for i in range(n): a = U(-6, 6); 
        for i in range(n // 3):
            with b.at(x, .78 + i * .018, z, U(-9, 9)): b.box((-.11, 0, -.15), (.11, .016, .15), 'plain', ['f4f0e4', 'ece4d0', 'fcfaf2'][i % 3], .002, bottom=True)
    b.box((-.16, .78, -.28), (.16, .84, -.04), 'plain', '3a3c3e', .02, bottom=True); b.box((-.14, .84, -.27), (.14, .98, -.2), 'plain', '3a3c3e', .02, bottom=True); [b.cyl((-.12 + i * .034, .845, -.16 + j * .035), (-.12 + i * .034, .856, -.16 + j * .035), .011, seg=8, layer='plain', col='e8e4d8') for i in range(8) for j in range(3)]; b.box((-.1, .96, -.245), (.1, 1.16, -.24), 'plain', 'fcfaf2', .002, bottom=True)
    b.cyl((.36, .78, .2), (.36, .86, .2), .03, .022, 10, 'planks', '5a3420'); b.cyl((.36, .86, .2), (.36, .9, .2), .014, .022, 10, 'planks', '5a3420'); b.box((.28, .78, .06), (.42, .8, .15), 'plain', '2a4a8a', .006, bottom=True)
    b.cyl((.75, .78, .15), (.75, .8, .15), .07, seg=14, layer='rust', col='3a5a48'); b.tube([(.75, .8, .15), (.78, 1.05, .1), (.66, 1.16, .1)], .01, 6, 'rust', 'c8a860'); b.lathe([(0, 0)]); 
    with b.at(.6, 1.08, .1, 0, 1, 0, 25): b.lathe([(.11, 0), (.09, .06), (.03, .1), (0, .1)], 'paint', '2f6a50', 16); b.lathe([(0, .05), (.09, .01)], LAMP, 'ffe8b0', 14)
    b.box((-.24, .42, -.95), (.24, .5, -.5), 'fabric', '6a3a34', .03, bottom=True); b.box((-.24, .5, -.98), (.24, 1.05, -.9), 'fabric', '6a3a34', .03, bottom=True); [b.box((x, 0, z), (x + .04, .42, z + .04), 'planks', DK, .006) for x in (-.22, .18) for z in (-.92, -.56)]
    b.box((1.15, 0, -.5), (1.7, 1.5, .05), 'rust', '8a9a94', .015); [b.box((1.19, .06 + i * .36, .05), (1.66, .39 + i * .36, .065), 'rust', '9caaa4', .008, bottom=True) for i in range(4)]; [b.box((1.38, .24 + i * .36, .065), (1.48, .27 + i * .36, .09), 'rust', '3a3e40', .005, bottom=True) for i in range(4)]; b.box((-.42, .3, .376), (.38, .62, .39), 'plain', 'f0e8d0', .004, bottom=True); text(b, 'КАССА', -.02, .4, .392, .15, 'paint', '8a2a20', .003); b.meta = dict(box=[1.8, .9]); b.done('t_desk')
def fort():
    b = B()
    for i, (x, col, y) in enumerate(((-1.35, '9c7a54', 0), (-.45, 'e4dcc8', .06), (.45, '6a8a9c', 0), (1.35, 'c49a68', .1))):
        if i == 2: continue
        with b.at(x, y * 0, .9, U(-3, 3), 1, -4): b.box((-.42, 0, -.03), (.42, 2.0 - y, .03), 'planks', col, .012); [b.box((-.32, .2 + k * .85, .03), (.32, .85 + k * .85, .042), 'planks', col, .01, bottom=True) for k in range(2)]; b.cyl((.33, .95, .03), (.33, .95, .09), .025, seg=9, layer='rust', col='d8b868')
    for s in (1, -1): b.box((s * 1.72 - .05, 0, -.9), (s * 1.72 + .05, 1.5, .85), 'planks', ['8a6a48', 'a88458'][s > 0], .015); b.box((s * 1.8 - .12, 0, -.6), (s * 1.8 + .12, 1.15, .6), 'fabric', 'c8c0b4' if s > 0 else 'a8b4c0', .07)
    b.box((-1.7, 0, -.95), (1.7, 1.75, -.87), 'planks', '9a7850', .015); [b.box((-1.85 + i * .6, 1.72, -1.1), (-1.28 + i * .6, 1.78, 1.05), 'planks', [WD, DK, 'b8946a'][i % 3], .012, bottom=True) for i in range(6)]; sheet(b, -1.1, .1, 1.72, .9, 1.06, 'd86a8a', wave=.04, stripe='f0d0d8')
    [post(b, x, -.5, 1.35, .04, WD, 1.75) for x in (-1.2, 1.2)]; b.cyl((-1.2, 3.05, -.5), (1.2, 3.05, -.5), .025, seg=6, layer='planks', col=WD); [b.add([(-1.1 + i * .28, 3.05, -.48), (-.86 + i * .28, 3.05, -.48), (-.98 + i * .28, 2.78, -.48)], [(0, 0, 1)] * 3, [(0, 0), (1, 0), (.5, 1)], [(2, 1, 0)], 'fabric', ['d84a4a', '4a8ac8', 'e8c04a', '5aa86a'][i % 4]) for i in range(8)]
    b.box((-.95, 1.8, 1.02), (.95, 2.22, 1.13), 'plain', 'f4e8c8', .012, bottom=True); text(b, 'ВЗРОСЛЫМ НЕЛЬЗЯ', 0, 1.93, 1.132, .16, 'plain', 'c8284a', .004); b.cyl((.8, .24, 1.45), (.8, .24, 1.49), .22, seg=18, layer='plain', col='26262a'); b.cyl((.8, .24, 1.43), (.8, .24, 1.51), .08, seg=12, layer='rust', col='b0b4b8'); 
    with b.at(-.75, .16, 1.5): b.lathe([(0, -.16), (.11, -.11), (.16, 0), (.11, .11), (0, .16)], 'paint', 'd84a3c', 16); b.lathe([(.158, -.03), (.163, 0), (.158, .03)], 'paint', 'f4f0e4', 16)
    b.meta = dict(box=[3.7, 2.0]); b.done('t_fort')
def coffins():
    b = B()
    def cof(x, z, ry, col, open_=False, lid=True):
        S = [(-.2, -.95), (.2, -.95), (.33, -.45), (.2, .95), (-.2, .95), (-.33, -.45)]
        with b.at(x, .18, z, ry):
            for (x0, z0), (x1, z1) in zip(S, S[1:] + S[:1]): p = np.array((x1, 0, z1)); q = np.array((x0, 0, z0)); b.patch(p, q - p, (0, .38, 0), 'planks', col, both=True)
            b.add([(p[0], .02, p[1]) for p in S], [(0, 1, 0)] * 6, [(p[0], p[1]) for p in S], [(5, 4, 3, 2, 1, 0)], 'fabric', 'e8e0d0')
        if lid:
            with b.at(x + (.75 if open_ else 0), .57 if not open_ else .05, z, ry + (8 if open_ else 0)):
                for y0, k in ((0, 1.06), (.07, .8)): b.add([(p[0] * k, y0 + .06, p[1] * (k if k > 1 else .94)) for p in S], [(0, 1, 0)] * 6, [(p[0], p[1]) for p in S], [(5, 4, 3, 2, 1, 0)], 'planks', col); [b.patch((x1 * k, y0, z1 * (k if k > 1 else .94)), ((x0 - x1) * k, 0, (z0 - z1) * (k if k > 1 else .94)), (0, .06, 0), 'planks', col) for (x0, z0), (x1, z1) in zip(S, S[1:] + S[:1])]
                b.box((-.03, .13, -.6), (.03, .15, .35), 'rust', 'd8b868', .006, bottom=True); b.box((-.15, .13, -.38), (.15, .15, -.32), 'rust', 'd8b868', .006, bottom=True)
        for dz in (-.6, .6):
            with b.at(x, 0, z, ry): b.box((-.42, 0, dz - .05), (.42, .18, dz + .05), 'planks', DK, .01)
    cof(-.7, 0, 0, '8a5c3a'); cof(.5, .05, 6, 'a87a4c', True); 
    for i in range(3): b.box((-1.5, i * .1, -.8), (-1.25, .08 + i * .1, .9), 'planks', ['c8a474', 'b8946a', 'd0b080'][i], .01, bottom=True)
    b.cyl((1.75, .0, -.5), (1.7, 1.25, -.62), .018, seg=8, layer='planks', col='c8a474'); b.box((1.66, -.02, -.52), (1.84, .3, -.48), 'rust', '6a7074', .02, bottom=True); o = blob(.75, 5, .5, .22, 2)
    with b.at(2.3, .08, .3): b.mesh(o, lambda c, n, m: ('gravel', '8a6a4c'), angle=60)
    bpy.data.objects.remove(o); b.meta = dict(box=[2.2, 1.9]); b.done('t_coffins')
def door():
    b = B(); c = 'a8a69c'; b.box((-2.2, 0, -1.4), (-1.15, 3.2, .5), 'concrete', c, .06); b.box((1.15, 0, -1.4), (2.2, 3.2, .5), 'concrete', c, .06); b.box((-2.35, 2.75, -1.5), (2.35, 3.55, .65), 'concrete', 'b4b2a8', .08, bottom=True); b.box((-1.2, 0, -.5), (1.2, 2.8, -.3), 'concrete', '6a6860', .02)
    b.box((-1.05, .06, -.28), (1.05, 2.7, -.06), 'rust', '6c7a74', .05, bottom=True); [b.box((-.95, .3 + i * .8, -.06), (.95, .42 + i * .8, -.01), 'rust', '5a6862', .015, bottom=True) for i in range(3)]; [b.cyl((s * .9, .2 + j * .46, -.07), (s * .9, .2 + j * .46, 0), .035, seg=8, layer='rust', col='8a9a92') for s in (1, -1) for j in range(6)]
    with b.at(0, 1.42, .1, 0, 1, 90): loop(b, .36, 0, .032, 'rust', 'c84a3a', 24, 8); [b.cyl((0, 0, 0), (.36 * cos(a), 0, .36 * sin(a)), .02, seg=7, layer='rust', col='c84a3a') for a in (0, pi * 2 / 3, pi * 4 / 3)]; b.cyl((0, -.14, 0), (0, .05, 0), .07, seg=12, layer='rust', col='3a4240')
    [b.box((-2.2 + i * .37, 2.8, .655), (-2.02 + i * .37, 2.96, .662), 'paint', 'e8b83a' if i % 2 == 0 else '2a2a2a', .002, bottom=True) for i in range(12)]; text(b, 'ОБЪЕКТ 0', 0, 3.1, .655, .28, 'paint', '3a3a38', .006); b.cyl((1.67, 2.35, .5), (1.67, 2.35, .62), .1, seg=12, layer=RED, col='ff5a40'); [b.box((s * 1.67 - .16, 1.1, .5), (s * 1.67 + .16, 1.5, .53), 'paint', 'f0e0b0', .008, bottom=True) for s in (-1,)]; b.box((-3.3, 0, .9), (-2.5, .08, 1.7), 'planks', DK, .01)
    for s in (1, -1): [b.box((s * 2.9 + k * .3 - .02, 0, .78), (s * 2.9 + k * .3 + .02, 2.1, 1.45), 'planks', 'c8c4b8', .01) for k in (1, -1)]; b.box((s * 2.9 - .32, .0, .7), (s * 2.9 + .32, 2.15, .78), 'planks', 'd8d4c8', .015); [b.add([(s * 2.9 - .32 + (k % 2) * 0, .2 + k * .4, .782), (s * 2.9 + .32, .4 + k * .4, .782), (s * 2.9 + .32, .6 + k * .4, .782), (s * 2.9 - .32, .4 + k * .4, .782)], [(0, 0, 1)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2, 3)], 'paint', 'c84a3a') for k in range(4)]; b.patch((s * 2.9 - .5, 2.1, 1.65), (1.0, 0, 0), (0, .3, -1.1), 'corrug', '6a7a5c', both=True)
    b.meta = dict(box=[4.6, 1.9]); b.done('t_door')
def cage():
    b = B(); c = '6a5a50'; [b.box((x - .05, 0, z - .05), (x + .05, 2.1, z + .05), 'planks', DK, .012) for x in (-1.1, 1.1) for z in (-.9, .9)]
    for y in (.05, 1.0, 2.02): [b.box((-1.15, y, z - .04), (1.15, y + .08, z + .04), 'planks', WD, .01, bottom=True) for z in (-.9, .9)]; [b.box((x - .04, y, -.9), (x + .04, y + .08, .9), 'planks', WD, .01, bottom=True) for x in (-1.1, 1.1)]
    for i in range(9): x = -.92 + i * .23; [b.cyl((x, .08, z), (x, 2.05, z), .016, seg=6, layer='rust', col=c) for z in (-.9, .9)]
    for i in range(7): z = -.69 + i * .23; [b.cyl((x, .08, z), (x, 2.05, z), .016, seg=6, layer='rust', col=c) for x in (-1.1, 1.1)]
    [b.box((-1.15, 2.08, -.9 + i * .37), (1.15, 2.11, -.6 + i * .37), 'planks', [WD, DK][i % 2], .008, bottom=True) for i in range(5)]; b.box((-.1, .95, .93), (.1, 1.15, 1.0), 'rust', 'c8a050', .02, bottom=True); b.tube([(-.05, 1.14, .965), (-.05, 1.22, .965), (.05, 1.22, .965), (.05, 1.14, .965)], .012, 6, 'rust', 'b0b4b6'); bowl(b, .5, .02, .5, '6a5a48'); b.box((-.9, .01, -.75), (.2, .06, .1), 'fabric', '8a8470', .02, bottom=True); b.meta = dict(box=[2.3, 1.9]); b.done('t_cage')
def den():
    b = B(); K = [(-2.6, .6, .2, 1.5), (-2.1, 1.9, -.2, 1.4), (-1.0, 2.9, -.4, 1.35), (.4, 3.15, -.4, 1.45), (1.6, 2.5, -.3, 1.45), (2.5, 1.2, 0, 1.5), (3.2, .4, .5, 1.1), (-3.4, .3, .6, 1.0), (0, 1.8, -2.6, 2.2), (-1.8, 1.0, -2.3, 1.9), (1.9, 1.0, -2.4, 1.9)]
    for i, (x, y, z, r) in enumerate(K):
        o = blob(r, 40 + i, .85, .34, 2)
        with b.at(x, y - r * .25, z, i * 47): b.mesh(o, lambda c, n, m: ('gravel' if n[1] > .72 else 'concrete', ['8a8478', '7a7468', '94907f'][i % 3] if n[1] < .72 else '6a7a4a'), angle=38)
        bpy.data.objects.remove(o)
    b.box((-1.5, -.02, -1.3), (1.5, 2.3, -1.2), 'plain', '0c0b0a', .01); [b.cyl((x, 2.5 + U(-.2, .3), .5), (x + U(-.2, .2), U(1.0, 1.7), .75), .03, .008, 6, 'bark', '5a4838') for x in np.linspace(-1.4, 1.5, 9)]
    for i in range(7): a = U(.2, 2.9); r = U(1.6, 3.2); bone(b, (cos(a) * r, .04, sin(a) * r), (cos(a) * r + U(-.3, .3), .05, sin(a) * r + U(-.2, .2)), .022)
    skull(b, -1.3, 0, 1.5, 20, 1.2); skull(b, 1.2, 0, 1.9, -40, 1.1); skull(b, 1.45, .0, 1.7, 80); b.meta = dict(box=[5.6, 2.2]); b.done('t_den')
F = dict(boots=boots, table=table, scale=scale, seats=seats, chimes=chimes, candles=candles, wash=wash, bell=bell, sleep=sleep, socket=socket, trophy=trophy, circus=circus, manneq=manneq, desk=desk, fort=fort, coffins=coffins, door=door, cage=cage, den=den)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear()
    for k, f in F.items():
        if 'only' in a and k not in a: continue
        f(); print('OK', k)
    print('tris', [(sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT])
    bake_and_save(a[0], 'fast' in a)
