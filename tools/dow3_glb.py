#!/usr/bin/env python3
"""Turn a unit of your own installed copy of Dawn of War III into a GLB for tools/pack_override.py.

    dow3_glb.py list <game folder> [text]
    dow3_glb.py show <game folder> <skeleton> [mesh ...]
    dow3_glb.py convert <game folder> <out.glb> <skeleton> <mesh> [mesh ...] [--clips a,b] [--hide part,part]
                        [--tint r=cc9966,g=202020,b=aa1010] [--gain X] [--maxtex 2048] [--maxmap 1024]

That game keeps a unit in pieces: a skeleton with the animations (.../archetypes/<name>), the body (.../armour/<name>)
and every weapon (.../weapons_*/<name>). Names are folders below art/armies/ as `list` prints them, such as
eldar/troops/infantry_female/archetypes/banshee_melee_range. Weapons find their place by the name of their bone.

Nothing of that game is part of this repository, and what this writes is for your own machine only: do not pass it on.
Read the game's licence first (https://store.steampowered.com/eula/285190_eula_1): 6(e) does not allow copying,
modifying or derivative works, so whether you run this is your decision.

The GLB holds the full-detail meshes on one skeleton, the clips at 30 fps, and per material a colour, normal,
metallic-roughness and glow picture. The three zones the game paints in the player's colours (r, g, b) take --tint.

Needs: pip install UnityPy numpy Pillow (texture2ddecoder comes with UnityPy)
"""
import argparse
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dow3_files as d3  # noqa: E402
from battlesector2glb import Glb, png, shrink, srgb_to_linear  # noqa: E402

MIRROR = np.diag([-1.0, 1.0, 1.0, 1.0])  # that game is left-handed, glTF right-handed: mirror X
GAIN = 1.3  # that game lights its units brighter than Dawn of War IV does


def path_of(name):
    """eldar/.../banshee_melee_range -> art/armies/eldar/.../banshee_melee_range/banshee_melee_range (no ending)"""
    name = name.strip("/").lower()
    return f"art/armies/{name}/{name.rsplit('/', 1)[-1]}"


# ------------------------------------------------------------------------------------------------ clips
def unpack_rotations(v):
    """[n, 3] of 16 bit: the three smaller parts of a quaternion, which part is missing and its sign -> [n, 4]"""
    v = v.astype(np.int64)
    skip = (v[:, 0] >> 15) + 2 * (v[:, 1] >> 15)
    small = ((v & 0x7FFF) - 0x3FFF) / (0x3FFF * np.sqrt(2))
    big = np.sqrt(np.clip(1 - (small ** 2).sum(1), 0, 1)) * np.where(v[:, 2] >> 15, -1, 1)
    out = np.empty((len(v), 4))
    for k in range(4):
        rest = [i for i in range(4) if i != k]
        at = skip == k
        out[np.ix_(at, rest)] = small[at]
        out[at, k] = big[at]
    return out


