"""Armour from fields: a plate is a shell under a surface, cut by a region, with a rolled rim along the cut.

A field f(P) is a signed distance (negative inside). `region` fields are negative where the plate stays."""
import numpy as np
from leader import K
F = np.float32
A3 = lambda v: np.asarray(v, float)


def even(f, e=.003):
    """the field divided by its slope, so that thicknesses and rims come out equal everywhere"""
    def g(P):
        d = f(P); s = np.stack([f(P + (np.eye(3)[i] * e).astype(F)) - d for i in range(3)], 1) / e
        return d / np.clip(np.linalg.norm(s, axis=1), .25, 4)
    return g


def inter(*fs): return lambda P: np.maximum.reduce([f(P) for f in fs])
def union(*fs): return lambda P: np.minimum.reduce([f(P) for f in fs])
def sunion(k, *fs):
    def g(P):
        d = fs[0](P)
        for f in fs[1:]: d = K.smin(d, f(P), k)
        return d
    return g
def grow(f, r): return lambda P: f(P) - F(r)
def neg(f): return lambda P: -f(P)
def half(p, n):
    """negative on the side n points away from"""
    p, n = A3(p).astype(F), K.unit(n).astype(F); return lambda P: (P - p) @ n


class Limb:
    """A tapering body round the line a-b. prof: (share of the length, half width, depth in front, depth behind); p = squareness."""
    def __init__(self, a, b, front, prof, p=2.4, caps=True):
        self.a, self.b = A3(a), A3(b); self.L = np.linalg.norm(self.b - self.a); self.z = (self.b - self.a) / self.L
        y = A3(front) - self.z * (A3(front) @ self.z); self.y = y / np.linalg.norm(y); self.x = np.cross(self.y, self.z); self.p, self.caps = p, caps
        pr = np.asarray(prof, float); self.t = np.linspace(pr[0, 0], pr[-1, 0], 80); s = K.smooth_path(pr, 400); s = s[np.argsort(s[:, 0])]; self.r = [np.interp(self.t, s[:, 0], s[:, i]) for i in (1, 2, 3)]
    def loc(self, P):
        q = P - self.a.astype(F); return q @ self.x.astype(F), q @ self.y.astype(F), (q @ self.z.astype(F)) / self.L
    def __call__(self, P):
        X, Y, u = self.loc(P); rx, rf, rb = (np.interp(u, self.t, r).astype(F) for r in self.r); ry = np.where(Y > 0, rf, rb)
        n = ((np.abs(X) / rx) ** self.p + (np.abs(Y) / ry) ** self.p) ** (1 / self.p); d = (n - 1) * np.minimum(rx, ry)
        return np.maximum(d, (np.abs(u - (self.t[0] + self.t[-1]) / 2) - (self.t[-1] - self.t[0]) / 2) * self.L).astype(F) if self.caps else d.astype(F)
    def along(self, u0=None, u1=None):
        """region between two shares of the length"""
        def g(P):
            u = self.loc(P)[2]; d = np.full(len(P), -9., F)
            if u0 is not None: d = np.maximum(d, (u0 - u) * self.L)
            if u1 is not None: d = np.maximum(d, (u - u1) * self.L)
            return d.astype(F)
        return g
    def point(self, u, deg, out=0.0):
        """place on the surface at share u, deg round from the front towards x"""
        d = self.y * np.cos(np.radians(deg)) + self.x * np.sin(np.radians(deg)); o = self.a + self.z * u * self.L
        return K.trace(even(self), [o], [d], far=.8)[0] + d * out, d
    def M(self, u=0.0):
        m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = self.x, self.y, self.z, self.a + self.z * u * self.L; return m


class Smith:
    """Collects meshes per material and part."""
    def __init__(self, R, fast): self.R, self.fast, self.parts = R, fast, {}; self.h = 1.9 if fast else 1.0
    def part(self, name, mat): k = f"{name}.{mat.name}"; return self.parts.setdefault(k, K.Part(k))   # one colour per part: parts are baked apart
    def add(self, part, VF, mat, bone=None, weights=None, M=None, attrs=None): self.part(part, mat).add(VF, mat, bone=bone, weights=weights, M=M, attrs=attrs)
    def mesh(self, part, f, box, h, mat, bone=None, weights=None, M=None, smooth=2, attrs=None, band=8):
        """box = (low, high) corner; h = step of the full sculpt in metres"""
        S = K.Shape(); S.add(f, 0); V, Q = S.mesh(box[0], box[1], h * self.h, smooth=smooth, band=band)
        if not len(V): raise ValueError(f"{part}: nothing in the box")
        w = weights(V) if callable(weights) else weights
        self.add(part, (V, [Q]), mat, bone, w, M, attrs(V) if callable(attrs) else attrs); return V
    def plate(self, part, surf, region, box, mat, rim, bone=None, weights=None, thick=.02, roll=.011, h=.006, lift=0.0, rim_part=None):
        """shell just under `surf` (raised by lift) where region < 0, and a rolled rim along the cut; rim=None leaves it out"""
        s, g = even(grow(surf, lift)), even(region); T = max(thick, 2.6 * h * self.h)
        self.mesh(part, lambda P: np.maximum(np.maximum(s(P), -s(P) - F(T)), g(P)), box, h, mat, bone, weights, attrs=lambda V: {"edge": np.clip(1 + g(V.astype(F)) / .055, 0, 1)})
        if rim is not None:
            r = max(roll, 1.35 * h * self.h); self.mesh(rim_part or part + "_trim", lambda P: np.hypot(s(P) + F(r * .35), g(P) + F(r * .3)) - F(r), box, h, rim, bone, weights)
    def studs(self, part, pts, r, mat, bone):
        for p, n in pts: self.add(part, K.lathe([(r, -r * .4), (r, r * .25), (r * .75, r * .7), (r * .3, r * .95)], 10, K.frame(p, n)), mat, bone)
    def finish(self, sharp=None):
        for p in self.parts.values(): p.object(self.R.arm, sharp)


