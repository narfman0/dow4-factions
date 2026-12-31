#!/usr/bin/env python3
"""How many places the WARGEAR row of the unit panel needs for each unit of a pack (docs/unit-panel.md).

    panel_places.py <pack repo> [<panel_<id>.tsv of a Census run>]    every unit with more than five, then what differs from the run
    panel_places.py --make <sim_data.json>                            rewrite tools/panel_slots.json (dow4-balance tools/extract.py makes the input)

The row is as wide as five buttons. The game fills it from the unit's upgrade slots, bought or not: one place each, two for a
squad leader or a commander's weapon ("Loadout") and for two slots of one tag that share a button ("Double"), none for what a
commander gives the squad he joins ("AttachBuff"). A pack adds slots with units.json "abilities" "give" (without "by"),
"transport" (the button "Unload") and "stealth", and takes some away with "drop". The plugin draws a row of more than five smaller (plugin/PanelRow.cs).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, "panel_slots.json")
WORD = {"SpaceMarine": "spm", "Ork": "ork", "Necron": "nec", "AdeptusMechanicus": "adm", "ImperialGuard": "imp"}
STEALTH = "upg_spm_phoboscptuniq_stealth"  # plugin/Fighting.cs Shown
ROW, HOTKEYS = 5, 10
SIDE = re.compile(r"dummy|_tls($|_)|^tls_|_test|_base$|^mod_", re.I)  # nobody fields these in a skirmish


def load_jsonc(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path, encoding="utf-8").read(), flags=re.M))


def places(slots):
    """Places of a list of (tag, type, preinstalled upgrade, ignores its actions, options)."""
    n, pairs = 0, set()
    for tag, kind, *_ in slots:
        if kind == "Loadout" or (kind == "Double" and tag not in pairs):
            n += 2
        elif kind not in ("AttachBuff", "Double"):
            n += 1
        if kind == "Double":
            pairs.add(tag)
    return n


def stats_for(doc, donor):
    """The units.json entry of a unit: its "units" entry, else the longest "stats" prefix."""
    for e in doc.get("units", []):
        if e.get("donor") == donor:
            return e
    hits = [k for k in doc.get("stats", {}) if isinstance(doc["stats"][k], dict) and donor.startswith(k)]
    return doc["stats"][max(hits, key=len)] if hits else {}


def slots_of(doc, pid, donor, twin, own, table, extra=None):
    """The slots of a pack's unit, in the order and by the rules of Units.Apply, Abilities.Link and Native.DropUpgrades."""
    slots = [tuple(s) for s in table.get(donor, [])]
    if donor not in table:
        return []  # a unit without slots gets the ability as a plain link: no button, no place
    stealth = (extra if extra is not None else stats_for(doc, donor)).get("stealth")
    if stealth is False:
        slots = [s for s in slots if s[2] != STEALTH]
    elif stealth and not any(s[2] == STEALTH for s in slots):
        slots.append((STEALTH, "Single", STEALTH, False, []))
    given = set()
    for ident, r in doc.get("abilities", {}).items():
        if not isinstance(r, dict) or r.get("by") or not any(donor.startswith(g) or twin.startswith(g) for g in r.get("give", [])):
            continue
        up = "upg_" + re.sub("^abi_", "", ident)
        given.add(up)
        slots.append((ident, "Single", up, False, []))
    if (extra if extra is not None else stats_for(doc, donor)).get("transport"):  # plugin/Transports.cs AddRule, after the pack's own
        up = f"upg_{pid}_unload"
        given.add(up)
        slots.append((f"abi_{pid}_unload", "Single", up, False, []))
    for prefix, gone in doc.get("drop", {}).items():
        if not isinstance(gone, list) or not (donor.startswith(prefix) or twin.startswith(prefix)):
            continue
        out = lambda u: u is not None and u not in given and ("*" in gone or u in gone or u in {g.replace(f"_{own}_", f"_{pid}_") for g in gone})  # noqa: E731
        kept = []
        for tag, kind, pre, ignore, options in slots:
            left = [o for o in options if not out(o)]
            if left or (ignore and "loadout" not in gone) or (pre is not None and not out(pre)):
                kept.append((tag, kind, pre, ignore, left))
        slots = kept
    return slots


