#!/usr/bin/env python3
"""Draws a pack's own icons into pack/icons/. Everything is original work: small sculpts (scene.py, rendered by Blender) and
flat signs drawn here, put on a ground that says what kind of icon it is.

    /usr/bin/python3 tools/icons/draw_icons.py <pack repo> [name ...] [--out DIR]

Reads pack/icons.json: "palette" (the pack's colours) and "draw": {picture name: {"style", "subject", ...}}. Styles:

    cut      weapon, squad or point upgrade: the subject alone, no ground; "wide" = 2:1; "steps" = 1-3 marks for its stage
    card     a building without a card, for the build menu: the subject on the ground of tools/make_cards.py; "tint" = its colour
    passive  a commander's lasting bonus: the subject in a hexagon
    strat    stratagem: the subject before a burning sky ("sky": hue pair of its own, "streak": falling)
    sign     research: a worn flat sign on the pack's skin; drawn once here for all packs, coloured by the palette. "steps" = 1-3 marks
             under it; subject "more" (larger squads) takes "figure": the outline of the unit, from signs_<pack>.py ("tau_kroot")
    ability  an ability's button: a dark disc with a glowing rim in the pack's colour, on it a flat sign (subject abi_..., drawn once
             here for all packs) or a sculpt of the pack's own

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


def card(sub, spec, pal):
    im = sized(crisp(sub), 0.86, 0, 0.02)
    x, y = grid()
    tint = np.array(spec.get("tint", [70, 28, 64]), float)
    a = (1 - 0.55 * (y + 1) / 2)[..., None] * tint
    k = 0.35 * np.clip(1.25 - np.hypot(x / 0.8, (y + 0.1) / 0.8), 0, 1)[..., None]
    return stack(picture(a * (1 - k) + (tint * 2 + 10) * k), behind(im, 3, 9, "#000000", 0.7), im)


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
    """on: True draws, False cuts out, a number between them draws fainter."""

    def __init__(self):
        self.im = Image.new("L", (S * 2, S * 2))
        self.d = ImageDraw.Draw(self.im)

    def poly(self, points, on=True):
        self.d.polygon([((x + 1) * S, (1 - y) * S) for x, y in points], fill=round(255 * on))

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
        self.d.ellipse([(x - r + 1) * S, (1 - y - (ry or r)) * S, (x + r + 1) * S, (1 - y + (ry or r)) * S], fill=round(255 * on))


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


def bust(s, x, y, k=1.0, on=True):
    """A fighter of any people: helmet and shoulders."""
    s.disc(x, y + 0.36 * k, 0.29 * k, on, 0.34 * k)
    s.poly(spline([(x - 0.62 * k, y - 0.62 * k), (x - 0.58 * k, y - 0.22 * k), (x - 0.30 * k, y - 0.02 * k), (x, y - 0.12 * k), (x + 0.30 * k, y - 0.02 * k), (x + 0.58 * k, y - 0.22 * k), (x + 0.62 * k, y - 0.62 * k)], 40), on)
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


def sign_repair(s, k=1.0):
    """Heals by itself: a cross in a turning ring."""
    for a in (20, 200):
        s.poly(blade([(0.66 * k * math.cos(math.radians(a + t)), 0.66 * k * math.sin(math.radians(a + t)), 0.085 * k) for t in range(0, 126, 25)]))
        w = math.radians(a + 128)
        x, y = 0.66 * k * math.cos(w), 0.66 * k * math.sin(w)
        t = (-math.sin(w), math.cos(w))
        n = (math.cos(w), math.sin(w))
        s.poly([(x + 0.24 * k * n[0], y + 0.24 * k * n[1]), (x + 0.36 * k * t[0], y + 0.36 * k * t[1]), (x - 0.24 * k * n[0], y - 0.24 * k * n[1])])
    cross(s, 0, 0, 0.38 * k, 0.135 * k)


def sign_vision(s):
    """Sees farther: an eye over the arcs of a sensor."""
    lid = [(-0.86, 0.34), (-0.46, 0.68), (0.0, 0.80), (0.46, 0.68), (0.86, 0.34)]
    s.poly(spline(lid, 40) + spline([(x, 0.68 - y) for x, y in lid[::-1]], 40))
    lid = [(x * 0.80, 0.34 + (y - 0.34) * 0.74) for x, y in lid]
    s.poly(spline(lid, 40) + spline([(x, 0.68 - y) for x, y in lid[::-1]], 40), False)
    s.disc(0, 0.34, 0.29)
    s.disc(0, 0.34, 0.12, False)
    for r in (0.62, 0.92):
        s.poly(blade([(r * math.sin(math.radians(a)), 0.16 - r * math.cos(math.radians(a)), 0.07) for a in range(-52, 53, 13)]))


def sign_cover(s):
    """Fights better from cover: a gun over a wall."""
    for i, y in enumerate((-0.86, -0.52)):
        for x in (-1.16, -0.52, 0.12, 0.76):
            a, b = max(-0.90, x + 0.32 * (i % 2)), min(0.90, x + 0.32 * (i % 2) + 0.56)
            if b - a > 0.1:
                s.poly([(a, y), (b, y), (b, y + 0.27), (a, y + 0.27)])
    gun = [(-0.98, 0.30), (-0.98, 0.16), (-0.30, 0.16), (-0.30, 0.02), (0.16, 0.02), (0.10, -0.18), (0.34, -0.18), (0.42, 0.04), (0.60, 0.02), (0.94, -0.12), (0.94, 0.30), (0.62, 0.38), (0.40, 0.44), (-0.30, 0.44), (-0.30, 0.30)]
    s.poly(turned(gun, -8, 0.0, 0.18))
    s.poly(turned([(-0.10, 0.50), (0.30, 0.50), (0.30, 0.64), (-0.10, 0.64)], -8, 0.0, 0.18))
    s.poly(turned([(-0.20, 0.20), (0.24, 0.20), (0.24, 0.29), (-0.20, 0.29)], -8, 0.0, 0.18), False)


def sign_attack_all(s):
    """Hits harder with everything: gun and blade, crossed."""
    gun = [(-0.98, 0.06), (-0.24, 0.06), (-0.24, 0.16), (0.40, 0.16), (0.52, 0.04), (0.96, 0.02), (0.96, -0.28), (0.54, -0.20), (0.32, -0.12), (0.22, -0.40), (0.04, -0.40), (0.06, -0.12), (-0.24, -0.12), (-0.24, -0.06), (-0.98, -0.06)]
    s.poly(turned(gun, -44))
    cut = [(0.0, 1.06), (0.23, 0.76), (0.23, -0.40), (0.44, -0.40), (0.44, -0.70), (0.18, -0.70), (0.18, -1.06), (-0.18, -1.06), (-0.18, -0.70), (-0.44, -0.70), (-0.44, -0.40), (-0.23, -0.40), (-0.23, 0.76)]
    s.poly(turned(cut, -46), False)
    s.poly(turned([(0.0, 0.98), (0.14, 0.72), (0.14, -0.48), (-0.14, -0.48), (-0.14, 0.72)], -46))
    s.poly(turned([(-0.36, -0.48), (0.36, -0.48), (0.36, -0.61), (-0.36, -0.61)], -46))
    s.poly(turned([(-0.09, -0.61), (0.09, -0.61), (0.09, -0.98), (-0.09, -0.98)], -46))


def sign_ranged_heavy(s):
    """The guns of the big ones: a tank's barrel firing."""
    at = lambda points: turned(points, 32, -0.30, -0.26)
    s.poly(at([(-0.62, -0.34), (0.06, -0.34), (0.20, -0.16), (0.20, 0.16), (0.06, 0.34), (-0.62, 0.34)]))
    s.poly(at([(0.24, -0.13), (0.72, -0.13), (0.72, 0.13), (0.24, 0.13)]))
    s.poly(at([(0.75, -0.21), (0.98, -0.21), (0.98, 0.21), (0.75, 0.21)]))
    s.poly(at([(-0.44, -0.13), (-0.08, -0.13), (-0.08, -0.02), (-0.44, -0.02)]), False)
    for a, l in ((-62, 0.24), (-30, 0.32), (0, 0.46), (30, 0.32), (62, 0.24)):
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.poly(at([(1.05 + 0.06 * c - 0.055 * d, 0.13 * d + 0.055 * c), (1.05 + l * c, 0.13 * d + l * d), (1.05 + 0.06 * c + 0.055 * d, 0.13 * d - 0.055 * c)]))
    s.poly([(-0.92, -0.92), (0.44, -0.92), (0.30, -0.70), (-0.80, -0.70)])


