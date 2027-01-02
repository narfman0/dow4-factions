"""Clips of a hunched champion with a heavy blade in the left fist and a pistol in the right (Chaos): trunk and legs from the same motions as his squad's (clips_brute.py), both arms led by hand
(own_arms in anim.py). Lead keys: upper arm direction, forearm direction, share; "wristl": degrees the blade is laid back towards the forearm (-) or cocked (+). Frames are 30 a second."""
from clips_rifle import ELBOW, K, READY

ARMS = dict(free=True, lift=(1.2, 1.6), close=.20, gun=[K(0, READY)])
S = dict(ARMS, motion="prowl", yaw=0, loop=16, stance=.62, tall=.94, upright=.2)
LOW_L, LOW_R = (.62, .05, -.78, .62, -.42, -.66, 1), (-.58, -.02, -.82, -.34, -.72, -.60, 1)          # blade low and out to the side, pistol low before the hip
LIFT_L = (.62, -.20, -.75, .40, -.86, .10, 1)          # he looks along the blade
AIM_R, BACK_L = (-.40, -.90, -.14, -.05, -1, .03, 1), (.70, .30, -.65, .72, -.25, -.64, 1)



def kick(shots, n, aim=AIM_R):
    k = [(0, aim)]
    for s in shots: k += [(s, aim), (s + 2, (aim[0], aim[1], aim[2] + .05, aim[3], aim[4], aim[5] + .20, 1)), (s + 7, aim)]
    return k + [(n, aim)]


