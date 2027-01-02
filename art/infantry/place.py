"""place.py <figure.json> <work dir> <out.jpg>: the figure as build.py will lay him out, body without the dropped parts, everything attached, weapon and things in his hands, joints as lines; in seconds, before any
bake. Run it with the python that glview.py names."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figure, glview as G, skeleton as SK
from mathutils import Euler, Matrix, Vector
from PIL import ImageDraw
F = figure.read(sys.argv[1]); W = sys.argv[2]; S = int(os.environ.get("SIZE", 800)); v = G.View(S, S); num = lambda q: int("".join(c for c in q["name"].split(".")[0].split("_")[-1] if c.isdigit()) or 0); T = []
s = G.Glb(os.path.join(W, F["parts"]), F["yaw"], images=False); z = np.concatenate([p["pos"][:, 2] for p in s.prims]); k0, lo = 1 / (z.max() - z.min()), z.min()
T += [((p["pos"] - (0, 0, lo)) * k0, p["nrm"], p["uv"], p["idx"], (.17, .15, .14)) for p in s.prims if num(p) not in F.get("drop", [])]
def add(path, yaw, f, R, twist=()):
    g = G.Glb(os.path.join(W, path), yaw)
    for lo, hi, a in twist:
        q = np.concatenate([p["pos"] for p in g.prims]); m = ((q > lo) & (q < hi)).all(1); c = (q[m].min(0) + q[m].max(0)) / 2; r = np.array(Matrix.Rotation(math.radians(a), 3, "Z"))
        for p in g.prims: m = ((p["pos"] > lo) & (p["pos"] < hi)).all(1); p["pos"][m] = (p["pos"][m] - c) @ r.T + c; p["nrm"][m] = p["nrm"][m] @ r.T
    q = np.concatenate([p["pos"] for p in g.prims]); f = f(q)
    for p in g.prims: T.append((f(p["pos"]), p["nrm"] @ R.T, p["uv"], p["idx"], g.pics[p["mat"]]))
for w in F.get("attach", []):
    k = w["scale"]; k = np.array(k if isinstance(k, list) else [k] * 3); R = np.array(Euler([math.radians(x) for x in w.get("turn", (0, 0, 0))]).to_matrix()); add(w["glb"], w.get("yaw", -90), lambda q, k=k, R=R, w=w: lambda p: (p * k) @ R.T + w["at"], R, w.get("twist", ()))
for w in [F["weapon"]] * ("weapon" in F) + F.get("props", []):
    def lay(q, w=w):
        k = w["length"] / np.ptp(q[:, 0]); mid = np.array([(q[:, 0].max() + q[:, 0].min()) / 2, (q[:, 1].max() + q[:, 1].min()) / 2, q[:, 2].min()]); return lambda p: (p - mid - w["grip"]) * k @ R.T + w["fist"]
    m = Vector(w["points"]).normalized(); up = Vector(w["top"]); up = (up - m * up.dot(m)).normalized(); R = np.array(Matrix((-m, up.cross(-m), up)).transposed()); add(w["glb"], w["yaw"], lay, R)
J = SK.skeleton(getattr(SK, F["skeleton"]), **{k: tuple(v) for k, v in F.get("joints", {}).items()}); high = float(os.environ.get("HIGH", 1.35)); m = np.array((0, 0, high * .44)); L = []
for a, e in ((0, 0), (90, 0), (180, 0), (270, 0), (-35, 45), (145, 45)):
    im = v.draw(T, m + G.way(a, e) * 6, m, high=high, floor=None, bg=(.78, .8, .83)); d = ImageDraw.Draw(im)
    if os.environ.get("JOINTS"):
        for h, t, p in J.values(): d.line([v.at(h), v.at(t)], fill="cyan", width=2); x, y = v.at(h); d.ellipse([x - 3, y - 3, x + 3, y + 3], fill="yellow")
    L.append(im)
G.grid(L, 3).save(sys.argv[3], quality=90)
