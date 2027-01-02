"""A generated rider on his horse -> body.blend: three closed bodies (horse, rider, lance) in one low mesh on one skeleton, maps baked from the uncut sculpt.

    blender -b --factory-startup -P build.py -- <figure.json> <work dir> [fast]

Needs <work dir>/tripo/whole.glb (uncut, with pictures), tripo/seg.glb (the same, cut into parts: tripo_segment_model "detailed"), work/w.npz + work/turned/mesh.npz (weights of a thinned copy on the joints, by the way through
the flesh) and src/joints.py (the joints). Rider and horse have to be bodies of their own: in one skin the cloth tears as soon as he leaves the saddle. What was never modelled, the horse's back under the saddle and his
thighs under the coat, is put in as plain shapes ("inner"); nobody sees them before he falls."""
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree
H = os.path.dirname(os.path.abspath(__file__)); I = os.path.join(H, "..", "infantry"); a = sys.argv[sys.argv.index("--") + 1:]; FIG = json.load(open(a[0])); W = os.path.abspath(a[1]); FAST = "fast" in a; RES = 1024 if FAST else FIG["texture"]; NAME = os.path.splitext(os.path.basename(a[0]))[0]
sys.path[:0] = [H, os.path.join(W, "src")]; import moves; J, PAR = moves.skeleton(W); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; I4 = Matrix.Identity(4)


def load(path):
    had = set(sc.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(W, path)); new = [o for o in sc.objects if o not in had]; ms = [o for o in new if o.type == "MESH"]
    for o in ms: o.data.transform(Matrix.Rotation(math.radians(FIG["yaw"]), 4, "Z") @ o.matrix_world); o.parent = None; o.matrix_world = I4
    for o in new:
        if o not in ms: bpy.data.objects.remove(o)
    q = np.concatenate([co(o) for o in ms]); lo, hi = q.min(0), q.max(0); k = FIG["metres"] / (hi[2] - lo[2]); mid = (lo + hi) / 2
    for o in ms: o.data.transform(Matrix.Scale(k, 4) @ Matrix.Translation((0, -mid[1], -lo[2]))); o.data.transform(Matrix.Translation((BOX - lo[0] * k, 0, 0)))
    return ms
def co(o): q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", q); return q.reshape(-1, 3)
def apply(o, kind, **k):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; m = o.modifiers.new("m", kind)
    for x, v in k.items(): setattr(m, x, v)
    bpy.ops.object.modifier_apply(modifier="m")
def pieces(bm):
    seen, out = set(), []
    for v in bm.verts:
        if v in seen: continue
        st, c = [v], []; seen.add(v)
        while st:
            x = st.pop(); c.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        out.append(c)
    return sorted(out, key=len, reverse=True)


