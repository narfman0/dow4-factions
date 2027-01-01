"""Skin weights of the Fourfold -> parts.npy (0 body, 1 sword, 2 wings, 3 cloth, 4 crown and chains) and weights.npz (names, w over the welded places):
    blender -b -P weights.py -- --grid <dir of onepiece.py>;  python weights.py <dir>        (python with scipy)
His limbs stand free, so the way through the flesh settles trunk, arms and legs; what is hard or hangs (pads, crown, sword, wings, cloth) is set by place and colour."""
import sys, os
import numpy as np
h, SOFT = .014, .030
d = next(a for a in reversed(sys.argv) if os.path.isdir(a)); HERE = os.path.dirname(os.path.abspath(__file__)); ns = {}; exec(open(HERE + "/skeleton.py").read(), ns); J, PAR = ns["J"], ns["PAR"]
z = np.load(d + "/mesh.npz"); w = z["weld"]; n = w.max() + 1; P = np.zeros((n, 3)); P[w] = z["v"]; F = w[z["f"]]; lo = P.min(0) - 4 * h; dim = np.ceil((P.max(0) - lo) / h).astype(int) + 5
if "--grid" in sys.argv:                                                  # first half, in Blender: which cells lie inside him
    import openvdb as vdb
    g = vdb.FloatGrid.createLevelSetFromPolygons((P - lo).astype(np.float32), triangles=F.astype(np.uint32), transform=vdb.createLinearTransform(voxelSize=h), halfWidth=3); o = np.zeros(dim, np.float32); g.copyToArray(o); I = o < .3 * h; np.save(d + "/grid.npy", I); print("PART cells", I.sum()); sys.exit()
from scipy.sparse import coo_matrix
sys.path.insert(0, HERE + "/..")
from onepiece import shells
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import distance_transform_edt
x, y, zz = P.T; X_ = np.abs(x); s_ = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
c = np.zeros((n, 3)); k = np.zeros(n)
for i in range(3): np.add.at(c, F[:, i], z["col"]); np.add.at(k, F[:, i], 1)
c /= np.maximum(k, 1)[:, None]; e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); deg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)
def soft(X, k, s=.7):
    one = X.ndim == 1; X = X[:, None] if one else X
    for _ in range(k): o = np.stack([np.bincount(e[:, 0], q[e[:, 1]], n) + np.bincount(e[:, 1], q[e[:, 0]], n) for q in X.T], 1) / deg[:, None]; X = X + (o - X) * s
    return X[:, 0] if one else X
r, g, b = soft(c, 4).T
# ---- what does not bend with the flesh
p_, q_ = (np.array(t, float) for t in J["sword"]); t = np.clip((P - p_) @ (q_ - p_) / ((q_ - p_) @ (q_ - p_)), 0, 1.1); sword = (x < -.50) & (np.linalg.norm(P - p_ - t[:, None] * (q_ - p_), axis=1) < .15) & (y < -.055 - .9 * (zz - .90).clip(0)) & (zz < .925)
wing = ((y > .262) & (X_ > .17) & (zz > .55)) | ((y > .25 + .25 * (.17 - X_).clip(0)) & (zz > 1.15) & (X_ > .05))
red = (r > 1.9 * g) & (r > .10) & (b < .9 * r + .02)
front = (zz < .985) & (X_ < .175) & (y < np.where(zz > .62, -.075, .06)) & (((zz < .60) & (X_ < .115)) | red | (X_ < .065)); back = (y > .125) & (zz < .99) & (X_ < .40) & (red | (y > .155) | (zz < .30)); side = (zz < 1.0) & (x > .20) & (x < .56) & red & (y < .16) & (y > -.15)
cloth = (front | back | side) & ~wing; chain = (y > .17) & (y < .27) & (X_ > .235) & (X_ < .40) & (zz > .97) & (zz < 1.355) & ~wing
crown = (zz > 1.545) & (y > .035) & (X_ < .37) & ~wing
# ---- the way from each bone to each cell, only through his flesh
HEAT = ["pelvis", "spine", "chest"] + [q + s for s in "RL" for q in ("uarm", "farm", "hand", "thigh", "calf", "foot")] + ["fingL", "thumbL"]; I = np.load(d + "/grid.npy"); num = np.full(I.shape, -1); num[I] = np.arange(I.sum()); X = np.argwhere(I) * h + lo; A, B_, L = [], [], []
for o in [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) > (0, 0, 0)]:
    a = num[tuple(slice(max(0, -q), I.shape[i] - max(0, q)) for i, q in enumerate(o))]; b_ = num[tuple(slice(max(0, q), I.shape[i] - max(0, -q)) for i, q in enumerate(o))]; m = (a >= 0) & (b_ >= 0); A.append(a[m]); B_.append(b_[m]); L.append(np.full(m.sum(), h * np.linalg.norm(o)))
