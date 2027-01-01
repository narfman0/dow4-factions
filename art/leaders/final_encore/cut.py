"""Takes what hangs or spreads off the dancer's body:  python cut.py <dir of onepiece.py>  -> parts.npy, one number a face
0 body with arms, claws and swords  1 fan of mirrors  2 train (cloth behind)  3 apron (cloth in front)  4 hair"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from onepiece import load, cut, shells
d = sys.argv[1]; z, P, F, C, col = load(d); x, y, zz = C.T; X = np.abs(x); part = np.zeros(len(F), int); r, g, b = col.T
fan = (y > .20) & (zz > 1.24); m = cut(P, F, (y > .0) & (zz > 1.15), fan, ((y < .07) & (zz > 1.18) & (zz < 1.9) & (X > .07)) | (zz < 1.18) | ((zz < 1.62) & (y < .03)), col); part[m] = 1
free = part == 0; purple = (b > r * .95) & (b > g * 1.5)
m = cut(P, F, free & (zz < 1.10) & (y > -.06) & (X < .34), free & (zz < .88) & (X < .20) & (y > .0), (zz > 1.06) | (X > .31) | (y < -.045), col); part[m & free] = 2; free = part == 0
m = cut(P, F, free & (zz < 1.08) & (y < -.08) & (X < .26), free & (((zz < .88) & (X < .10) & (y < -.155) & purple) | (zz < .55)), (zz > 1.045) | (X > .22) | (y > -.10), col); part[m & free] = 3; free = part == 0
m = cut(P, F, free & (zz > 1.22) & (zz < 1.95) & (X < .30), free & purple & (zz > 1.3) & ((y > .04) | (zz > 1.3)) & (X < .24), free & ~purple & ((r > b * 1.35) | (np.maximum(r, np.maximum(g, b)) < .10)) & (((y < .0) & (zz < 1.62)) | (X > .24) | (zz > 1.84)), col); part[m & free] = 4
for k in range(5):                                                         # crumbs: each part keeps its large shells, small ones go back to the body
    at = np.nonzero(part == k)[0]; s = shells(F[at], len(P)); n = np.bincount(s); small = n[s] < (900 if k else 300); part[at[small]] = 0 if k else -1; q = C[part == k]; print("part", k, (part == k).sum(), "faces, crumbs", small.sum(), "box", q.min(0).round(3), q.max(0).round(3), "shells", (n >= 300).sum())
at = np.nonzero(part == 0)[0]; s = shells(F[at], len(P)); n = np.bincount(s); print("shells of the body", np.sort(n)[::-1][:8]); part[at[n[s] < 5000]] = -1
np.save(os.path.join(d, "parts.npy"), part)
