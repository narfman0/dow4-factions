"""Three rough shapes each of the Death Guard's bell-tower and avatar, for the owner to choose from.

    blender -b --factory-startup -P drafts.py -- close <name>...          one picture each, three-quarter view
    blender -b --factory-startup -P drafts.py -- line avatars|towers      all three beside the pack's models for size, game camera

env AVATARS_OUT (pictures, default ~/.cache/dow4-build/avatars), KIT (folder with monster-forge's kit.py), PX, SPP, REFS (death guard repo)."""
import bpy, math, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.expanduser("~")
OUT = os.environ.get("AVATARS_OUT") or HOME + "/.cache/dow4-build/avatars"
sys.path[:0] = [HERE, os.environ.get("KIT") or next(p for p in (OUT + "/kit", HOME + "/workspace/monster-forge/tools/build") if os.path.exists(p + "/kit.py"))]
import kit as K
from kit import Part, Shape, cone, ellipsoid, tube, smooth_path, frame, move, rotx, roty, rotz, xf
from parts import *
from mathutils import Vector
S = 6.0                                    # metres per unit: an avatar 2.0 high stands 12 m
REFS = os.environ.get("REFS") or HOME + "/workspace/dow4-death-guard"
PX, SPP = int(os.environ.get("PX") or 700), int(os.environ.get("SPP") or 64)


def pt(M, v): return (M @ np.array([*v, 1.0]))[:3]


def around(M, H, R, s0, s1, turns, a0=0.0, off=1.04):
    """Path wound round a bell from height s0 to s1 (0 = top, 1 = rim)."""
    q = np.linspace(0, 1, 60); s = s0 + (s1 - s0) * q; a = math.radians(a0) + 2 * np.pi * turns * q; r = np.interp(s, BELL_S, BELL_R) * R * off + 0.012
    return xf(np.stack([r * np.sin(a), -r * np.cos(a), -s * H], 1), M)


def body_bell(P, m, L, M, H, R, crack, holes, seed, light=1.0):
    P.add(bell(H, R, crack, holes, seed=seed), m["bronze"], M=M)
    V, Fs = K.ball((0, 0, -0.50 * H), 0.40 * R, 16, (1, 1, 0.75 * H / R)); V = V + (K.lumps(V, 14 / R, seed) * 0.10 * R)[:, None] * (V - V.mean(0)) / R; P.add((V, Fs), m["ember"], M=M)
    L += [(pt(M, (0, -0.55 * R, -0.55 * H)), 700 * light), (pt(M, (0, 0, -1.02 * H)), 500 * light)]


def foot(P, m, at, s=1.0, seed=0, heading=-90):
    r = np.random.default_rng(seed)
    for k in range(5):
        a = math.radians(heading + (k - 2) * 38 + r.uniform(-8, 8)); L = (0.26 if k != 0 else 0.2) * s * r.uniform(0.85, 1.15); d = np.array([math.cos(a), math.sin(a), 0])
        P.add(tube(smooth_path([at, at + d * L * 0.4 + [0, 0, -0.01], at + d * L * 0.75 + [0, 0, -at[2] * 0.62], at + d * L * 1.1 + [0, 0, -at[2] + 0.012]], 14), np.linspace(0.055 * s, 0.008 * s, 14), 7), m["hide"])


def head(P, m, M, s, seed=3, beard=0.32):
    g, v, rim = hood(s, seed); mossy(P, m, g, int(2600 * s), 0.026 * s, seed, M); P.add(v, m["void"], M=M)
    P.add(tendrils(xf(rim, M), beard * s, 0.011 * s, seed, 0.12), m["root"]); b = np.stack([np.linspace(-0.15, 0.15, 12) * s, np.full(12, 0.05 * s), np.full(12, -0.2 * s)], 1); P.add(tendrils(xf(b, M), 0.35 * s, 0.012 * s, seed + 1, 0.15), m["root"])


def flail(P, m, hand_at, lie, L, r, sag=None, seed=0):
    """Chain from the hand to the clapper; lie = (loop position, direction the clapper points)."""
    o, d = np.asarray(lie[0], float), np.asarray(lie[1], float); path = [hand_at, *(sag or []), o]
    P.add(chain(path, 0.085, 0.014, 0.06 if len(path) == 2 else 0), m["iron"]); P.add(clapper(L, r), m["bronze"], M=frame(o, -d))


