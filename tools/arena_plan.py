#!/usr/bin/env python3
"""Arena fights between factions: makes the list tools/arena_run.py works off.

    tools/arena_plan.py <unitcards.json> <plan.jsonl> --pairs stock|all|a:b,... --n 24 [--tier early,late] [--rates rates.json]

Armies are drawn at random from what a faction's buildings sell (no commanders, no hidden entries), for a budget. A unit is
worth its requisition + POWER x its power (Dominion for Necrons). Budgets are BASE x the donor faction's rate (rates.json,
made by arena_report.py from stock against stock) x a spread, so that the report can say how much more or less a faction
needs to be even. Tier early = headquarters and first production building; late = everything.
"""
import argparse, collections, itertools, json, math, random

POWER = 5.0
BASE = 1800.0
STOCK = {"spm": "SpaceMarine", "ork": "Ork", "adm": "AdeptusMechanicus", "nec": "Necron"}
MAX_SQUADS = 14


def load(cards):
    d = json.load(open(cards))
    units = {u["id"]: u for u in d["units"]}
    roster = collections.defaultdict(dict)
    for o in d["options"]:
        fac = o["building"].split("_")[1]
        u = units.get(o["unit"])
        if u is None or fac == "imp" or o["hidden"] or u["hero"] or not u["members"]:
            continue
        c = o["cost"]
        worth = c.get("Requisition", 0) + POWER * c.get("Power", 0) + c.get("Dominion", 0)
        if worth <= 0:
            continue
        b = o["building"].split("_", 2)[2]
        early = (b.startswith("hq_s1") or b.startswith("production1_s1")) and (fac != "nec" or o["conditions"] == 0)
        e = roster[fac].setdefault(o["unit"], {"worth": worth, "early": False})
        e["worth"] = max(e["worth"], worth)      # the first, undiscounted price
        e["early"] |= early
    donor = {}
    for fac, us in roster.items():
        donor[fac] = next(k for k, v in STOCK.items() if v == units[next(iter(us))]["faction"])
    return units, roster, donor


def army(rng, roster, tier, budget):
    """Random squads worth the budget within 4 %; the best of many draws when the prices do not allow that."""
    pool = [(u, e["worth"]) for u, e in roster.items() if tier == "late" or e["early"]]
    best = None
    for _ in range(400):
        weights = [rng.random() ** 2 + 0.02 for _ in pool]     # every army leans on a few kinds
        left, pick = budget, []
        while len(pick) < MAX_SQUADS:
            fit = [i for i, (_, w) in enumerate(pool) if w <= left * 1.04]
            if not fit:
                break
            i = rng.choices(fit, [weights[k] for k in fit])[0]
            pick.append(pool[i]); left -= pool[i][1]
        worth = sum(w for _, w in pick)
        if pick and (best is None or abs(worth - budget) < abs(best[1] - budget)):
            best = (pick, worth)
        if best and abs(best[1] / budget - 1) < 0.04:
            break
    return best


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cards"); p.add_argument("out"); p.add_argument("--pairs", default="all"); p.add_argument("--n", type=int, default=24)
    p.add_argument("--tier", default="early,late"); p.add_argument("--rates"); p.add_argument("--seed", type=int, default=1)
    p.add_argument("--spread", type=float, default=0.35, help="budgets differ by up to e^+-spread"); p.add_argument("--gap", default="25,40")
    a = p.parse_args()
    units, roster, donor = load(a.cards)
    rates = json.load(open(a.rates)) if a.rates else {}
    if a.pairs == "stock": pairs = list(itertools.combinations(STOCK, 2))
    elif a.pairs == "all": pairs = list(itertools.combinations(sorted(roster), 2))
    else: pairs = [tuple(x.split(":")) for x in a.pairs.split(",")]
    rng = random.Random(a.seed); fights = []
    gaps = [float(g) for g in a.gap.split(",")]
    for tier in a.tier.split(","):
        for x, y in pairs:
            for i in range(a.n):
                # evenly spread offsets, first army half of it up and second half of it down
                off = a.spread * (2 * (i + rng.random()) / a.n - 1)
                bx = BASE * rates.get(tier, {}).get(donor[x], DEFAULT[donor[x]]) * math.exp(off / 2)
                by = BASE * rates.get(tier, {}).get(donor[y], DEFAULT[donor[y]]) * math.exp(-off / 2)
                ax, ay = army(rng, roster[x], tier, bx), army(rng, roster[y], tier, by)
                f = {"id": f"{tier}.{x}.{y}.{a.seed}.{i}", "tier": tier, "x": x, "y": y, "swap": bool(i % 2), "gap": gaps[(i // 2) % len(gaps)],
                     "wx": round(ax[1], 1), "wy": round(ay[1], 1), "ax": [u for u, _ in ax[0]], "ay": [u for u, _ in ay[0]]}
                fights.append(f)
    rng.shuffle(fights)
    with open(a.out, "w") as o:
        for f in fights: o.write(json.dumps(f) + "\n")
    print(f"{len(fights)} fights, {len(pairs)} pairs -> {a.out}")
    for fac in sorted(roster):
        print(f"  {fac} ({donor[fac]}): {len(roster[fac])} units, {sum(e['early'] for e in roster[fac].values())} early")


# first guess of what a faction needs against Space Marines, until rates.json exists (Necrons pay in Dominion)
DEFAULT = {"spm": 1.0, "ork": 0.75, "adm": 0.6, "nec": 0.085}

if __name__ == "__main__":
    main()
