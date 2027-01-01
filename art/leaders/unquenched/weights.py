"""Skin weights of The Unquenched -> weights.npz (names, w over the welded places):
    blender -b -P weights.py -- --grid <dir of onepiece.py>;  python weights.py <dir>        (python with scipy)
Body and limbs by the way through the flesh (as bell_giant/weights.py); wings, head, jaw, shoulder plates, cloth and weapons by place."""
import sys, os
import numpy as np
h, SOFT = .014, .030
d = next(a for a in reversed(sys.argv) if os.path.isdir(a)); ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "skeleton.py")).read(), ns); J, PAR = ns["J"], ns["PAR"]
z = np.load(d + "/mesh.npz"); w = z["weld"]; n = w.max() + 1; P = np.zeros((n, 3)); P[w] = z["v"]; F = w[z["f"]]
HEAT = [b for b in J if b in ("pelvis", "spine", "chest", "handR") or b[:-1] in ("uarm", "farm", "thigh", "calf", "foot")]; K = len(HEAT); lo = P.min(0) - 4 * h; dim = np.ceil((P.max(0) - lo) / h).astype(int) + 5
if "--grid" in sys.argv:                                                  # first half, in Blender: which cells lie inside him
    import openvdb as vdb
    g = vdb.FloatGrid.createLevelSetFromPolygons((P - lo).astype(np.float32), triangles=F.astype(np.uint32), transform=vdb.createLinearTransform(voxelSize=h), halfWidth=3); o = np.zeros(dim, np.float32); g.copyToArray(o); I = o < .3 * h
    np.save(d + "/grid.npy", I); print("PART cells", I.sum()); sys.exit()
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import distance_transform_edt
x, y, zz = P.T; X_ = np.abs(x); s_ = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
I = np.load(d + "/grid.npy"); num = np.full(I.shape, -1); num[I] = np.arange(I.sum()); X = np.argwhere(I) * h + lo; A, B_, L = [], [], []
for o in [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) > (0, 0, 0)]:
    a = num[tuple(slice(max(0, -q), I.shape[i] - max(0, q)) for i, q in enumerate(o))]; b = num[tuple(slice(max(0, q), I.shape[i] - max(0, -q)) for i, q in enumerate(o))]; m = (a >= 0) & (b >= 0); A.append(a[m]); B_.append(b[m]); L.append(np.full(m.sum(), h * np.linalg.norm(o)))
A, B_, L = map(np.concatenate, (A, B_, L)); G = coo_matrix((L, (A, B_)), shape=(len(X),) * 2).tocsr(); D = np.full((len(X), K), 9.)
WIDE = {"chest": [((k * .16, .04, 1.34), (k * .26, .02, 1.50)) for k in (-1, 1)] + [((-.15, -.20, 1.3), (.15, -.20, 1.3))], "spine": [((k * .14, .04, 1.10), (k * .14, .04, 1.24)) for k in (-1, 1)], "pelvis": [((-.20, .04, .98), (.20, .04, .98))]}      # the trunk is broad: its bones hold the flanks too, not the arms
for i, b in enumerate(HEAT):
    for seg in [J[b]] + WIDE.get(b, []):
        p, q = (np.array(t, float) for t in seg); t = np.clip((X - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1); r = np.linalg.norm(X - p - t[:, None] * (q - p), axis=1); src = np.nonzero(r < max(1.3 * h, r.min() + 1e-6))[0]; D[:, i] = np.minimum(D[:, i], dijkstra(G, directed=False, indices=src, min_only=True))
H = np.exp(-(D - D.min(1, keepdims=True)) / SOFT); H /= H.sum(1, keepdims=True); near = distance_transform_edt(~I, return_distances=False, return_indices=True); at = np.clip(np.round((P - lo) / h).astype(int), 0, np.array(I.shape) - 1); W = H[num[tuple(near[:, at[:, 0], at[:, 1], at[:, 2]])]]
e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); deg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)
def soft(X, k, s=.7):
    X = X if X.ndim > 1 else X[:, None]
    for _ in range(k): o = np.stack([np.bincount(e[:, 0], c[e[:, 1]], n) + np.bincount(e[:, 1], c[e[:, 0]], n) for c in X.T], 1) / deg[:, None]; X = X + (o - X) * s
    return X
W = soft(W, 24); N = {b: W[:, i].copy() for i, b in enumerate(HEAT)}
def take(mask, **to):
    """a share of every place goes over to other bones"""
    for b in N: N[b] = N[b] * (1 - mask)
    for b, v in to.items(): N[b] = N.get(b, np.zeros(n)) + mask * v
for s in "RL":                                                             # a limb belongs to its own side
    for b in ("uarm", "farm", "thigh", "calf", "foot"): N[b + s] = N[b + s] * (s_(-.02, .02, x) if s == "L" else s_(.02, -.02, x))