# ------------------------------------------------------------------------------------------------ avatars
def avatar_a(m, L):
    """Knuckle-walker: the bell hangs between huge shoulders, the hood sits low in front of them."""
    P = Part("avatar_a"); M = move((0, -0.10, 1.70)) @ rotx(17); H, R = 0.86, 0.43
    body_bell(P, m, L, M, H, R, [(-24, 0.24, 0.80), (100, 0.14, 0.6)], [(-62, 0.42, 0.13), (62, 0.55, 0.11), (150, 0.4, 0.12)], 2)
    P.add(chain(around(M, H, R, 0.20, 0.62, 1.3, 40), 0.085, 0.015), m["iron"]); P.add(chain(around(M, H, R, 0.62, 0.30, 1.1, 200, 1.07), 0.085, 0.015), m["iron"])
    for y, z, k in ((0.0, 0.0, 1), (0.10, 0.05, 2), (-0.09, -0.03, 3)): P.add(roots([(-0.58, -0.06 + y * 0.4, 1.60 + z), (-0.30, 0.05 + y, 1.79 + z), (0, 0.09 + y, 1.86 + z), (0.30, 0.05 + y, 1.77 + z), (0.58, -0.06 + y * 0.4, 1.56 + z)], [0.085, 0.10, 0.09, 0.10, 0.08], 6, 1.1, seed=20 + k), m["hide"])
    c = [(x, 0.10 - abs(x) * 0.16 + RNG.uniform(-0.05, 0.05), 1.94 - 0.42 * abs(x) + RNG.uniform(-0.02, 0.02)) for x in np.linspace(-0.62, 0.62, 13)] + [(x, 0.20, 1.90 - 0.42 * abs(x)) for x in np.linspace(-0.4, 0.4, 7)]; mossy(P, m, tufts(c, 0.085, 4), 2600, 0.028)
    P.add(tendrils([(q[0], q[1] - 0.05, q[2] - 0.08) for q in c] + [(q[0], q[1] + 0.09, q[2] - 0.05) for q in c], 0.42, 0.012, 5, 0.14), m["root"])
    P.add(roots([(0, 0.20, 1.80), (0, 0.42, 1.45), (0, 0.44, 1.10), (0, 0.24, 0.80)], [0.12, 0.10, 0.09, 0.12], 6, 1.0, seed=1), m["hide"])
    P.add(roots([(-0.20, 0.17, 0.80), (0, 0.24, 0.74), (0.20, 0.17, 0.80)], [0.10, 0.13, 0.10], 5, 0.8, seed=2), m["hide"])
    for sx, wr, el in ((1, (0.66, -0.34, 0.30), (0.80, 0.04, 0.98)), (-1, (-0.74, -0.40, 0.40), (-0.84, 0.0, 1.04))):
        P.add(roots([(sx * 0.54, -0.06, 1.62), (sx * 0.70, 0.02, 1.34), el, ((el[0] + wr[0]) / 2 + sx * 0.02, -0.12, 0.66), wr], [0.125, 0.10, 0.085, 0.09, 0.055], 6, 1.3, seed=5 + sx), m["hide"])
        P.add(hand(move(wr) @ rotx(14 if sx > 0 else 4), 1.15, 0.45 if sx > 0 else 0.95, 3), m["hide"])
        P.add(tufts([(sx * 0.62, 0.0, 1.62), (sx * 0.72, 0.03, 1.46), (sx * 0.80, 0.06, 1.05)], 0.075, 8 + sx), m["moss"]); P.add(tendrils([np.array(el) + (RNG.uniform(-.06, .06), RNG.uniform(-.06, .06), 0) for _ in range(9)], 0.42, 0.011, 9 + sx, 0.16), m["root"])
        P.add(roots([(sx * 0.17, 0.18, 0.80), (sx * 0.30, -0.02, 0.50), (sx * 0.27, 0.14, 0.24), (sx * 0.27, 0.12, 0.10)], [0.12, 0.10, 0.075, 0.07], 5, 0.9, seed=11 + sx), m["hide"]); foot(P, m, np.array([sx * 0.27, 0.12, 0.09]), 1.05, 3 + sx)
        P.add(streams([np.array(wr) + (RNG.uniform(-.07, .07), RNG.uniform(-.05, .05), 0.05) for _ in range(5)] + [np.array(el) + (RNG.uniform(-.07, .07), RNG.uniform(-.05, .05), -0.05) for _ in range(5)], 0, 0.010, 13 + sx), m["water"])
    a = np.linspace(0, 6.28, 15)[:-1]; P.add(streams(xf(np.stack([R * np.cos(a), R * np.sin(a), 0 * a - H], 1), M), 0, 0.012, 4), m["water"])
    head(P, m, move((0, -0.44, 1.62)) @ rotx(24), 1.05); flail(P, m, (-0.74, -0.44, 0.22), ((-0.60, -0.86, 0.13), (0.86, -0.50, -0.06)), 0.50, 0.125, [(-0.80, -0.62, 0.04)])
    P.add(puddle((0, -0.12), 0.72, 1), m["marsh"]); return P


