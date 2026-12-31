#!/usr/bin/env python3
"""Give a converted Dawn of War model the surface a Dawn of War IV unit has: normal map, metal, occlusion, smoothness
and glow, all in one picture set per model.

    surface_glb.py <in.glb> <out.glb> [--size N] [--rsh FOLDER ...] [--building] [options below]

The 2004-2008 models carry a colour picture (light and shadow painted in), sometimes a shine map and a glow map, and
nothing else. tools/ua_convert.py writes the colour with the team colours baked in. This step works on its GLB:

  1. one layout      every triangle gets its own place in one picture (the old pictures use a patch for both halves
                     of a body, or run over their edge). Islands keep their shape; Blender packs them.
  2. colour          moved into the new picture and lifted out of the black (`lift`): the game's own units have
                     nothing below about 45 of 255 and a middle of 70-100, these models sit at 10-40.
  3. occlusion       traced in Blender in the bind pose.
  4. normals         hard edges are rounded (the map leans each side of an edge towards the other), and the painted
                     relief (rivets, panel lines, folds) becomes shallow relief.
  5. metal, shine    from the source's own shine map where it has one, else from the colour (gold trim, bare grey).
  6. glow            from the source's glow map, into the mask's blue channel, where DoW/Models reads it.

Skeleton, weights and animations are copied byte for byte. Needs numpy, Pillow and Blender (env BLENDER).
Prints one JSON line about what it did.
"""
import argparse
import io
import json
import os
import re
import struct
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ua_rsh  # noqa: E402
import upscale  # noqa: E402

# Part of every model's stamp (tools/pack_surface.py): raise it when a change here alters the result.
SURFACE_VERSION = "3"

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.environ.get("BLENDER") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "blender_away.py")
TYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32, 5120: np.int8, 5122: np.int16}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)
BIG = 80.0  # square metres of surface from which a unit counts as big (tanks, walkers, monsters); half of it for a building


# ---- GLB in and out -----------------------------------------------------------------------------------------------

class Glb:
    def __init__(self, path):
        b = open(path, "rb").read()
        n = struct.unpack_from("<I", b, 12)[0]
        self.j = json.loads(b[20:20 + n])
        self.bin = bytearray(b[28 + n:28 + n + struct.unpack_from("<I", b, 20 + n)[0]])

    def view(self, i):
        v = self.j["bufferViews"][i]
        o = v.get("byteOffset", 0)
        return self.bin[o:o + v["byteLength"]]

    def acc(self, i):
        a = self.j["accessors"][i]
        v = self.j["bufferViews"][a["bufferView"]]
        t, w = np.dtype(TYPES[a["componentType"]]), WIDTH[a["type"]]
        o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = v.get("byteStride") or t.itemsize * w
        raw = np.frombuffer(bytes(self.bin[o:o + stride * (a["count"] - 1) + t.itemsize * w]), np.uint8)
        rows = np.lib.stride_tricks.as_strided(raw, (a["count"], t.itemsize * w), (stride, 1))
        out = np.ascontiguousarray(rows).view(t).reshape(a["count"], w)
        if a.get("normalized"):
            out = out.astype(np.float32) / np.iinfo(t).max
        return out

    def add_view(self, data):
        while len(self.bin) % 4:
            self.bin.append(0)
        self.j["bufferViews"].append({"buffer": 0, "byteOffset": len(self.bin), "byteLength": len(data)})
        self.bin += data
        return len(self.j["bufferViews"]) - 1

    def add_acc(self, a, kind, bounds=False):
        code = {np.dtype(v): k for k, v in TYPES.items()}[a.dtype]
        d = {"bufferView": self.add_view(a.tobytes()), "componentType": code, "count": len(a), "type": kind}
        if bounds:
            d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
        self.j["accessors"].append(d)
        return len(self.j["accessors"]) - 1

    def picture(self, texture):
        v = self.j["images"][self.j["textures"][texture]["source"]]["bufferView"]
        return Image.open(io.BytesIO(bytes(self.view(v))))

    def save(self, path):
        """Writes what is still in use (the old pictures and corner lists are left out)."""
        j = self.j
        accs = set()
        for m in j.get("meshes", []):
            for p in m["primitives"]:
                accs |= set(p["attributes"].values()) | ({p["indices"]} if "indices" in p else set())
        for s in j.get("skins", []):
            accs |= {s["inverseBindMatrices"]} if "inverseBindMatrices" in s else set()
        for a in j.get("animations", []):
            for s in a["samplers"]:
                accs |= {s["input"], s["output"]}
        views = {j["accessors"][a]["bufferView"] for a in accs} | {i["bufferView"] for i in j.get("images", [])}
        out, vmap, kept = bytearray(), {}, []
        for v in sorted(views):
            while len(out) % 4:
                out.append(0)
            d = dict(j["bufferViews"][v], byteOffset=len(out))
            out += self.view(v)
            vmap[v] = len(kept)
            kept.append(d)
        amap, akept = {}, []
        for a in sorted(accs):
            amap[a] = len(akept)
            akept.append(dict(j["accessors"][a], bufferView=vmap[j["accessors"][a]["bufferView"]]))
        for m in j.get("meshes", []):
            for p in m["primitives"]:
                p["attributes"] = {k: amap[v] for k, v in p["attributes"].items()}
                if "indices" in p:
                    p["indices"] = amap[p["indices"]]
        for s in j.get("skins", []):
            if "inverseBindMatrices" in s:
                s["inverseBindMatrices"] = amap[s["inverseBindMatrices"]]
        for a in j.get("animations", []):
            for s in a["samplers"]:
                s["input"], s["output"] = amap[s["input"]], amap[s["output"]]
        for i in j.get("images", []):
            i["bufferView"] = vmap[i["bufferView"]]
        while len(out) % 4:
            out.append(0)
        j["accessors"], j["bufferViews"], j["buffers"] = akept, kept, [{"byteLength": len(out)}]
        t = json.dumps(j, separators=(",", ":")).encode()
        t += b" " * (-len(t) % 4)
        tmp = str(path) + ".part"
        with open(tmp, "wb") as f:
            f.write(struct.pack("<4s2I", b"glTF", 2, 28 + len(t) + len(out)))
            f.write(struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(out), b"BIN\0"))
            f.write(out)
        os.replace(tmp, path)


