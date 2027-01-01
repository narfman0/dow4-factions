"""The Final Encore from the model the owner chose: everything comes from it (onepiece.py, cut.py, weights.py -> $SRC), nothing is added. The model's own pictures stay, made lighter and stronger
in colour, because the dancer is seen from 105 m: cloth and hair in the army's first colour, the pink plates in its second, gold edges in its trim; the mirrors get a pearly sheen
instead of the grey of a true mirror. Point attributes z0 z1 z2 say how much of the three army colours a place takes (node ZONE, bake.py -> zone.png -> .paint)."""
import os, sys
import numpy as np
from leader import K, Leader
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avatars"))
from kit import Nodes, sstep
from skin import near, picture, piece, zone
SRC = os.environ.get("SRC") or next(p for p in (os.path.join(os.environ["LEADER_OUT"], q) for q in ("src_thin", "src")) if os.path.isdir(p)); CULL = False      # thin.py
lin = lambda c: tuple((x / 255) ** 2.2 for x in c)
COAT = [lin(c) for c in ((150, 52, 128), (243, 123, 182), (222, 184, 98))]        # the pack's own scheme, first in schemes.json


def surface():
    m, nt, b = K._new("dancer"); N = Nodes(nt); at = N.attr; P = N.rest(); g = N.node("ShaderNodeGamma"); N.link(picture(nt, SRC, "base", True), g.inputs[0]); g.inputs[1].default_value = .84; c = N.mix(1.0, g.outputs[0], (1.25, 1.25, 1.27), "MULTIPLY")
    lum = N.node("ShaderNodeRGBToBW"); N.link(c, lum.inputs[0]); L = lum.outputs[0]
    for k, top, lo in (("z0", 1.55, .035), ("z1", 1.25, .09), ("z2", 1.35, .22)):       # a coat of the army's colour that keeps light and dark of the picture
        i = int(k[1]); c = N.mix(N.math("MULTIPLY", at(k), (.92, .80, .70)[i]), c, N.mix(1.0, COAT[i], N.ramp(L, [(0., (.16,) * 3), (lo, (.85,) * 3), (lo * 2.6, (top,) * 3)]), "MULTIPLY"))
    pearl = N.ramp(N.math("ADD", N.noise(P, 2.6, 2.0), N.math("MULTIPLY", N.noise(P, 16.0, 2.0), .22)), [(.38, (1.0, .55, .86)), (.52, (.95, .92, 1.0)), (.64, (.55, .78, 1.0)), (.76, (.86, .62, 1.0))]); glass = at("glass")
    c = N.mix(N.math("MULTIPLY", glass, .9), c, N.mix(1.0, pearl, N.ramp(L, [(0., (.12,) * 3), (.10, (.50,) * 3), (.45, (1.05,) * 3)]), "MULTIPLY")); c = N.mix(N.math("MULTIPLY", at("white"), .6), c, N.mix(1.0, c, (1.3, 1.27, 1.24), "MULTIPLY"))
    c = N.mix(at("patch"), c, (.085, .016, .065))                                 # where something was sawn off: dark cloth
    sep = N.node("ShaderNodeSeparateColor"); N.link(picture(nt, SRC, "orm", False), sep.inputs[0]); N.link(N.math("ADD", N.math("MULTIPLY", sep.outputs[1], .75), N.math("MULTIPLY", N.math("SUBTRACT", 1.0, glass), .16)), b.inputs["Roughness"])
    N.link(N.math("MULTIPLY", sep.outputs[2], N.math("SUBTRACT", .6, N.math("MULTIPLY", glass, .45))), b.inputs["Metallic"]); N.link(c, b.inputs["Base Color"]); N.link(c, b.inputs["Emission Color"]); N.link(N.math("MULTIPLY", glass, .22), b.inputs["Emission Strength"])
    zone(N, (N.math("MULTIPLY", at("z0"), .9), N.math("MULTIPLY", at("z1"), .8), N.math("MULTIPLY", at("z2"), .6)))
    n = N.node("ShaderNodeNormalMap"); n.uv_map = "UVMap"; N.link(picture(nt, SRC, "normal", False), n.inputs["Color"]); N.link(n.outputs[0], b.inputs["Normal"]); return m


def build(fast):
    R = Leader("final_encore"); z = np.load(SRC + "/mesh.npz"); part = np.load(SRC + "/parts.npy"); wz = np.load(SRC + "/weights.npz"); w = z["weld"]; n = w.max() + 1; P = np.zeros((n, 3)); P[w] = z["v"]; F = w[z["f"]]; names = [str(b) for b in wz["names"]]; mat = surface()
    for k, name in enumerate(("body", "fan", "train", "apron", "mask")):
        f = F[part == k]; c, e, soft = near(f, z["col"][part == k], n); c = np.stack([soft(q, 2) for q in c.T], 1); r, g, b = c.T; mx = c.max(1); mn = c.min(1); sat = (mx - mn) / np.maximum(mx, .02); ramp = lambda a, b_, v: sstep(a, b_, v)
        white = ramp(.55, .68, mn) * ramp(.22, .12, sat); gold = ramp(.05, .12, r - b) * ramp(.02, .06, g - b) * ramp(.28, .40, sat) * ramp(.20, .30, mx); pink = ramp(.07, .13, r - g) * ramp(.0, .05, b - g) * ramp(.34, .46, sat) * ramp(.13, .22, r) * (1 - gold); violet = ramp(.06, .12, b - g) * ramp(-.10, -.02, b - r) * ramp(.10, .17, b) * (1 - pink)
        if k == 0: claw = sum(wz["w"][0][:, names.index(b_ + s_)] for b_ in ("claw", "jaw") for s_ in "RL"); pink = np.maximum(soft(pink, 3) * 1.25, ramp(.35, .7, claw) * (1 - gold) * (1 - white) * (.35 + .5 * ramp(.10, .24, mx)))      # both claws are the army's second colour: the largest plates he has
        if k in (2, 3): violet = np.maximum(violet, (1 - gold) * .9); pink = pink * 0
        elif k == 1: violet = pink = np.zeros(n)
        glass = (1 - gold) * ramp(.16, .26, mx) * ramp(.42, .30, sat) if k == 1 else np.zeros(n)
        q = lambda a, r_: np.clip(soft(a, r_), 0, 1)
        W = {nm: wz["w"][k][:, i] for i, nm in enumerate(names)}; piece(name, P, f, z["uv"][part == k], mat, W, dict(z0=q(violet, 2), z1=q(pink, 2), z2=q(gold, 1), glass=q(glass, 2), white=q(white, 1) * (k != 1), patch=np.zeros(n)), R.arm)
        print("PART", name, "shares", {nm: round(float(a[np.unique(f)].mean()), 2) for nm, a in (("violet", violet), ("pink", pink), ("gold", gold), ("glass", glass), ("white", white))})
    return R
