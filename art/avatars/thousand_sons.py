"""Thousand Sons: The Unblinking (an empty floating robe in a ring of stone splinters, hands of light) and the Ring of Obelisks."""
from chaos_parts import *


def eye(P, m, M, s=1.0, col="blue"):
    """A lidless eye: an almond of light round an upright slit, nothing behind it."""
    a = np.linspace(0, 2 * np.pi, 33); x = np.cos(a); P.add(tube(xf(np.stack([0.100 * s * x, -0.01 * s * np.abs(np.sin(a)), 0.050 * s * np.sin(a) * np.abs(np.sin(a)) ** 0.25], 1), M), 0.010 * s, 6), m["fire_" + col]); P.add(K.ball((0, -0.012 * s, 0), 0.036 * s, 14, (1, 0.5, 1)), m["core_" + col], M=M); P.add(K.ball((0, -0.030 * s, 0), 0.034 * s, 12, (0.20, 0.35, 0.95)), m["void"], M=M)


def ring_of(P, m, M, rx, ry, n, L, w, seed=0, along=True, glow=True, wob=8):
    """Splinters round an ellipse in the local XY plane; along = they follow the ring, else they point outwards."""
    g = np.random.default_rng(seed)
    for k in range(n):
        a = 2 * np.pi * (k + g.uniform(-0.15, 0.15)) / n; q = 1 + g.uniform(-0.05, 0.05); c = V3(q * rx * math.cos(a), q * ry * math.sin(a), g.uniform(-0.05, 0.05)); t = unit(V3(-rx * math.sin(a), ry * math.cos(a), 0)) if along else unit(c * [1, 1, 0]); big = 1.0 if k % 2 == 0 else 0.62; Lk = L * big * g.uniform(0.9, 1.25); wk = w * big * g.uniform(0.85, 1.25)
        F = frame(c, t, (0, 0, 1)) @ rotz(g.uniform(0, 360)) @ rotx(g.uniform(-wob, wob)) @ roty(g.uniform(-wob, wob)); P.add(splinter(Lk, wk, seed * 50 + k, 4 + k % 3), m["sand"], M=M @ F)
        if glow: z = np.linspace(-0.26, 0.30, 7) * Lk; P.add(tube(xf(np.stack([wk * 0.42 * (1 - np.abs(z) / Lk) * np.cos(1.7 + 0 * z) + g.normal(size=7) * 0.006, -wk * 0.40 * (1 - 1.2 * np.abs(z) / Lk), z], 1), M @ F), 0.014, 5), m["core_blue"])


def mantle(P, m, z, rx, ry, cy=0.03, seed=0, drop=0.34, mat="slate"):
    """Short torn cape over the shoulders."""
    R, hem, _ = robe([(z, rx * 0.45, ry * 0.55, 0, cy), (z - drop * 0.25, rx, ry, 0, cy), (z - drop * 0.7, rx * 1.16, ry * 1.22, 0, cy), (z - drop, rx * 1.20, ry * 1.30, 0, cy)], 7, 0.05, seed=seed, ragged=0.14); P.add(R, m[mat]); trim(P, m, hem, 0.016)


def light_hand(P, m, M, s, curl=0.35, seed=0): P.add(hand(np.eye(4), 1.0, curl, seed), m["pool_blue"], M=M @ sc(s)); P.add(K.ball((0, 0, -0.03 * s), 0.05 * s, 10, (1, 0.7, 1)), m["core_blue"], M=M)


def trim(P, m, path, r=0.018): P.add(tube(path, r, 6), m["gold"])


def head(P, m, M, s, eyes=1.0): c, v, rim = cowl(s); P.add(c, m["blue"], M=M); P.add(v, m["void"], M=M); trim(P, m, xf(rim, M), 0.015 * s); eye(P, m, M @ move((0, -0.115 * s, -0.015 * s)), eyes * s)


