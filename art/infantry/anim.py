"""Clips for a figure from build.py -> <work dir>/<figure>.glb:  blender -b --factory-startup -P anim.py -- <figure.json> <work dir> [--only=a,b] [--glb]

Trunk and legs come from generated motions (motion.py), scaled to the figure's legs, feet held by inverse kinematics; the weapon is led by the tables in clips_rifle.py and both
hands follow it. Falls let go of it. Prints what does not reach, what goes under the floor and how fast the run clip walks (for "moveSpeed")."""
import bpy, json, math, os, sys
import numpy as np
from mathutils import Matrix, Quaternion, Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import motion as MO, rig as RG, clips_rifle as CL
from rig import V, I3, E, mix, rot, curve, frame, A
a = sys.argv[sys.argv.index("--") + 1:]; FIG = json.load(open(a[0])); W = os.path.abspath(a[1]); NAME = os.path.splitext(os.path.basename(a[0]))[0]; only = [x[7:].split(",") for x in a if x.startswith("--only=")]
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "build", "body.blend")); sc = bpy.context.scene; sc.render.fps = 30; arm = next(o for o in sc.objects if o.type == "ARMATURE"); body = next(o for o in sc.objects if o.type == "MESH")
J = json.loads(sc["joints"]); R_ = RG.Rig(J, body, sc["barrel"], sc["top"], sc["front"]); JJ = R_.J; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}; MOT = {}
LEG = JJ["thighl"][0].z - JJ["footl"][0].z; S = LEG / .854; METRES = FIG.get("metres", 2.6); TRUNK = {"pelvis": "Hips", "spine": "Spine2", "chest": "Chest", "neck": "Neck1", "head": "Head"}; SIDE = {"l": "Left", "r": "Right"}


def source(name):
    if name not in MOT: MOT[name] = MO.load(os.path.join(W, "tripo", "m_%s.glb" % name))
    return MOT[name][2:]


def taken(X, G, f, yaw=0.):
    """one frame of a motion as a pose of ours, hips path and feet in our units, without the weapon"""
    Y = rot(yaw, "Z"); g = lambda n: Y @ Matrix(G[n][f].tolist()); x = lambda n: Y @ (V(X[n][f]) * S); P = dict(tr={b: g(n) for b, n in TRUNK.items()}, hips=x("Hips"))
    for d, k in RG.SIDES:
        n = SIDE[d]; an = x(n + "Foot"); off = JJ["foot" + d][0] - V((k * .10 * S, 0, 0)); an = V((an.x, an.y, 0)) + Y @ V((off.x, off.y + .02, 0)) * 1. + V((0, 0, JJ["foot" + d][0].z + an.z - .085 * S)); hip, kn, a2 = x(n + "Leg"), x(n + "Shin"), x(n + "Foot"); bend = kn - (hip + a2) / 2
        fwd = g(n + "Leg") @ V((k * .12, -1, 0)); P["f" + d] = [an, g(n + "Foot"), bend.normalized() * min(1, bend.length / (.12 * S)) + fwd * .5]; P["arm" + d] = (g("%sArm" % n) @ V((k, 0, 0)), g("%sForeArm" % n) @ V((k, 0, 0)))
    return P


def blend(P, Q, t):
    O = dict(P); O["tr"] = {b: mix(P["tr"][b], Q["tr"][b], t) for b in P["tr"]}; O["hips"] = P["hips"].lerp(Q["hips"], t)
    for d in "lr": O["f" + d] = [P["f" + d][0].lerp(Q["f" + d][0], t), mix(P["f" + d][1], Q["f" + d][1], t), P["f" + d][2].lerp(Q["f" + d][2], t)]; O["arm" + d] = tuple(u.lerp(v, t) for u, v in zip(P["arm" + d], Q["arm" + d]))
    return O
def shift(P, d): P["hips"] = P["hips"] + d; [P["f" + s].__setitem__(0, P["f" + s][0] + d) for s in "lr"]; return P


