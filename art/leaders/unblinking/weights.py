"""Skin weights of the sorcerer's body -> weights.npz (names, w over the welded places):
    blender -b -P weights.py -- --grid <dir of onepiece.py>;  python weights.py <dir>        (python with scipy)
As bell_giant/weights.py: the way from bone to skin through flesh, here also along the cloth, which is a thin wall of its own; each strip of cloth has a line of its own to start from (SEED).
Then by place: how the wings bend, and the fist with what it holds."""
import sys, os
import numpy as np
h, SOFT = .010, .022
d = next(a for a in reversed(sys.argv) if os.path.isdir(a)); ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "skeleton.py")).read(), ns); J, PAR = ns["J"], ns["PAR"]
z = np.load(d + "/mesh.npz"); part = np.load(d + "/parts.npy"); w = z["weld"]; n = w.max() + 1; P = np.zeros((n, 3)); P[w] = z["v"]; A_ = w[z["f"]]; F = A_[part == 0]
NAMES = [b for b in J if b not in ("root", "staff", "ring1", "ring2")]; K = len(NAMES); used = np.unique(F); lo = P.min(0) - 4 * h; dim = np.ceil((P.max(0) - lo) / h).astype(int) + 5
if "--grid" in sys.argv:                                                  # first half, in Blender: which cells lie inside him
    import openvdb as vdb
    g = vdb.FloatGrid.createLevelSetFromPolygons((P - lo).astype(np.float32), triangles=A_.astype(np.uint32), transform=vdb.createLinearTransform(voxelSize=h), halfWidth=3); o = np.zeros(dim, np.float32); g.copyToArray(o); I = o < .75 * h      # thin cloth and feathers count as inside
    c = np.round((P[A_[part != 0]].mean(1) - lo) / h).astype(int); I[tuple(c.T)] = False; np.save(d + "/grid.npy", I); print("PART cells", I.sum()); sys.exit()
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import distance_transform_edt
I = np.load(d + "/grid.npy"); num = np.full(I.shape, -1); num[I] = np.arange(I.sum()); X = np.argwhere(I) * h + lo; A, B_, L = [], [], []
for o in [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) > (0, 0, 0)]:
    a = num[tuple(slice(max(0, -q), I.shape[i] - max(0, q)) for i, q in enumerate(o))]; b = num[tuple(slice(max(0, q), I.shape[i] - max(0, -q)) for i, q in enumerate(o))]; m = (a >= 0) & (b >= 0); A.append(a[m]); B_.append(b[m]); L.append(np.full(m.sum(), h * np.linalg.norm(o)))
A, B_, L = map(np.concatenate, (A, B_, L)); G = coo_matrix((L, (A, B_)), shape=(len(X),) * 2).tocsr(); D = np.full((len(X), K), 9.)
# lines each bone holds besides itself: the trunk is thick, and cloth hangs beside its bone
SEED = {"chest": [((k * .14, .03, 1.40), (k * .16, .03, 1.52)) for k in (-1, 1)] + [((-.20, .05, 1.55), (.20, -.02, 1.55)), ((0, -.1, 1.35), (0, -.12, 1.48))], "spine": [((k * .08, 0, 1.14), (k * .09, 0, 1.25)) for k in (-1, 1)], "pelvis": [((k * .13, 0, 1.0), (k * .11, 0, 1.08)) for k in (-1, 1)] + [((-.1, .10, 1.0), (.1, .10, 1.0))],
        "head": [((.10, -.38, 1.70), (.11, -.41, 1.56))], "foot": [((.24, -.06, .08), (.22, .03, .05)), ((.27, -.1, .06), (.44, -.14, .06)), ((.27, -.1, .06), (.25, -.24, .05))],
        "sk": [((.255, -.20, .80), (.30, -.24, .45)), ((.29, -.02, .72), (.39, -.03, .42)), ((.27, .06, .72), (.33, .10, .45)), ((.25, -.10, .84), (.35, -.16, .42))], "skB": [((.20, .12, .80), (.22, .22, .50)), ((.14, .17, .80), (.11, .28, .45))],
        "tail1": [((-.03, .17, .85), (-.02, .29, .55)), ((.08, .16, .85), (.12, .27, .55))], "tail2": [((-.01, .31, .50), (.02, .37, .25)), ((.12, .28, .50), (.13, .35, .28))], "str": [((.10, -.14, .9), (.11, -.14, .45)), ((.14, -.16, .42), (.16, -.17, .25))], "sto": [((.20, -.08, 1.35), (.22, -.10, 1.0))]}