def node_worlds(nodes):
    parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}

    def local(n):
        if "matrix" in n:
            return np.array(n["matrix"], np.float64).reshape(4, 4).T
        x, y, z, w = n.get("rotation", [0, 0, 0, 1])
        r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        m = np.eye(4)
        m[:3, :3] = r * np.array(n.get("scale", [1, 1, 1]))[None]
        m[:3, 3] = n.get("translation", [0, 0, 0])
        return m

    def world(i):
        m = np.eye(4)
        while i is not None:
            m = local(nodes[i]) @ m
            i = parent.get(i)
        return m
    return world


# ---- layout -------------------------------------------------------------------------------------------------------

def unit(v):
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.where(n > 1e-12, n, 1)


def cross2(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def groups(n, a, b):
    """Connected components of n things joined pairwise (a[i], b[i])."""
    label = np.arange(n)
    while len(a):
        low = np.minimum(label[a], label[b])
        new = label.copy()
        np.minimum.at(new, a, low)
        np.minimum.at(new, b, low)
        new = new[new]
        if (new == label).all():
            break
        label = new
    return np.unique(label, return_inverse=True)[1].reshape(-1)


def weld(rows, step):
    return np.unique(np.round(rows / step).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1)


def shared_edges(vid):
    """Pairs of triangles with a common edge: (tri a, edge a, tri b, edge b); edge k runs from corner k to k + 1."""
    t = len(vid)
    e = np.stack([vid, np.roll(vid, -1, axis=1)], -1).reshape(-1, 2)
    key = e.min(1) * (vid.max() + 1) + e.max(1)
    order = np.argsort(key, kind="stable")
    k = key[order]
    same = np.nonzero((k[1:] == k[:-1]) & (e[order[1:], 0] != e[order[1:], 1]))[0]
    a, b = order[same], order[same + 1]
    return a // 3, a % 3, b // 3, b % 3


def unfold(isl, p):
    """Splits islands that lie over themselves (a strip wound round a barrel twice): triangles are taken in order of
    nearness as long as they cover new ground, the rest starts the next piece."""
    order = np.argsort(isl, kind="stable")
    cuts = np.flatnonzero(np.diff(isl[order])) + 1
    out, nxt = isl.copy(), isl.max() + 1
    for g in np.split(order, cuts):
        if len(g) < 3:
            continue
        q = p[g] - p[g].reshape(-1, 2).min(0)
        n = 160
        q = q / max(q.max(), 1e-9) * (n - 2) + 0.5
        det = cross2(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
        cells = []
        for a, b, c, d in zip(q[:, 0], q[:, 1], q[:, 2], det):
            lo, hi = np.floor(np.minimum(np.minimum(a, b), c)).astype(int), np.ceil(np.maximum(np.maximum(a, b), c)).astype(int)
            if abs(d) < 1e-6:
                cells.append(np.zeros(0, int))
                continue
            x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
            w1 = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / d
            w2 = ((y - a[1]) * (b[0] - a[0]) - (x - a[0]) * (b[1] - a[1])) / d
            k = (w1 > 1e-6) & (w2 > 1e-6) & (w1 + w2 < 1 - 1e-6)
            cells.append((y[k] * (n + 4) + x[k]).astype(int))
        total = sum(len(c) for c in cells)
        if total < 12 or total <= 1.04 * len(np.unique(np.concatenate(cells))):
            continue
        left, first = list(range(len(g))), True
        while left:
            seen, rest = np.zeros((n + 4) * (n + 4), bool), []
            mid = q[left[0]].mean(0)
            left.sort(key=lambda i: float(((q[i].mean(0) - mid) ** 2).sum()))
            for i in left:
                c = cells[i]
                if len(c) and seen[c].sum() > max(1, 0.08 * len(c)):
                    rest.append(i)
                    continue
                seen[c] = True
                if not first:
                    out[g[i]] = nxt
            if not first:
                nxt += 1
            first = False
            left = rest
    return out


def islands(uv, mat, pos_id, px, area3):
    """Splits the surface where the old layout folds or repeats, sizes the pieces and lines them up.
    uv in picture units, px (t, 2) = the picture's size. -> (island number, new uv (t, 3, 2) in metres-like units)"""
    t = len(uv)
    p = uv * px[:, None]
    flat = cross2(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) * 0.5
    dead = np.abs(flat) < 0.05  # no room of its own in the old picture (one colour for the whole face)
    # corners that share place, picture and old coordinate; a mirrored half has the other sign
    uid = weld(np.concatenate([uv.reshape(-1, 2), np.repeat(mat, 3)[:, None], pos_id.reshape(-1, 1),
                               np.repeat(np.sign(flat) * ~dead + np.arange(t) * 10 * dead, 3)[:, None]], 1)
               * np.array([8192, 8192, 1, 1, 1]), 1.0).reshape(t, 3)
    ta, _, tb, _ = shared_edges(uid)
    isl = unfold(groups(t, ta, tb), p)
    n = isl.max() + 1
    out = p.copy()
    a2 = np.bincount(isl, np.abs(flat), n)
    a3 = np.bincount(isl, area3, n)
    density = np.sqrt(a2 / np.maximum(a3, 1e-12))  # old picture points per metre
    live = a2 > 0.05
    mid = np.exp(np.average(np.log(density[live]), weights=a3[live])) if live.any() else 1.0
    # as detailed as the source, inside a band around the model's average: a tiled wall does not eat the picture,
    # a face the old layout squeezed gets room
    want = np.clip(density, mid * 0.6, mid * 1.8)
    out *= np.where(live, want / np.maximum(density, 1e-9), 0)[isl][:, None, None]
    return isl, out, dead, want, mid


def lay_flat(pos, scale):
    """A triangle drawn at true shape in the plane (for faces the old layout gave no room)."""
    e1, e2 = pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]
    l1 = np.linalg.norm(e1, axis=1)
    x = unit(e1)
    a = (e2 * x).sum(1)
    b = np.sqrt(np.maximum((e2 * e2).sum(1) - a * a, 0))
    z = np.zeros_like(a)
    return np.stack([np.stack([z, z], 1), np.stack([l1, z], 1), np.stack([a, b], 1)], 1) * scale[:, None, None]


# ---- drawing into the picture ---------------------------------------------------------------------------------------

def rasterise(uv, size):
    """-> (triangle number or -1 (size, size), corner weights (size, size, 3), share of points drawn twice).
    Row 0 is v 0. Points up to half a point outside a triangle count when nothing covers them properly."""
    tri = np.full((size, size), -1, np.int32)
    bary = np.zeros((size, size, 3), np.float32)
    best = np.full((size, size), -1e9, np.float32)
    twice = 0
    p = uv * size - 0.5
    det = cross2(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    lo = np.clip(np.floor(p.min(1)).astype(int) - 1, 0, size - 1)
    hi = np.clip(np.ceil(p.max(1)).astype(int) + 1, 0, size - 1)
    for i in range(len(p)):
        if abs(det[i]) < 1e-9:
            continue
        x0, y0 = lo[i]
        x1, y1 = hi[i]
        a, b, c = p[i]
        gx = np.arange(x0, x1 + 1, dtype=np.float32)[None, :]
        gy = np.arange(y0, y1 + 1, dtype=np.float32)[:, None]
        w1 = ((gx - a[0]) * (c[1] - a[1]) - (gy - a[1]) * (c[0] - a[0])) / det[i]
        w2 = ((gy - a[1]) * (b[0] - a[0]) - (gx - a[0]) * (b[1] - a[1])) / det[i]
        w0 = 1 - w1 - w2
        # distance to each edge in points: weight times the height over that edge
        d = np.minimum(np.minimum(w0 * abs(det[i]) / max(np.hypot(*(c - b)), 1e-6),
                                  w1 * abs(det[i]) / max(np.hypot(*(a - c)), 1e-6)),
                       w2 * abs(det[i]) / max(np.hypot(*(b - a)), 1e-6))
        box = (slice(y0, y1 + 1), slice(x0, x1 + 1))
        twice += int(((d > 0.5) & (best[box] > 0.5)).sum())
        take = (d > -0.75) & (d > best[box]) & (best[box] < 0)
        if take.any():
            best[box][take] = d[take]
            tri[box][take] = i
            bary[box][take] = np.stack([w0 + 0 * w1, w1, w2], -1)[take]
    return tri, bary, twice / max(1, (tri >= 0).sum())


def sample(img, uv):
    """Bilinear, repeating; img (h, w, c) with row 0 = v 0."""
    h, w = img.shape[:2]
    x, y = uv[:, 0] * w - 0.5, uv[:, 1] * h - 0.5
    x0, y0 = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = (x - x0)[:, None].astype(np.float32), (y - y0)[:, None].astype(np.float32)
    x0, y0, x1, y1 = x0 % w, y0 % h, (x0 + 1) % w, (y0 + 1) % h
    return (img[y0, x0] * (1 - fx) + img[y0, x1] * fx) * (1 - fy) + (img[y1, x0] * (1 - fx) + img[y1, x1] * fx) * fy


def fill(img, have):
    """Spreads the drawn points over the empty ones (coarse to fine), so no edge shows a background when shrunk."""
    levels = []
    c, w = img * have[..., None], have.astype(np.float32)
    while c.shape[0] > 1:
        levels.append((c, w))
        c = (c[0::2, 0::2] + c[1::2, 0::2] + c[0::2, 1::2] + c[1::2, 1::2])
        w = (w[0::2, 0::2] + w[1::2, 0::2] + w[0::2, 1::2] + w[1::2, 1::2])
        c, w = c / np.maximum(w, 1e-6)[..., None], (w > 0).astype(np.float32)
        c *= w[..., None]
    up = c
    for c, w in reversed(levels):
        up = np.repeat(np.repeat(up, 2, 0), 2, 1)
        up = c + up * (1 - w[..., None])
    return up


def blur(a, r):
    """Box blur of (h, w) with radius r, twice (close to a bell curve)."""
    for _ in range(2):
        for axis in (0, 1):
            pad = [(0, 0), (0, 0)]
            pad[axis] = (r + 1, r)
            c = np.cumsum(np.pad(a, pad, mode="edge"), axis=axis, dtype=np.float64)
            n = a.shape[axis]
            hi, lo = np.arange(2 * r + 1, 2 * r + 1 + n), np.arange(0, n)
            a = ((np.take(c, hi, axis) - np.take(c, lo, axis)) / (2 * r + 1)).astype(np.float32)
    return a


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def half(a):
    return (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4


def png(a):
    f = io.BytesIO()
    Image.fromarray(np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)[::-1]).save(f, "PNG", compress_level=6)
    return f.getvalue()


def lift(rgb, amount=1.0):
    """The middle to about 60 of 255, the floor to about 25 (black armour stays black armour). -> the new colour, `times`, the old
    colour's saturation, its middle brightness and the exponent used. new colour = times x old colour + a little grey: the floor."""
    lum = rgb @ LUM
    med = float(np.percentile(lum, 55))
    gamma = float(np.clip(np.log(60 / 255) / np.log(np.clip(med, 0.02, 0.9)), 0.74, 1.0))
    gamma = 1 - (1 - gamma) * amount
    floor = 0.09 * amount
    new_l = np.power(np.clip(lum, 1e-4, 1), gamma)
    new_l = floor + new_l * (0.96 - floor)
    tint = rgb / np.maximum(lum, 0.03)[:, None]
    tint = np.where(lum[:, None] < 0.03, 1 + (tint - 1) * (lum[:, None] / 0.03), tint)
    # strong colours are left nearly where they were: lifting a dark red makes it a signal lamp
    hi, lo_ = rgb.max(1), rgb.min(1)
    sat = (hi - lo_) / np.maximum(hi, 1e-3)
    strong = ramp(sat, 0.35, 0.8) * ramp(hi, 0.15, 0.35)
    new_l = new_l * (1 - 0.8 * strong) + np.maximum(lum, floor) * 0.8 * strong
    # and the light end down: white armour and bone at 230 burn out under the game's lamps, whose own units keep
    # 95 of 100 points below 140 or so
    new_l = np.where(new_l > 0.45, 0.45 + 0.33 * (1 - np.exp(-(new_l - 0.45) / 0.33)), new_l)
    out = np.clip(tint * (new_l - floor * 0.5)[:, None] + floor * 0.5, 0, 0.96)
    times = (new_l - floor * 0.5) * np.minimum(lum / 0.03, 1) / np.maximum(lum, 0.03)
    return out, times, sat, med, gamma


# ---- the source's own shine and glow maps -----------------------------------------------------------------------------

def source_maps(lib, mat, colour):
    """-> (shine (h, w) or None, glow (h, w, 3) or None, note), rows as in `colour` (row 0 = v 0)."""
    path = lib.find((mat.get("extras") or {}).get("full_path"), mat.get("name", ""))
    if not path:
        return None, None, "no .rsh"
    ch = ua_rsh.read(path)

    def rows(c, flip):
        return np.asarray(ch[c][0].convert("RGB"), np.float32)[::-1 if not flip else 1] / 255

    flip = False
    if ua_rsh.COLOUR in ch and colour is not None:
        # which way up: the one whose light and dark agree with the baked colour
        def small(a):
            im = Image.fromarray(np.clip((a @ LUM) * 255, 0, 255).astype(np.uint8)).resize((64, 64), Image.BOX)
            v = np.asarray(im, np.float32)
            return (v - v.mean()) / (v.std() + 1e-6)
        ref = small(colour[..., :3])
        score = [float((small(rows(ua_rsh.COLOUR, f)) * ref).mean()) for f in (False, True)]
        flip = score[1] > score[0]
    shine = rows(ua_rsh.SHINE, flip) @ LUM if ua_rsh.SHINE in ch else None
    glow = rows(ua_rsh.GLOW, flip) if ua_rsh.GLOW in ch else None
    if shine is not None and shine.max() < 0.06:
        shine = None
    if glow is not None and glow.max() < 0.1:
        glow = None
    return shine, glow, "ok"


# ---- the work ---------------------------------------------------------------------------------------------------------

def named(g, j, node, prim, want):
    """per vertex: 1 where the joint that holds it most has a name the pattern `want` finds, else 0"""
    at = prim["attributes"]
    if "skin" not in node or "JOINTS_0" not in at:
        return np.zeros(g.j["accessors"][at["POSITION"]]["count"], np.float32)
    hit = np.array([bool(re.search(want, j["nodes"][k].get("name", ""), re.I)) for k in j["skins"][node["skin"]]["joints"]])
    ji, wt = g.acc(at["JOINTS_0"]).astype(np.int64), g.acc(at["WEIGHTS_0"])
    return hit[ji[np.arange(len(ji)), wt.argmax(1)]].astype(np.float32)


def shown(g, j, prim, uv):
    """per triangle the share of it where its colour picture is not see-through (uv as in the GLB, v down)"""
    t = j["materials"][prim["material"]].get("pbrMetallicRoughness", {}).get("baseColorTexture") if "material" in prim else None
    if t is None:
        return np.ones(len(uv))
    alpha = np.asarray(g.picture(t["index"]).convert("RGBA"))[..., 3]
    k = 16
    b = np.array([(x + 1 / 3, y + 1 / 3) for x in range(k) for y in range(k - x)]) / k
    at = np.einsum("pc,tcx->tpx", np.concatenate([1 - b.sum(1, keepdims=True), b], 1), uv) % 1
    h, w = alpha.shape
    return (alpha[(at[..., 1] * h).astype(int) % h, (at[..., 0] * w).astype(int) % w] > 127).mean(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--rsh", action="append", default=[], help="folder with unpacked .rsh materials (repeatable)")
    ap.add_argument("--size", type=int, default=0, help="side of the pictures (0 = as the source needs, 1024-4096)")
    ap.add_argument("--maxsize", type=int, default=4096)
    ap.add_argument("--building", action="store_true", help="stone and brick: grey is not metal")
    ap.add_argument("--organic", action="store_true", help="flesh and bone: grey is not metal, a wetter shine")
    ap.add_argument("--lift", type=float, default=1.0, help="how much of the lift out of the black to apply")
    ap.add_argument("--relief", type=float, default=1.0, help="strength of the relief read from the colour picture")
    ap.add_argument("--edges", type=float, default=1.0, help="width of the rounded edges, 0 = none")
    ap.add_argument("--glow", type=float, default=1.0)
    ap.add_argument("--trim", type=float, default=0, help="leave out the triangles whose old picture shows less than this share "
                    "(0.5 = half) of something: a see-through skirt round a small part is no hole worth cutting and is drawn black "
                    "otherwise (default 0 = keep all)")
    ap.add_argument("--solid", action="store_true", help="no holes, whatever the old picture's transparency says")
    ap.add_argument("--lighten", default=None, metavar="JOINTS:TIMES:PLUS", help="make a part lighter that the game camera does not "
                    "make out: every point held by a joint whose name the pattern finds, times TIMES, plus PLUS of 255. "
                    "\"head:1.9:18\" is the Tyranid Warrior's head under its dark hood")
    ap.add_argument("--upscale", action="store_true", help="use tools/upscale.py's versions of the old pictures (made when missing)")
    ap.add_argument("--keep", default=None, help="folder for the pictures as loose files (to look at), and times.npy: the factor "
                    "this step put on the colour of every point (tools/pack_paint.py)")
    ap.add_argument("--also", action="append", default=[], help="the same model converted with other colours (repeatable): its colour "
                    "picture is moved into this layout as it is and written to --keep as also_<n>.png (tools/pack_paint.py)")
    a = ap.parse_args()
    light = a.lighten.rsplit(":", 2) if a.lighten else None
    if light:
        light = (light[0], float(light[1]), float(light[2]) / 255)
    if a.also and not a.keep:
        ap.error("--also needs --keep")
    g = Glb(a.inp)
    j = g.j
    if "surface" in (j.get("asset", {}).get("extras") or {}):
        sys.exit("this GLB already has its surface maps")
    world = node_worlds(j["nodes"])

    # ---- every triangle of the model, in one space ----
    prims, P, N, UV, M, V, H = [], [], [], [], [], [], []
    for ni, n in enumerate(j["nodes"]):
        if "mesh" not in n:
            continue
        for p in j["meshes"][n["mesh"]]["primitives"]:
            at = p["attributes"]
            pos = g.acc(at["POSITION"]).astype(np.float64)
            nrm = g.acc(at["NORMAL"]).astype(np.float64) if "NORMAL" in at else np.zeros_like(pos)
            uv = g.acc(at["TEXCOORD_0"]).astype(np.float64) if "TEXCOORD_0" in at else np.zeros((len(pos), 2))
            idx = (g.acc(p["indices"]).reshape(-1) if "indices" in p else np.arange(len(pos))).astype(np.int64)
            idx = idx[:len(idx) // 3 * 3].reshape(-1, 3)
            if a.trim and len(idx):
                keep = shown(g, j, p, uv[idx]) >= a.trim
                idx = idx[keep] if keep.any() else idx
            if not len(idx):
                continue
            if "skin" not in n:
                w = world(ni)
                pos = pos @ w[:3, :3].T + w[:3, 3]
                nrm = unit(nrm @ np.linalg.inv(w[:3, :3]))
            prims.append((p, len(idx)))
            P.append(pos[idx]); N.append(nrm[idx]); V.append(idx)
            UV.append(np.stack([uv[..., 0], 1 - uv[..., 1]], -1)[idx])  # v up, as the pictures' rows below
            M.append(np.full(len(idx), p.get("material", -1)))
            if light:
                H.append(named(g, j, n, p, light[0])[idx])
    P, N, UV, M = (np.concatenate(x) for x in (P, N, UV, M))
    T = len(P)
    fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    area3 = np.linalg.norm(fn, axis=1) * 0.5
    fn = unit(fn)
    N = np.where(np.linalg.norm(N, axis=-1, keepdims=True) > 1e-6, unit(N), fn[:, None])
    height = float(np.ptp(P.reshape(-1, 3), axis=0).max())
    pos_id = weld(P.reshape(-1, 3), height * 1e-5).reshape(T, 3)

    lib = ua_rsh.Library(a.rsh)
    colours, shines, glows, notes = {}, {}, {}, {}
    old_size, sharper = {}, 0
    for m in np.unique(M):
        mat = j["materials"][m] if m >= 0 else {}
        pbr = mat.get("pbrMetallicRoughness", {})
        t = pbr.get("baseColorTexture")
        if t is not None:
            im = g.picture(t["index"]).convert("RGBA")
            old_size[m] = im.size
            if a.upscale and upscale.worth(im):
                upscale.fill([im])
                im = Image.open(upscale.path_for(im))
                sharper += 1
            c = np.asarray(im, np.float32)[::-1] / 255
        else:
            lin = np.array(pbr.get("baseColorFactor", [0.2, 0.2, 0.2, 1])[:3])
            srgb = np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * np.maximum(lin, 1e-9) ** (1 / 2.4) - 0.055)
            c = np.ones((8, 8, 4), np.float32) * np.append(srgb, 1).astype(np.float32)
        colours[m] = c
        old_size.setdefault(m, c.shape[1::-1])
        shines[m], glows[m], notes[m] = source_maps(lib, mat, c)

    # ---- layout, occlusion (Blender) ----
    px = np.array([old_size[m] for m in M], np.float64)  # the layout does not depend on the upscaling
    isl, new, dead, want, mid = islands(UV, M, pos_id, px, area3)
    if dead.any():
        new[dead] = lay_flat(P[dead], np.full(dead.sum(), mid * 0.6))
    # beside each other, so that Blender takes them for separate islands
    span = np.ptp(new.reshape(-1, 2), axis=0).max() + 1
    lo = np.full((isl.max() + 1, 2), 1e18)
    np.minimum.at(lo, np.repeat(isl, 3), new.reshape(-1, 2))
    side = int(np.ceil(np.sqrt(isl.max() + 1)))
    new = new - lo[isl][:, None] + (np.stack([isl % side, isl // side], 1) * (span * 1.1))[:, None]
    new /= span
    verts = np.zeros((pos_id.max() + 1, 3))
    verts[pos_id.reshape(-1)] = P.reshape(-1, 3)
    good = (pos_id[:, 0] != pos_id[:, 1]) & (pos_id[:, 1] != pos_id[:, 2]) & (pos_id[:, 0] != pos_id[:, 2])
    with tempfile.TemporaryDirectory(prefix="surface_") as tmp:
        i, o = os.path.join(tmp, "in.npz"), os.path.join(tmp, "out.npz")
        np.savez(i, verts=verts, tris=pos_id[good], uv=new[good], normals=N[good], margin=0.002, ao_size=1024,
                 ao_samples=48, ao_distance=height * 0.25, shape=os.environ.get("SHAPE", "AABB"))
        env = {"HOME": os.environ["HOME"], "PATH": "/usr/bin:/bin", "BLENDER_USER_RESOURCES": tmp}
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "-t", os.environ.get("THREADS", "0"), "--python",
                            os.path.join(HERE, "surface_blender.py"), "--", i, o], env=env, capture_output=True, text=True)
        if not os.path.exists(o):
            sys.exit("Blender failed: " + "\n".join((r.stdout + r.stderr).strip().splitlines()[-12:]))
        d = np.load(o)
        auv = np.zeros((T, 3, 2))
        auv[good] = d["uv"]
        ao_small = d["ao"].astype(np.float32)

    a_new = np.abs(cross2(auv[:, 1] - auv[:, 0], auv[:, 2] - auv[:, 0])) * 0.5
    old = UV * px[:, None]
    a_old = np.abs(cross2(old[:, 1] - old[:, 0], old[:, 2] - old[:, 0])) * 0.5
    ok = (a_old > 0.5) & (a_new > 0)
    gain = np.sqrt(a_new[ok] / a_old[ok])  # new points per old point, for a picture of side 1
    order = np.argsort(gain)
    cum = np.cumsum(area3[ok][order])
    typical = float(gain[order][np.searchsorted(cum, cum[-1] * 0.5)]) if len(gain) else 1 / 1024
    size = a.size or min(a.maxsize, 1024 if typical * 1024 >= 1 else 2048 if typical * 2048 >= 0.65 else 4096)
    if sharper and not a.size:
        # room for the finer picture where the camera can see it: a building's wall has 40 points per metre at 2048,
        # a man has 800. Big things get 4096, the others 2048
        size = min(a.maxsize, max(size, 4096 if area3.sum() > (BIG / 2 if a.building else BIG) else 2048))
    tri, bary, twice = rasterise(auv, size)
    have = tri >= 0
    ti, w = tri[have], bary[have]
    wc = np.clip(w, 0, 1)
    wc /= wc.sum(1, keepdims=True)

    # ---- colour, shine, glow, moved over ----
    old_uv = (UV[ti] * w[..., None]).sum(1)
    colour = np.zeros((len(ti), 4), np.float32)
    shine = np.full(len(ti), -1, np.float32)
    glow = np.zeros((len(ti), 3), np.float32)
    mt = M[ti]
    trims = []
    for m in colours:
        s = mt == m
        colour[s] = sample(colours[m], old_uv[s])
        if shines[m] is not None:
            v = sample(shines[m][..., None], old_uv[s])[:, 0]
            shine[s] = v / max(0.35, float(np.percentile(v, 99))) if len(v) else v
        if glows[m] is not None and s.any():
            v = sample(glows[m], old_uv[s])
            # a real glow is a lens, a blade, a lamp: a few spots in an otherwise black map. A map that is grey all
            # over is the old engine's way of keeping armour and trim from going dark; of that only strongly
            # coloured spots that are not gold count
            if (v.max(1) > 0.1).mean() > 0.10:
                c = colour[s][:, :3]
                top = c.max(1)
                chroma = (top - c.min(1)) / np.maximum(top, 1e-3)
                is_gold = (c[:, 0] >= c[:, 1]) & (c[:, 1] > c[:, 2]) & (c[:, 1] > 0.45 * c[:, 0])
                v = v * (ramp(chroma, 0.6, 0.8) * ramp(top, 0.3, 0.6) * ~is_gold)[:, None]
                trims.append(j["materials"][m].get("name"))
            glow[s] = v
    moved = []
    for path in a.also:
        o = Glb(path)
        if [m.get("name") for m in o.j.get("materials", [])] != [m.get("name") for m in j.get("materials", [])]:
            sys.exit(f"{path}: other materials than {a.inp}")
        c2 = np.zeros((len(ti), 3), np.float32)
        for m in colours:
            s = mt == m
            t = (o.j["materials"][m] if m >= 0 else {}).get("pbrMetallicRoughness", {}).get("baseColorTexture")
            c2[s] = colour[s][:, :3] if t is None else sample(np.asarray(o.picture(t["index"]).convert("RGB"), np.float32)[::-1] / 255, old_uv[s])
        moved.append(c2)
    rgb = colour[:, :3]
    lum = rgb @ LUM
    weight = np.ones(len(lum), np.float32)

    out, times, sat, med, gamma = lift(rgb, a.lift)

    # ---- metal and smoothness ----
    r_, g_, b_ = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    gold = ramp(sat, 0.45, 0.65) * ramp(lum, 0.18, 0.34) * ((r_ >= g_) & (g_ > b_)) * ramp(g_ / np.maximum(r_, 1e-3), 0.6, 0.72) \
        * (1 - ramp(g_ / np.maximum(r_, 1e-3), 0.93, 1.0))
    grey = (1 - ramp(sat, 0.10, 0.25)) * ramp(lum, 0.16, 0.3) * (1 - ramp(lum, 0.6, 0.8))
    from_colour = np.maximum(gold * (0.2 if a.organic else 0.35 if a.building else 0.8), grey * (0 if a.building or a.organic else 0.45))
    has = shine >= 0
    metal = np.where(has, ramp(shine, 0.35, 0.85) * (0.3 if a.organic else 0.85), from_colour)
    base_smooth = 0.42 if a.organic else (0.26 if a.building else 0.32)
    smooth = np.where(has, 0.24 + 0.42 * np.sqrt(np.clip(shine, 0, 1)), base_smooth + 0.22 * metal)
    # painted light catches: brighter than the surroundings = worn smoother
    full_l = np.zeros((size, size), np.float32)
    full_l[have] = lum
    full_l = fill(full_l[..., None], have)[..., 0]
    r = max(2, size // 256)
    local = full_l - blur(full_l, r * 3)
    smooth = np.clip(smooth + np.clip(local[have], -0.15, 0.15) * 0.6, 0.08, 0.8)
    # bare metal needs a light base colour: a black one reflects nothing
    out = np.where((metal > 0)[:, None], out * (1 + 0.35 * metal[:, None]), out)
    times = times * (1 + 0.35 * np.maximum(metal, 0))

    # ---- glow ----
    e = np.clip(glow.max(1), 0, 1) * a.glow
    e = ramp(e, 0.12, 0.8)
    if (e > 0).any():
        tone = np.maximum(glow * 0.35, rgb) + 1e-3
        tone = tone / tone.max(1, keepdims=True)
        out = out * (1 - e[:, None]) + tone * e[:, None]
        times = times * (1 - e)
        metal, smooth = metal * (1 - e), smooth * (1 - e) + 0.5 * e

    # ---- normals: rounded edges ----
    n_tex = unit((N[ti] * wc[..., None]).sum(1))
    lean = np.zeros((len(ti), 3))
    ridge = np.zeros(len(ti), np.float32)  # near an outward edge 1, near an inward one -1
    if a.edges > 0:
        ta, ea, tb, eb = shared_edges(pos_id)
        # hard where the two sides' own corner normals differ along the edge, and the faces really turn
        na = N[ta, ea] + N[ta, (ea + 1) % 3]
        nb = N[tb, eb] + N[tb, (eb + 1) % 3]
        turn = (unit(na) * unit(nb)).sum(1)
        hard = (turn < 0.94) & (turn > -0.6) & ((fn[ta] * fn[tb]).sum(1) > -0.7)
        target = np.zeros((T, 3, 3))
        is_hard = np.zeros((T, 3), bool)
        mean = unit(unit(na) + unit(nb))
        # outward: the neighbour's far corner lies below this face
        far = P[tb, (eb + 2) % 3] - P[ta, ea]
        out_ = np.where((far * fn[ta]).sum(1) < 0, 1.0, -1.0)
        way = np.zeros((T, 3))
        for t_, e_ in ((ta[hard], ea[hard]), (tb[hard], eb[hard])):
            target[t_, e_] = mean[hard]
            is_hard[t_, e_] = True
            way[t_, e_] = out_[hard]
        # width in metres: a hair over two points of the picture, never more than a fifth of the face's own height
        per_m = np.sqrt(a_new[good].sum() / max(area3[good].sum(), 1e-9)) * size
        width = max(2.5 / per_m, height * 0.006) * a.edges
        length = np.linalg.norm(np.roll(P, -1, axis=1) - P, axis=2)
        high = 2 * area3[:, None] / np.maximum(length, 1e-9)  # distance of the third corner from edge k
        for k in range(3):
            use = is_hard[ti, k]
            if not use.any():
                continue
            t_ = ti[use]
            d_ = wc[use][:, (k + 2) % 3] * high[t_, k]
            wd = np.minimum(width, high[t_, k] * 0.35)
            s = 1 - np.clip(d_ / np.maximum(wd, 1e-9), 0, 1)
            lean[use] += (target[t_, k] - n_tex[use]) * (s * s)[:, None]
            v = s * s * way[t_, k]
            ridge[use] = np.where(np.abs(v) > np.abs(ridge[use]), v, ridge[use])
    n_round = unit(n_tex + lean)

    # tangents per corner, averaged over each vertex as Unity's RecalculateTangents does
    e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]
    d1, d2 = auv[:, 1] - auv[:, 0], auv[:, 2] - auv[:, 0]
    det = cross2(d1, d2)
    inv = np.where(np.abs(det) > 1e-14, 1 / np.where(np.abs(det) > 1e-14, det, 1), 0)[:, None]
    tan = unit((e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) * inv)
    bit = unit((e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) * inv)
    corner = weld(np.concatenate([pos_id.reshape(-1, 1), np.round(N.reshape(-1, 3) * 512),
                                  np.round(auv.reshape(-1, 2) * 65536)], 1), 1.0)
    acc_t = np.zeros((corner.max() + 1, 3))
    np.add.at(acc_t, corner, np.repeat(tan, 3, 0))
    ct = acc_t[corner].reshape(T, 3, 3)
    tx = (ct[ti] * wc[..., None]).sum(1)
    tx = unit(tx - n_tex * (tx * n_tex).sum(1, keepdims=True))
    hand = np.sign((np.cross(n_tex, tx) * bit[ti]).sum(1, keepdims=True))
    hand[hand == 0] = 1
    bx = np.cross(n_tex, tx) * hand
    nt = np.stack([(n_round * tx).sum(1), (n_round * bx).sum(1), (n_round * n_tex).sum(1)], 1)

    # painted relief: light = high. Fine and middle detail, soft-limited so that a painted emblem stays flat
    if a.relief > 0:
        # drop what the lift made of it; ratio to the surroundings, so dark paint has relief too
        fine = full_l - blur(full_l, r)
        middle = blur(full_l, max(1, r // 2)) - blur(full_l, r * 2)
        h = np.tanh((fine + 0.35 * middle) / (0.35 * blur(full_l, r * 4) + 0.10)) * a.relief * (size / 1024) * 1.6
        gx = np.zeros_like(h)
        gy = np.zeros_like(h)
        gx[:, 1:-1] = (h[:, 2:] - h[:, :-2]) * 0.5
        gy[1:-1] = (h[2:] - h[:-2]) * 0.5
        # not across an island's border
        inner = have.copy()
        for ax in (0, 1):
            for s in (-1, 1):
                inner &= np.roll(tri, s, ax) >= 0
        k = inner[have]
        sx, sy = np.clip(gx[have], -0.6, 0.6) * k, np.clip(gy[have], -0.6, 0.6) * k
        nt = np.stack([nt[:, 0] - sx * nt[:, 2], nt[:, 1] - sy * nt[:, 2], nt[:, 2]], 1)
    nt[:, 2] = np.maximum(nt[:, 2], 0.2)
    nt = unit(nt)

    # ---- occlusion ----
    c = (np.stack(np.nonzero(have)[::-1], 1) + 0.5) / size
    ao = np.clip(sample(ao_small[..., None], c)[:, 0], 0, 1)
    ao = np.power(ao, 1.15)
    # the shadow painted into the old picture counts too: deeper than its surroundings = a crack
    ao = np.clip(ao * (1 + np.clip(local[have], -0.2, 0) * 1.5), 0.05, 1)

    # what the eye reads as form from the camera's distance: creases darker, worn outward edges lighter
    out = out * (1 - e[:, None]) * (0.62 + 0.38 * ao[:, None]) * (1 + 0.30 * ridge[:, None]) + out * e[:, None]
    times = times * ((1 - e) * (0.62 + 0.38 * ao) * (1 + 0.30 * ridge) + e)
    out = np.clip(out, 0, 0.96)
    smooth = np.clip(smooth + 0.08 * np.maximum(ridge, 0), 0, 0.85)
    part = None
    if light:
        part = (np.concatenate(H)[ti] * wc).sum(1, keepdims=True).astype(np.float32)  # fades out over the triangles at its border
        if not part.any():
            sys.exit(f"--lighten: nothing is held by a joint named like '{light[0]}'")
        out = np.clip(out * (1 + (light[1] - 1) * part) + light[2] * part, 0, 0.96)

    def full(v):
        f = np.zeros((size, size, v.shape[1]), np.float32)
        f[have] = v
        return fill(f, have)
    base = full(out)
    normal = full(nt)
    normal = unit(np.where(np.abs(normal).sum(-1, keepdims=True) > 0, normal, [0, 0, 1])) * 0.5 + 0.5
    orm = full(np.stack([ao, 1 - smooth, metal], 1))
    emis = full(np.concatenate([out * e[:, None], e[:, None]], 1))
    alpha = colour[:, 3]

    # hair, feathers, torn cloth: the holes painted into the old picture, sharpened so that they survive shrinking
    holes = float((alpha < 0.5).mean())
    if holes > 0.02 and not a.solid:
        base = np.concatenate([base, np.clip((full(alpha[:, None]) - 0.5) * 2 + 0.5, 0, 1)], -1)

    # ---- write ----
    if sharper and size > 2048:
        # the colour picture carries what the eye sees; relief and shine at half its side save two thirds of the memory
        normal = unit(half(normal) * 2 - 1) * 0.5 + 0.5
        orm, emis = half(orm), half(emis)
    pics = [("base", png(base)), ("normal", png(normal)), ("orm", png(orm))]
    glowing = float((e > 0.3).mean())
    if (e > 0.3).sum() > 12:
        pics.append(("glow", png(np.concatenate([emis[..., :3]], -1))))
        pics.append(("glowmask", png(np.repeat(emis[..., 3:4], 3, -1))))
    if a.keep:
        os.makedirs(a.keep, exist_ok=True)
        for n, b in pics:
            open(os.path.join(a.keep, n + ".png"), "wb").write(b)
        for n, c in enumerate(moved):
            open(os.path.join(a.keep, f"also_{n}.png"), "wb").write(png(full(c)))
        # by how much this step multiplied the old colour in every point, without the grey it added and without --lighten
        np.save(os.path.join(a.keep, "times.npy"), full(times[:, None].astype(np.float32))[::-1, :, 0].astype(np.float16))
        if light:
            open(os.path.join(a.keep, "lighten.png"), "wb").write(png(np.repeat(full(part), 3, -1)))
    j["images"], j["textures"] = [], []
    where = {}
    j["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}]
    for n, b in pics:
        if n == "glowmask":
            continue
        j["images"].append({"bufferView": g.add_view(b), "mimeType": "image/png", "name": n})
        j["textures"].append({"source": len(j["images"]) - 1, "sampler": 0})
        where[n] = len(j["textures"]) - 1
    names = [m.get("name") for m in j.get("materials", [])]
    mat = {"name": "surface", "doubleSided": True, "normalTexture": {"index": where["normal"]},
           "occlusionTexture": {"index": where["orm"]},
           "pbrMetallicRoughness": {"baseColorTexture": {"index": where["base"]}, "metallicRoughnessTexture": {"index": where["orm"]},
                                    "metallicFactor": 1.0, "roughnessFactor": 1.0}}
    if base.shape[-1] == 4:
        mat["alphaMode"], mat["alphaCutoff"] = "MASK", 0.5
    if "glow" in where:
        mat["emissiveTexture"] = {"index": where["glow"]}
        mat["emissiveFactor"] = [1, 1, 1]
    j["materials"] = [mat]
    at0 = 0
    for (p, n), vi in zip(prims, V):
        uvn = auv[at0:at0 + n].reshape(-1, 2)
        at0 += n
        key = np.concatenate([vi.reshape(-1, 1), np.round(uvn * 262144).astype(np.int64)], 1)
        _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
        src = vi.reshape(-1)[first]
        for name, acc in list(p["attributes"].items()):
            if name.startswith("TEXCOORD") or name.startswith("COLOR") or name == "TANGENT":
                del p["attributes"][name]
                continue
            v = g.acc(acc)[src]
            p["attributes"][name] = g.add_acc(v, "VEC%d" % v.shape[1], name == "POSITION")
            if g.j["accessors"][acc].get("normalized"):
                pass  # acc() already made floats of them
        uvo = np.stack([uvn[first][:, 0], 1 - uvn[first][:, 1]], 1).astype(np.float32)
        p["attributes"]["TEXCOORD_0"] = g.add_acc(uvo, "VEC2")
        p["indices"] = g.add_acc(back.reshape(-1).astype(np.uint32)[:, None], "SCALAR")
        p["material"] = 0
    info = {"version": SURFACE_VERSION, "size": size, "triangles": T, "islands": int(isl.max() + 1), "upscaled": sharper, "area": round(float(area3.sum()), 1),
            "points_per_old_point": round(typical * size, 2), "filled": round(float(have.mean()), 3),
            "overlap": round(float(twice), 4), "gamma": round(gamma, 3),
            "middle": [round(med * 255), round(float(np.percentile(out @ LUM, 55)) * 255)],
            "metal": round(float((metal > 0.5).mean()), 3), "smooth": [round(float(x), 2) for x in np.percentile(smooth, [10, 50, 90])],
            "ao": [round(float(x), 2) for x in np.percentile(ao, [10, 50, 90])], "glow": round(glowing, 4),
            "see_through": round(holes, 3),
            "shine_maps": [names[m] for m in shines if shines[m] is not None],
            "glow_maps": [names[m] for m in glows if glows[m] is not None and names[m] not in trims], "grey_glow_maps": trims,
            "no_rsh": [names[m] for m in notes if notes[m] != "ok" and m >= 0], "materials": len(names)}
    if light:
        info["lightened"] = round(float((part > 0.5).mean()), 4)
    j.setdefault("asset", {"version": "2.0"}).setdefault("extras", {})["surface"] = info
    g.save(a.out)
    print(json.dumps(info))


if __name__ == "__main__":
    main()
