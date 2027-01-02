#!/usr/bin/python3
"""Masonry one can see: the core of a building stands right behind its finished walls, so the bake (ambient occlusion) turns it black, and while the building goes up one looks at a black slab.

    tools/remake/addstages_light.py <model.glb> ...          env SHOW=1: only say what it would touch

What nobody can see of the finished building (looked at from 43 sides) and what the bake made dark gets rough stone in courses and the light of the open air; everything one can see stays as it
was, to the texel. Parts that shine are left alone. Done once for a file (asset.extras.masonry). addstages_install.py calls it before the model is packed."""
import io
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

STONE, JOINT, COURSE, BLOCK = (118, 106, 90), .58, .034, .075       # colour, darkness of the joints, height and length of a block as parts of the building's height
DARK = (.55, .25)                                                  # occlusion: above the first nothing is done, below the second all of it


def seen(P, F, at, normal, cells=640):
    """For points on the surface (at, normal): is the point seen from any side? Depth pictures of the building, painted with points as dense as their cells."""
    lo, hi = P.min(0), P.max(0)
    c = float((hi - lo).max()) / cells
    pts = []
    for f in F:
        q = P[f]
        e = np.linalg.norm(q - np.roll(q, -1, 0), axis=1)
        k = int(e.argmax())
        a, b, t = q[k], q[(k + 1) % 3], q[(k + 2) % 3]
        L = float(e[k])
        if L < 1e-9:
            continue
        h = float(np.linalg.norm(np.cross(b - a, t - a))) / L
        u, v = np.linspace(0, 1, int(L / c * 1.6) + 2, dtype=np.float32), np.linspace(0, 1, int(h / c * 1.6) + 2, dtype=np.float32)[:, None, None]
        pts.append(((1 - v) * (a + u[None, :, None] * (b - a)) + v * t).reshape(-1, 3))
    pts = np.concatenate(pts).astype(np.float32)
    out = np.zeros(len(at), bool)
    sides = [(el, az) for el, n in ((12, 10), (32, 12), (50, 12), (70, 8)) for az in np.arange(n) * 360 / n + el] + [(89, 0)]
    for el, az in sides:
        el, az = np.radians(el), np.radians(az)
        d = np.array([np.cos(el) * np.sin(az), np.sin(el), np.cos(el) * np.cos(az)], np.float32)          # towards the eye
        x = np.cross([0, 1, 0], d); x /= np.linalg.norm(x); y = np.cross(d, x)
        todo = np.nonzero(~out & (normal @ d > .3))[0]
        if not len(todo):
            continue
        A, o = np.stack([x, y]).astype(np.float32), pts @ np.stack([x, y]).T.astype(np.float32)
        m = o.min(0) - c
        g = ((o - m) / c).astype(np.int32)
        w = int(g[:, 0].max()) + 3
        z = np.full(w * (int(g[:, 1].max()) + 3), -1e9, np.float32)
        np.maximum.at(z, g[:, 1] * w + g[:, 0], pts @ d)
        g = np.clip(((at[todo] @ A.T - m) / c).astype(np.int32), 0, None)
        out[todo] = at[todo] @ d > z[np.minimum(g[:, 1] * w + g[:, 0], len(z) - 1)] - 3.2 * c
    return out


