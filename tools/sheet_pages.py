#!/usr/bin/env python3
"""Cut a tall contact sheet (tools/pack_sheet.sh) into pages of a few model rows, so a reviewer who can only open
a handful of pictures still sees every model at full size.

    sheet_pages.py <sheet.png> <row height in pixels> [rows per page, default 3]

Writes <sheet>-01.png, <sheet>-02.png, ... beside the sheet (rows 1-3, 4-6, ...); the sheet itself stays. Nothing
is deleted: pages with a higher number left by an earlier, longer sheet are named in the output so nobody reviews
them by mistake. Needs Pillow.
"""
import glob
import os
import re
import sys

from PIL import Image


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    path, row = sys.argv[1], int(sys.argv[2])
    per = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    Image.MAX_IMAGE_PIXELS = None
    sheet = Image.open(path)
    w, h = sheet.size
    rows = max(1, round(h / row))
    stem = path[:-4] if path.lower().endswith(".png") else path
    made = []
    for n, first in enumerate(range(0, rows, per), 1):
        box = (0, first * row, w, min(h, (first + per) * row))
        out = "%s-%02d.png" % (stem, n)
        sheet.crop(box).save(out)
        made.append(out)
    stale = sorted(f for f in glob.glob(glob.escape(stem) + "-[0-9][0-9].png") if f not in made
                   and re.fullmatch(r"-\d\d\.png", f[len(stem):]))
    print("PAGES_OK %s: %d rows on %d pages (%s .. %s)" % (os.path.basename(path), rows, len(made),
                                                         os.path.basename(made[0]), os.path.basename(made[-1])))
    if stale:
        print("  older pages left from a longer sheet, not part of this one: " + " ".join(os.path.basename(f) for f in stale))


if __name__ == "__main__":
    main()
