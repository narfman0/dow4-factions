"""Takes the Mirrored Theatre apart:  python cut.py <dir of onepiece.py>  -> parts.npy, one number a face, the numbers of PIECES in skeleton.py. Pieces part along plain planes: while it
stands no cut is seen. Crumbs go to the piece they touch most. glass.npy: which pane a face belongs to (i front, 10 + i back, -1 none)."""
import os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, ".."))
from onepiece import load, edges, shells
S = {}; exec(open(os.path.join(H, "skeleton.py")).read(), S); ID = {n: i for i, n in enumerate(S["PIECES"])}
d = sys.argv[1]; z, P, F, C, col = load(d); x, y, zz = C.T; X, Y = x - S["MID"][0], y - S["MID"][1]; th = np.degrees(np.arctan2(X, Y)); r = np.hypot(X, Y); sec = np.digitize(th, S["BORDER"]); part = np.zeros(len(F), int)
wall = (zz > .262) & (np.abs(th) < 92) & ~((r < .93) & (zz < .42)) & (r > .84); split = np.array(S["SPLIT"])[sec] + .05 * np.sin(np.radians(th * 11)) + .03 * np.sin(np.radians(th * 37 + 50)); mask = np.array(S["MASK"])[sec]
part[wall] = np.where(zz > mask, 13 + sec, np.where(zz > split, 7 + sec, 1 + sec))[wall]
for i, (a, b, q) in enumerate(S["PIPE"]): part[wall & (th > a) & (th < b) & (zz > q) & (r > 1.135)] = ID["pi%d" % i]
a, b, L_, _ = edges(P, F)
for rnd in range(6):                                                             # crumbs
    n_, moved = len(P), 0
    for k in np.unique(part):
        at = np.nonzero(part == k)[0]; s = shells(F[at], n_); n = np.bincount(s, minlength=n_); small = n[s] < (1500 if k else 1); big = at[small]
        if not len(big): continue
        lab = np.full(len(F), -1); lab[big] = s[small]; key_, w_ = [], []
        for p, q in ((a, b), (b, a)): m = (lab[p] >= 0) & (part[q] != k); key_.append(np.stack([lab[p][m], part[q][m]], 1)); w_.append(L_[m])
        key_, w_ = np.concatenate(key_), np.concatenate(w_)
        if not len(key_): continue
        key, inv = np.unique(key_, axis=0, return_inverse=True); w = np.bincount(inv.ravel(), w_)
        for sh in np.unique(key[:, 0]): c = np.nonzero(key[:, 0] == sh)[0]; g = big[s[small] == sh]; part[g] = key[c[np.argmax(w[c])], 1]; moved += len(g)
    print("round", rnd, "moved", moved)
    if not moved: break
np.save(os.path.join(d, "parts.npy"), part)
for k, n in enumerate(S["PIECES"]): m = part == k; print("part", k, n, m.sum(), "box", C[m].min(0).round(2), C[m].max(0).round(2), "shells", np.sort(np.bincount(shells(F[m], len(P))))[::-1][:3])
