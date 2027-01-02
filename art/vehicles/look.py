"""look.py -- <name.blend> <out.jpg> [clip:frame ...] : pictures of the finished model, in the rest pose from six sides or in the named poses (AZ=, EL= degrees, SIZE=, COLS=). AZ 0 = from the front, 90 = his left"""
import bpy, sys, math, os
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0])); sc = bpy.context.scene; L = next(o for o in sc.objects if o.type == "MESH"); arm = next(o for o in sc.objects if o.type == "ARMATURE"); E = os.environ
sc.render.engine = "CYCLES"; sc.cycles.samples = 32; sc.cycles.use_denoising = True; R = int(E.get("SIZE") or 640); sc.render.resolution_x = sc.render.resolution_y = R; sc.view_settings.view_transform = "Khronos PBR Neutral"; w = bpy.data.worlds.new("w2"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .66, .72, 1)
for rx, rz, e in ((45, 40, 4), (60, -70, 1.2), (55, 180, 1)): l = bpy.data.lights.new("s", "SUN"); l.energy = e; x = bpy.data.objects.new("s", l); x.rotation_euler = (math.radians(rx), 0, math.radians(rz)); sc.collection.objects.link(x)
bpy.ops.mesh.primitive_plane_add(size=200); f = bpy.context.object; m = bpy.data.materials.new("floor"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.25, .23, .2, 1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1; f.data.materials.append(m)
q = np.array([v.co for v in L.data.vertices]); lo, hi = q.min(0), q.max(0); mid = Vector((lo + hi) / 2); span = float(np.linalg.norm(hi - lo)); c = bpy.data.cameras.new("c"); c.lens = 85; cam = bpy.data.objects.new("c", c); sc.collection.objects.link(cam); sc.camera = cam; T = E.get("TMPDIR", "/tmp"); A = []
az = [float(x) for x in (E.get("AZ") or ("-35,90,180,35,145,0" if len(a) < 3 else "-35")).split(",")]; el = [float(x) for x in (E.get("EL") or ("25,8,20,45,35,8" if len(a) < 3 else "20")).split(",")]
def shot(x, e, n):
    x, e = math.radians(x), math.radians(e); d = Vector((math.sin(x) * math.cos(e), -math.cos(x) * math.cos(e), math.sin(e))); cam.location = mid + d * span * 2.15 * float(E.get("DIST") or 1); cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); p = f"{T}/gv_look_{os.getpid()}.png"; sc.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); z = np.empty(R * R * 4, np.float32); im.pixels.foreach_get(z); A.append(z.reshape(R, R, 4)); bpy.data.images.remove(im); os.remove(p)
if len(a) < 3:
    for i, x in enumerate(az): shot(x, el[i % len(el)], i)
for s in a[2:]:
    n, fr = s.split(":"); act = bpy.data.actions[n]; arm.animation_data_create(); arm.animation_data.action = act
    if act.slots: arm.animation_data.action_slot = act.slots[0]
    sc.frame_set(int(fr))
    for i, x in enumerate(az): shot(x, el[i % len(el)], s)
C = int(E.get("COLS") or 3)
while len(A) % C: A.append(np.ones((R, R, 4), np.float32))
rows = [np.concatenate(A[i:i + C], 1) for i in range(0, len(A), C)]; g = np.concatenate(rows[::-1], 0); im = bpy.data.images.new("g", g.shape[1], g.shape[0]); im.pixels.foreach_set(g.ravel()); im.filepath_raw = os.path.abspath(a[1]); im.file_format = "JPEG"; im.save(); print("PART", a[1])
