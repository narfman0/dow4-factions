"""Clips of The Last Toll: pose tables (clips.py) -> solved poses, a rope for chain and clapper -> baked keys, checks, film, GLB."""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)) + "/"; D = os.environ["LEADER_OUT"] + "/"; V = Vector; BODY = "body_fast.blend" if "--fast" in sys.argv else "body.blend"
if os.path.exists(D + "clip_body.txt"): BODY = open(D + "clip_body.txt").read().strip()
exec(open(H + "../stage.py").read()); exec(open(H + "skeleton.py").read())
J = {k: (V(a), V(b)) for k, (a, b) in J.items()}; names = list(J); sc.render.fps = 30
arm = next(o for o in sc.objects if o.type == "ARMATURE"); body = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
def E(p, y=0, r=0): return Matrix.Rotation(math.radians(y), 3, "Z") @ Matrix.Rotation(math.radians(p), 3, "X") @ Matrix.Rotation(math.radians(r), 3, "Y")   # pitch forward, yaw to his left, roll
I3 = Matrix.Identity(3); ln = lambda k: (J[k][1] - J[k][0]).length
def limb(root, tgt, l1, l2, hint):
    d = tgt - root; L = min(max(d.length, abs(l1 - l2) + .01), (l1 + l2) * .997); u = d.normalized(); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0)); q = (hint - u * hint.dot(u)).normalized(); return root + u * a + q * h, root + u * L
turn = lambda par, b, new: (par @ (J[b][1] - J[b][0])).rotation_difference(new).to_matrix() @ par
over = {}
_t = Matrix.Rotation(math.radians(13), 3, "X") @ Matrix.Rotation(math.radians(-4), 3, "Y"); RIM = [V((0, -.14, 1.72)) + _t @ V((r * math.sin(a / 8 * math.pi), r * math.cos(a / 8 * math.pi), z)) for r, z in ((.575, -1.22), (.46, -1.0), (.33, -.35), (.27, 0)) for a in range(16)]
def solve(P, nme="", fr=0, lift=0.):
    """-> bone: (rotation from rest, place of its head)"""
    M = {"root": (I3, V((0, 0, 0)))}; at = lambda b, x: M[b][1] + M[b][0] @ (x - J[b][0])
    M["pelvis"] = (E(*P["pr"]), J["pelvis"][0] + V(P["p"])); M["body"] = (M["pelvis"][0] @ E(*P["br"]), at("pelvis", J["body"][0])); c = M["body"][0]
    M["bell"] = (c @ E(P["bs"][0], 0, P["bs"][1]), at("body", J["bell"][0])); M["ember"] = (M["bell"][0], at("bell", J["ember"][0])); M["head"] = (c @ E(*P["hr"]), at("body", J["head"][0])); M["beard"] = (M["head"][0].to_quaternion().slerp(I3.to_quaternion(), .45).to_matrix() @ E(P["bd"][0], 0, P["bd"][1]), at("head", J["beard"][0]))
    for s, k in (("R", -1), ("L", 1)):
        f = P["f" + s]; hip = at("pelvis", J["thigh" + s][0]); an = V(f[:3]); kn, a2 = limb(hip, an, ln("thigh" + s), ln("calf" + s), M["pelvis"][0] @ V((k * .5, -1, .1)))
        if (a2 - an).length > .012: over.setdefault((nme, "leg" + s), []).append((fr, round((a2 - an).length, 3)))
        M["thigh" + s] = (turn(M["pelvis"][0], "thigh" + s, kn - hip), hip); M["calf" + s] = (turn(M["thigh" + s][0], "calf" + s, a2 - kn), kn); M["foot" + s] = (E(f[3], f[4]), a2)
        sh = at("body", J["uarm" + s][0]); w = V(P["h" + s]); el, w2 = limb(sh, w, ln("uarm" + s), ln("farm" + s), c @ V((k * .80, .55, -.12)))
        if (w2 - w).length > .02: over.setdefault((nme, "arm" + s), []).append((fr, round((w2 - w).length, 3)))
        M["uarm" + s] = (turn(c, "uarm" + s, el - sh), sh); M["farm" + s] = (turn(M["uarm" + s][0], "farm" + s, w2 - el), el); M["hand" + s] = (M["farm" + s][0].to_quaternion().slerp(I3.to_quaternion(), .55).to_matrix() @ E(*P["o" + s]), w2); M["fing" + s] = (M["hand" + s][0] @ E(P["g" + s][0]), at("hand" + s, J["fing" + s][0]))
    low = min((at("bell", x)).z for x in RIM) - .004
    if low < 0 and lift < .6: return solve(dict(P, p=(P["p"][0], P["p"][1], P["p"][2] - low + 1e-4)), nme, fr, lift - low)      # the bell stands or lies on the ground, never in it
    foot = at("bell", V((0, -.2, .55))); up = M["bell"][0] @ V((0, 0, 1)); drip = V((foot.x, foot.y, max(foot.z, .06)))
    M["streams"] = (I3, drip); M["drop1"] = (I3, drip + V((0, 0, max(P["dz1"][0], .05 - drip.z)))); M["drop2"] = (I3, drip + V((0, 0, max(P["dz2"][0], .05 - drip.z)))); M["pool"] = (I3, V((M["pelvis"][1].x, M["pelvis"][1].y - .20, 0)))
    return M