class Clips:
    """The animations of one skeleton: name -> (bones, parents, length, values [frames, bones, 12]) when asked for."""

    def __init__(self, b):
        self.h = h = d3.Havok(b)
        base, n = h.array(0x18)
        self.at = {}
        for i in range(n):
            p = base + 24 * i
            self.at[h.text(p).replace("\\", "/").lower()] = (h.link[p + 8], h.link[p + 16])

    def __iter__(self):
        return iter(self.at)

    def __contains__(self, name):
        return name in self.at

    def info(self, name):
        """-> length in seconds, bones, added on top of another clip?, way travelled per second"""
        h, (bind, skel) = self.h, self.at[name]
        anim = h.link[bind + 24]
        length, way = h.u(anim + 20, "f"), 0.0
        frame = h.link.get(anim + 32)
        if frame is not None:
            p, n = h.array(frame + 72)
            if n > 1 and length > 0:
                v = h.numbers(p, 4 * n, "<f4").reshape(n, 4)
                way = float(np.linalg.norm(v[-1, :3] - v[0, :3])) / length
        return length, h.array(skel + 40)[1], h.u(bind + 80, "B") != 0, way

    def decode(self, name):
        """-> [bone names], length, values [frames, bones, 12]: place xyz_, turn xyzw, size xyz_"""
        h, (bind, skel) = self.h, self.at[name]
        anim = h.link[bind + 24]
        if h.kind.get(anim) != "hkaQuantizedAnimation":
            raise ValueError(f"{name}: animation of an unknown kind, {h.kind.get(anim)}")
        p, n = h.array(skel + 40)
        names = [h.text(p + 16 * i).lower() for i in range(n)]
        rest = h.numbers(h.array(skel + 56)[0], n * 12, "<f4").astype(np.float64)
        q = h.link[anim + 56]
        head, bones, _, frames, length = h.u(q, "4Hf")
        (s_pos, s_rot, s_size, s_f, d_pos, d_rot, d_size, d_f, stride,
         s_ids, d_ids, s_val, low, span) = h.u(q + 12, "14H")
        if bones != n or s_f or d_f:
            raise ValueError(f"{name}: not a clip of the whole body")
        values = np.tile(rest, (frames, 1))

        def fill(ids, pos, rot, size, numbers, turns):
            values[:, ids[:pos]] = numbers[..., :pos]
            for k, i in enumerate(ids[pos:pos + rot]):  # counted in fours: bone * 3 + 1
                values[:, 4 * int(i):4 * int(i) + 4] = turns[..., k, :]
            if size:
                values[:, ids[pos + rot:pos + rot + size]] = numbers[..., pos:pos + size]

        if s_pos + s_rot + s_size:
            ids = h.numbers(q + s_ids, s_pos + s_rot + s_size, "<u2")
            numbers = h.numbers(q + s_val, s_pos + s_size, "<f4").astype(np.float64)
            turns = unpack_rotations(h.numbers(q + s_val + 4 * (s_pos + s_size), 3 * s_rot, "<u2").reshape(-1, 3))
            fill(ids, s_pos, s_rot, s_size, numbers, turns)
        if d_pos + d_rot + d_size:
            ids = h.numbers(q + d_ids, d_pos + d_rot + d_size, "<u2")
            k = d_pos + d_size
            lo, st = h.numbers(q + low, k, "<f4"), h.numbers(q + span, k, "<f4")
            raw = np.frombuffer(h.b, "u1", frames * stride, q + head).reshape(frames, stride)
            raw = raw[:, :2 * (k + 3 * d_rot)].copy().view("<u2")
            turns = unpack_rotations(raw[:, k:].reshape(-1, 3)).reshape(frames, d_rot, 4)
            fill(ids, d_pos, d_rot, d_size, lo + st * raw[:, :k].astype(np.float64), turns)
        return names, length, values.reshape(frames, n, 12)


# ------------------------------------------------------------------------------------------------ the unit
def quat(m):
    """3x3 rotation -> xyzw"""
    x, y, z = np.diag(m)
    k = np.array([[1 + x - y - z, m[0, 1] + m[1, 0], m[0, 2] + m[2, 0], m[2, 1] - m[1, 2]],
                  [m[0, 1] + m[1, 0], 1 - x + y - z, m[1, 2] + m[2, 1], m[0, 2] - m[2, 0]],
                  [m[0, 2] + m[2, 0], m[1, 2] + m[2, 1], 1 - x - y + z, m[1, 0] - m[0, 1]],
                  [m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1], 1 + x + y + z]])
    v = k[np.argmax(np.diag(k))]
    return v / np.linalg.norm(v)


def lod(part):
    m = re.search(r"lod_?(\d+)", part, re.I)
    return int(m.group(1)) if m else None