def sign_more(s, figure=bust):
    """Larger squads: three of them. figure: the outline of the unit, drawn like bust() here."""
    for x in (-0.50, 0.50):
        figure(s, x, 0.14, 0.72, 0.62)
    figure(s, 0, -0.10, 1.10, False)
    figure(s, 0, -0.10, 0.94)


def hooded(s, k=1.0):
    """A hooded figure, its left half whole, the right one in strips: seen and not seen."""
    out = [(0.0, 0.86), (0.24, 0.76), (0.40, 0.46), (0.42, 0.14), (0.70, -0.04), (0.84, -0.40), (0.88, -0.82), (0.0, -0.82)]
    s.both([(x * k, y * k) for x, y in out])
    s.both([(x * k, y * k) for x, y in ((0.0, 0.56), (0.14, 0.50), (0.23, 0.30), (0.19, 0.08), (0.0, -0.08))], False)
    s.both([(x * k, y * k) for x, y in ((0.06, 0.24), (0.17, 0.32), (0.15, 0.22))])
    for i in range(8):
        y = (0.80 - 0.225 * i) * k
        s.poly([(0.03 * k, y), (1.0 * k, y), (1.0 * k, y - 0.105 * k), (0.03 * k, y - 0.105 * k)], False)
    s.line([(0.0, -0.10 * k), (0.0, -0.9 * k)], 0.05 * k)


def sign_stealth(s):
    """Harder to see."""
    hooded(s)


