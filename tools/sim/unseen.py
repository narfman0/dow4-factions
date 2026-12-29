#!/usr/bin/env python3
"""How well sim.py predicts a matchup it was never tuned on: unseen.py <unitcards.json> <results.jsonl>..."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim as X

S = X.Sim(sys.argv[1]); d = X.Data(S, X.real(sys.argv[2:])); n = len(d.rows); off = np.array([np.log(r["wx"] / r["wy"]) for r in d.rows])
pair = np.array([r["x"] + "-" + r["y"] for r in d.rows]); tier = np.array([r["tier"] for r in d.rows]); pl, ps = np.zeros(len(d.f)), np.zeros(n)
for p in np.unique(pair):
    t = X.fit(S, d, pair != p, sweeps=5); l, s = S.run(d.F, t, 4); h = pair == p; pl[h[d.f]] = l[h[d.f]]; ps[h] = s[h]
m = X.score(d, pl, ps, np.arange(n), "matchup never seen"); close = np.abs(d.m) < 0.5
if close.sum() > 10: X.score(d, pl, ps, np.where(close)[0], f"  of these the {close.sum()} close fights")
b = []
for k in np.unique(tier):
    for p in np.unique(pair):
        i = (tier == k) & (pair == p)
        if not i.any(): continue
        e = m[i] - d.m[i]; x = off[i] - off[i].mean(); sl = max(0.4, (x @ d.m[i]) / (x @ x)); b.append(e.mean())
        print(f"  {k} {p}: margin real {d.m[i].mean():+.2f} sim {m[i].mean():+.2f}, off {e.mean():+.2f} (chance +-{1.96 * e.std() / np.sqrt(i.sum()):.2f})")
print(f"typical matchup error in margin {np.sqrt(np.mean(np.square(b))):.2f}; about 0.09 margin = 10 % of the budget")
