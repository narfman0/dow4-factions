"""Clips for the rigged heavy biped: pose tables (clips.py) -> baked bone keys, checks, film, GLB. Units as in build.py."""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
H = os.path.dirname(os.path.abspath(__file__)) + "/"; D = os.environ["LEADER_OUT"] + "/"; V = Vector; BODY = "body_fast.blend" if "--fast" in sys.argv else "body.blend"
src = open(H + "../stage.py").read(); exec(src.split("if __name__")[0]); exec(open(H + "skeleton.py").read())
ORG = np.array([1.5, -17., -.3]); K = .045; G = lambda p: V((np.asarray(p, float) - ORG) * K)
J = {k: (G(a), G(b)) for k, (a, b) in J.items()}; S0 = V(S0).normalized(); B0 = V(B0); names = list(J); G0 = J["weapon"][0]
sc.render.fps = 30; arm = bpy.data.objects["rig"]; o = bpy.data.objects["heavy"]; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
def E(p, y=0, r=0): return Matrix.Rotation(math.radians(y), 3, "Z") @ Matrix.Rotation(math.radians(p), 3, "X") @ Matrix.Rotation(math.radians(r), 3, "Y")   # pitch forward, yaw to his left, roll
def frame(a, b): a = a.normalized(); b = (b - a * b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()
FW0 = frame(S0, B0)
def limb(root, tgt, l1, l2, hint):
    d = tgt - root; L = min(max(d.length, abs(l1 - l2) + .01), (l1 + l2) * .997); u = d.normalized(); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0)); q = (hint - u * hint.dot(u)).normalized()
    return root + u * a + q * h, root + u * L
ln = lambda k: (J[k][1] - J[k][0]).length
turn = lambda par, b, new: ((par @ (J[b][1] - J[b][0])).rotation_difference(new).to_matrix() @ par)
def solve(P):
    M = {}; at = lambda b, x: M[b][1] + M[b][0] @ (x - J[b][0]); e = lambda k, s=1: E(*[a * s for a in P[k]])
    rp = e("pr"); M["pelvis"] = (rp, J["pelvis"][0] + V(P["p"]))
    for b, par, k, s in (("spine", "pelvis", "sr", 1), ("chest", "spine", "cr", 1), ("neck", "chest", "hr", .4), ("head", "neck", "hr", .6)): M[b] = (M[par][0] @ e(k, s), at(par, J[b][0]))
    fwd = []
    for s in "RL":
        f = P["f" + s]; hip = at("pelvis", J["thigh" + s][0]); an = V(f[:3]); an.z += max(0, -min((an + E(f[3], f[4]) @ x).z for x in SOLE[s])); out = -.35 if s == "R" else .35; hint = E(0, P["pr"][1]) @ V((out, -1, .15))
        if P["kh"][0] > .01: hint = hint.lerp(V((out, -.2, -1)), P["kh"][0])
        kn, an = limb(hip, an, ln("thigh" + s), ln("calf" + s), hint); M["thigh" + s] = (turn(rp, "thigh" + s, kn - hip), hip); M["calf" + s] = (turn(M["thigh" + s][0], "calf" + s, an - kn), kn); M["foot" + s] = (E(f[3], f[4]), an)
        fwd.append(math.degrees(math.atan2(-(kn - hip).y, -(kn - hip).z)))
    c = M["chest"][0]; g = V(P["g"]); Rw = frame(V(P["s"]), V(P["b"])) @ FW0.transposed(); sh = at("chest", J["uarmL"][0]); wr = g - Rw @ (G0 - J["handL"][0]); reach = (ln("uarmL") + ln("farmL")) * .99
    if (wr - sh).length > reach: mv = (wr - sh).normalized() * reach + sh - wr; wr += mv; g += mv
    el, wr = limb(sh, wr, ln("uarmL"), ln("farmL"), c @ V((.7, .55, -.45))); M["uarmL"] = (turn(c, "uarmL", el - sh), sh); M["farmL"] = (turn(M["uarmL"][0], "farmL", wr - el), el); M["handL"] = (Rw, wr); M["weapon"] = (Rw, g)
    sh = at("chest", J["uarmR"][0]); el, wr = limb(sh, V(P["h"]), ln("uarmR"), ln("farmR"), c @ V((-.6, .6, -.6))); M["uarmR"] = (turn(c, "uarmR", el - sh), sh); M["farmR"] = (turn(M["uarmR"][0], "farmR", wr - el), el); M["handR"] = (M["farmR"][0] @ e("hh"), wr)
    for s in "RL": M["pad" + s] = (c.to_quaternion().slerp(M["uarm" + s][0].to_quaternion(), .4).to_matrix(), at("chest", J["pad" + s][0]))
    a = P["hs"]; M["hair1"] = (M["head"][0].to_quaternion().slerp(c.to_quaternion(), .35).to_matrix() @ E(a[0] * .5, a[1] * .5), at("head", J["hair1"][0])); M["hair2"] = (M["hair1"][0] @ E(a[0], a[1]), at("hair1", J["hair2"][0]))
    yw = E(0, P["pr"][1]); push = -max(0, max(fwd) - 14) * .8; q = P["cl"]
    M["cloth1"] = (yw @ E(q[0] + push, 0, q[1] * .5), at("pelvis", J["cloth1"][0])); M["cloth2"] = (yw @ E(q[0] + push * .6 + q[2], 0, q[1]), at("cloth1", J["cloth2"][0]))
    q = P["rb"]; cy_ = E(0, (P["pr"][1] + P["sr"][1] + P["cr"][1]) * .75)                          # cape: hangs from the chest, swings by rb
    M["cape1"] = (cy_ @ E(q[0], q[1] * .5), at("chest", J["cape1"][0])); M["cape2"] = (cy_ @ E(q[0] * 1.1 + q[2] * .5, q[1]), at("cape1", J["cape2"][0])); M["cape3"] = (cy_ @ E(q[0] * 1.2 + q[2], q[1] * 1.5), at("cape2", J["cape3"][0]))
    return M
