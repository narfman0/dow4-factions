#!/usr/bin/env python3
"""Packs against the stock factions, few fights per matchup: real strength per pack beside what sim.py says for the same armies.
packs.py <unitcards.json> <rates.json> <tuning.json> <stock results for the slope> <pack results.jsonl>"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim as X
cards, rates, tuning, stock, packs = sys.argv[1:]; R = json.load(open(rates)); S = X.Sim(cards); T = json.load(open(tuning))
don = lambda f: S.donor[f]
def off(rows): return np.array([math.log(r["wx"] / R[r["tier"]][don(r["x"])]) - math.log(r["wy"] / R[r["tier"]][don(r["y"])]) for r in rows])
s = X.Data(S, X.real([stock])); so = off(s.rows); st = np.array([r["tier"] for r in s.rows]); pr = np.array([r["x"] + r["y"] for r in s.rows]); sl = {}
for t in np.unique(st):
    a = b = 0.0
    for p in np.unique(pr):
        i = (st == t) & (pr == p); x = so[i] - so[i].mean(); a += x @ s.m[i]; b += x @ x
    sl[t] = a / b
allrows = [json.loads(l) for l in open(packs)]; d = X.Data(S, X.real([packs])); n = len(d.rows); print(f"{len(allrows)} fights, {len(allrows) - n} left out, slopes", {k: round(float(v), 2) for k, v in sl.items()})
l, sec = S.run(d.F, T, 8); X.score(d, l, sec, np.arange(n), "all pack fights"); pm = d.margin(l); o = off(d.rows); tier = np.array([r["tier"] for r in d.rows]); pack = np.array([r["x"] for r in d.rows]); opp = np.array([r["y"] for r in d.rows])
c = np.abs(d.m) < 0.5; X.score(d, l, sec, np.where(c)[0], f"  the {c.sum()} close ones")
q = np.array([sl[t] for t in tier]); re = d.m / q - o; se = pm / q - o; err = se - re; boot = lambda v: 1.96 * v.std(ddof=1) / math.sqrt(len(v))
print("\npack: real strength (95 %), simulator, difference (95 %), in % of the budget")
g = {}
for t in ("early", "late", None):
    print("##", t or "both")
    for p in np.unique(pack):
        i = (pack == p) & ((tier == t) if t else True); g[t, p] = (re[i].mean(), se[i].mean())
        print(f"  {p} n {i.sum()}: real {100*re[i].mean():+.0f} (+-{100*boot(re[i]):.0f})  sim {100*se[i].mean():+.0f}  diff {100*err[i].mean():+.0f} (+-{100*boot(err[i]):.0f})")
    v = np.array([x for (k, _), x in g.items() if k == t]); print(f"  over the packs: correlation {np.corrcoef(v.T)[0,1]:.2f}, typical difference {100*np.sqrt(np.mean((v[:,0]-v[:,1])**2)):.0f} %, common part {100*(v[:,1]-v[:,0]).mean():+.0f} %")
print("## by opponent"); [print(f"  {t} {y}: real {100*re[i].mean():+.0f} sim {100*se[i].mean():+.0f} diff {100*err[i].mean():+.0f} (+-{100*boot(err[i]):.0f})") for t in np.unique(tier) for y in np.unique(opp) for i in [(tier == t) & (opp == y)]]
# units whose presence goes with a simulator error: positive = the simulator overrates them
names = sorted({u for r in d.rows for u, _, _ in r["a"] + r["b"]}); base = sorted({S.base(u) for u in names})
for title, key in (("pack units", lambda u, side: u if side else None), ("donor kinds, both sides", lambda u, side: S.base(u))):
    ks = names if title[0] == "p" else base; ix = {u: i for i, u in enumerate(ks)}; M = np.zeros((n, len(ks)))
    for j, r in enumerate(d.rows):
        for sg, side, fac, w in ((1, "a", r["x"], r["wx"]), (-1, "b", r["y"], r["wy"])):
            for u, _, _ in r[side]:
                k = key(u, side == "a")
                if k: M[j, ix[k]] += sg * S.roster[fac][u]["worth"] / w
    H = np.linalg.inv(M.T @ M + 1.0 * np.eye(len(ks))); co = H @ M.T @ err; sd = np.sqrt(np.diag(H @ M.T @ M @ H) * ((err - M @ co) ** 2).mean())
    z = co / np.maximum(sd, 1e-9); seen = (M != 0).sum(0); print(f"## simulator error by {title}")
    for i in sorted(range(len(ks)), key=lambda i: -abs(z[i]))[:10]: print(f"  {ks[i]}: {100*co[i]:+.0f} (se {100*sd[i]:.0f}), in {seen[i]} fights")
