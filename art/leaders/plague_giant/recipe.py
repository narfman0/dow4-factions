"""The Last Toll's body from the print kit (KIT = folder with body.npz of body.py and weap.npz of weapons.py): sores, slime, rust and torn skin on top of the sculpt.

What the sculpt lacks is made here: boils and craters (moved vertices), entrails, teeth, slime, the bells (art/avatars/parts.py), a rusty shoulder plate and chain in army colours.
Vertex attributes carry the zones into one flesh material. ZONE nodes in the materials say how much of the army colours a place takes (bake.py -> zone.png -> .paint)."""
import math, os, sys
import numpy as np
from leader import K, Leader
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avatars"))
import parts as B
from kit import Nodes, frame, move, rotx, roty, rotz, smooth_path, tube, xf, sstep, unit
from mathutils.bvhtree import BVHTree
from skeleton import lay, S, X0, Y0, u, PALM, HUB, FAN, N_LINK, HORN, BELL_H, BELL_R, BELL_TOP
KIT = os.environ.get("KIT") or os.path.expanduser("~/.cache/dow4-build/leaders/guo/kit")
CULL = False
SLIME = (.16, .34, .03); GLOW = (.24, .66, .055)
U = lambda P: (np.asarray(P, float) - (X0, Y0, 0)) * S
KM = lambda P: np.asarray(P, float) / S + (X0, Y0, 0)


# ------------------------------------------------------------------------------------------------ materials
def zone(N, prim, sec=0., trim=0.):
    """marks how much of the three army colours this material takes; prim may be a socket"""
    n = N.node("ShaderNodeCombineColor"); n.name = "ZONE"
    for i, v in enumerate((prim, sec, trim)):
        if hasattr(v, "links"): N.link(v, n.inputs[i])
        else: n.inputs[i].default_value = v


def flesh():
    m, nt, b = K._new("flesh"); N = Nodes(nt); P = N.rest(); at = N.attr; mk = lambda f, a, c: N.ramp(f, [(a, (0, 0, 0)), (c, (1, 1, 1))])
    big, mid, fine = N.noise(P, 3.2, 4.0, .6), N.noise(P, 13.0, 5.0, .62), N.noise(P, 60.0, 4.0, .6)
    back = N.mix(mk(mid, .32, .68), (.060, .078, .030), (.150, .165, .066)); belly = N.mix(mk(mid, .30, .70), (.240, .225, .105), (.440, .400, .215))
    c = N.mix(at("pale"), back, belly); c = N.mix(N.math("MULTIPLY", mk(big, .50, .66), .55), c, (.190, .085, .090))                     # flushed, bruised patches
    c = N.mix(N.math("MULTIPLY", mk(N.noise(P, 5.1, 3.0), .60, .70), .55), c, (.075, .040, .085))
    vein = N.node("ShaderNodeTexNoise"); [setattr(vein.inputs[k], "default_value", v) for k, v in (("Scale", 6.5), ("Detail", 3.0), ("Distortion", 1.6))]; N.link(P, vein.inputs["Vector"])
    v = N.ramp(K._o(vein, "Factor", "Fac"), [(.478, (0, 0, 0)), (.5, (1, 1, 1)), (.522, (0, 0, 0))]); c = N.mix(N.math("MULTIPLY", N.math("MULTIPLY", v, at("pale")), .42), c, (.10, .06, .10))
    c = N.mix(N.math("MULTIPLY", at("hollow"), .85), c, (.030, .022, .014)); c = N.mix(N.math("MULTIPLY", at("ridge"), .55), c, (.56, .52, .29))
    c = N.mix(at("sore"), c, N.mix(fine, (.30, .035, .028), (.16, .015, .022))); c = N.mix(at("pus"), c, N.mix(fine, (.55, .47, .10), (.74, .70, .30)))
    raw = N.mix(at("hollow"), N.mix(mk(mid, .35, .65), (.36, .055, .050), (.50, .20, .15)), (.055, .006, .012)); c = N.mix(at("raw"), c, raw)
    c = N.mix(at("horn"), c, N.mix(at("tip"), N.mix(mk(N.noise(P, 24.0, 5.0), .3, .7), (.050, .036, .022), (.160, .120, .070)), (.60, .54, .38))); c = N.mix(at("slime"), c, N.mix(fine, SLIME, (.36, .56, .06)))
    g = N.math("MULTIPLY", at("glow"), N.math("ADD", .55, N.math("MULTIPLY", mk(mid, .3, .7), .6))); c = N.mix(N.math("MULTIPLY", at("glow"), 1.0, True), c, GLOW)
    N.link(c, b.inputs["Base Color"]); K._set(b, emit=GLOW); N.link(N.math("MULTIPLY", g, 1.5), b.inputs["Emission Strength"])
    wet = N.math("MAXIMUM", N.math("MAXIMUM", at("slime"), N.math("MULTIPLY", at("raw"), .8)), at("pus")); N.link(N.math("SUBTRACT", N.math("ADD", .52, N.math("MULTIPLY", mid, .2)), N.math("MULTIPLY", wet, .36)), b.inputs["Roughness"])
    N.link(N.bump(N.math("ADD", N.math("MULTIPLY", mid, 1.0), N.math("MULTIPLY", fine, .55)), .55, .012), b.inputs["Normal"])
    # the hide takes a part of the first army colour, more on the back than on the belly, none where he is open
    f = N.math("MULTIPLY", N.math("SUBTRACT", .40, N.math("MULTIPLY", at("pale"), .26)), N.math("SUBTRACT", 1.0, at("open"), True)); zone(N, N.math("MULTIPLY", f, N.math("ADD", .55, mk(mid, .3, .7)))); return m


