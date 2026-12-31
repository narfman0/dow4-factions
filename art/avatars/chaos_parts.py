"""Shared shapes and materials for the drafts of the other four Chaos packs (World Eaters, Thousand Sons, Emperor's Children, Black Legion).

Units and directions as in parts.py: 1 = 6 metres, faces -Y, its left side is +X. Everything is made here; no other model goes in."""
import math
import numpy as np
import kit as K
from kit import A, Shape, Part, Nodes, cone, ellipsoid, sphere, torus, rbox, tube, smooth_path, unit, frame, move, rotx, roty, rotz, xf, superbox, lathe, hoop, cyl, sheet
from parts import chain, hand, _mask

V3 = lambda *v: np.array(v, float)
def sc(s): return np.diag([s, s, s, 1.0]) if np.isscalar(s) else np.diag([*s, 1.0])
def pt(M, v): return (M @ np.array([*v, 1.0]))[:3]


# ------------------------------------------------------------------------------------------------ materials
def worn(name, col, dark, metal=0.0, rough=0.5, scale=7.0, edge=(0.6, 2.0), grime=0.7, bump=0.35, chip=None, sheen=0.0, emit=None):
    """Two colours in patches, lighter edges, dirt in the creases; chip = colour under flaked paint."""
    m, nt, b = K._new(name); N = Nodes(nt); P = N.rest()
    c = N.mix(_mask(N, N.noise(P, scale, 5.0, 0.6), 0.36, 0.66), dark, col)
    if chip: f = _mask(N, N.noise(P, 24.0, 6.0, 0.72), 0.60, 0.64); c = N.mix(f, c, chip)
    N.link(N.grime(N.edges(c, *edge), grime, distance=1.0), b.inputs["Base Color"]); K._set(b, metal=metal, rough=rough, sheen=sheen)
    N.link(N.bump(N.noise(P, 38.0, 5.0, 0.7), bump, 0.05), b.inputs["Normal"])
    return m


