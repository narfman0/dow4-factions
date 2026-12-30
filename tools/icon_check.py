#!/usr/bin/env python3
"""Which icons of a pack are still the donor's, without the game.

    tools/icon_check.py <icons.json> <pack repo>... [--list] [--markdown] [--census <imagekeys.tsv>]

icons.json: every icon a skirmish player of the donor can meet (tools/icon_dump.py; game data, never publish it). A pack
replaces them in pack/icons.json: "icons" maps a donor id or a donor picture to pack/icons/<name>.png, "keep" names the
ones that stay the donor's on purpose, with the reason. The rules are those of plugin/Icons.cs and Cards.cs.

    own      the pack's own picture (icons.json, or its card for a building)
    keep     the donor's, on purpose
    ability  shows an ability's picture (Icon_abi_..., Icons_abi_...): belongs to the ability work, not counted as open
    stock    another stock faction's picture (units.json "icons" and "useUpgrades")
    card     a unit card of the pack stands in (names its model by the donor's word in the picture's name)
    DONOR    the donor's picture

--census compares with what a match really asked for (debug/imagekeys.tsv of a run with Census=true, the pack on the local
player's slot): a donor picture shown there although the rules say it is the pack's own is a fault.

Counted are pictures, not ids: ten upgrades that share one picture are one line. Exit 1 when a pack has open ones (card, stock,
DONOR), an entry in icons.json that fits nothing, a picture that is missing or one nobody uses.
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
SHARED = ("Generic_Icon_", "Icon_Campaign_", "structure_placeholder")  # the same symbols for every faction


class Pack:
    def __init__(self, repo):
        self.dir = os.path.join(repo, "pack")
        load = lambda n: jsonc(os.path.join(self.dir, n)) if os.path.exists(os.path.join(self.dir, n)) else {}
        p, m, u, i = load("pack.json"), load("mapping.json"), load("units.json"), load("icons.json")
        self.id, self.name, self.donor, self.word = p["id"], p["name"], p["donor"], INFIX[p["donor"]]
        self.icons, self.keep = i.get("icons", {}), i.get("keep", {})
        self.stock = set(u.get("icons", {})) | set(u.get("useUpgrades", {}))
        self.dropped = {x for l in u.get("drop", {}).values() for x in l}
        self.units = m.get("units", {})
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

    def rows(self, icons):
        """-> [(kind, donor picture, state, shows, [ids])]"""
        group = defaultdict(list)
        for r in icons[self.donor]:
            if not r["icon"] or r["id"] in self.dropped or r["icon"].startswith(SHARED):
                continue
            group[(r["kind"], r["icon"]) + self.state(r)].append(r["id"])
        return sorted((k + (ids,) for k, ids in group.items()), key=lambda x: (KINDS.index(x[0]), STATES.index(x[2]), x[1]))

    def faults(self, icons):
        have = {f[:-4] for f in os.listdir(os.path.join(self.dir, "icons"))} if os.path.isdir(os.path.join(self.dir, "icons")) else set()
        known = {r["id"] for r in icons[self.donor]} | {r["icon"] for r in icons[self.donor]}
        return ([f"icons.json names {k}, which no player of {self.donor} meets" for k in list(self.icons) + list(self.keep) if k not in known] +
                [f"{k}: icons/{n}.png is missing" for k, n in self.icons.items() if n not in have] +
                [f"icons/{n}.png is used by nothing" for n in sorted(have - set(self.icons.values()))])


def shown(path):
    """The donor's pictures a match put on the screen: asked for by the game's key, and not answered by the pack."""
    asked, served = set(), set()
    for line in open(path, encoding="utf-8"):
        c = line.strip().split("\t")
        (served if c[-1] == "served" else asked).add(c[0].split("$$")[-1])
    return asked - served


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
            faults += [f"{icon}: the match showed the donor's picture, not {shows}" for _, icon, state, shows, _ in rows if state == "own" and icon in seen]
        count = {k: Counter(r[2] for r in rows if r[0] == k) for k in KINDS}
        text = {k: ", ".join(f"{c[s]} {s}" for s in STATES if c[s]) for k, c in count.items()}
        still = [r for r in rows if r[2] in ("stock", "card", "DONOR")]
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
