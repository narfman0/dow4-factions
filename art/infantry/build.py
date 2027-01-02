"""A generated figure -> body.blend: one low mesh on our own skeleton, maps baked from the generated sculpt.

    blender -b --factory-startup -P build.py -- <figure.json> <work dir> [fast]

Needs <work dir>/tripo/: the uncut export (pictures), the same model cut into parts (tripo_segment_model "detailed": which part hangs on which bone stands in the
figure file) and the weapon. Every bone gets a closed piece of its own, so armour plates stay stiff; where a body has to bend (waist, elbow, wrist) two bones share the strip.
"high" in the figure file: how high the generated model is when horns or poles stand out above the figure (the helmet then is where the other figures' is). "attach": more models on
him (a rack on the backpack, another helmet, a loin cloth), laid in the places of the generated model; "drop": numbers of parts that make room for them, "split": two limbs that came as one part;
"tone" changes the colour of part of a picture before it is baked. Two figures of one squad are two figure files with the same body.
"skin": "one" in the figure file is for bodies in cloth or bare skin: the uncut model stays one closed mesh, the cut one only says which bone a place belongs to, and the borders
are blended along the surface (skin.py)."""
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import skeleton as SK, figure
a = sys.argv[sys.argv.index("--") + 1:]; FIG = figure.read(a[0]); W = os.path.abspath(a[1]); FAST = "fast" in a; RES = 1024 if FAST else FIG["texture"]; NAME = os.path.splitext(os.path.basename(a[0]))[0]
J = SK.skeleton(getattr(SK, FIG["skeleton"]), **{k: tuple(v) for k, v in FIG.get("joints", {}).items()}); I4 = Matrix.Identity(4); ONE = FIG.get("skin") == "one"
LEGS, UPTO = FIG.get("legs", (1, 0)); TALL = 1 + (LEGS - 1) * UPTO; HIGH = FIG.get("high", 1); SH = np.array(FIG.get("shift", (0, 0, 0)), float)
def warp(q):
    """places in the figure file are those of the generated model. "legs" [factor, up to]: what lies below is drawn out, generated figures have short ones; "shift" puts his weight over the middle"""
    q = np.array(q, float); z = q[..., 2]; q[..., 2] = np.where(z < UPTO, z * LEGS, z + UPTO * (LEGS - 1)); return q / TALL * HIGH + SH
J = {b: (tuple(warp(h)), tuple(warp(t)), p) for b, (h, t, p) in J.items()}
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; MIRROR = Matrix.Diagonal((-1, 1, 1, 1)) if FIG.get("mirror") else I4          # "mirror": left and right changed over, the joints are those of the mirrored figure


def load(path, yaw, body=False):
    had = set(sc.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(W, path)); new = [o for o in sc.objects if o not in had]; ms = [o for o in new if o.type == "MESH"]
    for o in ms: o.data.transform((MIRROR if body else I4) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ o.matrix_world); o.parent = None; o.matrix_world = I4
    if body and FIG.get("mirror"): [o.data.flip_normals() for o in ms]
    for o in new:
        if o not in ms: bpy.data.objects.remove(o)
    return ms
def co(o): q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", q); return q.reshape(-1, 3)
def apply(o, kind, **k):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; m = o.modifiers.new("m", kind)
    for x, v in k.items(): setattr(m, x, v)
    bpy.ops.object.modifier_apply(modifier="m")


def stand(ms):
    """1.0 high, soles on the ground, whatever the export's middle is"""
    z = np.concatenate([co(o)[:, 2] for o in ms]); k = 1 / (z.max() - z.min()); lo = z.min()
    for o in ms:
        q = co(o) * k; q[:, 2] -= lo * k
        for c, s in FIG.get("smaller", []): r = np.abs((q - c[:3]) / c[3:]).max(1); t = np.clip((1.2 - r) / .2, 0, 1)[:, None]; q = q + (np.array(c[:3]) + [0, -c[4], 0] - q) * (1 - s) * t          # [[middle, half sizes], share]: smaller, towards the body
        o.data.vertices.foreach_set("co", warp(q).astype(np.float32).ravel()); o.data.update()
