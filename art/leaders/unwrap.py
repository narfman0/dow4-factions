"""A figure's skin laid out flat in few, even patches (xatlas), for bake.py:  unwrap.py <mesh.npz> <pixels>

mesh.npz holds v (places) and f (triangles); uv (one place per corner) is written back into it. Needs its own python, once:
    uv venv --python /usr/bin/python3 ~/.cache/xatlas-venv && uv pip install --python ~/.cache/xatlas-venv/bin/python xatlas numpy
Why not Blender's Smart UV: it cut these skins into 2,600 to 7,100 scraps, and the gap around every scrap left 4 to 30 % of the picture
for the figure. The Fourfold's 4096 picture held 43 points a metre where the model's own 2048 one has 73: blotchy from close by."""
import sys
import numpy as np, xatlas
p, px = sys.argv[1], int(sys.argv[2]); z = np.load(p); v, f = z["v"].astype(np.float64), z["f"]
w = np.unique((v / np.ptp(v, 0).max() * 1e6).round().astype(np.int64), axis=0, return_index=True, return_inverse=True); g = w[2].ravel()[f].astype(np.uint32)
a = xatlas.Atlas(); a.add_mesh(v[w[1]].astype(np.float32), g)
c = xatlas.ChartOptions(); c.max_cost = 4.0; c.max_iterations = 2; o = xatlas.PackOptions(); o.padding = max(2, px * 6 // 4096); o.bilinear = True; o.resolution = px
a.generate(c, o); vm, ix, uv = a[0]
assert a.atlas_count == 1 and len(ix) == len(f), (a.atlas_count, len(ix), len(f))
assert (vm[ix] == g).all(), "xatlas changed the order of the triangles"
uv = uv[ix]; q = v[f] ; d, e = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; flat = np.abs(d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]) / 2
np.savez(p, v=z["v"], f=f, uv=uv.astype(np.float32))
print("patches %d, %.2f of the picture used, %d triangles without a place" % (a.chart_count, flat.sum(), (flat <= 0).sum()))
