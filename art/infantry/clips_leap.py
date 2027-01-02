"""The clawed fighter of clips_claw.py who leaps: the way off the ground, the flight and the landing out of one generated leap ("jump" in mapping.json). Used by anim.py; 30 frames a second."""
import clips_claw as C
from clips_rifle import ELBOW

UP = C.UP; LEAP = dict(C.ARMS, upright=.35, motion="leap", way=0, yaw=-14, head=.8, chin=-18)
CLIPS = {**C.CLIPS,
    "jump_up": dict(LEAP, frames=(10, 44), arml=[(0, .8), (20, .95)], armr=[(0, .6), (34, .2)], arm3=[(0, (0, 0, 0, 0, 0)), (34, (-25, 0, 15, 0, 0))]),
    "jump_fly": dict(LEAP, frames=(40, 50), arml=[(0, .95)], armr=[(0, .2)], arm3=[(0, (-25, 0, 15, 0, 0))]),
    "jump_land": dict(LEAP, frames=(48, 92), arml=[(0, .95), (8, .6), (44, .95)], armr=[(0, .2), (44, .75)], arm3=[(0, (-25, 0, 15, 0, 0)), (12, (20, 0, 20, 0, 0)), (44, (0, 0, 0, 0, 0))]),
}
