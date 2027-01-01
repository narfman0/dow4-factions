#!/usr/bin/env python3
"""Retribution's own thinner meshes as far levels of the local Tyranid conversion (plugin/Levels.cs, [General] CloseUpModels; docs/swarm-performance.md).

    dow2_native_levels.py <pack repo> <game folder> [model ...] [--metres 80] [--name low]

For every unit model of tools/dow2.json whose parts come with a coarser mesh in that game: <repo>/out/override/models/<model>~low.tyrm and "levels" in the
<model>.json beside it, which is there already (tools/pack_dow2.py). A part that has one mesh only stays as it is. The level has the model's joints, rest pose and
picture layout, which is checked here, so its file holds no pictures: the plugin draws it with the model's own, army colours included.

NOT for a download: retribution.py validate() stops the packing while a level is in out/override. Use a copy of the pack's out/override.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dow2_files as d2  # noqa: E402
import dow2_glb as dg2  # noqa: E402
import thin_tyrm as tt  # noqa: E402
from pack_dow2 import read  # noqa: E402


TAN = 0.2309  # half the height of the game camera's view at 1 m: it sees 26 degrees


def on_model(level, model, lightened):
    """Puts the level on the model's joints, by name, and makes sure of what the plugin relies on: the same rest pose, the same pictures in the same layout."""
    if not lightened and [b for _, b in level["tex"]] != [b for _, b in model["tex"]]:
        raise ValueError("other pictures: the model was converted by another version of the tools or with other limits")
    if [t for t, _ in level["subs"]] != [t for t, _ in model["subs"]]:
        raise ValueError("another split into parts")
    at = {n.lower(): i for i, (n, _) in enumerate(model["joints"])}
    used = np.unique(level["bi"][level["bw"] > 1e-4])
    lost = [level["joints"][i][0].decode() for i in used if level["joints"][i][0].lower() not in at]
    if lost:
        raise ValueError(f"joints the model does not have: {lost}")
    to = np.array([at.get(n.lower(), 0) for n, _ in level["joints"]], "<u2")
    binds = [np.frombuffer(m["bind"], "<f4").reshape(-1, 16) for m in (level, model)]
    off = np.abs(binds[0][used] - binds[1][to[used]]).max()
    if off > 1e-4:
        raise ValueError(f"another rest pose, off by {off:.4f}")
    level.update(bi=np.where(level["bw"] > 1e-4, to[level["bi"]], 0).astype("<u2"), joints=model["joints"], bind=model["bind"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("game")
    ap.add_argument("models", nargs="*")
    ap.add_argument("--metres", type=float, default=80, help="shown from this distance on, at the zoom of a match's start (its camera stands 100 m away)")
    ap.add_argument("--name", default="low")
    ap.add_argument("--max", type=int, default=2048)
    a = ap.parse_args()
    repo = os.path.abspath(os.path.expanduser(a.repo))
    table = read(os.path.join(HERE, "dow2.json"))[read(os.path.join(repo, "pack", "pack.json"))["id"]]
    out, game = os.path.join(repo, "out", "override", "models"), d2.Game(a.game)
    full = few = 0
    for name, t in table["models"].items():
        if (a.models and name not in a.models) or name.startswith("bld_") or "sculpt" in t:
            continue
        unit = dg2.Unit(game, t["skeleton"], t["meshes"], least=True)
        model = tt.read(os.path.join(out, name + ".tyrm"))
        full += tt.tris(model)
        if not any(m.level for m in unit.meshes):
            few += tt.tris(model)
            print(f"{name:16} {tt.tris(model):6} triangles, no coarser mesh in the game")
            continue
        hide = set(t.get("hide", []))
        how = hide, {**table.get("tint", {}), **t.get("tint", {})}, t.get("gain", dg2.GAIN), a.max, a.max, t.get("swap", [])
        unit, _ = dg2.painted_unit(unit, *how)
        if "lighten" in t:   # the finished model's picture was changed afterwards (tools/lighten_glb.py): compared with the one from before that
            if dg2.painted_unit(dg2.Unit(game, t["skeleton"], t["meshes"]), *how)[0].pictures() != unit.pictures():
                sys.exit(f"{name}: other pictures than the full mesh")
        with tempfile.TemporaryDirectory() as tmp:
            glb, tyrm = os.path.join(tmp, "level.glb"), os.path.join(tmp, "level.tyrm")
            dg2.convert(unit, glb, [], hide)
            r = subprocess.run([sys.executable, os.path.join(HERE, "glb2tyrm.py"), glb, tyrm, "--no-clips", "--keepall", "--maxtex", str(a.max), "--maxmap", str(a.max)], capture_output=True, text=True)
            if r.returncode:
                sys.exit(r.stderr[-2000:])
            level = tt.read(tyrm)
        try:
            on_model(level, model, "lighten" in t)
        except ValueError as e:
            sys.exit(f"{name}: {e}")
        dst = os.path.join(out, f"{name}~{a.name}.tyrm")
        tt.write(level, dst, False)
        js = os.path.join(out, name + ".json")
        spec = read(js)
        below = spec["height"] / (2 * TAN * a.metres)
        spec.setdefault("levels", {})[a.name] = {"below": round(below, 4)}
        with open(js, "w", encoding="utf-8") as f:
            json.dump(spec, f, indent=1)
        few += tt.tris(level)
        high = lambda m: float(np.ptp(m["pos"][:, 1]))
        print(f"{name:16} {tt.tris(model):6} -> {tt.tris(level):6} triangles (levels {sorted({m.level for m in unit.meshes})}), {len(model['pos'])} -> {len(level['pos'])} points, "
              f"height {high(model):.3f} -> {high(level):.3f}, below {100 * below:.1f} % of the screen's height, {os.path.getsize(dst) // 1024} KB", flush=True)
    print(f"{'together':16} {full:6} -> {few:6}")


if __name__ == "__main__":
    main()
