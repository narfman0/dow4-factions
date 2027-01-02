"""clips.py -- <vehicle.json> <work dir> [clip ...]: every movement of a vehicle, written in code -> <name>.glb (and the actions in build/v_<name>.blend).
"kind" in the vehicle's file: wheels (truck, grinder, buggy), bike, walker, cannon. Every bone's axes are the world's in the rest pose: x = its left, -y = ahead, z = up; a pose is {bone: (x, y, z, turn about x, y, z)}.
Wheels: "r" [radius], "speed" = the ground speed at which move_1 rolls without slipping (-> "moveSpeed" in the pack's mapping.json). What ends under the ground is lifted onto it, frame by frame, in the deaths."""
import bpy, json, math, os, sys
import numpy as np
from mathutils import Euler, Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]; JOB = json.load(open(a[0])); W = os.path.abspath(a[1]); NAME = os.path.splitext(os.path.basename(a[0]))[0]; f = os.path.join(W, "build", "v_" + NAME + ".blend"); bpy.ops.wm.open_mainfile(filepath=f); sc = bpy.context.scene; sc.render.fps = 30
L = bpy.data.objects[NAME]; arm = bpy.data.objects["rig"]; J = {b: (p, Vector(h)) for b, (p, h) in json.loads(sc["joints"]).items()}; ROOT = next(b for b, (p, _) in J.items() if p is None); K = JOB["motion"]; kind = K["kind"]; C = {}
for x in list(bpy.data.actions): bpy.data.actions.remove(x)
s01 = lambda t: 0 if t <= 0 else 1 if t >= 1 else t * t * (3 - 2 * t); w = lambda t, hz, ph=0: math.sin(2 * math.pi * (t * hz + ph)); kick = lambda t, at, d=.07: math.exp(-(t - at) / d) if t >= at else 0
def add(p, b, *v):
    if b in J: o = p.get(b, (0,) * 6); p[b] = tuple(i + j for i, j in zip(o, tuple(v) + (0,) * (6 - len(v))))
    return p
def clip(name, secs, fn, floor=None): C[name] = ([fn(i / 30) for i in range(round(secs * 30) + 1)], floor)
def pose(p):
    for b in arm.pose.bones: v = p.get(b.name, (0,) * 6); b.rotation_mode = "QUATERNION"; b.location = v[:3]; b.rotation_quaternion = Euler([math.radians(x) for x in v[3:]]).to_quaternion() if b.name not in SPIN else Matrix.Rotation(math.radians(v[3]), 3, "X").to_quaternion()
SPIN = [b for b in J if b.startswith(("wheel", "drum", "blade"))]; wheels = [b for b in J if b.startswith("wheel")]

