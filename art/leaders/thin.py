"""Fewer triangles for a one-piece model, before the recipe and the bake (a million triangles take more memory than a shared machine has):

    blender -b -P thin.py -- <dir of onepiece.py> <out dir> [triangles=250000]

Every part of parts.npy is thinned for itself with its pictures' places (UV); weights.npz, parts.npy and the pictures go along, by the nearest old place. cut.py and weights.py
still work on the full model; the recipe reads <out dir> (SRC=)."""
import bpy, os, shutil, sys
import numpy as np
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index("--") + 1:]; d, out = a[:2]; goal = int(a[2]) if len(a) > 2 else 250000; os.makedirs(out, exist_ok=True)
z = np.load(d + "/mesh.npz"); w, uv0, col0 = z["weld"], z["uv"], z["col"]; n = w.max() + 1; P = np.zeros((n, 3)); P[w] = z["v"]; F0 = w[z["f"]]; part = np.load(d + "/parts.npy") if os.path.exists(d + "/parts.npy") else np.zeros(len(F0), int)
bpy.ops.wm.read_factory_settings(use_empty=True); V, F, UV, C, K, S = [], [], [], [], [], []; n0 = 0; total = (part >= 0).sum()
for k in range(part.max() + 1):
    at = np.nonzero(part == k)[0]
    if not len(at): continue
    f = F0[at]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0]); ok[ok] = np.isin(np.arange(ok.sum()), np.unique(np.sort(f[ok], 1), axis=0, return_index=True)[1]); at = at[ok]      # folded and double faces stall the thinning
    used, f = np.unique(F0[at], return_inverse=True); f = f.reshape(-1, 3); me = bpy.data.meshes.new("p%d" % k); me.vertices.add(len(used)); me.vertices.foreach_set("co", P[used].astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", uv0[at].astype(np.float32).ravel()); me.validate(); o = bpy.data.objects.new("p%d" % k, me); bpy.context.scene.collection.objects.link(o)
    md = o.modifiers.new("d", "DECIMATE"); md.ratio = min(1, goal / total); md.use_collapse_triangulate = True; m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    v = np.empty(3 * len(m.vertices), np.float32); m.vertices.foreach_get("co", v); v = v.reshape(-1, 3); g = np.empty(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", g); g = g.reshape(-1, 3); u = np.empty(2 * len(m.loops), np.float32); m.uv_layers[0].uv.foreach_get("vector", u)
    t = KDTree(len(used))
    for i, p in enumerate(P[used]): t.insert(p, i)
    t.balance(); S.append(used[[t.find(p)[1] for p in v]]); V.append(v); F.append(g + n0); UV.append(u.reshape(-1, 3, 2)); K.append(np.full(len(g), k)); n0 += len(v); print("PART thin", k, len(f), "->", len(g), flush=True); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.meshes.remove(m)
V, F, UV, K, S = map(np.concatenate, (V, F, UV, K, S)); c = np.zeros((n, 3)); q = np.zeros(n)
for i in range(3): np.add.at(c, F0[:, i], col0); np.add.at(q, F0[:, i], 1)
c /= np.maximum(q, 1)[:, None]; np.savez(out + "/mesh.npz", v=V, f=F.astype(np.int32), uv=UV, weld=np.arange(len(V), dtype=np.int32), col=c[S][F].mean(1).astype(np.float32)); np.save(out + "/parts.npy", K)
if os.path.exists(d + "/weights.npz"):
    W = np.load(d + "/weights.npz"); np.savez_compressed(out + "/weights.npz", **{k: W[k][..., S, :] if k == "w" else W[k][S] if W[k].shape[:1] == (n,) else W[k] for k in W.files})
for f in ("base.png", "orm.png", "normal.png"): shutil.copy2(os.path.join(d, f), out)
print("PART thin", len(F0), "->", len(F))
