#!/usr/bin/env python3
"""Which icons of a pack are still the donor's, without the game.

    tools/icon_check.py <icons.json> <pack repo>... [--list] [--markdown] [--census <imagekeys.tsv>]

icons.json: every icon a skirmish player of the donor can meet (tools/icon_dump.py; game data, never publish it). A pack
replaces them in pack/icons.json: "icons" maps a donor id or a donor picture to pack/icons/<name>.png, "keep" names the
ones that stay the donor's on purpose, with the reason. The rules are those of plugin/Icons.cs and Cards.cs.

    own      the pack's own picture (icons.json, or its card for a building)
    keep     the donor's, on purpose
    ability  a stock ability's picture (Icon_abi_..., Icons_abi_...), on an ability or on the upgrade that brings it
    stock    another stock faction's picture (units.json "icons" and "useUpgrades")
    card     a unit card of the pack stands in (names its model by the donor's word in the picture's name)
    DONOR    the donor's picture

The pack's own table of abilities (units.json "abilities") counts: an ability swapped for another ("like") shows that one's picture,
and the pack's new ones (abi_<pack>_...) are on the list too. "like <id>" stands for the picture of an ability of a faction
icon_dump.py does not read. An ability without a picture shows that of its upgrade, so it has no line of its own.
What a leader made from a campaign unit brings (the Lion's two buttons) is on the list by the slots in panel_slots.json.
So do "ownUpgrades" (by the game's id) and the upgrades of "leaders" (upg_<pack>_<figure>); "dropResearch" takes lines away.

--census compares with what a match really asked for (debug/imagekeys.tsv of a run with Census=true, the pack on the local
player's slot): a donor picture, or a unit card standing in for it, shown there although the rules say it is the pack's own is a fault.

Counted are pictures, not ids: ten upgrades that share one picture are one line. Exit 1 when a pack has open ones (ability,
stock, card, DONOR), an entry in icons.json that fits nothing, a picture that is missing or one nobody uses.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

from text_check import INFIX, jsonc

STATES = ("own", "keep", "ability", "stock", "card", "DONOR")
KINDS = ("upgrade", "research", "stratagem", "construction", "structure", "ability")
SLOTS = jsonc(os.path.join(os.path.dirname(os.path.abspath(__file__)), "panel_slots.json"))["units"]
SHARED = ("Generic_Icon_", "Icon_Campaign_", "structure_placeholder")  # the same symbols for every faction


class Pack:
    def __init__(self, repo):
        self.dir = os.path.join(repo, "pack")
        load = lambda n: jsonc(os.path.join(self.dir, n)) if os.path.exists(os.path.join(self.dir, n)) else {}
        p, m, u, i = load("pack.json"), load("mapping.json"), load("units.json"), load("icons.json")
        self.id, self.name, self.donor, self.word = p["id"], p["name"], p["donor"], INFIX[p["donor"]]
        self.icons, self.keep = i.get("icons", {}), i.get("keep", {})
        self.stock = set(u.get("icons", {})) | set(u.get("useUpgrades", {}))
        self.rules = {k: v for k, v in u.get("abilities", {}).items() if isinstance(v, dict)}
        self.dropped = {x for l in u.get("drop", {}).values() for x in l}
        self.dropped |= set(u.get("dropResearch", []))
        self.foreign = u.get("ownUpgrades", [])
        self.leaders = [e["figure"] for e in u.get("leaders", {}).values() if isinstance(e, dict) and e.get("figure")]
        self.units = m.get("units", {})
        self.donors = [e["donor"] for e in u.get("units", []) if isinstance(e, dict) and e.get("donor")]
        words = [(k.lower(), v) for k, v in m.get("cards", {}).items()]
        prefixes = [(k.rstrip("*").lower(), v) for k, v in self.units.items() if k.endswith("*")]
        prefixes = [(k[len(self.word) + 1:] if k.startswith(self.word + "_") else k, v) for k, v in prefixes]
        self.words = sorted(words, key=lambda x: -len(x[0])) + sorted((x for x in prefixes if len(x[0]) >= 4), key=lambda x: -len(x[0]))
        cards = os.path.join(repo, "out", "cards")
        self.cards = {f[:-4] for f in os.listdir(cards)} if os.path.isdir(cards) else None

    def card(self, model):
        return model if model and (self.cards is None or model in self.cards) else None

    def building(self, ident):
        """The model a structure id gets (Mapping.NameFor on the twin's id)."""
        twin = ident.replace(f"_{self.word}_", f"_{self.id}_", 1)
        keys = [k for k in self.units if k == twin or (k.endswith("*") and twin.startswith(k[:-1]))]
        return self.units[max(keys, key=len)] if keys else None

    def state(self, r):
        """-> state, what it shows"""
        for k in (r["id"], r["icon"]):
            if k in self.icons:
                return "own", "icons/" + self.icons[k]
        for k in (r["id"], r["icon"]):
            if k in self.keep:
                return "keep", self.keep[k]
        if r["kind"] in ("construction", "structure"):
            model = self.card(self.building(r["id"].replace("con_", "bdg_", 1)))
            return ("own", "cards/" + model) if model else ("DONOR", "")
        if r["kind"] == "ability" or re.match("Icons?_abi_", r["icon"]):
            return "ability", ""
        if r["id"] in self.stock:
            return "stock", ""
        low = ("upgradeiconsatlas$$" + r["icon"]).lower()
        for w, model in self.words:
            if w in low:
                return ("card", "cards/" + model) if self.card(model) else ("DONOR", "")
        return "DONOR", ""

    def met(self, icons):
        """The donor's list as this pack's player meets it: with the abilities the pack swapped or added."""
        every = {r["id"]: r for l in icons.values() for r in l}

        def pictured(rule):
            if rule.get("icon"):
                return rule["icon"].split("$$")[-1]
            like = every.get(rule.get("like"), {})
            return like.get("icon") or every.get(like.get("from"), {}).get("icon") or f"like {rule.get('like')}"

        out = [dict(r, icon=pictured(self.rules[r["id"]])) if {"like", "icon"} & set(self.rules.get(r["id"], ())) else r for r in icons[self.donor]]
        out += [{"id": k, "kind": "ability", "icon": pictured(v)} for k, v in self.rules.items() if k.startswith(f"abi_{self.id}_")]
        out += [{"id": k, "kind": "upgrade", "icon": every.get(k, {}).get("icon") or f"like {k}"} for k in self.foreign]
        # what a leader made from a campaign unit brings (the Lion's two buttons): no skirmish player of the donor has that unit, so the dump lacks it
        there = {r["id"] for r in out}
        for g in sorted({s[2] for d in self.donors for s in SLOTS.get(d, []) if s[2]} - there):
            sign = g.replace("upg_", "abi_", 1)
            out += [{"id": g, "kind": "upgrade", "icon": "Icon_" + sign}, {"id": sign, "kind": "ability", "icon": ""}]
        return out + [{"id": f"upg_{self.id}_{f}", "kind": "upgrade", "icon": f"leader {f}"} for f in self.leaders]

    def rows(self, icons):
        """-> [(kind, donor picture, state, shows, [ids])]"""
        group = defaultdict(list)
        for r in self.met(icons):
            if not r["icon"] or r["id"] in self.dropped or r["icon"].startswith(SHARED):
                continue
            group[(r["kind"], r["icon"]) + self.state(r)].append(r["id"])
        return sorted((k + (ids,) for k, ids in group.items()), key=lambda x: (KINDS.index(x[0]), STATES.index(x[2]), x[1]))

    def faults(self, icons):
        have = {f[:-4] for f in os.listdir(os.path.join(self.dir, "icons"))} if os.path.isdir(os.path.join(self.dir, "icons")) else set()
        known = {r[k] for r in icons[self.donor] + self.met(icons) for k in ("id", "icon")}
        return ([f"icons.json names {k}, which no player of {self.donor} meets" for k in list(self.icons) + list(self.keep) if k not in known] +
                [f"{k}: icons/{n}.png is missing" for k, n in self.icons.items() if n not in have] +
                [f"icons/{n}.png is used by nothing" for n in sorted(have - set(self.icons.values()))])


def shown(path):
    """What a match put on the screen: {the game's key: the pack's pictures that answered it, none = the stock one}."""
    out = defaultdict(set)
    for line in open(path, encoding="utf-8"):
        c = line.strip().split("\t")
        out[c[0].split("$$")[-1]].update(c[1:2] if c[-1] == "served" else ())
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("icons")
    ap.add_argument("repos", nargs="+")
    ap.add_argument("--list", action="store_true", help="every picture with its state")
    ap.add_argument("--markdown", action="store_true", help="one table row per pack")
    ap.add_argument("--census", help="imagekeys.tsv of a match with the (one) pack")
    a = ap.parse_args()
    if a.census and len(a.repos) > 1:
        ap.error("--census goes with one pack")
    icons = json.load(open(a.icons))
    bad = False
    if a.markdown:
        print("| Pack | Donor | " + " | ".join(KINDS) + " |\n|---|---|" + "---|" * len(KINDS))
    for repo in a.repos:
        p = Pack(repo)
        rows, faults = p.rows(icons), p.faults(icons)
        if a.census:
            seen = shown(a.census)
            for _, icon, state, shows, _ in rows:
                if state == "own" and icon in seen and shows.split("/")[-1] not in {x.split("/")[-1] for x in seen[icon]}:
                    faults.append(f"{icon}: the match showed {', '.join(sorted(seen[icon])) or 'the stock picture'}, not {shows}")
        count = {k: Counter(r[2] for r in rows if r[0] == k) for k in KINDS}
        text = {k: ", ".join(f"{c[s]} {s}" for s in STATES if c[s]) for k, c in count.items()}
        still = [r for r in rows if r[2] not in ("own", "keep")]
        bad |= bool(still or faults)
        if a.markdown:
            print(f"| {p.name} | {p.donor} | " + " | ".join(text[k] or "none" for k in KINDS) + " |")
            continue
        print(f"{p.id} {p.name} ({p.donor}): {len(still)} open; " + "; ".join(f"{k}: {t}" for k, t in text.items() if t))
        for f in faults:
            print("  fault:", f)
        for kind, icon, state, shows, ids in rows if a.list else []:
            print(f"  {kind:12} {state:8} {icon:52} {shows or ', '.join(ids[:3]) + (' ...' if len(ids) > 3 else '')}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