def melt(name="hot"):
    """Molten iron: bright cracks between darker crust."""
    m, nt, b = K._new(name); N = Nodes(nt); n = N.node("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 6.5; n.inputs["Detail"].default_value = 5.0; n.inputs["Distortion"].default_value = 1.8; N.link(N.rest(), n.inputs["Vector"])
    N.link(N.ramp(K._o(n, "Factor", "Fac"), [(0.34, (0.10, 0.003, 0.0)), (0.46, (0.62, 0.035, 0.0)), (0.57, (1.0, 0.17, 0.0)), (0.68, (1.0, 0.42, 0.03))]), b.inputs["Emission Color"]); K._set(b, color=(0.02, 0.01, 0.008), rough=0.6, strength=1.15); return m


def mirror(name="mirror", tint=(0.72, 0.70, 0.88)):
    """Old mirror with a pearly film: pure metal would show the camera nothing but a grey sky, here and in the game."""
    m, nt, b = K._new(name); N = Nodes(nt); P = N.rest(); f = N.noise(P, 3.6, 2.0, 0.5); N.link(N.ramp(f, [(0.34, (0.30, 0.42, 0.72)), (0.45, tint), (0.55, (0.95, 0.92, 0.95)), (0.66, (0.78, 0.36, 0.66))]), b.inputs["Base Color"])
    K._set(b, metal=0.62, rough=0.12, coat=1.0); N.link(N.bump(N.noise(P, 5.0, 2.0), 0.25, 0.08), b.inputs["Normal"]); return m


FIRE = dict(red=((1.0, 0.13, 0.0), (1.0, 0.36, 0.02)), green=((0.16, 0.85, 0.05), (0.5, 1.0, 0.2)), blue=((0.03, 0.30, 1.0), (0.25, 0.75, 1.0)), pink=((1.0, 0.08, 0.50), (1.0, 0.42, 0.75)))


def mats():
    m = dict(
        iron=worn("iron", (0.085, 0.080, 0.078), (0.032, 0.030, 0.030), 0.8, 0.45, edge=(0.7, 2.6)),
        red=worn("red", (0.27, 0.013, 0.009), (0.105, 0.007, 0.006), 0.25, 0.42, chip=(0.045, 0.035, 0.03)),
        brass=worn("brass", (0.50, 0.24, 0.062), (0.17, 0.070, 0.022), 0.9, 0.38), bone=worn("bone", (0.60, 0.50, 0.34), (0.32, 0.23, 0.13), 0, 0.7),
        ash=worn("ash", (0.24, 0.17, 0.115), (0.12, 0.075, 0.05), 0, 0.95, scale=4), steel=worn("steel", (0.50, 0.49, 0.47), (0.20, 0.18, 0.17), 0.95, 0.30),
        blue=worn("blue", (0.010, 0.060, 0.30), (0.004, 0.020, 0.105), 0, 0.75, scale=4, bump=0.15, sheen=0.1), gold=worn("gold", (0.80, 0.50, 0.13), (0.45, 0.24, 0.06), 0.95, 0.28),
        sand=worn("sand", (0.43, 0.33, 0.20), (0.22, 0.155, 0.090), 0, 0.8), slate=worn("slate", (0.11, 0.135, 0.18), (0.055, 0.066, 0.09), 0, 0.75),
        plum=worn("plum", (0.155, 0.018, 0.21), (0.050, 0.006, 0.080), 0.35, 0.34, scale=12), silk=worn("silk", (0.32, 0.014, 0.15), (0.13, 0.006, 0.065), 0, 0.6, bump=0.1, sheen=0.4),
        porcelain=worn("porcelain", (0.80, 0.75, 0.70), (0.66, 0.58, 0.54), 0, 0.22, bump=0.05, grime=0.45), marble=worn("marble", (0.52, 0.45, 0.50), (0.30, 0.23, 0.30), 0, 0.35, bump=0.08),
        black=worn("black", (0.040, 0.040, 0.047), (0.016, 0.016, 0.020), 0.6, 0.36, edge=(0.8, 4.0)), basalt=worn("basalt", (0.115, 0.108, 0.112), (0.050, 0.046, 0.052), 0, 0.8),
        rot=worn("rot", (0.24, 0.27, 0.095), (0.115, 0.105, 0.045), 0.2, 0.6), mirror=mirror(), void=K.flat("void", (0.002, 0.002, 0.003), 1.0),
        hot=melt())
    for c, (a, b) in FIRE.items(): m["fire_" + c] = K.glow("fire_" + c, a, 1.0 if c == "red" else 1.2); m["core_" + c] = K.glow("core_" + c, b, 1.25 if c == "red" else 1.8)
    m["pool_green"] = K.goo("pool_green", (0.03, 0.22, 0.0), (0.4, 1.0, 0.1), 1.0); m["pool_blue"] = K.goo("pool_blue", (0.0, 0.05, 0.35), (0.12, 0.6, 1.0), 1.1); m["pool_pink"] = K.goo("pool_pink", (0.30, 0.0, 0.12), (1.0, 0.20, 0.55), 1.1); m["pool_red"] = m["hot"]
    return m


# ------------------------------------------------------------------------------------------------ general shapes
def flames(P, m, at, r, h, n=10, seed=0, col="red"):
    g = np.random.default_rng(seed); at = np.asarray(at, float); t = np.linspace(0, 1, 11)
    for k in range(n):
        a = 2 * np.pi * (k + g.uniform(-0.3, 0.3)) / n; q = r * (0.0 if k == 0 else g.uniform(0.35, 0.85)); L = h * (1 - 0.5 * q / r) * g.uniform(0.65, 1.0); s = g.normal(size=2) * 0.09 * L; f = g.uniform(0, 6)
        X = np.stack([q * math.cos(a) * (1 - 0.55 * t) + s[0] * np.sin(5 * t + f) * t, q * math.sin(a) * (1 - 0.55 * t) + s[1] * np.sin(4 * t + f) * t, L * t - 0.02], 1)
        P.add(tube(at + X, r * 0.42 * np.sin(np.pi * (0.22 + 0.78 * t)) ** 0.9 * (1 - 0.35 * t) + 0.002, 7), m[("core_" if k % 3 == 0 else "fire_") + col])


def blade(pts, widths, thick, nrm, n=26, back=0.35):
    """Blade along a path: cutting edge on the side of (direction x nrm), blunt back on the other."""
    C = smooth_path(pts, n); W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(widths)), widths)[:, None]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.asarray(nrm, float) - T * (T @ np.asarray(nrm, float))[:, None]; N /= np.linalg.norm(N, axis=1)[:, None]; S = np.cross(T, N)
    th = np.minimum(thick / 2, W * 0.4); ring = [C + S * W * (1 - back), C + S * W * 0.25 + N * th, C - S * W * back + N * th, C - S * W * back - N * th, C + S * W * 0.25 - N * th]
    V = np.stack(ring, 1).reshape(-1, 3); return (V, [K.grid_quads(n, 5, closed_v=True), np.array([[4, 3, 2, 1, 0]]), np.array([[(n - 1) * 5 + j for j in range(5)]])]), ring[0]