# colour: bare skin is red, plates are iron and bronze
col = np.zeros((n, 3)); [np.add.at(col, F[:, i], z["col"]) for i in range(3)]; col /= np.maximum(np.bincount(F.ravel(), minlength=n), 1)[:, None]; cs = soft(col, 5); skin = s_(1.75, 2.3, cs[:, 0] / np.maximum(cs[:, 1], .01))
for s, k in (("R", -1), ("L", 1)):
    me = k * x > 0
    plate = np.maximum(s_(1.43, 1.47, zz), s_(1.27, 1.31, zz) * (1 - skin)) * s_(.215, .25, X_ + .0 * zz) * (y < .158) * (y > -.20) * (zz < 1.67) * me
    hang = (X_ > .22) & (X_ < .34) & (zz > 1.0) & (zz < 1.34) & (y > .07) & (skin < .5) & me                        # the chains under the plates
    take(soft(np.maximum(plate, hang), 2)[:, 0], **{"pad" + s: 1.})
# head: in front of and above a slanting line through the neck
t = (zz - 1.49) - (y + .17) * 1.15; ok = np.where(X_ > .20, (zz > 1.64) & (y < .0) | (y < -.195) & (zz > 1.44), (y < .05) & ((zz > 1.475) | (y < -.285) & (zz > 1.43))); m = s_(-.05, .02, t) * ok; hd = s_(.01, .07, t)
jw = s_(1.605, 1.585, zz) * s_(-.15, -.19, y) * s_(.085, .07, X_) * hd; take(m, head=hd * (1 - jw), neck=1 - hd, jaw=jw)
# cloth in front (with the buckle's strap and its chains) and behind
f = np.maximum(s_(.115, .09, X_) * s_(-.155, -.18, y) * s_(1.0, .90, zz), (X_ < .112) & (y < -.145) & (zz < .72)); a = s_(.78, .62, zz); take(f, clF=1 - a, clF2=a)
f = s_(.20, .17, X_) * s_(.075, .095, y) * s_(1.0, .88, zz) * (1 - skin); f = np.maximum(f, (X_ < .17) & (zz < .78) & (y > .05) & (y < .16) & ((skin < .6) | (X_ < .105))); a = s_(.80, .64, zz); take(f, clB=1 - a, clB2=a)
# weapons: the axe with all of his fist, the cleaver with all of the forearm
ax = np.maximum(s_(.965, .925, zz - .35 * (x + .59)) * (x < -.42) * (zz > .29), (x < -.37) * (x > -.60) * (y > .055) * (zz < 1.06) * (zz > .86)) * (x < -.40) * (y < .25); take(ax, handR=1.)
cl = s_(1.20, 1.13, zz - .5 * (x - .5)) * (x > .41) * (zz < 1.3) * (y < .16) * np.where(zz > 1.0, 1., (x > .46) & (zz > .29)); take(cl * s_(.38, .44, x), farmL=1.)
# wings: each place hangs between the two nearest fingers (or the arm)
def way(Q):
    Q = np.array(Q); r = np.full(n, 9.)
    for p, q in zip(Q, Q[1:]): u = np.clip((PX - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1); r = np.minimum(r, np.linalg.norm(PX - p - u[:, None] * (q - p), axis=1))
    return r
PX = np.stack([X_, y, zz], 1); R = np.stack([way(Q) for Q in [ns["ARM"]] + ns["FINS"]], 1); V = 1 / np.maximum(R - .022, .004) ** 1.5; o = np.argsort(R, 1); far = np.ones_like(V, bool); np.put_along_axis(far, o[:, :2], False, 1); V[far] = 0; V /= V.sum(1, keepdims=True)
c0 = s_(.10, .03, np.linalg.norm(PX - ns["CLAW"], axis=1)); V = V * (1 - c0[:, None]); V[:, 0] += c0                     # the knot at the claw stays with the arm
wg = np.where(zz > 1.38, s_(.145, .160, y) * s_(.125, .18, X_), s_(.185, .20, y) * s_(.20, .24, X_)) * (zz > 1.0); V = soft(V, 6)
for s, k in (("R", -1), ("L", 1)): take(wg * (k * x > 0), **{"wing" + s: V[:, 0], "fin1" + s: V[:, 1], "fin2" + s: V[:, 2], "fin3" + s: V[:, 3]})
names = list(N); W = soft(np.stack([N[b] for b in names], 1), 8); W = np.maximum(W, 0); W[W < .02] = 0
top = np.argsort(-W, 1)[:, :4]; keep = np.zeros_like(W, bool); np.put_along_axis(keep, top, True, 1); W[~keep] = 0; W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
np.savez(d + "/weights.npz", names=np.array(names), skin=skin.astype(np.float32), w=W.astype(np.float32)); print("PART weights", {b: int((W[:, i] > .5).sum()) for i, b in enumerate(names)})
