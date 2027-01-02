"""reel.py <out dir> <old.glb>:<its height in metres> <new.glb>:<height>[,<new.glb>:<height> ...] "caption=old clip=new clip" ...   Old beside new without Blender and without the game: reel.mp4, sheet_clips.jpg
(four moments of every clip) and sheet_still.jpg (each figure from the front, the side, behind, the height of the game's camera, and as a bare outline at the size it has on the player's screen).
Run it with the python that glview.py names. A squad of new men stands in a row, the old one left of them. Height "x1.2" = a factor instead. Falls are played once and held."""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import glview as G
GAP, FPS = 2.3, 30


def man(s):
    p, h = s.rsplit(":", 1); g = G.Glb(p); z = np.concatenate([p_ for _, p_, _ in g.skinned()]); g.k = float(h[1:]) if h[0] == "x" else float(h) / (z[:, 2].max() - z[:, 2].min()); return g


def main():
    out, old, new, *rows = sys.argv[1:]; os.makedirs(out, exist_ok=True); M = [man(old), *[man(x) for x in new.split(",")]]; X = [(i - (len(M) - 1) / 2) * GAP for i in range(len(M))]; W, H = 1280, 560; v = G.View(W, H); S = []; F = G.FONT(24)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", os.path.join(out, "reel.mp4")], stdin=subprocess.PIPE); mid = np.array((0, 0, 1.25))
    for r in rows:
        cap, *clips = r.split("="); clips = [clips[0], *[clips[1]] * (len(M) - 1)]; once = cap.startswith(("death", "fall")); L = [g.length(c) for g, c in zip(M, clips)]; n = int((max(L) + .8 if once else max(3., 2 * max(L) if max(L) < 2.5 else max(L))) * FPS); keep = [int(n * t) for t in ((.1, .3, .5, .95) if once else (.05, .3, .5, .7))]; pics = []
        for f in range(n):
            t = f / FPS; T = []
            for g, c, l, x in zip(M, clips, L, X): T += G.things(g, c, min(t, l) if once else t % l, (x, 0, 0), 0, g.k)
            im = v.draw(T, mid + G.way(28, 22) * 13, mid, fov=24, span=12); d = ImageDraw.Draw(im); d.text((W / 2, 12), cap, font=F, fill="white", stroke_width=2, stroke_fill="black", anchor="ma"); d.text((20, 12), "NOW", font=F, fill="white", stroke_width=2, stroke_fill="black"); d.text((W - 20, 12), "NEW", font=F, fill="white", stroke_width=2, stroke_fill="black", anchor="ra"); ff.stdin.write(im.tobytes())
            if f in keep: pics.append(im.resize((W // 2, H // 2), Image.LANCZOS))
        S.append(G.grid(pics, 4)); print(cap, n, "pictures", flush=True)
    ff.stdin.close(); ff.wait(); G.grid(S, 1).save(os.path.join(out, "sheet_clips.jpg"), quality=88)
    w, h = 460, 560; v = G.View(w, h); idle = rows[0].split("=")[1:]; idle = [idle[0], *[idle[1]] * (len(M) - 1)]; C = []; m = np.array((0, 0, 1.55))
    for a, e in ((0, 4), (90, 4), (180, 4), (-35, 48)):
        for g, c in zip(M, idle): C.append(v.draw(G.things(g, c, 0, size=g.k), m + G.way(a, e) * 20, m, high=4.3, span=8, bg=(.60, .62, .65)))
    for dark in (True, False):          # the normal game camera shows a man about 95 points high
        for g, c in zip(M, idle): s = G.View(150, 150); t = [(p, n, u, f, (.04, .04, .04, 3) if dark else l) for p, n, u, f, l in G.things(g, c, 0, size=g.k)]; im = s.draw(t, m + G.way(-35, 48) * 20, m, high=4.3, span=8, bg=(.60, .62, .65), floor=None if dark else (.20, .19, .175)); o = Image.new("RGB", (w, 170), (153, 158, 166)); o.paste(im, ((w - 150) // 2, 10)); C.append(o.resize((w, 170)))
    k = len(M); R = [C[i * k:(i + 1) * k] for i in range(6)]; o = Image.new("RGB", (w * k, h * 4 + 170 * 2 + 44), "white"); y = 44; d = ImageDraw.Draw(o)
    for i in range(k): d.text((i * w + w / 2, 8), "NOW" if not i else "NEW" + (f" {i}" if k > 2 else ""), font=F, fill="black", anchor="ma")
    for r in R: [o.paste(x, (i * w, y)) for i, x in enumerate(r)]; y += r[0].size[1]
    o.save(os.path.join(out, "sheet_still.jpg"), quality=90)


if __name__ == "__main__": main()
