#!/usr/bin/env python3
"""Draws a pack's own icons into pack/icons/. Everything is original work: small sculpts (scene.py, rendered by Blender) and
flat signs drawn here, put on a ground that says what kind of icon it is.

    /usr/bin/python3 tools/icons/draw_icons.py <pack repo> [name ...] [--out DIR]

Reads pack/icons.json: "palette" (the pack's colours) and "draw": {picture name: {"style", "subject", ...}}. Styles:

    cut      weapon, squad or point upgrade: the subject alone, no ground; "wide" = 2:1; "steps" = 1-3 marks for its stage
    passive  a commander's lasting bonus: the subject in a hexagon
    strat    stratagem: the subject before a burning sky ("sky": hue pair of its own, "streak": falling)
    sign     research: a worn flat sign on the pack's skin; drawn once here for all packs, coloured by the palette

200 x 200 (wide 400 x 200), twice the game's own icons. Blender: env BLENDER, default the system's.
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from curve import spline  # noqa: E402

S = 400  # drawn at twice the size kept


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def noise(w, h, cells, seed, octaves=4):
    """Smooth noise, 0..1."""
    r = np.random.default_rng(seed)
    out, amp = np.zeros((h, w)), 1.0
    for o in range(octaves):
        n = cells * 2 ** o
        g = Image.fromarray((r.random((n * h // w + 2, n + 2)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)
        out += np.asarray(g, float) / 255 * amp
        amp *= 0.55
    out -= out.min()
    return out / out.max()


def ramp(v, *colours):
    """0..1 -> a run of colours."""
    v = np.clip(v, 0, 1) * (len(colours) - 1)
    k = np.minimum(v.astype(int), len(colours) - 2)
    c = np.array([rgb(x) for x in colours])
    f = (v - k)[..., None]
    return c[k] * (1 - f) + c[k + 1] * f


def grid(w=S, h=S):
    y, x = np.mgrid[0:h, 0:w]
    return (x - w / 2) / (h / 2), (y - h / 2) / (h / 2)


def picture(a, alpha=None):
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGB").convert("RGBA")
    if alpha is not None:
        im.putalpha(Image.fromarray((np.clip(alpha, 0, 1) * 255).astype("uint8")))
    return im


def crisp(im):
    """More local contrast: what survives at 48 pixels."""
    a = im.getchannel("A")
    c = im.convert("RGB").filter(ImageFilter.UnsharpMask(14, 70, 0)).filter(ImageFilter.UnsharpMask(3, 60, 0))
    c.putalpha(a)
    return c


def behind(im, grow, blur, colour, strength):
    """A soft or hard shape of the subject's outline to put under it."""
    a = im.getchannel("A")
    if grow:
        a = a.filter(ImageFilter.MaxFilter(grow * 2 + 1))
    if blur:
        a = a.filter(ImageFilter.GaussianBlur(blur))
    a = a.point(lambda v: min(255, int(v * strength)))
    out = Image.new("RGBA", im.size, tuple(int(x) for x in rgb(colour)) + (0,))
    out.putalpha(a)
    return out


def stack(*layers):
    out = Image.new("RGBA", layers[0].size)
    for x in layers:
        out.alpha_composite(x)
    return out


