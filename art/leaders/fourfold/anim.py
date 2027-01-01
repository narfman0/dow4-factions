"""Clips of the Fourfold: pose tables (clips.py) -> solved poses; pads, the outer wings and the cloth are worked out -> baked keys, checks, film, GLB."""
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
PLANE = {s: way("wing1" + s).cross(way("wing2" + s)).normalized() for s in "RL"}; BLADE = way("sword").normalized(); CLOTH = ["tabF1", "tabF2", "tabB1", "tabB2", "tabS1", "tabS2"]; LOOSE = CLOTH + ["wing2R", "wing2L", "wingmR", "wingmL", "sword"]

# points of the skin that must not go under the floor
def probe():
    P, W = [], []
    for o in body:
        gi = {g.index: g.name for g in o.vertex_groups}; vs = o.data.vertices; step = max(1, len(vs) // 9000)
        for v in (vs[i] for i in range(0, len(vs), step)):
            w = {gi[g.group]: g.weight for g in v.groups if g.weight > .02}; s = sum(w.values())
            if s and not any(k.startswith("foot") for k in w): P.append(tuple(v.co)); W.append({k: x / s for k, x in w.items()})
    return A(P), np.array([[w.get(k, 0) for k in names] for w in W])
PP_, PW = probe(); share = lambda *q: PW[:, [names.index(b) for b in q]].sum(1); ARMS = {"R": share("farmR", "handR") > .5, "L": share("farmL", "handL", "fingL", "thumbL") > .5}; WINGS = {s: share("wing2" + s, "wingm" + s, "wing1" + s) > .5 for s in "RL"}
SWORD = share("sword") > .5; TABS = {q: share(q + "1", q + "2") > .5 for q in ("tabF", "tabB", "tabS")}; TRUNK = ~(ARMS["R"] | ARMS["L"] | WINGS["R"] | WINGS["L"] | SWORD | TABS["tabF"] | TABS["tabB"] | TABS["tabS"]); print("PART probes", len(PP_), TRUNK.sum())
def low(M, sel):
    R = A([M3(M[k][0]) for k in names]); T = A([M[k][1] - M[k][0] @ J[k][0] for k in names]); w = PW[sel]; return float((np.einsum("nk,kj,nj->n", w, R[:, 2], PP_[sel]) + w @ T[:, 2]).min())
SOLE = {s: [J["foot" + s][0] + V((dx, dy, -J["foot" + s][0].z)) for dx in (-.13, .13) for dy in (.10, -.38)] for s in "RL"}
over, bent = {}, {}
def solve(P, nme="", fr=0, lift=0., lag=None, deep=0):
    """-> bone: (rotation from rest, place of its head); lag = what the springs add to the loose bones"""
    lag = lag or {}; M = {"root": (I3, V((0, 0, 0)))}; at = lambda b, x: M[b][1] + M[b][0] @ (x - J[b][0]); joint = lambda b, par, r: M.__setitem__(b, (M[par][0] @ r, at(par, J[b][0])))
    M["pelvis"] = (E(*P["pr"]), J["pelvis"][0] + V(P["p"]) + V((0, 0, lift))); joint("spine", "pelvis", E(*P["br"])); joint("chest", "spine", E(*P["cr"])); joint("neck", "chest", E(*P["nr"])); joint("head", "neck", E(*P["hr"])); c = M["chest"][0]; swing = {}
    for s, k in (("R", -1), ("L", 1)):
        f = P["f" + s]; hip = at("pelvis", J["thigh" + s][0]); r = E(f[3], f[4]); an = V(f[:3]); down = min((r @ (q - J["foot" + s][0])).z for q in SOLE[s]); an.z = max(an.z, -down); kn, a2 = limb(hip, an, ln("thigh" + s), ln("calf" + s), M["pelvis"][0] @ V((k * .45, -1, .1)))
        if (a2 - an).length > .012: over.setdefault((nme, "leg" + s), []).append((fr, round((a2 - an).length, 3)))
        M["thigh" + s] = (turn(M["pelvis"][0], "thigh" + s, kn - hip), hip); M["calf" + s] = (turn(M["thigh" + s][0], "calf" + s, a2 - kn), kn); M["foot" + s] = (r, a2); t = M["pelvis"][0].transposed() @ (kn - hip); swing[s] = math.degrees(math.atan2(-t.y, -t.z) - math.atan2(-way("thigh" + s).y, -way("thigh" + s).z))
        sh = at("chest", J["uarm" + s][0]); w = V(P["h" + s]); el, w2 = limb(sh, w, ln("uarm" + s), ln("farm" + s), c @ V((k * .60, .75, -.25)))
        if (w2 - w).length > .03: over.setdefault((nme, "arm" + s), []).append((fr, round((w2 - w).length, 3)))
        u_ = turn(c, "uarm" + s, el - sh); fa = turn(u_, "farm" + s, w2 - el); ax = (w2 - el).normalized(); M["uarm" + s] = (u_, sh); joint("pad" + s, "chest", near(c.transposed() @ u_, .5))
        if s == "R":                                                             # the blade points where the table says, the forearm turns half of what the hand does
            sd = V(P["sd"]).normalized(); Q = about(sd, P["sr"][0]) @ (fa @ BLADE).rotation_difference(sd).to_matrix() @ fa; rel = fa.transposed() @ Q; q = rel.to_quaternion(); q = -q if q.w < 0 else q; x = fa.transposed() @ ax; tw = 2 * math.atan2(V((q.x, q.y, q.z)).dot(x), q.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi
            M["farmR"] = (about(ax, math.degrees(tw) * .5) @ fa, el); M["handR"] = (Q, w2); bent.setdefault(nme, []).append((round(math.degrees((fa @ way("farmR")).angle(Q @ way("farmR")))), fr)); joint("sword", "handR", I3)
        else:
            ro = -P["rL"][0]; M["farmL"] = (about(ax, ro * .5) @ fa, el); M["handL"] = (about(ax, ro) @ fa @ E(*P["oL"]), w2); g = P["gL"][0]; joint("fingL", "handL", about(V((.10, 1, 0)), g)); joint("thumbL", "handL", about(V((.10, 1, 0)), -g * .8))      # the claw closes: outer fingers and inner one towards each other
        sw, li, fo = P["w" + s]; n = PLANE[s]; joint("wing1" + s, "chest", about("Z", k * sw) @ about(n, -li)); joint("wing2" + s, "wing1" + s, lag.get("wing2" + s, I3) @ about(n, fo)); joint("wingm" + s, "wing1" + s, near(M["wing1" + s][0].transposed() @ M["wing2" + s][0], .5))
    # cloth: hangs down more than it follows the hips; a thigh that comes up pushes it
    pel = M["pelvis"][0]; down = near(pel, .35); push = {"tabF": max(0, max(swing.values())) * .75, "tabB": min(0, min(swing.values())) * .8, "tabS": swing["L"] * .6}
    for q, a in push.items(): r = pel.transposed() @ down; r = about("X", -a) @ near(r, .8) if nme[:3] != "die" else near(r, .25); joint(q + "1", "pelvis", lag.get(q + "1", I3) @ r); joint(q + "2", q + "1", lag.get(q + "2", I3) @ about("X", a * .7))
    lo = low(M, TRUNK)
    if lo < -.004 and lift < 1.2 and nme: return solve(P, nme, fr, lift - lo, lag)
    dip = {s: low(M, ARMS[s]) for s in "RL"}                                     # a hand under the floor comes up by itself, he stays where he lies
    if min(dip.values()) < -.006 and nme and deep < 5: return solve({**P, **{"h" + s: tuple(A(P["h" + s]) - (0, 0, min(0, d))) for s, d in dip.items()}}, nme, fr, lift, lag, deep + 1)
    for _ in range(40):                                                          # the blade lies on the floor, it does not go in
        d = low(M, SWORD)
        if d > -.012: break
        Q, w2 = M["handR"]; b = Q @ BLADE; up = about(b.cross(V((0, 0, 1))).normalized(), max(1., min(8., -d * 60))); M["handR"] = (up @ Q, w2); joint("sword", "handR", I3)
    for q, ax, sg in (("tabF", "X", -1), ("tabB", "X", 1), ("tabS", "Y", -1)):
        for _ in range(30):
            if low(M, TABS[q]) > .004: break
            for b, par in ((q + "1", "pelvis"), (q + "2", q + "1")): M[b] = (about(ax, sg * 4) @ M[b][0], M[par][1] + M[par][0] @ (J[b][0] - J[par][0]))
    for s, k in (("R", -1), ("L", 1)):
        for _ in range(40):
            if low(M, WINGS[s]) > -.01: break
            n = M["chest"][0] @ PLANE[s]; M["wing1" + s] = (about(n, -3) @ M["wing1" + s][0], M["wing1" + s][1]); r2 = about(n, -2) @ M["wing2" + s][0]; joint("wing2" + s, "wing1" + s, M["wing1" + s][0].transposed() @ r2); joint("wingm" + s, "wing1" + s, near(M["wing1" + s][0].transposed() @ r2, .5))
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
BASE = dict(p=(0, 0, 0), pr=(0, 0, 0), br=(0, 0, 0), cr=(0, 0, 0), nr=(0, 0, 0), hr=(0, 0, 0), fR=(*AR, 0, 0), fL=(*AL, 0, 0), hR=HR, hL=HL, sd=SD, sr=(0,), rL=(0,), oL=(0, 0, 0), gL=(0,), wR=WING, wL=WING)
SPR = {"wing2R": (1.5, .30, 1.0, .35), "wing2L": (1.7, .30, 1.0, .35), "tabF1": (1.5, .22, .9, .55), "tabF2": (1.9, .18, 1.0, .7), "tabB1": (1.4, .22, .9, .55), "tabB2": (1.8, .18, 1.0, .7), "tabS1": (1.7, .22, .8, .5), "tabS2": (2.1, .18, 1.0, .7)}      # swings a second, damping, how much shows, the most (radians)
def simulate(nme, length, loop, PP):
    poses = [solve(P, nme, f) for f, P in enumerate(PP)]; lag = [dict() for _ in PP]; seq = list(range(1, length + 1)); wind = A((0, .020, 0)) if nme.startswith("run") else A((0, 0, 0))
    for b, (hz, dm, amt, most) in SPR.items():
        tgt = [A(M[b][1] + M[b][0] @ way(b)) for M in poses]; x, v = tgt[0].copy(), np.zeros(3); w = 2 * math.pi * hz; out = [None] * (length + 1); out[0] = x.copy()
        for r in range(5 if loop else 1):
            for f in seq:
                for s in range(4): t = tgt[f - 1] + (tgt[f] - tgt[f - 1]) * (s + 1) / 4 + wind * (b[:3] == "tab"); v += (w * w * (t - x) - 2 * dm * w * v) / 120; x = x + v / 120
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
        pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h) in M.items()}
        for b in names:
            pb = arm.pose.bones[b]; p = PAR[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.keyframe_insert("location", frame=fr); pb.keyframe_insert("rotation_quaternion", frame=fr)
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
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
    bpy.ops.wm.save_as_mainfile(filepath=D + NAME + "_rigged.blend"); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in body]; arm.select_set(True); bpy.ops.export_scene.gltf(filepath=D + NAME + ".glb", use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True)
    for t in arm.animation_data.nla_tracks: t.mute = True
st = [int(a[7:]) for a in sys.argv if a.startswith("--film=")]
if st:
    c = stage(480 if st[0] > 1 else 720, 30); sc.eevee.taa_render_samples = 8; os.makedirs(D + "film", exist_ok=True); aim(c, (-4.4, -7.8, 4.2), (-.0, -.20, .95)); c.data.lens = 105
    if "--back" in sys.argv: aim(c, (4.8, 7.2, 5.5), (0, 0, .9))
    for nme, (length, ch, loop) in C.items():
        play(nme)
        for fr in range(0, length + 1, st[0]): sc.frame_set(fr); sc.render.filepath = f"{D}film/{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
