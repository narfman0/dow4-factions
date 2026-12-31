"""Black Legion: The Fourfold (a crowned giant with four faces, one side for each god) and the Altar of the Four.

The four sides: red = rage (barred iron), green = decay (holed bronze), blue = sorcery (one upright eye), pink = excess (smiling porcelain).
Front red, its left (+X) blue, back green, its right (-X) pink. No emblem of the setting is used."""
from chaos_parts import *
from world_eaters import helm

SIDES = (("red", 0), ("blue", 90), ("green", 180), ("pink", -90))                        # turn about Z that brings the front (-Y) to that side


def face(P, m, M, col, s=1.0, rim=True):
    """One god's face, about 0.45 high, looks to local -Y."""
    M = M @ sc(s)
    if col == "red":
        helm(P, m, M @ move((0, 0.03, 0.0)) @ sc(1.42), 0.26, "red")
    elif col == "green":
        masked(P, m, M, "rot", "green", "rot", rim="rot", back=True); g = np.random.default_rng(3)
        for x in np.linspace(-0.09, 0.09, 5): z = -0.17 + 0.5 * x * x; P.add(tube(xf([(x, -0.07, z), (x * 1.1, -0.085, z - 0.05), (x * 1.1, -0.080, z - g.uniform(0.10, 0.24))], M), [0.015, 0.012, 0.004], 6), m["fire_green"])
        P.add(K.ball((0.062, -0.06, 0.030), 0.042, 12), m["core_green"], M=M); [P.add(tube(xf([(x, 0.0, 0.17), (x * 1.5, -0.03, 0.27), (x * 1.3, -0.02, 0.34 + 0.05 * (x > 0))], M), [0.035, 0.028, 0.004], 6), m["bone"]) for x in (-0.10, 0.03, 0.12)]
    elif col == "blue":
        V, F = lathe([(0.002, -0.27), (0.115, -0.13), (0.165, 0.06), (0.125, 0.22), (0.002, 0.31)], 6, rotz(30)); P.add((V * [1, 0.62, 1], F), m["blue"], M=M @ move((0, 0.03, 0))); a = np.linspace(0, 2 * np.pi, 33); P.add(tube(xf(np.stack([0.062 * np.sin(a) * np.abs(np.sin(a)) ** 0.25, 0 * a - 0.082, 0.02 + 0.150 * np.cos(a)], 1), M), 0.013, 6), m["gold"]); P.add(K.ball((0, -0.070, 0.02), 0.052, 16, (1.0, 0.45, 2.3)), m["fire_blue"], M=M); P.add(K.ball((0, -0.092, 0.02), 0.026, 12, (0.9, 0.5, 3.0)), m["core_blue"], M=M)
        for x in (1, -1): P.add(tube(smooth_path(xf([(x * 0.10, 0, 0.17), (x * 0.20, 0, 0.25), (x * 0.20, 0, 0.37), (x * 0.12, 0, 0.40)], M), 12), np.linspace(0.026, 0.006, 12), 6), m["gold"])
    else: masked(P, m, M, "smile", "pink", rim="gold"); [P.add(tube(xf([(0.13 * math.sin(a), 0.03, 0.18 * math.cos(a)), (0.21 * math.sin(a), 0.02, 0.29 * math.cos(a))], M), [0.024, 0.002], 6), m["gold"]) for a in np.radians((-60, -36, -12, 12, 36, 60))]


def crown(P, m, M, R, h=0.20, spike=0.30, s=1.0, fire=0.0, seed=0):
    """Ring with a tall point over each face, burning in that face's colour."""
    P.add(lathe([(R * 0.90, 0), (R, 0), (R * 1.10, h), (R * 1.00, h), (R * 0.90, 0)], 40, M, caps=False), m["gold"]); [P.add(hoop(pt(M, (0, 0, z)), M[:3, 2], r, 0.022 * s, 40, 6), m["brass"]) for z, r in ((0.01, R * 1.01), (h, R * 1.08))]
    for col, t in SIDES:
        F = M @ rotz(t) @ move((0, -R * 1.07, h * 0.8)); P.add(blade(xf([(0, 0, -h * 0.4), (0, -0.05 * s, spike * 0.5), (0, -0.02 * s, spike)], F), [0.14 * s, 0.17 * s, 0.01], 0.05 * s, F[:3, 1], 14, back=0.5)[0], m["gold"]); P.add(K.ball((0, -0.035 * s, spike * 0.30), 0.052 * s, 14, (1, 0.7, 1.3)), m["core_" + col], M=F)
        for x in (-1, 1): F2 = M @ rotz(t + x * 30) @ move((0, -R * 1.07, h * 0.8)); P.add(tube(xf([(0, 0, 0), (0, -0.03 * s, spike * 0.62)], F2), [0.045 * s, 0.002], 6), m["gold"])
        if fire: flames(P, m, pt(M, (*(rotz(t) @ np.array([0, -R * 0.52, 0, 1]))[:2], h * 0.25)), R * 0.30, fire * 1.5, 8, seed + t % 7, col)


