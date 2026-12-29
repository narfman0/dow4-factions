#!/usr/bin/env python3
"""Balance numbers from arena fights.

    tools/arena_report.py rates  <unitcards.json> <rates.json> <results.jsonl>...   exchange rates of the stock factions
    tools/arena_report.py matrix <unitcards.json> <rates.json> <out prefix> <results.jsonl>...   every matchup
    tools/arena_report.py units  <unitcards.json> <rates.json> <results.jsonl>...   which units pull their faction up or down

edge: how much stronger x is than y for the same money, as a share: +0.10 = y needs 10 % more to be even. Measured from
the margin of each fight (share of the army's worth still standing, x minus y) against the known difference of the budgets.
The rates put the four stock factions level first (their economies differ, so equal prices are not equal strength), and a
pack plays with its donor's rate.
"""
import collections, importlib.util, json, math, os, random, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("plan", HERE + "/arena_plan.py"); plan = importlib.util.module_from_spec(spec); spec.loader.exec_module(plan)
STOCK = list(plan.STOCK)
OK, CLOSE = 0.10, 0.20       # |edge| under 10 % = even, under 20 % = watch


def read(files, roster, bad):
    rows = []
    for fn in files:
        for l in open(fn):
            r = json.loads(l)
            # a side that did not come out complete says nothing about balance
            if len(r["a"]) != r["want"][0] or len(r["b"]) != r["want"][1]:
                bad[r["x"], r["y"]] += 1; continue
            left = []
            for side, fac in (("a", r["x"]), ("b", r["y"])):
                w = [roster[fac][u]["worth"] for u, _, _ in r[side]]
                left.append(sum(wi * min(1.0, max(0.0, h1 / h0)) for wi, (_, h0, h1) in zip(w, r[side])) / sum(w))
            r["m"] = left[0] - left[1]
            r["win"] = 1.0 if r["m"] > 0.02 else 0.0 if r["m"] < -0.02 else 0.5
            rows.append(r)
    return rows


def offsets(rows, donor, rates):
    return np.array([math.log(r["wx"] / rates[r["tier"]][donor[r["x"]]]) - math.log(r["wy"] / rates[r["tier"]][donor[r["y"]]]) for r in rows])


def slope(rows, d, key):
    """Margin per unit of log budget, inside the pairs (one line per pair, one common slope)."""
    m = np.array([r["m"] for r in rows]); g = collections.defaultdict(list)
    for i, r in enumerate(rows): g[key(r)].append(i)
    num = den = 0.0
    for idx in g.values():
        if len(idx) < 4: continue
        x, y = d[idx] - d[idx].mean(), m[idx] - m[idx].mean()
        num += x @ y; den += x @ x
    if not den: sys.exit("fewer than 4 fights in every matchup: use tools/sim/packs.py, or more fights")
    return num / den


def edges(rows, d, a):
    """Per pair: edge in log units, its standard error, wins, fights."""
    g = collections.defaultdict(list)
    for i, r in enumerate(rows): g[r["x"], r["y"]].append(i)
    m = np.array([r["m"] for r in rows]); out = {}
    res = {k: m[i] - a * d[i] for k, i in g.items()}
    pooled = math.sqrt(sum(((v - v.mean()) ** 2).sum() for v in res.values()) / max(1, sum(len(v) - 1 for v in res.values())))
    for k, v in res.items():
        n = len(v); sd = math.sqrt((((v - v.mean()) ** 2).sum() + 8 * pooled ** 2) / (n - 1 + 8))      # small samples lean on the common scatter
        out[k] = (v.mean() / a, sd / a / math.sqrt(n), sum(rows[i]["win"] for i in g[k]), n)
    return out, pooled / a


