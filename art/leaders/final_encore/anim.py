"""Clips of the dancer: pose tables (clips.py) -> solved poses; train, apron and the fan's tremble are worked out -> baked keys, checks, film, GLB."""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)) + "/"; NAME = os.path.basename(os.path.dirname(os.path.abspath(__file__))); D = os.environ["LEADER_OUT"] + "/"; V = Vector; BODY = "body_fast.blend" if "--fast" in sys.argv else "body.blend"
exec(open(H + "../stage.py").read()); exec(open(H + "skeleton.py").read())
J = {k: (V(a), V(b)) for k, (a, b) in J.items()}; names = list(J); sc.render.fps = 30
arm = next(o for o in sc.objects if o.type == "ARMATURE"); body = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
def E(p, y=0, r=0): return Matrix.Rotation(math.radians(y), 3, "Z") @ Matrix.Rotation(math.radians(p), 3, "X") @ Matrix.Rotation(math.radians(r), 3, "Y")   # pitch forward, yaw to his left, roll
I3 = Matrix.Identity(3); ln = lambda k: (J[k][1] - J[k][0]).length; A = lambda v: np.array(v, float); M3 = lambda m: A([list(r) for r in m])
def limb(root, tgt, l1, l2, hint):
    d = tgt - root; L = min(max(d.length, abs(l1 - l2) + .01), (l1 + l2) * .997); u = d.normalized(); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0)); q = (hint - u * hint.dot(u)).normalized(); return root + u * a + q * h, root + u * L
turn = lambda par, b, new: (par @ (J[b][1] - J[b][0])).rotation_difference(new).to_matrix() @ par
FREE = [c + str(i) for c in CLOTH for i in range(4)]; FANS = list(FAN); SPREAD = {"fan0": 0, "fanR1": -1, "fanR2": -2, "fanL1": 1, "fanL2": 2}
JAW = {}
for s in "RL": h = J["jaw" + s][0]; k = -1 if s == "R" else 1; JAW[s] = (J["jaw" + s][1] - h).cross(V((k * .87, -.45, 1.36)) - h).normalized()

