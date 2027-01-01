#!/usr/bin/python3
"""swarm_look.py <run dir> <out folder>      the films of tools/swarm_look.sh: zoom.mp4, fight.mp4, close.mp4 (today's mesh left, the thinner one right), a sheet of
each, and stills.jpg (half out of the picture, enemy in the fog). Delete the run's factions/*.rgbz afterwards (several GB)."""
import glob, os, re, subprocess, sys, zlib
from PIL import Image, ImageDraw, ImageFont

run, out = sys.argv[1].rstrip("/") + "/factions/", sys.argv[2]
os.makedirs(out, exist_ok=True)
W, H, FPS = 1280, 720, 24
font = lambda s: ImageFont.truetype("/usr/share/fonts/open-sans/OpenSans-Bold.ttf", s)
films = {}
for p in sorted(glob.glob(run + "uf_*.rgbz")):
    _, n, name, ms = os.path.basename(p)[:-5].split("_")
    films.setdefault(name, []).append((int(ms), p))
load = lambda p: Image.frombytes("RGB", (W, H), zlib.decompress(open(p, "rb").read())).transpose(Image.FLIP_TOP_BOTTOM)
text = lambda im, at, t, s=24: ImageDraw.Draw(im).text(at, t, font=font(s), fill="white", stroke_width=2, stroke_fill="black")
NOW, LOW, FAR = "Today (2,660 / 2,260 triangles)", "Retribution's thinner mesh", "Generated far mesh (632 / 743)"
# film: scene, left film, right film, its caption, caption of the scene, left edge of the half shown
FILMS = {
    "zoom": [("zoomnow", "zoomsize", "Meshes by size on the screen", "The game's own camera, zooming in", 320), ("zoomnow", "zoomonscreen", "Fixed box, nothing skinned unseen", "The game's own camera, zooming in", 320)],
    "fight": [("standlow-own", "standlow-low", LOW, "150 standing, usual camera", 320), ("standfar-own", "standfar-far", FAR, "150 standing, usual camera", 320),
              ("fightlow-own", "fightlow-low", LOW, "Fight, usual camera", 320), ("fightfar-own", "fightfar-far", FAR, "Fight, usual camera", 320)],
    "close": [("closelow-own", "closelow-low", LOW, "Fight, far closer than the level is for", 320), ("closefar-own", "closefar-far", FAR, "Fight, far closer than the level is for", 320),
              ("deathlow-own", "deathlow-low", LOW, "Dying", 320), ("deathfar-own", "deathfar-far", FAR, "Dying", 320), ("behemothlow-own", "behemothlow-low", LOW, "Scheme Behemoth", 320), ("krakenfar-own", "krakenfar-far", FAR, "Scheme Kraken", 320)],
}
at = lambda fr, ms: min(fr, key=lambda x: abs(x[0] - ms))[1]
for film, scenes in FILMS.items():
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", f"{out}/{film}.mp4"], stdin=subprocess.PIPE)
    rows = []
    for a, b, right, what, left in scenes:
        if a not in films or b not in films:
            continue
        fa, fb = films[a], films[b]
        t0, t1 = max(fa[0][0], fb[0][0]), min(fa[-1][0], fb[-1][0])

        def pic(ms):
            im = Image.new("RGB", (W, H))
            for i, (fr, t) in enumerate(((fa, NOW), (fb, right))):
                im.paste(load(at(fr, ms)).crop((left, 0, left + W // 2, H)), (i * W // 2, 0))
                text(im, (i * W // 2 + 14, 10), t, 22)
            ImageDraw.Draw(im).line((W // 2, 0, W // 2, H), fill="white", width=2)
            text(im, (14, H - 44), what)
            return im
        for k in range(int((t1 - t0) / 1000 * FPS)):
            ff.stdin.write(pic(t0 + k * 1000 / FPS).tobytes())
        rows.append([pic(t0 + (t1 - t0) * x) for x in (.15, .8)])
        print(f"{film}: {a} | {b}: {len(fa)} and {len(fb)} pictures in {(t1 - t0) / 1000:.1f} s")
    ff.stdin.close()
    ff.wait()
    if rows:
        sheet = Image.new("RGB", (1920, 540 * len(rows)))
        for y, r in enumerate(rows):
            for x, im in enumerate(r):
                sheet.paste(im.resize((960, 540)), (x * 960, y * 540))
        sheet.save(f"{out}/{film}.jpg", quality=88)
shots = sorted(glob.glob(run + "order_edge*.png")) + [p for n in ("fog", "seen") for p in sorted(glob.glob(run + f"order_{n}-*.png"), reverse=n == "seen")]
if shots:
    sheet = Image.new("RGB", (1920, 540 * ((len(shots) + 1) // 2)))
    for i, p in enumerate(shots):
        im = Image.open(p).convert("RGB").resize((960, 540))
        text(im, (10, 8), os.path.basename(p)[6:-4], 20)
        sheet.paste(im, (i % 2 * 960, i // 2 * 540))
    sheet.save(f"{out}/stills.jpg", quality=88)
log = open(run + "factions.log", errors="replace").read()
print("\n".join(l[:400] for l in log.splitlines() if re.search(r"zoom: |levels: |level tyr|units box|members at tick| film \d+", l)))
