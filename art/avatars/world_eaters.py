"""World Eaters: The Unquenched (a walking furnace, a barred gate in its chest, blades for forearms) and the Furnace Arena."""
from chaos_parts import *


def leg(P, m, sx, hip, knee, ankle, w, plate="red"):
    a, b, c = (V3(sx * p[0], p[1], p[2]) for p in (hip, knee, ankle)); P.add(K.ball(a, w * 0.62, 14), m["iron"]); P.add(between(a, b, w * 0.95, w * 1.05), m["iron"]); P.add(between(a + V3(sx * w * 0.35, -w * 0.25, 0), a + (b - a) * 0.8 + V3(sx * w * 0.35, -w * 0.25, 0), w * 0.8, w * 0.9, 0.25), m[plate])
    P.add(between(b, c, w * 1.15, w * 1.20, 0.25), m[plate]); P.add(hoop(b + (c - b) * 0.90, c - b, w * 0.66, w * 0.10, 20, 6), m["brass"]); piston(P, m, a + V3(0, w * 0.7, -0.03), c + V3(0, w * 0.6, 0.10), w * 0.17)
    P.add(blade([b + V3(0, -w * 0.45, w * 0.95), b + V3(0, -w * 0.75, w * 0.1), c + V3(0, -w * 0.72, w * 0.1)], [w * 0.2, w * 0.75, w * 0.35], w * 0.5, (sx, 0, 0), 14)[0], m["iron"])                      # keel on knee and shin
    P.add(superbox((w * 1.55, w * 1.9, c[2] * 1.5), move((c[0], c[1] - w * 0.15, c[2] * 0.62)), 0.28, 14), m["iron"])
    for k in (-1, 0, 1): x = c[0] + k * w * 0.52; P.add(tube([(x, c[1] - w * 0.7, c[2] * 0.75), (x + k * w * 0.10, c[1] - w * 1.35, c[2] * 0.62), (x + k * w * 0.18, c[1] - w * 1.95, 0.01)], [w * 0.27, w * 0.22, 0.004], 5), m["iron"])


def pauldron(P, m, c, r, sx, tilt=24, plate="red", horns=3):
    """Three overlapping plates with a brass rim and thorns."""
    M = move(c) @ roty(sx * tilt)
    for k, (q, z) in enumerate(((1.10, -0.62), (1.05, -0.24), (0.98, 0.14))): P.add(lathe([(r * q, z * r), (r * q * 1.01, (z + 0.10) * r), (r * q * 0.80, (z + 0.56) * r), (r * q * 0.45, (z + 0.76) * r)], 9, M @ rotz(20 + 8 * k), caps=False), m[plate]); P.add(hoop(pt(M, (0, 0, (z + 0.03) * r)), M[:3, 2], r * q * 0.985, r * 0.060, 27, 5), m["brass"])
    P.add(K.ball(pt(M, (0, 0, r * 0.66)), r * 0.48, 10, (1, 1, 0.7)), m["iron"])
    for k in range(horns): a = math.radians((90 if sx < 0 else -90) + 90 + 50 * (k - (horns - 1) / 2)); d = V3(math.cos(a), math.sin(a), 0); P.add(tube(xf([d * r * 0.62 + V3(0, 0, r * 0.42), d * r * 1.05 + V3(0, 0, r * 0.85), d * r * 1.15 + V3(0, 0, r * 1.45)], M), [r * 0.17, r * 0.12, 0.003], 6), m["iron"])


def chimney(P, m, a, b, r, seed=0, fire=0.22, mat="iron"):
    a, b = np.asarray(a, float), np.asarray(b, float); M = frame(a, b - a); L = np.linalg.norm(b - a); P.add(lathe([(r * 1.1, 0), (r * 0.9, L * 0.15), (r * 0.85, L * 0.82), (r * 1.2, L * 0.86), (r * 1.25, L), (r * 0.95, L), (r * 0.9, L * 0.9)], 16, M, caps=(True, True)), m[mat])
    P.add(hoop(pt(M, (0, 0, L * 0.45)), b - a, r * 0.92, r * 0.13, 20, 6), m["brass"]); P.add(disc(r * 0.95), m["hot"], M=M @ move((0, 0, L * 0.97))); fire and flames(P, m, b, r * 1.0, fire, 7, seed)


