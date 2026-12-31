"""A generated or scanned model in one piece, taken apart for a rig. Two halves:

    blender -b -P onepiece.py -- <model.glb> <out dir> <turn> [height]     mesh.npz (v, f, uv, weld, col = colour of each face) and its pictures; faces -Y, soles on 0, 2.0 high
    from onepiece import load, cut                                          (plain python with scipy, no Blender) the least seam between two places

cut() is a minimum cut over the surface: a fold inwards is cheap to saw, a change of colour too, so a bell comes off the wall it was fused to along the line where both meet."""
import os, sys
import numpy as np


def load(d):
    """-> the file, welded places, faces over them, middle of each face, its colour"""
    z = np.load(os.path.join(d, "mesh.npz")); w = z["weld"]; P = np.zeros((w.max() + 1, 3)); P[w] = z["v"]; F = w[z["f"]]; return z, P, F, P[F].mean(1), z["col"]


def edges(P, F):
    """inner edges: the two faces, length, how sharply it folds inwards (0 flat or outwards .. 1)"""
    N = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-15)[:, None]; C = P[F].mean(1)
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); f = np.tile(np.arange(len(F)), 3); o = np.lexsort((e[:, 1], e[:, 0])); e, f = e[o], f[o]; i = np.nonzero((e[1:] == e[:-1]).all(1))[0]
    a, b = f[i], f[i + 1]; d = C[b] - C[a]; d /= np.maximum(np.linalg.norm(d, axis=1), 1e-12)[:, None]; return a, b, np.linalg.norm(P[e[i, 0]] - P[e[i, 1]], axis=1), np.clip(((N[a] - N[b]) * d).sum(1) / 2, 0, 1)


def cut(P, F, near, src, snk, col=None):
    """mask over all faces: what stays with src when src and snk are sawn apart; only faces in near take part"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import breadth_first_order, maximum_flow
    at = np.nonzero(near)[0]; u, g = np.unique(F[at], return_inverse=True); a, b, L, c = edges(P[u], g.reshape(-1, 3)); w = L * (.02 + np.exp(-c * 14))
    if col is not None: q = col[at]; w = w * (.05 + np.exp(-np.linalg.norm(q[a] - q[b], axis=1) * 8))
    n = len(at); cap = np.maximum((w * 1e6 / w.max()).astype(np.int64), 1); big = 2_000_000_000; s, t = np.nonzero(src[at])[0], np.nonzero(snk[at])[0]
    G = coo_matrix((np.r_[cap, cap, np.full(len(s) + len(t), big)], (np.r_[a, b, np.full(len(s), n), t], np.r_[b, a, s, np.full(len(t), n + 1)])), shape=(n + 2, n + 2)).tocsr(); G.data = np.minimum(G.data, big).astype(np.int32)
    R = G - maximum_flow(G, n, n + 1).flow; R.data = (R.data > 0).astype(np.int8); R.eliminate_zeros(); q = breadth_first_order(R, n, return_predecessors=False); out = np.zeros(len(F), bool); out[at[q[q < n]]] = True; return out


def shells(F, n):
    """number of the connected shell of every face"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    return connected_components(coo_matrix((np.ones(2 * len(F)), (F[:, [0, 1]].T.ravel(), F[:, [1, 2]].T.ravel())), shape=(n, n)), directed=False)[1][F[:, 0]]


def split():
    import bpy
    a = sys.argv[sys.argv.index("--") + 1:]; d, turn, high = a[1], np.radians(float(a[2])), float(a[3]) if len(a) > 3 else 2.0; os.makedirs(d, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0]); o = next(o for o in bpy.data.objects if o.type == "MESH"); m = o.data; n = len(m.vertices)
    v = np.empty(3 * n, np.float32); m.vertices.foreach_get("co", v); M = np.array(o.matrix_world); v = v.reshape(-1, 3).astype(float) @ M[:3, :3].T; c, s = np.cos(turn), np.sin(turn); v = v @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T
    lo, hi = v.min(0), v.max(0); v = (v - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * high / (hi[2] - lo[2])
    f = np.empty(len(m.loops), np.int64); m.loops.foreach_get("vertex_index", f); f = f.reshape(-1, 3); uv = np.empty(2 * len(m.loops), np.float32); m.uv_layers[0].uv.foreach_get("vector", uv); uv = uv.reshape(-1, 3, 2)
    w = np.unique(np.round(v * 20000).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); nt = o.data.materials[0].node_tree; b = next(x for x in nt.nodes if x.bl_idname == "ShaderNodeBsdfPrincipled")
    def pic(sock):                                                        # the picture behind an input, through separators and normal maps
        q = [sock.links[0].from_node]
        while q[-1].bl_idname != "ShaderNodeTexImage": q.append(next(i for i in q[-1].inputs if i.links).links[0].from_node)
        return q[-1].image
    for name, sock in (("base", "Base Color"), ("orm", "Roughness"), ("normal", "Normal")): i = pic(b.inputs[sock]); i.filepath_raw = os.path.join(d, name + ".png"); i.file_format = "PNG"; i.save()
    i = pic(b.inputs["Base Color"]); W, H = i.size; p = np.empty(W * H * 4, np.float32); i.pixels.foreach_get(p); p = p.reshape(H, W, 4)[..., :3]; t = uv.mean(1) % 1; col = p[np.minimum((t[:, 1] * H).astype(int), H - 1), np.minimum((t[:, 0] * W).astype(int), W - 1)]
    np.savez(os.path.join(d, "mesh.npz"), v=v.astype(np.float32), f=f.astype(np.int32), uv=uv, weld=w.astype(np.int32), col=col); print("PART split", len(f), "faces,", w.max() + 1, "places, box", v.min(0).round(2), v.max(0).round(2))


if __name__ == "__main__": split()