def avatar_b(m, L):
    """Walking gallows: the bent spine is the highest thing, the bell swings free beneath it, the head hangs out in front."""
    P = Part("avatar_b"); M = move((0.02, 0.0, 1.60)) @ rotx(6) @ roty(9); H, R = 0.66, 0.31
    body_bell(P, m, L, M, H, R, [(-28, 0.25, 0.85), (120, 0.14, 0.6)], [(40, 0.5, 0.15), (-75, 0.32, 0.13)], 5); spine = [(0, 0.40, 0.92), (0, 0.66, 1.26), (0, 0.56, 1.72), (0, 0.10, 2.00), (0, -0.40, 1.92), (0, -0.80, 1.66), (0, -0.92, 1.46)]
    P.add(roots(spine, [0.11, 0.095, 0.105, 0.10, 0.095, 0.07, 0.055], 7, 1.6, seed=1), m["hide"]); C = smooth_path(spine, 40)
    for i in range(5, 34, 3): P.add(tube([C[i], C[i] + 0.13 * K.unit(C[i] - (0, 0.05, 1.25)), C[i] + 0.24 * K.unit(C[i] - (0, 0.0, 1.05))], [0.034, 0.022, 0.003], 7), m["root"])
    for y in (0.10, -0.12): P.add(chain([(0, y, 1.96), (0.02, 0.0, 1.61)], 0.07, 0.013), m["iron"])
    for i, (y, w, z) in enumerate(((0.34, 0.42, 1.20), (-0.04, 0.46, 1.28))):
        for sx in (1, -1): P.add(tube(smooth_path([(0, y, 1.92), (sx * w * 0.8, y - 0.02, 1.80), (sx * w, y - 0.08, 1.38), (sx * w * 0.78, y - 0.20, z + (0.10 if sx > 0 else 0))], 22), np.linspace(0.042, 0.010, 22), 7), m["root"])
    P.add(chain(around(M, H, R, 0.3, 0.60, 1.1, 100), 0.075, 0.013), m["iron"])
    for sx, el, wr in ((1, (0.78, 0.14, 1.12), (0.60, -0.62, 0.30)), (-1, (-0.84, 0.04, 1.26), (-0.76, -0.78, 1.02))):
        P.add(roots([(0, -0.26, 1.94), (sx * 0.32, -0.26, 1.90), (sx * 0.60, -0.08, 1.58), el, ((el[0] + wr[0]) / 2, (el[1] + wr[1]) / 2 + 0.03, (el[2] + wr[2]) / 2 - 0.02), wr], [0.08, 0.085, 0.07, 0.062, 0.065, 0.04], 5, 1.6, seed=3 + sx), m["hide"])
        P.add(hand(move(wr) @ rotx(16 if sx > 0 else -10), 1.2, 0.35 if sx > 0 else 1.0, 6), m["hide"]); P.add(tendrils([np.array(el) + (RNG.uniform(-.04, .04), RNG.uniform(-.04, .04), 0) for _ in range(9)], 0.50, 0.010, 7 + sx, 0.14), m["root"])
        P.add(roots([(sx * 0.10, 0.40, 0.94), (sx * 0.30, 0.02, 0.76), (sx * 0.28, 0.26, 0.44), (sx * 0.27, 0.44, 0.24), (sx * 0.27, 0.32, 0.08)], [0.10, 0.075, 0.055, 0.05, 0.05], 5, 1.2, seed=9 + sx), m["hide"]); foot(P, m, np.array([sx * 0.27, 0.30, 0.08]), 1.05, 5 + sx)
        P.add(streams([np.array(wr) + (RNG.uniform(-.06, .06), RNG.uniform(-.05, .05), 0) for _ in range(5)] + [np.array(el) + (RNG.uniform(-.05, .05), RNG.uniform(-.05, .05), -0.04) for _ in range(5)], 0, 0.009, 15 + sx), m["water"])
    c = [C[i] + (RNG.uniform(-.05, .05), 0, 0.07) for i in range(10, 32, 2)]; mossy(P, m, tufts(c, 0.07, 3), 2600, 0.028); P.add(tendrils([q + (RNG.choice((-1, 1)) * 0.08, 0, -0.07) for q in c for _ in range(3)], 0.40, 0.010, 4, 0.12), m["root"])
    a = np.linspace(0, 6.28, 12)[:-1]; P.add(streams(xf(np.stack([R * np.cos(a), R * np.sin(a), 0 * a - H], 1), M), 0, 0.011, 4), m["water"])
    head(P, m, move((0, -0.99, 1.40)) @ rotx(20), 0.92, 5, 0.6); flail(P, m, (-0.76, -0.84, 0.88), ((-0.76, -0.87, 0.55), (0.05, 0.05, -1)), 0.42, 0.11)
    P.add(puddle((0, -0.05), 0.60, 2), m["marsh"]); return P