if kind == "wheels":
    r, v, turns, soft = K["r"], K["speed"], K["turns"], K.get("soft", 1); T = turns * 2 * math.pi * r / v; drum = K.get("drum", 0)
    def shake(t, p, k=1): return add(p, "hull", 0, 0, .012 * k * w(t, 9), .12 * k * w(t, 7), .25 * k * w(t, 8, .3))
    clip("idle_1", 4, lambda t: add(shake(t, {}, .6), "turret", 0, 0, 0, 0, 0, 7 * w(t, .25)))
    clip("idle_2", 4, lambda t: add(add(shake(t, {}, .6), "turret", 0, 0, 0, 0, 0, -14 * s01(t / .8) + 26 * s01((t - 1.4) / 1) - 12 * s01((t - 3) / .9)), "gun", 0, 0, 0, 4 * s01((t - 1) / .5) * (1 - s01((t - 2.6) / .5))))
    def move(t):
        u = t / T; p = {}; add(p, "hull", 0, 0, soft * (.035 * w(u, 2) + .02 * w(u, 5, .2)), soft * (.55 * w(u, 2, .25) + .3 * w(u, 5)), soft * (.6 * w(u, 1, .1) + .35 * w(u, 4, .6)))
        for i, b in enumerate(wheels): add(p, b, 0, 0, soft * (-.035 * w(u, 2) + .03 * w(u, 3 + i % 2, i * .37)), 360 * turns * u)
        add(p, "drum", 0, 0, 0, 360 * round(turns * drum) * u); add(p, "gun", 0, 0, 0, .6 * w(u, 3)); add(p, "turret", 0, 0, 0, 0, 0, 1.2 * w(u, 1)); return p
    clip("move_1", T, move)
    beam = K.get("beam")
    def fire(t):
        k = (.5 + .5 * w(t, 12)) * s01(t / .08) * (1 - s01((t - .85) / .15)) * .05 if beam else sum(kick(t, x, .035) for x in np.arange(.03, .5, .1)) * .9; p = shake(t, {}, .8 + 3 * k * (not beam)); add(p, "gun", 0, (.9 * k + .07 * s01(t / .1) * (1 - s01((t - .8) / .2))) if beam else .11 * k, 0); return add(p, "hull", 0, 0, 0, -.35 * k * soft)
    clip("fire_1", 1 if beam else .6, fire)
    if "drum" in J:
        def ram(t, side): q = s01(t / .25) * (1 - s01((t - .75) / .45)); p = shake(t, {}, 1 + 3 * q); add(p, "hull", 0, -1.3 * q, .05 * q, 2.2 * q + .8 * w(t, 11) * q, .7 * w(t, 13) * q, side * 9 * s01(t / .3) * (1 - s01((t - .6) / .5))); [add(p, b, 0, 0, 0, 60 * q) for b in wheels]; return add(p, "drum", 0, 0, 0, 1080 * t / 1.2)
        clip("melee_1", 1.2, lambda t: ram(t, 0)); clip("melee_2", 1.2, lambda t: ram(t, 1)); clip("melee_3", 1.2, lambda t: ram(t, -1))
    wide = K["width"] / 2; lay = K.get("splay", [34, 12, 20, 48, 15, 30])
    def splay(p, t, d, n=9):          # the axles give way: each wheel leans out and stays on the ground while the hull comes down by d
        for i, b in enumerate(wheels[:n]):
            x = J[b][1].x; g = lay[i % len(lay)] * s01((t - .12 - .04 * i) / .35); h = r * math.cos(math.radians(g)) + wide * math.sin(math.radians(g)) - r; add(p, b, math.copysign(.35 * g / 40, x), 0, d + h, 0, 0, 0); TILT.setdefault(b, {})[round(t, 4)] = math.copysign(g, x)
    TILT = {}
    def die1(t): hop = .55 * max(0, math.sin(math.pi * min(t / .42, 1))) * (t < .42); d = K["drop"] * s01((t - .25) / .2); p = {}; add(p, "hull", 0, 0, hop - d, -3.5 * s01(t / .15) + 6.5 * s01((t - .25) / .25) - .5 * kick(t, .5, .12), 9 * s01(t / .45) + 2.5 * kick(t, .46, .1)); splay(p, t, d - hop * .7); add(p, "turret", .25 * s01((t - .2) / .5), 0, -.05 * s01((t - .3) / .3), 3 * s01((t - .3) / .4), 13 * s01((t - .3) / .4), 38 * s01((t - .1) / .8)); add(p, "gun", 0, 0, 0, 17 * s01((t - .35) / .4) - 3 * kick(t, .75, .1)); return add(p, "drum", 0, 0, 0, 200 * s01(t / 1.5))
    clip("die_1", 1.8, die1, "under")
    def die2(t): q = s01(t / .75) ** 1.3; end = K.get("tip", 88); p = {}; add(p, "hull", 1.2 * q, .5 * s01(t / .9), 0, -5 * s01(t / .3) * (1 - s01((t - .5) / .4)), end * q - 5 * kick(t, .76, .12) * (t > .75), 14 * s01(t / .9)); add(p, "turret", 0, 0, 0, 0, 0, -50 * s01((t - .2) / .9)); add(p, "gun", 0, 0, 0, 10 * s01((t - .5) / .4)); [add(p, b, 0, 0, 0, 500 * s01(t / 1.8)) for b in wheels]; return add(p, "drum", 0, 0, 0, 500 * s01(t / 1.8))
    clip("die_2", 1.8, die2, "touch")

