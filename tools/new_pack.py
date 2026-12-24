#!/usr/bin/env python3
"""Start a faction pack repo: <dir>/pack/{pack.json,units.json,names.json,mapping.json} + .gitignore.

  new_pack.py <dir> <id> <name> <value> <donor faction> "<hero short>=<donor unit id>=<Name>=<blurb>" ...

The pack is data only (ids, donor links, names, numbers). Models, cards and audio are built into <dir>/out/
by the conversion tools from the owner's own copy of the source art and are never committed.
Existing files are left alone.
"""
import json
import pathlib
import sys

GITIGNORE = "out/\nsrc/\n*.glb\n*.tyrm\n*.ogg\n*.png\n!docs/*.png\n__pycache__/\n"


def main():
    if len(sys.argv) < 7:
        sys.exit(__doc__)
    root = pathlib.Path(sys.argv[1]).expanduser()
    pid, name, value, donor = sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
    heroes, units, names = [], [], {}
    for spec in sys.argv[6:]:
        short, donor_unit, hname, blurb = spec.split("=", 3)
        uid = f"unit_{pid}_{short}"
        heroes.append({"id": uid, "donor": donor_unit, "name": hname, "card": short, "blurb": blurb})
        units.append({"id": uid, "donor": donor_unit})
        names[uid + "_name"] = hname
    pack = root / "pack"
    pack.mkdir(parents=True, exist_ok=True)
    files = {
        "pack.json": {"id": pid, "name": name, "value": value, "donor": donor, "heroes": heroes},
        "units.json": {"units": units},
        "names.json": {"names": names, "words": []},
        "mapping.json": {"models": {}, "units": {}},
    }
    for fn, data in files.items():
        p = pack / fn
        if p.exists():
            print("kept", p)
            continue
        p.write_text(json.dumps(data, indent=2) + "\n")
        print("wrote", p)
    gi = root / ".gitignore"
    if not gi.exists():
        gi.write_text(GITIGNORE)


if __name__ == "__main__":
    main()
