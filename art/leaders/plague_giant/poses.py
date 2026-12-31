#!/usr/bin/python3
"""One closed body in several sculpted poses, the same triangles in every file -> what bends where.   poses.py <kit dir> <out.npz> [bones] [rest pose]

A maker who poses a rig before saving leaves its skin weights in the shapes: every vertex is a mix of a few rigid motions from pose to pose. This finds the motions
(clusters of vertices that move alike, then in turns: best rigid motion of each cluster, best mix for each vertex) and prints how well they explain the poses."""
import glob, os, sys
import numpy as np


def load(folder):
    """-> faces, {pose: vertices}, the same vertex order in all"""
    raw = {}
    for f in sorted(glob.glob(folder + "/*.STL")):
        b = open(f, "rb").read(); n = (len(b) - 84) // 50
        p = np.frombuffer(b, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), count=n, offset=84)["v"].astype(float).reshape(-1, 3)
        raw[os.path.basename(f)[:-4]] = p, np.unique(np.round(p, 4), axis=0, return_inverse=True)[1].ravel()
    a = next(iter(raw.values()))[1]; first = np.unique(a, return_index=True)[1]
    for k, (p, b) in raw.items(): assert len(np.unique(np.stack([a, b], 1), axis=0)) == len(first), k + " has other triangles"
    return a.reshape(-1, 3), {k: p[first] for k, (p, _) in raw.items()}


def rigid(A, B, w):
    """rotations and shifts that lay A (n, 3) on B (poses, n, 3) with weights w"""
    s = w.sum() + 1e-12; ca = (A * w[:, None]).sum(0) / s; cb = np.einsum("pni,n->pi", B, w) / s
    H = np.einsum("ni,pnj,n->pij", A - ca, B - cb[:, None], w); U, _, Vt = np.linalg.svd(H); d = np.sign(np.linalg.det(np.einsum("pji,pkj->pik", Vt, U)))
    D = np.repeat(np.eye(3)[None], len(B), 0); D[:, 2, 2] = d; R = np.einsum("pji,pjk,plk->pil", Vt, D, U); return R, cb - np.einsum("pij,j->pi", R, ca)


def fit(F, P, rest, K, rounds=60, seed=1, log=True):
    A = P[rest]; names = [k for k in P if k != rest]; B = np.stack([P[k] for k in names]); n = len(A)
    e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
    # start: grow clusters by splitting the one that is explained worst
    lab = np.zeros(n, int); k = 1
    def assign(k):
        T = [rigid(A, B, (lab == b).astype(float)) for b in range(k)]; err = np.stack([((np.einsum("pij,nj->pni", R, A) + t[:, None] - B) ** 2).sum((0, 2)) for R, t in T], 1); return err
    while k < K:
        err = assign(k); own = err[np.arange(n), lab]; tot = np.bincount(lab, own, k); b = tot.argmax(); m = np.nonzero(lab == b)[0]
        far = m[(own[m] * np.linalg.norm(A[m] - A[m].mean(0), axis=1)).argmax()]; near = np.linalg.norm(A[m] - A[far], axis=1); lab[m[near < np.quantile(near, .4)]] = k; k += 1
        for _ in range(4): lab = assign(k).argmin(1)
    W = np.zeros((n, K)); W[np.arange(n), lab] = 1
    size = np.linalg.norm(np.ptp(A, 0))
    for it in range(rounds):
        # motions: each bone fits what the others leave over
        if it == 0: T = [rigid(A, B, W[:, b]) for b in range(K)]; Q = np.stack([np.einsum("pij,nj->pni", R, A) + t[:, None] for R, t in T])
        full = np.einsum("bpni,nb->pni", Q, W)
        for b in range(K):
            w = W[:, b]; m = w > 1e-3
            if m.sum() < 12: continue
            rest_ = full[:, m] - Q[b][:, m] * w[m, None]; goal = (B[:, m] - rest_) / w[m, None]; T[b] = rigid(A[m], goal, w[m] ** 2)
            new = np.einsum("pij,nj->pni", T[b][0], A) + T[b][1][:, None]; full = full + (new - Q[b]) * w[:, None]; Q[b] = new
        # mixes: the 8 best bones of a vertex, weights >= 0 that add up to 1 (projected gradient), later only the 4 strongest
        err = ((Q - B[None]) ** 2).sum((1, 3)).T; sm = np.zeros_like(W); np.add.at(sm, e[:, 0], W[e[:, 1]]); np.add.at(sm, e[:, 1], W[e[:, 0]])
        err = np.where((sm > 0) | (W > 0), err, err * 4 + size); c = np.argsort(err, 1)[:, :8]
        X = Q.transpose(2, 0, 1, 3)[np.arange(n)[:, None], c].reshape(n, 8, -1); Y = B.transpose(1, 0, 2).reshape(n, -1); w = np.take_along_axis(W, c, 1) + 1e-3; w /= w.sum(1, keepdims=True)
        G = np.einsum("nbi,nci->nbc", X - Y[:, None], X - Y[:, None]); step = 1 / (np.trace(G, axis1=1, axis2=2) + 1e-9)
        for _ in range(150):
            g = np.einsum("nbc,nc->nb", G, w); w = w - g * step[:, None]; u = -np.sort(-w, 1); cs = np.cumsum(u, 1) - 1; j = np.arange(1, 9); r = (u - cs / j > 0).sum(1); th = cs[np.arange(n), r - 1] / r; w = np.maximum(w - th[:, None], 0)
        if it > rounds // 2: kth = -np.sort(-w, 1)[:, 3:4]; w = np.where(w >= kth, w, 0); w /= w.sum(1, keepdims=True)
        W = np.zeros((n, K)); np.put_along_axis(W, c, w, 1)
        if log and (it % 10 == 9 or it == rounds - 1): d = np.linalg.norm(np.einsum("bpni,nb->pni", Q, W) - B, axis=2); print("round", it + 1, "off by, share of the height: mean %.4f, 95 %% %.4f, worst %.4f" % (d.mean() / np.ptp(A[:, 2]), np.quantile(d, .95) / np.ptp(A[:, 2]), d.max() / np.ptp(A[:, 2])), flush=True)
    return W, T, names


if __name__ == "__main__":
    F, P = load(sys.argv[1]); K = int(sys.argv[3]) if len(sys.argv) > 3 else 28; rest = sys.argv[4] if len(sys.argv) > 4 else "walking1"
    W, T, names = fit(F, P, rest, K); np.savez(sys.argv[2], f=F, w=W, names=names, rest=rest, R=np.stack([t[0] for t in T]), t=np.stack([t[1] for t in T]), **{"p_" + k: v for k, v in P.items()})
    A = P[rest]
    for b in range(K): w = W[:, b]; print("motion", b, int((w > .5).sum()), "centre", ((A * w[:, None]).sum(0) / w.sum()).round(0))