def edged(P, m, pts, widths, thick, nrm, mat="steel", hot="fire_red", r=0.012, **kw):
    """Blade whose edge glows."""
    B, e = blade(pts, widths, thick, nrm, **kw); P.add(B, m[mat]); hot and P.add(tube(e, np.linspace(r, r * 0.4, len(e)), 5), m[hot])


def between(a, b, w, d, e=0.32, over=1.06, x=(1, 0, 0)):
    """Rounded plate box round the line a-b, w wide along x."""
    a, b = np.asarray(a, float), np.asarray(b, float); return superbox((w, d, np.linalg.norm(b - a) * over), frame((a + b) / 2, b - a, x), e, 16)


def piston(P, m, a, b, r, mat="iron", rod="steel"):
    a, b = np.asarray(a, float), np.asarray(b, float); P.add(cyl(a, a + (b - a) * 0.6, r, 12), m[mat]); P.add(cyl(a + (b - a) * 0.5, b, r * 0.55, 10), m[rod])


def arc_plate(M, R, z0, z1, a0, a1, t, n=22, flare=0.0):
    """Piece of a cylinder wall round local Z from angle a0 to a1 (0 = local +Y, degrees)."""
    a = np.radians(np.linspace(a0, a1, n)); z = np.linspace(z0, z1, 7); G = np.zeros((n, 7, 3)); r = R + flare * ((z - z0) / (z1 - z0)) ** 2
    G[:, :, 0] = np.sin(a)[:, None] * r; G[:, :, 1] = np.cos(a)[:, None] * r; G[:, :, 2] = z; V, F = sheet(G, t); return xf(V, M), F


def spikes(P, mat, c, R, n, L, r, up=0.6, a0=0.0, M=None):
    M = np.eye(4) if M is None else M
    for k in range(n):
        a = math.radians(a0 + 360 * k / n); d = V3(math.cos(a), math.sin(a), 0); b = np.asarray(c, float) + d * R; Lk = L if np.isscalar(L) else L[k % len(L)]
        P.add(tube(xf([b, b + d * Lk * 0.35 * (1 - up) + V3(0, 0, Lk * 0.5), b + d * Lk * (1 - up) * 0.6 + V3(0, 0, Lk)], M), [r, r * 0.7, 0.002], 6), mat)


def grate(P, m, M, w, h, nb=5, nh=2, r=0.018, points=0.0, mat="iron", frame_=None, arch=0.0):
    """Barred gate in the local XZ plane, bottom centre at the origin; points = spikes under the bars; arch = extra height in the middle."""
    top = lambda x: h + arch * math.sqrt(max(0.0, 1 - (2 * x / w) ** 2))
    for x in np.linspace(-w / 2, w / 2, nb + 2)[1:-1]: P.add(tube(xf([(x, 0, 0), (x, 0, top(x))], M), r, 4), m[mat]); points and P.add(tube(xf([(x, 0, 0.01), (x, 0, -points)], M), [r * 1.5, 0.002], 4), m[mat])
    for z in np.linspace(0, h, nh + 2)[1:-1]: P.add(tube(xf([(-w / 2, 0, z), (w / 2, 0, z)], M), r * 0.9, 4), m[mat])
    if frame_: a = np.linspace(-1, 1, 21); P.add(tube(xf([(-w / 2, 0, 0)] + [(w / 2 * q, 0, top(w / 2 * q * 0.999)) for q in np.sin(a * np.pi / 2)] + [(w / 2, 0, 0)], M), r * 2.3, 6), m[frame_])