def cycle(c):
    """the best closed stride in a run: first frame, length, way in a frame"""
    X, G = source(c["motion"]); lo, hi = c["cycle"]; keys = [n for n in X if "Eye" not in n and n != "Jaw"]; Q = np.stack([X[n] - X["Hips"] * (1, 1, 0) for n in keys], 1); best = None
    for L in range(16, 40):
        for f in range(lo, hi - L):
            e = np.abs(Q[f] - Q[f + L]).mean() + np.abs((Q[f + 1] - Q[f]) - (Q[f + L + 1] - Q[f + L])).mean() * 2
            if best is None or e < best[0]: best = (e, f, L)
    e, f, L = best; way = (X["Hips"][f + L] - X["Hips"][f]) / L; print("PART run: frame", f, "length", L, "seam", round(float(e), 4)); return f, L, way


def poses(name, c):
    X, G = source(c["motion"]); out = []
    if "cycle" in c:
        f0, L, way = cycle(c); yaw = math.degrees(math.atan2(way[0], -way[1])) * -1; n = 5; raw = [taken(X, G, f0 + i, yaw) for i in range(L + n)]; step = (rot(yaw, "Z") @ V(way)) * S; h0 = raw[0]["hips"].copy()
        for i, P in enumerate(raw): shift(P, V((-h0.x, -h0.y, 0)) - step * i)
        for i in range(n): raw[i] = blend(raw[L + i], raw[i], (i + 1) / (n + 1))
        raw = raw[:L]; q = c.get("stride", 1)
        for P in raw:
            for s in "lr": P["f" + s][0].y = P["hips"].y * 0 + P["f" + s][0].y * q
        c["speed"] = -step.y * q; out = raw + [raw[0]]
    else:
        lo, hi = c["frames"]; yaw = c.get("yaw", 0)
        if c.get("aim") == "lunge": d = X["Hips"][lo + 26] - X["Hips"][lo]; yaw = -math.degrees(math.atan2(d[0], -d[1]))
        if c.get("aim") == "back": d = X["Hips"][lo] - X["Hips"][lo - 40]; yaw = -math.degrees(math.atan2(d[0], -d[1]))
        raw = [taken(X, G, f, yaw) for f in range(lo, hi + 1)]; n = c.get("loop", 0); mid = raw[0]["hips"] * 1
        for P in raw: P_ = P["hips"] - mid; shift(P, -V((mid.x, mid.y, 0)) - V((P_.x, P_.y, 0)) * (1 - c.get("way", 1)))
        for i in range(n): raw[-1 - i] = blend(raw[0], raw[-1 - i], i / n)
        out = raw
    if "stance" in c:          # feet nearer together than the motion's, and the legs as straight as "tall" says
        for P in out:
            for s, k in RG.SIDES: q = P["f" + s][0]; x0 = JJ["foot" + s][0]; h = P["hips"]; P["f" + s][0] = V((h.x + x0.x + (q.x - h.x - x0.x) * c["stance"], h.y + .01 + (q.y - h.y - .01) * c["stance"], q.z))
        full = (JJ["thighl"][1] - JJ["thighl"][0]).length + (JJ["calfl"][1] - JJ["calfl"][0]).length; lo, hi = -.1, .2
        ext = lambda dz: max((P["hips"] - V((0, 0, S * .96 - dz)) + JJ["pelvis"][0] + P["tr"]["pelvis"] @ (JJ["thigh" + s][0] - JJ["pelvis"][0]) - P["f" + s][0]).length for P in out for s in "lr")
        for _ in range(20): m = (lo + hi) / 2; lo, hi = (m, hi) if ext(m) < full * c.get("tall", .97) else (lo, m)
        for P in out: P["hips"].z += lo
    return out


def table(c, f):
    g = c["gun"]; keys = [(t, (*d["G"], *V(d["M"]).normalized(), *V(d["T"]).normalized(), d["w"])) for t, d in g]; v = curve(keys, f); return [V(v[:3]), V(v[3:6]), V(v[6:9]), float(v[9])]