def probe():
    P, W = [], []
    for o in body:
        gi = {g.index: g.name for g in o.vertex_groups}; vs = o.data.vertices; step = max(1, len(vs) // 9000)
        for v in (vs[i] for i in range(0, len(vs), step)):
            w = {gi[g.group]: g.weight for g in v.groups if g.weight > .02}; s = sum(w.values())
            if s and not any(k in FREE for k in w): P.append(tuple(v.co)); W.append({k: x / s for k, x in w.items()})
    ks = [k for k in names if k not in FREE]; return A(P), np.array([[w.get(k, 0) for k in ks] for w in W]), ks
PP_, PW, PK = probe(); of = lambda *b: PW[:, [PK.index(k) for k in b]].sum(1) > .5
FOOT = {s: of("foot" + s) for s in "RL"}; CLAW = {s: of("farm" + s, "claw" + s, "jaw" + s) for s in "RL"}; BLADE = {s: of("lfor" + s, "sword" + s) for s in "RL"}; FANP = of(*FANS); TRUNK = ~(FOOT["R"] | FOOT["L"] | CLAW["R"] | CLAW["L"] | BLADE["R"] | BLADE["L"] | FANP)
SOLE = {s: [V(p) - J["foot" + s][0] for p in PP_[FOOT[s] & (PP_[:, 2] < .05)]] for s in "RL"}; print("PART probes", len(PP_), "soles", {s: len(q) for s, q in SOLE.items()})
def low(M, sel):
    R = A([M3(M[k][0]) for k in PK]); T = A([M[k][1] - M[k][0] @ J[k][0] for k in PK]); w = PW[sel]; return float((np.einsum("nk,kj,nj->n", w, R[:, 2], PP_[sel]) + w @ T[:, 2]).min())
over = {}
def solve(P, nme="", fr=0, lift=0., deep=0):
    """-> bone: (rotation from rest, place of its head); cloth comes later"""
    M = {"root": (I3, V((0, 0, 0)))}; at = lambda b, x: M[b][1] + M[b][0] @ (x - J[b][0]); joint = lambda b, par, r: M.__setitem__(b, (M[par][0] @ r, at(par, J[b][0])))
    M["pelvis"] = (E(*P["pr"]), J["pelvis"][0] + V(P["p"]) + V((0, 0, lift))); joint("spine", "pelvis", E(*P["br"])); joint("chest", "spine", E(*P["cr"])); joint("neck", "chest", E(*P["nr"])); joint("head", "neck", E(*P["hr"])); c = M["chest"][0]
    for b in FANS: joint(b, "chest", E(P["ft"][0]) @ E(0, 0, SPREAD[b] * P["fo"][0]))
    miss = lambda what, d, fr, tol: d > tol and over.setdefault((nme, what), []).append((fr, round(d, 3)))
    for s, k in (("R", -1), ("L", 1)):
        f = P["f" + s]; hip = at("pelvis", J["thigh" + s][0]); r = E(f[3], f[4]); an = V(f[:3]); an.z = max(an.z, -min((r @ q).z for q in SOLE[s])); kn, a2 = limb(hip, an, ln("thigh" + s), ln("calf" + s), M["pelvis"][0] @ V((k * .45, -1, .1))); miss("leg" + s, (a2 - an).length, fr, .012)
        M["thigh" + s] = (turn(M["pelvis"][0], "thigh" + s, kn - hip), hip); M["calf" + s] = (turn(M["thigh" + s][0], "calf" + s, a2 - kn), kn); M["foot" + s] = (r, a2)
        for up, fo_, end, wr, aim_, hint in (("uarm", "farm", "claw", "h", "a", (k * .35, .25, -1)), ("larm", "lfor", "sword", "s", "t", (k * .6, .75, -.45))):
            sh = at("chest", J[up + s][0]); w = V(P[wr + s]); el, w2 = limb(sh, w, ln(up + s), ln(fo_ + s), c @ V(hint)); miss(up + s, (w2 - w).length, fr, .03)
            M[up + s] = (turn(c, up + s, el - sh), sh); M[fo_ + s] = (turn(M[up + s][0], fo_ + s, w2 - el), el); M[end + s] = (turn(M[fo_ + s][0], end + s, V(P[aim_ + s]) - w), w2)
        joint("jaw" + s, "claw" + s, Matrix.Rotation(math.radians(-P["g" + s][0]), 3, JAW[s]))
    lo = low(M, TRUNK)
    if lo < -.004 and lift < 1.2 and nme: return solve(P, nme, fr, lift - lo, deep)
    Q = dict(P)
    for part, keys in ((CLAW, "ha"), (BLADE, "st")):                          # what an arm holds comes up off the floor by itself
        for s in "RL":
            dip = low(M, part[s])
            if dip < -.006:
                for q in keys: Q[q + s] = tuple(A(Q[q + s]) + (0, 0, -dip * (1. if q in "at" else .5)))
    if Q != P and nme and deep < 6: return solve(Q, nme, fr, lift, deep + 1)
    if nme:
        n = 0
        while low(M, FANP) < -.004 and n < 30: n += 1; P = dict(P, ft=(P["ft"][0] - 2 if M["chest"][0].col[2].y > 0 else P["ft"][0] + 2,)); [joint(b, "chest", E(P["ft"][0]) @ E(0, 0, SPREAD[b] * P["fo"][0])) for b in FANS]
    a = math.radians(P["sp"][0])
    if a: S = Matrix.Rotation(a, 3, "Z"); c0 = V((P["pv"][0], P["pv"][1], 0)); M = {b: (S @ r, c0 + S @ (q - c0)) if b != "root" else (r, q) for b, (r, q) in M.items()}
    return M
def curve(keys, t, loop):
    T = np.array([k[0] for k in keys], float); Y = np.array([k[1] for k in keys], float)
    if len(T) == 1: return Y[0]
    h = np.diff(T)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y); hm = lambda a, b: np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
    if len(T) > 2: m[1:-1] = hm(d[:-1], d[1:])
    if loop and len(T) > 2: m[0] = m[-1] = hm(d[-1], d[0])
    i = min(max(np.searchsorted(T, t, "right") - 1, 0), len(T) - 2); H_ = h[i, 0]; x = min(max((t - T[i]) / H_, 0), 1)
    return Y[i] * (2 * x**3 - 3 * x**2 + 1) + m[i] * H_ * (x**3 - 2 * x**2 + x) + Y[i + 1] * (3 * x**2 - 2 * x**3) + m[i + 1] * H_ * (x**3 - x**2)