thin = np.load(os.path.join(W, "work", "turned", "mesh.npz"))["v"].astype(float); BOX = float(thin[:, 0].min()); high = load("tripo/whole.glb")[0]; high.name = "high"; parts = load("tripo/seg.glb"); num = lambda o: int("".join(c for c in o.name.split(".")[0].split("_")[-1] if c.isdigit()) or 0); parts = {num(o): o for o in parts}
used = {n for g in FIG["groups"].values() if g["parts"] != "rest" for n in g["parts"]}; G = {k: [n for n in parts if n not in used] if g["parts"] == "rest" else g["parts"] for k, g in FIG["groups"].items()}; print("PART sculpt", len(high.data.polygons), {k: len(v) for k, v in G.items()})
# weights of the thinned copy, each place only on bones of the body it belongs to
z = np.load(os.path.join(W, "work", "w.npz"), allow_pickle=True); WN = [str(x) for x in z["names"]]; WV = z["w"].astype(float); tree = KDTree(sum(len(o.data.vertices) // 4 + 1 for o in parts.values())); own = []
for k, ns in G.items():
    for n in ns:
        for p in co(parts[n])[::4]: tree.insert(p, len(own)); own.append(k)
tree.balance(); tg = np.array([own[tree.find(p)[1]] for p in thin]); MINE = dict(rider="bip01", horse="bip02"); near = {}
for k, pre in MINE.items():
    ix = np.nonzero(tg == k)[0]; w = WV[ix] * np.array([n.startswith(pre) for n in WN]); ok = w.sum(1) > .05; ix, w = ix[ok], w[ok] / w[ok].sum(1, keepdims=True); t = KDTree(len(ix)); [t.insert(thin[i], j) for j, i in enumerate(ix)]; t.balance(); near[k] = (t, w)
low, inner = {}, []
def group(o, ws):
    for n, v in ws.items():
        v = np.round(np.asarray(v) * 64).astype(int)
        if not v.any(): continue
        vg = o.vertex_groups.get(n) or o.vertex_groups.new(name=n); [vg.add(np.nonzero(v == l)[0].tolist(), l / 64, "REPLACE") for l in np.unique(v[v > 0])]
def barrel(c):
    """a closed, rounded shape between two places; its radius across and up"""
    A, B = Vector(c["from"]), Vector(c["to"]); u = (B - A).normalized(); s = Vector((1, 0, 0)) - u * u.x; s.normalize(); t = u.cross(s); r0, r1 = c["radius"]; V, F, n, m = [], [], 14, 9
    for i in range(m): h = -1 + 2 * i / (m - 1); k = math.sqrt(max(0, 1 - abs(h) ** 3.5)) * .98 + .02; p = A.lerp(B, i / (m - 1)); V += [p + (s * math.cos(2 * math.pi * j / n) * r0 + t * math.sin(2 * math.pi * j / n) * r1) * k for j in range(n)]
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]; me = bpy.data.meshes.new("inner"); me.from_pydata(V, [], F); o = bpy.data.objects.new("inner", me); sc.collection.objects.link(o); apply(o, "TRIANGULATE"); return o
ax, ay = FIG["fist"]["shaft"]
for k, ns in G.items():
    L_ = []
    for n in ns:
        bm = bmesh.new(); bm.from_mesh(parts[n].data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=4e-4)
        if n in FIG.get("largest_only", []): [bmesh.ops.delete(bm, geom=c, context="VERTS") for c in pieces(bm)[1:]]
        if n == FIG["fist"]["part"]:          # the shaft above and below the fist goes, the lance gets a whole one
            r = np.array([math.hypot(v.co.x - ax, v.co.y - ay) for v in bm.verts]); zz = np.array([v.co.z for v in bm.verts]); big = zz[r > FIG["fist"]["radius"]]; lo, hi = np.percentile(big, (.5, 99.5)); bmesh.ops.delete(bm, geom=[v for v, r_, z_ in zip(list(bm.verts), r, zz) if z_ < lo - .005 or z_ > hi + .005], context="VERTS"); print("PART fist from %.2f to %.2f" % (lo, hi))
        crumbs = [v for c in pieces(bm) if len(c) < 40 for v in c]; bmesh.ops.delete(bm, geom=crumbs, context="VERTS"); me = bpy.data.meshes.new(str(n)); ly = bm.faces.layers.int.new("part"); [f.__setitem__(ly, n + 1) for f in bm.faces]; bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(f"p{n}", me); sc.collection.objects.link(o); L_.append((n, o))
    area = lambda o: sum(p.area for p in o.data.polygons); share = {n: area(o) ** .8 * FIG.get("detail", {}).get(str(n), 1) for n, o in L_}; tot = sum(share.values())
    # a whole body: the parts welded along their borders and closed, then thinned as one; where triangles go is said by a weight per place
    bm = bmesh.new(); ly = bm.faces.layers.int.new("part")
    for n, o in L_: bm.from_mesh(o.data)
    ly = bm.faces.layers.int["part"]; bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1.2e-3); bad = [f for f in bm.faces if f.calc_area() < 1e-10]; bmesh.ops.delete(bm, geom=bad, context="FACES_ONLY"); n0 = sum(e.is_boundary for e in bm.edges); new = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)["faces"]; n1 = sum(e.is_boundary for e in bm.edges); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    seen, twice = set(), []
    for f in bm.faces: t_ = tuple(sorted(v.index for v in f.verts)); twice += [f] if t_ in seen else []; seen.add(t_)
    bmesh.ops.delete(bm, geom=twice, context="FACES_ONLY"); me = bpy.data.meshes.new(k); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(k, me); sc.collection.objects.link(o); [bpy.data.objects.remove(x) for _, x in L_]
    d = FIG.get("detail", {}); pv = np.full(len(me.vertices), .5); pf = np.empty(len(me.polygons), np.int32); me.attributes["part"].data.foreach_get("value", pf)
    for p in me.polygons: pv[list(p.vertices)] = min(1, .45 * d.get(str(pf[p.index] - 1), 1))
    vg = o.vertex_groups.new(name="_detail"); [vg.add(np.nonzero(pv == x)[0].tolist(), float(x), "REPLACE") for x in np.unique(pv)]; n2 = len(me.polygons); apply(o, "DECIMATE", ratio=FIG["groups"][k]["triangles"] / n2, vertex_group="_detail", invert_vertex_group=True, vertex_group_factor=1.); o.vertex_groups.clear(); q = co(o); low[k] = o
    print("PART", k, n2, "->", len(o.data.polygons), "open edges", n0, "->", n1, "box", q.min(0).round(2), q.max(0).round(2))
    if k == "lance": group(o, {"energie_lance": np.ones(len(q))}); continue
    t, w = near[k]; ws = np.array([sum(w[j] / (d_ + 1e-3) for _, j, d_ in t.find_n(p, 4)) for p in q]); ws /= ws.sum(1, keepdims=True); pf = np.empty(len(o.data.polygons), np.int32); o.data.attributes["part"].data.foreach_get("value", pf); pv = np.zeros(len(q), int)
    for p in o.data.polygons: pv[list(p.vertices)] = pf[p.index] - 1
    for n, b in FIG.get("one_bone", {}).items():
        if b in WN: m = pv == int(n); ws[m] = 0; ws[m, WN.index(b)] = 1
    e = np.array([x.vertices[:] for x in o.data.edges]); deg = np.maximum(np.bincount(e.ravel(), minlength=len(q)), 1)[:, None]
    for _ in range(3): s = np.zeros_like(ws); np.add.at(s, e[:, 0], ws[e[:, 1]]); np.add.at(s, e[:, 1], ws[e[:, 0]]); ws = ws * .6 + s / deg * .4
    top = np.sort(ws, 1)[:, -4][:, None]; ws[ws < np.maximum(top, .03)] = 0; ws /= ws.sum(1, keepdims=True); group(o, {n: ws[:, i] for i, n in enumerate(WN)})
