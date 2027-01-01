"""Skin weights of the dancer -> weights.npz (names, w over the welded places, one set for each part of cut.py):
    blender -b -P weights.py -- --grid <dir of onepiece.py>;  python weights.py <dir>        (python with scipy)
Body: the way from bone to skin through the flesh, as in bell_giant. Fan: by the angle about its foot. Cloth and hair: by height and side."""
import sys, os
import numpy as np
h, SOFT = .0095, .024
d = next(a for a in reversed(sys.argv) if os.path.isdir(a)); ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "skeleton.py")).read(), ns); J = ns["J"]
z = np.load(d + "/mesh.npz"); part = np.load(d + "/parts.npy"); w = z["weld"]; n = w.max() + 1; P = np.zeros((n, 3)); P[w] = z["v"]; A_ = w[z["f"]]; F = A_[part == 0]
HEAT = [b for b in J if b in ("pelvis", "spine", "chest", "neck") or b[:-1] in ("uarm", "farm", "claw", "jaw", "larm", "lfor", "sword", "thigh", "calf", "foot")]; K = len(HEAT)
used = np.unique(F); lo = P[used].min(0) - 4 * h; dim = np.ceil((P[used].max(0) - lo) / h).astype(int) + 5
if "--grid" in sys.argv:                                                  # first half, in Blender: which cells lie inside
    import openvdb as vdb
    g = vdb.FloatGrid.createLevelSetFromPolygons((P - lo).astype(np.float32), triangles=A_.astype(np.uint32), transform=vdb.createLinearTransform(voxelSize=h), halfWidth=3); o = np.zeros(dim, np.float32); g.copyToArray(o); I = o < .35 * h; c = np.round((P[A_[part != 0]].mean(1) - lo) / h).astype(int); c = c[((c > 0) & (c < np.array(dim) - 1)).all(1)]; c = np.unique(c, axis=0)
    own = np.zeros_like(I); q = np.round((P[F].mean(1) - lo) / h).astype(int); own[tuple(q.T)] = True; I[tuple(c.T)] &= own[tuple(c.T)]
    np.save(d + "/grid.npy", I); print("PART cells", I.sum()); sys.exit()
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import distance_transform_edt
I = np.load(d + "/grid.npy"); num = np.full(I.shape, -1); num[I] = np.arange(I.sum()); X = np.argwhere(I) * h + lo; A, B_, L = [], [], []
for o in [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) > (0, 0, 0)]:
    a = num[tuple(slice(max(0, -q), I.shape[i] - max(0, q)) for i, q in enumerate(o))]; b = num[tuple(slice(max(0, q), I.shape[i] - max(0, -q)) for i, q in enumerate(o))]; m = (a >= 0) & (b >= 0); A.append(a[m]); B_.append(b[m]); L.append(np.full(m.sum(), h * np.linalg.norm(o)))
A, B_, L = map(np.concatenate, (A, B_, L)); G = coo_matrix((L, (A, B_)), shape=(len(X),) * 2).tocsr(); D = np.full((len(X), K), 9.)
way = lambda *p: list(zip(p, p[1:])); SEG = {}
for s, k in (("R", -1), ("L", 1)):                                         # both fingers of a claw are bent, the sword has a grip, the hoof a heel
    m = lambda *p: [(k * x, y, zz) for x, y, zz in p]
    SEG["claw" + s] = way(*m((.66, -.34, 1.57), (.76, -.41, 1.57), (.84, -.45, 1.47), (.87, -.45, 1.36), (.83, -.42, 1.21))); SEG["jaw" + s] = way(*m((.70, -.35, 1.44), (.73, -.36, 1.34), (.785, -.39, 1.20))); SEG["sword" + s] = way(*m((.535, .04, 1.01), (.57, 0, .94), (.66, -.13, .74), (.78, -.32, .52), (.88, -.45, .38))); SEG["foot" + s] = way(*m((.52, .0, .17), (.56, -.03, .10), (.60, -.14, .04)))
WIDE = {"chest": [((k * .05, -.08, 1.38), (k * .15, -.05, 1.53)) for k in (-1, 1)], "pelvis": [((k * .03, -.1, 1.07), (k * .20, -.1, 1.07)) for k in (-1, 1)], "spine": [((k * .05, -.1, 1.17), (k * .08, -.1, 1.28)) for k in (-1, 1)]}
for i, b in enumerate(HEAT):
    for seg in SEG.get(b, [J[b]]) + WIDE.get(b, []):
        p, q = (np.array(t, float) for t in seg); t = np.clip((X - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1); r = np.linalg.norm(X - p - t[:, None] * (q - p), axis=1); src = np.nonzero(r < max(1.3 * h, r.min() + 1e-6))[0]; D[:, i] = np.minimum(D[:, i], dijkstra(G, directed=False, indices=src, min_only=True))
D[~np.isfinite(D)] = 9.; lost = D.min(1) > 8; print("cells no bone reaches", lost.sum(), "of", len(X)); I[tuple(np.argwhere(I)[lost].T)] = False
H = np.exp(-(D - D.min(1, keepdims=True)) / SOFT); H /= H.sum(1, keepdims=True); near = distance_transform_edt(~I, return_distances=False, return_indices=True); at = np.clip(np.round((P - lo) / h).astype(int), 0, np.array(I.shape) - 1); W = H[num[tuple(near[:, at[:, 0], at[:, 1], at[:, 2]])]]
e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); deg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)
def soft(X, k, s=.7):
    for _ in range(k): o = np.stack([np.bincount(e[:, 0], c[e[:, 1]], n) + np.bincount(e[:, 1], c[e[:, 0]], n) for c in X.T], 1) / deg[:, None]; X = X + (o - X) * s
    return X
