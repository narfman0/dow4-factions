#!/usr/bin/python3
"""still_check.py <run dir> [sheet.jpg]      does a building stand still? For a run of "door_test.sh still" (or any with the orders film + turns).

Per film: in how many pictures the building jumps against the one before (a tile is 80 x 60 pixels; a jump = the pattern in more
than 15 % of the tiles in the middle changes), per
building of the log the number of different angles and places it had, and for the player's own screen how many pixels its parts moved against the ground.
The sheet shows, for each film, the picture before its largest jump, that one and the next."""
import csv, glob, os, re, sys, zlib
import numpy as np
from PIL import Image, ImageDraw

run = sys.argv[1].rstrip("/") + "/factions/"
load = lambda p: np.frombuffer(zlib.decompress(open(p, "rb").read()), np.uint8).reshape(720, 1280, 3)[::-1]


def shift(a, b):
    w = np.hanning(a.shape[0])[:, None] * np.hanning(a.shape[1])
    R = np.fft.rfft2((a - a.mean()) * w) * np.conj(np.fft.rfft2((b - b.mean()) * w))
    r = np.fft.irfft2(R / (abs(R) + 1e-6), a.shape)
    return np.array([x if x <= n // 2 else x - n for x, n in zip(np.unravel_index(r.argmax(), r.shape), r.shape)])


small = lambda a: a.reshape(360, 2, 640, 2).mean((1, 3))


def tiles(a):
    t = a.reshape(12, 30, 16, 40).transpose(0, 2, 1, 3)[2:9, 4:12].reshape(7, 8, -1)
    t = t - t.mean(2, keepdims=True)
    return t / (t.std(2, keepdims=True) + 2)                     # brightness does not count


films, rows = {}, []
for p in sorted(glob.glob(run + "uf_*.rgbz")):
    _, n, name, ms = os.path.basename(p)[:-5].split("_")
    films.setdefault(name, []).append(p)
for name, fs in films.items():
    was, ev = None, [0]
    for p in fs:
        a = load(p).mean(2)
        if was is not None:
            g = shift(was[80:600, :240], a[80:600, :240])        # the camera itself may shake (a walker's steps): ground against ground first
            g = g if abs(g).max() <= 6 else g * 0
            ev.append((np.abs(tiles(small(was)) - tiles(small(np.roll(a, tuple(g), (0, 1))))).mean(2) > .35).mean())
        was = a
    ev = np.array(ev); k = int(ev.argmax()); rows.append((name, fs, k))
    print(f"film {name}: {len(fs)} pictures, the building jumps in {(ev > .15).sum()}; largest change {100 * ev.max():.0f} % of the middle")
for f in sorted(glob.glob(run + "turns_*.tsv")):
    by = {}
    for r in csv.DictReader(open(f), delimiter="\t"):
        by.setdefault((r["id"], r["entity"], r["model"]), []).append(r)
    for (i, e, m), v in by.items():
        u = lambda k: len({r[k] for r in v})
        print(f"{os.path.basename(f)[6:-4]}: {i} #{e} {m}: {len(v)} frames; building {u('root')} angle {u('root at')} place, our model {u('holder')} angle {u('holder at')} place; first joint {v[0]['first joint']} {u('first joint turned')} angles")
B = [(660, 300, 110, 180), (1150, 300, 110, 180), (880, 300, 160, 120), (860, 530, 200, 70)]; G = (420, 300, 150, 150)
shots = {}
for p in sorted(glob.glob(run + "player_*.png")):
    shots.setdefault(re.match(r"player_(.*)_\d+", os.path.basename(p))[1], []).append(p)
for name, fs in shots.items():
    F = [np.asarray(Image.open(p).convert("L"), np.float32) for p in fs]; out = []
    for a, b in zip(F, F[1:]):
        g, *m = [shift(a[y:y + h, x:x + w], b[y:y + h, x:x + w]) for x, y, w, h in [G] + B]
        out.append(int(max(abs(q - g).max() for q in m)))
    print(f"player's screen {name}: {len(fs)} pictures of successive frames, building against ground at most {max(out)} px {out}")
if len(sys.argv) > 2:
    sheet = Image.new("RGB", (3 * 480, 270 * len(rows))); d = ImageDraw.Draw(sheet)
    for y, (name, fs, k) in enumerate(rows):
        for x in range(3):
            j = min(max(k - 1 + x, 0), len(fs) - 1)
            sheet.paste(Image.fromarray(load(fs[j])).resize((480, 270)), (x * 480, y * 270)); d.text((x * 480 + 6, y * 270 + 4), f"{name}, picture {j}", fill="yellow")
    sheet.save(sys.argv[2], quality=90)
