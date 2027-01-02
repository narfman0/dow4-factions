"""unpack.py -- <work dir>: writes build/rig.json, skin.npz and body.glb out of an older build/body.blend, so that anim.py can run without Blender for it"""
import bpy, json, os, sys
import numpy as np
W = os.path.abspath(sys.argv[sys.argv.index("--") + 1]); O = lambda n: os.path.join(W, "build", n); bpy.ops.wm.open_mainfile(filepath=O("body.blend")); sc = bpy.context.scene; L = next(o for o in sc.objects if o.type == "MESH"); arm = next(o for o in sc.objects if o.type == "ARMATURE")
gi = {g.index: g.name for g in L.vertex_groups}; gn = sorted(gi.values()); gw = np.zeros((len(L.data.vertices), len(gn)), np.float32); q = np.empty(len(L.data.vertices) * 3, np.float32); L.data.vertices.foreach_get("co", q)
for v in L.data.vertices:
    for g in v.groups: gw[v.index, gn.index(gi[g.group])] = g.weight
np.savez_compressed(O("skin.npz"), co=q.reshape(-1, 3), names=np.array(gn), weights=gw); json.dump(dict(joints=json.loads(sc["joints"]), **{k: list(sc[k]) for k in ("barrel", "top", "front", "muzzle")}), open(O("rig.json"), "w"))
bpy.ops.object.select_all(action="DESELECT"); L.select_set(True); arm.select_set(True); bpy.ops.export_scene.gltf(filepath=O("body.glb"), use_selection=True, export_yup=True, export_animations=False); print("PART unpacked", W)