def sign_health_heavy(s):
    """Machines last longer: a heart in a cogwheel."""
    s.disc(0, 0, 0.72)
    for a in range(0, 360, 45):
        s.poly(turned([(-0.19, 0.60), (0.19, 0.60), (0.13, 0.94), (-0.13, 0.94)], a))
    s.disc(0, 0, 0.56, False)
    s.both([(x * 0.52, y * 0.52 - 0.02) for x, y in spline([(0.0, 0.46), (0.16, 0.70), (0.46, 0.78), (0.76, 0.58), (0.80, 0.22), (0.58, -0.18), (0.28, -0.52), (0.0, -0.80)], 60) + [(0, 0)]])


def sign_contempt(s):
    """Hatred that shields: a breastplate in flames."""
    flames = [(-0.70, -0.36), (-0.90, 0.10), (-0.76, 0.66), (-0.60, 0.30), (-0.44, 0.96), (-0.24, 0.52), (0.02, 1.0), (0.20, 0.52), (0.46, 0.90), (0.56, 0.30), (0.78, 0.60), (0.90, 0.06), (0.70, -0.36)]
    s.poly(flames)
    out = [(0.0, 0.30), (0.12, 0.33), (0.21, 0.54), (0.44, 0.48), (0.41, 0.28), (0.44, 0.14), (0.58, 0.06), (0.53, -0.26), (0.42, -0.56), (0.24, -0.72), (0.0, -0.82)]
    s.both([(x * 1.24, y * 1.12 + 0.02) for x, y in out], False)
    s.both(out)
    s.line([(0, 0.34), (0, -0.86)], 0.05)
    s.lines([(0.0, -0.16), (0.26, -0.18), (0.56, 0.02)], 0.06)
    s.lines([(0.0, -0.42), (0.24, -0.42), (0.50, -0.34)], 0.05)


def sign_reserve(s):
    """More of them wait: figures behind a line."""
    bust(s, -0.52, 0.34, 0.60, 0.62)
    bust(s, 0.52, 0.34, 0.60, 0.62)
    bust(s, 0, 0.22, 0.86, False)
    bust(s, 0, 0.22, 0.74)
    for i in range(5):
        x = -0.90 + 0.39 * i
        s.poly([(x, -0.50), (x + 0.26, -0.50), (x + 0.26, -0.68), (x, -0.68)])


def sign_gate(s):
    """More through the gate: figures in a gateway."""
    s.both([(0.0, 0.92), (0.40, 0.84), (0.72, 0.60), (0.86, 0.22), (0.86, -0.80), (0.64, -0.80), (0.64, 0.18), (0.54, 0.44), (0.32, 0.62), (0.0, 0.70)])
    bust(s, -0.28, -0.06, 0.52, 0.6)
    bust(s, 0.28, -0.06, 0.52, 0.6)
    bust(s, 0, -0.34, 0.76, False)
    bust(s, 0, -0.34, 0.64)


def sign_reserve_speed(s):
    """They land sooner: an arrow down on a mark."""
    s.disc(0, -0.58, 0.74, True, 0.28)
    s.disc(0, -0.58, 0.54, False, 0.18)
    s.poly([(-0.30, 0.10), (0.30, 0.10), (0.56, -0.12), (0.0, -0.70), (-0.56, -0.12)], False)
    s.poly([(-0.17, 0.92), (0.17, 0.92), (0.17, 0.02), (0.44, 0.02), (0.0, -0.58), (-0.44, 0.02), (-0.17, 0.02)])
    for m in (1, -1):
        s.poly([(0.42 * m, 0.84), (0.42 * m, 0.34), (0.52 * m, 0.34), (0.52 * m, 0.84)])
        s.poly([(0.66 * m, 0.60), (0.66 * m, 0.24), (0.76 * m, 0.24), (0.76 * m, 0.60)])


# the signs of abilities: they lie on a disc, so nothing reaches further out than 0.72 from the middle


def sign_abi_leap(s):
    """A jump: an arc, and the mark where it lands."""
    arc = [(-0.60, -0.34, 0.045), (-0.50, 0.06, 0.075), (-0.24, 0.42, 0.095), (0.08, 0.46, 0.105), (0.30, 0.22, 0.105), (0.36, 0.02, 0.105)]
    s.poly(blade(arc))
    s.poly([(0.08, 0.06), (0.68, 0.06), (0.38, -0.34)])
    s.disc(0.38, -0.46, 0.34, True, 0.15)
    s.disc(0.38, -0.46, 0.21, False, 0.07)
    s.poly([(0.16, 0.0), (0.60, 0.0), (0.38, -0.44)], False)  # a gap between the arrow and the mark
    s.poly([(0.08, 0.10), (0.68, 0.10), (0.38, -0.32)])
    s.poly([(-0.74, -0.44), (-0.44, -0.44), (-0.48, -0.56), (-0.70, -0.56)])


