"""A body in cloth or bare skin as ONE closed mesh ("skin": "one" in the figure file): thinned from the uncut model, each place hung on the bones of the part it belongs to,
the borders blended along the surface. Used by build.py, inside Blender.

Figure file: "bones" as always; "mix" {part: {bone: share}} for plates over a joint; "bends" split a part that runs over a joint; "stiff" {bone or part: 0..1} keeps plates from
bending at their edge ("rigid" = the same for every part that hangs on one bone alone); "soften" = rounds of blending; "detail" {bone: 0..1} where the thinning spares triangles.
"soft" {part: [bones]}: a part that runs over joints; each of its places goes with the bones of the list it lies nearest to (parts.py proposes the lists).
"cloth": a coat or robe below the belt without bones of its
own: {"parts": [...], "top": height where it starts to leave the hips, "full": where it has left them, "middle": half width of the seam between the legs, "calf": [height, share]}."""
import bmesh, bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector


WIDE = dict(pelvis=.1, spine=.1, chest=.11, neck=.045, head=.085, uarm=.045, farm=.04, hand=.045, pad=.04, thigh=.07, calf=.06, foot=.06)


def near(q, bones, J, wide):
    """share of every place in the bones of a list, by its distance from each bone's skin (a tube round the bone)"""
    d = []
    for b in bones: h, t = np.array(J[b][0], float), np.array(J[b][1], float); u = t - h; k = np.clip(((q - h) @ u) / (u @ u), 0, 1); d.append(np.linalg.norm(q - h - k[:, None] * u, axis=1) - wide.get(b, wide.get(b.rstrip("lr3"), .03)))
    d = np.stack(d, 1); w = np.exp(-(d - d.min(1, keepdims=True)) / .011); return w / w.sum(1, keepdims=True)


