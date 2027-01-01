#!/usr/bin/env python3
"""A sculpt of somebody else's on a Dawn of War II: Retribution skeleton, for tools/pack_dow2.py.

A model of tools/dow2.json with a "sculpt" block takes shape and pictures from a finished GLB, and nothing else from it: the file's
own skeleton, weights and clips are never read. The skeleton, its clips and their timing are Retribution's. The weights are worked out
here from the shape: the sculpt falls into closed pieces (a leg, an arm, the head), each piece names the bones along it, and every point
belongs to the bone whose stretch of the piece it lies on, measured over the surface from the end that grows out of the body.

    "sculpt": {"file": "norn.glb",             looked for in $DOW4_SCULPTS, else ~/.local/share/dow4-nids
               "painted": ["...", ...],        the colours of its picture: flesh, shell, claws; the model's tint b, g, a takes their place
               "sha256": "...",                of positions, UVs and triangles: another shape is refused
               "pieces": [{"at": [x, y, z],    a point near the piece's middle, glTF space
                           "bones": [...],     from the body outwards; one bone = the whole piece moves with it
                           "from": [x, y, z],  optional: where the piece grows out of the body (else the end nearest the first bone)
                           "joints": "rig"     the joints stay where the skeleton has them (legs: feet are planted by the clips);
                                               left out, they go to the piece's own bends
                          }]}

The file is not in this repository and must not be: the maker's terms decide what may be done with it (the pack's CREDITS.md).
"""
import hashlib
import heapq
import io
import os

import numpy as np

import dow2_files as d2
import dow2_glb as dg2
from glb2tyrm import Glb

FLIP = np.array([-1.0, 1.0, 1.0])  # glTF is right-handed, that game left-handed


def path_of(sculpt):
    folder = os.environ.get("DOW4_SCULPTS") or os.path.expanduser("~/.local/share/dow4-nids")
    path = os.path.join(folder, sculpt["file"])
    return path if os.path.isfile(path) else None


class Shape:
    """Positions, normals, UVs, triangles and pictures of the GLB. The skin and the animations in it are left alone."""

    def __init__(self, path):
        self.glb = g = Glb(path)
        prims = [p for m in g.j["meshes"] for p in m["primitives"]]
        if len(prims) != 1:
            raise ValueError(f"{path}: {len(prims)} meshes, expected one")
        at = prims[0]["attributes"]
        self.pos, self.normal, self.uv = (g.acc(at[k]).astype(np.float64) for k in ("POSITION", "NORMAL", "TEXCOORD_0"))
        self.faces = g.acc(prims[0]["indices"]).reshape(-1, 3).astype(np.int64)
        self.material = g.j["materials"][prims[0]["material"]]
        h = hashlib.sha256()
        for v in (self.pos.astype("<f4"), self.uv.astype("<f4"), self.faces.astype("<u4")):
            h.update(v.tobytes())
        self.sha256 = h.hexdigest()

    def picture(self, slot):
        from PIL import Image
        m = self.material
        ref = {"color": m["pbrMetallicRoughness"].get("baseColorTexture"), "orm": m["pbrMetallicRoughness"].get("metallicRoughnessTexture"),
               "normal": m.get("normalTexture")}[slot]
        return Image.open(io.BytesIO(self.glb.image_bytes(self.glb.j["textures"][ref["index"]]["source"])[0])).convert("RGB")


def weld(pos, faces):
    """UV seams double the points: -> number of the real point for each, triangles of those, a place for each"""
    _, real = np.unique(np.round(pos * 20000).astype(np.int64), axis=0, return_inverse=True)
    real = real.ravel()
    place = np.zeros((real.max() + 1, 3))
    place[real] = pos
    return real, real[faces], place


def pieces_of(n, faces):
    """-> for each point the lowest number in its closed piece"""
    lab = np.arange(n)
    while True:
        low = lab.copy()
        m = lab[faces].min(1)
        for k in range(3):
            np.minimum.at(low, faces[:, k], m)
        low = low[low]
        if (low == lab).all():
            return lab
        lab = low


def along(place, edges, root):
    """Way over the surface from the points nearest `root`, 0 to 1"""
    n = len(place)
    near = [[] for _ in range(n)]
    way = np.linalg.norm(place[edges[:, 0]] - place[edges[:, 1]], axis=1)
    for (a, b), d in zip(edges.tolist(), way.tolist()):
        near[a].append((b, d))
        near[b].append((a, d))
    dist = np.full(n, np.inf)
    start = np.linalg.norm(place - root, axis=1)
    heap = []
    for i in np.argsort(start)[:12].tolist():
        dist[i] = 0
        heap.append((0.0, i))
    while heap:
        d, i = heapq.heappop(heap)
        if d > dist[i]:
            continue
        for j, w in near[i]:
            if d + w < dist[j] - 1e-9:
                dist[j] = d + w
                heapq.heappush(heap, (d + w, j))
    top = np.percentile(dist[np.isfinite(dist)], 99.5)
    return np.clip(np.where(np.isfinite(dist), dist, 0) / top, 0, 1)


