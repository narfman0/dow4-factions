"""Clips of the Rotting Belfry. Poses are places in the world for every bone; pieces that fall are left to Blender's rigid bodies."""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)) + "/"; D = os.environ["LEADER_OUT"] + "/"; V = Vector; BODY = "body_fast.blend" if "--fast" in sys.argv else "body.blend"
if os.path.exists(D + "clip_body.txt"): BODY = open(D + "clip_body.txt").read().strip()
exec(open(H + "../stage.py").read()); S = {}; exec(open(H + "skeleton.py").read(), S); exec(open(H + "clips.py").read())
OFF = -V(S["ORG_RIG"]); J = {k: V(a) + OFF for k, (a, b) in S["J"].items()}; names = list(J); PAR = S["PAR"]; BELLS = S["BELLS"]; LOW, HIGH = S["LOW"], S["HIGH"]; sc.render.fps = 30; N_ST = S["LEVELS"] - 1
arm = next(o for o in sc.objects if o.type == "ARMATURE"); body = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
rot = lambda d, ax: Matrix.Rotation(math.radians(d), 3, ax); I3 = Matrix.Identity(3); ease = lambda x: (lambda t: t * t * (3 - 2 * t))(min(max(x, 0), 1)); sn = lambda fr, period, ph=0.: math.sin(2 * math.pi * (fr / period + ph))
def still(): return {b: [I3.copy(), J[b].copy(), 1.0] for b in names}
def ring(M, k, swing, tip, clap, side=0.):
    """bell k: its chain leans by `swing` degrees, the bell by `tip` more, the clapper by `clap` against the bell"""
    a = rot(swing, "Y") @ rot(side, "X"); h = J["hang" + k]; M["hang" + k][0] = a; top = h + a @ (J["bell" + k] - h); b = a @ rot(tip, "Y"); M["bell" + k][:2] = [b, top]; M["clap" + k][:2] = [b @ rot(clap, "Y"), top + b @ (J["clap" + k] - J["bell" + k])]; M["str" + k][1] = J["str" + k] + (top - J["bell" + k])
def shower(M, fr, every, hide=False):
    for k, ph in (("drop1", 0), ("drop2", .5)):
        t = ((fr / every + ph) % 1) * every / 32; M[k][1] = J[k] - V((0, 0, .88 * min(t, 1) ** 2)); M[k][2] = .02 if hide or t >= .98 or t < .03 else 1.0
def level(M, f): M["water"][1] = J["water"] + V((0, 0, (HIGH - LOW) * f)); M["glow"][1] = J["glow"] + V((0, 0, (HIGH - LOW) * f - .012 + .076 * f))
def idle(fr, L):
    M = still(); level(M, 0); ring(M, "A", 2.0 * sn(fr, 120), .8 * sn(fr, 120, -.1), -3 * sn(fr, 120, -.2), 1.2 * sn(fr, 240)); ring(M, "B", 3.2 * sn(fr, 80, .2), 1.2 * sn(fr, 80, .1), -5 * sn(fr, 80)); ring(M, "C", 4.0 * sn(fr, 60, .5), 2 * sn(fr, 60, .4), -6 * sn(fr, 60, .3)); shower(M, fr, 60)
    for b, a in (("water", 9), ("glow", -13)): M[b][0] = rot(a * sn(fr, 240), "Z")
    return M
def toll(fr, L):
    M = still(); level(M, 1); sway = .7 * sn(fr, 96); base = J["st0"]
    ring(M, "A", 17 * sn(fr, 96), 20 * sn(fr, 96, -.03), -34 * sn(fr, 96, -.16)); ring(M, "B", 20 * sn(fr, 48, .2), 24 * sn(fr, 48, .17), -38 * sn(fr, 48, .04)); ring(M, "C", 22 * sn(fr, 48, .6), 26 * sn(fr, 48, .57), -40 * sn(fr, 48, .44)); shower(M, fr, 32)
    for k in "ABC": M["str" + k][2] = .35
    for b in ["st%d" % i for i in range(N_ST)] + ["roof"] + [x + k for x in ("hang", "bell", "clap") for k in "ABC"]:      # the whole tower gives a little, more towards its head
        r = rot(sway * min(1, .25 + M[b][1].z / 2.2), "Y"); M[b][1] = base + r @ (M[b][1] - base); M[b][0] = r @ M[b][0]
    for b in ("water", "glow"): M[b][0] = rot(3 * sn(fr, 48), "Z")
    return M
