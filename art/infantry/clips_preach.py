"""Clips of a preacher with a microphone in the right fist, held at the mouth; the left arm speaks ("close": -1: an arm may come across the chest). Generated motions for trunk and legs, both arms led by hand as in clips_hands.py.
Used by anim.py; 30 frames a second."""
import clips_hands as C
from clips_rifle import ELBOW, K, READY

MIC = (-.45, -.60, -.66, .52, -.30, .80, 1)          # the microphone at the mouth
LOW, OPEN, UP, AHEAD = (.42, -.12, -.88, .12, -.75, -.45, .85), (.85, -.45, -.25, .55, -.70, .45, 1), (.70, -.30, .62, .10, -.20, 1, 1), (.40, -.90, .15, .0, -.95, .25, 1)
A = dict(C.A, close=-1); STAND = dict(A, upright=.5, stance=.3, tall=1.0, loop=14)
CLIPS = {**{k: v for k, v in C.CLIPS.items() if k.startswith("die")},
    "idle_1": dict(STAND, motion="idle", frames=(0, 100), leadr=[(0, (-.45, -.35, -.8, .35, -.75, .45, 1))], leadl=[(0, LOW), (50, (.45, -.2, -.85, .1, -.85, -.3, .85)), (100, LOW)], look=[(0, (0, 0)), (22, (0, 0)), (34, (0, 22)), (58, (0, 24)), (72, (0, -12)), (90, (0, -10)), (100, (0, 0))]),
    "idle_2": dict(STAND, motion="preach", frames=(20, 122), leadr=[(0, MIC)], leadl=[(0, OPEN), (18, UP), (32, UP), (46, OPEN), (62, AHEAD), (78, AHEAD), (92, OPEN), (102, OPEN)], look=[(0, (-4, 0)), (18, (-10, 10)), (40, (-4, 12)), (62, (0, -12)), (84, (-6, -8)), (102, (-4, 0))]),
    "run_1": dict(C.CLIPS["run_1"], leadr=[(0, (-.45, -.25, -.85, .25, -.85, .45, .85))]),
    "fire": dict(STAND, motion="preach", frames=(56, 110), leadr=[(0, MIC)], leadl=[(0, AHEAD), (14, UP), (26, AHEAD), (40, UP), (54, AHEAD)], head=.7, kick=[18, 44]),
    "cast": dict(STAND, loop=0, motion="preach", frames=(14, 104), leadr=[(0, MIC)], leadl=[(0, LOW), (14, UP), (44, UP), (56, AHEAD), (72, AHEAD), (90, LOW)], look=[(0, (0, 0)), (16, (-16, 0)), (46, (-14, 0)), (60, (0, 0)), (90, (0, 0))]),
    "melee_1": C.CLIPS["melee_1"], "melee_2": C.CLIPS["melee_2"],
}