def collar(S, part, mat, bone, pts, out, down, n=46, rows=3, L=.12, r=.021, seed=3):
    """fur as big sculpted locks: rows of overlapping, bent, tapering clumps along a closed line `pts`, pointing `out` and `down`"""
    g = np.random.default_rng(seed); P = K.smooth_path(pts, 400, closed=True); c = P.mean(0)
    for j in range(rows):
        for i in range(n):
            p = P[int((i + .5 * (j % 2) + g.uniform(-.25, .25)) / n * 400) % 400]; o = (p - c) * np.array([1, 1, 0]); o = o / np.linalg.norm(o); sd = np.cross([0, 0, 1], o); l = L * g.uniform(.75, 1.25); a = p + np.array([0, 0, .034 * (rows - 1 - j) * -1 + .034]) - o * .004 * j; d = o * out + np.array([0, 0, -down]) + sd * g.uniform(-.35, .35)
            q = K.smooth_path([a, a + (d * .55 + o * .35) * l * .6, a + d * l * .8 - np.array([0, 0, .25 * l]), a + d * l * .9 - np.array([0, 0, .62 * l]) + sd * g.uniform(-.02, .02)], 9); S.add(part, K.tube(q, r * g.uniform(.8, 1.25) * np.array([.7, .95, 1.05, 1.0, .9, .74, .54, .30, .04]), 7, up=o, squash=.55), mat, bone)


def chain_weights(R, bones, V, soft=.35):
    """weights along a chain of bones, blended over a share `soft` of the shorter neighbour at each joint"""
    V = np.asarray(V, float); w = [np.ones(len(V))]
    for i in range(1, len(bones)):
        j = R.J[bones[i]][0]; d = K.unit(R.dir(bones[i]) + R.dir(bones[i - 1])); b = soft * min(R.len(bones[i]), R.len(bones[i - 1])); t = K.sstep(-b, b, (V - j) @ d); w.append(w[-1] * t); w[i - 1] = w[i - 1] - w[-1]
    return {b: x for b, x in zip(bones, w)}


def skull(jaw=True):
    """a skull field about 1 high, facing -Y, base of the cranium at 0"""
    s = K.Shape(); s.add(K.ellipsoid((0, .1, .62), (.33, .42, .36))); s.add(K.ellipsoid((0, -.16, .42), (.25, .22, .28)), .08); s.add(K.rbox((0, -.27, .2), (.12, .09, .1), rnd=.05), .06)
    for x in (-1, 1): s.add(K.cone((x * .1, -.33, .56), (x * .27, -.22, .52), .055, .05), .04); s.add(K.cone((x * .2, -.27, .33), (x * .29, .0, .36), .05, .035), .04)
    for x in (-1, 1): s.cut(K.ellipsoid((x * .135, -.4, .44), (.095, .16, .088)), .02); s.cut(K.ellipsoid((x * .33, -.06, .5), (.06, .17, .13)), .05)
    s.cut(K.cone((0, -.42, .35), (0, -.42, .27), .02, .05), .01)
    for i in range(-3, 4): s.cut(K.cone((i * .034, -.4, .19), (i * .034, -.4, .06), .007), .004)
    if jaw:
        for x in (-1, 1): s.add(K.cone((x * .24, -.02, .22), (x * .2, -.12, .0), .05, .05), .03); s.add(K.cone((x * .2, -.12, .0), (0, -.31, -.05), .05, .06), .03)
    return s


def solid(G, keep, t):
    """a membrane: grid of points G[nu, nv, 3], cells kept where `keep`[nu-1, nv-1], thickness t[nu, nv]; open edges and holes get walls"""
    nu, nv = G.shape[:2]; n = K.grid_normals(G); I = np.arange(nu * nv).reshape(nu, nv); q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1)[keep]; o = nu * nv
    V = np.concatenate([(G + n * t[..., None] / 2).reshape(-1, 3), (G - n * t[..., None] / 2).reshape(-1, 3)]); e = np.concatenate([q[:, [a, (a + 1) % 4]] for a in range(4)]); key = np.sort(e, 1) @ np.array([o, 1]); _, inv, c = np.unique(key, return_inverse=True, return_counts=True); b = e[c[inv.ravel()] == 1]
    F_ = np.concatenate([q, q[:, ::-1] + o, np.stack([b[:, 1], b[:, 0], b[:, 0] + o, b[:, 1] + o], 1)]); used, new = np.unique(F_, return_inverse=True); return V[used], [new.reshape(F_.shape)], used
