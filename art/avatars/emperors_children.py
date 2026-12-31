"""Emperor's Children: The Final Encore (a long serpent body, porcelain masks, wings of broken mirrors) and the Mirrored Theatre."""
from chaos_parts import *


def wing(P, m, root, tip, n, L0, L1, a0, a1, face, seed=0, w=0.17, mid=0.35, bow=0.18):
    """Fan of mirror pieces along a gilded arm from root to tip. a0..a1 = direction of the first and the last piece in the wing's own plane
    (degrees from up, towards the tip side); face = the wing's normal."""
    g = np.random.default_rng(seed); root, tip, f = V3(*root), V3(*tip), unit(face); up = unit(V3(0, 0, 1) - f * f[2]); out = np.cross(up, f); out *= np.sign(out @ (tip - root)); C = smooth_path([root, root + (tip - root) * mid + up * bow, tip], 30); P.add(tube(C, np.linspace(0.055, 0.018, 30), 8), m["gold"])
    for k in range(n):
        u = (k + 0.6) / n; c = C[int(u * 29)]; a = math.radians(a0 + (a1 - a0) * u + g.uniform(-3, 3)); d = up * math.cos(a) + out * math.sin(a); nrm = unit(f + g.normal(size=3) * 0.13); L = (L0 + (L1 - L0) * u) * g.uniform(0.88, 1.1) * (0.75 + 0.5 * math.sin(math.pi * (0.2 + 0.7 * u))); x = np.cross(nrm, d); M = frame(c + f * 0.012 * (k % 3), d, x); ww = w * g.uniform(0.85, 1.2)
        P.add(shard(L, ww, seed * 40 + k), m["mirror"], M=M); P.add(tube(xf(shard_rim(L, ww, seed * 40 + k), M), 0.0085, 5), m["gold"])


def arm(P, m, s, e, h, r=0.045):
    s, e, h = V3(*s), V3(*e), V3(*h); P.add(tube(smooth_path([s, e, h], 18), np.interp(np.linspace(0, 1, 18), [0, 0.45, 0.55, 1], [r * 1.15, r * 0.85, r, r * 0.6]), 10), m["porcelain"]); P.add(hoop(e + (h - e) * 0.72, h - e, r * 0.95, r * 0.28, 16, 6), m["gold"]); P.add(hoop(s + (e - s) * 0.5, e - s, r * 1.15, r * 0.26, 16, 6), m["gold"]); P.add(K.ball(e, r * 1.12, 10), m["gold"]); d = unit(h - e)
    P.add(hand(np.eye(4), 1.0, 0.25, 4), m["porcelain"], M=frame(h, -d, (1, 0, 0)) @ sc(0.95))


def halo(P, m, M, r, n, L):
    P.add(hoop(pt(M, (0, 0, 0)), M[:3, 1], r, 0.018, 36, 6), m["gold"])
    for k in range(n): a = math.radians(-120 + 240 * k / (n - 1)); d = V3(math.sin(a), 0, math.cos(a)); P.add(tube(xf([d * r, d * (r + L * (1 if k % 2 == 0 else 0.6))], M), [0.022, 0.002], 6), m["gold"])


def ec_a(m, L):
    """The Soprano: reared up like a cobra out of one coil, two wide wings, one great smiling mask."""
    P = Part("ec_a"); a = np.radians(np.linspace(-60, 300, 9)); coil = [(0.70 * math.cos(q), 0.10 + 0.62 * math.sin(q), 0.13 + 0.05 * i / 8) for i, q in enumerate(a)]; pts = [(1.05, -0.95, 0.05)] + coil + [(-0.05, -0.30, 0.42), (-0.10, 0.18, 0.72), (0.02, 0.26, 1.08), (0.0, 0.08, 1.42), (0, -0.06, 1.66)]
    serpent(P, m, pts, [0.01, 0.07, 0.13, 0.16, 0.18, 0.19, 0.20, 0.20, 0.185, 0.16, 0.12], from_=0.62); masked(P, m, move((0, -0.20, 1.76)) @ rotx(-8) @ sc(1.35), "smile", hood="plum"); halo(P, m, move((0, -0.08, 1.78)) @ rotx(-8), 0.30, 9, 0.17); P.add(hoop((0, -0.02, 1.52), (0, -0.3, 1), 0.145, 0.03, 24, 8), m["gold"])
    for sx in (1, -1): wing(P, m, (sx * 0.12, 0.16, 1.36), (sx * 1.10, 0.36, 1.56), 11, 0.56, 0.92, -22, 122, (-sx * 0.12, -1, 0.05), 3 + sx, w=0.21); arm(P, m, (sx * 0.14, 0.02, 1.44), (sx * 0.42, -0.18, 1.18), (sx * 0.56, -0.52, 1.36)); L.append(((sx * 0.7, -0.6, 1.0), 120, "pink"))
    L += [((0, -0.7, 1.9), 220, "pink"), ((0, -0.5, 0.5), 180, "pink")]; return P


