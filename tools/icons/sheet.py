#!/usr/bin/env python3
"""All icons of a pack on one page, large and at the size of a 1080p HUD (56 pixels), to look them over.

    /usr/bin/python3 tools/icons/sheet.py <folder with the pictures> <out.png> [name ...]
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

BACK, SLOT = (24, 25, 29), (33, 34, 38)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    src, out, names = sys.argv[1], sys.argv[2], sys.argv[3:]
    names = names or sorted(f[:-4] for f in os.listdir(src) if f.endswith(".png"))
    pics = [(n, Image.open(os.path.join(src, n + ".png")).convert("RGBA")) for n in names]
    pics.sort(key=lambda p: -p[1].width)  # the wide ones first
    try:
        font = ImageFont.truetype("/usr/share/fonts/google-noto/NotoSans-Regular.ttf", 15)
    except OSError:
        font = ImageFont.load_default()
    page, x, y = Image.new("RGB", (1500, 6000), BACK), 12, 12
    d = ImageDraw.Draw(page)
    for n, im in pics:
        w = im.width + 12 + im.width * 56 // im.height
        if x + w > page.width:
            x, y = 12, y + im.height + 34
        page.paste(SLOT, (x, y, x + im.width, y + im.height))
        page.paste(im, (x, y), im)
        s = im.resize((im.width * 56 // im.height, 56), Image.LANCZOS)
        at = (x + im.width + 6, y + im.height - 56)
        page.paste(SLOT, at + (at[0] + s.width, at[1] + 56))
        page.paste(s, at, s)
        d.text((x, y + im.height + 4), n, (200, 200, 205), font)
        x += w + 14
    page.crop((0, 0, page.width, y + 240)).save(out)


if __name__ == "__main__":
    main()