def sized(im, share, dx=0, dy=0, wide=False):
    """The subject cropped, scaled until one side fills this share of the picture, then centred."""
    c = im.crop(im.getbbox())
    w, h = S * 2 if wide else S, S
    k = min(share * w / c.width, share * h / c.height)
    c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS)
    out = Image.new("RGBA", (w, h))
    out.paste(c, ((w - c.width) // 2 + round(dx * w), (h - c.height) // 2 + round(dy * h)))
    return out


def marks(size, steps, pal):
    """One to three chevrons in the top right corner: the stage."""
    im = Image.new("RGBA", size)
    d = ImageDraw.Draw(im)
    w, h, t = 88, 40, 30
    x = size[0] - w - 10
    for i in range(steps):
        y = 10 + i * 64
        d.polygon([(x, y + h), (x + w / 2, y), (x + w, y + h), (x + w, y + h + t), (x + w / 2, y + t), (x, y + h + t)], fill=tuple(int(v) for v in rgb(pal["mark"])) + (255,))
    return stack(behind(im, 7, 0, "#08060a", 1), im)


def cut(sub, spec, pal):
    im = crisp(sub)
    steps = spec.get("steps", 0)
    im = sized(im, 0.80 if steps else 0.94, -0.09 if steps else 0, 0.07 if steps else 0, spec.get("wide", False))
    out = stack(behind(im, 6, 5, "#000000", 0.8), behind(im, 3, 0, "#0a070c", 1), im)
    return stack(out, marks(im.size, steps, pal)) if steps else out


def glow(x, y, cx, cy, size):
    return np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / size ** 2)


def edge(im):
    """Darker towards the rim, and a thin line round it."""
    x, y = grid()
    d = np.maximum(abs(x), abs(y))
    a = np.asarray(im.convert("RGB"), float) * (1 - 0.65 * np.clip((d - 0.62) / 0.38, 0, 1) ** 1.6)[..., None]
    return picture(a)


def passive(sub, spec, pal):
    x, y = grid()
    hexa = np.maximum(abs(x) * 0.866 + abs(y) * 0.5, abs(y))
    n = noise(S, S, 5, 11)
    back = ramp(0.55 * glow(x, y, 0, 0.1, 0.9) + 0.35 * n, *pal["calm"])
    outside = ramp(0.30 * n + 0.05, *pal["calm"])
    a = np.where((hexa < 0.90)[..., None], back, outside * 0.55)
    line = np.exp(-((hexa - 0.90) / 0.028) ** 2)
    a = a + (rgb(pal["calm"][-1]) - a) * (0.85 * line * (0.75 + 0.25 * n))[..., None]
    im = sized(crisp(sub), 0.86)
    return stack(edge(picture(a)), behind(im, 4, 14, pal["calm"][-1], 0.55), behind(im, 3, 2, "#050406", 1), im)


def strat(sub, spec, pal):
    x, y = grid()
    sky = spec.get("sky") or pal["sky"]
    n = noise(S, S, 4, spec.get("seed", 3), 5)
    v = 0.30 + 0.45 * n - 0.25 * y
    if spec.get("streak"):  # falling from the top right: fire drawn out along the way it came
        a = math.radians(spec.get("angle", 52))
        along, off = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
        r = np.random.default_rng(5).random(64)
        rays = np.interp((off + 1.6) / 3.2 * 63, np.arange(64), r)
        tail = np.exp(-(off / (0.34 + 0.16 * np.clip(along + 0.4, 0, 2))) ** 2) * np.clip(1.15 - 0.35 * along, 0, 1.2) * (along > -1.0)
        v = 0.18 + 0.30 * n - 0.10 * y + tail * (0.42 + 0.38 * rays) + 0.5 * glow(x, y, -0.30, 0.34, 0.5)
    else:
        w = np.arctan2(y - 0.1, x)
        rays = np.interp((w + math.pi) / (2 * math.pi) * 47, np.arange(48), np.random.default_rng(9).random(48))
        v = v * 0.7 + glow(x, y, 0, 0.1, 0.85) * (0.45 + 0.35 * rays)
    a = ramp(v, *sky)
    r = np.random.default_rng(spec.get("seed", 3))
    for _ in range(70):  # embers
        cx, cy, k = r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0.006, 0.02)
        a = a + (rgb(sky[-1]) - a) * np.clip(1.6 * glow(x, y, cx, cy, k), 0, 1)[..., None]
    im = sized(crisp(sub), spec.get("share", 0.94), *spec.get("shift", (0, 0)))
    lit = behind(im, 5, 10, sky[-1], 0.8)
    return stack(edge(picture(a)), lit, behind(im, 3, 0, "#0b0508", 0.9), im)


# ---- flat signs, drawn once for every pack; the picture plane is -1..1, y up ----


