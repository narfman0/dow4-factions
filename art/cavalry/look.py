"""Poses and films of a rider without Blender: <python of art/infantry/glview.py> look.py <work dir> <out.jpg> clip:frame ...   (AZ=, EL=, SIZE=, COLS=, DIST=)   or   look.py <work dir> <out.mp4> clip ..."""
import os, subprocess, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "infantry"), *[x for x in (os.environ.get("GLVIEW"),) if x]]; import glview as G, moves, falls
from PIL import Image, ImageDraw
W = os.path.abspath(sys.argv[1]); B = moves.Body(W); C = falls.clips(B, os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else None); T = os.path.join(W, "build", "textures"); pic = {"base": Image.open(T + "/base.png").convert("RGB"), "orm": Image.open(T + "/orm.png").convert("RGB")}; uv = B.uv.reshape(-1, 2).copy(); uv[:, 1] = 1 - uv[:, 1]; FF = np.arange(len(B.f) * 3).reshape(-1, 3)
def thing(D, H_): q = B.skin(D, H_); return (q[B.f].reshape(-1, 3), G.normals(q, B.f)[B.f].reshape(-1, 3), uv, FF, pic), q
S = int(os.environ.get("SIZE", 420)); AZ = [float(x) for x in os.environ.get("AZ", "-55").split(",")]; EL = float(os.environ.get("EL", 16)); m = np.array((0, 0, 1.1)); DI = float(os.environ.get("DIST", 15))
if sys.argv[2].endswith("jpg"):
    v, L = G.View(S, S), []
    for a in sys.argv[3:]:
        n, f = a.split(":"); c = C[n]; t, q = thing(*c[min(int(f), len(c) - 1)])
        for az in AZ: im = v.draw([t], m + G.way(az, EL) * DI, m, fov=18, span=7); ImageDraw.Draw(im).text((5, 5), f"{a} low {q[:, 2].min():.2f}", fill="white", font=G.FONT(15)); L.append(im)
    G.grid(L, int(os.environ.get("COLS", 6))).save(sys.argv[2], quality=90)
else:
    v = G.View(960, 600); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "960x600", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
    for n in sys.argv[3:]:
        for D, H_ in C[n] * (1 if n.startswith("DIE") else 3) + ([C[n][-1]] * 20 if n.startswith("DIE") else []): im = v.draw([thing(D, H_)[0]], m + G.way(AZ[0], EL) * DI, m, fov=20, span=8); ImageDraw.Draw(im).text((10, 8), n, fill="white", font=G.FONT(20)); p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
# what goes through the floor, and the fastest turn of a bone within a frame
for n, c in C.items():
    lo = [B.skin(D, H_)[:, 2].min() for D, H_ in c]; t = [max((np.degrees(np.arccos(np.clip((np.trace(a[0][b].T @ c_[0][b]) - 1) / 2, -1, 1))), B.N[b]) for b in range(len(B.N))) for a, c_ in zip(c, c[1:])]; i = max(range(len(t)), key=lambda k: t[k]); print(f"{n:20s} {len(c):3d} frames, lowest {min(lo):.3f} at {int(np.argmin(lo))}, at the end {lo[-1]:.3f}, fastest turn {t[i][0]:.0f} at {i} {t[i][1]}")
