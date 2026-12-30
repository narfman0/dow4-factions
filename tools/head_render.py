"""Blender half of head_check.py: <work>/<model>.npz -> <model>.head.png (close up from the front) and <model>.idle.png (whole)."""
import math, os, sys
import bpy, mathutils
import numpy as np
D, *TAGS = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x = sc.render.resolution_y = 256
sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "TEXTURE"; sh.show_backface_culling = True; sh.background_type = "WORLD"; sc.display.render_aa = "8"
w = bpy.data.worlds.new("w"); sc.world = w; w.color = (.35, .42, .5); sc.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); cam.data.type = "ORTHO"; cam.data.clip_end = 1e5; sc.collection.objects.link(cam); sc.camera = cam

def shot(path, c, size, az, el):
    az, el = math.radians(az), math.radians(el); d = mathutils.Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.location = mathutils.Vector(c) + d * size * 6; cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); cam.data.ortho_scale = size; sc.render.filepath = path; bpy.ops.render.render(write_still=True)

for t in TAGS:
    z = np.load(f"{D}/{t}.npz"); n = int(z["n"]); uv = z["uv"]; F = [z[f"s{i}"] for i in range(n)]; mi = np.concatenate([np.full(len(x), i) for i, x in enumerate(F)]); F = np.concatenate(F).astype("i4")
    a = -math.radians(float(z["yaw"])); c, s = math.cos(a), math.sin(a)
    def turn(v): x, y = -v[..., 0], -v[..., 2]; return np.stack([x * c - y * s, x * s + y * c, v[..., 1]], -1)      # Unity's left-handed axes to Blender's
    q = turn(z["p_idle"]); me = bpy.data.meshes.new(t); me.vertices.add(len(uv)); me.loops.add(F.size); me.polygons.add(len(F)); R = F[:, ::-1].ravel()
    me.vertices.foreach_set("co", q.astype("f4").ravel()); me.loops.foreach_set("vertex_index", R); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3)); me.polygons.foreach_set("material_index", mi.astype("i4"))
    me.uv_layers.new(name="uv").data.foreach_set("uv", uv[R].astype("f4").ravel())
    for i in range(n):
        m = bpy.data.materials.new(t); m.use_nodes = True; k = int(z[f"t{i}"]); me.materials.append(m)
        if k >= 0: x = m.node_tree.nodes.new("ShaderNodeTexImage"); x.image = bpy.data.images.load(f"{D}/{t}_{k}.png"); m.node_tree.nodes.active = x
    me.update(); ob = bpy.data.objects.new(t, me); sc.collection.objects.link(ob); u = q[np.unique(F)]; lo, hi = u.min(0), u.max(0); h = float(hi[2] - lo[2])
    shot(f"{D}/{t}.idle.png", (lo + hi) / 2, max(float(np.linalg.norm((hi - lo)[:2])), h) * 1.05, 30, 20)
    if "head" in z: shot(f"{D}/{t}.head.png", turn(z["head"][:3]), float(z["head"][3]) * 1.9, 25, 8)
    else: m2 = np.median(u[u[:, 2] > hi[2] - .42 * h], 0); shot(f"{D}/{t}.head.png", (m2[0], m2[1], hi[2] - .24 * h), h * .55, 12, 8)
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    for m in list(bpy.data.materials): bpy.data.materials.remove(m)
    for im in list(bpy.data.images): bpy.data.images.remove(im)
