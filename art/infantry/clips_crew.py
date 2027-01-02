"""Clips of two men at a gun on wheels; team.py puts both and the gun together. a_* (c_* at wider grips) the gunner behind the spade grips, b_* the loader on the gun's right, each in his own frame (front -Y, height 1).
GRIP = where the grips stand before the gunner: half the distance between them, y, z. Both kneel at the gun; on the move the gunner pushes it and the loader carries a box."""
import math
from clips_beast import one, rest, trunk, wave
from clips_rifle import CLIPS as R, ELBOW, K, READY
from rig import E, I3, V, rot

GRIP = (.036, -.245, .40); PUSH = (.036, -.215, .445); FIST = .046; HAND = E(-78); WIDE, WIDE_PUSH = (.070, -.245, .395), (.070, -.215, .455)          # WIDE: grips further apart (lascannon). Wrist behind the grip, fist round it
hold = lambda g, dz=0., dy=0.: {d: (V((k * g[0], g[1] + FIST + dy, g[2] + dz)), V((k * .9, .35, -.55)), HAND) for d, k in (("l", 1), ("r", -1))}


def kneel(R_, lean=14, sink=.222, back=.0, wide=.095):
    """left foot flat ahead, right knee on the ground"""
    P = rest(R_); J = R_.J; P["p"] = V((0, back, -sink)); trunk(P, pel=(lean * .35, 0, 0), sp=(lean * .4, 0, 0), ch=(lean * .25, 0, 0), ne=(-lean * .3, 0, 0), he=(-lean * .4, 0, 0)); z = J["footl"][0].z
    P["fl"] = [V((wide, -.150 + back, z)), E(0, 10), V((.18, -1, .35))]; P["fr"] = [V((-wide, .215 + back, z + .035)), E(58), V((-.10, -1, -.6))]; return P
def breathe(P, b, yaw=0., nod=0.):
    for n, k in (("spine", .5), ("chest", 1), ("neck", .6), ("head", .2)): P["tr"][n] = P["tr"][n] @ E(b * k)
    P["tr"]["neck"] = P["tr"]["neck"] @ E(nod * .4, yaw * .4); P["tr"]["head"] = rot(yaw, "Z") @ P["tr"]["head"] @ E(nod); return P


def a_idle(R_, f, grip=GRIP):
    P = breathe(kneel(R_), 1.2 * wave(f, 100, 2), one(f, (0, 0), (20, 0), (34, 22), (56, 24), (70, -16), (88, -14), (100, 0))); P["reach"] = hold(grip); return P
SHOTS = range(2, 60, 5)
def jerk(f, shots, t=1.3): return sum(math.exp(-(f - s) / t) for s in shots if 0 <= f - s < 8)
def a_fire(R_, f, shots=SHOTS, grip=GRIP):
    k = jerk(f, shots); P = breathe(kneel(R_, lean=17), -1.3 * k, 0, 3); P["p"] = P["p"] + V((0, .006 * k, 0)); P["reach"] = hold(grip, dy=.008 * k); return P
def c_idle(R_, f): return a_idle(R_, f, WIDE)
def c_fire(R_, f): return a_fire(R_, f, (6, 36), WIDE)


def b_idle(R_, f):
    P = breathe(kneel(R_, lean=8), 1.2 * wave(f, 100, 2, .3), one(f, (0, -8), (16, -8), (30, -38), (52, -40), (66, 20), (86, 22), (100, -8)))
    P["reach"] = {"r": (V((-.215, -.085, .170)), V((-.8, .5, -.2)), E(-8)), "l": (V((.115, -.150, .375)), V((.9, .1, -.5)), E(-62, -10))}; return P
def b_fire(R_, f, shots=SHOTS):
    k = jerk(f, shots); w = wave(f, 60, 3); P = breathe(kneel(R_, lean=20), -.5 * k, 12, 8); u = one(f, (0, 0), (20, 0), (30, 1), (40, 1), (50, 0), (60, 0))          # he guides the belt and now and then reaches back to the box
    P["reach"] = {"l": (V((.06, -.275, .395 + .006 * w)), V((.9, .2, -.5)), E(-80, 0)), "r": (V((-.05 - .165 * u, -.27 + .185 * u, .36 + .006 * w - .19 * u)), V((-.85, .35, -.4)), E(-76 + 68 * u))}; return P
