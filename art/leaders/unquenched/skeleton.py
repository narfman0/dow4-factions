# The Unquenched, avatar of the World Eaters: a walking furnace, axe in the right fist, a cleaver in place of the left hand, wings (generated with Tripo from our own description).
# One unit = 6 m in the game, he is 2.0 high, faces -Y, his right is -X. Places are read off the model in its own pose (gridview.py).
# root > pelvis > spine > chest > neck > head > jaw; pad = shoulder plate, goes half the way with the arm; wing = its arm up to the claw, fin1 (inner) .. fin3 (outer) = the
# fingers that spread the skin like a fan; clF clB = the cloth in front and behind. The axe is one with handR, the cleaver with farmL.
J = {"root": ((0, 0, 0), (0, -.2, 0)), "pelvis": ((0, .02, .92), (0, .02, 1.06)), "spine": ((0, .03, 1.07), (0, .04, 1.25)), "chest": ((0, .04, 1.26), (0, .02, 1.50)),
     "neck": ((0, -.02, 1.56), (0, -.10, 1.64)), "head": ((0, -.10, 1.64), (0, -.20, 1.84)), "jaw": ((0, -.13, 1.62), (0, -.28, 1.55)),
     "clF": ((0, -.21, .98), (0, -.23, .70)), "clF2": ((0, -.23, .70), (0, -.22, .38)), "clB": ((0, .10, 1.02), (0, .11, .72)), "clB2": ((0, .11, .72), (0, .11, .38))}
PAR = {"root": None, "pelvis": "root", "spine": "pelvis", "chest": "spine", "neck": "chest", "head": "neck", "jaw": "head", "clF": "pelvis", "clF2": "clF", "clB": "pelvis", "clB2": "clB"}
# the lines the wing's skin hangs on, from the claw down; the last point is the joint's tip (his left side; y of the right side is the same)
ROOT, CLAW = (.17, .165, 1.43), (.50, .225, 1.93)
ARM = [ROOT, (.30, .18, 1.50), (.40, .20, 1.66), (.45, .215, 1.80), CLAW]
FINS = [[CLAW, (.47, .31, 1.55), (.42, .36, 1.28), (.37, .385, 1.06)], [CLAW, (.66, .30, 1.68), (.76, .37, 1.42), (.79, .43, 1.12)], [CLAW, (.80, .31, 1.78), (1.02, .40, 1.49), (1.11, .47, 1.10)]]
for s, k in (("R", -1), ("L", 1)):
    q = lambda p: (k * p[0], p[1], p[2])
    J.update({"uarm" + s: (q((.35, .01, 1.45)), q((.49, .03, 1.16))), "farm" + s: (q((.49, .03, 1.16)), q((.59, -.045, .94))), "pad" + s: (q((.35, .01, 1.45)), q((.46, .01, 1.50))),
              "thigh" + s: (q((.17, .02, .92)), q((.27, -.03, .55))), "calf" + s: (q((.27, -.03, .55)), q((.33, .045, .17))), "foot" + s: (q((.33, .045, .17)), q((.38, -.24, .03))), "wing" + s: (q(ROOT), q(CLAW))})
    PAR.update({"uarm" + s: "chest", "farm" + s: "uarm" + s, "pad" + s: "chest", "thigh" + s: "pelvis", "calf" + s: "thigh" + s, "foot" + s: "calf" + s, "wing" + s: "chest"})
    for i, f in enumerate(FINS): J["fin%d%s" % (i + 1, s)] = (q(CLAW), q(f[-1])); PAR["fin%d%s" % (i + 1, s)] = "wing" + s
J["handR"] = ((-.59, -.045, .94), (-.61, -.05, .84)); PAR["handR"] = "farmR"
GRIP, TOP = (-.605, -.05, .885), (-.74, -.31, .70)               # the axe: his fist, and the middle of its head
TIP = (.92, -.35, .33)                                            # the point of the cleaver
ORG_RIG, K_RIG = [0, 0, 0], 1.0