def tone(o, rules):
    """{"box": [lo, hi] (the faces whose middle lies in there, places of the file itself; none = all), "hue": [from, to], "sat": least saturation, "most": highest, "keep", "light", "tint"}: bone that came out as
    yellow as gold, flesh that came out pink"""
    t = o.data.materials[0].node_tree; im = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].links[0].from_node.image; w, h = im.size; q = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(q); q = q.reshape(h, w, 4); me = o.data; me.calc_loop_triangles()
    for r in rules:
        m = np.ones((h, w), bool)
        if "box" in r:
            p = co(o); T = np.array([x.vertices for x in me.loop_triangles]); L = np.array([x.loops for x in me.loop_triangles]); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); mid = p[T].mean(1); sel = ((mid > r["box"][0]) & (mid < r["box"][1])).all(1); U = uv.reshape(-1, 2)[L[sel]] * (w, h); m[:] = False
            a, b = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; n = np.ceil(np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) ** .5 * 1.6 + 2).astype(int)
            for k in np.unique(n):          # the faces' places in the picture, sampled closely
                g = np.array([(a / k, b / k) for a in range(k + 1) for b in range(k + 1 - a)]); x = U[n == k]; x = x[:, None, 0] + (x[:, None, 1] - x[:, None, 0]) * g[None, :, :1] + (x[:, None, 2] - x[:, None, 0]) * g[None, :, 1:]; i = np.clip(x.reshape(-1, 2).astype(int), 0, (w - 1, h - 1)); m[i[:, 1], i[:, 0]] = True
            for _ in range(3): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
        c = q[..., :3]; hi, lo = c.max(-1), c.min(-1); d = np.maximum(hi - lo, 1e-4); R, G, B = c[..., 0], c[..., 1], c[..., 2]; hue = np.where(hi == R, ((G - B) / d) % 6, np.where(hi == G, (B - R) / d + 2, (R - G) / d + 4)) * 60; a, b = r.get("hue", (0, 360)); near = (hue >= a) & (hue <= b) if a <= b else (hue >= a) | (hue <= b); m = m & near & (d / np.maximum(hi, 1e-3) >= r.get("sat", 0)) & (d / np.maximum(hi, 1e-3) <= r.get("most", 1)) & (hi > r.get("dark", 0))
        grey = (c * (.3, .59, .11)).sum(-1, keepdims=True); c[m] = np.clip((grey + (c - grey) * r.get("keep", 1)) * r.get("light", 1) * np.array(r.get("tint", (1, 1, 1))), 0, 1)[m]; print("PART   tone on", round(float(m.mean()) * 100, 1), "% of the picture")
    im.pixels.foreach_set(q.ravel()); im.update()
def split(rules):
    """{part: {"like": other part, "as": number, "near": distance}}: two limbs that came as one part; what lies where the other side's part lies, mirrored, becomes a part of its own"""
    from mathutils.kdtree import KDTree
    for n, r in rules.items():
        q = co(parts[r["like"]]); kd = KDTree(len(q)); [kd.insert((-x, y, z), i) for i, (x, y, z) in enumerate(q)]; kd.balance(); o = parts[int(n)]; near = np.array([kd.find(v.co)[2] < r["near"] for v in o.data.vertices]); new = o.copy(); new.data = o.data.copy(); sc.collection.objects.link(new); parts[r["as"]] = new
        for x, out in ((o, True), (new, False)):
            bm = bmesh.new(); bm.from_mesh(x.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(near[v.index] for v in f.verts) == out], context="FACES"); bm.to_mesh(x.data); bm.free()
        print("PART   part", n, "split:", len(o.data.polygons), "and", len(new.data.polygons), "as", r["as"])
def twist(o, rules):
    """"twist": [[lo, hi, degrees]], places of the file itself: what lies in the box is turned about its upright middle (a skull that looks the wrong way)"""
    for lo, hi, a in rules:
        q = co(o); m = ((q > lo) & (q < hi)).all(1); c = (q[m].min(0) + q[m].max(0)) / 2; R = np.array(Matrix.Rotation(math.radians(a), 3, "Z")); q[m] = (q[m] - c) @ R.T + c; o.data.vertices.foreach_set("co", q.astype(np.float32).ravel()); o.data.update(); print("PART   turned", int(m.sum()), "places of", o.name)
