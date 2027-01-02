"""A run written by hand for a figure on two legs, for units faster than a generated jog (4 m/s): both feet leave the ground, so the step can be long. run(...) gives a line for a clip table,
see made() in anim.py. way = height of the figure per frame; stand = share of the round a foot is on the ground; lift of the heel; lean in degrees; arms(f, n, swing) = the rest of the pose."""
import math
from rig import E, V, curve, rot
from clips_beast import rest, stride, trunk

TAU = 2 * math.pi


def run(frames, way, arms, stand=.34, lift=.13, lean=9, width=.75, roll=2., yaw=7, heel=62, bob=.016, fore=.02, sink=.012, head=.8, more=None):
    def make(R, f):
        t = f / float(frames); P = rest(R); s, c = math.sin(TAU * t + .6), math.cos(TAU * t + .6); b = math.sin(2 * (TAU * t) - .5); a = way * frames * stand / 2
        P["p"] = V((.006 * c, 0, bob * b - sink)); trunk(P, pel=(lean * .5, yaw * s, roll * c), sp=(lean * .35 + b, -yaw * .9 * s, -roll * .7 * c), ch=(lean * .15, -yaw * 1.1 * s, -roll * .8 * c), ne=(-lean * head * .5 - b, yaw * .6 * s, 0), he=(-lean * head * .5, yaw * .4 * s, 0))
        for d, at, k in (("l", 0., 1), ("r", .5, -1)):
            q = R.J["foot" + d][0]; u = (t - at) % 1; y, z = stride(u, a, lift, stand); P["f" + d] = [V((q.x * width, fore + y, q.z + z)), E(float(curve([(0, -8), (.18, 4), (stand, heel * .6), (stand + .2, heel), (.82, 8), (1, -8)], u)[0])), V((k * .15, -1, .1))]
        P.update(arms(R, P, t, math.sin(TAU * t + .3))); return P
    return dict(make=make, frames=frames + 1, closed=True, way=way, **(more or {}))


def swing(P, d, up, fore, a, s):
    """an arm that hangs from the chest (directions of upper arm and forearm) and swings a degrees"""
    c = P["tr"]["chest"]; m = c @ E(a * s); return m @ V(up).normalized(), m @ E(a * .35 * s) @ V(fore).normalized()
