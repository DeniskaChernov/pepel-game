# Девятнадцатый набор: труд и пожар. Заплечная рама носильщика, ведро, пожарный пост с рындой.
# blender -b -P tools/blender/haul.py -- C:/zombi-game/game/3d/kit19 [fast]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, random
from kit import *
import kit
from buildings import text
R = random.Random(191); U = R.uniform; sin, cos, pi = math.sin, math.cos, math.pi

def sack(b, x, y, z, w, h, d, col, ry=0, rz=0):
    """Набитый мешок: круглые бока, стянутая горловина с верёвкой"""
    o = blob(1, int(abs(x * 91 + y * 37 + z * 53) * 10) + 3, 1, .1, 2)
    with b.at(x, y, z, ry, 1, 0, rz):
        M = b.M.copy(); S = np.diag([w, h, d, 1.]); b.M = M @ S; b.mesh(o, lambda c, n, m: ('fabric', col), angle=70); b.M = M
        b.lathe([(.045, h * .86), (.028, h * 1.02), (.05, h * 1.16), (0, h * 1.12)], 'fabric', col, 10); b.cyl((0, h * .99, 0), (0, h * 1.03, 0), .034, seg=10, layer='bark', col='c8a468')
    bpy.data.objects.remove(o)

def porter():
    b = B(); w = '8a6844'
    for s in (1, -1):
        b.cyl((s * .17, -.36, -.09), (s * .15, .56, -.09), .017, .015, 8, 'planks', w); b.cyl((s * .165, -.32, -.09), (s * .165, -.32, -.34), .015, seg=8, layer='planks', col=w); b.cyl((s * .165, -.31, -.33), (s * .16, .02, -.1), .01, seg=6, layer='planks', col=w)
        b.box((s * .115 - .022, -.16, .03), (s * .115 + .022, .24, .062), 'fabric', '4a3a28', .008, bottom=True)
    for y in (-.2, .1, .36, .52): b.cyl((-.18, y, -.09), (.18, y, -.09), .013, seg=7, layer='planks', col='9a7850')
    for i in range(5): b.box((-.17 + i * .07, -.312, -.34), (-.115 + i * .07, -.292, -.08), 'planks', 'a08058', .004, bottom=True)
    b.box((-.16, -.29, -.36), (.16, -.02, -.11), 'planks', 'b08c5c', .008, bottom=True)                                        # ящик внизу
    for x in (-.13, .1): b.box((x, -.295, -.368), (x + .03, -.015, -.105), 'planks', '8a6844', .003, bottom=True)
    sack(b, -.075, .12, -.23, .115, .15, .105, 'b8a27a', 10, 4); sack(b, .085, .11, -.22, .1, .14, .1, 'a58c64', -14, -6);
    with b.at(-.2, .345, -.215, 0, 1, 0, -90):                                # скатка поперёк, стянута двумя ремнями
        b.lathe([(0, 0), (.05, .004), (.085, .018), (.095, .05), (.095, .35), (.085, .382), (.05, .396), (0, .4)], 'fabric', 'a8b088', 18); b.lathe([(.03, .4), (.052, .403), (.03, .406)], 'fabric', '6a7050', 14)
        for y in (.1, .3): b.lathe([(.094, y - .016), (.103, y - .012), (.103, y + .012), (.094, y + .016)], 'fabric', '6a4a30', 18)
    for y in (.06, .33): b.tube([(-.17, y, -.09), (-.19, y, -.24), (-.1, y + .01, -.35), (.1, y + .01, -.345), (.19, y, -.24), (.17, y, -.09)], .008, 5, 'bark', 'd0ac70')
    b.meta = dict(noground=1); b.done('w_porter')

def pail(b, col='d4dcde', water=True):
    """Ведро: дно в нуле, высота 0,28"""
    b.lathe([(0, .012), (.092, .012), (.098, 0), (.104, .012), (.138, .262), (.146, .27), (.146, .284), (.134, .284), (.127, .262), (.096, .03)], 'plain', col, 20)
    for y in (.09, .2): b.lathe([(.105 + y * .13, y - .007), (.112 + y * .13, y), (.105 + y * .13, y + .007)], 'plain', col, 20)
    if water: b.lathe([(.125, .235), (0, .237)], 'plain', '5d8896', 18)
    for s in (1, -1): b.cyl((s * .13, .262, 0), (s * .152, .262, 0), .016, seg=8, layer='rust', col='5a5e60')

def bucket():
    b = B()                                                                  # висит под кулаком: ручка проходит через начало координат
    with b.at(0, -.44, 0): pail(b); P = [(.142 * cos(a), .262 + .178 * sin(a), 0) for a in [i / 12 * pi for i in range(13)]]; b.tube(P, .005, 6, 'rust', '4a4e50'); b.cyl((-.05, .44, 0), (.05, .44, 0), .013, seg=8, layer='planks', col='8a6844')
    b.meta = dict(noground=1); b.done('w_bucket')

