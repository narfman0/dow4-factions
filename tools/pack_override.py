#!/usr/bin/env python3
"""Turn your own model into a local stand-in for one of a pack's models.

    pack_override.py <pack repo> <model> <in.glb> [--out DIR] [--height M] [--fit X] [--yaw DEG] [--lift M]
                     [--moveSpeed M/S] [--idle a,b] [--move a] [--melee a,b] [--fire a] [--die a,b]
                     [--fps 30] [--maxtex 2048] [--maxmap 1024]

<model> is a model name from <repo>/pack/mapping.json. The GLB comes from any converter (another game you own, your
own sculpt): skinned or rigid, clips as glTF animations, any scale. Writes DIR/<model>.tyrm and, when a setting
differs from the pack's model, DIR/<model>.json. DIR defaults to <repo>/out/override/models; copy both files to
BepInEx/plugins/DoW4Factions/packs/<pack id>/models/override/ in the game folder (OVERRIDE=1 tools/testrun.sh does it
for a test run). A picture <repo>/out/override/cards/<model>.png goes to packs/<pack id>/cards/override/ the same way.

The plugin uses the stand-in instead of the pack's model of that name and goes back to the pack's model when the
file is broken or has none of the idle or move clips it names. Clip lists not given are taken from mapping.json, so
a GLB whose animations carry the pack model's clip names needs no --idle/--move at all.
These files are yours: nothing under out/ is ever part of a repository or a release.
Run with a python that has numpy + Pillow (tools/glb2tyrm.py needs them).
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ("idle", "move", "melee", "fire", "die")
NUMBERS = ("height", "fit", "yaw", "lift", "moveSpeed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("model")
    ap.add_argument("glb")
    ap.add_argument("--out")
    for k in NUMBERS:
        ap.add_argument("--" + k, type=float)
    for k in KINDS:
        ap.add_argument("--" + k, help="comma-separated clip names")
    ap.add_argument("--fps", default="30")
    ap.add_argument("--maxtex", default="2048")
    ap.add_argument("--maxmap", default="1024", help="largest side of normal and mask maps; 0 = leave them out")
    a = ap.parse_args()
    repo = os.path.abspath(os.path.expanduser(a.repo))
    out = a.out or os.path.join(repo, "out", "override", "models")
    txt = re.sub(r"^\s*//.*$", "", open(os.path.join(repo, "pack", "mapping.json"), encoding="utf-8").read(), flags=re.M)
    models = json.loads(txt)["models"]
    if a.model not in models:
        sys.exit(f"no model '{a.model}' in pack/mapping.json; names: {', '.join(sorted(models))}")
    stock = models[a.model]
    spec = {k: getattr(a, k) for k in NUMBERS if getattr(a, k) is not None}
    for k in KINDS:
        if getattr(a, k) is not None:
            spec[k] = [c for c in getattr(a, k).split(",") if c]
    clips = []
    for k in KINDS:
        for c in spec.get(k, stock.get(k, [])):
            if c not in clips:
                clips.append(c)
    clips += [c for k in ("stages", "cast") for c in stock.get(k, {}).values() if c not in clips]  # plugin/Stages.cs, always the pack's

    os.makedirs(out, exist_ok=True)
    dst = os.path.join(out, a.model + ".tyrm")
    r = subprocess.run([sys.executable, os.path.join(HERE, "glb2tyrm.py"), a.glb, dst, "--clips", ",".join(clips),
                        "--fps", a.fps, "--maxtex", a.maxtex]
                       + (["--no-maps"] if a.maxmap == "0" else ["--maxmap", a.maxmap]), capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-3000:])
    info = json.loads(r.stdout.strip().splitlines()[-1])
    have = {c[0] for c in info["clips"]}
    js = os.path.join(out, a.model + ".json")
    if spec:
        json.dump(spec, open(js, "w"), indent=1)
    elif os.path.exists(js):
        os.remove(js)
    print(f"{dst}: {info['joints']} joints, {info['tris']} tris, {os.path.getsize(dst) // 1024} KB" + (f" + {os.path.basename(js)}" if spec else ""))
    ok = True
    for k in KINDS:
        want = spec.get(k, stock.get(k, []))
        miss = [c for c in want if c not in have]
        print(f"  {k:5} {len(want) - len(miss)}/{len(want)} clips" + (f"  missing: {', '.join(miss)}" if miss else ""))
        if k in ("idle", "move") and want and len(miss) == len(want):
            ok = False
    if not ok:
        sys.exit("no idle or no move clip matched: the game would refuse this override. Name the GLB's clips with --idle/--move.")


if __name__ == "__main__":
    main()