W = soft(W, 40); N = {b: W[:, i].copy() for i, b in enumerate(HEAT)}; x, y, zz = P.T; s_ = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); N["head"] = np.zeros(n)
# horns belong to the head; the neck ends under the mask
up = s_(1.60, 1.70, zz) * (np.abs(x) < .15); horn = (zz > 1.74) * 1.; top = np.maximum(up, horn)
for b in N: N[b] = N[b] * (1 - top)
N["neck"] += up * (1 - horn) * s_(1.74, 1.68, zz); N["head"] += top - up * (1 - horn) * s_(1.74, 1.68, zz)
for b in N:                                                                # a limb belongs to its own side
    if b[-1] in "RL": N[b] = N[b] * (s_(-.03, .03, x) if b[-1] == "L" else s_(.03, -.03, x))
for s, k in (("R", -1), ("L", 1)):                                         # fist and sword are one piece; so are the plates of the hoof
    f = s_(1.045, 1.015, zz - .25 * (np.abs(x) - .525)) * (x * k > .44) * (zz > .3) * (N["sword" + s] + N["lfor" + s] > .5)
    for b in N: N[b] = N[b] * (1 - f)
    N["sword" + s] += f; f = s_(.21, .16, zz) * (x * k > .40) * (N["foot" + s] + N["calf" + s] > .5)
    for b in N: N[b] = N[b] * (1 - f)
    N["foot" + s] += f
names = [b for b in N]; W = soft(np.stack([N[b] for b in names], 1), 12); W = np.maximum(W, 0); W[W < .02] = 0; W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
allb = [b for b in J if b != "root"]; out = np.zeros((5, n, len(allb)), np.float32); ix = {b: i for i, b in enumerate(allb)}
for i, b in enumerate(names): out[0, :, ix[b]] = W[:, i]
O = np.array(ns["FAN_O"]); q = P - O; phi = np.degrees(np.arctan2(q[:, 0], np.maximum(q[:, 2], -.02) + 1e-6)); PH = {b: float(np.degrees(np.arctan2(t[0] - O[0], t[2] - O[2]))) for b, t in ns["FAN"].items()}; od = sorted(PH, key=PH.get); print("fan angles", {b: round(v) for b, v in PH.items()})
pr = np.clip(phi, PH[od[0]], PH[od[-1]])
for i, b in enumerate(od): out[1, :, ix[b]] = np.interp(pr, [PH[c] for c in od], [1. if c == b else 0. for c in od])
for s in "RL":                                                             # the spike at the wrist belongs to the claw, not to the finger that opens
    i, j = ix["jaw" + s], ix["claw" + s]; t = s_(-.30, -.265, y); out[0, :, j] += out[0, :, i] * t; out[0, :, i] *= 1 - t
g = s_(.05, .16, np.linalg.norm(q, axis=1)); out[1] *= g[:, None]; out[1, :, ix["chest"]] += 1 - g
ROW = ns["ROW"]; row = lambda zz: [np.interp(zz, list(ROW[::-1]) + [1.06], [1. if i == j else 0. for j in (3, 2, 1, 0)] + [0.]) for i in range(4)]      # the joint above leads, its neighbour below takes over
belt = s_(1.0, 1.05, zz); mid = [np.array([(ROW[i] + (ROW[i + 1] if i < 3 else .07)) / 2 for i in range(4)])][0]; seg = [np.interp(zz, mid[::-1], [1. if i == j else 0. for j in (3, 2, 1, 0)]) for i in range(4)]; lr = s_(-.10, .10, x)
for i in range(4): out[2, :, ix["a%d" % i]] = seg[i] * (1 - lr) * (1 - belt); out[2, :, ix["b%d" % i]] = seg[i] * lr * (1 - belt); out[3, :, ix["c%d" % i]] = seg[i] * (1 - belt)
out[2, :, ix["pelvis"]] = out[3, :, ix["pelvis"]] = belt
hd = s_(1.52, 1.70, zz - .25 * np.maximum(y - .02, 0)) * np.where(y < -.02, s_(1.56, 1.64, zz), 1); hd = np.maximum(hd, (zz > 1.66) * 1.); out[4, :, ix["head"]] = hd; out[4, :, ix["chest"]] = 1 - hd
np.savez_compressed(d + "/weights.npz", names=np.array(allb), w=out); print("PART weights", {b: int((W[used, i] > .5).sum()) for i, b in enumerate(names)})
