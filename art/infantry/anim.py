"""Clips for a figure from build.py -> <work dir>/<figure>.glb:  blender -b --factory-startup -P anim.py -- <figure.json> <work dir> [--only=a,b] [--glb]
Without Blender, in seconds: ve-gl/bin/python anim.py <figure.json> <work dir> [--only=a,b] --glb (glview.py says how to make that environment); it writes the clips into a copy of
build/body.glb. Blender is only needed for rigged.blend.

Trunk and legs come from generated motions (motion.py), scaled to the figure's legs, feet held by inverse kinematics; the weapon is led by the tables in clips_rifle.py and both
hands follow it. Falls let go of it. Prints what does not reach, what goes under the floor and how fast the run clip walks (for "moveSpeed")."""
import copy, json, math, os, sys
try: import bpy
except ImportError: bpy = None
import numpy as np
from mathutils import Matrix, Quaternion, Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import importlib, figure, motion as MO, rig as RG
from rig import V, I3, E, mix, rot, curve, frame, A
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]; FIG = figure.read(a[0]); CL = importlib.import_module(FIG.get("clips", "clips_rifle")); W = os.path.abspath(a[1]); NAME = os.path.splitext(os.path.basename(a[0]))[0]; only = [x[7:].split(",") for x in a if x.startswith("--only=")]
if bpy:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "build", "body.blend")); sc = bpy.context.scene; sc.render.fps = 30; arm = next(o for o in sc.objects if o.type == "ARMATURE"); body = next(o for o in sc.objects if o.type == "MESH"); J = json.loads(sc["joints"])
    REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
else:
    import glclips
    if "--coat" in a: glclips.repaint(W, FIG["coat"])          # only the colours again
    sc, body = glclips.load(W); J = sc["joints"]
R_ = RG.Rig(J, body, sc["barrel"], sc["top"], sc["front"], FIG.get("weapon", {}).get("around") == "shaft"); JJ = R_.J; MOT = {}
LEG = JJ["thighl"][0].z - JJ["footl"][0].z; S = LEG / .854; METRES = FIG.get("metres", 2.6); TRUNK = {"pelvis": "Hips", "spine": "Spine2", "chest": "Chest", "neck": "Neck1", "head": "Head"}; SIDE = {"l": "Left", "r": "Right"}


def source(name):
    if name not in MOT: MOT[name] = MO.load(os.path.join(W, "tripo", "m_%s.glb" % name))
    return MOT[name][2:]


def taken(X, G, f, yaw=0.):
    """one frame of a motion as a pose of ours, hips path and feet in our units, without the weapon"""
    Y = rot(yaw, "Z"); g = lambda n: Y @ Matrix(G[n][f].tolist()); x = lambda n: Y @ (V(X[n][f]) * S); P = dict(tr={b: g(n) for b, n in TRUNK.items()}, hips=x("Hips"))
    for d, k in RG.SIDES:
        n = SIDE[d]; an = x(n + "Foot"); off = JJ["foot" + d][0] - V((k * .10 * S, 0, 0)); an = V((an.x, an.y, 0)) + Y @ V((off.x, JJ["pelvis"][0].y + .025, 0)) * 1. + V((0, 0, JJ["foot" + d][0].z + an.z - .085 * S)); hip, kn, a2 = x(n + "Leg"), x(n + "Shin"), x(n + "Foot"); bend = kn - (hip + a2) / 2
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
        raw = raw[:L]; q = c.get("stride", 1) * FIG.get("stride", 1)
        for P in raw:
            for s in "lr": P["f" + s][0].y = P["hips"].y * 0 + P["f" + s][0].y * q
        for P in raw:          # "heel": how much of the lift of the feet stays, for legs under a long robe
            for s in "lr": z0 = JJ["foot" + s][0].z; P["f" + s][0].z = z0 + (P["f" + s][0].z - z0) * c.get("heel", 1)
        c["speed"] = -step.y * q; out = raw + [copy.deepcopy(raw[0])]          # a copy: finish() changes every pose in place, the same one at both ends was changed twice and jumped once per stride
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
    g = c["gun"]; keys = [(t, (*d["G"], *V(d["M"]).normalized(), *V(d["T"]).normalized(), d["w"])) for t, d in g]; v = curve(keys, f); return [V(v[:3]) + V(FIG.get("hold", (0, 0, 0))), V(v[3:6]), V(v[6:9]), float(v[9])]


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


