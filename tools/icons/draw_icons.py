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
    back = ramp(0.36 * glow(x, y, 0, 0.1, 0.9) + 0.26 * n, *pal["calm"])  # darker than the subject, or it drowns at 48 pixels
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


    def line(self, points, w=0.05, on=False):
        """A stroke, usually cut out of what is there."""
        self.poly(blade([(x, y, w / 2) for x, y in points]), on)

    def lines(self, points, w=0.05, on=False):
        self.line(points, w, on)
        self.line([(-x, y) for x, y in points], w, on)

    def disc(self, x, y, r, on=True, ry=None):
        self.d.ellipse([(x - r + 1) * S, (1 - y - (ry or r)) * S, (x + r + 1) * S, (1 - y + (ry or r)) * S], fill=255 if on else 0)


# parts that come back in several signs


def star(s, x, y, r, on=True):
    s.poly([(x + r * (1 if i % 2 == 0 else 0.42) * math.sin(math.pi * i / 5), y + r * (1 if i % 2 == 0 else 0.42) * math.cos(math.pi * i / 5)) for i in range(10)], on)


def cross(s, x, y, r, w, on=True):
    s.poly([(x - r, y - w), (x + r, y - w), (x + r, y + w), (x - r, y + w)], on)
    s.poly([(x - w, y - r), (x + w, y - r), (x + w, y + r), (x - w, y + r)], on)


def down(s, x, y, k=1.0):
    """Arrow down: costs less."""
    s.poly([(x - 0.13 * k, y + 0.48 * k), (x + 0.13 * k, y + 0.48 * k), (x + 0.13 * k, y - 0.02 * k), (x + 0.34 * k, y - 0.02 * k), (x, y - 0.48 * k), (x - 0.34 * k, y - 0.02 * k), (x - 0.13 * k, y - 0.02 * k)])


def up(s, x, y, k=1.0):
    s.poly([(x - 0.13 * k, y - 0.48 * k), (x + 0.13 * k, y - 0.48 * k), (x + 0.13 * k, y + 0.02 * k), (x + 0.34 * k, y + 0.02 * k), (x, y + 0.48 * k), (x - 0.34 * k, y + 0.02 * k), (x - 0.13 * k, y + 0.02 * k)])


def fast(s, x, y, k=1.0, n=2):
    """Two arrowheads to the right, as on a player: faster."""
    for i in range(n):
        q = x + 0.34 * k * i
        s.poly([(q, y + 0.36 * k), (q + 0.36 * k, y), (q, y - 0.36 * k)])


def bust(s, x, y, k=1.0):
    """A fighter of any people: helmet and shoulders."""
    s.disc(x, y + 0.36 * k, 0.29 * k, True, 0.34 * k)
    s.poly(spline([(x - 0.62 * k, y - 0.62 * k), (x - 0.58 * k, y - 0.22 * k), (x - 0.30 * k, y - 0.02 * k), (x, y - 0.12 * k), (x + 0.30 * k, y - 0.02 * k), (x + 0.58 * k, y - 0.22 * k), (x + 0.62 * k, y - 0.62 * k)], 40))
    s.poly([(x - 0.23 * k, y + 0.46 * k), (x + 0.23 * k, y + 0.46 * k), (x + 0.20 * k, y + 0.34 * k), (x + 0.05 * k, y + 0.32 * k), (x + 0.05 * k, y + 0.0 * k), (x - 0.05 * k, y + 0.0 * k), (x - 0.05 * k, y + 0.32 * k), (x - 0.20 * k, y + 0.34 * k)], False)


SHIELD = [(0.0, 0.86), (0.36, 0.74), (0.70, 0.70), (0.70, 0.10), (0.52, -0.36), (0.26, -0.68), (0.0, -0.88)]


def shield(s, x, y, k, on=True):
    s.poly([(x + a * k, y + b * k) for a, b in SHIELD] + [(x - a * k, y + b * k) for a, b in SHIELD[::-1]], on)


# the signs


def sign_armour(s):
    """A breastplate."""
    s.both([(0.0, 0.48), (0.16, 0.52), (0.27, 0.80), (0.56, 0.72), (0.52, 0.46), (0.56, 0.30), (0.74, 0.20), (0.68, -0.20), (0.54, -0.56), (0.30, -0.74), (0.0, -0.84)])
    s.line([(0, 0.52), (0, -0.90)], 0.05)
    s.lines([(0.0, -0.10), (0.30, -0.12), (0.52, 0.02), (0.70, 0.20)], 0.07)
    s.lines([(0.0, -0.36), (0.30, -0.36), (0.62, -0.26)], 0.06)
    s.lines([(0.0, -0.58), (0.26, -0.57), (0.56, -0.48)], 0.06)


def sign_armour_heavy(s):
    """Armour of the big ones: a riveted shield."""
    shield(s, 0, 0, 1.0)
    shield(s, 0, 0.0, 0.80, False)
    shield(s, 0, 0.0, 0.70)
    s.line([(0, 0.70), (0, -0.70)], 0.06)
    s.line([(-0.60, 0.14), (0.60, 0.14)], 0.06)
    for x, y in ((0.30, 0.40), (0.30, -0.12)):
        s.disc(x, y, 0.075, False)
        s.disc(-x, y, 0.075, False)