def avatar_c(m, L):
    """Drowned bell: he is inside the bell, which covers him to the knees; the arms come out through rusted holes."""
    P = Part("avatar_c"); M = move((0, -0.14, 1.72)) @ rotx(13) @ roty(-4); H, R = 1.22, 0.55
    body_bell(P, m, L, M, H, R, [(-20, 0.24, 0.80), (75, 0.12, 0.45), (170, 0.16, 0.6)], [(-88, 0.27, 0.27), (88, 0.27, 0.27), (-40, 0.66, 0.10), (52, 0.78, 0.09)], 9, 1.6)
    for s0, s1, t, a in ((0.36, 0.58, 1.05, 30), (0.80, 0.70, 1.05, 60)): P.add(chain(around(M, H, R, s0, s1, t, a), 0.095, 0.017), m["iron"])
    c = [pt(M, (0.20 * math.cos(a) * q, 0.24 * math.sin(a) * q, 0.03 - 0.05 * q)) for a in np.arange(0, 6.2, 0.7) for q in (0.6, 1.15)]; mossy(P, m, tufts(c, 0.085, 4), 2600, 0.028); P.add(tendrils([np.array(q) - (0, 0, 0.03) for q in c for _ in range(3)], 0.55, 0.011, 5, 0.10), m["root"])
    for sx, el, wr in ((1, (0.88, 0.06, 0.98), (0.78, -0.40, 0.32)), (-1, (-0.90, 0.0, 1.06), (-0.84, -0.46, 0.44))):
        sh = pt(M, (sx * 0.20, 0, -0.30 * H)); P.add(roots([sh, (sx * 0.58, -0.04, 1.42), el, ((el[0] + wr[0]) / 2 + sx * 0.02, -0.14, 0.66), wr], [0.10, 0.105, 0.08, 0.09, 0.055], 6, 1.4, seed=5 + sx), m["hide"])
        P.add(hand(move(wr) @ rotx(14 if sx > 0 else 4), 1.2, 0.45 if sx > 0 else 0.95, 3), m["hide"]); P.add(tufts([(sx * 0.60, -0.03, 1.48), (sx * 0.72, 0.0, 1.32)], 0.08, 8 + sx), m["moss"]); P.add(tendrils([np.array(el) + (RNG.uniform(-.06, .06), RNG.uniform(-.06, .06), 0) for _ in range(9)], 0.42, 0.011, 9 + sx, 0.16), m["root"])
        P.add(roots([(sx * 0.18, 0.12, 0.95), (sx * 0.30, 0.0, 0.52), (sx * 0.28, 0.12, 0.26), (sx * 0.28, 0.10, 0.10)], [0.13, 0.12, 0.09, 0.08], 6, 0.9, seed=11 + sx), m["hide"]); foot(P, m, np.array([sx * 0.28, 0.10, 0.10]), 1.2, 3 + sx)
        P.add(streams([np.array(wr) + (RNG.uniform(-.07, .07), RNG.uniform(-.05, .05), 0.05) for _ in range(5)], 0, 0.010, 13 + sx), m["water"])
    a = np.linspace(0, 6.28, 27)[:-1]; rim = xf(np.stack([R * np.cos(a), R * np.sin(a), 0 * a - H], 1), M); P.add(streams(rim, 0, 0.015, 4), m["water"]); P.add(tendrils(rim[::2] * [0.93, 0.93, 1], 0.30, 0.013, 6, 0.10), m["root"])
    head(P, m, move((0, -0.42, 1.70)) @ rotx(20), 1.08, 7, 0.5); flail(P, m, (-0.84, -0.50, 0.24), ((-0.62, -0.98, 0.16), (0.88, -0.45, -0.05)), 0.60, 0.15, [(-0.92, -0.72, 0.05)])
    P.add(puddle((0, -0.12), 0.80, 3), m["marsh"]); return P


# ------------------------------------------------------------------------------------------------ towers
def hung(P, m, at, drop, R, H=None, seed=0, tilt=0.0, light=None, L=None):
    """A bell on a chain below `at`."""
    H = H or R * 1.55; at = np.asarray(at, float); top = at - (0, 0, drop); P.add(chain([at, top], 0.07, 0.012), m["iron"]); M = move(top) @ rotx(tilt) @ roty(tilt * 0.6)
    P.add(bell(H, R, [(RNG.uniform(-50, 10), 0.09, 0.55)], [], h=R / 30, seed=seed), m["bronze"], M=M); P.add(clapper(H * 1.12, R * 0.20), m["iron"], M=M @ move((0, 0, -0.06 * H)))
    r = np.random.default_rng(seed); a = r.uniform(0, 6.28, 5); P.add(streams(xf(np.stack([R * np.cos(a), R * np.sin(a), 0 * a - H], 1), M), 0.12, 0.008, seed), m["water"]); P.add(tufts([pt(M, (0.25 * R, 0.1 * R, 0.0)), pt(M, (-0.2 * R, -0.25 * R, -0.02))], R * 0.26, seed), m["moss"])


def lattice(P, m, axis, widths, levels, clad, seed=0, faces=(0, 1, 2, 3)):
    """Four-posted timber frame along a bent axis. clad = share of boards per storey. Returns centre, side vectors and corners per level."""
    r = np.random.default_rng(seed); A_ = smooth_path(axis, 80); T, Nn, B = K.path_frames(A_, (0, 1, 0.01)); out = []
    for i, q in enumerate(np.linspace(0, 1, levels)):
        j = int(q * 79); w = np.interp(q, np.linspace(0, 1, len(widths)), widths); C = A_[j]; out.append((C, Nn[j], B[j], T[j], [C + w * (a * Nn[j] + b * B[j]) for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))], w))
    for k in range(4):
        path = [o[4][k] for o in out]; P.add(tube(smooth_path(path, 26), np.linspace(0.052, 0.034, 26) * (1 + r.uniform(-0.1, 0.1, 26)), 5), m["timber"])
    for i in range(levels - 1):
        lo, hi = out[i][4], out[i + 1][4]; cen = (out[i][0] + out[i + 1][0]) / 2
        for k in range(4):
            a0, a1, b0, b1 = lo[k], lo[(k + 1) % 4], hi[k], hi[(k + 1) % 4]; n = (a0 + a1 + b0 + b1) / 4 - cen; P.add(beam(b0 + (b0 - b1) * 0.12, b1 + (b1 - b0) * 0.12, 0.036), m["timber"])
            if clad[i] < 0.95: P.add(beam(a0, b1, 0.026), m["timber"]); (r.random() < 0.7) and P.add(beam(a1, b0, 0.024), m["timber"])
            if k in faces or clad[i] > 0.9:
                nb = max(3, int(np.linalg.norm(a1 - a0) / 0.085))
                for j in range(nb):
                    if r.random() < clad[i]:
                        q = (j + 0.5) / nb; u, v = r.uniform(-0.04, 0.05), r.uniform(0.86, 1.07); p0 = a0 * (1 - q) + a1 * q; p1 = b0 * (1 - q) + b1 * q; P.add(plank(p0 + (p1 - p0) * u + K.unit(n) * 0.03, p0 + (p1 - p0) * v + K.unit(n) * 0.03, 0.078, 0.014, n), m["timber" if r.random() < 0.75 else "wet"])
    return out


