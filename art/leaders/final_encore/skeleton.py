# The Final Encore, the Emperor's Children's avatar: a masked dancer with four arms, claws above, swords below, a fan of broken mirrors on the back (generated with Tripo from our own description).
# One unit = 6 m in the game, 2.0 high, faces -Y, the right side is -X. Places are read off the model in its own pose (gridview pictures, cuts through the limbs).
# root > pelvis > spine > chest > neck > head; upper arms uarm farm claw jaw (the toothed inner finger opens); lower arms larm lfor sword (fist and sword are one piece);
# fan0 middle, fanR1 fanR2 fanL1 fanL2 further out, all turn about FAN_O; what hangs is worked out in anim.py: train a* (right) b* (left) behind, apron c* in front.
J = {"root": ((0, 0, 0), (0, -.2, 0)), "pelvis": ((0, -.09, 1.0), (0, -.09, 1.13)), "spine": ((0, -.09, 1.14), (0, -.09, 1.32)), "chest": ((0, -.09, 1.33), (0, -.06, 1.60)), "neck": ((0, -.02, 1.61), (0, -.03, 1.71)), "head": ((0, -.03, 1.71), (0, -.06, 1.95))}
PAR = {"root": None, "pelvis": "root", "spine": "pelvis", "chest": "spine", "neck": "chest", "head": "neck"}
for s, k in (("R", -1), ("L", 1)):
    J.update({"uarm" + s: ((k * .25, -.03, 1.49), (k * .46, -.13, 1.34)), "farm" + s: ((k * .46, -.13, 1.34), (k * .62, -.29, 1.53)), "claw" + s: ((k * .62, -.29, 1.53), (k * .84, -.43, 1.26)), "jaw" + s: ((k * .655, -.315, 1.525), (k * .79, -.39, 1.20)),
              "larm" + s: ((k * .23, .07, 1.39), (k * .42, .11, 1.17)), "lfor" + s: ((k * .42, .11, 1.17), (k * .525, .05, 1.03)), "sword" + s: ((k * .525, .05, 1.03), (k * .88, -.45, .38)),
              "thigh" + s: ((k * .14, -.10, .98), (k * .33, -.09, .60)), "calf" + s: ((k * .33, -.09, .60), (k * .51, .015, .22)), "foot" + s: ((k * .51, .015, .22), (k * .60, -.14, .03))})
    PAR.update({"uarm" + s: "chest", "farm" + s: "uarm" + s, "claw" + s: "farm" + s, "jaw" + s: "claw" + s, "larm" + s: "chest", "lfor" + s: "larm" + s, "sword" + s: "lfor" + s, "thigh" + s: "pelvis", "calf" + s: "thigh" + s, "foot" + s: "calf" + s})
FAN_O = (0, .05, 1.30); FAN = {"fan0": (0, .36, 1.94), "fanR1": (-.33, .36, 1.84), "fanR2": (-.60, .42, 1.52), "fanL1": (.33, .36, 1.84), "fanL2": (.60, .42, 1.52)}
for b, t in FAN.items(): J[b] = (FAN_O, t); PAR[b] = "chest"
# hanging cloth: joints from the belt down; rows at these heights
ROW = (1.03, .78, .54, .30); CLOTH = {"a": ((-.125, .030), (-.13, .035), (-.14, .05), (-.16, .06)), "b": ((.125, .030), (.13, .035), (.14, .05), (.16, .06)), "c": ((.02, -.19), (.01, -.20), (.02, -.21), (.05, -.22))}
for c, q in CLOTH.items():
    P_ = [(x, y, z) for (x, y), z in zip(q, ROW)] + [(q[-1][0], q[-1][1], .07)]
    for i in range(4): J["%s%d" % (c, i)] = (P_[i], P_[i + 1]); PAR["%s%d" % (c, i)] = "root"
ORG_RIG, K_RIG = [0, 0, 0], 1.0
