"""tankrig.py -- <cut.glb> <job.json> <out dir> : a Tripo tank cut into parts -> own small skeleton, clips, game GLB, test sheet and film. Seconds, no game.
job: scale, rules [[bone, xmin,xmax, ymin,ymax, zmin,zmax], ...] on part centres (forward +x, unit length, from the middle; first hit wins), pivots {bone: [x,y,z] same space},
parents {bone: parent}, fire (clip name), recoil [bone, metres], old (GLB to stand beside it)"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Matrix, Vector
src, job, out = sys.argv[sys.argv.index("--") + 1:][:3]; J = json.load(open(job)); os.makedirs(out, exist_ok=True); K = J["scale"]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30
bpy.ops.import_scene.gltf(filepath=src); ms = [o for o in sc.objects if o.type == "MESH"]
def box(o): b = [o.matrix_world @ Vector(c) for c in o.bound_box]; return Vector(map(min, *b)), Vector(map(max, *b))
B = [box(o) for o in ms]; lo = Vector(map(min, *[b[0] for b in B])); hi = Vector(map(max, *[b[1] for b in B])); mid = (lo + hi) / 2
W = Matrix.Rotation(-math.pi / 2, 4, "Z") @ Matrix.Diagonal((K, K, K, 1)) @ Matrix.Translation(Vector((-mid.x, -mid.y, -lo.z)))
P = lambda p: W @ (Vector(p) + mid)
n = {}
for o, (l, h) in zip(ms, B):
    c = (l + h) / 2 - mid; g = next((r[0] for r in J["rules"] if r[1] <= c.x <= r[2] and r[3] <= c.y <= r[4] and r[5] <= c.z <= r[6]), "body")
    M = W @ o.matrix_world; o.data = o.data.copy(); o.data.transform(M); o.parent = None; o.matrix_world = Matrix(); o.vertex_groups.clear(); o.vertex_groups.new(name=g).add(range(len(o.data.vertices)), 1, "REPLACE"); n[g] = n.get(g, 0) + 1
    o["shift"] = next((r[6:9] for r in J.get("shift", []) if r[0] <= c.x <= r[1] and r[2] <= c.y <= r[3] and r[4] <= c.z <= r[5]), [0., 0., 0.])
if J.get("whole"):     # the cut file has a picture per part: take its bones, but the uncut model's mesh and its one picture
    from mathutils.kdtree import KDTree
    F = [(o.matrix_world @ p.center, o.vertex_groups[0].name, tuple(o["shift"])) for o in ms for p in o.data.polygons]; kd = KDTree(len(F))
    for i, (c, g, _) in enumerate(F): kd.insert(c, i)
    kd.balance()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.import_scene.gltf(filepath=J["whole"]); ms = [o for o in sc.objects if o.type == "MESH"]
    assert len(ms) == 1; o = ms[0]; b = box(o); m2 = (b[0] + b[1]) / 2; M = Matrix.Rotation(-math.pi / 2, 4, "Z") @ Matrix.Diagonal((K, K, K, 1)) @ Matrix.Translation(Vector((-m2.x, -m2.y, -b[0].z))) @ o.matrix_world
    o.data.transform(M); o.parent = None; o.matrix_world = Matrix(); o.vertex_groups.clear(); far = 0; own = {}; split = set(); mv = {}
    for p in o.data.polygons:
        c, i, d = kd.find(p.center); far = max(far, d)
        for v in p.vertices:
            if own.setdefault(v, F[i][1]) != F[i][1]: split.add(v)
            mv.setdefault(v, F[i][2])
    for g in set(own.values()): o.vertex_groups.new(name=g).add([v for v, x in own.items() if x == g], 1, "REPLACE")
    for v, q in mv.items():
        if any(q): o.data.vertices[v].co += W.to_3x3() @ Vector(q)
    for g, k_, x0 in J.get("stretch", []):
        y0 = P((x0, 0, 0)).y
        for v, x in own.items():
            if x == g: o.data.vertices[v].co.y = y0 + (o.data.vertices[v].co.y - y0) * k_
    print("RIG uncut mesh: farthest face", round(far, 3), "m, corners shared by two bones", len(split))
for o in bpy.data.objects: o.select_set(o in ms)
bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.join(); L = bpy.context.object; L.name = "tank"
for o in list(bpy.data.objects):
    if o is not L: bpy.data.objects.remove(o)
mats = {s.material for s in L.material_slots}; tris = sum(len(p.vertices) - 2 for p in L.data.polygons); print("RIG", tris, "triangles, parts per bone", n, "materials", len(mats))
for m in mats:       # the game loses what is under 40 of 255, and its own units are fairly matte
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    for key, fn in (("Base Color", 0), ("Roughness", 1)):
        t = b.inputs[key].links[0].from_node if b.inputs[key].links else None
        while t and t.type != "TEX_IMAGE": t = next((l.from_node for i in t.inputs for l in i.links), None)
        if not t or t.image.get("done"): continue
        im = t.image; c = np.array(im.pixels[:], np.float32).reshape(-1, 4)
        if fn == 0:
            lum = np.maximum(c[:, :3].mean(1), 1e-3); before = np.percentile(lum, [5, 50, 95]) * 255; c[:, :3] = np.clip(c[:, :3] * (np.maximum(lum ** J.get("gamma", .8), .07) / lum)[:, None], 0, 1); print("RIG brightness", before.round(), "->", (np.percentile(c[:, :3].mean(1), [5, 50, 95]) * 255).round())
        else: c[:, 1] = np.clip(.5 + .5 * c[:, 1], 0, .97)
        im.pixels.foreach_set(c.ravel()); im.update(); im.pack(); im["done"] = 1
par = {"body": None, **J["parents"]}; H = {"body": Vector((0, 0, .8)), **{k: P(v) for k, v in J["pivots"].items()}}
A = bpy.data.objects.new("rig", bpy.data.armatures.new("rig")); sc.collection.objects.link(A); bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode="EDIT")
for k in par:
    e = A.data.edit_bones.new(k); e.head = H[k]; e.tail = H[k] + Vector((0, .3, 0)); e.roll = 0
    if par[k]: e.parent = A.data.edit_bones[par[k]]
bpy.ops.object.mode_set(mode="OBJECT"); L.parent = A; L.modifiers.new("rig", "ARMATURE").object = A
R = lambda d, ax: Matrix.Rotation(math.radians(d), 4, ax)
def pose(p):
    """{bone: (x,y,z shift, pitch down, roll, yaw)}"""
    for b in A.pose.bones:
        v = p.get(b.name, (0,) * 6); q = (R(v[5], "Z") @ R(v[3], "X") @ R(v[4], "Y")).to_quaternion(); b.rotation_mode = "QUATERNION"; r = b.bone.matrix_local.to_3x3()
        b.location = r.inverted() @ Vector(v[:3]); b.rotation_quaternion = r.to_quaternion().inverted() @ q @ r.to_quaternion()
def write(name, F):
    a = bpy.data.actions.new(name); a.use_fake_user = True; A.animation_data_create(); A.animation_data.action = a
    for i, p in enumerate(F):
        pose(p)
        for b in A.pose.bones: b.keyframe_insert("location", frame=i); b.keyframe_insert("rotation_quaternion", frame=i)
S = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x); w = lambda t, T: math.sin(2 * math.pi * t / T)
T_, V_ = J["turret"], J["gun"]; rb, rd = J["recoil"]
def fire(t): k = math.exp(-max(t - .07, 0) / .09) * (t >= .07); return {rb: (0, rd * k, 0, 0, 0, 0), "body": (0, .04 * k, 0, -.9 * k, 0, 0)}
def die(t, s): d = S(t / .5); l = S((t - .35) / .8); return {"body": (0, 0, -.16 * d, 2.5 * l, s * 5 * l, 0), T_: (s * .12 * l, 0, -.03 * l, 3 * l, s * 7 * l, s * 28 * l), V_: (0, 0, 0, 9 * l, 0, 0)}
C = {"idle_1": [{"body": (0, 0, .008 * w(t, .5), 0, 0, 0), T_: (0, 0, 0, 0, 0, 5 * w(t, 6))} for t in np.arange(0, 181, 3) / 30], J["fire"]: [fire(t) for t in np.arange(16) / 30],
     "die_1": [die(t, 1) for t in np.arange(46) / 30], "death_2": [die(t, -1) for t in np.arange(46) / 30]}
for k, f in C.items(): write(k, f)
A.animation_data.action = None; pose({}); glb = out + "/" + J["name"] + ".glb"
for o in bpy.data.objects: o.select_set(o in (L, A))
bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_tangents=False, export_def_bones=False, export_optimize_animation_size=False)
l, h = box(L); print("RIG box", [round(x, 2) for x in l], [round(x, 2) for x in h], "pivots", {k: [round(x, 2) for x in v] for k, v in H.items()}, "glb", os.path.getsize(glb) >> 10, "KB", sorted(C))
# ---- pictures
A.animation_data_clear()
for o in list(bpy.data.objects): o.select_set(False)
be = set(bpy.data.objects); old = []
if J.get("old"):
    bpy.ops.import_scene.gltf(filepath=J["old"]); old = [o for o in bpy.data.objects if o not in be]
    for o in old:
        if o.type == "MESH" and o.name.startswith("Icosphere"): o.hide_render = True
        if o.parent is None: o.location.x -= 5.6
E = [i.identifier for i in sc.render.bl_rna.properties["engine"].enum_items]; sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in E else "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "Standard"
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes["Background"].inputs[0].default_value = (.55, .6, .68, 1)
s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.data.energy = 4.5; s.rotation_euler = (.8, .1, .6); sc.collection.objects.link(s)
bpy.ops.mesh.primitive_plane_add(size=120); f = bpy.context.object; m = bpy.data.materials.new("floor"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.3, .27, .23, 1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1; f.data.materials.append(m)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50
def look(az, el, d, at=(0, 0, 1.2)):
    a, e = math.radians(az), math.radians(el); v = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); cam.location = Vector(at) + v * d; cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
def shot(nm, x=720, y=480): sc.render.resolution_x, sc.render.resolution_y = x, y; sc.render.filepath = f"{out}/{nm}.png"; bpy.ops.render.render(write_still=True)
side = {b: (0, 0, 0, 0, 0, a) for b, a in J.get("side", {}).items()}
pose({}); look(25, 45, 21, (-2.8, 0, 1)); shot("s1_both")
for o in old: bpy.data.objects.remove(o)
look(35, 20, 13); shot("s2_rest"); pose({T_: (0, 0, 0, 0, 0, 70), V_: (0, 0, 0, -8, 0, 0), **side}); shot("s3_turn70"); pose({T_: (0, 0, 0, 0, 0, 180)}); look(35, 45, 13); shot("s4_turn180")
pose(fire(.07)); look(80, 12, 13); shot("s5_fire"); pose(die(1.5, 1)); look(35, 25, 13); shot("s6_wreck")
if "FILM" in os.environ or J.get("film"):
    sc.eevee.taa_render_samples = 8; look(30, 40, 14)
    for i in range(75):
        t = i / 15; y = 110 * S(t / 1.3) - 170 * S((t - 2.1) / 1.6) + 60 * S((t - 4.1) / .8); p = {T_: (0, 0, 0, 0, 0, y)}
        for t0 in (1.5, 1.75, 3.75, 3.95):
            if 0 <= t - t0 < .25: p.update(fire(t - t0 + .07))
        pose(p); shot(f"f{i:03d}", 640, 426)
print("RIG done")
