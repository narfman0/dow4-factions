"""Clips of The Unquenched: pose tables (clips.py) -> solved poses; wings, their fingers and the cloth lag behind by springs -> baked keys, checks, film, GLB.
The axe is led by the wrist, the way its haft points and the way its edge points; the cleaver, one with the left forearm, by its point and its edge."""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)) + "/"; NAME = os.path.basename(H[:-1]); D = os.environ["LEADER_OUT"] + "/"; V = Vector; BODY = "body_fast.blend" if "--fast" in sys.argv else "body.blend"
exec(open(H + "../stage.py").read()); exec(open(H + "skeleton.py").read())
J = {k: (V(a), V(b)) for k, (a, b) in J.items()}; names = list(J); sc.render.fps = 30; TIP_ = V(TIP)
arm = next(o for o in sc.objects if o.type == "ARMATURE"); body = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
R_ = lambda d, ax: Matrix.Rotation(math.radians(d), 3, ax)
def E(p, y=0, r=0): return R_(y, "Z") @ R_(p, "X") @ R_(r, "Y")          # pitch forward, yaw to his left, roll
I3 = Matrix.Identity(3); ln = lambda k: (J[k][1] - J[k][0]).length; A = lambda v: np.array(v, float); M3 = lambda m: A([list(r) for r in m])
def limb(root, tgt, l1, l2, hint):
    d = tgt - root; L = min(max(d.length, abs(l1 - l2) + .01), (l1 + l2) * .997); u = d.normalized(); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0)); q = (hint - u * hint.dot(u)).normalized(); return root + u * a + q * h, root + u * L
turn = lambda par, b, new: (par @ (J[b][1] - J[b][0])).rotation_difference(new).to_matrix() @ par
def frame3(a, e): a = a.normalized(); e = (e - a * e.dot(a)).normalized(); return Matrix((a, e, a.cross(e))).transposed()
HAFT, EDGE_R = V(TOP) - V(GRIP), V((.45, .35, -.82)); BLADE, EDGE_L = TIP_ - J["farmL"][0], V((-.616, .518, -.593)); LB = BLADE.length      # as the model holds them
AX0, CL0 = frame3(HAFT, EDGE_R).transposed(), frame3(BLADE, EDGE_L).transposed()
SIDES = (("R", -1), ("L", 1)); SPRING = ["wing" + s for s, k in SIDES] + ["fin%d%s" % (i, s) for i in (1, 2, 3) for s, k in SIDES] + ["clF", "clF2", "clB", "clB2"]; LAG = {"wing": (2.0, .30, .55, .22), "fin1": (2.6, .28, .5, .25), "fin2": (2.3, .26, .6, .30), "fin3": (2.0, .24, .7, .34), "clF": (1.9, .22, .8, .9), "clF2": (1.5, .20, .9, .9), "clB": (1.9, .22, .8, .9), "clB2": (1.5, .20, .9, .9)}      # swings a second, damping, how much shows, most (radians)
lag = lambda b: LAG[b if b in LAG else b[:-1]]