def middle_line(place, f, bins=32):
    """The middle of the piece at each stretch of the way -> (way, places)"""
    edge = np.linspace(0, 1, bins + 1)
    t, line = [], []
    for a, b in zip(edge[:-1], edge[1:]):
        s = (f >= a) & (f <= b)
        if s.sum() > 2:
            t.append((a + b) / 2)
            line.append(place[s].mean(0))
    return np.array(t), np.array(line)


def bends(line, k):
    """k straight stretches through points of the line with the least squared distance to it -> the points between them"""
    n, best = len(line), {(0, 0): (0.0, [0])}

    def cost(a, b):
        d = line[b] - line[a]
        q = line[a:b + 1] - line[a]
        t = np.clip(q @ d / max(d @ d, 1e-12), 0, 1)
        return float(((q - np.outer(t, d)) ** 2).sum())
    for s in range(1, k + 1):
        for b in range(2, n):
            o = [(best[s - 1, a][0] + cost(a, b), best[s - 1, a][1] + [b]) for a in range(b - 1) if (s - 1, a) in best]
            if o:
                best[s, b] = min(o)
    return best[k, n - 1][1]


def smooth(w, edges, rounds):
    """Over the surface, so a joint bends in a band and not along a cut"""
    count = np.bincount(edges.ravel(), minlength=len(w))[:, None] + 1
    for _ in range(rounds):
        s = w.copy()
        np.add.at(s, edges[:, 0], w[edges[:, 1]])
        np.add.at(s, edges[:, 1], w[edges[:, 0]])
        w = s / count
    return w


def skin(shape, spec, rest):
    """rest = {bone: its place in the skeleton, glTF space} -> weights [points, bones], bone names, {bone: new place}, notes"""
    real, faces, place = weld(shape.pos, shape.faces)
    lab = pieces_of(len(place), faces)
    ids, count = np.unique(lab, return_counts=True)
    big = ids[count > 50]
    middle = {i: (place[lab == i].min(0) + place[lab == i].max(0)) / 2 for i in big}
    edges = np.unique(np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1), axis=0)
    names = list(dict.fromkeys(b for p in spec["pieces"] for b in p["bones"]))
    w, moved, notes, left = np.zeros((len(place), len(names))), {}, [], set(big.tolist())
    for p in spec["pieces"]:
        i = min(left, key=lambda k: np.linalg.norm(middle[k] - p["at"]))
        if np.linalg.norm(middle[i] - p["at"]) > 0.35:
            raise ValueError(f"no piece at {p['at']}: the nearest middle is {middle[i].round(2).tolist()}")
        left.discard(i)
        mine = np.flatnonzero(lab == i)
        bones = p["bones"]
        if len(bones) == 1:
            w[mine, names.index(bones[0])] = 1
            if "joint" in p:
                moved[bones[0]] = np.array(p["joint"], float)
            continue
        here = np.full(len(place), -1)
        here[mine] = np.arange(len(mine))
        e = here[edges[(lab[edges[:, 0]] == i)]]
        at = place[mine]
        f = along(at, e, np.array(p.get("from", rest[bones[0]]), float))
        t, line = middle_line(at, f)
        if p.get("joints") == "rig":
            where = np.array([rest[b] for b in bones])
            step = np.interp(np.linspace(0, 1, 400), t, np.arange(len(t)))
            fine = np.stack([np.interp(step, np.arange(len(t)), line[:, c]) for c in range(3)], 1)
            stop = np.maximum.accumulate([np.linspace(0, 1, 400)[np.linalg.norm(fine - q, axis=1).argmin()] for q in where])
            stop[0] = 0
        else:
            first = p.get("hips", 0)  # share of the piece that stays with its first bone, before the rest is divided evenly
            if first:
                stop = np.concatenate([[0], np.linspace(first, 1, len(bones))[:-1]])
            else:
                stop = np.array([t[k] for k in bends(line, len(bones))[:-1]])
                stop[0] = 0
            where = np.stack([np.interp(stop, t, line[:, c]) for c in range(3)], 1)
            if "from" in p:
                where[0] = p["from"]
            for b, q in zip(bones, where):
                if b not in p.get("keep", []):
                    moved[b] = q
        ends = np.append(stop, 1.0)
        part = np.zeros((len(mine), len(bones)))
        part[np.arange(len(mine)), np.clip(np.searchsorted(stop, f, side="right") - 1, 0, len(bones) - 1)] = 1
        for k in range(1, len(bones)):
            half = 0.3 * min(ends[k] - ends[k - 1], ends[k + 1] - ends[k])
            band = np.abs(f - ends[k]) < half
            s = (f[band] - ends[k] + half) / (2 * half) if half > 0 else 1
            part[band] = 0
            part[band, k], part[band, k - 1] = s, 1 - s
        part = smooth(part, e, 6)
        for k, b in enumerate(bones):
            w[mine, names.index(b)] = part[:, k]
        notes.append(f"{bones[0]}..{bones[-1]}: " + " ".join(f"{x:.2f}" for x in stop))
    if left:
        raise ValueError(f"pieces without bones at {[middle[i].round(2).tolist() for i in left]}")
    # crumbs of a few points go with the point nearest to them
    done = np.isin(lab, big)
    for i in np.flatnonzero(~done):
        w[i] = w[done][np.linalg.norm(place[done] - place[i], axis=1).argmin()]
    return w[real], names, moved, notes