def build(fr, L):
    x = fr / L; M = still(); level(M, 0); M["rim"][1] = J["rim"] - V((0, 0, .11 * (1 - ease(x / .14))))
    def grow(b, t0, d, lean=0., drop=0.):
        t = (x - t0) / d; e = ease(t); o = 1 + .10 * math.sin(math.pi * min(max((t - .55) / .45, 0), 1)); M[b][2] = max(.02, e * o); M[b][0] = rot(lean * (1 - ease(t * 1.1)), "Y") @ rot(-lean * .7 * (1 - e), "X") @ M[b][0]; M[b][1] = M[b][1] + V((0, 0, drop * (1 - e)))
    for i in range(N_ST): grow("st%d" % i, .10 + .105 * i, .13, (-26, 22, -20, 24, -18, 20)[i], -.02)
    grow("propB", .32, .10, 30); grow("propA", .43, .10, 30); grow("roof", .74, .11, 25, .15); grow("stay", .93, .06)
    for k, t0 in (("C", .55), ("B", .70), ("A", .85)):
        a = 14 * (1 - ease((x - t0) / .16)) * math.sin((x - t0) * 90); ring(M, k, a, a * .6, -a); [grow(q + k, t0, .07) for q in ("hang", "bell", "clap")]; M["str" + k][2] = max(.02, ease((x - .965) / .035))
    for b, d in (("water", .09), ("glow", .09)): M[b][1] = M[b][1] - V((0, 0, d * (1 - ease((x - .90) / .10))))
    shower(M, 0, 60, x < .999); return M
def fill(fr, L): M = still(); level(M, fr / L); return M


