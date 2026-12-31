#!/usr/bin/env python3
"""The HUD pictures an Ork-donor pack cannot get by recolouring: its own word in the meter, its badge in place of the Ork skulls.

    ~/.cache/unitypy-venv/bin/python tools/make_hud.py <pack repo>... [--sheet FILE.png] [--game DIR] [--local]

pack.json "hud": "word" = seven letters, one per step of the meter (W A A A G H !); "to", "sat", "val", "from" recolour what is
left of the Ork frame around the badge, as the plugin does in the game (plugin/Hud.cs). The badge is out/cards/faction.png.
Reads the game's sprites from the interface atlas: with --game from an installed Dawn of War IV, else from the bundle named in
dow4-assets' index.jsonl (env DOW4_ASSETS, default ../dow4-assets).
Writes <repo>/out/hud/<id>/<sprite name>.png, which package_pack.py and boxmatch.sh take along; with --local
<repo>/out/override/hud/ and the badge of out/override/cards/, for a pack whose art each player converts (tools/retribution.py). The frames need no
picture: the plugin recolours them. The results are made from game art: keep them out of every repository.

How the letters are made: each slot of the meter is several pictures of one letter (silhouette, fill, metal overlay, glow
sprites) and the whole word exists as pictures too. One shape per slot is used in all of them, in the place and size the
Ork letter has there, coloured row by row like the Ork letter's paint and metal. A letter in hud_letters/<slot>-<letter>.png is
used as it is, so that a player's computer needs no font (--letters writes them, from Noto Sans, SIL Open Font License).
"""
import argparse
import json
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from hud_names import NEEDED, SLOTS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LETTERS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hud_letters")
ATLAS = "1ec1cc236b80cf1fa9a7d2bb7d82bb4c.bundle"   # the interface pictures in Patch 2; another name is searched for
FONTS = [f"/usr/share/fonts/google-noto/NotoSans-{w}Black.ttf" for w in ("ExtraCondensed", "Condensed", "SemiCondensed", "")]
# where the letters stand in the whole-word picture WAAAGH_Overlay (x, y, width, height), measured against the slots' own pictures
WORD_SIZE = (1943, 524)
WORD = {"W": (0, 88, 384, 412), "A1": (312, 216, 236, 276), "A2": (544, 192, 236, 300), "A3": (772, 164, 280, 332),
        "G": (1016, 120, 292, 376), "H": (1304, 64, 384, 436), "Exclamation": (1692, 4, 248, 516)}
EMBLEMS = {"ORK_HUD_RESOURCE_HEADER": 0.62, "ORK_HUD_STRATAGEMS_HEADICON": 0.8, "ORK_HUD_TLS_LOGO": 0.8}
GROWN = {"WAAAGH_BG": 14.0, "WAAAGH_Glow_0": 18.0}   # how far the outline stands outside the letters
ONE_LETTER = "WAAAGH_EdgeGlowMask_0"   # an effect's mask that shows the W alone


def read_sprites(bundle):
    import UnityPy
    found = {}
    for o in UnityPy.load(bundle).objects:
        if o.type.name == "Sprite" and re.match(r"WAAAGH|" + "|".join(EMBLEMS), o.peek_name() or ""):
            s = o.read()
            found[s.m_Name] = s.image.convert("RGBA")
    return found


def game_bundles(game):
    """The bundles of an installed game that may hold the interface atlas, the known one first, then by size (it has 130 MB)."""
    for sub in ("", "DawnOfWar4", os.path.join("DawnOfWar4", "DawnOfWar4"), ".."):   # "..": the folder of the exe was given
        base = os.path.join(game, sub, "Addressables", "Base")
        if os.path.isdir(base):
            files = [os.path.join(base, n) for n in os.listdir(base) if n.endswith(".bundle")]
            files = [(p, os.path.getsize(p)) for p in files]
            return [p for p, size in sorted(files, key=lambda f: (os.path.basename(f[0]) != ATLAS, abs(f[1] - 136e6))) if size < 1e9]
    return []


