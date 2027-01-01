# The Unblinking, the Thousand Sons' avatar: a one-eyed bird sorcerer with wings and a staff (generated with Tripo from our own description).
# One unit = 6 m in the game, he is 2.0 high, faces -Y, his right is -X. Places are read off the model in its own pose (grid.py, slices.py).
# root > pelvis > spine > chest > neck1 > neck2 > head > crest; legs of a bird in three pieces: thigh, shin, shank (the scaled tarsus), foot; wingA (to the wrist), wingB, wingC (the long
# feathers); handR > staff > ring1 ring2 (the splinters round the crystal). Cloth: skR skL (the long sides), skBR skBL, tail1 tail2 (back), tab1 tab2 (the blue apron), strR strL (white strips beside it), stoR stoL (the ends of the stole).
J = {"root": ((0, 0, 0), (0, -.2, 0)), "pelvis": ((0, 0, .96), (0, 0, 1.09)), "spine": ((0, 0, 1.09), (0, .01, 1.27)), "chest": ((0, .01, 1.27), (0, .03, 1.50)),
     "neck1": ((-.01, -.04, 1.50), (-.055, -.11, 1.63)), "neck2": ((-.055, -.11, 1.63), (-.040, -.21, 1.735)), "head": ((-.040, -.21, 1.735), (.095, -.42, 1.73)), "crest": ((.01, -.28, 1.80), (-.05, -.10, 1.93)),
     "tab1": ((.005, -.125, .98), (.01, -.140, .70)), "tab2": ((.01, -.140, .70), (.01, -.165, .32)), "tail1": ((.03, .12, .92), (.04, .24, .58)), "tail2": ((.04, .24, .58), (.07, .40, .08)),
     "staff": ((-.600, -.208, 1.29), (-.648, -.207, 1.70)), "ring1": ((-.648, -.207, 1.755), (-.660, -.207, 1.855)), "ring2": ((-.648, -.207, 1.755), (-.654, -.207, 1.805))}
PAR = {"root": None, "pelvis": "root", "spine": "pelvis", "chest": "spine", "neck1": "chest", "neck2": "neck1", "head": "neck2", "crest": "head", "tab1": "pelvis", "tab2": "tab1", "tail1": "pelvis", "tail2": "tail1", "staff": "handR", "ring1": "staff", "ring2": "staff"}
J.update({"uarmR": ((-.235, .045, 1.45), (-.355, .045, 1.215)), "farmR": ((-.355, .045, 1.215), (-.525, -.115, 1.245)), "handR": ((-.525, -.115, 1.245), (-.60, -.20, 1.29)),
          "uarmL": ((.190, -.02, 1.45), (.300, -.045, 1.20)), "farmL": ((.300, -.045, 1.20), (.435, -.155, 1.02)), "handL": ((.435, -.155, 1.02), (.50, -.21, .92)), "fingL": ((.50, -.21, .92), (.57, -.22, .76)), "thumbL": ((.445, -.19, .95), (.415, -.25, .85))})
PAR.update({"uarmR": "chest", "farmR": "uarmR", "handR": "farmR", "uarmL": "chest", "farmL": "uarmL", "handL": "farmL", "fingL": "handL", "thumbL": "handL"})
for s, k in (("R", -1), ("L", 1)):
    J.update({"thigh" + s: ((k * .115, -.04, .98), (k * .205, -.15, .67)), "shin" + s: ((k * .205, -.15, .67), (k * .20, .055, .43)), "shank" + s: ((k * .20, .055, .43), (k * .265, -.06, .14)), "foot" + s: ((k * .265, -.06, .14), (k * .30, -.22, .04)),
              "sk" + s: ((k * .20, -.03, .92), (k * .37, -.06, .42)), "skB" + s: ((k * .13, .09, .92), (k * .25, .24, .45)), "str" + s: ((k * .09, -.13, .96), (k * .09 + .01, -.15, .30)), "sto" + s: ((k * .19, -.06, 1.44), (k * .235, -.09, .95))})
    PAR.update({"thigh" + s: "pelvis", "shin" + s: "thigh" + s, "shank" + s: "shin" + s, "foot" + s: "shank" + s, "sk" + s: "pelvis", "skB" + s: "pelvis", "str" + s: "pelvis", "sto" + s: "chest"})
J.update({"wingAR": ((-.05, .16, 1.44), (-.37, .24, 1.73)), "wingBR": ((-.37, .24, 1.73), (-.70, .30, 1.22)), "wingCR": ((-.70, .30, 1.22), (-.79, .28, .40)),
          "wingAL": ((.05, .16, 1.44), (.41, .25, 1.70)), "wingBL": ((.41, .25, 1.70), (.72, .30, 1.20)), "wingCL": ((.72, .30, 1.20), (.79, .28, .35))})
for s in "RL": PAR.update({"wingA" + s: "chest", "wingB" + s: "wingA" + s, "wingC" + s: "wingB" + s})
ORG_RIG, K_RIG = [0, 0, 0], 1.0
_deep = lambda b: 0 if PAR[b] is None else 1 + _deep(PAR[b])
J = {b: J[b] for b in sorted(J, key=_deep)}                                       # parents before their children
