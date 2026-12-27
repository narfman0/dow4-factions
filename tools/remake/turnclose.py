# turn.py -- <glb> <out.png> <yaw bone> <deg> : idle pose with the yaw bone turned about the vertical
import bpy,sys,math
from mathutils import Vector,Matrix
src,out,bone,deg,side,elev=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); S=bpy.context.scene
arm=[o for o in S.objects if o.type=='ARMATURE' and bone in o.data.bones][0]
for o in S.objects:
    if o.name.startswith('Icosphere'): o.hide_render=True
acts=[a for a in bpy.data.actions if 'idle' in a.name.lower()]
for t in arm.animation_data.nla_tracks: t.mute=True
if acts: arm.animation_data.action=acts[0]; arm.animation_data.action_slot=[s for s in acts[0].slots if s.name_display==arm.name][0] if [s for s in acts[0].slots if s.name_display==arm.name] else acts[0].slots[0]; S.frame_set(int(acts[0].frame_range[0]))
bpy.context.view_layer.update(); M={p.name:p.matrix.copy() for p in arm.pose.bones}
arm.animation_data.action=None
for p in arm.pose.bones: p.matrix=M[p.name]; bpy.context.view_layer.update()
p=arm.pose.bones[bone]; W=arm.matrix_world; w=W@p.matrix; c=w.translation; p.matrix=W.inverted()@(Matrix.Translation(c)@Matrix.Rotation(math.radians(float(deg)),4,'Z')@Matrix.Translation(-c)@w); bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); P=[]
for o in S.objects:
    if o.type=='MESH' and not o.hide_render: e=o.evaluated_get(dg); P+=[e.matrix_world@v.co for v in e.data.vertices]
lo=Vector([min(q[i] for q in P) for i in range(3)]); hi=Vector([max(q[i] for q in P) for i in range(3)]); c=(lo+hi)/2; s=max(hi-lo)
S.render.engine='BLENDER_EEVEE'; S.render.resolution_x=S.render.resolution_y=700; w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.53,.58,1)
for r,e in(((.7,.2,.6),4),((1.1,0,-2.2),1.5)): l=bpy.data.lights.new('s','SUN'); l.energy=e; o=bpy.data.objects.new('s',l); o.rotation_euler=r; S.collection.objects.link(o)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; c=(arm.matrix_world@arm.pose.bones[bone].matrix).translation; d=Vector((float(side)*.8,-.55,float(elev))).normalized(); co.location=c+d*9.0; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); S.render.filepath=out; bpy.ops.render.render(write_still=True)