def roof(P, m, C, x, y, z, w, h, bend=(0, 0, 0), seed=0, rows=5):
    """Four-sided roof of broken shingles, its tip pulled towards `bend`; bronze point on top."""
    r = np.random.default_rng(seed); C, x, y, z = (np.asarray(v, float) for v in (C, x, y, z)); bend = np.asarray(bend, float)
    def at(q, a, b): return C + z * h * q + bend * q * q + (x * a + y * b) * w * ((1 - q) ** 1.25 + 0.035)
    G = [np.array([at(q, a, b) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]) * 1.0 for q in np.linspace(0, 1, 9)]; V = np.concatenate(G); P.add((V, [K.grid_quads(9, 4, closed_v=True)]), m["wet"])
    side = [((1, 1), (-1, 1)), ((-1, 1), (-1, -1)), ((-1, -1), (1, -1)), ((1, -1), (1, 1))]
    for (a, b) in side:
        for i in range(rows * 2):
            q = i / (rows * 2) * 0.86; p, s = at(q, *a), at(q, *b); p2, s2 = at(q + 0.13, *a), at(q + 0.13, *b); n = np.cross(s - p, p2 - p); n = n if n @ ((p + s) / 2 - at(q, 0, 0)) > 0 else -n; k = max(1, int(np.linalg.norm(s - p) / 0.075))
            for j in range(k):
                if r.random() < 0.87: t = (j + 0.5) / k; P.add(plank(p * (1 - t) + s * t + K.unit(n) * 0.022, p2 * (1 - t) + s2 * t + K.unit(n) * 0.004, np.linalg.norm(s - p) / k * 0.93, 0.012, n), m["timber" if r.random() < 0.6 else "wet"])
    tip = at(1, 0, 0); P.add(tube([tip - z * 0.05, tip + z * 0.05 + bend * 0.1, tip + z * 0.16 + bend * 0.35], [0.036, 0.03, 0.003], 8), m["bronze"]); P.add(K.ball(tip, 0.045, 12), m["bronze"])
    P.add(tufts([at(q, a, b) + z * 0.02 for q, a, b in ((0.05, 0.9, -0.9), (0.12, -0.8, -0.95), (0.3, -0.95, 0.2), (0.02, -0.95, 0.6), (0.4, 0.3, -0.95))], 0.055, seed), m["moss"]); return tip


def tower_1(m, L):
    """Crooked finger: one tower bends over the pit, the largest bell hangs from its tip."""
    P = Part("tower_1"); pit(P, m, seed=1, gap=(180, 22)); L += [((0.1, -0.1, 0.34), 900), ((0.35, 0.1, 0.8), 260)]
    ax = [(-0.98, 0.16, 0.0), (-0.98, 0.14, 0.55), (-0.80, 0.09, 1.15), (-0.42, 0.04, 1.70), (0.10, 0.0, 2.04)]; O = lattice(P, m, ax, [0.33, 0.27, 0.22, 0.18, 0.16], 7, [0.9, 0.55, 0.3, 0.15, 0.35, 0.8], 2)
    C, n, b, t, _, w = O[-1]; roof(P, m, C, n, b, t, w * 1.45, 0.62, (0.05, 0, -0.16), 3)
    tip = O[-1][0]; P.add(beam(tip + (-0.12, 0, 0.0), tip + (0.34, -0.02, -0.10), 0.05), m["timber"]); hung(P, m, tip + (0.20, -0.02, -0.10), 0.22, 0.31, seed=3, tilt=5)
    c = O[4][0]; P.add(beam(c + (-0.1, 0.1, 0.0), c + (0.10, -0.52, 0.06), 0.042), m["timber"]); P.add(beam(c + (0.02, -0.12, -0.26), c + (0.08, -0.40, 0.04), 0.03), m["timber"]); hung(P, m, c + (0.09, -0.46, 0.04), 0.12, 0.20, seed=4, tilt=-4)
    c = O[3][0]; P.add(beam(c + (0.1, 0.05, 0.05), c + (-0.62, -0.10, 0.10), 0.040), m["timber"]); P.add(beam(c + (-0.16, 0, -0.24), c + (-0.46, -0.07, 0.08), 0.028), m["timber"]); hung(P, m, c + (-0.55, -0.09, 0.08), 0.10, 0.145, seed=6, tilt=3)
    P.add(beam((-1.62, 0.30, 0), O[3][0] + (-0.10, 0.1, 0), 0.05), m["timber"]); P.add(beam((-1.50, -0.32, 0), O[2][0] + (-0.12, -0.12, 0.05), 0.045), m["timber"]); P.add(chain([tip, (0.30, 0.55, 1.0), (0.62, 0.80, 0.16)], 0.08, 0.014), m["iron"])
    P.add(tufts([q + (RNG.uniform(-.05, .05), RNG.uniform(-.05, .05), 0.04) for o in O[1:6] for q in (o[4][0], o[4][2])], 0.06, 5), m["moss"]); P.add(tendrils([O[i][4][k] for i in (3, 4, 5) for k in range(4) for _ in range(2)], 0.34, 0.010, 6, 0.10), m["root"]); return P


