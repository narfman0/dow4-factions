"""Clips of the Unblinking: pose tables (clips.py) -> solved poses; cloth, feathers and the splinters round the staff are worked out -> baked keys, checks, film, GLB. (Frame of it: fourfold/anim.py.)"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)) + "/"; NAME = os.path.basename(os.path.dirname(os.path.abspath(__file__))); D = os.environ["LEADER_OUT"] + "/"; V = Vector; BODY = "body_fast.blend" if "--fast" in sys.argv else "body.blend"
exec(open(H + "../stage.py").read()); exec(open(H + "skeleton.py").read())
J = {k: (V(a), V(b)) for k, (a, b) in J.items()}; names = list(J); sc.render.fps = 30
arm = next(o for o in sc.objects if o.type == "ARMATURE"); body = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
def E(p, y=0, r=0): return Matrix.Rotation(math.radians(y), 3, "Z") @ Matrix.Rotation(math.radians(p), 3, "X") @ Matrix.Rotation(math.radians(r), 3, "Y")   # pitch forward, yaw to his left, roll
I3 = Matrix.Identity(3); ln = lambda k: (J[k][1] - J[k][0]).length; A = lambda v: np.array(v, float); M3 = lambda m: A([list(r) for r in m]); way = lambda b: J[b][1] - J[b][0]; about = lambda ax, a: Matrix.Rotation(math.radians(a), 3, ax)
def limb(root, tgt, l1, l2, hint):
    d = tgt - root; L = min(max(d.length, abs(l1 - l2) + .01), (l1 + l2) * .997); u = d.normalized(); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0)); q = (hint - u * hint.dot(u)).normalized(); return root + u * a + q * h, root + u * L
turn = lambda par, b, new: (par @ way(b)).rotation_difference(new).to_matrix() @ par
def near(R, t): q = R.to_quaternion(); q = -q if q.w < 0 else q; return Matrix.Rotation(q.angle * t, 3, q.axis) if q.angle > 1e-4 else I3.copy()
PLANE = {s: way("wingA" + s).cross(way("wingB" + s)).normalized() for s in "RL"}; ROD = way("staff").normalized()
CLOTH = {"tab": ["tab1", "tab2"], "tail": ["tail1", "tail2"], **{q + s: [q + s] for q in ("sk", "skB", "str", "sto") for s in "RL"}}

def probe():                                                                     # points of the skin that must not go under the floor
    P, W = [], []
    for o in body:
        gi = {g.index: g.name for g in o.vertex_groups}; vs = o.data.vertices; step = max(1, len(vs) // 9000)
        for v in (vs[i] for i in range(0, len(vs), step)):
            w = {gi[g.group]: g.weight for g in v.groups if g.weight > .02}; s = sum(w.values())
            if s and not any(k.startswith(("foot", "ring")) for k in w): P.append(tuple(v.co)); W.append({k: x / s for k, x in w.items()})
    return A(P), np.array([[w.get(k, 0) for k in names] for w in W])
PP_, PW = probe(); share = lambda *q: PW[:, [names.index(b) for b in q]].sum(1); ARMS = {"R": share("farmR", "handR") > .5, "L": share("farmL", "handL", "fingL", "thumbL") > .5}; WINGS = {s: share("wingA" + s, "wingB" + s, "wingC" + s) > .5 for s in "RL"}
STAFF = share("staff") > .5; CL = {q: share(*b) > .4 for q, b in CLOTH.items()}; rest_ = STAFF | ARMS["R"] | ARMS["L"] | WINGS["R"] | WINGS["L"]
for q in CL.values(): rest_ = rest_ | q
TRUNK = ~rest_; print("PART probes", len(PP_), TRUNK.sum())
def low(M, sel):
    R = A([M3(M[k][0]) for k in names]); T = A([M[k][1] - M[k][0] @ J[k][0] for k in names]); w = PW[sel]; return float((np.einsum("nk,kj,nj->n", w, R[:, 2], PP_[sel]) + w @ T[:, 2]).min())
SOLE = {s: [J["foot" + s][0] + V((dx, dy, -J["foot" + s][0].z)) for dx in (-.13, .16) for dy in (.10, -.20)] for s in "RL"}; SH0 = {s: math.atan2((J["thigh" + s][0] - J["foot" + s][0]).y, (J["thigh" + s][0] - J["foot" + s][0]).z) for s in "RL"}
over, bent = {}, {}
def solve(P, nme="", fr=0, lift=0., lag=None, deep=0):
    """-> bone: (rotation from rest, place of its head[, size]); lag = what the springs add to the loose bones"""
    lag = lag or {}; M = {"root": (I3, V((0, 0, 0)))}; at = lambda b, x: M[b][1] + M[b][0] @ (x - J[b][0]); joint = lambda b, par, r: M.__setitem__(b, (M[par][0] @ r, at(par, J[b][0]))); n_, h_ = A(P["nr"]), P["hr"]
    M["pelvis"] = (E(*P["pr"]), J["pelvis"][0] + V(P["p"]) + V((0, 0, lift))); joint("spine", "pelvis", E(*P["br"])); joint("chest", "spine", E(*P["cr"])); joint("neck1", "chest", E(*(n_ * .5))); joint("neck2", "neck1", E(*(n_ * .5))); joint("head", "neck2", E(*h_)); joint("crest", "head", lag.get("crest", I3) @ about("X", -P["cre"][0])); c = M["chest"][0]; swing = {}
    for s, k in (("R", -1), ("L", 1)):
        # a bird's leg: the shank leans with the way from foot to hip, thigh and shin reach for its upper end
        f = P["f" + s]; hip = at("pelvis", J["thigh" + s][0]); r = E(f[3], f[4]); an = V(f[:3]); down = min((r @ (q - J["foot" + s][0])).z for q in SOLE[s]); an.z = max(an.z, -down); d = hip - an; lean = math.degrees(SH0[s] - math.atan2(d.y, max(d.z, .05))); stand = d.length / (J["thigh" + s][0] - J["foot" + s][0]).length
        sh_ = E(0, f[4]) @ about("X", max(-38, min(52, lean * .9 + f[3] * .45 + (stand - 1) * 110))); hock = an - sh_ @ way("shank" + s); kn, hk = limb(hip, hock, ln("thigh" + s), ln("shin" + s), M["pelvis"][0] @ V((k * .35, -1, .1))); a2 = hk + (an - hk).normalized() * ln("shank" + s)
        if (a2 - an).length > .012: over.setdefault((nme, "leg" + s), []).append((fr, round((a2 - an).length, 3)))
        M["thigh" + s] = (turn(M["pelvis"][0], "thigh" + s, kn - hip), hip); M["shin" + s] = (turn(M["thigh" + s][0], "shin" + s, hk - kn), kn); M["shank" + s] = (turn(M["shin" + s][0], "shank" + s, a2 - hk), hk); M["foot" + s] = (r, a2); t = M["pelvis"][0].transposed() @ (kn - hip); swing[s] = math.degrees(math.atan2(-t.y, -t.z) - math.atan2(-way("thigh" + s).y, -way("thigh" + s).z))
        sh = at("chest", J["uarm" + s][0]); w = V(P["h" + s]); g = P["wo" + s][0]; w = w * g + at("chest", w) * (1 - g) + V((0, 0, P.get("up" + s, 0.))); el, w2 = limb(sh, w, ln("uarm" + s), ln("farm" + s), c @ V((k * .60, .75, -.35)))
        if (w2 - w).length > .03: over.setdefault((nme, "arm" + s), []).append((fr, round((w2 - w).length, 3)))
        u_ = turn(c, "uarm" + s, el - sh); fa = turn(u_, "farm" + s, w2 - el); ax = (w2 - el).normalized(); M["uarm" + s] = (u_, sh)
        if s == "R":                                                             # the staff points where the table says, the forearm turns half of what the hand does
            sd = V(P["sd"]).normalized(); Q = about(sd, P["sr"][0]) @ (fa @ ROD).rotation_difference(sd).to_matrix() @ fa; q = (fa.transposed() @ Q).to_quaternion(); q = -q if q.w < 0 else q; x = fa.transposed() @ ax; tw = 2 * math.atan2(V((q.x, q.y, q.z)).dot(x), q.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi
            M["farmR"] = (about(ax, math.degrees(tw) * .5) @ fa, el); M["handR"] = (Q, w2); bent.setdefault(nme, []).append((round(math.degrees((fa @ way("farmR")).angle(Q @ way("farmR")))), fr)); joint("staff", "handR", I3)
            for b, a, z in (("ring1", P["ra"][0], 8), ("ring2", -P["ra"][0], -14)): joint(b, "staff", about(ROD, a) @ about("X", z * P["rt"][0])); M[b] = (M[b][0], M[b][1] + V((0, 0, -P["rd"][0])), P["rs"][0])
        else:
            ro = -P["rL"][0]; M["farmL"] = (about(ax, ro * .5) @ fa, el); M["handL"] = (about(ax, ro) @ fa @ E(*P["oL"]), w2); g = P["gL"][0]; joint("fingL", "handL", about(V((.25, 1, 0)), g)); joint("thumbL", "handL", about(V((.25, 1, 0)), -g * .8))
        sw, li, fo, fc = P["w" + s]; fo += .85 * li; n = PLANE[s]; joint("wingA" + s, "chest", about("Z", k * sw) @ about(n, -li)); joint("wingB" + s, "wingA" + s, lag.get("wingB" + s, I3) @ about(n, fo)); joint("wingC" + s, "wingB" + s, lag.get("wingC" + s, I3) @ about(n, fc))
    # cloth hangs down more than it follows the hips; a leg that comes up pushes it
    pel, fall = M["pelvis"][0], nme[:3] == "die"; hang = pel.transposed() @ near(pel, .35); ahead, back = max(0, *swing.values()), min(0, *swing.values())
    push = {"tab1": ahead * .30, "tail1": back * .55, "strR": swing["R"] * .45, "strL": swing["L"] * .45, "skR": swing["R"] * .40, "skL": swing["L"] * .40, "skBR": min(0, swing["R"]) * .55, "skBL": min(0, swing["L"]) * .55}
    for b, a in push.items(): joint(b, "pelvis", lag.get(b, I3) @ about("X", -max(-35, min(45, a))) @ near(hang, .35 if fall else .8))
    hc = c.transposed() @ near(c, .3); [joint(b, "chest", lag.get(b, I3) @ near(hc, .8)) for b in ("stoR", "stoL")]; joint("tab2", "tab1", lag.get("tab2", I3) @ about("X", push["tab1"] * .5)); joint("tail2", "tail1", lag.get("tail2", I3) @ about("X", push["tail1"] * .4))
    lo = low(M, TRUNK)
    if lo < -.004 and lift < 1.2 and nme: return solve(P, nme, fr, lift - lo, lag, deep)
    if nme and deep < 7:                                                         # a hand or staff under the floor comes up by itself, he stays where he lies
        d = {"R": min(low(M, ARMS["R"]), low(M, STAFF)), "L": low(M, ARMS["L"])}
        if min(d.values()) < -.006: return solve({**P, **{"up" + s: P.get("up" + s, 0.) - min(0, x) for s, x in d.items()}}, nme, fr, lift, lag, deep + 1)
    def raise_(chain, sel, limit, step, n):
        for _ in range(n):
            if low(M, sel) > limit: break
            for b in chain: w = (M[b][0] @ way(b)).normalized(); ax = w.cross(V((0, 0, 1))); M[b] = ((Matrix.Rotation(math.radians(step), 3, ax.normalized()) if ax.length > .05 else I3) @ M[b][0], at(PAR[b], J[b][0]))
    for q, ch in CLOTH.items(): raise_(ch, CL[q], .004, 4, 30)
    for s in "RL": raise_(["wingA" + s, "wingB" + s, "wingC" + s], WINGS[s], -.01, 1.5, 50)
    if fall and fr > 82:                                                         # what lies on him comes to rest on the floor: how far can it turn down, and so much of it as the time allows
        t = min(1, (fr - 82) / 20); t = t * t * (3 - 2 * t)
        for ch, sel, step, n in [(ch, CL[q], 3, 30) for q, ch in CLOTH.items()] + [(["wingA" + s, "wingB" + s, "wingC" + s], WINGS[s], 2, 30) for s in "RL"]:
            old = {b: M[b] for b in ch}; k = 0
            while k < n and low(M, sel) > .02: raise_(ch, sel, 9, -step, 1); k += 1
            M.update(old); raise_(ch, sel, 9, -step * t, k)
    return M
def curve(keys, t, loop):
    T = np.array([k[0] for k in keys], float); Y = np.array([k[1] for k in keys], float)
    if len(T) == 1: return Y[0]
    h = np.diff(T)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y); hm = lambda a, b: np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
    if len(T) > 2: m[1:-1] = hm(d[:-1], d[1:])
    if loop and len(T) > 2: m[0] = m[-1] = hm(d[-1], d[0])
    i = min(max(np.searchsorted(T, t, "right") - 1, 0), len(T) - 2); H_ = h[i, 0]; x = min(max((t - T[i]) / H_, 0), 1)
    return Y[i] * (2 * x**3 - 3 * x**2 + 1) + m[i] * H_ * (x**3 - 2 * x**2 + x) + Y[i + 1] * (3 * x**2 - 2 * x**3) + m[i + 1] * H_ * (x**3 - x**2)

AR, AL = (tuple(J[b][0]) for b in ("footR", "footL"))
exec(open(H + "clips.py").read()); only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]; C = {k: v for k, v in CLIPS.items() if not only or k in only[0]}
BASE = dict(p=(0, 0, 0), pr=(0, 0, 0), br=(0, 0, 0), cr=(0, 0, 0), nr=(0, 0, 0), hr=(0, 0, 0), cre=(0,), fR=(*AR, 0, 0), fL=(*AL, 0, 0), hR=HR, hL=HL, woR=(1,), woL=(0,), sd=SD, sr=(0,), rL=(0,), oL=(0, 0, 0), gL=(0,), wR=WING, wL=WING, ra=(0,), rt=(1,), rs=(1,), rd=(0,))
SPR = {"crest": (2.2, .22, 1.0, .35), "wingBR": (1.7, .35, .7, .22), "wingBL": (1.8, .35, .7, .22), "wingCR": (1.5, .30, .9, .26), "wingCL": (1.6, .30, .9, .26), "tab1": (1.6, .22, .9, .45), "tab2": (1.9, .18, 1.0, .6), "tail1": (1.4, .22, .9, .45), "tail2": (1.7, .18, 1.0, .6)}      # swings a second, damping, how much shows, the most (radians)
SPR.update({q + s: (hz + .1 * (s == "L"), .20, .9, .45) for q, hz in (("sk", 1.5), ("skB", 1.4), ("str", 1.8), ("sto", 1.9)) for s in "RL"})
def simulate(nme, length, loop, PP):
    poses = [solve(P, nme, f) for f, P in enumerate(PP)]; lag = [dict() for _ in PP]; seq = list(range(1, length + 1)); wind = A((0, .020, 0)) if nme.startswith("run") else A((0, 0, 0))
    for b, (hz, dm, amt, most) in SPR.items():
        tgt = [A(M[b][1] + M[b][0] @ way(b)) for M in poses]; x, v = tgt[0].copy(), np.zeros(3); w = 2 * math.pi * hz; out = [None] * (length + 1); out[0] = x.copy()
        for r in range(5 if loop else 1):
            for f in seq:
                for s in range(4): t = tgt[f - 1] + (tgt[f] - tgt[f - 1]) * (s + 1) / 4 + wind * (b[:4] != "wing"); v += (w * w * (t - x) - 2 * dm * w * v) / 120; x = x + v / 120
                out[f] = x.copy()
            if loop: out[0] = out[length].copy()
        for f, M in enumerate(poses):
            p = PAR[b]; hd = A(M[b][1]); k = 1. if loop else min(1, f / 4, 1 if nme.startswith("die") else (length - f) / 12.); a, c = V(tgt[f] - hd), V(tgt[f] - hd + (out[f] - tgt[f]) * amt * k); R = M[p][0]; q = a.rotation_difference(c); ang = min(q.angle, most); q = Matrix.Rotation(ang, 3, q.axis) if ang > 1e-5 else I3; lag[f][b] = R.transposed() @ q @ R
    return [solve(P, nme, f, 0., lag[f]) for f, P in enumerate(PP)]

arm.animation_data_create()
for nme, (length, ch, loop) in C.items():
    bad = set(ch) - set(BASE); assert not bad, bad; a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}
    PP = [{k: tuple(curve(ch[k], fr, loop)) if k in ch else BASE[k] for k in BASE} for fr in range(length + 1)]; poses = simulate(nme, length, loop, PP)
    for fr, M in enumerate(poses):
        pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h, *_) in M.items()}
        for b in names:
            pb = arm.pose.bones[b]; p = PAR[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.keyframe_insert("location", frame=fr); pb.keyframe_insert("rotation_quaternion", frame=fr)
            if b[:4] == "ring": s = M[b][2]; pb.scale = (s, s, s); pb.keyframe_insert("scale", frame=fr)
    a.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = nme; t.strips.new(nme, 0, a); t.mute = True; arm.animation_data.action = None
print("PART out of reach (frames, worst):", {k: (len(v), max(v, key=lambda x: x[1])) for k, v in over.items()}); print("PART wrist bent at most (degrees, frame):", {k: max(v) for k, v in bent.items()})
def play(nme): a = bpy.data.actions[nme]; arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]
# ---------- checks: what is under the floor, what is torn, how wide he is
for nme, (length, ch, loop) in C.items():
    play(nme); under, worst, wd, by = {}, {}, [9, -9, 9, -9, -9], {}
    for o in body:
        n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); gi = {g.index: g.name for g in o.vertex_groups}; own = np.array([gi[max(x.groups, key=lambda g: g.weight).group] for x in o.data.vertices])
        e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); rl = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); ok = rl > .008
        for fr in range(0, length + 1, 2):
            sc.frame_set(fr); q = np.empty(n * 3); o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); u_ = np.nonzero(q[:, 2] < -.02)[0]; i0, i1 = q[:, 0].argmin(), q[:, 0].argmax()
            if q[i0, 0] < wd[0]: by["right"] = (str(own[i0]), fr)
            if q[i1, 0] > wd[1]: by["left"] = (str(own[i1]), fr)
            wd = [min(wd[0], q[i0, 0]), max(wd[1], q[i1, 0]), min(wd[2], q[:, 1].min()), max(wd[3], q[:, 1].max()), max(wd[4], q[i1, 0] - q[i0, 0])]
            for k in np.unique(own[u_]): under.setdefault(str(k), []).append((float(q[u_][own[u_] == k, 2].min().round(2)), fr))
            s = np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1) / np.maximum(rl, 1e-6)
            for i in np.nonzero(ok & (s > 2.5))[0]: k = tuple(sorted((str(own[e[i, 0]]), str(own[e[i, 1]])))); worst[k] = worst.get(k, 0) + 1
    print("PART", nme, "width %.1f m (%.1f to %.1f, by %s; widest moment %.1f), depth %.1f m;" % ((wd[1] - wd[0]) * 6, wd[0] * 6, wd[1] * 6, by, wd[4] * 6, (wd[3] - wd[2]) * 6), "under the floor:", {k: min(x) for k, x in under.items()}, "stretched >2.5x:", sorted(worst.items(), key=lambda a: -a[1])[:5])
if "--glb" in sys.argv:
    for t in arm.animation_data.nla_tracks: t.mute = False
    arm.animation_data.action = None; sc.frame_set(0)
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.ops.wm.save_as_mainfile(filepath=D + NAME + "_rigged.blend"); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in body]; arm.select_set(True); bpy.ops.export_scene.gltf(filepath=D + NAME + ".glb", use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True)
    for t in arm.animation_data.nla_tracks: t.mute = True
if "--keep" in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=D + "clips_test.blend")
st = [int(a[7:]) for a in sys.argv if a.startswith("--film=")]
if st:
    c = stage(480 if st[0] > 1 else 720, 30); sc.eevee.taa_render_samples = 8; os.makedirs(D + "film", exist_ok=True); aim(c, (-4.4, -7.8, 4.2), (-.0, -.20, .95)); c.data.lens = 105
    if "--back" in sys.argv: aim(c, (4.8, 7.2, 5.5), (0, 0, .9))
    for nme, (length, ch, loop) in C.items():
        play(nme)
        for fr in range(0, length + 1, st[0]): sc.frame_set(fr); sc.render.filepath = f"{D}film/{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
