"""views.py -- <glb> <clip> <out prefix> <yaw>: 3/4 front, 3/4 back, game camera, both sides, ahead, behind, top, on clear ground, 140 px/m-ish"""
import bpy,sys,math
import numpy as np
from mathutils import Vector
p,clip,o,yaw,H=sys.argv[sys.argv.index('--')+1:]; yaw=float(yaw); W=H.startswith('w'); H=float(H.lstrip('w'))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=p); sc=bpy.context.scene
for x in list(sc.objects):
    if x.name.startswith('Icosphere'): bpy.data.objects.remove(x)
arm=next((x for x in sc.objects if x.type=='ARMATURE'),None)
if arm and arm.animation_data:
    for t in arm.animation_data.nla_tracks: t.mute=True
    a=next(x for x in bpy.data.actions if x.name.split('|')[-1].split('.')[0].startswith(clip)); arm.animation_data.action=a; arm.animation_data.action_slot=a.slots[0]; sc.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get(); P=[]
for x in sc.objects:
    if x.type=='MESH':
        e=x.evaluated_get(dg); me=e.to_mesh(); c=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); M=np.array(e.matrix_world); P.append(c@M[:3,:3].T+M[:3,3])
P=np.concatenate(P); lo,hi=P.min(0),P.max(0); k=max(hi[0]-lo[0],hi[1]-lo[1])/H if W else (hi[2]-lo[2])/H; print('PART box m',((hi-lo)/k).round(2)); mid=Vector(((lo+hi)/2).tolist())
sc.render.engine='BLENDER_EEVEE'; sc.render.resolution_x=1400; sc.render.resolution_y=1100; sc.render.film_transparent=True; sc.view_settings.view_transform='Khronos PBR Neutral'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.85,.87,.9,1); b.inputs[1].default_value=1.0
for rx,rz,e in ((50,40+yaw,3),(60,-70+yaw,1.5),(55,180+yaw,1.5)):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; q=bpy.data.objects.new('s',l); q.rotation_euler=(math.radians(rx),0,math.radians(rz)); sc.collection.objects.link(q)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=14*k; c.clip_end=10000*k; cam=bpy.data.objects.new('c',c); sc.collection.objects.link(cam); sc.camera=cam
for n,az,el in (('front',-35,15),('back',145,15),('above',-30,45),('side',90,0),('left',-90,12),('ahead',0,8),('behind',180,20),('top',0,89)):
    x,e=math.radians(az+yaw),math.radians(el); d=Vector((math.sin(x)*math.cos(e),-math.cos(x)*math.cos(e),math.sin(e))); cam.location=mid+d*50*k; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{o}_{n}.png'; bpy.ops.render.render(write_still=True); print('PART',n)