def ec_b(m, L):
    """The Trio: one body, three necks, three masks (one smiles, one weeps, one screams); the wings stand upright like a lyre."""
    P = Part("ec_b"); a = np.radians(np.linspace(-40, 250, 8)); coil = [(0.62 * math.cos(q), 0.14 + 0.56 * math.sin(q), 0.15 + 0.04 * i / 7) for i, q in enumerate(a)]
    serpent(P, m, [(1.15, -0.62, 0.05)] + coil + [(0.0, 0.02, 0.55), (0, 0.10, 0.95)], [0.01, 0.09, 0.16, 0.20, 0.22, 0.24, 0.25, 0.25], from_=0.75)
    for k, (x, y, z, kind, s, r) in enumerate(((-0.58, -0.44, 1.32, "weep", 1.12, 0.115), (0, -0.30, 1.72, "howl", 1.28, 0.135), (0.58, -0.46, 1.26, "smile", 1.12, 0.115))):
        t = V3(x, y, z); serpent(P, m, [(0, 0.10, 0.80), (x * 0.45, 0.24, 1.06), (x * 0.95, 0.12, z - 0.16), t + V3(0, 0.10, 0.02)], [0.19, r * 1.15, r, r * 0.8], n=54); M = move(t) @ rotz(x * 34) @ rotx(-12); masked(P, m, M @ sc(s), kind, hood="plum"); halo(P, m, M @ move((0, 0.11, 0.01)), 0.26 * s, 7, 0.13); L.append((t + V3(0, -0.45, 0.1), 130, "pink"))
    for sx in (1, -1): wing(P, m, (sx * 0.16, 0.26, 0.92), (sx * 0.92, 0.50, 1.50), 9, 0.66, 0.80, 112, 0, (0, -1, 0.05), 13 + sx, w=0.20)
    L.append(((0, -0.6, 0.5), 200, "pink")); return P


def ec_c(m, L):
    """The Last Bow: wings and tail feathers make one great fan of mirrors, masks sit in it like the eyes of a peacock."""
    P = Part("ec_c"); a = np.radians(np.linspace(-70, 215, 8)); coil = [(0.66 * math.cos(q), 0.06 + 0.58 * math.sin(q), 0.14) for q in a]; serpent(P, m, [(0.95, -1.05, 0.05)] + coil + [(0.0, 0.10, 0.44), (0.0, 0.20, 0.82), (0, 0.02, 1.14), (0, -0.24, 1.26)], [0.01, 0.09, 0.15, 0.18, 0.20, 0.21, 0.20, 0.17, 0.12], from_=0.68)
    M = move((0, 0.24, 0.90)) @ rotx(-5); g = np.random.default_rng(6); n = 17                               # nearly upright: leaning back, it would be a thin line from behind
    for row, (r0, Lr, w, off) in enumerate(((0.10, 1.16, 0.215, 0.0), (0.05, 0.80, 0.19, 0.5))):
        for k in range(n - row):
            d = -104 + 208 * (k + off) / (n - 1); F = M @ roty(d) @ move((0, -0.045 * row + 0.012 * (k % 2), r0)) @ rotx(g.uniform(-4, 4)) @ rotz(g.uniform(-7, 7)); LL = Lr * g.uniform(0.94, 1.04) * (1 if row or k % 2 == 0 else 0.90); P.add(shard(LL, w, 60 * row + k, blunt=0.12), m["mirror"], M=F); P.add(tube(xf(shard_rim(LL, w, 60 * row + k), F), 0.010, 5), m["gold"])
    for k, d in enumerate((-90, -54, -18, 18, 54, 90)): F = M @ roty(d) @ move((0, -0.10, 0.84)) @ roty(-d); masked(P, m, F @ sc(0.62), ("weep", "smile", "howl", "calm", "weep", "smile")[k])
    masked(P, m, move((0, -0.42, 1.30)) @ rotx(-14) @ sc(1.35), "calm", hood="plum"); halo(P, m, move((0, -0.30, 1.32)) @ rotx(-14), 0.30, 9, 0.12)
    for sx in (1, -1): arm(P, m, (sx * 0.13, 0.0, 1.08), (sx * 0.44, -0.20, 0.90), (sx * 0.72, -0.56, 1.02)); L.append(((sx * 0.6, -0.7, 0.9), 130, "pink"))
    L += [((0, -0.9, 1.5), 260, "pink"), ((0, -0.5, 0.4), 170, "pink")]; return P