class Clips:
    """Retribution's clips on the moved joints: every turn stays as it is, a bone's place shifts by what its joint was moved"""

    def __init__(self, clips, shift):
        self.clips, self.shift = clips, shift

    def __iter__(self):
        return iter(self.clips)

    def __contains__(self, name):
        return name in self.clips

    def info(self, name):
        return self.clips.info(name)

    def clip(self, name):
        names, parents, rest, length, values, adds = self.clips.clip(name)
        values = values.copy()
        for k, n in enumerate(names):
            if n.lower() in self.shift:
                values[:, k, :3] += self.shift[n.lower()]
        return names, parents, rest, length, values, adds

    def decode(self, name):
        names, _, _, length, values, _ = self.clip(name)
        return [n.lower() for n in names], length, values


class Unit(dg2.Unit):
    """The skeleton of skeleton + meshes; their own shapes are dropped, the sculpt's takes their place"""

    def __init__(self, game, skeleton, meshes, spec):
        super().__init__(game, skeleton, meshes)
        path = path_of(spec)
        if path is None:
            raise ValueError(f"no {spec['file']}")
        self.shape = shape = Shape(path)
        if shape.sha256 != spec["sha256"]:
            raise ValueError(f"{path}: another shape than the one that was looked at and allowed ({shape.sha256})")
        w, names, moved, self.notes = skin(shape, spec, {b[0]: b[2][:3, 3] * FLIP for b in self.bones})
        shift, bones = {}, []
        for name, up, m, local in self.bones:
            m = m.copy()
            if name in moved:
                m[:3, 3] = moved[name] * FLIP
            elif up >= 0:
                m = bones[up][2] @ local
            new = m if up < 0 else np.linalg.inv(bones[up][2]) @ m
            if np.abs(new[:3, 3] - local[:3, 3]).max() > 1e-6:
                shift[name] = new[:3, 3] - local[:3, 3]
            bones.append((name, up, m, new))
        self.bones, self.moved = bones, moved
        self.clips = Clips(self.clips, shift)
        order = np.argsort(-w, axis=1)[:, :4]
        m = d2.Mesh()
        m.pos, m.normal, m.uv = shape.pos * FLIP, shape.normal * FLIP, shape.uv
        m.joints, m.weights = order.astype(np.int64), np.take_along_axis(w, order, 1)
        m.weights /= m.weights.sum(1, keepdims=True)
        m.bones = [(n, bones[self.index[n]][2], np.linalg.inv(bones[self.index[n]][2])) for n in names]
        m.parts, m.material, m.source = [("sculpt", shape.faces[:, ::-1])], "sculpt", spec["file"]
        m.variables = {"diffusetex": "sculpt"}
        self.meshes = [m]


def painted_unit(unit, own, want, maxtex, maxmap):
    """own = the three colours the sculpt's picture was painted in (flesh, shell, claws; six hex digits each), want = those of the pack, which
    take their place -> unit, picture of the shares for the army painter: how much of each colour a pixel holds, by hue, so light and dark of
    the picture stay"""
    from PIL import Image
    shape = unit.shape
    images = {"color": dg2.shrink(shape.picture("color"), maxtex)}
    if maxmap:
        images.update({k: dg2.shrink(shape.picture(k), maxmap) for k in ("orm", "normal")})
    rgb = np.asarray(images["color"], np.float32) / 255
    base = np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in own], np.float32) / 255
    unitary = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-4)
    far = ((unitary(rgb)[..., None, :] - unitary(base)) ** 2).sum(-1)
    share = np.exp(-(far - far.min(-1, keepdims=True)) / 0.01)
    share /= share.sum(-1, keepdims=True)
    share *= np.clip((rgb @ [0.299, 0.587, 0.114])[..., None] / (base @ [0.299, 0.587, 0.114]), 0, 1)
    share *= np.minimum(1, (rgb / np.maximum(share @ base, 1e-6)).min(-1, keepdims=True))
    to = np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in want], np.float32) / 255
    images["color"] = Image.fromarray(np.round(255 * np.clip(rgb + share @ (to - base), 0, 1)).astype(np.uint8))
    pictures = dg2.textures(images, "sculpt")
    unit.pictures = lambda *a: pictures
    return unit, Image.fromarray(np.round(255 * share).astype(np.uint8))
