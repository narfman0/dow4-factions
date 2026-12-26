#!/usr/bin/env python3
"""Upscale the old colour pictures (mostly 512 px) before tools/surface_glb.py moves them into the new layout.

    upscale.py --setup                     fetch the upscaler into ~/.cache/upscale (or UPSCALER=<folder>)
    upscale.py <in.glb> [more.glb ...]     fill the cache for these models (tools/pack_surface.py does this itself)

Real-ESRGAN (BSD-3, github.com/xinntao/Real-ESRGAN), the ncnn/Vulkan program: any graphics card with Vulkan, about
2 seconds for a 512 px picture on an RX 5700 XT. Works on the OLD pictures, not on the finished ones: there the parts
still lie together as they were painted, in the new layout they are scattered in small pieces.

The result is kept at twice the source's side (four times below 512 px). Its colours are pulled back to the source's:
the program shifts broad tones a little, and the pack colours must stay what they are. Cache: UPSCALE_CACHE, default
~/.cache/upscale/out, one PNG per different picture.
"""
import hashlib
import os
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

import numpy as np
from PIL import Image

HOME = os.path.expanduser(os.environ.get("UPSCALER", "~/.cache/upscale"))
CACHE = os.path.expanduser(os.environ.get("UPSCALE_CACHE", os.path.join(HOME, "out")))
EXE = os.path.join(HOME, "realesrgan-ncnn-vulkan")
MODEL = os.environ.get("UPSCALE_MODEL", "realesrgan-x4plus")
URL = ("https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/"
       "realesrgan-ncnn-vulkan-20220424-ubuntu.zip")
PAD = 16  # the pictures repeat: the edge is worked on with its neighbour from the other side


def available():
    return os.path.exists(EXE)


def setup():
    os.makedirs(HOME, exist_ok=True)
    z = os.path.join(HOME, "r.zip")
    urllib.request.urlretrieve(URL, z)
    with zipfile.ZipFile(z) as f:
        f.extractall(HOME)
    os.chmod(EXE, 0o755)
    print("ready:", EXE)


def path_for(im):
    im = im.convert("RGBA")
    key = hashlib.md5(repr((im.size, MODEL)).encode() + im.tobytes()).hexdigest()
    return os.path.join(CACHE, key + ".png")


def worth(im):
    return min(im.size) >= 32 and max(im.size) <= 2048


def low(a, r):
    """Broad tones of (h, w, 3): shrunk by r, and back to the size asked for."""
    return Image.fromarray(a).resize((max(1, a.shape[1] // r), max(1, a.shape[0] // r)), Image.BOX)


def finish(src, big):
    """src RGBA picture, big = the program's output for the padded one -> RGBA picture, colours as in the source."""
    w, h = src.size
    big = big.convert("RGB").crop((PAD * 4, PAD * 4, (PAD + w) * 4, (PAD + h) * 4))
    f = 4 if max(w, h) < 512 else 2
    size = (w * f, h * f)
    if f != 4:
        big = big.resize(size, Image.LANCZOS)
    a, s = np.asarray(big), np.asarray(src.convert("RGB"))
    fix = np.asarray(low(s, 8).resize(size, Image.BICUBIC), np.float32) - np.asarray(low(a, 8 * f).resize(size, Image.BICUBIC), np.float32)
    out = np.clip(a.astype(np.float32) + fix + 0.5, 0, 255).astype(np.uint8)
    alpha = np.asarray(src.getchannel("A").resize(size, Image.BICUBIC))
    return Image.fromarray(np.dstack([out, alpha]), "RGBA")


def fill(pictures):
    """Makes what is missing in the cache. -> how many were made"""
    os.makedirs(CACHE, exist_ok=True)
    todo = {}
    for im in pictures:
        p = path_for(im)
        if worth(im) and not os.path.exists(p):
            todo[p] = im.convert("RGBA")
    if not todo:
        return 0
    if not available():
        raise RuntimeError(f"no upscaler at {EXE}: run tools/upscale.py --setup")
    with tempfile.TemporaryDirectory(prefix="upscale_", dir=CACHE) as tmp:
        a, b = os.path.join(tmp, "in"), os.path.join(tmp, "out")
        os.makedirs(a)
        os.makedirs(b)
        for p, im in todo.items():
            rgb = np.pad(np.asarray(im.convert("RGB")), ((PAD, PAD), (PAD, PAD), (0, 0)), mode="wrap")
            Image.fromarray(rgb).save(os.path.join(a, os.path.basename(p)))
        r = subprocess.run([EXE, "-i", a, "-o", b, "-m", os.path.join(HOME, "models"), "-n", MODEL, "-s", "4",
                            "-g", os.environ.get("UPSCALE_GPU", "0")], capture_output=True, text=True)
        for p, im in todo.items():
            q = os.path.join(b, os.path.basename(p))
            if not os.path.exists(q):
                raise RuntimeError("the upscaler made no picture: " + r.stderr.strip()[-300:])
            done = finish(im, Image.open(q))
            done.save(p + ".part", "PNG", compress_level=3)
            os.replace(p + ".part", p)
    return len(todo)


def pictures_of(glb):
    """The colour pictures of a converted model."""
    import surface_glb
    g = surface_glb.Glb(glb)
    for m in g.j.get("materials", []):
        t = m.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        if t is not None:
            yield g.picture(t["index"])


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    if sys.argv[1] == "--setup":
        setup()
    else:
        print("made", fill([im for f in sys.argv[1:] for im in pictures_of(f)]))
