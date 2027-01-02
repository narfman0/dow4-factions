"""assemble.py -- <vehicle.json> <work dir> [fast]: a vehicle out of several generated sculpts -> build/v_<name>.blend: one thin mesh on a skeleton of our own, one set of pictures.

Every sculpt (prep.py) is thinned and baked for itself and can then stand in the model many times (wheels) without more texture. A sculpt with moving parts is also there cut into parts (parts.py);
the file says which parts hang on which bone, each bone gets a closed piece. Places "in" a sculpt are read off the pictures of prep.py and parts.py (largest side = 1, before "turn").
  sculpts.<s>: file, turn (degrees, so that the front looks to -Y), size [x, y, z] metres per unit after the turn, origin [x, y, z] before it, triangles, detail (share of the picture, 1 = by area),
      bones {piece: [parts]} ("rest": piece for all others, each goes to the nearest listed part's piece when "near"), drop [parts], drop_disc [[x, z, radius, half width]] (wheels of a whole bike),
      remap [[axis, [from ...], [to ...]]] (before the turn: shorter barrels), teeth [r0, gain, from x, to x] (drum: what stands out further than r0 from the long axis)
  place: [{name, s, at [metres], rot [degrees], k, bones {piece: bone} or bone}]
      cut [[part, new number, [x, y, z], [direction]]]: a part sawn in two, what lies in that direction gets the new number
  press: [[placement, piece, axis, sign, from, keep, {axis: [least, most]}]]: after the bake, what lies beyond "from" (metres, along sign) keeps only that share of its distance: flat belly, flat rear
  move: {placement: {piece: [x, y, z]}} metres, after the bake;  neck: [placement, piece, top, depth, [x, y], share]: what lies under "top" goes down by depth and in to that share, a collar for a raised turret
  edges: true: a picture of ridges (light) and grooves (dark) too, for paint.py
  bones: {name: [parent, [x, y, z]]} or [parent, placement name, [x, y, z in the sculpt]];  bends: [[placement, piece, other bone, [x, y, z in the sculpt], [direction after the turn], half width in metres]]"""
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Euler, Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index("--") + 1:]; JOB = json.load(open(a[0])); W = os.path.abspath(a[1]); FAST = "fast" in a; RES = 1024 if FAST else JOB.get("texture", 2048); NAME = os.path.splitext(os.path.basename(a[0]))[0]
B = os.path.join(W, "build"); I4 = Matrix.Identity(4); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def co(o): q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", q); return q.reshape(-1, 3).astype(float)
def put(o, q): o.data.vertices.foreach_set("co", np.asarray(q, np.float32).ravel()); o.data.update()
def append(blend, names=None):
    with bpy.data.libraries.load(blend) as (src, dst): dst.objects = [n for n in src.objects if names is None or n in names]
    for o in dst.objects: sc.collection.objects.link(o)
    return list(dst.objects)
def apply(o, kind, **k):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; m = o.modifiers.new("m", kind)
    for x, v in k.items(): setattr(m, x, v)
    bpy.ops.object.modifier_apply(modifier="m")
class Sculpt:
    def __init__(s, n, d):
        s.n, s.d = n, d; t = math.radians(d.get("turn", 0)); s.R = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]]); s.S = np.array(d["size"], float) if isinstance(d["size"], list) else np.full(3, float(d["size"])); s.O = np.array(d.get("origin", (0, 0, 0)), float)
    def raw(s, q):
        q = np.array(q, float).reshape(-1, 3)
        for ax, fr, to in s.d.get("remap", []): i = "xyz".index(ax); q[:, i] = np.interp(q[:, i], fr, to)
        if s.d.get("teeth"):
            r0, gain, x0, x1, zc = s.d["teeth"]; r = np.hypot(q[:, 1], q[:, 2] - zc); m = (q[:, 0] > x0) & (q[:, 0] < x1) & (r > r0); f = (r0 + (r[m] - r0) * gain) / r[m]; q[m, 1] *= f; q[m, 2] = zc + (q[m, 2] - zc) * f
        return q
    def __call__(s, q): return ((s.raw(q) - s.raw(s.O)) @ s.R.T) * s.S
