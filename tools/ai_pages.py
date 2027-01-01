#!/usr/bin/env python3
"""docs/ai/<pack>.md: what a pack's computer player did before, what its ai.json tells it to do, and what is measured of that.

    tools/ai_pages.py --before runs.json --after runs.json --fights fights.json [--fights ...] [pack id...]

before/after: tools/ai_log.py --json of matches with the donor's build order and with the pack's own. fights: dow4-balance's
tools/plan_fights.py --json. Reads the packs beside this repository ($PACKS_FROM: another folder of them); names come from their names.json.
"""
import argparse, collections, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/tools")
import ai_log
PHASES = ("opening", "early", "early mid game", "mid game", "late mid game", "late game", "end game")
DONOR = {"SpaceMarine": ("spm", "Space Marine"), "Ork": ("ork", "Ork"), "AdeptusMechanicus": ("adm", "Mechanicus")}
BUILD = {"production1_s1": "first production building", "production2_s1": "second production building", "production3_s1": "third production building", "production4_s1": "fourth production building",
         "researchcenter_s1": "research building", "production1_upgrade1": "first production building", "production2_upgrade1": "second production building", "production3_upgrade1": "third production building"}
# what the matches showed that the tables cannot (docs/ai/README.md has the whole story)
_MECH = ("In matches in which everybody is given money, on hard, this faction still loses its headquarters more often than the others: {after} slots between minute 10 and 20 "
         "after the repair of 31 December, {before} before it. {free} Two reasons that are not repaired: a computer player buys one thing a round however rich it is, and this faction's squads are cheap and take several "
         "purchases each; and its buildings need a builder on the spot. The simulator knows neither: at minute 10 it gives this faction about a third more army than a match does ({log}). Its share of wins below is therefore too high; by how much is not measured.")
NOTES = {"gua": _MECH.format(before="eight of eight", after="six of thirteen", free="Without gifts one of six slots lost it, at minute 18.", log="110 against 81"),
         "tau": _MECH.format(before="seven of nine", after="six of thirteen", free="Without gifts none of two slots did within 20 minutes.", log="101 against 80")}
SKIP = re.compile("gretchin|datasmith|squighut|droppod|slaveskull")


def loose(text):
    s = r'"(?:\\.|[^"\\])*"'; keep = lambda m: m.group(0) if m.group(0)[0] == '"' else " "
    return json.loads(re.sub(s + r"|,(?=\s*[}\]])", keep, re.sub(s + r"|//[^\n]*|/\*.*?\*/", keep, text, flags=re.S)))


class Pack:
    def __init__(self, d):
        self.dir = d; self.pack = loose(open(d + "/pack.json").read()); self.id = self.pack["id"]; self.names = loose(open(d + "/names.json").read())
        self.units = loose(open(d + "/units.json").read()); self.donor, self.rules = DONOR[self.pack["donor"]]; self.ai = json.load(open(d + "/ai.json"))
        self.own_ids = {u["donor"]: u["id"] for u in self.units.get("units", []) if isinstance(u, dict) and "donor" in u and "id" in u and u["id"].startswith(f"unit_{self.id}_")} if self.id == "tyr" else {}      # Tyranids: own ids for the donor's units
        self.title = self.pack.get("name") or self.pack.get("title") or self.id

    def own(self, i): return self.own_ids.get(i.replace(f"_{self.id}_", f"_{self.donor}_", 1), None) or self.own_ids.get(i) or re.sub(f"_{self.donor}_", f"_{self.id}_", i, count=1)

    def name(self, i):
        i = self.own(i); n = self.names["names"].get(i + "_name")
        if n: return n
        best = max((p for p in self.names["prefixes"] if i.startswith(p)), key=len, default=None)
        return self.names["prefixes"][best] if best else re.sub(r"^unit_[a-z]+_|_default$", "", i)

    def thing(self, i):
        """An upgrade, a research or a stratagem by its name in the pack; without one, the words of its id."""
        own = i.replace(f"_{self.donor}_", f"_{self.id}_", 1); n = self.names["names"]
        for k in (own + "_name", f"tooltip_{own}_title", own + "_title"):
            if n.get(k): return n[k]
        best = max((x for x in self.names["prefixes"] if own.startswith(x)), key=len, default=None)
        return self.names["prefixes"][best] if best else "`" + re.sub(r"^(upg|res|strat)_[a-z]+_", "", i) + "`"

    def army(self, l): return ", ".join(f"{c[0] if isinstance(c, list) else c} {self.name(u)}" for u, c in self.ai["lists"][l]["units"].items())


