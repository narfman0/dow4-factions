#!/usr/bin/env python3
"""Paper balance, no game: every pack unit against the donor unit it was made from, for the same money.

    tools/balance_calc.py <unitcards.json> [out.md]

index = sqrt(damage ratio x toughness ratio) / price ratio, the strength of a squad under Lanchester's square law: +10 % =
ten per cent more army for the money than the donor's unit gives. Toughness = health x squad size, corrected for armour
(8 % a point against AP 2) and the invulnerable save; damage = the donor's own weapons compared one by one. Not in it:
speed, range, abilities, area damage hitting more or fewer models. tools/arena_* measures those in the game.
"""
import json, math, os, statistics as st, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena_plan as P


def damage(u):
    """Damage of all weapons, ranged and melee apart (a squad uses one or the other)."""
    d = {"Ranged": 0.0, "Melee": 0.0}
    for m in u["members"]:
        for w in m["weapons"]:
            p = w.get("projectile") or {}
            one = w["damage"] + w["blast"] + 60 * w["perSec"] * (1 if w["perMinute"] else 0) + p.get("impact", 0) + p.get("blast", 0)
            if not w["perMinute"]: one *= 60 / max(1.0, (w["cooldown"] or 0) + (w["charge"] or 0) + (w["shoot"] or 0))
            d["Melee" if "Melee" in w["type"] else "Ranged"] += m["n"] * one
    return d


def tough(u):
    hp = sum(m["n"] * m["hp"] for m in u["members"])
    through = max(0.1, 1 - 0.08 * max(0, min(10, u["armor"]) - 2))
    return hp / min(through, 1 - u["invuln"])


def main():
    units, roster, donor = P.load(sys.argv[1]); out = []; worst = []; rows = []
    for fac in sorted(roster):
        if fac in P.STOCK: continue
        base, logs = roster[donor[fac]], []
        for uid, e in roster[fac].items():
            u = units[uid]; d = u["donor"]
            if d not in base: continue
            v = units[d]; a, b = damage(u), damage(v)
            r = [a[k] / b[k] for k in a if b[k] > 0]
            dmg = math.exp(sum(math.log(x) for x in r) / len(r)) if r else 1.0
            t = tough(u) / tough(v); cost = e["worth"] / base[d]["worth"]; ix = math.log(math.sqrt(dmg * t) / cost)
            logs.append(ix); worst.append((ix, fac, uid, dmg, t, cost))
        rows.append((st.mean(logs), fac, donor[fac], len(logs), max(logs), min(logs)))
    pc = lambda x: f"{100 * (math.exp(x) - 1):+.0f} %"
    out += ["# Paper balance: packs against their donor faction\n", "| pack | donor | units | average | best unit | worst unit |", "|---|---|---|---|---|---|"]
    for m, f, d, n, hi, lo in sorted(rows, reverse=True): out.append(f"| {f} | {d} | {n} | {pc(m)} | {pc(hi)} | {pc(lo)} |")
    worst.sort(key=lambda x: -abs(x[0])); out += ["\n## Units more than 15 % off their donor\n", "| unit | index | damage | toughness | price |", "|---|---|---|---|---|"]
    out += [f"| {u} | {pc(ix)} | x{d:.2f} | x{t:.2f} | x{c:.2f} |" for ix, _, u, d, t, c in worst if abs(ix) > math.log(1.15)]
    text = "\n".join(out) + "\n"; print(text)
    if len(sys.argv) > 2: open(sys.argv[2], "w").write(text)


main()
