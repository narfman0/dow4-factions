"""parts_label.py <stem> <out.jpg>: the four pictures of parts.py on one page with the numbers"""
import json, sys
from PIL import Image, ImageDraw, ImageFont
s, out = sys.argv[1:3]; J = json.load(open(s + ".json")); f = ImageFont.truetype("/usr/share/fonts/julietaula-montserrat-fonts/Montserrat-Bold.otf", 19); g = Image.new("RGB", (2200, 2200)); k = 0
for n, L in J["labels"].items():
    im = Image.open(f"{s}_{n}.png").convert("RGB"); d = ImageDraw.Draw(im); d.text((8, 6), n, fill="white", font=f)
    for p, x, y, _ in L: d.text((x * 1100 - 10, y * 1100 - 10), p, fill="white", font=f, stroke_width=3, stroke_fill="black")
    g.paste(im, (k % 2 * 1100, k // 2 * 1100)); k += 1
g.save(out, quality=88)
