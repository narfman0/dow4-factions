#!/usr/bin/env python3
"""Tune with some packs hidden, predict the hidden ones: holdpacks.py <cards> <fold 0-3 or sum> <out dir> <stock results>... -- <pack results>..."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim as X
cards, fold, out, *rest = sys.argv[1:]; i = rest.index("--"); S = X.Sim(cards)
rows = X.real(rest[:i]); ns = len(rows); rows += X.real(rest[i + 1:]); d = X.Data(S, rows); n = len(rows); pk = sorted({r["x"] for r in rows[ns:]}); grp = {p: k % 4 for k, p in enumerate(pk)}
hid = np.array([-1] * ns + [grp[r["x"]] for r in rows[ns:]])
if fold != "sum":
    t = X.fit(S, d, hid != int(fold), sweeps=6); l, s = S.run(d.F, t, 8); np.savez(f"{out}/hold{fold}.npz", l=l, s=s); sys.exit()
l, s = np.zeros(len(d.f)), np.zeros(n)
for k in range(4):
    z = np.load(f"{out}/hold{k}.npz"); h = hid == k; l[h[d.f]] = z["l"][h[d.f]]; s[h] = z["s"][h]
idx = np.arange(ns, n); m = X.score(d, l, s, idx, "packs never seen"); c = np.array([j for j in idx if abs(d.m[j]) < .5]); X.score(d, l, s, c, f"  the {len(c)} close ones")
SL = {"early": 1.85, "late": 1.48}; e = (m - d.m[idx]) / np.array([SL[rows[j]["tier"]] for j in idx]); v = []; noise = []
for p in pk:
    q = np.array([rows[j]["x"] == p for j in idx]); v.append(e[q].mean()); noise.append(e[q].var(ddof=1) / q.sum()); print(f"  {p}: simulator off by {100*v[-1]:+.0f} % of the budget (+-{196*math.sqrt(noise[-1]):.0f})")
print(f"typical difference {100*np.sqrt(np.mean(np.square(v))):.0f} %, chance alone would give {100*math.sqrt(np.mean(noise)):.0f} %")
