"""prep.py -- <in.glb> <out.blend> : front -Y, floor 0, widest side 8.6 m (today's model); ortho views on a 1 m grid: <out>_{front,side,top}.png, 100 px/m, x -7..7"""
import bpy,sys,math
import numpy as np
from mathutils import Matrix,Vector
inp,out=sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=inp); sc=bpy.context.scene
ms=[o for o in bpy.data.objects if o.type=='MESH']; R=Matrix.Rotation(math.radians(-90),4,'Z')
for o in ms: M=o.matrix_world.copy(); o.parent=None; o.data.transform(R@M); o.matrix_world=Matrix()
for o in list(bpy.data.objects):
    if o.type!='MESH': bpy.data.objects.remove(o)
def pts(o): a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
P=np.concatenate([pts(o) for o in ms]); lo,hi=P.min(0),P.max(0); k=8.6/max(hi[0]-lo[0],hi[1]-lo[1]); c=(lo+hi)/2
for o in ms: o.data.transform(Matrix.Scale(float(k),4)@Matrix.Translation((-float(c[0]),-float(c[1]),-float(lo[2]))))
print('PREP',inp[-6:],'parts',len(ms),'faces',sum(len(o.data.polygons) for o in ms),'box',((hi-lo)*k).round(2))
if len(ms)==1: ms[0].name='high'
bpy.ops.wm.save_as_mainfile(filepath=out)
sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='TEXTURE'; sc.render.resolution_x=1400; sc.render.resolution_y=1000; sc.render.film_transparent=True
cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=14; cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam
for n,l,r in (('front',(0,-30,4),(90,0,0)),('side',(30,0,4),(90,0,90)),('top',(0,0,30),(0,0,0))):
    cam.location=l; cam.rotation_euler=[math.radians(x) for x in r]; sc.render.filepath=f'{out[:-6]}_{n}.png'; bpy.ops.render.render(write_still=True); print('VIEWS',n)