exec(open(H + "clips.py").read()); only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]; C = {k: v for k, v in CLIPS.items() if not only or k in only[0]}

# ---------- cloth: three strips of five points that hang from the belt; the two of the train hold each other
PT = {c: [A(J[c + str(i)][0]) for i in range(4)] + [A(J[c + "3"][1])] for c in CLOTH}; CH = list(CLOTH); X_REST = np.concatenate([PT[c] for c in CH]); IDX = {c: [5 * i + k for k in range(5)] for i, c in enumerate(CH)}
EDGE = [(IDX[c][i], IDX[c][i + 1]) for c in CH for i in range(4)]; CROSS = [(IDX["a"][i], IDX["b"][i]) for i in range(1, 5)]; LEN = [np.linalg.norm(X_REST[i] - X_REST[j]) for i, j in EDGE]; LENX = [np.linalg.norm(X_REST[i] - X_REST[j]) for i, j in CROSS]; FIX = np.array([IDX[c][0] for c in CH]); FREEP = np.setdiff1d(np.arange(len(X_REST)), FIX)
WAY = np.array([1. if c != "c" else -1. for c in CH for _ in range(5)])        # the train stays behind the legs, the apron in front
def hang(M): return np.array([M[1] + M[0] @ (V(p) - J["pelvis"][0]) for p in X_REST])
def legs(M): return [(A(M[b + s][1]), A(M[b + s][1] + M[b + s][0] @ (J[b + s][1] - J[b + s][0])), r) for s in "RL" for b, r in (("thigh", .125), ("calf", .10))]
def step(X, Xo, h0, h1, g0, g1, up, wind, sub=8, G=5.0):
    for q in range(sub):
        t = (q + 1) / sub; rest = h0 + (h1 - h0) * t; vel = (X - Xo) * .975; Xo = X.copy(); X = X + vel; X[:, 2] -= G / (30 * sub) ** 2; X[:, 1] += wind / (30 * sub) ** 2; X[FIX] = rest[FIX]
        stiff = np.tile([0, .10, .03, .010, .004], len(CH))[:, None] * up; X = X + (rest - X) * stiff
        for _ in range(8):
            for E_, L_, lim in ((EDGE, LEN, 1.), (CROSS, LENX, 1.25)):
                for (i, j), L in zip(E_, L_):
                    d = X[j] - X[i]; l = math.sqrt(d @ d); mi, mj = (0. if i in FIX else 1.), 1.
                    if lim > 1 and L / lim <= l <= L * 1.1: continue
                    q_ = d * ((1 - L / max(l, 1e-9)) / (mi + mj)); X[i] += q_ * mi; X[j] -= q_ * mj
            for (p, e, r), (p2, e2, _) in zip(g0, g1):
                p, e = p + (p2 - p) * t, e + (e2 - e) * t; ax = e - p; u = np.clip((X - p) @ ax / (ax @ ax), 0, 1); c = p + u[:, None] * ax; d = X - c; l = np.linalg.norm(d, axis=1); hit = (l < r) & (np.arange(len(X)) % 5 > 0)
                if up > .5: rad = np.sqrt(np.maximum(r * r - np.minimum(d[:, 0] ** 2, r * r), 0)); near_ = (abs(d[:, 0]) < r) & (abs(d[:, 2]) < .08) & (d[:, 1] * WAY < rad) & (np.arange(len(X)) % 5 > 0); X[near_, 1] = (c[:, 1] + WAY * rad)[near_]
                else: X[hit] = c[hit] + d[hit] / np.maximum(l[hit], 1e-6)[:, None] * r
            X[:, 2] = np.maximum(X[:, 2], .03)
        on = X[:, 2] < .032; Xo[on] += (X[on] - Xo[on]) * .4
    return X, Xo
