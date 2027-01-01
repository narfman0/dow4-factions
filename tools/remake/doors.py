"""The door of a building, shut, half open and open, seen from the front and as in the game.

    blender -b --python tools/remake/doors.py -- <model.glb> <out.jpg or .png> [heading of the camera in degrees, 0 = straight in front of -y] [clip, default door]
"""
import math, sys
import bpy
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]
src, out, head, clip = A[0], A[1], float(A[2]) if len(A) > 2 else 30, A[3] if len(A) > 3 else "door"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
S = bpy.context.scene
arm = next(o for o in S.objects if o.type == "ARMATURE")
for t in arm.animation_data.nla_tracks:
    t.mute = True
act = next(a for a in bpy.data.actions if a.name.split("_")[0].lower() == clip)
print("CLIPS", [(a.name, tuple(a.frame_range)) for a in bpy.data.actions])
arm.animation_data.action = act
arm.animation_data.action_slot = act.slots[0]
obs = [o for o in S.objects if o.type == "MESH" and not o.name.startswith("Icosphere")]
for o in S.objects:
    if o.name.startswith("Icosphere"):
        o.hide_render = True
P = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
lo, hi = (Vector(f(p[i] for p in P) for i in range(3)) for f in (min, max))
size = max(hi - lo)
S.render.engine = "BLENDER_EEVEE"
S.render.resolution_x, S.render.resolution_y = 760, 520
w = S.world = bpy.data.worlds.new("w")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .53, .58, 1)
for r, e in (((.7, .2, .6), 4), ((1.1, 0, -2.2), 1.5)):
    l = bpy.data.lights.new("s", "SUN"); l.energy = e
    o = bpy.data.objects.new("s", l); o.rotation_euler = r; S.collection.objects.link(o)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera = cam
front = Vector(((lo.x + hi.x) / 2, lo.y, (lo.z + hi.z) * .35))
files = []
for v, (h, el, dist) in enumerate(((head, 42, 1.15), (head * .3, 12, .72))):
    for i, f in enumerate((0, .5, 1)):
        a, b = act.frame_range
        S.frame_set(round(a + (b - a) * f))
        d = Vector((math.sin(math.radians(h)) * math.cos(math.radians(el)), -math.cos(math.radians(h)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
        cam.location = front + d * size * dist
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        S.render.filepath = f"{out}.{v}{i}.png"
        bpy.ops.render.render(write_still=True)
        files.append(S.render.filepath)
print("DOORS", " ".join(files))