def blade(points, n=40):
    """An outline from (x, y, half width) points."""
    p = spline(points, n)
    left, right = [], []
    for i, (x, y, r) in enumerate(p):
        a, b = p[max(i - 1, 0)], p[min(i + 1, n)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        k = math.hypot(dx, dy) or 1
        left.append((x - dy / k * r, y + dx / k * r))
        right.append((x + dy / k * r, y - dx / k * r))
    return left + right[::-1]


class Sign:
    def __init__(self):
        self.im = Image.new("L", (S * 2, S * 2))
        self.d = ImageDraw.Draw(self.im)

    def poly(self, points, on=True):
        self.d.polygon([((x + 1) * S, (1 - y) * S) for x, y in points], fill=255 if on else 0)

    def both(self, points, on=True):
        self.poly(points, on)
        self.poly([(-x, y) for x, y in points], on)


def sign_armour(s):
    """Three plates, one over the other, in the shape of a shield."""
    for top, w, low in ((0.74, 0.62, 0.22), (0.22, 0.58, -0.26), (-0.26, 0.42, -0.78)):
        s.both([(0.04, top - 0.14), (w * 0.55, top - 0.02), (w, top + 0.10), (w * 0.98, top - 0.26), (w * 0.60, low + 0.10), (0.04, low)])


SIGNS = {k[5:]: v for k, v in globals().items() if k.startswith("sign_")}


def sign(name, spec, pal):
    s = Sign()
    SIGNS[name](s)
    shape = np.asarray(s.im.resize((S, S), Image.LANCZOS), float) / 255
    x, y = grid()
    worn = noise(S, S, 14, 21, 4)
    fine = noise(S, S, 60, 8, 2)
    shape = shape * np.clip((worn - 0.24) * 14, 0, 1) * np.clip((fine - 0.10) * 9, 0.25, 1)
    skin = noise(S, S, 7, 4, 5)
    veins = 1 - np.clip(abs(noise(S, S, 6, 31, 3) - 0.5) * 16, 0, 1)
    ground = ramp(0.16 + 0.50 * skin + 0.22 * veins, *pal["skin"])
    ink = ramp(0.62 + 0.38 * worn - 0.16 * y, *pal["ink"])
    a = Image.fromarray((shape * 255).astype("uint8"))
    shade = np.asarray(ImageChops.offset(a, 5, 7).filter(ImageFilter.GaussianBlur(5)), float)[..., None] / 255
    ground = ground * (1 - 0.75 * shade)
    return edge(picture(ground * (1 - shape[..., None]) + ink * shape[..., None]))


STYLES = {"cut": cut, "passive": passive, "strat": strat}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("names", nargs="*")
    ap.add_argument("--out")
    a = ap.parse_args()
    doc = json.loads(re.sub(r"^\s*//.*$", "", open(os.path.join(a.repo, "pack", "icons.json")).read(), flags=re.M))
    pal, draw = doc["palette"], doc["draw"]
    if [n for n in a.names if n not in draw]:
        sys.exit("not in icons.json \"draw\": " + ", ".join(n for n in a.names if n not in draw))
    todo = {n: v for n, v in draw.items() if not a.names or n in a.names}
    out = a.out or os.path.join(a.repo, "pack", "icons")
    os.makedirs(out, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        jobs, seen = [], set()
        for v in todo.values():
            if v["style"] != "sign" and v["subject"] not in seen:
                seen.add(v["subject"])
                jobs.append({"subject": v["subject"], "name": v["subject"], "wide": v.get("wide", False)})
        if jobs:
            json.dump({"out": tmp, "palette": pal["sculpt"], "jobs": jobs}, open(os.path.join(tmp, "jobs.json"), "w"))
            env = {"HOME": os.environ["HOME"], "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8"}  # not the caller's Python
            r = subprocess.run([os.environ.get("BLENDER", "blender"), "-b", "--factory-startup", "-P", os.path.join(HERE, "scene.py"), "--", os.path.join(tmp, "jobs.json")],
                               env=env, capture_output=True, text=True)
            lost = [j["name"] for j in jobs if not os.path.exists(os.path.join(tmp, j["name"] + ".png"))]
            if lost:
                sys.exit("not rendered: " + ", ".join(lost) + "\n" + (r.stdout + r.stderr)[-3000:])
        for n, v in todo.items():
            im = sign(v["subject"], v, pal) if v["style"] == "sign" else STYLES[v["style"]](Image.open(os.path.join(tmp, v["subject"] + ".png")).convert("RGBA"), v, pal)
            im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(os.path.join(out, n + ".png"), optimize=True)
            print(n, v["style"], v["subject"])


if __name__ == "__main__":
    main()
