"""A building going up, idle, making something and studying, as the plugin lays the clips of its "stages" over each other (plugin/Stages.cs, Work.cs): one sheet, without the game.

    tools/blender_away.py -b --python tools/remake/stages.py -- <model.glb> <out folder> [heading of the camera in degrees, 0 = straight in front of -y] [build|work|all]
    then: montage <out folder>/*.png -tile 4x -geometry +4+4 sheet.jpg        (names: b<percent> = construction, then w<state>)

Cycles on the processor, so that the helper without a graphics card can do it. Camera: 45 degrees down, as in a battle, but nearer."""
import math, os, sys
import bpy
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]
src, out, head, what = A[0], A[1], float(A[2]) if len(A) > 2 else 25, A[3] if len(A) > 3 else "all"
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
S = bpy.context.scene
arm = next(o for o in S.objects if o.type == "ARMATURE")
for t in arm.animation_data.nla_tracks:
    t.mute = True
acts = {a.name.split("_")[0].lower(): a for a in bpy.data.actions}
for a in bpy.data.actions:                                     # (names of the source game: IDLE_1, TENTACLE_IDLE_1; a building without one stands still)
    if "idle" in a.name.lower():
        acts.setdefault("idle", a)
obs = [o for o in S.objects if o.type == "MESH" and not o.name.startswith("Icosphere")]
for o in S.objects:
    if o.name.startswith("Icosphere"):
        o.hide_render = True
arm.animation_data.action = None                               # measured on the finished building, not in the sunken first frame of "build"
for b in arm.pose.bones:
    b.matrix_basis = Matrix()
P = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
lo, hi = (Vector(f(p[i] for p in P) for i in range(3)) for f in (min, max))
size = max(hi - lo)


def pose(clip, share):
    """Every bone's place in a clip, or None for a clip the model does not have."""
    a = acts.get(clip)
    if a is None:
        return None
    for b in arm.pose.bones:                                   # (a joint this clip does not move must not keep the last clip's place)
        b.matrix_basis = Matrix()
    arm.animation_data.action = a
    arm.animation_data.action_slot = a.slots[0]
    x, y = a.frame_range
    f = x + (y - x) * share
    S.frame_set(int(f), subframe=f - int(f))
    return {b.name: b.matrix_basis.copy() for b in arm.pose.bones}


def show(*layers):
    idle = pose("idle", 0) or {b.name: Matrix() for b in arm.pose.bones}
    done = dict(idle)
    for clip, share in layers:
        q, first = pose(clip, share), None
        ends = [pose(clip, s) for s in (0, .2, .5, 1)]
        for b in q or ():
            if any((e[b][i][j] - (1 if i == j else 0)) ** 2 > 1e-8 for e in ends for i in range(3) for j in range(4)):
                done[b] = q[b]
    arm.animation_data.action = None
    for b in arm.pose.bones:
        b.matrix_basis = done[b.name]
    bpy.context.view_layer.update()


S.render.engine = "CYCLES"
S.cycles.device, S.cycles.samples, S.cycles.use_denoising = "CPU", 12, True
S.render.resolution_x, S.render.resolution_y = 720, 520
S.view_settings.view_transform = "Standard"
w = S.world = bpy.data.worlds.new("w")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.30, .33, .38, 1)
l = bpy.data.lights.new("s", "SUN"); l.energy = 2.6
o = bpy.data.objects.new("s", l); o.rotation_euler = (.7, .2, .6); S.collection.objects.link(o)
me = bpy.data.meshes.new("ground")
me.from_pydata([(x * 60, y * 60, lo.z + .01) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 2, 3)])
g = bpy.data.objects.new("ground", me); S.collection.objects.link(g)
m = bpy.data.materials.new("g"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (.06, .05, .04, 1); me.materials.append(m)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera = cam
d = Vector((math.sin(math.radians(head)) * .707, -math.cos(math.radians(head)) * .707, .707))
cam.location = (lo + hi) / 2 - Vector((0, 0, size * .05)) + d * size * 1.95
cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
jobs = []
if what in ("all", "build"):
    jobs += [(f"b{k:03d}", [("build", k / 100)]) for k in (0, 8, 16, 24, 32, 40, 48, 56, 64, 70, 76, 82, 88, 92, 96, 100)]
if what in ("all", "work"):
    jobs += [("w0_idle", []), ("w1_make10", [("work", .1), ("make", .1)]), ("w2_make50", [("work", .5), ("make", .5)]), ("w3_make95", [("work", .9), ("make", .95)]),
             ("w4_study0", [("study", .1)]), ("w5_study", [("study", .5)]), ("w6_door", [("door", 1)]), ("w7_build100", [("build", 1)])]
for name, layers in jobs:
    show(*layers)
    S.render.filepath = f"{out}/{name}.png"
    bpy.ops.render.render(write_still=True)
print("STAGES", len(jobs), "pictures", out)