def cmd_rates(cards, ratefile, files):
    _, roster, donor = plan.load(cards); bad = collections.Counter()
    rows = [r for r in read(files, roster, bad) if r["x"] in STOCK and r["y"] in STOCK]
    print("fights", len(rows), "left out", dict(bad)); rates = {}
    for tier in sorted({r["tier"] for r in rows}):
        t = [r for r in rows if r["tier"] == tier]
        d = offsets(t, donor, {tier: {k: 1.0 for k in STOCK}})
        a = slope(t, d, lambda r: (r["x"], r["y"])); e, scatter = edges(t, d, a)
        # x and y are even when log bx - log by = -edge: rate_x / rate_y = exp(-edge)
        A, b, w = [], [], []
        for (x, y), (ed, se, _, _) in e.items():
            A.append([(s == x) - (s == y) for s in STOCK[1:]]); b.append(-ed); w.append(1 / se)
        A, b, w = np.array(A, float), np.array(b), np.array(w)
        sol, *_ = np.linalg.lstsq(A * w[:, None], b * w, rcond=None); cov = np.linalg.inv((A * w[:, None]).T @ (A * w[:, None]))
        rates[tier] = {"spm": 1.0, **{s: math.exp(v) for s, v in zip(STOCK[1:], sol)}}
        print(f"\n{tier}: slope {a:.2f} margin per log budget, scatter of one fight {scatter:.2f}")
        for i, s in enumerate(STOCK[1:]): print(f"  {s}: {rates[tier][s]:.4f} (+-{100 * 1.96 * math.sqrt(cov[i, i]):.0f} %)")
        for (x, y), (ed, se, win, n) in sorted(e.items()):
            fit = -math.log(rates[tier][x] / rates[tier][y])
            print(f"  {x}-{y}: wins {win:g}/{n}, left over after the rates {100 * (math.exp(ed - fit) - 1):+.0f} % (se {100 * se:.0f}), mean seconds {np.mean([r['s'] for r in t if (r['x'], r['y']) == (x, y)]):.0f}, out of time {sum(r['end'] == 'time' for r in t if (r['x'], r['y']) == (x, y))}")
    json.dump(rates, open(ratefile, "w"), indent=1)


def phi(z): return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def analyse(cards, ratefile, files):
    _, roster, donor = plan.load(cards); rates = json.load(open(ratefile)); bad = collections.Counter()
    rows = read(files, roster, bad); out = {}
    for tier in sorted({r["tier"] for r in rows}):
        t = [r for r in rows if r["tier"] == tier]; d = offsets(t, donor, rates)
        a = slope(t, d, lambda r: (r["x"], r["y"])); e, scatter = edges(t, d, a)
        facs = sorted({f for k in e for f in k}); ix = {f: i for i, f in enumerate(facs)}
        # overall strength of a faction: least squares over its matchups, centred on the stock factions
        A = np.zeros((len(e) + 1, len(facs))); b = np.zeros(len(e) + 1)
        for j, ((x, y), (ed, se, _, _)) in enumerate(e.items()): A[j, ix[x]], A[j, ix[y]], b[j] = 1 / se, -1 / se, ed / se
        for s in STOCK:
            if s in ix: A[-1, ix[s]] = 100.0
        s, *_ = np.linalg.lstsq(A, b, rcond=None); cov = np.linalg.pinv(A.T @ A)
        out[tier] = dict(rows=t, d=d, slope=a, scatter=scatter, edges=e, strength={f: (s[i], math.sqrt(cov[i, i])) for f, i in ix.items()})
    return out, roster, donor, bad


def verdict(ed, se):
    lo, hi = math.exp(ed - 1.96 * se) - 1, math.exp(ed + 1.96 * se) - 1
    if lo > -OK / (1 + OK) and hi < OK: return "even"            # the whole interval is inside +-10 %
    if lo > OK or hi < -OK / (1 + OK): return "off"              # the whole interval is outside
    return "open"


