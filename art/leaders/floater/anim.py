"""Clips for the rigged floater: pose tables (clips.py) + springs for everything that hangs -> baked bone keys, checks, film, GLB. Units: rig units x .015."""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
H = os.path.dirname(os.path.abspath(__file__)) + "/"; D = os.environ["LEADER_OUT"] + "/"; BODY = "body_fast.blend" if "--fast" in sys.argv else "body.blend"; src = open(H + "../stage.py").read(); exec(src.split("if __name__")[0]); exec(open(H + "skeleton.py").read())
ORG = np.array([3., 2., -69.5]); K = .015; G = lambda p: V((np.asarray(p, float) - ORG) * K)
J = {k: (G(a), G(b)) for k, (a, b) in J.items()}; S0 = V(S0).normalized(); B0 = V(B0); names = list(J); G0 = J["weapon"][0]
sc.render.fps = 30; arm = bpy.data.objects["rig"]; o = bpy.data.objects["floater"]; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
def E(p, y=0, r=0): return Matrix.Rotation(math.radians(y), 3, "Z") @ Matrix.Rotation(math.radians(p), 3, "X") @ Matrix.Rotation(math.radians(r), 3, "Y")   # pitch forward, yaw to his left, roll
def frame(a, b): a = a.normalized(); b = (b - a * b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()
FW0 = frame(S0, B0); I3 = Matrix.Identity(3)
def limb(root, tgt, l1, l2, hint):
    d = tgt - root; L = min(max(d.length, abs(l1 - l2) + .01), (l1 + l2) * .997); u = d.normalized(); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0)); q = (hint - u * hint.dot(u)).normalized()
    return root + u * a + q * h, root + u * L
ln = lambda k: (J[k][1] - J[k][0]).length
turn = lambda par, b, new: ((par @ (J[b][1] - J[b][0])).rotation_difference(new).to_matrix() @ par)
def bend0(s): a, e, w = J["uarm" + s][0], J["farm" + s][0], J["hand" + s][0]; u = (w - a).normalized(); return (e - a) - u * (e - a).dot(u)
HINT = {s: bend0(s) for s in "RL"}; ARM0 = {s: J["hand" + s][0] - J["uarm" + s][0] for s in "RL"}
# springs: chain of bones, spring (rad/s), damping share, how much it hangs straight down instead of following the body, least height of the joints
CH = {"tR": (("tR1", "tR2", "tR3"), 7.5, .55, .45, .2), "tL": (("tL1", "tL2", "tL3"), 7.5, .55, .45, .2), "tB": (("tB1", "tB2", "tB3"), 7.0, .55, .35, .12), "bk": (("bk1", "bk2"), 8, .5, .25, .05), "dr": (("dr1", "dr2"), 8, .5, .55, .13), "sc": (("scarf",), 10, .5, .3, .05), "bR": (("bootR",), 16, .7, .1, .16), "bL": (("bootL",), 18, .7, 0, .1),
      **{b: ((b,), 9, .35, .8, .08) for b in ("ceB", "ceR1", "ceR2", "ceR3", "ceL1", "ceL2")}, **{f"w{k}{s}": ((f"wing{k}{s}",), w, .6, 0, .05) for s in "RL" for k, w in (("2", 15), ("3", 13), ("t", 18))}}