def settle(PP, c):
    """a body on the ground rests on its chest and its hips, and its legs and arms lie down too: generated motions know nothing of a backpack and broad greaves.
    "lay": (upper arm, forearm) degrees below level in the clip: for a thick body, whose shoulders lie high; feet that would hang in the air for want of leg are then drawn in too"""
    n = len(PP); k = np.exp(-(np.arange(-6, 7) / 3.) ** 2 / 2); k /= k.sum(); soft = lambda v: np.convolve(np.pad(v, 6, mode="edge"), k, "valid"); z = np.array([(JJ["pelvis"][0].z + P["p"].z) for P in PP]); L = np.clip((.36 - z) / .16, 0, 1); L = soft(L * L * (3 - 2 * L))
    for _ in range(5):
        th, dz, dl = np.zeros(n), np.zeros(n), {"l": np.zeros(n), "r": np.zeros(n)}; R_.last.clear()
        for f, P in enumerate(PP):
            if L[f] <= 0: continue
            M = R_.solve(P); lc, lp = R_.low(M, "chest", "padl", "padr", "head"), R_.low(M, "pelvis", "hipl", "hipr", "thighl", "thighr", "spine"); d = M["chest"][1] - M["pelvis"][1]; flat = V((d.x, d.y, 0))
            if flat.length > .05: th[f] = max(-.25, min(.25, (lp - lc) / max(flat.length + .15, .2))) * L[f] * .8
            dz[f] = min(lc, lp) * L[f]
            for s in "lr": dl[s][f] = R_.low(M, "calf" + s, "foot" + s) * L[f] * .8
        th, dz = soft(th), soft(dz); dl = {s: soft(v) for s, v in dl.items()}
        for f, P in enumerate(PP):
            if L[f] <= 0: continue
            M_ = P["tr"]; d = (M_["chest"] @ V((0, 0, 1))); u = V((d.x, d.y, 0)); P["p"] = P["p"] - V((0, 0, dz[f]))
            if u.length > .05:
                r = Matrix.Rotation(th[f], 3, u.normalized().cross(V((0, 0, 1)))); [M_.__setitem__(b, r @ M_[b]) for b in M_]
            for s in "lr": P["f" + s][0] = P["f" + s][0] - V((0, 0, dl[s][f]))
    if c.get("lay"):
        R_.last.clear()
        for f, P in enumerate(PP):
            if L[f] <= 0: continue
            M = R_.solve(P)
            for s in "lr":
                hip, an = M["thigh" + s][1], P["f" + s][0]; h = V((an.x - hip.x, an.y - hip.y, 0)); z_ = JJ["foot" + s][0].z * .8; can = math.sqrt(max(.01, (.96 * (R_.ln["thigh" + s] + R_.ln["calf" + s])) ** 2 - (hip.z - z_) ** 2))
                if h.length > can: P["f" + s][0] = an.lerp(V((hip.x, hip.y, 0)) + h * (can / h.length) + V((0, 0, z_)), float(L[f]))
    late = soft(np.r_[np.zeros(5), L[:-5]])          # the arms follow the body down
    for f, P in enumerate(PP):
        for s, side in RG.SIDES:
            out = []
            for x, below in zip(P["arm" + s], c.get("lay", (8, 16))):
                x = (x.normalized() + P["tr"]["chest"] @ V((side * .35 * late[f], 0, 0))).normalized(); flat = math.hypot(x.x, x.y); up = math.degrees(math.atan2(x.z, flat)); t = math.radians(up + min(0, -below - up) * late[f]); k_ = math.cos(t) / max(flat, 1e-3); out.append(V((x.x * k_, x.y * k_, math.sin(t))))
            P["arm" + s] = tuple(out)