# ------------------------------------------------------------------------------------------------ the theatre
def stagefloor(P, m, R, L, h=0.16, lamps=11, a0=-170, a1=-10, power=500):
    P.add(drum(R * 1.12, 0, h * 0.45, 60), m["marble"]); P.add(drum(R, 0, h, 60), m["plum"]); P.add(hoop((0, 0, h), (0, 0, 1), R, 0.026, 60, 8), m["gold"]); P.add(disc(R * 0.62, h + 0.004), m["marble"]); P.add(hoop((0, 0, h), (0, 0, 1), R * 0.62, 0.016, 50, 6), m["core_pink"])
    for a in np.radians(np.linspace(a0, a1, lamps)): c = V3(R * 1.04 * math.cos(a), R * 1.04 * math.sin(a), h * 0.55); P.add(K.ball(c + V3(0, 0, 0.055), 0.045, 12), m["core_pink"]); P.add(lathe([(0.05, 0), (0.065, 0.05)], 12, move(c), caps=False), m["gold"])
    L += [((0, -R * 0.7, h + 0.35), power, "pink"), ((0, 0, h + 0.8), power * 0.5, "pink")]


def broken_glass(P, m, M, outline, n, seed=0):
    """A mirror cracked from one point: triangles between the outline and that point, each turned a little."""
    g = np.random.default_rng(seed); O = K.resample(outline, n); c = O.mean(0) + V3(g.uniform(-0.1, 0.1), 0, g.uniform(-0.12, 0.12)) * np.ptp(O[:, 0]); mid = c + (O - c) * g.uniform(0.38, 0.62, (n, 1)); k2 = lambda i: (i + 1) % n
    for i in range(n):
        for poly in ([c, mid[i], mid[k2(i)]], [mid[i], O[i], O[k2(i)], mid[k2(i)]]):
            Q = np.array(poly); q = Q.mean(0); Q = q + (Q - q) * 0.965; Q = q + (Q - q) @ (rotx(g.uniform(-7, 7)) @ rotz(g.uniform(-7, 7)))[:3, :3].T; t = V3(0, 0.02, 0); j = np.arange(len(Q)); kk = (j + 1) % len(Q); nq = len(Q); P.add((np.concatenate([Q, Q + t]), [np.array([list(j)]), np.array([list(j + nq)[::-1]]), np.stack([j, j + nq, kk + nq, kk], 1)]), m["mirror"], M=M)


def arch_outline(w, h, n=26): a = np.linspace(0, np.pi, n); return np.concatenate([[(-w / 2, 0, 0), (w / 2, 0, 0)], np.stack([w / 2 * np.cos(a), 0 * a, h - w / 2 + w / 2 * np.sin(a)], 1)])


def framed(P, m, M, w, h, n=12, seed=0, top="smile", foot=True):
    O = arch_outline(w, h); broken_glass(P, m, M, O, n, seed); P.add(block(w * 1.02, 0.03, h * 0.97, M @ move((0, 0.05, h * 0.47)), 0.35), m["plum"]); P.add(tube(xf(np.concatenate([O, O[:1]]), M), 0.034, 7), m["gold"])
    for s in (-1, 1): P.add(tube(smooth_path(xf([(s * w * 0.5, 0, h * 0.62), (s * w * 0.68, -0.02, h * 0.74), (s * w * 0.62, -0.02, h * 0.90), (s * w * 0.46, 0, h * 0.88)], M), 16), np.linspace(0.026, 0.010, 16), 6), m["gold"])
    top and masked(P, m, M @ move((0, -0.03, h + 0.10)) @ rotx(-10) @ sc(0.72), top)


def ec_t1(m, L):
    """The Shell: a round stage, over it half a shell of long mirrors that leans forward."""
    P = Part("ec_t1"); stagefloor(P, m, 1.05, L); n = 9; g = np.random.default_rng(3); b = V3(0, 0.55, 0.14); tips = []
    for k in range(n):
        d = -86 + 172 * k / (n - 1); r = math.radians(d); H = 1.55 - 0.30 * abs(k - (n - 1) / 2) / 4; path = [b + V3(0.30 * math.sin(r), 0.10, 0), b + V3(0.74 * math.sin(r), 0.42 * math.cos(r) + 0.10, H * 0.42), b + V3(1.06 * math.sin(r), 0.22 * math.cos(r) + 0.02, H * 0.80), b + V3(1.16 * math.sin(r), -0.26, H)]; tips.append(smooth_path(path, 14))
    for k in range(n): P.add(tube(tips[k], np.linspace(0.040, 0.022, 14), 7), m["gold"]); P.add(K.ball(tips[k][-1], 0.045, 10), m["gold"])
    for k in range(n - 1):
        for i in range(0, 13, 2 if k % 2 else 3):
            j = min(i + (2 if k % 2 else 3), 13); q = np.array([tips[k][i], tips[k + 1][i], tips[k + 1][j], tips[k][j]]); c = q.mean(0) + g.normal(size=3) * 0.006; q = c + (q - c) * 0.95
            if g.random() < 0.05: continue
            nn = unit(np.cross(q[2] - q[0], q[3] - q[1])); V = np.concatenate([q, q + nn * 0.015]); j4 = np.arange(4); k4 = (j4 + 1) % 4; P.add((V, [np.array([[0, 1, 2, 3]]), np.array([[7, 6, 5, 4]]), np.stack([j4, j4 + 4, k4 + 4, k4], 1)]), m["mirror"])
    masked(P, m, move(tips[4][-1] + V3(0, -0.06, 0.10)) @ rotx(-6) @ sc(1.15), "howl"); [masked(P, m, move(tips[i][-1] + V3(0, -0.05, 0.03)) @ sc(0.70), kd) for i, kd in ((2, "weep"), (6, "smile"))]
    return P