def bleg(P, m, sx, hip, knee, ankle, w):
    a, b, c = (V3(sx * p[0], p[1], p[2]) for p in (hip, knee, ankle)); P.add(between(a, b, w, w * 1.05, 0.28), m["black"]); P.add(between(b + V3(0, 0, 0.03), c, w * 1.2, w * 1.25, 0.25), m["black"]); P.add(hoop(b, c - b, w * 0.68, w * 0.11, 24, 6), m["gold"]); P.add(hoop(b + (c - b) * 0.9, c - b, w * 0.74, w * 0.11, 24, 6), m["gold"])
    P.add(blade([b + V3(0, -w * 0.5, w * 0.9), b + V3(0, -w * 0.8, 0), c + V3(0, -w * 0.75, w * 0.1)], [w * 0.2, w * 0.7, w * 0.3], w * 0.5, (sx, 0, 0), 14)[0], m["gold"]); P.add(superbox((w * 1.6, w * 2.2, c[2] * 1.6), move((c[0], c[1] - w * 0.3, c[2] * 0.65)), 0.28, 14), m["black"])


CLOTH = dict(red="red", blue="blue", green="rot", pink="silk")
def tabards(P, m, z, r, L, w=0.34, out=0.14):
    """A strip of cloth in each god's colour, hanging on that god's side."""
    for col, t in SIDES:
        q = np.linspace(0, 1, 12); X = np.linspace(-0.5, 0.5, 11); G = np.zeros((11, 12, 3)); G[:, :, 0] = X[:, None] * w * (1 + 0.25 * q); G[:, :, 1] = -r - out * q ** 0.7 - 0.02 * np.sin(X[:, None] * 14) * q; G[:, :, 2] = z - L * q * (1 - 0.16 * (2 * np.abs(X[:, None])) ** 2 * q); M = rotz(t); P.add(sheet(xf(G.reshape(-1, 3), M).reshape(G.shape), 0.014), m[CLOTH[col]])
        P.add(tube(xf(np.concatenate([G[0], G[:, -1], G[-1, ::-1]]), M), 0.013, 6), m["gold"])


def tatters(P, m, prof, seed, gap, mat="black"): R, hem, e = robe(prof, 12, 0.13, seed=seed, gap=gap, ragged=0.10); P.add(R, m[mat]); P.add(tube(hem, 0.018, 6), m["gold"]); return e


