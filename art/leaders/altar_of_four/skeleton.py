# The Altar of the Four, the Chaos Space Marines' sacrificial building: a stepped altar, stairs on every side with a stream of light for each god, a crown of fire over it on chains
# (generated with Tripo from our own description). 2.0 units high; the corner (-X, -Y) is its front, because from there all four streams show.
# Every piece hangs on the root, so that it can be built and fall by itself. stR stairs of -X, stO of +Y, stB of +X, stG of -Y; co* the four corners with their terraces and the slanting
# stairs; ke* the upper altar in four wedges, a daemon's head on each; towA..C the corner towers, tipA..C their heads; posA posB the two spires beside the crown, chA chB their chains.
# sGJ: stream of god G (r red, b blue, g green, v violet) in four lengths J from the top down, and bmG its pillar of light beside the crown: both lie hidden in the stone and come up (fill).
PIECES = ["base", "stR", "stO", "stB", "stG", "coFL", "coFR", "coBL", "coBR", "keN", "keS", "keE", "keW", "towA", "towB", "towC", "tipA", "tipB", "tipC", "posA", "posB", "chA", "chB", "crown"]
MID = (-.03, -.05); TOW = {"A": (-.45, .69), "B": (.69, -.45), "C": (-.57, -.58)}; POS = {"A": (-.15, .33), "B": (.33, -.12)}; GODS = "rbgv"; CUT = [.115, .80, 1.27]; RISE, BEAM = .078, .52
_up = lambda p, d=(0, 0, .15): (p, tuple(a + b for a, b in zip(p, d)))
J = {"root": _up((0, 0, 0)), "base": _up((0, 0, 0)), "stR": _up((-.80, -.04, .115)), "stB": _up((.78, -.04, .115)), "stO": _up((-.10, .80, .115)), "stG": _up((-.10, -.82, .115)), "crown": _up((*MID, 1.40)), "fire": _up((*MID, 1.24)), "blaze": _up((*MID, 1.62)), "core": _up((*MID, .10))}
for n, x, y in (("FL", -.62, -.62), ("FR", .62, -.62), ("BL", -.62, .62), ("BR", .62, .62)): J["co" + n] = _up((x, y, .115))
for n, x, y in (("N", 0, .22), ("S", 0, -.22), ("E", .22, 0), ("W", -.22, 0)): J["ke" + n] = _up((MID[0] + x, MID[1] + y, .80))
for n, (x, y) in TOW.items(): J["tow" + n] = _up((x, y, .80)); J["tip" + n] = _up((x, y, 1.27))
for n, (x, y) in POS.items(): J["pos" + n] = _up((x, y, 1.27)); J["ch" + n] = _up((x, y, 1.80), (0, 0, -.15))
for g, x, y in (("r", -1, 1), ("b", 1, 1), ("g", -1, -1), ("v", 1, -1)):
    J["bm" + g] = _up((MID[0] + .29 * x, MID[1] + .29 * y, .74))
    for j in range(4): J["s%s%d" % (g, j)] = _up((0, 0, .60 - .15 * j))
PAR = {b: None if b == "root" else "root" for b in J}
ORG_RIG, K_RIG = [0, 0, 0], 1.0
