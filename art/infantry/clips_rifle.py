"""Clips of a soldier with a rifle in both hands: generated motions for trunk and legs, the weapon led by tables. Used by anim.py for every figure of the same build and weapon.

Places are in the figure's rest pose (height 1.0, facing -Y, his left at +X) and go with the chest; directions likewise. G = where the right fist holds the grip, M = where the
muzzle points, T = where the top of the weapon points, w = 0 goes with the chest .. 1 keeps its direction in the world. Frames are 30 a second."""

READY = dict(G=(-.085, -.190, .625), M=(.95, -.12, -.20), T=(.10, .30, 1), w=.0)          # level across the body: its side faces the enemy and the player
PORT = dict(G=(-.100, -.195, .605), M=(.82, -.15, .50), T=(-.45, -.20, .80), w=.0)         # across the chest, muzzle up to his left
AIM = dict(G=(-.120, -.140, .610), M=(.06, -1, .02), T=(0, .05, 1), w=1.)                  # level at the hip, the chest turned so that the left hand gets there
K = lambda f, d, **o: (f, {**d, **o})

CLIPS = {
    # motion, first and last frame; way = how much of the walked way stays; yaw = turn so that he faces his enemy
    "idle_1": dict(motion="idle", frames=(0, 100), loop=14, yaw=0, stance=.22, tall=1.0, upright=.55, gun=[K(0, READY), K(50, READY, G=(-.125, -.208, .606)), K(100, READY)], look=[(0, (0, 0)), (22, (0, 0)), (34, (0, 22)), (58, (0, 24)), (72, (0, -12)), (90, (0, -10)), (100, (0, 0))]),
    "idle_2": dict(motion="idle", frames=(30, 145), loop=14, yaw=0, stance=.22, tall=1.0, upright=.55, gun=[K(0, READY), K(24, READY), K(38, PORT), K(80, PORT), K(96, READY), K(115, READY)], look=[(0, (0, 0)), (30, (6, 8)), (42, (14, 14)), (74, (14, 12)), (90, (0, -14)), (115, (0, 0))]),
    "idle_3": dict(motion="idle", frames=(50, 140), loop=14, yaw=0, stance=.22, tall=1.0, upright=.55, gun=[K(0, READY), K(45, READY, G=(-.120, -.205, .612), M=(.92, -.20, -.10)), K(90, READY)], look=[(0, (0, 0)), (20, (0, -26)), (44, (2, -28)), (62, (0, 8)), (90, (0, 0))]),
    "run_1": dict(motion="run_fall", cycle=(40, 200), stride=1.35, sink=-.012, gun=[K(0, PORT)], head=.5),
    "fire": dict(motion="fire", frames=(0, 54), loop=10, yaw=0, stance=.45, tall=.985, upright=.4, turn=-16, gun=[K(0, AIM)], shots=[3, 8, 13, 24, 29, 34, 39], head=.8),
    "fire_2": dict(motion="fire", frames=(34, 88), loop=10, yaw=0, stance=.45, tall=.985, upright=.4, turn=-16, gun=[K(0, AIM), K(20, AIM, M=(.20, -1, .02)), K(40, AIM, M=(0, -1, .03)), K(54, AIM)], shots=[4, 9, 20, 25, 30, 42, 47], head=.8),
    "melee_1": dict(motion="melee_a", frames=(4, 60), way=.75, aim="lunge", gun=[K(0, AIM, w=.5), K(8, AIM, G=(-.175, -.06, .600), M=(.05, -1, .05), w=.8), K(16, AIM, G=(-.165, -.10, .620), w=.9), K(22, AIM, G=(-.110, -.245, .700), M=(.10, -1, .10), w=1.), K(32, AIM, G=(-.110, -.245, .700), M=(.10, -1, .08), w=1.), K(46, AIM, w=.7), K(56, AIM, w=.5)], head=.7),
    "melee_2": dict(motion="melee_b", frames=(6, 66), way=.75, yaw=0, gun=[K(0, AIM, w=.4), K(12, AIM, G=(-.185, -.10, .700), M=(-.15, -.75, .65), T=(-.6, -.3, .6), w=.0), K(18, AIM, G=(-.180, -.10, .720), M=(-.30, -.70, .65), T=(-.7, -.3, .5), w=.0), K(25, AIM, G=(-.060, -.235, .650), M=(.75, -.66, .05), T=(0, -.1, 1), w=.0), K(32, AIM, G=(-.050, -.230, .630), M=(.95, -.25, -.20), T=(.1, -.1, 1), w=.0), K(46, AIM, M=(.35, -1, -.1), w=.2), K(60, AIM, w=.4)], head=.6),
    "die_1": dict(motion="run_fall", frames=(314, 392), way=.30, gun=[K(0, READY)], release=(8, 15), throw=(-.002, -.001, .004), tilt=[(0, 0), (30, 0), (52, 14), (80, 14)], aim="back"),
    "die_2": dict(motion="die_knees", frames=(8, 112), way=.9, yaw=0, gun=[K(0, READY)], release=(26, 36), throw=(-.003, -.001, .003), knees=True),
    "die_3": dict(motion="die_spin", frames=(6, 100), way=.9, yaw=0, gun=[K(0, READY)], release=(16, 24), throw=(-.002, -.002, .004), knees=True),
}
ELBOW = {"r": (.75, .75, -.55), "l": (.85, .25, -.75)}