def bl_a(m, L):
    """The Pillar King: one great square head, a face on each side, under a crown that burns in four colours."""
    P = Part("bl_a"); P.add(superbox((0.92, 0.56, 0.66), move((0, 0.04, 1.02)), 0.30, 20), m["black"]); P.add(superbox((0.60, 0.44, 0.30), move((0, 0.05, 0.68)), 0.3, 16), m["black"]); P.add(hoop((0, 0.05, 0.62), (0, 0, 1), 0.33, 0.04, 30, 6, 1.0), m["gold"])
    for x in (-0.24, 0, 0.24): P.add(blade([(x, -0.24, 1.30), (x * 0.9, -0.29, 1.02), (x * 0.5, -0.22, 0.76)], [0.05, 0.12, 0.02], 0.05, (0, -1, 0), 12, back=0.5)[0], m["gold"])
    H = move((0, -0.10, 1.44)); P.add(superbox((0.50, 0.50, 0.54), H, 0.35, 18), m["black"]); tabards(P, m, 0.66, 0.31, 0.50, 0.36)
    for col, t in SIDES: face(P, m, H @ rotz(t) @ move((0, -0.27, 0.0)) @ rotx(-8), col, 1.25); L.append((pt(H @ rotz(t), (0, -0.62, 0.05)), 170, col))
    crown(P, m, H @ move((0, 0, 0.26)), 0.37, 0.13, 0.30, 1.0, 0.24, 3); L += [((0, -0.1, 2.1), 160, "white")]
    for sx, col in ((1, "blue"), (-1, "pink")):
        bleg(P, m, sx, (0.22, 0.08, 0.66), (0.32, -0.04, 0.42), (0.32, 0.08, 0.10), 0.20); c = V3(sx * 0.62, 0.04, 1.28); M = move(c) @ roty(sx * 22)
        for k in range(3): P.add(arc_plate(M @ move((0, 0, -0.10 * k)), 0.27 + 0.02 * k, -0.06, 0.13, -180, 180, 0.04, 30, flare=-0.10), m["black"]); P.add(hoop(pt(M, (0, 0, -0.10 * k - 0.05)), M[:3, 2], 0.275 + 0.02 * k, 0.018, 30, 6), m["gold"])
        P.add(K.ball(pt(M, (0, 0, 0.06)), 0.21, 16, (1, 1, 0.6)), m["black"]); e, h = V3(sx * 0.86, -0.02, 0.86), V3(sx * 0.80, -0.38, 0.56); P.add(between(c, e, 0.17, 0.17), m["black"]); P.add(between(e, h, 0.20, 0.20, 0.3), m["black"]); P.add(hoop(e + (h - e) * 0.85, h - e, 0.125, 0.024, 20, 6), m["gold"]); P.add(K.ball(h, 0.115, 14), m["black"])
    P.add(cyl((-0.80, -0.42, 0.02), (-0.80, -0.34, 1.62), 0.030, 10), m["iron"]); M = move((-0.80, -0.34, 1.62)); P.add(K.ball((-0.80, -0.34, 1.70), 0.10, 16), m["core_red"]); [P.add(blade(xf([(0, 0, -0.05), (0.20 * math.cos(q), 0.20 * math.sin(q), 0.06), (0.10 * math.cos(q), 0.10 * math.sin(q), 0.32)], M), [0.05, 0.09, 0.01], 0.03, (-math.sin(q), math.cos(q), 0), 12)[0], m["gold"]) for q in np.arange(4) * np.pi / 2]
    edged(P, m, [(0.80, -0.36, 0.62), (0.84, -0.62, 0.42), (0.86, -0.98, 0.16)], [0.12, 0.22, 0.02], 0.05, (1, 0, 0), "steel", "fire_blue"); tatters(P, m, [(1.24, 0.40, 0.22, 0, 0.14), (0.80, 0.50, 0.36, 0, 0.18), (0.30, 0.66, 0.56, 0, 0.28), (0.07, 0.72, 0.66, 0, 0.34)], 4, 170); return P


def bl_b(m, L):
    """The Hollow Crown: no head at all; a great crown rides on the shoulders, each side of the body is a face as tall as a man."""
    P = Part("bl_b"); B = move((0, 0.04, 1.18)); q2 = math.sqrt(0.5); P.add(lathe([(0.22 * q2 * 2, 0.70), (0.27 * q2 * 2, 0.80), (0.38 * q2 * 2, 1.10), (0.45 * q2 * 2, 1.42), (0.43 * q2 * 2, 1.56), (0.30, 1.60)], 4, move((0, 0.04, 0)) @ rotz(45)), m["black"]); P.add(superbox((0.56, 0.48, 0.22), move((0, 0.05, 0.70)), 0.3, 16), m["black"]); tabards(P, m, 0.76, 0.28, 0.56, 0.34)
    for col, t in SIDES: face(P, m, B @ rotz(t) @ move((0, -0.43, 0.03)) @ rotx(-7), col, 1.62); L.append((pt(B @ rotz(t), (0, -0.95, 0.25)), 330, col))
    for x, y in ((1, 1), (1, -1), (-1, 1), (-1, -1)): P.add(tube(smooth_path([(x * 0.27, 0.04 + y * 0.25, 0.78), (x * 0.41, 0.04 + y * 0.38, 1.10), (x * 0.50, 0.04 + y * 0.46, 1.46), (x * 0.66, 0.04 + y * 0.60, 1.70), (x * 0.66, 0.04 + y * 0.60, 1.92)], 20), np.linspace(0.060, 0.006, 20), 7), m["gold"])
    crown(P, m, move((0, 0.04, 1.58)), 0.45, 0.12, 0.28, 1.25, 0.30, 5); P.add(disc(0.43, 1.60, c=(0, 0.04)), m["void"])
    for sx in (1, -1):
        bleg(P, m, sx, (0.20, 0.08, 0.72), (0.34, -0.08, 0.44), (0.34, 0.08, 0.10), 0.19); s, e, h = V3(sx * 0.54, 0.04, 1.42), V3(sx * 0.96, 0.10, 1.08), V3(sx * 0.92, -0.36, 0.60); P.add(K.ball(s, 0.17, 14), m["black"]); P.add(between(s, e, 0.17, 0.17), m["black"]); P.add(K.ball(e, 0.125, 14), m["gold"]); P.add(between(e, h, 0.22, 0.22, 0.28), m["black"]); P.add(hoop(e + (h - e) * 0.9, h - e, 0.14, 0.026, 22, 6), m["gold"]); P.add(K.ball(h, 0.13, 14, (1, 1.1, 1)), m["black"])
        for k in range(4): q = h + V3(sx * 0.0 + (k - 1.5) * 0.055, -0.08, -0.06); P.add(tube([q, q + V3(0, -0.08, -0.12), q + V3(0, -0.04, -0.27)], [0.036, 0.030, 0.004], 6), m["gold"])
    return P


