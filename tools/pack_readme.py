#!/usr/bin/env python3
"""Write <pack repo>/README.md from its pack.json and names.json.

    pack_readme.py <pack repo> [status line]
"""
import json
import os
import re
import sys

import package_pack

DONOR_NAME = {"SpaceMarine": "Space Marines", "Ork": "Orks", "Necron": "Necrons", "AdeptusMechanicus": "Adeptus Mechanicus"}


def load_jsonc(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path).read(), flags=re.M))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    repo = os.path.abspath(os.path.expanduser(sys.argv[1]))
    status = sys.argv[2] if len(sys.argv) > 2 else "Names and commanders only so far: units and buildings still look and play like the donor's."
    pack = load_jsonc(os.path.join(repo, "pack", "pack.json"))
    if pack.get("localArt") == "retribution":
        print("Keeping the hand-written local conversion instructions and in-game gallery.")
        return
    names = load_jsonc(os.path.join(repo, "pack", "names.json"))
    pid, donor = pack["id"], pack["donor"]
    dn = DONOR_NAME.get(donor, donor)
    zipped = package_pack.zip_name(repo, pack)
    word = {"SpaceMarine": "spm", "Ork": "ork", "Necron": "nec", "AdeptusMechanicus": "adm"}.get(donor, "?")
    out = [f"# {pack['name']} for Dawn of War IV", ""]
    out += [f"A faction pack for [DoW4 Factions](https://github.com/narfman0/dow4-factions): **{pack['name']}** as its own entry in the",
            f"skirmish lobby, playing on the {dn} rules. Skirmish; online play is experimental, read [the warnings](https://github.com/narfman0/dow4-factions#multiplayer-experimental-read-this-first) first.", "", f"**Status:** {status}", ""]
    out += ["## Commanders", "", "| Commander | Rules of | |", "|---|---|---|"]
    for h in pack.get("heroes", []):
        if not h.get("primarch"):
            out.append(f"| {h.get('name', h['id'])} | `{h['donor']}` | {h.get('blurb', '')} |")
    for h in pack.get("heroes", []):
        if h.get("primarch"):
            out += ["", f"### {h.get('name', h['id'])}: bought during the match", "", f"{h.get('blurb', '')} (`{h['donor']}`)", "",
                    "He is not on the lobby's commander list: pick one of the commanders above and buy him at the headquarters during the match,",
                    "beside your commander, once the third production building is upgraded. If he falls, you can buy him again for the same price.",
                    "Computer players buy him too, from Medium up."]
    units = [(k, v) for k, v in names.get("prefixes", {}).items() if k.startswith("unit_")]
    bdgs = [(k, v) for k, v in names.get("prefixes", {}).items() if k.startswith("bdg_")]
    if units:
        out += ["", "## Units", "", f"| {pack['name']} | {dn} unit it is a twin of |", "|---|---|"]
        for k, v in units:
            out.append(f"| {v} | `{k.replace('_' + pid + '_', '_' + word + '_')}*` |")
    if bdgs:
        seen = set()
        out += ["", "## Buildings", "", f"| {pack['name']} | {dn} building it is a twin of |", "|---|---|"]
        for k, v in bdgs:
            if v in seen:
                continue
            seen.add(v)
            out.append(f"| {v} | `{k.replace('_' + pid + '_', '_' + word + '_')}*` |")
    out += ["", "## Install", "",
            "1. Install the **DoW4 BepInEx Pack** from Nexus Mods and start the game once.",
            f"2. Download `{zipped}-<version>.zip` from this repository's Releases page and unpack it into the game folder, next to",
            f"   `DawnOfWar4.exe`. Nothing else is needed: the zip adds one folder, `BepInEx/plugins/{zipped}/`, with the faction and its own copy",
            "   of the shared plugin. With several factions the newest copy runs for all of them, so the order of unpacking does not matter.",
            f"3. Pick **{pack['name']}** in the skirmish lobby's faction list.", "",
            "**Update:** unpack the new zip over the old one.", "",
            f"**Uninstall:** delete `BepInEx/plugins/{zipped}/`.", "",
            "## Languages",
            "",
            "After version 0.9.1 the faction follows the language of the game's texts: English, German, French, Italian,",
            "Spanish, Polish, Brazilian Portuguese, Russian, Turkish, Japanese, Korean, Simplified and Traditional Chinese. Voices are English. The translations (`pack/lang/`) are machine-made.",
            "Corrections are welcome, as an issue or a pull request:",
            "[how to change one](https://github.com/narfman0/dow4-factions/blob/main/docs/pack-authoring.md#other-languages).",
            "",
            "## What is in this repository", "",
            "Data tables only: identifiers, donor links, names and numbers (`pack/*.json`), MIT licence. The models, unit pictures and",
            "voices are in the release zip only; they are built with the DoW4 Factions tools.", "",
            "Unofficial fan project. Warhammer 40,000 and Dawn of War are trademarks of Games Workshop; Dawn of War IV",
            "is by KING Art Games.", ""]
    open(os.path.join(repo, "README.md"), "w").write("\n".join(out))
    print("wrote", os.path.join(repo, "README.md"), len(out), "lines")


if __name__ == "__main__":
    main()