def helm(P, m, M, horns=0.34, mat="iron"):
    """Low iron helmet: two slanted slits, a barred jaw, horns that sweep back."""
    def make():
        s = Shape(); s.add(ellipsoid((0, 0.03, 0.02), (0.125, 0.155, 0.130))).add(cone((-0.075, -0.075, 0.045), (0.075, -0.075, 0.045), 0.045), k=0.04).add(cone((0, -0.05, -0.02), (0, -0.105, -0.115), 0.085, 0.048), k=0.05).add(cone((0, -0.12, 0.09), (0, 0.13, 0.155), 0.018, 0.022), k=0.02)
        for x in (1, -1): s.cut(rbox((x * 0.060, -0.13, 0.005), (0.042, 0.06, 0.012), roty(x * 22)[:3, :3]), k=0.004)
        for x in (-0.036, -0.012, 0.012, 0.036): s.cut(rbox((x, -0.15, -0.085), (0.0055, 0.05, 0.034)), k=0.003)
        V, Q = s.mesh((-0.2, -0.24, -0.2), (0.2, 0.24, 0.22), 0.009, smooth=1); return V, [Q]
    P.add(once("helm", make), m[mat], M=M); P.add(K.ball((0, -0.045, -0.03), 0.082, 12, (1.0, 0.75, 1.3)), m["core_red"], M=M)
    for x in (1, -1): P.add(tube(smooth_path(xf([(x * 0.09, 0.0, 0.08), (x * 0.24, 0.0, 0.12), (x * 0.33, 0.08, 0.24), (x * 0.30, 0.16, 0.12 + horns)], M), 16), np.linspace(0.050, 0.003, 16), 8), m["brass"])


def we_a(m, L):
    """The Stoker: the body is a lying boiler, its round gate looks up at the camera."""
    P = Part("we_a"); ax = unit((0, -1, 0.62)); M = frame((0, 0.36, 0.98), ax); P.add(lathe([(0.30, 0), (0.45, 0.05), (0.52, 0.18), (0.52, 0.66), (0.47, 0.74), (0.41, 0.74), (0.41, 0.60)], 40, M, caps=(True, False)), m["iron"])
    for z in (0.16, 0.42, 0.70): P.add(hoop(pt(M, (0, 0, z)), ax, 0.525, 0.034, 40, 8), m["brass"])
    P.add(disc(0.42), m["hot"], M=M @ move((0, 0, 0.62)))
    for x in np.linspace(-0.30, 0.30, 5): h = math.sqrt(0.43 ** 2 - x * x); P.add(tube(xf([(x, -h, 0.74), (x, 0, 0.79), (x, h, 0.74)], M), 0.026, 5), m["iron"])
    for y in (-0.16, 0.16): h = math.sqrt(0.43 ** 2 - y * y); P.add(tube(xf([(-h, y, 0.74), (0, y, 0.775), (h, y, 0.74)], M), 0.022, 5), m["iron"])
    for k in range(12): P.add(K.ball(pt(M, (0.475 * math.cos(k * 0.5236), 0.475 * math.sin(k * 0.5236), 0.75)), 0.026, 8), m["brass"])
    P.add(arc_plate(M, 0.565, 0.02, 0.62, -62, 62, 0.04), m["red"]); L += [(pt(M, (0, 0, 1.0)), 900, "red"), ((0, 0.45, 2.1), 300, "red")]; [P.add(arc_plate(M, 0.578, z, z + 0.055, -24, 24, 0.03), m["hot"]) for z in (0.10, 0.23, 0.36, 0.49)]; P.add(disc(0.24, -0.012), m["hot"], M=M); [P.add(tube(xf([(x, -0.24, -0.03), (x, 0.24, -0.03)], M), 0.020, 5), m["iron"]) for x in np.linspace(-0.16, 0.16, 4)]; P.add(hoop(pt(M, (0, 0, -0.01)), ax, 0.255, 0.030, 30, 6), m["brass"])
    helm(P, m, move((0, -0.02, 1.76)) @ rotx(10) @ sc(1.35))
    for k in range(5): a = math.radians(-70 + 35 * k); P.add(arc_plate(M, 0.60, 0.04, 0.60, -70 + 35 * k - 3, -70 + 35 * k + 3, 0.05, 5), m["iron"]); [P.add(K.ball(pt(M, (0.61 * math.sin(a), 0.61 * math.cos(a), z)), 0.026, 8), m["brass"]) for z in (0.12, 0.30, 0.48)]
    for sx in (1, -1):
        leg(P, m, sx, (0.26, 0.22, 0.66), (0.40, 0.02, 0.44), (0.40, 0.16, 0.13), 0.21); pauldron(P, m, (sx * 0.66, 0.10, 1.46), 0.27, sx, 28); e = V3(sx * 0.88, 0.02, 1.00); P.add(between((sx * 0.68, 0.10, 1.42), e, 0.17, 0.17), m["iron"]); P.add(K.ball(e, 0.135, 16), m["brass"]); piston(P, m, (sx * 0.74, 0.24, 1.40), e + V3(0, 0.14, -0.05), 0.04)
        edged(P, m, [e + V3(0, 0.02, 0.05), e + V3(sx * 0.02, -0.16, -0.35), e + V3(0, -0.36, -0.68), e + V3(-sx * 0.02, -0.56, -0.90)], [0.20, 0.34, 0.46, 0.36], 0.085, (0.55, -0.6 * sx, 0.6 * sx), r=0.020); P.add(hoop(e + V3(0, -0.07, -0.16), (0, -0.4, -0.9), 0.15, 0.03, 20, 6, 1.0), m["brass"]); chimney(P, m, (sx * 0.24, 0.40, 1.22), (sx * 0.46, 0.76, 1.80), 0.15, 5 + sx, 0.40)
    return P