def ec_t2(m, L):
    """The Hall of Mirrors: seven tall mirrors in gilded frames stand round the stage and look at it, masks above them, cloth between."""
    P = Part("ec_t2"); stagefloor(P, m, 1.02, L, lamps=9, a0=-155, a1=-25)
    for k in range(7):
        a = 90 + 34 * (k - 3); r = math.radians(a); h = 1.62 - 0.12 * abs(k - 3); c = V3(1.06 * math.cos(r), 1.06 * math.sin(r), 0.06); framed(P, m, move(c) @ rotz(a - 90) @ rotx(-5), 0.52, h, 11, k, ("weep", "smile", "calm", "howl", "smile", "weep", "calm")[k]); L.append((c * [0.7, 0.7, 1] + V3(0, 0, 0.9), 40, "pink"))
        if k < 6: b = math.radians(a + 17); s = V3(-math.sin(b), math.cos(b), 0); c = V3(1.13 * math.cos(b), 1.13 * math.sin(b), 0); P.add(curtain((c - s * 0.06)[:2], (c + s * 0.06)[:2], 0.05, 1.15, 24, 3, 0.03), m["silk"])
    return P


def ec_t3(m, L):
    """The Grand Proscenium: a tall gilded arch with drawn curtains, a broken round mirror hangs over the stage and shows it to the sky."""
    P = Part("ec_t3"); stagefloor(P, m, 1.05, L, lamps=11); y = 0.30; O = arch_outline(1.52, 1.72) + V3(0, y, 0.10); P.add(tube(O[1:], 0.075, 10), m["gold"]); P.add(tube(arch_outline(1.80, 1.90)[1:] + V3(0, y + 0.05, 0.05), 0.055, 8), m["marble"])
    for sx in (1, -1):
        P.add(lathe([(0.13, 0), (0.13, 0.12), (0.085, 0.18), (0.075, 1.0), (0.13, 1.08), (0.13, 1.16)], 20, move((sx * 0.92, y - 0.02, 0.02))), m["marble"]); P.add(hoop((sx * 0.92, y - 0.02, 1.08), (0, 0, 1), 0.125, 0.022, 20, 6), m["gold"]); masked(P, m, move((sx * 0.92, y - 0.10, 1.40)) @ sc(0.95), "smile" if sx > 0 else "weep"); g = (0.62, 0.42, 0 if sx < 0 else 1)
        P.add(curtain((sx * 0.72 if sx < 0 else 0.02, y), (-0.02 if sx < 0 else 0.72, y), 0.16, 1.62, 60, 8, 0.045, gather=g), m["silk"])
    P.add(superbox((1.30, 0.04, 0.42), move((0, y + 0.02, 1.52)), 0.5, 20), m["silk"]); M = move((0, -0.10, 1.62)) @ rotx(-52); a = np.linspace(0, 2 * np.pi, 40, endpoint=False); C = np.stack([0.50 * np.cos(a), 0 * a, 0.50 * np.sin(a)], 1); broken_glass(P, m, M, C, 13, 5); P.add(hoop(pt(M, (0, 0.02, 0)), M[:3, 1], 0.515, 0.045, 44, 8), m["gold"]); P.add(disc(0.5), m["void"], M=M @ move((0, 0.05, 0)) @ rotx(90))
    for k in range(12): b = math.radians(30 * k); d = V3(math.cos(b), 0, math.sin(b)); P.add(tube(xf([d * 0.53, d * (0.72 if k % 2 == 0 else 0.62)], M), [0.030, 0.002], 6), m["gold"])
    for sx in (1, -1): P.add(chain([pt(M, (sx * 0.40, 0, 0.32)), (sx * 0.34, y, 1.92)], 0.07, 0.013), m["gold"])
    masked(P, m, move((0, y - 0.10, 2.06)) @ rotx(-8) @ sc(1.05), "howl"); return P


THINGS = dict(a=ec_a, b=ec_b, c=ec_c, t1=ec_t1, t2=ec_t2, t3=ec_t3)