def of_pack(repo, table=None):
    """[(twin id, donor id, places, slots)] for every unit of the pack that a skirmish can field."""
    table = table or json.load(open(TABLE, encoding="utf-8"))["units"]
    pack = load_jsonc(os.path.join(repo, "pack", "pack.json"))
    path = os.path.join(repo, "pack", "units.json")
    doc = load_jsonc(path) if os.path.exists(path) else {}
    pid, own = pack["id"], WORD.get(pack["donor"], "?")
    named = {e.get("donor"): e.get("id") for e in doc.get("units", [])}
    ids = [(named.get(d) or d.replace(f"_{own}_", f"_{pid}_", 1), d, None) for d in table if d.startswith(f"unit_{own}_")]
    ids += [(t, e.get("donor", ""), e) for t, e in doc.get("extra", {}).items() if isinstance(e, dict)]
    rows = []
    for twin, donor, extra in ids:
        s = slots_of(doc, pid, donor, twin, own, table, extra)
        rows.append((twin, donor, places(s), s))
    return sorted(rows)


def describe(slots):
    return ", ".join(tag + (" (2)" if kind in ("Loadout", "Double") else "") for tag, kind, *_ in slots if kind != "AttachBuff")


def wide(rows, names=None):
    """One line per kind of unit with more places than the row has: the states of a squad with the same slots together.
    names: a names.json, for what the player calls it."""
    names = names or {}
    prefixes = sorted(names.get("prefixes", {}).items(), key=lambda x: -len(x[0]))

    def named(ids):
        hits = (names.get("names", {}).get(t + "_name") or next((v for k, v in prefixes if (t + "_name").startswith(k)), None) for t in ids)
        return next((h for h in hits if h), None)
    groups = {}
    for twin, donor, n, slots in rows:
        if n > ROW:
            groups.setdefault((n, "_".join(donor.split("_")[:3]), describe(slots)), []).append(twin)
    for ids in groups.values():
        ids.sort(key=lambda t: (t.count("_") > 2, not t.endswith("_default"), len(t), t))
    return [f"{ids[0]}" + (f" +{len(ids) - 1} more" if len(ids) > 1 else "") + (f" ({named(ids)})" if named(ids) else "") + f": {n} places: {text}"
            + (f"  <- MORE THAN {HOTKEYS}: the rest has no button" if n > HOTKEYS else "")
            for (n, _stem, text), ids in sorted(groups.items(), key=lambda x: (-x[0][0], x[1]))]


def make(path):
    units = json.load(open(path, encoding="utf-8"))["units"]
    out = {}
    for ident in sorted(units):
        slots = units[ident].get("UpgradeSlots")
        if slots is None or SIDE.search(ident):
            continue
        out[ident] = [[s["SlotTag"], s["SlotType"], s["PreInstalledUpgradeData"], bool(s["IgnoreUpgradeActions"]), s["AvailableUpgradeOptions"]] for s in slots]
    head = ("Upgrade slots of the game's skirmish units, Patch 2: tag, type, upgrade it comes with, whether that upgrade's actions are off, "
            "upgrades on offer. Written by tools/panel_places.py --make.")
    with open(TABLE, "w", encoding="utf-8") as f:
        f.write('{\n "_comment": ' + json.dumps(head) + ',\n "units": {\n')
        f.write(",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in out.items()) + "\n }\n}\n")
    print(f"{len(out)} units, {sum(places(v) > ROW for v in out.values())} of them with more than {ROW} places")


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--make":
        return make(sys.argv[2])
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    rows, path = of_pack(sys.argv[1]), os.path.join(sys.argv[1], "pack", "names.json")
    lines = wide(rows, load_jsonc(path) if os.path.exists(path) else {})
    print(f"{len(rows)} units, {len(lines)} kinds with more than {ROW} places")
    print("\n".join("  " + x for x in lines))
    if len(sys.argv) == 3:
        run = {p[0]: int(p[2]) for p in (x.rstrip("\r\n").split("\t") for x in open(sys.argv[2], encoding="utf-8")) if len(p) == 4 and not SIDE.search(p[1])}
        mine = {t: n for t, _d, n, _s in rows}
        off = [f"{t}: here {mine.get(t, 0)}, in the game {n}" for t, n in sorted(run.items()) if mine.get(t, 0) != n]
        print(f"compared with the game: {len(run)} units, {len(off)} differ")
        print("\n".join("  " + x for x in off))


if __name__ == "__main__":
    main()
