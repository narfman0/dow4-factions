"""Clips of an officer with a pistol in his right fist and a sword in his left (Company Commander, Commissar, Marshal, leader of a squad): generated motions for trunk and legs, both arms led by hand as in
clips_hands.py (x to his left, -y ahead, z up; upper arm, forearm, share). The sword stands half way between the forearm's direction and across it, so it points ahead and up when the arm is level. 30 frames a second."""
import clips_hands as C
from clips_rifle import ELBOW, K, READY

LOW_R, AIM_R = C.LOW_R, C.AIM_R; LOW_L = (.45, .05, -.90, .22, -.40, -.90, 1)          # the sword low beside him, point ahead and down
GUARD = (.45, -.25, -.85, .05, -.85, .10, 1)
A = dict(C.A, close=.12); STAND = dict(A, upright=.8, stance=.25, tall=1.0, yaw=0); BACK_R = (-.55, .45, -.65, -.25, -.55, -.75, 1)
DIE = dict(A, lay=(14, 20))
CLIPS = {
    "idle_1": dict(STAND, motion="idle", frames=(0, 100), loop=14, leadr=[(0, LOW_R)], leadl=[(0, LOW_L), (50, (.47, .03, -.90, .25, -.44, -.88, 1)), (100, LOW_L)], look=[(0, (-3, 0)), (22, (-3, 0)), (34, (-3, 24)), (58, (-3, 26)), (72, (-3, -14)), (90, (-3, -12)), (100, (-3, 0))]),
    # he points the sword at the enemy and looks along his line
    "idle_2": dict(STAND, motion="idle", frames=(30, 145), loop=14, leadr=[(0, LOW_R)], leadl=[(0, LOW_L), (24, LOW_L), (38, (.50, -.80, -.25, .10, -1, -.55, 1)), (66, (.52, -.80, -.22, .05, -1, -.52, 1)), (86, LOW_L), (115, LOW_L)], look=[(0, (-3, 0)), (32, (-3, 6)), (44, (-2, 26)), (62, (-2, 28)), (88, (-3, -10)), (115, (-3, 0))]),
    "run_1": dict(A, upright=.45, motion="run_fall", cycle=(40, 200), stride=1.45, sink=-.012, head=.75, leadr=[(0, (-.45, .05, -.85, .05, -.9, .05, .75))], leadl=[(0, (.55, .40, -.75, .42, -.18, -.90, .85))]),
    "fire": dict(STAND, upright=.7, motion="fire", frames=(0, 54), loop=10, stance=.5, tall=.985, turn=8, head=.9, leadr=[(0, AIM_R)], leadl=[(0, (.60, .25, -.75, .35, -.45, -.75, 1))], kick=[4, 22, 40]),
    "fire_2": dict(STAND, upright=.7, motion="fire", frames=(29, 89), loop=10, stance=.5, tall=.985, turn=8, head=.9, leadr=[(0, AIM_R)], leadl=[(0, (.60, .25, -.75, .35, -.45, -.75, 1))], kick=[6, 16, 46]),
    # the order to attack: the sword goes up, and ahead
    "cast": dict(STAND, motion="idle", frames=(0, 70), over=True, leadr=[(0, LOW_R)], leadl=[(0, LOW_L), (14, (.60, -.45, .55, .12, -.45, .90, 1)), (36, (.58, -.45, .58, .10, -.42, .92, 1)), (46, (.35, -.95, .10, .0, -1, -.35, 1)), (58, (.35, -.95, .05, .0, -1, -.40, 1)), (70, LOW_L)], look=[(0, (-3, 0)), (14, (-12, 6)), (34, (-12, 6)), (48, (-2, 0)), (70, (-3, 0))]),
    # from above
    "melee_1": dict(A, over=True, upright=.65, motion="stab", frames=(18, 70), way=.8, yaw=8, head=.85, leadr=[(0, LOW_R), (20, BACK_R), (52, LOW_R)],
                    leadl=[(0, GUARD), (10, (.70, .10, .60, .15, .20, 1, 1)), (14, (.60, -.35, .75, .10, -.30, .95, 1)), (18, (.35, -.95, .20, -.05, -.95, .15, 1)), (22, (.28, -.85, -.50, -.25, -.85, -.70, 1)), (31, (.30, -.75, -.60, -.25, -.80, -.70, 1)), (52, GUARD)]),
    # out and back to his left, across the enemy at chest height
    "melee_2": dict(A, upright=.65, motion="stab", frames=(18, 70), way=.8, yaw=8, head=.85, leadr=[(0, LOW_R), (20, BACK_R), (52, LOW_R)], rolll=[(0, 0), (9, 70), (24, 80), (34, 60), (52, 0)],
                    leadl=[(0, GUARD), (9, (.95, .10, .05, .80, .25, .15, 1)), (13, (.95, -.15, .10, .85, -.10, .15, 1)), (18, (.60, -.85, .0, .15, -.98, -.05, 1)), (22, (.20, -.95, -.15, -.75, -.62, -.15, 1)), (31, (.25, -.80, -.45, -.60, -.60, -.30, 1)), (52, GUARD)]),
    # a thrust, the whole body behind it
    "melee_3": dict(A, upright=.65, motion="stab", frames=(18, 70), way=1., yaw=8, head=.85, leadr=[(0, LOW_R), (20, BACK_R), (52, LOW_R)],
                    leadl=[(0, GUARD), (10, (.45, .70, -.55, .10, -.75, -.65, 1)), (14, (.45, .60, -.60, .05, -.75, -.65, 1)), (20, (.30, -.95, -.05, .00, -.85, -.55, 1)), (27, (.30, -.95, -.08, .00, -.85, -.55, 1)), (37, (.45, .10, -.80, .15, -.85, -.35, 1)), (52, GUARD)]),
    "die_1": dict(DIE, rolll=[(0, 0), (12, 0), (40, -80), (78, -80)], motion="run_fall", frames=(314, 392), way=.30, release=(8, 15), throw=(-.002, -.001, .004), tilt=[(0, 0), (30, 0), (52, 14), (80, 14)], aim="back"),
    "die_2": dict(DIE, motion="die_knees", frames=(8, 112), way=.9, yaw=0, release=(26, 36), throw=(-.003, -.001, .003), knees=True, rolll=[(0, 0), (26, 0), (60, 70), (104, 70)]),
    "die_3": dict(DIE, rolll=[(0, 0), (14, 0), (40, 60), (94, 60)], motion="die_spin", frames=(6, 100), way=.9, yaw=0, release=(16, 24), throw=(-.002, -.002, .004), knees=True),
}
