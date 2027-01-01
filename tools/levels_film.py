#!/usr/bin/python3
"""levels_film.py <run dir> <out folder>      the films of tools/levels_test.sh: levels.mp4 (today's mesh beside the dense one, then the game's camera zooming) and levels.jpg

"duo-" films show both meshes by turns, name-own and name-near; here they run side by side. TRIS="2,659 16,398": their triangles. SKIP=name,name leaves films out. The frame times go to stdout as a table."""
import glob, os, re, subprocess, sys, zlib
from PIL import Image, ImageDraw, ImageFont

run, out = sys.argv[1].rstrip("/") + "/factions/", sys.argv[2]
os.makedirs(out, exist_ok=True)
W, H, FPS = 1280, 720, 24
TRIS = os.environ.get("TRIS", "2,260 13,995").split()
font = lambda s: ImageFont.truetype("/usr/share/fonts/open-sans/OpenSans-Bold.ttf", s)
films = {}
for p in sorted(glob.glob(run + "uf_*.rgbz")):
    _, n, name, ms = os.path.basename(p)[:-5].split("_")
    films.setdefault(name, []).append((int(ms), p))
load = lambda p: Image.frombytes("RGB", (W, H), zlib.decompress(open(p, "rb").read())).transpose(Image.FLIP_TOP_BOTTOM)
text = lambda im, at, t, s=26: ImageDraw.Draw(im).text(at, t, font=font(s), fill="white", stroke_width=2, stroke_fill="black")
# film, caption, the left edge of the half that is shown, from and to (seconds)
PAIRS = [("stand", "Standing", 560, 0, 5), ("close", "Close up", 330, 0, 9), ("run", "Running", 320, 0, 9), ("fight", "Fighting Choppa Boys", 0, 0, 5.5), ("death", "Dying", 320, 0, 9),
         ("behemoth", "Scheme Behemoth", 0, 0, 9), ("kraken", "Scheme Kraken", 320, 0, 9)]
ZOOMS = [("zoom-in", "The game's own camera, zooming in"), ("zoom-out", "and out again")]


def at(fr, ms):
    return min(fr, key=lambda x: abs(x[0] - ms))[1]


def scenes():
    for name, what, left, start, end in PAIRS:
        if name in os.environ.get("SKIP", "").split(","):
            continue
        a, b = films.get(name + "-own"), films.get(name + "-near")
        if not a or not b:
            print("no film", name); continue
        t0, t1 = max(a[0][0], b[0][0], start * 1000), min(a[-1][0], b[-1][0], end * 1000)

        def pic(ms, a=a, b=b, what=what, left=left):
            im = Image.new("RGB", (W, H))
            for i, (fr, t) in enumerate(((a, f"Today (Retribution's, {TRIS[0]} triangles)"), (b, f"New (our own, {TRIS[1]} triangles)"))):
                im.paste(load(at(fr, ms)).crop((left, 0, left + W // 2, H)), (i * W // 2, 0))
                text(im, (i * W // 2 + 14, 10), t, 22)
            ImageDraw.Draw(im).line((W // 2, 0, W // 2, H), fill="white", width=2)
            text(im, (14, H - 44), what)
            return im
        yield name, t0, t1, pic
    for name, what in ZOOMS:
        fr = films.get(name)
        if not fr:
            print("no film", name); continue

        def pic(ms, fr=fr, what=what):
            im = load(at(fr, ms)); text(im, (14, H - 44), what); return im
        yield name, fr[0][0], fr[-1][0], pic


ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "21",
                       "-pix_fmt", "yuv420p", "-movflags", "+faststart", out + "/levels.mp4"], stdin=subprocess.PIPE)
rows = []
for name, t0, t1, pic in scenes():
    for k in range(int((t1 - t0) / 1000 * FPS)):
        ff.stdin.write(pic(t0 + k * 1000 / FPS).tobytes())
    rows.append([pic(t0 + (t1 - t0) * x).resize((960, 540)) for x in (.2, .7)])
ff.stdin.close(); ff.wait()
sheet = Image.new("RGB", (1920, 540 * len(rows)))
for y, r in enumerate(rows):
    for x, im in enumerate(r):
        sheet.paste(im, (x * 960, y * 540))
sheet.save(out + "/levels.jpg", quality=88)
log = open(run + "factions.log", errors="replace").read()
print("\n".join(l for l in log.splitlines() if re.search(r"frames |zoom: |levels: |level tyr", l)))