def rust(name="rust", dark=(.085, .070, .060)):
    m, nt, b = K._new(name); N = Nodes(nt); P = N.rest(); r = B._mask(N, N.noise(P, 9.0, 6.0, .72), .36, .58); f = N.noise(P, 48.0, 4.0, .7)
    c = N.mix(r, dark, N.mix(f, (.20, .062, .016), (.36, .135, .035))); N.link(N.grime(N.edges(c, .5, 1.8), .6, distance=.05), b.inputs["Base Color"])
    N.link(N.math("SUBTRACT", .85, N.math("MULTIPLY", r, .8)), b.inputs["Metallic"]); N.link(N.math("ADD", .42, N.math("MULTIPLY", r, .4)), b.inputs["Roughness"]); N.link(N.bump(f, .6, .015), b.inputs["Normal"]); return m


def painted(name, col, slot):
    """army colour on rusty iron, chipped"""
    m, nt, b = K._new(name); N = Nodes(nt); P = N.rest(); chip = N.ramp(N.math("ADD", N.noise(P, 11.0, 6.0, .75), N.math("MULTIPLY", N.noise(P, 60.0, 3.0), .10)), [(.50, (1, 1, 1)), (.56, (0, 0, 0))])
    iron = N.mix(N.noise(P, 30.0, 4.0), (.10, .042, .016), (.26, .10, .030)); shade = N.ramp(N.noise(P, 5.0, 4.0), [(.3, (.62, .62, .62)), (.7, (1, 1, 1))])
    c = N.mix(chip, iron, N.mix(1.0, col, shade, "MULTIPLY")); N.link(N.grime(c, .55, distance=.06), b.inputs["Base Color"])
    N.link(N.math("SUBTRACT", .75, N.math("MULTIPLY", chip, .45)), b.inputs["Metallic"]); N.link(N.math("SUBTRACT", .78, N.math("MULTIPLY", chip, .30)), b.inputs["Roughness"]); N.link(N.bump(chip, .5, .010), b.inputs["Normal"])
    q = N.math("MULTIPLY", chip, .85); zone(N, *[q if i == slot else 0. for i in range(3)]); return m


def bone():
    m, nt, b = K._new("bone"); N = Nodes(nt); P = N.rest(); c = N.mix(N.noise(P, 16.0, 5.0, .65), (.17, .125, .060), (.62, .54, .36)); N.link(N.grime(N.edges(c, .5, 1.4), 1.0, dirt=(.030, .034, .008), distance=.05), b.inputs["Base Color"]); K._set(b, rough=.62)
    N.link(N.bump(N.noise(P, 60.0, 4.0), .5, .010), b.inputs["Normal"]); return m


def goo(name, dark, bright, strength, scale=7.0, rough=.12):
    m, nt, b = K._new(name); N = Nodes(nt); P = N.rest(); f = N.noise(P, scale, 4.0, .6); c = N.ramp(f, [(.34, dark), (.52, tuple((x + y) / 2 for x, y in zip(dark, bright))), (.68, bright)])
    N.link(c, b.inputs["Base Color"]); N.link(c, b.inputs["Emission Color"]); K._set(b, rough=rough, strength=strength); return m


def innards():
    m, nt, b = K._new("innards"); N = Nodes(nt); P = N.rest(); c = N.mix(N.noise(P, 14.0, 4.0), (.30, .050, .045), (.62, .27, .20)); c = N.mix(B._mask(N, N.noise(P, 6.0, 3.0), .55, .66), c, (.26, .20, .10))
    N.link(N.grime(c, 1.0, dirt=(.040, .004, .008), distance=.06), b.inputs["Base Color"]); K._set(b, rough=.20); N.link(N.bump(N.noise(P, 26.0, 3.0), .5, .02), b.inputs["Normal"]); return m


