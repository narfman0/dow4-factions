"""Two men and a gun on wheels as ONE model: blender -b --factory-startup -P team.py -- <team.json> <work dir> [--glb]

<work dir>/../<crew>/build/rigged.blend (build.py, anim.py with clips_crew.py) stands twice in it, the generated gun is thinned, its wheels get bones of their own, and everything shares one picture (men left, gun right).
team.json: crew, gun {glb, yaw (muzzle to -Y), size (its length in the men's height), at (place of the axle on the ground), axle [y behind the middle, z], radius, wheels (from where on, sideways), spokes, triangles},
box {glb, size, triangles, handle}, men {m1: [x, y, yaw], ...} at the gun, "move" the same while it rolls, "lift": degrees the trail is raised then, clips {name: [clip of m1, clip of m2, kind]}"""
import bpy, json, math, os, sys
import numpy as np
from mathutils import Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index("--") + 1:]; T = json.load(open(a[0])); W = os.path.abspath(a[1]); NAME = os.path.splitext(os.path.basename(a[0]))[0]; CREW = os.path.join(W, "..", T["crew"]); V = Vector; I4 = Matrix.Identity(4); R = 1024
bpy.ops.wm.open_mainfile(filepath=os.path.join(CREW, "build", "rigged.blend")); sc = bpy.context.scene; arm0 = next(o for o in sc.objects if o.type == "ARMATURE"); man = next(o for o in sc.objects if o.type == "MESH"); REST0 = {b.name: b.matrix_local.copy() for b in arm0.data.bones}; PAR0 = {b.name: b.parent.name if b.parent else None for b in arm0.data.bones}
J = json.loads(sc["joints"]); FIST = V(J["handr"][0]).lerp(V(J["handr"][1]), .85) - V(J["handr"][0])
def spot(s): x, y, yaw = s; return Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
def co(o): q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", q); return q.reshape(-1, 3)
def only(*o): bpy.ops.object.select_all(action="DESELECT"); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
def apply(o, kind, **k):
    only(o); m = o.modifiers.new("m", kind); [setattr(m, x, v) for x, v in k.items()]; bpy.ops.object.modifier_apply(modifier="m")
def load(path, yaw, size):
    had = set(sc.objects); bpy.ops.import_scene.gltf(filepath=os.path.realpath(os.path.join(W, path))); o = next(x for x in sc.objects if x not in had and x.type == "MESH"); o.data.transform(Matrix.Rotation(math.radians(yaw), 4, "Z") @ o.matrix_world); o.parent = None; o.matrix_world = I4
    for x in [x for x in sc.objects if x not in had and x is not o]: bpy.data.objects.remove(x)
    q = co(o); lo, hi = q.min(0), q.max(0); k = size / max(hi[0] - lo[0], hi[1] - lo[1]); o.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))); return o
G = T["gun"]; B = T["box"]; gun, box = load(G["glb"], G["yaw"], G["size"]), load(B["glb"], B["yaw"], B["size"]); ax = V((0, G["axle"][0] * G["size"], G["axle"][1] * G["size"])); gun.data.transform(Matrix.Translation((0, G["at"] - ax.y, 0))); ax.y = G["at"]; rad = G["radius"] * G["size"]
BOX = spot(T["box"]["at"]); box.data.transform(BOX); HANDLE = BOX @ V((0, 0, B["handle"] * B["size"])); low = []
for o, n in ((gun, G["triangles"]), (box, B["triangles"])):
    g = o.copy(); g.data = o.data.copy(); sc.collection.objects.link(g); apply(g, "WELD", merge_threshold=1e-5); apply(g, "DECIMATE", ratio=n / len(g.data.polygons)); low.append(g)
# what turns: everything about the axle outside the hub's inner edge
g = low[0]; q = co(g); wheel = (np.abs(q[:, 0]) > G["wheels"] * G["size"]) & (np.hypot(q[:, 1] - ax.y, q[:, 2] - ax.z) < rad * 1.05)
if G.get("not_wheel"): x0, x1, z0 = G["not_wheel"]; wheel &= ~((q[:, 0] > x0 * G["size"]) & (q[:, 0] < x1 * G["size"]) & (q[:, 2] > z0 * G["size"]))
for n, s in (("wheell", wheel & (q[:, 0] > 0)), ("wheelr", wheel & (q[:, 0] < 0)), ("carriage", ~wheel)): g.vertex_groups.new(name=n).add(np.nonzero(s)[0].tolist(), 1, "REPLACE"); print("PART", n, int(s.sum()), "places")
low[1].vertex_groups.new(name="ammo").add(list(range(len(low[1].data.vertices))), 1, "REPLACE")
for x in low:
    [x.data.uv_layers.remove(u) for u in list(x.data.uv_layers)]; x.data.materials.clear()
