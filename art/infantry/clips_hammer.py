"""Clips of a brute with a long hammer in both hands (weapon "around": "shaft"): M = where the head of the hammer points, T = away from its striking side, so that the spike goes first.
Generated motions for trunk and legs (those of the clawed fighter for the blows: a generated "overhead smash" hardly moved the trunk), the hammer led by tables. Used by anim.py; 30 frames a second."""
from clips_rifle import ELBOW, K

CARRY = dict(G=(-.215, -.170, .500), M=(.80, -.28, .50), T=(-.45, .10, .85), w=.0)          # across the body, the head up to his left
REST = dict(G=(-.235, -.150, .470), M=(.90, -.35, .18), T=(-.15, .10, 1), w=.0)
over = lambda y, z, **o: dict(M=(.04, y, z), T=(0, z, -y), **o)          # a blow from above: the head goes round in the upright plane before him
side = lambda x, y, z=0, **o: dict(M=(x, y, z), T=(y, -x, 0), **o)          # a sweep from his right to his left
FALL = dict(lay=(34, 40), lift=(1, 1.3))          # a thick body: the shoulders lie high
STAND = dict(loop=14, stance=.35, tall=1.0, yaw=0, upright=.5)
CLIPS = {
    "idle_1": dict(STAND, motion="idle", frames=(0, 100), gun=[K(0, CARRY), K(50, CARRY, G=(-.215, -.175, .485)), K(100, CARRY)], look=[(0, (0, 0)), (22, (0, 0)), (34, (0, 20)), (58, (0, 22)), (72, (0, -12)), (90, (0, -10)), (100, (0, 0))]),
    "idle_2": dict(STAND, motion="idle", frames=(30, 145), gun=[K(0, CARRY), K(24, CARRY), K(40, REST), K(84, REST), K(100, CARRY), K(115, CARRY)], look=[(0, (0, 0)), (30, (4, 8)), (44, (8, -14)), (74, (8, -12)), (92, (0, 10)), (115, (0, 0))]),
    "run_1": dict(motion="run", cycle=(56, 176), stride=1.1, sink=-.01, gun=[K(0, CARRY, G=(-.215, -.175, .530))], head=.6, upright=.2),
    "melee_1": dict(motion="stab", frames=(18, 74), way=.8, yaw=8, head=.7, upright=.4, gun=[K(0, CARRY), K(9, CARRY, **over(.15, 1, G=(-.13, -.15, .74), w=.5)), K(14, CARRY, **over(.55, .85, G=(-.08, -.12, .88), w=.8)), K(18, CARRY, **over(-.35, .95, G=(-.07, -.24, .86), w=1.)), K(21, CARRY, **over(-1, .15, G=(-.06, -.30, .66), w=1.)), K(24, CARRY, **over(-.97, -.22, G=(-.06, -.28, .56), w=1.)), K(33, CARRY, **over(-.97, -.20, G=(-.06, -.28, .56), w=1.)), K(46, CARRY, G=(-.19, -.19, .52), w=.3), K(56, CARRY)]),
    "melee_2": dict(motion="claw", frames=(26, 74), way=.8, yaw=0, head=.7, upright=.4, gun=[K(0, CARRY), K(8, CARRY, **side(-.45, -.45, .75, G=(-.18, -.12, .66), w=.3)), K(13, CARRY, **side(-.95, -.10, .30, G=(-.20, -.10, .62), w=.7)), K(17, CARRY, **side(-.45, -.90, .08, G=(-.12, -.24, .60), w=1.)), K(20, CARRY, **side(.45, -.90, .0, G=(-.05, -.28, .58), w=1.)), K(24, CARRY, **side(.97, -.22, .0, G=(-.04, -.24, .58), w=1.)), K(32, CARRY, **side(.97, -.22, .08, G=(-.07, -.22, .58), w=.8)), K(42, CARRY, w=.2), K(48, CARRY)]),
    "die_1": dict(FALL, motion="run_fall", frames=(314, 392), way=.30, gun=[K(0, CARRY)], release=(8, 15), throw=(-.002, -.001, .004), tilt=[(0, 0), (30, 0), (52, 14), (80, 14)], aim="back"),
    "die_2": dict(FALL, motion="die_knees", frames=(8, 112), way=.9, yaw=0, gun=[K(0, CARRY)], release=(26, 36), throw=(-.003, -.001, .003), knees=True),
    "die_3": dict(FALL, motion="die_spin", frames=(6, 100), way=.9, yaw=0, gun=[K(0, CARRY)], release=(16, 24), throw=(-.002, -.002, .004), knees=True),
}