for o in parts.values(): bpy.data.objects.remove(o)
# what was never there
more = []
def plain(name, col, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    for s, v in (("Base Color", col), ("Roughness", (1, rough, .0))): im = bpy.data.images.new(name + s[0], 4, 4); im.colorspace_settings.name = "sRGB" if s[0] == "B" else "Non-Color"; im.pixels.foreach_set(np.tile(np.array((*v, 1), np.float32), 16)); im.update(); x = m.node_tree.nodes.new("ShaderNodeTexImage"); x.image = im; m.node_tree.links.new(x.outputs[0], b.inputs[s])
    return m
shaft = [v for v in co(low["lance"]) if v[2] < 2.0]; r = .021; c = dict(group="lance", bone="energie_lance", radius=[r, r], colour=[.13, .125, .12]); zs = co(low["lance"])[:, 2]
inner = list(FIG["inner"]) + [{**c, "from": [ax, ay, 1.38], "to": [ax, ay, 2.16]}]
for i, c in enumerate(inner):
    o = barrel(c); h = o.copy(); h.data = o.data.copy(); h.name = f"high_inner{i}"; sc.collection.objects.link(h); h.data.materials.append(plain(f"inner{i}", [x ** (1 / 2.2) if max(c["colour"]) < .2 else x for x in c["colour"]], .9)); uv = h.data.uv_layers.new(name="uv"); more.append(h); group(o, {c["bone"]: np.ones(len(o.data.vertices))}); at = o.data.attributes.new("part", "INT", "FACE"); low[f"inner{i}"] = o
# skeleton
ad = bpy.data.armatures.new("rig"); arm = bpy.data.objects.new("rig", ad); sc.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT")
for b in J: e = ad.edit_bones.new(b); e.head = J[b]; e.tail = Vector(J[b]) + Vector((0, .12, 0))          # every bone points the same way: its axes are the world's
for b, p in PAR.items():
    if p: ad.edit_bones[b].parent = ad.edit_bones[p]
bpy.ops.object.mode_set(mode="OBJECT"); bpy.ops.object.select_all(action="DESELECT")
for o in low.values():
    for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
    o.data.materials.clear(); o.select_set(True)
bpy.context.view_layer.objects.active = low["horse"]; bpy.ops.object.join(); L = bpy.context.object; L.name = NAME; L.data.uv_layers.new(name="uv"); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0012, area_weight=.3); bpy.ops.object.mode_set(mode="OBJECT"); L.data.shade_smooth(); sys.path.insert(1, I); import layout; layout.better(L.data, FIG["texture"]); bpy.ops.object.shade_auto_smooth(angle=.8)
for x in list(L.modifiers): bpy.ops.object.modifier_apply(modifier=x.name)
print("PART triangles", len(L.data.polygons), "places", len(L.data.vertices))
# pictures, as in art/infantry/build.py
sc.render.engine = "CYCLES"; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.render.bake.margin = 6; sc.view_settings.view_transform = "Standard"; mat = bpy.data.materials.new(NAME); mat.use_nodes = True; L.data.materials.append(mat); nt = mat.node_tree; pb = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); src = []
for o in (high, *more):
    t = o.data.materials[0].node_tree; bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); col = bs.inputs["Base Color"].links[0].from_node; mr = bs.inputs["Roughness"].links[0].from_node; mr = mr if mr.type == "TEX_IMAGE" else next(l.from_node for i in mr.inputs for l in i.links); src.append((t, bs, out, {"base": col, "orm": mr}, t.nodes.new("ShaderNodeEmission")))
