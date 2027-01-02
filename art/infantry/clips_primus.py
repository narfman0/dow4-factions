"""Clips of the Primus: a pistol in the right fist, a blade fixed along the left forearm, so both arms go their own ways (own_arms in anim.py). Lead keys: upper arm direction, forearm
direction, share. Frames are 30 a second."""
from clips_run import run, swing
from clips_rifle import ELBOW, K, READY

ARMS = dict(free=True, lift=(1.2, 1.6), close=.12, gun=[K(0, READY)])
LOW_R = (-.42, .12, -.92, -.22, -.80, -.38, 1); LOW_L = (.40, .22, -.90, .42, -.42, -.80, 1); AIM_R = (-.30, -.95, -.05, -.06, -.93, -.36, 1); BACK_L = (.50, .45, -.75, .60, -.10, -.80, 1)
def kick(shots, n, aim=AIM_R):
    k = [(0, aim)]
    for s in shots: k += [(s, aim), (s + 2, (aim[0], aim[1], aim[2] + .05, aim[3], aim[4], aim[5] + .20, 1)), (s + 7, aim)]
    return k + [(n, aim)]
STAND = dict(ARMS, motion="idle", yaw=0, stance=.16, tall=1.0, upright=.85)
CLIPS = {
    "idle_1": dict(STAND, frames=(0, 110), loop=14, leadr=[(0, LOW_R), (55, (-.44, .14, -.90, -.18, -.84, -.32, 1)), (110, LOW_R)], leadl=[(0, LOW_L), (60, (.44, .20, -.90, .46, -.46, -.76, 1)), (110, LOW_L)], look=[(0, (-4, 0)), (24, (-4, 0)), (38, (-3, 26)), (62, (-3, 28)), (78, (-5, -14)), (98, (-5, -12)), (110, (-4, 0))]),
    # he lifts the blade and looks along it
    "idle_2": dict(STAND, frames=(20, 140), loop=14, leadr=[(0, LOW_R)], leadl=[(0, LOW_L), (28, (.55, -.35, -.70, -.35, -.80, .55, 1)), (70, (.55, -.35, -.70, -.45, -.75, .60, 1)), (96, LOW_L), (120, LOW_L)], look=[(0, (-4, 0)), (30, (4, 12)), (68, (0, 2)), (92, (-5, -18)), (120, (-4, 0))]),
    "run_1": run(19, .084, lambda R, P, t, s: dict(arml=swing(P, "l", (.45, .30, -.85), (.42, -.62, -.60), -26, s), armr=swing(P, "r", (-.45, .25, -.85), (-.05, -.95, -.25), 26, s)), lean=10),
    "fire": dict(STAND, frames=(0, 60), loop=12, turn=14, stance=.3, leadr=kick((4, 22, 40), 60), leadl=[(0, BACK_L)], look=[(0, (0, 0))]),
    "fire_2": dict(STAND, frames=(40, 100), loop=12, turn=14, stance=.3, leadr=kick((6, 15, 38), 60), leadl=[(0, BACK_L)], look=[(0, (0, 0))]),
    # blade: out and back to his left, across the enemy at chest height to his right; the pistol stays back
    "melee_1": dict(ARMS, upright=.75, motion="stab", frames=(18, 70), way=.8, yaw=8, head=.9, chin=-2, leadr=[(0, LOW_R), (20, (-.55, .55, -.60, -.35, -.35, -.85, 1)), (52, LOW_R)],
                    leadl=[(0, LOW_L), (9, (.95, .10, .25, .70, .45, .60, 1)), (13, (.95, -.15, .30, .75, .10, .70, 1)), (18, (.60, -.85, .10, .15, -.98, .05, 1)), (22, (.20, -.95, -.15, -.75, -.62, -.25, 1)), (31, (.25, -.80, -.45, -.60, -.60, -.50, .9)), (52, LOW_L)]),
    # a thrust from the hip, the whole body behind it
    "melee_2": dict(ARMS, upright=.75, motion="stab", frames=(18, 70), way=1., yaw=8, head=.9, chin=-2, leadr=[(0, LOW_R), (20, (-.60, .60, -.50, -.45, -.20, -.85, 1)), (52, LOW_R)],
                    leadl=[(0, LOW_L), (10, (.45, .70, -.55, .10, -.95, -.25, 1)), (14, (.45, .60, -.60, .05, -1, -.10, 1)), (20, (.30, -.95, .02, .00, -1, .08, 1)), (27, (.30, -.95, .00, .00, -1, .05, 1)), (37, (.45, .30, -.80, .20, -.90, -.35, .9)), (52, LOW_L)]),
    # the blade drives the enemy's weapon aside, the pistol answers at arm's length
    "melee_3": dict(ARMS, upright=.75, motion="claw", frames=(26, 74), way=.7, yaw=0, head=.9, chin=-2, leadl=[(0, LOW_L), (8, (.50, -.70, -.45, -.50, -.60, .60, 1)), (14, (.80, -.55, -.10, .55, -.65, .50, 1)), (30, (.75, -.20, -.60, .50, -.50, .20, 1)), (48, LOW_L)],
                    leadr=[(0, LOW_R), (12, (-.50, .30, -.75, -.20, -.95, -.05, 1)), (19, AIM_R), (21, (-.30, -.92, .02, -.06, -.97, -.14, 1)), (26, AIM_R), (28, (-.30, -.92, .02, -.06, -.97, -.14, 1)), (34, AIM_R), (48, LOW_R)]),
    "die_1": dict(ARMS, upright=[(0, .8), (14, .3), (30, 0), (80, 0)], motion="backfall", frames=(24, 104), way=.9, yaw=0, release=(14, 22), throw=(-.003, -.001, .004), sway=.3, leadr=[(0, LOW_R), (12, (*LOW_R[:6], 0)), (80, (*LOW_R[:6], 0))], leadl=[(0, LOW_L), (12, (*LOW_L[:6], 0)), (80, (*LOW_L[:6], 0))], rolll=[(0, 0), (14, 0), (40, -60), (80, -60)]),
    "die_2": dict(ARMS, upright=[(0, .8), (30, .5), (60, 0), (104, 0)], motion="die_knees", frames=(8, 112), way=.9, yaw=0, release=(26, 36), throw=(-.003, -.001, .003), knees=True, leadr=[(0, LOW_R), (24, (*LOW_R[:6], 0)), (104, (*LOW_R[:6], 0))], leadl=[(0, LOW_L), (24, (*LOW_L[:6], 0)), (104, (*LOW_L[:6], 0))], rolll=[(0, 0), (30, 0), (60, 70), (104, 70)]),
}
