"""Clips of a line soldier with a long rifle and a bayonet (Death Korps): as clips_rifle.py, but he fires from the shoulder, aimed shots and not bursts, and carries the rifle steeper, so that the long barrel stays out of his neighbour."""
import clips_rifle as R
from clips_rifle import ELBOW, K, PORT, READY

AIM = dict(G=(-.088, -.155, .752), M=(.0, -1, .0), T=(0, .0, 1), w=1.)          # butt in the shoulder, cheek over the stock
LOW = dict(G=(-.105, -.160, .640), M=(.30, -.90, -.25), T=(.05, 0, 1), w=.6)
HIGH = dict(PORT, M=(.62, -.20, .75), T=(-.60, -.25, .60))
AIMED = dict(motion="fire", loop=10, yaw=0, stance=.55, tall=.985, upright=.75, turn=-34, head=.95, chin=9)
CLIPS = {**R.CLIPS,
    "idle_1": {**R.CLIPS["idle_1"], "gun": [K(0, HIGH), K(50, HIGH, G=(-.110, -.200, .600)), K(100, HIGH)], "upright": .7},
    "run_1": {**R.CLIPS["run_1"], "gun": [K(0, HIGH)]},
    "fire": dict(AIMED, frames=(0, 54), gun=[K(0, AIM)], shots=[4, 22, 40]),
    "fire_2": dict(AIMED, frames=(29, 89), gun=[K(0, AIM), K(8, AIM), K(18, AIM, M=(.14, -1, .0)), K(34, AIM, M=(.10, -1, .01)), K(46, AIM), K(60, AIM)], shots=[6, 26, 50]),
}
