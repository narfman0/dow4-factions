#!/usr/bin/env python3
"""Pictures of a tools/lang_test.sh run on one page per kind: what has text in it, cut out, one language beside the other.

    tools/lang_sheet.py <run dir> [out dir]        battle: panels and tooltips (sheet_<kind>.jpg); lobby: the rows and the commander's tooltip
"""
import collections
import glob
import os
import re
import sys

from PIL import Image, ImageDraw

CUT = {"hq": (1180, 600, 1920, 1080), "builder": (1180, 600, 1920, 1080), "squad": (1180, 380, 1920, 1080), "tip": (1000, 280, 1920, 1080), "lobby": (0, 0, 1920, 1080)}


def main():
    run = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else run
    os.makedirs(out, exist_ok=True)
    kinds = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(run, "factions", "*.png"))):
        m = re.match(r"(order|select|tip|lobby)_(\w\w-\w\w)(?:_(\w+?))?(?:_(\d+))?\.png$", os.path.basename(f))
        if m and os.path.getsize(f):
            kinds["_".join(x for x in (m.group(1), m.group(3), m.group(4)) if x)].append((m.group(2), f, CUT["tip" if m.group(1) == "tip" else m.group(3) or "lobby"]))
    for kind, files in sorted(kinds.items()):
        ims = [(lang, Image.open(f).convert("RGB").crop(box)) for lang, f, box in files]
        if kind.startswith("lobby"):
            ims = [(lang, im.resize((960, 540), Image.LANCZOS)) for lang, im in ims]
        w, h = ims[0][1].size
        cols = 2 if w > 800 else 3
        page = Image.new("RGB", (cols * (w + 6) + 6, -(-len(ims) // cols) * (h + 24) + 6), (24, 25, 29))
        for i, (lang, im) in enumerate(ims):
            x, y = 6 + i % cols * (w + 6), 6 + i // cols * (h + 24)
            page.paste(im, (x, y + 16))
            ImageDraw.Draw(page).text((x, y), lang, (235, 235, 235))
        page.save(os.path.join(out, f"sheet_{kind}.jpg"), quality=88)
        print(os.path.join(out, f"sheet_{kind}.jpg"), page.size, len(ims))


if __name__ == "__main__":
    main()