class Unit:
    """A skeleton with its clips and the meshes hung on it, all in that game's space."""

    def __init__(self, game, skeleton, meshes):
        self.game, self.bones, self.index, self.meshes, self.clips = game, [], {}, [], {}
        self.held = set()  # the bones weapons hang on
        at = path_of(skeleton)
        if at + ".rgm" not in game.files:
            sys.exit(f"no {skeleton} in the game's files")
        self._bones(d3.read_skeleton(game.read(at + ".rgm")), skeleton)
        if at + ".rhka" in game.files:
            self.clips = Clips(game.read(at + ".rhka"))
        for name in meshes:
            if path_of(name) + ".rgm" not in game.files:
                sys.exit(f"no {name} in the game's files")
            b = game.read(path_of(name) + ".rgm")
            own = d3.read_skeleton(b)
            self._bones(own, name)
            if "/weapons_" in name:
                self.held |= {n for n, up, _ in own if up < 0}
            found = d3.read_meshes(b)
            for m in found:  # wrk_ is the wreck, dmg_ what shows when damaged
                m.parts = [p for p in m.parts if not p[0].lower().startswith(("wrk_", "dmg_"))]
            # full detail is lod 0 or has no number; what has a higher number is the same thing seen from further away
            best = min((lod(p) or 0 for m in found for p, _ in m.parts), default=0)
            stuff = d3.read_materials(b)
            for m in found:
                m.source, m.parts = name, [p for p in m.parts if (lod(p[0]) or 0) == best]
                m.variables = stuff.get(m.material, {})
                if m.parts:
                    self.meshes.append(m)

    def _bones(self, skeleton, source):
        """Add what is not there yet; a mesh's own bones hang on the bone of their parent's name."""
        first = not self.bones
        for name, parent, m in skeleton:
            if name in self.index:
                continue
            up = self.index[skeleton[parent][0]] if parent >= 0 else -1
            if up < 0 and not first and "/weapons_" not in source:  # bones of pieces that break off
                self.index[name] = len(self.bones)
                self.bones.append((name, 0, m, np.linalg.inv(self.bones[0][2]) @ m))
                continue
            if up < 0 and not first:
                sys.exit(f"{source}: its bone {name} is not in the skeleton {[b[0] for b in self.bones]}")
            self.index[name] = len(self.bones)
            self.bones.append((name, up, m if up < 0 else self.bones[up][2] @ m, m))

    def place(self, m):
        """Vertices and normals of a mesh where the skeleton's rest pose puts them (weapons come at their own zero),
        and the skeleton's bone numbers"""
        move, table = np.tile(np.eye(4), (len(m.bones), 1, 1)), np.zeros(len(m.bones), np.int64)
        used = set(m.joints[m.weights > 0].tolist())
        for k, (name, _, inverse) in enumerate(m.bones):
            if name in self.index:
                table[k] = self.index[name]
                move[k] = self.bones[table[k]][2] @ inverse
            elif k in used and name != "identity":
                sys.exit(f"{m.source}: no bone {name}")
        t = np.einsum("vj,vjab->vab", m.weights, move[m.joints])
        pos = np.einsum("vab,vb->va", t[:, :3, :3], m.pos) + t[:, :3, 3]
        nrm = np.einsum("vab,vb->va", t[:, :3, :3], m.normal)
        return pos, nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9), table[m.joints]


# ------------------------------------------------------------------------------------------------ pictures
def linear_to_srgb(v):
    v = np.clip(v, 0, 1)
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)


def swap_colours(v, swap):
    """swap = [[from hue, to hue, colour]]: paint of these hues (degrees) gets another colour, its light and dark stay"""
    top, low = v.max(-1), v.min(-1)
    span = np.maximum(top - low, 1e-6)
    r, g, b = (v[..., i] for i in range(3))
    hue = 60 * np.where(top == r, ((g - b) / span) % 6, np.where(top == g, (b - r) / span + 2, (r - g) / span + 4))
    for lo, hi, colour in swap:
        t = srgb_to_linear(np.array([int(colour[i:i + 2], 16) for i in (0, 2, 4)]) / 255)
        m = (np.clip((span / np.maximum(top, 1e-6) - 0.2) / 0.2, 0, 1) * ((hue >= lo) & (hue <= hi)))[..., None]
        v = v * (1 - m) + m * top[..., None] * t
    return v