def post():
    b = B(); red, wd = 'e0584a', 'b08c64'
    for s in (1, -1): b.box((s * .92 - .05, 0, -.05), (s * .92 + .05, 2.2, .05), 'planks', wd, .012); b.box((s * .92 - .035, 0, -.6), (s * .92 + .035, .07, .02), 'planks', wd, .01); b.cyl((s * .92, .06, -.56), (s * .92, 1.25, -.04), .03, seg=7, layer='planks', col=wd)
    for i in range(6): b.box((-.87, .72 + i * .2, -.02), (.87, .912 + i * .2, .022), 'paint', red if i % 2 else 'ea6656', .008, bottom=True)
    b.box((-.9, 1.92, -.035), (.9, 1.97, .05), 'planks', 'f8ecd4', .008, bottom=True); b.box((-.9, .68, -.035), (.9, .72, .05), 'planks', 'f8ecd4', .008, bottom=True); text(b, 'ПОЖАР', 0, 1.66, .025, .17, 'paint', 'ffffff', .008)
    for s in (1, -1):                                                        # козырёк двускатный
        with b.at(0, 2.27, 0, 0, 1, s * 26): b.box((-1.12, -.02, min(0, s * .5)), (1.12, .015, max(0, s * .5)), 'corrug', 'c08a70', .006, bottom=True)
    b.cyl((-1.12, 2.285, 0), (1.12, 2.285, 0), .035, seg=8, layer='rust', col='6a4a3c')
    # лопата, багор, топор на крюках
    b.cyl((-.62, .82, .06), (-.62, 1.5, .06), .017, seg=8, layer='planks', col='b89468'); b.box((-.62 - .085, .74 - .2 + .24, .045), (-.62 + .085, .98, .075), 'rust', '5c6266', .02, bottom=True); b.cyl((-.67, 1.5, .06), (-.57, 1.5, .06), .016, seg=8, layer='planks', col='b89468')
    b.cyl((-.8, .9, .065), (.05, 1.48, .065), .015, seg=8, layer='planks', col='b89468'); b.cyl((.05, 1.48, .065), (.16, 1.555, .065), .014, .004, 7, 'rust', '5c6266'); b.tube([(.06, 1.487, .065), (.13, 1.46, .075), (.11, 1.4, .08)], .008, 6, 'rust', '5c6266')
    b.cyl((.24, .84, .06), (.24, 1.42, .06), .015, seg=8, layer='planks', col='b89468'); b.box((.17, 1.32, .045), (.36, 1.42, .075), 'paint', 'f0604e', .01, bottom=True); b.box((.345, 1.28, .05), (.385, 1.46, .07), 'rust', 'b0b4b6', .006, bottom=True)
    for x, y in ((-.62, 1.44), (.24, 1.26), (-.35, 1.16)): b.cyl((x, y, .02), (x, y, .1), .008, seg=6, layer='rust', col='3a3c3e')
    for i, x in enumerate((.5, .74)):                                        # вёдра конусом на гвоздях
        b.cyl((x, 1.36, .02), (x, 1.36, .14), .009, seg=6, layer='rust', col='3a3c3e')
        with b.at(x, .96, .17): b.lathe([(0, .0), (.02, .0), (.118, .3), (.126, .3), (.126, .31), (.11, .31), (.02, .03)], 'paint', 'f0604e', 16); b.tube([(.118 * cos(a), .3 + .1 * sin(a), 0) for a in [k / 8 * pi for k in range(9)]], .005, 5, 'rust', '4a4e50')
    # ящик с песком и бочка с водой
    b.box((-1.0, 0, .2), (-.12, .5, .72), 'planks', 'd8584a', .015); b.patch((-.95, .44, .67), (.78, 0, 0), (0, 0, -.42), 'gravel', 'd8b878'); [b.box((x, -.0, .19), (x + .06, .52, .735), 'planks', 'b8463a', .006, bottom=True) for x in (-.98, -.21)]; sack(b, -.42, .52, .44, .12, .07, .1, 'cdb07c', 20, 80)
    with b.at(.48, 0, .5):
        b.lathe([(0, .02), (.24, .0), (.27, .1), (.292, .4), (.27, .72), (.245, .82), (.225, .82), (.24, .7)], 'planks', 'c49468', 22); [b.lathe([(r - .004, y - .025), (r + .009, y - .02), (r + .009, y + .02), (r - .004, y + .025)], 'rust', '4c5052', 22) for y, r in ((.13, .274), (.4, .292), (.68, .275))]; b.lathe([(.238, .74), (0, .742)], 'plain', '4f7c8a', 20)
    with b.at(.92, 0, .42): pail(b)
    # рында на кронштейне
    b.box((.9, 1.98, -.03), (1.42, 2.04, .03), 'planks', wd, .01, bottom=True); b.cyl((.95, 1.72, 0), (1.25, 2.0, 0), .018, seg=7, layer='planks', col=wd); b.cyl((1.32, 1.9, 0), (1.32, 1.99, 0), .01, seg=6, layer='rust', col='3a3c3e')
    with b.at(1.32, 1.66, 0): b.lathe([(.128, 0), (.135, .012), (.112, .05), (.088, .13), (.078, .19), (.05, .232), (0, .24)], 'rust', 'ffd070', 20); b.lathe([(0, .1), (.1, .05), (.122, 0)], 'rust', '6a5020', 20); b.cyl((0, .1, 0), (0, -.03, 0), .008, seg=6, layer='rust', col='3a3c3e'); b.lathe([(0, -.055), (.022, -.035), (0, -.012)], 'rust', '3a3c3e', 8); b.cyl((0, -.05, 0), (.01, -.34, .01), .006, seg=5, layer='bark', col='d8c090')
    b.meta = dict(box=[2.1, 1.0]); b.done('firepost')

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    kit.OUT.clear()
    for f in (porter, bucket, post): f(); print('OK', f.__name__, len(kit.OUT))
    print('tris', [(sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT])
    bake_and_save(a[0], 'fast' in a)