def main():
    a = argparse.ArgumentParser(); a.add_argument("--before"); a.add_argument("--after"); a.add_argument("--fights", action="append", default=[]); a.add_argument("packs", nargs="*"); a = a.parse_args()
    runs = {k: json.load(open(v)) if v else [] for k, v in (("before", a.before), ("after", a.after))}; fights = {f: json.load(open(f)) for f in a.fights}
    root = os.environ.get("PACKS_FROM") or os.path.dirname(ROOT); os.makedirs(ROOT + "/docs/ai", exist_ok=True); rows = []
    for d in sorted(glob.glob(root + "/*/pack/ai.json")):
        p = Pack(os.path.dirname(d)); g = p.ai; L = []; say = L.append
        if a.packs and p.id not in a.packs: continue
        use = {k: [(r, s, e) for r in runs[k] for s, e in r["slots"].items() if e["faction"] == p.id and r["seconds"] > 300 and (k == "before" or (r.get("late") or {}).get(s) not in (None, "none"))] for k in runs}
        say(f"# {p.title}: the computer player\n"); say(g["_comment"] + "\n"); say(f"{p.rules} rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/{os.path.basename(os.path.dirname(p.dir))}/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.\n")
        say("## Its build order\n"); say("| Phase | Squads it wants | Army lists, the likelier first |\n|---|---|---|")
        for i, w in enumerate(g["phases"]):
            if i > g.get("lateFrom", 4): break
            army = g.get("army"); ls = sorted((x for x in w.items() if x[1] > .15), key=lambda x: -x[1])
            say(f"| {PHASES[i] if i < g.get('lateFrom', 4) else 'from the ' + PHASES[i]} | {'%d to %d' % tuple(army[i]) if army else 'as the ' + p.rules + ' computer player'} | " + ("; ".join(p.army(n) for n, _ in ls) if i < g.get("lateFrom", 4) else "one of the late armies below, every other list now and then") + " |")
        say("\nLate army, one of these by chance at the start of the match:\n")
        for n, w in g["late"].items():
            say(f"- **{n}**: " + "; ".join(p.army(x) for x, _ in sorted(w.items(), key=lambda x: -x[1])))
            for key, word, most in (("wargear", "squad upgrades first", 4), ("research", "research first", 4), ("stratagems", "stratagems, the first ones first", 9)):
                l = [p.thing(x) for x in (g.get(key) or {}).get(n, [])]
                if l: say(f"  - {word}: " + ", ".join(list(dict.fromkeys(l))[:most]))
        if g.get("buildingUpgrades"):
            order = []; [order.append(x) for l in g["buildingUpgrades"] if l for x in l if x not in order]; say("\nIt upgrades its " + ", then the ".join(BUILD.get(re.sub(r"^upg_[a-z]+_", "", x), x) for x in order) + ".")
        if g.get("forts"): say("\nTurrets it wants, phase by phase: " + "; ".join(("small ones " if "small" in b else "large ones ") + ", ".join(map(str, n)) for b, n in g["forts"].items()) + ".")
        kinds = sorted({p.own(u) for l in g["lists"].values() for u in l["units"]}); new, off = set(p.units.get("extra", {})) if p.id == "tyr" else set(), p.units.get("dropUnits", [])
        gets = {x: (p.units["abilities"].get(x) or {}).get("give", []) for x in ai_log.abilities(root, p.id)}
        own = [x for x, l in gets.items() if not l or not all(any(d.startswith(u) for d in off) for u in l)]      # not what only unsold units have
        row = {"id": p.id, "title": p.title}
        for k, head in (("before", "Before: with the donor's build order"), ("after", "In matches with its own build order")):
            S = use[k]; say(f"\n## {head}\n")
            if k == "before": all_, kinds, own = (kinds, own), [u for u in kinds if u not in new], [x for x in own if not gets[x] or not set(gets[x]) <= new]      # units that are newer than these matches
            else: kinds, own = all_
            if not S: say("Not measured."); continue
            c = collections.Counter(); inn = collections.Counter(); ab = collections.Counter()
            for r, s, e in S:
                us = [p.own(ai_log.norm(u, e)) for _, u in e["units"] if not SKIP.search(u)]; c.update(us); inn.update(set(us))
                for x, n in e["abilities"].items(): ab[x.split()[1]] += n
            say(f"{len(S)} computer players, {sum(r['seconds'] for r, _, _ in S) / 60:.0f} minutes of play" + ((", most of them with earlier versions of the table" if p.id != "tyr" else "") if k == "after" else " (with the roster before 0.7.0)" if p.id == "tyr" else "") + ".\n"); tot = sum(c.values()) or 1
            say("Made: " + ", ".join(f"{p.name(u)} {n}" for u, n in c.most_common()) + ".\n"); no = [u for u in kinds if not c[u]]; row[k] = len(kinds) - len(no); row["kinds"] = len(kinds)
            say("Never: " + (", ".join(p.name(u) for u in no) or "none, it made every unit of its lists") + ".")
            if own and sum(ab.values()):
                t = lambda x: p.names["names"].get(f"tooltip_{x}_title") or x; miss = [x for x in own if not ab[x]]
                say("\nAbilities of its own it used: " + (", ".join(f"{t(x)} {ab[x]}" for x in own if ab[x]) or "none") + "." + (" Not seen: " + ", ".join(t(x) for x in miss) + "." if miss else " That is all of them.")); row["abi_" + k] = f"{len(own) - len(miss)} of {len(own)}"
        if p.id in NOTES: say("\n## In matches it falls more often\n"); say(NOTES[p.id])
        if fights:
            say("\n## Strength, in the simulator\n"); say("Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).\n")
            say("| Level | Build order | all | " + " | ".join(f"{m} min" for m in (3, 6, 10, 15, 20)) + " | Space Marines | Orks | Mechanicus | Necrons |\n|" + "---|" * 12)
            for f, t in fights.items():
                lv = re.sub(r".*[-_]|\.json", "", f)
                for q, n in (("own", "its own"), ("donor", "before")):
                    x = t.get(f"{p.id}.{q}")
                    if x: say(f"| {lv} | {n} | **{x['all']:.0f} %** ±{x['error']:.0f} | " + " | ".join(f"{x[str(m)]:.0f}" for m in (3, 6, 10, 15, 20)) + " | " + " | ".join(f"{x[w]:.0f}" if w in x else "" for w in ("spm", "ork", "adm", "nec")) + " |"); row.setdefault(q, {})[lv] = x["all"]
        open(f"{ROOT}/docs/ai/{p.id}.md", "w").write("\n".join(L) + "\n"); rows.append(row)
    lv = [re.sub(r".*[-_]|\.json", "", f) for f in fights]
    print("| Faction | Units of its lists it makes: before / now | Own abilities used | " + " | ".join(f"Wins, {x}: before / now" for x in lv) + " |\n|" + "---|" * (3 + len(lv)))
    for r in rows: print(f"| [{r['title']}]({r['id']}.md) | {r.get('before', '?')} / {r.get('after', '?')} of {r.get('kinds', '?')} | {r.get('abi_after') or r.get('abi_before') or ''} | " + " | ".join(f"{r.get('donor', {}).get(x, 0):.0f} / **{r.get('own', {}).get(x, 0):.0f} %**" for x in lv) + " |")


if __name__ == "__main__": main()