def probe():
    """points of the skin that must not go under the floor: trunk and legs lift him, an arm or weapon comes up by itself"""
    P, W = [], []
    for o in body:
        gi = {g.index: g.name for g in o.vertex_groups}; vs = o.data.vertices; step = max(1, len(vs) // 9000)
        for v in (vs[i] for i in range(0, len(vs), step)):
            w = {gi[g.group]: g.weight for g in v.groups if g.weight > .02}; s = sum(w.values())
            if s and not any(k in SPRING or k.startswith("foot") for k in w): P.append(tuple(v.co)); W.append({k: x / s for k, x in w.items()})
    ks = [k for k in names if k not in SPRING]; return A(P), np.array([[w.get(k, 0) for k in ks] for w in W]), ks
PP_, PW, PK = probe(); ARMS = {"R": PW[:, [PK.index(b) for b in ("farmR", "handR")]].sum(1) > .5, "L": PW[:, PK.index("farmL")] > .5}; TRUNK = ~(ARMS["R"] | ARMS["L"]); print("PART probes", len(PP_))
def low(M, sel):
    R = A([M3(M[k][0]) for k in PK]); T = A([M[k][1] - M[k][0] @ J[k][0] for k in PK]); w = PW[sel]; return float((np.einsum("nk,kj,nj->n", w, R[:, 2], PP_[sel]) + w @ T[:, 2]).min())
SOLE = {s: [J["foot" + s][0] + V((dx, dy, -J["foot" + s][0].z)) for dx in (-.10, .12) for dy in (.07, -.32)] for s in "RL"}
over, wrist = {}, {}
def twist(rot, axis): q = rot.to_quaternion(); q = -q if q.w < 0 else q; return 2 * math.atan2(V((q.x, q.y, q.z)).dot(axis), q.w)
def solve(P, nme="", fr=0, lift=0., swing=None, deep=0):
    """-> bone: (rotation from rest, place of its head)"""
    M = {"root": (I3, V((0, 0, 0)))}; at = lambda b, x: M[b][1] + M[b][0] @ (x - J[b][0]); joint = lambda b, par, r: M.__setitem__(b, (M[par][0] @ r, at(par, J[b][0])))
    M["pelvis"] = (E(*P["pr"]), J["pelvis"][0] + V(P["p"]) + V((0, 0, lift))); joint("spine", "pelvis", E(*P["br"])); joint("chest", "spine", E(*P["cr"])); joint("neck", "chest", E(*P["nr"])); joint("head", "neck", E(*P["hr"])); joint("jaw", "head", R_(P["jw"][0], "X")); c = M["chest"][0]
    for s, k in SIDES:
        f = P["f" + s]; hip = at("pelvis", J["thigh" + s][0]); r = E(f[3], f[4]); an = V(f[:3]); down = min((r @ (q - J["foot" + s][0])).z for q in SOLE[s]); an.z = max(an.z, -down); kn, a2 = limb(hip, an, ln("thigh" + s), ln("calf" + s), M["pelvis"][0] @ V((k * .45, -1, .1)))
        if (a2 - an).length > .012: over.setdefault((nme, "leg" + s), []).append((fr, round((a2 - an).length, 3)))
        M["thigh" + s] = (turn(M["pelvis"][0], "thigh" + s, kn - hip), hip); M["calf" + s] = (turn(M["thigh" + s][0], "calf" + s, a2 - kn), kn); M["foot" + s] = (r, a2)
        sh = at("chest", J["uarm" + s][0]); w = V(P["h" + s]); hint = c @ V((k * P["e" + s][0], P["e" + s][1], P["e" + s][2])); reach = ln("farmR") if s == "R" else LB; el, w2 = limb(sh, w, ln("uarm" + s), reach, hint); u_ = turn(c, "uarm" + s, el - sh); ax = (w2 - el).normalized()
        if (w2 - w).length > .03: over.setdefault((nme, "arm" + s), []).append((fr, round((w2 - w).length, 3)))
        if s == "R": plain = turn(u_, "farmR", w2 - el); new = frame3(V(P["aR"]), V(P["xR"])) @ AX0; tw = twist(new @ plain.inverted(), ax); share = .55
        else: plain = (u_ @ BLADE).rotation_difference(w2 - el).to_matrix() @ u_; new = frame3(w2 - el, V(P["xL"])) @ CL0; tw = twist(new @ plain.inverted(), ax); share = 1.
        up = (el - sh).normalized(); M["uarm" + s] = (Matrix.Rotation(tw * .25, 3, up) @ u_, sh)
        if s == "R":
            M["farmR"] = (Matrix.Rotation(tw * share, 3, ax) @ plain, el); M["handR"] = (new, w2); d = M["farmR"][0].inverted() @ new; wrist.setdefault(nme, {}).setdefault("bend", []).append((round(math.degrees(d.to_quaternion().angle)), fr))
        else: M["farmL"] = (new, el)
        wrist.setdefault(nme, {}).setdefault("twist" + s, []).append((round(abs(math.degrees(tw))), fr))
        u2 = (c.inverted() @ M["uarm" + s][0]).to_quaternion(); u2 = u2 if u2.w > 0 else -u2; joint("pad" + s, "chest", Matrix.Identity(3).to_quaternion().slerp(u2, .38).to_matrix())
        o = P["w" + s]; g = lambda b: swing[b] if swing and b in swing else I3
        joint("wing" + s, "chest", g("wing" + s) @ R_(k * o[1], "Z") @ R_(o[2], "X") @ R_(k * o[0], "Y"))
        for i, q in ((1, .22), (2, .60), (3, 1.)): joint("fin%d%s" % (i, s), "wing" + s, g("fin%d%s" % (i, s)) @ R_(-k * o[3] * q, "Y"))
    for b, p in (("clF", "pelvis"), ("clF2", "clF"), ("clB", "pelvis"), ("clB2", "clB")): joint(b, p, (swing or {}).get(b, I3))
    lo = low(M, TRUNK)
    if lo < -.004 and lift < 1.2 and nme: return solve(P, nme, fr, lift - lo, swing, deep)
    dip = {s: low(M, ARMS[s]) for s in "RL"}
    if min(dip.values()) < -.006 and nme and deep < 4: return solve({**P, **{"h" + s: tuple(A(P["h" + s]) - (0, 0, min(0, d))) for s, d in dip.items()}}, nme, fr, lift, swing, deep + 1)
    return M
def curve(keys, t, loop):
    T = np.array([k[0] for k in keys], float); Y = np.array([k[1] for k in keys], float)
    if len(T) == 1: return Y[0]
    h = np.diff(T)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y); hm = lambda a, b: np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
    if len(T) > 2: m[1:-1] = hm(d[:-1], d[1:])
    if loop and len(T) > 2: m[0] = m[-1] = hm(d[-1], d[0])
    i = min(max(np.searchsorted(T, t, "right") - 1, 0), len(T) - 2); H_ = h[i, 0]; x = min(max((t - T[i]) / H_, 0), 1)
    return Y[i] * (2 * x**3 - 3 * x**2 + 1) + m[i] * H_ * (x**3 - 2 * x**2 + x) + Y[i + 1] * (3 * x**2 - 2 * x**3) + m[i + 1] * H_ * (x**3 - x**2)


