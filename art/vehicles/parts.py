"""parts.py -- <cut.glb> <out.blend> <stem> [yaw=-90]: a sculpt cut into parts, in the place and size prep.py gives the uncut one; every part an object p<number>; flat colour pictures from four sides
(<stem>_<view>.png) and <stem>.json with faces, box and a visible spot of each. parts_label.py writes the numbers on."""
import bpy, sys, math, os, json, colorsys
import numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index("--") + 1:]; yaw = float(a[3]) if len(a) > 3 else -90
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0]); sc = bpy.context.scene; ms = [o for o in sc.objects if o.type == "MESH" and not o.name.startswith("Icosphere")]
for o in ms: o.data = o.data.copy(); o.data.transform(Matrix.Rotation(math.radians(yaw), 4, "Z") @ o.matrix_world); o.parent = None; o.matrix_world = Matrix.Identity(4)
for o in list(sc.objects):
    if o not in ms: bpy.data.objects.remove(o)
co = lambda o: np.array([v.co for v in o.data.vertices]); q = np.concatenate([co(o) for o in ms]); lo, hi = q.min(0), q.max(0); k = 1 / (hi - lo).max(); mid = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]
num = lambda o: int("".join(c for c in o.name.split(".")[0].split("_")[-1] if c.isdigit()) or 0); ms.sort(key=num); info = {}
for i, o in enumerate(ms):
    q = (co(o) - mid) * k; o.data.vertices.foreach_set("co", q.astype(np.float32).ravel()); o.data.update(); o.name = f"p{i}"; o.data.materials.clear(); o.color = (*colorsys.hsv_to_rgb((i * .381966) % 1, .35 + .6 * ((i * 7) % 5) / 5, .95), 1); info[i] = [len(o.data.polygons), q.min(0).round(3).tolist(), q.max(0).round(3).tolist()]
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[1])); R = 1100; S = 1.06; H = (hi - lo)[2] * k / 2
sc.render.engine = "CYCLES"; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .75, .75, 1)
m = bpy.data.materials.new("flat"); m.use_nodes = True; ob = m.node_tree.nodes.new("ShaderNodeObjectInfo"); m.node_tree.links.new(ob.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
for o in ms: o.data.materials.append(m)
l = bpy.data.lights.new("s", "SUN"); l.energy = 2; x = bpy.data.objects.new("s", l); x.rotation_euler = (.8, .1, .6); sc.collection.objects.link(x)
sc.render.resolution_x = sc.render.resolution_y = R; c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = S; cam = bpy.data.objects.new("c", c); sc.collection.objects.link(cam); sc.camera = cam; dg = bpy.context.evaluated_depsgraph_get(); L = {}
for n, d, up in (("front", (0, -1, 0), (0, 0, 1)), ("left", (1, 0, 0), (0, 0, 1)), ("right", (-1, 0, 0), (0, 0, 1)), ("top", (0, 0, 1), (0, 1, 0))):
    d, up = Vector(d), Vector(up); r = up.cross(d); at = Vector((0, 0, H)) + d * 3; cam.matrix_world = Matrix.Translation(at) @ Matrix((r, up, d)).transposed().to_4x4(); sc.render.filepath = f"{a[2]}_{n}.png"; bpy.ops.render.render(write_still=True); hit = {}
    for u in range(140):
        for v in range(140):
            ok, _, _, _, ob, _ = sc.ray_cast(dg, at + r * ((u + .5) / 140 - .5) * S + up * ((v + .5) / 140 - .5) * S, -d)
            if ok: hit.setdefault(ob.name[1:], []).append((u, v))
    L[n] = []
    for p, x in hit.items(): x = np.array(x); m = x.mean(0); j = x[((x - m) ** 2).sum(1).argmin()]; L[n].append((p, float((j[0] + .5) / 140), float(1 - (j[1] + .5) / 140), len(x)))
json.dump(dict(info=info, labels=L), open(a[2] + ".json", "w")); print("PART", len(ms), "parts", {i: v for i, v in info.items()})
