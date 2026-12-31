#!/usr/bin/env python3
"""Make better-looking local stand-ins for a pack's models from your own copy of Dawn of War III.

    pack_dow3.py <pack repo> <Dawn of War III folder> [model ...] [--out DIR] [--maxtex 2048] [--maxmap 1024]
                 [--dry] [--drop-glb]

tools/better_models.py does all of this for a player: finds the games through Steam, runs this, installs the result.

Without model names it makes every model tools/dow3.json lists for the pack. The pack's own models stay the default:
the results go to <repo>/out/override/models (git-ignored, left out by tools/package_pack.py) and only count once you copy
them to BepInEx/plugins/DoW4Factions/packs/<pack id>/models/override/ in the game folder. Delete them there and the
pack's models are back.

Nothing of Dawn of War III is in this repository. Read its licence first (https://store.steampowered.com/eula/
285190_eula_1): 6(e) does not allow copying, modifying or derivative works, so running this is your decision. Do not
pass the results on. Needs: pip install UnityPy numpy Pillow
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dow3_files as d3  # noqa: E402
import dow3_glb as dg  # noqa: E402

KINDS = ("idle", "move", "melee", "fire", "die")


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.loads(re.sub(r"^\s*//.*$", "", f.read(), flags=re.M))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("game")
    ap.add_argument("models", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--maxtex", type=int, default=2048)
    ap.add_argument("--maxmap", type=int, default=1024)
    ap.add_argument("--drop-glb", action="store_true", help="do not keep the GLBs in <repo>/out/dow3")
    ap.add_argument("--dry", action="store_true", help="check names against the game's files, write nothing")
    a = ap.parse_args()
    repo = os.path.abspath(os.path.expanduser(a.repo))
    pack = read(os.path.join(repo, "pack", "pack.json"))["id"]
    table = read(os.path.join(HERE, "dow3.json")).get(pack)
    if not isinstance(table, dict):
        sys.exit(f"tools/dow3.json has nothing for pack '{pack}'")
    want = a.models or list(table["models"])
    unknown = [m for m in want if m not in table["models"]]
    if unknown:
        sys.exit(f"not in tools/dow3.json: {', '.join(unknown)}; it has: {', '.join(table['models'])}")
    game, bad = d3.Game(a.game), []
    for name in want:
        t = table["models"][name]
        missing = [n for n in [t["skeleton"]] + t["meshes"] if dg.path_of(n) + ".rgm" not in game.files]
        if missing:
            print(f"FAIL {name}: not in the game's files: {', '.join(missing)}")
            bad.append(name)
            continue
        unit = dg.Unit(game, t["skeleton"], t["meshes"])
        clips = list(dict.fromkeys(c for k in KINDS for c in t.get(k, [])))
        missing = [c for c in clips if c not in unit.clips]
        if missing:
            print(f"FAIL {name}: no clip {', '.join(missing)}; there are: {', '.join(unit.clips)}")
            bad.append(name)
            continue
        if a.dry:
            print(f"ok   {name} <- {t['meshes'][0].rsplit('/', 1)[-1]}, {len(clips)} clips")
            continue
        glb = os.path.join(repo, "out", "dow3", name + ".glb")
        info = dg.convert(unit, glb, clips, set(t.get("hide", [])), t.get("tint"), t.get("gain", dg.GAIN),
                          a.maxtex, a.maxmap, t.get("swap", []))
        spec = {k: t[k] for k in ("lift", "yaw") if k in t}
        ways = [unit.clips.info(c)[3] for c in t.get("move", [])]
        if any(ways):  # the clips say how fast they walk
            spec["moveSpeed"] = round(max(ways) * t["scale"], 2)
        cmd = [sys.executable, os.path.join(HERE, "pack_override.py"), repo, name, glb, "--maxtex", str(a.maxtex),
               "--maxmap", str(a.maxmap), "--height", f"{info['height'] * t['scale']:.3f}"]
        if a.out:
            cmd += ["--out", a.out]
        for k, v in spec.items():
            cmd += ["--" + k, str(v)]
        for k in KINDS:
            cmd += [f"--{k}={','.join(t.get(k, []))}"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if a.drop_glb:
            os.remove(glb)
        if r.returncode:
            print(f"FAIL {name}: {(r.stderr or r.stdout).strip()[-600:]}")
            bad.append(name)
            continue
        # the guns that follow the target (plugin/Combat.cs); [] = the pack model's joints do not apply here
        js = os.path.join(a.out or os.path.join(repo, "out", "override", "models"), name + ".json")
        spec = read(js)
        spec["aim"] = t.get("aim", [])
        for k in ("leftHanded", "rightHanded"):   # the hand that holds the blade (tools/hand_check.py)
            if k in t:
                spec[k] = t[k]
        with open(js, "w", encoding="utf-8") as f:
            json.dump(spec, f, indent=1)
        print("ok   " + r.stdout.strip().splitlines()[0], flush=True)
    if bad:
        sys.exit(f"{len(bad)} of {len(want)} failed: {', '.join(bad)}")


if __name__ == "__main__":
    main()
