#!/usr/bin/python3
"""sale_film.py <run dir of sale_test.sh or hull_test.sh> [<out dir>]   (/usr/bin/python3: needs Pillow; ffmpeg for the video)

One film of a squad's way from the build menu to the fight: the menu with its tooltip, the panel, then every scene [Test] UnitFilm recorded (walk, fight,
each ability), last the commander who joined it, or the squads a transport took in. Real speed, no sound. Writes <out>/film.mp4, sheet.jpg (eight pictures a scene) and index.txt."""
import glob, os, re, subprocess, sys, zlib
from PIL import Image, ImageDraw, ImageFont

RUN = sys.argv[1].rstrip("/"); D = RUN + "/factions/"; OUT = sys.argv[2] if len(sys.argv) > 2 else RUN; os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1280, 720, 24
F = lambda s: ImageFont.truetype("/usr/share/fonts/open-sans/OpenSans-Bold.ttf", s)
log = open(D + "factions.log", encoding="utf-8", errors="replace").read().replace("\r", "")
loc = {}
for l in open(D + "lockeys.tsv", encoding="utf-8", errors="replace"):
    c = l.rstrip("\r\n").split("\t")
    if len(c) > 1: loc.setdefault(c[0], c[1])


def title(key, *forms):
    return next((loc[f.format(key)] for f in forms if f.format(key) in loc), key)


paid = re.search(r"PAID for (\S+) at tick \d+: (\d+) requisition, (\d+) power", log)
if not paid: sys.exit("nothing was bought in this run")
unit = paid[1]; name = title(unit, "{}_name")
scenes = []
for m in re.finditer(r"unit film (\d+) (walk|fight|ability): unit #(\d+) (\S+?),? model (\w+)(?:, (\S+) > (\S+))?,", log):
    n, kind = int(m[1]), m[2]
    frames = sorted((int(p.rsplit("_", 1)[1][:-5]), p) for p in glob.glob(f"{D}uf_{n:02d}_*.rgbz"))
    used = re.search(rf"unit film {n:02d}: USED \S+ at (\d+) ms", log)
    if kind == "ability" and used and re.search(rf"unit film {n:02d} ability done: .* started by the game 0 times", log):
        print(f"left out: {m[6]} was ordered, but the enemy was upon them before it began")
        continue
    if frames: scenes.append(dict(n=n, kind=kind, frames=frames, ability=m[6], used=int(used[1]) if used else None,
                                  text={"walk": "walking", "fight": "fighting"}.get(kind) or title(m[6], "tooltip_{}_title", "{}_name")))
if not scenes: sys.exit("no scene with frames")
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "24",
                       "-preset", "fast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT + "/film.mp4"], stdin=subprocess.PIPE)
load = lambda p: Image.frombytes("RGB", (W, H), zlib.decompress(open(p, "rb").read())).transpose(Image.FLIP_TOP_BOTTOM)
done = 0; index = []; rows = []


def caption(im, small):
    d = ImageDraw.Draw(im)
    d.text((24, 16), name, font=F(30), fill="white", stroke_width=3, stroke_fill="black")
    d.text((24, 56), small, font=F(23), fill=(255, 190, 90), stroke_width=3, stroke_fill="black")
    return im


def mark(text):
    index.append(f"{int(done / FPS) // 60}:{int(done / FPS) % 60:02d} {text}")


def still(files, text, seconds):
    global done
    p = next((D + f for f in files if f and os.path.exists(D + f)), None)
    if not p: return print("no picture:", text)
    mark(text); b = caption(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS), text).tobytes()
    for _ in range(int(seconds * FPS)): ff.stdin.write(b)
    done += int(seconds * FPS)


tip = re.search(rf"tooltip menu (\d+) at [^\n]*\| {re.escape(name)}\n", log)
still([tip and f"tip_menu_{tip[1]}.png", "order_menu.png"], f"on sale for {paid[2]} requisition" + (f" and {paid[3]} power" if paid[3] != "0" else ""), 5)
still(["order_panel.png"], "bought: its panel", 4)
for s in scenes:
    fr = s["frames"]; end = fr[-1][0]; k = 0; last = None; mark(s["text"])
    for i in range(int(end / 1000 * FPS)):
        ms = i * 1000 / FPS
        while k + 1 < len(fr) and fr[k + 1][0] <= ms: k += 1
        t = s["text"] if s["kind"] != "ability" else s["text"] + (" (passive)" if s["used"] is None else ": used" if ms >= s["used"] else ": before")
        if last != (k, t): last = (k, t); buf = caption(load(fr[k][1]), t).tobytes()
        ff.stdin.write(buf); done += 1
    rows.append((s["text"], [min(fr, key=lambda q: abs(q[0] - end * (j + .5) / 8))[1] for j in range(8)]))
if glob.glob(D + "order_joined.png"): still(["order_joined.png"], "a commander has joined the squad", 4)
for f, words in (("20_empty", "three squads beside it"), ("21_full", "two are inside, the third finds no room"), ("22_drives", "drives off with them"), ("24_out", "unloaded: both beside it"),
                 ("25_thrown_out", "destroyed with both inside: thrown out")):   # hull_test.sh
    if os.path.exists(f"{D}order_{f}.png"): still([f"order_{f}.png"], words, 3)
ff.stdin.close()
if ff.wait(): sys.exit("ffmpeg failed")
open(OUT + "/index.txt", "w").write("\n".join(index) + "\n"); print("\n".join(index)); print(f"{done / FPS:.0f} s  {OUT}/film.mp4")
q = Image.new("RGB", (4 * 480, len(rows) * 2 * 270)); d = ImageDraw.Draw(q)
for y, (t, ps) in enumerate(rows):
    for x, f in enumerate(ps): q.paste(load(f).resize((480, 270), Image.LANCZOS), (x % 4 * 480, (y * 2 + x // 4) * 270))
    d.text((8, y * 540 + 4), f"{name}: {t}", font=F(20), fill="white", stroke_width=2, stroke_fill="black")
q.save(OUT + "/sheet.jpg", quality=88)
