"""turned.py: pictures of a model with its guns turned and tilted as the game does it, or late in a clip. Cycles on the processor, so srv can draw it.

    BLENDER -b --factory-startup -P tools/remake/turned.py -- <mapping.json> <model> <glb> <out dir> <shot> ...
    shot: name=<yaw bone>:<yaw>:<tilt>@az,el,dist      or name=<clip>:<share 0..1>@az,el,dist     (dist in half diagonals of the model; az 0 = from the front)
    add "+" to dist (1.2+) to look at the gun instead of the model's middle"""
import bpy, json, math, os, re, sys
from mathutils import Matrix, Vector
args = sys.argv[sys.argv.index("--") + 1:]
spec = json.loads(re.sub(r"^\s*//.*$", "", open(args[0], encoding="utf-8").read(), flags=re.M))["models"][args[1]]
src, out, shots = args[2], args[3], args[4:]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); sc = bpy.context.scene
A = max((o for o in sc.objects if o.type == "ARMATURE"), key=lambda o: len(o.data.bones)); ms = [o for o in sc.objects if o.type == "MESH" and not o.name.startswith("Icosphere")]
for o in sc.objects:
    if o.type == "MESH" and o not in ms: o.hide_render = True
for t in A.animation_data.nla_tracks: t.mute = True
acts = {a.name.lower(): a for a in bpy.data.actions}
sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 800, 600; sc.view_settings.view_transform = "Khronos PBR Neutral"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; g = w.node_tree.nodes["Background"].inputs; g[0].default_value = (.75, .78, .82, 1); g[1].default_value = .9
L = bpy.data.lights.new("s", "SUN"); L.energy = 4; L.angle = .15; o = bpy.data.objects.new("s", L); o.rotation_euler = (math.radians(50), 0, math.radians(60)); sc.collection.objects.link(o)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 60


def box():
    dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in ms:
        e = o.evaluated_get(dg); P += [e.matrix_world @ v.co for v in list(e.data.vertices)[::7]]
    return Vector(map(min, *P)), Vector(map(max, *P))


def clip(name, f):
    for pb in A.pose.bones: pb.matrix_basis = Matrix()
    a = next(a for k, a in acts.items() if k.startswith(name.lower())); A.animation_data.action = a
    A.animation_data.action_slot = next((s for s in a.slots if s.name_display == A.name), a.slots[0])
    sc.frame_set(round(a.frame_range[0] + (a.frame_range[1] - a.frame_range[0]) * f)); bpy.context.view_layer.update()


def turn(bone, deg, axis):
    pb = A.pose.bones[bone]; W = A.matrix_world; M = W @ pb.matrix; c = M.translation.copy()
    pb.matrix = W.inverted() @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-c) @ M; bpy.context.view_layer.update()


for s in shots:
    name, rest = s.split("=", 1); what, view = rest.rsplit("@", 1); az, el, dist = view.split(","); parts = what.split(":")
    if len(parts) == 3:
        bone, yaw, tilt = parts[0], float(parts[1]), float(parts[2])
        clip((spec.get("fire") or spec["idle"])[0], 0); keep = {p.name: p.matrix_basis.copy() for p in A.pose.bones}; A.animation_data.action = None
        for p in A.pose.bones: p.matrix_basis = keep[p.name]
        bpy.context.view_layer.update()
        for b in next((p.get("pitch", []) for p in spec.get("aim", []) if p["yaw"] == bone), []): turn(b, tilt, Vector((-1, 0, 0)))
        turn(bone, yaw, "Z"); at = (A.matrix_world @ A.pose.bones[bone].matrix).translation.copy()
    else:
        clip(parts[0], float(parts[1])); at = None
    lo, hi = box(); mid = (lo + hi) / 2 if at is None or "+" not in dist else at; r = (hi - lo).length / 2 * float(dist.rstrip("+")) * 2.1
    a, e = math.radians(float(az)), math.radians(float(el)); v = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = mid + v * r; cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = f"{out}/{name}.png"; bpy.ops.render.render(write_still=True)
print("TURNED", len(shots))
