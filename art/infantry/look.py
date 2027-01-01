"""look.py -- <blend or glb> <out.jpg> [clip:frame ...] : the figure from the front, side, back, above, and poses. Blender, seconds."""
import bpy, sys, math, os
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; poses = [p.split(":") for p in a[2:]]; S = int(os.environ.get("SIZE", 600)); AZ = [float(x) for x in os.environ.get("AZ", "20,35").split(",")]
if a[0].endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=a[0])
else: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0])
sc = bpy.context.scene; arm = next(o for o in sc.objects if o.type == "ARMATURE"); ms = [o for o in sc.objects if o.type == "MESH" and not o.name.startswith("Icosphere")]
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x = sc.render.resolution_y = S; sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.eevee.taa_render_samples = 16
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.55, .58, .62, 1); bg.inputs[1].default_value = .8
for rx, rz, e in ((50, 40, 4), (60, -70, 1.2)):
    l = bpy.data.lights.new("s", "SUN"); l.energy = e; l.angle = .1; o = bpy.data.objects.new("s", l); o.rotation_euler = (math.radians(rx), 0, math.radians(rz)); sc.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=30); f = bpy.context.object; fm = bpy.data.materials.new("floor"); fm.use_nodes = True; fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.20, .19, .175, 1); f.data.materials.append(fm)
c = bpy.data.cameras.new("c"); c.lens = 85; cam = bpy.data.objects.new("c", c); sc.collection.objects.link(cam); sc.camera = cam; T = os.environ.get("TMPDIR", "/tmp"); A = []
def shot(az, el, mid, r):
    x, e = math.radians(az), math.radians(el); d = Vector((math.sin(x) * math.cos(e), -math.cos(x) * math.cos(e), math.sin(e))); cam.location = Vector(mid) + d * r; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = T + "/look.png"; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(T + "/look.png"); q = np.empty(S * S * 4, np.float32); im.pixels.foreach_get(q); bpy.data.images.remove(im); A.append(q.reshape(S, S, 4))
k = arm.matrix_world.to_scale()[0]; cols = int(os.environ.get("COLS", 4))
if poses:
    for n, fr in poses:
        act = bpy.data.actions[n]; arm.animation_data_create(); arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]
        for t in arm.animation_data.nla_tracks: t.mute = True
        sc.frame_set(int(fr))
        for az in AZ: shot(az, float(os.environ.get("EL", 18)), (0, 0, .48), float(os.environ.get("DIST") or 3.3))
else:
    for v in ((0, 5), (90, 5), (180, 5), (35, 45)): shot(*v, (0, 0, .5), 3.1)
while len(A) % cols: A.append(np.ones_like(A[0]))
g = np.concatenate([np.concatenate(A[i:i + cols], 1) for i in range(0, len(A), cols)][::-1], 0); im = bpy.data.images.new("g", g.shape[1], g.shape[0]); im.pixels.foreach_set(g.ravel()); im.filepath_raw = os.path.abspath(a[1]); im.file_format = "JPEG"; im.save(); print("PART", a[1])
