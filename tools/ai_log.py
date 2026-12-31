#!/usr/bin/env python3
"""What the computer players of finished matches built, bought and used (docs/ai/README.md).

    tools/ai_log.py <run dir>...                 per slot: units with the minute each came out, buildings, abilities used, purchases
    tools/ai_log.py --never <run dir>...         per faction over all runs together: what it makes and never bought, what it never used
    tools/ai_log.py --json <run dir>...          the same as JSON, for dow4-balance (tools/economy_check.py)

Reads spawns.tsv (AutoPlay) and factions/factions.log. Which units and abilities a faction could have comes from the pack repositories beside this
one ($PACKS_FROM: another folder of them), through the tables the packs are made of.
"""
import collections, csv, glob, json, os, re, sys

LEVEL = ["very easy", "easy", "medium", "hard", "insane"]


def read(run):
    log = open(run + "/factions/factions.log", errors="replace").read()
    try: q = json.load(open(run + "/request.taken.json"))
    except OSError: q = {}
    slots = {}
    for s, name, donor in re.findall(r"slot (\d+) plays ([^(\n]+) \(\d+ in the lobby\): (\w+) rules", log): slots[int(s)] = {"name": name.strip(), "donor": donor}
    for a in (r"resource (\w+) slot (\d+):", r" ai (\w+) slot (\d+):"):
        for i, s in re.findall(a, log):
            if int(s) in slots and i != "stock": slots[int(s)].setdefault("pack", i)
    rows = list(csv.DictReader(open(run + "/spawns.tsv"), delimiter="\t"))
    clock = [(0.0, 0.0)]                                                  # AutoPlay's seconds are real ones: ticks.tsv says how many ticks went by
    try:
        for x in csv.DictReader(open(run + "/ticks.tsv"), delimiter="\t"):
            if x["span"] == "run": continue
            at, span, n = float(x["seconds"]), float(x["span"].rstrip("s")), int(x["ticks"])
            if len(clock) == 1: clock = [(at - span, 0.0)]
            clock.append((at, clock[-1][1] + n / 16))
    except OSError: pass
    if len(clock) < 2: raise ValueError("no ticks.tsv: no telling when what happened")

    def game(sec):
        for (a, x), (b, y) in zip(clock, clock[1:]):
            if sec <= b: return x + (y - x) * max(0, sec - a) / max(1e-6, b - a)
        return clock[-1][1]

    out = {"run": os.path.basename(run.rstrip("/")), "scenario": q.get("scenario", ""), "seconds": 0, "slots": {}}
    for r in rows:
        s = int(r["slot"]); t = game(float(r["seconds"])); out["seconds"] = max(out["seconds"], t)
        if s < 1: continue
        e = out["slots"].setdefault(s, {"level": (q.get("difficulty") or {}).get(str(s)), "units": [], "buildings": [], "abilities": {}, "bought": [], "state": []})
        # the spawn is logged with the id it was asked for: on a pack's slot that can still be the donor's
        (e["units"] if r["kind"] == "unit" else e["buildings"]).append([round(t, 1), r["identifier"]])
    for s, e in out["slots"].items():
        p = slots.get(s, {}); ids = collections.Counter(i.split("_")[1] for _, i in e["buildings"] if "_hq" in i)
        e["faction"] = p.get("pack") or (ids.most_common(1)[0][0] if ids else "?")
        e["donor"] = {"SpaceMarine": "spm", "Ork": "ork", "AdeptusMechanicus": "adm", "Necron": "nec"}.get(p.get("donor"), e["faction"])
    for s, who, abi, n in re.findall(r"ability uses: slot (\d+)\t(\S+)\t(\S+)\t(\d+)", log):
        if int(s) in out["slots"]: a = out["slots"][int(s)]["abilities"]; a[f"{who} {abi}"] = max(int(n), a.get(f"{who} {abi}", 0))
    for s, tk, ph, what in re.findall(r"ai buy: slot (\d+) .*? tick (\d+) phase (\d+) (.*?)\r?$", log, re.M):
        if int(s) in out["slots"]: out["slots"][int(s)]["bought"].append([round(int(tk) / 16, 1), int(ph), what])
    for s, tk, ph, n, rating, req, pw in re.findall(r" slot (\d+): tick (\d+) phase (\d+)[^,]*, army (\d+) units rating (\d+).*?income req ([\d.]+)/.*?power ([\d.]+)/", log):
        if int(s) in out["slots"]: out["slots"][int(s)]["state"].append([round(int(tk) / 16, 1), int(ph), int(n), int(rating), float(req), float(pw)])
    for m in re.findall(r"ai state: slot (\d+) .*? tick (\d+) phase (-?\d+) units (\d+) rating (\d+) income (\S+) bank (\S+) upkeep (\S+) points (\S+)", log):
        if int(m[0]) in out["slots"]: out["slots"][int(m[0])].setdefault("money", []).append([round(int(m[1]) / 16, 1), int(m[2]), int(m[3]), int(m[4])] + [[float(x) for x in y.split("/")] for y in m[5:]])
    for s, tk, i in re.findall(r"ai research: slot (\d+) \S+ tick (\d+) (\S+) in ", log):
        if int(s) in out["slots"]: out["slots"][int(s)].setdefault("research", []).append([round(int(tk) / 16, 1), i])
    for s, tk, i in re.findall(r"stratagem log: tick (\d+) slot (\d+) [^:]*: CARRIED OUT (\S+)", log):      # [Test] StratagemLog: the game carried it out
        if int(tk) in out["slots"]: out["slots"][int(tk)].setdefault("stratagems", []).append([round(int(s) / 16, 1), i])
    for s, tk, i in re.findall(r"ai waits: slot (\d+) \S+ tick (\d+) has the money for (\S+)", log):
        if int(s) in out["slots"]: out["slots"][int(s)].setdefault("waits", []).append([round(int(tk) / 16, 1), i])
    out["late"] = {int(s): l for s, l in re.findall(r"slot (\d+): \d+ phases read the pack's copy of the build order, late army ([\w-]+)", log)}
    return out


