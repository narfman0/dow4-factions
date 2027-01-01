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
PLANETPORT = ("cap_tower_roots_01_dif1a",)


def painted_in(tint):
    """Paint.cs counts from the actual bake, including per-model tint overrides."""
    for c in "rgba":
        if len(tint.get(c, "")) != 6 or len(bytes.fromhex(tint[c])) != 3:
            raise ValueError(f"tint {c}: expected six hex digits")
    return [x for c in "bga" for x in bytes.fromhex(tint[c])]


def paint_shares(zones, colour, own):
    """DoW2 teamtex -> Paint.cs primary (flesh), secondary (both shell shades), trim (edges).

    The tint pass below paints r, g, b, a in order, each covering earlier layers.
    The plugin adds differences in sRGB, not linear light. Limit the shares to
    the colour actually present so dark markings stay dark in a pale scheme.
    """
    r, g, b, a = np.moveaxis(zones, -1, 0)
    shell = (g + r * (1 - g)) * (1 - b)
    share = np.stack((b * (1 - a), shell * (1 - a), a), -1)
    baked = share @ (np.asarray(own, np.float32).reshape(3, 3) / 255)
    return share * np.minimum(1, (colour / np.maximum(baked, 1e-6)).min(-1, keepdims=True))


def path_of(game, name, ending=".model"):
    """race_tyranid/troops/hormagaunt -> art/race_tyranid/troops/hormagaunt/hormagaunt.model, or None. Some files are not
    called like their folder: then `folder/file`."""
    name = name.strip("/").lower()
    for at in (f"art/{name}/{name.rsplit('/', 1)[-1]}{ending}", f"art/{name}{ending}"):
        if at in game.files:
            return at
    return None


def expand_parents(names, parents, values, bones):
    """Put Havok tracks relative to the actual .model parents. In talons_crushing
    the head and upper arms are relative to Spine3; the mesh retains a neck
    and clavicles. Invert those static links before playing the clip."""
    index = {b[0]: i for i, b in enumerate(bones)}
    tracks = set(names)
    out = values
    for i, name in enumerate(names):
        if name not in index or parents[i] < 0:
            continue
        parent = bones[index[name]][1]
        target = index.get(names[parents[i]])
        if parent == target or target is None:
            continue
        chain = np.eye(4)
        while parent >= 0 and parent != target and bones[parent][0] not in tracks:
            chain = bones[parent][3] @ chain
            parent = bones[parent][1]
        if parent != target:
            continue  # not a collapsed chain
        if out is values:
            out = values.copy()
        inv = np.linalg.inv(chain)
        out[:, i, :3] = values[:, i, :3] @ inv[:3,:3].T + inv[:3,3]
        q = dg.quat(inv[:3,:3])
        v, w = values[:,i,4:7], values[:,i,7]
        out[:,i,4:7] = q[3]*v + w[:,None]*q[:3] + np.cross(q[:3], v)
        out[:,i,7] = q[3]*w - v @ q[:3]
    return out


