"""The Unblinking from the Tripo model: body, staff and splinters apart (onepiece.py, cut.py, weights.py -> $SRC). The model's own pictures stay its colours, lighter and stronger, because they are
judged from 105 m; eye, crystal and splinters glow. Point attributes z0 z1 z2 say how much of the army's first, second and trim colour a place takes: wings, robe, gold (node ZONE, bake.py)."""
import importlib.util, os, sys
import numpy as np
from leader import K, Leader
H = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("SRC", os.path.join(os.environ["LEADER_OUT"], "src")); sys.path.insert(0, os.path.join(H, "..", "bell_giant"))      # (its skeleton.py is asked for by its recipe)
sp = importlib.util.spec_from_file_location("bell_giant", os.path.join(H, "..", "bell_giant", "recipe.py")); T = importlib.util.module_from_spec(sp); sys.modules.pop("skeleton", None); sp.loader.exec_module(T); piece, picture, zone = T.piece, T.picture, T.zone
from kit import Nodes, sstep
SRC = os.environ["SRC"]; CULL = False


def surface(name, kind="body"):
    m, nt, b = K._new(name); N = Nodes(nt); at = N.attr; g = N.node("ShaderNodeGamma"); N.link(picture(nt, "base", True), g.inputs[0]); g.inputs[1].default_value = .74
    hs = N.node("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.12; N.link(g.outputs[0], hs.inputs["Color"]); c = N.mix(1.0, hs.outputs[0], (1.22, 1.22, 1.22), "MULTIPLY"); sep = N.node("ShaderNodeSeparateColor"); N.link(picture(nt, "orm", False), sep.inputs[0]); rough, metal = sep.outputs[1], sep.outputs[2]
    if kind == "body":
        c = N.mix(at("wing"), c, N.mix(1.0, c, (1.15, 1.32, 1.42), "MULTIPLY")); c = N.mix(N.math("MULTIPLY", at("z2"), .6), c, N.mix(1.0, c, (1.35, 1.18, .85), "MULTIPLY")); c = N.mix(at("patch"), c, (.020, .030, .065)); zone(N, (at("z0"), at("z1"), at("z2"))); glow = at("glow")
    elif kind == "staff": zone(N, (0., 0., at("z2"))); glow = at("glow")
    else: glow = 1.0; zone(N, (0., 0., 0.))
    N.link(c, b.inputs["Base Color"]); N.link(N.math("MAXIMUM", rough, .42), b.inputs["Roughness"]); N.link(N.math("MULTIPLY", metal, .6), b.inputs["Metallic"])
    N.link(N.mix(glow, (0, 0, 0), N.mix(1.0, c, (.9, 1.35, 1.6), "MULTIPLY")), b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.6 if kind == "splinter" else 2.2
    n = N.node("ShaderNodeNormalMap"); n.uv_map = "UVMap"; N.link(picture(nt, "normal", False), n.inputs["Color"]); N.link(n.outputs[0], b.inputs["Normal"]); return m


def build(fast):
    R = Leader("unblinking"); z = np.load(SRC + "/mesh.npz"); part = np.load(SRC + "/parts.npy"); wz = np.load(SRC + "/weights.npz"); w = z["weld"]; n = w.max() + 1; P = np.zeros((n, 3)); P[w] = z["v"]; F = w[z["f"]]; uv, col = z["uv"], z["col"]; T.P_ALL = P; x, y, zz = P.T
    c, k = np.zeros((n, 3)), np.zeros(n); [np.add.at(c, F[:, i], col) for i in range(3)]; [np.add.at(k, F[:, i], 1) for i in range(3)]; c /= np.maximum(k, 1)[:, None]
    e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); dg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)
    def soft(a, r):
        for _ in range(r): a = (np.bincount(e[:, 0], a[e[:, 1]], n) + np.bincount(e[:, 1], a[e[:, 0]], n)) / dg
        return a
    W = {str(b): wz["w"][:, i] for i, b in enumerate(wz["names"])}; some = lambda *q: sum(v for b, v in W.items() if b.startswith(q)); wing = np.clip(some("wing"), 0, 1); hand = np.clip(some("uarm", "farm", "hand", "fing", "thumb", "sh", "foot", "neck", "head", "thigh"), 0, 1)
    cs = np.stack([soft(q, 3) for q in c.T], 1); r, g, b = cs.T; mx = cs.max(1); warm = r / np.maximum(b, .01); sat = (mx - cs.min(1)) / np.maximum(mx, .02)
    gold = sstep(1.35, 1.75, warm) * sstep(.10, .20, mx) * sstep(.30, .42, sat); cream = sstep(.42, .55, mx) * sstep(.42, .30, sat); navy = sstep(1.0, .80, warm) * (1 - cream)
    z0 = soft(np.clip(wing * (1 - gold), 0, 1), 4) * .62; z1 = soft(np.clip(navy * (1 - wing) * (1 - hand), 0, 1), 5) * .75; z2 = soft(np.clip(gold * (1 - wing), 0, 1), 3) * .8
    eye = sstep(.040, .032, np.hypot(x - .107, zz - 1.731)) * (y < -.37) * sstep(.40, .55, b) * sstep(.9, .6, warm); body, staff, spl = surface("sorcerer"), surface("staff", "staff"), surface("splinter", "splinter"); of = lambda k: part == k
    print("PART shares", [round(float(q[np.unique(F[of(0)])].mean()), 3) for q in (z0, z1, z2)], "eye", int((eye > .5).sum()))
    piece("body", P, F[of(0)], uv[of(0)], body, W, dict(wing=wing, z0=z0, z1=z1, z2=z2, glow=eye, patch=np.zeros(n)), R.arm)
    cry = (np.abs(x + .648) < .056) & (zz > 1.648) & (zz < 1.856) & (b > r * 1.1); piece("blade_staff", P, F[of(1)], uv[of(1)], staff, {"staff": 1.}, dict(z2=gold * .8, glow=cry * 1.), R.arm)
    for k, q in ((2, "ring1"), (3, "ring2")): piece("star_" + q, P, F[of(k)], uv[of(k)], spl, {q: 1.}, {}, R.arm)
    return R
