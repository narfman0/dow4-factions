#!/usr/bin/env python3
"""The pictures that let a pack model take its player's army painter colours: <out>/<model>.paint beside the .tyrm.

    paint_maps.py <finished.glb> <zones.png> <out.paint> [--zones-glb] [--grey 118]

finished.glb  the model the .tyrm is built from (one material, tools/remake or tools/surface_glb.py)
zones.png     red/green/blue = primary/secondary/tertiary, in that model's texture layout (tools/paint_zones.py).
              With --zones-glb it is a GLB instead: the same unit converted with a team colour file that says primary
              255,0,0, secondary 0,255,0, trim 0,0,255 and black for the rest, put through tools/surface_glb.py.
              What looks the same in both conversions is no team colour (a blue window) and stays as it is.

The game's own building shader paints a neutral grey picture by three colours. So a zone's colour is taken out here and
its light and shadow stay: grey = --grey (the middle of the game's own pictures under paint) x how bright the point is
against the middle of its zone.

File: gzip of "PANT", u32 count, then per picture: u16 name length, name, u32 length, DXT1 picture with its smaller
sizes. Names: albedo, army, metal, smooth, occlusion, and glow when the model shines.
"""
import argparse
import gzip
import io
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb2tyrm import dds  # noqa: E402
from surface_glb import Glb  # noqa: E402

LUM = np.array([.2126, .7152, .0722], np.float32)


def pictures(path):
    g = Glb(path)
    if len(g.j["materials"]) != 1:
        sys.exit(f"{path}: {len(g.j['materials'])} materials, one is needed")
    m = g.j["materials"][0]
    p, r = m["pbrMetallicRoughness"], {}
    for k, t in (("base", p.get("baseColorTexture")), ("orm", p.get("metallicRoughnessTexture")), ("glow", m.get("emissiveTexture"))):
        if t:
            v = g.j["bufferViews"][g.j["images"][g.j["textures"][t["index"]]["source"]]["bufferView"]]
            o = v.get("byteOffset", 0)
            r[k] = np.asarray(Image.open(io.BytesIO(bytes(g.bin[o:o + v["byteLength"]]))).convert("RGB")).astype(np.float32) / 255
    return r


def lin(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def enc(a): return np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 0, None) ** (1 / 2.4) - .055)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("glb"); ap.add_argument("zones"); ap.add_argument("out")
    ap.add_argument("--zones-glb", action="store_true")
    ap.add_argument("--grey", type=float, default=118)
    a = ap.parse_args()
    pic = pictures(a.glb)
    base = pic["base"]
    if a.zones_glb:
        z = pictures(a.zones)["base"]
        top, low = z.max(-1), z.min(-1)
        pure = np.clip((top - low) / np.maximum(top, .02) * 1.6 - .5, 0, 1)
        moved = np.clip(np.abs(z - base).max(-1) / np.maximum(top, .05) * 4 - .8, 0, 1)
        w = np.zeros_like(z)
        np.put_along_axis(w, z.argmax(-1)[..., None], (pure * moved)[..., None], -1)
    else:
        im = Image.open(a.zones).convert("RGB")
        if im.size != base.shape[1::-1]:
            im = im.resize(base.shape[1::-1], Image.BILINEAR)
        w = np.asarray(im).astype(np.float32) / 255
    L = lin(base) @ LUM
    grey, out, said = float(lin(np.float32(a.grey / 255))), lin(base), {}
    cover = w.sum(-1, keepdims=True).clip(0, 1)
    painted = np.zeros_like(out)
    for i, n in enumerate(("primary", "secondary", "tertiary")):
        on = w[..., i] > .8
        if not on.any():
            continue
        mid = max(float(np.median(L[on])), .004)
        said[n] = {"share": round(float(on.mean()), 3), "colour": (np.median(base[on], 0) * 255).round().astype(int).tolist()}
        painted += w[..., i:i + 1] * (grey * np.clip(L / mid, 0, 3.2))[..., None]
    out = out * (1 - cover) + painted
    u8 = lambda x: Image.fromarray(np.clip(np.round(x * 255), 0, 255).astype(np.uint8), "RGB")
    three = lambda x: u8(np.repeat(x[..., None], 3, -1))
    files = {"albedo": u8(enc(out)), "army": u8(w), "metal": three(pic["orm"][..., 2]), "smooth": three(1 - pic["orm"][..., 1]),
             "occlusion": three(pic["orm"][..., 0])}
    if "glow" in pic and pic["glow"].max() > .02:
        files["glow"] = u8(pic["glow"])
    f = io.BytesIO()
    f.write(b"PANT" + struct.pack("<I", len(files)))
    for n, im in files.items():
        o = io.BytesIO(); im.save(o, "PNG")
        b = dds(o.getvalue(), False)
        f.write(struct.pack("<H", len(n)) + n.encode() + struct.pack("<I", len(b)) + b)
    with gzip.open(a.out, "wb", 6) as g:
        g.write(f.getvalue())
    print(json.dumps({"out": a.out, "size": base.shape[0], "MB": round(os.path.getsize(a.out) / 1e6, 1), "zones": said, "pictures": list(files)}))


if __name__ == "__main__":
    main()
