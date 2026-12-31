"""Skin weights of the giant's body -> weights.npz (names, w over the welded places):
    blender -b -P weights.py -- --grid <dir of onepiece.py>;  python weights.py <dir>        (python with scipy)
The way from bone to skin through the flesh (Blender's bone heat gives up on this surface), smoothed; then by place what that cannot know: head, belly halves, slime, fist."""
import sys, os
import numpy as np
h, SOFT = .016, .035
d = next(a for a in reversed(sys.argv) if os.path.isdir(a)); ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "skeleton.py")).read(), ns); J, PAR = ns["J"], ns["PAR"]
z = np.load(d + "/mesh.npz"); part = np.load(d + "/parts.npy"); w = z["weld"]; n = w.max() + 1; P = np.zeros((n, 3)); P[w] = z["v"]; A_ = w[z["f"]]; F = A_[part == 0]
HEAT = [b for b in J if b in ("pelvis", "spine", "chest", "neck", "head") or b[:-1] in ("uarm", "farm", "hand", "fing", "thigh", "calf", "foot", "thumb")]; K = len(HEAT)
used = np.unique(F); lo = P[used].min(0) - 4 * h; dim = np.ceil((P[used].max(0) - lo) / h).astype(int) + 5
if "--grid" in sys.argv:                                                  # first half, in Blender: which cells lie inside him
    import openvdb as vdb
    g = vdb.FloatGrid.createLevelSetFromPolygons((P - lo).astype(np.float32), triangles=A_.astype(np.uint32), transform=vdb.createLinearTransform(voxelSize=h), halfWidth=3); o = np.zeros(dim, np.float32); g.copyToArray(o); I = o < .3 * h; c = np.round((P[A_[part != 0]].mean(1) - lo) / h).astype(int)      # the whole model is closed, the body without its bells is not
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for k in (-1, 0, 1): I[tuple((c + (i, j, k)).T)] = False
    np.save(d + "/grid.npy", I); print("PART cells", I.sum()); sys.exit()
# second half, with scipy: the way from each bone to each cell, only through his flesh; the nearer bone holds the cell, neighbours share softly
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import distance_transform_edt, maximum_filter
I = np.load(d + "/grid.npy"); num = np.full(I.shape, -1); num[I] = np.arange(I.sum()); X = np.argwhere(I) * h + lo; A, B_, L = [], [], []
for o in [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) > (0, 0, 0)]:
    a = num[tuple(slice(max(0, -q), I.shape[i] - max(0, q)) for i, q in enumerate(o))]; b = num[tuple(slice(max(0, q), I.shape[i] - max(0, -q)) for i, q in enumerate(o))]; m = (a >= 0) & (b >= 0); A.append(a[m]); B_.append(b[m]); L.append(np.full(m.sum(), h * np.linalg.norm(o)))
A, B_, L = map(np.concatenate, (A, B_, L)); G = coo_matrix((L, (A, B_)), shape=(len(X),) * 2).tocsr(); D = np.full((len(X), K), 9.)
WIDE = {"chest": [((k * .27, .08, 1.38), (k * .33, .08, 1.62)) for k in (-1, 1)], "spine": [((k * .33, .06, 1.06), (k * .29, .08, 1.34)) for k in (-1, 1)], "pelvis": [((k * .20, .16, .86), (k * .24, .14, 1.0)) for k in (-1, 1)]}      # the trunk is thick: its bones hold the flanks too, not the arms
for i, b in enumerate(HEAT):
  for seg in [J[b]] + WIDE.get(b, []):
    p, q = (np.array(t, float) for t in seg); t = np.clip((X - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1); r = np.linalg.norm(X - p - t[:, None] * (q - p), axis=1); src = np.nonzero(r < max(1.3 * h, r.min() + 1e-6))[0]; D[:, i] = np.minimum(D[:, i], dijkstra(G, directed=False, indices=src, min_only=True))
H = np.exp(-(D - D.min(1, keepdims=True)) / SOFT); H /= H.sum(1, keepdims=True); near = distance_transform_edt(~I, return_distances=False, return_indices=True); at = np.clip(np.round((P - lo) / h).astype(int), 0, np.array(I.shape) - 1); W = H[num[tuple(near[:, at[:, 0], at[:, 1], at[:, 2]])]]
e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); deg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)
def soft(X, k, s=.7):
    for _ in range(k): o = np.stack([np.bincount(e[:, 0], c[e[:, 1]], n) + np.bincount(e[:, 1], c[e[:, 0]], n) for c in X.T], 1) / deg[:, None]; X = X + (o - X) * s
    return X