def ease(M, f0, more=""):
    """the limbs of a fall, each turn averaged with its neighbours; joints stay together. Nothing before frame f0, where the hands still hold the weapon.
    more: "34" = a third and fourth arm too ("ease34" in the clip)"""
    limbs = [b for d in "lr" for b in ("uarm" + d, "farm" + d, "hand" + d, "pad" + d, "thigh" + d, "calf" + d, "foot" + d, "hip" + d)] + [b + d for d in more for b in ("uarm", "farm", "hand")]; n = len(M); new = {}
    for b in limbs:
        r = 4 if b[:-1] in ("uarm", "farm", "hand", "pad") else 2; q = [m[b][0].to_quaternion() for m in M]
        for f in range(n):
            t = min(1, max(0, (f - f0) / 4)) if r == 4 else 1; a = [0.] * 4
            for k in range(-r, r + 1):
                g = q[min(max(f + k, 0), n - 1)]; w = math.exp(-(k / (r * .55)) ** 2 / 2) * (1 if g.dot(q[f]) >= 0 else -1); a = [x + y * w for x, y in zip(a, g)]
            new[b, f] = q[f].slerp(Quaternion(a).normalized(), t).to_matrix()
        most = 22 if r == 4 else 24
        for f in range(max(1, f0) if r == 4 else 1, n):          # and no limb turns faster than this a frame: a kneeling leg that is thrown forward flipped within one
            p, g = new[b, f - 1].to_quaternion(), new[b, f].to_quaternion(); g = g if p.dot(g) >= 0 else -g; an = math.degrees(2 * math.acos(min(1, p.dot(g)))); new[b, f] = p.slerp(g, min(1, most / max(an, 1e-3))).to_matrix()
    for f, m in enumerate(M):
        for b in limbs: p = R_.par[b]; m[b] = (new[b, f], m[p][1] + m[p][0] @ (JJ[b][0] - JJ[p][0]))


def own_arms(c, P, f, n):
    """a fighter whose arms go their own ways, the weapon fixed in the right fist. "armr", "arml": [(frame, share)], share of the way the arm is held at rest, 0 = as in the motion;
    "leadr", "leadl": [(frame, (upper arm direction, forearm direction, share))], a blow led by hand, seen from the way the chest faces;
    "rolll": [(frame, degrees)] forearm and hand turned about the forearm; "wristl": [(frame, degrees)] the fist against the forearm, what it holds goes along: + cocked back, - towards the line of the arm; "arm3": [(frame, (upper arm pitch, yaw, forearm pitch, yaw, hand pitch))] on top of a slow sway"""
    P["free"] = {d: 1. if c["free"] is True or d in c["free"] else P["free"][d] for d in "lr"}; P["close"] = c.get("close", .05); P["lift"] = c.get("lift", (3, 5)); P["roll"] = {d: float(curve(c["roll" + d], f)[0]) for d in "lr" if c.get("roll" + d)}; P["wrist"] = {d: float(curve(c["wrist" + d], f)[0]) for d in "lr" if c.get("wrist" + d)}; ch = P["tr"]["chest"]
    for d in "lr":
        k = float(curve(c["arm" + d], f)[0]) if c.get("arm" + d) else 0.
        if k > 0: P["arm" + d] = tuple((V(x).normalized() * (1 - k) + ch @ (JJ[b + d][1] - JJ[b + d][0]).normalized() * k).normalized() for x, b in zip(P["arm" + d], ("uarm", "farm")))
        if c.get("lead" + d):
            v = curve(c["lead" + d], f); v = v + np.array([0, 0, .35, 0, 0, 1, 0]) * (P.get("recoil", 0) if d == "r" else 0); y = ch @ V((0, -1, 0)); y = rot(math.degrees(math.atan2(y.x, -y.y)), "Z"); P["arm" + d] = tuple((V(x).normalized() * (1 - v[6]) + y @ V(u).normalized() * v[6]).normalized() for x, u in zip(P["arm" + d], (v[:3], v[3:6])))
    P["extra"] = {b: E(*curve(v, f)) for b, v in c.get("extra", {}).items() if b in JJ}
    if "uarm3" in JJ:
        a, b, e, g, h = curve(c["arm3"], f) if c.get("arm3") else (0,) * 5; w = 2 * math.pi * f / max(n - 1, 1) * c.get("sways", 1); q = c.get("sway", 1)
        for x in c.get("shots", []): k = math.exp(-(f - x) / 1.6) if f >= x else 0; e, h = e + 5 * k, h + 11 * k
        P["arm3"] = (E(-a - 5 * q * math.sin(w), b), E(-e - 9 * q * math.sin(w - .7), g + 5 * q * math.sin(w)), E(-h - 14 * q * math.sin(w - 1.4), g))