def solve(P):
    M = {}; at = lambda b, x: M[b][1] + M[b][0] @ (x - J[b][0]); e = lambda k, s=1: E(*[a * s for a in P[k]])
    rp = e("pr"); M["pelvis"] = (rp, J["pelvis"][0] + V(P["p"]))
    for b, par, k, s in (("spine", "pelvis", "sr", 1), ("chest", "spine", "cr", 1), ("neck", "chest", "hr", .4), ("head", "neck", "hr", .6)): M[b] = (M[par][0] @ e(k, s), at(par, J[b][0]))
    c = M["chest"][0]; Rw = frame(V(P["s"]), V(P["b"])) @ FW0.transposed()
    for s, k in (("R", "ad"), ("L", "ld")):
        d = V(P[k][:3]).normalized(); sh = at("chest", J["uarm" + s][0]); rest = (c @ ARM0[s]).normalized(); sh = sh + (d - rest) * .05          # the shoulder slides a little with the arm
        el, wr = limb(sh, sh + d * P[k][3] * K, ln("uarm" + s), ln("farm" + s), c @ HINT[s]); M["uarm" + s] = (turn(c, "uarm" + s, el - sh), sh)
        if s == "R": M["farmR"] = (turn(Rw, "farmR", wr - el), el); M["uarmR"] = (turn(c.to_quaternion().slerp(M["farmR"][0].to_quaternion(), .5).to_matrix(), "uarmR", el - sh), sh); M["handR"] = (Rw, wr); M["weapon"] = (Rw, wr + Rw @ (G0 - J["handR"][0]))
        else: tw = Matrix.Rotation(math.radians(P["tw"][0]), 3, (wr - el).normalized()); M["farmL"] = (tw @ turn(M["uarmL"][0], "farmL", wr - el), el); M["handL"] = (M["farmL"][0] @ e("hh"), wr); M["gun"] = (M["handL"][0], at("handL", J["gun"][0]))
        M["pad" + s] = (c.to_quaternion().slerp(M["uarm" + s][0].to_quaternion(), .55 if s == "R" else .92 - .4 * min(1, rest.angle(d) / 1.4)).to_matrix(), at("chest", J["pad" + s][0]) + (d - rest) * .035)
    for s, k in (("R", 1), ("L", -1)):
        up, sw, wp = P["w" + s]; M["wing1" + s] = (c @ E(wp) @ Matrix.Rotation(math.radians(-k * sw), 3, "Z") @ Matrix.Rotation(math.radians(k * up), 3, "Y"), at("chest", J["wing1" + s][0]))
    return M
def springs(Ms, winds, loop):
    """Everything that hangs: joints as weights on springs around the place the body wants them, floor below. Loops run four times, the last is kept."""
    n = len(Ms) - (1 if loop else 0); X, U = {}, {}; out = [None] * len(Ms); H = 8; dt = 1 / 30 / H; seq = [i % n for i in range(4 * n)] if loop else [0] * 45 + list(range(n)); keep = 3 * n if loop else 45; prev = None
    for t, fi in enumerate(seq + ([0] if loop else [])):
        cur = Ms[fi]; prev = prev or cur; fr = None
        for h in range(1, H + 1):
            a = h / H; fr = {}
            blend = {b: ((prev[b][0].to_quaternion().slerp(cur[b][0].to_quaternion(), a)).to_matrix(), prev[b][1].lerp(cur[b][1], a)) for b in {PAR[c[0][0]] for c in CH.values()} if b in cur}; fr.update(blend)
            for nm, (bs, w, z_, hang, low) in CH.items():
                par = PAR[bs[0]]; Rp, hp = fr[par]; q = Rp.to_quaternion(); fw = q @ V((0, -1, 0)); fw.z = 0
                if fw.length < .25: fw = q @ V((0, 0, 1)); fw.z = 0; fw *= (1 if (q @ V((0, -1, 0))).z < 0 else -1)
                yq = V((0, -1, 0)).rotation_difference(fw.normalized()) if fw.length > 1e-3 else q; R_ = q.slerp(yq, hang).to_matrix(); root = hp + Rp @ (J[bs[0]][0] - J[par][0]); wnd = V((0, 1, 0)) * winds[fi]
                for i, b in enumerate(bs):
                    T = root + R_ @ (J[b][1] - J[b][0]); key = b; om = w * (1 - .12 * i); tip = V((0, .05 * (i + 1), 0)) * winds[fi]
                    if key not in X: X[key], U[key] = T.copy(), V((0, 0, 0))
                    f = (T + tip * (1 if not b.startswith("wing") else .3) - X[key]) * om * om - U[key] * 2 * z_ * om; U[key] = U[key] + f * dt; x = X[key] + U[key] * dt; fl = max(low, 0)
                    d = x - root; x = root + d.normalized() * ln(b)
                    if x.z < fl:                               # on the floor: slide outwards at floor height, keeping the length
                        z = fl - root.z; r = math.sqrt(max(ln(b) ** 2 - z * z, 1e-6)); hv = V((x.x - root.x, x.y - root.y, 0)); hv = hv if hv.length > 1e-4 else V((0, 1, 0)); x = root + hv.normalized() * r + V((0, 0, z if ln(b) > abs(z) else -ln(b))); U[key].z = 0; U[key] *= .97
                    U[key] = U[key].lerp((x - X[key]) / dt, .5); X[key] = x
                    Rb = turn(R_ if i == 0 else fr[bs[i - 1]][0], b, x - root); fr[b] = (Rb, root.copy()); R_ = Rb.to_quaternion().slerp(R_.to_quaternion(), .5).to_matrix() if i == 0 else Rb; root = x
        prev = cur
        if t >= keep: out[t - keep] = {b: fr[b] for c in CH.values() for b in c[0]}
    return out
