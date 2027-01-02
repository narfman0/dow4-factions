"""Clips written out by hand for bodies no generated motion fits: the Aberrant Hypermorph on all fours and the Patriarch with four arms. anim.py calls "make"(rig, frame) and gets a whole
pose (rig.py); places in the figure's height, front -Y, 30 frames a second. Which of the two a clip is for stands in its name; CLIPS is filled by choose(), from the joints that are there."""
import math
from mathutils import Matrix, Vector
from rig import E, I3, V, curve, rot

ELBOW = {"r": (.85, .45, -.55), "l": (.85, .25, -.60)}
TAU = 2 * math.pi
wave = lambda f, n, k=1, at=0.: math.sin(TAU * (k * f / n - at))
key = lambda f, *k: [float(x) for x in curve(list(k), f)]
one = lambda f, *k: float(curve(list(k), f)[0])
def turned(m, v): return m @ V(v)


def rest(R):
    """the pose the sculpt stands in: hands and feet where they are"""
    J = R.J; P = dict(p=V((0, 0, 0)), tr={b: I3.copy() for b in ("pelvis", "spine", "chest", "neck", "head")}, extra={})
    for d in "lr":
        h, k, a = J["thigh" + d][0], J["calf" + d][0], J["foot" + d][0]; P["f" + d] = [a.copy(), I3.copy(), (k - (h + a) / 2).normalized()]
        P["arm" + d] = (J["uarm" + d][1] - J["uarm" + d][0], J["farm" + d][1] - J["farm" + d][0])
    return P
def bend(R, d): s, e, w = R.J["uarm" + d][0], R.J["farm" + d][0], R.J["hand" + d][0]; return (e - (s + w) / 2).normalized()
def trunk(P, pel=(0, 0, 0), sp=(0, 0, 0), ch=(0, 0, 0), ne=(0, 0, 0), he=(0, 0, 0)):
    """turns (pitch forward, yaw left, roll) added up from the hips to the head"""
    m = I3
    for b, a in zip(("pelvis", "spine", "chest", "neck", "head"), (pel, sp, ch, ne, he)): m = m @ E(*a); P["tr"][b] = m
def stride(t, a, h, stand):
    """(way along Y, height) of a foot in a run: t 0..stand on the ground and carried back, then forward through the air"""
    t %= 1.
    if t < stand: return -a + 2 * a * t / stand, 0.
    u = (t - stand) / (1 - stand); s = u * u * (3 - 2 * u); v = 2 * a / stand * (1 - stand)          # leaves and lands with the speed of the ground
    y = a + (-2 * a) * s + v * (u * (1 - u) ** 2 - u * u * (1 - u)) * .6; return y, h * math.sin(math.pi * u) ** 1.3


# ---------------------------------------------------------------- the Hypermorph
def hyper(R, f, hands=True):
    P = rest(R)
    if hands: P["reach"] = {d: (R.J["hand" + d][0].copy(), bend(R, d), I3) for d in "lr"}
    return P
def h_idle(R, f):
    P = hyper(R, f); b = wave(f, 110, 2); w = wave(f, 110); P["p"] = V((.012 * w, 0, -.008 + .006 * b)); trunk(P, sp=(1.2 * b, 0, 1.2 * w), ch=(1.5 * b, 0, 0), ne=(-2 - b, 6 * w, 0), he=(key(f, (0, (0, 0)), (20, (-4, 16)), (48, (-2, 18)), (62, (4, -14)), (90, (2, -16)), (110, (0, 0)))[0], key(f, (0, (0, 0)), (20, (-4, 16)), (48, (-2, 18)), (62, (4, -14)), (90, (2, -16)), (110, (0, 0)))[1], 0)); return P
def h_idle2(R, f):
    """he beats the ground with his right fist and roars"""
    P = hyper(R, f); u = one(f, (0, 0), (18, 0), (30, 1), (36, 0), (44, 0), (54, .8), (60, 0), (100, 0)); roar = one(f, (0, 0), (58, 0), (68, 1), (88, 1), (100, 0)); b = wave(f, 100, 2)
    P["p"] = V((.02 * u, .03 * u - .02 * roar, .005 * b)); trunk(P, sp=(-5 * u - 6 * roar + b, 0, -6 * u), ch=(-4 * u - 8 * roar + b, 0, -5 * u), ne=(-4 - 10 * roar, 5 * u, 0), he=(-10 * roar, 0, 6 * math.sin(f * .9) * roar))
    P["reach"]["r"] = (R.J["handr"][0] + V((-.02, -.06, .26)) * u, bend(R, "r"), E(-35 * u)); return P