def we_b(m, L):
    """The Walking Gate: tall and lean, the chest is a whole portcullis, a fire burns where the head should be."""
    P = Part("we_b"); P.add(superbox((0.70, 0.26, 0.92), move((0, 0.14, 1.33)), 0.25, 20), m["iron"]); P.add(superbox((0.54, 0.05, 0.80), move((0, -0.01, 1.31)), 0.2, 12), m["hot"]); grate(P, m, move((0, -0.075, 0.90)), 0.62, 0.66, 5, 3, 0.022, 0.12, "iron", "brass", 0.20)
    P.add(superbox((0.42, 0.28, 0.20), move((0, 0.10, 0.84)), 0.4, 14), m["red"]); P.add(arc_plate(move((0, -0.12, 0)), 0.48, 0.96, 1.74, -46, 46, 0.05), m["red"]); [P.add(arc_plate(move((0, -0.12, 0)), 0.545, z, z + 0.055, -30, 30, 0.03), m["hot"]) for z in (1.12, 1.27, 1.42, 1.57)]; L += [((0, -0.4, 1.3), 900, "red"), ((0, -0.05, 2.0), 500, "red")]
    c = (0, 0.06, 1.78); P.add(lathe([(0.16, -0.06), (0.23, 0.0), (0.25, 0.05), (0.21, 0.05), (0.18, 0.0)], 24, move(c), caps=False), m["brass"]); spikes(P, m["brass"], c, 0.235, 9, 0.26, 0.036, 0.62); P.add(disc(0.20), m["hot"], M=move((0, 0.06, 1.79))); flames(P, m, (0, 0.06, 1.80), 0.17, 0.40, 13, 3)
    for sx in (1, -1):
        leg(P, m, sx, (0.20, 0.10, 0.84), (0.34, -0.20, 0.56), (0.32, 0.20, 0.10), 0.145); pauldron(P, m, (sx * 0.50, 0.10, 1.64), 0.215, sx, 20); s, e = V3(sx * 0.52, 0.10, 1.58), V3(sx * 0.86, 0.20, 1.24); P.add(between(s, e, 0.12, 0.12), m["iron"]); P.add(K.ball(e, 0.10, 14), m["brass"])
        for k in range(3): z = 1.80 - 0.0 * k; P.add(tube([(sx * (0.44 + 0.09 * k), 0.12, 1.80 - 0.05 * k), (sx * (0.50 + 0.12 * k), 0.16, 1.98 - 0.07 * k)], [0.034, 0.002], 6), m["brass"])
        edged(P, m, [e + V3(0, 0.03, 0.02), (sx * 0.93, -0.36, 1.18), (sx * 0.82, -0.82, 0.80), (sx * 0.56, -0.98, 0.26)], [0.13, 0.21, 0.19, 0.01], 0.06, (-1, 0, 0), r=0.015); P.add(hoop(e + V3(sx * 0.01, -0.14, 0.0), (0, -1, 0), 0.105, 0.024, 18, 6), m["brass"])
    return P


