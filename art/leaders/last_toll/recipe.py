"""The Last Toll: a hollow giant inside a cracked bronze bell. Own design (docs/avatars-plan.md, draft C); shapes from art/avatars/parts.py."""
import math, os, sys
import numpy as np
from leader import K, Leader
from plates import chain_weights
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avatars"))
import parts as B
from kit import Nodes, cone, ellipsoid, frame, move, rotx, roty, rotz, smooth_path, tube, xf
KEEP = ("moss", "leaf")
H, R_ = 1.22, .55                                                       # the bell: height, radius at the mouth
M = move((0, -.14, 1.72)) @ rotx(13) @ roty(-4)


def slime(name, dark, bright, strength, scale=6.0, rough=.12):
    """Glowing water. The game multiplies its glow with the colour picture, so the colour is as bright as the light."""
    m, nt, b = K._new(name); N = Nodes(nt); P = N.rest(); n = N.node("ShaderNodeTexNoise")
    for k, v in (("Scale", scale), ("Detail", 4.0), ("Distortion", 2.2)): n.inputs[k].default_value = v
    N.link(P, n.inputs["Vector"]); f = K._o(n, "Factor", "Fac"); c = N.ramp(f, [(.36, dark), (.52, tuple((x + y) / 2 for x, y in zip(dark, bright))), (.66, bright)])
    N.link(c, b.inputs["Base Color"]); N.link(c, b.inputs["Emission Color"]); K._set(b, rough=rough, strength=strength); return m


def spikes(VF, n, length, w, seed=0, droop=.5, up=None):
    """Tufts that stand off a mesh of quads: closed three-sided spikes, seen from every side, four triangles each."""
    V, Fs = VF; Q = np.concatenate([f for f in Fs if f.shape[1] == 4]); r = np.random.default_rng(seed); A, B_, C, D = (V[Q[:, i]] for i in range(4)); Nn = np.cross(C - A, D - B_); ar = np.linalg.norm(Nn, axis=1)
    p = ar * (1 if up is None else np.clip(Nn[:, 2] / np.maximum(ar, 1e-12) + up, 0, 1)); q = r.choice(len(Q), n, p=p / p.sum()); N_ = Nn[q] / np.maximum(ar[q], 1e-12)[:, None]; at = (A[q] + C[q]) / 2 - N_ * w
    d = N_ + r.normal(size=(n, 3)) * .42 + np.array([0, 0, -droop]); d /= np.linalg.norm(d, axis=1)[:, None]; s = np.cross(d, r.normal(size=(n, 3))); s /= np.linalg.norm(s, axis=1)[:, None]; t = np.cross(d, s)
    L = length * r.uniform(.5, 1.3, (n, 1)); ww = w * r.uniform(.7, 1.3, (n, 1)); tip = at + d * L + np.array([0, 0, -1]) * L * droop * .35
    P = np.stack([at + s * ww, at - s * ww * .5 + t * ww * .87, at - s * ww * .5 - t * ww * .87, tip], 1).reshape(-1, 3); i = np.arange(n)[:, None] * 4
    return P, [np.concatenate([i + [0, 1, 3], i + [1, 2, 3], i + [2, 0, 3], i + [2, 1, 0]])]


