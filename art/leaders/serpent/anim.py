"""Clips for the rigged serpent: pose tables (clips.py) -> baked bone keys, checks, film, GLB.
Places and directions of hands and weapons are given in rig units in the CHEST's own rest frame, so the arms ride on the swaying trunk."""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)) + "/"; D = os.environ["LEADER_OUT"] + "/"; V = Vector; BODY = "body_fast.blend" if "--fast" in sys.argv else "body.blend"
exec(open(H + "../stage.py").read().split("if __name__")[0]); exec(open(H + "skeleton.py").read())
ORG = np.array(ORG_); G = lambda p: V((np.asarray(p, float) - ORG) * .01); mm = lambda p: V(p) * .01
JK = J; J = {k: (G(a), G(b)) for k, (a, b) in J.items()}; names = list(J)
sc.render.fps = 30; arm = bpy.data.objects["rig"]; o = bpy.data.objects["serpent"]; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
rot = lambda a, ax: Matrix.Rotation(math.radians(a), 3, ax)
def E(p, y=0, r=0): return rot(y, "Z") @ rot(p, "X") @ rot(r, "Y")   # pitch forward, yaw to his left, roll
def frame(a, b): a = a.normalized(); b = (b - a * b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()
ln = lambda k: (J[k][1] - J[k][0]).length
turn = lambda par, b, new: ((par @ (J[b][1] - J[b][0])).rotation_difference(new).to_matrix() @ par)
# weapon bone, hand, fore, upper, rest direction, rest edge, elbow hint in the chest frame
ARMS = {"1": ("glaive", "handR", "farmR", "uarmR", (-.483, -.873, -.064), (0, 0, -1), (-.5, .7, -.5)), "2": ("swordL", "handL", "farmL", "uarmL", (-.24, -.97, .02), (0, 0, -1), (.8, .5, .1)), "3": ("swordR", "larm3R", "larm2R", "larm1R", (.26, -.68, .69), (0, -.7, -.7), (-.3, .9, -.35))}
WR = {}
def limb(root, tgt, l1, l2, hint):
    d = tgt - root; L = min(max(d.length, abs(l1 - l2) + .01), (l1 + l2) * .995); u = d.normalized(); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0)); q = (hint - u * hint.dot(u)).normalized()
    return root + u * a + q * h, root + u * L
turn_to = lambda a, b: a.normalized().rotation_difference(b.normalized()).to_matrix()
def share_twist(M, f, h, tag):
    """Half of the hand's turn about the forearm goes to the forearm; notes twist and bend of the wrist."""
    ax = (J[f][1] - J[f][0]).normalized(); q = (M[f][0].transposed() @ M[h][0]).to_quaternion(); q = q if q.w >= 0 else -q; tw = 2 * math.atan2(V((q.x, q.y, q.z)).dot(ax), q.w); sw = (Quaternion(ax, tw).inverted() @ q).angle if True else 0
    M[f] = (M[f][0] @ Matrix.Rotation(tw * .5, 3, ax), M[f][1]); w = WR.setdefault(tag, [0, 0, 0]); b_ = math.degrees(min(sw, 2 * math.pi - sw)); w[0] = max(w[0], abs(math.degrees(tw)))
    if b_ > w[1]: w[1], w[2] = b_, FR[0]
