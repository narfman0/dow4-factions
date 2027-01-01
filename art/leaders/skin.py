"""Parts of a one-piece model (onepiece.py) as Blender objects, for the recipes: pictures, army colour shares, holes closed, weights.

piece() takes V over the welded places, faces F into it, uv a face corner, weights {bone: one number or one a place} and attributes {name: one a place}."""
import os
import bpy
import numpy as np


def zone(N, sockets):
    n = N.node("ShaderNodeCombineColor"); n.name = "ZONE"
    for i, s in enumerate(sockets):
        if hasattr(s, "links"): N.link(s, n.inputs[i])
        else: n.inputs[i].default_value = s


def picture(nt, src, name, colour):
    im = bpy.data.images.get(name + ".png") or bpy.data.images.load(os.path.join(src, name + ".png")); im.colorspace_settings.name = "sRGB" if colour else "Non-Color"; n = nt.nodes.new("ShaderNodeTexImage"); n.image = im; return n.outputs["Color"]


def close(F, n):
    """faces that close every hole with a fan round its middle -> (new faces, for each new vertex the rim it stands in)"""
    d = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); key = d[:, 0].astype(np.int64) * n + d[:, 1]; rim = d[~np.isin(d[:, 1].astype(np.int64) * n + d[:, 0], key)]; way = {}
    for p, q in rim.tolist(): way.setdefault(p, []).append(q)
    new, mid = [], []
    while way:
        p = next(iter(way)); loop = [p]
        while p in way:
            q = way[p].pop()
            if not way[p]: del way[p]
            p = q
            if p == loop[0]: break
            loop.append(p)
        if len(loop) > 2: c = n + len(mid); mid.append(loop); new += [(loop[(i + 1) % len(loop)], loop[i], c) for i in range(len(loop))]
    return np.array(new, int).reshape(-1, 3), mid


def ledge(F, n):
    """a strip along every rim, one new vertex for each old one -> as close()"""
    d = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); key = d[:, 0].astype(np.int64) * n + d[:, 1]; rim = d[~np.isin(d[:, 1].astype(np.int64) * n + d[:, 0], key)]; u = np.unique(rim); new = np.full(n, -1); new[u] = n + np.arange(len(u)); p, q = rim.T
    return np.concatenate([np.stack([q, p, new[p]], 1), np.stack([q, new[p], new[q]], 1)]).reshape(-1, 3), [[i] for i in u]


def piece(name, V, F, uv, mat, W, attrs, arm, inner=None):
    """a part of the model as an object: its own UVs, weights {bone: values}; holes the saw left are closed, the faces there have patch = 1. inner: for walls and other thin shells, whose two
    sides are sheets of their own: places on a rim -> the place inside the wall where its closing ends, in the place of a fan round the middle"""
    V0 = V; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0]); ok[ok] = np.isin(np.arange(ok.sum()), np.unique(np.sort(F[ok], 1), axis=0, return_index=True)[1]); print("PART", name, (~ok).sum(), "folded or double faces dropped"); F, uv = F[ok], uv[ok]      # welding leaves such, and they stall the thinning
    used, f = np.unique(F, return_inverse=True); f = f.reshape(-1, 3); more, mid = close(f, len(used)) if inner is None else ledge(f, len(used)); add = lambda x: np.concatenate([x[used], [x[used][l].mean(0) for l in mid]]) if mid else x[used]
    V = add(V)
    if inner is not None and mid: V[len(used):] = inner(V[len(used):])
    f = np.concatenate([f, more]); uv = np.concatenate([uv, np.zeros((len(more), 3, 2))]); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", uv.astype(np.float32).ravel())
    for k, x in attrs.items():
        x = add(np.asarray(x, float))
        if k == "patch": x[len(used):] = 1; x[np.unique(more[more < len(used)])] = inner is None
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", x.astype(np.float32))
    me.validate(); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for b, w in W.items():
        q = np.round(add(np.broadcast_to(np.asarray(w, float), len(V0))) * 64).astype(int)
        if q.max() == 0: continue
        g = o.vertex_groups.new(name=b)
        for l in np.unique(q[q > 0]): g.add(np.nonzero(q == l)[0].tolist(), l / 64, "REPLACE")
    print("PART", name, len(mid), "holes closed, the largest rims", sorted(map(len, mid))[-3:])
    me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", V.astype(np.float32).ravel()); me.shade_smooth(); o.parent = arm; md = o.modifiers.new("Armature", "ARMATURE"); md.object = arm; return o


def near(F, col, n):
    """colour of the faces -> colour of the places, edges between places, soft(values, rounds)"""
    c = np.zeros((n, 3)); k = np.zeros(n)
    for i in range(3): np.add.at(c, F[:, i], col); np.add.at(k, F[:, i], 1)
    c /= np.maximum(k, 1)[:, None]; e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); dg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)
    def soft(a, r):
        for _ in range(r): a = (np.bincount(e[:, 0], a[e[:, 1]], n) + np.bincount(e[:, 1], a[e[:, 0]], n)) / dg
        return a
    return c, e, soft