A, B_, L = map(np.concatenate, (A, B_, L)); G = coo_matrix((L, (A, B_)), shape=(len(X),) * 2).tocsr(); D = np.full((len(X), len(HEAT)), 9.)
WIDE = {"chest": [((q * .20, .06, 1.24), (q * .24, .07, 1.46)) for q in (-1, 1)], "spine": [((q * .14, .04, 1.08), (q * .17, .05, 1.22)) for q in (-1, 1)], "pelvis": [((q * .15, .05, .99), (q * .15, .05, 1.06)) for q in (-1, 1)]}
for i, q in enumerate(HEAT):
  for seg in [J[q]] + WIDE.get(q, []):
    p, t_ = (np.array(t, float) for t in seg); t = np.clip((X - p) @ (t_ - p) / ((t_ - p) @ (t_ - p)), 0, 1); rr = np.linalg.norm(X - p - t[:, None] * (t_ - p), axis=1); src = np.nonzero(rr < max(1.3 * h, rr.min() + 1e-6))[0]; D[:, i] = np.minimum(D[:, i], dijkstra(G, directed=False, indices=src, min_only=True))
H = np.exp(-(D - D.min(1, keepdims=True)) / SOFT); H /= H.sum(1, keepdims=True); near = distance_transform_edt(~I, return_distances=False, return_indices=True); at = np.clip(np.round((P - lo) / h).astype(int), 0, np.array(I.shape) - 1); W = soft(H[num[tuple(near[:, at[:, 0], at[:, 1], at[:, 2]])]], 24)
N = {q: W[:, i].copy() for i, q in enumerate(HEAT)}
for q in J: N.setdefault(q, np.zeros(n))
for q in list(N):                                                         # a limb belongs to its own side
    if q[:-1] in ("uarm", "farm", "hand", "thigh", "calf", "foot"): N[q] *= s_(-.02, .02, x if q[-1] == "L" else -x)
for s in "RL":                                                            # thighs end under the hips, arms at the shoulder
    k_ = N["thigh" + s] * s_(.86, .99, zz); N["thigh" + s] -= k_; N["pelvis"] += k_; k_ = N["uarm" + s] * s_(.31, .25, X_); N["uarm" + s] -= k_; N["chest"] += k_
def lay(q, m, one=False):
    """bone q takes the share m of every place, the others give way"""
    for b_ in N: N[b_] = N[b_] * (1 - m)
    N[q] = N[q] + m
for s, k_ in (("R", -1), ("L", 1)): lay("pad" + s, s_(1.350, 1.385, zz + .10 * (.44 - k_ * x).clip(0, .2) - .03) * s_(.22, .275, k_ * x) * (1 - wing) * (~crown | (X_ > .25)))
lay("chest", soft(crown * 1., 3) * (X_ < .30)); lay("chest", chain * 1.)
head = s_(.20, .17, X_) * s_(.075, .01, y) * s_(1.435, 1.50, zz + .55 * (-.10 - y).clip(0, .12)) * (1 - crown); lay("head", head * s_(1.47, 1.53, zz)); lay("neck", head * s_(1.53, 1.47, zz) * (1 - s_(1.47, 1.53, zz)))
# ---- wings: along the arm, then by the way each place lies round the wrist
for s, k_ in (("R", -1), ("L", 1)):
    a, b_ = (np.array(t, float) for t in J["wing1" + s]); t = (P - a) @ (b_ - a) / ((b_ - a) @ (b_ - a)); m = soft((wing & (k_ * x > .0)) * 1., 6) * s_(.02, .20, t + .8 * (X_ - .22).clip(0)); q = P - b_; ang = np.degrees(np.arctan2(q[:, 2], k_ * q[:, 0]))       # 0 = straight out, -90 = down
    far = s_(.03, .16, np.hypot(q[:, 0], q[:, 2])); fan = np.where(ang < -140, -140, np.where(ang > 60, -140, ang)); f2 = s_(-112, -62, fan) * far; f2 = np.maximum(f2, s_(.02, .12, k_ * q[:, 0]) * far * (q[:, 2] > -.05)); mid = 4 * f2 * (1 - f2) * .8
    lay("wing1" + s, m); share = N["wing1" + s] * (m > 0); N["wing1" + s] -= share; N["wing1" + s] += share * (1 - f2) * (1 - mid); N["wingm" + s] += share * mid; N["wing2" + s] += share * f2 * (1 - mid)