def bake(name, kind, data, **k):
    i = bpy.data.images.new(f"{NAME}_{name}", RES, RES); i.colorspace_settings.name = "Non-Color" if data else "sRGB"; n = nt.nodes.new("ShaderNodeTexImage"); n.image = i; nt.nodes.active = n; bpy.ops.object.select_all(action="DESELECT")
    for t, bs, out, pics, em in src:
        if name in pics: t.links.new(pics[name].outputs["Color"], em.inputs["Color"]); t.links.new(em.outputs[0], out.inputs["Surface"])
        else: t.links.new(bs.outputs[0], out.inputs["Surface"])
    if kind != "AO": [o.select_set(True) for o in (high, *more)]
    L.select_set(True); bpy.context.view_layer.objects.active = L; bpy.ops.object.bake(type=kind, use_selected_to_active=kind != "AO", cage_extrusion=.016, max_ray_distance=.04, use_clear=True, **k); return i, n
ci, cn = bake("base", "EMIT", False); mi, mn = bake("orm", "EMIT", True); ni, nn = bake("normal", "NORMAL", True); [setattr(o, "hide_render", True) for o in (high, *more)]; sc.cycles.samples = 16 if FAST else 64; ai, an = bake("ao", "AO", True); A = lambda i: np.array(i.pixels[:], np.float32).reshape(RES, RES, 4); c, mr, ao = A(ci), A(mi), A(ai)[..., 0]; PM = np.zeros((RES, RES), np.uint8)
g = bmesh.new(); g.from_mesh(L.data); ly, uvl = g.faces.layers.int["part"], g.loops.layers.uv.active; at = [(np.array([l[uvl].uv[:] for l in f.loops]) * RES, f[ly]) for f in g.faces]; g.free(); moves.raster(PM, at, RES)
# a place whose ray found nothing (an inside edge, a closed hole) takes the colour of its nearest neighbours instead of black
hole = (c[..., :3].max(-1) < .004) & (PM > 0)
for _ in range(60):
    if not hole.any(): break
    k = np.pad(~hole & (c[..., :3].max(-1) >= .004), 1); s = np.zeros_like(c[..., :3]); n = np.zeros(hole.shape); C_ = np.pad(c[..., :3], ((1, 1), (1, 1), (0, 0)))
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): m = k[1 + dy:1 + dy + RES, 1 + dx:1 + dx + RES]; s += C_[1 + dy:1 + dy + RES, 1 + dx:1 + dx + RES] * m[..., None]; n += m
    f = hole & (n > 0); c[f, :3] = s[f] / n[f][:, None]; mr[f, :3] = (1, .85, 0); hole &= ~f
