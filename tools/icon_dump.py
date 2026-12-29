#!/usr/bin/env python3
"""Every icon a skirmish player of a stock faction can meet, read from the game's own asset files. No game run needed.

    ~/.cache/unitypy-venv/bin/python tools/icon_dump.py <icons.json> [--sprites DIR]

Reads the bundles named in dow4-assets' index.jsonl (env DOW4_ASSETS, default ../dow4-assets) and the scenario dump of
dow4-mods (env DOW4_DUMP, default the newest ../dow4-mods/dumps/build-*). Starts at what a faction can build and the
stratagems it can pick, and follows what each thing OFFERS: a building its units, research and upgrades, a unit its
upgrades and buildings, an upgrade the unit it turns into. What the skirmish maps' whitelists do not allow is left out, so
are Last Stand and the campaign.

icons.json: {donor faction: [{id, kind, name, icon, size, from}]}; kind = upgrade, research, stratagem, ability,
construction or structure. --sprites also writes the pictures (to look at while drawing). Both are game data: keep them
out of every repository. tools/icon_check.py reads the file.
"""
import argparse
import glob
import json
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACTIONS = {"Ork": "ork", "SpaceMarine": "spm", "AdeptusMechanicus": "adm"}
KINDS = {"UpgradeConfigurations": "upgrade", "ResearchConfigurations": "research", "Stratagems": "stratagem",
         "Abilities": "ability", "ConstructionOptions": "construction", "UnitConfigurations": "unit"}
LISTS = {"construction": "ConstructionWhitelist", "research": "ResearchWhitelist", "upgrade": "UpgradesWhitelist",
         "stratagem": "StratagemWhitelist"}
BUILDING = re.compile(r"/bdg_[^/]*\.asset$")
# standing on the map or put there by the scenario: no construction option leads to them
STANDING = r"bdg_%s_(hq|listeningpost|powergenerator|powernode|turret|mekgun|gate|healingpost)"
OUT = re.compile(r"c0\dm\d|^tls_|_tls(_|$)|_enemy")


def kind_of(path, ident):
    if BUILDING.search(path):
        return "structure"
    part = path.split("/")
    return KINDS.get(part[2]) if len(part) > 2 and path.startswith("Assets/Configs/") else None


def read_assets(base, index):
    """-> {(cab, path id): (kind, id, tree, externals)}"""
    import UnityPy
    bundles = [d["bundle"] for d in map(json.loads, open(index)) if any(kind_of(c, "") for c in d["containers"])]
    assets = {}
    for b in sorted(set(bundles)):
        env = UnityPy.load(os.path.join(base, b))
        for f in env.files.values():
            for sf in (f.files.values() if hasattr(f, "files") else [f]):
                if not hasattr(sf, "objects"):
                    continue
                paths = {o.path_id: p for p, o in sf.container.items()}
                ext = [e.path.lower().split("/")[-1] for e in sf.externals]
                for pid, o in sf.objects.items():
                    k = kind_of(paths.get(pid) or "", "")
                    if o.type.name != "MonoBehaviour" or not k:
                        continue
                    t = o.read_typetree()
                    if t.get("_identifier"):
                        assets[(sf.name.lower(), pid)] = (k, t["_identifier"], t, ext)
    return assets


def references(key, assets):
    """The other assets an asset names, without those that only stand in a condition or a list of exchangeable upgrades."""
    out = []
    ext = assets[key][3]

    def walk(o, path):
        if isinstance(o, dict):
            if set(o) == {"m_FileID", "m_PathID"}:
                if o["m_PathID"]:
                    k = (key[0] if o["m_FileID"] == 0 else ext[o["m_FileID"] - 1], o["m_PathID"])
                    if k in assets and not re.search("Condition|Interchangeable|Transferable", path):
                        out.append(k)
                return
            if "rid" in o and "type" in o:
                path += o["type"]["class"]
            for a, b in o.items():
                walk(b, path + "." + a)
        elif isinstance(o, list):
            for b in o:
                walk(b, path)

    walk(assets[key][2], "")
    return out


