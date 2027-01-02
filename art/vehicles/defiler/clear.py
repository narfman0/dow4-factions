"""clear.py -- <v_defiler.blend> : does the turret turn free? Standing (idle_1), turned in steps of 15 degrees, gun level and 12 degrees down: what of turret and gun cuts into legs, claws or hull (pairs of triangles)"""
import bpy, sys, math
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); sc = bpy.context.scene; arm = bpy.data.objects["rig"]; L = bpy.data.objects["defiler"]; act = bpy.data.actions["idle_1"]; arm.animation_data_create(); arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]; sc.frame_set(0); arm.animation_data.action = None
g = {x.index: x.name for x in L.vertex_groups}; own = np.array([g[max(v.groups, key=lambda q: q.weight).group] for v in L.data.vertices]); F = [(tuple(p.vertices), own[p.vertices[0]]) for p in L.data.polygons]; kind = lambda b: b if b in ("turret", "gun") else "hull" if b in ("hull", "hand_l", "hand_r") or b.startswith("soul") else b
def tree(co, names): return BVHTree.FromPolygons([tuple(c) for c in co], [f for f, b in F if kind(b) in names])
for pitch in (0, 12):
    for yaw in range(0, 360, 15):
        arm.pose.bones["turret"].rotation_quaternion = Matrix.Rotation(math.radians(yaw), 3, "Z").to_quaternion(); arm.pose.bones["gun"].rotation_quaternion = Matrix.Rotation(math.radians(pitch), 3, "X").to_quaternion(); bpy.context.view_layer.update(); e = L.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); r = {}
        for top in ("turret", "gun"):
            T = tree(co, (top,))
            for o in sorted({kind(b) for _, b in F} - {"turret", "gun"}):
                n = len(T.overlap(tree(co, (o,))))
                if n: r[top + ":" + o] = n
        print("PART down", pitch, "yaw", yaw, r); e.to_mesh_clear()