def we_c(m, L):
    """The Crucible: shoulders and head are one open bowl of molten iron that runs over and down in front of the gate."""
    P = Part("we_c"); c = (0, 0.05, 1.36); P.add(lathe([(0.30, 0.0), (0.52, 0.10), (0.66, 0.26), (0.70, 0.40), (0.62, 0.40), (0.56, 0.28)], 44, move(c), caps=(True, False)), m["iron"]); P.add(disc(0.60, 0.33), m["hot"], M=move(c))
    P.add(hoop((0, 0.05, 1.77), (0, 0, 1), 0.66, 0.050, 44, 8), m["brass"]); spikes(P, m["brass"], (0, 0.05, 1.76), 0.70, 7, 0.17, 0.05, 0.45, 90 + 360 / 14); L += [((0, 0.0, 2.05), 1100, "red"), ((0, -0.6, 1.1), 600, "red")]
    for k in range(5): a = math.radians(90 + 60 * (k - 2) / 1.0); P.add(arc_plate(move((0, 0.05, 0)), 0.60, 1.40, 1.66, 60 * (k - 2) - 25, 60 * (k - 2) + 25, 0.045, flare=0.12), m["red"])
    flames(P, m, (0, 0.10, 1.70), 0.36, 0.34, 16, 8)
    P.add(superbox((0.66, 0.42, 0.66), move((0, 0.10, 1.12)), 0.3, 18), m["iron"]); P.add(superbox((0.44, 0.05, 0.50), move((0, -0.115, 1.08)), 0.2, 12), m["hot"]); grate(P, m, move((0, -0.17, 0.80)), 0.52, 0.50, 4, 2, 0.026, 0.09, "iron", "brass", 0.08)
    P.add(superbox((0.26, 0.24, 0.12), move((0, -0.62, 1.70)) @ rotx(-16), 0.4, 14), m["brass"])                                                                                      # spout and what runs over it
    for x, z, r in ((0.0, 0.10, 0.088), (0.10, 0.80, 0.040), (-0.095, 0.62, 0.046)):
        C = smooth_path([(x * 0.6, -0.40, 1.735), (x * 0.8, -0.68, 1.765), (x, -0.77, 1.62), (x * 1.1, -0.78, max(z, 0.9)), (x * 1.1, -0.76, z)] if z < 0.8 else [(x * 0.6, -0.40, 1.735), (x * 0.8, -0.68, 1.765), (x, -0.77, 1.62), (x * 1.1, -0.77, z)], 26); g = np.random.default_rng(int(z * 100)); P.add(tube(C, np.linspace(r, r * 0.22, 26) * (1 + 0.22 * np.sin(np.arange(26) * 1.1 + z)), 9), m["hot" if z < 0.5 else "fire_red"])
    P.add(lathe([(0.24, 0.0), (0.20, 0.02), (0.001, 0.025)], 26, move((0, -0.76, 0)), caps=False), m["hot"])
    P.add(superbox((0.50, 0.34, 0.20), move((0, 0.10, 0.76)), 0.4, 14), m["red"])
    for sx in (1, -1):
        leg(P, m, sx, (0.24, 0.12, 0.72), (0.38, -0.04, 0.46), (0.38, 0.12, 0.13), 0.215); s, e = V3(sx * 0.56, 0.05, 1.34), V3(sx * 0.90, 0.06, 1.06); P.add(K.ball(s, 0.15, 14), m["iron"]); P.add(between(s, e, 0.17, 0.17), m["iron"]); P.add(K.ball(e, 0.13, 16), m["brass"]); P.add(between(e + V3(0, 0, 0.02), e + V3(sx * 0.02, -0.12, -0.26), 0.20, 0.24, 0.4), m["red"])
        edged(P, m, [e + V3(sx * 0.01, -0.08, -0.12), e + V3(sx * 0.03, -0.34, -0.42), e + V3(sx * 0.02, -0.62, -0.70), e + V3(0, -0.84, -0.92)], [0.26, 0.36, 0.42, 0.46], 0.075, (0.55, -0.6 * sx, 0.6 * sx), r=0.022, back=0.3)
    return P


