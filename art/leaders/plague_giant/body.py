"""The kit's body made whole:  blender -b -P body.py -- <fit.npz of poses.py> <out.npz> [voxel]

His left leg is torn in every pose of the kit. So: arms out of the way with the motions poses.py found, both bodies (as it is, mirrored) as distance fields, the mirrored
one for the left half below the ribs, one new closed surface; then arms into the pose our skeleton rests in. Weights go along, from motions to the bones of skeleton.py."""
import sys, os
import numpy as np, openvdb as vdb
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]; z = np.load(a[0]); H = float(a[2]) if len(a) > 2 else 2.2
F, A, W = z["f"], z["p_walking1"].copy(), z["w"]; K = W.shape[1]; X0 = -10.0
ed = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); dg = np.maximum(np.bincount(ed.ravel(), minlength=len(A)), 1)[:, None]
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
ARM = {"R": dict(sh=(-150, -185, 412), el=(-188, -216, 319), wr=(-212, -288, 252), up=(21,), fo=(4,), ha=(27, 10), soft=(25,)), "L": dict(sh=(139, -202, 396), el=(168, -164, 305), wr=(196, -127, 206), up=(9,), fo=(20,), ha=(2,), soft=())}


# the fit hands some of the flank to the forearm that hangs beside it: forearm and hand mix with the upper arm only, and an arm ends at its armpit
for q in ARM.values():
    fo, up, sf = list(q["fo"] + q["ha"]), list(q["up"]), list(q["soft"]); out = [b for b in range(K) if b not in fo + up + sf]; lower, trunk = W[:, fo].sum(1), W[:, out].sum(1); sh, el, wr = (np.array(q[k], float) for k in ("sh", "el", "wr"))
    def off(p, a, b): t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 2.6 if b is wr else 1); return np.linalg.norm(p - a - t[:, None] * (b - a), axis=1)
    own = (lower + W[:, up].sum(1) > trunk) & (np.minimum(off(A, sh, el), off(A, el, wr)) < 95); lab = np.where(own, np.arange(len(A)), -1)      # the arm = what hangs together with the wrist
    while 1:
        l2 = lab.copy(); k = own[ed].all(1); m_ = lab[ed[k]].max(1); np.maximum.at(l2, ed[k][:, 0], m_); np.maximum.at(l2, ed[k][:, 1], m_)
        if (l2 == lab).all(): break
        lab = l2
    on = lab == lab[np.linalg.norm(A - wr, axis=1).argmin()]; print("PART arm", on.sum(), "of", own.sum())
    d = np.linalg.norm(A - sh, axis=1); W[:, fo] *= on[:, None]; W[np.ix_(~on, up)] *= sst(150, 80, d[~on])[:, None]; W[np.ix_(on, out)] *= sst(150, 80, d[on])[:, None]
W[W.sum(1) < 1e-6, 23] = 1; W /= W.sum(1, keepdims=True)
for _ in range(16): o = np.zeros_like(W); np.add.at(o, ed[:, 0], W[ed[:, 1]]); np.add.at(o, ed[:, 1], W[ed[:, 0]]); W = W + (o / dg - W) * .6


def turn(u, v): return np.array(Vector(u).rotation_difference(Vector(v)).to_matrix())


def motions(pose):
    """pose[side] = (direction of the upper arm, of the forearm, turn of the forearm about itself in degrees) -> rotation and shift for each motion"""
    R, t = np.repeat(np.eye(3)[None], K, 0), np.zeros((K, 3)); joint = {}
    for s, (du, df, tw) in pose.items():
        q = ARM[s]; sh, el, wr = (np.array(q[k], float) for k in ("sh", "el", "wr")); Ru = turn(el - sh, du); e2 = sh + Ru @ (el - sh); Rf = np.array(Matrix.Rotation(np.radians(tw), 3, Vector(df).normalized())) @ turn(Ru @ (wr - el), df) @ Ru; w2 = e2 + Rf @ (wr - el)
        for b in q["up"]: R[b], t[b] = Ru, sh - Ru @ sh
        for b in q["fo"] + q["ha"]: R[b], t[b] = Rf, e2 - Rf @ el
        for b in q["soft"]: h = np.array(Matrix.Rotation(0, 3, "X").to_quaternion().slerp(Matrix(Ru.tolist()).to_quaternion(), .35).to_matrix()); R[b], t[b] = h, sh - h @ sh
        joint[s] = sh, e2, w2
    return R, t, joint


def skin(V, W, R, t): return np.einsum("nb,bij,nj->ni", W, R, V) + W @ t


Rt, tt, _ = motions({"R": ((-1, -.22, .02), (-1, -.30, .05), 0), "L": ((1, -.10, .02), (1, -.22, .05), 0)}); T = skin(A, W, Rt, tt)
M = T.copy(); M[:, 0] = 2 * X0 - M[:, 0]; MF = F[:, ::-1]
lo = np.floor(np.minimum(T.min(0), M.min(0)) / H).astype(int) - 14; hi = np.ceil(np.maximum(T.max(0), M.max(0)) / H).astype(int) + 14; dim = hi - lo; HW = 12


