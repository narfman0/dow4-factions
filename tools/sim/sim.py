#!/usr/bin/env python3
"""Fast stand-in for the arena: squad fights on the processor, tuned on real arena fights.

    sim.py fit   <unitcards.json> <tuning.json> <results.jsonl>...   tune on real fights (with a 5-fold check on fights left out)
    sim.py check <unitcards.json> <tuning.json> <results.jsonl>...   compare with real fights it was not tuned on
    sim.py run   <unitcards.json> <tuning.json> <plan.jsonl> <out.jsonl>   fight a plan of arena_plan.py; out reads like arena results

Tuned: a few global rules, and per stock unit how much its shooting, its melee and its toughness differ from the paper
numbers (abilities, healing, bursts). A pack's unit takes the corrections of the donor unit it was made from.
"""
import collections, ctypes, json, math, os, subprocess, sys, time

import numpy as np

H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H))
import arena_plan as P

THREADS = int(os.environ.get("THREADS", 10)); KF, WF, MAXW, MAXM = 10, 20, 12, 16
CLS = ["None", "LightInfantry", "Infantry", "HeavyInfantry", "LightVehicle", "Vehicle", "HeavyVehicle", "Monster", "Hero", "Structure"]
G0 = dict(share=4.0, squadradius=10.0, accuracy=0.3, reach=6.0, first=1.0, moving=0.7, intomelee=0.8, jitter=3.0, close=0.9, retarget=0.5, overkill=0.5, minperiod=0.5, special=0.5)
LIM = dict(share=(0.5, 12), squadradius=(2, 40), accuracy=(0, 0.8), reach=(3, 14), first=(0, 4), moving=(0.1, 1), intomelee=(0.2, 1), jitter=(3, 3), close=(0.3, 1), retarget=(0, 3), overkill=(0, 1), minperiod=(0.1, 3), special=(0, 2))
GO = list(G0)[:11]


def lib():
    so, c = f"{H}/fight.so", f"{H}/fight.c"
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(c):
        subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fopenmp", "-shared", "-fPIC", "-o", so, c, "-lm"], check=True)
    return ctypes.CDLL(so)


D = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_double)); I = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_int))


class Sim:
    def __init__(self, cards):
        self.units, self.roster, self.donor = P.load(cards); self.L = lib(); self.ids = []; self.ix = {}

    def kinds(self, names):
        for u in names:
            if u not in self.ix: self.ix[u] = len(self.ids); self.ids.append(u)

    def base(self, u):
        d = self.units[u]["donor"]; return d if d and d in self.units else u

    def tables(self, g):
        n = len(self.ids); K = np.zeros((n, KF)); W = np.zeros((n, MAXW, WF)); NW = np.zeros(n, np.int32); HP = np.zeros((n, MAXM))
        for i, uid in enumerate(self.ids):
            u = self.units[uid]; hp = [m["hp"] for m in u["members"] for _ in range(m["n"])][:MAXM]; HP[i, :len(hp)] = hp; ws = []
            for m in u["members"]:
                for w in m["weapons"]:
                    if not w["usage"] & 2 or w["type"] == "Charge": continue      # not in skirmish
                    kind = 1 if w["type"] == "Melee" else 2 if w["type"] == "Special" else 0
                    per = (w["cooldown"] or 0) + (w["charge"] or 0) + (w["shoot"] or 0); per1 = max(per, g["minperiod"])
                    one = w["damage"] / 60 if w["perMinute"] else w["damage"] / per1
                    area = w["blast"] / 60 if w["perMinute"] or per == 0 else w["blast"] / per1; rad, ap = w["radius"], w["ap"]; p = w.get("projectile")
                    if p:
                        one += p["impact"] / per1
                        if p["blast"] and not area: area, rad = p["blast"] / per1, p["radius"]
                    f = m["n"] * (g["special"] if kind == 2 else 1.0); st = w["state"] & 3
                    if one * f + area * f <= 0: continue
                    ws.append([kind, one * f, area * f, rad, ap, w["min"] or 0, w["max"] or 0, 0 if st in (0, 3) else st, 0, 0] + (w["eff"] + [1] * 10)[:10])
            ws.sort(key=lambda v: -(v[1] + v[2])); NW[i] = min(len(ws), MAXW)
            for j, v in enumerate(ws[:MAXW]): W[i, j] = v
            ranged = sum(v[1] + v[2] for v in ws if v[0] != 1); melee = sum(v[1] + v[2] for v in ws if v[0] == 1)
            wants = u["style"] == "Melee" or ranged == 0
            K[i, :8] = [u["armor"], u["invuln"], u["range"] or 0, u["meleeSpecialist"], wants and melee > 0, CLS.index(u["tag"]) if u["tag"] in CLS else 2, len(hp), max(m["speed"] for m in u["members"])]
        return K, W, NW, HP

    def load(self, fights):
        """fights: (first army, second army, gap); arrays for run()."""
        self.kinds(u for a, b, _ in fights for u in a + b); off = [0]; k = []
        for a, b, _ in fights: k += [self.ix[u] for u in a + b]; off.append(len(k))
        return np.array(off, np.int32), np.array([len(a) for a, _, _ in fights], np.int32), np.array(k, np.int32), np.array([g for _, _, g in fights], float)

    def run(self, F, t, seeds=2, tables=None):
        off, na, k, gap = F; K, W, NW, HP = tables or self.tables(t["g"])
        v = lambda s: np.array([math.exp(t["u"].get(self.base(u), {}).get(s, 0.0)) for u in self.ids])
        atk, mel, de = v("shoot"), v("melee"), v("tough"); G = np.array([t["g"][x] for x in GO] + [0.0]); left = np.zeros(len(k)); secs = np.zeros(len(gap))
        self.L.run(D(K), D(W), I(NW), D(HP), D(atk), D(mel), D(de), D(G), len(gap), I(off), I(na), I(k), D(gap), ctypes.c_double(150.0), seeds, THREADS, D(left), D(secs))
        return left, secs