def sign_abi_rally(s):
    """Fight harder, all of you: a raised blade with rays."""
    s.poly([(0.0, 0.76), (0.13, 0.52), (0.13, -0.18), (-0.13, -0.18), (-0.13, 0.52)])
    s.line([(0, 0.50), (0, -0.14)], 0.04)
    s.poly([(-0.34, -0.20), (0.34, -0.20), (0.28, -0.34), (-0.28, -0.34)])
    s.poly([(-0.075, -0.36), (0.075, -0.36), (0.075, -0.60), (-0.075, -0.60)])
    s.disc(0, -0.64, 0.11)
    for a, near, far in ((36, 0.36, 0.72), (68, 0.32, 0.70), (100, 0.34, 0.66)):
        w = math.radians(a)
        d, n = (math.sin(w), math.cos(w)), (math.cos(w), -math.sin(w))
        x, y = 0.0, 0.12
        s.both([(x + d[0] * near - n[0] * 0.03, y + d[1] * near - n[1] * 0.03), (x + d[0] * far - n[0] * 0.085, y + d[1] * far - n[1] * 0.085),
                (x + d[0] * far + n[0] * 0.085, y + d[1] * far + n[1] * 0.085), (x + d[0] * near + n[0] * 0.03, y + d[1] * near + n[1] * 0.03)])


def turned(points, a, x=0.0, y=0.0):
    """Points turned by a degrees (against the clock), then moved."""
    c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(x + u * c - v * d, y + u * d + v * c) for u, v in points]


def ring(s, r, w):
    s.disc(0, 0, r)
    s.disc(0, 0, r - w, False)


def bolt(s, a, near, far, w, on=True):
    """Lightning from the middle outwards, a degrees from straight up."""
    at = lambda u, v: (u * w, near + v * (far - near))
    s.poly(turned([at(*p) for p in ((-0.5, 0.0), (-1.7, 0.60), (-0.3, 0.56), (-0.7, 1.0), (1.7, 0.36), (0.4, 0.40), (0.9, 0.0))], a), on)


def sign_abi_charge(s):
    """A charge: a wedge breaks a line."""
    s.poly([(-0.66, 0.40), (0.42, 0.0), (-0.66, -0.40), (-0.42, 0.0)])
    for m in (1, -1):
        s.poly([(0.20, 0.72 * m), (0.38, 0.70 * m), (0.38, 0.36 * m), (0.29, 0.27 * m), (0.20, 0.34 * m)])
        s.poly(turned([(-0.08, -0.11), (0.09, -0.08), (0.07, 0.11), (-0.09, 0.07)], 28 * m, 0.56, 0.24 * m))
        s.poly(turned([(-0.05, -0.06), (0.06, -0.05), (0.04, 0.06)], 50 * m, 0.66, 0.05 * m))


def sign_abi_blink(s):
    """Gone here, there at once: a figure, faded and solid."""
    bust(s, -0.30, 0.14, 0.58, 0.45)
    for y in (0.40, 0.22, 0.04, -0.12):
        s.poly([(-0.70, y - 0.02), (0.10, y - 0.02), (0.10, y + 0.02), (-0.70, y + 0.02)], False)
    bust(s, 0.20, -0.12, 0.82, False)
    bust(s, 0.20, -0.12, 0.70)


def sign_abi_weaken(s):
    """Their blows lose force: a broken blade in a ring."""
    ring(s, 0.73, 0.08)
    low = [(-0.125, 0.06), (-0.03, 0.16), (0.03, 0.05), (0.125, 0.14), (0.125, -0.24), (0.31, -0.24), (0.31, -0.37), (0.08, -0.37), (0.08, -0.58), (-0.08, -0.58), (-0.08, -0.37), (-0.31, -0.37), (-0.31, -0.24), (-0.125, -0.24)]
    s.poly(turned(low, -24, -0.09, 0.03))
    s.poly(turned([(-0.125, -0.24), (-0.03, -0.14), (0.03, -0.25), (0.125, -0.16), (0.125, 0.08), (0.0, 0.29), (-0.125, 0.08)], -62, 0.23, 0.32))


def sign_abi_summon(s):
    """Somebody steps out of a gate."""
    s.both([(0.0, 0.74), (0.24, 0.64), (0.44, 0.42), (0.52, 0.12), (0.52, -0.52), (0.38, -0.52), (0.38, 0.10), (0.31, 0.33), (0.17, 0.49), (0.0, 0.57)])
    bust(s, 0, -0.10, 0.70, False)
    bust(s, 0, -0.10, 0.58)
    s.poly([(-0.60, -0.54), (0.60, -0.54), (0.50, -0.64), (-0.50, -0.64)])


def sign_abi_sweep(s):
    """All around: a blade in a circle."""
    turn = [(0.62 * math.cos(math.radians(a)), 0.62 * math.sin(math.radians(a)), w) for a, w in ((20, 0.115), (-30, 0.10), (-80, 0.082), (-130, 0.062), (-180, 0.044), (-230, 0.026), (-275, 0.004))]
    s.poly(blade(turn, 60))
    s.poly(turned([(-0.26, -0.03), (0.26, -0.03), (0.0, 0.30)], 22, 0.60, 0.16))
    sword = [(0.0, 0.50), (0.095, 0.32), (0.095, -0.16), (0.23, -0.16), (0.23, -0.26), (0.06, -0.26), (0.06, -0.46), (-0.06, -0.46), (-0.06, -0.26), (-0.23, -0.26), (-0.23, -0.16), (-0.095, -0.16), (-0.095, 0.32)]
    s.poly(turned(sword, 38, 0.0, 0.0))


