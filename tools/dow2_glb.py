#!/usr/bin/env python3
"""Turn a unit of your own installed copy of Dawn of War II: Retribution into a GLB for tools/pack_override.py.

    dow2_glb.py list <game folder> [text]
    dow2_glb.py show <game folder> <skeleton> [mesh ...]
    dow2_glb.py convert <game folder> <out.glb> <skeleton> <mesh> [mesh ...] [--clips a,b] [--tint r=cc9966,g=202020]
                        [--gain X] [--maxtex 1024] [--maxmap 1024]

That game keeps a unit in pieces: a skeleton with the animations (race_tyranid/troops/<name>), the body
(race_tyranid/troops_wargear/armour/<name>) and every weapon (.../weapons_melee/<name>, .../weapons_ranged/<name>). Names
are folders below art/ as `list` prints them; a building is all in one and stands for its own skeleton.

Nothing of that game is part of this repository, and what this writes is for your own machine only: do not pass it on.
Read the game's licence first (https://store.steampowered.com/eula/15620_eula_0): it allows mods for that
game only, so whether you run this is your decision.

Needs: pip install UnityPy numpy Pillow
"""
import argparse
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dow2_files as d2  # noqa: E402
import dow3_glb as dg  # noqa: E402
from battlesector2glb import png, shrink, srgb_to_linear  # noqa: E402

GAIN = 0.9  # judged on photos from the game: 1.5 burns bone colours out to white there


def path_of(game, name, ending=".model"):
    """race_tyranid/troops/hormagaunt -> art/race_tyranid/troops/hormagaunt/hormagaunt.model, or None. Some files are not
    called like their folder: then `folder/file`."""
    name = name.strip("/").lower()
    for at in (f"art/{name}/{name.rsplit('/', 1)[-1]}{ending}", f"art/{name}{ending}"):
        if at in game.files:
            return at
    return None


class Clips:
    """The animations of one skeleton by name (set/clip)."""

    def __init__(self, b):
        self.at = {k: v for k, v in d2.read_pack(b).items() if not k.endswith("/ragdoll")}
        self.done = {}

    def __iter__(self):
        return iter(self.at)

    def __contains__(self, name):
        return name in self.at

    def clip(self, name):
        if name not in self.done:
            self.done[name] = d2.Havok(self.at[name]).clip()
        return self.done[name]

    def info(self, name):
        """-> length in seconds, bones, added on top of another clip?, way travelled per second"""
        names, parents, _, length, values, adds = self.clip(name)
        root = parents.index(-1)
        way = np.linalg.norm(values[-1, root, [0, 2]] - values[0, root, [0, 2]])
        return length, len(names), adds, float(way / length) if length > 0 else 0.0

    def decode(self, name):
        names, _, _, length, values, _ = self.clip(name)
        return [n.lower() for n in names], length, values