if kind == "cannon":        # a gun that stays where it is: turret, gun (tilts), barrel (slides in the cradle). No firing clip: the plugin lets the first joint of "pitch" jump back at every shot
    up = K.get("rest", 8)    # degrees the barrel looks up at rest; frame 0 of idle_1 is also how it stands when it aims straight ahead
    def rest(t, yaw=0, tilt=0): p = {}; add(p, "turret", 0, 0, 0, 0, 0, yaw); [add(p, b, 0, 0, 0, -up - tilt) for b in ("gun", "barrel")]; return p
    clip("idle_1", 12, lambda t: rest(t, 16 * s01((t - 2) / 2.2) - 30 * s01((t - 5.5) / 3.4) + 14 * s01((t - 10) / 1.8), 7 * s01((t - 3.6) / 1.4) * (1 - s01((t - 8.6) / 1.6))))
    def die(t): q = s01((t - .15) / .5); p = rest(t, 24 * s01(t / .9), 0); add(p, "turret", .25 * q, .1 * q, .22 * math.sin(math.pi * min(t / .5, 1)) * (t < .5) - .12 * q, 0, 11 * q + 2 * kick(t, .66, .1)); [add(p, b, 0, 0, 0, (up + 13) * s01((t - .3) / .45) - 3 * kick(t, .76, .1)) for b in ("gun", "barrel")]; return add(p, "barrel", 0, .5 * s01(t / .2), 0)
    clip("die_1", 1.8, die)

if kind == "bike":
    r, v, turns = K["r"], K["speed"], K["turns"]; T = turns * 2 * math.pi * r / v
    engine = lambda t, k=1: {"hull": (0, 0, .006 * k * w(t, 11), .15 * k * w(t, 9), .35 * k * w(t, 10, .3), 0)}
    def idle(t, side): p = engine(t); add(p, "hull", 0, 0, 0, 0, 1.2 * w(t, .25)); add(p, "torso", 0, 0, .004 * w(t, .5), 1.2 * w(t, .5), -1.5 * w(t, .25)); add(p, "head", 0, 0, 0, -2 * w(t, .5), 0, side * (28 * s01((t - .4) / .5) * (1 - s01((t - 2.6) / .7)))); return add(p, "arm", 0, 0, 0, 2 * w(t, .5, .2) + 7 * s01(t / .6) * (1 - s01((t - 3.2) / .7)), 0, side * -6 * s01((t - .5) / .6) * (1 - s01((t - 2.6) / .7)))
    clip("idle_1", 4, lambda t: idle(t, 1)); clip("idle_2", 4, lambda t: idle(t, -1))
    def move(t): u = t / T; p = {}; add(p, "hull", 0, 0, .03 * w(u, 3) + .02 * w(u, 7, .2), 1.3 * w(u, 3, .25) + .5 * w(u, 7), 2.2 * w(u, 1), .8 * w(u, 1, .2)); [add(p, b, 0, 0, -.03 * w(u, 3) + .018 * w(u, 7, .5 * i), 360 * turns * u) for i, b in enumerate(wheels)]; add(p, "torso", 0, -.02, .012 * w(u, 3, .55), 5 + 1.6 * w(u, 3, .5), -1.4 * w(u, 1)); add(p, "head", 0, 0, 0, -4 - 1.2 * w(u, 3, .6)); return add(p, "arm", 0, 0, 0, 2.5 * w(u, 3, .4), 0, 2 * w(u, 1))
    clip("move_1", T, move)
    def fire(t): k = kick(t, .05, .09); p = engine(t); add(p, "arm", 0, .06 * k, .01 * k, -16 * k + 5 * kick(t, .45, .06) * (t < .6)); add(p, "torso", 0, 0, 0, -3 * k, 0, -4 * k); return add(p, "hull", 0, .03 * k, 0, -.8 * k)
    clip("fire_1", .9, fire)
    def swing(t): up = s01(t / .28) * (1 - s01((t - .34) / .16)); dn = s01((t - .34) / .16) * (1 - s01((t - .62) / .36)); p = engine(t, 2); add(p, "arm", 0, 0, 0, -62 * up + 38 * dn, 0, -28 * up + 34 * dn); add(p, "torso", 0, 0, 0, -5 * up + 11 * dn, -5 * up + 6 * dn, -12 * up + 14 * dn); add(p, "head", 0, 0, 0, 0, 0, 8 * up - 10 * dn); return add(p, "hull", 0, -.35 * dn, 0, 0, -4 * up + 7 * dn)
    clip("melee_1", 1, swing)
    def wheelie(t): up = s01(t / .3) * (1 - s01((t - .42) / .14)); hit = kick(t, .56, .1); y, z = J["wheel_r"][1].y, 0; g = math.radians(-27 * up); h = J["hull"][1]; d = Vector((h.y - y, h.z)); e = (d.x * math.cos(g) - d.y * math.sin(g) - d.x, d.x * math.sin(g) + d.y * math.cos(g) - d.y); p = engine(t, 2); add(p, "hull", 0, e[0] - .55 * s01((t - .3) / .25) * (1 - s01((t - .7) / .3)), e[1] - .05 * hit, -27 * up + 2 * hit); add(p, "torso", 0, 0, 0, 14 * up - 4 * hit); add(p, "arm", 0, 0, 0, -10 * up); return add(p, "wheel_f", 0, 0, .05 * hit, 300 * up)
    clip("melee_2", 1, wheelie)
    def fall(t, side): q = s01(t / .55) ** 1.5; p = {}; add(p, "hull", side * .5 * q, -1.1 * s01(t / .9), 0, 6 * math.sin(math.pi * min(t / .55, 1)), side * 84 * q - side * 7 * kick(t, .56, .1) * (t > .55), side * -38 * s01(t / 1)); add(p, "torso", 0, 0, 0, 10 * s01(t / .5), side * 6 * q, side * 18 * s01((t - .2) / .5)); add(p, "head", 0, 0, 0, 14 * s01((t - .3) / .4), side * 12 * s01((t - .4) / .3)); add(p, "arm", 0, 0, 0, (-50 if side < 0 else 24) * s01((t - .1) / .4), 0, (0 if side < 0 else 30) * s01((t - .1) / .5)); [add(p, b, 0, 0, 0, 900 * (1 - (1 - min(t / 1.7, 1)) ** 2)) for b in wheels]; return p
    clip("die_1", 1.8, lambda t: fall(t, 1), "touch"); clip("die_2", 1.8, lambda t: fall(t, -1), "touch")

