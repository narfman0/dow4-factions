"""Grid pictures of a model taken in by onepiece.py, to read joints and cuts off:

    python gridview.py <dir of onepiece.py> <out.png> [view=front,left,back,right,top] [box=x0,x1,y0,y1,z0,z1] [px=900] [color=parts|part:<k,k>|weights:<bone,..>|masks|scheme:..] [far]

Every face is a dot, the nearest wins; lines every 0.1, numbers every 0.2 (units of 6 m). box cuts away what lies outside, so a slice shows the inside."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onepiece import load
d, out = sys.argv[1:3]; o = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a); z, P, F, C, col = load(d); px = int(o.get("px", 900))
box = [float(v) for v in o["box"].split(",")] if "box" in o else [C[:, 0].min() - .05, C[:, 0].max() + .05, C[:, 1].min() - .05, C[:, 1].max() + .05, -.05, C[:, 2].max() + .05]; lo, hi = np.array(box[::2]), np.array(box[1::2])
N = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-15)[:, None]; col = col ** (1 / 2.2) if col.max() <= 1 and o.get("linear") else col; pal = np.array([[.6, .6, .6], [1, .2, .2], [.2, .8, .2], [.25, .45, 1], [1, .8, .1], [.9, .3, .9], [.2, .9, .9], [1, .55, .2], [.55, .35, .9], [.6, .9, .5], [.9, .6, .7], [.4, .6, .5]])
keep = ((C >= lo) & (C <= hi)).all(1); c_ = o.get("color", "")
if c_.startswith("part"):
    part = np.load(d + "/parts.npy"); col = np.where((part < 0)[:, None], [.05, .05, .05], pal[part % len(pal)])
    if ":" in c_: keep &= np.isin(part, [int(k) for k in c_[5:].split(",")]); col = z["col"]
if c_.startswith("weights"):
    w = np.load(d + "/weights.npz"); names = [str(n) for n in w["names"]]; want = c_[8:].split(",") if ":" in c_ else names; col = np.zeros_like(C)
    if ":" in c_:
        for i, b in enumerate(want): col += w["w"][F, names.index(b)].mean(1)[:, None] * pal[(i + 1) % len(pal)]
        col = col * .9 + .1
    else: col = pal[w["w"][F[:, 0]].argmax(1) % len(pal)]
if c_.startswith("scheme"):                                                # scheme:<first colour>:<new colour>  each r,g,b,r,g,b,r,g,b; shares z0 z1 z2 from weights.npz
    w = np.load(d + "/weights.npz"); q, t = (np.array([float(v) for v in a.split(",")]).reshape(3, 3) / 255 for a in c_[7:].split(":")); col = col.copy()
    for i in range(3): col += (w["z%d" % i][F].mean(1)[:, None] if "z%d" % i in w else 0) * np.minimum(1, col / np.maximum(q[i], .05)).min(1)[:, None] * (t[i] - q[i])
if c_ == "masks": w = np.load(d + "/weights.npz"); col = np.stack([w[k][F].mean(1) if k in w else np.zeros(len(F)) for k in ("z0", "hot", "z2")], 1) + .08
V = {"front": ((1, 0, 0), (0, 0, 1), (0, -1, 0)), "back": ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), "left": ((0, 1, 0), (0, 0, 1), (1, 0, 0)), "right": ((0, -1, 0), (0, 0, 1), (-1, 0, 0)), "top": ((1, 0, 0), (0, 1, 0), (0, 0, 1)), "under": ((1, 0, 0), (0, -1, 0), (0, 0, -1))}
ims = []
for v in o.get("view", "front,left").split(","):
    r, u, t = (np.array(a, float) for a in V[v]); a, b = C[keep] @ r, C[keep] @ u; A, B = np.sort([lo @ r, hi @ r]), np.sort([lo @ u, hi @ u]); k = px / max(A[1] - A[0], B[1] - B[0]); W, H = int((A[1] - A[0]) * k) + 1, int((B[1] - B[0]) * k) + 1; face = N[keep] @ t; s = C[keep] @ t; im = np.full((H * W, 3), .16); sh = .45 + .55 * np.clip(face * .8 + (N[keep] @ u) * .35 + .1, 0, 1); rgb = col[keep] * sh[:, None]; R = max(1, int(np.ceil(k * .0035)))
    X, Y = ((a - A[0]) * k).astype(int), ((B[1] - b) * k).astype(int); dep = np.full(H * W, -9.)
    for dx in range(R + 1):
        for dy in range(R + 1):
            q = np.clip(Y + dy, 0, H - 1) * W + np.clip(X + dx, 0, W - 1); np.maximum.at(dep, q, s)
    for dx in range(R + 1):
        for dy in range(R + 1): q = np.clip(Y + dy, 0, H - 1) * W + np.clip(X + dx, 0, W - 1); m = s >= dep[q] - 1e-9; im[q[m]] = rgb[m]
    im = Image.fromarray((np.clip(im.reshape(H, W, 3), 0, 1) * 255).astype(np.uint8)); dr = ImageDraw.Draw(im, "RGBA"); st = .1 if max(A[1] - A[0], B[1] - B[0]) > .8 else .05
    for g in np.arange(np.ceil(A[0] / st) * st, A[1], st): x = (g - A[0]) * k; big = abs(g / (2 * st) - round(g / (2 * st))) < .01; dr.line([(x, 0), (x, H)], fill=(255, 255, 255, 110 if abs(g) < .01 else 60 if big else 28)); big and dr.text((x + 2, H - 12), f"{g * np.sign(r.sum()):.2f}".rstrip("0").rstrip("."), fill=(255, 255, 0))
    for g in np.arange(np.ceil(B[0] / st) * st, B[1], st): y = (B[1] - g) * k; big = abs(g / (2 * st) - round(g / (2 * st))) < .01; dr.line([(0, y), (W, y)], fill=(255, 255, 255, 60 if big else 28)); big and dr.text((2, y - 11), f"{g * np.sign(u.sum()):.2f}".rstrip("0").rstrip("."), fill=(255, 255, 0))
    dr.text((W // 2, 2), v, fill=(255, 255, 255)); ims.append(im)
im = Image.new("RGB", (sum(i.width for i in ims) + 6 * len(ims), max(i.height for i in ims))); x = 0
for i in ims: im.paste(i, (x, 0)); x += i.width + 6
im.save(out)
