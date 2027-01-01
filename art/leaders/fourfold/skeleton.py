# The Fourfold: a crowned giant, one part of his body for each god: feathered wing, leather wing, burning arm with the sword, claw arm (generated with Tripo from our own description).
# One unit = 6 m in the game, he is 2.0 high with his wings, faces -Y, his right is -X. Places are read off the model in its own pose (../gridview.py).
# root > pelvis > spine > chest > neck > head; pad* = shoulder pads, they follow the arm by half; wing1 the arm of a wing, wing2 its outer fan, wingm what lies between (half of wing2's turn, a little late);
# sword = blade with its guard (on handR); fingL = the three outer claws, thumbL the inner one; tabF* front cloth, tabB* back cloth, tabS* cloth on his left hip. Cloth is worked out in anim.py.
J = {"root": ((0, 0, 0), (0, -.2, 0)), "pelvis": ((0, .04, .96), (0, .04, 1.08)), "spine": ((0, .04, 1.08), (0, .05, 1.22)), "chest": ((0, .05, 1.22), (0, .07, 1.46)),
     "neck": ((0, .03, 1.44), (0, 0, 1.52)), "head": ((0, 0, 1.52), (0, -.06, 1.68)),
     "tabF1": ((0, -.13, .98), (0, -.11, .62)), "tabF2": ((0, -.11, .62), (0, -.09, .20)), "tabB1": ((0, .17, .98), (0, .19, .62)), "tabB2": ((0, .19, .62), (0, .23, .22)),
     "tabS1": ((.27, .02, .98), (.38, .02, .66)), "tabS2": ((.38, .02, .66), (.50, .03, .36))}
PAR = {"root": None, "pelvis": "root", "spine": "pelvis", "chest": "spine", "neck": "chest", "head": "neck", "tabF1": "pelvis", "tabF2": "tabF1", "tabB1": "pelvis", "tabB2": "tabB1", "tabS1": "pelvis", "tabS2": "tabS1"}
for s, k in (("R", -1), ("L", 1)):
    J.update({"uarm" + s: ((k * .34, .07, 1.42), (k * .47, .055, 1.13)), "pad" + s: ((k * .26, .08, 1.46), (k * .44, .08, 1.44)), "thigh" + s: ((k * .18, .03, .94), (k * .30, -.03, .57)), "calf" + s: ((k * .30, -.03, .57), (k * .42, .03, .18)), "foot" + s: ((k * .42, .03, .18), (k * .48, -.25, .04))})
    PAR.update({"uarm" + s: "chest", "pad" + s: "chest", "farm" + s: "uarm" + s, "hand" + s: "farm" + s, "thigh" + s: "pelvis", "calf" + s: "thigh" + s, "foot" + s: "calf" + s, "wing1" + s: "chest", "wingm" + s: "wing1" + s, "wing2" + s: "wing1" + s})
J.update({"farmR": ((-.47, .055, 1.13), (-.605, -.015, .965)), "handR": ((-.605, -.015, .965), (-.615, -.075, .875)), "sword": ((-.61, -.07, .89), (-.745, -.69, .085)),
          "farmL": ((.47, .055, 1.13), (.59, -.05, .94)), "handL": ((.59, -.05, .94), (.64, -.09, .80)), "fingL": ((.66, -.09, .80), (.63, -.10, .43)), "thumbL": ((.57, -.17, .86), (.53, -.20, .57)),
          "wing1R": ((-.10, .25, 1.36), (-.55, .42, 1.92)), "wingmR": ((-.55, .42, 1.92), (-.80, .54, 1.30)), "wing2R": ((-.55, .42, 1.92), (-1.05, .66, 1.52)),
          "wing1L": ((.10, .25, 1.36), (.50, .37, 1.93)), "wingmL": ((.50, .37, 1.93), (.72, .44, 1.20)), "wing2L": ((.50, .37, 1.93), (1.06, .50, 1.55))})
PAR.update({"sword": "handR", "fingL": "handL", "thumbL": "handL"})
ORG_RIG, K_RIG = [0, 0, 0], 1.0