def ts_a(m, L):
    """The Hollow Pilgrim: a tall robe with nothing under it, the splinters circle its hips like a belt."""
    P = Part("ts_a"); R, hem, e = robe([(1.62, 0.20, 0.17, 0, 0.02), (1.50, 0.40, 0.24, 0, 0.03), (1.15, 0.33, 0.25, 0, 0.04), (0.75, 0.42, 0.38, 0, 0.06), (0.35, 0.60, 0.58, 0, 0.12), (0.10, 0.74, 0.74, 0, 0.18)], 12, 0.12, seed=1, gap=34); P.add(R, m["blue"]); trim(P, m, hem, 0.022); [trim(P, m, q, 0.020) for q in e]
    P.add(superbox((0.50, 0.34, 1.10), move((0, 0.14, 0.86)), 0.6, 14), m["void"]); P.add(K.ball((0, 0.02, 0.95), 0.16, 16, (0.55, 0.55, 2.6)), m["fire_blue"]); head(P, m, move((0, -0.05, 1.80)) @ rotx(8), 1.15, 0.95); mantle(P, m, 1.66, 0.46, 0.31, seed=2)
    a = np.linspace(-1.9, 1.9, 30); P.add(tube(np.stack([0.40 * np.sin(a), 0.03 - 0.27 * np.cos(a) * 1.0, 1.52 - 0.05 * np.cos(a)], 1), 0.045, 8), m["gold"])
    for sx in (1, -1):
        S, cuff, (C, r) = sleeve([(sx * 0.32, 0.03, 1.46), (sx * 0.62, -0.02, 1.36), (sx * 0.86, -0.26, 1.20), (sx * 0.96, -0.52, 1.10)], [0.13, 0.17, 0.24, 0.34], seed=3 + sx); P.add(S, m["blue"]); trim(P, m, cuff); light_hand(P, m, move((sx * 1.0, -0.72, 1.16)) @ rotx(62) @ rotz(sx * 12), 2.3, 0.45, 4); L.append(((sx * 0.98, -0.85, 1.0), 260, "blue"))
    ring_of(P, m, move((0, 0.05, 0.80)) @ rotx(8) @ roty(-7), 0.98, 0.98, 14, 0.50, 0.21, 2); L += [((0, -0.5, 1.8), 200, "blue"), ((0, 0.0, 0.30), 500, "blue")]; return P


def ts_b(m, L):
    """The Risen Sun: the splinters stand behind it like rays, many hands of light open in front of them."""
    P = Part("ts_b"); R, hem, e = robe([(1.52, 0.17, 0.14, 0, 0.0), (1.40, 0.31, 0.20, 0, 0.0), (1.05, 0.23, 0.18, 0, 0.0), (0.65, 0.27, 0.26, 0, 0.05), (0.28, 0.46, 0.52, 0, 0.18), (0.06, 0.62, 0.80, 0, 0.36)], 10, 0.13, seed=5); P.add(R, m["blue"]); trim(P, m, hem, 0.022)
    M = move((0, 0.20, 1.26)) @ rotx(66); ring_of(P, m, M, 0.60, 0.60, 14, 0.62, 0.19, 6, along=False, wob=4); P.add(hoop((0, 0.20, 1.26), M[:3, 2], 0.40, 0.030, 40, 8), m["gold"]); head(P, m, move((0, -0.06, 1.68)) @ rotx(8), 1.08, 0.95)
    P.add(superbox((0.20, 0.03, 0.62), move((0, -0.21, 1.08)) @ rotx(3), 0.3, 12), m["gold"]); P.add(superbox((0.14, 0.04, 0.54), move((0, -0.215, 1.08)) @ rotx(3), 0.3, 12), m["blue"]); eye(P, m, move((0, -0.245, 1.20)), 0.8)
    for sx in (1, -1):
        for k, (x, y, z, t) in enumerate(((0.62, -0.38, 0.86, 118), (0.88, -0.30, 1.24, 96), (0.78, -0.24, 1.62, 60))): light_hand(P, m, move((sx * x, y, z)) @ roty(-sx * t) @ rotz(sx * 90) @ rotx(-12), 1.65 - 0.12 * k, 0.25, 3 + k); L.append(((sx * x, y - 0.25, z), 130, "blue"))
        S, cuff, _ = sleeve([(sx * 0.25, 0.0, 1.38), (sx * 0.42, -0.08, 1.24), (sx * 0.52, -0.26, 1.02)], [0.10, 0.13, 0.22], seed=8 + sx); P.add(S, m["blue"]); trim(P, m, cuff)
    L += [((0, -0.35, 1.4), 220, "blue"), ((0, 0.0, 0.2), 260, "blue")]; return P