def pictures(game, var, tint, gain, maxtex, maxmap, swap=()):
    """-> {slot: (name, png)}: that game's colour + shine colour + gloss turned into glTF's colour + metal + roughness"""
    from PIL import Image

    def load(slot):
        name = str(var.get(slot, "")).lower() + ".rgt"
        return d3.read_picture(game.read(name)) if name in game.files else None

    colour, shine, normal, zones = (load(k) for k in ("diffusetex", "speculartex", "normalmap", "patterntex"))
    if colour is None:
        return {}
    name = os.path.basename(var["diffusetex"])
    size = colour.size

    def table(im, n):
        return np.asarray(im.resize(size), np.float64)[..., :n] / 255
    d = srgb_to_linear(table(colour, 3))
    s = srgb_to_linear(table(shine, 3)) if shine else np.full(d.shape, 0.04)
    gloss = table(shine, 4)[..., 3] if shine else np.full(size[::-1], 0.35)
    d, s = swap_colours(d, swap), swap_colours(s, swap)
    if zones and tint:
        z = table(zones, 3)
        for k, c in enumerate("rgb"):
            if c in tint:
                t = srgb_to_linear(np.array([int(tint[c][i:i + 2], 16) for i in (0, 2, 4)]) / 255)
                m = z[..., k:k + 1]
                # the picture is grey there: keep its light and dark, put the colour in
                d = d * (1 - m) + m * d.mean(-1, keepdims=True) * t * 1.6
                s = s * (1 - m) + m * s.mean(-1, keepdims=True) * (0.15 + 1.2 * t)
    # that game gives paint, cloth and bone about 10 % of shine and metal far more, over a dark colour
    bright, strong = (np.sqrt((v ** 2 @ np.array([0.299, 0.587, 0.114]))) for v in (d, s))
    metal = np.clip((strong - 0.15) / 0.25, 0, 1) * np.clip(1.5 - bright / np.maximum(strong, 1e-3), 0, 1)
    base = d + s * (1 - 0.3 * metal[..., None])
    out = {"color": (name, png(shrink(Image.fromarray(np.round(255 * linear_to_srgb(base * gain)).astype(np.uint8), "RGB"),
                                      maxtex)))}
    orm = np.full((size[1], size[0], 3), 255, np.uint8)
    orm[..., 1] = np.round(255 * np.clip(1 - gloss, 0, 1))
    orm[..., 2] = np.round(255 * metal)
    out["orm"] = (name + "_orm", png(shrink(Image.fromarray(orm, "RGB"), maxmap)))
    if normal is not None:
        # x in alpha, y in green, glow in red
        a = np.asarray(shrink(normal, maxmap), np.float64) / 255
        x, y = a[..., 3] * 2 - 1, a[..., 1] * 2 - 1
        n = np.stack([x, y, np.sqrt(np.clip(1 - x * x - y * y, 0, 1))], -1)
        out["normal"] = (name + "_normal", png(Image.fromarray(np.round((n * 0.5 + 0.5) * 255).astype(np.uint8), "RGB")))
        glow = np.clip((table(normal, 1) - 0.55) / 0.45, 0, 1)
        if glow.max() > 0.2:
            lit = np.round(255 * linear_to_srgb(glow * base / np.maximum(base.max(-1, keepdims=True), 1e-3))).astype(np.uint8)
            out["glow"] = (name + "_glow", png(shrink(Image.fromarray(lit, "RGB"), maxmap)))
    return out


# ------------------------------------------------------------------------------------------------ GLB
def settle(unit, bones, values, far=2.0):
    """A death clip, in place: that game throws bodies up to 7 m and lets the weapon go (it falls by physics there, here
    it would hang in the air). The body lands within `far` metres, the weapon stays in the hand."""
    values = values.copy()
    for k, bone in enumerate(bones):
        if bone not in unit.index:
            continue
        _, up, _, rest = unit.bones[unit.index[bone]]
        if up < 0:
            way = values[:, k, [0, 2]] - values[0, k, [0, 2]]
            values[:, k, [0, 2]] = values[0, k, [0, 2]] + way * min(1, far / max(np.linalg.norm(way, axis=1).max(), 1e-6))
        elif bone in unit.held:
            loose = np.linalg.norm(values[:, k, :3] - rest[:3, 3], axis=1) > 0.15
            if loose.any():
                values[:, k, :3] = rest[:3, 3]
                values[loose, k, 4:8] = values[0, k, 4:8]
    return values