def finish(name, c, PP):
    """weapon, look, shots, sinking, letting go; then solve every frame"""
    n = len(PP); M, rel = [], c.get("release"); R_.last.clear(); [P.update(over=c.get("over"), slow=c.get("slow")) for P in PP]; calm(PP, "cycle" in c or bool(c.get("loop")))
    for f, P in enumerate(PP):
        P["p"] = P["hips"] - V((0, 0, S * .96)) + V((0, 0, c.get("sink", 0) + (FIG.get("sink", 0) if "cycle" in c else 0))); P["elbow"] = c.get("elbow", CL.ELBOW); P["gun"] = table(c, f); P["heading"] = I3; P["knees"] = c.get("knees"); P.update({"lift": c["lift"]} if "lift" in c else {}); P["free"] = {"l": 0., "r": 0.}; tr = P["tr"]
        if c.get("upright"): u = c["upright"]; u = float(curve(u, f)[0]) if isinstance(u, list) else u; h = tr["pelvis"].to_euler("ZXY"); y = rot(math.degrees(h.z), "Z"); tr.update({b: mix(tr[b], y, u * q) for b, q in (("pelvis", 1), ("spine", 1), ("chest", .9), ("neck", .8), ("head", .6))})          # generated soldiers stoop
        if c.get("turn"): tr["spine"] = rot(c["turn"] * .5, "Z") @ tr["spine"]; tr["chest"] = rot(c["turn"], "Z") @ tr["chest"]
        if c.get("head"): tr["head"] = mix(tr["head"], E(c.get("chin", 4)), c["head"]); tr["neck"] = mix(tr["chest"], tr["head"], .5)
        if c.get("look"): p, y = curve(c["look"], f); tr["head"] = mix(tr["head"], I3, .6) @ E(p, y); tr["neck"] = mix(tr["chest"], tr["head"], .45)
        for s in c.get("shots", []):
            if f >= s: k = math.exp(-(f - s) / 1.6); P["gun"][0] = P["gun"][0] - P["gun"][1] * .016 * k; P["gun"][1] = (P["gun"][1] + V((0, 0, .035 * k))).normalized(); tr["chest"] = tr["chest"] @ E(-1.6 * k, 1.2 * k); tr["head"] = tr["head"] @ E(-.8 * k)
        if c.get("tilt"): t = float(curve(c["tilt"], f)[0]); [tr.__setitem__(b, rot(t, "X") @ tr[b]) for b in tr]
        P["open"] = c.get("release2") is not None and f >= c["release2"] - 2
        if rel: t = min(1, max(0, (f - rel[0]) / 6)); t = t * t * (3 - 2 * t); P["free"] = {"l": t, "r": min(1, max(0, (f - rel[0]) / (rel[1] - rel[0])))}
        for s in c.get("kick", []):          # the jerk of a shot in one hand
            if f >= s: k = math.exp(-(f - s) / 1.8); tr["chest"] = tr["chest"] @ E(-1.2 * k, -1.5 * k); P["recoil"] = P.get("recoil", 0) + .16 * k
        if c.get("free"): own_arms(c, P, f, n)
        if c.get("reach"): P["reach"] = c["reach"](R_, P, f); P["free"] = {"l": 1., "r": 1.}          # hands on a thing beside him (a gun on wheels): {side: (wrist place, elbow direction, hand turn)}
    if rel: settle(PP, c)
    parts = ("pelvis", "spine", "chest", "head", "hipl", "hipr", "thighl", "thighr", "padl", "padr") + (("calfl", "calfr") if c.get("knees") or name.startswith("die") else ())
    need = np.array([max(0, -R_.low(R_.solve(P), *parts)) for P in PP]); R_.last.clear()
    if need.max() > 0: k = np.array([max(need[max(0, i - 2):i + 3]) for i in range(n)]); need = np.convolve(np.pad(k, 3, mode="edge"), np.ones(7) / 7, "valid")
    for f, P in enumerate(PP): M.append(R_.solve(P, name, f, float(need[f])))
    if c.get("loop") or "cycle" in c:          # hands settle slowly: go round once more so that the end meets the beginning
        M = [R_.solve(P, name, f, float(need[f])) for f, P in enumerate(PP)]; M[-1] = M[0]
    if rel:
        ease(M, rel[0])
        for m in M: k = min(R_.low(m, b) for b in ("calfl", "calfr", "footl", "footr", "thighl", "thighr", "farml", "farmr")); [m.__setitem__(b, (r, h - V((0, 0, min(0, k + .006))))) for b, (r, h) in m.items()]
        for m in M[:rel[1] + 1]: m["gun"] = (m["gun"][0], m["gun"][1] + V((0, 0, max(0, -R_.low(m, "gun")))))
        drop(c, M, rel[1])
        for b in ("heldl", "heldr"):
            if b in JJ:
                for m in M: p = R_.par[b]; m[b] = (m[p][0], m[p][1] + m[p][0] @ (JJ[b][0] - JJ[p][0]))
                for f in range(c["release2"]): m = M[f]; m[b] = (m[b][0], m[b][1] + V((0, 0, max(0, -R_.low(m, b)))))
                drop(c, M, c["release2"], b)
        [flat_blade(w, M, rel[0]) for w in FIG.get("props", []) if w["hand"] in ("handl", "handr") and "held" + w["hand"][-1] not in JJ]
    if FIG.get("swing"): rags(c, M)
    print("PART", name, n, "frames, lifted at most %.3f" % need.max(), "weapon hand bent at most", max(R_.bend.get((name, "r"), [(0, 0)])), "other", max(R_.bend.get((name, "l"), [(0, 0)]))); return M


