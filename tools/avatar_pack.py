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
DONOR = "wpn_spm_dreadnoughtrdm_onsgatling_"
# step 6: he strikes with his bell's clapper, no guns, no charge; every blow hits all around him and buildings harder; where he falls the ground is blighted
AVATAR = {"donor": "unit_spm_dreadnoughtrdm_onsgatling_default", "card": BODY, "hp": 4.3, "damage": 0.4, "speed": 0.8,
          "population": 40, "upkeep": [150, 6], "limit": 1, "style": "melee",
          "silent": [DONOR + "hvyonslaughtgatling", DONOR + "hvyflamer", DONOR + "fragstormgrenadelauncher", DONOR + "charge"],
          "sweep": {"radius": 9, "damage": 600, "every": 1.5, "ap": 6, "buildings": 1.25, "heavy": 0.05},
          "fall": {"radius": 20, "seconds": 30, "damage": 10, "ap": 4}}
UNITS = {
    "extra": {ID: AVATAR},
    "drop": {ID: ["*", "loadout"]},
    "offers": [{"at": "bdg_spm_hq", "like": "unit_spm_infiltrat_boltcarbine_default", "unit": ID, "price": [1500, 300], "time": 60}],
}
TOWER, TOWER_BODY = "bdg_dgu_belfry_s1", "bld_tower"
ALTARS = {TOWER: {"donor": "bdg_spm_production3_s1", "needs": "bdg_spm_production3_s2", "price": [800, 120], "time": 60, "unit": ID, "full": 1500, "bell": 30}}
TOWER_NAMES = {TOWER + "_name": "Rotting Belfry", TOWER + "_role": "Sacrifice", ID + "_name": "The Last Toll", ID + "_description": "Comes out of the Rotting Belfry.",
               TOWER + "_description": "Send infantry squads in with a right click. They are gone for good, and each fills the belfry by its worth. "
                                       "When it is full the bell tolls for 30 seconds, then The Last Toll comes. If the belfry falls before that, everything given is lost."}
# always on: the game's rot aura, 15 m, every 5 s a little damage and 2 armour less for 5 s; the button: 40 m, 30 % slower and 20 % less damage for 10 s, every 60 s
KNELL = {"like": "abi_spm_termcptuniq_offense_debuff", "give": [ID], "radius": 40, "duration": 10, "cooldown": 60, "buff": {"AllDamage": -0.2},
         "with": [["buff_nec_chronomancuniq_timefreeze_bubble_debuff", "MotionSpeed", -0.3]], "auto": "gorkanaut_selfDmgBuff"}
KNELL_NAMES = {"tooltip_abi_dgu_death_knell_title": "Death Knell", "tooltip_abi_dgu_death_knell_content": "Enemies within 40 m are 30 % slower and deal 20 % less damage for 10 seconds."}
NAMES = {ID + "_name": "Avatar (placeholder)", ID + "_description": "A test unit: one at a time, bought at the headquarters.", ID + "_role": "Avatar"}


def finished(repo, edit, belfry):
    """A repo that has the finished art (tools/avatar_art.py) keeps its own looks, card and voice."""
    def own(name):
        with open(os.path.join(repo, "pack", name), encoding="utf-8") as f:
            return json.load(f)
    models, voices = own("mapping.json")["models"], own("voices.json")["ids"]
    if "avatar" not in models:
        return
    edit("mapping.json", lambda d: d["models"].update({m: models[m] for m in ("avatar", "belfry") if m in models}))
    edit("units.json", lambda d: d["extra"][ID].update(card="avatar"))
    edit("voices.json", lambda d: d["ids"].update({ID: voices.get(ID, ["daemons/nurgle_herald"])}))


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
        rules = d["abilities"]
        rules["abi_dgu_creeping_rot"]["give"].append(ID)
        rules["abi_dgu_fire_frenzy"]["take"] = [ID]     # the Plague Hulk's, on the same donor
        rules["abi_com_retreat"] = {"take": [ID]}
        rules["abi_dgu_death_knell"] = copy.deepcopy(KNELL)
        for spot in os.environ.get("AVATAR", "").split():     # AVATAR="hp=3 damage=1.2 sweep.damage=80": other numbers for a trial
            key, value = spot.split("=")
            at = d["extra"][ID]
            *path, last = key.split(".")
            for p in path:
                at = at[p]
            at[last] = float(value)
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
    edit("names.json", lambda d: d["names"].update({**NAMES, **KNELL_NAMES, **(TOWER_NAMES if belfry else {})}))
    edit("voices.json", lambda d: d["ids"].update({ID: ["daemons/nurgle_herald"]}))

    built = os.path.realpath(os.path.join(repo, "out"))
    os.makedirs(os.path.join(out, "models"))
    os.symlink(os.path.join(built, "audio"), os.path.join(out, "audio"))
    shutil.copytree(os.path.join(built, "cards"), os.path.join(out, "cards"))
    for card in ("", "cut/"):   # the build menu's picture goes by the model's name
        if belfry and os.path.exists(os.path.join(out, "cards", card + TOWER_BODY + ".png")) and not os.path.exists(os.path.join(out, "cards", card + "belfry.png")):
            shutil.copy(os.path.join(out, "cards", card + TOWER_BODY + ".png"), os.path.join(out, "cards", card + "belfry.png"))
    for name in os.listdir(os.path.join(built, "models")):
        src = os.path.join(built, "models", name)
        os.symlink(src, os.path.join(out, "models", name))
        for body, copied in ((BODY, "avatar"), (TOWER_BODY, "belfry")):
            if name.split(".")[0] == body and not os.path.exists(os.path.join(built, "models", name.replace(body, copied, 1))):
                os.symlink(src, os.path.join(out, "models", name.replace(body, copied, 1)))
    finished(repo, edit, belfry)
    print(dest)


if __name__ == "__main__":
    main()