# ---- cloth is a skin of its own (recipe.py), else the legs it touches tear it: by height only, nothing of the legs
fm = lambda m: m[F].mean(1) > .5; cf = fm(cloth & ~sword); lab = np.full(len(F), -1); lab[cf] = shells(F[cf], n); big = np.isin(lab, np.nonzero(np.bincount(lab[cf]) > 4000)[0]) & cf; cf = big; Wc = np.zeros((n, len(J))); at = list(J).index
for m, q, top, mid in ((front, "tabF", .985, .60), (side & ~back, "tabS", .96, .64), (back, "tabB", .985, .60)):
    m = m & cloth; k_ = s_(top, top - .12, zz); f = s_(mid + .10, mid - .10, zz); Wc[m] = 0; Wc[m, at("pelvis")] = (1 - k_)[m]; Wc[m, at(q + "1")] = (k_ * (1 - f))[m]; Wc[m, at(q + "2")] = (k_ * f)[m]
ec = np.unique(np.sort(np.concatenate([F[cf][:, [0, 1]], F[cf][:, [1, 2]], F[cf][:, [2, 0]]]), 1), axis=0); dc = np.bincount(ec.ravel(), minlength=n); empty = Wc.sum(1) < .5
for _ in range(20): o = np.stack([np.bincount(ec[:, 0], q[ec[:, 1]], n) + np.bincount(ec[:, 1], q[ec[:, 0]], n) for q in Wc.T], 1); Wc = np.where((dc > 0)[:, None], o / np.maximum(o.sum(1, keepdims=True), 1e-9), Wc)
W = soft(np.stack([N[q] for q in J], 1), 8); names = list(J); i = names.index("sword"); W[sword] = 0; W[sword, i] = 1
fist = (x < -.50) & (zz < .965) & (zz > .76) & ~sword & (y < .1) & (X_ < .78); W[fist] = 0; W[fist, names.index("handR")] = 1
W = np.maximum(W, 0); W[W < .02] = 0; W /= np.maximum(W.sum(1, keepdims=True), 1e-9); part = np.zeros(len(F), int); part[fm(sword)] = 1; part[fm(wing)] = 2; part[fm(crown | chain)] = 4; part[cf] = 3
# ---- what takes the army's colours: dark plates the first, gold edges the third. The gods' parts, crown, skin, claws and cloth keep theirs. And what glows
mx, mn = np.stack([r, g, b]).max(0), np.stack([r, g, b]).min(0); sat = (mx - mn) / np.maximum(mx, .02); got = lambda *q: sum(W[:, names.index(a)] for a in q); gods = np.clip(got("sword", "handR", "uarmR", "uarmL", "farmL", "handL", "fingL", "thumbL", "wing1R", "wingmR", "wing2R", "wing1L", "wingmL", "wing2L", "head"), 0, 1)
ours = (1 - gods) * (1 - soft(crown * 1., 2)) * (1 - np.clip(soft((cloth & red) * 1., 2), 0, 1)) * (1 - s_(.11, .07, zz) * s_(-.20, -.24, y)); gold = s_(1.35, 1.75, r / np.maximum(b, .01)) * s_(1.05, 1.18, r / np.maximum(g, .01)) * s_(.30, .44, mx); pale = s_(.26, .34, mx) * s_(.40, .25, sat); green = s_(1.0, 1.1, g / np.maximum(r, .01)) * s_(.2, .35, sat)
gold = gold * ours * (1 - green); dark = (1 - gold) * ours * (1 - pale) * (1 - green) * np.maximum(s_(.62, .42, sat), s_(1.02, 1.12, g / np.maximum(b, .01)) * s_(.40, .52, g / np.maximum(r, .01)))                            # bronze in the shade is plate too, red cloth is not
hot = np.clip(s_(.45, .70, r) * s_(1.5, 2.2, r / np.maximum(b, .01)) * sword + s_(.40, .65, r) * s_(2.2, 3., r / np.maximum(g, .01)) * got("uarmR", "handR"), 0, 1); masks = dict(z0=soft(dark, 3), z2=soft(gold, 1), hot=soft(hot, 1))
np.save(d + "/parts.npy", part); np.savez(d + "/weights.npz", names=np.array(names), w=W.astype(np.float32), wc=Wc.astype(np.float32), col=c.astype(np.float32), **{k: v.astype(np.float32) for k, v in masks.items()}); print("PART weights", {q: int((W[:, j] > .5).sum()) for j, q in enumerate(names)}, "parts", np.bincount(part))