def solve(P):
    M = {}; at = lambda b, x: M[b][1] + M[b][0] @ (x - J[b][0]); e = lambda k, s=1: E(*[a * s for a in P[k]])
    M["root"] = (E(0, P["cy"][0]), J["root"][0] + mm(P["p"])); ar, az, ti, ph = P["cw"]
    for i in range(8):
        th = math.radians(45 * i); f = 2 * th - math.radians(ph); s = math.sin(f); u = V((math.cos(th), math.sin(th), 0)); tn = V((-u.y, u.x, 0)); b = f"ring{i}"
        M[b] = (M["root"][0] @ Matrix.Rotation(math.radians(ti * s), 3, tn), at("root", J[b][0] + mm(u * ar * s) + mm((0, 0, az * (.5 - .5 * math.cos(f))))))
    for i, par in ((1, "root"), (2, "tail1"), (3, "tail2")): M[f"tail{i}"] = (M[par][0] @ E(0, P["tl"][i - 1]), at(par, J[f"tail{i}"][0]))
    par = "root"
    for i in range(5): b = f"trunk{i + 1}"; M[b] = (M[par][0] @ E(P["tp"][i], P["ty"][0] / 5, P["tr"][i]), at(par, J[b][0])); par = b
    for b, par, k in (("pelvis", "trunk5", "pr"), ("spine", "pelvis", "sr"), ("chest", "spine", "cr")): M[b] = (M[par][0] @ e(k), at(par, J[b][0]))
    c = M["chest"][0]; yaw = math.degrees(math.atan2(c.col[0].y, c.col[0].x)); level = E(0, yaw)
    lv = lambda k: c.to_quaternion().slerp(level.to_quaternion(), k * P["lv"][0]).to_matrix()
    M["neck"] = (lv(.45) @ e("hr", .4), at("chest", J["neck"][0])); M["head"] = (lv(1) @ e("hr"), at("neck", J["head"][0]))
    for k, (wp, ha, fo, up, S0, B0, hint) in ARMS.items():
        g = at("chest", G(P["g" + k])); sh = at("chest", J[up][0]); sd = (c @ V(P["s" + k])).normalized(); reach = (ln(up) + ln(fo)) * .99; hv = c @ V(P.get("e" + k) or hint); R = turn_to(c @ V(S0), sd) @ c
        for _ in range(6):                                  # the hand keeps its rest grip on the weapon: smallest turn from the forearm that brings the blade to its direction
            wr = g + R @ (J[ha][0] - J[wp][0]); far = (wr - sh).length - reach
            if far > 0: wr = sh + (wr - sh).normalized() * reach
            el, wr = limb(sh, wr, ln(up), ln(fo), hv); U = turn(c, up, el - sh); Fo = turn(U, fo, wr - el); R = turn_to(Fo @ V(S0), sd) @ Fo
        if far > 0: OV[k] = max(OV.get(k, 0), far)
        M[up] = (U, sh); M[fo] = (Fo, el); M[ha] = (R, wr); share_twist(M, fo, ha, k); M[wp] = (R, at(ha, J[wp][0]))
    sh = at("chest", J["larm1L"][0]); el, wr = limb(sh, at("chest", G(P["h4"])), ln("larm1L"), ln("larm2L"), c @ V((.35, .9, -.3))); M["larm1L"] = (turn(c, "larm1L", el - sh), sh); M["larm2L"] = (turn(M["larm1L"][0], "larm2L", wr - el), el); M["larm3L"] = (M["larm2L"][0] @ e("hh"), wr)
    for s in "RL": M["pad" + s] = (c.to_quaternion().slerp(M["uarm" + s][0].to_quaternion(), .35).to_matrix(), at("chest", J["pad" + s][0]))
    for s, k in ((("R", 1)), ("L", -1)):
        fl, sw, cu = P["w" + s]; Y = lambda a: rot(a, "Y"); Zr = lambda a: rot(a, "Z")
        r1 = c @ Zr(-k * sw) @ Y(k * fl); M["wing1" + s] = (r1, at("chest", J["wing1" + s][0])); r2 = r1 @ Zr(-k * cu * .5) @ Y(-k * cu * .8); M["wing2" + s] = (r2, at("wing1" + s, J["wing2" + s][0])); M["wing3" + s] = (r2 @ Zr(-k * cu * .25) @ Y(-k * cu * .3), at("wing2" + s, J["wing3" + s][0])); M["wingf" + s] = (r1 @ Zr(-k * cu * .5) @ Y(-k * cu * .35), at("wing1" + s, J["wingf" + s][0]))
    a = P["hs"]; hd = M["head"][0].to_quaternion()
    for s, y in (("M", 0), ("L", 1), ("R", -1)): M[f"hair{s}1"] = (hd.slerp(c.to_quaternion(), .3).to_matrix() @ E(a[0] * .5, 0, a[1] * .5), at("head", J[f"hair{s}1"][0])); M[f"hair{s}2"] = (M[f"hair{s}1"][0] @ E(a[0], 0, a[1]), at(f"hair{s}1", J[f"hair{s}2"][0]))
    pv = M["pelvis"][0]; lvp = pv.to_quaternion().slerp(E(0, math.degrees(math.atan2(pv.col[0].y, pv.col[0].x))).to_quaternion(), P["ch"][0]).to_matrix(); q = P["cl"]           # cloth hangs level, swings by cl
    M["cloth1"] = (lvp @ E(q[0], 0, q[1] * .5), at("pelvis", J["cloth1"][0])); M["cloth2"] = (lvp @ E(q[0] + q[2] * .5, 0, q[1]), at("cloth1", J["cloth2"][0])); M["cloth3"] = (lvp @ E(q[0] + q[2], 0, q[1] * 1.5), at("cloth2", J["cloth3"][0]))
    return M