def tower_2(m, L):
    """Three gallows: three crooked masts of different height lean past each other over the pit, one bell each."""
    P = Part("tower_2"); pit(P, m, seed=2); L += [((0, 0, 0.36), 1000), ((0.1, -0.1, 1.0), 220)]; T = []
    for k, (b, mid, top, arm, w, R, drop) in enumerate((((-0.86, 0.66, 0), (-0.66, 0.42, 1.25), (-0.16, 0.14, 2.30), (0.42, -0.06, 2.42), 0.125, 0.32, 0.30), ((1.12, 0.22, 0), (0.98, 0.10, 0.95), (0.60, -0.08, 1.62), (0.06, -0.40, 1.62), 0.105, 0.225, 0.16), ((-1.12, -0.30, 0), (-1.10, -0.32, 0.62), (-0.90, -0.34, 1.12), (-0.46, -0.44, 1.16), 0.085, 0.17, 0.10))):
        b, mid, top, arm = (np.array(v, float) for v in (b, mid, top, arm)); side = K.unit(np.cross(top - b, (0, 0, 1))); T.append((b, top, arm))
        for s in (-1, 1): P.add(tube(smooth_path([b + side * s * w * 2.4, mid + side * s * w * 1.3, top + side * s * w * 0.6], 18), np.linspace(w, w * 0.6, 18) * RNG.uniform(0.9, 1.1, 18), 6), m["timber"])
        A2 = smooth_path([b, mid, top], 20)
        for i in range(2, 19, 2): q = i / 19; ww = np.interp(q, [0, 0.5, 1], [2.4, 1.3, 0.6]) * w * 1.35; P.add(beam(A2[i] - side * ww, A2[i] + side * ww + (0, 0, RNG.uniform(-.03, .03)), 0.026), m["timber"])
        P.add(beam(top + (top - arm) * 0.45 + (0, 0, -0.03), arm, w * 0.85, w * 0.45), m["timber"]); P.add(beam(A2[14], top + (arm - top) * 0.55, w * 0.45), m["timber"]); out = K.unit(b * [1, 1, 0]); P.add(beam(b + out * 0.45, A2[10], w * 0.7), m["timber"])
        P.add(tube([top - (0, 0, 0.05), top + (top - mid) * 0.12, top + (top - mid) * 0.30], [w * 0.7, w * 0.45, 0.004], 6), m["bronze"])
        hung(P, m, arm + (top - arm) * 0.08, drop, R, seed=11 + k, tilt=(5, -5, 4)[k]);
        P.add(tufts([A2[i] + (RNG.uniform(-.04, .04), RNG.uniform(-.04, .04), 0.06) for i in (4, 9, 13, 17)] + [top + (arm - top) * 0.4 + (0, 0, 0.05)], w * 0.8, 3 + k), m["moss"]); P.add(tendrils([top + (arm - top) * q for q in np.linspace(-0.3, 0.95, 14)], 0.36 * R / 0.22, 0.010, 4 + k, 0.10), m["root"])
    P.add(chain([T[0][1], (0.25, 0.15, 1.72), T[1][1]], 0.08, 0.014), m["iron"]); P.add(chain([T[1][0] * 0.9 + (0, 0, 0.7), (0.1, -0.5, 0.62), T[2][1]], 0.08, 0.014), m["iron"]); P.add(chain([T[0][0] + (0.1, -0.1, 0.9), (-0.7, -0.1, 0.85), T[2][1]], 0.08, 0.014), m["iron"]); return P


