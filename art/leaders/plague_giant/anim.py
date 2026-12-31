"""Clips of the plague giant: pose tables (clips.py) -> solved poses; ropes for flail, bells and clapper, springs for belly and entrails -> baked keys, checks, film, GLB."""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)) + "/"; D = os.environ["LEADER_OUT"] + "/"; V = Vector; BODY = "body_fast.blend" if "--fast" in sys.argv else "body.blend"
if "--sculpt" in sys.argv: BODY = "clip.blend"
exec(open(H + "../stage.py").read()); exec(open(H + "skeleton.py").read())
UNIT = S
J = {k: (V(a), V(b)) for k, (a, b) in J.items()}; names = list(J); sc.render.fps = 30
arm = next(o for o in sc.objects if o.type == "ARMATURE"); body = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
def E(p, y=0, r=0): return Matrix.Rotation(math.radians(y), 3, "Z") @ Matrix.Rotation(math.radians(p), 3, "X") @ Matrix.Rotation(math.radians(r), 3, "Y")   # pitch forward, yaw to his left, roll
I3 = Matrix.Identity(3); ln = lambda k: (J[k][1] - J[k][0]).length; A = lambda v: np.array(v, float)
def limb(root, tgt, l1, l2, hint):
    d = tgt - root; L = min(max(d.length, abs(l1 - l2) + .01), (l1 + l2) * .997); u = d.normalized(); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0)); q = (hint - u * hint.dot(u)).normalized(); return root + u * a + q * h, root + u * L
turn = lambda par, b, new: (par @ (J[b][1] - J[b][0])).rotation_difference(new).to_matrix() @ par
part = lambda R, t: I3.to_quaternion().slerp(R.to_quaternion(), t).to_matrix()

