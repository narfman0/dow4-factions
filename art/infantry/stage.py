"""Old beside new in Blender, before any match:  blender -b -P stage.py -- <out dir> <old.glb> <scale> <new.glb> <scale> clip=oldclip=newclip ...
One numbered picture a frame (30 a second): the old figure on the left, the new one on the right, each pair of clips in turn.
FILM_LENS=58 FILM_Z=1.3 (environment): room for a figure with something tall on its back."""
import bpy, sys, math, os, json
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; out, old, so, new, sn = a[:5]; pairs = [p.split("=") for p in a[5:]]; os.makedirs(out, exist_ok=True); EVERY = int(os.environ.get("EVERY", 1) or 1)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; R = {}
for who, path, k, x in (("old", old, float(so), -1.9), ("new", new, float(sn), 1.9)):
    had, acts = set(bpy.data.objects), set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=path); obs = [o for o in bpy.data.objects if o not in had]; arm = next(o for o in obs if o.type == "ARMATURE"); root = bpy.data.objects.new(who, None); sc.collection.objects.link(root)
    for o in obs:
        if o.parent is None: o.parent = root
        if o.name.startswith("Icosphere"): o.hide_render = True
    root.scale = (k, k, k); root.location.x = x; root.location.y = x * .4; A = {c.name.split("|")[-1]: c for c in bpy.data.actions if c not in acts}; R[who] = (arm, A, root)
    for t in arm.animation_data.nla_tracks: t.mute = True
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_mode = "QUATERNION"
def clip(who, n): A = R[who][1]; return A.get(n) or next(v for k, v in A.items() if k.split(".")[0] == n)
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 8; sc.render.resolution_x, sc.render.resolution_y = 1280, 640; sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 90
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.55, .58, .62, 1); bg.inputs[1].default_value = .7
for rx, rz, e in ((50, 40, 4), (60, -70, 1.2)):
    l = bpy.data.lights.new("s", "SUN"); l.energy = e; l.angle = .1; o = bpy.data.objects.new("s", l); o.rotation_euler = (math.radians(rx), 0, math.radians(rz)); sc.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=400); f = bpy.context.object; fm = bpy.data.materials.new("floor"); fm.use_nodes = True; fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.16, .145, .13, 1); f.data.materials.append(fm)
def cam(az, el, dist, lens, z):
    c = bpy.data.cameras.new("c"); c.lens = lens; o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); x, e = math.radians(az), math.radians(el); d = Vector((math.sin(x) * math.cos(e), -math.cos(x) * math.cos(e), math.sin(e))); o.location = Vector((0, 0, z)) + d * dist; o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); return o
sc.camera = cam(float(os.environ.get("FILM_AZ") or 22), float(os.environ.get("FILM_EL") or 24), 18, float(os.environ.get("FILM_LENS") or 72), float(os.environ.get("FILM_Z") or .95)); n = 0; index = []


def pose(who, act, t):
    """both figures have their own clock, the scene has only one: the keys are read by hand"""
    arm = R[who][0]
    for fc in act.layers[0].strips[0].channelbag(act.slots[0]).fcurves:
        path, prop = fc.data_path.rsplit(".", 1)
        try: getattr(arm.path_resolve(path), prop)[fc.array_index] = fc.evaluate(t)
        except ValueError: pass          # a key for a bone that is not there


for label, o, q in pairs:
    acts, loops = {"old": clip("old", o), "new": clip("new", q)}, any(k in q for k in ("idle", "run")); ends = {k: int(c.frame_range[1]) for k, c in acts.items()}; index.append((label, n))
    for fr in range(0, 66 if "run" in q else max(ends.values()) + (0 if loops else 12), EVERY):
        for who, c in acts.items(): pose(who, c, fr % ends[who] if loops else min(fr, ends[who]))
        sc.render.filepath = f"{out}/{n:05d}.jpg"; bpy.ops.render.render(write_still=True); n += 1
json.dump(dict(index=index, frames=n, every=EVERY), open(out + "/index.json", "w")); print("PART", n, "pictures")