# ------------------------------------------------------------------------------------------------ the arena
def heads(P, m, places, s=1.0, seed=0):
    g = np.random.default_rng(seed)
    for (x, y, z, a) in places: P.add(skull(), m["bone"], M=move((x, y, z)) @ rotz(a + g.uniform(-22, 22)) @ rotx(g.uniform(-12, 12)) @ sc(s * g.uniform(0.9, 1.15)))


def ring_wall(P, m, R, h, n, skip=(), seed=0, skulls=True):
    """Plated wall round the fighting floor; skip = segments left out (0 = front)."""
    for k in range(n):
        if k in skip or k - n in skip: continue
        a = 360 * k / n; M = rotz(a) @ move((0, -R, 0)); w = 2 * R * math.tan(math.pi / n); P.add(block(w * 0.99, 0.13, h, M @ move((0, 0, h / 2)), 0.1), m["iron"]); P.add(block(w * 0.72, 0.05, h * 0.62, M @ move((0, -0.075, h * 0.48)) @ rotx(-6), 0.12), m["red"]); P.add(block(w * 1.02, 0.17, 0.045, M @ move((0, 0, h)), 0.2), m["brass"])
        if skulls: heads(P, m, [(*pt(M, (x, 0.0, h + 0.085))[:2], h + 0.085, a) for x in np.linspace(-w * 0.32, w * 0.32, 3)], 0.78, seed + k)


def fire_floor(P, m, R, r, L, power=900):
    """Ash floor with a round grate over the fire in the middle."""
    P.add(drum(R, 0, 0.05), m["ash"]); P.add(lathe([(r * 1.10, 0.05), (r * 1.10, 0.095), (r * 0.98, 0.095), (r * 0.98, 0.055)], 40, caps=False), m["brass"]); P.add(disc(r, 0.058), m["hot"])
    for x in np.linspace(-r, r, 9)[1:-1]: h = math.sqrt(r * r - x * x); P.add(tube([(x, -h, 0.085), (x, h, 0.085)], 0.013, 4), m["iron"]); P.add(tube([(-h, x, 0.085), (h, x, 0.085)], 0.013, 4), m["iron"])
    L.append(((0, 0, 0.40), power, "red"))


def we_t1(m, L):
    """The Ring of Chimneys: round floor, plated wall set with skulls, eight chimneys of different height."""
    P = Part("we_t1"); fire_floor(P, m, 1.12, 0.46, L); ring_wall(P, m, 1.10, 0.27, 16, (0,), 1); g = np.random.default_rng(3)
    for k, h in enumerate((1.10, 0.85, 1.35, 1.05, 1.55, 0.95, 1.25, 0.90)): a = math.radians(-90 + 22.5 + 45 * k); d = V3(math.cos(a), math.sin(a), 0); P.add(superbox((0.32, 0.32, 0.36), move(d * 1.20 + V3(0, 0, 0.17)) @ rotz(math.degrees(a)), 0.3, 12), m["red"]); chimney(P, m, d * 1.20 + V3(0, 0, 0.30), d * 1.24 + V3(0, 0, h), 0.115, k, 0.26); L.append((d * 1.05 + V3(0, 0, h + 0.1), 90, "red"))
    grate(P, m, move((0, -1.10, 0.10)), 0.42, 0.42, 4, 2, 0.02, 0.06, "iron", "brass", 0.12); return P