def calm(PP, loop, r=4):
    """knee directions and the head, averaged over a few frames: a nearly straight leg has no clear knee direction, and some generated motions snap the head round"""
    n = len(PP); w = [math.exp(-(k / (r * .55)) ** 2 / 2) for k in range(-r, r + 1)]; at = (lambda i: i % (n - 1)) if loop else (lambda i: min(max(i, 0), n - 1)); out = []
    for f in range(n):
        h = {d: sum((PP[at(f + k)]["f" + d][2].normalized() * w[k + r] for k in range(-r, r + 1)), V((0, 0, 0))) for d in "lr"}; q0 = PP[f]["tr"]["head"].to_quaternion(); q = [0.] * 4
        for k in range(-r, r + 1): p = PP[at(f + k)]["tr"]["head"].to_quaternion(); g = w[k + r] * (1 if p.dot(q0) >= 0 else -1); q = [a + b * g for a, b in zip(q, p)]
        out.append((h, Quaternion(q).normalized().to_matrix()))
    for P, (h, m) in zip(PP, out):
        P["tr"]["head"] = m
        for d in "lr": P["f" + d][2] = h[d]


def finish(name, c, PP):
    """weapon, look, shots, sinking, letting go; then solve every frame"""
    n = len(PP); M, rel = [], c.get("release"); R_.last.clear(); calm(PP, "cycle" in c or bool(c.get("loop")))
    for f, P in enumerate(PP):
        P["p"] = P["hips"] - V((0, 0, S * .96)) + V((0, 0, c.get("sink", 0))); P["elbow"] = CL.ELBOW; P["gun"] = table(c, f); P["heading"] = I3; P["knees"] = c.get("knees"); P["free"] = {"l": 0., "r": 0.}; tr = P["tr"]
        if c.get("upright"): u = c["upright"]; h = tr["pelvis"].to_euler("ZXY"); y = rot(math.degrees(h.z), "Z"); tr.update({b: mix(tr[b], y, u * q) for b, q in (("pelvis", 1), ("spine", 1), ("chest", .9), ("neck", .8), ("head", .6))})          # generated soldiers stoop
        if c.get("turn"): tr["spine"] = rot(c["turn"] * .5, "Z") @ tr["spine"]; tr["chest"] = rot(c["turn"], "Z") @ tr["chest"]
        if c.get("head"): tr["head"] = mix(tr["head"], E(4), c["head"]); tr["neck"] = mix(tr["chest"], tr["head"], .5)
        if c.get("look"): p, y = curve(c["look"], f); tr["head"] = mix(tr["head"], I3, .6) @ E(p, y); tr["neck"] = mix(tr["chest"], tr["head"], .45)
        for s in c.get("shots", []):
            if f >= s: k = math.exp(-(f - s) / 1.6); P["gun"][0] = P["gun"][0] - P["gun"][1] * .016 * k; P["gun"][1] = (P["gun"][1] + V((0, 0, .035 * k))).normalized(); tr["chest"] = tr["chest"] @ E(-1.6 * k, 1.2 * k); tr["head"] = tr["head"] @ E(-.8 * k)
        if c.get("tilt"): t = float(curve(c["tilt"], f)[0]); [tr.__setitem__(b, rot(t, "X") @ tr[b]) for b in tr]
        if rel: t = min(1, max(0, (f - rel[0]) / 6)); t = t * t * (3 - 2 * t); P["free"] = {"l": t, "r": min(1, max(0, (f - rel[0]) / (rel[1] - rel[0])))}
    parts = ("pelvis", "spine", "chest", "head", "hipl", "hipr", "thighl", "thighr", "padl", "padr") + (("calfl", "calfr") if c.get("knees") or name.startswith("die") else ())
    need = np.array([max(0, -R_.low(R_.solve(P), *parts)) for P in PP]); R_.last.clear()
    if need.max() > 0: k = np.array([max(need[max(0, i - 2):i + 3]) for i in range(n)]); need = np.convolve(np.pad(k, 3, mode="edge"), np.ones(7) / 7, "valid")
    for f, P in enumerate(PP): M.append(R_.solve(P, name, f, float(need[f])))
    if c.get("loop") or "cycle" in c:          # hands settle slowly: go round once more so that the end meets the beginning
        M = [R_.solve(P, name, f, float(need[f])) for f, P in enumerate(PP)]; M[-1] = M[0]
    if rel: drop(c, M, rel[1])
    print("PART", name, n, "frames, lifted at most %.3f" % need.max(), "weapon hand bent at most", max(R_.bend.get((name, "r"), [(0, 0)])), "other", max(R_.bend.get((name, "l"), [(0, 0)]))); return M


