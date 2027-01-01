# The Ring of Obelisks, the Thousand Sons' sacrificial building (generated with Tripo from our own description). 2.0 units high, the stairs face -Y.
# OB = the nine stones in the order in which they light up, round the ring from the front left to the front right: middle x, y, the height where the shaft is sawn off its socket, the way a corner points
# (degrees), and for the two that the model does not have (it has seven) the stone they are a copy of and how far that one is turned round the middle.
# sec0..7 = the platform's pieces, core = rocks, cr0..2 = the crystal (foot, middle, point), rg0..2 its rings, fl0 fl1 flames, obI the stone's lower half with upI its upper half and ltI its light, star the lines of light.
import math
MID = (0., .15); CUTS = [-69, -6, 30, 72, 111, 153, 192.5, 249]        # the planes between the platform's pieces, degrees round MID; piece k lies between CUTS[k] and CUTS[k + 1]
SEVEN = {"fl": (-.527, -.526, .605, 9), "l": (-.865, .207, .585, 86), "bl": (-.565, .815, .555, 87), "b": (-.034, .986, .555, 38), "br": (.510, .823, .555, 5), "r": (.851, .254, .585, 4), "fr": (.526, -.515, .605, 86)}
def _turned(q, a): x, y, z, c = SEVEN[q]; x, y, a_ = x - MID[0], y - MID[1], math.radians(a); return (MID[0] + x * math.cos(a_) - y * math.sin(a_), MID[1] + x * math.sin(a_) + y * math.cos(a_), z, c + a, q, a)
OB = [SEVEN["fl"] + ("fl", 0), _turned("l", 29), SEVEN["l"] + ("l", 0), SEVEN["bl"] + ("bl", 0), SEVEN["b"] + ("b", 0), SEVEN["br"] + ("br", 0), SEVEN["r"] + ("r", 0), _turned("r", -32), SEVEN["fr"] + ("fr", 0)]
CRACK = .98; CRY = (0., .175); CRY_Z = (.50, 1.02, 1.50); RINGS = (.965, 1.175, 1.445); FLAMES = ((-.60, -1.055, .49), (.635, -1.035, .49)); STAR_Z = 1.34; RISE = .20
_up = lambda p, h=.15: (tuple(p), (p[0], p[1], p[2] + h)); J = {"root": _up((0, 0, 0)), "core": _up((*CRY, .39)), "star": _up((*MID, STAR_Z))}
def _in(k): a = math.radians((CUTS[k] + CUTS[(k + 1) % 8] + (360 if CUTS[(k + 1) % 8] < CUTS[k] else 0)) / 2); return (MID[0] + .75 * math.cos(a), MID[1] + .75 * math.sin(a), .15)
for k in range(8): J["sec%d" % k] = _up(_in(k))
for k in range(3): J["cr%d" % k] = _up((*CRY, CRY_Z[k])); J["rg%d" % k] = _up((*CRY, RINGS[k]))
for k in range(2): J["fl%d" % k] = _up(FLAMES[k])
PAR = {b: None if b == "root" else "root" for b in J}
for i, o in enumerate(OB): J.update({"ob%d" % i: _up((o[0], o[1], o[2])), "up%d" % i: _up((o[0], o[1], CRACK)), "lt%d" % i: _up((o[0], o[1], .95))}); PAR.update({"ob%d" % i: "root", "up%d" % i: "ob%d" % i, "lt%d" % i: "ob%d" % i})
ORG_RIG, K_RIG = [0, 0, 0], 1.0