def disc(r, z=0.0, n=48, c=(0, 0)): V, F = lathe([(0.001, 0), (r * 0.5, 0), (r, 0)], n, caps=False); return V + V3(c[0], c[1], z), F
def drum(r, z0, z1, n=48, r1=None, c=(0, 0), bev=0.02): r1 = r if r1 is None else r1; V, F = lathe([(r, z0), (r1, z1 - bev), (r1 - bev, z1), (0.001, z1)], n, caps=False); return V + V3(c[0], c[1], 0), F
def block(x, y, z, M=None, e=0.12, n=12): return superbox((x, y, z), M, e, n)


_cache = {}
def once(key, make):
    if key not in _cache: _cache[key] = make()
    return _cache[key]


def skull():
    """Plain skull about 0.2 high, faces -Y."""
    def make():
        s = Shape(); s.add(ellipsoid((0, 0.02, 0.035), (0.078, 0.098, 0.080))).add(ellipsoid((0, -0.045, -0.015), (0.058, 0.045, 0.045)), k=0.03).add(rbox((0, -0.050, -0.070), (0.040, 0.030, 0.028), rnd=0.012), k=0.015)
        for x in (1, -1): s.cut(sphere((x * 0.034, -0.085, 0.018), 0.025), k=0.008); s.add(ellipsoid((x * 0.058, -0.045, -0.012), (0.020, 0.030, 0.014)), k=0.012)
        s.cut(cone((0, -0.10, -0.018), (0, -0.10, -0.034), 0.008, 0.012), k=0.004); s.cut(rbox((0, -0.08, -0.060), (0.034, 0.02, 0.003)), k=0.002)
        V, Q = s.mesh((-0.11, -0.13, -0.12), (0.11, 0.14, 0.14), 0.011, smooth=1); return V, [Q]
    return once("skull", make)


def cowl(s=1.0):
    """Smooth pointed hood, opening towards -Y. Returns (cloth, void, rim path)."""
    def make():
        b = Shape(); b.add(ellipsoid((0, 0.02, 0), (0.155, 0.19, 0.205))).add(cone((0, 0.05, 0.13), (0, 0.30, 0.25), 0.10, 0.012), k=0.08).add(cone((0, 0.05, -0.08), (0, 0.10, -0.26), 0.16, 0.24), k=0.08)
        b.cut(ellipsoid((0, -0.17, -0.030), (0.112, 0.26, 0.175)), k=0.012); V, Q = b.mesh((-0.42, -0.42, -0.5), (0.42, 0.42, 0.42), 0.011, smooth=1, band=8); return V, [Q]
    a = np.linspace(0, 2 * np.pi, 40); V, Q = once("cowl", make); return (V * s, Q), K.ball((0, 0.01 * s, -0.03 * s), 0.13 * s, 16, (0.95, 0.75, 1.35)), np.stack([0.114 * np.sin(a), -0.125 + 0.05 * np.cos(a) ** 2 * 0, -0.030 + 0.178 * np.cos(a)], 1) * s