def curve(keys, t, loop, L):
    if callable(keys): return tuple(keys(t / L))
    T = np.array([k[0] for k in keys], float); Y = np.array([k[1] for k in keys], float)
    if len(T) == 1: return Y[0]
    h = np.diff(T)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y); hm = lambda a, b: np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
    if len(T) > 2: m[1:-1] = hm(d[:-1], d[1:])
    if loop and len(T) > 2: m[0] = m[-1] = hm(d[-1], d[0])
    i = min(max(np.searchsorted(T, t, "right") - 1, 0), len(T) - 2); H = h[i, 0]; x = min(max((t - T[i]) / H, 0), 1)
    return Y[i] * (2 * x**3 - 3 * x**2 + 1) + m[i] * H * (x**3 - 2 * x**2 + x) + Y[i + 1] * (3 * x**2 - 2 * x**3) + m[i + 1] * H * (x**3 - x**2)
Z3 = (0, 0, 0); BASE = dict(p=Z3, cy=(0,), cw=(0, 0, 0, 0), tl=Z3, tp=(0,) * 5, tr=(0,) * 5, ty=(0,), pr=Z3, sr=Z3, cr=Z3, hr=Z3, lv=(0,), h4=JK["larm3L"][0], hh=Z3, wR=Z3, wL=Z3, hs=(0, 0), cl=Z3, ch=(0,))
for k, a in ARMS.items(): BASE["g" + k] = JK[a[0]][0]; BASE["s" + k] = a[4]
OPT = {"e1", "e2", "e3"}; exec(open(H + "clips.py").read()); only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]; C = {k: v for k, v in CLIPS.items() if not only or k in only[0]}
arm.animation_data_create()
for nme, (length, ch, loop) in C.items():
    bad = set(ch) - set(BASE) - OPT; assert not bad, bad; a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}; WR, OV = {}, {}; first = None; FR = [0]
    for fr in range(length + 1):
        FR[0] = fr; M = solve({k: tuple(curve(ch[k], fr, loop, length)) if k in ch else BASE[k] for k in set(BASE) | (OPT & set(ch))}); pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h) in M.items()}
        if fr == 0: first = pose
        for b in names:
            pb = arm.pose.bones[b]; p = PAR[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.keyframe_insert("location", frame=fr); pb.keyframe_insert("rotation_quaternion", frame=fr)
    if nme == "die_1": r_, h_ = M["chest"]; nz = r_.transposed() @ V((0, 0, 1)); print("PART floor seen from the lying chest: normal", [round(x, 3) for x in nz], "const mm", round(((nz.dot(J["chest"][0]) - h_.z) + nz.dot(V(ORG) * .01)) * 100, 1))
    seam = max(max(abs(first[b][i][j] - pose[b][i][j]) for i in range(3) for j in range(4)) for b in names)
    print("PART", nme, "first/last pose differ by", round(seam, 4), "| wrist twist, bend (at frame)", {k: [round(x) for x in w] for k, w in WR.items()}, "| hand out of reach mm", {k: round(x * 100) for k, x in OV.items()})
    a.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = nme; t.strips.new(nme, 0, a); t.mute = True; arm.animation_data.action = None
def play(nme): a = bpy.data.actions[nme]; arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]
# ---------- checks
n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); W = np.zeros((n, len(names))); gi = {g.index: names.index(g.name) for g in o.vertex_groups}
for x in o.data.vertices:
    for g in x.groups: W[x.index, gi[g.group]] = g.weight
own = W.argmax(1); I = names.index; e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); rl = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); ok = rl > .008; F_ = np.array([p.vertices[:] for p in o.data.polygons]); fo = own[F_[:, 0]]
WPN = {"glaive": ("handR", "farmR"), "swordL": ("handL", "farmL"), "swordR": ("larm3R", "larm2R")}; is_w = np.isin(own, [I(b) for b in WPN]); is_g = np.isin(own, [i for i, b in enumerate(names) if b.startswith("wing")])
def hits(q):
    """Which other parts the weapons cut: their own long edges cast against everything else."""
    out = {}
    for w, mine in WPN.items():
        k = own == I(w); skip = [I(w)] + [I(b) for b in mine]; f = F_[~np.isin(fo, skip)]; tr = BVHTree.FromPolygons(q.tolist(), f.tolist()); ow = fo[~np.isin(fo, skip)]; es = e[k[e[:, 0]] & k[e[:, 1]]]
        for a, b in es[::2]:
            p, d = V(q[a]), V(q[b] - q[a]); L = d.length
            if L < 1e-5: continue
            h = tr.ray_cast(p, d / L, L)
            if h[0] is not None: out[(w, names[ow[h[2]]])] = out.get((w, names[ow[h[2]]]), 0) + 1
    return out