def attach(w, i):
    """a model of its own on one bone: {"glb", "yaw", "scale": one or three, "turn": degrees about X, Y, Z, "at": where its middle goes, "bone", "triangles", "tone", "weights", "twist", "soft": a fallen body does not rest on it}"""
    from mathutils import Euler
    hi = load(w["glb"], w.get("yaw", -90))[0]; hi.name = "high_a%d" % i; twist(hi, w.get("twist", [])); k = w["scale"]; k = k if isinstance(k, list) else [k] * 3
    if w.get("tone"): tone(hi, w["tone"])
    R = Euler([math.radians(x) for x in w.get("turn", (0, 0, 0))]).to_matrix(); q = (co(hi) * k) @ np.array(R).T + w["at"]; hi.data.vertices.foreach_set("co", warp(q).astype(np.float32).ravel()); hi.data.update(); lo = hi.copy(); lo.data = hi.data.copy(); lo.name = "a%d" % i; sc.collection.objects.link(lo); apply(lo, "WELD", merge_threshold=1e-5); apply(lo, "DECIMATE", ratio=min(1, w["triangles"] / len(lo.data.polygons)))
    print("PART", w["glb"], "on", w["bone"], len(lo.data.polygons), "faces, box", co(lo).min(0).round(3), co(lo).max(0).round(3)); return hi, lo
def weigh(w, q):
    """"weights" of an attached model, places as in the figure file. {"cloth": [height of the belt, half width]}: below the belt the left half goes with the left thigh, the right one with the right; {"calf": [height where the shins begin to push it, where they do so fully, share]} for a cloak that reaches the heels;
    {"hang": [[bone, lo, hi], ...]}: what lies in the box swings on a joint of its own"""
    W_ = {w["bone"]: np.ones(len(q))}; s = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1)); g = w.get("weights", {})
    if "cloth" in g: z, half = g["cloth"]; z = warp((0, 0, z))[2]; t = s((z - q[:, 2]) / .07) * .92; l = s(.5 + q[:, 0] / (2 * half * HIGH)); W_ = {w["bone"]: 1 - t, "thighl": t * l, "thighr": t * (1 - l)}
    if "calf" in g: top, full, most = g["calf"]; top, full = warp((0, 0, top))[2], warp((0, 0, full))[2]; c = s((top - q[:, 2]) / (top - full)) * most; W_.update({"calf" + d: W_["thigh" + d] * c for d in "lr"}); W_.update({"thigh" + d: W_["thigh" + d] * (1 - c) for d in "lr"})
    for b, lo, hi in g.get("hang", []): lo, hi = warp(lo), warp(hi); m = ((q >= lo) & (q <= hi)).all(1); t = np.where(m, s((hi[2] - q[:, 2]) / .03), 0.); W_ = {**{k: v * (1 - t) for k, v in W_.items()}, b: W_.get(b, 0) + t}
    return W_


high = load(FIG["body"], FIG["yaw"], True)[0]; high.name = "high"; tone(high, FIG["tone"]) if FIG.get("tone") else None; stand([high]); print("PART sculpt", len(high.data.polygons))
parts = load(FIG["parts"], FIG["yaw"], True); stand(parts); num = lambda o: int("".join(c for c in o.name.split(".")[0].split("_")[-1] if c.isdigit()) or 0); parts = {num(o): o for o in parts}; low = {}; split(FIG.get("split", {})); [bpy.data.objects.remove(parts.pop(n)) for n in FIG.get("drop", [])]
left = set(parts) - {n for g in FIG["bones"].values() for n in g} - {int(n) for n in FIG.get("mix", {})} - {int(n) for n in FIG.get("soft", {})} - set(FIG.get("cloth", {}).get("parts", [])); assert not left, ("parts without a bone", left)
if ONE: import skin; low["skin"] = (skin.body(high, parts, FIG, warp, J), 1)
for bone, ns in ({} if ONE else FIG["bones"]).items():
    bm = bmesh.new(); ns = [n for n in ns if n in parts]
    if not ns: continue
    for n in ns: bm.from_mesh(parts[n].data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); seen, crumbs = set(), []
    for v in bm.verts:
        if v in seen: continue
        st, comp = [v], []; seen.add(v)
        while st:
            x = st.pop(); comp.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        if len(comp) < 60: crumbs += comp
    bmesh.ops.delete(bm, geom=crumbs, context="VERTS"); bad = [f for f in bm.faces if f.calc_area() < 1e-12]; bmesh.ops.delete(bm, geom=bad, context="FACES_ONLY")
    n0 = sum(e.is_boundary for e in bm.edges); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    area = sum(f.calc_area() for f in bm.faces); me = bpy.data.meshes.new(bone); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(bone, me); sc.collection.objects.link(o); low[bone] = (o, area)
    print("PART", bone, len(me.polygons), "faces, open edges", n0)