def sign_abi_strike(s):
    """One heavy blow: a blade through a plate."""
    s.both([(0.10, -0.02), (0.60, 0.10), (0.70, -0.02), (0.62, -0.20), (0.30, -0.28), (0.20, -0.18)])
    s.both([(0.0, 0.42), (0.25, 0.42), (0.25, 0.31), (0.0, 0.31)], False)
    s.poly([(-0.21, 0.40), (0.21, 0.40), (0.21, -0.50), (0.0, -0.80), (-0.21, -0.50)], False)
    s.poly([(-0.13, 0.32), (0.13, 0.32), (0.13, -0.46), (0.0, -0.74), (-0.13, -0.46)])
    s.line([(0, 0.24), (0, -0.44)], 0.04)
    s.both([(0.0, 0.45), (0.32, 0.45), (0.27, 0.32), (0.0, 0.32)])
    s.poly([(-0.07, 0.74), (0.07, 0.74), (0.07, 0.42), (-0.07, 0.42)])
    for m in (1, -1):
        s.poly([(0.24 * m, -0.36), (0.44 * m, -0.52), (0.33 * m, -0.33)])
        s.poly([(0.24 * m, 0.10), (0.46 * m, 0.32), (0.36 * m, 0.10)])


def sign_abi_frenzy(s):
    """Faster and faster: three quick strokes."""
    for x, y, k in ((-0.34, 0.12, 0.84), (0.0, 0.0, 1.0), (0.34, -0.12, 0.84)):
        s.poly(blade([(x + 0.30 * k, y + 0.66 * k, 0.004), (x + 0.16 * k, y + 0.30 * k, 0.085 * k), (x - 0.02 * k, y - 0.10 * k, 0.115 * k), (x - 0.20 * k, y - 0.44 * k, 0.07 * k), (x - 0.34 * k, y - 0.66 * k, 0.003)]))


def sign_abi_volley(s):
    """Everything at once: a fan of shots."""
    for a, far in ((-52, 0.0), (-26, 0.09), (0, 0.13), (26, 0.09), (52, 0.0)):
        for part in ([(0.0, 1.0), (0.10, 0.83), (0.10, 0.60), (-0.10, 0.60), (-0.10, 0.83)], [(-0.075, 0.53), (0.075, 0.53), (0.022, 0.24), (-0.022, 0.24)]):
            s.poly(turned([(x, y + far) for x, y in part], a, 0, -0.54))
    s.disc(0, -0.54, 0.13)


def sign_abi_devour(s):
    """Eats and heals: jaws around a drop."""
    for m in (1, -1):
        s.poly([(x, y * m) for x, y in spline([(-0.72, 0.10), (-0.56, 0.48), (-0.24, 0.70), (0.24, 0.70), (0.56, 0.48), (0.72, 0.10)], 40)] +
               [(x, y * m) for x, y in ((0.55, 0.14), (0.47, 0.36), (0.36, 0.18), (0.26, 0.48), (0.13, 0.33), (0.0, 0.52), (-0.13, 0.33), (-0.26, 0.48), (-0.36, 0.18), (-0.47, 0.36), (-0.55, 0.14))])
    drop = [(0.0, 0.30), (0.09, 0.11), (0.20, -0.06), (0.15, -0.24), (0.0, -0.31), (-0.15, -0.24), (-0.20, -0.06), (-0.09, 0.11), (0.0, 0.30)]
    s.poly([(x * 1.5, y * 1.3) for x, y in spline(drop, 60)], False)
    s.poly(spline(drop, 60))


def sign_abi_regrow(s):
    """The dead are replaced: a figure rises out of a broken shell."""
    rim = [(-0.64, -0.06), (-0.46, -0.24), (-0.34, -0.10), (-0.17, -0.30), (0.0, -0.14), (0.17, -0.30), (0.34, -0.10), (0.46, -0.24), (0.64, -0.06)]
    bowl = [(0.64 * math.cos(math.radians(a)), -0.06 + 0.64 * math.sin(math.radians(a))) for a in range(0, -181, -6)]
    bust(s, 0, 0.24, 0.80)
    s.poly([(x * 1.2, y + 0.09) for x, y in rim] + [(-0.9, -0.9), (0.9, -0.9)], False)
    s.poly(rim + bowl[1:-1])
    s.line([(0.17, -0.28), (0.08, -0.42), (0.16, -0.54)], 0.045)