def we_t2(m, L):
    """The Iron Maw: a great furnace leans back with its mouth open to the sky, a tongue of fire runs down onto the floor."""
    P = Part("we_t2"); P.add(drum(1.15, 0, 0.05), m["ash"]); ring_wall(P, m, 1.12, 0.24, 16, (0, 6, 7, 8, 9, 10), 2); b = V3(0, 0.62, 0); T = move((0, 1.15, 0.06)) @ rotx(-25) @ move((0, -1.15, -0.06)); Q = Tilted(P, T)
    s = Shape(); s.add(ellipsoid(b + V3(0, 0, 0.62), (0.80, 0.60, 0.86))).add(rbox(b + V3(0, 0.05, 0.20), (0.78, 0.50, 0.34), rnd=0.08), k=0.10).cut(ellipsoid(b + V3(0, -0.56, 0.46), (0.56, 0.52, 0.52)), k=0.03)
    V, F = s.mesh((-0.95, -0.15, -0.35), (0.95, 1.35, 1.60), 0.026, smooth=1, band=8); Q.add((V, [F]), m["iron"]); Q.add(superbox((1.02, 0.50, 0.86), move(b + V3(0, 0.04, 0.44)), 0.55, 18), m["hot"]); a = np.linspace(-0.12, np.pi + 0.12, 34); J = b + np.stack([0.59 * np.cos(a), 0 * a - 0.53 + 0.30 * np.clip(np.sin(a), 0, 1) ** 2, 0.46 + 0.55 * np.sin(a)], 1); Q.add(tube(J, 0.055, 8), m["brass"])
    for i in range(2, 32, 3): c = J[i]; d = unit(b + V3(0, -0.40, 0.42) - c); Q.add(tube([c, c + d * 0.13 + V3(0, -0.05, -0.02), c + d * (0.32 if 9 < i < 25 else 0.18) + V3(0, -0.03, 0)], [0.060, 0.050, 0.003], 6), m["steel"])            # teeth
    for x in (-0.44, -0.31, 0.31, 0.44): Q.add(tube([(x, 0.06, 0.02), (x * 0.95, -0.02, 0.32)], [0.060, 0.003], 6), m["steel"])
    for deg in (-64, -38, -13, 13, 38, 64):                                     # ribs from the lip over the back, a horn on each
        r = math.radians(deg); y = np.linspace(-0.46, 0.50, 14); w = np.sqrt(np.clip(1 - (y / 0.62) ** 2, 0, 1)); Q.add(tube(b + np.stack([0.83 * w * math.sin(r), y, 0.62 + 0.89 * w * math.cos(r)], 1), 0.040, 5), m["brass" if abs(deg) == 38 else "iron"])
        Q.add(tube([b + V3(0.70 * math.sin(r), -0.40, 0.62 + 0.74 * math.cos(r)), b + V3(0.90 * math.sin(r), -0.50, 0.62 + 0.98 * math.cos(r)), b + V3(1.10 * math.sin(r), -0.44, 0.62 + 1.26 * math.cos(r))], [0.080, 0.058, 0.003], 6), m["steel"])
    P.add(superbox((1.30, 0.62, 0.52), move((0, 0.50, 0.20)), 0.25, 16), m["iron"]); P.add(superbox((1.36, 0.10, 0.10), move((0, 0.20, 0.44)), 0.3, 12), m["brass"]); [P.add(superbox((0.42, 0.08, 0.30), move((x, 0.17, 0.22)), 0.2, 12), m["red"]) for x in (-0.43, 0.43)]
    t = np.linspace(0, 1, 22); C = smooth_path([(0, 0.42, 0.52), (0, 0.12, 0.50), (0, -0.05, 0.22), (0, -0.40, 0.09), (0, -0.95, 0.065)], 22); W = np.interp(t, [0, 0.3, 0.6, 0.9, 1], [0.40, 0.36, 0.42, 0.56, 0.40]); X = np.linspace(-0.5, 0.5, 9); G = np.stack([C + np.stack([x * W, 0 * W, 0.05 * (1 - (2 * x) ** 2) + 0 * W], 1) for x in X]); P.add(sheet(G, 0.03), m["hot"]); L += [((0, -0.05, 0.85), 1200, "red"), ((0, -0.7, 0.40), 500, "red")]
    for sx in (1, -1):
        chimney(P, m, b + V3(sx * 0.66, 0.42, 0.40), b + V3(sx * 0.86, 0.52, 1.50), 0.13, 3 + sx, 0.32); L.append((b + V3(sx * 0.8, 0.3, 1.8), 110, "red")); P.add(arc_plate(move(b), 0.86, 0.06, 0.56, sx * 112 - 30, sx * 112 + 30, 0.05), m["red"]); Q.add(arc_plate(move(b), 0.75, 0.86, 1.14, sx * 90 - 34, sx * 90 + 34, 0.045, flare=-0.14), m["red"])
    chimney(P, m, b + V3(0, 0.55, 0.95), b + V3(0, 0.72, 1.95), 0.18, 9, 0.38); L.append((b + V3(0, 0.4, 2.2), 200, "red")); return P