def bl_c(m, L):
    """The Quartered Lord: four arms with four weapons, each quarter of the armour in one god's colour; four faces turn under a tall crown."""
    P = Part("bl_c"); P.add(superbox((0.80, 0.50, 0.62), move((0, 0.05, 1.16)), 0.32, 20), m["black"]); P.add(superbox((0.50, 0.38, 0.34), move((0, 0.06, 0.80)), 0.3, 16), m["black"]); P.add(blade([(0, -0.18, 1.46), (0, -0.26, 1.14), (0, -0.16, 0.74)], [0.06, 0.16, 0.02], 0.07, (0, -1, 0), 14, back=0.5)[0], m["gold"])
    H = move((0, -0.12, 1.58)); P.add(superbox((0.36, 0.36, 0.42), H, 0.4, 16), m["black"])
    for col, t in SIDES: face(P, m, H @ rotz(t + 0) @ move((0, -0.20, 0.0)) @ rotx(-8), col, 0.98); L.append((pt(H @ rotz(t), (0, -0.45, 0.05)), 70, col))
    crown(P, m, H @ move((0, 0, 0.20)), 0.285, 0.10, 0.30, 0.90, 0.18, 3); W = dict(red=("red", "brass"), blue=("blue", "gold"), green=("rot", "bone"), pink=("plum", "porcelain")); ends = {}
    for sx, up, col in ((-1, 1, "red"), (1, 1, "blue"), (-1, 0, "green"), (1, 0, "pink")):
        p, t = W[col]; c = V3(sx * 0.54, 0.02 + 0.10 * (1 - up), 1.44 - 0.28 * (1 - up)); e, h = (V3(sx * 0.90, 0.10, 1.40), V3(sx * 1.02, -0.30, 1.52)) if up else (V3(sx * 0.80, -0.06, 0.88), V3(sx * 0.66, -0.50, 0.80)); ends[col] = h; r = 0.22 if up else 0.15; M = move(c) @ roty(sx * 30)
        P.add(K.ball((0, 0, 0), r, 18, (1, 1, 0.8)), m[p], M=M); P.add(hoop(pt(M, (0, 0, -0.05)), M[:3, 2], r * 1.0, 0.026, 26, 6), m[t]); P.add(between(c, e, 0.13, 0.13), m["black"]); P.add(between(e, h, 0.17, 0.17, 0.28), m[p]); P.add(hoop(e + (h - e) * 0.85, h - e, 0.105, 0.022, 20, 6), m[t]); P.add(K.ball(h, 0.085, 12), m["black"])
    h = ends["red"]; P.add(cyl(h + V3(0, 0.02, -0.30), h + V3(0, -0.06, 0.40), 0.026, 8), m["iron"]); [edged(P, m, [h + V3(0, -0.05, 0.10), h + V3(s_ * 0.24, -0.06, 0.26), h + V3(s_ * 0.20, -0.07, 0.46)], [0.10, 0.20, 0.02], 0.04, (0, -s_, 0), "iron") for s_ in (1, -1)]
    h = ends["blue"]; P.add(cyl(h + V3(0, 0.10, -0.72), h + V3(0, -0.04, 0.26), 0.024, 8), m["gold"]); P.add(K.ball(h + V3(0, -0.05, 0.38), 0.085, 16), m["core_blue"]); P.add(hoop(h + V3(0, -0.05, 0.38), (0.2, -1, 0.3), 0.155, 0.018, 28, 6), m["gold"]); L.append((h + V3(0, -0.25, 0.45), 160, "blue"))
    h = ends["green"]; P.add(chain([h, h + V3(0, -0.10, -0.24)], 0.07, 0.012), m["iron"]); P.add(lathe([(0.05, 0.22), (0.12, 0.17), (0.15, 0.05), (0.12, -0.05), (0.03, -0.10)], 8, move(h + V3(0, -0.10, -0.44))), m["rot"]); [P.add(K.ball(h + V3(0.135 * math.cos(q), -0.10 + 0.135 * math.sin(q), -0.37), 0.032, 8), m["core_green"]) for q in np.arange(8) * np.pi / 4]; L.append((h + V3(0, -0.35, -0.35), 160, "green"))
    h = ends["pink"]; g = np.random.default_rng(2); w = [h, h + V3(0.10, -0.30, 0.10), h + V3(0.32, -0.50, -0.20), h + V3(0.55, -0.40, -0.62), h + V3(0.40, -0.62, -0.74), h + V3(0.66, -0.80, -0.77)]; P.add(tube(smooth_path(w, 40), np.linspace(0.034, 0.008, 40), 7), m["silk"]); C = smooth_path(w, 40); [P.add(shard(0.13, 0.05, i), m["mirror"], M=frame(C[i], g.normal(size=3)))for i in range(8, 40, 3)]
    for sx in (1, -1): bleg(P, m, sx, (0.20, 0.08, 0.76), (0.32, -0.08, 0.46), (0.32, 0.08, 0.10), 0.185)
    tabards(P, m, 0.72, 0.27, 0.50, 0.30); e = tatters(P, m, [(1.40, 0.40, 0.22, 0, 0.14), (0.90, 0.46, 0.36, 0, 0.18), (0.34, 0.62, 0.56, 0, 0.28), (0.07, 0.70, 0.68, 0, 0.36)], 4, 175); L.append(((0, -0.5, 1.0), 80, "white")); return P


