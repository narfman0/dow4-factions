"""Takes the belfry apart:  python cut.py <dir of onepiece.py>  -> parts.npy (a number a face), places.npy (the places, those on a cut moved onto its plane)
0..7 the vat's wedges  8 slime  10..14 what runs out of the pipes  20..23 ribs below, 24..27 above the collar  28 clasp  30 bell  31 clapper  32 33 small bells  34 35 chains  -1 gone (Tripo's flames, a drop in the air)"""
import math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..")]
from onepiece import cut, edges, load, shells
from skeleton import AX, CHAIN, CUTS, FIRE, LO, MID, PIPES, SB, TOP, UP, UPN
d = sys.argv[1]; z, P, F, C, col = load(d); x, y, zz = C.T; n = len(F); part = np.full(n, -2); free = lambda m: m & (part == -2)
N = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-15)[:, None]; r = np.hypot(x - MID[0], y - MID[1]); dx = np.abs(x - AX); green = (col[:, 1] > 1.1 * col[:, 0]) & (col[:, 1] > 2 * col[:, 2]) & (col[:, 1] > .22)
# slime: everything inside the rim up to where it meets the stone
near = (r < .72) & (zz > .54) & (zz < .70); m = cut(P, F, near, near & (r < .54), near & ((zz > .655) & (r > .58)), col); part[m] = 8; part[(r < .5) & (zz < .80) & (zz > .625)] = -1
# what runs out of the pipes
for k, (px, py) in enumerate(PIPES):
    q = np.hypot(x - px, y - py); near = (q < .15) & (zz > .012) & (zz < .36); m = cut(P, F, near, near & green & (q < .11) & (zz > .09) & (zz < .25), near & ((zz < .032) | (zz > .345) | (q > .14) | (~green & (zz > .26))), col); part[free(m)] = 10 + k
for px, py, pz in FIRE: part[free((np.abs(x - px) < .12) & (np.abs(y - py) < .09) & (zz > pz + .012))] = -1
# bell, clapper, small bells, chains
for s, line in enumerate(CHAIN):
    L = np.array(line); D = np.full(n, 9.); q = (zz < 1.70) & (zz > .80) & (dx > .15) & (dx < .52)
    for a, b in zip(L[:-1], L[1:]): t = np.clip(((C[q] - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); D[q] = np.minimum(D[q], np.linalg.norm(C[q] - a - t[:, None] * (b - a), axis=1))
    part[free(D < .050)] = 34 + s
rb = np.hypot(x - AX, y - .11); part[free((rb < .022) & (zz < 1.655) & (zz > 1.2)) | free((rb < .075) & (zz < 1.24) & (zz > .80))] = 31; part[free((rb < .345) & (zz < TOP) & (zz > 1.05) & ((zz < 1.66) | (dx < .125)))] = 30
for s, (px, py, pz) in enumerate(SB): part[free((np.abs(x - px) < .10) & (np.abs(y - py) < .11) & (zz < pz) & (zz > 1.0))] = 32 + s
part[free((dx < .13) & (zz >= TOP - .02))] = 28
# ribs
for k in range(4):
    side = (x > AX) if k < 2 else (x < AX); fr = (y < .05) if k in (0, 3) else (y >= .05); h = (C - UP[k]) @ np.array(UPN[k]); part[free(side & fr & (zz > LO[k][2]) & (h < 0))] = 20 + k; part[free(side & fr & (zz > LO[k][2]) & (h >= 0))] = 24 + k
a = np.degrees(np.arctan2(y - MID[1], x - MID[0]))
for k in range(8): lo, hi = CUTS[k], CUTS[(k + 1) % 8] + (360 if k == 7 else 0); part[free(((a - lo) % 360) < hi - lo)] = k
# a crumb goes to the piece it hangs on
ea, eb, L, _ = edges(P, F)
for turn in range(3):
    lab = np.zeros(n, int); top = 0
    for k in np.unique(part[part >= 0]): at = np.nonzero(part == k)[0]; s = shells(F[at], len(P)); _, s = np.unique(s, return_inverse=True); lab[at] = s + top; top += s.max() + 1
    lab[part < 0] = top; size = np.bincount(lab, minlength=top + 1); big = {k: np.bincount(lab[part == k]).max() for k in np.unique(part[part >= 0])}; moved = 0
    touch = {}
    for p, q, w in ((ea, eb, L), (eb, ea, L)):
        m = (lab[p] != lab[q]) & (part[q] >= 0) & (part[p] >= 0); key, inv = np.unique(np.stack([lab[p][m], part[q][m]], 1), axis=0, return_inverse=True)
        for (l, k), v in zip(key.tolist(), np.bincount(inv.ravel(), w[m])): touch.setdefault(l, {}).setdefault(k, 0); touch[l][k] += v
    for l, t in touch.items():
        at = np.nonzero(lab == l)[0]; k = part[at[0]]
        if size[l] < max(1500, .05 * big[k]) and size[l] < big[k]: part[at] = max(t, key=t.get); moved += len(at)
    print("turn", turn, "crumbs moved", moved)
    if not moved: break
P2 = P.copy()
def rim(A_, B_): q = np.zeros(len(P), bool); w = q.copy(); q[F[A_]] = True; w[F[B_]] = True; return q & w
def flat(m, p, nr): nr = np.array(nr, float) / np.linalg.norm(nr); h = (P2[m] - p) @ nr; P2[m] -= h[:, None] * nr; return (len(h), abs(h).max().round(3) if len(h) else 0)
for k in range(8): t = math.radians(CUTS[k]); print("cut", k, flat(rim(part == k, part == (k - 1) % 8), (*MID, 0), (-math.sin(t), math.cos(t), 0)))
for k in range(4): print("rib", k, "foot", flat(rim(part == 20 + k, (part >= 0) & (part < 8)), LO[k], (0, 0, 1)), "collar", flat(rim(part == 20 + k, part == 24 + k), UP[k], UPN[k]))
print("crown", flat(rim(part == 28, part == 30), (0, 0, TOP), (0, 0, 1)), [flat(rim(part == 28, (part >= 24) & (part < 28) & (s * (x - AX) > 0)), (AX + s * .13, 0, 0), (1, 0, 0)) for s in (1, -1)], "front/back", [flat(rim(part == i, part == j), (0, .05, 0), (0, 1, 0)) for i, j in ((24, 25), (27, 26))])
for k in np.unique(part): q = C[part == k]; s = shells(F[part == k], len(P)); print("part", k, (part == k).sum(), q.min(0).round(2), q.max(0).round(2), "shells", (np.bincount(s) > 0).sum(), sorted(np.bincount(s))[-2:])
np.save(d + "/parts.npy", part); np.save(d + "/places.npy", P2)
