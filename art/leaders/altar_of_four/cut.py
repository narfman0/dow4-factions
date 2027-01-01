"""Takes the Altar of the Four apart:  python cut.py <dir of onepiece.py>  -> parts.npy, one number a face, the numbers of PIECES in skeleton.py; -1 gone (the two wisps of stone in the
crown's fire, recipe.py makes flames); streams.npy, which god's stream a face is (0 none, 1..4 in the order of GODS). Pieces part along plain planes: the model is one skin, and while it
stands no cut is seen. Crumbs go to the piece they touch most (after furnace_arena/cut.py)."""
import os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, ".."))
from onepiece import load, edges, shells
S = {}; exec(open(os.path.join(H, "skeleton.py")).read(), S); ID = {n: i for i, n in enumerate(S["PIECES"])}; c0, c1, c2 = S["CUT"]
d = sys.argv[1]; z, P, F, C, col = load(d); x, y, zz = C.T; r, g, b = col.T; mx, mn = col.max(1), col.min(1); sat = (mx - mn) / np.maximum(mx, .02); part = np.full(len(F), ID["base"]); mid = S["MID"]; u, v = x - mid[0], y - mid[1]
def put(name, m): part[m] = ID[name]
up = zz > c0; put("coFL", up & (u < 0) & (v < 0)); put("coFR", up & (u >= 0) & (v < 0)); put("coBL", up & (u < 0) & (v >= 0)); put("coBR", up & (u >= 0) & (v >= 0))
keep = np.maximum(abs(u), abs(v)); put("stR", up & (u < -.38) & (abs(y + .04) < .19)); put("stB", up & (u > .38) & (abs(y + .04) < .19)); put("stO", up & (v > .38) & (abs(x + .10) < .235)); put("stG", up & (v < -.38) & (abs(x + .10) < .235))
top = (zz > c1) & (keep < .47); put("keN", top & (v >= abs(u))); put("keS", top & (-v > abs(u))); put("keE", top & (u > abs(v))); put("keW", top & (-u >= abs(v)))
for n, (a, e) in S["TOW"].items(): q = np.maximum(abs(x - a), abs(y - e)) < .17; put("tow" + n, q & (zz > c1)); put("tip" + n, q & (zz > c2))
high = (zz > c2) & (keep < .9) & ~np.any([np.maximum(abs(x - a), abs(y - e)) < .135 for a, e in S["TOW"].values()], 0); R = np.hypot(u, v); ring = high & (R < .40) & (zz > 1.33)
for n, (a, e) in S["POS"].items():
    q = np.maximum(abs(x - a), abs(y - e)); put("pos" + n, (zz > c2) & (q < .105) & (R > .24)); t, w = np.array(S["TOW"][n]) - (a, e), np.stack([x - a, y - e], 1); L = np.hypot(*t); along, off = w @ t / L, abs(w @ np.array([-t[1], t[0]]) / L); put("ch" + n, high & (along > .02) & (along < L - .03) & (off < .13) & (R > .33) & (zz < 1.95) & (q > .085))
post = np.isin(part, [ID[k] for k in ("posA", "posB", "chA", "chB")]); put("crown", ring & ~post); pale = (sat < .42) & (mx > .45); wisp = (R < .17) & (zz > 1.245) & (((zz < 1.50) & (R < .13)) | (pale & (zz > 1.66)) | (zz > 1.80)); part[wisp] = -1
a, b_, L_, _ = edges(P, F)
for k_ in range(8):                                                        # crumbs
    n_, moved = len(P), 0
    for k in np.unique(part):
        at = np.nonzero(part == k)[0]; s = shells(F[at], n_); n = np.bincount(s, minlength=n_); small = n[s] < (2500 if k >= 0 else 300); big = at[small]
        if not len(big): continue
        lab = np.full(len(F), -1); lab[big] = s[small]; ends = np.concatenate([np.stack([a, b_], 1), np.stack([b_, a], 1)]); w = np.r_[L_, L_]; m = (lab[ends[:, 0]] >= 0) & (part[ends[:, 1]] != k)
        if not m.any(): continue
        key, inv = np.unique(np.stack([lab[ends[m, 0]], part[ends[m, 1]]], 1), axis=0, return_inverse=True); w = np.bincount(inv.ravel(), w[m])
        for sh in np.unique(key[:, 0]): c = np.nonzero(key[:, 0] == sh)[0]; f = big[s[small] == sh]; part[f] = key[c[np.argmax(w[c])], 1]; moved += len(f)
    print("round", k_, "moved", moved)
    if not moved: break
np.save(d + "/parts.npy", part)
# ---- the streams: by colour where the colour is none of the stone's, by place on the red and the yellow stairs
low = (zz < .74) & (zz > .05); N = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-15)[:, None]; cold = (np.maximum(b, r) > 1.15 * g) & (b > .75 * r) & (sat > .30) & (mx > .10)
st = np.zeros(len(F), int); st[low & (u < -.38) & (abs(y + .07) < .115)] = 1; st[low & (v > .38) & (abs(x + .11) < .085)] = 1; st[low & (v < -.38) & (abs(x + .095) < .085)] = 3
st[low & (u > .38) & (abs(y + .055) < .115)] = 2; st[low & cold & (x < -.30) & (y > .25)] = 2; st[low & cold & (y < -.30) & (x > .22)] = 4; st[low & cold & (x > .25) & (y > .30)] = 4; st[N[:, 2] < -.25] = 0
for k in (2, 4):                                                           # only what hangs together
    at = np.nonzero(st == k)[0]; s = shells(F[at], len(P)); n = np.bincount(s, minlength=len(P)); st[at[n[s] < 1500]] = 0
np.save(d + "/streams.npy", st)
for k in range(-1, len(ID)):
    m = part == k
    if m.any(): print("part", k, S["PIECES"][k] if k >= 0 else "gone", m.sum(), "box", C[m].min(0).round(2), C[m].max(0).round(2))
print("streams", np.bincount(st))
