"""Clips of the bell giant: pose tables (clips.py) -> solved poses; the flail on its two chains, the bell in the belly, clappers, belly halves and slime are worked out -> baked keys, checks, film, GLB."""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)) + "/"; NAME = os.path.basename(os.path.dirname(os.path.abspath(__file__))); D = os.environ["LEADER_OUT"] + "/"; V = Vector; BODY = "body_fast.blend" if "--fast" in sys.argv else "body.blend"
if "--sculpt" in sys.argv: BODY = "clip.blend"
exec(open(H + "../stage.py").read()); exec(open(H + "skeleton.py").read())
J = {k: (V(a), V(b)) for k, (a, b) in J.items()}; names = list(J); sc.render.fps = 30
arm = next(o for o in sc.objects if o.type == "ARMATURE"); body = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
def E(p, y=0, r=0): return Matrix.Rotation(math.radians(y), 3, "Z") @ Matrix.Rotation(math.radians(p), 3, "X") @ Matrix.Rotation(math.radians(r), 3, "Y")   # pitch forward, yaw to his left, roll
I3 = Matrix.Identity(3); ln = lambda k: (J[k][1] - J[k][0]).length; A = lambda v: np.array(v, float); M3 = lambda m: A([list(r) for r in m])
def limb(root, tgt, l1, l2, hint):
    d = tgt - root; L = min(max(d.length, abs(l1 - l2) + .01), (l1 + l2) * .997); u = d.normalized(); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0)); q = (hint - u * hint.dot(u)).normalized(); return root + u * a + q * h, root + u * L
turn = lambda par, b, new: (par @ (J[b][1] - J[b][0])).rotation_difference(new).to_matrix() @ par
FREE = [k for k in names if k[0] in "ab" and k[1:].isdigit()] + ["fbell", "fclap", "bbell", "bclap"]           # what hangs