def blur(D, mask, n):
    """n rounds of smoothing where the mask is, in its own box only"""
    mask = np.broadcast_to(mask, D.shape); at = [np.nonzero(mask.any(axis=tuple(j for j in range(3) if j != i)))[0] for i in range(3)]; s = tuple(slice(max(q[0] - 1, 0), q[-1] + 2) for q in at); E, k = D[s].copy(), mask[s].astype(np.float32)
    for _ in range(n):
        b = E.copy(); b[1:-1, 1:-1, 1:-1] = (E[2:, 1:-1, 1:-1] + E[:-2, 1:-1, 1:-1] + E[1:-1, 2:, 1:-1] + E[1:-1, :-2, 1:-1] + E[1:-1, 1:-1, 2:] + E[1:-1, 1:-1, :-2]) / 6; E += (b - E) * k
    D[s] = E


def field(V, F):
    g = vdb.FloatGrid.createLevelSetFromPolygons(V.astype(np.float32), triangles=F.astype(np.uint32), transform=vdb.createLinearTransform(voxelSize=H), halfWidth=HW); o = np.full(dim, HW * H, np.float32); g.copyToArray(o, ijk=tuple(int(x) for x in lo)); return o


D, E = field(T, F), field(M, MF); ax = [(np.arange(dim[i]) + lo[i]) * H for i in range(3)]; x, y, zz = np.meshgrid(*ax, indexing="ij", sparse=True)
m = sst(X0 - 12, X0 + 12, x) * sst(345, 300, zz + 0 * y); m = m.astype(np.float32)                                   # 1 = the mirrored body
D = D * (1 - m) + E * m; del E
for _ in range(2):                                                                                            # a breath of smoothing where the two meet
    b = (np.roll(D, 1, 0) + np.roll(D, -1, 0) + np.roll(D, 1, 1) + np.roll(D, -1, 1) + np.roll(D, 1, 2) + np.roll(D, -1, 2)) / 6; e = np.exp(-((x - X0) / 14) ** 2) * sst(355, 325, zz) + ((zz > 295) & (zz < 350) & (x > X0)) * .6; D = D + (b - D) * np.clip(e, 0, 1)
flank = np.maximum(*[sst(1.0, .7, np.sqrt(((x - X0 - k * 135) / 72) ** 2 + ((y + 200) / 150) ** 2 + ((zz - 328) / 60) ** 2)) for k in (-1, 1)])
blur(D, flank, 60)


def surface(D):
    """zero surface of the field, only its largest shell: what the poses leave inside goes"""
    g = vdb.FloatGrid(HW * H); g.copyFromArray(D, ijk=tuple(int(x) for x in lo)); g.transform = vdb.createLinearTransform(voxelSize=H); P, Q = g.convertToQuads(0.0); P, Q = np.asarray(P, float), np.asarray(Q, int); lab = np.arange(len(P))
    while 1:
        l2 = lab.copy(); np.minimum.at(l2, Q.ravel(), np.repeat(lab[Q].min(1), 4)); l2 = l2[l2]
        if (l2 == lab).all(): break
        lab = l2
    keep = lab == np.bincount(lab).argmax(); new = np.cumsum(keep) - 1; print("PART surface", keep.sum(), "vertices, dropped", (~keep).sum()); return P[keep], new[Q[keep[Q[:, 0]]]]


P, Q = surface(D)
# weights: from the nearest place on the source that won there
near = lambda V, F, P: (lambda B: [B.find_nearest(p) for p in P.tolist()])(BVHTree.FromPolygons(V.tolist(), F.tolist()))
mk = sst(X0 - 12, X0 + 12, P[:, 0]) * sst(345, 300, P[:, 2]); w = np.zeros((len(P), K)); wm = np.zeros((len(P), K))
def bary(V, F, i, p):
    a, b, c = V[F[i, 0]], V[F[i, 1]], V[F[i, 2]]; n = np.cross(b - a, c - a); d = (n * n).sum(1) + 1e-12; u = (np.cross(c - b, p - b) * n).sum(1) / d; v = (np.cross(a - c, p - c) * n).sum(1) / d; return np.clip(np.stack([u, v, 1 - u - v], 1), 0, 1)
for V, Fs, out, sel in ((T, F, w, mk < .999), (M, MF, wm, mk > .001)):
    q = P[sel]; hit = near(V, Fs, q); i = np.array([h[2] for h in hit]); c = np.array([list(h[0]) for h in hit]); u = bary(V, Fs, i, c); u /= u.sum(1, keepdims=True); out[sel] = np.einsum("nk,nkb->nb", u, W[Fs[i]])