def closed(objs, name):
    """one closed piece of several parts; crumbs go"""
    bm = bmesh.new()
    for o in objs: bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); seen, crumbs = set(), []
    for v in bm.verts:
        if v in seen: continue
        st, comp = [v], []; seen.add(v)
        while st:
            x = st.pop(); comp.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        if len(comp) < 40: crumbs += comp
    bmesh.ops.delete(bm, geom=crumbs, context="VERTS"); keys = set(); bad = []
    for f in bm.faces:
        k = tuple(sorted(v.index for v in f.verts))
        if f.calc_area() < 1e-12 or k in keys: bad.append(f)
        keys.add(k)
    bmesh.ops.delete(bm, geom=bad, context="FACES_ONLY"); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.validate(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
area = lambda o: sum(p.area for p in o.data.polygons)
USED = {p["s"] for p in JOB["place"]}; S = {n: Sculpt(n, d) for n, d in JOB["sculpts"].items() if n in USED}; high, low = {}, {}
for n, s in S.items():
    d = s.d; h = append(os.path.join(B, d["file"] + ".blend"), ["sculpt"])[0]; h.name = "high_" + n; pieces = {}
    if d.get("bones"):
        P = {int(o.name[1:].split(".")[0]): o for o in append(os.path.join(B, d["file"] + "_seg.blend"))}; where = {p: b for b, ps in d["bones"].items() for p in ps}; drop = set(d.get("drop", []))
        for x, z, r, w in d.get("drop_disc", []):
            for p, o in P.items():
                q = co(o)
                if np.hypot(q[:, 0] - x, q[:, 2] - z).max() < r and abs(q[:, 1]).max() < w: drop.add(p)
        for p, new, at, to in d.get("cut", []):
            at, to = Vector(at), Vector(to).normalized()
            for n_, sign in ((new, 1), (p, -1)):
                bm = bmesh.new(); bm.from_mesh(P[p].data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=at, plane_no=to * sign, clear_inner=True)
                if sign == 1: o = P[p].copy(); o.data = P[p].data.copy(); sc.collection.objects.link(o); P[new] = o
                bm.to_mesh(P[n_].data); bm.free()
        mids = {p: co(o)[:: max(1, len(o.data.vertices) // 300)] for p, o in P.items()}
        for p in P:
            if p in drop or p in where: continue
            if d.get("rest"): where[p] = d["rest"]
            elif d.get("near"): g = min((x for x in mids if x in where and x in {y for ps in d["bones"].values() for y in ps}), key=lambda x: np.sqrt(((mids[p][:, None] - mids[x][None]) ** 2).sum(-1)).min()); where[p] = where[g]
        for b in sorted(set(where.values())): pieces[b] = closed([P[p] for p in P if where.get(p) == b and p not in drop], n + ":" + b)
        print("PART", n, "dropped", sorted(drop), "by nearness", {p: b for p, b in where.items() if p not in {y for ps in d["bones"].values() for y in ps}} if d.get("near") else "")
        for o in P.values(): bpy.data.objects.remove(o)
    else: o = h.copy(); o.data = h.data.copy(); o.name = n + ":*"; sc.collection.objects.link(o); pieces["*"] = o
    for o in (h, *pieces.values()): put(o, s(co(o)))
    share = {b: area(o) ** .8 * d.get("share", {}).get(b, 1) for b, o in pieces.items()}; tot = sum(share.values())
    for b, o in pieces.items():
        want = d["triangles"] * share[b] / tot
        if len(o.data.polygons) > want: apply(o, "DECIMATE", ratio=want / len(o.data.polygons))
        o["detail"] = float(d.get("detail", 1)) if not isinstance(d.get("detail"), dict) else float(d["detail"].get(b, 1))
    high[n], low[n] = h, pieces
# unwrap every piece for itself, one scale for all, then one sheet
allp = [(n, b, o) for n, ps in low.items() for b, o in ps.items()]
for n, b, o in allp:
    for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
    o.data.materials.clear(); o.data.uv_layers.new(name="uv"); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(angle_limit=JOB.get("uv_angle", 1.15), island_margin=.002); bpy.ops.object.mode_set(mode="OBJECT"); o.data.shade_smooth()
    me = o.data; uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].uv.foreach_get("vector", uv); t = uv.reshape(-1, 3, 2); e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; au = abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() / 2; me.uv_layers[0].uv.foreach_set("vector", uv * math.sqrt(area(o) / au) * o["detail"] * .05)
far = {}; k = 0
for n in low: far[n] = Vector((60 * k, 0, 0)); k += 1
for n, b, o in allp: o["n"], o["b"] = n, b; me = o.data; at = me.attributes.new("pid", "INT", "FACE"); at.data.foreach_set("value", np.full(len(me.polygons), allp.index((n, b, o)), np.int32)); me.transform(Matrix.Translation(far[n]))
for n, h in high.items(): h.data.transform(Matrix.Translation(far[n]))
bpy.ops.object.select_all(action="DESELECT")
for _, _, o in allp: o.select_set(True)
DETAIL = np.array([o["detail"] for _, _, o in allp])
bpy.context.view_layer.objects.active = allp[0][2]; bpy.ops.object.join(); L = bpy.context.object; L.name = "low"
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); sc.tool_settings.use_uv_select_sync = True; bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="ADD", margin=.0016); bpy.ops.object.mode_set(mode="OBJECT"); bpy.ops.object.shade_auto_smooth(angle=.75)
for x in list(L.modifiers): bpy.ops.object.modifier_apply(modifier=x.name)
print("PART pieces", {f"{n}:{b}": int((np.array([d.value for d in L.data.attributes["pid"].data]) == i).sum()) for i, (n, b) in enumerate([(n, b) for n, ps in low.items() for b in ps])})
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "infantry")); import layout; layout.better(L.data, JOB.get("texture", 2048), DETAIL[[d.value for d in L.data.attributes["pid"].data]])
# pictures
sc.render.engine = "CYCLES"; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.render.bake.margin = 6; sc.view_settings.view_transform = "Standard"; mat = bpy.data.materials.new(NAME); mat.use_nodes = True; L.data.materials.append(mat); nt = mat.node_tree; pb = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); src = []; done = set()
for o in high.values():
    m = o.data.materials[0]
    if m.name in done: continue
    done.add(m.name); t = m.node_tree; bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); col = bs.inputs["Base Color"].links[0].from_node; mr = bs.inputs["Roughness"].links[0].from_node; mr = mr if mr.type == "TEX_IMAGE" else next(l.from_node for i in mr.inputs for l in i.links); src.append((t, bs, out, {"base": col, "orm": mr}, t.nodes.new("ShaderNodeEmission")))
