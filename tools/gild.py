#!/usr/bin/env python3
"""Turn the bare steel of converted models into gold (or another metal), for an army whose armour the source paints grey.

    gild.py <pack repo> [model ...]

A model of pack/sources.json with "gild" gets it: true, or {"dark": [r,g,b], "mid": [r,g,b], "light": [r,g,b],
"below": 0.24, "amount": 1.0}. Every point of its colour pictures (out/glb/<model>.glb) whose saturation is under "below" is
moved onto the ramp dark - mid - light by its own brightness, so dirt, edges and engraving stay. Colours (cloth, seals, skin,
team colour) are left alone. Top-level "gild" is the default for the entries that say true.

Runs between the conversion and the surface step (tools/pack_convert.sh). A GLB that was done says so in asset.extras, so a
second run leaves it.
"""
import io
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from remake_colours import jsonc, read_glb, write_glb  # noqa: E402

GOLD = {"dark": [38, 22, 8], "mid": [156, 104, 34], "light": [244, 208, 122], "below": 0.24, "amount": 1.0}


def gild(rgb, o):
    """rgb: float array 0..1, sRGB."""
    hi, lo = rgb.max(-1), rgb.min(-1)
    sat = (hi - lo) / np.maximum(hi, 1e-3)
    y = rgb @ np.array([.2126, .7152, .0722], np.float32)
    d, m, l = (np.array(o[k], np.float32) / 255 for k in ("dark", "mid", "light"))
    t = np.clip(y / .9, 0, 1)[..., None]
    ramp = np.where(t < .45, d * (y[..., None] / .06).clip(0, 1) + (m - d) * (t / .45), m + (l - m) * ((t - .45) / .55))
    k = np.clip((o["below"] + .06 - sat) / .06, 0, 1) * np.clip(y / .05, 0, 1) * o["amount"]
    return rgb + (ramp - rgb) * k[..., None]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    repo, only = os.path.abspath(os.path.expanduser(sys.argv[1])), set(sys.argv[2:])
    src = jsonc(os.path.join(repo, "pack", "sources.json"))
    for name, spec in src["models"].items():
        g = spec.get("gild")
        path = os.path.join(repo, "out", "glb", name + ".glb")
        if not g or (only and name not in only) or not os.path.exists(path):
            continue
        o = dict(GOLD, **(src.get("gild") or {}), **(g if isinstance(g, dict) else {}))
        doc, blob = read_glb(path)
        if doc["asset"].get("extras", {}).get("gild") == o:
            continue
        if "gild" in doc["asset"].get("extras", {}):
            print(f"{name}: done with other values, convert it again (FORCE=1) to change them")
            continue
        use = {doc["textures"][m["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]
               for m in doc.get("materials", []) if "baseColorTexture" in m.get("pbrMetallicRoughness", {})}
        new = {}
        for i in use:
            v = doc["bufferViews"][doc["images"][i]["bufferView"]]
            s = v.get("byteOffset", 0)
            im = Image.open(io.BytesIO(blob[s:s + v["byteLength"]]))
            alpha = im.getchannel("A") if "A" in im.getbands() else None
            a = gild(np.asarray(im.convert("RGB"), np.float32) / 255, o)
            out = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
            if alpha is not None:
                out.putalpha(alpha)
            b = io.BytesIO()
            out.save(b, "PNG", compress_level=4)
            new[doc["images"][i]["bufferView"]] = b.getvalue()
            doc["images"][i]["mimeType"] = "image/png"
        parts, at = [], 0
        for k, v in enumerate(doc["bufferViews"]):
            s = v.get("byteOffset", 0)
            d = new.get(k, blob[s:s + v["byteLength"]])
            pad = -at % 4
            parts.append(b"\0" * pad + d)
            v["byteOffset"], v["byteLength"] = at + pad, len(d)
            at += pad + len(d)
        doc["buffers"] = [{"byteLength": at}]
        doc["asset"].setdefault("extras", {})["gild"] = o
        write_glb(path, doc, b"".join(parts))
        print(f"{name}: {len(use)} pictures gilded")


if __name__ == "__main__":
    main()
