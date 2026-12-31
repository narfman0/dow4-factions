"""Takes the bells and the chain off the giant:  python cut.py <dir of onepiece.py>  -> parts.npy, one number a face
0 body  1 bell in the belly  2 its clapper  3 bell of the flail  4 its clapper  -1 gone (Tripo's chain, fused links; the recipe hangs own ones)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from onepiece import load, cut, shells
d = sys.argv[1]; z, P, F, C, col = load(d); x, y, zz = C.T; part = np.zeros(len(F), int)
# flail: everything below the fist; the bell from its crown down
m = cut(P, F, (x < -.70) & (zz < 1.05), (x < -.70) & (zz < .80) & ((y < -.12) | (zz < .74)), (x < -.70) & (zz > 1.0)); part[m] = -1
m |= (x < -.60) & (x > -.71) & (zz < .5) & (y < -.24) & (np.hypot(x + .83, y + .30) < .17); bell = m & (zz < .492); r = np.hypot(x + .83, y + .31); knob = bell & (zz < .27) & (np.linalg.norm(C - (-.82, -.335, .158), axis=1) < .062); part[bell] = 3; part[knob] = 4
# the bell in the belly: colour and folds; seeds are its green front and the knob
green = (col[:, 1] > col[:, 0]) & (np.abs(x) < .10) & (y < -.27) & (zz > .87) & (zz < 1.13); near = (np.abs(x) < .26) & (y < -.04) & (zz > .60) & (zz < 1.32); k = np.linalg.norm(C - (0, -.30, .765), axis=1) < .05
m = cut(P, F, near, near & (green | k), near & ((np.abs(x) > .22) | (zz < .62) | (zz > 1.30)), col); part[m] = 1; part[m & (np.linalg.norm(C - (.005, -.30, .76), axis=1) < .062)] = 2; part[m & (zz < .705)] = -1
# crumbs: every part keeps its large shells only
for k in range(5):
    at = np.nonzero(part == k)[0]; s = shells(F[at], len(P)); n = np.bincount(s); drop = n[s] < (400 if k == 0 else 150); part[at[drop]] = -1; q = C[part == k]; print("part", k, (part == k).sum(), "faces, crumbs", drop.sum(), "box", q.min(0).round(3), q.max(0).round(3), "shells", (n >= 150).sum())
np.save(os.path.join(d, "parts.npy"), part)