def sign_guard(s):
    """Tougher in the melee: a shield over crossed blades."""
    for m in (1, -1):
        s.poly(blade([(0.80 * m, -0.84, 0.05), (0.30 * m, -0.30, 0.07), (-0.40 * m, 0.42, 0.11), (-0.70 * m, 0.70, 0.08), (-0.88 * m, 0.90, 0.003)]))
        s.poly(blade([(0.40 * m, -0.80, 0.05), (0.62 * m, -0.60, 0.07), (0.86 * m, -0.44, 0.05)]))
    shield(s, 0, -0.02, 0.72, False)
    shield(s, 0, -0.02, 0.62)
    s.line([(0, 0.42), (0, -0.50)], 0.05)


def sign_health(s):
    """A heart with a cross in it."""
    s.both(spline([(0.0, 0.46), (0.16, 0.70), (0.46, 0.78), (0.76, 0.58), (0.80, 0.22), (0.58, -0.18), (0.28, -0.52), (0.0, -0.80)], 60) + [(0, 0)])
    cross(s, 0, 0.12, 0.34, 0.11, False)


def sign_melee(s):
    """Two hooked blades, crossed."""
    for m in (1, -1):
        s.poly(blade([(0.62 * m, -0.88, 0.07), (0.44 * m, -0.56, 0.075), (0.30 * m, -0.34, 0.06)]))
        s.poly(blade([(0.52 * m, -0.24, 0.05), (0.30 * m, -0.36, 0.07), (0.06 * m, -0.52, 0.05)]))
        if m == -1:  # the upper blade gets a clear edge
            s.poly(blade([(0.34 * m, -0.34, 0.16), (-0.06 * m, 0.10, 0.20), (-0.40 * m, 0.46, 0.20), (-0.86 * m, 0.60, 0.10)]), False)
        s.poly(blade([(0.32 * m, -0.34, 0.10), (-0.02 * m, 0.10, 0.135), (-0.32 * m, 0.52, 0.15), (-0.62 * m, 0.78, 0.09), (-0.90 * m, 0.80, 0.003)]))


def sign_ranged(s):
    """Three shots, up and away."""
    c = math.cos(math.radians(45))
    for x, y, k in ((0.30, 0.34, 1.0), (-0.22, 0.44, 0.78), (0.44, -0.22, 0.78)):
        t = lambda u, v: (x + (u * c + v * c) * k, y + (u * c - v * c) * k)
        s.poly([t(0.60, 0), t(0.38, 0.13), t(0.12, 0.17), t(-0.16, 0.17), t(-0.16, -0.17), t(0.12, -0.17), t(0.38, -0.13)])
        s.poly([t(-0.24, 0.17), t(-0.34, 0.17), t(-0.34, -0.17), t(-0.24, -0.17)])
        for v, l in ((0.11, 0.86), (-0.11, 0.98)):
            s.poly([t(-0.44, v + 0.05), t(-0.44, v - 0.05), t(-l, v)])


def sign_turret(s):
    """A gun tower that fires."""
    s.poly([(-0.92, -0.86), (0.36, -0.86), (0.24, -0.56), (-0.80, -0.56)])
    s.poly([(-0.62, -0.48), (0.06, -0.48), (-0.04, -0.04), (-0.52, -0.04)])
    s.poly([(-0.86, 0.04), (0.14, 0.04), (0.14, 0.40), (-0.06, 0.62), (-0.70, 0.62), (-0.86, 0.44)])
    for y in (0.14, 0.38):
        s.poly([(0.20, y - 0.07), (0.62, y - 0.07), (0.62, y + 0.07), (0.20, y + 0.07)])
    s.poly([(-0.66, 0.28), (-0.24, 0.28), (-0.24, 0.42), (-0.66, 0.42)], False)
    for a, l in ((-58, 0.30), (-26, 0.26), (0, 0.32), (26, 0.26), (58, 0.30)):
        w = math.radians(a)
        x, y = 0.66, 0.26
        s.poly([(x + 0.07 * math.cos(w - 0.9), y + 0.07 * math.sin(w - 0.9) + 0.14 * math.sin(w)), (x + l * math.cos(w), y + l * 1.5 * math.sin(w)), (x + 0.07 * math.cos(w + 0.9), y + 0.07 * math.sin(w + 0.9) + 0.14 * math.sin(w))])


def sign_pierce(s):
    """Through the armour: a spike breaks a plate."""
    s.poly([(0.02, 0.86), (0.34, 0.86), (0.34, 0.34), (0.20, 0.22), (0.30, 0.12), (0.02, 0.16)])
    s.poly([(0.02, -0.86), (0.34, -0.86), (0.34, -0.34), (0.20, -0.22), (0.30, -0.12), (0.02, -0.16)])
    s.poly([(-0.92, 0.10), (0.40, 0.10), (0.40, 0.27), (0.92, 0.0), (0.40, -0.27), (0.40, -0.10), (-0.92, -0.10)])
    for m in (1, -1):
        s.poly([(-0.10, 0.24 * m), (-0.36, 0.52 * m), (-0.20, 0.22 * m)])
        s.poly([(-0.10, 0.44 * m), (-0.20, 0.80 * m), (-0.02, 0.48 * m)])
        s.poly([(-0.30, 0.18 * m), (-0.70, 0.36 * m), (-0.44, 0.17 * m)])


