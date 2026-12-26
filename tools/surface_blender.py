"""The two jobs tools/surface_glb.py leaves to Blender: packing the texture islands and tracing the occlusion.

    blender -b --factory-startup --python tools/surface_blender.py -- in.npz out.npz

in.npz:  verts (n, 3)  tris (t, 3)  uv (t, 3, 2) one island beside the other, already at its wanted relative size
         normals (t, 3, 3)  margin (share of the picture's side)  ao_size  ao_samples  ao_distance (metres)
out.npz: uv (t, 3, 2) packed into 0..1     ao (ao_size, ao_size) 0..1, first row = v 0
"""
import sys

import bpy
import numpy as np

src, dst = sys.argv[sys.argv.index("--") + 1:][:2]
d = np.load(src)
verts, tris, uv, normals = d["verts"], d["tris"], d["uv"], d["normals"]

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
me = bpy.data.meshes.new("model")
me.vertices.add(len(verts))
me.vertices.foreach_set("co", verts.astype(np.float32).ravel())
me.loops.add(len(tris) * 3)
me.loops.foreach_set("vertex_index", tris.astype(np.int32).ravel())
me.polygons.add(len(tris))
me.polygons.foreach_set("loop_start", np.arange(0, len(tris) * 3, 3, dtype=np.int32))
me.update(calc_edges=True)
layer = me.uv_layers.new(name="UVMap")
layer.data.foreach_set("uv", uv.astype(np.float32).ravel())
me.normals_split_custom_set(normals.reshape(-1, 3).astype(np.float32).tolist())
ob = bpy.data.objects.new("model", me)
bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)

bpy.ops.object.mode_set(mode="EDIT")
bpy.context.scene.tool_settings.use_uv_select_sync = True
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", scale=True, merge_overlap=False,
                        margin_method="FRACTION", margin=float(d["margin"]), shape_method=str(d["shape"]))
bpy.ops.object.mode_set(mode="OBJECT")
out = np.empty(len(tris) * 6, np.float32)
me.uv_layers[0].data.foreach_get("uv", out)

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = int(d["ao_samples"])
scene.cycles.use_denoising = False
world = bpy.data.worlds.new("w")
scene.world = world
world.light_settings.distance = float(d["ao_distance"])
size = int(d["ao_size"])
img = bpy.data.images.new("ao", size, size, float_buffer=True, is_data=True)
mat = bpy.data.materials.new("m")
mat.use_nodes = True
node = mat.node_tree.nodes.new("ShaderNodeTexImage")
node.image = img
mat.node_tree.nodes.active = node
me.materials.append(mat)
bpy.ops.object.bake(type="AO", use_clear=True, margin=6, margin_type="EXTEND")
px = np.empty(size * size * 4, np.float32)
img.pixels.foreach_get(px)
np.savez(dst, uv=out.reshape(-1, 3, 2), ao=px.reshape(size, size, 4)[..., 0])
print("SURFACE_OK")
