"""Clips of a hunched brute with a very heavy gun that hangs low at his right hip, the left hand on a handle on its top (Chaos: Havoc). Places and directions as in clips_rifle.py; G is lower there than for
a rifle, because the handle stands a hand's length above the grip."""
from clips_rifle import CLIPS as RIFLE, ELBOW as E_, K
LOW = dict(G=(-.185, -.115, .455), M=(.72, -.70, -.10), T=(.10, .10, 1), w=.75)          # braced against the weight, the barrels out to his left and a little down
UP = dict(G=(-.175, -.115, .480), M=(.74, -.66, .20), T=(-.05, .20, 1), w=.75)
LOPE = dict(G=(-.180, -.100, .480), M=(.72, -.68, .12), T=(.05, .10, 1), w=.6)
AIM = dict(G=(-.170, -.085, .475), M=(.04, -1, .02), T=(.05, .05, 1), w=1.)
S = dict(motion="prowl", yaw=0, loop=16, stance=.68, tall=.93, upright=.2)
FIRE = dict(motion="fire", loop=10, yaw=0, stance=.70, tall=.93, upright=.12, turn=-34, head=.8)
CLIPS = {
    "idle_1": dict(S, frames=(0, 120), gun=[K(0, LOW), K(60, LOW, G=(-.190, -.115, .440)), K(120, LOW)], look=[(0, (-12, 0)), (26, (-12, 0)), (40, (-14, 24)), (70, (-12, 26)), (88, (-12, -16)), (108, (-12, -12)), (120, (-12, 0))]),
    "idle_2": dict(S, frames=(70, 200), gun=[K(0, LOW), K(30, LOW), K(48, UP), K(84, UP), K(106, LOW), K(130, LOW)], look=[(0, (-12, 0)), (30, (-4, 6)), (48, (0, 16)), (80, (0, 14)), (100, (-14, -18)), (130, (-12, 0))]),
    "run_1": dict(motion="lope", cycle=(38, 96), stride=1.2, sink=-.010, gun=[K(0, LOPE)], head=.75, chin=6),
    "fire": dict(FIRE, frames=(0, 54), gun=[K(0, AIM)], shots=[4, 22, 40]),
    "fire_2": dict(FIRE, frames=(34, 88), gun=[K(0, AIM), K(20, AIM, M=(.16, -1, .02)), K(40, AIM, M=(-.03, -1, .03)), K(54, AIM)], shots=[6, 14, 36]),
    # the jaw rammed into the enemy, the whole weight behind it
    "melee_1": dict(motion="melee_a", frames=(4, 62), way=.8, aim="lunge", turn=-24, head=.7, gun=[K(0, LOW), K(9, AIM, G=(-.200, -.010, .480), M=(.14, -1, .04)), K(15, AIM, G=(-.200, .005, .490), M=(.10, -1, .06)), K(21, AIM, G=(-.160, -.160, .520), M=(.02, -1, .08)), K(31, AIM, G=(-.160, -.160, .520), M=(.02, -1, .06)), K(46, AIM, M=(.35, -.93, -.02), w=.8), K(58, LOW)]),
    # the barrels swung like a beam, from his right to his left
    "melee_2": dict(motion="claw", frames=(26, 74), way=.8, yaw=0, turn=-10, head=.7, gun=[K(0, LOW), K(9, AIM, M=(-.10, -.98, .22)), K(14, AIM, G=(-.185, -.070, .500), M=(-.42, -.88, .24)), K(18, AIM, G=(-.170, -.110, .500), M=(.15, -.98, .12)), K(22, AIM, G=(-.165, -.120, .490), M=(.75, -.66, .02)), K(26, AIM, G=(-.165, -.120, .480), M=(.90, -.42, -.02)), K(36, LOW, M=(.86, -.50, -.04)), K(48, LOW)]),
    **{k: dict(RIFLE[k], gun=[K(0, LOW)]) for k in ("die_1", "die_2", "die_3")},
}
ELBOW = {"r": (.70, .85, -.45), "l": (.80, -.10, -.70)}