class Clips:
    """The animations of one skeleton by name (set/clip)."""

    def __init__(self, b, bones):
        self.bones = bones
        self.at = {k: v for k, v in d2.read_pack(b).items() if not k.endswith("/ragdoll")}
        self.done = {}

    def __iter__(self):
        return iter(self.at)

    def __contains__(self, name):
        return name in self.at

    def clip(self, name):
        if name not in self.done:
            names, parents, rest, length, values, adds = d2.Havok(self.at[name]).clip()
            if not adds:
                values = expand_parents([n.lower() for n in names], parents, values, self.bones)
            self.done[name] = names, parents, rest, length, values, adds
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

    def __init__(self, game, skeleton, meshes, least=False):
        self.game, self.bones, self.index, self.meshes, self.clips = game, [], {}, [], {}
        self.held = set()
        at = path_of(game, skeleton)
        if at is None:
            sys.exit(f"no {skeleton} in the game's files")
        self._bones(d2.read_skeleton(game.read(at)) or [("skeleton_root", -1, np.eye(4))], skeleton)  # props have none
        clips = path_of(game, skeleton, ".hkanim")
        if clips:
            self.clips = Clips(game.read(clips), self.bones)
        for name in meshes:
            at = path_of(game, name)
            if at is None:
                sys.exit(f"no {name} in the game's files")
            b = game.read(at)
            self._bones(d2.read_skeleton(b), name)
            stuff = d2.read_materials(b)
            for m in d2.read_meshes(b, least=least):
                m.source, m.variables = name, stuff.get(m.material, {})
                m.variables["diffusetex"] = m.variables.get("diffusetex", "")
                self.meshes.append(m)

    @staticmethod
    def pictures(game, var, tint, gain, maxtex, maxmap, swap=(), paint=False):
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
        if paint and zones is None:
            # Only these scenery textures have no teamtex in Retribution. Use
            # their own diffuse: red membranes vs olive plates; the burrow is
            # a dirt splat, so restrict it to its visible, alpha-masked rim.
            # The planetport's roots name one that the game does not have.
            if name not in ("capillary_tower_medium_dif", "capillary_tower_epic_dif", "capillary_vein_cap_dif", "capillary_vein_01_dif",
                            "capillary_vein_02_dif", "tyranid_burrow_02_dif") + PLANETPORT or var.get("teamtex") and name not in PLANETPORT:
                raise ValueError(f"{name}: missing teamtex {var.get('teamtex')}")
            print(f"paint: {name}: no teamtex in Retribution; deriving zones from diffuse")
            red, green, _, alpha = np.moveaxis(table(colour), -1, 0)
            flesh = np.clip((red - green) * 6, 0, 1)
            amount = alpha * gain
            if name == "tyranid_burrow_02_dif":
                amount *= 0.5
            z = np.stack((amount * (1 - flesh), np.zeros_like(red), amount * flesh, np.zeros_like(red)), -1)
        elif zones and tint:
            z = table(zones)
        else:
            z = None
        if z is not None:
            for k, c in enumerate("rgba"):
                if c in tint:
                    t = srgb_to_linear(np.array([int(tint[c][i:i + 2], 16) for i in (0, 2, 4)]) / 255)
                    m = z[..., k:k + 1]
                    grey = d.mean(-1, keepdims=True)
                    # the picture is grey there: keep its light and dark against the zone's middle, put the colour in
                    middle = max(float((grey * m).sum() / max(m.sum(), 1e-6)), 1e-3)
                    d = d * (1 - m) + m * t * np.clip(grey / middle, 0, 3.0) / gain ** 2.2
        rgb = np.clip(dg.linear_to_srgb(d + 0.5 * s) * gain, 0, 1)
        out = {"color": shrink(Image.fromarray(np.round(255 * rgb).astype(np.uint8)), maxtex)}
        if paint:
            share = paint_shares(z, rgb, painted_in(tint))
            if not np.any(share > .01):
                raise ValueError(f"{name}: no paintable pixels")
            out["paint"] = shrink(Image.fromarray(np.round(255 * share).astype(np.uint8)), maxtex)
        if not maxmap:
            return out if paint else {"color": (name, png(out["color"]))}
        orm = np.full((size[1], size[0], 3), 255, np.uint8)
        orm[..., 1] = np.round(255 * np.clip(0.85 - 0.6 * gloss, 0.25, 1))
        orm[..., 2] = 0  # flesh and shell: nothing of it is metal
        out["orm"] = shrink(Image.fromarray(orm), maxmap)
        if normal is not None:
            out["normal"] = shrink(normal.convert("RGB"), maxmap)
        power = var.get("emissivemultiplier")
        power = float(np.frombuffer(power, "<f4")[0]) if isinstance(power, bytes) and len(power) == 4 else 1.0
        if light is not None:
            glow = np.clip(table(light)[..., :3] * power, 0, 1)
            if glow.max() > 0.2 and glow.mean() < 0.3:  # a picture that is bright all over is no glow, it is a mask
                out["glow"] = shrink(Image.fromarray(np.round(255 * glow).astype(np.uint8)), maxmap)
        return out if paint else textures(out, name)


def textures(images, name):
    return {k: (name if k == 'color' else name + '_' + k, png(im)) for k, im in images.items()}