def bake(name, kind, data):
    i = bpy.data.images.new(f"{NAME}_{name}", RES, RES); i.colorspace_settings.name = "Non-Color" if data else "sRGB"; n = nt.nodes.new("ShaderNodeTexImage"); n.image = i; nt.nodes.active = n; bpy.ops.object.select_all(action="DESELECT")
    for t, bs, out, pics, em in src:
        if name in pics: t.links.new(pics[name].outputs["Pointiness" if name == "edge" else "Color"], em.inputs["Color"]); t.links.new(em.outputs[0], out.inputs["Surface"])
        else: t.links.new(bs.outputs[0], out.inputs["Surface"])
    if kind != "AO": [o.select_set(True) for o in high.values()]
    r = JOB.get("ray", .05); L.select_set(True); bpy.context.view_layer.objects.active = L; bpy.ops.object.bake(type=kind, use_selected_to_active=kind != "AO", cage_extrusion=r, max_ray_distance=r * 2.4, use_clear=True); return i, n
if JOB.get("edges"):          # curvature of the fine sculpt: lines at the edges, dark in the grooves
    for t, bs, out, pics, em in src: g = t.nodes.new("ShaderNodeNewGeometry"); pics["edge"] = g
ci, cn = bake("base", "EMIT", False); mi, mn = bake("orm", "EMIT", True); ei, en = bake("edge", "EMIT", True) if JOB.get("edges") else (None, None); ni, nn = bake("normal", "NORMAL", True); [setattr(o, "hide_render", True) for o in high.values()]; sc.cycles.samples = 16 if FAST else 64
w = bpy.data.worlds.new("w"); sc.world = w; w.light_settings.distance = JOB.get("ao", 1.5); ai, an = bake("ao", "AO", True)
pi = pn_ = None
if ei:          # which piece a dot belongs to, for paint.py
    pi = bpy.data.images.new(NAME + "_part", RES, RES, float_buffer=True); pi.colorspace_settings.name = "Non-Color"; pn_ = nt.nodes.new("ShaderNodeTexImage"); pn_.image = pi; nt.nodes.active = pn_; at, em = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeEmission"); at.attribute_name = "pid"; nt.links.new(at.outputs["Fac"], em.inputs["Color"]); out_ = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); nt.links.new(em.outputs[0], out_.inputs["Surface"])
    bpy.ops.object.select_all(action="DESELECT"); L.select_set(True); bpy.context.view_layer.objects.active = L; sc.cycles.samples = 1; bpy.ops.object.bake(type="EMIT", use_selected_to_active=False, use_clear=True); nt.links.new(pb.outputs[0], out_.inputs["Surface"]); nt.nodes.remove(em); nt.nodes.remove(at)