if kind == "walker":
    T = K["cycle"]; v = K["speed"]; half = v * T / 4; sink0 = K.get("sink", .12); Z = lambda b: J[b][1]; ang = lambda q: math.degrees(math.atan2(q[1], q[0])); yz = lambda q: (q.y, q.z); rest = {}
    for s in "lr": h, kn, hk, an = (Z(n + "_" + s) for n in ("thigh", "shank", "cannon", "foot")); rest[s] = dict(h=yz(h), L=((kn - h).length, (hk - kn).length, math.hypot(hk.y - an.y, hk.z - an.z)), a=(ang((kn.y - h.y, kn.z - h.z)), ang((hk.y - kn.y, hk.z - kn.z)), ang((an.y - hk.y, an.z - hk.z))), y=an.y, z=an.z, pist=yz(Z("pist_" + s)), pa=ang((hk.y - Z("pist_" + s).y, hk.z - Z("pist_" + s).z)))
    worst = [9]
    def leg(p, s, y, up=0, toe=0, hips=(0, 0, 0), lean=None):
        """ankle at y (from the middle), up over its standing height; the hips moved by (y, z) and tilted: the foot stays where it is"""
        R = rest[s]; c, sn = math.cos(math.radians(-hips[2])), math.sin(math.radians(-hips[2])); O = Z(ROOT); A_ = (y, R["z"] + up); q = (A_[0] - hips[0] - O.y, A_[1] - hips[1] - O.z); A_ = (q[0] * c - q[1] * sn + O.y, q[0] * sn + q[1] * c + O.z); H = R["h"]; L1, L2, L3 = R["L"]; can = (57 + 22 * max(-1.2, min(1.2, (A_[0] - H[0]) / 1.5)) if lean is None else lean) + (12 * up)
        for _ in range(40):
            hk = (A_[0] + L3 * math.cos(math.radians(can)), A_[1] + L3 * math.sin(math.radians(can))); d = math.hypot(hk[0] - H[0], hk[1] - H[1])
            if d > (L1 + L2) * .995: can += 1.5 if hk[1] < H[1] - 1 else -1.5
            elif d < abs(L1 - L2) + .25: can -= 1.5
            else: break
        worst[0] = min(worst[0], L1 + L2 - d); d = min(d, (L1 + L2) * .999); base = ang((hk[0] - H[0], hk[1] - H[1])); bend = math.degrees(math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))); t1 = base - bend; kn = (H[0] + L1 * math.cos(math.radians(t1)), H[1] + L1 * math.sin(math.radians(t1))); t2 = ang((hk[0] - kn[0], hk[1] - kn[1])); t3 = can + 180; wr = lambda x: (x + 180) % 360 - 180
        r1, r2, r3 = wr(t1 - R["a"][0]), wr(t2 - R["a"][1]), wr(t3 - R["a"][2]); add(p, "thigh_" + s, 0, 0, 0, r1); add(p, "shank_" + s, 0, 0, 0, wr(r2 - r1)); add(p, "cannon_" + s, 0, 0, 0, wr(r3 - r2)); add(p, "foot_" + s, 0, 0, 0, wr(-hips[2] + toe - r3)); P = R["pist"]; add(p, "pist_" + s, 0, 0, 0, wr(ang((hk[0] - P[0], hk[1] - P[1])) - R["pa"]))
    def stand(p, hy=0, hz=0, tilt=0, l=-.45, r=.45): add(p, ROOT, 0, hy, hz - sink0, tilt); [leg(p, s, y, hips=(hy, hz - sink0, tilt)) for s, y in (("l", l), ("r", r))]; return p
    arms = lambda p, t, k=1: add(add(p, "arm_l", 0, 0, 0, k * 4 * w(t, .25, .1)), "arm_r", 0, 0, 0, k * 4 * w(t, .25, .6))
    def grab(p, g): add(p, "f1", 0, 0, 0, 0, 0, g); add(p, "f2", 0, 0, 0, g * .6, 0, -g * .7); return add(p, "f3", 0, 0, 0, -g)
    def idle(t, side): p = {}; stand(p, .05 * w(t, .25), .035 * w(t, .5)); arms(p, t); add(p, "blade", 0, 0, 0, 360 * t / 4); grab(p, 6 * w(t, .5)); return add(p, "cabin", 0, 0, .008 * w(t, 8), 1.2 * w(t, .5, .2) + .1 * w(t, 7), .5 * w(t, .25), side * 16 * s01((t - .5) / .8) * (1 - s01((t - 2.7) / .8)))
    clip("idle_1", 4, lambda t: idle(t, 1)); clip("idle_2", 4, lambda t: idle(t, -1))
    def walk(t):
        u = t / T; p = {}; hz = -.1 + .09 * math.cos(4 * math.pi * (u - .06)); add(p, ROOT, .10 * w(u, 1, .25), 0, hz - sink0)
        for s, ph in (("l", 0), ("r", .5)):
            x = (u + ph) % 1          # 0..0.5 on the ground, going backwards under the hull at the unit's speed; then through the air to the front
            if x < .5: leg(p, s, MID - half + 4 * half * x, hips=(0, hz - sink0, 0))
            else: e = (x - .5) * 2; leg(p, s, MID + half - 2 * half * (e - math.sin(2 * math.pi * e) / (2 * math.pi) * .8), up=.75 * math.sin(math.pi * e) ** 1.2, toe=26 * math.sin(math.pi * min(1, e * 1.5)) * (e < .67) - 12 * math.sin(math.pi * max(0, e - .6) / .4) * (e > .6), hips=(0, hz - sink0, 0))
        arms(p, u * 4, 1.3); add(p, "blade", 0, 0, 0, 360 * u); return add(p, "cabin", 0, 0, 0, 3 + 1.3 * w(u, 2, .1), 2.2 * w(u, 1, .22), 2.6 * w(u, 1, .02))
    MID = .17; clip("walk_1", T, walk)
    def fire(t): k = [sum(kick(t, x, .05) for x in np.arange(o, .95, .24)) for o in (.03, .15)]; p = {}; stand(p, .02 * sum(k), 0, -.5 * sum(k)); add(p, "gun_l", 0, .10 * k[0], 0, -1.5 * k[0]); add(p, "gun_r", 0, .12 * k[1], 0, -1.5 * k[1]); return add(p, "cabin", 0, 0, 0, -.7 * sum(k), 0, 1.0 * (k[1] - k[0]))
    clip("fire_1", 1, fire)
    def step(t, a=.25, b=.5, c=.72, d=1.05): return s01(t / a) * (1 - s01((t - a) / (b - a))), s01((t - a) / (b - a)) * (1 - s01((t - c) / (d - c)))
    if "arm_l" in J:
        def saw(t): b, h = step(t); p = {}; stand(p, .25 * b - .55 * h, -.1 * h, 3 * b - 5 * h); add(p, "cabin", 0, 0, 0, 6 * h - 5 * b, 0, 26 * b - 30 * h); add(p, "arm_l", 0, 0, 0, -42 * b + 24 * h, 0, 18 * b - 12 * h); add(p, "arm_r", 0, 0, 0, 10 * b - 12 * h); add(p, "blade", 0, 0, 0, 2520 * t / 1.1); return grab(p, 10 * b)
        def claw(t): b, h = step(t); p = {}; stand(p, .25 * b - .6 * h, -.1 * h, 3 * b - 5 * h); add(p, "cabin", 0, 0, 0, 6 * h - 5 * b, 0, -26 * b + 28 * h); add(p, "arm_r", 0, .15 * b - .35 * h, 0, -30 * b + 18 * h, 0, -14 * b + 14 * h); add(p, "arm_l", 0, 0, 0, 10 * b - 14 * h); add(p, "blade", 0, 0, 0, 720 * t / 1.1); return grab(p, 24 * b - 30 * h)
        def both(t): b, h = step(t, .3, .52, .74, 1.1); p = {}; stand(p, .3 * b - .6 * h, .08 * b - .25 * h, 5 * b - 8 * h); add(p, "cabin", 0, 0, 0, -8 * b + 12 * h); add(p, "arm_l", 0, 0, 0, -58 * b + 26 * h, 0, 8 * b - 16 * h); add(p, "arm_r", 0, 0, 0, -58 * b + 26 * h, 0, -8 * b + 16 * h); add(p, "blade", 0, 0, 0, 2520 * t / 1.1); return grab(p, 22 * b - 26 * h)
        clip("melee_1", 1.1, saw); clip("melee_2", 1.1, claw); clip("melee_3", 1.1, both)
    else:
        def stamp(t, s): b, h = step(t, .3, .5, .7, 1.05); o = "r" if s == "l" else "l"; p = {}; hp = (.25 * b - .25 * h, .05 * b - .1 * h - sink0, 4 * b - 4 * h); add(p, ROOT, (-.25 if s == "l" else .25) * b, hp[0], hp[1], hp[2]); y0 = -.45 if s == "l" else .45; leg(p, o, -y0, hips=hp); leg(p, s, y0 + (-1.1 - y0) * b * .8 + (-1.7 - y0) * h, up=1.5 * b, toe=-14 * b, hips=hp); add(p, "gun_l", 0, 0, 0, 8 * h); add(p, "gun_r", 0, 0, 0, 8 * h); return add(p, "cabin", 0, 0, 0, -6 * b + 9 * h, 0, (-8 if s == "l" else 8) * b)
        clip("melee_1", 1.1, lambda t: stamp(t, "l")); clip("melee_2", 1.1, lambda t: stamp(t, "r"))
    def drop(t): q = s01((t - .1) / .55); z = -2.15 * q + .12 * kick(t, .66, .1) * (t > .65); y = -.35 * q; g = 7 * s01(t / .2) * (1 - s01((t - .3) / .3)) + 9 * q; p = {}; add(p, ROOT, 0, y, z - sink0, g, 4 * q); [leg(p, s, yy + d * q, hips=(y, z - sink0, g), lean=57 - 32 * q) for s, yy, d in (("l", -.45, -.5), ("r", .45, .9))]; add(p, "cabin", 0, 0, 0, 14 * s01((t - .45) / .5) - 4 * kick(t, .95, .1) * (t > .95), 9 * s01((t - .4) / .5), 12 * s01((t - .2) / .7)); [add(p, b, 0, 0, 0, 22 * s01((t - .4) / .5)) for b in ("gun_l", "arm_l")]; [add(p, b, 0, 0, 0, 30 * s01((t - .5) / .5)) for b in ("gun_r", "arm_r")]; return add(grab(p, 14 * q), "blade", 0, 0, 0, 600 * s01(t / 1.8))
    clip("die_1", 1.8, drop, "under")
    def topple(t): q = s01(t / .95) ** 2; p = {}; stand(p, 0, 0, 0); add(p, ROOT, 1.6 * q, .3 * q, 0, -6 * q, 86 * q - 6 * kick(t, .96, .1) * (t > .95), -14 * q); [add(p, b, 0, 0, 0, x * s01((t - .3) / .7)) for b, x in (("thigh_l", 22), ("shank_l", -30), ("thigh_r", -24), ("cannon_r", 22), ("gun_l", -14), ("gun_r", 25), ("arm_l", -24), ("arm_r", 30))]; return add(add(grab(p, 12 * q), "cabin", 0, 0, 0, 0, 7 * s01((t - .8) / .4), -12 * q), "blade", 0, 0, 0, 700 * s01(t / 1.8))
    clip("die_2", 1.8, topple, "touch")

