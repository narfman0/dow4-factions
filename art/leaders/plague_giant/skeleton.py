# The Last Toll, second body: a plague giant from a print kit (credit: README.md). One unit = 6 m in the game, he is 2.0 high, faces -Y, his right (-X) swings the flail.
# Places are read off the kit in its own millimetres (body.py) and turned into units here: u() for a point, S for a length.
# root > pelvis > spine > chest > neck > head; jaw on the neck (the skull lifts off it), gut = the hanging belly, guts = what hangs out of it.
# Flail (ring, three chains of four links, three skulls), hand bell and the two bells on the horns hang on ropes that anim.py works out.
S, X0, Y0 = .0034, -10., -190.
def u(x, y, z): return ((x - X0) * S, (y - Y0) * S, z * S)
N_LINK, PITCH, SKULL = 4, 34 * S, 94 * S                                       # links of a chain, their length, a skull
J = {"root": ((0, 0, 0), (0, -.2, 0)), "pelvis": (u(-10, -165, 178), u(-10, -165, 235)), "spine": (u(-10, -190, 238), u(-6, -188, 330)), "chest": (u(-4, -188, 335), u(-5, -205, 440)),
     "neck": (u(-6, -215, 462), u(-6, -240, 492)), "head": (u(-6, -235, 489), u(-6, -330, 510)), "jaw": (u(-6, -285, 462), u(-6, -390, 440)),
     "gut": (u(-10, -210, 232), u(-10, -330, 120)), "guts": (u(-10, -390, 118), u(-10, -400, 40))}
PAR = {"root": None, "pelvis": "root", "spine": "pelvis", "chest": "spine", "neck": "chest", "head": "neck", "jaw": "neck", "gut": "spine", "guts": "gut"}
ARMS = {"R": ((-150, -185, 412), (-228, -205, 345), (-260, -290, 300)), "L": ((139, -202, 396), (217, -223, 333), (252, -317, 289))}
def _hand(s):
    """palm: middle, way out of the wrist, way to the thumb side (inwards), way up through the back of the hand; in kit millimetres"""
    el, wr = ARMS[s][1:]; f = [b - a for a, b in zip(el, wr)]; n = sum(x * x for x in f) ** .5; f = [x / n for x in f]; k = -1 if s == "R" else 1
    lat = (f[1], -f[0], 0); n = (lat[0] ** 2 + lat[1] ** 2) ** .5; lat = [x / n for x in lat]; up = (lat[1] * f[2] - lat[2] * f[1], lat[2] * f[0] - lat[0] * f[2], lat[0] * f[1] - lat[1] * f[0])
    inn = lat if lat[0] * k < 0 else [-x for x in lat]
    off = -22 if s == "R" else 4; dn = -37 if s == "R" else -44
    return [w + 66 * a + off * b + dn * c for w, a, b, c in zip(wr, f, lat, up)], f, inn, up
for s, k in (("R", -1), ("L", 1)):
    sh, el, wr = ARMS[s]; palm, f, inn, up = _hand(s); kn = [w + 58 * a - 6 * b for w, a, b in zip(wr, f, up)]; tip = [w + 112 * a - 30 * b for w, a, b in zip(wr, f, up)]
    m = (lambda x: x) if k < 0 else (lambda x: 2 * X0 - x)                    # the left leg is the right one, mirrored
    J.update({"uarm" + s: (u(*sh), u(*el)), "farm" + s: (u(*el), u(*wr)), "hand" + s: (u(*wr), u(*kn)), "fing" + s: (u(*kn), u(*tip)),
              "thigh" + s: (u(m(-100), -165, 165), u(m(-138), -200, 100)), "calf" + s: (u(m(-138), -200, 100), u(m(-140), -110, 42)), "foot" + s: (u(m(-140), -110, 42), u(m(-145), -190, 10))})
    PAR.update({"uarm" + s: "chest", "farm" + s: "uarm" + s, "hand" + s: "farm" + s, "fing" + s: "hand" + s, "thigh" + s: "pelvis", "calf" + s: "thigh" + s, "foot" + s: "calf" + s})
PALM = {s: _hand(s) for s in "RL"}
HUB = [p + 74 * i for p, i in zip(PALM["R"][0], PALM["R"][2])]                  # the flail's head end of the haft, on the thumb's side
J["haft"] = (u(*PALM["R"][0]), u(*HUB)); PAR["haft"] = "handR"
LAY = 57.                                                                        # at rest the chains lie slanting forward, so that nothing of him is under the floor
def lay(o, c=__import__("math").cos(__import__("math").radians(LAY)), n=__import__("math").sin(__import__("math").radians(LAY))): return (o[0], o[1] * c + o[2] * n, o[2] * c - o[1] * n)
def _at(o): return u(*[h + q for h, q in zip(HUB, lay(o))])
J["ring"] = (u(*HUB), _at((0, 0, -58))); PAR["ring"] = "root"
FAN = ((-30, 0, -54), (0, 0, -80), (30, 0, -54))                                # where the chains leave the ring, from the hub
for a, o in enumerate(FAN):
    p = lambda i, x=0, o=o: _at((o[0], o[1], o[2] - 34 * i - x))
    for i in range(N_LINK): J["c%d%d" % (a, i)] = (p(i), p(i + 1)); PAR["c%d%d" % (a, i)] = "root"
    J["skull%d" % a] = (p(N_LINK), p(N_LINK, 94)); PAR["skull%d" % a] = "root"
B = PALM["L"][0]; BELL_H, BELL_R, BELL_TOP = 150 * S, 76 * S, 30 * S              # the bell in his left hand, hung by its crown
J["bell"] = (u(*B), u(B[0], B[1], B[2] - 90)); PAR["bell"] = "root"; J["clap"] = (u(B[0], B[1], B[2] - 60), u(B[0], B[1], B[2] - 170)); PAR["clap"] = "bell"
HORN = {"R": (-158, -322, 484), "L": (148, -341, 477)}
for s, p in HORN.items(): J["hbell" + s] = (u(*p), u(p[0], p[1], p[2] - 50)); PAR["hbell" + s] = "root"
ORG_RIG, K_RIG = [0, 0, 0], 1.0