def ts_c(m, L):
    """The Open Eye: the ring lies round the shoulders, from above ring and hood are an eye, from every side."""
    P = Part("ts_c"); M = move((0, 0.06, 1.47)) @ rotx(13); ring_of(P, m, M, 1.18, 0.98, 18, 0.60, 0.24, 9, wob=6); ring_of(P, m, M @ move((0, 0, -0.06)), 1.36, 1.16, 9, 0.20, 0.09, 11, wob=20, glow=False)
    R, hem, e = robe([(1.70, 0.22, 0.18, 0, 0.03), (1.54, 0.52, 0.32, 0, 0.05), (1.22, 0.50, 0.36, 0, 0.08), (0.80, 0.33, 0.28, 0, 0.08), (0.42, 0.22, 0.24, 0, 0.14), (0.16, 0.14, 0.20, 0, 0.26)], 11, 0.16, seed=7, ragged=0.09); P.add(R, m["blue"]); trim(P, m, hem, 0.018)
    C, F = arc_plate(move((0, 0.06, 1.44)), 0.30, 0, 0.18, -180, 180, 0.03, 40, flare=-0.10); a = np.linspace(0, 2 * np.pi, 41); P.add(tube(np.stack([0.50 * np.cos(a), 0.05 + 0.32 * np.sin(a), 1.555 + 0 * a], 1), 0.040, 8), m["gold"]); head(P, m, move((0, -0.06, 1.80)) @ rotx(-2), 1.30, 1.05); mantle(P, m, 1.68, 0.56, 0.36, 0.05, 3, 0.36)
    for i in range(5): P.add(tube(smooth_path([(0.06 * (i - 2), 0.18, 0.40), (0.11 * (i - 2), 0.28, 0.20), (0.10 * (i - 2) + 0.03, 0.46 + 0.06 * (i % 2), 0.05)], 12), np.linspace(0.045, 0.004, 12), 7), m["fire_blue"])
    for sx in (1, -1): light_hand(P, m, move((sx * 0.80, -0.74, 0.98)) @ rotx(48) @ rotz(sx * 16) @ roty(-sx * 14), 2.7, 0.50, 5); L.append(((sx * 0.70, -0.80, 0.80), 330, "blue")); S, cuff, _ = sleeve([(sx * 0.40, 0.02, 1.50), (sx * 0.64, -0.10, 1.38), (sx * 0.78, -0.44, 1.14)], [0.12, 0.17, 0.27], seed=8 + sx); P.add(S, m["blue"]); trim(P, m, cuff)
    L += [((0, -0.6, 1.9), 300, "blue"), ((0, 0.2, 0.25), 450, "blue")]; return P


# ------------------------------------------------------------------------------------------------ the ring
def floor(P, m, R, L, n=9, seed=0, lines=True, power=700):
    """Round stepped floor with lines of light."""
    P.add(drum(R, 0, 0.06, 9 * 6), m["slate"]); P.add(drum(R * 0.86, 0, 0.12, 9 * 6), m["sand"]); P.add(lathe([(R * 0.885, 0.05), (R * 0.885, 0.135), (R * 0.835, 0.135)], 54, caps=False), m["gold"])
    for r in (0.28, 0.62): P.add(hoop((0, 0, 0.122), (0, 0, 1), R * r, 0.016, 54, 6), m["core_blue"])
    if lines:
        for k in range(n): a, b = (2 * np.pi * (k + d) / n - np.pi / 2 for d in (0, 4)); P.add(tube([(R * 0.62 * math.cos(a), R * 0.62 * math.sin(a), 0.122), (R * 0.62 * math.cos(b), R * 0.62 * math.sin(b), 0.122)], 0.011, 5), m["fire_blue"])
    L.append(((0, 0, 0.35), power, "blue"))


def ts_t1(m, L):
    """The Nine: nine equal stones float in a circle round a pillar of light."""
    P = Part("ts_t1"); floor(P, m, 1.28, L); g = np.random.default_rng(2)
    for k in range(9): a = 40 * k - 70; r = math.radians(a); P_ = V3(1.02 * math.cos(r), 1.02 * math.sin(r), 0.42 + 0.10 * (k % 3)); obelisk(P, m, move(P_) @ rotz(a + 90) @ rotx(g.uniform(-3, 3)), 1.12, 0.27, seed=k); L.append((P_ * [0.8, 0.8, 1] + V3(0, 0, 0.5), 45, "blue"))
    P.add(lathe([(0.16, 0.12), (0.05, 0.40), (0.035, 1.1), (0.003, 1.80)], 20, caps=False), m["core_blue"]); [P.add(hoop((0, 0, z), (0.12 * d, 0.1, 1), r, 0.017, 40, 6), m["fire_blue"]) for z, r, d in ((0.45, 0.34, 1), (0.75, 0.26, -1), (1.05, 0.18, 1))]; L.append(((0, 0, 1.0), 350, "blue")); return P