def body(high, parts, FIG, warp, J=None):
    o = high.copy(); o.data = high.data.copy(); o.name = "skin"; bpy.context.scene.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges); seen, twice = set(), []
    for f in bm.faces:          # a doubled face stalls the thinning
        k = tuple(sorted(v.index for v in f.verts)); twice += [f] if k in seen else []; seen.add(k)
    bmesh.ops.delete(bm, geom=twice, context="FACES_ONLY"); bm.verts.ensure_lookup_table(); comp, done = [], set()
    for v in bm.verts:
        if v in done: continue
        st, c = [v], []; done.add(v)
        while st:
            x = st.pop(); c.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in done: done.add(y); st.append(y)
        comp.append(c)
    crumbs = [v for c in comp if len(c) < 60 for v in c]; bmesh.ops.delete(bm, geom=crumbs, context="VERTS"); print("PART skin: pieces", sorted((len(c) for c in comp), reverse=True)[:8], "doubled faces", len(twice)); bm.to_mesh(o.data); bm.free()
    cl = FIG.get("cloth"); bones = sorted({b for b in FIG["bones"]} | ({"pelvis", "thighl", "thighr", "calfl", "calfr"} if cl else set()) | {b for m in FIG.get("mix", {}).values() for b in m} | {x for d in FIG.get("bends", []) for x in d[:2]} | {b for m in FIG.get("soft", {}).values() for b in m}); ix = {b: i for i, b in enumerate(bones)}; of = {n: {b: 1.} for b, ns in FIG["bones"].items() for n in ns}
    soft = {int(n): m for n, m in FIG.get("soft", {}).items()}; of.update({int(n): m for n, m in FIG.get("mix", {}).items()}); of.update({n: {b: 1. if i == 0 else 0. for i, b in enumerate(m)} for n, m in soft.items()}); of.update({n: {"pelvis": 1.} for n in (cl or {"parts": []})["parts"]}); V, F, P = [], [], []
    for n, p in parts.items():
        k = len(V); V += [v.co.copy() for v in p.data.vertices]; F += [tuple(i + k for i in f.vertices) for f in p.data.polygons]; P += [n] * len(p.data.polygons)
    tree = BVHTree.FromPolygons(V, F); P = np.array(P); owner = lambda me: P[[tree.find_nearest(v.co)[2] for v in me.vertices]]
    own = owner(o.data); g = o.vertex_groups.new(name="_detail"); d = FIG.get("detail", {}); main = {n: max(m, key=m.get) for n, m in of.items()}
    for n in np.unique(own): g.add(np.nonzero(own == n)[0].tolist(), float(d.get(str(n), d.get(main[n], .5))), "REPLACE")
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; m = o.modifiers.new("m", "DECIMATE"); m.ratio = FIG["triangles"] / len(o.data.polygons); m.vertex_group = "_detail"; m.invert_vertex_group = True; m.vertex_group_factor = FIG.get("detail_force", 1.)
    bpy.ops.object.modifier_apply(modifier="m"); o.vertex_groups.clear(); own = owner(o.data); q = np.array([v.co[:] for v in o.data.vertices]); w = np.zeros((len(q), len(bones)))
    for n in np.unique(own):
        if n in soft:
            k = near(q[own == n], soft[n], J, {**WIDE, **FIG.get("wide", {})})
            for i, b in enumerate(soft[n]): w[own == n, ix[b]] = k[:, i]
            continue
        for b, x in of[n].items(): w[own == n, ix[b]] = x
    if cl:
        on = np.isin(own, cl["parts"]); st_ = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); zt = lambda z: float(warp((0, 0, z))[2]); u = st_(zt(cl["top"]), zt(cl["full"]), q[:, 2]) * cl.get("most", 1.); x0 = cl.get("x", 0.) + warp((0, 0, 0))[0]; l = st_(x0 - cl["middle"], x0 + cl["middle"], q[:, 0]); k = st_(zt(cl["calf"][0] * 1.25), zt(cl["calf"][0] * .6), q[:, 2]) * cl["calf"][1]
        w[on] = 0; w[on, ix["pelvis"]] = (1 - u)[on]
        for d, v in (("l", l), ("r", 1 - l)): w[on, ix["thigh" + d]] = (u * v * (1 - k))[on]; w[on, ix["calf" + d]] = (u * v * k)[on]
        keep = w[on].copy()
    half_ = lambda q, at, to, half: (lambda t: t * t * (3 - 2 * t))(np.clip(((q - at) @ to + half) / (2 * half), 0, 1))
    for bone, other, at, to, half in FIG.get("bends", []): t = half_(q, warp(at), np.array(to) / np.linalg.norm(to), half) * w[:, ix[bone]]; w[:, ix[other]] += t; w[:, ix[bone]] -= t
    if cl: w[on] = keep
    st = FIG.get("stiff", {}); s = np.array([st.get(str(n), st.get(main.get(n, ""), 0. if n in soft else FIG.get("rigid", 0.))) for n in range(max(of) + 1)])[own][:, None]
    e = np.array([x.vertices[:] for x in o.data.edges]); ln = np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1); k = 1 / np.maximum(ln, .003); I = np.r_[e[:, 0], e[:, 1]]; K = np.r_[e[:, 1], e[:, 0]]; k = np.r_[k, k]; tot = np.bincount(I, k, len(q)); w0 = w.copy()
    for _ in range(FIG.get("soften", 8)):
        a = np.stack([np.bincount(I, k * w[K, j], len(q)) for j in range(len(bones))], 1) / np.maximum(tot, 1e-9)[:, None]; w = (w + a) / 2 * (1 - s) + w0 * s
    top = np.sort(w, 1)[:, -4][:, None]; w[w < np.maximum(top, .02)] = 0; w /= w.sum(1, keepdims=True)          # four bones a place, as the game takes them
    for j, b in enumerate(bones):
        v = np.round(w[:, j] * 64).astype(int); vg = o.vertex_groups.new(name=b)
        for l in np.unique(v[v > 0]): vg.add(np.nonzero(v == l)[0].tolist(), l / 64, "REPLACE")
    o.data.attributes.new("part", "INT", "POINT").data.foreach_set("value", own.astype(np.int32) + 1)          # which cut part every place belongs to, for the army colours (build.py)
    if cl: o.vertex_groups.new(name="_cloth").add(np.nonzero(on)[0].tolist(), 1, "REPLACE")          # no bone: tells the solver that this may be pressed into the ground
    print("PART skin:", len(o.data.polygons), "triangles; places per bone", {b: int((w[:, j] > .5).sum()) for b, j in ix.items()}); return o
