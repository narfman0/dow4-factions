"""Takes the ring apart:  python cut.py <dir of onepiece.py>  -> parts.npy (a number a face), places.npy (the places, those on a cut moved onto its plane)
0..7 the platform's pieces  8 rocks  9 10 11 crystal  12 13 14 rings  15 16 flames  20.. lower halves  30.. upper halves of the seven stones (in the order of SEVEN)"""
import math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..")]
from onepiece import cut, load, shells
from skeleton import CRACK, CRY, CRY_Z, CUTS, MID, SEVEN
d = sys.argv[1]; z, P, F, C, col = load(d); x, y, zz = C.T; s = shells(F, len(P)); n = np.bincount(s); main = s == n.argmax()
a = np.degrees(np.arctan2(y - MID[1], x - MID[0])); part = np.full(len(F), 7)
for k in range(8): lo, hi = CUTS[k], CUTS[(k + 1) % 8] + (360 if k == 7 else 0); part[((a - lo) % 360) < hi - lo] = k
rc = np.hypot(x - CRY[0], y - CRY[1]); lumi = col.max(1); near = (rc < .27) & (zz > .40) & main
cry = cut(P, F, near, near & (rc < .095) & (zz > .80), near & ((zz < .43) | ((lumi < .30) & (rc > .12) & (zz < .7))), col) | (main & (rc < .2) & (zz > .80)); core = main & (rc < .31) & (zz > .400) & ~cry; part[core] = 8
part[cry] = 9 + (zz[cry] > CRY_Z[1] + .35 * (x[cry] - CRY[0])) + (zz[cry] > CRY_Z[2] - .45 * (x[cry] - CRY[0]))
for k in np.nonzero(n < n.max())[0]:
    m = s == k; c = C[m].mean(0)
    if n[k] > 5000: part[m] = 12 + (c[2] > 1.1) + (c[2] > 1.3)
    else: part[m] = 15 + (c[0] > 0)
def own(q, X): ox, oy, zc, co = q; t = math.radians(co + 45); u, v = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t))); r = X[:, :2] - (ox, oy); return r @ u, r @ v
P2 = P.copy(); crack = lambda i, X, q: CRACK + .30 * (1 if i % 2 else -1) * (X[:, 0] - q[0]) + .18 * (X[:, 1] - q[1])
for i, q in enumerate(SEVEN.values()):
    u, v = own(q, C); m = main & (np.maximum(abs(u), abs(v)) < .128) & (zz > q[2]); part[m & (zz < crack(i, C, q))] = 20 + i; part[m & (zz >= crack(i, C, q))] = 30 + i
# places on a cut go onto its plane
def rim(A_, B_): q = np.zeros(len(P), bool); r = q.copy(); q[F[A_]] = True; r[F[B_]] = True; return q & r
for k in range(8):
    t = math.radians(CUTS[k]); nrm = np.array((-math.sin(t), math.cos(t))); m = rim(part == k, part == (k - 1) % 8); P2[m, :2] -= ((P2[m, :2] - MID) @ nrm)[:, None] * nrm
for i, q in enumerate(SEVEN.values()): m = rim(part == 20 + i, part < 8); P2[m, 2] = q[2]; print("stone", i, "rim", m.sum(), "off by at most", abs(P[m, 2] - q[2]).max().round(4)); m = rim(part == 20 + i, part == 30 + i); P2[m, 2] = crack(i, P2[m], q)
m = rim(part == 8, part < 8); P2[m, 2] = .400
for k, f in ((9, lambda X: CRY_Z[1] + .35 * (X[:, 0] - CRY[0])), (10, lambda X: CRY_Z[2] - .45 * (X[:, 0] - CRY[0]))): m = rim(part == k, part == k + 1); P2[m, 2] = f(P2[m])
for k in np.unique(part): q = C[part == k]; print("part", k, (part == k).sum(), q.min(0).round(2), q.max(0).round(2))
np.save(d + "/parts.npy", part); np.save(d + "/places.npy", P2)
