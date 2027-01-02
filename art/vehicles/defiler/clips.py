"""clips.py -- <defiler.json> <work dir> [clip ...]: the movements of the Defiler, all written here -> <work>/defiler.glb (and the actions in build/v_defiler.blend).
Front is -y, metres. Four legs are solved every frame (two bones, knee up) so that the foot on the ground goes back at exactly motion.speed; the souls in the jaw and the torn hull never rest.
p = one picture: hull (x, y, z shift), rot (nose down, roll, yaw in degrees), ground (0..1: how far the hull lies on the floor), turret, gun, recoil, arm_l/arm_r (raise, out, elbow raise, elbow out, jaw open),
feet {leg: (x, y, z shift, pitch)}, soul (how wild, how far out, how limp)"""
import bpy, json, math, os, sys
import numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]; JOB = json.load(open(a[0])); W = os.path.abspath(a[1]); NAME = "defiler"; f = os.path.join(W, "build", "v_" + NAME + ".blend"); bpy.ops.wm.open_mainfile(filepath=f); sc = bpy.context.scene; sc.render.fps = 30
L = bpy.data.objects[NAME]; arm = bpy.data.objects["rig"]; B = {b: (p, np.array(h, float)) for b, (p, h) in json.loads(sc["joints"]).items()}; LEGS = ["fl", "fr", "rl", "rr"]; V = lambda *x: np.array(x, float); SPEED = JOB["motion"]["speed"]; UP = JOB["motion"].get("up", .3)
for x in list(bpy.data.actions): bpy.data.actions.remove(x)
n = len(L.data.vertices); co = np.empty(n * 3, np.float32); L.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype(float); names = {g.index: g.name for g in L.vertex_groups}; own = [names[max(v.groups, key=lambda g: g.weight).group] for v in L.data.vertices]; PTS = {b: co[[i for i, o in enumerate(own) if o == b]] for b in B}
rx, ry, rz = (lambda d, k=k: np.array(Matrix.Rotation(math.radians(d), 3, k)) for k in "XYZ")
def reach(h, t, L1, L2):
    d = t - h; D = min(np.linalg.norm(d), (L1 + L2) * .995); u = d / np.linalg.norm(d); x = (L1 * L1 - L2 * L2 + D * D) / (2 * D); y = math.sqrt(max(L1 * L1 - x * x, 0)); q = V(d[0], d[1], 0); q /= np.linalg.norm(q); nrm = np.cross(q, V(0, 0, 1)); up = np.cross(nrm, u); up *= np.sign(up[2]) or 1; return h + u * x + up * y, nrm, h + u * D