def lay_out(sizes, limit):
    """{key: (width, height)} -> {key: (origin, size)}, side of the square. Halves the square until every picture has a place of its own, the
    larger pictures with more room. The first choice is the longer axis and an even split; where a picture would get less than it has in
    either direction, the next cut is tried, then a larger square up to the limit. Only what does not fit into that is made smaller."""
    area = {k: w * h for k, (w, h) in sizes.items()}

    def split(keys, origin, size, whole):
        if whole and any((size < sizes[k]).any() for k in keys):
            return None
        if len(keys) == 1:
            return {keys[0]: (origin, size)}
        mid = np.cumsum([area[k] for k in keys])
        for axis in sorted((0, 1), key=lambda x: -size[x]):
            half = size.copy()
            half[axis] //= 2
            for i in np.argsort(np.abs(mid[:-1] - mid[-1] / 2), kind="stable") + 1:
                one = split(keys[:i], origin, half, whole)
                two = one and split(keys[i:], origin + size - half, half, whole)
                if two:
                    return {**one, **two}
        return None

    keys = sorted(sizes, key=area.get, reverse=True)
    first = side = min(limit, 1 << (int(np.sqrt(sum(area.values()))) - 1).bit_length())
    while side <= limit:
        rects = split(keys, np.zeros(2, int), np.array([side, side]), True)
        if rects:
            return rects, side
        side *= 2
    side = max(first, side // 2)
    return split(keys, np.zeros(2, int), np.array([side, side]), False), side


def painted_unit(unit, hide, tint, gain, maxtex, maxmap, swap):
    """Paint.With replaces only the first colour texture. Give *all* parts the
    same atlas, moving colour, shares and surface maps together. Work on copies
    so a second conversion of the same unit still sees its original UVs."""
    from copy import copy
    from PIL import Image

    result = copy(unit)
    result.meshes = []
    tiles = {}
    for m in unit.meshes:
        if not any(n not in hide for n, _ in m.parts):
            continue
        v = m.variables.copy()
        # The forward base binds a blank placeholder even though the matching
        # hive node mask is in the archive and used on the standalone node.
        if v.get('teamtex') == 'art/defaults/defaulttexture_tem':
            v['teamtex'] = v['diffusetex'].removesuffix('_dif') + '_tem'
            print(f"paint: default teamtex; using {v['teamtex']}")
        key = (v['diffusetex'], v.get('teamtex'))
        if key not in tiles:
            tiles[key] = unit.pictures(unit.game, v, tint, gain, maxtex, maxmap, swap, paint=True)
            if not tiles[key]:
                raise ValueError(f"{m.source}: missing diffuse {key[0]}")
        part = copy(m)
        part.variables = {'diffusetex': 'atlas', 'tile': key}
        result.meshes.append(part)
    if len(tiles) == 1:
        images = next(iter(tiles.values()))
    else:
        # Boundaries stay aligned to DXT blocks, with a wrapped border.
        rects, side = lay_out({k: im['color'].size for k, im in tiles.items()}, maxtex)
        gutter = min(2, min(min(size) for _, size in rects.values()) // 4)
        images = {}
        defaults = {'normal': (128, 128, 255), 'orm': (255, 180, 0)}
        for slot in sorted(set().union(*tiles.values())):
            length = side if slot in ('color', 'paint') else min(side, maxmap)
            atlas = Image.new('RGB', (length, length), defaults.get(slot, 0))
            for key, (origin, size) in rects.items():
                if slot not in tiles[key]:
                    continue
                start = origin * length // side
                end = (origin + size) * length // side
                pad = round(gutter * length / side)
                extent = end - start - 2 * pad
                if min(extent) <= 0:
                    raise ValueError(f"{slot}: texture limit too small for {len(tiles)} parts")
                tile = tiles[key][slot].resize(tuple(extent))
                border = np.pad(np.asarray(tile), ((pad, pad), (pad, pad), (0, 0)), mode='wrap')
                atlas.paste(Image.fromarray(border), tuple(start))
            images[slot] = atlas
        for part in result.meshes:
            origin, size = rects[part.variables['tile']]
            uv = part.uv - np.floor(np.median(part.uv, axis=0))
            if uv.min() < -.01 or uv.max() > 1.01:
                raise ValueError(f"{part.source}: repeating UVs do not fit in the paint atlas")
            part.uv = (origin + gutter + uv * (size - 2 * gutter)) / side
    share = images.pop('paint')
    pictures = textures(images, 'dow2_atlas')
    result.pictures = lambda *args: pictures
    return result, share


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