def rags(c, M):
    """rags on a pole hang down, lag behind and blow back in a run: a weight on a string for every joint in "swing" """
    loop = "cycle" in c or bool(c.get("loop")); n = len(M); g = V((0, 0, -9.81 / METRES / 900)); air = V((0, c.get("speed", 0), 0))
    for b in FIG["swing"]:
        L = (JJ[b][1] - JJ[b][0]).length; rest = (JJ[b][1] - JJ[b][0]).normalized(); p = R_.par[b]; x = M[0][b][1] + V((0, 0, -L)); v = V((0, 0, 0))
        for f in [k for _ in range(4) for k in range(n - 1)] + list(range(n)) if loop else [0] * 90 + list(range(n)):
            top = M[f][b][1]; R = M[f][p][0]; v = v + g; v = v + (air - v) * .07; y = x + v; d = R.inverted() @ (y - top).normalized(); d.y = max(d.y, -.5); d.x = max(-.45, min(.45, d.x)); d = (R @ d.normalized()).normalized(); y = top + d * L
            if y.z < .012: q = V((d.x, d.y, 0)); q = q.normalized() if q.length > .05 else V((0, 1, 0)); h = max(-1, min(1, (.012 - top.z) / L)); y = top + q * L * math.sqrt(1 - h * h) + V((0, 0, h * L))
            v = (y - x) * .985; x = y; M[f][b] = (R_.turn(R, b, y - top), top)


