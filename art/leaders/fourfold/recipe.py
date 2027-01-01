"""The Fourfold from the model the owner chose: one skin with its own pictures (onepiece.py, weights.py -> $SRC), nothing added. Lighter and a little stronger in colour, because it is
seen from 105 m; the sword and the cracks in the burning arm glow. Dark plates take the army's first colour, gold edges the third; what belongs to the four gods keeps its own."""
import os
import numpy as np
from leader import K, Leader
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avatars"))
from kit import Nodes
from onepiece_bl import picture, skin, zone
SRC = os.environ.get("SRC") or os.path.join(os.environ["LEADER_OUT"], "src"); CULL = False


def surface():
    m, nt, b = K._new("fourfold"); N = Nodes(nt); at = N.attr; g = N.node("ShaderNodeGamma"); N.link(picture(nt, SRC, "base", True), g.inputs[0]); g.inputs[1].default_value = .84; h = N.node("ShaderNodeHueSaturation"); N.link(g.outputs[0], h.inputs["Color"]); h.inputs["Saturation"].default_value = 1.10; h.inputs["Value"].default_value = 1.18
    c = N.mix(at("z0"), h.outputs[0], N.mix(1.0, h.outputs[0], (1.65, 1.68, 1.75), "MULTIPLY")); N.link(c, b.inputs["Base Color"])      # plates: light enough to show an army's colour
    sep = N.node("ShaderNodeSeparateColor"); N.link(picture(nt, SRC, "orm", False), sep.inputs[0]); N.link(sep.outputs[1], b.inputs["Roughness"]); N.link(N.math("MULTIPLY", sep.outputs[2], N.math("SUBTRACT", .75, N.math("MULTIPLY", at("z0"), .35))), b.inputs["Metallic"])
    N.link(c, b.inputs["Emission Color"]); N.link(N.math("MULTIPLY", at("hot"), 1.7), b.inputs["Emission Strength"]); zone(N, (at("z0"), 0., at("z2")))
    n = N.node("ShaderNodeNormalMap"); n.uv_map = "UVMap"; N.link(picture(nt, SRC, "normal", False), n.inputs["Color"]); N.link(n.outputs[0], b.inputs["Normal"]); return m


def build(fast):
    R = Leader("fourfold"); z = np.load(SRC + "/mesh.npz"); q = np.load(SRC + "/weights.npz"); w = z["weld"]; P = np.zeros((w.max() + 1, 3)); P[w] = z["v"]
    F, part, m = w[z["f"]], np.load(SRC + "/parts.npy"), surface()
    for name, which, W in (("body", part != 3, q["w"]), ("cloth", part == 3, q["wc"])): skin(name, P, F[which], z["uv"][which], m, {str(b): W[:, i] for i, b in enumerate(q["names"])}, {k: q[k] for k in ("z0", "z2", "hot")}, R.arm)
    return R
