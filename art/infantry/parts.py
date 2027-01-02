"""Which part of a cut model hangs on which bone: a proposal from the joints, and a picture to check it by.

    blender -b --factory-startup -P parts.py -- <figure.json> <work dir> [--write]

Needs "joints" (read off a picture with a grid), "yaw" and "parts" in the figure file. Every place of a part votes for the bone it lies nearest to, thick bones reaching further. A part with one
clear winner is put under "bones", one that runs over joints under "soft" (skin.py shares its places out between the bones it touches). "fixed" {part: bone or [bones]} in the
figure file is your own word and always wins: packs, plates, pouches, cloth. --write puts "bones" and "soft" into the figure file. <work dir>/build/parts.jpg: front, left, back, right;
a colour per bone (soft parts hatched darker), the parts' numbers, the joints as white lines."""
import bpy, json, math, os, sys, colorsys
import numpy as np
from mathutils import Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import skeleton as SK
a = sys.argv[sys.argv.index("--") + 1:]; FIG = json.load(open(a[0])); W = os.path.abspath(a[1]); J = SK.skeleton(getattr(SK, FIG["skeleton"]), **{k: tuple(v) for k, v in FIG.get("joints", {}).items()}); J = {k: v for k, v in J.items() if k not in FIG.get("without", [])}
WIDE = dict(pelvis=.11, spine=.11, chest=.115, neck=.05, head=.095, uarm=.05, farm=.045, hand=.05, pad=.045, thigh=.075, calf=.065, foot=.07, hip=.0, **FIG.get("wide", {})); wide = lambda b: WIDE.get(b, WIDE.get(b.rstrip("lr3"), .04))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=os.path.join(W, FIG["parts"])); ms = [o for o in sc.objects if o.type == "MESH"]; flip = Matrix.Diagonal((-1, 1, 1, 1)) if FIG.get("mirror") else Matrix.Identity(4)
for o in ms: o.data.transform(flip @ Matrix.Rotation(math.radians(FIG["yaw"]), 4, "Z") @ o.matrix_world); o.parent = None; o.matrix_world = Matrix.Identity(4)
num = lambda o: int("".join(c for c in o.name.split(".")[0].split("_")[-1] if c.isdigit()) or 0)
def co(o): q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", q); return q.reshape(-1, 3)
z = np.concatenate([co(o)[:, 2] for o in ms]); k = 1 / (z.max() - z.min()); lo = z.min(); names = [b for b in J if wide(b) > 0]; A = np.array([J[b][0] for b in names], float); B = np.array([J[b][1] for b in names], float); wd = np.array([wide(b) for b in names]); D = B - A
fixed = FIG.get("fixed", {}); bones, soft, rows = {}, {}, []
for o in sorted(ms, key=num):
    o.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation((0, 0, -lo))); q = co(o); n = str(num(o)); s = q[::max(1, len(q) // 1500)]; t = np.clip(((s[:, None] - A) * D).sum(-1) / (D * D).sum(-1), 0, 1); d = np.linalg.norm(s[:, None] - A - D * t[..., None], axis=-1) / wd
    v = np.bincount(d.argmin(1), minlength=len(names)) / len(s); top = np.argsort(-v); votes = {names[i]: round(float(v[i]), 2) for i in top if v[i] >= .07}; how = ""
    if n in fixed: f = fixed[n]; f = [f] if isinstance(f, str) else f; how = "fixed"
    else: f = [names[top[0]]] if v[top[0]] >= .86 else list(votes)
    if len(f) == 1: bones.setdefault(f[0], []).append(int(n))
    else: soft[n] = f
    i = names.index(f[0]) if f[0] in names else 0; o.color = (*colorsys.hsv_to_rgb((i * .381966) % 1, .8 if len(f) == 1 else .45, .95 if len(f) == 1 else .75), 1); o["n"] = int(n); rows.append(f"PART {n:>3} {len(o.data.polygons):6d} {'+'.join(f):28s} {how:5s} {votes if len(votes) > 1 or how else ''} at {q.mean(0).round(2).tolist()}")
print("\n".join(rows))
for b in names:          # the joints as sticks in front of everything
    pass
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.color_type = "OBJECT"; sh.light = "STUDIO"; sh.show_cavity = True; sc.view_settings.view_transform = "Standard"; R = 1100; sc.render.resolution_x = sc.render.resolution_y = R; N = 150; L = {}
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 1.06; cam = bpy.data.objects.new("c", c); sc.collection.objects.link(cam); sc.camera = cam; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
for v, d in (("F", (0, -1, 0)), ("L", (1, 0, 0)), ("B", (0, 1, 0)), ("R", (-1, 0, 0))):
    d = Vector(d); right = (-d).cross(Vector((0, 0, 1))); cam.location = Vector((0, 0, .5)) + d * 5; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = os.path.join(W, "build", f"parts_{v}.png"); bpy.ops.render.render(write_still=True); hit = {}
    for x in range(N):
        for y in range(N):
            ok, _, _, _, ob, _ = sc.ray_cast(dg, Vector((0, 0, .5)) + d * 5 + right * ((x + .5) / N - .5) * 1.06 + Vector((0, 0, 1)) * ((y + .5) / N - .5) * 1.06, -d)
            if ok: hit.setdefault(ob["n"], []).append((x, y))
    L[v] = dict(labels={}, lines=[])
    for n, p in hit.items(): p = np.array(p, float); j = p[((p - p.mean(0)) ** 2).sum(1).argmin()]; L[v]["labels"][n] = (j[0] / N, 1 - j[1] / N, len(p))
    for b in names: L[v]["lines"].append([(float(Vector(q) @ right) / 1.06 + .5, .5 - (q[2] - .5) / 1.06) for q in J[b][:2]])
json.dump(L, open(os.path.join(W, "build", "parts.json"), "w"))
if "--write" in a: FIG["bones"], FIG["soft"] = bones, soft; json.dump(FIG, open(a[0], "w"), indent=1); print("PART written")