for o in parts.values(): bpy.data.objects.remove(o)
share = lambda b: low[b][1] ** .8 * FIG.get("share", {}).get(b, 1); tot = sum(map(share, low))
for b, (o, ar) in ({} if ONE else low).items(): apply(o, "DECIMATE", ratio=min(1, FIG["triangles"] * share(b) / tot / len(o.data.polygons)))

# the weapon, laid into the right fist as it lies there at rest; "props": more things in other hands
def put(w, name):
    gun = load(w["glb"], w["yaw"])[0]; gun.name = "high_" + name; q = co(gun); k = w["length"] / (q[:, 0].max() - q[:, 0].min()); mid = [(q[:, 0].max() + q[:, 0].min()) / 2, (q[:, 1].max() + q[:, 1].min()) / 2, q[:, 2].min()]
    m = Vector(w["points"]).normalized(); up = Vector(w["top"]); up = (up - m * up.dot(m)).normalized(); R = Matrix((-m, up.cross(-m), up)).transposed()      # the file's +X is the butt, +Z the top
    fist = Vector(warp(w["fist"])); place = lambda p: fist + R @ ((Vector(p) - Vector(w["grip"])) * k); gun.data.transform(Matrix.Translation(fist) @ R.to_4x4() @ Matrix.Scale(k, 4) @ Matrix.Translation(-Vector(w["grip"]) - Vector(mid)))
    g = gun.copy(); g.data = gun.data.copy(); g.name = name; sc.collection.objects.link(g); apply(g, "WELD", merge_threshold=1e-5); apply(g, "DECIMATE", ratio=w["triangles"] / len(g.data.polygons)); return gun, g, place, m, up
more, holds = [], {}
if "weapon" in FIG: w = FIG["weapon"]; gun, g, place, m, up = put(w, "gun"); low["gun"] = (g, 0); grip, muzzle, front = place(w["grip"]), place(w["muzzle"]), place(w["front"]); J["gun"] = (tuple(grip), tuple(muzzle), w["hand"]); more.append(gun); holds["gun"] = place
else: m, up = Vector((0, -1, 0)), Vector((0, 0, 1)); grip = Vector(J["handr"][0]); muzzle = front = grip + m * .05; J["gun"] = (tuple(grip), tuple(muzzle), "handr")          # claws only: an empty joint, so that solver and tables stay the same
HELD = {}          # "own" in a prop: it gets a joint of its own, so that stiff armour keeps its fist and a falling man can let go of it
for w in FIG.get("props", []): h, g, place, m_, u_ = put(w, "prop_" + w["hand"]); b_ = "held" + w["hand"][-1] if w.get("own") else w["hand"]; low[b_] = (g, 0); more.append(h); holds[w["hand"]] = place; J.update({b_: (tuple(place(w["grip"])), tuple(place(w["muzzle"])), w["hand"])} if w.get("own") else {}); HELD.update({b_: dict(barrel=list(m_), top=list(u_))} if w.get("own") else {}); print("PART muzzle of", w["glb"], "on", w["hand"], [round(x, 4) for x in place(w["muzzle"])])