only(low[1], low[0]); bpy.ops.object.join(); g = low[0]; g.name = "gear"; g.data.uv_layers.new(name="uv"); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.002, area_weight=.3); bpy.ops.object.mode_set(mode="OBJECT"); g.data.shade_smooth(); bpy.ops.object.shade_auto_smooth(angle=.7); [bpy.ops.object.modifier_apply(modifier=x.name) for x in list(g.modifiers)]
sys.path.insert(0, H); import layout; layout.better(g.data, R)          # Blender's layout or xatlas, whichever gives the gun more picture
# its pictures, as in build.py
sc.render.engine = "CYCLES"; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.render.bake.margin = 5; sc.view_settings.view_transform = "Standard"; mat = bpy.data.materials.new("gear"); mat.use_nodes = True; g.data.materials.append(mat); nt = mat.node_tree; src = []; man.hide_render = True
for o in (gun, box):
    t = o.data.materials[0].node_tree; bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); mr = bs.inputs["Roughness"].links[0].from_node; mr = mr if mr.type == "TEX_IMAGE" else next(l.from_node for i in mr.inputs for l in i.links); src.append((t, bs, out, {"base": bs.inputs["Base Color"].links[0].from_node, "orm": mr}, t.nodes.new("ShaderNodeEmission")))
def bake(name, kind, data):
    i = bpy.data.images.new("gear_" + name, R, R); i.colorspace_settings.name = "Non-Color" if data else "sRGB"; n = nt.nodes.new("ShaderNodeTexImage"); n.image = i; nt.nodes.active = n
    for t, bs, out, pics, em in src:
        if name in pics: t.links.new(pics[name].outputs["Color"], em.inputs["Color"]); t.links.new(em.outputs[0], out.inputs["Surface"])
        else: t.links.new(bs.outputs[0], out.inputs["Surface"])
    only(*([gun, box] if kind != "AO" else []), g); bpy.ops.object.bake(type=kind, use_selected_to_active=kind != "AO", cage_extrusion=.008, max_ray_distance=.02, use_clear=True); return np.array(i.pixels[:], np.float32).reshape(R, R, 4)
base, orm, nrm = bake("base", "EMIT", False), bake("orm", "EMIT", True), bake("normal", "NORMAL", True); gun.hide_render = box.hide_render = True; sc.cycles.samples = 48; ao = bake("ao", "AO", True)[..., 0]
exec(open(os.path.join(H, "coat.py")).read()); base[..., :3], o_, zone = coat(base[..., :3], orm[..., :3], ao, {**T["coat"], "_part": np.ones(base.shape[:2], np.uint8)}); orm[..., :3] = o_; z = np.ones_like(base); z[..., :3] = zone; os.makedirs(W + "/build/textures", exist_ok=True)
new = {}
for n, right in (("base", base), ("orm", orm), ("normal", nrm), ("zone", z)):          # one picture: the men in the left half, the gun in the right one
    i = bpy.data.images.load(os.path.join(CREW, "build", "textures", n + ".png")); i.colorspace_settings.name = "sRGB" if n == "base" else "Non-Color"; s = i.size[0]; p = np.array(i.pixels[:], np.float32).reshape(s, s, 4); k = s // R; p = p.reshape(R, k, R, k, 4).mean((1, 3)); right[..., 3] = 1; p[..., 3] = 1
    o = bpy.data.images.new(f"{NAME}_{n}", 2 * R, R); o.colorspace_settings.name = i.colorspace_settings.name; o.pixels.foreach_set(np.concatenate([p, right], 1).ravel()); o.update(); o.filepath_raw = W + f"/build/textures/{n}.png"; o.file_format = "PNG"; o.save(); d = open(o.filepath_raw, "rb").read(); o.pack(data=d, data_len=len(d)); new[n] = o
m0 = man.data.materials[0]; m0.name = NAME
for n in m0.node_tree.nodes:
    if n.type == "TEX_IMAGE" and n.image: n.image = next((new[k] for k in new if n.image.name.split(".")[0].endswith("_" + k)), n.image)
def squeeze(o, x0):
    u = o.data.uv_layers[0]; q = np.empty(len(u.data) * 2, np.float32); u.data.foreach_get("uv", q); q = q.reshape(-1, 2); q[:, 0] = np.clip(q[:, 0], 0, 1) / 2 + x0; u.data.foreach_set("uv", q.ravel())
squeeze(g, .5); g.data.materials.clear(); g.data.materials.append(m0); squeeze(man, 0.); bpy.data.objects.remove(gun); bpy.data.objects.remove(box)
# the men
SPOT = {m: spot(s) for m, s in T["men"].items()}; RUN = {m: spot(s) for m, s in T["move"].items()}; BM = [b for b in REST0 if b != "gun"]; body = []
for m, S in SPOT.items():
    o = man.copy(); o.data = man.data.copy(); sc.collection.objects.link(o); o.modifiers.clear(); o.parent = None; o.data.transform(S); [setattr(v, "name", f"{m}_{v.name}") for v in o.vertex_groups]; body.append(o)