def curve(keys, t, loop):
    T = np.array([k[0] for k in keys], float); Y = np.array([k[1] for k in keys], float)
    if len(T) == 1: return Y[0]
    h = np.diff(T)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y); hm = lambda a, b: np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
    if len(T) > 2: m[1:-1] = hm(d[:-1], d[1:])
    if loop and len(T) > 2: m[0] = m[-1] = hm(d[-1], d[0])
    i = min(max(np.searchsorted(T, t, "right") - 1, 0), len(T) - 2); H_ = h[i, 0]; x = min(max((t - T[i]) / H_, 0), 1)
    return Y[i] * (2 * x**3 - 3 * x**2 + 1) + m[i] * H_ * (x**3 - 2 * x**2 + x) + Y[i + 1] * (3 * x**2 - 2 * x**3) + m[i + 1] * H_ * (x**3 - x**2)
AR, AL, HR, HL = (tuple(J[b][0]) for b in ("footR", "footL", "handR", "handL")); KNOB = CLAPPER - .15; KN = tuple(J["clapper"][0].lerp(J["clapper"][1], KNOB / CLAPPER))
BASE = dict(p=(0, 0, 0), pr=(0, 0, 0), br=(0, 0, 0), bs=(0, 0), hr=(0, 0, 0), bd=(0, 0), fR=(*AR, 0, 0), fL=(*AL, 0, 0), hR=HR, hL=HL, oR=(0, 0, 0), oL=(0, 0, 0), gR=(0,), gL=(0,), em=(1,), st=(1,), po=(1,), dz1=(0,), dz2=(0,), ds1=(.02,), ds2=(.02,), kn=KN, kw=(0,))
SIZE = {"ember": "em", "streams": "st", "pool": "po", "drop1": "ds1", "drop2": "ds2"}
exec(open(H + "clips.py").read()); only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]; C = {k: v for k, v in CLIPS.items() if not only or k in only[0]}

# ---------- chain and clapper: points a link apart, the last one the clapper's knob; the hand holds the first
RP = np.array([list(J["link%d" % (i + 1)][0]) for i in range(N_LINK)] + [list(J["clapper"][0]), KN]); SEG = np.linalg.norm(np.diff(RP, axis=0), axis=1); FLOOR = np.array([.03] * N_LINK + [.055, .152]); IM = np.array([0.] + [1.] * (N_LINK - 1) + [.5, .06]); GRIP0 = V(GRIP)
def stiff(X):
    """links keep their length, the hand's end wins, nothing under the floor"""
    X = X.copy()
    for _ in range(80):
        for i in range(len(SEG)): d = X[i + 1] - X[i]; X[i + 1] = X[i] + d * SEG[i] / max(np.linalg.norm(d), 1e-9)
        if (X[1:, 2] >= FLOOR[1:] - .004).all(): break
        X[1:, 2] = np.maximum(X[1:, 2], FLOOR[1:])
    return X
def rope(X, Xo, hands, knob, kw, ground, sub=10, G=5.0):
    """one frame: hands = place of the hand at its start and end, knob the same for the led place, ground = way of the floor in it"""
    for s in range(sub):
        t = (s + 1) / sub; h = hands[0] + (hands[1] - hands[0]) * t; vel = (X - Xo) * .985; Xo = X.copy(); X = X + vel; X[1:, 2] -= G / (30 * sub) ** 2; X[0] = h; w = kw ** .5
        for _ in range(24):
            if w > 0: X[-1] += ((knob[0] + (knob[1] - knob[0]) * t) - X[-1]) * w * .5
            for i in range(len(SEG)):
                d = X[i + 1] - X[i]; L = np.linalg.norm(d); a, b = IM[i], IM[i + 1]; q = d * (1 - SEG[i] / max(L, 1e-9)) / (a + b); X[i] += q * a; X[i + 1] -= q * b
            X[0] = h
        on = X[:, 2] < FLOOR + .002; X[:, 2] = np.maximum(X[:, 2], FLOOR); mu = .22
        Xo[on, 2] = X[on, 2]; Xo[on, :2] += ((X[on, :2] - Xo[on, :2]) - np.array([0, ground / sub])) * mu
    return stiff(X), Xo
def grip(M): return np.array(M["handR"][1] + M["handR"][0] @ (GRIP0 - J["handR"][0]))
def chain_of(nme, length, loop, poses, PP):
    hands = [grip(M) for M in poses]; X, Xo = RP.copy(), RP.copy(); g = STEP * 1.0 if nme.startswith("run") else 0.; out = []
    rest = settle(); rounds = 5 if loop else 1
    X, Xo = rest.copy(), rest.copy()
    for r in range(rounds):
        out = [X.copy()] if not r else [out[-1]]
        for f in range(1, length + 1): X, Xo = rope(X, Xo, (hands[f - 1], hands[f]), (np.array(PP[f - 1]["kn"]), np.array(PP[f]["kn"])), PP[f]["kw"][0], g); out.append(X.copy())
    n = 16 if loop else 18
    if nme.startswith("die"): return out
    goal = out[0] if loop else rest
    for i in range(n + 1):      # the end meets the beginning
        f = length - n + i; t = i / n; t = t * t * (3 - 2 * t); out[f] = out[f] * (1 - t) + goal * t
        out[f] = stiff(out[f])
    return out