def sign_abi_grenade(s):
    """Something thrown that bursts."""
    s.disc(-0.06, -0.20, 0.46)
    for a, b in (([(-0.60, -0.08), (-0.06, -0.14), (0.48, -0.08)], 0.05), ([(-0.60, -0.32), (-0.06, -0.38), (0.48, -0.32)], 0.05), ([(-0.18, 0.30), (-0.24, -0.20), (-0.18, -0.70)], 0.05), ([(0.10, 0.30), (0.16, -0.20), (0.10, -0.70)], 0.05)):
        s.line(a, b)
    s.poly([(-0.23, 0.24), (0.11, 0.24), (0.11, 0.42), (-0.23, 0.42)], False)
    s.poly([(-0.20, 0.28), (0.08, 0.28), (0.08, 0.46), (-0.20, 0.46)])
    s.poly(blade([(-0.12, 0.52, 0.055), (0.16, 0.54, 0.055), (0.38, 0.36, 0.055), (0.50, 0.12, 0.05)]))
    s.disc(-0.38, 0.46, 0.155)
    s.disc(-0.38, 0.46, 0.085, False)


def sign_abi_repair(s):
    """Mends what is hurt: the sign of the research."""
    sign_repair(s, 0.78)


def sign_abi_shock(s):
    """A burst all around: lightning strikes outwards in a ring."""
    ring(s, 0.66, 0.075)
    for a in range(0, 360, 72):
        s.poly(turned([(-0.20, 0.50), (0.20, 0.50), (0.20, 0.80), (-0.20, 0.80)], a), False)
    for a in range(0, 360, 72):
        bolt(s, a, 0.22, 0.79, 0.10)
    s.disc(0, 0, 0.15)


def sign_abi_stealth(s):
    """Not seen: a hooded figure, one half drawn, the other fading."""
    hood = [(0.0, 0.72), (0.24, 0.62), (0.38, 0.34), (0.36, 0.04), (0.56, -0.16), (0.66, -0.56), (0.0, -0.56)]
    s.poly([(-x, y) for x, y in hood])
    s.poly(hood, 0.62)
    for i in range(7):
        y = 0.52 - 0.17 * i
        s.poly([(0.05, y), (0.80, y), (0.80, y - 0.065), (0.05, y - 0.065)], False)
    s.poly(spline([(0.0, 0.46), (-0.16, 0.38), (-0.22, 0.18), (-0.14, 0.0), (0.0, -0.08)], 30), False)
    s.poly([(-0.17, 0.24), (-0.05, 0.18), (-0.05, 0.12), (-0.16, 0.15)])


def sign_abi_aim(s):
    """Aims better: a crosshair."""
    ring(s, 0.56, 0.095)
    for a in (0, 90, 180, 270):
        s.poly(turned([(-0.12, 0.36), (0.12, 0.36), (0.12, 0.60), (-0.12, 0.60)], a), False)
        s.poly(turned([(-0.055, 0.24), (0.055, 0.24), (0.055, 0.76), (-0.055, 0.76)], a))
    s.disc(0, 0, 0.095)


def sign_abi_missile(s):
    """One heavy shot: a missile, nose up."""
    at = lambda points: turned(points, -28, 0.02, 0.04)
    s.poly(at(spline([(-0.17, 0.26), (-0.13, 0.52), (0.0, 0.74), (0.13, 0.52), (0.17, 0.26)], 30)))
    s.poly(at([(-0.17, 0.20), (0.17, 0.20), (0.17, -0.34), (-0.17, -0.34)]))
    for m in (1, -1):
        s.poly(at([(0.21 * m, -0.02), (0.44 * m, -0.26), (0.44 * m, -0.50), (0.21 * m, -0.34)]))
    s.poly(at([(-0.12, -0.40), (0.12, -0.40), (0.07, -0.62), (0.0, -0.78), (-0.07, -0.62)]))


def sign_abi_switch(s):
    """One state or the other: two arrows in a circle, half of the middle filled."""
    for a in (28, 208):
        s.poly(blade([(0.58 * math.cos(math.radians(a + t)), 0.58 * math.sin(math.radians(a + t)), 0.075) for t in range(0, 116, 23)]))
        w = math.radians(a + 118)
        n, t = (math.cos(w), math.sin(w)), (-math.sin(w), math.cos(w))
        x, y = 0.58 * n[0], 0.58 * n[1]
        s.poly([(x + 0.20 * n[0], y + 0.20 * n[1]), (x + 0.32 * t[0], y + 0.32 * t[1]), (x - 0.20 * n[0], y - 0.20 * n[1])])
    s.disc(0, 0, 0.29)
    s.disc(0, 0, 0.20, False)
    s.poly([(0.29 * math.cos(math.radians(a)), 0.29 * math.sin(math.radians(a))) for a in range(45, 226, 5)])


