# The Last Toll, the Death Guard's avatar (draft C, "The Drowned Bell"). One unit = 6 m in the game (he is 2.0 high); faces -Y, his right (-X) holds the chain.
# pelvis > body (what is inside: hips, shoulders, arms, glow) > bell (hangs on its crown and swings a little), head (hood of moss).
# The chain has a bone for each link; links, clapper, pool and streams hang on the root and are placed by anim.py.
N_LINK, PITCH, CLAPPER = 8, .072, .60          # links, their pitch, length of the clapper
J = {"root": ((0, 0, 0), (0, -.2, 0)), "pelvis": ((0, .10, .90), (0, .10, 1.0)), "body": ((0, .10, .95), (0, -.08, 1.5)), "bell": ((0, -.14, 1.72), (0, -.19, 1.5)),
     "ember": ((0, 0, 1.13), (0, 0, 1.33)), "head": ((0, -.22, 1.62), (0, -.42, 1.72)), "beard": ((0, -.50, 1.52), (0, -.52, 1.20)),
     "streams": ((0, -.2, .55), (0, -.2, .35)), "drop1": ((0, -.2, .55), (0, -.2, .45)), "drop2": ((0, -.2, .55), (0, -.2, .45)), "pool": ((0, -.10, 0), (0, -.10, .1))}
PAR = {"root": None, "pelvis": "root", "body": "pelvis", "bell": "body", "ember": "body", "head": "body", "beard": "head", "streams": "root", "drop1": "root", "drop2": "root", "pool": "root"}
for s, k in (("R", -1), ("L", 1)):
    el = (-.90, 0, 1.06) if k < 0 else (.88, .06, .98); wr = (-.84, -.46, .46) if k < 0 else (.78, -.40, .34)
    J.update({"uarm" + s: ((k * .34, -.03, 1.40), el), "farm" + s: (el, wr), "hand" + s: (wr, (wr[0], wr[1] - .05, wr[2] - .16)), "fing" + s: ((wr[0], wr[1] - .05, wr[2] - .16), (wr[0], wr[1] - .08, wr[2] - .32)),
              "thigh" + s: ((k * .18, .12, .95), (k * .30, 0, .52)), "calf" + s: ((k * .30, 0, .52), (k * .28, .10, .12)), "foot" + s: ((k * .28, .10, .12), (k * .28, -.18, .02))})
    PAR.update({"uarm" + s: "body", "farm" + s: "uarm" + s, "hand" + s: "farm" + s, "fing" + s: "hand" + s, "thigh" + s: "pelvis", "calf" + s: "thigh" + s, "foot" + s: "calf" + s})


def _lay(path, step, n):
    """n + 1 points a step apart along a polyline (the last stretch goes straight on)"""
    out, i, at = [path[0]], 1, path[0]
    d = lambda a, b: sum((x - y) ** 2 for x, y in zip(a, b)) ** .5
    while len(out) <= n:
        left = step
        while i < len(path) - 1 and d(at, path[i]) < left: left -= d(at, path[i]); at = path[i]; i += 1
        t = left / max(d(at, path[i]), 1e-9); at = tuple(x + (y - x) * t for x, y in zip(at, path[i])); out.append(at)
    return out


GRIP = (-.84, -.50, .30)
CHAIN = _lay([GRIP, (-.94, -.42, .055), (-1.04, -.12, .055), (-1.2, .4, .055)], PITCH, N_LINK)
for i in range(N_LINK): J["link%d" % (i + 1)] = (CHAIN[i], CHAIN[i + 1]); PAR["link%d" % (i + 1)] = "root"
_d = (-.10, .985, .13); J["clapper"] = (CHAIN[-1], tuple(a + b * CLAPPER for a, b in zip(CHAIN[-1], _d))); PAR["clapper"] = "root"
ORG_RIG, K_RIG = [0, 0, 0], 1.0