# ---- written down; deaths onto the floor
V = np.empty(len(L.data.vertices) * 3, np.float32); L.data.vertices.foreach_get("co", V); V = np.c_[V.reshape(-1, 3), np.ones(len(V) // 3)]; gi = {g.index: g.name for g in L.vertex_groups}; G = {b: np.zeros(len(V)) for b in J}
for vt in L.data.vertices:
    for g in vt.groups: G[gi[g.group]][vt.index] = g.weight
pick = {b: np.nonzero(x > .5)[0] for b, x in G.items()}; RI = {b: np.linalg.inv(np.array(arm.data.bones[b].matrix_local)) for b in J}
def low(some=None):
    bpy.context.view_layer.update(); return min((float((V[i] @ (np.array(arm.pose.bones[b].matrix) @ RI[b]).T)[:, 2].min()), b) for b, i in pick.items() if len(i) and (some is None or b in some))
only = a[2:]; report = {}; arm.animation_data_create()
for n, (F, floor) in C.items():
    if only and n not in only: continue
    act = bpy.data.actions.new(n); act.use_fake_user = True; arm.animation_data.action = act; Zs = []
    for i, p in enumerate(F):
        pose(p)
        if kind == "wheels" and n == "die_1":
            for b, x in TILT.items(): arm.pose.bones[b].rotation_quaternion = Matrix.Rotation(math.radians(x.get(round(i / 30, 4), 0)), 3, "Y").to_quaternion()
        R_ = arm.pose.bones[ROOT]
        if kind == "wheels" and n == "die_1":          # the hull comes to rest on its own lowest corner, then every wheel is set on the ground for itself
            z = low([b for b in J if b not in wheels])[0]; R_.location.z -= min(z, 0); k = s01((i / 30 - .25) / .25)
            for b in wheels: arm.pose.bones[b].location.z -= k * max(-.9, min(.9, low([b])[0]))
        z, who = low()
        if floor == "touch" or floor == "under" and z < 0: R_.location.z -= z
        Zs.append(z)
        for b in arm.pose.bones: b.keyframe_insert("location", frame=i); b.keyframe_insert("rotation_quaternion", frame=i)
    for fc in (act.fcurves if hasattr(act, "fcurves") else [c for l in act.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves]):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    report[n] = (len(F), round(min(Zs), 2), round(max(Zs), 2), round(Zs[-1], 2))
arm.animation_data.action = None; pose({}); bpy.context.view_layer.update(); bpy.ops.wm.save_as_mainfile(filepath=f); print("PART", NAME, "clips (pictures, lowest place over the ground: least, most, last)", report, *(["leg to spare", round(worst[0], 2)] if kind == "walker" else []))
for o in bpy.data.objects: o.select_set(o in (L, arm))
bpy.ops.export_scene.gltf(filepath=os.path.join(W, NAME + ".glb"), use_selection=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_tangents=False, export_def_bones=False, export_optimize_animation_size=False, export_yup=True); print("PART", NAME + ".glb", os.path.getsize(os.path.join(W, NAME + ".glb")) >> 10, "KB")
