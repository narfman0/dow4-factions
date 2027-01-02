"""clips.py -- <figure.json> <work dir> [--glb]: the movements of falls.py onto the skeleton of build/body.blend, one track a clip -> build/rigged.blend, <figure>.glb"""
import bpy, json, os, sys
import numpy as np
from mathutils import Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); a = sys.argv[sys.argv.index("--") + 1:]; NAME = os.path.splitext(os.path.basename(a[0]))[0]; W = os.path.abspath(a[1]); import moves, falls
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "build", "body.blend")); sc = bpy.context.scene; sc.render.fps = 30; arm = next(o for o in sc.objects if o.type == "ARMATURE"); body = next(o for o in sc.objects if o.type == "MESH"); B = moves.Body(W); C = falls.clips(B); REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}; arm.animation_data_create()
for n, c in C.items():
    act = bpy.data.actions.new(n); arm.animation_data.action = act; last = {}
    for fr, (D, P) in enumerate(c):
        pose = {b: Matrix.Translation(Vector(P[i])) @ (Matrix(D[i].tolist()) @ REST[b].to_3x3()).to_4x4() for i, b in enumerate(B.N)}
        for b in B.N:
            pb = arm.pose.bones[b]; p = B.par[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.keyframe_insert("location", frame=fr); pb.keyframe_insert("rotation_quaternion", frame=fr)
    act.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = n; t.strips.new(n, 0, act); t.mute = True; arm.animation_data.action = None; print("PART", n, len(c), "frames")
for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, "build", "rigged.blend"))
if "--glb" in a:
    for t in arm.animation_data.nla_tracks: t.mute = False
    sc.frame_set(0)
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
    bpy.ops.object.select_all(action="DESELECT"); body.select_set(True); arm.select_set(True); bpy.ops.export_scene.gltf(filepath=os.path.join(W, NAME + ".glb"), use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True); print("PART", NAME + ".glb")