def made(name, c):
    """a clip written out by hand for a body no generated motion fits (clips_beast.py): c["make"](rig, frame) gives whole poses; "lie": [(frame, share)], how far the body rests on the ground"""
    n = c["frames"]; PP = [dict(dict(gun=[JJ["gun"][0], R_.barrel, R_.top, 0.], elbow=CL.ELBOW, free={"l": 1., "r": 1.}, lift=(.6, 1.), close=-9), **c["make"](R_, f)) for f in range(n)]; R_.last.clear(); M = []
    for f, P in enumerate(PP):
        lie = float(curve(c["lie"], f)[0]) if c.get("lie") else 0.; m = R_.solve(P, name, f)
        if lie > 0:          # the whole beast comes down until what hangs lowest touches
            z = min(R_.low(m, b) for b in JJ if b in R_.own); m = {b: (r, h - V((0, 0, z * lie))) for b, (r, h) in m.items()}
        M.append(m)
    if c.get("lie"):          # a body on the ground tips until its weight lies as low as it can, as far as 40 degrees; "sink": what may go into the ground (spikes)
        q = R_.skin(M[-1]); mid = q[~np.isin(R_.own, ["farml", "handl", "farmr", "handr", "farm3", "hand3", "farm4", "hand4"])].mean(0); q = q - mid; sink = c.get("sink", 0.); best = (9e9, 0., 0.); tilt = lambda a, b: np.array(Matrix.Rotation(math.radians(a), 3, "X") @ Matrix.Rotation(math.radians(b), 3, "Y"))
        over = lambda a, b: -float(np.partition(q @ tilt(a, b)[2], int(len(q) * sink))[int(len(q) * sink)])
        x, step = [0., 0.], 8.
        while step > .4:
            to = min((over(x[0] + i * step, x[1] + j * step), x[0] + i * step, x[1] + j * step) for i in (-1, 0, 1) for j in (-1, 0, 1) if max(abs(x[0] + i * step), abs(x[1] + j * step)) <= 40)
            if to[1:] == tuple(x): step /= 2
            x = list(to[1:])
        print("PART   settles by", [round(v, 1) for v in x], "weight at %.3f, was %.3f" % (over(*x), over(0, 0)))
        for f, m in enumerate(M):
            k = float(curve(c["lie"], f)[0]) ** 2; t = Matrix.Rotation(math.radians(x[0] * k), 3, "X") @ Matrix.Rotation(math.radians(x[1] * k), 3, "Y"); p = V(R_.skin(m).mean(0)); m = {b: (t @ r, p + t @ (h - p)) for b, (r, h) in m.items()}
            z = float(np.quantile(R_.skin(m)[:, 2], sink)); M[f] = {b: (r, h - V((0, 0, z * (k if z > 0 else 1)))) for b, (r, h) in m.items()}
    if c.get("lie"): ease(M, c.get("ease", 6), "34" if c.get("ease34") else ""); z = [max(0, -float(np.quantile(R_.skin(m)[:, 2], sink))) for m in M]; M = [{b: (r, h + V((0, 0, max(z[max(0, f - 2):f + 3])))) for b, (r, h) in m.items()} for f, m in enumerate(M)]
    if c.get("lie"): print("PART   lies on", sorted((round(R_.low(M[-1], b), 3), b) for b in JJ if b in R_.own)[:9], "trunk", [round(R_.low(M[-1], b), 3) for b in ("pelvis", "spine", "chest", "head")])
    if c.get("closed"): M[-1] = M[0]
    if "way" in c: c["speed"] = c["way"]
    print("PART", name, n, "frames by hand"); return M


def flat_blade(w, M, f0, over=26):
    """a blade the dead hand still holds ("props") comes to lie on the ground, its point away from the body, and does not stand up out of the fist"""
    b, d0, ln = w["hand"], V(w["points"]).normalized(), w["length"] * abs(w["grip"][0] - w["muzzle"][0]); r, h = M[-1][b]; out = h - M[-1]["chest"][1]; to = V((out.x, out.y, 0)).normalized() * .8; d = r @ d0; to = to + V((d.x, d.y, 0)); to.normalize()
    for f in range(f0, len(M)):
        t = min(1, (f - f0) / over); t = t * t * (3 - 2 * t); r, h = M[f][b]; z = max(-.9, min(.3, (.014 - h.z) / ln)); M[f][b] = (mix(I3, (r @ d0).rotation_difference(to * math.sqrt(1 - z * z) + V((0, 0, z))).to_matrix(), t) @ r, h)