bpy.data.objects.remove(man); only(*body, g)
for o in body: o.data.uv_layers[0].name = "uv"; o.data.uv_layers.active_index = 0
bpy.ops.object.join(); g.name = NAME; ad = bpy.data.armatures.new("rig"); arm = bpy.data.objects.new("rig_team", ad); sc.collection.objects.link(arm); only(arm); bpy.ops.object.mode_set(mode="EDIT"); own = {"carriage": ((0, 0, 0), None), "wheell": ((.1, ax.y, ax.z), "carriage"), "wheelr": ((-.1, ax.y, ax.z), "carriage"), "ammo": (tuple(HANDLE), None)}
for b, (h, p) in own.items(): e = ad.edit_bones.new(b); e.head = h; e.tail = V(h) + V((0, -.1, 0)); e.parent = ad.edit_bones[p] if p else None
for m, S in SPOT.items():
    for b in BM: s = arm0.data.bones[b]; e = ad.edit_bones.new(f"{m}_{b}"); e.head, e.tail = S @ s.head_local, S @ s.tail_local; e.align_roll((S @ REST0[b]).to_3x3().col[2])
    for b in BM:
        if PAR0[b]: ad.edit_bones[f"{m}_{b}"].parent = ad.edit_bones[f"{m}_{PAR0[b]}"]
bpy.ops.object.mode_set(mode="OBJECT"); REST = {b.name: b.matrix_local.copy() for b in ad.bones}; g.parent = arm; md = g.modifiers.new("Armature", "ARMATURE"); md.object = arm; sc.render.fps = 30
AX = Matrix.Translation(ax); spokes = math.tau / G["spokes"]
def play(act, f):
    arm0.animation_data.action = act; arm0.animation_data.action_slot = act.slots[0]; sc.frame_set(f); return {b: arm0.pose.bones[b].matrix.copy() for b in BM}
for t in arm0.animation_data.nla_tracks: t.mute = True
for name, (c1, c2, kind, *more) in T["clips"].items():
    acts = [bpy.data.actions[c] for c in (c1, c2)]; n = int(round(acts[0].frame_range[1])); last = {}; act = bpy.data.actions.new(name); arm.animation_data_create(); arm.animation_data.action = act; S = RUN if kind == "move" else SPOT; shots = more[0] if more else []; way = T.get("way", 0) * n; turns = round(way / rad / spokes) * spokes if kind == "move" else 0
    for f in range(n + 1):
        pose = {}
        for m, x in zip(S, acts):
            for b, mt in play(x, min(f, int(x.frame_range[1]))).items(): pose[f"{m}_{b}"] = S[m] @ mt @ REST0[b].inverted() @ SPOT[m].inverted() @ REST[f"{m}_{b}"]
        k = sum(math.exp(-(f - s) / 1.4) for s in shots if f >= s); up = T["lift"] if kind == "move" else 0; bob = .004 * math.sin(math.tau * 2 * f / n) if kind == "move" else 0
        C = Matrix.Translation((0, T.get("recoil", .01) * k, 0)) @ AX @ Matrix.Rotation(math.radians(up - .5 * k + bob * 120), 4, "X") @ AX.inverted(); pose["carriage"] = C @ REST["carriage"]
        for w in ("wheell", "wheelr"): pose[w] = C @ AX @ Matrix.Rotation(turns * f / n if n else 0, 4, "X") @ AX.inverted() @ REST[w]
        if kind == "move": h = pose["m2_handr"] @ REST["m2_handr"].inverted() @ SPOT["m2"] @ (V(J["handr"][0]) + FIST); pose["ammo"] = Matrix.Translation(h) @ Matrix.Rotation(math.radians(90 - T["box"]["at"][2]), 4, "Z") @ Matrix.Translation(-HANDLE) @ REST["ammo"]
        else: pose["ammo"] = REST["ammo"]
        for b in ad.bones:
            b = b.name; pb = arm.pose.bones[b]; p = pb.parent.name if pb.parent else None; x = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; r = x.to_quaternion()
            if b in last and r.dot(last[b]) < 0: r.negate()
            last[b] = r.copy(); pb.location = x.to_translation(); pb.rotation_quaternion = r; pb.keyframe_insert("location", frame=f); pb.keyframe_insert("rotation_quaternion", frame=f)
    act.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = name; t.strips.new(name, 0, act); t.mute = True; arm.animation_data.action = None; print("PART", name, n + 1, "frames", "wheels %.0f degrees" % math.degrees(turns) if turns else "")
bpy.data.objects.remove(arm0); [bpy.data.actions.remove(x) for x in list(bpy.data.actions) if x.name not in T["clips"]]
for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
print("PART triangles", len(g.data.polygons), "bones", len(ad.bones)); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=W + "/build/rigged.blend")
if "--glb" in a:
    for t in arm.animation_data.nla_tracks: t.mute = False
    sc.frame_set(0)
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
    only(g, arm); bpy.ops.export_scene.gltf(filepath=os.path.join(W, NAME + ".glb"), use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True); print("PART", NAME + ".glb")
