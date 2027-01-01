#!/usr/bin/env python3
"""Upgrades that put another vehicle, unit or squad model in the place of the old one (docs/weapon-upgrades.md).

    swap_upgrades.py [--md] [--models] <pack repo>...    which units of these packs have such upgrades, and the model before and after
    swap_upgrades.py --log <factions.log> [--deaths N]   a Census run: did anything that was replaced fall over dead? exit 1 if so
    swap_upgrades.py --becomes <pack repo> <unit> <upgrade>   for scripts: kind, id of the unit afterwards, seconds, model afterwards
    swap_upgrades.py --make <sim_data.json>              rewrite tools/swap_upgrades.json (dow4-balance tools/extract.py makes the input)

The game makes a new entity each time and removes the old one, which must not be drawn as a death (plugin/Wargear.cs OnRemove):
    vehicle   one vehicle of the unit is replaced (commanders, the Kastelan)
    unit      the whole unit becomes another unit (dreadnoughts, walkers, tanks, some squads)
    model     one model or all of a kind in a squad (left out without --models)
--deaths N: also N vehicles of that slot must have died, and each left one body."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import panel_places  # noqa: E402
from pack_check import Keys, load_jsonc  # noqa: E402

TABLE = os.path.join(HERE, "swap_upgrades.json")
KINDS = {"ReplaceVehicleInUnitActionConfigData": ("vehicle", "Vehicle"), "ReplaceVehicleEnableDisableSubMeshesActionConfigData": ("vehicle", "Vehicle"),
         "ConvertUnitActionConfigData": ("unit", "UnitData"), "ReplaceUnitActionConfigData": ("unit", "UnitData"),
         "ReplaceModelInUnitActionConfigData": ("model", "ModelData"), "ReplaceModelsInUnitActionConfigData": ("model", "ReplacementModel")}


def make(path):
    sim = json.load(open(path, encoding="utf-8"))
    ups = {}
    for ident, u in sorted(sim["upgrades"].items()):
        for e in u.get("UpgradeEffects") or []:
            if e["$type"] in KINDS and not re.search(r"(^|_)tls(_|$)", ident):
                kind, field = KINDS[e["$type"]]
                ups[ident] = [kind, e.get(field), u.get("UpgradeTime")]
    units = {}
    for ident, u in sorted(sim["units"].items()):
        if panel_places.SIDE.search(ident):
            continue
        units[ident] = [v.get("Vehicle") or v.get("Model") for k in ("Vehicles", "Models") for v in u.get(k) or []]
    note = "What the game's upgrades put in the place of what was there, and what its units are made of, Patch 2. Written by tools/swap_upgrades.py --make."
    with open(TABLE, "w", encoding="utf-8") as f:
        f.write('{\n "_comment": ' + json.dumps(note) + ',\n "upgrades": {\n')
        f.write(",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in ups.items()) + '\n },\n "units": {\n')
        f.write(",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in units.items()) + "\n }\n}\n")
    print(f"{len(ups)} upgrades, {len(units)} units")


def of_pack(repo, table=None):
    """[(kind, unit, upgrade, model before, model after, unit after, seconds)] for every such upgrade a unit of the pack offers and does not come with."""
    table = table or json.load(open(TABLE, encoding="utf-8"))
    pack = load_jsonc(os.path.join(repo, "pack", "pack.json"))
    keys = Keys(load_jsonc(os.path.join(repo, "pack", "mapping.json"))["units"])
    own, pid = panel_places.WORD[pack["donor"]], pack["id"]
    path = os.path.join(repo, "pack", "units.json")
    doc = load_jsonc(path) if os.path.exists(path) else {}
    named = {e.get("donor"): e.get("id") for e in doc.get("units", [])}

    def model(ident):
        hit = keys.resolve(ident) if ident else []
        return hit[0][0] if hit else "game's " + str(doc.get("use", {}).get(ident, {}).get("model", ident))

    def first(unit):
        parts = table["units"].get(unit) or []
        return parts[0] if parts else None
    rows = []
    for twin, donor, _n, slots in panel_places.of_pack(repo):
        bought = doc.get("extra", {}).get(twin, {}).get("bought", {})   # an extra squad's own copies: the man is named after the copy
        for _tag, _kind, pre, _ignore, options in slots:
            for up in options:
                kind, target, seconds = table["upgrades"].get(up, (None, None, 0))
                if kind is None or up == pre:
                    continue
                after = first(target) if kind == "unit" else target
                if up in bought:
                    rows.append((kind, twin, bought[up], model(twin[5:]), model(bought[up][4:]), twin, seconds))
                    continue
                rows.append((kind, twin, up.replace(f"_{own}_", f"_{pid}_", 1), model(first(donor)), model(after),
                             twin if kind != "unit" else named.get(target) or target.replace(f"_{own}_", f"_{pid}_", 1), seconds))
    return sorted(set(rows))


def read_log(text):
    """({replaced entity: (model, slot, body taken away)}, {entity: bodies}, {dead vehicle: (id, slot)}) from Overlay.cs's lines of a Census run."""
    replaced, bodies, dead = {}, {}, {}
    for line in text.splitlines():
        m = re.search(r"replaced: (\S+) e(\d+) .*?slot (-?\d+), (no body|body taken away)", line)
        if m:
            replaced[int(m.group(2))] = (m.group(1), int(m.group(3)), m.group(4) != "no body")
            continue
        m = re.search(r"vehicle dies: (\S+) e(\d+) slot (-?\d+)", line)
        if m:
            dead[int(m.group(2))] = (m.group(1), int(m.group(3)))
            continue
        m = re.search(r"\bbody (\S+) e(\d+): ", line)
        if m:
            bodies[int(m.group(2))] = bodies.get(int(m.group(2)), 0) + 1
    return replaced, bodies, dead


