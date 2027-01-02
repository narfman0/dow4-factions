"""parts_zoom.py -- <x_seg.blend of parts.py> <stem> name:x,y,z:azimuth,elevation:width ...: closer pictures of the numbered parts, in the form parts_label.py reads (four at a time). Azimuth 0 = from the front, 90 = from its left"""
import bpy, sys, math, json
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); sc = bpy.context.scene; R = 1100; sc.render.resolution_x = sc.render.resolution_y = R; sc.render.engine = "CYCLES"; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .75, .75, 1)
m = bpy.data.materials.new("flat"); m.use_nodes = True; ob = m.node_tree.nodes.new("ShaderNodeObjectInfo"); m.node_tree.links.new(ob.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
for o in sc.objects: o.data.materials.clear(); o.data.materials.append(m)
l = bpy.data.lights.new("s", "SUN"); l.energy = 2; x = bpy.data.objects.new("s", l); x.rotation_euler = (.8, .1, .6); sc.collection.objects.link(x); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; L = {}; dg = bpy.context.evaluated_depsgraph_get()
for v in a[2:]:
    n, c, d, w = v.split(":"); c = Vector([float(x) for x in c.split(",")]); az, el = (math.radians(float(x)) for x in d.split(",")); S = float(w); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); q = d.to_track_quat("Z", "Y"); cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = q; cam.location = c + d * S; cam.data.ortho_scale = S; cam.data.clip_start = .001; r, up = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0)); hit = {}
    sc.render.filepath = f"{a[1]}_{n}.png"; bpy.ops.render.render(write_still=True)
    for i in range(160):
        for j in range(160):
            ok, _, _, _, ob, _ = sc.ray_cast(dg, cam.location + r * ((i + .5) / 160 - .5) * S + up * ((j + .5) / 160 - .5) * S, -d)
            if ok: hit.setdefault(ob.name[1:], []).append((i, j))
    L[n] = []
    for p, x in hit.items(): x = np.array(x); m = x.mean(0); k = x[((x - m) ** 2).sum(1).argmin()]; L[n].append((p, float((k[0] + .5) / 160), float(1 - (k[1] + .5) / 160), len(x)))
json.dump(dict(labels=L), open(a[1] + ".json", "w"))