for nme, (length, ch, loop) in C.items():
    play(nme); lb, lw, lg, worst, cut, under = [], [], [], {}, {}, {}
    for fr in range(0, length + 1, 3):
        sc.frame_set(fr); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = np.empty(n * 3); ev.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); lb.append(q[~is_w & ~is_g, 2].min()); lw.append(q[is_w, 2].min()); lg.append(q[is_g, 2].min())
        u_ = np.nonzero(q[:, 2] < -.01)[0]
        for k in np.unique(own[u_]): under.setdefault(names[k], []).append((round(q[u_][own[u_] == k, 2].min() * 100, 1), fr))
        s = np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1) / np.maximum(rl, 1e-6)
        for i in np.nonzero(ok & (s > 2.2))[0]: k = tuple(sorted((names[own[e[i, 0]]], names[own[e[i, 1]]]))); w = worst.setdefault(k, [0, 0]); w[0] += 1; w[1] = max(w[1], round(float(s[i]), 1))
        for k, x in hits(q).items(): cut.setdefault(k, []).append((fr, x))
    f = lambda a: [int(round(x * 100)) for x in a]
    print("PART", nme, "lowest mm: body", f(lb), "weapons", f(lw), "wings", f(lg)); print("PART   under the floor (mm, frame):", {k: (min(x), len(x)) for k, x in under.items()}); print("PART   stretched >2.2x (count, worst):", sorted(worst.items(), key=lambda a: -a[1][0])[:8]); print("PART   weapon cuts [(frame, edges)]:", {"/".join(k): x for k, x in cut.items() if max(a[1] for a in x) > 1})
if "--glb" in sys.argv:
    for t in arm.animation_data.nla_tracks: t.mute = False
    arm.animation_data.action = None; bpy.ops.wm.save_as_mainfile(filepath=D + "serpent_rigged.blend"); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); arm.select_set(True); bpy.ops.export_scene.gltf(filepath=D + "serpent.glb", use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True)
    for t in arm.animation_data.nla_tracks: t.mute = True
st = [int(a[7:]) for a in sys.argv if a.startswith("--film=")]; cam = [a[6:] for a in sys.argv if a.startswith("--cam=")]; cam = cam[0] if cam else "three"
if st:
    c = stage(600 if st[0] > 1 else 720); sc.eevee.taa_render_samples = 8; od = D + ("film/" if cam == "three" else f"film_{cam}/"); os.makedirs(od, exist_ok=True); [os.remove(od + f) for f in os.listdir(od) if any(f.startswith(k + "_") for k in C)]
    eye = dict(three=(-3.6, -6.6, 2.5), front=(0, -7.6, 1.9), side=(7.2, -1.0, 1.8), back=(3.4, 6.6, 2.6), left=(4.2, -6.0, 2.2))[cam]; aim(c, eye, (0, -.12, .98)); c.data.lens = 92
    for nme, (length, ch, loop) in C.items():
        play(nme)
        if nme == "die_1": aim(c, tuple(x * 1.12 for x in eye), (0, -.35, .75))
        else: aim(c, eye, (0, -.12, .98))
        for fr in range(0, length + 1, st[0]): sc.frame_set(fr); sc.render.filepath = f"{od}{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
sl = [a[9:] for a in sys.argv if a.startswith("--stills=")]     # --stills=die_1:100,melee_1:14 [--at=x,y,z --dist=3]: one frame from six sides -> r/st_<clip>_<frame>_<side>.png
if sl:
    c = globals().get("c") if st else stage(560); sc.render.resolution_x = sc.render.resolution_y = 560; g = lambda k, d: next((a[len(k):] for a in sys.argv if a.startswith(k)), d); at_ = V([float(x) for x in g("--at=", "0,-.1,.95").split(",")]); di = float(g("--dist=", "6")); c.data.lens = 60
    for it in sl[0].split(","):
        nme, fr = it.split(":"); play(nme); sc.frame_set(int(fr))
        for nm_, d in dict(front=(0, -1, .12), right=(-1, -.15, .12), left=(1, -.15, .12), back=(.15, 1, .25), top=(0, -.25, 1), q=(-.6, -.8, .55)).items(): aim(c, at_ + V(d).normalized() * di, at_); sc.render.filepath = f"{D}r/st_{nme}_{int(fr):03d}_{nm_}.png"; bpy.ops.render.render(write_still=True)
