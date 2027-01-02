#!/usr/bin/env python3
"""parade_sheet.py <out dir of parade.py> <film.mp4> <sheet.jpg>: names and scenes onto the pictures, then the film and a sheet with three pictures a scene"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
T, film, sheet = sys.argv[1:4]; d = json.load(open(T + "/index.json")); N = len(d["names"]); F = "/usr/share/fonts/julietaula-montserrat-fonts/Montserrat-Bold.otf"; f, g = ImageFont.truetype(F, 26), ImageFont.truetype(F, 22); L = d["index"] + [["", d["frames"]]]; rows = []
for (n, a), (_, b) in zip(L, L[1:]):
    for i in range(a, b):
        p = f"{T}/{i:05d}.jpg"; im = Image.open(p); dr = ImageDraw.Draw(im); W = im.width
        for k, t in enumerate(d["names"]): dr.text((W * (k + .5) / N, im.height - 36), t, font=g, fill="white", stroke_width=2, stroke_fill="black", anchor="ma")
        dr.text((20, 14), n, font=f, fill="white", stroke_width=2, stroke_fill="black"); im.save(p, quality=92)
    r = Image.new("RGB", (3 * 800, 320)); [r.paste(Image.open(f"{T}/{a + int((b - a - 1) * t):05d}.jpg").resize((800, 320)), (k * 800, 0)) for k, t in enumerate((.25, .5, .98) if n.startswith("death") else (.08, .33, .6))]; rows.append(r)
o = Image.new("RGB", (2400, 320 * len(rows))); [o.paste(r, (0, i * 320)) for i, r in enumerate(rows)]; o.save(sheet, quality=88)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", T + "/%05d.jpg", "-c:v", "libx264", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart", film], check=True); print(film, round(d["frames"] / 30, 1), "s")
