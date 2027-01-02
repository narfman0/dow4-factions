"""Clips of a hunched brute with a heavy rifle in both hands (Chaos infantry). Places and directions as in clips_rifle.py; what is not named here is taken over from there."""
from clips_rifle import CLIPS as RIFLE, ELBOW, K
LOW = dict(G=(-.150, -.215, .560), M=(.93, -.30, -.22), T=(.10, -.45, 1), w=.35)          # low across the thighs, the side towards the enemy
LOPE = dict(G=(-.150, -.200, .600), M=(.90, -.30, .18), T=(-.10, -.40, 1), w=.2)
AIM = dict(G=(-.150, -.150, .640), M=(.06, -1, .02), T=(0, .05, 1), w=1.)
S = dict(stance=.62, tall=.94, upright=.2)
CLIPS = {
    "idle_1": dict(motion="prowl", frames=(0, 120), loop=16, yaw=0, **S, gun=[K(0, LOW), K(60, LOW, G=(-.165, -.215, .545)), K(120, LOW)], look=[(0, (-12, 0)), (26, (-12, 0)), (40, (-14, 26)), (70, (-12, 28)), (88, (-12, -16)), (108, (-12, -12)), (120, (-12, 0))]),
    "idle_2": dict(motion="prowl", frames=(70, 200), loop=16, yaw=0, **S, gun=[K(0, LOW), K(30, LOW), K(46, LOPE, G=(-.150, -.215, .625), M=(.80, -.30, .50)), K(84, LOPE, G=(-.150, -.215, .625), M=(.80, -.30, .50)), K(104, LOW), K(130, LOW)], look=[(0, (-12, 0)), (30, (-4, 6)), (46, (0, 14)), (80, (0, 12)), (100, (-14, -18)), (130, (-12, 0))]),
    "idle_3": dict(motion="prowl", frames=(130, 240), loop=16, yaw=0, **S, gun=[K(0, LOW), K(55, LOW, M=(.90, -.38, -.10)), K(110, LOW)], look=[(0, (-12, 0)), (22, (-14, -28)), (50, (-16, -30)), (72, (-12, 10)), (110, (-12, 0))]),
    "run_1": dict(motion="lope", cycle=(38, 96), stride=1.2, sink=-.006, gun=[K(0, LOPE)], head=.75, chin=6),
    **{k: dict(v) for k, v in RIFLE.items() if not k.startswith(("idle", "run"))},
}
for k in ("fire", "fire_2"): CLIPS[k].update(stance=.62, tall=.95, upright=.15); CLIPS[k]["gun"] = [(f, {**d, "G": AIM["G"]}) for f, d in CLIPS[k]["gun"]]