def real(files):
    out = []
    for fn in files:
        for l in open(fn):
            r = json.loads(l)
            if len(r["a"]) == r["want"][0] and len(r["b"]) == r["want"][1]: out.append(r)
    return out


class Data:
    """Real fights as arrays."""
    def __init__(self, S, rows):
        self.rows = rows; self.F = S.load([([u for u, _, _ in r["a"]], [u for u, _, _ in r["b"]], r["gap"]) for r in rows]); off, na, k, _ = self.F
        self.left = np.array([min(1, max(0, h1 / h0)) for r in rows for _, h0, h1 in r["a"] + r["b"]]); self.secs = np.array([r["s"] for r in rows])
        w = []
        for r in rows:
            for side, fac in (("a", r["x"]), ("b", r["y"])):
                c = np.array([S.roster[fac][u]["worth"] for u, _, _ in r[side]]); w += list((1 if side == "a" else -1) * c / c.sum())
        self.w = np.array(w); self.f = np.repeat(np.arange(len(rows)), np.diff(off)); self.n = np.diff(off); self.m = self.margin(self.left)

    def margin(self, left): return np.bincount(self.f, self.w * left, len(self.rows))

    def loss(self, left, secs):
        m = (self.margin(left) - self.m) ** 2; sq = np.bincount(self.f, (left - self.left) ** 2, len(self.rows)) / self.n
        return m + 0.5 * sq + 0.05 * np.log((secs + 5) / (self.secs + 5)) ** 2


def fit(S, d, mask, sweeps=6, log=None):
    """Coordinate search; a unit's correction costs, so that it stays near the paper numbers without evidence."""
    t = dict(g=dict(G0), u={}); names = sorted({S.base(u) for u in S.ids}); seen = {u: set() for u in names}
    for i, r in enumerate(d.rows):
        if mask[i]:
            for u, _, _ in r["a"] + r["b"]: seen[S.base(u)].add(i)
    step = {("g", k): 0.25 for k in G0 if LIM[k][0] < LIM[k][1]}
    step.update({("u", u, s): 0.3 for u in names if seen[u] for s in ("shoot", "melee", "tough")})
    pen = lambda: 0.12 * sum(v * v for u in t["u"].values() for v in u.values())
    tab = S.tables(t["g"]); full = lambda: d.loss(*S.run(d.F, t, tables=tab))[mask].sum() + pen(); best = full()
    for sw in range(sweeps):
        for key in step:
            for sign in (1, -1):
                if key[0] == "g":
                    k = key[1]; old = t["g"][k]; lo, hi = LIM[k]; t["g"][k] = min(hi, max(lo, old * math.exp(sign * step[key]) if old > 0.02 else old + sign * 0.05))
                    if t["g"][k] == old: continue
                    otab = tab
                    if k in ("minperiod", "special"): tab = S.tables(t["g"])
                else:
                    c = t["u"].setdefault(key[1], {}); old = c.get(key[2], 0.0); c[key[2]] = old + sign * step[key]
                v = full()
                if v < best - 1e-9: best = v; step[key] *= 1.3; break
                if key[0] == "g": t["g"][k] = old; tab = otab
                else: c[key[2]] = old
            else: step[key] *= 0.5
        if log: print(f"  sweep {sw + 1}: loss {best / mask.sum():.4f}", flush=True)
    return t