AR, AL = (tuple(J[b][0]) for b in ("footR", "footL")); HR, HL = tuple(J["handR"][0]), TIP; XR, XL = tuple(EDGE_R), tuple(EDGE_L); DR = tuple(HAFT.normalized())
exec(open(H + "clips.py").read()); only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]; C = {k: v for k, v in CLIPS.items() if not only or k in only[0]}
BASE = dict(p=(0, 0, 0), pr=(0, 0, 0), br=(0, 0, 0), cr=(0, 0, 0), nr=(0, 0, 0), hr=(0, 0, 0), jw=(0,), fR=(*AR, 0, 0), fL=(*AL, 0, 0), hR=HR, aR=DR, xR=XR, eR=(.5, .8, -.25), hL=HL, xL=XL, eL=(.5, .8, -.25), wR=(0, 0, 0, 0), wL=(0, 0, 0, 0))
def simulate(nme, length, loop, PP):
    """wings and cloth: a weight on a spring at the end of every bone, parents first"""
    sw = [dict() for _ in PP]; seq = list(range(1, length + 1)); ground = V((0, STEP if nme.startswith("run") else 0., 0))
    for b in SPRING:
        poses = [solve(P, nme, f, 0., sw[f]) for f, P in enumerate(PP)] if b in ("wingR", "fin1R", "clF", "clF2", "clB", "clB2") else poses; p = PAR[b]; hz, dm, amt, most = lag(b); cloth = b.startswith("cl"); tail = J[b][1] - J[b][0]; L = tail.length; hd, tg = [], []
        for f, M in enumerate(poses):
            h = M[b][1]; t = M[b][0] @ tail
            if cloth:
                side = -1 if "F" in b else 1; t = (t.normalized() * .25 + V((0, side * .05, -1)) * .75).normalized()
                for s, k in SIDES: q = M["thigh" + s][0] @ (J["thigh" + s][1] - J["thigh" + s][0]); reach = side * q.y / max(-q.z, .15) * .55; t.y = side * max(side * t.y, min(reach, 1.2))      # a thigh pushes the cloth before it
                t = t.normalized() * L
                if h.z + t.z < .03: t.z = .03 - h.z
            hd.append(h); tg.append(t)
        x = hd[0] + tg[0]; v = V((0, 0, 0)); w = 2 * math.pi * hz; out = [None] * (length + 1); out[0] = x.copy()
        for r in range(5 if loop else 1):
            for f in seq:
                for s in range(4): t = (hd[f - 1] + tg[f - 1]).lerp(hd[f] + tg[f], (s + 1) / 4); v += ((t - x) * w * w - (v - ground * 30 * .25) * 2 * dm * w) / 120; x = x + v / 120
                out[f] = x.copy()
            if loop: out[0] = out[length].copy()
        for f, M in enumerate(poses):
            k = 1. if loop or nme.startswith("die") else min(1, (length - f) / 14.); have = M[b][0] @ tail; want = tg[f] + (out[f] - hd[f] - tg[f]) * amt * k
            if hd[f].z + want.z < .02: want.z = .02 - hd[f].z
            q = have.rotation_difference(want); ang = min(q.angle, most if not cloth else 1.9); q = Matrix.Rotation(ang, 3, q.axis) if ang > 1e-5 else I3; R = M[p][0]; sw[f][b] = R.inverted() @ q @ R
    return [solve(P, nme, f, 0., sw[f]) for f, P in enumerate(PP)]