def sign_abi_dash(s):
    """In, out and away: a runner with speed lines."""
    s.disc(0.30, 0.50, 0.15)
    s.poly(blade([(0.18, 0.30, 0.13), (0.04, 0.06, 0.13), (-0.08, -0.12, 0.11)]))  # body, leaning forward
    s.poly(blade([(0.20, 0.28, 0.065), (0.40, 0.06, 0.06), (0.62, 0.14, 0.045)]))  # arms
    s.poly(blade([(0.12, 0.30, 0.065), (-0.16, 0.26, 0.06), (-0.26, 0.02, 0.045)]))
    s.poly(blade([(-0.04, -0.12, 0.10), (0.26, -0.22, 0.085), (0.22, -0.62, 0.055)]))  # legs
    s.poly(blade([(-0.10, -0.12, 0.10), (-0.24, -0.40, 0.08), (-0.58, -0.46, 0.05)]))
    for y, a, b in ((0.46, -0.52, -0.02), (0.12, -0.72, -0.36), (-0.20, -0.66, -0.34)):
        s.poly([(a, y), (b, y + 0.045), (b, y - 0.045)])


def sign_abi_screen(s):
    """Harder to hurt: a shield in a haze."""
    for y, a, b in ((0.42, -0.62, 0.50), (0.14, -0.50, 0.70), (-0.14, -0.70, 0.50), (-0.42, -0.46, 0.58)):
        s.poly(blade([(a, y, 0.004), (a * 0.5 + b * 0.5 - 0.2, y + 0.07, 0.05), (a * 0.5 + b * 0.5 + 0.2, y - 0.05, 0.05), (b, y + 0.02, 0.004)]), 0.55)
    shield(s, 0, 0.0, 0.70, False)
    shield(s, 0, 0.0, 0.60)
    shield(s, 0, 0.0, 0.46, False)
    shield(s, 0, 0.0, 0.36)


def sign_abi_corrode(s):
    """Armour eaten away: a cracked shield, its lower rim dripping."""
    shield(s, 0, 0.10, 0.70)
    crack = [(0.10, 0.80), (-0.02, 0.46), (0.12, 0.26), (-0.06, 0.04), (0.06, -0.14), (-0.03, -0.34)]
    s.poly(blade([(x, y, w) for (x, y), w in zip(crack, (0.075, 0.06, 0.055, 0.045, 0.035, 0.004))]), False)
    for a, b in (((0.10, 0.28), (0.34, 0.16)), ((-0.05, 0.05), (-0.30, 0.18))):
        s.poly(blade([(*a, 0.05), (*b, 0.004)]), False)
    for x, y, r in ((0.46, 0.50, 0.12), (-0.47, -0.06, 0.13), (0.42, -0.02, 0.09)):  # eaten through
        s.disc(x, y, r, False)
    s.poly([(-0.9, -0.16), (-0.44, -0.20), (-0.30, -0.10), (-0.14, -0.26), (0.0, -0.20), (0.16, -0.30), (0.28, -0.16), (0.9, -0.22), (0.9, -0.9), (-0.9, -0.9)], False)
    for x, top, y, r in ((-0.30, -0.02, -0.52, 0.095), (0.01, -0.12, -0.68, 0.11), (0.30, -0.06, -0.44, 0.085)):  # drops, still hanging on
        s.poly(blade([(x, top, r * 0.9), (x, (top + y) / 2, r * 0.45), (x, y + r * 0.8, r * 0.55)]))
        s.disc(x, y, r)


def sign_abi_shot(s):
    """One big shot of a gun: a barrel and its muzzle flash."""
    at = lambda points: turned(points, 38, -0.14, -0.12)
    s.poly(at([(-0.56, -0.105), (-0.10, -0.105), (-0.10, 0.105), (-0.56, 0.105)]))
    s.poly(at([(-0.06, -0.175), (0.12, -0.175), (0.12, 0.175), (-0.06, 0.175)]))
    s.poly(at([(0.00, -0.055), (0.06, -0.055), (0.06, 0.055), (0.00, 0.055)]), False)
    flash = [(0.18, 0.07), (0.20, 0.44), (0.36, 0.19), (0.58, 0.40), (0.56, 0.13), (0.90, 0.0)]
    s.poly(at(flash + [(x, -y) for x, y in flash[::-1]]))
    s.poly(at([(0.26, 0.05), (0.42, 0.075), (0.62, 0.0), (0.42, -0.075), (0.26, -0.05)]), False)


def sign_abi_mark(s):
    """Somebody is marked: a figure in a target ring."""
    ring(s, 0.66, 0.085)
    for a in (0, 90, 180, 270):
        s.poly(turned([(-0.17, 0.46), (0.17, 0.46), (0.17, 0.80), (-0.17, 0.80)], a), False)
        s.poly(turned([(-0.105, 0.76), (0.105, 0.76), (0.0, 0.47)], a))
    bust(s, 0, -0.02, 0.56)


def sign_abi_income(s):
    """More of the faction's resource: the drop of the research sign, rising."""
    s.poly(spline([(-0.16, 0.68), (-0.02, 0.36), (0.20, 0.04), (0.26, -0.24), (0.14, -0.50), (-0.16, -0.60), (-0.46, -0.50), (-0.58, -0.24), (-0.52, 0.04), (-0.30, 0.36), (-0.16, 0.68)], 80))
    s.line([(-0.40, -0.14), (-0.38, -0.34), (-0.24, -0.45)], 0.08)
    up(s, 0.46, 0.20, 0.72)