def drop(c, M, f0):
    """the weapon flies from the hand and comes to rest on its side"""
    r, h = M[f0]["gun"]; r0, h0 = M[f0 - 1]["gun"]; mid = (JJ["gun"][0] + JJ["gun"][1]) / 2 - JJ["gun"][0]; x = h + r @ mid; v = (x - (h0 + r0 @ mid)) * .5; v = V((max(-.006, min(.006, v.x)), max(-.006, min(.006, v.y)), min(v.z, .004))) + V(c["throw"]); g = 9.81 / METRES / 900; flat = .036; m = r @ R_.barrel; m = V((m.x, m.y, 0)).normalized() if V((m.x, m.y)).length > .2 else V((-.8, -.6, 0)); best = None
    for up in (V((0, 0, 1)), V((0, 0, -1))): q = frame(m, m.cross(up)) @ R_.G0.transposed(); ang = (q @ r.transposed()).to_quaternion().angle; best = min(best or (9, None), (min(ang, 2 * math.pi - ang), q), key=lambda t: t[0])
    t_land = None
    for f in range(f0 + 1, len(M)):
        if t_land is None: v.z -= g; x = x + v
        if t_land is None and x.z <= flat: x.z = flat; t_land = f
        if t_land is not None and f <= t_land + 6: k = 1 - (f - t_land) / 6; x = x + V((v.x, v.y, 0)) * k * .5; x.z = flat
        fall = max(1, (t_land or f0 + 14) - f0); q = mix(r, best[1], min(1, (f - f0) / fall)); M[f]["gun"] = (q, x - q @ mid)


C = {k: dict(v) for k, v in CL.CLIPS.items() if not only or k in only[0]}; arm.animation_data_create(); names = R_.names
for nme, c in C.items():
    MM = finish(nme, c, poses(nme, c)); act = bpy.data.actions.new(nme); arm.animation_data.action = act; last = {}
    for fr, M in enumerate(MM):
        pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h) in M.items()}
        for b in names:
            pb = arm.pose.bones[b]; p = R_.par[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.keyframe_insert("location", frame=fr); pb.keyframe_insert("rotation_quaternion", frame=fr)
    lows = [(round(R_.low(M, b), 3), f, b) for f, M in enumerate(MM) for b in names if b in R_.own]; print("PART   lowest place", min(lows), *(["run clip walks %.2f m/s at %.2f m" % (c["speed"] * 30 * METRES, METRES)] if "speed" in c else []))
    act.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = nme; t.strips.new(nme, 0, act); t.mute = True; arm.animation_data.action = None
print("PART out of reach (times, worst):", {k: (len(v), max(v)) for k, v in R_.over.items()})
for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, "build", "rigged.blend"))
if "--glb" in a:
    for t in arm.animation_data.nla_tracks: t.mute = False
    sc.frame_set(0)
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
    bpy.ops.object.select_all(action="DESELECT"); body.select_set(True); arm.select_set(True); bpy.ops.export_scene.gltf(filepath=os.path.join(W, NAME + ".glb"), use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True); print("PART", NAME + ".glb")