def drop(c, M, f0, gun="gun"):
    """the weapon flies from the hand and comes to rest on its side; gun = "heldl", "heldr": a thing in that hand with a joint of its own ("release2" in the clip)"""
    held = json.loads(sc.get("held", "{}")) if bpy else sc.get("held", {}); G0, barrel = (R_.G0, R_.barrel) if gun == "gun" else (frame(V(held[gun]["barrel"]), V(held[gun]["top"])), V(held[gun]["barrel"]).normalized())
    r, h = M[f0][gun]; r0, h0 = M[f0 - 1][gun]; mid = (JJ[gun][0] + JJ[gun][1]) / 2 - JJ[gun][0]; x = h + r @ mid; v = (x - (h0 + r0 @ mid)) * .5; v = V((max(-.006, min(.006, v.x)), max(-.006, min(.006, v.y)), min(v.z, .004))) + V(c["throw" if gun == "gun" else "throw2"]); g = 9.81 / METRES / 900; flat = .036; m = r @ barrel; m = V((m.x, m.y, 0)).normalized() if V((m.x, m.y)).length > .2 else V((-.8, -.6, 0)); best = None
    for up in (V((0, 0, 1)), V((0, 0, -1))): q = frame(m, m.cross(up)) @ G0.transposed(); ang = (q @ r.transposed()).to_quaternion().angle; best = min(best or (9, None), (min(ang, 2 * math.pi - ang), q), key=lambda t: t[0])
    t_land = None
    for f in range(f0 + 1, len(M)):
        if t_land is None: v.z -= g; x = x + v
        if t_land is None and x.z <= flat: x.z = flat; t_land = f
        if t_land is not None and f <= t_land + 6: k = 1 - (f - t_land) / 6; x = x + V((v.x, v.y, 0)) * k * .5; x.z = flat
        fall = max(1, (t_land or f0 + 14) - f0); q = mix(r, best[1], min(1, (f - f0) / fall)); M[f][gun] = (q, x - q @ mid)
        if FIG.get("skin") == "one": M[f][gun] = (q, x - q @ mid + V((0, 0, max(0, -.004 - R_.low(M[f], gun)))))          # a long magazine


def swing(c, M, loop):
    """"chains" in the figure file: bones that hang one on the other (a whip, a cape) drag behind what carries them. "stiff" = how much they keep to their rest pose, "behind" = a cape stays behind
    the hips by that share of its way at rest (not when he lies on his back), in a fall it is limp, "weight" = how much it falls"""
    for ch in FIG.get("chains", []):
        B = ch["bones"]; root = R_.par[B[0]]; ln = [(JJ[b][1] - JJ[b][0]).length for b in B]; fall = bool(c.get("release")); k = ch.get("stiff", .1) * (.06 if fall else 1); g = .0016 * ch.get("weight", 1) * (3 if fall else 1); wind = V((0, c.get("speed", 0) * .10, 0)); rounds = 3 if loop else 1; n = len(M); P = old = None; lead = [0] * (0 if loop else 12)
        for f in lead + [i for _ in range(rounds) for i in range(n - 1 if loop else n)]:
            r, h = M[f][root]; rest = [h + r @ (JJ[b][1] - JJ[root][0]) for b in B]; top = h + r @ (JJ[B[0]][0] - JJ[root][0])
            if P is None: P, old = [x.copy() for x in rest], [x.copy() for x in rest]
            new = []
            for i, (p, o) in enumerate(zip(P, old)): v = (p - o) * .86; v = v.normalized() * min(v.length, .09); new.append(p + v - V((0, 0, g)) + wind * (i + 1) / len(B) * .5)
            for _ in range(4):
                for i in range(len(B)):
                    a_ = top if i == 0 else new[i - 1]; d0 = (r if i == 0 else turned) @ (JJ[B[i]][1] - JJ[B[i]][0]); new[i] = new[i].lerp(a_ + d0, k)
                    if ch.get("behind") and (not fall or (M[f]["pelvis"][0] @ V((0, 1, 0))).z > -.35): q = M[f]["pelvis"][0].inverted() @ (new[i] - M[f]["pelvis"][1]); least = (JJ[B[i]][1] - JJ["pelvis"][0]).y * ch["behind"]; new[i] = new[i] + M[f]["pelvis"][0] @ V((0, max(0, least - q.y), 0))
                    d = (new[i] - a_).normalized() * ln[i]; up = ch.get("floor", .025) - a_.z          # not into the floor, and no longer than it is
                    if d.z < up: up = min(up, ln[i] * .98); flat = V((d.x, d.y, 0)); flat = flat.normalized() if flat.length > 1e-4 else V((0, 1, 0)); d = flat * math.sqrt(max(ln[i] ** 2 - up * up, 0)) + V((0, 0, up))
                    new[i] = a_ + d; turned = R_.turn(r if i == 0 else turned, B[i], new[i] - a_)
            old, P = P, new; R0, a_ = r, top
            for i, b in enumerate(B): R0 = R_.turn(R0, b, P[i] - a_); M[f][b] = (R0, a_.copy()); a_ = P[i]
        if loop:
            M[-1] = M[0]
            for j, t in ((2, .33), (3, .66)) if n > 8 else ():          # the last places run into the first
                for b in B: M[-j][b] = (mix(M[0][b][0], M[-j][b][0], t), M[-j][b][1])
            for m in M:
                for b, p in zip(B[1:], B): m[b] = (m[b][0], m[p][1] + m[p][0] @ (JJ[b][0] - JJ[p][0]))