A = lambda i: np.array(i.pixels[:], np.float32).reshape(RES, RES, 4); c, mr, ao = A(ci), A(mi), A(ai)[..., 0]; np.savez_compressed(os.path.join(B, NAME + "_raw.npz"), base=c[..., :3], orm=mr[..., :3], ao=ao, **({"edge": A(ei)[..., 0], "part": A(pi)[..., 0].round().astype(np.int16), "parts": np.array([f"{n}:{b}" for n, ps in low.items() for b in ps])} if ei else {}))
if ei:
    for i, n in ((ei, en), (pi, pn_)): nt.nodes.remove(n); bpy.data.images.remove(i)
for o in high.values(): bpy.data.objects.remove(o)
nt.nodes.remove(an); bpy.data.images.remove(ai); zi = bpy.data.images.new(f"{NAME}_zone", RES, RES); zi.colorspace_settings.name = "Non-Color"; zi.use_fake_user = True
nt.links.new(cn.outputs[0], pb.inputs["Base Color"]); sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(mn.outputs[0], sep.inputs[0]); nt.links.new(sep.outputs[1], pb.inputs["Roughness"]); nt.links.new(sep.outputs[2], pb.inputs["Metallic"]); nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(nn.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], pb.inputs["Normal"])
gs = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree"); gs.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat"); gn = nt.nodes.new("ShaderNodeGroup"); gn.node_tree = gs; nt.links.new(sep.outputs[0], gn.inputs[0])
# the pieces into their places
names = [(n, b) for n, ps in low.items() for b in ps]; pid = np.array([d.value for d in L.data.attributes["pid"].data]); single = {}
for i, (n, b) in enumerate(names):
    o = L.copy(); o.data = L.data.copy(); sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.faces.layers.int["pid"]; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[lay] != i], context="FACES"); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bm.to_mesh(o.data); bm.free(); o.data.transform(Matrix.Translation(-far[n])); single[n, b] = o
bpy.data.objects.remove(L); M, parts = {}, []
for p in JOB["place"]:
    nm_ = p.get("name", p["s"]); M[nm_] = (Matrix.Translation(Vector(p.get("at", (0, 0, 0)))) @ Euler([math.radians(x) for x in p.get("rot", (0, 0, 0))]).to_matrix().to_4x4() @ Matrix.Scale(p.get("k", 1), 4), S[p["s"]])
