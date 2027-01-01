#!/usr/bin/env python3
"""Another level (a denser or thinner mesh of our own) for a model of the local Retribution conversion, see plugin/Levels.cs.

Released levels stand in tools/dow2.json ("levels" of the model, with the checksum of their files), and tools/pack_dow2.py makes them together with the model, from
the mesh folder <model>~<level> beside the sculpts (tools/dow2_sculpt.py: $DOW4_SCULPTS, else ~/.local/share/dow4-nids). By hand, to try one:

    dow2_level.py <pack repo> <game folder> <model> <level> <mesh folder> --above X | --below X  [--max 2048]

Writes <repo>/out/override/models/<model>~<level>.tyrm and .paint and adds "levels" to <model>.json beside them: X is the share of the screen's height above
(a denser mesh) or below (a thinner one) which the plugin shows it. The model itself has to be converted already (tools/pack_dow2.py).
Skeleton and rest pose are Retribution's, taken from the same files as the model's. The mesh folder holds what was made here:

    low.npz     v (points, metres of the skeleton, front -Y, up Z), n (normals), uv (per corner, 0 0 = bottom left), f (triangles), names (bones), w (points x bones)
    color.png   in the colours of the pack's tint (tools/dow2.json)      share.png   how much of flesh, shell and trim a pixel holds
    normal.png  tangent space, green up                                 orm.png     shade, roughness, metal

A level that is not in tools/dow2.json is a trial: retribution.py validate() stops the packing while it, or a word of it, is in out/override (tools/test_levels_pack.py).
Try one in a copy of the pack's out/override, never in the one that the player's conversion lies in.
"""
import argparse
import hashlib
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
from pack_paint import write as write_paint  # noqa: E402


def points(uv, f, w):
    """One point per place and UV: -> places (numbers of the points they come from), uv, triangles"""
    key = np.concatenate([f.reshape(-1, 1), np.round(uv.reshape(-1, 2) * 65536).astype(np.int64)], 1)
    u, back = np.unique(key, axis=0, return_inverse=True)
    return u[:, 0], u[:, 1:] / 65536, back.reshape(-1, 3)


def read(path):
    from pack_dow2 import read as r  # here: pack_dow2 itself imports this file, so at the top it fails when this one is started by hand
    return r(path)


FILES = ("low.npz", "color.png", "share.png", "normal.png", "orm.png")


def folder_of(model, level):
    """the mesh folder of a released level, None where it is not (a player has the finished files from the pack's download)"""
    path = os.path.join(os.environ.get("DOW4_SCULPTS") or os.path.expanduser("~/.local/share/dow4-nids"), f"{model}~{level}")
    return path if os.path.isdir(path) else None


def checksum(folder):
    h = hashlib.sha256()
    for n in FILES:
        with open(os.path.join(folder, n), "rb") as fo:
            h.update(fo.read())
    return h.hexdigest()


def make(game, t, model, level, folder, models, when, limit=2048, glb=None, clips=(), files=True):
    """Writes the level of the converted model models/<model>.json. t = the model's entry in dow2.json, when = {"above": X} or {"below": X}.
    glb = also (files=False: only) this GLB with the model's clips, to look at or for its card. -> what was made, in a line"""
    from PIL import Image
    unit = dg2.Unit(game, t["skeleton"], t["meshes"])
    hide = set(t.get("hide", []))
    size = lambda ms: np.ptp(np.concatenate([m.pos[np.unique(f)] for m in ms for n, f in m.parts if n not in hide])[:, 1])
    old = size(unit.meshes)
    bind = {n: (m, i) for x in unit.meshes for n, m, i in x.bones}  # the rest pose the model's own mesh is bound in
    z = np.load(os.path.join(folder, "low.npz"))
    at, uv, f = points(z["uv"], z["f"], z["w"])
    names, w = [str(n) for n in z["names"]], z["w"][at].astype(np.float64)
    full = [n if n in unit.index else "bip01 " + n for n in names]
    lost = [n for n in full if n not in unit.index]
    if lost:
        raise ValueError(f"no such bones in {t['skeleton']}: {lost}")
    order = np.argsort(-w, axis=1)[:, :4]
    m = d2.Mesh()
    turn = lambda v: np.stack([-v[:, 0], v[:, 2], -v[:, 1]], 1)  # Blender's axes -> that game's, which is left-handed
    m.pos, m.normal, m.uv = turn(z["v"][at].astype(np.float64)), turn(z["n"][at].astype(np.float64)), np.stack([uv[:, 0], 1 - uv[:, 1]], 1)
    m.joints, m.weights = order.astype(np.int64), np.take_along_axis(w, order, 1)
    m.weights /= m.weights.sum(1, keepdims=True)
    rest = lambda n: bind.get(n) or (unit.bones[unit.index[n]][2], np.linalg.inv(unit.bones[unit.index[n]][2]))
    m.bones = [(n, *rest(n)) for n in full]
    m.parts, m.material, m.source, m.variables = [("level", f[:, ::-1])], "level", level, {"diffusetex": "level"}
    unit.meshes = [m]
    images = {k: dg2.shrink(Image.open(os.path.join(folder, n + ".png")).convert("RGB"), limit) for k, n in (("color", "color"), ("orm", "orm"), ("normal", "normal"))}
    pictures = dg2.textures(images, "level")
    unit.pictures = lambda *_: pictures
    if glb:
        made = dg2.convert(unit, glb, list(clips))
    if not files:
        return str(made)
    dst = os.path.join(models, f"{model}~{level}.tyrm")
    with tempfile.TemporaryDirectory() as tmp:
        bare = os.path.join(tmp, "level.glb")
        dg2.convert(unit, bare, [])
        # the shade goes in as glTF's occlusion, which the converter reads from the same picture
        r = subprocess.run([sys.executable, os.path.join(HERE, "glb2tyrm.py"), bare, dst, "--no-clips", "--keepall", "--maxtex", str(limit), "--maxmap", str(limit)], capture_output=True, text=True)
        if r.returncode:
            raise ValueError(r.stderr[-2000:])
        info = json.loads(r.stdout.strip().splitlines()[-1])
    share = np.asarray(Image.open(os.path.join(folder, "share.png")).convert("RGB"), np.float32) / 255
    write_paint(dst[:-5] + ".paint", share)
    js = os.path.join(models, model + ".json")
    spec = read(js)
    spec.setdefault("levels", {})[level] = when
    with open(js, "w", encoding="utf-8") as fo:
        json.dump(spec, fo, indent=1)
    return f"{dst}: {info['tris']} triangles, {info['verts']} points, {os.path.getsize(dst) // 1024} KB, height {size([m]):.3f} against {old:.3f}"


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
    repo = os.path.abspath(os.path.expanduser(a.repo))
    t = read(os.path.join(HERE, "dow2.json"))[read(os.path.join(repo, "pack", "pack.json"))["id"]]["models"][a.model]
    models = os.path.join(repo, "out", "override", "models")
    js = read(os.path.join(models, a.model + ".json"))
    print(make(d2.Game(a.game), t, a.model, a.level, a.folder, models, {"above": a.above} if a.above is not None else {"below": a.below}, a.max,
               a.glb, [c for k in ("idle", "move", "fire", "melee", "die") for c in js[k]], files=not a.glb))


if __name__ == "__main__":
    main()