def fall(L):
    """The tower leans further over the pit and lets go from the top; the lowest storey stays as a stump. -> poses per frame"""
    P = []; W = {}
    for o in body:
        gi = {g.index: g.name for g in o.vertex_groups}
        for v in o.data.vertices: W.setdefault(gi[max(v.groups, key=lambda g: g.weight).group], []).append(o.matrix_world @ v.co)
    go = {"roof": 9, "bellA": 8, "st5": 11, "bellB": 13, "st4": 14, "st3": 18, "bellC": 15, "st2": 23, "stay": 9, "propA": 20, "propB": 25, "st1": 30, "st0": 999}; last = {}
    bpy.ops.rigidbody.world_add(); rw = sc.rigidbody_world; rw.substeps_per_frame = 40; rw.solver_iterations = 40; sc.gravity = (0, 0, -2.4); rw.point_cache.frame_start, rw.point_cache.frame_end = 0, L; hull = {}
    def solid(name, co, faces=None, kind="ACTIVE", shape="CONVEX_HULL", mass=1., shrink=1.):
        me = bpy.data.meshes.new(name); bm = bmesh.new(); c = sum(co, V()) / len(co)
        if faces is None: [bm.verts.new((p - c) * shrink) for p in co]; bmesh.ops.convex_hull(bm, input=bm.verts[:]); [bm.verts.remove(v) for v in [v for v in bm.verts if not v.link_faces]]; bm.to_mesh(me)
        else: me.from_pydata([tuple(p - c) for p in co], [], faces)
        bm.free(); o = bpy.data.objects.new("rb_" + name, me); o.location = c; sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); r = o.rigid_body; r.collision_shape = shape; r.mass = mass; r.friction = .75; r.restitution = .12; r.use_margin = True; r.collision_margin = .004; r.linear_damping = .06; r.angular_damping = .7 if name == "roof" else .3; o.hide_render = True
        mine = list(go).index(name) if name in go else None; r.collision_collections = [mine is None or i == mine for i in range(20)]; return o, c      # pieces overlap from the start: each meets only floor and rim
    q = 6.; solid("floor", [V((-q, -q, -.5)), V((q, -q, -.5)), V((q, q, -.5)), V((-q, q, -.5)), V((-q, -q, 0)), V((q, -q, 0)), V((q, q, 0)), V((-q, q, 0))], None, "PASSIVE", "BOX")
    n = 20; Rp = S["PIT_R"]; co = [V((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) + OFF for r, z in ((Rp - .04, 0), (Rp - .02, .14), (Rp + .09, .14), (Rp + .12, 0)) for i in range(n)]; solid("rim", co, [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(3) for i in range(n)], "PASSIVE", "MESH")
    base = J["st0"] + V((-.2, 0, 0)); lean = lambda b, fr: rot((0 if b == "st0" else 1.) * 7.5 * (min(fr, go[b]) / 14) ** 1.7 * (.45 if b == "st1" else 1), "Y") @ rot((min(fr, go[b]) / 14) ** 2 * (1.5 if b != "st0" else 0), "X")
    for b in go:
        pts = W[b] + (W.get("clap" + b[-1], []) if b.startswith("bell") else []); o, c = solid(b, pts, None, "ACTIVE", "CONVEX_HULL", 6. if b == "bellA" else 3. if b.startswith("bell") else 2., .86 if b.startswith("st") or b == "roof" else .94); hull[b] = (o, c); o.rotation_mode = "QUATERNION"
        for fr in range(0, min(go[b], L) + 1): r = lean(b, fr); o.location = base + r @ (c - base); o.rotation_quaternion = r.to_quaternion(); o.keyframe_insert("location", frame=fr); o.keyframe_insert("rotation_quaternion", frame=fr)
        o.rigid_body.kinematic = True; o.rigid_body.keyframe_insert("kinematic", frame=0)
        if go[b] < L: o.rigid_body.kinematic = False; o.rigid_body.keyframe_insert("kinematic", frame=go[b])
    for fr in range(L + 1):
        sc.frame_set(fr); M = still(); level(M, 0)
        for b, (o, c) in hull.items():
            m = o.matrix_world.copy(); r = m.to_3x3().normalized(); M[b][:2] = [r, m.translation + r @ (J[b] - c)]
            if b.startswith("bell"): k = b[-1]; M["clap" + k][:2] = [r, M[b][1] + r @ (J["clap" + k] - J[b])]; M["hang" + k][1] = M[b][1] + r @ (J["hang" + k] - J[b]); M["hang" + k][0] = r; M["hang" + k][2] = max(.02, 1 - ease((fr - go[b]) / 5)); M["str" + k][2] = max(.02, 1 - ease(fr / 8)); M["str" + k][1] = J["str" + k] + (M[b][1] - J[b])
        s = ease((fr - 30) / 12) * (1 - ease((fr - 46) / 34)); M["water"][1] = J["water"] + V((0, 0, .055 * s - .10 * ease((fr - 70) / 90))); M["glow"][1] = J["glow"] + V((0, 0, -.012 + .11 * s - .14 * ease((fr - 60) / 80))); shower(M, 0, 60, True); P.append(M)
    for o, c in hull.values(): bpy.data.objects.remove(o)
    for n in ("rb_floor", "rb_rim"): bpy.data.objects.remove(bpy.data.objects[n])
    bpy.ops.rigidbody.world_remove(); return P


only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]; C = {k: v for k, v in CLIPS.items() if not only or k in only[0]}; arm.animation_data_create()
for nme, L in C.items():
    PO = fall(L) if nme == "die_1" else [{"idle_1": idle, "idle_toll": toll, "build_1": build, "fill_1": fill}[nme](fr, L) for fr in range(L + 1)]
    a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}
    for fr, M in enumerate(PO):
        pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h, s) in M.items()}
        for b in names:
            if nme == "fill_1" and b not in ("water", "glow") and fr: continue
            pb = arm.pose.bones[b]; p = PAR[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); s = M[b][2]; pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.scale = (s, s, s); [pb.keyframe_insert(x, frame=fr) for x in ("location", "rotation_quaternion", "scale")]
    a.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = nme; t.strips.new(nme, 0, a); t.mute = True; arm.animation_data.action = None
    lo = min((M[b][1].z, b, fr) for fr, M in enumerate(PO) for b in M if M[b][2] > .1); print("PART", nme, L, "frames, lowest joint", lo)
def play(nme): a = bpy.data.actions[nme]; arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]
if "--glb" in sys.argv:
    for t in arm.animation_data.nla_tracks: t.mute = False
    arm.animation_data.action = None; sc.frame_set(0)
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.ops.wm.save_as_mainfile(filepath=D + "rotting_belfry_rigged.blend"); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in body]; arm.select_set(True); bpy.ops.export_scene.gltf(filepath=D + "rotting_belfry.glb", use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True)
    for t in arm.animation_data.nla_tracks: t.mute = True
st = [int(a[7:]) for a in sys.argv if a.startswith("--film=")]
if st:
    c = stage(480 if st[0] > 1 else 720, 30); sc.eevee.taa_render_samples = 8; os.makedirs(D + "film", exist_ok=True); aim(c, (-3.6, -8.6, 4.6), (.1, 0, .95)); c.data.lens = 88
    for nme, L in C.items():
        play(nme)
        for fr in range(0, L + 1, st[0] * (3 if L > 100 else 1)): sc.frame_set(fr); sc.render.filepath = f"{D}film/{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
