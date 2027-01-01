"""Clips of a clawed fighter with a blade in the right fist: generated motions for trunk, legs and both arms; "armr" and "arml" say how far an arm keeps to the way it is held at rest
(the Acolyte's great claw stays raised beside his head until it strikes), "arm3" leads a third arm with a pistol. Used by anim.py; frames are 30 a second. Falls are those of clips_rifle.py."""
from clips_rifle import ELBOW, K, READY

UP = (-26, 0)          # chin up: the body is bent, the eyes are not
ARMS = dict(free=True, lift=(1.2, 1.6), gun=[K(0, READY)])
CLIPS = {
    "idle_1": dict(ARMS, upright=.9, motion="idle", frames=(8, 112), loop=14, yaw=0, armr=[(0, .75)], arml=[(0, .95), (50, .85), (104, .95)], look=[(0, UP), (22, UP), (34, (-24, 24)), (58, (-24, 26)), (74, (-26, -14)), (92, (-26, -12)), (104, UP)]),
    "idle_2": dict(ARMS, upright=.9, motion="idle", frames=(20, 110), loop=14, yaw=0, armr=[(0, .75), (30, .4), (60, .4), (90, .75)], arml=[(0, .95), (30, .7), (60, .75), (90, .95)], arm3=[(0, (0, 0, 0, 0, 0)), (30, (18, 0, 35, -10, 20)), (60, (14, 0, 30, -10, -10)), (90, (0, 0, 0, 0, 0))], look=[(0, UP), (28, (-18, -22)), (60, (-18, -18)), (90, UP)]),
    "run_1": dict(ARMS, upright=.6, motion="run", cycle=(2, 44), head=.9, chin=-22, armr=[(0, .45)], arml=[(0, .7)], arm3=[(0, (-15, 0, 10, 0, 0))], sway=2),
    # the third hand holds a pistol: the donor shoots on his way to the enemy
    "fire": dict(ARMS, upright=.9, motion="idle", frames=(24, 78), loop=12, yaw=0, armr=[(0, .6)], arml=[(0, .95)], arm3=[(0, (38, -10, 84, -36, 88))], sway=.15, shots=[3, 9, 15, 31, 37, 43], look=[(0, (-24, 0))]),
    # he draws back to his right and comes round to his left: a chop with the blade. The other motion turns the other way: the claw.
    "melee_1": dict(ARMS, upright=.6, motion="claw", frames=(26, 74), way=.8, yaw=0, head=.9, chin=-22, arml=[(0, .95)], armr=[(0, .75)],
                    leadr=[(0, (-.6, -.3, -.6, -.5, -.7, -.3, 0)), (9, (-.8, .15, .45, -.25, .15, 1, 1)), (13, (-.7, -.2, .5, -.1, -.1, 1, 1)), (18, (-.25, -.95, .05, .2, -.95, -.25, 1)), (22, (-.15, -.85, -.4, .35, -.8, -.5, 1)), (30, (-.3, -.7, -.6, .2, -.9, -.3, .9)), (48, (-.6, -.3, -.6, -.5, -.7, -.3, 0))],
                    arm3=[(0, (0, 0, 0, 0, 0)), (12, (-15, 0, 10, 0, 0)), (20, (40, -15, 55, -20, 10)), (34, (15, 0, 25, -10, 10)), (48, (0, 0, 0, 0, 0))]),
    "melee_2": dict(ARMS, upright=.6, motion="stab", frames=(18, 70), way=.8, yaw=8, head=.9, chin=-22, arml=[(0, .95)], armr=[(0, .75)],
                    leadl=[(0, (.9, 0, -.1, .2, -.3, .9, 0)), (11, (.85, .35, .35, .35, .1, .95, 1)), (15, (.8, -.3, .4, .3, -.5, .8, 1)), (19, (.45, -.85, .15, -.35, -.85, .1, 1)), (23, (.15, -.9, -.25, -.7, -.6, -.4, 1)), (32, (.35, -.8, -.3, -.3, -.8, .1, .9)), (52, (.9, 0, -.1, .2, -.3, .9, 0))],
                    arm3=[(0, (0, 0, 0, 0, 0)), (12, (-20, 10, 10, 0, 0)), (22, (55, -20, 75, -25, 0)), (36, (20, -5, 30, -10, 10)), (52, (0, 0, 0, 0, 0))]),
    "die_1": dict(ARMS, upright=[(0, .8), (16, .3), (30, 0), (78, 0)], motion="run_fall", frames=(314, 392), way=.30, release=(8, 15), throw=(-.002, -.001, .004), tilt=[(0, 0), (30, 0), (52, 14), (80, 14)], aim="back", rolll=[(0, 0), (12, 0), (40, -80), (78, -80)], arml=[(0, .8), (16, .1), (78, .1)], sway=.3),
    "die_2": dict(ARMS, upright=[(0, .8), (30, .5), (60, 0), (104, 0)], motion="die_knees", frames=(8, 112), way=.9, yaw=0, release=(26, 36), throw=(-.003, -.001, .003), knees=True, arml=[(0, .8), (26, .3), (60, .1)], sway=.3),
    "die_3": dict(ARMS, upright=[(0, .8), (22, .4), (40, 0), (94, 0)], motion="die_spin", frames=(6, 100), way=.9, yaw=0, release=(16, 24), throw=(-.002, -.002, .004), knees=True, rolll=[(0, 0), (14, 0), (40, 80), (94, 80)], arml=[(0, .8), (24, .1)], sway=.3),
}
