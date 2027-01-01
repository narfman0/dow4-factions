#!/usr/bin/env python3
"""Another level (a denser or thinner mesh of our own) for a model of the local Retribution conversion, see plugin/Levels.cs.

    dow2_level.py <pack repo> <game folder> <model> <level> <mesh folder> --above X | --below X  [--max 2048]

Writes <repo>/out/override/models/<model>~<level>.tyrm and .paint and adds "levels" to <model>.json beside them: X is the share of the screen's height above
(a denser mesh) or below (a thinner one) which the plugin shows it. The model itself has to be converted already (tools/pack_dow2.py).
Skeleton and rest pose are Retribution's, taken from the same files as the model's. The mesh folder holds what was made here:

    low.npz     v (points, metres of the skeleton, front -Y, up Z), n (normals), uv (per corner, 0 0 = bottom left), f (triangles), names (bones), w (points x bones)
    color.png   in the colours of the pack's tint (tools/dow2.json)      share.png   how much of flesh, shell and trim a pixel holds
    normal.png  tangent space, green up                                 orm.png     shade, roughness, metal

NOT for a download: retribution.py validate() stops the packing while a level, or a word of it, is in out/override (tools/test_levels_pack.py).
Use a copy of the pack's out/override, never the one the player's conversion lies in.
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
from pack_dow2 import read  # noqa: E402
from pack_paint import write as write_paint  # noqa: E402


def points(uv, f, w):
    """One point per place and UV: -> places (numbers of the points they come from), uv, triangles"""
    key = np.concatenate([f.reshape(-1, 1), np.round(uv.reshape(-1, 2) * 65536).astype(np.int64)], 1)
    u, back = np.unique(key, axis=0, return_inverse=True)
    return u[:, 0], u[:, 1:] / 65536, back.reshape(-1, 3)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ("repo", "game", "model", "level", "folder"):
        ap.add_argument(k)
    ap.add_argument("--above", type=float)
    ap.add_argument("--below", type=float)
    ap.add_argument("--max", type=int, default=2048)
    ap.add_argument("--glb", help="write only this GLB, with the model's clips, to look at the level in Blender")
    a = ap.parse_args()
    if (a.above is None) == (a.below is None):
        ap.error("either --above or --below")
    from PIL import Image
    repo = os.path.abspath(os.path.expanduser(a.repo))
    table = read(os.path.join(HERE, "dow2.json"))[read(os.path.join(repo, "pack", "pack.json"))["id"]]
    t, out = table["models"][a.model], os.path.join(repo, "out", "override", "models")
    unit = dg2.Unit(d2.Game(a.game), t["skeleton"], t["meshes"])
    hide = set(t.get("hide", []))
    size = lambda ms: np.ptp(np.concatenate([m.pos[np.unique(f)] for m in ms for n, f in m.parts if n not in hide])[:, 1])
    old = size(unit.meshes)
    bind = {n: (m, i) for x in unit.meshes for n, m, i in x.bones}  # the rest pose the model's own mesh is bound in
    z = np.load(os.path.join(a.folder, "low.npz"))
    at, uv, f = points(z["uv"], z["f"], z["w"])
    names, w = [str(n) for n in z["names"]], z["w"][at].astype(np.float64)
    full = [n if n in unit.index else "bip01 " + n for n in names]
    lost = [n for n in full if n not in unit.index]
    if lost:
        sys.exit(f"no such bones in {t['skeleton']}: {lost}")
    order = np.argsort(-w, axis=1)[:, :4]
    m = d2.Mesh()
    turn = lambda v: np.stack([-v[:, 0], v[:, 2], -v[:, 1]], 1)  # Blender's axes -> that game's, which is left-handed
    m.pos, m.normal, m.uv = turn(z["v"][at].astype(np.float64)), turn(z["n"][at].astype(np.float64)), np.stack([uv[:, 0], 1 - uv[:, 1]], 1)
    m.joints, m.weights = order.astype(np.int64), np.take_along_axis(w, order, 1)
    m.weights /= m.weights.sum(1, keepdims=True)
    rest = lambda n: bind.get(n) or (unit.bones[unit.index[n]][2], np.linalg.inv(unit.bones[unit.index[n]][2]))
    m.bones = [(n, *rest(n)) for n in full]
    m.parts, m.material, m.source, m.variables = [("level", f[:, ::-1])], "level", a.level, {"diffusetex": "level"}
    unit.meshes = [m]
    images = {k: dg2.shrink(Image.open(os.path.join(a.folder, n + ".png")).convert("RGB"), a.max) for k, n in (("color", "color"), ("orm", "orm"), ("normal", "normal"))}
    pictures = dg2.textures(images, "level")
    unit.pictures = lambda *_: pictures
    if a.glb:
        js = read(os.path.join(out, a.model + ".json"))
        return print(dg2.convert(unit, a.glb, [c for k in ("idle", "move", "melee", "die") for c in js[k]]))
    dst = os.path.join(out, f"{a.model}~{a.level}.tyrm")
    with tempfile.TemporaryDirectory() as tmp:
        glb = os.path.join(tmp, "level.glb")
        dg2.convert(unit, glb, [])
        # the shade goes in as glTF's occlusion, which the converter reads from the same picture
        r = subprocess.run([sys.executable, os.path.join(HERE, "glb2tyrm.py"), glb, dst, "--no-clips", "--keepall", "--maxtex", str(a.max), "--maxmap", str(a.max)], capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stderr[-2000:])
        info = json.loads(r.stdout.strip().splitlines()[-1])
    share = np.asarray(Image.open(os.path.join(a.folder, "share.png")).convert("RGB"), np.float32) / 255
    write_paint(dst[:-5] + ".paint", share)
    js = os.path.join(out, a.model + ".json")
    spec = read(js)
    spec.setdefault("levels", {})[a.level] = {"above": a.above} if a.above is not None else {"below": a.below}
    with open(js, "w", encoding="utf-8") as fo:
        json.dump(spec, fo, indent=1)
    print(f"{dst}: {info['tris']} triangles, {info['verts']} points, {os.path.getsize(dst) // 1024} KB, height {size([m]):.3f} against {old:.3f}")


if __name__ == "__main__":
    main()
