"""Clips of a brute with a two-handed hammer (Abominant): generated motions for trunk and legs, the hammer led by tables, both hands on the shaft. M points from the right fist (near the end
of the shaft) to the head, T is the long side of the head. Places as in clips_rifle.py."""
from clips_run import run, swing
from rig import V
from clips_rifle import K
ELBOW = {"r": (.85, .45, -.55), "l": (.85, .25, -.60)}

READY = dict(G=(-.205, -.190, .455), M=(.95, -.22, .16), T=(-.15, .05, .98), w=.0)          # across the body, the head before his left shoulder
REST = dict(G=(-.190, -.200, .520), M=(.60, -.45, -.62), T=(.55, .30, .75), w=.0)           # the head hangs low
STAND = dict(motion="heavyidle", yaw=0, stance=.55, upright=.3)
CLIPS = {
    "idle_1": dict(STAND, frames=(0, 120), loop=16, gun=[K(0, READY), K(60, READY, G=(-.215, -.180, .458)), K(120, READY)], look=[(0, (-4, 0)), (24, (-4, 0)), (40, (-4, 24)), (66, (-4, 26)), (84, (-6, -16)), (104, (-6, -14)), (120, (-4, 0))]),
    "idle_2": dict(STAND, frames=(50, 170), loop=16, gun=[K(0, READY), K(30, REST), K(84, REST, G=(-.195, -.195, .510)), K(108, READY), K(120, READY)], look=[(0, (-4, 0)), (30, (2, 12)), (60, (-10, -20)), (88, (-10, -18)), (120, (-4, 0))]),
    "run_1": run(21, .080, lambda R, P, t, s: dict(gun=[V((-.200, -.200, .500 + .012 * s)), V((.90, -.20, .36 + .05 * s)), V((-.36, .05, .90)), 0.], free={"l": 0., "r": 0.}), lean=13, lift=.12, roll=5, yaw=9, width=.8, stand=.32, bob=.02, fore=.05, sink=.02, heel=50),
    # from over his head into the ground. Between two keys M and T go straight, so neither may point the other way in the next key: the hammer would turn round within a frame
    "melee_1": dict(over=True, motion="heavyslam", frames=(12, 92), way=.9, yaw=0, head=.5, chin=6, gun=[K(0, READY), K(10, READY, G=(-.190, -.215, .640), M=(.45, .15, .88), T=(-.60, .60, .25)), K(20, READY, G=(-.100, -.190, .965), M=(.05, .50, .85), T=(0, .85, -.5)), K(25, READY, G=(-.085, -.220, .990), M=(0, .15, .98), T=(0, .98, -.15)),
                    K(28, READY, G=(-.075, -.300, .930), M=(.02, -.60, .80), T=(0, .8, .6)), K(31, READY, G=(-.070, -.380, .820), M=(.05, -.98, .15), T=(0, .15, .98), w=1.), K(35, READY, G=(-.070, -.380, .760), M=(.05, -.98, -.17), T=(0, -.17, .98), w=1.), K(50, READY, G=(-.080, -.370, .750), M=(.05, -.98, -.17), T=(0, -.17, .98), w=1.), K(66, READY, G=(-.150, -.300, .560), M=(.60, -.78, .05), T=(-.05, 0, 1), w=1.), K(80, READY)]),
    # from behind his right shoulder across the enemy, down to his left
    "melee_2": dict(over=True, motion="claw", frames=(22, 74), way=.8, yaw=0, upright=.4, head=.8, chin=-4, gun=[K(0, READY), K(5, READY, G=(-.200, -.230, .500), M=(.60, -.35, .72), T=(-.75, .05, .65)), K(10, READY, G=(-.230, -.170, .600), M=(-.05, .05, 1), T=(-1, 0, -.05)), K(14, READY, G=(-.250, -.120, .640), M=(-.42, .38, .82), T=(-.85, -.1, -.4)), K(17, READY, G=(-.250, -.140, .650), M=(-.45, .30, .84), T=(-.85, -.1, -.4)),
                    K(21, READY, G=(-.200, -.280, .680), M=(-.25, -.75, .60), T=(-.95, .1, -.25)), K(25, READY, G=(-.110, -.330, .580), M=(.25, -.95, -.15), T=(-.95, -.25, -.05)), K(30, READY, G=(-.070, -.310, .520), M=(.72, -.62, -.32), T=(-.65, -.75, 0)), K(40, READY, G=(-.110, -.270, .490), M=(.88, -.42, -.15), T=(-.35, -.55, .6)), K(52, READY)]),
    "die_1": dict(motion="heavyfall", frames=(0, 92), way=.9, yaw=0, gun=[K(0, READY)], release=(10, 20), throw=(.004, -.002, .004), close=.3),
    "die_2": dict(motion="die_knees", frames=(8, 112), way=.9, yaw=0, gun=[K(0, READY)], release=(26, 38), throw=(.003, -.003, .002), knees=True, close=.3),
}