# ------------------------------------------------------------------------------------------------ the altar
def bowl(P, m, c, r, col, fire=0.26, seed=0, L=None, power=120, stand=None):
    c = V3(*c); stand and P.add(lathe([(r * 0.9, 0), (r * 0.55, stand * 0.2), (r * 0.42, stand * 0.8), (r * 0.7, stand)], 12, move(c - V3(0, 0, stand)), caps=False), m["basalt"]); P.add(lathe([(r * 0.45, 0.0), (r * 0.95, r * 0.35), (r * 1.12, r * 0.75), (r * 0.98, r * 0.75), (r * 0.8, r * 0.4)], 20, move(c), caps=(True, False)), m["gold"]); P.add(disc(r * 0.98, r * 0.62), m["pool_" + col], M=move(c)); fire and flames(P, m, c + V3(0, 0, r * 0.6), r * 0.8, fire, 9, seed, col)
    if L is not None: L.append((c + V3(0, 0, r + 0.15), power, col))


def bl_t1(m, L):
    """The Four Stairs: a square stepped altar, a stair on each side runs with that god's light, the crown hangs over the top."""
    P = Part("bl_t1")
    for i, (w, z0, z1) in enumerate(((2.30, 0, 0.16), (1.76, 0.16, 0.40), (1.22, 0.40, 0.68))): P.add(block(w, w, z1 - z0, move((0, 0, (z0 + z1) / 2)), 0.06, 20), m["basalt"]); P.add(block(w * 1.012, w * 1.012, 0.035, move((0, 0, z1 - 0.012)), 0.05, 20), m["gold" if i == 2 else "black"])
    for col, t in SIDES:
        M = rotz(t); stairs(P, m["black"], M @ move((0, -1.22, 0)), 0.52, 0.66, 0.68, 7)
        C = np.array([(0, -1.26 + 0.66 * q, 0.03 + 0.70 * q) for q in np.linspace(0, 1, 12)]); G = np.stack([C + V3(x, 0, 0) for x in np.linspace(-0.13, 0.13, 5)]); Z = np.ceil(np.linspace(0.02, 1, 12) * 7) / 7 * 0.68 + 0.012; G[:, :, 2] = Z; P.add(sheet(xf(G.reshape(-1, 3), M).reshape(G.shape), 0.01), m["pool_" + col]); P.add(disc(0.30, 0.012, 24, (0, -1.36)), m["pool_" + col], M=M)
        for x in (1, -1): P.add(block(0.09, 0.74, 0.10, M @ move((x * 0.31, -0.92, 0.42)) @ rotx(45.5), 0.2), m["gold"])
        L.append((pt(M, (0, -1.25, 0.55)), 300, col)); face(P, m, M @ move((0, -0.40, 0.98)) @ rotx(-10), col, 0.85)
    for k, (x, y) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))): c = V3(x * 0.92, y * 0.92, 0.16); obelisk(P, m, move(c), 0.95, 0.24, 0.55, "black", None, "gold", root=0.0); P.add(tube([c + V3(0, 0, 0.92), c + V3(x * 0.03, y * 0.03, 1.22)], [0.05, 0.002], 5), m["gold"])
    P.add(block(0.72, 0.72, 0.52, move((0, 0, 0.92)), 0.12, 16), m["basalt"]); P.add(block(0.84, 0.84, 0.07, move((0, 0, 1.20)), 0.1, 16), m["gold"])
    crown(P, m, move((0, 0, 1.46)), 0.40, 0.13, 0.30, 1.15, 0.26, 2); [P.add(chain([(x * 0.92, y * 0.92, 1.22), (x * 0.30, y * 0.30, 1.50)], 0.08, 0.014, 0.06), m["iron"]) for x, y in ((1, 1), (1, -1), (-1, 1), (-1, -1))]; return P


