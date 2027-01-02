#!/usr/bin/python3
"""stage_film.py <run dir> <out.mp4> [name=caption[*speed][@from-to] ...]      the films of PlayerOrders "film" (debug/uf_NN_name_ms.rgbz), one after the other

With a list only those, in that order; *4 = four times as fast, *0.25 = four times slower, written on the picture; @2-9 = only these seconds. Without: all, under their names.
Also <out>.jpg, eight pictures a scene."""
import glob, os, re, subprocess, sys, zlib
from PIL import Image, ImageDraw, ImageFont

BRIGHT = float(os.environ.get("BRIGHT", 1))       # 1.4 = darker tones lifted (gamma), for a map at night; say so where the film is shown
LIFT = [round(255 * (i / 255) ** (1 / BRIGHT)) for i in range(256)] * 3

run, out = sys.argv[1].rstrip("/") + "/factions/", sys.argv[2]
W, H, FPS = 1280, 720, 24
F = lambda s: ImageFont.truetype("/usr/share/fonts/open-sans/OpenSans-Bold.ttf", s)
shots = {}
for p in sorted(glob.glob(run + "uf_*.rgbz")):
    _, n, name, ms = os.path.basename(p)[:-5].split("_")
    shots.setdefault((int(n), name), []).append((int(ms), p))
by = {name: fr for (_, name), fr in sorted(shots.items())}
want = [re.fullmatch(r"([\w-]+)=([^*@]*)(?:\*([\d.]+))?(?:@([\d.]+)-([\d.]+))?", a) for a in sys.argv[3:]] or None
scenes = [(m[1], m[2], float(m[3] or 1), float(m[4] or 0), float(m[5] or 1e9)) for m in want] if want else [(n, n, 1, 0, 1e9) for n in by]
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "23",
                       "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
load = lambda p: Image.frombytes("RGB", (W, H), zlib.decompress(open(p, "rb").read())).transpose(Image.FLIP_TOP_BOTTOM).point(LIFT)
sheet = Image.new("RGB", (4 * 480, len(scenes) * 540)); d2 = ImageDraw.Draw(sheet); total = 0
for row, (name, text, speed, a, b) in enumerate(scenes):
    fr = [(ms, p) for ms, p in by[name] if a * 1000 <= ms <= b * 1000]; t0, end = fr[0][0], fr[-1][0]; k = 0
    n = int((end - t0) / 1000 / speed * FPS)
    for i in range(n):
        ms = t0 + i * 1000 * speed / FPS
        while k + 1 < len(fr) and fr[k + 1][0] <= ms: k += 1
        im = load(fr[k][1]); d = ImageDraw.Draw(im); d.text((24, 16), text + (f"   ({speed:g}x speed)" if speed != 1 else ""), font=F(28), fill="white", stroke_width=3, stroke_fill="black"); ff.stdin.write(im.tobytes())
    print(f"{total / FPS:6.1f} s  {name}: {len(fr)} frames, {(end - t0) / 1000:.1f} s, {len(fr) / max((end - t0) / 1000, .1):.0f} a second"); total += n
    for j in range(8):
        ms, p = min(fr, key=lambda q: abs(q[0] - t0 - (end - t0) * (j + .5) / 8)); at = (j % 4 * 480, row * 540 + j // 4 * 270); sheet.paste(load(p).resize((480, 270)), at); d2.text((at[0] + 6, at[1] + 4), f"{name} {ms / 1000:.1f}", font=F(16), fill="yellow")
ff.stdin.close(); sheet.save(os.path.splitext(out)[0] + ".jpg", quality=88); sys.exit(ff.wait())
