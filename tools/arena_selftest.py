#!/usr/bin/env python3
"""Checks arena_report.py on made-up fights whose true strengths are known: tools/arena_selftest.py <unitcards.json>"""
import json, math, os, random, subprocess, sys, tempfile
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import arena_plan as P

cards = sys.argv[1]; T = tempfile.mkdtemp(); units, roster, donor = P.load(cards); rng = random.Random(5)
RATE = {"spm": 1.0, "ork": 0.8, "adm": 0.5, "nec": 0.09}                      # true: budget each stock faction needs
PACK = {f: rng.uniform(-0.3, 0.3) if f not in P.STOCK else 0.0 for f in roster}   # true edge of each pack, log


def play(plan, out):
    with open(out, "w") as o:
        for l in open(plan):
            f = json.loads(l)
            z = math.log(f["wx"] / RATE[donor[f["x"]]]) - math.log(f["wy"] / RATE[donor[f["y"]]]) + PACK[f["x"]] - PACK[f["y"]] + rng.gauss(0, 0.3)
            m = math.copysign(math.sqrt(1 - math.exp(-2 * abs(z))), z)          # Lanchester's square law
            left = (max(m, 0), max(-m, 0))
            r = {k: f[k] for k in ("id", "tier", "x", "y", "wx", "wy", "swap")}
            r.update(lane=0, gap=40, s=30, end="A" if m > 0 else "B", want=[len(f["ax"]), len(f["ay"])], a=[[u, 100, 100 * left[0]] for u in f["ax"]], b=[[u, 100, 100 * left[1]] for u in f["ay"]])
            o.write(json.dumps(r) + "\n")


run = lambda *a: subprocess.run([sys.executable, *a], check=True, capture_output=True, text=True).stdout
run(f"{H}/arena_plan.py", cards, f"{T}/s.plan", "--pairs", "stock", "--n", "40", "--tier", "late"); play(f"{T}/s.plan", f"{T}/s.jsonl")
print(run(f"{H}/arena_report.py", "rates", cards, f"{T}/rates.json", f"{T}/s.jsonl"))
got = json.load(open(f"{T}/rates.json"))["late"]
run(f"{H}/arena_plan.py", cards, f"{T}/a.plan", "--pairs", "all", "--n", "30", "--tier", "late", "--rates", f"{T}/rates.json"); play(f"{T}/a.plan", f"{T}/a.jsonl")
run(f"{H}/arena_report.py", "matrix", cards, f"{T}/rates.json", f"{T}/m", f"{T}/a.jsonl")
m = json.load(open(f"{T}/m.json"))["late"]; err, inside = [], 0
for k, v in m.items():
    x, y = k.split(":"); true = PACK[x] - PACK[y] + math.log(got[donor[x]] / RATE[donor[x]]) * -1 + math.log(got[donor[y]] / RATE[donor[y]])
    true = PACK[x] - PACK[y] + math.log(got[donor[x]] / RATE[donor[x]]) - math.log(got[donor[y]] / RATE[donor[y]])
    err.append(math.log(1 + v["edge"]) - true); inside += v["lo"] <= math.exp(true) - 1 <= v["hi"]
print("rates found", {k: round(v, 3) for k, v in got.items()}, "true", RATE)
print(f"matchups {len(m)}: mean error {100*np.mean(err):+.1f} %, typical error {100*np.std(err):.1f} %, 95 % interval holds the truth in {100*inside/len(m):.0f} %")
assert inside / len(m) > 0.88 and abs(np.mean(err)) < 0.03, "the report does not find the truth"
print("ok")