def cmd_matrix(cards, ratefile, prefix, files):
    an, roster, donor, bad = analyse(cards, ratefile, files); js = {}
    md = ["# Arena balance\n", "edge = how much stronger the row is than the column for the same money (+10 = the column needs 10 % more). "
          "**even** = the 95 % interval lies inside +-10 %, **off** = it lies outside, **open** = more fights needed.\n"]
    for tier, r in an.items():
        e = r["edges"]; facs = sorted(r["strength"], key=lambda f: -r["strength"][f][0]); c = collections.Counter()
        md.append(f"\n## {tier}: {len(r['rows'])} fights\n\n| faction | donor | strength against stock | 95 % | wins |\n|---|---|---|---|---|")
        won = collections.Counter(); of = collections.Counter()
        for (x, y), (_, _, w, n) in e.items(): won[x] += w; won[y] += n - w; of[x] += n; of[y] += n
        for f in facs:
            s, se = r["strength"][f]
            md.append(f"| {f} | {donor[f]} | {100 * (math.exp(s) - 1):+.0f} % | {100 * (math.exp(s - 1.96 * se) - 1):+.0f} to {100 * (math.exp(s + 1.96 * se) - 1):+.0f} | {100 * won[f] / of[f]:.0f} % |")
        md.append("\n| | " + " | ".join(facs) + " |\n|" + "---|" * (len(facs) + 1)); js[tier] = {}
        for x in facs:
            line = [x]
            for y in facs:
                k, sg = ((x, y), 1) if (x, y) in e else ((y, x), -1)
                if k not in e: line.append(""); continue
                ed, se, w, n = e[k]; v = verdict(ed, se); val = 100 * (math.exp(sg * ed) - 1)
                line.append(f"{val:+.0f}" + {"even": "", "off": " ✗", "open": " ?"}[v])
                if sg == 1:
                    c[v] += 1; js[tier][f"{x}:{y}"] = dict(edge=math.exp(ed) - 1, lo=math.exp(ed - 1.96 * se) - 1, hi=math.exp(ed + 1.96 * se) - 1, win=phi(ed / r["scatter"]), wins=w, n=n, verdict=v)
            md.append("| " + " | ".join(line) + " |")
        md.append(f"\nMatchups: {c['even']} even, {c['off']} off, {c['open']} open. Margin per log budget {r['slope']:.2f}, scatter of one fight {r['scatter']:.2f}.")
    if bad: md.append(f"\nLeft out because a squad did not appear: {dict((':'.join(k), v) for k, v in bad.items())}")
    open(prefix + ".md", "w").write("\n".join(md) + "\n"); json.dump(js, open(prefix + ".json", "w"), indent=1); print("\n".join(md))


def cmd_units(cards, ratefile, files):
    """Ridge regression of the leftover margin on the share of the army's worth in each unit."""
    an, roster, donor, _ = analyse(cards, ratefile, files)
    for tier, r in an.items():
        names = sorted({u for q in r["rows"] for s in "ab" for u, _, _ in q[s]}); ix = {u: i for i, u in enumerate(names)}
        X = np.zeros((len(r["rows"]), len(names)))
        for j, q in enumerate(r["rows"]):
            for s, fac, sg, w in (("a", q["x"], 1, q["wx"]), ("b", q["y"], -1, q["wy"])):
                for u, _, _ in q[s]: X[j, ix[u]] += sg * roster[fac][u]["worth"] / w
        y = np.array([q["m"] for q in r["rows"]]) / r["slope"] - r["d"]; lam = 4.0
        H = np.linalg.inv(X.T @ X + lam * np.eye(len(names))); c = H @ X.T @ y; s2 = ((y - X @ c) ** 2).mean(); se = np.sqrt(np.diag(H @ (X.T @ X) @ H) * s2)
        print(f"\n## {tier}\n| unit | worth against its price | se | seen |\n|---|---|---|---|")
        for i in np.argsort(-c): print(f"| {names[i]} | {100 * (math.exp(c[i]) - 1):+.0f} % | {100 * se[i]:.0f} | {int((X[:, i] != 0).sum())} |")


if __name__ == "__main__":
    c, *a = sys.argv[1:] or ["-"]
    if c == "rates": cmd_rates(a[0], a[1], a[2:])
    elif c == "matrix": cmd_matrix(a[0], a[1], a[2], a[3:])
    elif c == "units": cmd_units(a[0], a[1], a[2:])
    else: sys.exit(__doc__)