def robe(prof, folds=13, amp=0.10, n=120, seed=0, gap=0.0, ragged=0.05, t=0.014, M=None):
    """Falling cloth: prof rows (z, rx, ry, cx, cy); gap = open angle at the front in degrees. Returns (cloth, hem path, edge paths)."""
    g = np.random.default_rng(seed); R = smooth_path(prof, 34); u = np.linspace(0, 1, 34); a = np.linspace(math.radians(gap) / 2, 2 * np.pi - math.radians(gap) / 2, n, endpoint=gap > 0); G = np.zeros((n, 34, 3))
    w = np.sin(folds * a + 1.3) + 0.55 * np.sin((folds * 2 + 1) * a + g.uniform(0, 6)) + 0.4 * np.sin(3 * a + g.uniform(0, 6)); w = w[:, None] * amp * (0.12 + 0.88 * u ** 1.4)
    G[:, :, 0] = R[:, 3] + np.sin(a)[:, None] * R[:, 1] * (1 + w); G[:, :, 1] = R[:, 4] - np.cos(a)[:, None] * R[:, 2] * (1 + w)
    G[:, :, 2] = R[:, 0] + (ragged * (np.sin(9 * a + 1) + np.sin(23 * a) + np.sin(41 * a)) / 2)[:, None] * u ** 6
    if M is not None: G = xf(G.reshape(-1, 3), M).reshape(G.shape)
    return sheet(G, t, closed_u=gap <= 0), np.concatenate([G[:, -1], G[:1, -1]]) if gap <= 0 else G[:, -1], (G[0], G[-1])


def sleeve(pts, radii, folds=7, amp=0.12, n=48, seed=0, t=0.012, flat=0.8):
    g = np.random.default_rng(seed); C = smooth_path(pts, 26); T, N, B = K.path_frames(C, (0, 0, 1)); u = np.linspace(0, 1, 26); R = np.interp(u, np.linspace(0, 1, len(radii)), radii); a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    w = 1 + amp * u ** 1.2 * (np.sin(folds * a)[:, None] + 0.5 * np.sin(3 * a + g.uniform(0, 6))[:, None]); G = C[None] + (np.cos(a)[:, None] * w * R)[:, :, None] * N[None] + (np.sin(a)[:, None] * w * R * flat)[:, :, None] * B[None]
    return sheet(G, t, closed_u=True), np.concatenate([G[:, -1], G[:1, -1]]), (C, R)


class Tilted:
    """Stands in for a Part and turns everything that is added."""
    def __init__(self, P, M): self.P, self.M = P, M
    def add(self, VF, mat, M=None): self.P.add(VF, mat, M=self.M if M is None else self.M @ M); return self


def splinter(L, w, seed=0, n=5):
    """Broken piece of stone, long along Z, centred."""
    g = np.random.default_rng(seed); V, F = lathe([(0.002, -L * g.uniform(0.42, 0.5)), (w * 0.40, -L * 0.20), (w * 0.5, L * 0.12), (0.002, L * 0.5)], n); V = V + g.normal(size=V.shape) * w * 0.09; V[:, 1] *= 0.7; return V, F


def obelisk(P, m, M, h, w, top=0.66, mat="sand", glow="fire_blue", cap="gold", root=0.16, lines=5, seed=0):
    """Four-sided stone with a pointed cap and a broken point below; own signs in light on every side."""
    g = np.random.default_rng(seed); q = math.sqrt(0.5); R4 = rotz(45); P.add(lathe([(0.01, -root * h), (w * q * 0.72, -root * h * 0.45), (w * q, 0), (w * q * top, h * 0.84)], 4, M @ R4), m[mat])
    P.add(lathe([(w * q * top * 1.12, h * 0.835), (w * q * top * 1.12, h * 0.865), (0.002, h)], 4, M @ R4), m[cap]); P.add(lathe([(w * q * 1.10, -0.012), (w * q * 1.10, h * 0.03)], 4, M @ R4), m[cap])
    if not glow: return
    for k in range(4):
        for i in range(lines):
            z = h * (0.09 + 0.72 * (i + 0.5) / lines); hw = w / 2 * (1 - (1 - top) * z / (0.84 * h)); F = M @ rotz(90 * k) @ move((0, -hw - 0.001, z)) @ rotx(-math.degrees(math.atan2(w / 2 * (1 - top), 0.84 * h))); b = h * 0.60 / lines; r = 0.0085
            P.add(tube(xf([(0, 0, -b * 0.5), (0, 0, b * 0.5)], F), r, 5), m[glow])
            for _ in range(3): sx, z0, up = g.choice((-1, 1)), g.uniform(-0.4, 0.4) * b, g.choice((-1, 0, 1)); P.add(tube(xf([(0, 0, z0), (sx * hw * 0.62, 0, z0 + up * b * 0.28)], F), r, 5), m[glow])
            if g.random() < 0.4: P.add(K.ball(pt(F, (g.choice((-1, 1)) * hw * 0.5, 0, g.uniform(-0.3, 0.3) * b)), 0.017, 8), m[glow])