H_RUN, H_WAY = 16, .064
def h_run(R, f):
    t = f / (H_RUN - 0.); P = hyper(R, f); stand = .40; a = H_WAY * H_RUN * stand / 2; s, c = math.sin(TAU * t), math.cos(TAU * t)
    P["p"] = V((0, -.01 * s, -.012 + .028 * math.sin(TAU * (t + .32)))); trunk(P, pel=(-7 * c, 0, 0), sp=(5 * c, 0, 0), ch=(7 * c, 0, 2 * s), ne=(-5 * c - 4, 0, 0), he=(-4 * c, 0, 0))
    for d, at in (("l", .0), ("r", .13)):
        q = R.J["hand" + d][0]; y, z = stride(t - at, a, .11, stand); lift = z / .11; P["reach"][d] = (V((q.x * .93, -.17 + y, q.z + z)), bend(R, d), E(-10 + 45 * lift if y > 0 else 40 * lift - 10))
    for d, at in (("l", .52), ("r", .63)):
        q = R.J["foot" + d][0]; y, z = stride(t - at, a, .09, stand); P["f" + d] = [V((q.x, .19 + y, .085 + z)), E(key(t * 0 + (t - at) % 1, (0, 0), (.3, 8), (.5, 40), (.75, 30), (1, 0))[0] + (0 if d == "r" else -18)), V((.1 if d == "l" else -.1, -1, .15))]
    return P
def h_smash(R, f):
    """up on the hind legs, both fists down"""
    P = hyper(R, f); up = one(f, (0, 0), (14, 1), (18, 1), (25, -.25), (34, -.22), (52, 0)); w = one(f, (0, 0), (7, 1), (40, 1), (52, 0)); P["p"] = V((0, .03 * max(up, 0) - .07 * max(-up * 4, 0) * .8, .03 * up)); trunk(P, pel=(-16 * up, 0, 0), sp=(-14 * up, 0, 0), ch=(-14 * up, 0, 0), ne=(8 * up, 0, 0), he=(6 * up, 0, 0))
    for d, k in (("l", 1), ("r", -1)):
        q = R.J["hand" + d][0]; h = key(f, (0, (q.x, q.y, q.z)), (6, (k * .40, -.25, .45)), (14, (k * .26, -.25, 1.22)), (18, (k * .22, -.33, 1.20)), (22, (k * .20, -.60, .70)), (25, (k * .19, -.57, .20)), (34, (k * .19, -.57, .20)), (43, (k * .33, -.36, .33)), (52, (q.x, q.y, q.z))); P["reach"][d] = (V(h), V((k, .3, .1)), E(one(f, (0, 0), (14, -150), (19, -140), (25, 0), (52, 0))))
    return P
def h_swipe(R, f):
    """the right arm sweeps everything away, the left one carries him"""
    P = hyper(R, f); u = one(f, (0, 0), (11, 1), (15, 1), (22, -1), (30, -.9), (48, 0)); trunk(P, pel=(0, -5 * u, 0), sp=(-4 * abs(u), -9 * u, -3 * u), ch=(-2, -13 * u, -4 * u), ne=(0, 8 * u, 0), he=(-4, 7 * u, 0)); P["p"] = V((0, -.05 * one(f, (0, 0), (12, -.4), (22, 1), (32, .9), (48, 0)), 0))
    q = R.J["handr"][0]; h = key(f, (0, (q.x, q.y, q.z)), (6, (-.55, .0, .40)), (11, (-.66, .05, .62)), (15, (-.66, -.12, .62)), (19, (-.36, -.62, .48)), (22, (.10, -.68, .42)), (28, (.22, -.58, .42)), (38, (-.25, -.35, .32)), (48, (q.x, q.y, q.z))); P["reach"]["r"] = (V(h), V((-1, .5, .3)), E(one(f, (0, 0), (12, -50), (22, -70), (30, -60), (48, 0)), one(f, (0, 0), (12, -40), (22, 60), (30, 60), (48, 0)))); return P
