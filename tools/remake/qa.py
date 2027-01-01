"""The look at the end, before a remake is shown to anybody: old and new side by side, close, and a list of where they differ.
    tools/remake/qa.sh <race>/<model> [new.glb]   ->  <repo>/out/remake/<model>/qa.jpg and the QA lines on the screen
Figures: both hands from four sides, head, chest, feet. Vehicles: six sides and every gun. Upper row old, lower row new, same pose, same camera,
what stands in front of the part is cut away. The QA lines: points of one surface that are further than the limit from the other, by bone.
A part on the wrong side or a missing one shows there; differences made on purpose show too. Small things do not: the Grey Knight's first hands were
backwards and the numbers said nothing (a test "would it fit better mirrored" passed them as well, so it is not in here). The picture decides."""
import bpy, json, math, os, re, sys
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
race, model, new, out = sys.argv[sys.argv.index("--") + 1:][:4]
WS = os.environ.get("DOW4_WS") or os.path.expanduser("~/workspace"); repo = f"{WS}/dow4-{race}"
spec = json.loads(re.sub(r"^\s*//.*$", "", open(f"{repo}/pack/mapping.json", encoding="utf-8").read(), flags=re.M))["models"][model]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene


def load(path):
    o0, a0 = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=path)
    obs = [o for o in bpy.data.objects if o not in o0]
    arm = max((o for o in obs if o.type == "ARMATURE"), key=lambda o: len(o.data.bones), default=None)
    for o in obs:
        if o.animation_data:
            for t in o.animation_data.nla_tracks:
                t.mute = True
            o.animation_data.action = None
    if arm:
        for b in arm.pose.bones:
            b.matrix_basis.identity()
        idle = (spec.get("idle") or [None])[0]
        act = next((a for a in bpy.data.actions if a not in a0 and idle and a.name.lower().startswith(idle.lower())), None)
        if act:
            arm.animation_data.action = act
            if len(act.slots):
                arm.animation_data.action_slot = next((s for s in act.slots if s.name_display == arm.name), act.slots[0])
            sc.frame_set(int(act.frame_range[0]))
    bpy.context.view_layer.update()
    return dict(arm=arm, obs=obs, mesh=[o for o in obs if o.type == "MESH" and not o.name.startswith("Icosphere")])


