#!/usr/bin/env python3
"""Test fights of the primarchs (docs/avatars-plan.md): is he even with a mixed army of his price? Real game, arena mode (tools/arena.sh).

    tools/primarch_fights.py plan <unitcards.json> <arena.tsv> <plan.jsonl> [--seed n]     makes the list of fights
    tools/primarch_fights.py plan --avatar <unitcards.json> <arena.tsv> <plan.jsonl>       the avatar, the primarch and both (DOW4_PACKS = folder of the
                                                                                           test copy tools/avatar_pack.py --belfry made)
    tools/primarch_fights.py report <plan.jsonl> <arena.jsonl>                             reads the results

Two kinds of fight, half of them with the sides changed:
  alone   the hero against a random mixed army of a stock faction
  army    the hero with an army of his faction against the same army plus a random mixed one
With --avatar five others, all against stock factions:
  avatar, both              he alone, and he with the primarch, against a random mixed army
  avatar-at, both-at, primarch-at    the same, and the primarch, against squads and vehicles made for killing armour (AT)
His price is his building's plus the squads that fill it.
The other side's money is his price (requisition + 5 x power, as in dow4-balance) times 0.5 to 2; stock factions get the exchange rate of
dow4-balance on top. The report looks for the factor at which the fight is even: 1.0 = worth his price, 1.3 = worth 30 % more.
Both sides use their abilities by themselves ("set abilities 1"), and the hero his Roar, Charge and the like as a person would ("set hands 1").
"""
import argparse, collections, json, math, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPOTS = [(-142, 47), (202, -201), (-22, 23), (90, -89), (314, -105), (-14, -201), (218, 15), (242, 151), (-62, -337)]   # open ground, OrkTest
STOCK = ("spm", "ork", "adm", "nec")


def balance():
    home = os.environ.get("DOW4_BALANCE") or os.path.join(HERE, "..", "..", "dow4-balance")
    sys.path.insert(0, os.path.join(home, "tools"))
    import arena_plan
    return arena_plan, json.load(open(os.path.join(home, "data", "rates.json")))["late"]


def heroes(folder):
    """pack id -> (hero, worth of his price) from the packs' own tables."""
    r = {}
    for d in sorted(os.listdir(folder)):
        f = os.path.join(folder, d, "pack", "units.json")
        if not os.path.exists(f): continue
        t = json.loads(re.sub(r"^\s*//.*$", "", open(f).read(), flags=re.M))
        for o in t.get("offers", []):
            if o.get("needs"): r[o["unit"].split("_")[1]] = (o["unit"], o["price"][0] + 5 * o["price"][1])
    return r


def mixed(ap, rng, roster, budget):
    """A random army of at least three squads of at least two kinds."""
    for _ in range(200):
        a = ap.army(rng, roster, "late", budget)
        if a and len(a[0]) >= 3 and len({u for u, _ in a[0]}) >= 2: return [u for u, _ in a[0]], a[1]
    return [u for u, _ in a[0]], a[1]


def text(ids):
    return ",".join(f"{u}*{n}" for u, n in collections.Counter(ids).items())


# what each stock faction buys against armour: the game's own marks Role_AntiVehicle and NTag_AntiArmor_Strong, without the suicide squig and the C'tan
AT = {"spm": ("eradic_meltarifle", "repulsorexec"), "ork": ("flashgitz", "meganob", "gunwagon", "beastboy"),
      "adm": ("katabreach", "dunecrawler"), "nec": ("destroyerskorpekh", "destroyerhvylok", "doomstalker")}


def avatars(a, folder, ap, rates, roster, rng):
    """The fights of the avatar whose altar stands in a pack's table."""
    prime = heroes(folder); fights = []
    for d in sorted(os.listdir(folder)):
        f = os.path.join(folder, d, "pack", "units.json")
        if not os.path.exists(f): continue
        for t in json.loads(re.sub(r"^\s*//.*$", "", open(f).read(), flags=re.M)).get("altars", {}).values():
            him, worth = t["unit"], t["full"] + t["price"][0] + 5 * t["price"][1]
            hero, cost = prime[him.split("_")[1]]
            print(f"{him} is worth {worth}, {hero} {cost}")
            kinds = [("avatar", [him], worth, 24, 1), ("avatar-at", [him], worth, 24, 0), ("both", [him, hero], worth + cost, 20, 1),
                     ("both-at", [him, hero], worth + cost, 16, 0), ("primarch-at", [hero], cost, 16, 0)]
            for kind, side, price, many, any_ in kinds:
                for n in range(max(4, round(many * a.share))):
                    f, foe = [0.6, 0.8, 0.9, 1.0, 1.1, 1.25, 1.5][n % 7] * rng.uniform(0.95, 1.05), STOCK[n % 4]
                    r = roster[foe] if any_ else {u: e for u, e in roster[foe].items() if any(k in u for k in AT[foe])}
                    army, w = mixed(ap, rng, r, price * f * rates[foe])
                    fights.append(dict(kind=kind, hero=side[0], foe=foe, factor=w / price / rates[foe], x=side, y=army))
    return fights