def whole(P, R, m, p):
    """the whole figure turned about a place on the ground"""
    for b in P["tr"]: P["tr"][b] = m @ P["tr"][b]
    hip = R.J["pelvis"][0]; P["p"] = p + m @ (hip + P["p"]) - hip
    for d in "lr": q = P["f" + d]; P["f" + d] = [p + m @ q[0], m @ q[1], m @ q[2]]
def h_die(R, f, k=1):
    """the arms give way, he rolls over onto his side; k = 1 his left"""
    P = hyper(R, f, False); g = one(f, (0, 0), (10, .35), (22, 1), (80, 1)); t = one(f, (0, 0), (12, .04), (34, .93), (39, .88), (46, 1), (80, 1)); twitch = one(f, (46, 0), (52, 1), (58, .2), (64, .6), (72, 0))
    trunk(P, pel=(0, 0, 0), sp=(7 * g, 0, 0), ch=(10 * g, 0, 0), ne=(10 * g, -8 * k * t, 0), he=(12 * g - 30 * one(f, (0, 0), (6, 1), (16, 0)), 0, 0)); P["p"] = V((0, -.03 * g, -.12 * g * (1 - t)))
    for d, s in (("l", 1), ("r", -1)):
        q = P["f" + d]; q[0] = q[0].lerp(V((s * .13, .10 if s == k else -.02, .14)), .75 * t); J = R.J; a = J["uarm" + d][1] - J["uarm" + d][0]; b = J["farm" + d][1] - J["farm" + d][0]; near = s == k; P["arm" + d] = (a.normalized().lerp(V((s * .25, -.95, -.35 if near else -.55)), t), b.normalized().lerp(V((-s * .15, -.8, .35 if near else -.5 - .15 * twitch)), t))
    c = E(7 * g) @ E(10 * g); m = rot(k * 84 * t, "Y"); P["arml"], P["armr"] = (tuple(m @ x for x in P["arm" + d]) for d in "lr"); whole(P, R, m, V((k * .30 * t, 0, 0))); return P


# ---------------------------------------------------------------- the Patriarch
def patri(R, f): P = rest(R); P["arm3"] = P["arm4"] = (I3, I3, I3); return P
def tail(P, f, n, k=1, a=1., pitch=0.): P["extra"].update({"tail%d" % i: E(pitch + 2 * wave(f, n, k, .1 * i), a * 9 * wave(f, n, k, .14 * i), 0) for i in (1, 2, 3)})
def jaw(P, a): P["extra"]["jaw"] = E(a)          # + = wider
def lower(P, f, n, a=(0, 0, 0), b=(0, 0, 0), k=2, s=1.):
    """the lower pair: a = (pitch, yaw outwards, more bend) of the left, b of the right, with a slow sway"""
    for e, q, side, at in (("3", a, 1, 0.), ("4", b, -1, .2)): w = wave(f, n, k, at); P["arm" + e] = (E(-q[0] + 3 * s * w, side * q[1]), E(-q[0] - q[2] + 5 * s * w, side * q[1]), E(-q[0] - q[2] * 1.3 + 8 * s * wave(f, n, k, at + .12), side * q[1]))
def claws(P, R, c, l, r):
    """the upper pair led: (place of the wrist, turn of the hand (pitch, yaw, roll)) or None = as at rest, carried by the chest"""
    P.setdefault("reach", {})
    for d, q, s in (("l", l, 1), ("r", r, -1)):
        if q: P["reach"][d] = (V((s * q[0], q[1], q[2])), V((s, .25, -.45)), c @ E(q[3], s * q[4], s * q[5]))
        else: P["arm" + d] = tuple(c @ x for x in P["arm" + d])
def p_idle(R, f, look=((0, (0, 0)), (22, (-3, 18)), (50, (-2, 20)), (66, (3, -16)), (96, (2, -18)), (120, (0, 0)))):
    P = patri(R, f); b, w = wave(f, 120, 2), wave(f, 120); q = key(f, *look); P["p"] = V((.01 * w, 0, -.006 + .006 * b)); trunk(P, sp=(1.5 * b, 0, 1.5 * w), ch=(1.5 * b, 0, 0), ne=(-b, q[1] * .4, 0), he=(q[0] - b, q[1] * .6, 0)); tail(P, f, 120); lower(P, f, 120); jaw(P, 3 + 4 * b)
    c = P["tr"]["chest"]; claws(P, R, c @ E(3 * b), None, None); P["arml"] = tuple(E(2 * w, 2 * b) @ x for x in P["arml"]); P["armr"] = tuple(E(-2 * w, -2 * b) @ x for x in P["armr"]); return P
