#!/usr/bin/env python3
"""death_sheet.py <run dir> [scene...]   (/usr/bin/python3: needs Pillow; ffmpeg for the films)

Films of tools/death_test.sh (<run>/factions/uf_<scene>_<model>_<ms>.rgbz) -> <run>/deaths/<scene>_<model>.jpg: twelve pictures around the
death, their time counted from it, and <scene>_<model>.mp4 in real time. The death is the "[scene N at T s]" of the log's "vehicle dies"
line, else the time the unit left the simulation."""
import glob
import os
import re
import subprocess
import sys
import zlib

from PIL import Image, ImageDraw

run = sys.argv[1]
only = {int(x) for x in sys.argv[2:]}
log = open(os.path.join(run, "factions", "factions.log"), errors="replace").read().replace("\r", "")
died = {}
for m in re.finditer(r"vehicle dies: .*\[scene (\d+) at ([\d.]+) s\]", log):
    died.setdefault(int(m[1]), float(m[2]))
scene = None
for line in log.splitlines():
    m = re.search(r"deaths (\d+): film of", line)
    if m:
        scene = int(m[1])
    m = re.search(r"is gone from the simulation at ([\d.]+) s", line)
    if m and scene is not None:
        died.setdefault(scene, float(m[1]))

films = {}
for p in glob.glob(os.path.join(run, "factions", "uf_*.rgbz")):
    m = re.match(r"uf_(\d+)_(\w+)_(\d+)\.rgbz", os.path.basename(p))
    if m:
        films.setdefault((int(m[1]), m[2]), []).append((int(m[3]) / 1000, p))
out = os.path.join(run, "deaths")
os.makedirs(out, exist_ok=True)


def load(p):
    return Image.frombytes("RGB", (1280, 720), zlib.decompress(open(p, "rb").read())).transpose(Image.FLIP_TOP_BOTTOM)


for (n, kind), f in sorted(films.items()):
    if only and n not in only:
        continue
    f.sort()
    at = died.get(n)
    print(n, kind, len(f), "frames", f"{f[0][0]:.1f}-{f[-1][0]:.1f} s, death", at)
    sheet = Image.new("RGB", (4 * 640, 3 * 360))
    d = ImageDraw.Draw(sheet)
    t0 = at if at is not None else f[0][0]
    end = f[-1][0] - t0
    for k, dt in enumerate((-.5, .3, .8, 1.3, 2, 3, 4.5, 6, 7.5, max(9, end - 5), end - 3, end)):
        t, p = min(f, key=lambda x: abs(x[0] - t0 - dt))
        x, y = k % 4 * 640, k // 4 * 360
        sheet.paste(load(p).resize((640, 360)), (x, y))
        d.text((x + 6, y + 6), f"{n:02} {kind} {t - t0:+.1f} s", fill="yellow")
    name = os.path.join(out, f"{n:02}_{kind}")
    sheet.save(name + ".jpg", quality=88)
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "15", "-i", "-",
                           "-c:v", "libx264", "-crf", "24", "-pix_fmt", "yuv420p", "-movflags", "+faststart", name + ".mp4"], stdin=subprocess.PIPE)
    i, last = 0, None
    for x in range(int((f[-1][0] - f[0][0]) * 15)):
        while i + 1 < len(f) and f[i + 1][0] - f[0][0] <= x / 15:
            i += 1
        if last is None or last[0] != i:
            last = (i, load(f[i][1]).tobytes())
        ff.stdin.write(last[1])
    ff.stdin.close()
    ff.wait()