# ------------------------------------------------------------------------------------------------ the sculpt and what grows on it
class Body:
    def __init__(self, fast):
        z = np.load(os.path.join(KIT, "body.npz")); self.P, self.Q, self.N = z["v"].astype(float), z["q"], dict(zip(z["names"].tolist(), z["w"].T.astype(float))); self.e = np.unique(np.sort(np.concatenate([self.Q[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0); n = len(self.P); self.deg = np.maximum(np.bincount(self.e.ravel(), minlength=n), 1)
        self.n = K.vertex_normals(self.P, self.Q); self.tree(); self.A = {}

    def tree(self): self.T = BVHTree.FromPolygons(self.P.tolist(), self.Q.tolist())
    def mean(self, x):
        a, b = self.e.T; f = lambda y: (np.bincount(a, y[b], len(y)) + np.bincount(b, y[a], len(y))) / self.deg
        return f(x) if x.ndim == 1 else np.stack([f(c) for c in x.T], 1)
    def soft(self, x, k):
        for _ in range(k): x = self.mean(x)
        return x
    def hit(self, p, d):
        """first point of the skin on the way from p along d, its normal and nearest vertex"""
        h = self.T.ray_cast(p, unit(d)); assert h[0] is not None, (p, d); return np.array(h[0]), np.array(h[1]), self.Q[h[2]][0]


def sores(b, fast):
    """boils, clusters of small ones, open craters: (middle, radius, kind). Not on face, hands, soles, in the wound"""
    P = b.P; r = np.random.default_rng(12); a = b.A; free = (a["raw_"] < .05) & (b.N["head"] < .3) & (b.N["neck"] < .75) & (P[:, 2] > 60) & (b.N["handR"] + b.N["handL"] < .2) & ~((P[:, 1] < -250) & (P[:, 2] > 395) & (np.abs(P[:, 0] + 8) < 75))
    free &= ~(np.linalg.norm(P - (160, -195, 418), axis=1) < 74); at = np.nonzero(free)[0]; w = 1 + 1.6 * (P[at, 2] > 330) + 1.0 * (b.n[at, 2] > .3); out = []
    for kind, num, lo, hi, gap in (("boil", 11, 15, 27, 2.6), ("crater", 11, 11, 21, 2.6), ("boil", 20, 7, 12, 1.8), ("small", 90, 3, 6.5, 1.25)):
        for i in r.choice(at, num * 6, p=w / w.sum()):
            if num == 0: break
            q = r.uniform(lo, hi); c = P[i]
            if all(np.linalg.norm(c - o) > gap * (q * .55 + s * .75) for o, s, _ in out): out.append((c, q, kind)); num -= 1
    for c, q, kind in [o for o in out if o[2] == "boil" and o[1] > 16]:                          # small ones round the big ones
        for _ in range(6):
            i = at[np.argmin(np.linalg.norm(P[at] - (c + unit(r.normal(size=3)) * q * r.uniform(1.15, 1.6)), axis=1))]; out.append((P[i], r.uniform(4, 7.5), "small"))
    return out


def grow(b, fast):
    P, n, A = b.P, b.n, b.A; x, y, z = P.T; H = 588.; dx = np.abs(x + 10)
    raw = lambda k: ((b.soft(P, k) - P) * n).sum(1); near, wide = raw(6), raw(60)
    A["hollow"] = np.clip(sstep(.20, 1.5, near) * .95 + sstep(1.2, 7.0, wide) * .8, 0, 1); A["ridge"] = sstep(.4, 2.4, -near) * .8
    jag = K.lumps(P, .10, 3) * 5 + K.lumps(P, .31, 4) * 3
    # the open belly: under a curved lip from hip to hip; the split over the spine; the mouth
    top = 131 + 44 * (np.minimum(dx, 130) / 124) ** 1.6; bot = 44 + 131 * (np.minimum(dx, 130) / 124) ** .9; front = sstep(-255, -290, y)
    gut = sstep(-3, 4, top - z + jag * .5) * sstep(-4, 5, z - bot + jag) * sstep(130, 120, dx) * front; lip = front * sstep(142, 126, dx) * np.maximum(np.exp(-((z - top - 5 - jag * .5) / 6) ** 2), np.exp(-((z - bot + 5 + jag) / 9) ** 2))
    q = np.sqrt(((x + 19) / 24) ** 2 + ((y + 162) / 48) ** 2); gash = sstep(1.12, .86, q + jag * .012) * sstep(380, 400, z); rim = sstep(1.55, 1.1, q + jag * .02) * sstep(380, 400, z)
    face = (y < -330) & (z > 385) & (z < 480); mx = np.clip((x + 8) / 46, -1.1, 1.1); m0 = 419 + 28 * mx ** 2; mouth = face * sstep(1.05, .95, np.abs(mx)) * sstep(-7, -1, z - m0 + 10) * sstep(9, 3, z - m0 - 2)
    A["raw_"] = np.maximum(np.maximum(gut, rim), sstep(110, 60, np.linalg.norm((P - (-8, -390, 430)) * (1, 1, 1.2), axis=1))); A["raw"] = np.clip(np.maximum.reduce([gut, gash, mouth * .9]) + .75 * np.maximum(lip, rim * (1 - gash)), 0, 1)
    d = -5.0 * gut * A["hollow"] - 3.0 * gash * A["hollow"] + 3.5 * lip
    d += (K.lumps(P, .055, 1) * 2.6 + K.lumps(P, .14, 2) * 1.1) * (1 - np.maximum(A["raw_"], sstep(.2, .6, b.N["handR"] + b.N["handL"] + b.N["head"])) * .9)     # nothing on him is even; hides the mirrored half
    sore, pus, hole, glow = np.zeros(len(P)), np.zeros(len(P)), np.zeros(len(P)), np.zeros(len(P)); spots = sores(b, fast); drip = []; r_ = np.random.default_rng(3)
    for c, r, kind in spots:
        i = np.nonzero(np.abs(P - c).max(1) < r * 2.4)[0]; i = i[(n[i] @ n[np.argmin(np.linalg.norm(P - c, axis=1))]) > -.2]; t = np.linalg.norm(P[i] - c, axis=1) / r * (1 + .30 * K.lumps(P[i], 1.6 / r, 7) + .10 * K.lumps(P[i], .5, 8)); hot = r_.uniform(.35, 1)
        ring = np.exp(-((t - 1.05) / .32) ** 2)
        if kind == "crater": d[i] += r * (.22 * ring - .42 * sstep(.95, .45, t)); hole[i] = np.maximum(hole[i], sstep(.95, .55, t)); glow[i] = np.maximum(glow[i], sstep(.55, .15, t) * hot); sore[i] = np.maximum(sore[i], sstep(1.6, 1.0, t) * .9); drip.append((c, r))
        else: d[i] = np.where(t < 1, d[i] * .4 + r * (.62 if kind == "boil" else .50) * np.sqrt(np.clip(1 - t * t, 0, 1)), d[i]); sore[i] = np.maximum(sore[i], sstep(1.6, .8, t) * .75 * hot); pus[i] = np.maximum(pus[i], sstep(.62, .25, t) * hot)
    A["sore"], A["pus"] = sore * (1 - gut), pus; A["raw"] = np.maximum(A["raw"], hole)
    socket = np.maximum(*[sstep(21, 11, np.hypot(x - ex, (z - 467) * 1.1)) for ex in (-26, 14)]) * face; A["hollow"] = np.maximum(A["hollow"], socket); A["hollow"] = np.maximum(A["hollow"], mouth * .9); d -= 4 * socket
    A["horn"] = sstep(.6, .8, b.N["head"]) * sstep(48, 66, np.abs(x + 6)) ; tip = np.maximum(sstep(150, 212, np.abs(x + 6)), sstep(530, 556, z) * (np.abs(x + 6) < 120)); A["tip"] = tip
    # slime runs down from everything that is open: noise drawn out along the fall
    s = np.zeros(len(P)); f = np.sin(x * .55 + K.lumps(P * (1, 1, .12), .10, 9) * 3) * .5 + .5; f2 = np.sin(x * .21 + y * .17 + 2) * .5 + .5; run = sstep(.45, .8, f * .65 + f2 * .45)
    s = np.maximum(s, front * sstep(118, 100, dx) * sstep(0, 14, bot - z) * sstep(95 + 40 * f2, 20, bot - z) * run)
    s = np.maximum(s, (y < -300) * sstep(44, 30, np.abs(x + 8)) * sstep(405, 392, z) * sstep(300 + 60 * f2, 380, z) * run); s = np.maximum(s, (z > 260) * sstep(26, 16, np.abs(x + 19 + 6 * np.sin(z * .05))) * sstep(-140, -112, y) * sstep(300 + 70 * f2, 440, z) * run)
    for c, r in drip:
        h = c[2] - z; side = np.hypot(x - c[0], (y - c[1]) * .7); s = np.maximum(s, sstep(r * .75, r * .35, side) * sstep(-2, r * .5, h) * sstep(r * 5.5, r * 2, h) * sstep(.25, .6, f))
    s *= 1 - np.maximum(gut, gash); A["slime"] = b.soft(s, 2); d += 2.2 * A["slime"]
    A["glow"] = np.clip(np.maximum.reduce([gut * sstep(.35, .8, A["hollow"]), gash * sstep(.35, .8, A["hollow"]), glow, 0 * mouth]), 0, 1); A["glow"] = b.soft(A["glow"], 1)
    up = b.soft(n, 30); A["pale"] = np.clip(sstep(.35, -.55, up[:, 1]) * sstep(-.2, .15, 1 - np.abs(up[:, 2])) * (1 - .75 * sstep(.25, .75, up[:, 2])) + K.lumps(P, .035, 5) * .14, 0, 1) * (1 - .55 * sstep(.4, .8, sum(b.N[k + q] for k in ("uarm", "farm") for q in "RL"))); A["pale"] = np.maximum(A["pale"], .55 * sstep(.3, .7, b.N["head"] + b.N["handR"] + b.N["handL"]))
    A["open"] = np.clip(np.maximum.reduce([A["raw"], A["sore"], A["pus"], A["slime"], A["horn"], A["glow"]]), 0, 1); del A["raw_"]
    b.P = P + n * d[:, None]; b.P[:, 2] = np.where(P[:, 2] < 4, P[:, 2], np.maximum(b.P[:, 2], 1)); b.n = K.vertex_normals(b.P, b.Q); b.tree(); return spots


def weights(b, i):
    """bone weights of the skin vertices i"""
    P, N = b.P[i], b.N; w = {}
    def put(k, v): w[k] = w.get(k, 0) + v
    for k in ("chest", "head", "uarmR", "farmR", "uarmL", "farmL"): put(k, N[k][i])
    put("spine", N["belly_"][i]); y, z = P[:, 1], P[:, 2]
    nk = N["neck"][i]; j = sstep(-318, -345, y) * sstep(470, 452, z + 14 * ((P[:, 0] + 8) / 46) ** 2 * 0); put("jaw", nk * j); put("neck", nk * (1 - j))
    low = N["low_"][i] + N["foot_x"][i] + N["thigh_x"][i]; hang = sstep(-215, -320, y) * sstep(262, 205, z) ; put("gut", low * hang); put("pelvis", low * (1 - hang) * sstep(300, 230, z)); put("spine", low * (1 - hang) * sstep(230, 300, z))
    for s, k in (("R", -1), ("L", 1)):
        pm, f, inn, up = PALM[s]; el, wr = [np.array(q) for q in (KM(R.J["farm" + s][0]), KM(R.J["hand" + s][0]))]; t = (P - wr) @ np.array(f); h = N["hand" + s][i]; fg = sstep(54, 74, t); put("fing" + s, h * fg); put("hand" + s, h * (1 - fg))
        th = N["thigh" + s][i]; cf = sstep(112, 74, z); put("calf" + s, th * cf); put("thigh" + s, th * (1 - cf)); put("foot" + s, N["foot" + s][i])
    t = sum(w.values()); return {k: v / t for k, v in w.items()}


def build(fast):
    global R
    R = Leader("plague_giant"); g = np.random.default_rng(5); b = Body(fast); spots = grow(b, fast); print("PART sores:", len(spots))
    m = dict(flesh=flesh(), rust=rust(), iron=rust("iron", (.13, .12, .11)), bone=bone(), innards=innards(), bronze=B.bronze(), wood=B.timber("haft", (.115, .075, .040)), paint=painted("paint", (.187, .231, .148), 0), rim=painted("rim", (.40, .38, .34), 2),
             slime=goo("slime", (.07, .17, .012), (.27, .52, .045), .28), glow=goo("glow", (.10, .42, .02), (.45, .95, .10), 2.6, 30.0), void=K.flat("void", (.012, .004, .004), .4)); Q = {}
    def add(part, VF, mat, **kw): Q.setdefault(part, K.Part(part)).add(VF, m[mat], **kw); return VF
    at = lambda name: np.array(R.J[name][0]); near = lambda P: np.array([b.Q[b.T.find_nearest(p)[2]][0] for p in KM(P).tolist()])
    skin = lambda P: weights(b, near(P))
    def rigid(P0):      # one set of weights for a hard thing that lies on the skin at P0
        w = skin(np.atleast_2d(P0)); return lambda n: {k: np.full(n, float(v.mean())) for k, v in w.items() if v.mean() > .02}

    add("body", (U(b.P), [b.Q]), "flesh", weights=weights(b, np.arange(len(b.P))), attrs=b.A)

    # face: eyes deep in their holes, teeth of the lower jaw, tongue
    for x, z in ((-26, 466), (14, 467)): h = b.hit((x, -520, z), (0, 1, 0))[0]; add("face", K.ball(U(h + (0, 1.5, 0)), 4.6 * S, 12), "glow", bone="head")
    for i, x in enumerate(np.linspace(-44, 30, 9)):
        q = (x + 8) / 46; zt = 414 + 27 * q * q; h = b.hit((x, -520, zt - 6), (0, 1, 0))[0]; L = g.uniform(13, 21) * (1.25 if i in (1, 7) else 1); a = U(h + (0, 9, 2)); add("face", tube([a, a + np.array([q * .004, .000, .55 * L * S]), a + np.array([q * .010, .006, L * S])], [.0155, .012, .002], 7), "bone", bone="jaw")
    for i, x in enumerate(np.linspace(-34, 20, 6)): h = b.hit((x, -520, 436 + 20 * ((x + 8) / 46) ** 2), (0, 1, 0))[0]; a = U(h + (0, 5, 0)); L = g.uniform(8, 15); add("face", tube([a, a + (0, -.004, -.5 * L * S), a + (0, .002, -L * S)], [.012, .009, .002], 6), "bone", bone="head")
    h = b.hit((-8, -520, 402), (0, 1, 0))[0]; t = smooth_path([U(h + (0, 26, 20)), U(h + (0, 4, 18)), U(h + (2, -9, 6)), U(h + (5, -11, -20)), U(h + (12, -9, -44))], 16); V, F = tube(t, np.interp(np.linspace(0, 1, 16), [0, .3, .8, 1], [.036, .040, .030, .008]), 12, squash=.45, up=(0, -1, .3)); add("tongue", (V, F), "innards", bone="jaw")

    # what hangs out of the belly: loops on the skin, sagging more the longer they are; threads of slime
    for i, (x0, x1, z0, z1, sag, r) in enumerate(((-84, -20, 116, 96, 70, 7.6), (-34, 40, 92, 98, 66, 8.6), (18, 82, 100, 122, 50, 7.2), (-62, 20, 104, 92, 36, 6.6), (46, 96, 114, 134, 34, 6.4))):
        t = np.linspace(0, 1, 26); X = x0 + (x1 - x0) * t; Z = z0 + (z1 - z0) * t - sag * 4 * t * (1 - t) + 3 * np.sin(t * 17 + i); sk = np.array([b.hit((a, -560, max(c, 34)), (0, 1, 0))[0][1] for a, c in zip(X, Z)]); y = np.min([sk] + [np.r_[sk[j:], [sk[-1]] * j] for j in (1, 2, 3)] + [np.r_[[sk[0]] * j, sk[:-j]] for j in (1, 2, 3)], axis=0)
        y = y - r * .55 * np.sin(np.pi * np.clip(t, 0, 1)) ** .5 + r * 1.3 * (np.abs(t - .5) > .46); P = U(np.stack([X, y, np.maximum(Z, 13)], 1)); V, F = tube(smooth_path(P, 40), r * S * (1 + .10 * np.sin(np.linspace(0, 23 + 5 * i, 40) + i) + .08 * np.sin(np.linspace(0, 61, 40))), 10); w = K.sstep(.42, .20, V[:, 2]); add("guts", (V, F), "innards", weights={"guts": w, "gut": 1 - w})
    dx = g.uniform(-100, 100, 15); ps = [b.hit((-10 + a, -560, 44 + 131 * (abs(a) / 124) ** .9 + 3), (0, 1, 0))[0] + (0, -2, 0) for a in dx]; add("strands", B.tendrils([U(p) for p in ps], .20, .011, 5, .05), "slime", bone="guts")
    ps = [b.hit((a, -520, 398 + 26 * ((a + 8) / 46) ** 2), (0, 1, 0))[0] + (0, -2, 0) for a in (-40, -27, -12, 4, 17, 27)]; add("strands", B.tendrils([U(p) for p in ps], .22, .010, 6, .05), "slime", bone="jaw")

    # flail: handle, ring, links and skulls of the kit, the chains shorter and heavier than there
    z = np.load(os.path.join(KIT, "weap.npz")); vs, fs, sz = z["v"].astype(float), z["f"], z["sizes"]; ov, of = np.cumsum(np.r_[0, sz[:, 0]]), np.cumsum(np.r_[0, sz[:, 1]]); obj = [(vs[ov[i]:ov[i + 1]], fs[of[i]:of[i + 1]] - ov[i]) for i in range(len(sz))]; mid = [(v.min(0) + v.max(0)) / 2 for v, _ in obj]
    pick = lambda c, half: [i for i in range(1, len(obj)) if (np.abs(mid[i] - c) < half).all()]
    palm, f, inn, up = [np.array(q) for q in PALM["R"]]; k = .33 * S; top = [i for i in range(1, len(obj)) if mid[i][2] > 1640]; M = np.eye(4); M[:3, :3] = np.stack([-f, -inn, up], 1) * k; hub = np.array([-1448., -66., 1702.]); M[:3, 3] = U(HUB) - M[:3, :3] @ hub
    for i in top: add("haft", obj[i], "wood" if sz[i][0] == 138 else "rust", bone="haft", M=M)
    for a in (.25, .5, .75): c = U(palm) + inn * S * (a - .5) * 90; add("haft", K.hoop(c, inn, .0335, .0065, 16, 6), "rust", bone="haft")
    TL = np.array([lay(e) for e in np.eye(3)]).T; hung = lambda V: (V - U(HUB)) @ TL.T + U(HUB)                  # what hangs straight down from the hub, laid slanting
    T = np.eye(4); T[:3, :3] *= .40 * S; ringc = np.array([-1448., -8., 1405.]); T[:3, 3] = U(HUB) - (0, 0, 40 * S) - T[:3, :3] @ ringc
    for i in range(1, len(obj)):
        if sz[i][0] == 64: add("ring", (hung(xf(obj[i][0], T)), obj[i][1]), "rust", bone="ring")
    V, F = B.chain([U(HUB) - (0, 0, 2 * S), U(HUB) - (0, 0, 30 * S)], .075, .013); add("ring", (hung(V), F), "iron", bone="ring")
    skull = [i for i in range(1, len(obj)) if sz[i][0] == 530 and abs(mid[i][0] + 1448) < 30][0]; cap = [i for i in range(1, len(obj)) if sz[i][0] == 120 and abs(mid[i][0] + 1448) < 30][0]
    link = min((i for i in range(1, len(obj)) if sz[i][0] == 48 and abs(mid[i][0] + 1448) < 12), key=lambda i: abs(mid[i][2] - 760)); spk = [i for i in pick(mid[link], (62, 62, 74)) if sz[i][0] == 5]; flat = np.ptp(obj[link][0], 0)[0] > np.ptp(obj[link][0], 0)[1]
    for a in range(3):
        for i in range(N_LINK):
            p, q = (np.array(x) for x in R.J["c%d%d" % (a, i)]); L = np.linalg.norm(q - p); W = np.eye(4); W[:3, :3] = (TL @ rotz(90 * (i % 2) + 20 * a)[:3, :3]) * (L * 1.50 / np.ptp(obj[link][0], 0)[2]); W[:3, 3] = (p + q) / 2 - W[:3, :3] @ mid[link]
            for j in [link] + spk: add("chain", obj[j], "iron" if j == link else "rust", bone="c%d%d" % (a, i), M=W)
        p, q = (np.array(x) for x in R.J["skull%d" % a]); W = np.eye(4); s_ = .40 * S * (1.12 if a == 1 else 1); W[:3, :3] = TL @ rotz((-28, 0, 28)[a])[:3, :3] * s_; c = mid[cap] + (0, 0, np.ptp(obj[cap][0], 0)[2] / 2); W[:3, 3] = p - W[:3, :3] @ c
        V, F = obj[skull]; add("skulls", (V, F), "bone", bone="skull%d" % a, M=W); add("skulls", obj[cap], "rust", bone="skull%d" % a, M=W)
        for x in (-1, 1): lo = V.min(0); e = np.array([mid[skull][0] + x * 40, lo[1] + 40, lo[2] + 150]); add("skulls", K.ball(xf(e[None], W)[0], .024, 8), "glow", bone="skull%d" % a)

    # the bell in his left hand, two on the horns
    p = at("bell"); BM = move(p - (0, 0, BELL_TOP)) @ rotz(18); add("bell", B.bell(BELL_H, BELL_R, [(-25, .22, .62), (150, .10, .4)], [(60, .55, .10)], h=BELL_R / (22 if fast else 34), seed=4), "bronze", bone="bell", M=BM)
    a = np.linspace(-.35, np.pi + .35, 18); add("bell", tube(p - (0, 0, .055) + np.stack([np.cos(a) * .085 * 1.0, np.cos(a) * .03, np.sin(a) * .075], 1), .020, 9), "rust", bone="bell"); add("clap", B.clapper(BELL_H * .93, .060), "rust", bone="clap", M=move(p - (0, 0, BELL_TOP + .05)))
    V, F = K.lathe([(BELL_R * 1.03, -BELL_H * .955), (BELL_R * 1.085, -BELL_H * .965), (BELL_R * 1.085, -BELL_H * .995), (BELL_R * 1.03, -BELL_H * 1.005)], 40, caps=False); add("bellrim", (V, F), "rim", bone="bell", M=BM)
    for s in "RL":
        p = at("hbell" + s); hw = .028 + .034; add("hornbells", K.hoop(p + (0, 0, .040), (1, 0, 0), .052, .011, 16, 6), "rust", bone="head"); add("hornbells", B.chain([p - (0, 0, .002), p - (0, 0, .085)], .058, .010), "iron", bone="hbell" + s); add("hornbells", B.bell(.165, .085, [(30, .2, .5)], (), h=.085 / 13, seed=8, thick=.17), "bronze", bone="hbell" + s, M=move(p - (0, 0, .075)))

    # a rusty chain round neck and shoulders, and the shoulder plate it holds, in the army's colours
    ring = [((a, -600, 338 + 62 * (a / 100) ** 2), (0, 1, 0)) for a in (-92, -62, -31, 0, 31, 62, 92)] + [((112, a, 700), (0, 0, -1)) for a in (-262, -215, -165)] + [((a, 200, 446 - 16 * (1 - (a / 90) ** 2)), (0, -1, 0)) for a in (84, 42, 0, -42, -84)] + [((-118, a, 700), (0, 0, -1)) for a in (-165, -215, -262)]
    pts = []
    for o, d_ in ring: h, nn, _ = b.hit(o, d_); pts.append(h + nn * 5)
    path = smooth_path(U(np.array(pts)), 160, closed=True); q = np.array([(lambda h: np.array(h[0]) + np.array(h[1]) * 6)(b.T.find_nearest(p)) for p in KM(path).tolist()]); path = K.resample(U(q), 60, closed=False); V, F = B.chain(np.concatenate([path, path[:1]]), .098, .0155); add("neckchain", (V, F), "rust", weights=skin(V))
    c = np.array([163, -197, 432]); ax = unit((.62, -.08, .78)); fr = frame((0, 0, 0), ax, (0, -1, 0))
    t = np.linspace(0, 1, 9); prof = np.stack([np.sin(t * 1.25) * 76, np.cos(t * 1.25) * 66 - 66], 1) * S; V, F = lathe2(prof, 34, .011, g); w = rigid(U(c + ax * 0)); o = np.eye(4); o[:3, :3] = fr[:3, :3] @ np.diag([1.12, .92, 1.0]); hh = b.T.ray_cast(c + ax * 200, -ax)[0]; o[:3, 3] = U(np.array(hh) + ax * 9); w = lambda n: {"uarmL": np.full(n, .5), "chest": np.full(n, .5)}
    add("plate", (V, F), "paint", weights=w(len(V)), M=o); rr = np.sin(1.25) * 76 * S; zz = (np.cos(1.25) * 66 - 66) * S; V, F = K.hoop((0, 0, zz), (0, 0, 1), rr, .017, 44, 8); add("platerim", (V, F), "rim", weights=w(len(V)), M=o); V, F = K.hoop((0, 0, -.030), (0, 0, 1), .118, .010, 30, 6); add("platerim", (V, F), "rim", weights=w(len(V)), M=o)
    for a in np.arange(8) * np.pi / 4: V, F = K.ball((np.cos(a) * rr * .86, np.sin(a) * rr * .86, zz + .052), .014, 8); add("platerim", (V, F), "rust", weights=w(len(V)), M=o)
    V, F = tube([(0, 0, -.01), (0, 0, .05), (.01, 0, .12)], [.040, .030, .004], 8); add("platerim", (V, F), "rust", weights=w(len(V)), M=o)
    # iron staples that no longer hold the split over his spine
    for i, y in enumerate((-196, -170, -146, -126)):
        xs = np.linspace(-34, 34, 9); pp = np.array([(lambda h: h[0] + h[1] * (5 if abs(x) < 30 else -4))(b.hit((-19 + x, y + 5 * (x > 0), 700), (0, 0, -1))) for x in xs]); V, F = tube(smooth_path(U(pp), 14), .0095, 6); add("staples", (V, F), "rust", weights=skin(V))
    for p in Q.values(): p.object(R.arm)
    return R


def lathe2(prof, n, t, g):
    """a dented shell of even thickness round Z"""
    pr = np.asarray(prof); d = np.gradient(pr, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1); V, F = K.lathe(np.concatenate([pr + nn * 0, (pr - nn * t)[::-1]]), n, caps=False); r = np.hypot(V[:, 0], V[:, 1]); V[:, 2] += K.lumps(V[:, :2] @ np.eye(2, 3), 26, 3) * .012 * sstep(0, .1, r); return V, F
