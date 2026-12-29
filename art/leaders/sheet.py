#!/usr/bin/python3
"""Contact sheets:  sheet.py rest <out.jpg> <px> <png>...   |   sheet.py clips <out.jpg> <film dir> <clip>...   (8 moments of each clip)"""
import sys, glob, os
from PIL import Image, ImageDraw
kind, out = sys.argv[1:3]
if kind == "rest":
    px, fs = int(sys.argv[3]), sys.argv[4:]; n = min(4, len(fs)); im = Image.new("RGB", (n * px, -(-len(fs) // n) * px)); d = ImageDraw.Draw(im)
    for i, f in enumerate(fs): im.paste(Image.open(f).convert("RGB").resize((px, px)), (i % n * px, i // n * px)); d.text((i % n * px + 6, i // n * px + 4), os.path.basename(f)[:-4], fill="yellow")
else:
    F, C, S = sys.argv[3], sys.argv[4:], 420; im = Image.new("RGB", (8 * S, len(C) * S)); d = ImageDraw.Draw(im)
    for r, c in enumerate(C):
        f = sorted(glob.glob(f"{F}/{c}_*.png"))
        for k in range(8): i = round(k * (len(f) - 1) / 7); im.paste(Image.open(f[i]).convert("RGB").resize((S, S)), (k * S, r * S)); d.text((k * S + 6, r * S + 4), os.path.basename(f[i])[:-4], fill="yellow")
im.save(out, quality=90)