def b_fire_slow(R_, f): return b_fire(R_, f, (6, 36))


def fall(side, back):
    """out of the knees to the ground: over the side, half on the back"""
    def make(R_, f):
        t = one(f, (0, 0), (4, .06), (13, .55), (20, 1), (24, .97), (28, 1), (60, 1)); u = one(f, (0, 0), (8, .2), (24, 1), (60, 1)); P = kneel(R_, lean=14 * (1 - t)); k = side; J = R_.J; z = J["footl"][0].z
        P["p"] = V((k * .17 * t, back * .14 * t, -.222 - .215 * t)); m = E(-70 * back * t, 0, k * 78 * t * (1 - .35 * back)); lag = E(0, 0, k * 10 * (u - t) * 4)
        for b, q in (("pelvis", m), ("spine", m @ lag), ("chest", m @ lag), ("neck", m @ E(0, 0, k * 12 * u) @ lag), ("head", m @ E(-6 * u, k * 18 * u, k * 16 * u))): P["tr"][b] = q if t > .02 else P["tr"][b]
        ax = m @ V((0, 0, 1)); ax = V((ax.x, ax.y, 0)).normalized(); side_ = V((-ax.y, ax.x, 0)); hip = V((k * .17, back * .14, 0)); a, b_ = P["fl"], P["fr"]          # the legs come to lie in line with the body, else the coat stands open like a tent
        P["fl"] = [a[0].lerp(hip - ax * .42 - side_ * .07 * k + V((0, 0, .06)), u), E(-55 * u, 20 * u), a[2].lerp(V((.25, 0, 1)) + side_ * .4, u)]; P["fr"] = [b_[0].lerp(hip - ax * .36 + side_ * .09 * k + V((0, 0, .06)), u), E(58 * (1 - u) - 45 * u, -25 * u), b_[2].lerp(V((-.25, 0, 1)) - side_ * .4, u)]
        lay = lambda v, w: (m @ V(v).normalized()).lerp(V(w).normalized(), u); P["arml"] = (lay((.4, -.5, -.7), ax * .2 + side_ * .9 * k + V((0, 0, -.25))), lay((.3, -.8, .2), ax * .8 + side_ * .5 * k + V((0, 0, -.1)))); P["armr"] = (lay((-.4, -.4, -.7), -side_ * .8 * k - ax * .5 + V((0, 0, -.25))), lay((-.2, -.9, .1), -ax * .8 - side_ * .3 * k + V((0, 0, -.1))))
        P["lift"] = (1.2, 1.6); P["close"] = .1; return P
    return make


RUN = dict(R["run_1"], gun=[K(0, READY)], stride=1.15, free=True)
CLIPS = {
    "a_idle": dict(make=a_idle, frames=101, closed=True), "a_fire": dict(make=a_fire, frames=61, closed=True), "c_idle": dict(make=c_idle, frames=101, closed=True), "c_fire": dict(make=c_fire, frames=61, closed=True),
    "a_run": dict(RUN, upright=.5, tilt=[(0, 13)], sink=-.045, head=.9, reach=lambda R_, P, f: hold(PUSH)),
    "c_run": dict(RUN, upright=.5, tilt=[(0, 13)], sink=-.045, head=.9, reach=lambda R_, P, f: hold(WIDE_PUSH)),
    "a_die": dict(make=fall(1, .9), frames=61, lie=[(0, 0), (10, .25), (22, 1), (60, 1)]),
    "b_idle": dict(make=b_idle, frames=101, closed=True), "b_fire": dict(make=b_fire, frames=61, closed=True), "b_slow": dict(make=b_fire_slow, frames=61, closed=True),
    "b_run": dict(RUN, upright=.35, leadr=[(0, (-.42, .06, -.9, -.08, -.10, -1, 1))], leadl=[(0, (.5, -.05, -.85, .05, -.9, -.1, .55))]),
    "b_die": dict(make=fall(-1, .3), frames=61, lie=[(0, 0), (10, .25), (22, 1), (60, 1)]),
}
