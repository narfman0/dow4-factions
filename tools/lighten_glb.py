#!/usr/bin/env python3
"""Make a part of a finished model lighter in its colour picture, so that the game camera makes it out.

    lighten_glb.py <model.glb> <joints:times:plus>        changes the GLB in place, once

Every triangle whose three corners are held by a joint with a name the pattern `joints` finds: its colours times `times`, plus `plus`
of 255. "head:1.5:12" in the "lighten" of a model in tools/battlesector.json or tools/dow2.json does it for a stand-in; a pack's own models
have the same thing as "surface": {"lighten": ...} in pack/sources.json (tools/surface_glb.py). Points of the picture that other
triangles use as well keep their colour. Needs numpy and Pillow.
"""
import io
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from surface_glb import Glb, named  # noqa: E402


def lighten(path, spec):
    """-> share of the pictures that became lighter, per material name"""
    want, times, plus = spec.rsplit(":", 2)
    g = Glb(path)
    j = g.j
    if "lightened" in (j["asset"].get("extras") or {}):
        raise ValueError("this model was made lighter already")
    on, off = {}, {}
    for n in j["nodes"]:
        for p in j["meshes"][n["mesh"]]["primitives"] if "mesh" in n else []:
            t = (j["materials"][p["material"]] if "material" in p else {}).get("pbrMetallicRoughness", {}).get("baseColorTexture")
            if t is None:
                continue
            image = j["textures"][t["index"]]["source"]
            uv = g.acc(p["attributes"]["TEXCOORD_0"]).astype(np.float64)
            tri = g.acc(p["indices"]).reshape(-1, 3).astype(np.int64)
            hit = named(g, j, n, p, want)[tri].min(1) > 0
            on.setdefault(image, []).append(uv[tri[hit]])
            off.setdefault(image, []).append(uv[tri[~hit]])
    done = {}
    for image in on:
        v = j["images"][image]["bufferView"]
        im = Image.open(io.BytesIO(bytes(g.view(v)))).convert("RGBA")

        def drawn(tris):
            m = Image.new("L", im.size, 0)
            d = ImageDraw.Draw(m)
            for t in np.concatenate(tris):
                t = t - np.floor(t.mean(0))  # a picture that repeats
                d.polygon([(x * im.size[0], y * im.size[1]) for x, y in t], fill=255)
            return m
        part = drawn(on[image])
        if part.getbbox() is None:
            continue
        rest = np.asarray(drawn(off[image])) > 0
        soft = np.asarray(part.filter(ImageFilter.MaxFilter(5)), np.float32) / 255 * ~(rest & (np.asarray(part) == 0))
        a = np.asarray(im, np.float32).copy()
        a[..., :3] = np.clip(a[..., :3] * (1 + (float(times) - 1) * soft[..., None]) + float(plus) * soft[..., None], 0, 245)
        f = io.BytesIO()
        Image.fromarray(a.astype(np.uint8), "RGBA").save(f, "PNG", compress_level=6)
        j["images"][image].update(bufferView=g.add_view(f.getvalue()), mimeType="image/png")
        done[j["images"][image].get("name", str(image))] = round(float((soft > 0).mean()), 3)
    if not done:
        raise ValueError(f"no triangle is held by a joint named like '{want}'")
    j["asset"].setdefault("extras", {})["lightened"] = spec
    g.save(path)
    return done


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    print(json.dumps(lighten(sys.argv[1], sys.argv[2])))