def short(i, f): return re.sub(r"_default$", "", i.replace("unit_", "").replace("bdg_", "").replace(f + "_", "", 1))


def main():
    a = sys.argv[1:]; mode = a.pop(0) if a and a[0].startswith("--") else ""
    if not a: sys.exit(__doc__)
    runs = []
    for d in a:
        try: runs.append(read(d))
        except Exception as x: print(f"{d}: not read: {x}", file=sys.stderr)
    if mode == "--json": json.dump(runs, sys.stdout); return
    if mode == "--never":
        got = collections.defaultdict(lambda: [0, 0, collections.Counter(), collections.Counter()])
        for r in runs:
            for e in r["slots"].values():
                g = got[e["faction"]]; g[0] += 1; g[1] += r["seconds"] / 60
                for _, i in e["units"]: g[2][norm(i, e)] += 1
                for k, n in e["abilities"].items(): g[3][k.split()[1]] += n
        root = os.environ.get("PACKS_FROM") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        for f in sorted(got):
            n, mins, units, abis = got[f]; print(f"{f}: {n} slots, {mins:.0f} min\n  bought: " + (", ".join(f"{short(k, f)} {v}" for k, v in units.most_common()) or "nothing"))
            own = abilities(root, f)
            if own: print("  own abilities used: " + (", ".join(f"{k[4 + len(f) + 1:]} {abis[k]}" for k in own if abis[k]) or "none") + "\n  own abilities never used: " + (", ".join(k[4 + len(f) + 1:] for k in own if not abis[k]) or "none"))
        return
    for r in runs:
        print(f"== {r['run']}  {r['seconds'] / 60:.1f} min  {r['scenario']}")
        for s, e in sorted(r["slots"].items()):
            f = e["faction"]; u = collections.OrderedDict(); b = collections.Counter(short(norm(i, e), f) for _, i in e["buildings"])
            for t, i in e["units"]: u.setdefault(short(norm(i, e), f), []).append(f"{t / 60:.1f}")
            lv = e["level"]; print(f" slot {s} {f}{' (' + LEVEL[int(lv)] + ')' if lv is not None else ''} late army {r['late'].get(s, '-')}")
            print("   units: " + "; ".join(f"{k} {' '.join(v)}" for k, v in u.items())); print("   buildings: " + ", ".join(f"{k} {v}" for k, v in b.items()))
            for k in ("research", "stratagems", "waits"):
                if e.get(k): print(f"   {k}: " + ", ".join(f"{short(re.sub('^(res|strat)_', '', i), f)} {t / 60:.1f}" for t, i in e[k]))
            gear = collections.Counter(w.split(": ")[1] for _, _, w in e["bought"] if w.startswith("UnitUpgrade: "))
            if gear: print("   squad upgrades: " + ", ".join(f"{short(re.sub('^upg_', '', k), f)} {v}" for k, v in gear.most_common()))
            if e["state"]: print("   minute/phase/units/rating/req/power: " + " | ".join(f"{x[0] / 60:.1f}/{x[1]}/{x[2]}/{x[3]}/{x[4]:.0f}/{x[5]:.0f}" for x in e["state"][::max(1, len(e['state']) // 10)]))


def norm(i, e):
    """A donor id on a pack's slot under the pack's word."""
    f, d = e["faction"], e["donor"]
    return i.replace(f"_{d}_", f"_{f}_", 1) if f != d else i


def abilities(root, f):
    for p in glob.glob(root + "/dow4-*/pack/pack.json"):
        if os.path.exists(os.path.dirname(os.path.dirname(p)) + "/.git") and os.path.isfile(os.path.dirname(os.path.dirname(p)) + "/.git") and not os.environ.get("PACKS_FROM"): continue
        t = open(p).read()
        if re.search(r'"id"\s*:\s*"%s"' % f, t):
            return sorted(set(re.findall(r'"(abi_%s_\w+)"\s*:' % f, open(os.path.dirname(p) + "/units.json").read())))
    return []


if __name__ == "__main__": main()
