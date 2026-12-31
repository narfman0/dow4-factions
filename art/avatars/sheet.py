#!/usr/bin/python3
"""The sheet with all drafts:  sheet.py <picture folder> <out.jpg>"""
import glob, sys
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1:3]; W = 2400; BG, FG, DIM, HOT = (22, 24, 22), (236, 238, 228), (176, 184, 166), (170, 235, 90)
def font(s, bold=False): return ImageFont.truetype(FONT[bold], s)
FONT = {b: next(f for p in (["*Sans-Bold.ttf", "*Sans*Bold*.ttf"] if b else ["*Sans-Regular.ttf", "*Sans*Regular*.ttf"]) for f in sorted(glob.glob("/usr/share/fonts/**/" + p, recursive=True)) if "Mono" not in f and "Italic" not in f and "Condensed" not in f) for b in (False, True)}
BLOCKS = [("The avatar, The Last Toll", "12 m high, all three", [
    ("a", "A   The Bellringer", ["Walks on his knuckles. The bell hangs between", "huge shoulders, the hood sits low in front."]),
    ("b", "B   The Walking Gallows", ["Thin and bent. The bell swings free under the", "arched spine, the head hangs far out in front."]),
    ("c", "C   The Drowned Bell", ["He is inside the bell, it covers him to the knees.", "The arms come out through rusted holes."])], "line_avatars", ["A", "B", "C"], (-27, -12, 3, 16.5, 32), 116, 5),
    ("The tower, Rotting Belfry", "15 m high, all three (headquarters 16.5 m, Daemon Pit 12 m)", [
    ("t1", "1   The Crooked Finger", ["One tower bends over the pit,", "the largest bell hangs from its tip."]),
    ("t2", "2   The Three Gallows", ["Three masts of different height lean past", "each other, one bell each."]),
    ("t3", "3   The Drowned Steeple", ["Three crooked storeys sink into the pit,", "a bell in each, mostly hidden from above."])], "line_towers", ["1", "2", "3"], (-35, -15, 5, 19.5, 36), 135, 1.5)]
im = Image.new("RGB", (W, 6000), BG); d = ImageDraw.Draw(im); y = 36
d.text((40, y), "Death Guard: drafts for the avatar and his tower", FG, font(64, True)); y += 86
d.text((40, y), "Rough shapes to choose from, not finished models. Pick one letter and one number.", DIM, font(38)); y += 84
for title, sub, items, line, names, X, dist, cx in BLOCKS:
    d.text((40, y), title, HOT, font(54, True)); d.text((40 + d.textlength(title, font(54, True)) + 30, y + 14), sub, DIM, font(38)); y += 88
    for i, (f, name, text) in enumerate(items):
        p = Image.open(f"{D}/{f}_q.png").convert("RGB"); w = W // 3 - 8; p = p.resize((w, int(p.height * w / p.width))); p = p.crop((0, int(p.height * 0.06), w, int(p.height * 0.97))); x = i * (W // 3) + 4; im.paste(p, (x, y))
        d.text((x + 20, y + p.height + 12), name, FG, font(46, True))
        for k, t in enumerate(text): d.text((x + 20, y + p.height + 76 + 44 * k), t, DIM, font(33))
    y += p.height + 184
    d.text((40, y), "The same from the game's camera height, for size:", DIM, font(38)); y += 58
    p = Image.open(f"{D}/{line}.png").convert("RGB").resize((W, int(W * 0.94 / 3))); im.paste(p, (0, y))
    for n, x in zip(names + ["Mortarion 7.6 m", "Daemon Pit 12 m"], X):          # label under each thing: camera 50 mm on a 36 mm film, looking down 45 degrees
        px = W / 2 + (x - cx) / (dist * 0.93) * 50 / 36 * W; f = font(60 if len(n) == 1 else 34, True); tw = d.textlength(n, f); q = min(max(px - tw / 2, 10), W - tw - 10); d.text((q, y + (14 if len(n) == 1 else 26)), n, FG, f, stroke_width=4, stroke_fill=(0, 0, 0))
    d.text((W / 2 + ((X[3]) - cx) / (dist * 0.93) * 50 / 36 * W - 150, y + p.height - 60), "Plague Marines 2.7 m", FG, font(32), stroke_width=3, stroke_fill=(0, 0, 0)); y += p.height + 60
im.crop((0, 0, W, y)).save(OUT, quality=86); print(OUT, W, y)
