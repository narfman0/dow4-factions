"""Shared parts and materials of the avatars and their buildings: cracked bells, chains, rotten timber, roots, moss, water.

Everything is modelled in units of 6 metres (an avatar is 2.0 high), faces -Y, its left side is +X, and is scaled up by
the caller. Shapes come from monster-forge's tools/build/kit.py (signed distance shapes, tubes, lathes)."""
import math
import numpy as np
import kit as K
from kit import A, Shape, Part, Nodes, cone, ellipsoid, sphere, torus, tube, smooth_path, unit, frame, move, rotx, roty, rotz, xf

RNG = np.random.default_rng(7)
START = RNG.bit_generator.state


# ------------------------------------------------------------------------------------------------ materials
def _mask(N, fac, a, b):
    return N.ramp(fac, [(a, (0, 0, 0)), (b, (1, 1, 1))])


def _streak(N, scale=9.0, squash=0.12):
    mp = N.node("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, squash); N.link(N.rest(), mp.inputs[0])
    return N.noise(mp.outputs[0], scale, 4.0, 0.6)


def bronze(name="bronze"):
    m, nt, b = K._new(name); N = Nodes(nt); P = N.rest()
    big = N.noise(P, 5.0, 5.0, 0.62); run = _streak(N, 16.0)
    f = N.math("ADD", N.math("MULTIPLY", big, 0.6), N.math("MULTIPLY", run, 0.4)); pat = _mask(N, f, 0.40, 0.54)
    col = N.mix(N.noise(P, 30.0, 3.0), (0.23, 0.115, 0.03), (0.10, 0.045, 0.014))
    green = N.mix(_mask(N, run, 0.35, 0.65), (0.055, 0.16, 0.095), (0.17, 0.31, 0.17))
    col = N.edges(N.mix(pat, col, green), 0.55, 1.9)
    N.link(N.grime(col, 0.7, distance=1.2), b.inputs["Base Color"])
    N.link(N.math("SUBTRACT", 0.9, N.math("MULTIPLY", pat, 0.75)), b.inputs["Metallic"])
    N.link(N.math("ADD", 0.36, N.math("MULTIPLY", pat, 0.34)), b.inputs["Roughness"])
    N.link(N.bump(N.noise(P, 40.0, 5.0, 0.7), 0.5, 0.05), b.inputs["Normal"])
    return m


def timber(name="timber", col=(0.105, 0.075, 0.048), wet=0.0):
    m, nt, b = K._new(name); N = Nodes(nt); P = N.rest()
    g = _streak(N, 34.0, 0.07); mould = _mask(N, N.noise(P, 6.0, 4.0, 0.65), 0.52, 0.66)
    c = N.mix(_mask(N, g, 0.3, 0.7), tuple(x * 0.35 for x in col), col)
    c = N.mix(N.math("MULTIPLY", mould, 0.75), c, (0.075, 0.10, 0.032))
    N.link(N.grime(N.edges(c, 0.5, 1.8), 0.8, distance=1.0), b.inputs["Base Color"]); K._set(b, rough=0.85 - 0.45 * wet)
    N.link(N.bump(g, 0.7, 0.05), b.inputs["Normal"])
    return m


def root(name="root", col=(0.12, 0.092, 0.06)):
    m, nt, b = K._new(name); N = Nodes(nt); P = N.rest()
    g = N.noise(P, 22.0, 5.0, 0.65); mould = _mask(N, N.noise(P, 5.0, 4.0, 0.6), 0.50, 0.64)
    c = N.mix(_mask(N, g, 0.3, 0.72), tuple(x * 0.3 for x in col), col); c = N.mix(N.math("MULTIPLY", mould, 0.7), c, (0.07, 0.105, 0.03))
    N.link(N.grime(c, 0.8, distance=1.0), b.inputs["Base Color"]); K._set(b, rough=0.68, spec=0.3)
    N.link(N.bump(g, 0.8, 0.06), b.inputs["Normal"])
    return m


def moss(name="moss"):
    m, nt, b = K._new(name); N = Nodes(nt); P = N.rest()
    g = N.noise(P, 46.0, 5.0, 0.72); big = N.noise(P, 6.0, 3.0)
    c = N.mix(_mask(N, g, 0.35, 0.68), (0.030, 0.050, 0.010), (0.17, 0.25, 0.035)); c = N.mix(_mask(N, big, 0.55, 0.7), c, (0.12, 0.085, 0.02))
    N.link(N.grime(c, 0.7, distance=1.0), b.inputs["Base Color"]); K._set(b, rough=0.95, sheen=0.4)
    N.link(N.bump(g, 1.0, 0.14), b.inputs["Normal"])
    return m


def stone(name="stone"):
    m, nt, b = K._new(name); N = Nodes(nt); P = N.rest()
    g = N.noise(P, 18.0, 6.0, 0.68); big = _mask(N, N.noise(P, 4.0, 4.0), 0.48, 0.62)
    c = N.mix(g, (0.045, 0.045, 0.04), (0.19, 0.185, 0.16)); c = N.mix(N.math("MULTIPLY", big, 0.7), c, (0.07, 0.10, 0.035))
    N.link(N.grime(N.edges(c, 0.4), 0.8, distance=1.3), b.inputs["Base Color"]); K._set(b, rough=0.8)
    N.link(N.bump(g, 0.8, 0.08), b.inputs["Normal"])
    return m


def iron(name="iron"):
    m, nt, b = K._new(name); N = Nodes(nt); P = N.rest()
    r = _mask(N, N.noise(P, 14.0, 5.0, 0.7), 0.42, 0.6)
    N.link(N.edges(N.mix(r, (0.07, 0.07, 0.068), (0.15, 0.06, 0.022)), 0.5, 1.8), b.inputs["Base Color"])
    N.link(N.math("SUBTRACT", 0.9, N.math("MULTIPLY", r, 0.7)), b.inputs["Metallic"]); K._set(b, rough=0.5)
    return m


GREEN = (0.32, 1.0, 0.10)


def pond(name="pond", strength=0.5):
    m, nt, b = K._new(name); N = Nodes(nt); P = N.rest()
    n = N.node("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.2; n.inputs["Detail"].default_value = 5.0; n.inputs["Distortion"].default_value = 2.4
    N.link(P, n.inputs["Vector"]); f = K._o(n, "Factor", "Fac")
    N.link(N.ramp(f, [(0.36, (0.004, 0.02, 0.004)), (0.52, (0.10, 0.42, 0.03)), (0.66, (0.55, 1.0, 0.16))]), b.inputs["Emission Color"])
    K._set(b, color=(0.012, 0.03, 0.008), rough=0.08, strength=strength, coat=1.0)
    N.link(N.bump(N.noise(P, 9.0, 3.0), 0.4, 0.06), b.inputs["Normal"])
    return m


def water(name="water"):
    return K.flat(name, (0.10, 0.20, 0.07), 0.05, coat=1.0, emit=(0.18, 0.5, 0.08), strength=0.25, alpha=0.62)


def mats():
    return dict(bronze=bronze(), timber=timber(), wet=timber("wet", (0.06, 0.05, 0.035), 1.0), root=root(), moss=moss(), stone=stone(), iron=iron(),
                pond=pond(), water=water(), glow=K.glow("glow", GREEN, 9.0), ember=K.goo("ember", (0.05, 0.30, 0.01), (0.5, 1.0, 0.12), 9.0),
                void=K.flat("void", (0.002, 0.003, 0.002), 1.0), hide=root("hide", (0.105, 0.088, 0.052)), marsh=pond("marsh", 0.10))


# ------------------------------------------------------------------------------------------------ shapes
class Rough(Shape):
    """A Shape with a lumpy skin."""

    def __init__(self, base, amp, freq, seed=0):
        self.base, self.amp, self.freq, self.seed = base, amp, freq, seed; self.ops = base.ops

    def __call__(self, P):
        return (self.base(P) - K.F(self.amp) * K.lumps(P, self.freq, self.seed).astype(K.F)) * K.F(0.8)


BELL_S = [0.0, 0.05, 0.12, 0.40, 0.64, 0.80, 0.92, 1.0]
BELL_R = [0.36, 0.47, 0.53, 0.58, 0.66, 0.77, 0.92, 1.0]


def bell(H, R, crack=None, holes=(), h=None, seed=1, thick=0.055):
    """Cracked bell, crown top at the origin, mouth at z = -H. crack = (angle deg, half width at the rim / R, how far up it runs 0..1);
    several are allowed. holes = (angle deg, height 0..1 from the top, radius / R): rusted through. Angle 0 = front (-Y)."""
    r = np.random.default_rng(seed); cracks = [] if crack is None else ([crack] if not isinstance(crack, list) else crack)
    zz = np.linspace(0, 1, 13); jag = [r.uniform(-1, 1, 13) * 0.16 for _ in cracks]; t = thick * R

    def f(P):
        rad = np.hypot(P[:, 0], P[:, 1]); s = -P[:, 2] / H; rr = np.interp(s, BELL_S, BELL_R) * R
        for at, w, a in ((0.20, 0.012, 0.030), (0.245, 0.010, 0.022), (0.76, 0.014, 0.034), (0.985, 0.018, 0.035)):
            rr = rr + a * R * np.exp(-((s - at) / w) ** 2)
        d = np.abs(rad - rr) * 0.8 - t / 2; d = np.maximum(d, np.maximum((s - 1) * H, -s * H))
        cap = np.maximum(rad - rr, np.abs(P[:, 2] + 0.04 * H) - 0.04 * H); d = np.minimum(d, cap)
        th = np.arctan2(P[:, 0], -P[:, 1])
        for (deg, w, up), j in zip(cracks, jag):
            mid = math.radians(deg) + np.interp(s, zz, j); wide = w * R * np.clip((s - (1 - up)) / up, 0, 1) ** 0.8 * (1 + 0.5 * np.interp(s * 2 % 1, zz, j / 0.16))
            da = np.abs((th - mid + np.pi) % (2 * np.pi) - np.pi) * np.maximum(rad, 0.3 * R)
            d = np.where(s > 1 - up, np.maximum(d, (wide - da) * 0.8), d)
        for deg, up, hr in holes:
            a = math.radians(deg); q = np.interp(up, BELL_S, BELL_R) * R; c = A((q * math.sin(a), -q * math.cos(a), -up * H))
            D = P - c; d = np.maximum(d, (hr * R * (1 + 0.35 * K.lumps(P, 26 / R, seed + int(deg) % 360)) - np.linalg.norm(D, axis=1)) * 0.7)
        return d.astype(K.F)
    s = Shape(); s.add(f)
    for a in (0, 90):
        s.add(torus((0, 0, 0.05 * R), (math.cos(math.radians(a)), math.sin(math.radians(a)), 0), 0.17 * R, 0.05 * R), k=0.02 * R)
    h = h or R / 42; e = 1.12 * R
    V, Q = s.mesh((-e, -e, -H - 0.05 * R), (e, e, 0.32 * R), h, smooth=1, band=8); return V, [Q]


def clapper(L, r):
    """Clapper: loop at the origin, shaft down, knob at the end."""
    s = Shape(); s.add(torus((0, 0, -r * 0.3), (0, 1, 0), r * 0.32, r * 0.12)).add(cone((0, 0, -r * 0.6), (0, 0, -L + r), r * 0.2, r * 0.32), k=r * 0.2)
    s.add(ellipsoid((0, 0, -L + r), (r, r, r * 1.15)), k=r * 0.3).add(cone((0, 0, -L), (0, 0, -L - r * 0.5), r * 0.45, r * 0.36), k=r * 0.15)
    V, Q = s.mesh((-1.2 * r, -1.2 * r, -L - r), (1.2 * r, 1.2 * r, 0.4 * r), r / 11, smooth=1, band=8); return V, [Q]


def chain(pts, link=0.05, wire=0.009, sag=0.0):
    """Real links along a path."""
    P = np.asarray(pts, float)
    if sag and len(P) == 2:
        t = np.linspace(0, 1, 9)[:, None]; P = P[0] * (1 - t) + P[1] * t; P[:, 2] -= sag * 4 * (t * (1 - t))[:, 0]
    P = smooth_path(P, 200) if len(P) > 2 else P; L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = max(2, int(L / (link * 0.72)))
    C = K.resample(P, n + 1, closed=False); out = []; up = np.array([0.3, 0.8, 0.2])
    a = np.linspace(0, 2 * np.pi, 13); loop = np.stack([np.cos(a) * link * 0.30, 0 * a, np.sin(a) * link * 0.5 + np.sign(np.sin(a)) * link * 0.06], 1)
    for i in range(n):
        M = frame((C[i] + C[i + 1]) / 2, C[i + 1] - C[i], up) @ rotz(90 * (i % 2) + RNG.uniform(-12, 12)); out.append(tube(xf(loop, M), wire, 6, caps=False))
    return K.join(*out)


def beam(a, b, w, w2=None, jit=0.12, n=6, roll=None):
    """Hand-cut timber: a crooked, tapering four-sided bar with frayed ends."""
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, n)[:, None]; w2 = w if w2 is None else w2
    P = a * (1 - t) + b * t; P[1:-1] += RNG.normal(size=(n - 2, 3)) * w * jit; r = (w + (w2 - w) * t[:, 0]) * 0.72 * (1 + RNG.uniform(-jit, jit, n))
    V, Fs = tube(P, r, 4, up=roll if roll is not None else (0.3, 0.9, 0.31)); return V, Fs


def plank(a, b, w, t, nrm):
    """Board from a to b, its broad side towards nrm, edges a little ragged."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); n = unit(np.asarray(nrm, float) - d * (np.asarray(nrm, float) @ d)); s = np.cross(d, n); V = []
    for q in np.linspace(0, 1, 4):
        c = a * (1 - q) + b * q; ww = w / 2 * (1 + RNG.uniform(-0.14, 0.14)); e = RNG.uniform(-0.12, 0.12) * w if q in (0, 1) else 0
        V += [c - s * ww + d * e, c + s * ww - d * e, c + s * ww - d * e + n * t, c - s * ww + d * e + n * t]
    return np.array(V), [K.grid_quads(4, 4, closed_v=True), np.array([[3, 2, 1, 0], [12, 13, 14, 15]])]


def roots(pts, radii, strands=5, turns=1.2, fat=0.42, seed=0, wild=0.0, n=34):
    """A limb of twisted roots along a path: strands wound round a core. Returns one mesh of tubes."""
    r = np.random.default_rng(seed); P = smooth_path(pts, n); R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii); T, Nn, B = K.path_frames(P); out = [tube(P, R * 0.72, 8)]
    for k in range(strands):
        a0 = 2 * np.pi * k / strands + r.uniform(-0.4, 0.4); tw = turns * r.uniform(0.6, 1.3) * (1 if r.random() < 0.8 else -1); q = np.linspace(0, 1, n)
        a = a0 + 2 * np.pi * tw * q + 0.5 * np.sin(q * 9 + k); off = R * (0.74 + 0.16 * np.sin(q * 13 + 2 * k) + wild * q * r.uniform(0, 1))
        out.append(tube(P + (np.cos(a) * off)[:, None] * Nn + (np.sin(a) * off)[:, None] * B, R * fat * r.uniform(0.65, 1.2) * (1 - 0.25 * q), 7))
    return K.join(*out)


def tendrils(starts, length, r0, seed=0, spread=0.25, pull=(0, 0, -1), n=9):
    """Hanging roots from many points, each thinning to nothing."""
    r = np.random.default_rng(seed); out = []; pull = np.asarray(pull, float)
    for s in starts:
        s = np.asarray(s, float); L = length * r.uniform(0.45, 1.25); side = r.normal(size=3) * spread; side[2] *= 0.3; t = np.linspace(0, 1, n)[:, None]
        P = s + pull * L * t + side * L * np.sin(t * 2.2) * 0.8; P[1:] += r.normal(size=(n - 1, 3)) * L * 0.018; out.append(tube(P, r0 * r.uniform(0.6, 1.3) * (1 - 0.88 * t[:, 0]), 5))
    return K.join(*out)


def streams(starts, floor, r0, seed=0):
    """Water running off: threads that break up into drops."""
    r = np.random.default_rng(seed); out = []
    for s in starts:
        s = np.asarray(s, float); L = (s[2] - floor) * r.uniform(0.35, 1.0); t = np.linspace(0, 1, 10); P = s - np.outer(t * L, (0, 0, 1)); P[:, :2] += r.normal(size=(10, 2)) * 0.003
        out.append(tube(P, r0 * r.uniform(0.5, 1.2) * (1 - 0.55 * t) * (1 + 0.35 * np.sin(t * 23 + r.uniform(0, 6))), 6))
        for _ in range(3):
            z = s[2] - L - r.uniform(0.02, 0.22)
            if z > floor: out.append(K.ball((P[-1, 0], P[-1, 1], z), r0 * r.uniform(0.6, 1.1), 8, (1, 1, 1.7)))
    return K.join(*out)


def puddle(c, r, seed=0, z=0.004):
    g = np.random.default_rng(seed); a = np.linspace(0, 2 * np.pi, 40, endpoint=False); q = r * (1 + 0.16 * np.sin(2 * a + g.uniform(0, 6)) + 0.10 * np.sin(5 * a + g.uniform(0, 6)) + 0.05 * np.sin(9 * a))
    V = np.stack([c[0] + q * np.cos(a), c[1] + q * np.sin(a), 0 * a + z], 1); return np.concatenate([V, [[c[0], c[1], z + 0.002]]]), [np.array([[40, i, (i + 1) % 40] for i in range(40)])]


def hood(s=1.0, seed=3, deep=1.0):
    """Hood of moss: opening towards -Y, crown at about z = +0.2 s, empty inside. Returns (moss mesh, void mesh, points of the lower rim)."""
    b = Shape(); b.add(ellipsoid((0, 0.02 * s, 0), (0.155 * s, 0.19 * s, 0.205 * s))).add(cone((0, 0.05 * s, 0.13 * s), (0, 0.22 * s, 0.20 * s), 0.10 * s, 0.022 * s), k=0.06 * s)
    b.add(cone((0, 0.06 * s, -0.06 * s), (0, 0.16 * s, -0.24 * s), 0.17 * s, 0.19 * s), k=0.08 * s).add(cone((-0.10 * s, -0.10 * s, 0.10 * s), (0.10 * s, -0.10 * s, 0.10 * s), 0.055 * s), k=0.05 * s)
    r = Rough(b, 0.014 * s, 34 / s, seed); f = r.__class__(b, 0.014 * s, 34 / s, seed); mouth = ellipsoid((0, -0.17 * s, -0.045 * s), (0.105 * s, 0.24 * s * deep, 0.155 * s))
    g = Shape(); g.add(f).cut(mouth, k=0.012 * s); e = 0.42 * s; V, Q = g.mesh((-e, -e, -e * 1.1), (e, e, e), 0.0085 * s, smooth=1, band=8)
    vo = K.ball((0, 0.0, -0.045 * s), 0.115 * s, 16, (0.98, 0.75, 1.35)); a = np.linspace(-2.4, 2.4, 17)
    return (V, [Q]), vo, np.stack([0.108 * s * np.sin(a), 0 * a - 0.150 * s + 0.05 * s * (1 - np.cos(a)) * 0.4, -0.05 * s - 0.155 * s * np.cos(a)], 1)


def tufts(centres, r, seed=0, h=None):
    """Clumps of moss laid over something."""
    g = np.random.default_rng(seed); s = Shape(); C = np.asarray(centres, float)
    for c in C: q = r * g.uniform(0.6, 1.25); s.add(ellipsoid(c, (q, q, q * 0.62)), k=r * 0.45)
    f = Rough(s, r * 0.16, 7.0 / r, seed); V, Q = f.mesh(C.min(0) - 1.7 * r, C.max(0) + 1.7 * r, h or r / 7, smooth=1, band=8); return V, [Q]


def hand(M, s=1.0, curl=0.5, seed=0, fingers=4):
    """Long root fingers from the wrist along local -Z, palm towards local -Y."""
    out = []; r = np.random.default_rng(seed)
    for k in range(fingers + 1):
        thumb = k == fingers; x = (k - (fingers - 1) / 2) * 0.036 * s if not thumb else 0.075 * s; L = (0.24 if not thumb else 0.15) * s * r.uniform(0.88, 1.1); d = np.array([x * 2.2, -0.02 * s, -1.0]) if not thumb else np.array([0.55, -0.4, -0.8])
        d = d / np.linalg.norm(d * [1, 1, 1]); p0 = np.array([x * 0.55, 0, -0.03 * s]); p1 = p0 + d * L * 0.4 + [0, 0.03 * s, 0]; p2 = p1 + d * L * 0.33 + [0, -curl * 0.10 * s, 0]; p3 = p2 + d * L * (0.34 - 0.2 * curl) + [0, -curl * 0.17 * s, 0]
        out.append(tube(smooth_path([p0, p1, p2, p3], 12), np.interp(np.linspace(0, 1, 12), [0, 0.38, 0.45, 0.7, 1], [0.024 * s, 0.018 * s, 0.022 * s, 0.015 * s, 0.003 * s]), 7))
    out.append(K.ball((0, 0, -0.03 * s), 0.058 * s, 12, (1.15, 0.7, 1.0))); V, Fs = K.join(*out); return xf(V, M), Fs


def pit(P, m, R=0.95, rim=0.17, level=0.115, seed=0, gap=None, n=26):
    """Round flooded pit with a broken stone rim."""
    g = np.random.default_rng(seed)
    for course in range(2):
        for i in range(n):
            a = 360 * (i + 0.5 * course) / n + g.uniform(-1.5, 1.5)
            if (gap and abs((a - gap[0] + 180) % 360 - 180) < gap[1]) or (course and g.random() < 0.28): continue
            hh = rim * 0.55; M = rotz(a) @ move((R + g.uniform(-0.02, 0.02), 0, hh * (0.5 + course))) @ rotx(g.uniform(-5, 5)) @ roty(g.uniform(-6, 6)); P.add(K.superbox((0.17 * g.uniform(0.85, 1.2), 2 * math.pi * R / n * 0.96, hh * g.uniform(0.95, 1.15)), M, 0.35, 12), m["stone"])
    P.add(K.lathe([(0.0, level), (R * 0.5, level), (R - 0.03, level)], 48, caps=False), m["pond"])
    for i in range(16):
        a = g.uniform(0, 2 * np.pi); q = R + g.uniform(0.10, 0.24); P.add(K.superbox((g.uniform(0.05, 0.13), g.uniform(0.05, 0.12), g.uniform(0.04, 0.09)), move((q * math.cos(a), q * math.sin(a), 0.02)) @ rotz(g.uniform(0, 90)), 0.4, 8), m["stone"])
    for i in range(26):
        a = g.uniform(0, 2 * np.pi); q = R - g.uniform(0.06, 0.16); b0 = np.array([q * math.cos(a), q * math.sin(a), level - 0.01]); L = g.uniform(0.12, 0.30); d = g.normal(size=3) * 0.10; P.add(tube([b0, b0 + [d[0] * L, d[1] * L, L * 0.6], b0 + [d[0] * L * 3, d[1] * L * 3, L]], [0.006, 0.005, 0.001], 5), m["moss"])
    a = np.arange(0, 2 * np.pi, 0.42) + g.uniform(-0.15, 0.15, 15); P.add(tufts(np.stack([(R + 0.02) * np.cos(a), (R + 0.02) * np.sin(a), 0 * a + rim * 1.02], 1)[g.random(15) < 0.7], 0.075, seed), m["moss"])


def fuzz(VF, n, length, w=0.006, seed=0, droop=0.5):
    """Blades of moss standing on a mesh of quads."""
    V, Fs = VF; Q = np.concatenate([f for f in Fs if f.shape[1] == 4]); r = np.random.default_rng(seed); q = Q[r.integers(0, len(Q), n)]; a, b, c, d = (V[q[:, i]] for i in range(4))
    N_ = np.cross(c - a, d - b); N_ /= np.maximum(np.linalg.norm(N_, axis=1), 1e-12)[:, None]; u = r.random((n, 1)); at = a * (1 - u) + c * u + (b - a) * (r.random((n, 1)) - 0.5)
    D = N_ + r.normal(size=(n, 3)) * 0.45 + np.array([0, 0, -droop]); D /= np.linalg.norm(D, axis=1)[:, None]; T = np.cross(D, r.normal(size=(n, 3))); T /= np.linalg.norm(T, axis=1)[:, None]; L = length * r.uniform(0.4, 1.3, (n, 1)); ww = w * r.uniform(0.6, 1.4, (n, 1))
    P = np.stack([at - T * ww, at + T * ww, at + D * L + np.array([0, 0, -1]) * L * droop * 0.4], 1).reshape(-1, 3); return P, [np.arange(3 * n).reshape(-1, 3)]


def mossy(P, m, VF, n, length=0.05, seed=0, M=None):
    """Moss with its blades."""
    P.add(VF, m["moss"], M=M); P.add(fuzz(VF, n, length, seed=seed), m["moss"], M=M)