def check_log(text, deaths=None):
    """(lines to print, faults)"""
    replaced, bodies, dead = read_log(text)
    slots = {s for _m, s, _t in replaced.values()}
    dead = {e: x for e, x in dead.items() if x[1] in slots}
    bad = [f"{m} e{e} was replaced and left a body" for e, (m, _s, taken) in sorted(replaced.items()) if bodies.get(e) and not taken]
    if not replaced:
        bad.append("nothing was replaced in this run")
    bad += [f"{i} e{e} died and left {bodies.get(e, 0)} bodies" for e, (i, _s) in sorted(dead.items()) if bodies.get(e, 0) != 1]
    if deaths is not None and len(dead) != deaths:
        bad.append(f"{len(dead)} vehicles died, {deaths} expected")
    lines = [f"replaced: {m} e{e}, " + ("a body for a moment" if taken else "no body") for e, (m, _s, taken) in sorted(replaced.items())]
    return lines + [f"died: {i} e{e}, {bodies.get(e, 0)} body" for e, (i, _s) in sorted(dead.items())], bad


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "--make":
        return make(a[1])
    if len(a) >= 2 and a[0] == "--log":
        lines, bad = check_log(open(a[1], encoding="utf-8", errors="replace").read(), int(a[3]) if a[2:3] == ["--deaths"] else None)
        print("\n".join(lines + ["FAULT: " + b for b in bad]))
        sys.exit(1 if bad else 0)
    if len(a) == 4 and a[0] == "--becomes":
        hit = [r for r in of_pack(a[1]) if r[1] == a[2] and r[2] == a[3]]
        if not hit:
            sys.exit(f"{a[2]} does not offer {a[3]}, or it replaces nothing")
        print(hit[0][0], hit[0][5], hit[0][6], hit[0][4].replace(" ", "_"))
        return
    repos = [x for x in a if not x.startswith("--")]
    if not repos:
        sys.exit(__doc__)
    md, seen = "--md" in a, {}
    for repo in repos:
        pid = load_jsonc(os.path.join(repo, "pack", "pack.json"))
        for kind, unit, up, before, after, _then, _s in of_pack(repo):
            if kind == "model" and "--models" not in a:
                continue
            if md:
                seen.setdefault((pid["donor"], kind, up.replace(f"_{pid['id']}_", "_*_", 1)), {}).setdefault(pid["id"], set()).add((before, after))
            else:
                print(f"{pid['id']} {kind:8} {unit:50} {up:45} {before} -> {after}")
    for (donor, kind, up), packs in sorted(seen.items()):
        cells = ", ".join(f"{i} {'/'.join(sorted({b for b, _ in p}))}" + ("" if {a for _, a in p} <= {b for b, _ in p} else " -> " + "/".join(sorted({a for _, a in p})))
                          for i, p in sorted(packs.items()))
        print(f"| {donor} | {kind} | `{up}` | {cells} |")


if __name__ == "__main__":
    main()