def allowed(dump):
    lists = defaultdict(set)
    for f in glob.glob(os.path.join(dump, "scenarios", "*.json")):
        if "kirmish" not in os.path.basename(f) and "_mp_" not in os.path.basename(f):
            continue
        for slot in json.load(open(f))["BattleSlotsConfig"]["BattleSlotConfigs"]["items"]:
            for kind, name in LISTS.items():
                lists[kind].update(e["Identifier"] for e in slot.get(name) or [])
    return lists


def seen_by(word, assets, lists):
    ids = {v[1]: k for k, v in assets.items()}
    start = [k for i, k in ids.items() if not OUT.search(i) and (
        re.match(STANDING % word, i) or (("_%s_" % word) in i and assets[k][0] in ("construction", "stratagem") and i in lists[assets[k][0]]))]
    todo, seen = [(k, "") for k in sorted(start)], {}
    while todo:
        k, by = todo.pop(0)
        kind, ident = assets[k][:2]
        # neutral points list every faction's stage upgrades: only this faction's count
        foreign = any(("_%s_" % w) in ident for w in ("ork", "spm", "adm", "nec", "imp") if w != word)
        if k in seen or OUT.search(ident) or foreign or (kind in lists and ident not in lists[kind]):
            continue
        seen[k] = by
        todo += [(r, ident) for r in references(k, assets)]
    return seen


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--sprites")
    a = ap.parse_args()
    art = os.environ.get("DOW4_ASSETS") or os.path.join(ROOT, "..", "dow4-assets")
    dumps = sorted(glob.glob(os.path.join(ROOT, "..", "dow4-mods", "dumps", "build-*")))
    dump = os.environ.get("DOW4_DUMP") or (dumps[-1] if dumps else sys.exit("no scenario dump (DOW4_DUMP)"))
    base, index = os.path.join(art, "src", "Base"), os.path.join(art, "index.jsonl")
    assets = read_assets(base, index)
    lists = allowed(dump)

    import UnityPy
    atlas = next(d["bundle"] for d in map(json.loads, open(index)) if any("UpgradeIconsAtlas.sprite" in c for c in d["containers"]))
    sizes = {}
    if a.sprites:
        os.makedirs(a.sprites, exist_ok=True)
    env = UnityPy.load(os.path.join(base, atlas))
    names = set()
    for o in env.objects:
        if o.type.name == "SpriteAtlas":
            t = o.read_typetree()
            if t["m_Name"] == "UpgradeIconsAtlas":
                names = set(t["m_PackedSpriteNamesToIndex"])
    for o in env.objects:
        if o.type.name == "Sprite":
            t = o.read_typetree()
            if t["m_Name"] in names:
                sizes[t["m_Name"]] = [round(t["m_Rect"]["width"]), round(t["m_Rect"]["height"])]
                if a.sprites:
                    o.read().image.save(os.path.join(a.sprites, t["m_Name"] + ".png"))

    out = {}
    for faction, word in FACTIONS.items():
        rows = []
        for k, by in seen_by(word, assets, lists).items():
            kind, ident, t, _ = assets[k]
            if kind == "unit":
                continue
            icon = t.get("<Icon>k__BackingField") or t.get("CardIdentifier") or ""
            if kind == "structure":  # its card; the small symbols over it (IngameHUDAtlas) are the same for every faction
                ui = [r["data"] for r in t["references"]["RefIds"] if r["type"]["class"] == "UIEntityData"]
                icon = ui[0]["CardIdentifier"] if ui else ""
            icon = icon.split("$$")[-1]
            rows.append({"id": ident, "kind": kind, "name": t.get("DisplayName", ""), "icon": icon, "size": sizes.get(icon), "from": by})
        out[faction] = sorted(rows, key=lambda r: (r["kind"], r["id"]))
        n = defaultdict(set)
        for r in rows:
            if r["icon"]:
                n[r["kind"]].add(r["icon"])
        print(faction + ":", ", ".join(f"{sum(r['kind'] == k for r in rows)} {k} ({len(v)} pictures)" for k, v in sorted(n.items())))
    json.dump(out, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
