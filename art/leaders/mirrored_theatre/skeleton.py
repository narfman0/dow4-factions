# The Mirrored Theatre, the Emperor's Children's sacrificial building: a round stage, six mirrors in a half circle behind it, a mask over each (generated with Tripo from our own description).
# One unit = 6.5 m in the game, 2.0 high, the open side faces -Y. Everything hangs on the root, so that it can be put up and fall piece by piece. The wall stands on a circle about MID;
# sector i has its mirror at angle A[i] (degrees, 0 = back, + = +X). lo up = lower and upper half of its wall, hd = mask and pediment, pi = organ pipes, li lb = the light in the mirror (front,
# back): a bright copy of the glass that stands inside the wall until the mirror is lit. spot = the pattern of light on the stage.
import math
MID = (-.0247, -.3319); A = (-55, -26, 0, 26, 53, 78); BORDER = (-41, -13.5, 13.5, 39.5, 65.5)
MASK = (1.195, 1.33, 1.535, 1.33, 1.19, 1.02); SPLIT = (.66, .80, .74, .84, .64, .58)          # where a mask begins, where the wall breaks
GLASS = (((-.904, .293), (.787, -.617)), ((-.517, .679), (.524, -.852)), ((-.022, .826), (0., -1.)), ((.472, .677), (-.524, -.851)), ((.836, .316), (-.815, -.579)), ((1.073, -.086), (-.8945, -.447)))      # a place on the front of each pane (x, y) and where it looks
ORDER = (5, 0, 4, 1, 3, 2)                                                       # the mirrors light up from both ends, the tall one in the middle last
PIPE = ((-47, -32, 1.40), (-28.5, -15.5, 1.52), (15.5, 28.5, 1.52), (35, 51, 1.40)); STAGE = .2285
PIECES = ["base"] + [b + str(i) for b in ("lo", "up", "hd") for i in range(6)] + ["pi%d" % i for i in range(4)]
out = lambda a: (math.sin(math.radians(a)), math.cos(math.radians(a))); on = lambda a, r, z: (MID[0] + out(a)[0] * r, MID[1] + out(a)[1] * r, z); _up = lambda p: (p, (p[0], p[1], p[2] + .15))
J = {"root": _up((0, 0, 0)), "base": _up((0, 0, 0)), "spot": _up((MID[0], -.20, STAGE))}
for i, a in enumerate(A):
    J["lo%d" % i] = _up(on(a, 1.15, .25)); J["up%d" % i] = _up(on(a, 1.15, SPLIT[i])); J["hd%d" % i] = _up(on(a, 1.12, MASK[i])); (x, y), n = GLASS[i]; J["li%d" % i] = _up((x, y, (MASK[i] + .38) / 2)); J["lb%d" % i] = _up((x - n[0] * .02, y - n[1] * .02, (MASK[i] + .38) / 2))
for i, (a, b, z) in enumerate(PIPE): J["pi%d" % i] = _up(on((a + b) / 2, 1.20, z))
PAR = {b: None if b == "root" else "root" for b in J}
ORG_RIG, K_RIG = [0, 0, 0], 1.0
