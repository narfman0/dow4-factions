# joints in rig units (coil frame); he faces -Y, his right is -X.
# Upper right hand: glaive. Upper left: sword 24. Lower right: sword 23. Lower left: empty fist.
import math as _m
ORG_ = (44., 36., 0.); CC = (44.5, 40., 8.)
J = {"root": ((44.5, 40, 2), (44.5, 40, 12))}; PAR = {"root": None}
for _i in range(8):                                        # ring of the coil, ring0 at +X, counted towards +Y
    _a = _m.radians(45 * _i); _c, _s = _m.cos(_a), _m.sin(_a); J[f"ring{_i}"] = ((CC[0] + 27 * _c, CC[1] + 25 * _s, 9), (CC[0] + 27 * _c - 7 * _s, CC[1] + 25 * _s + 7 * _c, 9)); PAR[f"ring{_i}"] = "root"
J.update({"tail1": ((86, 44, 6), (82, 21, 5)), "tail2": ((82, 21, 5), (69, 8.5, 4)), "tail3": ((69, 8.5, 4), (55, 3, 2.5)),
     "trunk1": ((43.5, 31, 20), (42, 37.5, 30.5)), "trunk2": ((42, 37.5, 30.5), (40.2, 43.8, 40)), "trunk3": ((40.2, 43.8, 40), (39, 48, 50)), "trunk4": ((39, 48, 50), (39, 50.3, 60)), "trunk5": ((39, 50.3, 60), (39.3, 48.5, 69)),
     "pelvis": ((39.3, 48.5, 69), (39, 44, 77)), "spine": ((39, 44, 77), (38.6, 39.5, 87)), "chest": ((38.6, 39.5, 87), (38, 34, 101)), "neck": ((37.8, 32, 101), (37.7, 29.5, 105)), "head": ((37.7, 29.5, 105), (37.7, 27, 115)),
     "hairM1": ((38, 32, 112), (39, 40, 126)), "hairM2": ((39, 40, 126), (40, 52, 144)), "hairL1": ((42, 34, 110), (46, 42, 119)), "hairL2": ((46, 42, 119), (55, 54, 129)), "hairR1": ((35, 33, 111), (33.5, 42, 119)), "hairR2": ((33.5, 42, 119), (30, 53, 128)),
     "uarmR": ((33.5, 32.7, 100.5), (16.8, 36.5, 90.5)), "farmR": ((16.8, 36.5, 90.5), (2.5, 30.5, 85)), "handR": ((2.5, 30.5, 85), (-2, 27, 79.5)), "glaive": ((-1.6, 25, 81.7), (-29, -24.3, 78)),
     "uarmL": ((44.5, 30.2, 99), (60, 32.3, 92.5)), "farmL": ((60, 32.3, 92.5), (64, 29.8, 75.5)), "handL": ((64, 29.8, 75.5), (63.3, 30, 68)), "swordL": ((63.4, 31, 70.8), (56.5, 2, 71.4)),
     "larm1R": ((32, 39.5, 93), (21.5, 43.3, 81.5)), "larm2R": ((21.5, 43.3, 81.5), (12.5, 36.5, 73.8)), "larm3R": ((12.5, 36.5, 73.8), (10.2, 33, 68.5)), "swordR": ((10.8, 34, 70), (18, 15, 89)),
     "larm1L": ((46.5, 39.7, 92.5), (53, 47, 79)), "larm2L": ((53, 47, 79), (58.4, 45, 67)), "larm3L": ((58.4, 45, 67), (58.5, 43.5, 61.5)),
     "padR": ((31, 32, 103), (20, 32, 101)), "padL": ((46, 31, 103), (56, 31, 100)),
     "wing1R": ((33, 45, 99), (18.5, 40.5, 135)), "wing2R": ((18.5, 40.5, 135), (4, 55, 195)), "wing3R": ((4, 55, 195), (-18, 64, 231)), "wingfR": ((18.5, 40.5, 135), (-55, 62, 145)),
     "wing1L": ((47, 45, 99), (61.5, 40, 135)), "wing2L": ((61.5, 40, 135), (76, 55, 195)), "wing3L": ((76, 55, 195), (98, 63.5, 231)), "wingfL": ((61.5, 40, 135), (135, 61, 145)),
     "cloth1": ((41, 59, 69), (41, 60.5, 57)), "cloth2": ((41, 60.5, 57), (40, 64, 45)), "cloth3": ((40, 64, 45), (38, 70, 33))})
PAR.update({"tail1": "root", "tail2": "tail1", "tail3": "tail2", "trunk1": "root", "trunk2": "trunk1", "trunk3": "trunk2", "trunk4": "trunk3", "trunk5": "trunk4", "pelvis": "trunk5", "spine": "pelvis", "chest": "spine", "neck": "chest", "head": "neck",
     "glaive": "handR", "swordL": "handL", "swordR": "larm3R", "cloth1": "pelvis", "cloth2": "cloth1", "cloth3": "cloth2"})
for _s in "MLR": PAR.update({f"hair{_s}1": "head", f"hair{_s}2": f"hair{_s}1"})
for _s in "RL": PAR.update({"uarm" + _s: "chest", "farm" + _s: "uarm" + _s, "hand" + _s: "farm" + _s, "larm1" + _s: "chest", "larm2" + _s: "larm1" + _s, "larm3" + _s: "larm2" + _s, "pad" + _s: "chest", "wing1" + _s: "chest", "wing2" + _s: "wing1" + _s, "wing3" + _s: "wing2" + _s, "wingf" + _s: "wing1" + _s})

ORG_RIG, K_RIG = [44., 36., 0.], 0.01   # metres = (rig units - ORG_RIG) * K_RIG