def p_roar(R, f):
    """he rises, spreads all four arms and roars"""
    P = patri(R, f); u = one(f, (0, 0), (20, 1), (70, 1), (100, 0)); b = wave(f, 100, 3); sh = 1.2 * math.sin(f * 1.9) * u; P["p"] = V((0, .01 * u, .035 * u + .004 * b)); trunk(P, pel=(-9 * u, 0, 0), sp=(-9 * u + b, 0, 0), ch=(-8 * u + b, sh, 0), ne=(4 * u, 0, 0), he=(2 * u, 0, 3 * sh)); tail(P, f, 100, 2, 1 + u); lower(P, f, 100, (20 * u, 25 * u, 15 * u), (20 * u, 25 * u, 15 * u)); jaw(P, 3 + 17 * u)
    claws(P, R, P["tr"]["chest"], None, None); P["arml"] = (rot(18 * u, "Z") @ P["arml"][0] + V((0, 0, .06 * u)), rot(-20 * u, "Y") @ P["arml"][1]); m = rot(20 * u, "Y"); P["armr"] = (rot(-18 * u, "Z") @ P["armr"][0] + V((0, 0, .06 * u)), m @ P["armr"][1]); P["arml"] = (P["arml"][0], rot(40 * u, "Y") @ P["arml"][1]); P["armr"] = (P["armr"][0], rot(-40 * u, "Y") @ P["armr"][1]); return P
P_RUN, P_WAY = 20, .060
def p_run(R, f):
    t = f / (P_RUN - 0.); P = patri(R, f); stand = .36; a = P_WAY * P_RUN * stand / 2; s, c = math.sin(TAU * t), math.cos(TAU * t); b = math.sin(2 * TAU * t + .6)
    P["p"] = V((0, 0, .004 + .018 * b)); trunk(P, pel=(6, 7 * s, 3 * c), sp=(3 + 2 * b, -6 * s, -2 * c), ch=(1, -8 * s, -2 * c), ne=(-5 - 2 * b, 4 * s, 0), he=(-5, 3 * s, 0)); tail(P, f, P_RUN, 1, 1.4, 14); lower(P, f, P_RUN, (18 + 26 * s, 6, 24), (18 - 26 * s, 6, 24), 1, .4); jaw(P, 8)
    for d, at, k in (("l", 0., 1), ("r", .5, -1)):
        q = R.J["foot" + d][0]; u = (t - at) % 1; y, z = stride(u, a, .13, stand); P["f" + d] = [V((q.x * .74, .05 + y, q.z + z)), E(key(u, (0, -6), (.2, 6), (.36, 34), (.55, 62), (.8, 14), (1, -6))[0]), V((k * .35, -1, .25))]
    claws(P, R, P["tr"]["chest"] @ E(0), None, None); P["arml"] = (P["arml"][0], E(14 + 12 * s) @ P["arml"][1]); P["armr"] = (P["armr"][0], E(14 - 12 * s) @ P["armr"][1]); return P
def feet(P, R, f, step, n, hit, lead="l"):
    """a step into the blow and back"""
    for d, k in (("l", 1), ("r", -1)):
        q = P["f" + d]; fwd = step if d == lead else step * .15; g = key(f, (0, (0, 0)), (hit * .45, (.15, .05 if d == lead else 0)), (hit * .9, (1, 0)), (n * .62, (1, 0)), (n * .82, (.4, .04 if d == lead else 0)), (n, (0, 0))); P["f" + d] = [q[0] + V((0, -fwd * g[0], g[1])), I3.copy(), q[2]]
