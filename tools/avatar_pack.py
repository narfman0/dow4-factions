#!/usr/bin/env python3
"""A test copy of the Death Guard pack that sells a placeholder avatar (docs/avatars-plan.md, steps 2 and 3).

    tools/avatar_pack.py <pack repo> <dest dir>             he is bought at the headquarters
    tools/avatar_pack.py --belfry <pack repo> <dest dir>    he is not for sale: he comes out of the Rotting Belfry for sacrificed squads (step 4);
                                                            its looks are the pack's fortress tower, drawn larger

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
TOWER, TOWER_BODY = "bdg_dgu_belfry_s1", "bld_tower"
ALTARS = {TOWER: {"donor": "bdg_spm_production3_s1", "needs": "bdg_spm_production3_s2", "price": [800, 120], "time": 60, "unit": ID, "full": 1500, "bell": 30}}
TOWER_NAMES = {TOWER + "_name": "Rotting Belfry", TOWER + "_role": "Sacrifice", ID + "_name": "The Last Toll", ID + "_description": "Comes out of the Rotting Belfry.",
               TOWER + "_description": "Send infantry squads in with a right click. They are gone for good, and each fills the belfry by its worth. "
                                       "When it is full the bell tolls for 30 seconds, then The Last Toll comes. If the belfry falls before that, everything given is lost."}
NAMES = {ID + "_name": "Avatar (placeholder)", ID + "_description": "A test unit: one at a time, bought at the headquarters.", ID + "_role": "Avatar"}


def main():
    args = [a for a in sys.argv[1:] if a != "--belfry"]
    belfry = len(args) != len(sys.argv) - 1
    if len(args) != 2:
        sys.exit(__doc__)
    repo, dest = (os.path.abspath(os.path.expanduser(a)) for a in args)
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
        kept = d.get("offers", [])   # the primarch's
        d.update(copy.deepcopy(UNITS))
        if belfry:
            d.update(offers=kept, altars=copy.deepcopy(ALTARS))
            next(v for v in (d.get("stats", d), d) if "unit_spm_outrider" in v)["unit_spm_outrider"]["boards"] = False   # drones are no infantry
            return
        next(u for u in d["units"] if u["id"] == "unit_dgu_mortarion").update(population=20, upkeep=90)
        d["stats"]["unit_spm_infiltrat"]["population"] = 7

    def mapping(d):
        d["models"]["avatar"] = dict(d["models"][BODY], height=9.0)
        d["units"]["dgu_avatar"] = "avatar"
        if belfry:
            d["models"]["belfry"] = dict(d["models"][TOWER_BODY], height=20.0)
            d["units"]["bdg_dgu_belfry*"] = "belfry"

    edit("units.json", units)
    edit("mapping.json", mapping)
    edit("names.json", lambda d: d["names"].update({**NAMES, **(TOWER_NAMES if belfry else {})}))
    edit("voices.json", lambda d: d["ids"].update({ID: ["daemons/nurgle_herald"]}))

    built = os.path.realpath(os.path.join(repo, "out"))
    os.makedirs(os.path.join(out, "models"))
    os.symlink(os.path.join(built, "audio"), os.path.join(out, "audio"))
    shutil.copytree(os.path.join(built, "cards"), os.path.join(out, "cards"))
    for card in ("", "cut/"):   # the build menu's picture goes by the model's name
        if belfry and os.path.exists(os.path.join(out, "cards", card + TOWER_BODY + ".png")):
            shutil.copy(os.path.join(out, "cards", card + TOWER_BODY + ".png"), os.path.join(out, "cards", card + "belfry.png"))
    for name in os.listdir(os.path.join(built, "models")):
        src = os.path.join(built, "models", name)
        os.symlink(src, os.path.join(out, "models", name))
        for body, copied in ((BODY, "avatar"), (TOWER_BODY, "belfry")):
            if name.split(".")[0] == body:
                os.symlink(src, os.path.join(out, "models", name.replace(body, copied, 1)))
    print(dest)


if __name__ == "__main__":
    main()