arm.animation_data_create()
for nme, (length, ch, loop) in C.items():
    bad = set(ch) - set(BASE); assert not bad, bad; a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}
    PP = [{k: tuple(curve(ch[k], fr, loop)) if k in ch else BASE[k] for k in BASE} for fr in range(length + 1)]; poses = simulate(nme, length, loop, PP)
    for fr, M in enumerate(poses):
        pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h) in M.items()}
        for b in names:
            pb = arm.pose.bones[b]; p = PAR[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.keyframe_insert("location", frame=fr); pb.keyframe_insert("rotation_quaternion", frame=fr)
    a.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = nme; t.strips.new(nme, 0, a); t.mute = True; arm.animation_data.action = None
    print("PART", nme, "most (degrees, frame):", {k: max(v) for k, v in wrist[nme].items()})
print("PART out of reach (frame, by how much):", {k: (len(v), max(v, key=lambda x: x[1])) for k, v in over.items()})
def play(nme): a = bpy.data.actions[nme]; arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]
# ---------- checks: what is under the floor, what is torn, how wide he is
for nme, (length, ch, loop) in C.items():
    play(nme); under, worst, wd, hi, wide = {}, {}, [9, -9, 9, -9], 0, (0, 0)
    for o in body:
        n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); gi = {g.index: g.name for g in o.vertex_groups}; own = np.array([gi[max(x.groups, key=lambda g: g.weight).group] for x in o.data.vertices])
        e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); rl = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); ok = rl > .008
        for fr in range(0, length + 1, 4):
            sc.frame_set(fr); q = np.empty(n * 3); o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); u_ = np.nonzero(q[:, 2] < -.02)[0]; wide = max(wide, (q[:, 0].max() - q[:, 0].min(), fr)); hi = max(hi, q[:, 2].max()); wd = [min(wd[0], q[:, 0].min()), max(wd[1], q[:, 0].max()), min(wd[2], q[:, 1].min()), max(wd[3], q[:, 1].max())]
            for k in np.unique(own[u_]): under.setdefault(str(k), []).append((float(q[u_][own[u_] == k, 2].min().round(2)), fr))
            s = np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1) / np.maximum(rl, 1e-6)
            for i in np.nonzero(ok & (s > 2.5))[0]: k = tuple(sorted((str(own[e[i, 0]]), str(own[e[i, 1]])))); worst[k] = worst.get(k, 0) + 1
    print("PART", nme, "width %.1f m (%.1f to %.1f; at most %.1f at once, frame %d), depth %.1f m, high %.1f m;" % ((wd[1] - wd[0]) * 6, wd[0] * 6, wd[1] * 6, wide[0] * 6, wide[1], (wd[3] - wd[2]) * 6, hi * 6), "under the floor:", {k: min(x) for k, x in under.items()}, "stretched >2.5x:", sorted(worst.items(), key=lambda a: -a[1])[:5])
if "--glb" in sys.argv:
    for t in arm.animation_data.nla_tracks: t.mute = False
    arm.animation_data.action = None; sc.frame_set(0)
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.ops.wm.save_as_mainfile(filepath=D + NAME + "_rigged.blend"); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in body]; arm.select_set(True); bpy.ops.export_scene.gltf(filepath=D + NAME + ".glb", use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True)
    for t in arm.animation_data.nla_tracks: t.mute = True
st = [int(a[7:]) for a in sys.argv if a.startswith("--film=")]
if st:
    c = stage(480 if st[0] > 1 else 720, 30); sc.eevee.taa_render_samples = 8; os.makedirs(D + "film", exist_ok=True); aim(c, (-4.4, -7.8, 3.6), (-.05, -.25, 1.05)); c.data.lens = 135
    if "--side" in sys.argv: aim(c, (8.6, -2.6, 2.6), (0, -.25, 1.05))
    if "--back" in sys.argv: aim(c, (4.6, 7.6, 4.2), (0, 0, 1.05))
    if "--game" in sys.argv: aim(c, (-4.2, -11.6, 12.4), (0, 0, .9)); c.data.lens = 200
    for nme, (length, ch, loop) in C.items():
        play(nme)
        for fr in range(0, length + 1, st[0]): sc.frame_set(fr); sc.render.filepath = f"{D}film/{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