def score(d, left, secs, idx, tag):
    m, r = d.margin(left)[idx], d.m[idx]; big = np.abs(r) > 0.02
    print(f"{tag}: winner right {100 * np.mean(np.sign(m[big]) == np.sign(r[big])):.0f} %, typical margin error {np.sqrt(np.mean((m - r) ** 2)):.2f} (always guessing the mean: {r.std():.2f}), correlation {np.corrcoef(m, r)[0, 1]:.2f}, length off by x{math.exp(np.mean(np.abs(np.log((secs[idx] + 5) / (d.secs[idx] + 5))))):.2f}", flush=True)
    return m


def asresults(S, plan, F, left, secs):
    off = F[0]
    for i, f in enumerate(plan):
        a, b = f["ax"], f["ay"]; l = left[off[i]:off[i + 1]]
        yield {**{k: f[k] for k in ("id", "tier", "x", "y", "wx", "wy", "swap")}, "gap": f["gap"], "s": round(float(secs[i]), 1), "end": "sim", "want": [len(a), len(b)],
               "a": [[u, 100, round(100 * float(v), 2)] for u, v in zip(a, l)], "b": [[u, 100, round(100 * float(v), 2)] for u, v in zip(b, l[len(a):])]}


def main():
    c, cards, tuning, *files = sys.argv[1:]; S = Sim(cards)
    if c == "fit":
        d = Data(S, real(files)); n = len(d.rows); fold = np.random.default_rng(3).permutation(n) % 5; pl, ps = np.zeros(len(d.f)), np.zeros(n); t0 = time.time()
        l, s = S.run(d.F, dict(g=dict(G0), u={})); print(f"{n} fights in {time.time() - t0:.2f} s"); score(d, l, s, np.arange(n), "untuned      ")
        for k in range(5):
            t = fit(S, d, fold != k); l, s = S.run(d.F, t, 4); pl[fold[d.f] == k] = l[fold[d.f] == k]; ps[fold == k] = s[fold == k]
        score(d, pl, ps, np.arange(n), "fights left out")
        t = fit(S, d, np.ones(n, bool), log=True); l, s = S.run(d.F, t, 4); score(d, l, s, np.arange(n), "tuned on all "); json.dump(t, open(tuning, "w"), indent=1)
        print({k: round(v, 2) for k, v in t["g"].items()}, f"{time.time() - t0:.0f} s"); np.savez(tuning + ".cv.npz", left=pl, secs=ps)
    elif c == "check":
        d = Data(S, real(files)); l, s = S.run(d.F, json.load(open(tuning)), 8); score(d, l, s, np.arange(len(d.rows)), "check"); m = d.margin(l); g = collections.defaultdict(list)
        for i, r in enumerate(d.rows): g[r["tier"], r["x"], r["y"]].append(i)
        for k, i in sorted(g.items()): print("  ", *k, f"n {len(i)}: margin real {d.m[i].mean():+.2f}, sim {m[i].mean():+.2f}")
    elif c == "run":
        plan = [json.loads(l) for l in open(files[0])]; F = S.load([(f["ax"], f["ay"], f["gap"]) for f in plan]); t0 = time.time(); l, s = S.run(F, json.load(open(tuning)), 8)
        with open(files[1], "w") as o:
            for r in asresults(S, plan, F, l, s): o.write(json.dumps(r) + "\n")
        print(f"{len(plan)} fights in {time.time() - t0:.2f} s")


if __name__ == "__main__": main()