def curve(keys, t, loop):
    T = np.array([k[0] for k in keys], float); Y = np.array([k[1] for k in keys], float)
    if len(T) == 1: return Y[0]
    h = np.diff(T)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y); hm = lambda a, b: np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
    if len(T) > 2: m[1:-1] = hm(d[:-1], d[1:])
    if loop and len(T) > 2: m[0] = m[-1] = hm(d[-1], d[0])
    i = min(max(np.searchsorted(T, t, "right") - 1, 0), len(T) - 2); H = h[i, 0]; x = min(max((t - T[i]) / H, 0), 1)
    return Y[i] * (2 * x**3 - 3 * x**2 + 1) + m[i] * H * (x**3 - 2 * x**2 + x) + Y[i + 1] * (3 * x**2 - 2 * x**3) + m[i + 1] * H * (x**3 - x**2)
exec(open(H + "clips.py").read()); OPT = H + "pole_keys.json"; import json
if os.path.exists(OPT) and ("--opt" not in sys.argv or "--again" in sys.argv):            # scythe keys moved clear of the body by --opt
    for nm_, ch_ in json.load(open(OPT)).items(): CLIPS[nm_][1].update({k: [(t, tuple(x)) for t, x in y] for k, y in ch_.items()})
only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]; C = {k: v for k, v in CLIPS.items() if not only or k in only[0]}
arm.animation_data_create()
for nme, (length, ch, loop) in C.items():
    bad = set(ch) - set(BASE); assert not bad, bad; a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}
    Ps = [{k: tuple(curve(ch[k], fr, loop)) if k in ch else BASE[k] for k in BASE} for fr in range(length + 1)]; Ms = [solve(P) for P in Ps]; Sp = springs(Ms, [P["wind"][0] for P in Ps], loop); st = STILL.get(nme)
    for fr in range(length + 1):
        M = {**Ms[fr], **Sp[fr if st is None else min(fr, st)]}; pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h) in M.items()}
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
own = W.argmax(1); e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); rl = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); ok = rl > .008; ix = lambda f: np.isin(own, [names.index(b) for b in names if f(b)]); wp = ix(lambda b: b == "weapon"); wn = ix(lambda b: b.startswith("wing")); tl = ix(lambda b: b[:2] in ("tR", "tL", "tB")); armr = ix(lambda b: b in ("handR", "farmR", "uarmR", "padR"))
grip = np.linalg.norm(v - np.array(G0), axis=1); ws = np.nonzero(wp & (grip > .16))[0][::3]; bd = np.nonzero(~wp & ~armr)[0]
def posed(): ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = np.empty(n * 3); ev.data.vertices.foreach_get("co", q); return q.reshape(-1, 3)
f3 = lambda a: [int(round(x * 100)) for x in a]
for nme, (length, ch, loop) in C.items():
    play(nme); L = {k: [] for k in ("body", "tendrils", "scythe", "wings")}; worst = {}; under = {}; hit = []; ends = []; speed = []; last = None
    for fr in range(0, length + 1):
        sc.frame_set(fr); q = posed(); speed.append(0 if last is None else np.linalg.norm(q - last, axis=1).max()); last = q
        if fr in (0, length): ends.append(q)
        if fr % 3: continue
        for k, m in (("body", ~wp & ~wn & ~tl), ("tendrils", tl), ("scythe", wp), ("wings", wn)): L[k].append(q[m, 2].min())
        for k in np.unique(own[q[:, 2] < -.02]): z = q[own == k, 2].min(); under[names[k]] = min(under.get(names[k], (0, 0)), (round(float(z), 3), fr))
        s = np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1) / np.maximum(rl, 1e-6)
        for i in np.nonzero(ok & (s > 2.2))[0]: k = tuple(sorted((names[own[e[i, 0]]], names[own[e[i, 1]]]))); worst[k] = worst.get(k, 0) + 1
        kd = KDTree(len(bd)); [kd.insert(q[i], int(i)) for i in bd]; kd.balance(); near = [(d, names[own[i]]) for _, i, d in (kd.find(q[j]) for j in ws)]; nr = [b for d, b in near if d < .035]
        if nr: hit.append((fr, len(nr), max(set(nr), key=nr.count)))
    print("PART", nme, "lowest, cm of a unit:", {k: f3(x) for k, x in L.items()}); print("PART   under the floor", under); print("PART   stretched >2.2x:", sorted(worst.items(), key=lambda a: -a[1])[:8]); print("PART   scythe close to:", hit); print("PART   first to last frame differ by", round(float(np.abs(ends[0] - ends[-1]).max()), 4), "fastest", round(max(speed), 3), "last 12 frames", [round(float(x), 4) for x in speed[-12:]] if not loop else "")