def surface(M, n=14000):
    """Points spread evenly over the skin, each with the bone that holds it."""
    dg = bpy.context.evaluated_depsgraph_get(); T, B = [], []
    for o in M["mesh"]:
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); names = [g.name for g in o.vertex_groups]
        own = [max(v.groups, key=lambda g: g.weight).group if v.groups else -1 for v in o.data.vertices]
        co = [e.matrix_world @ v.co for v in me.vertices]
        for t in me.loop_triangles:
            T.append([co[i][:] for i in t.vertices]); k = own[t.vertices[0]]; B.append(names[k] if 0 <= k < len(names) else "static")
        e.to_mesh_clear()
    T = np.array(T); a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); g = np.random.default_rng(1)
    i = g.choice(len(T), n, p=a / a.sum()); u = g.random((n, 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]
    return T[i, 0] + (T[i, 1] - T[i, 0]) * u[:, :1] + (T[i, 2] - T[i, 0]) * u[:, 1:], [B[k] for k in i]


O, N = load(f"{repo}/out/surface/{model}.glb"), load(new)
(PO, BO), (PN, BN) = surface(O), surface(N)
lo, hi = PO.min(0), PO.max(0); size = float(max(hi - lo)); man = O["arm"] is not None and not spec.get("aim") and all(f"bip01 l {b}" in O["arm"].pose.bones for b in ("hand", "foot"))     # tanks carry a gunner's bones
lim = .06 if man else .10
print("QA", race, model, "size old", np.round(hi - lo, 2).tolist(), "new", np.round(PN.max(0) - PN.min(0), 2).tolist(), "limit", lim, "m")
for what, P, B, Q in (("old part without a new one near", PO, BO, PN), ("new part without an old one near", PN, BN, PO)):
    kd = KDTree(len(Q))
    for i, q in enumerate(Q):
        kd.insert(q, i)
    kd.balance(); d = np.array([kd.find(p)[2] for p in P]); rows = []
    for b in set(B):
        k = np.array([x == b for x in B]); far = k & (d > lim)
        if far.sum() >= 12 and far.sum() > .06 * k.sum():
            rows.append((int(far.sum()), b, round(100 * far.sum() / k.sum()), round(float(d[far].max()) * 100), np.round(P[far].mean(0), 2).tolist()))
    print("QA", what, f"{100 * (d > lim).mean():.1f} % of the skin;", "; ".join(f"{b}: {s} % of it, up to {m} cm, round {c}" for _, b, s, m, c in sorted(rows, reverse=True)[:6]) or "nothing")

if man:
    print("QA hands: LOOK at the first two rows: knuckles, thumb and fingertips on the same side as the old hand? No number here tells it.")
ids = [i.identifier for i in sc.render.bl_rna.properties["engine"].enum_items]
sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in ids else "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.6, .64, .7, 1); bg.inputs[1].default_value = 1.1
sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 3.5; sun.rotation_euler = (.7, .2, .5); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; PX = 400
sc.render.resolution_x = sc.render.resolution_y = PX
at = lambda b: (O["arm"].matrix_world @ O["arm"].pose.bones[b].matrix).translation
Z = []          # title, middle, width, direction to the camera, metres kept in front of the middle
if man:
    for k, name, s in (("l", "left hand", 1), ("r", "right hand", -1)):
        q = [n for n in (f"bip01 {k} hand", f"bip01 {k} finger1", f"bip01 {k} finger2") if n in O["arm"].pose.bones]; m = sum((at(n) for n in q), Vector()) / len(q)
        Z += [(f"{name}, {v}", m, .5, d, .24) for v, d in (("front", (0, -1, .15)), ("outside", (s, -.1, .15)), ("inside", (-s, -.3, .15)), ("top", (0, -.25, 1)))]
    hd, sp = at("bip01 head") + Vector((0, 0, .1)), at("bip01 spine2")
    Z += [("head, front", hd, .7, (0, -1, .1), 1), ("head, side", hd, .7, (1, -.2, .1), 1), ("chest", sp, 1.3, (0, -1, .1), 2), ("back", sp, 1.3, (0, 1, .1), 2)]
    Z += [(f"{n} foot", at(f"bip01 {k} foot") + Vector((0, -.05, .1)), .7, (s * .8, -1, .3), .4) for k, n, s in (("l", "left", 1), ("r", "right", -1))]
mid = Vector((lo + hi) / 2)
Z += [(n, mid, size * 1.12, d, 50) for n, d in (("front", (0, -1, .05)), ("back", (0, 1, .05)), ("its left", (1, 0, .05)), ("its right", (-1, 0, .05)), ("top", (0, -.02, 1)), ("game", (.57, -.57, .62)))]
if not man and O["arm"]:
    seen = []
    for a in spec.get("aim", []):
        for b in [a["yaw"]] + list(a.get("pitch", [])):
            if b in O["arm"].pose.bones and all((at(b) - q).length > .5 for q in seen):
                seen.append(at(b)); Z.append((b, at(b) + Vector((0, -.4, 0)), 2.2, (.8 if at(b).x >= 0 else -.8, -1, .5), 3))
ims = {}
for key, M, X in (("old", O, N), ("new", N, O)):
    for o in X["obs"] + M["obs"]:
        o.hide_render = o not in M["mesh"]
    for i, (_t, m, wide, d, keep) in enumerate(Z):
        d = Vector(d).normalized(); cam.data.ortho_scale = wide; cam.data.clip_start, cam.data.clip_end = max(20 - keep, .01), 60
        cam.location = Vector(m) + d * 20; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{out}/_qa_{key}_{i}.png"; bpy.ops.render.render(write_still=True)
json.dump([z[0] for z in Z], open(f"{out}/_qa.json", "w")); print("QA pictures", len(Z))
