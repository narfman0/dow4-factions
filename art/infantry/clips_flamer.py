"""Clips of a soldier with a flame gun in both hands: as clips_rifle.py, but the jet is one long burst from the hip that sweeps from side to side, and in close combat he strikes with the heavy barrel."""
import clips_rifle as R
from clips_rifle import ELBOW, K, READY

LOW = dict(READY, G=(-.120, -.175, .560), M=(.72, -.62, -.22), T=(.10, .15, 1))          # carried low before him, the nozzle down to his left
JET = dict(G=(-.150, -.130, .575), M=(.04, -1, -.03), T=(0, 0, 1), w=1.)
BURN = dict(motion="fire", loop=10, yaw=0, stance=.55, tall=.975, upright=.55, turn=-20, head=.9, chin=6)
CLIPS = {**R.CLIPS,
    "idle_1": {**R.CLIPS["idle_1"], "gun": [K(0, LOW), K(50, LOW, G=(-.120, -.180, .550)), K(100, LOW)], "upright": .65},
    "idle_2": {**R.CLIPS["idle_2"], "gun": [K(0, LOW), K(24, LOW), K(42, LOW, M=(.85, -.45, .25), G=(-.110, -.185, .590)), K(78, LOW, M=(.85, -.45, .25), G=(-.110, -.185, .590)), K(98, LOW), K(115, LOW)]},
    "idle_3": {**R.CLIPS["idle_3"], "gun": [K(0, LOW), K(45, LOW, M=(.60, -.75, -.20)), K(90, LOW)]},
    "run_1": {**R.CLIPS["run_1"], "gun": [K(0, LOW, G=(-.115, -.185, .590), M=(.80, -.50, .18))]},
    "fire": dict(BURN, frames=(0, 54), gun=[K(0, JET), K(14, JET, M=(.20, -1, -.02)), K(40, JET, M=(-.14, -1, -.04)), K(54, JET)]),
    "fire_2": dict(BURN, frames=(29, 89), gun=[K(0, JET), K(16, JET, M=(-.16, -1, -.02)), K(44, JET, M=(.18, -1, -.05)), K(60, JET)]),
}