def tower_3(m, L):
    """Drowned steeple: three crooked storeys, each turned and slipped on the one below, sinking into the pit; a bell in every storey."""
    P = Part("tower_3"); pit(P, m, seed=3, R=1.02); L += [((-0.55, -0.65, 0.34), 700), ((0.6, -0.5, 0.34), 400)]; M = move((-0.30, 0.08, 0.0)) @ roty(13) @ rotx(3); r = np.random.default_rng(4); bells = []
    for k, (w, h, yaw, lean, slip) in enumerate(((0.46, 0.80, 8, 5, 0.0), (0.37, 0.62, -13, 5, 0.05), (0.285, 0.50, 11, -6, 0.05))):
        M = M @ move((slip, 0, 0)) @ rotz(yaw) @ roty(lean); c = [(-w, -w), (w, -w), (w, w), (-w, w)]; g = lambda x, y, z: pt(M, (x, y, z)); taper = 0.90
        for i, (x, y) in enumerate(c):
            P.add(beam(g(x, y, -0.05), g(x * taper, y * taper, h + 0.03), 0.075), m["timber"]); x2, y2 = c[(i + 1) % 4]; n = g((x + x2), (y + y2), 0) - g(0, 0, 0)
            for z in (0.02, h): q = 1 - (1 - taper) * z / h; P.add(beam(g(x * q * 1.1, y * q * 1.1, z), g(x2 * q * 1.1, y2 * q * 1.1, z), 0.055), m["timber"])
            nb = int(2 * w / 0.082); opened = i in (0, 3)
            for j in range(nb):
                q = (j + 0.5) / nb; px, py = x * (1 - q) + x2 * q, y * (1 - q) + y2 * q; u = abs(q - 0.5) * 2; arch = h * (0.93 - 0.42 * max(0, u - 0.05) ** 2.2 / 0.6)
                if r.random() < 0.07: continue
                if opened and u < 0.84:
                    sill = h * (0.07 + r.uniform(-0.03, 0.05)); P.add(plank(g(px * 1.03, py * 1.03, 0), g(px * 1.03, py * 1.03, sill), 0.078, 0.02, n), m["timber"]); P.add(plank(g(px * taper * 1.05, py * taper * 1.05, arch), g(px * taper * 1.03, py * taper * 1.03, h), 0.078, 0.02, n), m["timber"])
                else: P.add(plank(g(px * 1.03, py * 1.03, r.uniform(-0.05, 0.02)), g(px * taper * 1.03, py * taper * 1.03, h * r.uniform(0.93, 1.02)), 0.078, 0.02, n), m["timber" if r.random() < 0.7 else "wet"])
        P.add(beam(g(-w * taper, 0, h * 0.93), g(w * taper, 0, h * 0.93), 0.05), m["timber"]); R = w * 0.66; bells.append((g(0, 0, h * 0.93), R)); hung(P, m, g(0, 0, h * 0.95), h * (0.24, 0.17, 0.12)[k], R, H=h * (0.52, 0.56, 0.58)[k], seed=21 + k, tilt=(4, -6, 7)[k]); L.append((g(-w * 0.5, -w * 0.7, h * 0.12), 110 * (w / 0.4)))
        e = w * taper * 1.22; M = M @ move((0, 0, h))                                                   # eaves
        for i, (x, y) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            x2, y2 = ((-1, -1), (1, -1), (1, 1), (-1, 1))[(i + 1) % 4]; ng = int(2 * e / 0.085); n = pt(M, (x + x2, y + y2, 1.6)) - pt(M, (0, 0, 0))
            for j in range(ng):
                q = (j + 0.5) / ng; a = (x * (1 - q) + x2 * q) * e, (y * (1 - q) + y2 * q) * e; b = a[0] * 0.60, a[1] * 0.60
                if r.random() < 0.88: P.add(plank(pt(M, (*a, -0.02 + r.uniform(-.02, .02))), pt(M, (*b, 0.14)), 0.088, 0.016, n), m["wet" if r.random() < 0.5 else "timber"])
        P.add(tufts([pt(M, (x * e * 0.85, y * e * 0.85, 0.0)) for x, y in ((-1, -1), (1, -1), (-0.2, -1), (-1, 0.4))], 0.06, k), m["moss"]); P.add(tendrils([pt(M, (x * e, y * e, -0.06)) for x, y in [(q, -1) for q in np.linspace(-1, 1, 8)] + [(-1, q) for q in np.linspace(-1, 1, 8)]], 0.22, 0.010, k, 0.10), m["root"])
    X, Y, Z = M[:3, 0], M[:3, 1], M[:3, 2]; roof(P, m, M[:3, 3], X, Y, Z, 0.31, 0.78, (0.20, 0, -0.06), 6, 7)
    for a, b in (((1.42, -0.10, 0), (0.42, 0.02, 1.10)), ((1.30, 0.62, 0), (0.42, 0.30, 0.86)), ((-1.22, 0.55, 0), (-0.42, 0.36, 0.72))): P.add(beam(a, b, 0.07), m["timber"])
    P.add(chain([(0.30, -0.36, 1.42), (0.75, -0.62, 0.72), (0.98, -0.60, 0.12)], 0.08, 0.014), m["iron"]); return P


THINGS = dict(a=avatar_a, b=avatar_b, c=avatar_c, t1=tower_1, t2=tower_2, t3=tower_3)
HEIGHT = dict(a=12, b=12, c=12, t1=15, t2=15, t3=15)


# ------------------------------------------------------------------------------------------------ scene
def stage(ground=260):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = 0.6
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (0.16, 0.20, 0.24, 1); b.inputs[1].default_value = 0.8
    for rot, e, col, ang in (((0.80, 0.10, 0.75), 4.2, (1, 0.93, 0.82), 3), ((1.05, 0, -2.2), 2.6, (0.65, 0.82, 1), 8), ((0.9, 0, -0.9), 0.9, (0.8, 0.9, 1), 20)):
        l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); l.data.energy = e; l.data.color = col; l.data.angle = math.radians(ang); l.rotation_euler = rot; sc.collection.objects.link(l)
    bpy.ops.mesh.primitive_plane_add(size=ground); g = bpy.context.object; m, nt, b = K._new("ground"); N = Nodes(nt); tc = N.node("ShaderNodeTexCoord"); n = N.noise(tc.outputs["Object"], 0.25, 8.0, 0.65); f = N.noise(tc.outputs["Object"], 3.0, 5.0, 0.7)
    N.link(N.mix(N.math("MULTIPLY", n, f), (0.016, 0.015, 0.013), (0.15, 0.135, 0.115)), b.inputs["Base Color"]); K._set(b, rough=0.9); N.link(N.bump(f, 0.6, 0.12), b.inputs["Normal"]); g.data.materials.append(m)
    c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; return c


