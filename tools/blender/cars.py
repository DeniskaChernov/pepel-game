# Черновик одних машин для просмотра: blender -b -P tools/blender/cars.py -- <папка>
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, bpy, props, gear
kit.OUT.clear()
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
props.vehicles(); gear.niva(); gear.muscle(); gear.ambul(); gear.ice()
print('tris', sorted(((sum(len(f) - 2 for f in b.f), n) for n, b in kit.OUT), reverse=True)); kit.bake_and_save(sys.argv[sys.argv.index('--') + 1], True)
