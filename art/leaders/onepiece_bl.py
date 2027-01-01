"""Blender half of onepiece.py for recipes: the model's own pictures as shader inputs, and parts of its skin as skinned objects."""
import os
import bpy
import numpy as np


def smooth(a, e, n, rounds):
    """values at the places, spread along the edges"""
    dg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)
    for _ in range(rounds): a = (np.bincount(e[:, 0], a[e[:, 1]], n) + np.bincount(e[:, 1], a[e[:, 0]], n)) / dg
    return a


def zone(N, sockets):
    """how much of the army's three colours a place takes: bake.py -> zone.png -> .paint"""
    n = N.node("ShaderNodeCombineColor"); n.name = "ZONE"
    for i, s in enumerate(sockets):
        if hasattr(s, "links"): N.link(s, n.inputs[i])
        else: n.inputs[i].default_value = s


def picture(nt, src, name, colour):
    key = os.path.basename(os.path.dirname(src)) + "_" + name; im = bpy.data.images.get(key)
    if im is None: im = bpy.data.images.load(os.path.join(src, name + ".png")); im.name = key
    im.colorspace_settings.name = "sRGB" if colour else "Non-Color"; n = nt.nodes.new("ShaderNodeTexImage"); n.image = im; return n.outputs["Color"]


def skin(name, V, F, uv, mat, W, attrs, arm):
    """faces F (over all places V, with their uv) as an object: weights W {bone: value at every place}, attrs {name: value at every place}"""
    ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0]); ok[ok] = np.isin(np.arange(ok.sum()), np.unique(np.sort(F[ok], 1), axis=0, return_index=True)[1]); print("PART", name, (~ok).sum(), "folded or double faces dropped"); F, uv = F[ok], uv[ok]      # welding leaves such, and they stall the thinning
    used, f = np.unique(F, return_inverse=True); f = f.reshape(-1, 3); me = bpy.data.meshes.new(name); me.vertices.add(len(used)); me.vertices.foreach_set("co", V[used].astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", uv.astype(np.float32).ravel())
    for k, x in attrs.items(): me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.asarray(x, np.float32)[used])
    me.validate(); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for b, w in W.items():
        q = np.round(np.broadcast_to(np.asarray(w, float), len(V))[used] * 64).astype(int)
        if q.max() == 0: continue
        g = o.vertex_groups.new(name=b)
        for l in np.unique(q[q > 0]): g.add(np.nonzero(q == l)[0].tolist(), l / 64, "REPLACE")
    me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", V[used].astype(np.float32).ravel()); me.shade_smooth(); o.parent = arm; md = o.modifiers.new("Armature", "ARMATURE"); md.object = arm; return o