def build(fast):
    R = Leader("last_toll"); m = B.mats(); m["hide"] = B.root("hide2", (.175, .145, .088)); m["root"] = B.root("root2", (.16, .125, .08)); B.RNG.bit_generator.state = B.START; P = {}
    m["ember"] = slime("ember", (.10, .42, .02), (.60, 1.0, .16), 6.0, 7.0); m["pool"] = slime("pool", (.006, .030, .005), (.075, .30, .022), .30, 5.0, .55); m["water"] = slime("water", (.10, .32, .035), (.30, .75, .11), .9, 9.0)
    def add(part, VF, mat, **kw): P.setdefault(part, K.Part(part)).add(VF, m[mat], **kw); return VF
    def mossy(part, VF, bone, n, length=.055, up=None, M=None, seed=0):
        if M is not None: VF = (xf(VF[0], M), VF[1])
        add("moss_" + part, VF, "moss", bone=bone); add("leaf_" + part, spikes(VF, n, length, .011, seed, up=up), "moss", bone=bone)
    around = lambda s0, s1, turns, a0: xf(np.stack([(r := np.interp(s := s0 + (s1 - s0) * np.linspace(0, 1, 70), B.BELL_S, B.BELL_R) * R_ * 1.05 + .014) * np.sin(a := math.radians(a0) + 2 * np.pi * turns * np.linspace(0, 1, 70)), -r * np.cos(a), -s * H], 1), M)

    # the bell with its glow, its chains and the moss on its crown
    add("bell", B.bell(H, R_, [(-20, .24, .80), (75, .12, .45), (170, .16, .6)], [(-88, .27, .29), (88, .27, .29), (-40, .66, .10), (52, .78, .09)], h=R_ / (24 if fast else 40), seed=9), "bronze", bone="bell", M=M)
    V, Fs = K.ball((0, 0, -.50 * H), .40 * R_, 16, (1, 1, .75 * H / R_)); V = V + (K.lumps(V, 14 / R_, 9) * .10 * R_)[:, None] * (V - V.mean(0)) / R_; add("ember", (V, Fs), "ember", bone="ember", M=M)
    for s0, s1, t, a in ((.36, .58, 1.05, 30), (.80, .70, 1.05, 60)): add("bellchain", B.chain(around(s0, s1, t, a), .145, .024), "iron", bone="bell")
    c = [xf(np.array([[.20 * math.cos(a) * q, .24 * math.sin(a) * q, .03 - .05 * q]]), M)[0] for a in np.arange(0, 6.2, .7) for q in (.6, 1.15)]
    mossy("crown", B.tufts(c, .085, 4), "bell", 420, up=.6); add("vines", B.tendrils([np.array(q) - (0, 0, .03) for q in c for _ in range(2)], .55, .014, 5, .10), "root", bone="bell")
    a = np.linspace(0, 6.28, 27)[:-1]; rim = xf(np.stack([R_ * np.cos(a), R_ * np.sin(a), 0 * a - H], 1), M)
    add("vines", B.tendrils(rim[::2] * [.93, .93, 1], .28, .016, 6, .10), "root", bone="bell")

    # water: threads from the rim, two showers of drops that fall by turns, the pool under him
    g = np.random.default_rng(4)
    for i, s in enumerate(rim):
        L = s[2] * g.uniform(.30, .95); t = np.linspace(0, 1, 9); q = s - np.outer(t * L, (0, 0, 1)); q[:, :2] += g.normal(size=(9, 2)) * .003
        if i % 2 == 0 or g.random() < .5: add("streams", tube(q, .017 * g.uniform(.6, 1.2) * (1 - .6 * t) * (1 + .3 * np.sin(t * 23 + i)), 6), "water", bone="streams")
        add("drops", K.ball(s - (0, 0, g.uniform(.0, .10)), .021 * g.uniform(.7, 1.2), 7, (1, 1, 1.8)), "water", bone="drop%d" % (1 + i % 2))
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False); q = 1 + .16 * np.sin(2 * a + 1) + .10 * np.sin(5 * a + 4) + .05 * np.sin(9 * a); rings = [(1.0, -.02), (.985, .008), (.93, .020), (.62, .024), (.30, .026), (.03, .026)]
    G = np.stack([np.stack([.74 * k * q * np.cos(a), -.10 + .74 * k * q * np.sin(a), 0 * a + z], 1) for k, z in rings]); add("pool", (G.reshape(-1, 3), [K.grid_quads(len(rings), 48, closed_v=True), np.arange(48)[None] + 48 * (len(rings) - 1)]), "pool", bone="pool")

    # hood: nothing in it
    hm = move((0, -.42, 1.70)) @ rotx(20); hd, void, brow = B.hood(1.08, 7); mossy("hood", hd, "head", 560, .06, M=hm, seed=7); add("void", void, "void", bone="head", M=hm)
    V, Fs = B.tendrils(np.repeat(xf(brow, hm), 1, 0), .42, .015, 7, .10); add("beard", (V, Fs), "root", weights={"beard": (t := K.sstep(1.58, 1.42, V[:, 2])), "head": 1 - t})
    b = np.stack([np.linspace(-.15, .15, 9) * 1.08, np.full(9, .05), np.full(9, -.2)], 1); add("beard", B.tendrils(xf(b, hm), .35, .015, 8, .15), "root", bone="head")

    # limbs of twisted roots; the shoulder runs on into the bell with the body
    for s, k in (("R", -1), ("L", 1)):
        J = {b: np.array(R.J[b + s][0]) for b in ("uarm", "farm", "hand", "thigh", "calf", "foot")}; el, wr = J["farm"], J["hand"]
        V, Fs = B.roots([(k * .12, -.04, 1.34), (k * .36, -.04, 1.43), (k * .62, -.04, 1.38), el, (el + wr) / 2 + (k * .02, .10, 0), wr], [.09, .105, .105, .08, .09, .055], 6, 1.4, seed=5 + k, n=26 if fast else 34)
        w = chain_weights(R, ["uarm" + s, "farm" + s, "hand" + s], V, .30); t = K.sstep(.24, .42, V[:, 0] * k); w["uarm" + s] = w["uarm" + s] * t; w["body"] = 1 - t; tot = sum(w.values()); add("arm" + s, (V, Fs), "hide", weights={b: x / tot for b, x in w.items()})
        grip = s == "R"; V, Fs = B.hand(move(wr) @ rotx(4 if grip else 14), 1.2, 1.35 if grip else .45, 3); f = np.clip((wr[2] - .10 - V[:, 2]) / .06, 0, 1); add("hand" + s, (V, Fs), "hide", weights={"fing" + s: f, "hand" + s: 1 - f})
        mossy("arm" + s, B.tufts([(k * .60, -.03, 1.48), (k * .72, 0, 1.32)], .085, 8 + k), "uarm" + s, 110, .05, seed=k + 3)
        add("vines_arm" + s, B.tendrils([el + (g.uniform(-.06, .06), g.uniform(-.06, .06), 0) for _ in range(6)], .40, .014, 9 + k, .16), "root", bone="uarm" + s)
        V, Fs = B.roots([J["thigh"], J["calf"], (k * .28, .11, .28), J["foot"]], [.13, .12, .09, .08], 6, .9, seed=11 + k, n=22 if fast else 28); add("leg" + s, (V, Fs), "hide", weights=chain_weights(R, ["thigh" + s, "calf" + s, "foot" + s], V, .35))
        r = np.random.default_rng(3 + k); at = J["foot"] - (0, 0, .02)
        for i in range(5):
            a = math.radians(-90 + (i - 2) * 38 + r.uniform(-8, 8)); L = (.31 if i else .24) * r.uniform(.85, 1.15); d = np.array([math.cos(a), math.sin(a), 0])
            add("foot" + s, tube(smooth_path([at, at + d * L * .4 + [0, 0, -.01], at + d * L * .75 + [0, 0, -at[2] * .62], at + d * L * 1.1 + [0, 0, -at[2] + .014]], 12), np.linspace(.068, .010, 12), 7), "hide", bone="foot" + s)

    # his weapon: the clapper of his own bell on its chain, one bone a link
    from skeleton import N_LINK, PITCH, CLAPPER
    a = np.linspace(0, 2 * np.pi, 13); l = PITCH / .72; loop = np.stack([np.cos(a) * l * .32, 0 * a, np.sin(a) * l * .5 + np.sign(np.sin(a)) * l * .06], 1)
    for i in range(N_LINK):
        p, q = (np.array(x) for x in R.J["link%d" % (i + 1)]); add("chain", tube(xf(loop, frame((p + q) / 2, q - p, (.3, .8, .2)) @ rotz(90 * (i % 2))), .0165, 7, caps=False), "iron", bone="link%d" % (i + 1))
    p, q = (np.array(x) for x in R.J["clapper"]); add("clapper", B.clapper(CLAPPER, .15), "bronze", bone="clapper", M=frame(p, p - q))
    for p in P.values(): p.object(R.arm)
    return R
