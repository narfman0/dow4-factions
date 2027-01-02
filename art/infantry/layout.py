"""The layout of the picture (UV), for every build: what Blender made and xatlas side by side, the better one stays. Used inside Blender, by build.py, ../cavalry/build.py and ../vehicles/assemble.py.

    import layout; layout.better(mesh, size)                     after Blender's own unwrap, before the bake
    layout.better(mesh, size, weight=<one number per face>)      parts that shall get more picture than others

Better = more dots of the picture per length on the model, at the median and in the poorest tenth of the surface. Cloth and bare skin gain most (16 to 55 %, 2027-01-02), hard boxes full of flat sides can be better off with Blender's.
xatlas is a wheel beside Blender (XA); without it Blender's layout stays, and the line in the log says so."""
import os, sys
import numpy as np
XA = os.path.expanduser("~/.cache/dow4-build/own-art/xatlas")          # uv pip install --python-version 3.13 --target <there> --no-deps --only-binary :all: xatlas


def density(q, f, uv, weight=None):
    """dots per length (picture = 1 wide): median and poorest tenth over the surface. uv: three corners a face"""
    a = np.linalg.norm(np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]), axis=1) / 2; e, g = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; b = np.abs(e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0]) / 2
    ok = a > 1e-12; r = np.sqrt(b[ok] / a[ok]) / (1 if weight is None else weight[ok]); w = a[ok]; o = np.argsort(r); c = np.cumsum(w[o]) / w.sum(); return float(r[o][np.searchsorted(c, .5)]), float(r[o][np.searchsorted(c, .1)])


def atlas(q, f, size, weight=None, pad=3):
    """xatlas in one picture, as large as it fits; faces of another weight are laid out larger or smaller"""
    if XA not in sys.path: sys.path.insert(0, XA)
    import xatlas
    weight = np.ones(len(f)) if weight is None else np.asarray(weight, float); sets = [np.nonzero(weight == w)[0] for w in np.unique(weight)]; M = []
    for s in sets: u, i = np.unique(f[s], return_inverse=True); M.append(((q[u] * weight[s[0]]).astype(np.float32), i.reshape(-1, 3).astype(np.uint32)))
    area = sum(np.linalg.norm(np.cross(v[i[:, 1]] - v[i[:, 0]], v[i[:, 2]] - v[i[:, 0]]), axis=1).sum() / 2 for v, i in M); k = .97
    for _ in range(60):
        a = xatlas.Atlas(); [a.add_mesh(v, i) for v, i in M]; c = xatlas.ChartOptions(); c.max_cost = 4.; c.max_iterations = 2; p = xatlas.PackOptions(); p.resolution = size; p.padding = pad; p.texels_per_unit = (size * size * k / area) ** .5; a.generate(c, p)
        if a.atlas_count == 1 and max(a.width, a.height) <= size: break
        k *= .95
    else: return None
    out = np.zeros((len(f), 3, 2))
    for n, s in enumerate(sets):
        vm, idx, uv = a[n]
        if len(idx) != len(s) or not (vm[idx] == M[n][1]).all(): return None          # another order of the faces: unusable
        out[s] = uv[idx] * (a.width / size, a.height / size)
    return out, a.chart_count


def better(me, size, weight=None, pad=3):
    """the mesh's first UV layer, filled by Blender before; the mesh has triangles only. Returns the name of the one that stayed"""
    n = len(me.polygons)
    if len(me.loops) != 3 * n: print("PART   layout: Blender (the mesh is not all triangles)", flush=True); return "blender"
    f = np.empty(n * 3, np.int32); me.polygons.foreach_get("vertices", f); f = f.reshape(-1, 3); q = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", q); q = q.reshape(-1, 3).astype(float); old = np.empty(n * 6, np.float32); me.uv_layers[0].data.foreach_get("uv", old); old = old.reshape(-1, 3, 2).astype(float)
    if not os.path.isdir(XA): print("PART   layout: Blender (xatlas is not there:", XA + ")", flush=True); return "blender"
    new = atlas(q, f, size, weight, pad); d0 = density(q, f, old, weight)
    if new is None: print("PART   layout: Blender (xatlas found no fit)", flush=True); return "blender"
    d1 = density(q, f, new[0], weight); gain = [d1[i] / max(d0[i], 1e-9) for i in (0, 1)]; take = gain[0] * gain[1] > 1
    print("PART   layout:", "xatlas" if take else "Blender", "| dots per length with xatlas x%.2f, poorest tenth x%.2f, %d pieces" % (*gain, new[1]), flush=True)
    if take: me.uv_layers[0].data.foreach_set("uv", new[0].astype(np.float32).ravel())
    return "xatlas" if take else "blender"
