#!/usr/bin/env python3
"""parts_sheet.py <work dir>: the four pictures of parts.py with numbers and joints -> <work dir>/build/parts.jpg (needs Pillow, which Blender lacks)"""
import json, sys
from PIL import Image, ImageDraw, ImageFont
W = sys.argv[1]; L = json.load(open(W + "/build/parts.json")); f = ImageFont.load_default(20); S = 1100; cut = (0, 0, S, S); ims = []
for v in "FLBR":
    im = Image.open(f"{W}/build/parts_{v}.png").convert("RGB"); d = ImageDraw.Draw(im)
    for p, q in L[v]["lines"]: d.line([p[0] * S, p[1] * S, q[0] * S, q[1] * S], fill="white", width=3); d.ellipse([p[0] * S - 5, p[1] * S - 5, p[0] * S + 5, p[1] * S + 5], outline="white", width=3)
    for n, (x, y, c) in L[v]["labels"].items():
        if c >= 3: d.text((x * S, y * S), n, font=f, fill="yellow", stroke_width=3, stroke_fill="black", anchor="mm")
    b = Image.eval(im, lambda t: t).convert("L").point(lambda t: 0 if 60 < t < 68 else 255).getbbox() or cut; ims.append(im.crop((max(0, b[0] - 8), 0, min(S, b[2] + 8), S)))
r = Image.new("RGB", (max(ims[0].width + ims[1].width, ims[2].width + ims[3].width), 2 * S)); x = y = 0
for i, im in enumerate(ims): r.paste(im, (x, y)); x += im.width; (x, y) = (0, S) if i == 1 else (x, y)
r.save(W + "/build/parts.jpg", quality=88); print(r.size)