def simulate(nme, length, loop, PP):
    poses = [solve(P, nme, f) for f, P in enumerate(PP)]; h = [hang(M["pelvis"]) for M in poses]; g = [legs(M) for M in poses]; w = [5.0 * (WIND if nme.startswith("run") else 0.)] * (length + 1); up = [1. if (M["pelvis"][0] @ V((0, 0, 1))).z > .6 else 0. for M in poses]; X = h[0].copy(); Xo = X.copy(); fl = [None] * (length + 1); n = 20 if loop else 12
    spun = [abs(P["sp"][0]) % 360 > 1 for P in PP]
    for _ in range(60): X, Xo = step(X, Xo, h[0], h[0], g[0], g[0], up[0], w[0])
    fl[0] = X.copy()
    for r in range(4 if loop else 1):
        for f in range(1, length + 1): X, Xo = step(X, Xo, h[f - 1], h[f], g[f - 1], g[f], up[f] * (0. if spun[f] else 1.) if nme.startswith("melee") else up[f], w[f]); fl[f] = X.copy()
        if loop: fl[0] = fl[length].copy()
    if not nme.startswith("die"):                                             # the end meets the beginning
        X1 = fl[0].copy()
        for i in range(n + 1): f = length - n + i; t = i / n; t = t * t * (3 - 2 * t); fl[f] = h[f] + (fl[f] - h[f]) * (1 - t) + (X1 - h[0]) * t
    # the fan trembles after what the chest does: a spring for its tilt and one for its roll
    st = [0., 0.]; vl = [0., 0.]; lag = [(0., 0.)] * (length + 1); dir_ = [(M["chest"][0] @ V((0, 0, 1)), M["chest"][1]) for M in poses]
    for r in range(3 if loop else 1):
        for f in range(1, length + 1):
            R = M3(poses[f]["chest"][0]); d = R.T @ (A(dir_[f][0]) - A(dir_[f - 1][0])) * 1.1 + R.T @ (A(dir_[f][1]) - A(dir_[f - 1][1])) * .9
            for _ in range(4):
                for i, x in enumerate((d[1], d[0])): vl[i] += (-260. * st[i] - 7. * vl[i]) / 120 - x * 3.2 / 4 * 9; st[i] = max(-.16, min(.16, st[i] + vl[i] / 120))
            k = 1. if loop or nme.startswith("die") else min(1, (length - f) / 10); lag[f] = (st[0] * k, st[1] * k)
        if loop: lag[0] = lag[length]
    for f, M in enumerate(poses):
        q = Matrix.Rotation(-lag[f][0], 3, "X") @ Matrix.Rotation(lag[f][1], 3, "Y"); c = M["chest"][0]
        for b in FANS: M[b] = (c @ q @ c.inverted() @ M[b][0], M[b][1])
        for c in CH:
            last = M["pelvis"][0]
            for i in range(4): b = c + str(i); p, e = fl[f][IDX[c][i]], fl[f][IDX[c][i + 1]]; last = (last @ (J[b][1] - J[b][0])).rotation_difference(V(e - p)).to_matrix() @ last; M[b] = (last, V(p))
    return poses, fl