def ts_t2(m, L):
    """The Broken Needle: one huge stone in pieces that hang above each other, small ones lean away from it."""
    P = Part("ts_t2"); floor(P, m, 1.15, L, lines=False); g = np.random.default_rng(4); q = math.sqrt(0.5); cuts = [0.0, 0.40, 0.74, 1.12, 1.42, 1.78]; H = 2.0; W = lambda z: 0.60 * (1 - 0.42 * z / H); up = 0.32
    for i in range(5):
        z0, z1 = cuts[i], cuts[i + 1]; t0, t1 = ((0, 0), (0.22, 0.10), (-0.26, 0.14), (0.20, -0.24), (-0.24, -0.12), (0, 0))[i:i + 2]; M = move((g.uniform(-0.045, 0.045) * (i > 0), g.uniform(-0.045, 0.045) * (i > 0), up)) @ rotz((0, 7, -6, 9, -8)[i]); V, F = lathe([(W(z0) * q * 0.90, z0), (W(z0) * q, z0 + 0.03), (W(z1) * q, z1 - 0.03), (W(z1) * q * 0.90, z1)], 4, rotz(45)); low = V[:, 2] < (z0 + z1) / 2; V[:, 2] += np.where(low[:, None], np.array([t0]), np.array([t1])) @ np.array([1.0, 0.0]) * V[:, 0] + np.where(low[:, None], np.array([t0]), np.array([t1])) @ np.array([0.0, 1.0]) * V[:, 1]
        P.add((V + g.normal(size=V.shape) * 0.008, F), m["sand"], M=M); up += 0.075; zc = (z0 + z1) / 2
        for k in range(4):
            F_ = M @ rotz(90 * k) @ move((0, -W(zc) / 2 - 0.002, zc)) @ rotx(-7.2); b = (z1 - z0) * 0.27; w = W(zc) * 0.30; P.add(tube(xf([(0, 0, -b), (0, 0, b)], F_), 0.014, 5), m["fire_blue"])
            for _ in range(3): sx, zz, d = g.choice((-1, 1)), g.uniform(-0.8, 0.8) * b, g.choice((-1, 0, 1)); P.add(tube(xf([(0, 0, zz), (sx * w, 0, zz + d * 0.06)], F_), 0.014, 5), m["fire_blue"])
        if i < 4: P.add(K.ball((0, 0, up + z1 - 0.035), W(z1) * 0.36, 14, (1, 1, 0.34)), m["core_blue"]); L.append(((0, -0.35, up + z1), 130, "blue"))
    P.add(lathe([(W(1.78) * q * 0.96, 0), (W(1.78) * q * 1.06, 0.03), (0.003, 0.36)], 4, move((0.02, 0, up + 1.79)) @ rotz(45 + 6) @ rotx(3)), m["gold"])
    for k in range(6): a = 60 * k - 60; r = math.radians(a); obelisk(P, m, move((0.94 * math.cos(r), 0.94 * math.sin(r), 0.26)) @ rotz(a + 90) @ rotx(-17), 0.70, 0.19, seed=k + 20, lines=3)
    return P


def ts_t3(m, L):
    """The Winding Stair: the stones climb in a spiral, each higher and larger than the last; the final one hangs over the middle."""
    P = Part("ts_t3"); floor(P, m, 1.20, L); n = 9
    for k in range(n): u = k / (n - 1); a = -150 + 360 * 1.02 * u; r = math.radians(a); R = 1.02 - 0.16 * u; h = 0.62 + 0.62 * u; c = V3(R * math.cos(r), R * math.sin(r), 0.26 + 0.98 * u ** 1.15); obelisk(P, m, move(c) @ rotz(a + 90) @ rotx(4), h, 0.20 + 0.10 * u, seed=k + 40); L.append((c * [0.75, 0.75, 1] + V3(0, 0, 0.4), 50, "blue"))
    t = np.linspace(0, 1, 70); a = np.radians(-150 + 367 * t); P.add(tube(np.stack([(1.02 - 0.16 * t) * np.cos(a), (1.02 - 0.16 * t) * np.sin(a), 0.16 + 0.98 * t ** 1.15], 1), np.linspace(0.012, 0.030, 70), 6), m["core_blue"])
    P.add(lathe([(0.24, 0.12), (0.30, 0.30), (0.24, 0.34), (0.20, 0.30)], 9, caps=False), m["gold"]); P.add(K.ball((0, 0, 0.52), 0.17, 18), m["core_blue"]); return P


THINGS = dict(a=ts_a, b=ts_b, c=ts_c, t1=ts_t1, t2=ts_t2, t3=ts_t3)