def shard(L, w, seed=0, t=0.014, blunt=0.25):
    """Piece of broken mirror in the local XZ plane, root at the origin, long along +Z."""
    g = np.random.default_rng(seed); o = np.array([(-0.30 * blunt * 2, 0), (0.28 * blunt * 2, -0.02), (0.5, 0.42 + g.uniform(-0.1, 0.1)), (0.30, 0.78 + g.uniform(-0.08, 0.05)), (g.uniform(-0.15, 0.1), 1.0), (-0.42, 0.62 + g.uniform(-0.12, 0.12)), (-0.48, 0.3 + g.uniform(-0.1, 0.1))]) * [w, L]; n = len(o); V = np.concatenate([np.stack([o[:, 0], 0 * o[:, 0] + s * t / 2, o[:, 1]], 1) for s in (-1, 1)]); j = np.arange(n); k = (j + 1) % n
    return V, [np.array([list(range(n))]), np.array([list(range(n, 2 * n))[::-1]]), np.stack([j, j + n, k + n, k], 1)]


def shard_rim(L, w, seed=0): V, _ = shard(L, w, seed); n = len(V) // 2; q = (V[:n] + V[n:]) / 2; return np.concatenate([q, q[:1]])


def mask(kind="calm", res=0.0085):
    """Thin porcelain face about 0.42 high, looks to -Y: calm, smile, weep, howl, rot."""
    def make():
        s = Shape(); s.add(ellipsoid((0, 0.02, 0), (0.150, 0.110, 0.205))).add(ellipsoid((0, -0.045, -0.13), (0.062, 0.050, 0.060)), k=0.05).add(ellipsoid((0, -0.02, 0.10), (0.125, 0.085, 0.085)), k=0.05)
        for x in (1, -1): s.add(ellipsoid((x * 0.080, -0.045, -0.030), (0.045, 0.035, 0.045)), k=0.04); s.add(cone((x * 0.022, -0.088, 0.062), (x * 0.105, -0.055, 0.075 + dict(weep=-0.022, howl=0.025).get(kind, 0.0)), 0.011, 0.007), k=0.02)
        s.add(cone((0, -0.080, 0.060), (0, -0.118, -0.030), 0.012, 0.021), k=0.022); s.cut(ellipsoid((0, 0.06, -0.005), (0.128, 0.125, 0.180)), k=0.01); s.cut(rbox((0, 0.18, 0), (0.3, 0.14, 0.4)), k=0.01)
        for x in (1, -1):
            c, r = (x * 0.062, -0.085, 0.030), (0.037, 0.08, 0.018); t = dict(smile=-14, weep=-22, howl=24, rot=0).get(kind, 6) * x
            if kind == "rot" and x > 0: r = (0.050, 0.08, 0.045)
            s.cut(ellipsoid(c, r, roty(t)[:3, :3]), k=0.005)
        bow = dict(smile=0.034, weep=-0.032, howl=0.0, calm=0.004, rot=-0.02)[kind]; wide = dict(calm=0.034, howl=0.034).get(kind, 0.058); q = np.linspace(-1, 1, 7); open_ = dict(howl=0.036, smile=0.011, rot=0.014).get(kind, 0.007)
        if kind == "howl": s.cut(ellipsoid((0, -0.09, -0.110), (0.034, 0.09, 0.050)), k=0.006)
        else: s.cut(K.chain([(x * wide, -0.10 + 0.03 * x * x, -0.098 + bow * x * x) for x in q], [open_ * (1 - 0.6 * abs(x)) for x in q]), k=0.004); s.cut(K.chain([(x * wide, -0.07 + 0.03 * x * x, -0.098 + bow * x * x) for x in q], [open_ * (1 - 0.6 * abs(x)) for x in q]), k=0.004)
        if kind == "rot": s.cut(sphere((-0.075, -0.05, -0.085), 0.030), k=0.01); s.cut(sphere((0.05, -0.06, 0.135), 0.026), k=0.01)
        V, Q = s.mesh((-0.19, -0.17, -0.25), (0.19, 0.16, 0.25), res, smooth=1, band=8); return V, [Q]
    return once("mask" + kind, make)