def frame(d, nrm): d = d / np.linalg.norm(d); nn = nrm - d * (nrm @ d); nn /= np.linalg.norm(nn); return np.stack([d, nn, np.cross(d, nn)], 1)
REST = {}
for k in LEGS: h, kn, an = (B[x + "_" + k][1] for x in ("thigh", "shin", "foot")); L1, L2 = np.linalg.norm(kn - h), np.linalg.norm(an - kn); k0, n0, _ = reach(h, an, L1, L2); REST[k] = (L1, L2, frame(k0 - h, n0), frame(an - k0, n0)); print("PART leg", k, "thigh", round(L1, 2), "shin", round(L2, 2), "knee off its plane", round(float(np.linalg.norm(k0 - kn)), 2))
worst, spare = {}, {}; w = lambda t, T, ph=0., k=1: math.sin(2 * math.pi * (k * t / T + ph)); S = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x)
def pose(p, clip, t, T):
    M = {}
    def put(k, R, pos): X = np.eye(4); X[:3, :3] = R; X[:3, 3] = pos; M[k] = X
    def at(k, par): return (M[par] @ np.append(B[k][1] - B[par][1], 1))[:3]
    def low(ks): return min(float(((PTS[k] - B[k][1]) @ M[k][:3, :3].T[:, 2]).min() + M[k][2, 3]) for k in ks if len(PTS[k]))
    put("root", np.eye(3), V(0, 0, 0)); pi, ro, ya = p.get("rot", (0, 0, 0)); R = rz(ya) @ rx(pi) @ ry(ro); x, y, z = p.get("hull", (0, 0, 0)); put("hull", R, B["hull"][1] + V(x, y, z + UP)); g = p.get("ground", 0)
    if g: M["hull"][2, 3] -= g * (low(["hull"]) + .04)
    else: M["hull"][2, 3] += max(0, .02 - low(["hull"]))
    Q = R @ rz(p.get("turret", 0)) @ rx(p.get("droop", 0)) @ ry(p.get("lean", 0)); put("turret", Q, at("turret", "hull")); G = Q @ rx(p.get("gun", 0)); put("gun", G, at("gun", "turret") + G @ V(0, p.get("recoil", 0), 0))
    for s, sg in (("r", -1), ("l", 1)):
        up, ou, eu, eo, jaw = p.get("arm_" + s, (0, 0, 0, 0, 6))
        for _ in range(90):          # a claw never goes through the floor: it is lifted until it is free
            A = R @ rz(sg * ou) @ rx(-up); put("arm_" + s, A, at("arm_" + s, "hull")); C = A @ rz(sg * eo) @ rx(-eu); put("claw_" + s, C, at("claw_" + s, "arm_" + s)); put("jaw_" + s, C @ rz(-sg * jaw), at("jaw_" + s, "claw_" + s))
            if low(["claw_" + s, "jaw_" + s, "arm_" + s]) > .03: break
            up += .8
    for k in LEGS:
        q = p.get("feet", {}).get(k, (0, 0, 0)); tgt = B["foot_" + k][1] + V(*q[:3]); Rf = rx(q[3] if len(q) > 3 else 0); tgt[2] += max(0, -float(((PTS["foot_" + k] - B["foot_" + k][1]) @ Rf.T[:, 2]).min() + tgt[2])); h = at("thigh_" + k, "hull"); L1, L2, F1, F2 = REST[k]; kn, nr, en = reach(h, tgt, L1, L2); put("thigh_" + k, frame(kn - h, nr) @ F1.T, h); put("shin_" + k, frame(en - kn, nr) @ F2.T, at("shin_" + k, "thigh_" + k)); put("foot_" + k, Rf, tgt)
        worst[clip] = max(worst.get(clip, 0), float(np.linalg.norm((M["shin_" + k] @ np.append(B["foot_" + k][1] - B["shin_" + k][1], 1))[:3] - tgt))); spare[clip] = min(spare.get(clip, 9), L1 + L2 - float(np.linalg.norm(tgt - h)))
    # the souls: they pull, twist and reach, each in its own time; whole turns in T, so that a loop closes
    wild, out, limp = p.get("soul", (1, 0, 0)); c = lambda hz: max(1, round(hz * T)); q = lambda hz, ph: wild * w(t, T, ph, c(hz)); push = .5 + .5 * w(t, T, .1, c(.5)); H = lambda b, r, mv=(0, 0, 0), par="hull": put(b, M[par][:3, :3] @ r, at(b, par) + M[par][:3, :3] @ V(*mv))
    H("soul", rz(13 * q(.75, .2)) @ rx(-10 * wild * push - 14 * out + 24 * limp + 4 * q(1.5, .3)) @ ry(9 * q(1, .6)), (.03 * q(1, .1), -.16 * wild * push - .30 * out, .05 * wild * push + .10 * out - .10 * limp))
    H("soul_head", rz(22 * q(1.25, .45)) @ rx(-14 * wild * push - 16 * out + 34 * limp + 7 * q(2, .1)) @ ry(11 * q(1.5, .8)), par="soul"); H("soul_al", rz(16 * q(1, .3)) @ rx(-20 * wild * push - 30 * out + 22 * limp + 12 * q(1.5, .7)), par="soul"); H("soul_ar", rz(-14 * q(1, .75)) @ rx(-16 * wild * push - 34 * out + 26 * limp - 12 * q(1.5, .2)), par="soul")
    H("soul_l", rz(10 * q(1, .5)) @ rx(-12 * out + 16 * limp + 9 * q(1.25, .0)), (0, -.08 * wild * (.5 + .5 * q(.75, .9)) - .12 * out, 0)); H("soul_r", rz(-11 * q(1, .1)) @ rx(-12 * out + 18 * limp + 9 * q(1.25, .6)), (0, -.08 * wild * (.5 + .5 * q(.75, .4)) - .12 * out, 0))
    H("hand_l", ry(16 * q(1.25, .2) + 20 * limp) @ rx(14 * q(1.5, .5))); H("hand_r", ry(-10 * q(1.25, .7)) @ rx(12 * q(1.5, .0) + 20 * limp)); return M, low