def plan(a):
    folder = os.environ["DOW4_PACKS"]
    ap, rates = balance()
    _, roster, _ = ap.load(a.cards)
    rng = random.Random(a.seed); fights = []
    factors = [0.5, 0.71, 0.87, 1.0, 1.15, 1.41, 2.0]
    if a.avatar: fights = avatars(a, folder, ap, rates, roster, rng)
    for pid, (hero, worth) in heroes(folder).items() if not a.avatar else ():
        for n in range(12):
            f, foe = factors[n % 7] * rng.uniform(0.95, 1.05), STOCK[n % 4]
            army, w = mixed(ap, rng, roster[foe], worth * f * rates[foe])
            fights.append(dict(kind="alone", hero=hero, foe=foe, factor=w / worth / rates[foe], x=[hero], y=army))
        for n in range(8):
            f = factors[n % 7] * rng.uniform(0.95, 1.05)
            base, _ = mixed(ap, rng, roster[pid], worth)
            army, w = mixed(ap, rng, roster[pid], worth * f)
            fights.append(dict(kind="army", hero=hero, foe=pid, factor=w / worth, x=[hero] + base, y=base + army))
    rng.shuffle(fights)
    with open(a.tsv, "w") as o, open(a.plan, "w") as p:
        o.write("set\ttimeout\t150\nset\treal\t" + str(a.real) + "\nset\tabilities\t1\nset\thands\t1\n")
        for x, y in SPOTS: o.write(f"spot\t{x}\t{y}\n")
        for i, f in enumerate(fights):
            f.update(id=f"p{a.seed}.{i}", swap=bool(i % 2))
            p.write(json.dumps(f) + "\n")
            one, two = (f["y"], f["x"]) if f["swap"] else (f["x"], f["y"])
            o.write(f"fight\t{f['id']}\t{[25, 40][i // 2 % 2]}\t{text(one)}\t{text(two)}\n")
    print(len(fights), "fights")


def even(points):
    """Factor at which the margin is nil: a line through margin over log(factor), and its 95 % range from redrawn fights."""
    def fit(ps):
        n = len(ps); mx = sum(p[0] for p in ps) / n; my = sum(p[1] for p in ps) / n
        v = sum((p[0] - mx) ** 2 for p in ps); s = sum((p[0] - mx) * (p[1] - my) for p in ps) / v if v else 0
        return math.exp(min(3, max(-3, mx - my / s))) if s < -0.05 else float("nan")
    rng = random.Random(1); ps = [(math.log(f), m) for f, m in points]
    b = sorted(x for x in (fit([rng.choice(ps) for _ in ps]) for _ in range(1000)) if x == x)
    return fit(ps), (b[25 * len(b) // 1000], b[974 * len(b) // 1000]) if len(b) > 500 else (float("nan"),) * 2


def report(a):
    todo = {f["id"]: f for f in map(json.loads, open(a.plan))}
    rows, bad = [], 0
    for l in open(a.results, encoding="utf-8"):
        try: r = json.loads(l)
        except ValueError: continue
        f = todo.get(r["id"])
        if f is None: continue
        x, y = (r["b"], r["a"]) if f["swap"] else (r["a"], r["b"])
        if len(x) != len(f["x"]) or len(y) != len(f["y"]): bad += 1; continue
        left = lambda side: sum(min(1, s[2] / s[1]) for s in side) / len(side)  # noqa: E731
        rows.append({**f, "margin": left(x) - left(y), "s": r["s"], "end": r["end"]})
    print(f"{len(rows)} of {len(todo)} fights, {bad} left out (a squad did not appear), {sum(r['end'] == 'time' for r in rows)} ran out of time")

    def line(name, rs):
        if len(rs) < 4: return
        e, (lo, hi) = even([(r["factor"], r["margin"]) for r in rs])
        near = [r for r in rs if 0.8 <= r["factor"] <= 1.25]
        print(f"{name:34} {len(rs):4} fights  even at {e:4.2f} x his price ({lo:4.2f}-{hi:4.2f})   near his price: won {sum(r['margin'] > 0 for r in near)} of {len(near)}"
              f"   seconds {sum(r['s'] for r in rs) / len(rs):3.0f}")
    for kind in ("alone", "army", "avatar", "avatar-at", "both", "both-at", "primarch-at"):
        rs = [r for r in rows if r["kind"] == kind]
        line(kind, rs)
        if kind != "army":
            for s in STOCK: line("  against " + s, [r for r in rs if r["foe"] == s])
        if kind not in ("alone", "army"): continue
        for h in sorted({r["hero"] for r in rs}): line("  " + h, [r for r in rs if r["hero"] == h])


def main():
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="what", required=True)
    q = s.add_parser("plan"); q.add_argument("cards"); q.add_argument("tsv"); q.add_argument("plan"); q.add_argument("--seed", type=int, default=1)
    q.add_argument("--real", type=int, default=900, help="no new fight after this many real seconds")
    q.add_argument("--avatar", action="store_true"); q.add_argument("--share", type=float, default=1, help="this share of the avatar's fights")
    q = s.add_parser("report"); q.add_argument("plan"); q.add_argument("results")
    a = p.parse_args(); globals()[a.what](a)


if __name__ == "__main__":
    main()