HOSE = {}
for n_, c in enumerate([FIG["hose"]] if isinstance(FIG.get("hose"), dict) else FIG.get("hose", [])):
    """a hose between two bones, for a pack and its gun: "ends" [[bone, place, direction], ...], places in the figure, or in the gun's file when the bone is "gun" or a prop's hand. Its rings go over from one bone to the other. A list = several of them"""
    E = []; HN = "hose%d" % n_ if n_ else "hose"
    for b, p, d in c["ends"]: f = holds.get(b) if b == "gun" or c.get("in_file") == b else None; p_ = f(p) if f else Vector(warp(p)); E.append((b, p_, ((f(Vector(p) + Vector(d) * .1) - p_) if f else Vector(d)).normalized()))
    (b0, p0, d0), (b1, p1, d1) = E; L_ = (p1 - p0).length * c.get("slack", .6); K_ = [p0, p0 + d0 * L_, p1 + d1 * L_, p1]; at = lambda t: sum((K_[i] * (math.comb(3, i) * (1 - t) ** (3 - i) * t ** i) for i in range(4)), Vector()); n, k = c.get("rings", 18), 7; V_, F_, T_ = [], [], []
    for i in range(n + 1):
        t = i / n; q = at(t); u = (at(min(1, t + .02)) - at(max(0, t - .02))).normalized(); a_ = u.orthogonal().normalized(); b_ = u.cross(a_); r_ = c["radius"] * (1.12 if i % 2 else .94); V_ += [q + (a_ * math.cos(2 * math.pi * j / k) + b_ * math.sin(2 * math.pi * j / k)) * r_ for j in range(k)]; T_ += [t] * k
    F_ = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n) for j in range(k)]; me = bpy.data.meshes.new(HN); me.from_pydata(V_, [], F_); g = bpy.data.objects.new(HN, me); sc.collection.objects.link(g); apply(g, "TRIANGULATE"); uv = me.uv_layers.new(name="uv")
    for l in me.loops: uv.data[l.index].uv = (.5, T_[l.vertex_index])
    h = g.copy(); h.data = g.data.copy(); h.name = "high_" + HN; sc.collection.objects.link(h); mt = bpy.data.materials.new(HN); mt.use_nodes = True; h.data.materials.append(mt); bs = next(x for x in mt.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    for s_, v0, v1 in (("Base Color", (.16, .155, .15), (.07, .068, .066)), ("Roughness", (1, .6, .1), (1, .75, .05))):
        im = bpy.data.images.new(HN + "_" + s_[0], 4, 256); im.colorspace_settings.name = "sRGB" if s_[0] == "B" else "Non-Color"; px = np.ones((256, 4, 4), np.float32); px[..., :3] = np.where((np.arange(256) * (n / 2) / 256 % 1 < .5)[:, None, None], v0, v1); im.pixels.foreach_set(px.ravel()); im.update(); x = mt.node_tree.nodes.new("ShaderNodeTexImage"); x.image = im; mt.node_tree.links.new(x.outputs[0], bs.inputs[s_])
    low[HN] = (g, 0); more.append(h); HOSE[HN] = (b0, b1, np.array(T_))
worn = {}
for i, w in enumerate(FIG.get("attach", [])): h, g = attach(w, i); low["a%d" % i] = (g, 0); worn["a%d" % i] = w; more.append(h)

# skeleton
ad = bpy.data.armatures.new("rig"); arm = bpy.data.objects.new("rig", ad); sc.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT")
for b, (h, t, p) in J.items(): e = ad.edit_bones.new(b); e.head, e.tail = h, t
for b, (h, t, p) in J.items():
    if p: ad.edit_bones[b].parent = ad.edit_bones[p]
bpy.ops.object.mode_set(mode="OBJECT")
B = {}
for bone, other, at, to, half in FIG.get("bends", []): B.setdefault(bone, []).append((other, warp(at), np.array(to) / np.linalg.norm(to), half))
for b, (o, _) in low.items():
    if b == "skin": continue          # has its weights
    if b in HOSE:
        b0, b1, t = HOSE[b]; t = t * t * (3 - 2 * t)
        for n, v in ((b0, 1 - t), (b1, t)) if b0 != b1 else ((b0, 1 + t * 0),):          # both ends on one bone: a bail or a handle
            vg = o.vertex_groups.new(name=n)
            for i, x in enumerate(v): vg.add([i], float(x), "REPLACE")
        continue
    q = co(o); W_ = {b: np.ones(len(q))} if b not in worn else weigh(worn[b], q)
    for other, at, to, half in B.get(b, []):
        t = np.clip(((q - at) @ to + half) / (2 * half), 0, 1); t = t * t * (3 - 2 * t); W_[other] = W_.get(other, 0) + W_[b] * t; W_[b] = W_[b] * (1 - t)
    for n, v in W_.items():
        vg = o.vertex_groups.new(name=n); v = np.round(v * 32).astype(int)
        for l in np.unique(v[v > 0]): vg.add(np.nonzero(v == l)[0].tolist(), l / 32, "REPLACE")
    if b in worn and worn[b].get("soft"): o.vertex_groups.new(name="_cloth").add(list(range(len(q))), 1, "REPLACE")          # no bone: may be pressed into the ground when he falls
bpy.ops.object.select_all(action="DESELECT")
for o, _ in low.values():
    for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
    o.data.materials.clear(); o.select_set(True)
bpy.context.view_layer.objects.active = low["skin" if ONE else "chest"][0]; bpy.ops.object.join(); L = bpy.context.object; L.name = NAME; L.data.uv_layers.new(name="uv")
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0015, area_weight=.3); bpy.ops.object.mode_set(mode="OBJECT"); L.data.shade_smooth()
import layout; layout.better(L.data, FIG["texture"])          # Blender's layout or xatlas, whichever gives him more picture
bpy.ops.object.shade_auto_smooth(angle=.8)
for x in list(L.modifiers): bpy.ops.object.modifier_apply(modifier=x.name)
print("PART triangles", len(L.data.polygons), "places", len(L.data.vertices))