def light(path, show=False):
    b = open(path, "rb").read()
    n, = struct.unpack_from("<I", b, 12)
    g, blob = json.loads(b[20:20 + n]), b[28 + n:]
    if "masonry" in g["asset"].get("extras", {}):
        return "done before"
    size = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}

    def values(i):
        a = g["accessors"][i]
        v, w = g["bufferViews"][a["bufferView"]], {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        return np.frombuffer(blob, size[a["componentType"]], a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, w)

    p = g["meshes"][0]["primitives"][0]
    mat = g["materials"][p["material"]]
    image = lambda t: g["textures"][t["index"]]["source"]

    def picture(k):
        v = g["bufferViews"][g["images"][k]["bufferView"]]
        s = v.get("byteOffset", 0)
        return np.asarray(Image.open(io.BytesIO(blob[s:s + v["byteLength"]])).convert("RGB")).copy()
    kb = image(mat["pbrMetallicRoughness"]["baseColorTexture"])
    ko = image(mat.get("occlusionTexture") or mat["pbrMetallicRoughness"]["metallicRoughnessTexture"])
    base, orm = picture(kb), picture(ko)
    glow = picture(image(mat["emissiveTexture"])).max(-1) if mat.get("emissiveTexture") else None
    P, N, UV, F = values(p["attributes"]["POSITION"]), values(p["attributes"]["NORMAL"]), values(p["attributes"]["TEXCOORD_0"]), values(p["indices"]).reshape(-1, 3)
    H, W = orm.shape[:2]
    occ = orm[..., 0] / 255.0
    tall = float(np.ptp(P[:, 1])) or 1
    place, face, who = np.zeros((H, W, 3), np.float32), np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.uint8)       # who: 1 = a little over an edge, 2 = on a face
    rng = np.random.default_rng(5).random((97, 89))
    for f in F:
        q = UV[f] * (W, H) - .5
        lo, hi = np.floor(q.min(0)).astype(int) - 2, np.ceil(q.max(0)).astype(int) + 3
        x, y = np.meshgrid(np.arange(max(lo[0], 0), min(hi[0], W)), np.arange(max(lo[1], 0), min(hi[1], H)))
        d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
        if abs(d) < 1e-6 or not x.size:
            continue
        v = ((x - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (y - q[0, 1])) / d
        w = ((q[1, 0] - q[0, 0]) * (y - q[0, 1]) - (x - q[0, 0]) * (q[1, 1] - q[0, 1])) / d
        u = 1 - v - w
        In = (u >= -1e-3) & (v >= -1e-3) & (w >= -1e-3)
        if not In.any():
            In = np.minimum(np.minimum(u, v), w) == np.minimum(np.minimum(u, v), w).max()
        near = np.minimum(np.minimum(u, v), w) * np.sqrt(abs(d)) > -1.6          # a little over the edge, for the smaller copies of the picture
        k = np.where(In, 2, 1)[near]
        x, y, u, v, w = (i[near] for i in (x, y, u, v, w))
        free = who[y, x] < k
        x, y, u, v, w, k = (i[free] for i in (x, y, u, v, w, k))
        place[y, x] = u[:, None] * P[f[0]] + v[:, None] * P[f[1]] + w[:, None] * P[f[2]]
        m = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])
        face[y, x] = m / max(np.linalg.norm(m), 1e-12)
        who[y, x] = k
    y, x = np.nonzero((who > 0) & (occ < DARK[0]) & (glow < 60 if glow is not None else True))
    at, m = place[y, x], face[y, x]
    vis = np.zeros((H, W), bool)
    vis[y, x] = seen(P, F, at, m)
    for _ in range(2):                                                            # and two texels round what is seen
        v = vis.copy()
        v[1:] |= vis[:-1]; v[:-1] |= vis[1:]; v[:, 1:] |= vis[:, :-1]; v[:, :-1] |= vis[:, 1:]
        vis = v
    hid = ~vis[y, x]
    y, x, at, m = y[hid], x[hid], at[hid] / tall, np.abs(m[hid])
    flat = m[:, 1] > .7                                                           # a floor or top: slabs
    r = np.where(flat, at[:, 2] / BLOCK, at[:, 1] / COURSE)
    s = np.where(flat | (m[:, 2] > m[:, 0]), at[:, 0], at[:, 2]) / BLOCK
    row = np.floor(r).astype(int)
    s = s + .5 * (row % 2)
    col = np.floor(s).astype(int)
    edge = np.minimum(np.minimum(r - row, 1 - r + row) * COURSE, np.minimum(s - col, 1 - s + col) * BLOCK)
    t = (.78 + .34 * rng[row % 97, col % 89]) * (.94 + .12 * rng[(y * 7 + x) % 97, (x * 5 + y) % 89]) * np.where(edge < .0016, JOINT, 1)
    k = np.clip((DARK[0] - occ[y, x]) / (DARK[0] - DARK[1]), 0, 1)[:, None]
    base[y, x] = base[y, x] * (1 - k) + np.clip(np.array(STONE) * t[:, None], 0, 255) * k
    orm[y, x, :2] = orm[y, x, :2] * (1 - k) + np.array([215, 205]) * k
    told = f"{len(y) / (who == 2).sum():.0%} of the surface"
    if show:
        return told
    new = {g["images"][k]["bufferView"]: a for k, a in ((kb, base), (ko, orm))}
    parts, at = [], 0
    for i, v in enumerate(g["bufferViews"]):
        s = v.get("byteOffset", 0)
        d = blob[s:s + v["byteLength"]]
        if i in new:
            o = io.BytesIO()
            Image.fromarray(new[i]).save(o, "PNG", compress_level=4)
            d = o.getvalue()
        pad = -at % 4
        parts.append(b"\0" * pad + d)
        v["byteOffset"], v["byteLength"] = at + pad, len(d)
        at += pad + len(d)
    for k in (kb, ko):
        g["images"][k]["mimeType"] = "image/png"
    out = b"".join(parts) + b"\0" * (-at % 4)
    g["buffers"] = [{"byteLength": len(out)}]
    g["asset"].setdefault("extras", {})["masonry"] = 1
    j = json.dumps(g, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    with open(path + ".tmp", "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(out)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(out), b"BIN\0") + out)
    os.replace(path + ".tmp", path)
    return told


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(os.path.basename(p), light(p, bool(os.environ.get("SHOW"))), flush=True)