np.savez_compressed(os.path.join(W, "build", "raw.npz"), base=c[..., :3], orm=mr[..., :3], ao=ao, part=PM); exec(open(os.path.join(I, "coat.py")).read()); orm = np.ones_like(mr); c[..., :3], orm[..., :3], zone = coat(c[..., :3], mr[..., :3], ao, {**FIG["coat"], "_part": PM}); z = np.ones_like(c); z[..., :3] = zone; zi = bpy.data.images.new(f"{NAME}_zone", RES, RES); zi.colorspace_settings.name = "Non-Color"; c[..., 3] = 1
for i, p in ((ci, c), (mi, orm), (zi, z)): i.pixels.foreach_set(p.ravel()); i.update()
os.makedirs(os.path.join(W, "build", "textures"), exist_ok=True)
for i, n in ((ci, "base"), (mi, "orm"), (ni, "normal"), (zi, "zone")): i.filepath_raw = os.path.join(W, "build", "textures", n + ".png"); i.file_format = "PNG"; i.save(); i.pack()
nt.links.new(cn.outputs[0], pb.inputs["Base Color"]); sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(mn.outputs[0], sep.inputs[0]); nt.links.new(sep.outputs[1], pb.inputs["Roughness"]); nt.links.new(sep.outputs[2], pb.inputs["Metallic"]); nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(nn.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], pb.inputs["Normal"]); gs = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree"); gs.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat"); gn = nt.nodes.new("ShaderNodeGroup"); gn.node_tree = gs; nt.links.new(sep.outputs[0], gn.inputs[0]); nt.nodes.remove(an)
for o in (high, *more): bpy.data.objects.remove(o)
L.parent = arm; md = L.modifiers.new("Armature", "ARMATURE"); md.object = arm; bpy.ops.outliner.orphans_purge(do_recursive=True)
if FIG.get("lance_up"):          # the generated figure grips his lance in the middle: for a thrust most of it has to be in front of the fist. [[height, new height], ...], the shaft between is drawn out
    gl = L.vertex_groups["energie_lance"].index
    for v in L.data.vertices:
        if any(g.group == gl and g.weight > .5 for g in v.groups): v.co.z = float(np.interp(v.co.z, [x[0] for x in FIG["lance_up"]], [x[1] for x in FIG["lance_up"]]))
# the same in plain numbers, for moves.py outside Blender
gi = {g.index: g.name for g in L.vertex_groups}; names = list(J); w = np.zeros((len(L.data.vertices), len(names)), np.float32)
for v in L.data.vertices:
    for g in v.groups: w[v.index, names.index(gi[g.group])] = g.weight
w /= np.maximum(w.sum(1, keepdims=True), 1e-9); L.data.calc_loop_triangles(); F = np.array([t.vertices[:] for t in L.data.loop_triangles]); LT = np.array([t.loops[:] for t in L.data.loop_triangles]); uv = np.array([x.uv[:] for x in L.data.uv_layers.active.data]); np.savez_compressed(os.path.join(W, "build", "low.npz"), v=co(L), f=F, uv=uv[LT], w=w, names=np.array(names))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, "build", "body.blend")); print("PART colour 5/50/95 %", np.percentile(c[..., :3].mean(-1)[PM > 0] * 255, (5, 50, 95)).round(), "army colours", zone.reshape(-1, 3).mean(0).round(3), "no bone", int((w.sum(1) < .5).sum()))
