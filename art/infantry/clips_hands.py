"""Clips of a figure with a different thing in each hand: pistol, syringe gun, microphone or detonator in the right fist (the weapon), a tool or nothing in the left. Generated motions for
trunk and legs, the arms led by hand (rig directions: upper arm, forearm, share; x to his left, -y to the front, z up; as seen from the way the chest faces). Used by anim.py; 30 frames a second."""
from clips_rifle import ELBOW, K, READY

A = dict(free=True, close=.10, lift=(1.2, 1.6), gun=[K(0, READY)])
LOW_R, LOW_L = (-.42, -.25, -.85, .05, -.95, .05, .9), (.42, -.12, -.88, .12, -.75, -.45, .85)          # the pistol ready at the hip, the tool low
AIM_R = (-.30, -.95, -.02, .04, -1, .06, 1)          # the arm straight at the enemy
POINT_L = (.55, -.80, .30, .0, -.95, .40, 1)
BACK_L, HIT_L, END_L = (.85, .35, .45, .1, .35, 1, 1), (.35, -.95, .25, -.1, -.95, .15, 1), (.25, -.75, -.6, -.35, -.75, -.6, 1)
STAND = dict(A, upright=.6, stance=.25, tall=1.0, yaw=0)
DIE = dict(A, lay=(14, 20))
CLIPS = {
    "idle_1": dict(STAND, motion="idle", frames=(0, 100), loop=14, leadr=[(0, LOW_R)], leadl=[(0, LOW_L), (50, (.45, -.2, -.85, .1, -.85, -.3, .85)), (100, LOW_L)], look=[(0, (0, 0)), (22, (0, 0)), (34, (0, 22)), (58, (0, 24)), (72, (0, -12)), (90, (0, -10)), (100, (0, 0))]),
    "idle_2": dict(STAND, motion="idle", frames=(30, 145), loop=14, leadr=[(0, LOW_R)], leadl=[(0, LOW_L), (28, LOW_L), (42, POINT_L), (66, (.50, -.82, .24, .0, -.95, .36, 1)), (84, LOW_L), (115, LOW_L)], look=[(0, (0, 0)), (30, (0, 8)), (42, (-4, 6)), (70, (-4, 4)), (90, (0, -14)), (115, (0, 0))]),
    "run_1": dict(A, upright=.15, motion="run_fall", cycle=(40, 200), stride=1.35, sink=-.012, head=.6, leadr=[(0, (-.45, -.1, -.85, .15, -.9, .2, .7))], leadl=[(0, (.5, .1, -.85, .0, -.85, -.1, .45))]),
    "fire": dict(STAND, upright=.5, motion="fire", frames=(0, 54), loop=10, stance=.5, tall=.985, turn=-4, head=.8, leadr=[(0, AIM_R)], leadl=[(0, (.55, .05, -.8, .15, -.7, -.3, .9))], kick=[4, 16, 28, 40]),
    "cast": dict(STAND, motion="idle", frames=(0, 64), leadr=[(0, LOW_R), (12, (-.55, -.25, .6, .1, -.25, 1, 1)), (34, (-.5, -.3, .65, .15, -.3, 1, 1)), (46, AIM_R), (64, LOW_R)], leadl=[(0, LOW_L), (14, (.8, -.4, -.1, .5, -.6, .6, 1)), (40, (.8, -.4, -.1, .5, -.6, .6, 1)), (64, LOW_L)], look=[(0, (0, 0)), (14, (-14, -8)), (36, (-12, -8)), (50, (0, 0)), (64, (0, 0))]),
    "melee_1": dict(A, upright=.5, motion="stab", frames=(18, 70), way=.8, yaw=8, head=.8, leadr=[(0, LOW_R), (12, (-.6, .1, -.8, -.1, -.8, -.2, .9)), (52, LOW_R)], leadl=[(0, LOW_L), (11, BACK_L), (15, (.6, -.45, .75, .1, -.4, .9, 1)), (19, HIT_L), (23, END_L), (32, END_L), (52, LOW_L)]),
    "melee_2": dict(A, upright=.5, motion="claw", frames=(26, 74), way=.8, yaw=0, head=.8, leadl=[(0, LOW_L), (48, LOW_L)], leadr=[(0, LOW_R), (9, (-.85, .2, .35, -.2, .1, 1, 1)), (13, (-.7, -.3, .5, .0, -.3, 1, 1)), (18, (-.25, -.95, .15, .25, -.95, -.05, 1)), (22, (-.15, -.85, -.35, .4, -.8, -.4, 1)), (30, (-.3, -.7, -.6, .2, -.9, -.3, .9)), (48, LOW_R)]),
    "die_1": dict(DIE, rolll=[(0, 0), (12, 0), (40, -80), (78, -80)], motion="run_fall", frames=(314, 392), way=.30, release=(8, 15), throw=(-.002, -.001, .004), tilt=[(0, 0), (30, 0), (52, 14), (80, 14)], aim="back"),
    "die_2": dict(DIE, motion="die_knees", frames=(8, 112), way=.9, yaw=0, release=(26, 36), throw=(-.003, -.001, .003), knees=True),
    "die_3": dict(DIE, rolll=[(0, 0), (14, 0), (40, 80), (94, 80)], motion="die_spin", frames=(6, 100), way=.9, yaw=0, release=(16, 24), throw=(-.002, -.002, .004), knees=True),
}
