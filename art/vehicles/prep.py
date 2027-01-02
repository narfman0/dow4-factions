"""prep.py -- <model.glb> <out.blend> <views.jpg> [yaw=-90] [faces=220000]: a generated sculpt welded, cleaned, thinned, turned so that its front looks to -Y, standing on z=0 in the middle,
largest side 1.0; six views with its measures. Everything after this works on the .blend, the million triangles are never loaded again."""
import bpy, bmesh, sys, math, os
import numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]; yaw = float(a[3]) if len(a) > 3 else -90; keep = int(a[4]) if len(a) > 4 else 220000
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=a[0]); ms = [o for o in sc.objects if o.type == "MESH" and not o.name.startswith("Icosphere")]
for o in ms: o.data.transform(Matrix.Rotation(math.radians(yaw), 4, "Z") @ o.matrix_world); o.parent = None; o.matrix_world = Matrix.Identity(4)
for o in list(sc.objects):
    if o not in ms: bpy.data.objects.remove(o)
if len(ms) > 1:
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.join()
o = bpy.context.view_layer.objects.active = [x for x in sc.objects if x.type == "MESH"][0]; o.name = "sculpt"; n0 = len(o.data.polygons)
bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); seen = set(); dead = []
for f in bm.faces:            # folded and double faces stall the thinning
    k = tuple(sorted(v.index for v in f.verts))
    if f.calc_area() < 1e-13 or k in seen: dead.append(f)
    seen.add(k)
bmesh.ops.delete(bm, geom=dead, context="FACES_ONLY"); bm.to_mesh(o.data); bm.free(); o.data.validate()
if len(o.data.polygons) > keep: m = o.modifiers.new("d", "DECIMATE"); m.ratio = keep / len(o.data.polygons); o.select_set(True); bpy.ops.object.modifier_apply(modifier="d")
q = np.array([v.co for v in o.data.vertices]); lo, hi = q.min(0), q.max(0); k = 1 / (hi - lo).max(); q = (q - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * k; o.data.vertices.foreach_set("co", q.astype(np.float32).ravel()); o.data.update(); o.data.shade_smooth(); s = (hi - lo) * k
print("PART", os.path.basename(a[0]), n0, "->", len(o.data.polygons), "box", s.round(3)); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[1]))
sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = False; R = 640; sc.render.resolution_x = sc.render.resolution_y = R; sc.view_settings.view_transform = "Khronos PBR Neutral"; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.8, .82, .86, 1)
for rx, rz, e in ((50, 40, 3), (60, -70, 1.5), (55, 180, 1.5)): l = bpy.data.lights.new("s", "SUN"); l.energy = e; x = bpy.data.objects.new("s", l); x.rotation_euler = (math.radians(rx), 0, math.radians(rz)); sc.collection.objects.link(x)
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; cam = bpy.data.objects.new("c", c); sc.collection.objects.link(cam); sc.camera = cam; mid = Vector((0, 0, s[2] / 2)); c.ortho_scale = 1.1; T = os.environ.get("TMPDIR", "/tmp"); A = []
for i, (az, el) in enumerate(((0, 0), (90, 0), (180, 0), (270, 0), (-35, 35), (0, 89.9))):      # front, his left side, rear, his right side, from the front right above, from above (front down)
    x, e = math.radians(az), math.radians(el); d = Vector((math.sin(x) * math.cos(e), -math.cos(x) * math.cos(e), math.sin(e))); cam.location = mid + d * 5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); c.ortho_scale = 1.3 if i == 4 else 1.1
    f = f"{T}/gsc4_{os.getpid()}_{i}.png"; sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); p = np.empty(R * R * 4, np.float32); im.pixels.foreach_get(p); p = p.reshape(R, R, 4); os.remove(f)
    if i != 4:
        for t in np.arange(-.5, .51, .1):             # a grid of tenths
            u = int((t / 1.1 + .5) * R)
            if 0 <= u < R: p[:, u, :3] *= .75; p[u, :, :3] *= .75
            if abs(t) < .01: p[:, u, 0] = .9; p[u, :, 0] = .9
    A.append(p)
g = np.concatenate([np.concatenate(A[3:], 1), np.concatenate(A[:3], 1)], 0); im = bpy.data.images.new("g", 3 * R, 2 * R); im.pixels.foreach_set(g.ravel()); im.filepath_raw = os.path.abspath(a[2]); im.file_format = "JPEG"; im.save()