def place(name, m, x=0.0, y=0.0, turn=0.0):
    t0 = time.time(); L = []; RNG.bit_generator.state = START; ob = THINGS[name](m, L).object(sharp=42); V = np.empty(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3); top = V[:, 2].max(); s = HEIGHT[name] / top
    ob.scale = (s, s, s); ob.location = (x, y, 0); ob.rotation_euler[2] = math.radians(turn); bpy.context.view_layer.update()
    for p, e in L:
        l = bpy.data.objects.new("glow", bpy.data.lights.new("glow", "POINT")); l.data.energy = e * 1.3; l.data.color = GREEN; l.data.shadow_soft_size = 0.5; l.location = ob.matrix_world @ Vector(p); l.visible_camera = l.visible_glossy = False; bpy.context.scene.collection.objects.link(l)
    lo, hi = V.min(0) * s, V.max(0) * s; print(f"BUILT {name} tris {sum(len(p.vertices) - 2 for p in ob.data.polygons)} raw top {top:.3f} height {HEIGHT[name]} m width {hi[0] - lo[0]:.1f} depth {hi[1] - lo[1]:.1f} {time.time() - t0:.0f}s", flush=True); return ob


def reference(path, height, x, y, turn=0.0, clip=None):
    """A model of the pack, at the height the game draws it (mapping.json; measured at rest, as the plugin does)."""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{REFS}/{path}"); new = [o for o in bpy.data.objects if o not in old]; arm = next((o for o in new if o.type == "ARMATURE"), None)
    for o in [o for o in new if o.type == "MESH" and o.name.startswith("Icosphere")]: new.remove(o); bpy.data.objects.remove(o)
    def box():
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); Q = []
        for o in new:
            if o.type == "MESH": e = o.evaluated_get(dg); v = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get("co", v); Mw = np.array(e.matrix_world); Q.append(v.reshape(-1, 3) @ Mw[:3, :3].T + Mw[:3, 3])
        Q = np.concatenate(Q); return Q.min(0), Q.max(0)
    if arm: arm.data.pose_position = "REST"
    lo, hi = box(); s = height / (hi[2] - lo[2])
    if arm:
        arm.data.pose_position = "POSE"; act = next((a for a in bpy.data.actions if clip and a.name.startswith(clip)), None)
        for t in (arm.animation_data.nla_tracks if arm.animation_data else []): t.mute = True
        if act and arm.animation_data: arm.animation_data.action = act; arm.animation_data.action_slot = arm.animation_data.action_slot or act.slots[0]; bpy.context.scene.frame_set(int(act.frame_range[0]) + 4)
    e = bpy.data.objects.new("ref", None); bpy.context.scene.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent = e
    e.scale = (s, s, s); e.rotation_euler[2] = math.radians(turn); e.location = (x, y, 0); lo2, hi2 = box(); e.location = (x, y, -min(lo2[2], 0) if arm else 0)
    print(f"REF {path} height {height} width {hi2[0] - lo2[0]:.1f} depth {hi2[1] - lo2[1]:.1f} top now {hi2[2]:.1f} clip {clip}", flush=True)


def shoot(c, eye_dir, at, dist, lens, size, path):
    y, p = (math.radians(v) for v in eye_dir); at = Vector(at); c.location = at + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * dist; c.rotation_euler = (at - c.location).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lens; c.data.clip_end = 1000
    r = bpy.context.scene.render; r.resolution_x, r.resolution_y = size; r.image_settings.file_format = "PNG"; r.filepath = path; t0 = time.time(); bpy.ops.render.render(write_still=True); print(f"SHOT {path} {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs(OUT, exist_ok=True); bpy.context.scene.render.threads_mode = "AUTO"; c = stage(); m = mats()
    if a[0] == "close":
        for n in a[1:]:
            ob = place(n, m); h = HEIGHT[n]
            for v in (os.environ.get("VIEW") or "q").split(","):
                yaw, pitch = dict(q=(-32, 14), front=(0, 8), left=(90, 8), back=(150, 16), game=(-25, 45))[v]; shoot(c, (yaw, pitch), (0, 0, h * 0.47), h * 3.05, 70, (PX, int(PX * 1.15)), f"{OUT}/{n}_{v}.png")
            for o in list(bpy.data.objects):
                if o is ob or o.name.startswith("glow"): bpy.data.objects.remove(o)
    else:
        towers = a[1] == "towers"; X = (-35, -15, 5) if towers else (-27, -12, 3)
        for n, x in zip(("t1", "t2", "t3") if towers else ("a", "b", "c"), X): place(n, m, x, 0, 20)
        reference("out/remake/bld_daemon_pit/bld_daemon_pit.glb", 12, 36 if towers else 32, 2)
        reference("out/glb/stl_mortarion.glb", 7.6, 19.5 if towers else 16.5, -3 if towers else 0, 0, "idle_1")
        for i, (x, y) in enumerate(((0, 0), (2.2, 0.8), (-2.1, 1.0), (1.2, -1.9), (-1.2, -1.7))): reference("out/surface/plague_marine.glb", 2.7, (19.5 if towers else 16.5) + x, -11 + y, 8 * i - 14, "idle_1")
        shoot(c, (0, 45), (1.5 if towers else 5, 0.5, 3), 135 if towers else 116, 50, (PX * 3, int(PX * 0.94)), f"{OUT}/line_{a[1]}.png")