# points of the skin that must not go under the floor: slime gives way, the rest lifts him
def probe():
    P, W = [], []
    for o in body:
        gi = {g.index: g.name for g in o.vertex_groups}; vs = o.data.vertices; step = max(1, len(vs) // 9000)
        for v in (vs[i] for i in range(0, len(vs), step)):
            w = {gi[g.group]: g.weight for g in v.groups if g.weight > .02}; s = sum(w.values())
            if s and not any(k in FREE or k.startswith("foot") for k in w): P.append(tuple(v.co)); W.append({k: x / s for k, x in w.items()})
    ks = [k for k in names if k not in FREE]; return A(P), np.array([[w.get(k, 0) for k in ks] for w in W]), ks
PP_, PW, PK = probe(); hangs = PW[:, PK.index("guts")] > .4; ARMS = {s: PW[:, [PK.index(b + s) for b in ("farm", "hand", "fing")]].sum(1) > .5 for s in "RL"}; TRUNK = ~(hangs | ARMS["R"] | ARMS["L"]); print("PART probes", len(PP_), hangs.sum())
def low(M, sel):
    R = A([M3(M[k][0]) for k in PK]); T = A([M[k][1] - M[k][0] @ J[k][0] for k in PK]); w = PW[sel]; return float((np.einsum("nk,kj,nj->n", w, R[:, 2], PP_[sel]) + w @ T[:, 2]).min())
SOLE = {s: [J["foot" + s][0] + V((dx, dy, -J["foot" + s][0].z)) for dx in (-.14, .16) for dy in (.17, -.36)] for s in "RL"}
over = {}
def solve(P, nme="", fr=0, lift=0., swing=None, deep=0):
    """-> bone: (rotation from rest, place of its head); hanging things come later"""
    M = {"root": (I3, V((0, 0, 0)))}; at = lambda b, x: M[b][1] + M[b][0] @ (x - J[b][0]); joint = lambda b, par, r: M.__setitem__(b, (M[par][0] @ r, at(par, J[b][0])))
    M["pelvis"] = (E(*P["pr"]), J["pelvis"][0] + V(P["p"]) + V((0, 0, lift))); joint("spine", "pelvis", E(*P["br"])); joint("chest", "spine", E(*P["cr"])); joint("neck", "chest", E(*P["nr"])); joint("head", "neck", E(*P["hr"])); c = M["chest"][0]
    g = swing or {"gutR": I3, "gutL": I3, "guts": I3}; o = P["op"][0]; joint("gutR", "spine", g["gutR"] @ E(0, -o)); joint("gutL", "spine", g["gutL"] @ E(0, o)); joint("guts", "pelvis", g["guts"])
    for s, k in (("R", -1), ("L", 1)):
        f = P["f" + s]; hip = at("pelvis", J["thigh" + s][0]); r = E(f[3], f[4]); an = V(f[:3]); down = min((r @ (q - J["foot" + s][0])).z for q in SOLE[s]); an.z = max(an.z, -down); kn, a2 = limb(hip, an, ln("thigh" + s), ln("calf" + s), M["pelvis"][0] @ V((k * .55, -1, .1)))
        if (a2 - an).length > .012: over.setdefault((nme, "leg" + s), []).append((fr, round((a2 - an).length, 3)))
        M["thigh" + s] = (turn(M["pelvis"][0], "thigh" + s, kn - hip), hip); M["calf" + s] = (turn(M["thigh" + s][0], "calf" + s, a2 - kn), kn); M["foot" + s] = (r, a2)
        sh = at("chest", J["uarm" + s][0]); w = V(P["h" + s]); el, w2 = limb(sh, w, ln("uarm" + s), ln("farm" + s), c @ V((k * .60, .75, -.25)))
        if (w2 - w).length > .03: over.setdefault((nme, "arm" + s), []).append((fr, round((w2 - w).length, 3)))
        ax = (w2 - el).normalized(); tw = lambda a: Matrix.Rotation(math.radians(a * (1 if k < 0 else -1)) * -1, 3, ax); u_ = turn(c, "uarm" + s, el - sh); fa = turn(u_, "farm" + s, w2 - el); ro = P["r" + s][0]
        M["uarm" + s] = (Matrix.Rotation(math.radians(ro * .12 * (1 if k < 0 else -1)) * -1, 3, (el - sh).normalized()) @ u_, sh); M["farm" + s] = (tw(ro * .5) @ fa, el); M["hand" + s] = (tw(ro) @ fa @ E(*P["o" + s]), w2)
        q = P["g" + s][0] * k; M["fing" + s] = (M["hand" + s][0] @ Matrix.Rotation(math.radians(q), 3, V((-.15, 1, 0))), at("hand" + s, J["fing" + s][0]))         # fingers close towards the thigh
        if s == "L": joint("thumbL", "handL", Matrix.Rotation(math.radians(-q * .5), 3, V((-.15, 1, 0))))
    lo = low(M, TRUNK)
    if lo < -.004 and lift < 1.2 and nme: return solve(P, nme, fr, lift - lo, swing)
    dip = {s: low(M, ARMS[s]) for s in "RL"}                                     # a hand under the floor comes up by itself, he stays where he lies
    if min(dip.values()) < -.006 and nme and deep < 4: return solve({**P, **{"h" + s: tuple(A(P["h" + s]) - (0, 0, min(0, d))) for s, d in dip.items()}}, nme, fr, lift, swing, deep + 1)
    lo = low(M, hangs)
    if lo < .004: M["guts"] = (M["guts"][0], M["guts"][1] + V((0, 0, .004 - lo)))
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
BASE = dict(p=(0, 0, 0), pr=(0, 0, 0), br=(0, 0, 0), cr=(0, 0, 0), nr=(0, 0, 0), hr=(0, 0, 0), op=(0,), fR=(*AR, 0, 0), fL=(*AL, 0, 0), hR=HR, hL=HL, rR=(0,), rL=(0,), oR=(0, 0, 0), oL=(0, 0, 0), gR=(0,), gL=(0,), be=(1,), kn=(0, 0, 0), kw=(0,), bs=(0, 0))

# ---------- the flail: two chains from the ends of the grip to the crown of the bell, the bell's weight below it. One net of points: a chain, b chain, crown, weight
CHX = {c: [A(p) for p in CH[c]] for c in "ab"}; na, nb = LINKS["a"], LINKS["b"]; X_REST = np.stack(CHX["a"][:-1] + CHX["b"][:-1] + [A(CROWN)]); AXIS = A(J["fbell"][1] - J["fbell"][0]); AXIS /= np.linalg.norm(AXIS); X_REST = np.concatenate([X_REST, [A(CROWN) + AXIS * .24]])
IA, IB, IC, IG = 0, na, na + nb, na + nb + 1; EDGE = [(i, i + 1 if i < na - 1 else IC) for i in range(na)] + [(na + i, na + i + 1 if i < nb - 1 else IC) for i in range(nb)] + [(IC, IG)]; REACH = [np.linalg.norm(X_REST[i] - X_REST[j]) for i, j in EDGE]; IM = np.ones(IG + 1); IM[IC], IM[IG], IM[IA], IM[IB] = .4, .06, 0, 0
def floor_(X):
    """how high the weight has to stay: the hem reaches further down when the bell lies"""
    d = X[IG] - X[IC]; c = -d[2] / max(np.linalg.norm(d), 1e-9); s = math.sqrt(max(0, 1 - c * c)); F = np.full(len(X), .03); F[IC] = .05; F[IG] = max(.20 * c + .05 + .02 * s, .13 * c + .135 * s, .07 * s + .02); return F
def ellipsoids(M):
    """what the flail must not go through: belly and hips, chest, right leg"""
    return [(M3(M[b][0]), A(M[b][1] + M[b][0] @ (V(c) - J[b][0])), A(r)) for b, c, r in (("spine", (0, .02, 1.0), (.46, .44, .36)), ("chest", (0, .08, 1.55), (.44, .34, .30)), ("head", (0, -.10, 1.82), (.16, .16, .20)), ("thighR", (-.36, .04, .62), (.22, .24, .24)), ("calfR", (-.44, .08, .30), (.17, .18, .24)))]
def out_of(X, es, pad):
    for R, c, r in es:
        q = (X - c) @ R; k = np.linalg.norm(q / (r + pad), axis=-1, keepdims=True); X = np.where(k < 1, c + (q / np.maximum(k, 1e-3)) @ R.T, X)
    return X
def hold(X, rounds, F=None):
    for _ in range(rounds):
        for (i, j), L in zip(EDGE, REACH):
            d = X[j] - X[i]; l = math.sqrt(d @ d); q = d * ((1 - L / max(l, 1e-9)) / (IM[i] + IM[j])); X[i] = X[i] + q * IM[i]; X[j] = X[j] - q * IM[j]
        if F is not None: m = IM > 0; X[m, 2] = np.maximum(X[m, 2], F(X)[m])
    return X
def rope(X, Xo, g0, g1, knob, kw, es, ground, sub=10, G=6.5):
    """one frame; g0 g1 = both ends of the grip at its start and end (2, 3)"""
    w = kw ** .5
    for s in range(sub):
        t = (s + 1) / sub; vel = (X - Xo) * .988; Xo = X.copy(); X = X + vel; X[:, 2] -= G / (30 * sub) ** 2; X[[IA, IB]] = g0 + (g1 - g0) * t
        for _ in range(3):
            if w > 0: X[IG] += (knob[0] + (knob[1] - knob[0]) * t - X[IG]) * w * .5
            X = hold(X, 6)
        m = np.ones(len(X), bool); m[[IA, IB]] = False; X[m] = out_of(X[m], es, .02); X[IG] = out_of(X[IG:IG + 1], es, .13)[0]
        F = floor_(X); on = (X[:, 2] < F + .002) & m; X[m, 2] = np.maximum(X[m, 2], F[m]); Xo[on, 2] = X[on, 2]; Xo[on, :2] += (X[on, :2] - Xo[on, :2] - np.array([0, ground / sub])) * .25
    return hold(X.copy(), 60, floor_), Xo
SPR = {"gutR": (2.1, .17, .55), "gutL": (2.3, .17, .55), "guts": (1.5, .12, .9)}                          # belly halves and slime: how often a second they swing, damping, how much shows
HOOK, HANG = J["bbell"][0], A(J["bbell"][1] - J["bbell"][0]); HL_ = np.linalg.norm(HANG)
def inner(M): return M3(M["spine"][0]), A(M["spine"][1] + M["spine"][0] @ (HOOK - J["spine"][0]))
def fence(q, opening):
    """the bell in the belly: way of its mouth in the body's own frame -> kept where there is room: far out to the front, hardly back, a little to the sides"""
    side = .07 + .012 * opening; q = q / np.linalg.norm(q); a = math.atan2(q[0], -q[2]); b = math.atan2(-q[1], -q[2]); b0 = math.atan2(-HANG[1], -HANG[2]); a2, b2 = min(max(a, -side), side), min(max(b, b0 - .03), b0 + .62); v = A([math.tan(a2), -math.tan(b2), -1.]); return v / np.linalg.norm(v), (a2, b2) != (a, b)
def simulate(nme, length, loop, PP):
    poses = [solve(P, nme, f) for f, P in enumerate(PP)]; g = STEP if nme.startswith("run") else 0.; n = 22 if loop else 14; seq = list(range(1, length + 1)); rounds = 5 if loop else 1
    sw = [dict() for _ in PP]; tgt = {b: [A(M[PAR[b]][1] + M[PAR[b]][0] @ (J[b][1] - J[PAR[b]][0])) for M in poses] for b in SPR}
    for b, (hz, dm, amt) in SPR.items():
        x, v = tgt[b][0].copy(), np.zeros(3); w = 2 * math.pi * hz; out = [None] * (length + 1); out[0] = x.copy()
        for r in range(rounds):
            for f in seq:
                for s in range(4): t = tgt[b][f - 1] + (tgt[b][f] - tgt[b][f - 1]) * (s + 1) / 4; v += (w * w * (t - x) - 2 * dm * w * v) / 120; x = x + v / 120
                out[f] = x.copy()
            if loop: out[0] = out[length].copy()
        for f, M in enumerate(poses):
            p = PAR[b]; hd = A(M[p][1] + M[p][0] @ (J[b][0] - J[p][0])); k = 1. if loop or nme.startswith("die") else min(1, (length - f) / 14.); a, c = V(tgt[b][f] - hd), V(tgt[b][f] - hd + (out[f] - tgt[b][f]) * amt * k); R = M[p][0]; q = a.rotation_difference(c); ang = min(q.angle, .30); q = Matrix.Rotation(ang, 3, q.axis) if ang > 1e-5 else I3; sw[f][b] = R.inverted() @ q @ R
    poses = [solve(P, nme, f, 0., sw[f]) for f, P in enumerate(PP)]; ell = [ellipsoids(M) for M in poses]
    grip = [A([M["handR"][1] + M["handR"][0] @ (V(GRIP[c]) - J["handR"][0]) for c in "ab"]) for M in poses]; kn = [A(P["kn"]) for P in PP]; kw = [P["kw"][0] for P in PP]
    X = X_REST + (grip[0].mean(0) - A([GRIP["a"], GRIP["b"]]).mean(0)); X[[IA, IB]] = grip[0]; X = hold(X, 200); Xo = X.copy(); fl = [None] * (length + 1); bl = [None] * (length + 1); R0, h0 = inner(poses[0]); y = h0 + R0 @ HANG; yo = y.copy()
    def frame_(f, ground):
        nonlocal X, Xo, y, yo
        e = max(f - 1, 0); X, Xo = rope(X, Xo, grip[e], grip[f], (kn[e], kn[f]), kw[f], ell[f], ground); fl[f] = X.copy()
        (Ra, ha), (Rb, hb) = inner(poses[e]), inner(poses[f])
        for s in range(8):
            t = (s + 1) / 8; h, R = ha + (hb - ha) * t, Ra if t < .5 else Rb; v = (y - yo) * .988; yo = y.copy(); y = y + v; y[2] -= 6.5 / 240 ** 2; y += R @ np.array([PP[f]["bs"][0], -PP[f]["bs"][1], 0]) / 64; q, hit = fence(R.T @ (y - h), PP[f]["op"][0]); y2 = h + R @ q * HL_
            if hit: yo = y2 + (y - yo) * .30                              # it knocks against him and comes back
            y = y2
        bl[f] = y - hb
    for _ in range(60): frame_(0, 0.)
    first = fl[0].copy(), bl[0].copy()
    for r in range(rounds):
        for f in seq: frame_(f, g)
        if loop: fl[0], bl[0] = fl[length].copy(), bl[length].copy()
    if not nme.startswith("die"):                                               # the end meets the beginning
        X1, y1 = (fl[0], bl[0]) if loop else first; X1, y1 = X1.copy(), y1.copy()
        for i in range(n + 1):
            f = length - n + i; t = i / n; t = t * t * (3 - 2 * t); Y = (fl[f] - grip[f].mean(0)) * (1 - t) + (X1 - grip[0].mean(0)) * t + grip[f].mean(0); Y[[IA, IB]] = grip[f]; fl[f] = hold(Y, 80, floor_); q = bl[f] * (1 - t) + y1 * t; bl[f] = q * HL_ / np.linalg.norm(q)
        if not loop: fl[0], bl[0] = first
    # clappers lag behind their bells and stop at the wall
    def clapper(way, wall):
        ang, vel, out = np.zeros(2), np.zeros(2), [None] * (length + 1)
        for r in range(3 if loop else 1):
            for f in range(length + 1):
                for _ in range(4): vel += (-70 * (ang + A(way[f][:2]) * 1.3) - 2.2 * vel) / 120; ang = ang + vel / 120
                q = np.linalg.norm(ang)
                if q > wall: ang *= wall / q; vel *= -.4
                out[f] = ang.copy()
        return out
    un = lambda v: v / np.linalg.norm(v); b_way = [inner(M)[0].T @ un(bl[f]) - un(HANG) for f, M in enumerate(poses)]; f_way = [un(X[IG] - X[IC]) * (1 if (X[IG] - X[IC])[2] < 0 else 0) for X in fl]; cb, cf = clapper(b_way, .20), clapper(f_way, .24)
    for f, M in enumerate(poses):
        k = 1 if loop or nme.startswith("die") else min(1, f / 8, (length - f) / 8); X = fl[f]
        for c, s0, n_ in (("a", 0, na), ("b", na, nb)):
            last = M["handR"][0]
            for i in range(n_): p, q = X[s0 + i], X[s0 + i + 1] if i < n_ - 1 else X[IC]; b = "%s%d" % (c, i); last = (last @ (J[b][1] - J[b][0])).rotation_difference(V(q - p)).to_matrix() @ last; M[b] = (last, V(p))
        yaw = Matrix.Rotation(M["handR"][0].to_euler("ZXY").z * .6, 3, "Z"); M["fbell"] = ((yaw @ V(AXIS)).rotation_difference(V(X[IG] - X[IC])).to_matrix() @ yaw, V(X[IC]))
        R, h = inner(M); S_ = M["spine"][0]; M["bbell"] = ((S_ @ V(HANG)).rotation_difference(V(bl[f])).to_matrix() @ S_, V(h))
        for b, par, cl in (("bclap", "bbell", cb), ("fclap", "fbell", cf)): M[b] = (M[par][0] @ Matrix.Rotation(-cl[f][1] * k, 3, "X") @ Matrix.Rotation(cl[f][0] * k, 3, "Y"), M[par][1] + M[par][0] @ (J[b][0] - J[par][0]))
    return poses, fl

SIZE = {"gutR": "be", "gutL": "be"}; arm.animation_data_create()
for nme, (length, ch, loop) in C.items():
    bad = set(ch) - set(BASE); assert not bad, bad; a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}
    PP = [{k: tuple(curve(ch[k], fr, loop)) if k in ch else BASE[k] for k in BASE} for fr in range(length + 1)]; poses, fl = simulate(nme, length, loop, PP); X = np.array(fl); led = [f for f in range(length + 1) if PP[f]["kw"][0] > .9]; miss = max([np.linalg.norm(X[f, IG] - PP[f]["kn"]) for f in led] or [0]); un = lambda v: v / np.linalg.norm(v)
    sw_ = [math.degrees(math.acos(min(1, un(A(M["bbell"][0] @ V(HANG))) @ un(A(M["spine"][0] @ V(HANG)))))) for M in poses]; print("PART", nme, "flail bell lowest %.2f, sideways %.2f to %.2f, front %.2f, off the led way %.2f, chain off %.3f; belly bell swings %.0f degrees" % (X[:, IG, 2].min(), X[:, IG, 0].min(), X[:, IG, 0].max(), X[:, IG, 1].min(), miss, max(abs(np.linalg.norm(X[:, i] - X[:, j], axis=1) - L).max() for (i, j), L in zip(EDGE, REACH)), max(sw_)))
    for fr, M in enumerate(poses):
        pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h) in M.items()}
        for b in names:
            pb = arm.pose.bones[b]; p = PAR[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.keyframe_insert("location", frame=fr); pb.keyframe_insert("rotation_quaternion", frame=fr)
            if b in SIZE: s = PP[fr][SIZE[b]][0]; pb.scale = (s, s, s); pb.keyframe_insert("scale", frame=fr)
    a.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = nme; t.strips.new(nme, 0, a); t.mute = True; arm.animation_data.action = None
print("PART out of reach (frame, by how much):", {k: (len(v), max(v, key=lambda x: x[1])) for k, v in over.items()})
def play(nme): a = bpy.data.actions[nme]; arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]
# ---------- checks: what is under the floor, what is torn, how wide he is (and without the flail)
for nme, (length, ch, loop) in C.items():
    play(nme); under, worst, wd, wb = {}, {}, [9, -9, 9, -9], [9, -9]
    for o in body:
        n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); gi = {g.index: g.name for g in o.vertex_groups}; own = np.array([gi[max(x.groups, key=lambda g: g.weight).group] for x in o.data.vertices]); him = ~np.isin(own, [b for b in FREE if b != "bbell"])
        e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); rl = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); ok = rl > .008
        for fr in range(0, length + 1, 4):
            sc.frame_set(fr); q = np.empty(n * 3); o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); u_ = np.nonzero(q[:, 2] < -.02)[0]; wd = [min(wd[0], q[:, 0].min()), max(wd[1], q[:, 0].max()), min(wd[2], q[:, 1].min()), max(wd[3], q[:, 1].max())]
            if him.any(): wb = [min(wb[0], q[him, 0].min()), max(wb[1], q[him, 0].max())]
            for k in np.unique(own[u_]): under.setdefault(str(k), []).append((float(q[u_][own[u_] == k, 2].min().round(2)), fr))
            s = np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1) / np.maximum(rl, 1e-6)
            for i in np.nonzero(ok & (s > 2.5))[0]: k = tuple(sorted((str(own[e[i, 0]]), str(own[e[i, 1]])))); worst[k] = worst.get(k, 0) + 1
    print("PART", nme, "width %.1f m (%.1f to %.1f; without the flail %.1f), depth %.1f m;" % ((wd[1] - wd[0]) * 6, wd[0] * 6, wd[1] * 6, (wb[1] - wb[0]) * 6, (wd[3] - wd[2]) * 6), "under the floor:", {k: min(x) for k, x in under.items()}, "stretched >2.5x:", sorted(worst.items(), key=lambda a: -a[1])[:5])
if "--glb" in sys.argv:
    for t in arm.animation_data.nla_tracks: t.mute = False
    arm.animation_data.action = None; sc.frame_set(0)
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.ops.wm.save_as_mainfile(filepath=D + NAME + "_rigged.blend"); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in body]; arm.select_set(True); bpy.ops.export_scene.gltf(filepath=D + NAME + ".glb", use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True)
    for t in arm.animation_data.nla_tracks: t.mute = True
if "--keep" in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=D + "clips_test.blend")
st = [int(a[7:]) for a in sys.argv if a.startswith("--film=")]
if st:
    c = stage(480 if st[0] > 1 else 720, 30); sc.eevee.taa_render_samples = 8; os.makedirs(D + "film", exist_ok=True); aim(c, (-4.4, -7.8, 3.6), (-.05, -.25, .95)); c.data.lens = 125
    for nme, (length, ch, loop) in C.items():
        play(nme)
        for fr in range(0, length + 1, st[0]): sc.frame_set(fr); sc.render.filepath = f"{D}film/{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
