#!/usr/bin/python3
"""finished_sheet.py <run dir of avatar_film.sh> <out.jpg>: draft beside finished model beside the game, avatar and tower; below, the tower's states. Needs the draft pictures
(README.md) and `art/leaders/build.sh <leader> look body q` for both."""
import glob, os, sys, zlib
from PIL import Image, ImageDraw, ImageFont

run, out = sys.argv[1] + "/factions/", sys.argv[2]
A, L = os.path.expanduser("~/.cache/dow4-build/avatars/"), os.path.expanduser("~/.cache/dow4-build/leaders/")
F = lambda s: ImageFont.truetype("/usr/share/fonts/open-sans/OpenSans-Bold.ttf", s)
LIFT = [round(255 * (i / 255) ** (1 / 1.35)) for i in range(256)] * 3


def frame(name, s):
    f = sorted((int(p[:-5].rsplit("_", 1)[1]), p) for p in glob.glob(f"{run}uf_*_{name}_*.rgbz")); p = min(f, key=lambda q: abs(q[0] - s * 1000))[1]
    return Image.frombytes("RGB", (1280, 720), zlib.decompress(open(p, "rb").read())).transpose(Image.FLIP_TOP_BOTTOM).point(LIFT)


def fit(im, w, h):
    im = im.convert("RGB"); k = max(w / im.width, h / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); x, y = (im.width - w) // 2, (im.height - h) // 2; return im.crop((x, y, x + w, y + h))


W, H = 700, 700; S = Image.new("RGB", (3 * W, 2 * (H + 44) + 2 * 394 + 88), (24, 26, 22)); d = ImageDraw.Draw(S)
def put(im, x, y, w, h, text): S.paste(fit(im, w, h), (x, y + 44)); d.text((x + 12, y + 6), text, font=F(24), fill=(225, 230, 200))
shot = lambda n, box: Image.open(f"{run}order_{n}.png").crop(box)
put(Image.open(A + "c_q.png"), 0, 0, W, H, "Draft C, The Drowned Bell"); put(Image.open(L + "last_toll/r/body_q.png"), W, 0, W, H, "Finished: The Last Toll"); put(shot("3_game_camera", (740, 230, 1240, 730)), 2 * W, 0, W, H, "In a match, the player's camera")
y = H + 44; put(Image.open(A + "t1_q.png"), 0, y, W, H, "Draft 1, The Crooked Finger"); put(Image.open(L + "rotting_belfry/r/body_q.png"), W, y, W, H, "Finished: Rotting Belfry"); put(shot("5_belfry", (640, 480, 1110, 950)), 2 * W, y, W, H, "In a match, the player's camera")
y += H + 44
for i, (n, s, t) in enumerate((("built", 24, "Under construction"), ("goes-in", 11, "After the first squad"), ("bell", 20, "Full, the bell tolls"), ("bell", 41, "He comes"), ("fight", 2.3, "He strikes"), ("falls", 9, "He has fallen"))): put(frame(n, s), i % 3 * W, y + i // 3 * 438, W, 394, t)
S.save(out, quality=88); print(S.size)
