"""Takes the Furnace Arena apart:  python cut.py <dir of onepiece.py>  -> parts.npy, one number a face, the numbers of PIECES in skeleton.py; -1 gone (the smoke of stone over the chimneys:
the game's own smoke rises there). Pieces part along plain planes: the model is one skin, and while it stands no cut is seen. Crumbs go to the piece they touch most."""
import os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, ".."))
from onepiece import load, edges, shells
S = {}; exec(open(os.path.join(H, "skeleton.py")).read(), S); ID = {n: i for i, n in enumerate(S["PIECES"])}
d = sys.argv[1]; z, P, F, C, col = load(d); x, y, zz = C.T; X = np.abs(x); under = np.where(x > 0, .90, 1.0) + .8 * (X - .45); mx, mn = col.max(1), col.min(1); part = np.full(len(F), ID["base"]); L = x < 0
def put(name, m): part[m] = ID[name]
def pair(name, m): put(name + "R", m & L); put(name + "L", m & ~L)
foot = ((X < .50) | (X < .58) & (zz > .55) & (y > -.02)) & (y > -.20) & (y < .60); pair("low", foot & (zz > .43 + .05 * np.sin(x * 23)) & (zz <= 1.0)); pair("top", (X < .56) & (y > -.20) & (zz > 1.0))
pair("pil", (X > .30) & (X < .52) & (y < -.075) & (y > -.22) & (zz > .585) & (zz < .99))
put("jaw", (X < .305) & (y < -.165) & (y > -.45) & (zz > .345) & (zz < .70))
put("skull", (X < .325) & (y < .0) & ((zz > .93) | (zz > .76) & (y < -.165)))
pair("horn", (X > .30) & (zz > np.maximum(np.where(x > 0, .955, .985), under)) & (y < .20) & ((X > .325) | (y > .0)) & ((X > .46) | (y < .13)))
pair("ban", (X > .50) & (zz > .41) & (y < .10) & (y > -.16) & (zz < np.maximum(.955, under)) & ((X > .57) | (zz > .60) & (y < .0)))
put("chimA", (np.hypot(x + .08, y - .10) < .125) & (zz > 1.405)); put("chimB", (np.hypot(x - .19, y - .10) < .125) & (zz > 1.405))
put("stream", (X < .055) & (y < -.345) & (y > -.47) & (zz > .195) & (zz < .535) & (col[:, 0] > .55) & (col[:, 1] > .18))
grey = (mx - mn) / np.maximum(mx, .03) < .30; part[(y > -.05) & (x > -.25) & (x < .65) & ((x < .30) | (y > .12)) & ((zz > 1.66) | (zz > 1.575) & grey & (mx > .22))] = -1
a, b, L_, _ = edges(P, F)
for r in range(6):                                                         # crumbs
    n_, moved = len(P), 0
    for k in np.unique(part):
        at = np.nonzero(part == k)[0]; s = shells(F[at], n_); n = np.bincount(s, minlength=n_); small = n[s] < (2500 if k not in (ID["stream"], -1) else 400); big = at[small]
        if not len(big): continue
        lab = np.full(len(F), -1); lab[big] = s[small]
        for p, q in ((a, b), (b, a)):
            m = (lab[p] >= 0) & (part[q] != k)
            if not m.any(): continue
            key, inv = np.unique(np.stack([lab[p][m], part[q][m]], 1), axis=0, return_inverse=True); w = np.bincount(inv.ravel(), L_[m])
            for sh in np.unique(key[:, 0]): c = np.nonzero(key[:, 0] == sh)[0]; g = big[s[small] == sh]; part[g] = key[c[np.argmax(w[c])], 1]; moved += len(g)
            break
    print("round", r, "moved", moved)
    if not moved: break
np.save(os.path.join(d, "parts.npy"), part)
for k in range(-1, len(ID)):
    m = part == k
    if m.any(): print("part", k, S["PIECES"][k] if k >= 0 else "gone", m.sum(), "box", C[m].min(0).round(2), C[m].max(0).round(2))