def sign_price_building(s):
    """Buildings cost less."""
    s.poly([(-0.86, -0.78), (-0.86, 0.30), (-0.62, 0.30), (-0.62, 0.72), (-0.22, 0.72), (-0.22, 0.12), (0.18, 0.12), (0.18, -0.78)])
    s.poly([(-0.44, -0.80), (-0.44, -0.44), (-0.20, -0.44), (-0.20, -0.80)], False)
    for x, y in ((-0.50, 0.44), (-0.70, 0.0), (-0.42, 0.0), (-0.06, -0.16)):
        s.poly([(x, y - 0.09), (x + 0.12, y - 0.09), (x + 0.12, y + 0.09), (x, y + 0.09)], False)
    down(s, 0.58, 0.0, 1.05)


def sign_price_squad(s):
    """Troops cost less."""
    bust(s, -0.32, -0.06, 0.96)
    down(s, 0.60, 0.10, 0.96)


def sign_price_elite(s):
    """Elite troops cost less: the crest."""
    bust(s, -0.32, -0.20, 0.96)
    s.poly([(-0.60, 0.36), (-0.70, 0.84), (-0.46, 0.62), (-0.32, 0.94), (-0.18, 0.62), (0.06, 0.84), (-0.04, 0.36), (-0.14, 0.46), (-0.32, 0.51), (-0.50, 0.46)])
    down(s, 0.60, 0.0, 0.96)


def sign_speed_squad(s):
    """Troops arrive faster."""
    bust(s, -0.36, -0.06, 0.92)
    fast(s, 0.22, 0.30, 1.0)


def sign_speed_all(s):
    """Everything is made faster: a clock."""
    s.disc(-0.24, 0.0, 0.66)
    s.disc(-0.24, 0.0, 0.52, False)
    s.poly(blade([(-0.24, 0.40, 0.045), (-0.24, 0.0, 0.055)]))
    s.poly(blade([(-0.27, 0.0, 0.055), (0.04, -0.20, 0.045)]))
    s.disc(-0.24, 0, 0.08)
    s.poly([(0.10, 0.52), (1.0, 0.52), (1.0, -0.52), (0.10, -0.52)], False)
    fast(s, 0.18, 0.0, 1.10)


def sign_capture(s):
    """Points are taken faster: a flag."""
    s.poly([(-0.72, 0.90), (-0.58, 0.90), (-0.58, -0.88), (-0.72, -0.88)])
    top = spline([(-0.52, 0.82), (-0.20, 0.88), (0.14, 0.74), (0.52, 0.82)], 30)
    s.poly([tuple(p) for p in top] + [(0.34, 0.46)] + [(x, y - 0.72) for x, y in top[::-1]])
    fast(s, -0.36, -0.46, 1.05)


def sign_xp(s):
    """More experience."""
    star(s, -0.18, 0.08, 0.80)
    star(s, -0.18, 0.08, 0.36, False)
    s.poly([(0.36, -0.88), (0.92, -0.88), (0.92, 0.02), (0.36, 0.02)], False)
    up(s, 0.62, -0.38, 0.90)


def sign_veteran(s):
    """Troops that come with experience."""
    bust(s, -0.24, -0.14, 1.04)
    s.disc(0.52, 0.46, 0.50, False)
    star(s, 0.52, 0.46, 0.46)


def sign_resource(s):
    """More of the faction's own resource: a drop."""
    s.poly(spline([(-0.20, 0.88), (-0.02, 0.46), (0.28, 0.02), (0.36, -0.34), (0.20, -0.70), (-0.20, -0.84), (-0.60, -0.70), (-0.76, -0.34), (-0.68, 0.02), (-0.38, 0.46), (-0.20, 0.88)], 80))
    s.line([(-0.52, -0.20), (-0.50, -0.46), (-0.30, -0.62)], 0.10)
    up(s, 0.60, 0.34, 0.98)


def sign_repair(s):
    """Heals by itself: a cross in a turning ring."""
    for a in (20, 200):
        s.poly(blade([(0.66 * math.cos(math.radians(a + t)), 0.66 * math.sin(math.radians(a + t)), 0.085) for t in range(0, 126, 25)]))
        w = math.radians(a + 128)
        x, y = 0.66 * math.cos(w), 0.66 * math.sin(w)
        t = (-math.sin(w), math.cos(w))
        n = (math.cos(w), math.sin(w))
        s.poly([(x + 0.24 * n[0], y + 0.24 * n[1]), (x + 0.36 * t[0], y + 0.36 * t[1]), (x - 0.24 * n[0], y - 0.24 * n[1])])
    cross(s, 0, 0, 0.38, 0.135)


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
