"""The Rotting Belfry: a crooked tower of rotten timber bent over a flooded pit, three cracked bells. Own design (docs/avatars-plan.md, draft 1)."""
import math, os, sys
import numpy as np
from leader import K, Leader
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..", "..", "avatars"), os.path.join(H, "..", "last_toll")]
import parts as B
from kit import frame, move, rotx, roty, rotz, smooth_path, tube, unit, xf
import importlib.util
sp = importlib.util.spec_from_file_location("last_toll", os.path.join(H, "..", "last_toll", "recipe.py")); toll = importlib.util.module_from_spec(sp); sp.loader.exec_module(toll); slime, spikes = toll.slime, toll.spikes
S = {}; exec(open(os.path.join(H, "skeleton.py")).read(), S)
KEEP = ("moss", "leaf")


def build(fast):
    R = Leader("rotting_belfry"); m = B.mats(); B.RNG.bit_generator.state = B.START; rng = B.RNG; P = {}; g = np.random.default_rng(2)
    m["timber"] = B.timber("timber2", (.175, .125, .080)); m["wet"] = B.timber("wet2", (.105, .085, .058), 1.0); m["root"] = B.root("root2", (.16, .125, .08)); m["stone"].name = "stone2"
    m["water"] = slime("water", (.10, .32, .035), (.30, .75, .11), .9, 9.0); m["dark"] = slime("dark", (.006, .030, .005), (.060, .22, .020), .16, 3.2, .55); m["glow"] = slime("glow2", (.045, .22, .012), (.40, .92, .10), 1.5, 3.4, .5)
    def add(part, VF, mat, bone, **kw): P.setdefault(part, K.Part(part)).add(VF, m[mat], bone=bone, **kw)
    def moss(VF, bone, n=26, length=.042, seed=0): add("moss", VF, "moss", bone); add("leaf", spikes(VF, n, length, .008, seed, up=.6), "moss", bone)
    beam = lambda bone, a, b, w, **kw: add("beam", B.beam(a, b, w, **kw), "timber", bone); plank = lambda bone, a, b, w, t, n, wet=False: add("plank" + ("_wet" if wet else ""), B.plank(a, b, w, t, n), "wet" if wet else "timber", bone)

    # ---- tower: posts, rails, braces and boards, each storey a piece of its own
    C = np.array(S["C"]); T, Nn, Bb = K.path_frames(np.array([S["_cat"](S["AX"], q) for q in np.linspace(0, 1, 80)]), (0, 1, .01)); ix = [int(i / 6 * 79) for i in range(7)]; w = [float(np.interp(i / 6, np.linspace(0, 1, 5), S["WIDTHS"])) for i in range(7)]
    O = [[C[i] + w[i] * (a * Nn[ix[i]] + b * Bb[ix[i]]) for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))] for i in range(7)]; clad = [.92, .60, .34, .20, .40, .85]; post = [[g.uniform(.9, 1.1) for _ in range(7)] for _ in range(4)]
    for i in range(6):
        b = "st%d" % i; lo, hi = O[i], O[i + 1]; cen = (C[i] + C[i + 1]) / 2
        for k in range(4):
            r0, r1 = (np.interp(q, [0, 6], [.056, .037]) * post[k][q] for q in (i, i + 1)); d = hi[k] - lo[k]; add("post", tube([lo[k] - d * .05, lo[k] + d * .34 + g.normal(size=3) * .008, lo[k] + d * .7 + g.normal(size=3) * .008, hi[k] + d * .06], [r0, r0 * .97, r1 * 1.04, r1], 6), "timber", b)
            a0, a1, b0, b1 = lo[k], lo[(k + 1) % 4], hi[k], hi[(k + 1) % 4]; n = (a0 + a1 + b0 + b1) / 4 - cen; beam(b, b0 + (b0 - b1) * .12, b1 + (b1 - b0) * .12, .038)
            if clad[i] < .9: beam(b, a0, b1, .028); g.random() < .7 and beam(b, a1, b0, .026)
            nb = max(3, int(np.linalg.norm(a1 - a0) / .095))
            for j in range(nb):
                if g.random() < clad[i]: q = (j + .5) / nb; u, v = g.uniform(-.04, .05), g.uniform(.86, 1.07); p0 = a0 * (1 - q) + a1 * q; p1 = b0 * (1 - q) + b1 * q; plank(b, p0 + (p1 - p0) * u + unit(n) * .032, p0 + (p1 - p0) * v + unit(n) * .032, .088, .017, n, g.random() < .25)
        moss(B.tufts([hi[k] + (g.uniform(-.04, .04), g.uniform(-.04, .04), .035) for k in (0, 2)], .062, 5 + i), b, seed=i)
    for i in (3, 4, 5): add("vines", B.tendrils([O[i][k] for k in range(4) for _ in range(2)], .34, .012, 6 + i, .10), "root", "st%d" % (i - 1))

    # ---- roof
    x, y, z = Nn[79], Bb[79], T[79]; W, h, bend = w[6] * 1.45, .62, np.array([.05, 0, -.16]); at = lambda q, a, b: C[6] + z * h * q + bend * q * q + (x * a + y * b) * W * ((1 - q) ** 1.25 + .035)
    G = np.concatenate([np.array([at(q, a, b) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]) for q in np.linspace(0, 1, 9)]); add("roofskin", (G, [K.grid_quads(9, 4, closed_v=True), np.array([[3, 2, 1, 0]])]), "wet", "roof")
    for a, b in (((1, 1), (-1, 1)), ((-1, 1), (-1, -1)), ((-1, -1), (1, -1)), ((1, -1), (1, 1))):
        for i in range(8):
            q = i / 8 * .86; p, s = at(q, *a), at(q, *b); p2, s2 = at(q + .15, *a), at(q + .15, *b); n = np.cross(s - p, p2 - p); n = n if n @ ((p + s) / 2 - at(q, 0, 0)) > 0 else -n; k = max(1, int(np.linalg.norm(s - p) / .085))
            for j in range(k):
                if g.random() < .88: t = (j + .5) / k; plank("roof", p * (1 - t) + s * t + unit(n) * .024, p2 * (1 - t) + s2 * t + unit(n) * .004, np.linalg.norm(s - p) / k * .93, .015, n, g.random() < .4)
    tip = at(1, 0, 0); add("point", tube([tip - z * .05, tip + z * .05 + bend * .1, tip + z * .16 + bend * .35], [.040, .034, .003], 10), "bronze", "roof"); add("point", K.ball(tip, .05, 14), "bronze", "roof")
    moss(B.tufts([at(q, a, b) + z * .02 for q, a, b in ((.05, .9, -.9), (.12, -.8, -.95), (.3, -.95, .2), (.02, -.95, .6), (.4, .3, -.95))], .06, 3), "roof", 60, seed=9)

    # ---- bells on their arms
    c6, c4, c3 = C[6], C[4], C[3]; hook = {k: np.array(v[0]) for k, v in S["BELLS"].items()}
    beam("roof", c6 + (-.12, 0, 0), c6 + (.34, -.02, -.10), .05); beam("st3", c4 + (-.1, .1, 0), c4 + (.10, -.52, .06), .042); beam("st3", c4 + (.02, -.12, -.26), c4 + (.08, -.40, .04), .03); beam("st2", c3 + (.1, .05, .05), c3 + (-.62, -.10, .10), .040); beam("st2", c3 + (-.16, 0, -.24), c3 + (-.46, -.07, .08), .028)
    for q, (k, (p, drop, r, tilt)) in enumerate(S["BELLS"].items()):
        p = np.array(p); top = p - (0, 0, drop); Hb = r * 1.55; add("chain", B.chain([p, top + (0, 0, .05 * r)], .085, .015), "iron", "hang" + k); M = move(top) @ rotx(tilt) @ roty(tilt * .6)
        add("bell" + k, B.bell(Hb, r, [((-38, -8, 20)[q], .12, .6)], [((60, 120, -70)[q], .55, .10)], h=r / (18 if fast else 30), seed=3 + q), "bronze", "bell" + k, M=M); add("clapper", B.clapper(Hb * 1.12, r * .21), "iron", "clap" + k, M=M @ move((0, 0, -.06 * Hb)))
        moss(B.tufts([xf(np.array([[.25 * r, .1 * r, 0]]), M)[0], xf(np.array([[-.2 * r, -.25 * r, -.02]]), M)[0]], r * .28, 3 + q), "bell" + k, 22, r * .16, 20 + q)
        a = np.random.default_rng(3 + q).uniform(0, 6.28, 6); lip = xf(np.stack([r * np.cos(a), r * np.sin(a), 0 * a - Hb], 1), M)
        for j, s in enumerate(lip):
            fl = .12 if math.hypot(s[0], s[1]) < .9 else 0; L = (s[2] - fl) * g.uniform(.4, .96); t = np.linspace(0, 1, 9); v = s - np.outer(t * L, (0, 0, 1)); v[:, :2] += g.normal(size=(9, 2)) * .003; add("streams", tube(v, .012 * g.uniform(.7, 1.2) * (1 - .5 * t) * (1 + .12 * np.sin(t * 23 + j)), 6), "water", "str" + k)
    s0 = np.array(S["J"]["drop1"][0]); lip = [(hook["A"][0] + S["BELLS"]["A"][2] * math.cos(a), hook["A"][1] + S["BELLS"]["A"][2] * math.sin(a), 1.0 + g.uniform(-.06, .06)) for a in np.arange(0, 6.2, .8)]
    for j, s in enumerate(lip): add("drops", K.ball(s, .020 * g.uniform(.7, 1.2), 7, (1, 1, 1.8)), "water", "drop%d" % (1 + j % 2))

    # ---- props, the chain that holds the head down, the pit
    beam("propA", (-1.62, .30, -.02), c3 + (-.10, .1, 0), .05); beam("propB", (-1.50, -.32, -.02), C[2] + (-.12, -.12, .05), .045); add("chain", B.chain([c6, (.30, .55, 1.0), (.62, .80, .16)], .12, .020), "iron", "stay")
    Rp, rim, n = S["PIT_R"], S["RIM"], 24
    for course in range(2):
        for i in range(n):
            a = 360 * (i + .5 * course) / n + g.uniform(-1.5, 1.5)
            if abs((a - 180 + 180) % 360 - 180) < 22 or (course and g.random() < .24): continue
            hh = rim * .55; add("rim", K.superbox((.18 * g.uniform(.85, 1.2), 2 * math.pi * Rp / n * .96, hh * g.uniform(.95, 1.15)), rotz(a) @ move((Rp + g.uniform(-.02, .02), 0, hh * (.5 + course))) @ rotx(g.uniform(-5, 5)) @ roty(g.uniform(-6, 6)), .35, 12), "stone", "rim")
    for i in range(18): a = g.uniform(-2.6, 2.6); q = Rp + g.uniform(.12, .26); add("rim", K.superbox((g.uniform(.06, .14), g.uniform(.05, .12), g.uniform(.05, .09)), move((q * math.cos(a), q * math.sin(a), .02)) @ rotz(g.uniform(0, 90)), .4, 8), "stone", "rim")
    for i in range(30):
        a = g.uniform(0, 2 * np.pi); q = Rp - g.uniform(.06, .15); b0 = np.array([q * math.cos(a), q * math.sin(a), .05]); L = g.uniform(.16, .36); d = g.normal(size=3) * .10; add("reeds", tube([b0, b0 + [d[0] * L, d[1] * L, L * .6], b0 + [d[0] * L * 3, d[1] * L * 3, L]], [.009, .007, .001], 5), "moss", "rim")
    a = np.arange(0, 2 * np.pi, .42) + g.uniform(-.15, .15, 15); c = np.stack([(Rp + .02) * np.cos(a), (Rp + .02) * np.sin(a), 0 * a + rim * 1.02], 1)[g.random(15) < .75]; moss(B.tufts(c, .08, 8), "rim", 170, .05, 30)
    low = S["LOW"]; rr = np.array([1, .8, .6, .4, .2, .03]); an = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    for part, up in (("dark", lambda r: 0 * r), ("glow", lambda r: .062 * (1 - r ** 2) - .062)):    # the glow is a shallow dome: as it rises, its bright part spreads from the middle
        V = np.stack([np.stack([(Rp - .03) * r * np.cos(an), (Rp - .03) * r * np.sin(an), low + up(r) + (0 if part == "dark" else .010) * K.lumps(np.stack([r * np.cos(an), r * np.sin(an), 0 * an], 1), 7, 3) * min(1, (1 - r) * 5)], 1) for r in rr]); add(part, (V.reshape(-1, 3), [K.grid_quads(6, 48, closed_v=True), np.arange(48)[None] + 240]), part, "water" if part == "dark" else "glow")
    off = -np.array(S["ORG_RIG"])
    for p in P.values(): p.V = [v + off for v in p.V]; p.object(R.arm)
    return R
