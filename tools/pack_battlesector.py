#!/usr/bin/env python3
"""Make better-looking local stand-ins for a pack's models from your own copy of Warhammer 40,000: Battlesector.

    pack_battlesector.py <pack repo> <Battlesector folder, or one faction bundle> [model ...]
                         [--out DIR] [--maxtex 2048] [--maxmap 1024] [--dry] [--drop-glb]

tools/better_models.py does all of this for a player: finds the games through Steam, runs this, installs the result.

Without model names it makes every model tools/battlesector.json lists for the pack. The pack's own models stay the
default: the results go to <repo>/out/override/models (git-ignored, left out by tools/package_pack.py) and only count once
you copy them to BepInEx/plugins/DoW4Factions/packs/<pack id>/models/override/ in the game folder. Delete them there
and the pack's models are back.

Nothing of Battlesector is in this repository. Read its End Users Agreement.pdf first: section 3.4 does not allow
copying or reusing the game's content, so running this is your decision. Do not pass the results on.
Needs: pip install UnityPy numpy Pillow
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lighten_glb import lighten  # noqa: E402
import battlesector2glb as bs  # noqa: E402

FIELDS = ("lift", "yaw", "moveSpeed")
KINDS = ("idle", "move", "melee", "fire", "die")


def read(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path, encoding="utf-8").read(), flags=re.M))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("game")
    ap.add_argument("models", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--maxtex", type=int, default=2048)
    ap.add_argument("--maxmap", type=int, default=1024)
    ap.add_argument("--drop-glb", action="store_true", help="do not keep the GLBs in <repo>/out/battlesector")
    ap.add_argument("--dry", action="store_true", help="check names against the game's files, write nothing")
    a = ap.parse_args()
    repo = os.path.abspath(os.path.expanduser(a.repo))
    pack = read(os.path.join(repo, "pack", "pack.json"))["id"]
    table = read(os.path.join(HERE, "battlesector.json")).get(pack)
    if not isinstance(table, dict):
        sys.exit(f"tools/battlesector.json has nothing for pack '{pack}'")
    want = a.models or list(table["models"])
    unknown = [m for m in want if m not in table["models"]]
    if unknown:
        sys.exit(f"not in tools/battlesector.json: {', '.join(unknown)}; it has: {', '.join(table['models'])}")
    env = bs.load(a.game, table["faction"])
    units, arms = bs.prefabs(env), bs.weapons(env)
    bad = []
    for name in want:
        t = table["models"][name]
        if t["prefab"] not in units:
            print(f"FAIL {name}: no {t['prefab']} in the game's files")
            bad.append(name)
            continue
        prefab = bs.Prefab(units[t["prefab"]])
        clips = list(dict.fromkeys(c for k in KINDS for c in t.get(k, [])))
        missing = [c for c in clips if c not in prefab.clips]
        if missing:
            print(f"FAIL {name}: no clip {', '.join(missing)}; there are: {', '.join(prefab.clips)}")
            bad.append(name)
            continue
        for slot, weapon in t.get("weapons", {}).items():
            if weapon not in arms or int(slot) not in prefab.slots or not prefab.attach(int(slot), arms[weapon]):
                missing.append(f"{weapon} on slot {slot}")
        if missing:
            print(f"FAIL {name}: cannot hang {', '.join(missing)}; slots {sorted(prefab.slots)}")
            bad.append(name)
            continue
        if a.dry:
            print(f"ok   {name} <- {t['prefab']}, {len(clips)} clips")
            continue
        glb = os.path.join(repo, "out", "battlesector", name + ".glb")
        info = bs.convert(prefab, glb, clips, set(t.get("hide", [])), a.maxtex, a.maxmap)
        if "lighten" in t:
            lighten(glb, t["lighten"])
        cmd = [sys.executable, os.path.join(HERE, "pack_override.py"), repo, name, glb, "--maxtex", str(a.maxtex),
               "--maxmap", str(a.maxmap), "--height", f"{info['height'] * t['scale']:.3f}"]
        if a.out:
            cmd += ["--out", a.out]
        for k in FIELDS:
            if k in t:
                cmd += ["--" + k, str(t[k])]
        for k in KINDS:
            cmd += [f"--{k}={','.join(t.get(k, []))}"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if a.drop_glb:
            os.remove(glb)
        if r.returncode:
            print(f"FAIL {name}: {(r.stderr or r.stdout).strip()[-600:]}")
            bad.append(name)
        else:
            # the guns that follow the target (plugin/Combat.cs); [] = the pack model's joints do not apply here
            js = os.path.join(a.out or os.path.join(repo, "out", "override", "models"), name + ".json")
            spec = read(js)
            spec["aim"] = t.get("aim", [])
            for k in ("leftHanded", "rightHanded"):   # the hand that holds the blade (tools/hand_check.py)
                if k in t:
                    spec[k] = t[k]
            with open(js, "w") as f:
                json.dump(spec, f, indent=1)
            print("ok   " + r.stdout.strip().splitlines()[0], flush=True)
    if bad:
        sys.exit(f"{len(bad)} of {len(want)} failed: {', '.join(bad)}")


if __name__ == "__main__":
    main()