class Unit(dg.Unit):
    """A skeleton with its clips and the meshes hung on it, all in that game's space."""

    def __init__(self, game, skeleton, meshes):
        self.game, self.bones, self.index, self.meshes, self.clips = game, [], {}, [], {}
        self.held = set()
        at = path_of(game, skeleton)
        if at is None:
            sys.exit(f"no {skeleton} in the game's files")
        self._bones(d2.read_skeleton(game.read(at)) or [("skeleton_root", -1, np.eye(4))], skeleton)  # props have none
        clips = path_of(game, skeleton, ".hkanim")
        if clips:
            self.clips = Clips(game.read(clips))
        for name in meshes:
            at = path_of(game, name)
            if at is None:
                sys.exit(f"no {name} in the game's files")
            b = game.read(at)
            self._bones(d2.read_skeleton(b), name)
            stuff = d2.read_materials(b)
            for m in d2.read_meshes(b):
                m.source, m.variables = name, stuff.get(m.material, {})
                m.variables["diffusetex"] = m.variables.get("diffusetex", "")
                self.meshes.append(m)

    @staticmethod
    def pictures(game, var, tint, gain, maxtex, maxmap, swap=()):
        """-> {slot: (name, png)}: colour + shine + gloss turned into glTF's colour + metal + roughness"""
        from PIL import Image

        def load(slot):
            name = str(var.get(slot, "")).lower() + ".dds"
            return Image.open(io.BytesIO(game.read(name))).convert("RGBA") if name in game.files else None
        colour, shine, normal, zones, light = (load(k) for k in ("diffusetex", "speculartex", "normalmap", "teamtex",
                                                                 "emissivetex"))
        if colour is None:
            return {}
        name, size = os.path.basename(var["diffusetex"]), colour.size

        def table(im):  # channel by channel: resizing RGBA as one would mix the alpha into the colours
            return np.stack([np.asarray(c.resize(size), np.float64) for c in im.split()], -1) / 255
        d = srgb_to_linear(table(colour)[..., :3])
        s = srgb_to_linear(table(shine)[..., :3]) if shine else np.full(d.shape, 0.02)
        gloss = table(shine)[..., 3] if shine else np.full(size[::-1], 0.3)
        if swap:
            d = dg.swap_colours(d, swap)
        if zones and tint:
            z = table(zones)
            for k, c in enumerate("rgba"):
                if c in tint:
                    t = srgb_to_linear(np.array([int(tint[c][i:i + 2], 16) for i in (0, 2, 4)]) / 255)
                    m = z[..., k:k + 1]
                    grey = d.mean(-1, keepdims=True)
                    # the picture is grey there: keep its light and dark against the zone's middle, put the colour in
                    middle = max(float((grey * m).sum() / max(m.sum(), 1e-6)), 1e-3)
                    d = d * (1 - m) + m * t * np.clip(grey / middle, 0, 3.0) / gain ** 2.2
        out = {"color": (name, png(shrink(Image.fromarray(np.round(255 * np.clip(
            dg.linear_to_srgb(d + 0.5 * s) * gain, 0, 1)).astype(np.uint8), "RGB"), maxtex)))}
        orm = np.full((size[1], size[0], 3), 255, np.uint8)
        orm[..., 1] = np.round(255 * np.clip(0.85 - 0.6 * gloss, 0.25, 1))
        orm[..., 2] = 0  # flesh and shell: nothing of it is metal
        out["orm"] = (name + "_orm", png(shrink(Image.fromarray(orm, "RGB"), maxmap)))
        if normal is not None:
            out["normal"] = (name + "_normal", png(shrink(normal.convert("RGB"), maxmap)))
        power = var.get("emissivemultiplier")
        power = float(np.frombuffer(power, "<f4")[0]) if isinstance(power, bytes) and len(power) == 4 else 1.0
        if light is not None:
            glow = np.clip(table(light)[..., :3] * power, 0, 1)
            if glow.max() > 0.2 and glow.mean() < 0.3:  # a picture that is bright all over is no glow, it is a mask
                out["glow"] = (name + "_glow", png(shrink(Image.fromarray(np.round(255 * glow).astype(np.uint8), "RGB"),
                                                          maxmap)))
        return out


def convert(unit, out, clips=None, hide=(), tint=None, gain=GAIN, maxtex=1024, maxmap=1024, swap=()):
    return dg.convert(unit, out, clips, hide, tint, gain, maxtex, maxmap, swap)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="what", required=True)
    p = sub.add_parser("list")
    p.add_argument("game")
    p.add_argument("text", nargs="?", default="")
    p = sub.add_parser("show")
    p.add_argument("game")
    p.add_argument("skeleton")
    p.add_argument("mesh", nargs="*")
    p = sub.add_parser("convert")
    p.add_argument("game")
    p.add_argument("out")
    p.add_argument("skeleton")
    p.add_argument("mesh", nargs="+")
    p.add_argument("--clips", help="comma-separated; default: all")
    p.add_argument("--tint", default="")
    p.add_argument("--gain", type=float, default=GAIN, help="brightness")
    p.add_argument("--maxtex", type=int, default=1024)
    p.add_argument("--maxmap", type=int, default=1024)
    a = ap.parse_args()
    game = d2.Game(a.game)
    if a.what == "list":
        for f in sorted(game.files):
            if f.startswith("art/") and f.endswith(".model") and a.text.lower() in f:
                at, file = f[4:-6].rsplit("/", 1)
                print(at if at.rsplit("/", 1)[-1] == file else f"{at}/{file}")
        return
    unit = Unit(game, a.skeleton, a.mesh)
    if a.what == "show":
        for m in unit.meshes:
            print("mesh", m.source.rsplit("/", 1)[-1], ", ".join(f"{n} ({len(t)} triangles)" for n, t in m.parts))
        print("bones", ", ".join(b[0] for b in unit.bones))
        for c in unit.clips:
            length, n, adds, way = unit.clips.info(c)
            print("clip", c, f"{length:.2f} s", f"{n} bones", *(["adds to another clip"] if adds else []),
                  *([f"travels {way:.2f} m/s"] if way > 0.05 else []))
        return
    print(json.dumps(convert(unit, a.out, a.clips.split(",") if a.clips else None, (), dg.tints(a.tint), a.gain,
                             a.maxtex, a.maxmap)))


if __name__ == "__main__":
    main()
