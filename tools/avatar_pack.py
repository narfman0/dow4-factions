#!/usr/bin/env python3
"""A test copy of a pack that has an avatar (units.json "altars"; docs/avatars-plan.md). His numbers are the pack's own.

    tools/avatar_pack.py --belfry <pack repo> <dest dir>    the pack as it is, he comes out of the altar for sacrificed squads
    tools/avatar_pack.py <pack repo> <dest dir>             no altar, he is bought at the headquarters (steps 2 and 3: purchase, limit, population, upkeep)
    AVATAR="hp=3 sweep.damage=80" in the environment: other numbers for a trial

<dest>/pack is a copy of the repo's pack/, <dest>/out the repo's built art by links. The repo itself is not touched.
"""
import json
import os
import shutil
import sys

PRICE, TIME = [1500, 300], 60      # at the headquarters, for the test only


def main():
    args = [a for a in sys.argv[1:] if a != "--belfry"]
    belfry = len(args) != len(sys.argv) - 1
    if len(args) != 2:
        sys.exit(__doc__)
    repo, dest = (os.path.abspath(os.path.expanduser(a)) for a in args)
    with open(os.path.join(repo, "pack", "units.json"), encoding="utf-8") as f:
        units = json.load(f)
    if not units.get("altars"):
        sys.exit(f"{repo}: no altar in pack/units.json")
    avatar = next(iter(units["altars"].values()))["unit"]
    for spot in os.environ.get("AVATAR", "").split():
        key, value = spot.split("=")
        *path, last = key.split(".")
        at = units["extra"][avatar]
        for p in path:
            at = at[p]
        at[last] = float(value)
    if not belfry:
        del units["altars"]
        units.setdefault("offers", []).append({"at": "bdg_spm_hq", "like": "unit_spm_infiltrat_boltcarbine_default", "unit": avatar, "price": PRICE, "time": TIME})
        units["stats"]["unit_spm_infiltrat"]["population"] = 7      # the key on a plain squad

    shutil.rmtree(dest, ignore_errors=True)
    shutil.copytree(os.path.join(repo, "pack"), os.path.join(dest, "pack"))
    with open(os.path.join(dest, "pack", "units.json"), "w", encoding="utf-8") as f:
        json.dump(units, f, indent=1)
    built = os.path.realpath(os.path.join(repo, "out"))
    os.makedirs(os.path.join(dest, "out"))
    for part in ("models", "cards", "audio"):
        os.symlink(os.path.join(built, part), os.path.join(dest, "out", part))
    print(dest)


if __name__ == "__main__":
    main()