W = soft(W, 30); N = {b: W[:, i].copy() for i, b in enumerate(HEAT)}; x, y, zz = P.T; s_ = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
# thighs end under the hips, arms at the shoulder: the growth on his back stays with the chest
for s in "RL":
    k = N["thigh" + s] * s_(.84, 1.02, zz); N["thigh" + s] -= k; N["pelvis"] += k * s_(1.12, .96, zz); N["spine"] += k * s_(.96, 1.12, zz)
    k = N["uarm" + s] * s_(.50, .32, np.abs(x) + .10 * s_(1.5, 1.3, zz)); N["uarm" + s] -= k; N["chest"] += k
# head: the hood with its face and beard, in front of the growth on his back
hood = s_(.17, .10, np.abs(x)) * s_(.10, -.02, y + .5 * (zz - 1.72).clip(0) * -1) * s_(1.52, 1.66, zz + .4 * (-.14 - y).clip(0)); top = s_(1.86, 1.92, zz) * s_(.27, .20, np.abs(x)) * s_(.10, 0, y); hood = np.maximum(hood, top)
arms = sum(N[b + s] for b in ("uarm", "farm", "hand", "fing") for s in "RL") + N["thumbL"]; old = N["head"] + N["neck"]; N["chest"] += old * (1 - hood); lose = 1 - hood; keep = {b: N[b] for b in N}
for b in N: N[b] = N[b] * lose if b not in ("head", "neck") else N[b] * 0
N["head"] = hood * s_(1.60, 1.76, zz + .3 * (-.1 - y).clip(0)); N["neck"] = hood - N["head"]
# belly: both halves beside the wound, most in front, nothing at the back; the slime below
trunk = N["pelvis"] + N["spine"] + N["chest"]; belly = s_(.10, -.18, y) * s_(1.46, 1.16, zz) * s_(.60, .78, zz) * .85; legs = sum(N[b + s] for b in ("thigh",) for s in "RL"); front = s_(-.10, -.22, y) * s_(.62, .74, zz); 
for b in ("pelvis", "spine", "chest"): N[b] = N[b] * (1 - belly)
take = legs * front * .9
for s in "RL": N["thigh" + s] = N["thigh" + s] * (1 - front * .9)
g = trunk * belly + take; side = s_(-.05, .05, x); N["gutL"], N["gutR"] = g * side, g * (1 - side)
drip = s_(.74, .66, zz) * s_(.24, .18, np.abs(x)) * s_(-.15, -.22, y); 
for b in N: N[b] = N[b] * (1 - drip)
N["guts"] = drip
# a limb belongs to its own side
for b in list(N):
    if b[:-1] in ("uarm", "farm", "hand", "fing", "thigh", "calf", "foot"): N[b] = N[b] * (s_(-.03, .03, x) if b[-1] == "L" else s_(.03, -.03, x))
# the fist round the grip is one piece with it
fist = s_(.98, .93, zz) * (x < -.65) * (y < .2); 
for b in ("fingR", "handR", "farmR"): N[b] = N[b] * (1 - fist)
N["handR"] += fist * (1 - sum(N[b] for b in N))
thin = maximum_filter(distance_transform_edt(I), 5)[tuple(at.T)] < 2.1                 # threads: no flesh of any depth near
names = [b for b in N]; W = soft(np.stack([N[b] for b in names], 1), 14); W = np.maximum(W, 0); W[W < .02] = 0; W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
np.savez(d + "/weights.npz", names=np.array(names), thin=thin, w=W.astype(np.float32)); print("PART weights", {b: int((W[used, i] > .5).sum()) for i, b in enumerate(names)})