if "--glb" in sys.argv:
    for t in arm.animation_data.nla_tracks: t.mute = False
    arm.animation_data.action = None; bpy.ops.wm.save_as_mainfile(filepath=D + "floater_rigged.blend"); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); arm.select_set(True); bpy.ops.export_scene.gltf(filepath=D + "floater.glb", use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True)
    for t in arm.animation_data.nla_tracks: t.mute = True
st = [int(a[7:]) for a in sys.argv if a.startswith("--film=")]
if st:
    c = stage(480 if st[0] > 1 else 720); sc.eevee.taa_render_samples = 8; os.makedirs(D + "film", exist_ok=True)
    ey, at_ = next((([float(x) for x in a[6:].split(",")][:3], [float(x) for x in a[6:].split(",")][3:]) for a in sys.argv if a.startswith("--eye=")), ((-2.6, -7.6, 2.4), (-.05, -.15, 1.12))); aim(c, ey, at_); c.data.lens = 72
    for nme, (length, ch, loop) in C.items():
        [os.remove(D + "film/" + f) for f in os.listdir(D + "film") if f.startswith(nme + "_")]; play(nme)
        for fr in range(0, length + 1, st[0]): sc.frame_set(fr); sc.render.filepath = f"{D}film/{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
sh_ = [a[8:].split(";") for a in sys.argv if a.startswith("--shots=")]
if sh_:                                                        # close-ups: clip:frame:eye:at:lens;...
    c = stage(700); i = 0
    for q in sh_[0]:
        nme, fr, ey, at_, le = q.split(":"); play(nme); sc.frame_set(int(fr)); aim(c, [float(x) for x in ey.split(",")], [float(x) for x in at_.split(",")]); c.data.lens = float(le); sc.render.filepath = f"{D}r/shot_{i:02d}.png"; bpy.ops.render.render(write_still=True); i += 1

if "--cross" in sys.argv:                                      # real cuts: triangles of the scythe that pass through triangles of the body
    from mathutils.bvhtree import BVHTree
    o.data.calc_loop_triangles(); tr = np.empty(len(o.data.loop_triangles) * 3, int); o.data.loop_triangles.foreach_get("vertices", tr); tr = tr.reshape(-1, 3); a_ = tr[(wp[tr].all(1)) & (grip[tr].min(1) > .14)]; b_ = tr[~wp[tr].any(1) & ~np.isin(own[tr[:, 0]], [names.index(x) for x in ("handR", "farmR")])]; print("PART cross rest", len(BVHTree.FromPolygons(v.tolist(), a_.tolist()).overlap(BVHTree.FromPolygons(v.tolist(), b_.tolist()))))
    for nme, (length, ch, loop) in C.items():
        play(nme); R_ = []
        for fr in range(0, length + 1, 2):
            sc.frame_set(fr); q = posed().tolist(); ov = BVHTree.FromPolygons(q, a_.tolist()).overlap(BVHTree.FromPolygons(q, b_.tolist()))
            if ov: nn = [names[own[b_[j][0]]] for _, j in ov]; R_.append((fr, len(ov), sorted({x: nn.count(x) for x in set(nn)}.items(), key=lambda t: -t[1])[:3]))
        print("PART cross", nme, R_)