def sprites(game=None):
    if game:
        bundles = game_bundles(game)
        if not bundles:
            sys.exit(f"no Addressables/Base folder of Dawn of War IV under {game}")
        for p in bundles:
            found = read_sprites(p)
            if NEEDED <= set(found):
                return found
        sys.exit("the resource meter's pictures were not found in this version of Dawn of War IV")
    assets = os.environ.get("DOW4_ASSETS", os.path.join(ROOT, "..", "dow4-assets"))
    for line in open(os.path.join(assets, "index.jsonl"), encoding="utf-8"):
        d = json.loads(line)
        if any("IngameHUDAtlas" in c for c in d["containers"]):
            found = read_sprites(os.path.join(assets, "src", "Base", d["bundle"]))
            if NEEDED <= set(found):
                return found
    sys.exit("no IngameHUDAtlas in dow4-assets' index")


def bbox(a, level=0.16):
    ys, xs = np.where(a > level)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def blur(a, r):
    """Two box blurs of radius r; nothing lies outside the picture."""
    for _ in range(2):
        for axis in (0, 1):
            n = a.shape[axis]
            c = np.concatenate([np.zeros_like(a.take([0], axis), np.float64), np.cumsum(a, axis, np.float64)], axis)
            i = np.arange(n)
            a = ((c.take(np.minimum(i + r + 1, n), axis) - c.take(np.maximum(i - r, 0), axis)) / (2 * r + 1)).astype(np.float32)
    return a


class Shape:
    """One letter in one slot: the same uneven, hand-cut outline at every size."""

    def __init__(self, ch, slot, drawn=True):
        ready = os.path.join(LETTERS, f"{slot}-{ch}.png")
        if drawn and os.path.exists(ready):
            self.a = Image.open(ready).convert("L")
            return
        w, h = WORD[slot][2:]
        glyphs = []
        for font in FONTS:
            if not os.path.exists(font):
                continue
            f = ImageFont.truetype(font, 900)
            im = Image.new("L", (1400, 1400))
            ImageDraw.Draw(im).text((200, 100), ch, font=f, fill=255)
            glyphs.append(im.crop(im.getbbox()))
        if not glyphs:
            sys.exit("no Noto Sans Black font found")
        g = min(glyphs, key=lambda g: abs(np.log((g.width / g.height) / (w / h))))
        n = 600
        a = np.asarray(g.resize((n, n), Image.LANCZOS)).astype(np.float32) / 255
        pad = 40
        a = np.pad(a, pad)
        rng = np.random.default_rng(SLOTS.index(slot) * 100 + ord(ch))
        y, x = np.mgrid[0:n + 2 * pad, 0:n + 2 * pad].astype(np.float32)
        for cells, amp in ((3, 14), (9, 6)):   # a crooked letter, then a rough edge
            for axis in (x, y):
                f = Image.fromarray(rng.uniform(-1, 1, (cells, cells)).astype(np.float32), "F").resize(a.shape[::-1], Image.BILINEAR)
                axis += np.asarray(f) * amp * (1.0 if axis is y else h / w if h < w else 1.0)
        a = a[np.clip(y, 0, a.shape[0] - 1).astype(int), np.clip(x, 0, a.shape[1] - 1).astype(int)]
        b = bbox(a, 0.5)
        self.a = Image.fromarray((a[b[1]:b[3], b[0]:b[2]] * 255).astype(np.uint8))

    def put(self, size, box):
        """The mask (0..1) on a picture of this size, the letter filling the box."""
        x0, y0, x1, y1 = (int(round(v)) for v in box)
        im = Image.new("L", size, 0)
        im.paste(self.a.resize((max(1, x1 - x0), max(1, y1 - y0)), Image.LANCZOS), (x0, y0))
        return np.asarray(im).astype(np.float32) / 255


def swell(a, grow):
    """The shape with its outline moved out by so many pixels."""
    out = a.copy()
    for r in (grow, grow / 2) if grow >= 1 else ():
        for t in np.linspace(0, 2 * np.pi, 32, endpoint=False):
            dx, dy = int(round(np.cos(t) * r)), int(round(np.sin(t) * r))
            src = a[max(0, -dy):a.shape[0] - max(0, dy), max(0, -dx):a.shape[1] - max(0, dx)]
            dst = out[max(0, dy):a.shape[0] - max(0, -dy), max(0, dx):a.shape[1] - max(0, -dx)]
            np.maximum(dst, src, out=dst)
    return out


