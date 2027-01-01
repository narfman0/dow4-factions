#!/usr/bin/python3
"""film_frames.py <run dir> <out dir> [n]      a film's raw pictures, one by one, for faults that last a single frame (docs/small-faults.md, 4)

Run with [Test] FilmRate=0 (every frame of the game is filmed) and DonorWatch=true, and use it before the .rgbz pictures are deleted.
- <out dir>/swap-<run>-<picture>.jpg: the pictures around each frame in which a collapse takes a standing building's place (factions.log names them), n after it (12).
- On the screen, for each film: the pictures that differ most from the one before AND from one 1 to 4 later, while those two are alike. A stock barracks for one
  frame gives 16 to 20, a quiet film under 1; an explosion's flash can give more, so look at the picture."""
import glob, os, re, sys, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

run, out = sys.argv[1].rstrip("/"), sys.argv[2]
os.makedirs(out, exist_ok=True)
W, H, COLS, BEFORE, AFTER = 640, 360, 4, 3, int(sys.argv[3]) if len(sys.argv) > 3 else 12
FONT = ImageFont.truetype("/usr/share/fonts/open-sans/OpenSans-Bold.ttf", 20)
raw = lambda p: np.frombuffer(zlib.decompress(open(p, "rb").read()), np.uint8).reshape(720, 1280, 3)
films = {}
for p in sorted(glob.glob(run + "/factions/uf_*.rgbz")):
    films.setdefault(os.path.basename(p).rsplit("_", 1)[0], []).append(p)
if not films:
    sys.exit(f"{run}: no raw pictures (factions/uf_*.rgbz)")

log = open(run + "/factions/factions.log", errors="replace").read()
for what, pic in re.findall(r"collapse of (\S+ e\d+) first there.*film picture of this frame: (uf_\S+)", log):
    fr = films.get(pic.rsplit("_", 1)[0], [])
    names = [os.path.basename(p)[:-5] for p in fr]
    if pic not in names:
        print(f"{what}: picture {pic} is missing (dropped?)")
        continue
    k = names.index(pic); a = max(0, k - BEFORE); part = fr[a:k + AFTER + 1]
    sheet = Image.new("RGB", (COLS * W, -(-len(part) // COLS) * H)); d = ImageDraw.Draw(sheet)
    for i, p in enumerate(part):
        at = (i % COLS * W, i // COLS * H); swap = a + i == k
        sheet.paste(Image.fromarray(raw(p)[::-1]).resize((W, H)), at)
        d.text((at[0] + 8, at[1] + 4), names[a + i] + (f"  {what}" if swap else ""), font=FONT, fill="red" if swap else "yellow", stroke_width=2, stroke_fill="black")
    f = f"{out}/swap-{os.path.basename(run)}-{pic}.jpg"; sheet.save(f, quality=88); print(f"{what}: {f}")

diff = lambda x, y: float(np.abs(x - y).mean())
for name, fr in films.items():
    a = [raw(p)[::4, ::4].astype(np.int16) for p in fr]
    r = sorted(((max(min(diff(a[i], a[i - 1]), diff(a[i], a[i + k])) - diff(a[i - 1], a[i + k]) for k in (1, 2, 3, 4)), os.path.basename(fr[i])[:-5])
                for i in range(1, len(a) - 4)), reverse=True)
    print(f"{name}: {len(fr)} pictures, most like a flash: " + ", ".join(f"{n} {v:.1f}" for v, n in r[:3]))