where = lambda n, q: M[n][0] @ Vector(M[n][1](q)[0]); J = {}
for b, v in JOB["bones"].items(): J[b] = (v[0], Vector(v[1]) if len(v) == 2 else where(v[1], v[2]))
for p in JOB["place"]:
    nm_ = p.get("name", p["s"])
    for (n, b), o in single.items():
        if n != p["s"]: continue
        bone = p["bones"] if isinstance(p["bones"], str) else p["bones"].get(b, p["bones"].get("*"))
        if bone is None: continue
        x = o.copy(); x.data = o.data.copy(); sc.collection.objects.link(x); x.data.transform(M[nm_][0]); g = {bone: np.ones(len(x.data.vertices))}; q = co(x); q0 = q.copy()
        for pn, pb_, other, at, to, half in JOB.get("bends", []):
            if pn == nm_ and pb_ == b: to = np.array(to, float); t = np.clip(((q - np.array(where(pn, at))) @ (to / np.linalg.norm(to)) + half) / (2 * half), 0, 1); t = t * t * (3 - 2 * t); g[other] = g.get(other, 0) + g[bone] * t; g[bone] = g[bone] * (1 - t)
        for pn, pb_, ax, sign, frm, keep, box in JOB.get("press", []):
            if pn == nm_ and pb_ == b: i = "xyz".index(ax); m = q[:, i] * sign > frm * sign; [m.__iand__((q0[:, "xyz".index(k)] >= lo) & (q0[:, "xyz".index(k)] <= hi)) for k, (lo, hi) in box.items()]; q[m, i] = frm + (q[m, i] - frm) * keep
        for pn, pb_, top, depth, mid, k in JOB.get("neck", []):
            if pn == nm_ and pb_ == b: m = q[:, 2] < top; q[m, 2] -= depth; q[m, :2] = np.array(mid) + (q[m, :2] - np.array(mid)) * k
        q = q + np.array(JOB.get("move", {}).get(nm_, {}).get(b, (0, 0, 0)), float)
        if not np.array_equal(q, q0): put(x, q)
        if any(nm_ == c[0] and b == c[1] for c in JOB.get("neck", [])):
            top = next(c[2] for c in JOB["neck"] if c[:2] == [nm_, b]); lay = x.data.uv_layers[0].uv; uv = np.empty(len(lay) * 2, np.float32); lay.foreach_get("vector", uv); uv = uv.reshape(-1, 2); tri = lambda p: uv[list(p.loop_indices)]; grow = lambda t: abs(np.cross(t[1] - t[0], t[2] - t[0]))
            def plain(t): px = c[tuple((np.clip((np.concatenate([t, [t.mean(0)]]) * RES).astype(int), 0, RES - 1)[:, ::-1]).T)][:, :3]; return px.max() < .34 and (px[:, 0] - px[:, 2]).max() < .03
            side = [pl for pl in x.data.polygons if 0 < sum(q0[v, 2] < top for v in pl.vertices) < 3]; T3 = next(t for t in sorted((tri(pl) for pl in x.data.polygons), key=lambda t: -grow(t)) if plain(t))
            T3 = T3.copy()
            for pl in side: uv[list(pl.loop_indices)] = T3
            lay.foreach_set("vector", uv.ravel())
        for bn, v in g.items():
            vg = x.vertex_groups.new(name=bn); v = np.round(v * 32).astype(int)
            for l in np.unique(v[v > 0]): vg.add(np.nonzero(v == l)[0].tolist(), l / 32, "REPLACE")
        parts.append(x)
for o in single.values(): bpy.data.objects.remove(o)
bpy.ops.object.select_all(action="DESELECT")
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); L = bpy.context.object; L.name = NAME; L.data.attributes.remove(L.data.attributes["pid"])
ad = bpy.data.armatures.new("rig"); arm = bpy.data.objects.new("rig", ad); sc.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT")
for b, (p, h) in J.items():
    e = ad.edit_bones.new(b); e.head = h; e.tail = h + Vector((0, .3, 0)); e.roll = 0        # along +Y: every bone's own axes are the world's, so a pose is written in world turns
    if p: e.parent = ad.edit_bones[p]
bpy.ops.object.mode_set(mode="OBJECT"); L.parent = arm; md = L.modifiers.new("Armature", "ARMATURE"); md.object = arm; q = co(L); sc["joints"] = json.dumps({b: [p, list(h)] for b, (p, h) in J.items()}); bpy.ops.outliner.orphans_purge(do_recursive=True)
for i in (ci, mi, ni): i.pack()
sc["name"] = NAME; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(B, "v_" + NAME + ".blend")); print("PART", NAME, "triangles", len(L.data.polygons), "box", q.min(0).round(2), q.max(0).round(2), "joints", {b: [round(x, 2) for x in h] for b, (_, h) in J.items()})
