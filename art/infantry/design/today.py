"""The two figures we have, standing, from the front, the back and 45 degrees above; 300 px a metre, clear ground. today.py -- <out prefix> <glb> <scale> <clip>"""
import bpy,sys,math
from mathutils import Vector
o,p,k,clip=sys.argv[sys.argv.index('--')+1:]; k=float(k)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=p); sc=bpy.context.scene
arm=next(x for x in sc.objects if x.type=='ARMATURE')
for t in arm.animation_data.nla_tracks: t.mute=True
a=next(x for x in bpy.data.actions if x.name.split('|')[-1].split('.')[0]==clip); arm.animation_data.action=a; arm.animation_data.action_slot=a.slots[0]; sc.frame_set(1)
for x in list(sc.objects):
    if x.name.startswith('Icosphere'): x.hide_render=True
sc.render.engine='BLENDER_EEVEE'; sc.render.resolution_x=1200; sc.render.resolution_y=1200; sc.render.film_transparent=True; sc.view_settings.view_transform='Khronos PBR Neutral'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.85,.87,.9,1); b.inputs[1].default_value=1.0
for rx,rz,e in ((50,40,3),(60,-70,1.5),(55,180,1.5)):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; q=bpy.data.objects.new('s',l); q.rotation_euler=(math.radians(rx),0,math.radians(rz)); sc.collection.objects.link(q)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=4/k; c.clip_end=1000; cam=bpy.data.objects.new('c',c); sc.collection.objects.link(cam); sc.camera=cam
for n,az,el in (('front',0,0),('back',180,0),('above',25,45)):
    x,e=math.radians(az),math.radians(el); d=Vector((math.sin(x)*math.cos(e),-math.cos(x)*math.cos(e),math.sin(e))); cam.location=Vector((0,0,1.5/k))+d*20; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{o}_{n}.png'; bpy.ops.render.render(write_still=True); print('PART',n)