CLIPS = {
    "idle_1": dict(S, frames=(0, 120), leadl=[(0, LOW_L), (60, (.64, .08, -.76, .66, -.36, -.68, 1)), (120, LOW_L)], leadr=[(0, LOW_R), (55, (-.60, .02, -.80, -.36, -.68, -.64, 1)), (120, LOW_R)], look=[(0, (-12, 0)), (26, (-12, 0)), (40, (-14, 26)), (70, (-12, 28)), (88, (-12, -16)), (108, (-12, -12)), (120, (-12, 0))]),
    "idle_2": dict(S, frames=(70, 200), leadl=[(0, LOW_L), (24, LOW_L), (46, LIFT_L), (84, LIFT_L), (106, LOW_L), (130, LOW_L)], wristl=[(0, 0), (24, 0), (46, -20), (84, -20), (106, 0), (130, 0)], leadr=[(0, LOW_R)], look=[(0, (-12, 0)), (30, (-6, 10)), (48, (0, 20)), (80, (0, 16)), (100, (-14, -18)), (130, (-12, 0))]),
    "run_1": dict(ARMS, motion="lope", cycle=(38, 96), stride=1.2, sink=-.006, head=.75, chin=6, leadl=[(0, (.70, .42, -.60, .74, -.05, -.66, .9))], leadr=[(0, (-.60, .10, -.80, -.25, -.90, -.25, .75))]),
    "fire": dict(ARMS, motion="fire", frames=(0, 54), loop=10, yaw=0, stance=.62, tall=.95, upright=.15, turn=16, head=.8, leadr=kick((4, 20, 36), 54), leadl=[(0, BACK_L)]),
    "fire_2": dict(ARMS, motion="fire", frames=(34, 88), loop=10, yaw=0, stance=.62, tall=.95, upright=.15, turn=16, head=.8, leadr=kick((5, 14, 34), 54), leadl=[(0, BACK_L)]),
    # the blade comes down from over his left shoulder, across the enemy
    "melee_1": dict(ARMS, over=True, upright=.35, motion="stab", frames=(18, 74), way=.85, yaw=8, head=.8, chin=0, leadr=[(0, LOW_R), (18, (-.60, .45, -.62, -.40, -.35, -.80, 1)), (56, LOW_R)],
                    leadl=[(0, LOW_L), (8, (.85, -.25, .30, .55, -.20, .80, 1)), (13, (.62, -.35, .70, .25, .30, .92, 1)), (17, (.45, -.72, .52, .05, -.70, .70, 1)), (20, (.25, -.95, .05, -.10, -.98, -.10, 1)), (24, (.15, -.85, -.50, -.20, -.80, -.56, 1)), (34, (.20, -.75, -.62, -.10, -.78, -.60, 1)), (56, LOW_L)],
                    wristl=[(0, 0), (13, 25), (17, 10), (20, -25), (26, -35), (36, -25), (56, 0)]),
    # a sweep at the height of the belt, from his right to his left
    "melee_2": dict(ARMS, upright=.35, motion="claw", frames=(26, 74), way=.85, yaw=0, head=.8, chin=0, leadr=[(0, LOW_R), (12, (-.55, -.05, -.80, -.25, -.85, -.40, 1)), (20, (-.65, .50, -.55, -.60, -.10, -.78, 1)), (48, LOW_R)],
                    leadl=[(0, LOW_L), (8, (.30, -.90, -.20, -.55, -.62, .30, 1)), (13, (.22, -.95, -.05, -.90, -.28, .22, 1)), (17, (.45, -.88, -.10, -.35, -.92, .05, 1)), (20, (.72, -.66, -.15, .40, -.90, -.05, 1)), (24, (.92, -.22, -.25, .90, -.40, -.15, 1)), (33, (.88, .05, -.45, .88, -.20, -.40, 1)), (48, LOW_L)],
                    wristl=[(0, 0), (13, 10), (17, -10), (22, -35), (33, -20), (48, 0)], rolll=[(0, 0), (9, 75), (24, 75), (40, 0), (48, 0)]),
    # a thrust with the whole body behind it, then a shot from the hip
    "melee_3": dict(ARMS, upright=.35, motion="melee_a", frames=(4, 62), way=.75, aim="lunge", head=.8, chin=0, leadr=[(0, LOW_R), (30, LOW_R), (36, (-.45, -.55, -.70, -.05, -1, -.05, 1)), (39, (-.45, -.55, -.66, -.05, -.97, .16, 1)), (44, (-.45, -.55, -.70, -.05, -1, -.05, 1)), (58, LOW_R)],
                    leadl=[(0, LOW_L), (11, (.55, .62, -.56, .25, -.95, -.20, 1)), (15, (.50, .50, -.68, .12, -.99, -.10, 1)), (23, (.22, -.95, -.10, .0, -1, .02, 1)), (30, (.22, -.95, -.12, .0, -1, .0, 1)), (42, (.50, -.10, -.85, .40, -.80, -.45, 1)), (58, LOW_L)],
                    wristl=[(0, 0), (11, -45), (30, -50), (44, -15), (58, 0)]),
    "die_1": dict(ARMS, motion="run_fall", frames=(314, 392), way=.30, release=(12, 20), release2=26, throw2=(.003, -.001, .002), throw=(-.002, -.001, .004), tilt=[(0, 0), (30, 0), (52, 14), (80, 14)], aim="back", leadl=[(0, LOW_L), (30, (*LOW_L[:6], 0)), (78, (*LOW_L[:6], 0))], leadr=[(0, LOW_R), (26, (*LOW_R[:6], 0)), (78, (*LOW_R[:6], 0))]),
    "die_2": dict(ARMS, motion="die_knees", frames=(8, 112), way=.9, yaw=0, release=(26, 36), release2=44, throw2=(.003, -.001, .002), throw=(-.003, -.001, .003), knees=True, leadl=[(0, LOW_L), (30, (*LOW_L[:6], 0)), (104, (*LOW_L[:6], 0))], leadr=[(0, LOW_R), (26, (*LOW_R[:6], 0)), (104, (*LOW_R[:6], 0))]),
    "die_3": dict(ARMS, motion="die_spin", frames=(6, 100), way=.9, yaw=0, release=(16, 24), release2=34, throw2=(.003, -.002, .002), throw=(-.002, -.002, .004), knees=True, leadl=[(0, LOW_L), (30, (*LOW_L[:6], 0)), (94, (*LOW_L[:6], 0))], leadr=[(0, LOW_R), (26, (*LOW_R[:6], 0)), (94, (*LOW_R[:6], 0))]),
}
