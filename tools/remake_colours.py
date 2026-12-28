#!/usr/bin/env python3
"""Give a pack another pack's remade buildings, in its own army colours.

    remake_colours.py <from pack repo> <to pack repo> [model ...]

For packs that share a race's buildings (the Chaos legions take those of dow4-chaos). For every remake named in
<from>/out/remake/accepted.txt it writes <to>/out/remake/<model>/ (the .glb with a new colour picture, report.json,
a link to the .blend, which tools/pack_paint.py needs) and lists the model in <to>/out/remake/accepted.txt.

The colour is moved the way the plugin moves it in the game (plugin/Paint.cs): with F the colour picture and the
shares picture packed in <from>/out/models/<model>.paint (out/paint/<model>.jpg is only a preview strip), as sRGB 0..1,
    F + red * (primary - primary0) + green * (secondary - secondary0) + blue * (trim - trim0)
where 0 is the first scheme of <from>/pack/schemes.json and the others are the first scheme of <to>; the light end is
pulled in as in tools/pack_paint.py (knee).
"""
import gzip
import io
import json
import os
import re
import shutil
import struct
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack_paint import knee  # noqa: E402


def jsonc(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path, encoding="utf-8").read(), flags=re.M))


def read_glb(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[20 + n + 8:]


def write_glb(path, doc, blob):
    j = json.dumps(doc, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    blob += b"\0" * (-len(blob) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j) + 8 + len(blob)))
        f.write(struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def shares_of(path):
    """The shares picture of a .paint file: gzip of "PNT2", length, DDS with the bottom row first."""
    b = gzip.open(path).read()
    if b[:4] != b"PNT2":
        raise ValueError("not a paint file of this version")
    return Image.open(io.BytesIO(b[8:])).convert("RGB").transpose(Image.FLIP_TOP_BOTTOM)


def recolour(doc, blob, shares, delta):
    """The GLB with every base colour picture moved; other pictures and the mesh stay byte for byte."""
    images = set()
    for m in doc.get("materials", []):
        t = m.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        if t is not None:
            images.add(doc["textures"][t["index"]]["source"])
    if not images:
        raise ValueError("no colour picture")
    new = {}
    for i in images:
        v = doc["bufferViews"][doc["images"][i]["bufferView"]]
        o = v.get("byteOffset", 0)
        im = Image.open(io.BytesIO(blob[o:o + v["byteLength"]]))
        alpha = im.getchannel("A") if "A" in im.getbands() else None
        f = np.asarray(im.convert("RGB"), np.float32) / 255
        s = np.asarray(shares.convert("RGB").resize(im.size, Image.BILINEAR), np.float32) / 255
        out = Image.fromarray((np.clip(knee(f + s @ delta, f), 0, 1) * 255 + .5).astype(np.uint8))
        if alpha is not None:
            out.putalpha(alpha)
        buf = io.BytesIO()
        out.save(buf, "PNG", compress_level=4)
        new[doc["images"][i]["bufferView"]] = buf.getvalue()
        doc["images"][i]["mimeType"] = "image/png"
    parts, at = [], 0
    for k, v in enumerate(doc["bufferViews"]):
        o = v.get("byteOffset", 0)
        d = new.get(k, blob[o:o + v["byteLength"]])
        pad = -at % 4
        parts.append(b"\0" * pad + d)
        v["byteOffset"], v["byteLength"] = at + pad, len(d)
        at += pad + len(d)
    doc["buffers"] = [{"byteLength": at}]
    return doc, b"".join(parts)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    src, dst = (os.path.abspath(os.path.expanduser(a)) for a in sys.argv[1:3])
    a, b = (jsonc(os.path.join(r, "pack", "schemes.json"))[0] for r in (src, dst))
    delta = np.array([[(b[k][c] - a[k][c]) / 255 for c in range(3)] for k in ("primary", "secondary", "trim")], np.float32)
    names = [x.split("#")[0].strip() for x in open(os.path.join(src, "out", "remake", "accepted.txt"), encoding="utf-8")]
    names = [n for n in names if n and (len(sys.argv) == 3 or n in sys.argv[3:])]
    done, bad = [], 0
    for n in names:
        sd, dd = (os.path.join(r, "out", "remake", n) for r in (src, dst))
        try:
            shares = shares_of(os.path.join(src, "out", "models", n + ".paint"))
            doc, blob = recolour(*read_glb(os.path.join(sd, n + ".glb")), shares, delta)
            os.makedirs(dd, exist_ok=True)
            write_glb(os.path.join(dd, n + ".glb"), doc, blob)
            shutil.copyfile(os.path.join(sd, "report.json"), os.path.join(dd, "report.json"))
            link = os.path.join(dd, n + ".blend")
            if os.path.lexists(link):
                os.remove(link)
            os.symlink(os.path.join(sd, n + ".blend"), link)
            done.append(n)
        except (OSError, ValueError, KeyError) as e:
            bad += 1
            print(f"{n}: {e}")
    path = os.path.join(dst, "out", "remake", "accepted.txt")
    have = [x.strip() for x in open(path)] if os.path.exists(path) else [f"# recoloured from {os.path.basename(src)} by tools/remake_colours.py"]
    with open(path, "w") as f:
        f.write("\n".join(have + [n for n in done if n not in have]) + "\n")
    print(f"{os.path.basename(dst)}: {len(done)} remade buildings in the colours of {b['name']}, {bad} failed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