# points of the skin that must not go under the floor: what hangs in front (gut) gives way, the rest lifts him
def probe():
    P, W, G = [], [], []
    for o in body:
        gi = {g.index: g.name for g in o.vertex_groups}; vs = o.data.vertices; step = max(1, len(vs) // 9000)
        for v in (vs[i] for i in range(0, len(vs), step)):
            w = {gi[g.group]: g.weight for g in v.groups if g.weight > .02}; s = sum(w.values())
            if s and not any(k.startswith(("ring", "c0", "c1", "c2", "skull", "bell", "clap", "hbell", "foot", "haft")) for k in w): P.append(tuple(v.co)); W.append({k: x / s for k, x in w.items()})
    ks = [k for k in names if not k.startswith(("ring", "c0", "c1", "c2", "skull", "bell", "clap", "hbell"))]; return A(P), np.array([[w.get(k, 0) for k in ks] for w in W]), ks
PP_, PW, PK = probe(); hangs = PW[:, PK.index("gut")] + PW[:, PK.index("guts")] > .5; print("PART probes", len(PP_), hangs.sum())
def low(M, sel):
    R = A([[list(r) for r in M[k][0]] for k in PK]); T = A([M[k][1] - M[k][0] @ J[k][0] for k in PK]); w = PW[sel]; return float((np.einsum("nk,kj,nj->n", w, R[:, 2], PP_[sel]) + w @ T[:, 2]).min())
SOLE = {s: [V((x, y, 0)) for x in (-.24, .20) for y in (.30, -.30)] for s in "RL"}
SOLE = {s: [J["foot" + s][0] + V((dx, dy, -J["foot" + s][0].z)) for dx in (-.2, .17) for dy in (.30, -.32)] for s in "RL"}
over = {}
def solve(P, nme="", fr=0, lift=0., swing=None):
    """-> bone: (rotation from rest, place of its head); hanging things come later"""
    M = {"root": (I3, V((0, 0, 0)))}; at = lambda b, x: M[b][1] + M[b][0] @ (x - J[b][0]); joint = lambda b, par, r: M.__setitem__(b, (M[par][0] @ r, at(par, J[b][0])))
    M["pelvis"] = (E(*P["pr"]), J["pelvis"][0] + V(P["p"]) + V((0, 0, lift))); joint("spine", "pelvis", E(*P["br"])); joint("chest", "spine", E(*P["cr"])); joint("neck", "chest", E(*P["nr"])); joint("head", "neck", E(*P["hr"])); joint("jaw", "neck", E(P["jw"][0])); c = M["chest"][0]
    g = swing or {"gut": I3, "guts": I3}; joint("gut", "spine", g["gut"])
    for s, k in (("R", -1), ("L", 1)):
        f = P["f" + s]; hip = at("pelvis", J["thigh" + s][0]); r = E(f[3], f[4]); an = V(f[:3]); down = min((r @ (q - J["foot" + s][0])).z for q in SOLE[s]); an.z = max(an.z, -down); kn, a2 = limb(hip, an, ln("thigh" + s), ln("calf" + s), M["pelvis"][0] @ V((k * .7, -1, .1)))
        if (a2 - an).length > .012: over.setdefault((nme, "leg" + s), []).append((fr, round((a2 - an).length, 3)))
        M["thigh" + s] = (turn(M["pelvis"][0], "thigh" + s, kn - hip), hip); M["calf" + s] = (turn(M["thigh" + s][0], "calf" + s, a2 - kn), kn); M["foot" + s] = (r, a2)
        sh = at("chest", J["uarm" + s][0]); w = at("chest", J["hand" + s][0]) + V(P["h" + s]) if P["rel"][0] else V(P["h" + s]); el, w2 = limb(sh, w, ln("uarm" + s), ln("farm" + s), c @ V((k * .85, .35, -.30)))
        if (w2 - w).length > .02: over.setdefault((nme, "arm" + s), []).append((fr, round((w2 - w).length, 3)))
        ax = (w2 - el).normalized(); tw = lambda a: Matrix.Rotation(math.radians(a * (1 if k < 0 else -1)) * -1, 3, ax); u_ = turn(c, "uarm" + s, el - sh); fa = turn(u_, "farm" + s, w2 - el); ro = P["r" + s][0]
        M["uarm" + s] = (Matrix.Rotation(math.radians(ro * .12 * (1 if k < 0 else -1)) * -1, 3, (el - sh).normalized()) @ u_, sh); M["farm" + s] = (tw(ro * .5) @ fa, el); M["hand" + s] = (tw(ro) @ fa @ E(*P["o" + s]), w2)
        pf = V(PALM[s][1]); lat = V(PALM[s][2]); M["fing" + s] = (M["hand" + s][0] @ Matrix.Rotation(math.radians(P["g" + s][0] * (1 if k < 0 else -1)), 3, lat), at("hand" + s, J["fing" + s][0]))
    joint("guts", "gut", g["guts"]); joint("haft", "handR", I3)
    lo = low(M, ~hangs)
    if lo < -.004 and lift < 1.2 and nme: return solve(P, nme, fr, lift - lo, swing)
    lo = low(M, hangs)
    if lo < .004: d = V((0, 0, .004 - lo)); M["gut"] = (M["gut"][0], M["gut"][1] + d); M["guts"] = (M["guts"][0], M["guts"][1] + d)                                            # the belly lies on the ground and gives way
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
BASE = dict(p=(0, 0, 0), pr=(0, 0, 0), br=(0, 0, 0), cr=(0, 0, 0), nr=(0, 0, 0), hr=(0, 0, 0), jw=(0,), fR=(*AR, 0, 0), fL=(*AL, 0, 0), hR=HR, hL=HL, rR=(RR,), rL=(RL,), oR=(0, 0, 0), oL=(0, 0, 0), gR=(26,), gL=(20,), be=(1,), kn=KN, kw=(0,), rel=(0,), bw=(0, 0))

# ---------- hanging things. Flail: a ring under the hub, three chains from it, a skull at each end. The middle skull is led by the table where kw > 0, the others keep beside it
N = N_LINK + 2; HUBV = J["haft"][1]; dirR = (J["ring"][1] - J["ring"][0]).normalized()
ANCH = [A(J["c%d0" % a][0] - HUBV) for a in range(3)]; MASS = SKULL * .52
SEG = np.array([PITCH] * N_LINK + [MASS]); FLOOR = np.array([.03] * N_LINK + [.09, .135]); IM = np.array([0.] + [1.] * N_LINK + [.05]); SIDE = .235
def floor_(X):
    """how high each point has to stay (3, N): a skull on its crown reaches further down than one on its cheek"""
    F = np.repeat(FLOOR[None], 3, 0); d = X[:, -1] - X[:, -2]; F[:, -1] += .125 * np.clip(-d[:, 2] / np.maximum(np.linalg.norm(d, axis=1), 1e-9), 0, 1); return F
def ellipsoids(M):
    """what the flail must not go through: belly and hips, chest, head"""
    e = []
    for b, c, r in (("spine", u(-10, -215, 150), (.60, .62, .56)), ("chest", u(-8, -190, 345), (.50, .50, .46)), ("head", u(-6, -330, 480), (.24, .26, .24))): e.append((A([list(q) for q in M[b][0]]), A(M[b][1] + M[b][0] @ (V(c) - J[b][0])), A(r)))
    return e
def out_of(X, es, pad):
    for R, c, r in es:
        q = (X - c) @ R; k = np.linalg.norm(q / (r + pad), axis=-1, keepdims=True); X = np.where(k < 1, c + (q / np.maximum(k, 1e-3)) @ R.T, X)
    return X
def rope(X, Xo, h, knob, kw, es, ground, sub=10, G=6.5):
    """one frame of the three chains, X (3, N, 3); h = anchors at its start and end"""
    w = kw ** .5
    for s in range(sub):
        t = (s + 1) / sub; hh = h[0] + (h[1] - h[0]) * t; vel = (X - Xo) * .985; Xo = X.copy(); X = X + vel; X[:, 1:, 2] -= G / (30 * sub) ** 2; X[:, 0] = hh
        for _ in range(20):
            if w > 0: X[:, -1] += ((knob[0] + (knob[1] - knob[0]) * t) - X[:, -1]) * w * .5
            for a, b in ((0, 1), (1, 2), (0, 2)):                               # skulls beside one another, not in one another
                d = X[b, -1] - X[a, -1]; L = np.linalg.norm(d)
                if L < SIDE: q = (d / max(L, 1e-6) if L > 1e-4 else np.array([1., 0, 0])) * (SIDE - L) / 2; X[a, -1] -= q; X[b, -1] += q
            for i in range(N - 1):
                d = X[:, i + 1] - X[:, i]; L = np.linalg.norm(d, axis=1, keepdims=True); a, b = IM[i], IM[i + 1]; q = d * (1 - SEG[i] / np.maximum(L, 1e-9)) / (a + b); X[:, i] += q * a; X[:, i + 1] -= q * b
            X[:, 0] = hh
        X[:, 1:] = out_of(X[:, 1:], es, .03); X[:, -1] = out_of(X[:, -1], es, .12)
        F = floor_(X); on = X[..., 2] < F + .002; X[..., 2] = np.maximum(X[..., 2], F); mu = .20; Xo[on, 2] = X[on, 2]; Xo[on, :2] += ((X[on, :2] - Xo[on, :2]) - np.array([0, ground / sub])) * mu
    return stiff(X), Xo
def stiff(X):
    X = X.copy()
    for _ in range(60):
        for i in range(N - 1): d = X[:, i + 1] - X[:, i]; X[:, i + 1] = X[:, i] + d * SEG[i] / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
        F = floor_(X)
        if (X[:, 1:, 2] >= F[:, 1:] - .004).all(): break
        X[:, 1:, 2] = np.maximum(X[:, 1:, 2], F[:, 1:])
    return X
def pend(x, xo, h0, h1, L, G=6.5, damp=.975, sub=8, push=(0, 0), floor=None, es=None, pad=0):
    """a weight on a string of length L; push = sideways shove a frame"""
    for s in range(sub):
        h = h0 + (h1 - h0) * (s + 1) / sub; v = (x - xo) * damp ** (1 / 1.5); xo = x.copy(); x = x + v; x[2] -= G / (30 * sub) ** 2; x[0] += push[0] / sub ** 2; x[1] += push[1] / sub ** 2
        if es is not None: x = out_of(x[None], es, pad)[0]
        if floor is not None: x[2] = max(x[2], floor)
        d = x - h; x = h + d * L / max(np.linalg.norm(d), 1e-9)
    return x, xo
TOY = {"bell": (.33, .945), "clap": (.40, .970), "hbellR": (.12, .97), "hbellL": (.12, .97)}
SPR = {"gut": (2.0, .16, .55), "guts": (1.5, .12, .9)}                          # belly and entrails: how often a second they swing, damping, how much shows
def simulate(nme, length, loop, PP):
    poses = [solve(P, nme, f) for f, P in enumerate(PP)]; g = STEP if nme.startswith("run") else 0.; n = 22 if loop else 14; seq = list(range(1, length + 1)); rounds = 5 if loop else 2
    # springs first: where the end of the bone would be if it were stiff, and a weight that follows it
    sw = [dict() for _ in PP]; tgt = {b: [A(M[PAR[b]][1] + M[PAR[b]][0] @ (J[b][1] - J[PAR[b]][0])) for M in poses] for b in SPR}
    for b, (hz, dm, amt) in SPR.items():
        x, v = tgt[b][0].copy(), np.zeros(3); w = 2 * math.pi * hz; out = [None] * (length + 1); out[0] = x.copy()
        for r in range(rounds if loop else 1):
            for f in seq:
                for s in range(4): t = tgt[b][f - 1] + (tgt[b][f] - tgt[b][f - 1]) * (s + 1) / 4; v += (w * w * (t - x) - 2 * dm * w * v) / 120; x = x + v / 120
                out[f] = x.copy()
            if loop: out[0] = out[length].copy()
        for f, M in enumerate(poses):
            p = PAR[b]; hd = A(M[p][1] + M[p][0] @ (J[b][0] - J[p][0])); k = 1. if loop else min(1, (length - f) / 14.) if not nme.startswith("die") else 1.; a, c = V(tgt[b][f] - hd), V(tgt[b][f] - hd + (out[f] - tgt[b][f]) * amt * k); R = M[p][0]; q = a.rotation_difference(c); ang = min(q.angle, .42); q = Matrix.Rotation(ang, 3, q.axis) if ang > 1e-5 else I3; sw[f][b] = R.inverted() @ q @ R
    poses = [solve(P, nme, f, 0., sw[f]) for f, P in enumerate(PP)]; ell = [ellipsoids(M) for M in poses]
    hub = [A(M["haft"][1] + M["haft"][0] @ (HUBV - J["haft"][0])) for M in poses]; hook = {b: [A(M[q][1] + M[q][0] @ (J[b][0] - J[q][0])) for M in poses] for b, q in (("bell", "handL"), ("hbellR", "head"), ("hbellL", "head"))}
    def anchors(f, d): R = dirR.rotation_difference(V(d)).to_matrix(); return hub[f] + A([R @ V(a) for a in ANCH]), R
    def knobs(f, d):
        c = A(PP[f]["kn"]); s = np.cross(c - hub[f], (0, 0, 1.)); s = s / max(np.linalg.norm(s), 1e-6); return np.stack([c - s * SIDE * 1.1, c, c + s * SIDE * 1.1])
    d = np.array([0, 0, -1.]); a0, R0 = anchors(0, d); X = np.stack([a0 + np.array([0, 0, -1.]) * L for L in np.r_[0, np.cumsum(SEG)]], 1); X[:, 1:, 1] -= np.linspace(0, .2, N - 1); X = stiff(X); Xo = X.copy(); flail = [None] * (length + 1); bells = {b: [None] * (length + 1) for b in TOY}
    st = {b: (hook[b][0] + np.array([0, 0, -TOY[b][0]]), hook[b][0] + np.array([0, 0, -TOY[b][0]])) for b in hook}; clap = np.zeros(2), np.zeros(2)
    def frame_(f, ground):
        nonlocal X, Xo, d, a0, st
        way = X[:, 1:4].mean((0, 1)) - hub[f]; d = d * .35 + way / max(np.linalg.norm(way), 1e-6) * .65; d /= np.linalg.norm(d); a1, R = anchors(f, d); kw = PP[f]["kw"][0]; X, Xo = rope(X, Xo, (a0, a1), (knobs(max(f - 1, 0), d), knobs(f, d)), kw, ell[f], ground); a0 = a1; flail[f] = (d.copy(), R, X.copy())
        for b in hook: x, xo = pend(*st[b], hook[b][max(f - 1, 0)], hook[b][f], *[TOY[b][0]], damp=TOY[b][1], push=PP[f]["bw"] if b == "bell" else (0, 0), floor=.30 if b == "bell" else None, es=ell[f] if b == "bell" else None, pad=.20); st[b] = (x, xo); bells[b][f] = x.copy()
    for _ in range(50): frame_(0, 0.)
    first = (flail[0], {b: bells[b][0] for b in hook}); X0_, B0 = X.copy(), {b: st[b][0].copy() for b in hook}
    for r in range(rounds if loop else 1):
        for f in seq: frame_(f, g)
        if loop: a0 = anchors(0, d)[0]; flail[0] = flail[length]; [bells[b].__setitem__(0, bells[b][length].copy()) for b in hook]
    if not nme.startswith("die"):                                               # the end meets the beginning
        for i in range(n + 1):
            f = length - n + i; t = i / n; t = t * t * (3 - 2 * t); d_, R, X_ = flail[f]; d0, R_, X1 = (flail[0] if loop else first[0]); dd = d_ * (1 - t) + d0 * t; dd /= np.linalg.norm(dd); an, R = anchors(f, dd); Y = X_ * (1 - t) + X1 * t; Y[:, 0] = an; flail[f] = (dd, R, stiff(Y))
            for b in hook: h = hook[b][f]; y = (bells[b][f] - h) * (1 - t) + ((bells[b][0] - hook[b][0]) if loop else (first[1][b] - hook[b][0])) * t; bells[b][f] = h + y * TOY[b][0] / np.linalg.norm(y)
        if not loop: flail[0] = first[0]
    # the clapper lags behind the bell and stops at its wall
    ang, vel = np.zeros(2), np.zeros(2); cl = [None] * (length + 1); lean = [np.array([(bells["bell"][f] - hook["bell"][f])[0], (bells["bell"][f] - hook["bell"][f])[1]]) / TOY["bell"][0] for f in range(length + 1)]
    for r in range(3 if loop else 1):
        for f in range(length + 1):
            for _ in range(4): vel += (-60 * (ang + lean[f] * 1.4) - 2.0 * vel) / 120; ang = ang + vel / 120
            q = np.linalg.norm(ang)
            if q > .30: ang *= .30 / q; vel *= -.35
            cl[f] = ang.copy()
    for f, M in enumerate(poses):
        d_, R, X_ = flail[f]; M["ring"] = (R, V(hub[f]))
        for a in range(3):
            last = R
            for i in range(N_LINK + 1):
                b = "c%d%d" % (a, i) if i < N_LINK else "skull%d" % a; q = V(X_[a, i + 1] - X_[a, i]); r = (last @ dirR).rotation_difference(q).to_matrix() @ last; M[b] = (r, V(X_[a, i])); last = r
        for b, q in (("bell", "handL"), ("hbellR", "head"), ("hbellL", "head")):
            way = V(bells[b][f] - hook[b][f]); yaw = M[q][0].to_euler("ZXY").z * (.8 if b == "bell" else 1); M[b] = (V((0, 0, -1)).rotation_difference(way).to_matrix() @ Matrix.Rotation(yaw, 3, "Z"), V(hook[b][f]))
        k = 1 if loop or nme.startswith("die") else min(1, f / 8, (length - f) / 8); M["clap"] = (M["bell"][0] @ Matrix.Rotation(-cl[f][1] * k, 3, "X") @ Matrix.Rotation(cl[f][0] * k, 3, "Y"), M["bell"][1] + M["bell"][0] @ (J["clap"][0] - J["bell"][0]))
    return poses, flail

SIZE = {"gut": "be"}
arm.animation_data_create()
for nme, (length, ch, loop) in C.items():
    bad = set(ch) - set(BASE); assert not bad, bad; a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}
    PP = [{k: tuple(curve(ch[k], fr, loop)) if k in ch else BASE[k] for k in BASE} for fr in range(length + 1)]; poses, fl = simulate(nme, length, loop, PP); X = np.array([f[2] for f in fl])
    led = [f for f in range(length + 1) if PP[f]["kw"][0] > .9]; miss = max([np.linalg.norm(X[f, 1, -1] - PP[f]["kn"]) for f in led] or [0]); wide = max(max(abs(X[..., 0].min()), X[..., 0].max()), 0)
    print("PART", nme, "skulls lowest %.2f, furthest front %.2f, sideways %.2f, off the led way %.2f, link length off %.3f" % (X[:, :, -1, 2].min(), X[..., 1].min(), wide, miss, np.abs(np.linalg.norm(np.diff(X, axis=2), axis=3) - SEG).max()))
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
# ---------- checks: what is under the floor, what is torn, how wide he is
for nme, (length, ch, loop) in C.items():
    play(nme); under, worst, wd = {}, {}, [9, -9, 9, -9]
    for o in body:
        n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); gi = {g.index: g.name for g in o.vertex_groups}; own = np.array([gi[max(x.groups, key=lambda g: g.weight).group] for x in o.data.vertices])
        e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); rl = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); ok = rl > .008
        for fr in range(0, length + 1, 4):
            sc.frame_set(fr); q = np.empty(n * 3); o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); u_ = np.nonzero(q[:, 2] < -.02)[0]; wd = [min(wd[0], q[:, 0].min()), max(wd[1], q[:, 0].max()), min(wd[2], q[:, 1].min()), max(wd[3], q[:, 1].max())]
            for k in np.unique(own[u_]): under.setdefault(str(k), []).append((float(q[u_][own[u_] == k, 2].min().round(2)), fr))
            s = np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1) / np.maximum(rl, 1e-6)
            for i in np.nonzero(ok & (s > 2.5))[0]: k = tuple(sorted((str(own[e[i, 0]]), str(own[e[i, 1]])))); worst[k] = worst.get(k, 0) + 1
    print("PART", nme, "width %.1f m, depth %.1f m;" % ((wd[1] - wd[0]) * 6, (wd[3] - wd[2]) * 6), "under the floor:", {k: min(x) for k, x in under.items()}, "stretched >2.5x:", sorted(worst.items(), key=lambda a: -a[1])[:5])
if "--glb" in sys.argv:
    for t in arm.animation_data.nla_tracks: t.mute = False
    arm.animation_data.action = None; sc.frame_set(0)
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.ops.wm.save_as_mainfile(filepath=D + "plague_giant_rigged.blend"); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in body]; arm.select_set(True); bpy.ops.export_scene.gltf(filepath=D + "plague_giant.glb", use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True)
    for t in arm.animation_data.nla_tracks: t.mute = True
st = [int(a[7:]) for a in sys.argv if a.startswith("--film=")]
if st:
    c = stage(480 if st[0] > 1 else 720, 30); sc.eevee.taa_render_samples = 8; os.makedirs(D + "film", exist_ok=True); aim(c, (-4.4, -7.8, 3.6), (-.05, -.35, .95)); c.data.lens = 82
    for nme, (length, ch, loop) in C.items():
        play(nme)
        for fr in range(0, length + 1, st[0]): sc.frame_set(fr); sc.render.filepath = f"{D}film/{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