def p_slash(R, f):
    """the right great claw from above, then the left"""
    P = patri(R, f); n = 56; u = one(f, (0, 0), (9, 1), (12, 1), (18, -1), (24, -.8), (30, -1.15), (37, .7), (44, .6), (n, 0)); go = one(f, (0, 0), (10, .1), (18, .8), (36, 1), (n, 0)); P["p"] = V((0, -.10 * go, -.012 * go)); trunk(P, pel=(4 * go, -6 * u, 0), sp=(5 * go, -8 * u, 0), ch=(5 * go, -11 * u, 2 * u), ne=(-6 * go, 9 * u, 0), he=(-5 * go, 8 * u, 0)); tail(P, f, n, 1, 1.5); jaw(P, 3 + 12 * go); lower(P, f, n, (25 * go, 10, 20 * go), (25 * go, 10, 20 * go)); feet(P, R, f, .13, n, 18)
    a = R.J["handl"][0]; z = (abs(a.x), a.y, a.z, 0, 0, 0); r = key(f, (0, z), (10, (.38, .02, 1.02, -20, 0, 0)), (13, (.34, -.14, 1.04, 0, 0, 0)), (16, (.20, -.52, .80, 60, 0, 0)), (19, (-.02, -.55, .46, 105, 15, 0)), (25, (.06, -.46, .42, 105, 10, 0)), (38, (.36, -.22, .70, 40, 0, 0)), (n, z)); l = key(f, (0, z), (18, (.42, -.05, .92, 0, 0, 0)), (27, (.37, .0, 1.02, -20, 0, 0)), (31, (.33, -.20, 1.02, 0, 0, 0)), (34, (.18, -.58, .78, 60, 0, 0)), (37, (-.02, -.60, .46, 105, 15, 0)), (43, (.08, -.50, .45, 100, 10, 0)), (n, z)); claws(P, R, I3, l, r); return P
def p_rend(R, f):
    """both great claws close like shears, the lower pair stabs, he bites"""
    P = patri(R, f); n = 52; back = one(f, (0, 0), (11, 1), (14, 1), (20, 0), (n, 0)); go = one(f, (0, 0), (12, 0), (20, 1), (32, 1), (n, 0)); P["p"] = V((0, .03 * back - .13 * go, .02 * back - .02 * go)); trunk(P, pel=(-7 * back + 6 * go, 0, 0), sp=(-7 * back + 7 * go, 0, 0), ch=(-7 * back + 5 * go, 0, 0), ne=(6 * back - 9 * go, 0, 0), he=(4 * back - 8 * go, 0, 0)); tail(P, f, n, 1, 1.); jaw(P, one(f, (0, 3), (12, 20), (20, 20), (24, 0), (30, 12), (n, 3)))
    st = 55 * one(f, (0, 0), (14, -.35), (21, 1), (28, .8), (33, 1.05), (n, 0)); lower(P, f, n, (st, 0, st * .5), (st, 0, st * .5)); feet(P, R, f, .15, n, 20, "r")
    a = R.J["handl"][0]; z = (abs(a.x), a.y, a.z, 0, 0, 0); q = key(f, (0, z), (11, (.50, .02, .93, -15, -25, 0)), (14, (.50, -.10, .90, 0, -30, 0)), (18, (.34, -.50, .72, 50, -10, 0)), (21, (.10, -.62, .60, 85, 25, 0)), (30, (.09, -.58, .58, 90, 25, 0)), (40, (.33, -.28, .74, 40, 0, 0)), (n, z)); claws(P, R, I3, q, q); return P