if hasattr(CL, "choose"): CL.choose(JJ)
C = {k: {**v, **FIG.get("clips_over", {}).get(k, {})} for k, v in CL.CLIPS.items() if not only or k in only[0]}; names = R_.names; DONE = {}
if bpy: arm.animation_data_create()
for nme, c in C.items():
    MM = made(nme, c) if "make" in c else finish(nme, c, poses(nme, c)); swing(c, MM, "cycle" in c or bool(c.get("loop"))); DONE[nme] = MM; last = {}
    if bpy: act = bpy.data.actions.new(nme); arm.animation_data.action = act
    for fr, M in enumerate(MM if bpy else []):
        pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h) in M.items()}
        for b in names:
            pb = arm.pose.bones[b]; p = R_.par[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.keyframe_insert("location", frame=fr); pb.keyframe_insert("rotation_quaternion", frame=fr)
    loc = lambda M, b: (M[R_.par[b]][0].inverted() @ M[b][0] if R_.par[b] else M[b][0]).to_quaternion(); jump = lambda b: max((round(math.degrees(2 * math.acos(min(1, abs(loc(MM[f], b).dot(loc(MM[f + 1], b))))))), f) for f in range(len(MM) - 1)); print("PART   fastest turns in a frame", sorted(((*jump(b), b) for b in names), reverse=True)[:4])
    lows = [(round(R_.low(M, b), 3), f, b) for f, M in enumerate(MM) for b in names if b in R_.own]; print("PART   lowest place", min(lows), *(["run clip walks %.2f m/s at %.2f m" % (c["speed"] * 30 * METRES, METRES)] if "speed" in c else []))
    if not bpy: continue
    act.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = nme; t.strips.new(nme, 0, act); t.mute = True; arm.animation_data.action = None
print("PART out of reach (times, worst):", {k: (len(v), max(v)) for k, v in R_.over.items()})
if not bpy: glclips.write(W, NAME, J, DONE) if "--glb" in a else None; sys.exit()
for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, "build", "rigged.blend"))
if "--glb" in a:
    for t in arm.animation_data.nla_tracks: t.mute = False
    sc.frame_set(0)
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
    bpy.ops.object.select_all(action="DESELECT"); body.select_set(True); arm.select_set(True); bpy.ops.export_scene.gltf(filepath=os.path.join(W, NAME + ".glb"), use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True); print("PART", NAME + ".glb")
