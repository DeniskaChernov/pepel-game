# Просмотр одежды MakeHuman на теле: blender -b -P tools/blender/probe.py -- out.png gender имя[,имя…] [имя…]
import bpy, sys, glob, math, os
from mathutils import Vector
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
a = sys.argv[sys.argv.index('--') + 1:]; out, gen, sets = a[0], float(a[1]), a[2:]
ROOT = 'C:/zombi-game/blender-assets'; F = {os.path.basename(p)[:-6]: p for p in glob.glob(ROOT + '/**/*.mhclo', recursive=True)}
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for i, st in enumerate(sets):
    m = TargetService.get_default_macro_info_dict(); m.update(dict(gender=gen, age=.5, muscle=.6, weight=.5, height=.5, proportions=.7)); m['race'] = {'asian': .1, 'caucasian': .9, 'african': 0}
    h = HumanService.create_human(macro_detail_dict=m); TargetService.bake_targets(h); h.location.x = i * .95; L = [h]
    for n in st.split(','):
        try: c = HumanService.add_mhclo_asset(F[n], h, asset_type='Clothes', subdiv_levels=0, set_up_rigging=False, interpolate_weights=False, import_subrig=False, import_weights=False); c.location.x = 0 if c.parent else i * .95; print('OK', n, len(c.data.polygons), [im.image.name + str(tuple(im.image.size)) for mt in c.data.materials if mt for im in mt.node_tree.nodes if im.type == 'TEX_IMAGE' and im.image])
        except Exception as e: print('ERR', n, repr(e)[:200])
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); bg = nt.nodes.new('ShaderNodeBackground'); nt.links.new(bg.outputs[0], nt.nodes.new('ShaderNodeOutputWorld').inputs[0]); bg.inputs[0].default_value = (.6, .66, .72, 1); s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 3; s.rotation_euler = (.8, 0, -.6); sc.collection.objects.link(s)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; n = len(sets); cam.data.ortho_scale = n * .95; d = Vector((-.25, -1, .1)).normalized(); at = Vector(((n - 1) * .475, 0, .88)); cam.location = at + d * 8; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
sc.render.resolution_x = min(1900, 210 * n); sc.render.resolution_y = int(sc.render.resolution_x * 1.95 / (n * .95)); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