def convert(unit, out, clips=None, hide=(), tint=None, gain=GAIN, maxtex=2048, maxmap=1024, swap=()):
    g = Glb()
    d = g.d
    d["asset"]["generator"] = "dow3_glb"
    d["scenes"][0]["nodes"] = [i for i, b in enumerate(unit.bones) if b[1] < 0]
    for name, _, _, m in unit.bones:
        m = MIRROR @ m @ MIRROR
        d["nodes"].append({"name": name, "translation": m[:3, 3].tolist(), "rotation": quat(m[:3, :3]).tolist(),
                           "scale": [1, 1, 1]})
    for i, (_, up, _, _) in enumerate(unit.bones):
        if up >= 0:
            d["nodes"][up].setdefault("children", []).append(i)
    d["skins"].append({"joints": list(range(len(unit.bones))), "skeleton": 0, "inverseBindMatrices": g.acc(np.array(
        [np.linalg.inv(MIRROR @ b[2] @ MIRROR).T.reshape(16) for b in unit.bones], np.float32))})
    materials, tris, parts, box = {}, 0, [], []
    for m in unit.meshes:
        show = [(n, t) for n, t in m.parts if n not in hide]
        if not show:
            continue
        key = m.variables.get("diffusetex", m.material)
        if key not in materials:
            pic = getattr(unit, "pictures", pictures)(unit.game, m.variables, tint, gain, maxtex, maxmap, swap)
            pbr = {"metallicFactor": 0.0, "roughnessFactor": 0.65}
            mat = {"name": m.material, "pbrMetallicRoughness": pbr}
            if "color" in pic:
                pbr["baseColorTexture"] = g.texture(*pic["color"])
            else:
                print(f"warn: {m.source}: no colour picture", file=sys.stderr)
            if "orm" in pic:
                pbr.update(metallicRoughnessTexture=g.texture(*pic["orm"]), metallicFactor=1.0, roughnessFactor=1.0)
            if "normal" in pic:
                mat["normalTexture"] = g.texture(*pic["normal"])
            if "glow" in pic:
                mat["emissiveTexture"], mat["emissiveFactor"] = g.texture(*pic["glow"]), [1.0, 1.0, 1.0]
            d["materials"].append(mat)
            materials[key] = len(d["materials"]) - 1
        pos, nrm, joints = unit.place(m)
        pos, nrm = pos * [-1, 1, 1], nrm * [-1, 1, 1]
        used = np.unique(np.concatenate([t.reshape(-1) for _, t in show]))
        renumber = np.zeros(len(pos), np.int64)
        renumber[used] = np.arange(len(used))
        box += [pos[used, 1].min(), pos[used, 1].max()]
        weights = m.weights[used] / np.maximum(m.weights[used].sum(1, keepdims=True), 1e-9)
        at = {"POSITION": g.acc(pos[used].astype(np.float32), True), "NORMAL": g.acc(nrm[used].astype(np.float32)),
              "TEXCOORD_0": g.acc(m.uv[used].astype(np.float32)),
              "JOINTS_0": g.acc(np.where(m.weights[used] > 0, joints[used], 0).astype(np.uint16)),
              "WEIGHTS_0": g.acc(weights.astype(np.float32))}
        prims = [{"attributes": at, "indices": g.acc(renumber[t][:, ::-1].reshape(-1).astype(np.uint32)),
                  "material": materials[key]} for _, t in show]
        name = "+".join(n for n, _ in show)
        tris += sum(len(t) for _, t in show)
        parts += [n for n, _ in show]
        d["meshes"].append({"name": name, "primitives": prims})
        d["nodes"].append({"name": name + "_mesh", "mesh": len(d["meshes"]) - 1, "skin": 0})
        d["scenes"][0]["nodes"].append(len(d["nodes"]) - 1)

    for name in (list(unit.clips) if clips is None else clips):
        if unit.clips.info(name)[2]:
            if clips is not None:
                sys.exit(f"{name} only adds to another clip")
            continue
        bones, length, values = unit.clips.decode(name)
        if re.search(r"/(fb_)?(death|die)", name):
            values = settle(unit, bones, values)
        an = {"name": name, "channels": [], "samplers": []}
        time = g.acc(np.linspace(0, length, len(values)).astype(np.float32), True)
        for k, bone in enumerate(bones):
            if bone not in unit.index:
                continue
            q = values[:, k, 4:8] * [1, -1, -1, 1]
            q = q / np.linalg.norm(q, axis=1, keepdims=True)
            q[1:] *= np.cumprod(np.where(np.sum(q[1:] * q[:-1], 1) < 0, -1, 1))[:, None]
            size = values[:, k, 8:11]
            tracks = [("translation", values[:, k, :3] * [-1, 1, 1]), ("rotation", q)]
            if np.abs(size - 1).max() > 1e-3:
                tracks.append(("scale", size))
            for what, v in tracks:
                an["samplers"].append({"input": time, "output": g.acc(v.astype(np.float32))})
                an["channels"].append({"sampler": len(an["samplers"]) - 1,
                                       "target": {"node": unit.index[bone], "path": what}})
        d["animations"].append(an)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    g.save(out)
    return {"tris": tris, "joints": len(unit.bones), "parts": parts, "clips": len(d["animations"]),
            "height": round(float(max(box) - min(box)), 3)}


def tints(text):
    return dict(t.split("=") for t in text.split(",")) if text else {}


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
    p.add_argument("--hide", default="")
    p.add_argument("--tint", default="")
    p.add_argument("--gain", type=float, default=GAIN, help="brightness")
    p.add_argument("--maxtex", type=int, default=2048)
    p.add_argument("--maxmap", type=int, default=1024)
    a = ap.parse_args()
    game = d3.Game(a.game)
    if a.what == "list":
        for f in sorted(game.files):
            if f.startswith("art/armies/") and f.endswith(".rgm") and a.text.lower() in f:
                print(os.path.dirname(f)[len("art/armies/"):])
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
    print(json.dumps(convert(unit, a.out, a.clips.split(",") if a.clips else None, set(a.hide.split(",")),
                             tints(a.tint), a.gain, a.maxtex, a.maxmap)))


if __name__ == "__main__":
    main()