def rows(src, seen):
    """The colour and alpha of each row of the original's pixels in "seen" (their median), smoothed down the picture."""
    a = np.asarray(src).astype(np.float32) / 255
    ys = [y for y in range(a.shape[0]) if seen[y].sum() >= 4]
    if not ys:
        return np.zeros(a.shape, np.float32)
    med = np.array([np.median(a[y][seen[y]], 0) for y in ys])
    full = np.stack([np.interp(np.arange(a.shape[0]), ys, med[:, i]) for i in range(4)], -1)
    k = max(3, a.shape[0] // 40) | 1
    full = np.stack([np.convolve(np.pad(full[:, i], k // 2, "edge"), np.ones(k) / k, "valid") for i in range(4)], -1)
    return np.repeat(full[:, None], a.shape[1], 1).astype(np.float32)


def scratches(shape, seed):
    """Fine uneven grain, -1..1: the paint is worn, not a flat gradient."""
    rng = np.random.default_rng(seed)
    out = np.zeros(shape, np.float32)
    for ch, cw, amp in ((shape[0] // 40 + 2, shape[1] // 14 + 2, 0.5), (shape[0] // 5 + 2, shape[1] // 3 + 2, 0.3), (shape[0], shape[1], 0.2)):
        n = Image.fromarray((rng.uniform(0, 255, (ch, cw))).astype(np.uint8)).resize(shape[::-1], Image.BICUBIC)
        out += (np.asarray(n).astype(np.float32) / 127.5 - 1) * amp
    return out


def metal(src, face, side):
    """The metal overlay: a see-through face with a lit rim (the fill shines through) and a dark opaque side."""
    a = np.asarray(src).astype(np.float32) / 255
    al, lum = a[..., 3], a[..., :3].mean(-1)
    dark = (al > 0.75) & (lum < 0.22)
    edge = a[dark].mean(0) if dark.any() else np.array([0.12, 0.11, 0.1, 1.0])
    out = rows(src, (al > 0.1) & ~dark)
    out[..., :3] *= (1 + 0.12 * scratches(face.shape, 7))[..., None]
    r = max(1, face.shape[0] // 70)
    m = blur(face, r)
    lit = np.clip(np.roll(m, (-r, -r), (0, 1)) - m, 0, 1) * 1.6 * face     # the rim towards the light, upper left
    out[..., :3] += (1 - out[..., :3]) * np.clip(lit, 0, 0.55)[..., None]
    out[..., 3] = np.clip(out[..., 3] + lit * 0.3, 0, 1)
    k = face[..., None]
    mixed = out * k + np.broadcast_to(edge, out.shape) * (1 - k)
    return picture(mixed[..., :3], mixed[..., 3] * np.maximum(face, side))


def picture(rgb, alpha):
    return Image.fromarray((np.clip(np.concatenate([rgb, alpha[..., None]], -1), 0, 1) * 255).astype(np.uint8), "RGBA")


def extrude(face, dx, dy):
    """The face and its side: the shape swept to the lower right."""
    out = face.copy()
    n = max(1, int(max(dx, dy)))
    for i in range(1, n + 1):
        x, y = int(round(dx * i / n)), int(round(dy * i / n))
        np.maximum(out[y:, x:], face[:face.shape[0] - y, :face.shape[1] - x], out=out[y:, x:])
    return out


def bevel(rgb, mask, size):
    m = blur(mask, max(1, int(size)))
    light = np.roll(m, (-int(size), -int(size)), (0, 1)) - np.roll(m, (int(size), int(size)), (0, 1))
    return np.clip(rgb * (1 + 0.55 * np.clip(light, -1, 1))[..., None], 0, 1)


def letter(name, kind, shape, src, all_):
    slot = re.search(r"_(W|A1|A2|A3|G|H|Exclamation)(_|$)", name).group(1)
    a = np.asarray(src).astype(np.float32) / 255
    al = a[..., 3]
    box = bbox(al)
    over, fill = all_["WAAAGH!_LetterFill_%s_Overlay" % slot], all_["WAAAGH_LetterFill_%s" % slot]
    dx, dy = max(0, over.width - fill.width), max(0, over.height - fill.height)   # how deep the side is
    if kind == "Overlay":
        face = shape.put(src.size, (box[0], box[1], box[2] - dx, box[3] - dy))
        return metal(src, face, extrude(face, dx, dy))
    if kind == "Fill":
        mask = shape.put(src.size, box)
        paint = rows(src, al > 0.9)[..., :3] * (1 + 0.06 * scratches(al.shape, 3))[..., None]
        return picture(bevel(paint, mask, max(2, src.width / 90)), mask)
    grow = 0.0
    if kind in ("BG", "VFX"):   # wider than the letter itself: its outline, or its glow
        core = over if kind == "BG" else all_["WAAAGH!_VFXLetterSprite_%s_Flat" % slot]
        c = bbox(np.asarray(core)[..., 3] / 255.0)
        grow = max(0.0, ((box[2] - box[0]) - (c[2] - c[0])) / 2.0)
    k = (box[3] - box[1] - 2 * grow) / over.height
    face = shape.put(src.size, (box[0] + grow, box[1] + grow, box[2] - grow - dx * k, box[3] - grow - dy * k))
    mask = extrude(face, dx * k, dy * k)
    if kind == "BG":
        mask = swell(mask, grow)
    elif kind == "VFX":
        mask = np.clip(blur(swell(mask, grow * 0.6), max(1, int(grow * 0.35))), 0, 1)
    top = float(np.percentile(al[al > 0.16], 90))
    solid = a[al > 0.5][:, :3]
    return picture(np.ones(a.shape[:2] + (3,), np.float32) * (solid.mean(0) if len(solid) else 1.0), mask * top)


def whole(name, shapes, src):
    """WAAAGH_BG, _Overlay, _AlphaMask, ...: the word in one picture, letters where the Ork ones stand. Some are masks on black."""
    a = np.asarray(src).astype(np.float32) / 255
    opaque = a[0, 0, 3] > 0.9 and a[-1, -1, 3] > 0.9
    ink = a[..., :3].max(-1) if opaque else a[..., 3]
    b = bbox(ink)
    core = GROWN.get(name, 0.0)
    sx, sy = (b[2] - b[0] - 2 * core) / WORD_SIZE[0], (b[3] - b[1] - 2 * core) / WORD_SIZE[1]
    face, mask = np.zeros(ink.shape, np.float32), np.zeros(ink.shape, np.float32)
    for slot, (x, y, w, h) in WORD.items():
        x, y, w, h = b[0] + core + x * sx, b[1] + core + y * sy, w * sx, h * sy
        f = shapes[slot].put(src.size, (x, y, x + w * 0.94, y + h * 0.95))
        side = extrude(f, w * 0.06, h * 0.05)
        face = np.maximum(face * (1 - side), f)   # a letter stands in front of the one before it
        mask = np.maximum(mask, side)
    if name == "WAAAGH_Overlay":
        return metal(src, face, mask)
    mask = swell(mask, core)
    if name == "WAAAGH_Glow_0":
        mask = np.clip(blur(mask, 5), 0, 1)
    if opaque:
        return picture(np.repeat(mask[..., None], 3, -1) * float(ink.max()), np.ones_like(mask))
    return picture(np.ones(ink.shape + (3,), np.float32) * a[ink > 0.5][:, :3].mean(0), mask)


def one(shape, src):
    ink = np.asarray(src).astype(np.float32)[..., :3].max(-1) / 255
    mask = np.clip(blur(shape.put(src.size, bbox(ink)), 6), 0, 1)
    return picture(np.repeat(mask[..., None], 3, -1) * float(ink.max()), np.ones_like(mask))


def recolour(im, hud):
    """The hue shift of plugin/Hud.cs: colours between "from" become hue "to"."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32) / 255
    rgb = a[..., :3]
    mx, mn = rgb.max(-1), rgb.min(-1)
    d = np.maximum(mx - mn, 1e-6)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    lo, hi = hud.get("from", (10, 70))
    warm = (sat > hud.get("minSat", 0.25)) & (hue > lo) & (hue < hi)
    s, v = np.minimum(1, sat * hud.get("sat", 1)), mx * hud.get("val", 1)
    k = np.array([5.0, 3.0, 1.0])
    f = (k + hud["to"] / 60.0) % 6
    pure = np.clip(np.minimum(f, 4 - f), 0, 1)
    new = v[..., None] * (1 - s[..., None] * pure)
    out = np.where(warm[..., None], new, rgb)
    return picture(out, a[..., 3])


def emblem(src, scale, badge, hud):
    im = recolour(src, hud)
    side = int(min(im.size) * scale)
    b = badge.crop(badge.getbbox())
    b.thumbnail((side, side), Image.LANCZOS)
    at = ((im.width - b.width) // 2, (im.height - b.height) // 2)
    # the skull under it goes dark, or its eyes and teeth look through the badge
    a = np.asarray(im).astype(np.float32) / 255
    y, x = np.mgrid[0:im.height, 0:im.width]
    r = np.hypot(x - im.width / 2, y - im.height / 2)
    a[..., :3] *= (1 - 0.88 * np.clip((side / 2 + 6 - r) / 6, 0, 1))[..., None]
    im = Image.fromarray((a * 255).astype(np.uint8), "RGBA")
    im.alpha_composite(b, at)
    return im


def make(repo, art, local=False):
    pack = json.loads(re.sub(r"^\s*//.*$", "", open(os.path.join(repo, "pack", "pack.json"), encoding="utf-8").read(), flags=re.M))
    hud, word = pack.get("hud") or {}, (pack.get("hud") or {}).get("word", "")
    if pack["donor"] != "Ork" or len(word) != len(SLOTS):
        sys.exit(f"{pack['id']}: needs the Ork donor and a \"word\" of {len(SLOTS)} letters in pack.json \"hud\"")
    out_dir = os.path.join(repo, "out", "override") if local else os.path.join(repo, "out")
    badge = Image.open(os.path.join(out_dir, "cards", "faction.png")).convert("RGBA")
    shapes = {s: Shape(c, s) for s, c in zip(SLOTS, word)}
    out = {}
    for name, im in art.items():
        if name in EMBLEMS:
            out[name] = emblem(im, EMBLEMS[name], badge, hud)
        elif "_LetterFill_" in name or "_VFXLetterSprite_" in name:
            slot = re.search(r"_(W|A1|A2|A3|G|H|Exclamation)(_|$)", name).group(1)
            kind = "Flat" if name.endswith("_Flat") else "VFX" if "_VFX" in name else "BG" if name.endswith("_BG") else "Overlay" if name.endswith("_Overlay") else "Fill"
            out[name] = letter(name, kind, shapes[slot], im, art)
        elif name == ONE_LETTER:
            out[name] = one(shapes["W"], im)
        elif name.startswith("WAAAGH_"):
            out[name] = whole(name, shapes, im)
    to = os.path.join(out_dir, "hud") if local else os.path.join(out_dir, "hud", pack["id"])
    os.makedirs(to, exist_ok=True)
    for f in os.listdir(to):
        if f.endswith(".png") and f[:-4] not in out:
            os.remove(os.path.join(to, f))
    for name, im in out.items():
        im.save(os.path.join(to, name + ".png"), optimize=True)
    print(f"{pack['id']}: {word}, {len(out)} pictures in {to}")
    return pack["id"], out


def sheet(path, sets, art):
    names, cell = sorted(next(iter(sets.values()))), 220
    cols = 8
    rows = [("game", art)] + list(sets.items())
    im = Image.new("RGB", (cols * cell, (len(names) + cols - 1) // cols * len(rows) * 120), (70, 90, 110))
    d = ImageDraw.Draw(im)
    for i, n in enumerate(names):
        for k, (_, s) in enumerate(rows):
            p = s[n].copy()
            p.thumbnail((cell - 8, 100))
            x, y = i % cols * cell, (i // cols * len(rows) + k) * 120
            im.paste(p, (x, y + 14), p)
            d.text((x, y), n.replace("WAAAGH", "W"), fill="white")
    im.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repos", nargs="+")
    ap.add_argument("--sheet", help="all pictures beside the game's own, to look at")
    ap.add_argument("--game", help="folder of an installed Dawn of War IV to read the pictures from")
    ap.add_argument("--local", action="store_true", help="read and write below out/override (art converted by the player)")
    ap.add_argument("--letters", action="store_true", help="only draw the packs' letters from the font into tools/hud_letters")
    a = ap.parse_args()
    if a.letters:
        os.makedirs(LETTERS, exist_ok=True)
        for r in a.repos:
            word = json.load(open(os.path.join(os.path.expanduser(r), "pack", "pack.json"), encoding="utf-8"))["hud"]["word"]
            for slot, ch in zip(SLOTS, word):
                Shape(ch, slot, drawn=False).a.save(os.path.join(LETTERS, f"{slot}-{ch}.png"), optimize=True)
        return
    art = sprites(os.path.expanduser(a.game) if a.game else None)
    sets = dict(make(os.path.abspath(os.path.expanduser(r)), art, a.local) for r in a.repos)
    if a.sheet:
        sheet(a.sheet, sets, art)


if __name__ == "__main__":
    main()