def bl_t2(m, L):
    """The Crossing: four arms run out from a black block, at the end of each stands one god's own shrine."""
    P = Part("bl_t2"); P.add(drum(0.62, 0, 0.30, 8), m["basalt"]); P.add(drum(0.54, 0.30, 0.38, 8), m["gold"])
    for col, t in SIDES:
        M = rotz(t); P.add(block(0.62, 0.95, 0.18, M @ move((0, -0.85, 0.09)), 0.08), m["basalt"]); P.add(block(0.20, 1.00, 0.02, M @ move((0, -0.80, 0.19)), 0.2), m["pool_" + col]); [P.add(block(0.05, 0.95, 0.08, M @ move((x * 0.30, -0.85, 0.20)), 0.2), m["gold"]) for x in (1, -1)]; P.add(drum(0.40, 0, 0.24, 6), m["basalt"], M=M @ move((0, -1.20, 0))); L.append((pt(M, (0, -1.20, 0.95)), 230, col)); Q = M @ move((0, -1.20, 0.24))
        if col == "red": P.add(superbox((0.46, 0.40, 0.62), Q @ move((0, 0, 0.31)), 0.3, 16), m["iron"]); [(P.add(superbox((0.30, 0.02, 0.38), Q @ rotz(k) @ move((0, -0.20, 0.28)), 0.3, 10), m["hot"]), grate(P, m, Q @ rotz(k) @ move((0, -0.225, 0.10)), 0.32, 0.34, 3, 1, 0.016, 0, "iron", "brass", 0.06)) for k in (0, 90, -90)]; spikes(P, m["brass"], (0, 0, 0.58), 0.20, 6, 0.24, 0.035, 0.6, M=Q); flames(P, m, pt(Q, (0, 0, 0.60)), 0.15, 0.36, 9, 3)
        elif col == "green": P.add(lathe([(0.20, 0), (0.34, 0.12), (0.36, 0.30), (0.28, 0.30), (0.24, 0.20)], 12, Q, caps=(True, False)), m["rot"]); P.add(disc(0.30, 0.25), m["pool_green"], M=Q); [P.add(tube(smooth_path(xf([(0.33 * math.cos(q), 0.33 * math.sin(q), 0.0), (0.42 * math.cos(q), 0.42 * math.sin(q), 0.45), (0.10 * math.cos(q), 0.10 * math.sin(q), 0.86)], Q), 14), np.linspace(0.045, 0.014, 14), 6), m["bone"]) for q in np.arange(5) * 1.2566]; P.add(K.ball((0, 0, 0.62), 0.11, 12), m["core_green"], M=Q)
        elif col == "blue": obelisk(P, m, Q @ move((0, 0, 0.16)), 0.98, 0.28, seed=4, lines=4); P.add(hoop(pt(Q, (0, 0, 0.55)), (0.15, 0.1, 1), 0.31, 0.022, 32, 6), m["gold"]); P.add(K.ball((0, 0, 0.06), 0.13, 12, (1, 1, 0.5)), m["core_blue"], M=Q)
        else:
            for k in range(3): F = Q @ rotz(120 * k) @ move((0, -0.17, 0)); P.add(shard(0.98 - 0.12 * k, 0.40, k + 3, blunt=0.7), m["mirror"], M=F); P.add(tube(xf(shard_rim(0.98 - 0.12 * k, 0.40, k + 3) if False else np.concatenate([shard(0.98 - 0.12 * k, 0.40, k + 3, blunt=0.7)[0][:7], shard(0.98 - 0.12 * k, 0.40, k + 3, blunt=0.7)[0][:1]]), F), 0.018, 6), m["gold"]); masked(P, m, F @ move((0, -0.06, 0.52)) @ rotx(-8) @ sc(0.80), ("smile", "weep", "howl")[k])
    P.add(lathe([(0.36, 0.38), (0.24, 0.50), (0.20, 0.90), (0.34, 1.02)], 8, caps=(False, True)), m["black"]); crown(P, m, move((0, 0, 1.04)), 0.36, 0.13, 0.36, 1.15, 0.30, 4); L.append(((0, 0, 1.6), 200, "white")); return P


