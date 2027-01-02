"""Movement of rider and horse in plain numbers (numpy only), for clips.py in Blender and for look.py on the graphics card.

Two sources. 1. Old clips of another skeleton with the same bone names (<work>/build/clips.npz, made by src/clips.py there): every bone takes the old bone's turn from rest and its own shift, on joints measured on our figure.
2. Falls written by hand: FALLS in falls.py. A clip is a list of (D, H) per frame: D[b] = turn of bone b against rest, H[b] = place of its joint, both in the world."""
import importlib, math, os, sys
import numpy as np
SKIP = ("bip02 ponytail1", "bip02 ponytail2")


def skeleton(W):
    """({bone: joint}, {bone: parent})"""
    sys.path.insert(0, os.path.join(W, "src")); J = importlib.import_module("joints").J; c = np.load(os.path.join(W, "build", "clips.npz")); N = [str(x) for x in c["names"]]; P = c["parent"]; keep = [n for n in N if n not in SKIP]; return {n: tuple(map(float, J[n])) for n in keep}, {n: (N[P[N.index(n)]] if P[N.index(n)] >= 0 else None) for n in keep}


def raster(out, at, res):
    """[(three places in points, number)] into a picture, a point's width of margin all round"""
    for q, n in at:
        lo, hi = np.maximum(np.floor(q.min(0)).astype(int) - 2, 0), np.minimum(np.ceil(q.max(0)).astype(int) + 3, res); X, Y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); inside = np.ones(X.shape, bool); s = np.sign((q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[1, 1] - q[0, 1]) * (q[2, 0] - q[0, 0])) or 1
        for i in range(3): a, b = q[i], q[(i + 1) % 3]; e = b - a; inside &= s * (e[0] * (Y - a[1]) - e[1] * (X - a[0])) / max(np.hypot(*e), 1e-9) > -1.5
        t = out[lo[1]:hi[1], lo[0]:hi[0]]; t[inside] = n


def rx(d): a = math.radians(d); return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
def ry(d): a = math.radians(d); return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
def rz(d): a = math.radians(d); return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
def E(p=0, y=0, r=0): return rz(y) @ rx(p) @ ry(r)          # pitch: head down / leg back, yaw to his left, roll: his left side down
def curve(keys, t):
    """smooth way through [(frame, values)] without overshoot"""
    T = np.array([k[0] for k in keys], float); Y = np.array([np.atleast_1d(np.array(k[1], float)) for k in keys])
    if len(T) == 1 or t <= T[0]: return Y[0]
    if t >= T[-1]: return Y[-1]
    h = np.diff(T)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y)
    if len(T) > 2: a, b = d[:-1], d[1:]; m[1:-1] = np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
    i = int(np.searchsorted(T, t, "right")) - 1; H = h[i, 0]; x = (t - T[i]) / H; return Y[i] * (2 * x**3 - 3 * x**2 + 1) + m[i] * H * (x**3 - 2 * x**2 + x) + Y[i + 1] * (3 * x**2 - 2 * x**3) + m[i + 1] * H * (x**3 - x**2)
def about(axis, d): k = np.asarray(axis, float); k = k / np.linalg.norm(k); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); a = math.radians(d); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def proj(M): u, _, v = np.linalg.svd(M); r = u @ v; return r if np.linalg.det(r) > 0 else u @ np.diag((1, 1, -1)) @ v


class Body:
    def __init__(s, W):
        s.J, s.par = skeleton(W); s.N = list(s.J); s.ix = {n: i for i, n in enumerate(s.N)}; s.P = np.array([s.ix[s.par[n]] if s.par[n] else -1 for n in s.N]); s.new = np.array([s.J[n] for n in s.N]); c = np.load(os.path.join(W, "build", "clips.npz")); N0 = [str(x) for x in c["names"]]; at = [N0.index(n) for n in s.N]; rot = lambda m: m[..., :3, :3] / np.cbrt(np.linalg.det(m[..., :3, :3]))[..., None, None]
        R0 = c["rest"][at]; I0 = np.linalg.inv(rot(R0)); old = R0[:, :3, 3]; s.old = {}
        for k in c.files:
            if k.startswith("clip_"): s.old[k[5:]] = [s.fit(m[at], rot, I0, old) for m in c[k]]
        f = os.path.join(W, "build", "low.npz"); s.v = None
        if os.path.exists(f): z = np.load(f); o = [list(map(str, z["names"])).index(n) for n in s.N]; s.v, s.f, s.uv, s.w = z["v"].astype(float), z["f"], z["uv"], z["w"][:, o].astype(float); s.who = s.w.argmax(1); s.kind = np.array(["lance" if s.N[i] == "energie_lance" else s.N[i][:5] for i in s.who])
    def fit(s, m, rot, I0, old):
        D = rot(m) @ I0; H = np.zeros((len(s.N), 3))
        for b, p in enumerate(s.P): H[b] = s.new[b] + (m[b, :3, 3] - old[b]) if p < 0 else H[p] + D[p] @ (s.new[b] - s.new[p]) + (m[b, :3, 3] - m[p, :3, 3] - D[p] @ (old[b] - old[p]))
        return D, H
    def skin(s, D, H, sel=slice(None)): w = s.w[sel]; return np.einsum("vb,bij,vj->vi", w, D, s.v[sel], optimize=True) + w @ (H - np.einsum("bij,bj->bi", D, s.new))
    def pose(s, L, root={}):
        """L {bone: turn against its parent}; root {bone: (turn in the world, place of the joint)} for what moves by itself (horse, rider, lance)"""
        D, H = np.zeros((len(s.N), 3, 3)), np.zeros((len(s.N), 3))
        for b, n in enumerate(s.N):
            p = s.P[b]
            if n in root: D[b], H[b] = root[n]; continue
            D[b] = (D[p] if p >= 0 else np.eye(3)) @ L.get(n, np.eye(3)); H[b] = H[p] + D[p] @ (s.new[b] - s.new[p]) if p >= 0 else s.new[b]
        return D, H
    def below(s, b):
        """bone b and everything that hangs on it"""
        out = [b]
        for i, p in enumerate(s.P):
            if p in out: out.append(i)
        return out
    def up(s, D, H, limbs, sel, floor=0., step=3., most=75):
        """limbs that would go through the floor are turned up about their own root joint"""
        for n in limbs:
            b = s.ix[n]; c = [x for x in s.below(b) if s.N[x] != "energie_lance"]; v = np.nonzero(sel & np.isin(s.who, c))[0]; done = 0
            while done < most:
                q = s.skin(D, H, v); i = q[:, 2].argmin()
                if q[i, 2] > floor - .012: break
                a = q[i] - H[b]; ax = np.cross(a, (0, 0, 1.)); l = np.linalg.norm(ax)
                if l < 1e-3: break
                R = about(ax, step); done += step
                for j in c: H[j] = H[b] + R @ (H[j] - H[b]); D[j] = R @ D[j]
        return D, H


def smooth(C, r, keep=()):
    """every turn and place averaged with its neighbours in time"""
    n = len(C); k = np.exp(-(np.arange(-r, r + 1) / (r * .55)) ** 2 / 2); out = []
    for f in range(n):
        i = np.clip(np.arange(f - r, f + r + 1), 0, n - 1); w = k / k.sum(); D = np.einsum("t,tbij->bij", w, np.stack([C[j][0] for j in i])); H = np.einsum("t,tbj->bj", w, np.stack([C[j][1] for j in i])); D = np.stack([proj(m) for m in D])
        for b in keep: D[b], H[b] = C[f][0][b], C[f][1][b]
        out.append((D, H))
    return out