# motions -> bones; the mirrored leg is the left one
def bones(w, side, P):
    n = {}; put = lambda b, x: n.__setitem__(b, n.get(b, 0) + x); o = "L" if side == "R" else "R"
    for b in (12, 19, 25): put("chest", w[:, b])
    put("belly_", w[:, 0]); put("neck", w[:, 15]); put("head", w[:, 6])
    for b in (23, 1, 13, 14, 26): put("low_", w[:, b])
    put("uarmR", w[:, 21]); put("farmR", w[:, 4]); put("handR", w[:, 27] + w[:, 10]); put("uarmL", w[:, 9]); put("farmL", w[:, 20]); put("handL", w[:, 2])
    put("foot" + side, w[:, 5]); put("thigh" + side, w[:, 8] + w[:, 16]); put("foot_x", w[:, 3]); put("thigh_x", w[:, 7] + w[:, 11] + w[:, 17] + w[:, 18] + w[:, 22] + w[:, 24]); return n
n1, n2 = bones(w, "R", P), bones(wm, "L", P); N = {k: np.asarray(n1.get(k, 0) * (1 - mk) + n2.get(k, 0) * mk) for k in set(n1) | set(n2)}
Rr, tr, jr = motions({"R": ((-.72, -.18, -.62), (-.30, -.80, -.42), 0), "L": ((.74, -.20, -.60), (.30, -.82, -.38), 0)})
B = np.einsum("nb,bij->nij", w, Rt) + (1 - w.sum(1))[:, None, None] * np.eye(3); inv = np.linalg.inv(B); back = np.einsum("nij,nj->ni", inv, P - w @ tt); arm = sum(w[:, b] for q in ARM.values() for k in ("up", "fo", "ha", "soft") for b in q[k]); rest = P + ((arm > 1e-4) * (1 - mk))[:, None] * (skin(back, w, Rr, tr) - P)
# arms down again: the folds under them stand off as frills. Once more through the field, blurred there, weights from the nearest vertex
D = field(rest, np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])); fl = np.maximum(*[sst(1.0, .75, np.sqrt(((x - X0 - k * 150) / 55) ** 2 + ((y + 160) / 140) ** 2 + ((zz - 282) / 52) ** 2)) for k in (-1, 1)])
blur(D, fl, 90)
from mathutils.kdtree import KDTree
print('PART blurred', flush=True); kd = KDTree(len(rest)); [kd.insert(p, i) for i, p in enumerate(rest.tolist())]; kd.balance(); P, Q = surface(D); i = np.array([kd.find(p)[1] for p in P.tolist()]); N = {k: v[i] for k, v in N.items()}; rest = P.copy()
# the armpits: webs between arm and flank that the poses pulled apart are smoothed away; the gut's torn hem comes off the floor
arms = sum(N[k + s] for k in ("uarm", "farm", "hand") for s in "RL"); e = np.unique(np.sort(np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1), axis=0); deg = np.bincount(e.ravel(), minlength=len(P))[:, None].astype(float)
def mean(X): o = np.zeros_like(X); np.add.at(o, e[:, 0], X[e[:, 1]]); np.add.at(o, e[:, 1], X[e[:, 0]]); return o / np.maximum(deg, 1)
pit = np.zeros(len(P))
for s, k in (("R", -1), ("L", 1)): d = (P - np.array([X0 + k * 145, -170, 290])) / np.array([60, 140, 60]); pit = np.maximum(pit, sst(1.0, .7, np.linalg.norm(d, axis=1)))
# where the source was pulled apart: long edges in the pose it rests in, seen from the surface it has now
for _ in range(140): rest = rest + (mean(rest) - rest) * (pit * .95)[:, None]
for _ in range(60): rest = rest + (mean(rest) - rest) * (sst(18, 2, rest[:, 2]) * (1 - N["footR"] - N["footL"]).clip(0, 1) * .8)[:, None]
soft = (1 - (N["footR"] + N["footL"]).clip(0, 1)); low = rest[:, 2] < 40; rest[:, 2] = np.where(low, rest[:, 2] + soft * (10 + 30 * np.exp((np.minimum(rest[:, 2], 40) - 40) / 30) - rest[:, 2]).clip(0), rest[:, 2]); rest[:, 2] = np.maximum(rest[:, 2], 0)
WW = np.stack([N[k] for k in sorted(N)], 1)
for _ in range(8): WW = WW + (mean(WW) - WW) * .7
for _ in range(40): WW = WW + (mean(WW) - WW) * (pit * .8)[:, None]
WW /= WW.sum(1, keepdims=True); N = {k: WW[:, i] for i, k in enumerate(sorted(N))}
np.savez(a[1], v=rest, q=Q, tpose=P, names=np.array(sorted(N)), w=np.stack([N[k] for k in sorted(N)], 1), **{"j" + s: np.array(jr[s]) for s in jr})
fl = rest[N["footR"] > .8]; print("PART rest", rest.min(0).round(), rest.max(0).round(), "sole", fl[:, 2].min().round(1), "joints", {s: np.round(jr[s]).tolist() for s in jr})
