"""beside_sheet.py <folder of beside.py> <design.jpg> <moves.jpg or -> <out.jpg>"""
import sys
from PIL import Image, ImageDraw, ImageFont
d, pic, mov, out = sys.argv[1:5]; F = lambda s, b=True: ImageFont.truetype("/usr/share/fonts/open-sans/OpenSans-%s.ttf" % ("Bold" if b else "Regular"), s); W = 2340; rows = (("front", "from the front"), ("back", "from behind"), ("side", "from the side"), ("above", "from above, 45 degrees like the game")); p = Image.open(pic).convert("RGB"); ph = int(W * .62 * p.height / p.width); m = Image.open(mov).convert("RGB") if mov != "-" else None; mh = int(W * m.height / m.width) if m else 0
S = Image.new("RGB", (W, 90 + ph + 70 + 820 * 4 + 400 + (mh + 60 if m else 0) + 20), (28, 27, 25)); D = ImageDraw.Draw(S); D.text((20, 18), "The Defiler: bound souls. Today's model and the new one, in the size of the game", font=F(40), fill="white"); y = 90; S.paste(p.resize((int(W * .62), ph)), (0, y)); x = int(W * .62) + 30
for i, t in enumerate(("The picture it was built from", "(third round, with your changes):", "", "- turret of jagged slabs, no tank", "- heavy forged feet with talons", "- the gun's beast is blind", "- more old gold, torn plates", "- rear: furnace door, iron star,", "  broken exhaust pipes", "- flat belly, flat rear")): D.text((x, y + 20 + i * 52), t, font=F(32, i < 2), fill=(235, 225, 205))
y += ph + 12; D.text((20, y), "TODAY (borrowed model)", font=F(36), fill=(255, 205, 90)); D.text((W // 2 + 20, y), "NEW (our own)", font=F(36), fill=(255, 205, 90)); y += 58
for n, t in rows:
    for i, tag in enumerate(("old", "new")): im = Image.open(f"{d}/{tag}_{n}.png").convert("RGB"); S.paste(im, (i * (W // 2) + 10, y))
    D.text((24, y + 8), t, font=F(28), fill="white", stroke_width=3, stroke_fill="black"); y += 820
D.text((20, y), "small = true size on a 1920 x 1080 screen, large = twice as big", font=F(28), fill="white"); y += 44
for i, tag in enumerate(("old", "new")): im = Image.open(f"{d}/{tag}_game.png").convert("RGB"); S.paste(im.resize((460, 320), Image.LANCZOS), (i * (W // 2) + 30, y)); S.paste(im, (i * (W // 2) + 560, y + 80))
y += 350
if m: D.text((20, y), "How it moves (Blender)", font=F(36), fill=(255, 205, 90)); S.paste(m.resize((W, mh)), (0, y + 54))
S.save(out, quality=88); print(out, S.size)
