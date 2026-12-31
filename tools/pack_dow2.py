#!/usr/bin/env python3
"""Make local stand-ins for a pack's models from your own copy of Dawn of War II: Retribution.

    pack_dow2.py <pack repo> <game folder> [model ...] [--out DIR] [--maxtex 1024] [--maxmap 1024] [--dry] [--drop-glb]

tools/better_models.py does all of this for a player: finds the games through Steam, runs this, installs the result.

Without model names it makes every model tools/dow2.json lists for the pack. The results go to <repo>/out/override/models
(git-ignored, left out by tools/package_pack.py) and count once they are in
BepInEx/plugins/DoW4Factions/packs/<pack id>/models/override/ in the game folder.

Nothing of that game is in this repository. Read its licence first (https://store.steampowered.com/eula/15620_eula_0): it
allows mods for that game only, not its content in another one, so running this is your decision. Do not pass the results
on. Needs: pip install UnityPy numpy Pillow
"""
import argparse
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lighten_glb import lighten  # noqa: E402
import dow2_files as d2  # noqa: E402
import dow2_glb as dg2  # noqa: E402

KINDS = ("idle", "move", "melee", "fire", "die")


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.loads(re.sub(r"^\s*//.*$", "", f.read(), flags=re.M))


def walk_speed(unit, name):
    """Metres a second the ground passes under the foot that stands on it: that game's clips walk on the spot."""
    names, parents, _, length, values, _ = unit.clips.clip(name)
    feet = [i for i, n in enumerate(names) if re.search("toe0$|foot$|hoof$", n.lower())]
    if not feet or len(values) < 4:
        return None
    x, y, z, w = np.moveaxis(values[..., 4:8] / np.linalg.norm(values[..., 4:8], axis=-1, keepdims=True), -1, 0)
    m = np.zeros(values.shape[:2] + (4, 4))
    m[..., :3, :3] = np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                               np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                               np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
    m[..., :3, 3], m[..., 3, 3] = values[..., :3], 1
    world = {}

    def at(i):
        if i not in world:
            world[i] = m[:, i] if parents[i] < 0 else at(parents[i]) @ m[:, i]
        return world[i]
    p = np.stack([at(i)[:, :3, 3] for i in feet], 1)  # frames, feet, xyz
    v = np.diff(p, axis=0) * (len(values) - 1) / length
    mid = (p[1:, :, 1] + p[:-1, :, 1]) / 2
    low = mid < mid.min(0) + 0.15 * (mid.max(0) - mid.min(0))
    return float(np.median(np.linalg.norm(v[low][:, [0, 2]], axis=1))) if low.any() else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("game")
    ap.add_argument("models", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--maxtex", type=int, default=1024)
    ap.add_argument("--maxmap", type=int, default=1024)
    ap.add_argument("--drop-glb", action="store_true", help="do not keep the GLBs in <repo>/out/dow2")
    ap.add_argument("--dry", action="store_true", help="check names against the game's files, write nothing")
    a = ap.parse_args()
    repo = os.path.abspath(os.path.expanduser(a.repo))
    pack = read(os.path.join(repo, "pack", "pack.json"))["id"]
    table = read(os.path.join(HERE, "dow2.json")).get(pack)
    if not isinstance(table, dict):
        sys.exit(f"tools/dow2.json has nothing for pack '{pack}'")
    want = a.models or list(table["models"])
    unknown = [m for m in want if m not in table["models"]]
    if unknown:
        sys.exit(f"not in tools/dow2.json: {', '.join(unknown)}; it has: {', '.join(table['models'])}")
    game, bad = d2.Game(a.game), []
    for name in want:
        t = table["models"][name]
        missing = [n for n in [t["skeleton"]] + t["meshes"] if dg2.path_of(game, n) is None]
        if missing:
            print(f"FAIL {name}: not in the game's files: {', '.join(missing)}")
            bad.append(name)
            continue
        unit = dg2.Unit(game, t["skeleton"], t["meshes"])
        clips = list(dict.fromkeys(c for k in KINDS for c in t.get(k, [])))
        missing = [c for c in clips if c not in unit.clips]
        if missing:
            print(f"FAIL {name}: no clip {', '.join(missing)}; there are: {', '.join(unit.clips)}")
            bad.append(name)
            continue
        spec = {k: t[k] for k in ("lift", "yaw", "moveSpeed") if k in t}
        if "moveSpeed" not in spec and t.get("move"):
            speed = walk_speed(unit, t["move"][0])
            if speed:
                spec["moveSpeed"] = round(speed * t["scale"], 2)
        if a.dry:
            print(f"ok   {name} <- {t['meshes'][0].rsplit('/', 1)[-1]}, {len(clips)} clips, {spec}")
            continue
        glb = os.path.join(repo, "out", "dow2", name + ".glb")
        info = dg2.convert(unit, glb, clips, set(t.get("hide", [])), {**table.get("tint", {}), **t.get("tint", {})},
                           t.get("gain", dg2.GAIN), a.maxtex, a.maxmap, t.get("swap", []))
        if "lighten" in t:
            lighten(glb, t["lighten"])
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
        with open(js, "w", encoding="utf-8") as f:
            json.dump(spec, f, indent=1)
        print("ok   " + r.stdout.strip().splitlines()[0], flush=True)
    if bad:
        sys.exit(f"{len(bad)} of {len(want)} failed: {', '.join(bad)}")


if __name__ == "__main__":
    main()
