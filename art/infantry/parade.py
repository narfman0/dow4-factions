"""Several figures side by side in Blender, each playing its own clips:  blender -b --factory-startup -P parade.py -- <out dir> <figure.glb>=<metres>=<NAME> ... -- <scene>=<clip,clip,..: one a figure> ...
One numbered picture a frame (30 a second) and index.json; then parade_sheet.py <out dir> <film.mp4> <sheet.jpg>. A clip that loops (idle, run, fire, fly) goes round, any other holds its last pose."""
import bpy, json, math, os, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; k = a.index("--"); out = a[0]; figs = [x.split("=") for x in a[1:k]]; scenes = [(n, c.split(",")) for n, c in (x.split("=") for x in a[k + 1:])]; os.makedirs(out, exist_ok=True); N = len(figs); GAP = float(os.environ.get("GAP") or 3.1)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; R = []
for i, (path, m, _) in enumerate(figs):
    had, acts = set(bpy.data.objects), set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=path); obs = [o for o in bpy.data.objects if o not in had]; arm = next(o for o in obs if o.type == "ARMATURE"); root = bpy.data.objects.new("root", None); sc.collection.objects.link(root)
    for o in obs:
        if o.parent is None: o.parent = root
        if o.name.startswith("Icosphere"): o.hide_render = True
    root.scale = (float(m),) * 3; root.location.x = (i - (N - 1) / 2) * GAP
    for t in arm.animation_data.nla_tracks: t.mute = True
    arm.animation_data.action = None; A = {c.name.split("|")[-1].split(".")[0]: c for c in bpy.data.actions if c not in acts}; C = {}
    for n, act in A.items():
        D = {}
        for fc in act.layers[0].strips[0].channelbag(act.slots[0]).fcurves: D.setdefault(fc.data_path, {})[fc.array_index] = fc
        C[n] = (act.frame_range[1], D)
    for pb in arm.pose.bones: pb.rotation_mode = "QUATERNION"
    R.append((arm, C))
def pose(arm, C, n, f):
    """each figure has its own clock, the scene has only one: the keys are read by hand"""
    end, D = C[n]; f = f % end if n.startswith(("idle", "run", "fire", "jump_fly")) else min(f, end)
    for path, fcs in D.items():
        pb = arm.path_resolve(path.rsplit(".", 1)[0]); v = getattr(pb, path.rsplit(".", 1)[1])
        for i, fc in fcs.items(): v[i] = fc.evaluate(f)
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 8; sc.render.resolution_x, sc.render.resolution_y = 1600, 640; sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.55, .58, .62, 1); bg.inputs[1].default_value = .7
for rx, rz, e in ((50, 40, 4), (60, -70, 1.2)):
    l = bpy.data.lights.new("s", "SUN"); l.energy = e; l.angle = .1; o = bpy.data.objects.new("s", l); o.rotation_euler = (math.radians(rx), 0, math.radians(rz)); sc.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=400); f = bpy.context.object; fm = bpy.data.materials.new("floor"); fm.use_nodes = True; fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.16, .145, .13, 1); f.data.materials.append(fm)
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = N * GAP + .6; cam = bpy.data.objects.new("c", c); sc.collection.objects.link(cam); sc.camera = cam; e = math.radians(float(os.environ.get("EL") or 16)); d = Vector((0, -math.cos(e), math.sin(e))); cam.location = Vector((0, 0, 1.25)) + d * 40; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
n, index, turn = 0, [], math.radians(float(os.environ.get("TURN") or 24))
for arm, _ in R:
    r = arm
    while r.parent: r = r.parent
    r.rotation_euler.z = turn
for name, clips in scenes:
    index.append((name, n)); L = int(max(R[i][1][c][0] for i, c in enumerate(clips) if c != "-")) + (14 if name.startswith("death") else 1)
    for f in range(L):
        for (arm, C), c in zip(R, clips): pose(arm, C, c if c != "-" else "idle_1", f)
        sc.render.filepath = os.path.join(out, f"{n:05d}.jpg"); bpy.ops.render.render(write_still=True); n += 1
json.dump(dict(frames=n, index=index, names=[x[2] for x in figs]), open(os.path.join(out, "index.json"), "w")); print("PART frames", n)