_rest = []
def settle():
    if not _rest:
        h = grip(solve(BASE)); X, Xo = RP.copy(), RP.copy()
        for _ in range(60): X, Xo = rope(X, Xo, (h, h), (np.array(KN),) * 2, 0, 0.)
        _rest.append(X); print("PART rest: chain moved", np.abs(X - RP).max().round(3))
    return _rest[0]
def put_chain(M, X):
    last = None
    for i in range(N_LINK + 1):
        b = "link%d" % (i + 1) if i < N_LINK else "clapper"; d = V(X[i + 1] - X[i]); d0 = (J[b][1] - J[b][0]) if i < N_LINK else V(RP[-1] - RP[-2]); par = last if last is not None else I3; r = (par @ d0).rotation_difference(d).to_matrix() @ par; M[b] = (r, V(X[i])); last = r

STEP = .54 / (.58 * 46)      # way of the floor in a frame while he walks
arm.animation_data_create()
for nme, (length, ch, loop) in C.items():
    bad = set(ch) - set(BASE); assert not bad, bad; a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}
    PP = [{k: tuple(curve(ch[k], fr, loop)) if k in ch else BASE[k] for k in BASE} for fr in range(length + 1)]; poses = [solve(P, nme, fr) for fr, P in enumerate(PP)]; X = chain_of(nme, length, loop, poses, PP)
    print("PART", nme, "knob lowest %.2f, link over its place %.3f" % (min(x[-1, 2] for x in X), max(abs(np.linalg.norm(np.diff(x, axis=0), axis=1) - SEG).max() for x in X)))
    for fr, M in enumerate(poses):
        put_chain(M, X[fr]); pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h) in M.items()}
        for b in names:
            pb = arm.pose.bones[b]; p = PAR[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.keyframe_insert("location", frame=fr); pb.keyframe_insert("rotation_quaternion", frame=fr)
            if b in SIZE: s = PP[fr][SIZE[b]][0]; pb.scale = (s, s, s) if b != "pool" else (s, s, s); pb.keyframe_insert("scale", frame=fr)
    a.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = nme; t.strips.new(nme, 0, a); t.mute = True; arm.animation_data.action = None
print("PART out of reach (frame, by how much):", {k: (len(v), max(v, key=lambda x: x[1])) for k, v in over.items()})
def play(nme): a = bpy.data.actions[nme]; arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]
# ---------- checks: what is under the floor, what is torn
for nme, (length, ch, loop) in C.items():
    play(nme); under, worst = {}, {}
    for o in body:
        n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); gi = {g.index: g.name for g in o.vertex_groups}; own = np.array([gi[max(x.groups, key=lambda g: g.weight).group] for x in o.data.vertices])
        e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); rl = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); ok = rl > .008
        for fr in range(0, length + 1, 4):
            sc.frame_set(fr); q = np.empty(n * 3); o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); u = np.nonzero(q[:, 2] < -.02)[0]
            for k in np.unique(own[u]):
                if k not in ("pool", "streams", "drop1", "drop2"): under.setdefault(str(k), []).append((float(q[u][own[u] == k, 2].min().round(2)), fr))
            s = np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1) / np.maximum(rl, 1e-6)
            for i in np.nonzero(ok & (s > 2.5))[0]: k = tuple(sorted((str(own[e[i, 0]]), str(own[e[i, 1]])))); worst[k] = worst.get(k, 0) + 1
    print("PART", nme, "under the floor:", {k: min(x) for k, x in under.items()}, "stretched >2.5x:", sorted(worst.items(), key=lambda a: -a[1])[:5])
if "--glb" in sys.argv:
    for t in arm.animation_data.nla_tracks: t.mute = False
    arm.animation_data.action = None; sc.frame_set(0)
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.ops.wm.save_as_mainfile(filepath=D + "last_toll_rigged.blend"); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in body]; arm.select_set(True); bpy.ops.export_scene.gltf(filepath=D + "last_toll.glb", use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True)
    for t in arm.animation_data.nla_tracks: t.mute = True
st = [int(a[7:]) for a in sys.argv if a.startswith("--film=")]
if st:
    c = stage(480 if st[0] > 1 else 720, 30); sc.eevee.taa_render_samples = 8; os.makedirs(D + "film", exist_ok=True); aim(c, (-4.4, -7.8, 3.6), (-.1, -.35, 1.0)); c.data.lens = 92
    for nme, (length, ch, loop) in C.items():
        play(nme)
        for fr in range(0, length + 1, st[0]): sc.frame_set(fr); sc.render.filepath = f"{D}film/{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