def seeds(b):
    r = [J[b]] if not b.startswith(("sk", "tail", "str", "sto")) else []; q = b[:-1] if b[-1] in "RL" else b
    for s in SEED.get(q, []): r.append(s if b == q else [tuple(t * ((-1 if b[-1] == "R" else 1) if i == 0 else 1) for i, t in enumerate(p)) for p in s])
    return r
for i, b in enumerate(NAMES):
    src = []
    for seg in seeds(b): p, q = (np.array(t, float) for t in seg); t = np.clip((X - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1); r = np.linalg.norm(X - p - t[:, None] * (q - p), axis=1); near = .05 if b.startswith(("sk", "tail", "str", "sto")) else 0; \
        src += [np.nonzero(r < max(1.3 * h, r.min() + 1e-6))[0]] if not near else [np.unique(np.concatenate([np.nonzero((np.abs(t - u) < .03) & (r < r[np.abs(t - u) < .03].min() + .6 * h))[0] for u in np.linspace(.02, .98, 24) if (np.abs(t - u) < .03).any() and r[np.abs(t - u) < .03].min() < near] or [np.zeros(0, int)]))]
    D[:, i] = dijkstra(G, directed=False, indices=np.unique(np.concatenate(src)), min_only=True)
D = np.minimum(D, 9.); print("PART cells no bone reaches", (D.min(1) > 8).sum())
H = np.exp(-(D - D.min(1, keepdims=True)) / SOFT); H /= H.sum(1, keepdims=True); near = distance_transform_edt(~I, return_distances=False, return_indices=True); at = np.clip(np.round((P - lo) / h).astype(int), 0, np.array(I.shape) - 1); W = H[num[tuple(near[:, at[:, 0], at[:, 1], at[:, 2]])]]
e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); deg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)
def soft(X, k, s=.7):
    for _ in range(k): o = np.stack([np.bincount(e[:, 0], c[e[:, 1]], n) + np.bincount(e[:, 1], c[e[:, 0]], n) for c in X.T], 1) / deg[:, None]; X = X + (o - X) * s
    return X
W = soft(W, 24); N = {b: W[:, i].copy() for i, b in enumerate(NAMES)}; x, y, zz = P.T; s_ = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
def give(src, to, share):
    for b in src: k = N[b] * share; N[b] = N[b] - k; N[to] = N[to] + k
for s, k in (("R", -1), ("L", 1)):                                                 # a limb belongs to its own side
    for b in ("thigh", "shin", "shank", "foot", "uarm", "farm", "sk", "str", "sto"): m = x * k < -.02; N["pelvis"][m] += N[b + s][m]; N[b + s][m] = 0
# wings: one sheet of feathers; it bends at the wrist and again above the long feathers, softly
for s, k in (("R", -1), ("L", 1)):
    g = sum(N[b + s] for b in ("wingA", "wingB", "wingC")); X_ = x * k; u = X_ + .55 * (zz - 1.45).clip(-.4, 0); b = s_(.30, .62, u); c = s_(1.16, .72, zz + .15 * (X_ - .7)); N["wingA" + s], N["wingB" + s], N["wingC" + s] = g * (1 - b) * (1 - .6 * c), g * b * (1 - c), g * c * (b + .6 * (1 - b))
# legs: no thigh above the hips; cloth begins under the belt
legs = [b + s for b in ("thigh",) for s in "RL"]; give(legs, "pelvis", s_(.90, 1.02, zz)); give([b for b in NAMES if b.startswith(("sk", "tail", "tab", "str"))], "pelvis", s_(.80, .98, zz))
# the fist holds the staff: one piece with it
fist = s_(.095, .075, np.linalg.norm(P - np.array((-.600, -.205, 1.285)), axis=1)); [N.__setitem__(b, N[b] * (1 - fist)) for b in NAMES]; N["handR"] += fist
W = soft(np.stack([N[b] for b in NAMES], 1), 10); W = np.maximum(W, 0); W[W < .02] = 0; W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
np.savez(d + "/weights.npz", names=np.array(NAMES), w=W.astype(np.float32)); print("PART weights", {b: int((W[used, i] > .5).sum()) for i, b in enumerate(NAMES)})
b = np.argmax(W, 1); np.save(d + "/owner.npy", b)
