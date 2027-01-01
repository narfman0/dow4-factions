# The Rotting Belfry, the Death Guard's sacrificial building: a vat of slime under a giant bell (generated with Tripo from our own description). 2.0 units high, the stairs face -Y.
# sec0..7 = the vat in wedges with the ground they stand on (piece k lies between CUTS[k] and CUTS[k + 1], degrees round MID; 7 = the stairs), slime = its surface, bub0..6 bubbles on it, mud = the floor of the vat,
# st0..4 = what runs out of the pipes, in the order in which it starts; lo0..3 and up0..3 = the four ribs below and above their collar (front right, back right, back left, front left), crown = the clasp on top,
# bell, clap, sbR sbL the small bells, chR chL chains, fl0 fl1 the fires on the stairs, pud = the slime that runs out when it breaks, splash = what the bell throws up.
import math
MID = (-.035, .13); CUTS = [-60, -12, 40, 73, 107, 140, 192, 240]; AX = -.035                   # AX: the bell hangs there, left and right are mirror images of each other round it
LEVEL = .565; LOW, HIGH = .080, .618; RIN = .635                                               # the surface in the model, with an empty and with a full meter; the vat's inner radius
# At rest nothing may stick out that a clip hides: the game can draw one frame of it when a building site turns into the building. So the spill lies small under the vat's floor, the slime as low as with an empty meter.
PIPES = [(.765, -.33), (-.865, -.33), (.785, .50), (-.865, .50), (-.035, 1.055)]; PIPE_Z = .315
_m = lambda p: (2 * AX - p[0], p[1], p[2])
LO = [(.475, -.50, .80), (.795, .19, .80)]; UP = [(.475, -.385, 1.18), (.660, .19, 1.255)]; UPN = [(0, .40, .92), (-.41, -.05, .91)]      # where a rib stands, where it is sawn, the saw's plane
LO += [_m(LO[1]), _m(LO[0])]; UP += [_m(UP[1]), _m(UP[0])]; UPN += [(.41, -.05, .91), (0, .40, .92)]
TOP = 1.768; CROWN = (AX, .11, TOP); SB = [(.650, -.135, 1.395), (-.720, -.135, 1.395)]; CHAIN = [[(.155, .0, 1.70), (.20, .0, 1.62), (.24, -.01, 1.50), (.29, -.015, 1.25), (.375, .02, 1.0), (.43, .085, .80)]]; CHAIN.append([_m(p) for p in CHAIN[0]])
FIRE = [(.362, -.99, .60), (-.430, -.99, .60)]; BUB = [(-.22, -.16, .052), (.12, .47, .050), (.16, -.02, .036), (-.38, .30, .044), (.34, .26, .032), (-.05, -.33, .038), (-.17, .52, .034)]      # bubbles: x, y, radius
_up = lambda p, h=.15: (tuple(p), (p[0], p[1], p[2] + h)); SPILL = .42                                                                                    # how large spill and splash are at rest
J = {"root": _up((0, 0, 0)), "mud": _up((*MID, .05)), "slime": _up((*MID, LOW)), "crown": _up(CROWN), "bell": (CROWN, (AX, .11, 1.25)), "clap": ((AX, .11, 1.66), (AX, .11, 1.0)), "pud": _up((*MID, .02)), "splash": _up((*MID, .06))}
def _in(k): a = math.radians((CUTS[k] + CUTS[(k + 1) % 8] + (360 if CUTS[(k + 1) % 8] < CUTS[k] else 0)) / 2); return (MID[0] + .85 * math.cos(a), MID[1] + .85 * math.sin(a), .10)
for k in range(8): J["sec%d" % k] = _up(_in(k))
for k, p in enumerate(PIPES): J["st%d" % k] = (((*p, PIPE_Z)), (*p, PIPE_Z - .15))
for k in range(4): J["lo%d" % k] = _up(LO[k]); J["up%d" % k] = _up(UP[k])
for k, s in enumerate("RL"): J["sb" + s] = (SB[k], (*SB[k][:2], 1.15)); J["ch" + s] = (CHAIN[k][0], CHAIN[k][-1]); J["fl%d" % k] = _up(FIRE[k])
for k, b in enumerate(BUB): J["bub%d" % k] = _up((b[0], b[1], LOW), .06)
PAR = {b: None if b == "root" else "slime" if b.startswith("bub") else "root" for b in J}
ORG_RIG, K_RIG = [0, 0, 0], 1.0