def we_t3(m, L):
    """The Closed Fist: ten great blades stand round the floor and bend over it, their edges glow; from above a claw with fire in its palm."""
    P = Part("we_t3"); fire_floor(P, m, 1.08, 0.56, L, 1300); ring_wall(P, m, 1.10, 0.17, 20, (0,), 4, skulls=False); n = 9; g = np.random.default_rng(5)
    for k in range(n):
        a = math.radians(-90 + 360 * (k + 0.5) / n); d = V3(math.cos(a), math.sin(a), 0); s = V3(-d[1], d[0], 0); h = 1.0 + 0.10 * (k % 2)
        edged(P, m, [d * 1.22, d * 1.40 + V3(0, 0, 0.55 * h), d * 1.16 + V3(0, 0, 1.18 * h), d * 0.52 + V3(0, 0, 1.62 * h)], [0.24, 0.34, 0.27, 0.01], 0.085, s, "iron", r=0.026); P.add(superbox((0.34, 0.34, 0.34), move(d * 1.22 + V3(0, 0, 0.15)) @ rotz(math.degrees(a)), 0.3, 12), m["red"]); P.add(hoop(d * 1.25 + V3(0, 0, 0.36), (0, 0, 1), 0.155, 0.032, 20, 6, 1.0), m["brass"]); heads(P, m, [(*(d * 1.02 + s * q)[:2], 0.12, math.degrees(a) + 90) for q in (-0.10, 0.10)], 0.85, k); L.append((d * 0.9 + V3(0, 0, 0.9), 60, "red"))
    P.add(hoop((0, 0, 1.02), (0, 0, 1), 0.50, 0.040, 36, 8), m["brass"]); P.add(lathe([(0.10, 0.80), (0.24, 0.88), (0.30, 1.0), (0.26, 1.0), (0.20, 0.92)], 24, caps=(True, False)), m["iron"]); P.add(disc(0.25, 0.97), m["hot"]); flames(P, m, (0, 0, 0.98), 0.22, 0.46, 12, 7)
    for k in range(3): a = math.radians(30 + 120 * k); d = V3(math.cos(a), math.sin(a), 0); P.add(chain([d * 1.20 + V3(0, 0, 1.12), d * 0.50 + V3(0, 0, 1.03)], 0.085, 0.015, 0.05), m["iron"]); P.add(chain([d * 0.50 + V3(0, 0, 1.03), d * 0.27 + V3(0, 0, 0.99)], 0.085, 0.015), m["iron"])
    return P


THINGS = dict(a=we_a, b=we_b, c=we_c, t1=we_t1, t2=we_t2, t3=we_t3)