def bl_t3(m, L):
    """The Four Horns: four huge black horns rise from the corners and lean together, the crown is chained between their tips over a dark block."""
    P = Part("bl_t3"); P.add(block(2.10, 2.10, 0.14, move((0, 0, 0.07)), 0.06, 20), m["basalt"]); P.add(block(1.50, 1.50, 0.14, move((0, 0, 0.20)), 0.06, 20), m["basalt"]); P.add(block(1.53, 1.53, 0.03, move((0, 0, 0.265)), 0.05, 20), m["gold"]); P.add(block(0.62, 0.62, 0.36, move((0, 0, 0.44)), 0.12, 14), m["black"]); P.add(block(0.70, 0.70, 0.05, move((0, 0, 0.63)), 0.12, 14), m["gold"])
    for (col, t), a in zip(SIDES, (0, 0, 0, 0)):
        M = rotz(t + 45); path = xf([(0, -1.18, 0.0), (0, -1.36, 0.60), (0, -1.10, 1.32), (0, -0.52, 1.92), (0, -0.30, 2.30)], M); C = smooth_path(path, 36); R = np.interp(np.linspace(0, 1, 36), [0, 0.25, 0.6, 1], [0.25, 0.23, 0.15, 0.006]); P.add(tube(C, R * (1 + 0.05 * np.sin(np.arange(36) * 1.5)), 12), m["black"]); T = np.gradient(C, axis=0)
        for i in (5, 11, 17, 23): P.add(hoop(C[i], T[i], R[i] * 1.10, 0.030, 24, 6), m["gold"])
        for i in range(3, 32): q = unit(V3(0, 0, C[i][2]) - C[i]); q = unit(q - unit(T[i]) * (q @ unit(T[i]))); C[i] = C[i] + q * R[i] * 0.94
        P.add(tube(C[3:32], np.interp(np.linspace(0, 1, 29), [0, 0.3, 1], [0.05, 0.055, 0.010]), 8), m["fire_" + col]); L.append((pt(M, (0, -0.72, 1.0)), 260, col)); B = rotz(t); bowl(P, m, pt(B, (0, -0.78, 0.44)), 0.17, col, 0.34, 3 + t % 5, L, 110, stand=0.18); face(P, m, B @ move((0, -0.34, 0.86)) @ rotx(-14), col, 0.80)
        P.add(chain([pt(M, (0, -0.60, 1.80)), pt(M, (0, -0.30, 1.42))], 0.08, 0.014), m["iron"])
    P.add(block(0.44, 0.44, 0.50, move((0, 0, 0.88)), 0.15, 14), m["black"]); crown(P, m, move((0, 0, 1.30)), 0.34, 0.12, 0.30, 1.05); P.add(K.ball((0, 0, 1.36), 0.16, 16), m["void"]); return P


THINGS = dict(a=bl_a, b=bl_b, c=bl_c, t1=bl_t1, t2=bl_t2, t3=bl_t3)