# pictures: each from the sculpt right above the low surface; what lies inside a joint finds nothing and stays dark
sc.render.engine = "CYCLES"; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.render.bake.margin = 6; sc.view_settings.view_transform = "Standard"
mat = bpy.data.materials.new(NAME); mat.use_nodes = True; L.data.materials.append(mat); nt = mat.node_tree; pb = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); src = []
for o in (high, *more):
    t = o.data.materials[0].node_tree; bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); col = bs.inputs["Base Color"].links[0].from_node; mr = bs.inputs["Roughness"].links[0].from_node
    mr = mr if mr.type == "TEX_IMAGE" else next(l.from_node for i in mr.inputs for l in i.links); src.append((t, bs, out, {"base": col, "orm": mr}, t.nodes.new("ShaderNodeEmission"))); geo = t.nodes.new("ShaderNodeNewGeometry"); src[-1][3]["edge"] = geo
def bake(name, kind, data, **k):
    i = bpy.data.images.new(f"{NAME}_{name}", RES, RES); i.colorspace_settings.name = "Non-Color" if data else "sRGB"; n = nt.nodes.new("ShaderNodeTexImage"); n.image = i; nt.nodes.active = n; bpy.ops.object.select_all(action="DESELECT")
    for t, bs, out, pics, em in src:
        if name in pics: t.links.new(pics[name].outputs["Pointiness" if name == "edge" else "Color"], em.inputs["Color"]); t.links.new(em.outputs[0], out.inputs["Surface"])
        else: t.links.new(bs.outputs[0], out.inputs["Surface"])
    if kind != "AO": [o.select_set(True) for o in (high, *more)]
    L.select_set(True); bpy.context.view_layer.objects.active = L; bpy.ops.object.bake(type=kind, use_selected_to_active=kind != "AO", cage_extrusion=.006, max_ray_distance=.014, use_clear=True, **k); return i, n
ci, cn = bake("base", "EMIT", False); mi, mn = bake("orm", "EMIT", True); ni, nn = bake("normal", "NORMAL", True); ei, en = bake("edge", "EMIT", True) if FIG["coat"].get("wear") else (None, None); [setattr(o, "hide_render", True) for o in (high, *more)]; sc.cycles.samples = 16 if FAST else 64; ai, an = bake("ao", "AO", True)
A = lambda i: np.array(i.pixels[:], np.float32).reshape(RES, RES, 4); c, mr, ao = A(ci), A(mi), A(ai)[..., 0]; edge = {"edge": A(ei)[..., 0]} if ei else {}; PM = np.zeros((RES, RES), np.uint8)
if "part" in L.data.attributes:          # the cut part of every point of the picture, for colours that go by part ("zones" in the coat's settings); 0 = weapon, hose
    import bmesh as _b; g = _b.new(); g.from_mesh(L.data); ly, uvl = g.verts.layers.int["part"], g.loops.layers.uv.active; at = [(np.array([l[uvl].uv[:] for l in f.loops]) * RES, max((v[ly] for v in f.verts), key=[v[ly] for v in f.verts].count)) for f in g.faces]; g.free()
    for q, n in at:          # triangles; a point's width of margin all round
        lo, hi = np.maximum(np.floor(q.min(0)).astype(int) - 2, 0), np.minimum(np.ceil(q.max(0)).astype(int) + 3, RES); X, Y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); inside = np.ones(X.shape, bool); s_ = np.sign((q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[1, 1] - q[0, 1]) * (q[2, 0] - q[0, 0])) or 1
        for i in range(3): a_, b_ = q[i], q[(i + 1) % 3]; e_ = b_ - a_; inside &= s_ * (e_[0] * (Y - a_[1]) - e_[1] * (X - a_[0])) / max(np.hypot(*e_), 1e-9) > -1.5
        t_ = PM[lo[1]:hi[1], lo[0]:hi[0]]; t_[inside] = n