def masked(P, m, M, kind="calm", col="pink", mat="porcelain", glow=True, rim="gold", back=True, hood=None):
    """Mask with light behind the eyes and a dark or gilded back."""
    P.add(mask(kind), m[mat], M=M); back and P.add(K.ball((0, 0.060, 0.0), 0.115, 14, (1.05, 0.35, 1.45)), m["void"], M=M)
    if glow: [P.add(K.ball((x * 0.062, -0.040, 0.030), 0.030, 10, (1.1, 0.7, 0.8)), m["fire_" + col], M=M) for x in (1, -1)]
    if hood: P.add(K.ball((0, 0.10, 0.0), 0.165, 20, (1.12, 0.62, 1.42)), m[hood], M=M)
    if rim: a = np.linspace(0, 2 * np.pi, 41); P.add(tube(xf(np.stack([0.148 * np.sin(a), 0 * a + 0.035, 0.205 * np.cos(a)], 1), M), 0.013, 6), m[rim])


def serpent(P, m, pts, radii, n=110, front=None, mat="plum", belly="silk", fin="gold", from_=0.0):
    """Scaled body along a path; belly plates on the side `front` from share from_ on, a row of thorns along the back."""
    C = smooth_path(pts, n); R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii); P.add(tube(C, R * (1 + 0.035 * np.sin(np.arange(n) * 1.6)), 20), m[mat]); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    f = V3(0, -1, 0) if front is None else np.asarray(front, float); step = np.linalg.norm(np.diff(C, axis=0), axis=1).mean()
    for i in range(2, n - 1):
        d = f - T[i] * (T[i] @ f); s = np.linalg.norm(d); up = V3(0, 0, 1) - T[i] * T[i][2]; u = np.linalg.norm(up)
        if i % 2 == 0 and i / n >= from_ and s > 0.35: q = d / s; P.add(superbox((R[i] * 1.55, R[i] * 0.95, step * 2.5), frame(C[i] + q * R[i] * 0.62, T[i] + q * 0.22, np.cross(q, T[i])), 0.75, 12), m[belly])
        b = -d / s if i / n >= from_ and s > 0.35 else (up / u if u > 0.3 else None)
        if fin and b is not None and i % 6 == 2: P.add(tube([C[i] + b * R[i] * 0.85, C[i] + b * R[i] * 1.45 - T[i] * R[i] * 0.35], [R[i] * 0.16, 0.002], 6), m[fin])
    return C, R, T


def curtain(a, b, z0, z1, m_n=60, folds=9, amp=0.03, seed=0, gather=None):
    """Hanging cloth between two ground points; gather = (height share, width share, towards 0 or 1) pulls it aside."""
    a, b = V3(*a, 0), V3(*b, 0); d = b - a; L = np.linalg.norm(d); d /= L; nn = V3(-d[1], d[0], 0); q = np.linspace(0, 1, m_n); z = np.linspace(0, 1, 16); G = np.zeros((m_n, 16, 3))
    for j, t in enumerate(z):
        w, o = 1.0, 0.0
        if gather: h, s, side = gather; w = 1 - (1 - s) * (math.exp(-((t - (1 - h)) / 0.22) ** 2) if t < 1 - h else 1 - 0.35 * (t - 1 + h)); o = (1 - w) * side
        G[:, j] = a + d * L * (o + q * w)[:, None] + nn * (amp * np.sin(q * folds * 2 * np.pi))[:, None] + V3(0, 0, z1 + (z0 - z1) * t)
    return sheet(G, 0.012)


def stairs(P, mat, M, w, depth, h, n=5):
    """Steps rising towards local +Y, front edge at the origin."""
    for i in range(n): P.add(block(w, depth * (1 - i / n), h / n, M @ move((0, depth * (0.5 + 0.5 * i / n), h * (i + 0.5) / n)), 0.08, 8), mat)
