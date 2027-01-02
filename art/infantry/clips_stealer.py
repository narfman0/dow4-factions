"""Clips of the Purestrain: the four-armed body of clips_beast.py, smaller, lower and quicker than the Patriarch. Blows and falls are his, played faster from a deeper crouch; stance and run are its own.
Used by anim.py; 30 frames a second, places in the figure's height."""
import math
from clips_beast import *          # noqa: F401,F403 (ELBOW and the helpers)
from clips_beast import p_slash, p_rend, p_die, p_drop, patri, tail, jaw, lower, claws, trunk, stride, one, key, wave, TAU
from rig import E, V


def low(P, k):
    """deeper on its legs: the whole body comes down, the feet stay"""
    P["p"] = P["p"] + V((0, -.02 * k, -.055 * k)); return P
def quick(make, was, now, k=0.):
    """a clip of clips_beast.py in fewer frames; k: how low it crouches meanwhile"""
    return lambda R, f: low(make(R, f * (was - 1) / (now - 1)), k)


def s_idle(R, f, n=100, look=((0, (0, 0)), (14, (-4, 26)), (40, (-3, 28)), (47, (5, -22)), (78, (4, -24)), (88, (0, 0)), (100, (0, 0)))):
    """crouched, never quite still: the head snaps from one side to the other, the claws open and close"""
    P = patri(R, f); b, w = wave(f, n, 2), wave(f, n); q = key(f, *look); P["p"] = V((.014 * w, -.02, -.060 + .008 * b)); trunk(P, pel=(5, 0, 0), sp=(3 + 2 * b, q[1] * .12, 2 * w), ch=(2 * b, q[1] * .15, 0), ne=(-4 - b, q[1] * .35, 0), he=(q[0] - 5, q[1] * .5, 3 * w)); tail(P, f, n, 2, 1.3, 4); lower(P, f, n, (12, 6, 14), (8, 8, 18), 2, 1.3); jaw(P, 2 + 5 * max(0, wave(f, n, 3)))
    c = P["tr"]["chest"]; claws(P, R, c, None, None); P["arml"] = (E(4 * w) @ P["arml"][0], E(8 + 5 * wave(f, n, 2, .1)) @ P["arml"][1]); P["armr"] = (E(-4 * w) @ P["armr"][0], E(8 + 5 * wave(f, n, 2, .35)) @ P["armr"][1]); return P
def s_hiss(R, f, n=84):
    """leans forward, spreads the claws and hisses"""
    P = patri(R, f); u = one(f, (0, 0), (12, 1), (54, 1), (n, 0)); b = wave(f, n, 2); sh = 1.6 * math.sin(f * 2.1) * u; P["p"] = V((0, -.02 - .05 * u, -.060 - .03 * u + .005 * b)); trunk(P, pel=(5 + 6 * u, 0, 0), sp=(3 + 4 * u + b, 0, 0), ch=(2 * u, sh, 0), ne=(-4 - 8 * u, 0, 0), he=(-5 - 9 * u, 0, 2.5 * sh)); tail(P, f, n, 3, 1 + .8 * u, 4 + 14 * u); lower(P, f, n, (12 + 24 * u, 6 + 26 * u, 14 + 8 * u), (8 + 28 * u, 8 + 24 * u, 18 + 4 * u), 2, 1.); jaw(P, 2 + 17 * u)
    claws(P, R, P["tr"]["chest"], None, None); P["arml"] = (rot(14 * u, "Z") @ P["arml"][0], rot(22 * u, "Y") @ E(8 + 10 * u) @ P["arml"][1]); P["armr"] = (rot(-14 * u, "Z") @ P["armr"][0], rot(-22 * u, "Y") @ E(8 + 10 * u) @ P["armr"][1]); return P
RUN, WAY = 18, .078
def s_run(R, f):
    """a low bounding run: long strides, both feet off the ground twice a round, the head held level far in front, the claws reaching by turns"""
    t = f / RUN; P = patri(R, f); stand = .30; a = WAY * RUN * stand / 2; s, c = math.sin(TAU * t), math.cos(TAU * t); b = math.sin(2 * TAU * t + .7)
    P["p"] = V((0, -.04, -.055 + .024 * b)); trunk(P, pel=(15 - 3 * b, 9 * s, 4 * c), sp=(6 + 4 * b, -8 * s, -3 * c), ch=(3 + 2 * b, -10 * s, -2 * c), ne=(-13 - 3 * b, 5 * s, 0), he=(-13, 4 * s, 0)); tail(P, f, RUN, 1, 1.6, 16); lower(P, f, RUN, (26 + 34 * s, 4, 26), (26 - 34 * s, 4, 26), 1, .4); jaw(P, 7 + 3 * b)
    for d, at, k in (("l", 0., 1), ("r", .5, -1)):
        q = R.J["foot" + d][0]; u = (t - at) % 1; y, z = stride(u, a, .15, stand); P["f" + d] = [V((q.x * .72, .03 + y, q.z + z)), E(key(u, (0, -8), (.16, 6), (.30, 38), (.52, 66), (.8, 14), (1, -8))[0]), V((k * .35, -1, .25))]
    claws(P, R, P["tr"]["chest"], None, None); P["arml"] = (E(8 + 10 * s) @ P["arml"][0], E(26 + 20 * s) @ P["arml"][1]); P["armr"] = (E(8 - 10 * s) @ P["armr"][0], E(26 - 20 * s) @ P["armr"][1]); return P


FALL = dict(ease34=True, lie=[(0, 0), (10, 0), (29, 1), (64, 1)], sink=.008)
CLIPS = {
    "idle_1": dict(make=s_idle, frames=101, closed=True), "idle_2": dict(make=s_hiss, frames=85, closed=True), "run_1": dict(make=s_run, frames=RUN + 1, closed=True, way=WAY),
    "melee_1": dict(make=quick(p_slash, 57, 42, .8), frames=42), "melee_2": dict(make=quick(p_rend, 53, 38, .8), frames=38),
    "die_1": dict(FALL, make=quick(p_die, 91, 66), frames=66), "die_2": dict(FALL, make=quick(lambda R, f: p_die(R, f, 1), 91, 66), frames=66), "die_3": dict(ease34=True, make=quick(p_drop, 87, 64), frames=64, lie=[(0, 0), (9, 0), (25, 1), (63, 1)], sink=.008),
}
def choose(J): pass