def keys(t, *kv):
    for (t0, v0), (t1, v1) in zip(kv, kv[1:]):
        if t <= t1: k = S((t - t0) / (t1 - t0)); return tuple(np.array(v0) * (1 - k) + np.array(v1) * k) if isinstance(v0, tuple) else v0 * (1 - k) + v1 * k
    return kv[-1][1]
C = {}; clip = lambda name, secs, fn: C.__setitem__(name, (secs, [fn(i / 30) for i in range(round(secs * 30) + 1)])); hump = lambda t, a, b: max(0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0
def idle1(t): T = 6; return dict(hull=(.03 * w(t, T), 0, -.04 + .05 * w(t, T, 0, 2)), rot=(.7 * w(t, T, .2, 2), .8 * w(t, T, .1), 0), turret=9 * w(t, T), gun=1.5 * w(t, T, .3, 2), arm_r=(5 + 4 * w(t, T, .1, 2), 3 * w(t, T, .3), 3 * w(t, T, .3, 2), 0, 9 + 7 * w(t, T, 0, 2)), arm_l=(5 + 4 * w(t, T, .4, 2), 3 * w(t, T, .7), 3 * w(t, T, .6, 2), 0, 9 + 7 * w(t, T, .4, 3)))
clip("idle_1", 6, idle1)
def idle2(t):          # it paws the ground, looks round and snaps with both claws, while the captive nearly breaks free
    T = 6; st = keys(t, (0, 0.), (.7, 0.), (1.15, 1.), (1.4, 0.), (6, 0.)); hit = math.exp(-((t - 1.46) / .1) ** 2); snap = abs(math.sin((t - 2.5) * math.pi * 2.6)) * S((t - 2.5) * 3) * S((4.3 - t) * 3); r = keys(t, (0, (5, 0, 3, 0)), (1.9, (5, 0, 3, 0)), (2.6, (24, 16, 12, 4)), (4.1, (22, 10, 10, 2)), (5.2, (5, 0, 3, 0)), (6, (5, 0, 3, 0)))
    return dict(hull=(-.10 * st, .06 * st, -.04 - .10 * hit + .05 * st), rot=(-2.5 * st + 2 * hit, 2.5 * st, 0), turret=keys(t, (0, 0.), (1.6, -18.), (3.4, 22.), (5.4, 0.), (6, 0.)), feet={"fl": (0, -.15 * st, .75 * st, -14 * st)}, arm_r=(*r, 9 + 26 * snap), arm_l=(*[x * .85 for x in r], 9 + 26 * snap), soul=(1 + .5 * hump(t, 2.2, 5), .9 * hump(t, 2.2, 5), 0))
clip("idle_2", 6, idle2)
TW, DUTY = JOB["motion"]["cycle"], JOB["motion"]["duty"]; STRIDE = SPEED * TW * DUTY; PH = dict(fl=0, rr=0, fr=.5, rl=.5); OFF = dict(fl=(.05, -.30), fr=(-.05, -.30), rl=(.15, .35), rr=(-.15, .35)); TILT = dict(fl=.03, rr=0, fr=.53, rl=.5)
def walk(t):          # diagonal pairs, the front foot of each a moment before the rear one
    F = {}
    for k in LEGS:
        u = (t / TW + TILT[k]) % 1; dx, dy = OFF[k]
        if u < DUTY: y, z, r = -STRIDE / 2 + STRIDE * u / DUTY, 0, 0
        else: q = (u - DUTY) / (1 - DUTY); y = STRIDE / 2 - STRIDE * (q - math.sin(2 * math.pi * q) / (2 * math.pi)); z = .85 * math.sin(math.pi * q) ** 1.15; r = 20 * math.sin(math.pi * min(1, q * 1.7)) * (q < .59) - 14 * hump(q, .5, 1)
        F[k] = (dx, dy + y, z, r)
    return dict(feet=F, hull=(.07 * w(t, TW, .05), 0, -.10 + .07 * w(t, TW, .12, 2)), rot=(2.5 + 1.3 * w(t, TW, .3, 2), 2.2 * w(t, TW, .05), 1.8 * w(t, TW, .25)), turret=-1.5 * w(t, TW, .2), gun=1.5 * w(t, TW, .5, 2), arm_r=(14 + 5 * w(t, TW, .2, 2), 8 + 5 * w(t, TW), 5 * w(t, TW, .4, 2), 0, 12), arm_l=(14 + 5 * w(t, TW, .3, 2), 8 - 5 * w(t, TW), 5 * w(t, TW, .5, 2), 0, 12), soul=(1, .35, 0))
clip("run_1", TW, walk); REST_ARM = (5, 0, 3, 0)
def strike(t, s):          # one claw is torn back and out, rams in across the front and shuts
    sg, o = (1, "l") if s == "r" else (-1, "r"); A = keys(t, (0, REST_ARM), (.40, (34, 52, 20, 14)), (.62, (4, -12, -2, -16)), (.95, (8, -20, 0, -14)), (1.5, REST_ARM)); jaw = keys(t, (0, 9.), (.38, 38.), (.58, 40.), (.70, -4.), (1.0, -4.), (1.5, 9.)); y = keys(t, (0, 0.), (.40, .45), (.62, -1.05), (.95, -.90), (1.5, 0.)); stamp = .45 * hump(t, .36, .62)
    return {"hull": (0, y, -.10 - .10 * hump(t, .5, 1.0)), "rot": (keys(t, (0, 0.), (.40, -6.), (.62, 7.), (.95, 5.), (1.5, 0.)), 0, sg * keys(t, (0, 0.), (.40, -13.), (.62, 15.), (.95, 12.), (1.5, 0.))), "turret": -sg * keys(t, (0, 0.), (.40, -9.), (.62, 11.), (.95, 9.), (1.5, 0.)), "feet": {"f" + o: (0, -.55 * keys(t, (0, 0.), (.36, 0.), (.62, 1.), (1.1, 1.), (1.45, 0.), (1.5, 0.)), stamp + .3 * hump(t, 1.1, 1.45))},
            "arm_" + s: (*A, jaw), "arm_" + o: (*(np.array(REST_ARM) + np.array((13, 14, 4, 0)) * S(t * 3) * S((1.5 - t) * 3)), 16.), "soul": (1.3, .9 * hump(t, .3, 1.3), 0)}
clip("melee_1", 1.5, lambda t: strike(t, "r")); clip("melee_2", 1.5, lambda t: strike(t, "l"))
def slam(t):          # it rears up on its hind legs, both claws high, and comes down with its whole weight
    up = keys(t, (0, 0.), (.65, 1.), (.88, -.28), (1.2, -.24), (1.9, 0.)); A = keys(t, (0, REST_ARM), (.62, (58, 30, 26, 4)), (.88, (-10, -4, -8, -10)), (1.2, (-8, -6, -8, -10)), (1.9, REST_ARM)); j = keys(t, (0, 9.), (.6, 40.), (.84, 36.), (.95, -4.), (1.25, -4.), (1.9, 9.)); q = max(up, 0); hit = math.exp(-((t - .93) / .07) ** 2)
    F = {k: (0, -.5 * keys(t, (0, 0.), (.2, 0.), (.88, 1.), (1.3, 1.), (1.75, 0.), (1.9, 0.)), 1.05 * q ** 1.4 + .25 * hump(t, 1.3, 1.75), -18 * q) for k in ("fl", "fr")}
    return dict(hull=(0, .35 * q - .9 * max(-up, 0) / .28, .42 * q - .20 * hit - .05), rot=(-19 * up + 2 * hit, 0, 0), arm_r=(*A, j), arm_l=(*(x * .94 for x in A), j), feet=F, gun=-5 * up, turret=0, soul=(1.4, max(q, 1.1 * hump(t, .8, 1.7)), 0))
clip("melee_3", 1.9, slam)
def fire(t):          # one shot: the barrel leaps back, the hull rocks on its legs, the captive is thrown about
    k = math.exp(-max(t - .1, 0) / .17) * (t >= .1) * min(1, (t - .1) / .034 + .3); b = keys(t, (0, 0.), (.1, 0.), (.2, 1.), (.75, -.14), (1.2, 0.)); return dict(hull=(0, .30 * b, -.04 - .09 * abs(b)), rot=(-4.5 * b, 0, 0), recoil=.75 * k, arm_r=(5 - 3 * b, 4 * b, 3, 0, 9 + 9 * b), arm_l=(5 - 3 * b, 4 * b, 3, 0, 9 + 9 * b), soul=(1 + .8 * b, max(0, b), 0))
clip("fire_overlay_right", 1.2, fire)
def fall(t, s):          # the hind legs on one side give way, then the rest; it comes down on its belly, the turret slips, the souls go limp
    jolt = hump(t, 0, .4); d = keys(t, (0, 0.), (.38, -.15), (.78, .35), (1.18, 1.), (1.32, .95), (1.45, 1.), (3, 1.)); sp = S((t - .45) / .75); l = S((t - .95) / .6); late = S((t - 1.25) / .8); sd = {k: 1 if k[1] == "l" else -1 for k in LEGS}; weak = ("rl", "fr") if s > 0 else ("rr", "fl")
    F = {k: (sd[k] * ((.95 if k in weak else .30) * sp), (-.45 if k[0] == "f" else .55) * sp, (.35 if k in weak else .2) * hump(t, .45, 1.05), (10 if k[0] == "f" else -8) * l) for k in LEGS}; u = max(d, 0)
    return dict(hull=(s * .18 * sp, .25 * jolt - .25 * sp, .10 * jolt - .35 * min(u, 1)), ground=S((u - .2) / .8) if t < 1.18 else min(1, .9 + .1 * abs(d)), rot=(-9 * jolt + 9 * hump(t, .5, 1.25) + 5 * l, s * (9 * hump(t, .35, 1.2) + 15 * l - 2.5 * math.exp(-((t - 1.55) / .08) ** 2)), s * 10 * sp), feet=F, turret=(38 if s > 0 else -26) * late, droop=6 * late, lean=s * 9 * late, gun=13 * S((t - 1.1) / .5) - 3 * math.exp(-((t - 1.65) / .09) ** 2),
                arm_r=(*(np.array(keys(t, (0, REST_ARM), (.35, (34, 30, 10, 0)), (1.25, (0, 24, -4, 6)), (3, (0, 24, -4, 6))))), 9 + 24 * jolt + 12 * l), arm_l=(*(np.array(keys(t, (0, REST_ARM), (.35, (30, 26, 10, 0)), (1.35, (0, 30, -4, -6)), (3, (0, 30, -4, -6))))), 9 + 24 * jolt + 4 * l), soul=(1.6 * (1 - S((t - 1.3) / 1.0)), 1.2 * hump(t, 0, 1.6), S((t - 1.5) / 1.1)))
clip("die", 3, lambda t: fall(t, 1)); clip("die_2", 3, lambda t: fall(t, -1))
only = a[2:]; arm.animation_data_create(); ORDER = list(B); report = {}
for name, (T, F) in C.items():
    if only and name not in only: continue
    act = bpy.data.actions.new(name); act.use_fake_user = True; arm.animation_data.action = act; Z = []
    for i, p in enumerate(F):
        M, low = pose(p, name, i / 30, T); Z.append(min((low([b]), b) for b in B if len(PTS[b])))
        for k in ORDER:
            par, h = B[k]; rest = np.eye(4); rest[:3, 3] = h - (B[par][1] if par else 0); loc = np.linalg.inv(rest) @ (np.linalg.inv(M[par]) @ M[k] if par else M[k]); b = arm.pose.bones[k]; b.rotation_mode = "QUATERNION"; l, q, _ = Matrix(loc.tolist()).decompose()
            if i and q.dot(b.rotation_quaternion) < 0: q.negate()
            b.location = l; b.rotation_quaternion = q; b.keyframe_insert("location", frame=i); b.keyframe_insert("rotation_quaternion", frame=i)
    for c in [c for l in act.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves]:
        for kp in c.keyframe_points: kp.interpolation = "LINEAR"
    z = min(Z); report[name] = (len(F), "lowest", round(z[0], 2), z[1], "ankle off", round(worst[name], 3), "leg to spare", round(spare[name], 2))
print("PART clips", json.dumps(report)); print("PART step", round(STRIDE, 2), "m on the ground, speed", SPEED); arm.animation_data.action = None
for b in arm.pose.bones: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0)
bpy.context.view_layer.update(); bpy.ops.wm.save_as_mainfile(filepath=f)
for o in bpy.data.objects: o.select_set(o in (L, arm))
bpy.ops.export_scene.gltf(filepath=os.path.join(W, NAME + ".glb"), use_selection=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_tangents=False, export_def_bones=False, export_optimize_animation_size=False, export_yup=True); print("PART", NAME + ".glb", os.path.getsize(os.path.join(W, NAME + ".glb")) >> 10, "KB")
