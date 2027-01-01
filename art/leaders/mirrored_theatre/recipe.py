"""The Mirrored Theatre from the model the owner chose (onepiece.py, cut.py, thin.py -> $SRC). The model's own pictures stay, lighter and stronger in colour; the glass is dulled, because a second,
bright copy of it stands inside the wall and comes through when the mirror is lit. Curtains and stage take the army's first colour, gold its trim (node ZONE). Added: only the pattern of light on the stage."""
import os, sys
import numpy as np
from leader import K, Leader
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "avatars"))
from kit import Nodes, sstep
from skin import near, picture, piece, zone
SRC = os.environ.get("SRC") or next(p for p in (os.path.join(os.environ["LEADER_OUT"], q) for q in ("src_thin", "src")) if os.path.isdir(p)); CULL = False
S = {}; exec(open(os.path.join(H, "skeleton.py")).read(), S); lin = lambda c: tuple((x / 255) ** 2.2 for x in c); COAT = {0: lin((168, 48, 138)), 2: lin((222, 184, 98))}        # the pack's own scheme, the cloth a little stronger


def surface(lit=False):
    m, nt, b = K._new("light" if lit else "theatre"); N = Nodes(nt); at = N.attr; P = N.rest(); g = N.node("ShaderNodeGamma"); N.link(picture(nt, SRC, "base", True), g.inputs[0]); g.inputs[1].default_value = .84; c = N.mix(1.0, g.outputs[0], (1.25, 1.25, 1.27), "MULTIPLY")
    lum = N.node("ShaderNodeRGBToBW"); N.link(c, lum.inputs[0]); L = lum.outputs[0]
    if lit:                                                                  # pearly light, every shard of its own colour; the cracks stay
        f = N.ramp(N.math("ADD", N.noise(P, 3.0, 2.0), N.math("MULTIPLY", L, .30)), [(.40, (1.0, .16, .60)), (.52, (1.0, .50, .84)), (.62, (.55, .36, 1.0)), (.74, (1.0, .72, .92))]); c = N.mix(1.0, f, N.ramp(L, [(.03, (.05,) * 3), (.10, (.26,) * 3), (.45, (.70,) * 3)]), "MULTIPLY")
        N.link(c, b.inputs["Base Color"]); N.link(c, b.inputs["Emission Color"]); K._set(b, rough=.35, metal=0.); b.inputs["Emission Strength"].default_value = .55; zone(N, (0., 0., 0.)); return m
    for k, top, lo, a in (("z0", 1.35, .034, .92), ("z2", 1.4, .16, .72)): c = N.mix(N.math("MULTIPLY", at(k), a), c, N.mix(1.0, COAT[int(k[1])], N.ramp(L, [(0., (.16,) * 3), (lo, (.80,) * 3), (lo * 2.8, (top,) * 3)]), "MULTIPLY"))
    glass = at("glass"); c = N.mix(glass, c, N.mix(1.0, c, (.20, .17, .26), "MULTIPLY")); c = N.mix(N.math("MULTIPLY", at("white"), .7), c, N.mix(1.0, c, (1.35, 1.30, 1.28), "MULTIPLY")); c = N.mix(at("dark"), c, N.mix(1.0, c, (1.55, 1.40, 1.60), "MULTIPLY")); c = N.mix(at("patch"), c, (.030, .022, .030)); c = N.mix(at("stage"), c, N.mix(1.0, c, (.34, .30, .36), "MULTIPLY"))
    sep = N.node("ShaderNodeSeparateColor"); N.link(picture(nt, SRC, "orm", False), sep.inputs[0]); N.link(N.math("SUBTRACT", sep.outputs[1], N.math("MULTIPLY", glass, .15)), b.inputs["Roughness"]); N.link(N.math("MULTIPLY", sep.outputs[2], .5), b.inputs["Metallic"]); N.link(c, b.inputs["Base Color"])
    N.link(N.mix(1.0, (1.0, .66, .30), N.ramp(at("lamp"), [(.2, (0, 0, 0)), (.7, (1, 1, 1))]), "MULTIPLY"), b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.4
    zone(N, (N.math("MULTIPLY", at("z0"), .85), 0., N.math("MULTIPLY", at("z2"), .55))); n = N.node("ShaderNodeNormalMap"); n.uv_map = "UVMap"; N.link(picture(nt, SRC, "normal", False), n.inputs["Color"]); N.link(n.outputs[0], b.inputs["Normal"]); return m


def pattern():
    """light on the stage: rays and rings about its middle"""
    m, nt, b = K._new("rays"); N = Nodes(nt); P = N.rest(); x = N.node("ShaderNodeSeparateXYZ"); N.link(P, x.inputs[0]); M = N.math; X, Y = M("SUBTRACT", x.outputs[0], S["MID"][0]), M("ADD", x.outputs[1], .20); r = M("SQRT", M("ADD", M("MULTIPLY", X, X), M("MULTIPLY", Y, Y))); a = M("ARCTAN2", Y, X)
    ray = M("POWER", M("ABSOLUTE", M("SINE", M("ADD", M("MULTIPLY", a, 6.0), M("MULTIPLY", r, 5.0)))), 2.0); ring = M("POWER", M("ABSOLUTE", M("SINE", M("MULTIPLY", r, 17.0))), 6.0); f = M("MAXIMUM", ray, ring); c = N.mix(f, (.42, .020, .26), N.mix(M("MULTIPLY", r, 1.3), (1.0, .86, .98), (.95, .16, .60)))
    N.link(c, b.inputs["Base Color"]); N.link(c, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .7; K._set(b, rough=.4, metal=0.); zone(N, (0., 0., 0.)); return m


def middle(V):
    """from a rim to the middle of the wall it belongs to"""
    V = V.copy(); sec = np.digitize(np.degrees(np.arctan2(V[:, 0] - S["MID"][0], V[:, 1] - S["MID"][1])), S["BORDER"])
    for i, (g, nn) in enumerate(S["GLASS"]): v = np.array(nn) / np.linalg.norm(nn); m = sec == i; V[m, :2] -= (((V[m, :2] - g) @ v) + .01)[:, None] * v
    return V


def build(fast):
    R = Leader("mirrored_theatre"); z = np.load(SRC + "/mesh.npz"); part = np.load(SRC + "/parts.npy"); w = z["weld"]; n = w.max() + 1; P = np.zeros((n, 3)); P[w] = z["v"]; F = w[z["f"]]; col, uv = z["col"], z["uv"]; mat, lit = surface(), surface(True)
    C = P[F].mean(1); Nr = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); Nr /= np.maximum(np.linalg.norm(Nr, axis=1), 1e-12)[:, None]; th = np.degrees(np.arctan2(C[:, 0] - S["MID"][0], C[:, 1] - S["MID"][1])); pane = np.zeros(len(F), bool)
    for i, ((x, y), nn) in enumerate(S["GLASS"]):
        for side, bone in ((1, "li%d" % i), (-1, "lb%d" % i)):
            v = np.array([*nn, 0.]) * side; v /= np.linalg.norm(v); m = (Nr @ v > .985) & (np.abs(th - S["A"][i]) < 11) & (C[:, 2] > .33) & (C[:, 2] < S["MASK"][i]); h = (C[m] - [x, y, 0]) @ v; q, e = np.histogram(h, np.linspace(-.06, .06, 121)); at = e[q.argmax()] + .0005; m[m] = np.abs(h - at) < .0025; pane |= m; V = P + v * .004
            piece(bone, V, F[m], uv[m], lit, {bone: 1.}, {}, R.arm, lambda q: q); print("PART pane", bone, m.sum(), "offset", round(float(at), 4))
    for k, name in enumerate(S["PIECES"]):
        at = part == k; f = F[at]; c, e, soft = near(f, col[at], n); c = np.stack([soft(q, 1) for q in c.T], 1); r, g, b = c.T; mx, mn = c.max(1), c.min(1); sat = (mx - mn) / np.maximum(mx, .02); ramp = lambda a, b_, v: sstep(a, b_, v); q = lambda a, r_: np.clip(soft(a, r_), 0, 1)
        gl = np.zeros(n); np.maximum.at(gl, f.ravel(), np.repeat(pane[at], 3).astype(float)); gold = ramp(.06, .13, r - b) * ramp(.03, .07, g - b) * ramp(.28, .40, sat) * ramp(.20, .32, mx) * (1 - gl); cloth = ramp(.08, .16, r - g) * ramp(.03, .08, b - g) * ramp(.40, .55, sat) * (1 - gl); white = ramp(.50, .62, mn) * ramp(.22, .14, sat) * (1 - gl); lamp = np.zeros(n); stage = np.zeros(n)
        if k == 0: lamp = ramp(.262, .272, P[:, 2]) * ramp(.5, .62, mx) * (P[:, 1] < -.25) * (np.abs(P[:, 0]) < 1.02); stage = (np.abs(P[:, 2] - S["STAGE"]) < .006) * (np.hypot(P[:, 0], P[:, 1] + .05) < 1.1) * ramp(.05, .0, g - b) * 1.; white = white * 0
        dark = ramp(.42, .25, mx) * (1 - cloth) * (1 - gl) * (1 - stage)
        piece(name, P, f, uv[at], mat, {name: 1.}, dict(z0=q(np.maximum(cloth, stage * .30), 2), z2=q(gold, 1), glass=gl, white=q(white, 1), dark=q(dark, 1), lamp=q(lamp, 1), stage=np.clip(stage, 0, 1), patch=np.zeros(n)), R.arm, None if name[:2] == "pi" else middle)
    p = K.Part("spot"); a = np.linspace(0, 2 * np.pi, 48, endpoint=False); G = np.concatenate([[[S["MID"][0], -.20, S["STAGE"] + .006]], np.stack([S["MID"][0] + .62 * np.cos(a), -.20 + .62 * np.sin(a), 0 * a + S["STAGE"] + .006], 1)]); p.add((G, [np.array([[0, 1 + i, 1 + (i + 1) % 48] for i in range(48)])]), pattern(), bone="spot"); p.object(R.arm); return R
