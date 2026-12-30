#!/usr/bin/env python3
"""A test copy of the Death Guard pack that sells a placeholder avatar (docs/avatars-plan.md, steps 2 and 3).

    tools/avatar_pack.py <pack repo> <dest dir>

<dest>/pack is a copy of the repo's pack/ with the tables below put in, <dest>/out the repo's built art by links, plus the
Plague Hulk's model under the name `avatar`, drawn larger. The repo itself is not touched, so no player meets the placeholder.
Beside the avatar two rules try the population key on units that are bought already: a commander, who has no population entry in
the game's data, and a plain squad by a `stats` rule. tools/avatar_test.sh plays the copy.
"""
import copy
import json
import os
import shutil
import sys

ID = "unit_dgu_avatar"
BODY = "plague_hulk"
UNITS = {
    "extra": {ID: {"donor": "unit_spm_dreadnoughtrdm_onsgatling_default", "card": BODY, "hp": 2.5, "damage": 1.5, "speed": 0.8,
                   "population": 40, "upkeep": [150, 6], "limit": 1}},
    "drop": {ID: ["*"]},
    "offers": [{"at": "bdg_spm_hq", "like": "unit_spm_infiltrat_boltcarbine_default", "unit": ID, "price": [1500, 300], "time": 60}],
}
NAMES = {ID + "_name": "Avatar (placeholder)", ID + "_description": "A test unit: one at a time, bought at the headquarters.", ID + "_role": "Avatar"}


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    repo, dest = (os.path.abspath(os.path.expanduser(a)) for a in sys.argv[1:])
    pack, out = os.path.join(dest, "pack"), os.path.join(dest, "out")
    shutil.rmtree(dest, ignore_errors=True)
    shutil.copytree(os.path.join(repo, "pack"), pack)

    def edit(name, change):
        path = os.path.join(pack, name)
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        change(data)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)

    def units(d):
        d.update(copy.deepcopy(UNITS))
        next(u for u in d["units"] if u["id"] == "unit_dgu_mortarion").update(population=20, upkeep=90)
        d["stats"]["unit_spm_infiltrat"]["population"] = 7

    def mapping(d):
        d["models"]["avatar"] = dict(d["models"][BODY], height=9.0)
        d["units"]["dgu_avatar"] = "avatar"

    edit("units.json", units)
    edit("mapping.json", mapping)
    edit("names.json", lambda d: d["names"].update(NAMES))
    edit("voices.json", lambda d: d["ids"].update({ID: ["daemons/nurgle_herald"]}))

    built = os.path.realpath(os.path.join(repo, "out"))
    os.makedirs(os.path.join(out, "models"))
    for kind in ("cards", "audio"):
        os.symlink(os.path.join(built, kind), os.path.join(out, kind))
    for name in os.listdir(os.path.join(built, "models")):
        src = os.path.join(built, "models", name)
        os.symlink(src, os.path.join(out, "models", name))
        if name.split(".")[0] == BODY:
            os.symlink(src, os.path.join(out, "models", name.replace(BODY, "avatar", 1)))
    print(dest)


if __name__ == "__main__":
    main()