SOLE = {s: [V((d * k + V((-d.y, d.x, 0)) * w)[:2]).to_3d() - V((0, 0, J["foot" + s][0].z - .006)) for k, w in ((.40, .06), (.40, -.06), (-.19, .06), (-.19, -.06))] for s, d in ((("R", V((-.10, -1, 0)).normalized())), ("L", V((.58, -.80, 0)).normalized()))}
def curve(keys, t, loop):
    T = np.array([k[0] for k in keys], float); Y = np.array([k[1] for k in keys], float)
    if len(T) == 1: return Y[0]
    h = np.diff(T)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y); hm = lambda a, b: np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
    if len(T) > 2: m[1:-1] = hm(d[:-1], d[1:])
    if loop and len(T) > 2: m[0] = m[-1] = hm(d[-1], d[0])
    i = min(max(np.searchsorted(T, t, "right") - 1, 0), len(T) - 2); H = h[i, 0]; x = min(max((t - T[i]) / H, 0), 1)
    return Y[i] * (2 * x**3 - 3 * x**2 + 1) + m[i] * H * (x**3 - 2 * x**2 + x) + Y[i + 1] * (3 * x**2 - 2 * x**3) + m[i + 1] * H * (x**3 - x**2)
AR, AL, HR = tuple(J["footR"][0]), tuple(J["footL"][0]), tuple(J["handR"][0])
BASE = dict(p=(0, 0, 0), pr=(0, 0, 0), sr=(0, 0, 0), cr=(0, 0, 0), hr=(0, 0, 0), fR=(*AR, 0, 0), fL=(*AL, 0, 0), wR=(0, 0, 0), wL=(0, 0, 0), g=tuple(G0), s=tuple(S0), b=tuple(B0), h=HR, hh=(0, 0, 0), hs=(0, 0), cl=(0, 0, 0), rb=(0, 0, 0), kh=(0,))
exec(open(H + "clips.py").read()); only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]; C = {k: v for k, v in CLIPS.items() if not only or k in only[0]}
arm.animation_data_create()
for nme, (length, ch, loop) in C.items():
    bad = set(ch) - set(BASE); assert not bad, bad; a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}
    for fr in range(length + 1):
        M = solve({k: tuple(curve(ch[k], fr, loop)) if k in ch else BASE[k] for k in BASE}); pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h) in M.items()}
        for b in names:
            pb = arm.pose.bones[b]; p = PAR[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.keyframe_insert("location", frame=fr); pb.keyframe_insert("rotation_quaternion", frame=fr)
    a.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = nme; t.strips.new(nme, 0, a); t.mute = True; arm.animation_data.action = None
def play(nme): a = bpy.data.actions[nme]; arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]
# ---------- checks
n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); W = np.zeros((n, len(names))); gi = {g.index: names.index(g.name) for g in o.vertex_groups}
for x in o.data.vertices:
    for g in x.groups: W[x.index, gi[g.group]] = g.weight
own = W.argmax(1); e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); rl = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); ok = rl > .008; wp = own == names.index("weapon"); wn = np.isin(own, [names.index(b) for b in names if b.startswith("cape")])
for nme, (length, ch, loop) in C.items():
    play(nme); lb, lw, lg, worst = [], [], [], {}
    for fr in range(0, length + 1, 3):
        sc.frame_set(fr); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = np.empty(n * 3); ev.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); lb.append(q[~wp & ~wn, 2].min()); u_ = np.nonzero(q[:, 2] < -.006)[0]; under = globals().setdefault("under", {}); [under.setdefault((nme, names[k]), []).append((fr, int(round(q[u_][own[u_] == k, 2].min() * 100)))) for k in np.unique(own[u_])]; lw.append(q[wp, 2].min()); lg.append(q[wn, 2].min()); s = np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1) / np.maximum(rl, 1e-6)
        for i in np.nonzero(ok & (s > 2.2))[0]: k = tuple(sorted((names[own[e[i, 0]]], names[own[e[i, 1]]]))); worst[k] = worst.get(k, 0) + 1
    f = lambda a: [int(round(x * 100)) for x in a]
    print("PART   under the floor:", {k[1]: (min(v_, key=lambda t: t[1]), len(v_)) for k, v_ in under.items() if k[0] == nme})
    print("PART", nme, "lowest in rig units: body", f(lb), "lance", f(lw), "cape", f(lg)); print("PART   stretched >2.2x:", sorted(worst.items(), key=lambda a: -a[1])[:7])
if "--glb" in sys.argv:
    for t in arm.animation_data.nla_tracks: t.mute = False
    arm.animation_data.action = None; bpy.ops.wm.save_as_mainfile(filepath=D + "heavy_rigged.blend"); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); arm.select_set(True); bpy.ops.export_scene.gltf(filepath=D + "heavy.glb", use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True)
    for t in arm.animation_data.nla_tracks: t.mute = True
st = [int(a[7:]) for a in sys.argv if a.startswith("--film=")]
if st:
    c = stage(480 if st[0] > 1 else 720); sc.eevee.taa_render_samples = 8; os.makedirs(D + "film", exist_ok=True); aim(c, (-2.8, -6.4, 2.3), (.05, -.1, 1.05)); c.data.lens = 58
    for nme, (length, ch, loop) in C.items():
        play(nme)
        for fr in range(0, length + 1, st[0]): sc.frame_set(fr); sc.render.filepath = f"{D}film/{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