def sign_abi_mine(s):
    """Something planted that waits: a spiked mine, half buried."""
    for a in (-78, -39, 0, 39, 78):
        s.poly(turned([(-0.10, 0.36), (0.10, 0.36), (0.045, 0.66), (-0.045, 0.66)], a, 0, -0.16))
    s.disc(0, -0.16, 0.42)
    s.poly([(-0.80, -0.26), (0.80, -0.26), (0.80, -0.90), (-0.80, -0.90)], False)
    s.disc(0, -0.02, 0.12, False)
    s.disc(0, -0.02, 0.06)
    s.poly([(-0.66, -0.32), (-0.30, -0.36), (-0.10, -0.32), (0.14, -0.37), (0.40, -0.32), (0.66, -0.35), (0.56, -0.46), (-0.58, -0.46)])
    s.poly([(-0.40, -0.52), (0.44, -0.52), (0.34, -0.60), (-0.28, -0.60)])


SIGNS = {k[5:]: v for k, v in globals().items() if k.startswith("sign_")}
# outlines of a pack's units for the sign "more": signs_<pack>.py, functions figure_<pack>_<unit>(s, x, y, k, on) as bust()
for _f in sorted(f for f in os.listdir(HERE) if f.startswith("signs_") and f.endswith(".py")):
    exec(compile(open(os.path.join(HERE, _f), encoding="utf-8").read(), _f, "exec"), globals())
FIGURES = {k[7:]: v for k, v in globals().items() if k.startswith("figure_")}


def stepped(im, steps):
    """A research sign with one to three marks under it: its stage."""
    w = im.width
    out = Image.new("L", im.size)
    small = im.resize((round(w * 0.76),) * 2, Image.LANCZOS)
    out.paste(small, ((w - small.width) // 2, round(w * 0.005)))
    d = ImageDraw.Draw(out)
    for i in range(steps):
        x, y = w * (0.5 + 0.21 * (i - (steps - 1) / 2)), w * 0.765
        d.polygon([(x + a * w, y + b * w) for a, b in ((-0.092, 0.085), (0, 0), (0.092, 0.085), (0.092, 0.165), (0, 0.080), (-0.092, 0.165))], fill=255)
    return out


def sign(name, spec, pal):
    s = Sign()
    SIGNS[name](s, **({"figure": FIGURES[spec["figure"]]} if "figure" in spec else {}))
    im = stepped(s.im, spec["steps"]) if spec.get("steps") else s.im
    shape = np.asarray(im.resize((S, S), Image.LANCZOS), float) / 255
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


def disc(pal):
    """The ground of every ability: nearly black in the middle, a rim that glows in the pack's colour, nothing outside."""
    x, y = grid()
    r = np.hypot(x, y)
    n = noise(S, S, 6, 17, 4)
    rim = rgb(pal["rim"])
    a = ramp(0.06 + 0.26 * n * np.clip(r / 0.85, 0, 1) - 0.06 * y, *pal["skin"])
    a = a + (rim - a) * (0.40 * np.exp(-((0.90 - r) / 0.13) ** 2) * (r < 0.90))[..., None]
    line = np.exp(-((r - 0.90) / 0.040) ** 4)
    a = a * (1 - line[..., None]) + (rim + (255 - rim) * 0.35 * np.exp(-((r - 0.90) / 0.018) ** 2)[..., None]) * line[..., None]
    a = np.where((r > 0.94)[..., None], rgb("#050406"), a)
    return picture(a, (0.985 - r) * S / 2 / 1.5)


def flat(name, pal):
    """An ability's sign: clean, not worn like the research signs, light on the dark disc."""
    s = Sign()
    SIGNS[name](s)
    y = grid()[1]
    return picture(ramp(0.72 - 0.30 * y, *pal["ink"]), np.asarray(s.im.resize((S, S), Image.LANCZOS), float) / 255)


def lit(im, k):
    """Brighter: a sculpt that has to stand out from a black ground."""
    c = im.convert("RGB").point(lambda v: min(255, round(255 * (v / 255) ** (1 / k))))
    c.putalpha(im.getchannel("A"))
    return c


def ability(sub, spec, pal):
    pal = dict(pal, rim=pal.get("rim") or pal["sculpt"]["rim"])
    im = sub if spec["subject"] in SIGNS else sized(lit(crisp(sub), 1.3), spec.get("share", 0.80), *spec.get("shift", (0, 0)))
    return stack(disc(pal), behind(im, 3, 11, pal["rim"], 0.45), behind(im, 3, 2, "#050406", 1), im)


STYLES = {"ability": ability, "card": card, "cut": cut, "passive": passive, "strat": strat}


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
            if v["subject"] not in SIGNS and v["subject"] not in seen:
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
            if v["style"] == "sign":
                im = sign(v["subject"], v, pal)
            else:
                im = STYLES[v["style"]](flat(v["subject"], pal) if v["subject"] in SIGNS else Image.open(os.path.join(tmp, v["subject"] + ".png")).convert("RGBA"), v, pal)
            im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(os.path.join(out, n + ".png"), optimize=True)
            print(n, v["style"], v["subject"])


if __name__ == "__main__":
    main()
