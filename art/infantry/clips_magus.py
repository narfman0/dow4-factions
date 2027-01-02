"""Clips of the Magus: the staff is led by tables and the right hand follows it, the left arm goes its own way ("free": "l" in anim.py), the beast on his shoulder looks about ("imp")."""
from clips_run import run, swing
import math
from rig import E, V
from clips_rifle import ELBOW, K

STAFF = dict(G=(-.255, -.165, .605), M=(-.02, -.03, 1), T=(0, -1, .03), w=1.)          # stands on the ground beside him
CARRY = dict(G=(-.215, -.215, .585), M=(.10, -.50, .86), T=(0, -.86, -.50), w=.0)
ARM = (.55, -.10, -.82, .35, -.90, -.10, 1); CAST = (.28, -.95, .12, -.02, -1, .16, 1); DRAWN = (.75, .25, -.50, -.25, -.70, .65, 1)
LEFT = dict(free="l", lift=(1.2, 1.6), close=.12); STAND = dict(LEFT, motion="idle", yaw=0, stance=.14, tall=1.0, upright=.85)
IMP = dict(extra=dict(imp=[(0, (0, 0, 0)), (18, (4, 20, 0)), (34, (2, 22, 3)), (50, (-4, -14, -3)), (70, (3, -18, 0)), (90, (0, 0, 0))]))
CLIPS = {
    "idle_1": dict(STAND, **IMP, frames=(0, 110), loop=14, gun=[K(0, STAFF)], leadl=[(0, ARM), (55, (.58, -.14, -.80, .42, -.88, .00, 1)), (110, ARM)], look=[(0, (-2, 0)), (26, (-2, 0)), (40, (-3, 18)), (64, (-3, 20)), (80, (-2, -12)), (98, (-2, -10)), (110, (-2, 0))]),
    # he raises the open hand to his brow and listens to his brood
    "idle_2": dict(STAND, **IMP, frames=(20, 140), loop=14, gun=[K(0, STAFF)], leadl=[(0, ARM), (28, (.55, -.60, -.55, -.30, -.35, .90, 1)), (74, (.55, -.58, -.56, -.34, -.32, .90, 1)), (100, ARM), (120, ARM)], look=[(0, (-2, 0)), (30, (10, 8)), (72, (12, 6)), (96, (-4, -6)), (120, (-2, 0))]),
    "run_1": run(20, .072, lambda R, P, t, s: dict(gun=[V(CARRY["G"]), V(CARRY["M"]), V(CARRY["T"]), 0.], free={"l": 1., "r": 0.}, arml=swing(P, "l", (.60, .25, -.75), (.35, -.80, -.35), -14, s), extra=dict(imp=E(5 * math.sin(4 * math.pi * t))), close=.12),
                 lift=.09, lean=7, width=.6, heel=45, stand=.36),
    # he draws the hand in, the staff comes up, then the open hand thrusts at the enemy and the staff strikes the ground; twice in a round
    "fire": dict(STAND, frames=(0, 60), loop=10, turn=-12, stance=.3, chin=4, look=[(0, (2, 0))],
                 gun=[k for a in (0, 30) for k in (K(a, STAFF, G=(-.275, -.120, .612)), K(a + 9, STAFF, G=(-.290, -.130, .665), M=(-.10, -.16, 1)), K(a + 13, STAFF, G=(-.290, -.140, .665), M=(-.10, -.18, 1)), K(a + 17, STAFF, G=(-.275, -.120, .612)))] + [K(60, STAFF, G=(-.275, -.120, .612))],
                 leadl=[k for a in (0, 30) for k in ((a, CAST), (a + 8, DRAWN), (a + 12, DRAWN), (a + 16, (.26, -.96, .14, -.02, -1, .05, 1)), (a + 21, CAST))] + [(60, CAST)],
                 extra=dict(imp=[(a, v) for a, v in ((0, (8, -6, 0)), (11, (-10, 4, 0)), (17, (16, -8, 0)), (30, (8, -6, 0)), (41, (-10, 4, 0)), (47, (16, -8, 0)), (60, (8, -6, 0)))])),
    # the head of the staff comes round from his right
    "melee_1": dict(LEFT, upright=.75, motion="claw", frames=(26, 74), way=.7, yaw=0, head=.9, chin=-2, leadl=[(0, ARM), (14, (.80, .20, -.55, .60, -.60, -.40, 1)), (48, ARM)],
                    gun=[K(0, CARRY), K(9, CARRY, G=(-.300, -.060, .665), M=(-.75, .30, .60), T=(-.3, -.9, .1)), K(13, CARRY, G=(-.290, -.120, .660), M=(-.90, -.20, .40), T=(-.2, -.9, 0)), K(18, CARRY, G=(-.170, -.265, .640), M=(-.10, -1, .05), T=(.9, 0, 0)), K(23, CARRY, G=(-.110, -.255, .620), M=(.75, -.66, -.05), T=(.6, .7, 0)), K(32, CARRY, G=(-.130, -.240, .610), M=(.55, -.70, .35), T=(.6, .5, 0)), K(48, CARRY)]),
    # from above
    "melee_2": dict(LEFT, upright=.75, motion="stab", frames=(18, 70), way=.8, yaw=8, head=.9, chin=-2, leadl=[(0, ARM), (12, (.60, -.60, .30, .30, -.60, .70, 1)), (20, (.70, .10, -.70, .55, -.60, -.50, 1)), (52, ARM)],
                    gun=[K(0, CARRY), K(10, CARRY, G=(-.245, -.085, .800), M=(-.05, .45, .90), T=(0, -.9, .4)), K(14, CARRY, G=(-.235, -.130, .810), M=(0, .10, 1), T=(0, -1, .1)), K(19, CARRY, G=(-.170, -.280, .650), M=(.05, -1, -.02), T=(0, 0, -1)), K(24, CARRY, G=(-.165, -.275, .600), M=(.05, -.95, -.30), T=(0, .3, -1)), K(34, CARRY, G=(-.190, -.240, .600), M=(.05, -.85, .30), T=(0, -.3, -.9)), K(52, CARRY)]),
    # on his back only: falling forward the wide hem stood up like a tent
    "die_1": dict(LEFT, upright=[(0, .85), (14, .3), (30, 0), (80, 0)], motion="backfall", frames=(24, 104), way=.9, yaw=0, gun=[K(0, STAFF)], release=(12, 20), throw=(-.003, -.001, .003), leadl=[(0, ARM), (12, (*ARM[:6], 0)), (80, (*ARM[:6], 0))], extra=dict(imp=[(0, (0, 0, 0)), (20, (-10, 10, 0)), (50, (12, 0, 8)), (80, (16, 0, 10))])),
}