if "--opt" in sys.argv:                                        # move the scythe keys until neither haft nor blade passes through him; small changes only
    from mathutils.bvhtree import BVHTree
    o.data.calc_loop_triangles(); tr = np.empty(len(o.data.loop_triangles) * 3, int); o.data.loop_triangles.foreach_get("vertices", tr); tr = tr.reshape(-1, 3); a_ = tr[(wp[tr].all(1)) & (grip[tr].min(1) > .14)]; b_ = tr[~wp[tr].any(1) & ~np.isin(own[tr[:, 0]], [names.index(x) for x in ("handR", "farmR", "uarmR")])].tolist()
    iv = np.unique(a_); mp = np.zeros(n, int); mp[iv] = np.arange(len(iv)); at_ = mp[a_].tolist(); sv = v[iv] - np.array(J["handR"][0]); out_ = json.load(open(OPT)) if os.path.exists(OPT) else {}; rng = np.random.default_rng(3); F0 = (J["handR"][0] - J["farmR"][0]).normalized()
    nz = lambda x: np.asarray(x, float) / np.linalg.norm(x); ang = lambda x, y: math.degrees(math.acos(max(-1, min(1, float(np.dot(nz(x), nz(y)))))))
    def rnd(x, d): ax = nz(rng.normal(size=3)); th = math.radians(rng.normal() * d); return np.array(Matrix.Rotation(th, 3, V(ax)) @ V(x))
    for nme, (length, ch, loop) in C.items():
        if nme not in ("melee_1", "melee_2", "melee_3", "die_1"): continue
        play(nme); BV, SH, Mc = {}, {}, {}
        for fr in range(0, length + 1, 2): sc.frame_set(fr); BV[fr] = BVHTree.FromPolygons(posed().tolist(), b_); Mc[fr] = solve({k: tuple(curve(ch[k], fr, loop)) if k in ch else BASE[k] for k in BASE})
        T = sorted({t for k in ("ad", "s", "b") for t, _ in ch[k]}); key = [[np.array(curve(ch[k], t, loop)) for k in ("ad", "s", "b")] for t in T]; org = [[x.copy() for x in k] for k in key]; stiff = dict(melee_1={16: 1.5, 20: 3, 22: 3}, melee_2={17: 1.5, 19: 3, 22: 3}, melee_3={16: 1.5, 20: 3, 22: 3, 42: 1.5}, die_1={54: 1, 62: 1})[nme]
        def cost_fr(fr, key):
            ks = [[(t, tuple(k[j])) for t, k in zip(T, key)] for j in range(3)]; ad, s_, bl = [curve(k, fr, False) for k in ks]; Rw = frame(V(s_), V(bl)) @ FW0.transposed(); c = Mc[fr]["chest"][0]; d = V(ad[:3]).normalized(); sh = Mc[fr]["chest"][1] + c @ (J["uarmR"][0] - J["chest"][0]); sh = sh + (d - (c @ ARM0["R"]).normalized()) * .05; wr = sh + d * ad[3] * K; q = sv @ np.array(Rw).T + np.array(wr); ov = len(BVHTree.FromPolygons(q.tolist(), at_).overlap(BV[fr])); wb = math.degrees((Rw @ F0).angle(d)); back = max(0, (c @ ARM0["R"]).normalized().angle(d) * 57.3 - 95)
            return (2 + ov / 8 if ov else 0) + max(0, wb - 55) * .08 + max(0, .06 - q[:, 2].min()) * 80 + back * .1, ov
        def cost(key, i):
            lo_, hi_ = T[max(0, i - 1)], T[min(len(T) - 1, i + 1)]; e_ = sum(cost_fr(f, key)[0] for f in BV if lo_ <= f <= hi_); w_ = stiff.get(T[i], .6); return e_ + w_ * .06 * sum(ang(key[i][j][:3], org[i][j][:3]) for j in range(3))
        tot = lambda: sum(cost_fr(f, key)[1] for f in BV); print("PART opt", nme, "before", tot(), flush=True)
        for ps in range(4):
            for i in range(len(T)):
                if T[i] in (0, length) and nme != "die_1" or T[i] == 0: continue
                if nme == "die_1" and T[i] == length: key[i] = [x.copy() for x in key[i - 1]]; continue
                best = cost(key, i)
                for _ in range(70 if ps < 3 else 40):
                    if best < .05: break
                    k2 = list(key); sz = (22, 14, 9, 5)[ps]; k2[i] = [np.append(rnd(key[i][0][:3], sz), key[i][0][3]), rnd(key[i][1], sz), rnd(key[i][2], sz)]; cc = cost(k2, i)
                    if cc < best: best = cc; key = k2
            print("PART opt", nme, "pass", ps, tot(), flush=True)
        out_[nme] = {k: [[t, [round(float(x), 4) for x in kk[j]]] for t, kk in zip(T, key)] for j, k in enumerate(("ad", "s", "b"))}; print("PART opt", nme, "turned by", [(t, [round(ang(a[j][:3], b[j][:3])) for j in range(3)]) for t, a, b in zip(T, key, org)], "left", [(f, cost_fr(f, key)[1]) for f in BV if cost_fr(f, key)[1]])
    json.dump(out_, open(OPT, "w"))