np.savez_compressed(os.path.join(W, "build", "raw.npz"), base=c[..., :3], orm=mr[..., :3], ao=ao, part=PM, **edge)
exec(open(os.path.join(H, "coat.py")).read()); orm = np.ones_like(mr); c[..., :3], orm[..., :3], zone = coat(c[..., :3], mr[..., :3], ao, {**FIG["coat"], **edge, "_part": PM})
z = np.ones_like(c); z[..., :3] = zone; zi = bpy.data.images.new(f"{NAME}_zone", RES, RES); zi.colorspace_settings.name = "Non-Color"
for i, p in ((ci, c), (mi, orm), (zi, z)): i.pixels.foreach_set(p.ravel()); i.update()
os.makedirs(os.path.join(W, "build", "textures"), exist_ok=True)
bump = A(ni); bump[bump[..., 2] < .6] = (.5, .5, 1, 1); ni.pixels.foreach_set(bump.astype(np.float32).ravel()); ni.update()          # thin cloth: the bake hit its other side, and it glared white
for i, n in ((ci, "base"), (mi, "orm"), (ni, "normal"), (zi, "zone")): i.filepath_raw = os.path.join(W, "build", "textures", n + ".png"); i.file_format = "PNG"; i.save(); i.pack()
nt.links.new(cn.outputs[0], pb.inputs["Base Color"]); sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(mn.outputs[0], sep.inputs[0]); nt.links.new(sep.outputs[1], pb.inputs["Roughness"]); nt.links.new(sep.outputs[2], pb.inputs["Metallic"]); nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(nn.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], pb.inputs["Normal"])
gs = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree"); gs.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat"); gn = nt.nodes.new("ShaderNodeGroup"); gn.node_tree = gs; nt.links.new(sep.outputs[0], gn.inputs[0]); nt.nodes.remove(an); nt.nodes.remove(en) if en else None
for o in (high, *more): bpy.data.objects.remove(o)
L.parent = arm; md = L.modifiers.new("Armature", "ARMATURE"); md.object = arm; sc["muzzle"] = list(muzzle); sc["barrel"] = list(m); sc["top"] = list(up); sc["front"] = list(front); sc["joints"] = json.dumps(J); sc["held"] = json.dumps(HELD); bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, "build", "body.blend")); gi = {g.index: g.name for g in L.vertex_groups}; gn = sorted(gi.values()); gw = np.zeros((len(L.data.vertices), len(gn)), np.float32)
for v in L.data.vertices:
    for g in v.groups: gw[v.index, gn.index(gi[g.group])] = g.weight
np.savez_compressed(os.path.join(W, "build", "skin.npz"), co=co(L), names=np.array(gn), weights=gw)
json.dump(dict(joints=J, barrel=list(m), top=list(up), front=list(front), muzzle=list(muzzle), held=HELD), open(os.path.join(W, "build", "rig.json"), "w")); bpy.ops.object.select_all(action="DESELECT"); L.select_set(True); arm.select_set(True); bpy.ops.export_scene.gltf(filepath=os.path.join(W, "build", "body.glb"), use_selection=True, export_yup=True, export_animations=False)
p = c[..., :3][A(ci)[..., 3] > .5].mean(1) * 255; print("PART colour 5/50/95 %", np.percentile(p, (5, 50, 95)).round(), "army colours", zone.reshape(-1, 3).mean(0).round(3))