def p_die(R, f, k=-1):
    """he rears up, sways and comes down on his side; the tail beats once and the limbs draw in"""
    P = patri(R, f); up = one(f, (0, 0), (12, 1), (22, .8), (36, 0), (90, 0)); t = one(f, (0, 0), (14, .03), (24, .18), (40, .94), (45, .88), (52, 1), (90, 1)); cu = one(f, (0, 0), (40, 0), (72, 1), (90, 1)); tw = one(f, (50, 0), (56, 1), (62, .2), (68, .6), (78, 0))
    trunk(P, pel=(-10 * up, 0, 0), sp=(-9 * up + 8 * cu, 0, 0), ch=(-9 * up + 9 * cu, 0, 0), ne=(6 * cu - 8 * up, 0, 0), he=(12 * cu - 10 * up, 0, 0)); P["p"] = V((0, .05 * up, .03 * up - .06 * t)); jaw(P, 3 + 16 * up + 8 * t); tail(P, f, 90, 1, 1.4 * (1 - t), 30 * cu + 10 * tw)
    lower(P, f, 90, (20 * up + 25 * cu, 30 * up, 40 * cu), (20 * up + 25 * cu, 30 * up, 40 * cu), 2, 1 - t)
    for d, s in (("l", 1), ("r", -1)):
        q = P["f" + d]; near = s == k; q[0] = q[0].lerp(V((s * .13, .02 if near else -.10, .20 if near else .13)), .8 * t); q[1] = E(35 * t)
        a, b = P["arm" + d]; c = P["tr"]["chest"]; a, b = a.normalized(), b.normalized(); wide = rot(-s * 20 * up, "Y"); P["arm" + d] = ((c @ wide @ a).lerp(V((s * (.3 if near else .1), -.85, .1 if near else -.45)), t), (c @ wide @ b).lerp(V((-s * .2, -.55 - .2 * tw, .6 if near else .35)), t))
    m = rot(k * 86 * t, "Y"); P["arml"], P["armr"] = (tuple(m @ x for x in P["arm" + d]) for d in "lr"); whole(P, R, m, V((k * .24 * t, 0, 0))); return P
def p_drop(R, f):
    """the legs give way under him, he sinks forward onto his chest"""
    P = patri(R, f); t = one(f, (0, 0), (8, .06), (20, .45), (34, 1), (86, 1)); st = one(f, (0, 0), (6, 1), (18, 0)); cu = one(f, (0, 0), (34, 0), (60, 1), (86, 1)); b = one(f, (30, 0), (34, 1), (40, 0))
    P["p"] = V((0, -.10 * t + .03 * st, -.27 * t + .01 * b)); trunk(P, pel=(-6 * st + 10 * t, 0, 0), sp=(-6 * st + 4 * t, 3 * t, 0), ch=(-6 * st + 2 * t, 4 * t, 4 * t), ne=(10 * t - 8 * st, 8 * t, 0), he=(8 * t - 8 * st, 12 * t, 8 * t)); jaw(P, 3 + 14 * st + 9 * t); tail(P, f, 86, 1, 1 + cu, 34 * t); lower(P, f, 86, (30 * t, 35 * t, -20 * t), (10 * t, 45 * t, -10 * t), 2, 1 - t)
    for d, s in (("l", 1), ("r", -1)):
        q = P["f" + d]; q[0] = q[0].lerp(V((s * .27, .16 if s > 0 else .26, .10)), t); q[1] = E(28 * t); q[2] = V((s * .9, -1, .15))
        a, b_ = (x.normalized() for x in P["arm" + d]); c = P["tr"]["chest"]; P["arm" + d] = ((c @ a).lerp(V((s * .75, -.55, -.20)), t), (c @ b_).lerp(V((s * (.1 if s > 0 else -.35), -.95, -.12)), t))
    return P


HYPER = {
    "idle_1": dict(make=h_idle, frames=111, closed=True), "idle_2": dict(make=h_idle2, frames=101, closed=True), "run_1": dict(make=h_run, frames=H_RUN + 1, closed=True, way=H_WAY),
    "melee_1": dict(make=h_smash, frames=53), "melee_2": dict(make=h_swipe, frames=49), "die_1": dict(make=h_die, frames=81, lie=[(0, 0), (8, 0), (34, 1), (80, 1)], sink=.012), "die_2": dict(make=lambda R, f: h_die(R, f, -1), frames=81, lie=[(0, 0), (8, 0), (34, 1), (80, 1)], sink=.012),
}
PATRI = {
    "idle_1": dict(make=p_idle, frames=121, closed=True), "idle_2": dict(make=p_roar, frames=101, closed=True), "run_1": dict(make=p_run, frames=P_RUN + 1, closed=True, way=P_WAY),
    "melee_1": dict(make=p_slash, frames=57), "melee_2": dict(make=p_rend, frames=53), "die_1": dict(make=p_die, frames=91, lie=[(0, 0), (14, 0), (40, 1), (90, 1)], sink=.006), "die_2": dict(make=p_drop, frames=87, lie=[(0, 0), (12, 0), (34, 1), (86, 1)], sink=.006),
}
CLIPS = {}
def choose(J): CLIPS.update(PATRI if "uarm4" in J else HYPER)
