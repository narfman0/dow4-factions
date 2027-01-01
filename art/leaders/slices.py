"""Cuts through a model of onepiece.py, level by level, in its own colours: python slices.py <src dir> <out.jpg> <x0,x1,y0,y1> <z> <z> ...     (python with scipy's numpy and PIL)"""
import sys
import numpy as np
from PIL import Image, ImageDraw
d, out, box, zs = sys.argv[1], sys.argv[2], [float(t) for t in sys.argv[3].split(",")], [float(t) for t in sys.argv[4:]]; z = np.load(d + "/mesh.npz"); T, col = z["v"][z["f"]], z["col"]; S = 900 / (box[1] - box[0]); W, H = 900, int((box[3] - box[2]) * S); n = min(3, len(zs)); im = Image.new("RGB", (n * W, -(-len(zs) // n) * H), (70, 70, 70)); dr = ImageDraw.Draw(im); st = .1 if box[1] - box[0] > .6 else .05
for i, h in enumerate(zs):
    ox, oy = i % n * W, i // n * H; X = lambda p: (ox + (p[0] - box[0]) * S, oy + (box[3] - p[1]) * S)
    for q in np.arange(np.ceil(box[0] / st) * st, box[1], st): dr.line([X((q, box[2])), X((q, box[3]))], fill=(110, 110, 110)); dr.text((X((q, 0))[0] + 2, oy + 12), f"{q:.2f}", fill="yellow")
    for q in np.arange(np.ceil(box[2] / st) * st, box[3], st): dr.line([X((box[0], q)), X((box[1], q))], fill=(110, 110, 110)); dr.text((ox + 2, X((0, q))[1] - 11), f"{q:.2f}", fill="cyan")
    s = T[:, :, 2] - h; at = np.nonzero((s.min(1) < 0) & (s.max(1) >= 0))[0]
    for k in at:
        t, q = T[k], s[k]; P = [t[a] + (t[b] - t[a]) * (q[a] / (q[a] - q[b])) for a, b in ((0, 1), (1, 2), (2, 0)) if (q[a] < 0) != (q[b] < 0)]
        if len(P) == 2 and box[0] < P[0][0] < box[1] and box[2] < P[0][1] < box[3]: dr.line([X(P[0]), X(P[1])], fill=tuple(int(c) for c in np.minimum(col[k] ** .45 * 255 * 1.1, 255)), width=3)
    dr.text((ox + 40, oy + 24), f"z {h}", fill="white")
im.save(out, quality=88)
