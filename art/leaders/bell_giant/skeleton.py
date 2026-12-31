# The Last Toll, the body the owner chose: a bloated giant, a bell hung in his open belly, a bell on a chain in his right fist (generated with Tripo from our own description).
# One unit = 6 m in the game, he is 2.0 high, faces -Y, his right is -X. Places are read off the model in its own pose (grid pictures, cuts through the limbs).
# root > pelvis > spine > chest > neck > head; gutR gutL = the two halves of the belly beside the wound, guts = the slime under it, moss = the shoulders' hanging growth is not rigged.
# bbell and bclap hang in the wound; two chains a* (front of the fist) and b* (back of it) hold fbell with fclap. What hangs is worked out in anim.py.
import math
J = {"root": ((0, 0, 0), (0, -.2, 0)), "pelvis": ((0, .10, .82), (0, .10, 1.0)), "spine": ((0, .10, 1.02), (0, .10, 1.30)), "chest": ((0, .10, 1.32), (0, .06, 1.62)),
     "neck": ((0, -.01, 1.64), (0, -.07, 1.72)), "head": ((0, -.07, 1.72), (0, -.14, 1.93)),
     "gutR": ((-.10, .02, 1.12), (-.28, -.28, .92)), "gutL": ((.10, .02, 1.12), (.28, -.28, .92)), "guts": ((0, -.30, .72), (0, -.32, .48)),
     "bbell": ((0, -.205, 1.225), (0, -.24, .86)), "bclap": ((0, -.235, 1.08), (.004, -.30, .76))}
PAR = {"root": None, "pelvis": "root", "spine": "pelvis", "chest": "spine", "neck": "chest", "head": "neck", "gutR": "spine", "gutL": "spine", "guts": "pelvis", "bbell": "spine", "bclap": "bbell"}
for s, k in (("R", -1), ("L", 1)):
    J.update({"uarm" + s: ((k * .45, .09, 1.54), (k * .67, .09, 1.27)), "farm" + s: ((k * .67, .09, 1.27), (k * .82, -.04, 1.03)), "hand" + s: ((k * .82, -.04, 1.03), (k * .835, -.09, .90)), "fing" + s: ((k * .835, -.09, .90), (k * .865, -.11, .73)),
              "thigh" + s: ((k * .25, .06, .82), (k * .40, .03, .47)), "calf" + s: ((k * .40, .03, .47), (k * .46, .13, .15)), "foot" + s: ((k * .46, .13, .15), (k * .50, -.18, .03))})
    PAR.update({"uarm" + s: "chest", "farm" + s: "uarm" + s, "hand" + s: "farm" + s, "fing" + s: "hand" + s, "thigh" + s: "pelvis", "calf" + s: "thigh" + s, "foot" + s: "calf" + s})
J["thumbL"] = ((.745, -.06, .96), (.715, -.13, .80)); PAR["thumbL"] = "handL"
# the chain: from both ends of the grip in his fist to the crown of the bell; at rest the links lie as gravity has them (a sagging line)
GRIP = {"a": (-.835, -.288, .865), "b": (-.800, .030, .835)}; CROWN = (-.836, -.232, .548); LINKS = {"a": 5, "b": 6}
def sag(p, q, L, n):
    """n + 1 points of a line of length L from p to q, hanging"""
    d = [b - a for a, b in zip(p, q)]; pts = lambda h: [[a + c * t - (0, 0, h * 4 * t * (1 - t))[i] for i, (a, c) in enumerate(zip(p, d))] for t in [j / n for j in range(n + 1)]]; lo, hi = 0., 1.
    for _ in range(40):
        m = (lo + hi) / 2; P = pts(m); l = sum(math.dist(a, b) for a, b in zip(P, P[1:])); lo, hi = (m, hi) if l < L else (lo, m)
    return pts(lo)
LEN = {"a": .345, "b": .435}                                                      # length of each chain
CH = {c: sag(GRIP[c], CROWN, LEN[c], LINKS[c]) for c in "ab"}
for c in "ab":
    for i in range(LINKS[c]): J["%s%d" % (c, i)] = (tuple(CH[c][i]), tuple(CH[c][i + 1])); PAR["%s%d" % (c, i)] = "root"
J["fbell"] = (CROWN, (-.826, -.33, .20)); PAR["fbell"] = "root"; J["fclap"] = ((-.830, -.27, .42), (-.826, -.335, .158)); PAR["fclap"] = "fbell"
ORG_RIG, K_RIG = [0, 0, 0], 1.0
