"""mix.py -- <out.glb>: B's furnace hull, legs and claws with A's daemon-head turret and iron star (draft only, cut by place)"""
import bpy,sys,os,bmesh
import numpy as np
out=sys.argv[sys.argv.index('--')+1]; H=os.getcwd()   # a.blend, b.blend from prep.py
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def get(f):
    with bpy.data.libraries.load(f'{H}/{f}.blend') as (a,b): b.objects=['high']
    o=b.objects[0]; sc.collection.objects.link(o); return o
def cen(o):
    n=len(o.data.polygons); c=np.empty(n*3,np.float32); o.data.polygons.foreach_get('center',c); return c.reshape(-1,3)
def keep(o,m):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in np.where(~m)[0]],context='FACES'); bm.to_mesh(o.data); bm.free()
b=get('b'); x,y,z=cen(b).T; cut=((z>5.33)&(y<1.5))|((z>5.9)&(y>=1.5)); keep(b,~cut)
t=get('a'); s=t.copy(); s.data=t.data.copy(); sc.collection.objects.link(s); x,y,z=cen(t).T
keep(t,(z>4.42)&(y<1.25)&(abs(x)<1.25)); keep(s,((y>2.5)&(z>4.3))|((z>3.7)&(y>3.25)))
t.scale=(1.12,)*3; t.location=(0,-.1,5.28-4.42*1.12); s.location=(0,.55,.35)
for o in (b,t,s): print('BUILD',o.name,len(o.data.polygons)); o.select_set(True)
bpy.ops.export_scene.gltf(filepath=out,use_selection=True,export_yup=True)