arm.animation_data_create()
for nme, (length, ch, loop) in C.items():
    bad = set(ch) - set(BASE); assert not bad, bad; a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}
    PP = [{k: tuple(curve(ch[k], fr, loop)) if k in ch else BASE[k] for k in BASE} for fr in range(length + 1)]; poses, fl = simulate(nme, length, loop, PP); print("PART", nme, "%d frames, hem highest %.2f" % (length, max(x[IDX[c][4], 2] for x in fl for c in CH)))
    for fr, M in enumerate(poses):
        pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h) in M.items()}
        for b in names:
            pb = arm.pose.bones[b]; p = PAR[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.keyframe_insert("location", frame=fr); pb.keyframe_insert("rotation_quaternion", frame=fr)
    a.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = nme; t.strips.new(nme, 0, a); t.mute = True; arm.animation_data.action = None
print("PART out of reach (frame, by how much):", {k: (len(v), max(v, key=lambda x: x[1])) for k, v in over.items()})
def play(nme): a = bpy.data.actions[nme]; arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]
# ---------- checks: what is under the floor, what is torn, how wide he is
for nme, (length, ch, loop) in C.items():
    play(nme); under, worst, wd = {}, {}, [9, -9, 9, -9]; wide = (0, 0)
    for o in body:
        n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); gi = {g.index: g.name for g in o.vertex_groups}; own = np.array([gi[max(x.groups, key=lambda g: g.weight).group] for x in o.data.vertices])
        e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); rl = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); ok = rl > .008
        for fr in range(0, length + 1, 3):
            sc.frame_set(fr); q = np.empty(n * 3); o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); u_ = np.nonzero(q[:, 2] < -.02)[0]; wd = [min(wd[0], q[:, 0].min()), max(wd[1], q[:, 0].max()), min(wd[2], q[:, 1].min()), max(wd[3], q[:, 1].max())]; wide = max(wide, (float(np.ptp(q[:, 0])), fr))
            for k in np.unique(own[u_]): under.setdefault(str(k), []).append((float(q[u_][own[u_] == k, 2].min().round(2)), fr))
            s = np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1) / np.maximum(rl, 1e-6)
            for i in np.nonzero(ok & (s > 2.5))[0]: k = tuple(sorted((str(own[e[i, 0]]), str(own[e[i, 1]])))); worst.setdefault(k, [0, 0, 0]); worst[k][0] += 1; worst[k][1:] = max(worst[k][1:], [float(s[i].round(1)), fr])
    print("PART", nme, "width %.1f m (%.1f to %.1f; in one moment at most %.1f, frame %d), depth %.1f m;" % ((wd[1] - wd[0]) * 6, wd[0] * 6, wd[1] * 6, wide[0] * 6, wide[1], (wd[3] - wd[2]) * 6), "under the floor:", {k: min(x) for k, x in under.items()}, "stretched >2.5x:", sorted(worst.items(), key=lambda a: -a[1][0])[:6])
if "--glb" in sys.argv:
    for t in arm.animation_data.nla_tracks: t.mute = False
    arm.animation_data.action = None; sc.frame_set(0)
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.ops.wm.save_as_mainfile(filepath=D + NAME + "_rigged.blend"); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in body]; arm.select_set(True); bpy.ops.export_scene.gltf(filepath=D + NAME + ".glb", use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True)
    for t in arm.animation_data.nla_tracks: t.mute = True
st = [int(a[7:]) for a in sys.argv if a.startswith("--film=")]
if st:
    c = stage(480 if st[0] > 1 else 720, 30); sc.eevee.taa_render_samples = 8; os.makedirs(D + "film", exist_ok=True); aim(c, (-4.4, -7.8, 3.6), (-.05, -.25, .95)); c.data.lens = 115
    if "--game" in sys.argv: aim(c, (3.0, 11.0, 12.5), (0, 0, .9)); c.data.lens = 170                            # from behind and above, the way the player often sees him
    for nme, (length, ch, loop) in C.items():
        play(nme)
        for fr in range(0, length + 1, st[0]): sc.frame_set(fr); sc.render.filepath = f"{D}film/{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
