"""Clips of the Rotting Belfry. Poses are places in the world for every bone (a size may be three numbers, along the bone's own axes); pieces that fall are left to Blender's rigid bodies. (Frame of it: rotting_belfry/anim.py.)"""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)) + "/"; D = os.environ["LEADER_OUT"] + "/"; V = Vector; BODY = "body_fast.blend" if "--fast" in sys.argv else "body.blend"
exec(open(H + "../stage.py").read()); S = {}; exec(open(H + "skeleton.py").read(), S); exec(open(H + "clips.py").read())
J = {k: V(a) for k, (a, b) in S["J"].items()}; names = list(J); PAR = S["PAR"]; MID, CUTS, LOW, HIGH = V((*S["MID"], 0)), S["CUTS"], S["LOW"], S["HIGH"]; BUB = range(len(S["BUB"])); sc.render.fps = 30
arm = next(o for o in sc.objects if o.type == "ARMATURE"); body = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
rot = lambda d, ax: Matrix.Rotation(math.radians(d), 3, ax); I3 = Matrix.Identity(3); ease = lambda x: (lambda t: t * t * (3 - 2 * t))(min(max(x, 0), 1)); sn = lambda fr, period, ph=0.: math.sin(2 * math.pi * (fr / period + ph)); NONE = .02
mid = [math.radians((CUTS[k] + CUTS[(k + 1) % 8] + (360 if CUTS[(k + 1) % 8] < CUTS[k] else 0)) / 2) for k in range(8)]; away = [V((math.cos(a), math.sin(a), 0)) for a in mid]; tilt = lambda k, d: Matrix.Rotation(math.radians(d), 3, V((-math.sin(mid[k]), math.cos(mid[k]), 0)))      # a wedge leans outwards
ON = {"lo0": 0, "lo1": 1, "lo2": 5, "lo3": 6, "fl0": 7, "fl1": 7, "st0": 0, "st1": 6, "st2": 1, "st3": 5, "st4": 3}                     # which wedge a thing stands on
def still(): M = {b: [I3.copy(), J[b].copy(), 1.0] for b in names}; level(M, LOW); [M[b].__setitem__(2, NONE) for b in names if b in ("pud", "splash") or b[:2] == "st"]; M["splash"][1] = V((MID.x, MID.y, .03)); return M
def level(M, z, turn=0.):
    M["slime"][:] = [rot(turn, "Z"), V((J["slime"].x, J["slime"].y, z)), .56 + .44 * ease((z - LOW) / .16)]      # empty: a puddle on the vat's floor
    for i in BUB: b = "bub%d" % i; M[b][1] = M["slime"][1] + M["slime"][0] @ (J[b] - J["slime"])
def bells(M, fr, big, clap, small, per):
    """the great bell swings to the stairs and back (its chains hang left and right of it), the small ones as they like"""
    a = rot(big * sn(fr, per), "X"); M["bell"][0] = a; c = J["clap"]; M["clap"][:2] = [a @ rot(clap * sn(fr, per, -.17), "X"), J["bell"] + a @ (c - J["bell"])]
    for k, s in enumerate("RL"): M["sb" + s][0] = rot(small * sn(fr, per / 2, .2 + .45 * k), "Y") @ rot(small * .5 * sn(fr, per, .1 + .3 * k), "X")
def bubbles(M, fr, big, pers):
    """each grows out of the slime, stands a moment and is gone"""
    for i in BUB: t = (fr / pers[i % len(pers)] + i * .377) % 1; M["bub%d" % i][2] = max(NONE, big * ease(t / .55) * (1 + .12 * math.sin(t * 40) * (t < .7))) if t < .78 else NONE
def fires(M, fr, size):
    for k in (0, 1): M["fl%d" % k][0] = rot(28 * sn(fr, 48, k * .4) + 12 * sn(fr, 24), "Z") @ rot(4 * sn(fr, 24, .3 + k * .3), "X"); M["fl%d" % k][2] = max(NONE, size * (1 + .10 * sn(fr, 24, k * .5) + .07 * sn(fr, 12, .2)))
def pipes(M, fr):
    for k in range(5): M["st%d" % k][0] = rot(9 * sn(fr, 48, k * .31) + 5 * sn(fr, 24, k * .17), "Z")
def idle(fr, L): M = still(); level(M, LOW, 7 * sn(fr, 240)); bells(M, fr, 1.6, 3, 4, 120); bubbles(M, fr, 1., (120, 80, 60)); fires(M, fr, 1.); pipes(M, fr); return M
def toll(fr, L): M = still(); filled(M, 1.); level(M, HIGH, 4 * sn(fr, 96)); bells(M, fr, 21, 34, 24, 96); bubbles(M, fr, 1.9, (48, 32, 24)); fires(M, fr, 1.5); pipes(M, fr); return M
def filled(M, x):
    """x = how full: the slime rises, one pipe after another begins to run"""
    level(M, LOW + (HIGH - LOW) * x)
    for k in range(5): t = (x - .26 - .15 * k) / .10; w = .35 + .65 * ease(t - .2); M["st%d" % k][2] = (w, max(NONE, ease(t)), w) if t > 0 else (NONE, NONE, NONE)
def fill(fr, L): M = still(); filled(M, fr / L); return M
def build(fr, L):
    x = fr / L; M = still(); order = [3, 2, 4, 1, 5, 0, 6, 7]
    def grow(b, t0, d, lean=0., ax="X", drop=0.): t = (x - t0) / d; e = ease(t); M[b][2] = max(NONE, e * (1 + .10 * math.sin(math.pi * min(max((t - .55) / .45, 0), 1)))); M[b][0] = rot(lean * (1 - ease(t * 1.1)), ax) @ M[b][0]; M[b][1] = M[b][1] + V((0, 0, drop * (1 - e)))
    for i, k in enumerate(order): t = ease((x - .04 * i) / .13); b = "sec%d" % k; M[b][1] = J[b] - V((0, 0, .92 * (1 - t))); M[b][0] = tilt(k, 8 * (1 - t))      # the wedges come out of the ground, the stairs last
    M["mud"][2] = NONE if x < .36 else 1.0
    for i, (k, l) in enumerate(((1, -14), (2, 14), (0, -16), (3, 16))): grow("lo%d" % k, .40 + .03 * i, .10, l, "Y"); grow("up%d" % k, .52 + .04 * i, .10, -l, "Y", .10)
    grow("crown", .70, .08, 40, "Z", .12); [grow("ch" + s, .76, .07) for s in "RL"]; a = 15 * (1 - ease((x - .79) / .17)) * math.sin((x - .79) * 70)
    for b in ("bell", "clap"): grow(b, .79, .08)
    M["bell"][0] = rot(a, "X"); M["clap"][:2] = [rot(a * 1.5, "X"), J["bell"] + rot(a, "X") @ (J["clap"] - J["bell"]) * max(M["clap"][2], NONE)]
    for i, s in enumerate("RL"): grow("sb" + s, .85 + .03 * i, .06); M["sb" + s][0] = rot(a * 1.4, "Y")
    fires(M, 0, ease((x - .95) / .05)); level(M, .03 + (LOW - .03) * ease((x - .88) / .12)); [M["bub%d" % i].__setitem__(2, NONE) for i in BUB]; x >= .86 or (level(M, -.3), M["slime"].__setitem__(2, NONE))
    if x >= 1: bubbles(M, 0, 1., (120, 80, 60))
    return M


SINK = [(.10, 11, .09), (.14, 13, .11), (.07, 9, .08), (.12, 14, .12), (.08, 10, .09), (.13, 12, .10), (.11, 13, .12), (.05, 6, .13)]      # the wedges: how far each drops, leans and slides outwards
HIT = 27                                                                         # the bell strikes the slime; the vat bursts
def fall(L):
    """the clasp breaks, the bell falls into the vat, the ribs come down after it, the vat bursts and runs out -> poses per frame"""
    P, W = [], {}
    for o in body:
        gi = {g.index: g.name for g in o.vertex_groups}
        for v in o.data.vertices: W.setdefault(gi[max(v.groups, key=lambda g: g.weight).group], []).append(o.matrix_world @ v.co)
    go = {"bell": 6, "crown": 10, "up0": 15, "up1": 13, "up2": 17, "up3": 12, "lo1": 30, "lo3": 34, "sbR": 14, "sbL": 12}
    bpy.ops.rigidbody.world_add(); rw = sc.rigidbody_world; rw.substeps_per_frame = 40; rw.solver_iterations = 40; sc.gravity = (0, 0, -2.2); rw.point_cache.frame_start, rw.point_cache.frame_end = 0, L; hull = {}
    def solid(name, co, faces=None, kind="ACTIVE", shape="CONVEX_HULL", mass=1., shrink=1.):
        me = bpy.data.meshes.new(name); bm = bmesh.new(); c = sum(co, V()) / len(co)
        if faces is None: [bm.verts.new((p - c) * shrink) for p in co]; bmesh.ops.convex_hull(bm, input=bm.verts[:]); [bm.verts.remove(v) for v in [v for v in bm.verts if not v.link_faces]]; bm.to_mesh(me)
        else: me.from_pydata([tuple(p - c) for p in co], [], faces)
        bm.free(); o = bpy.data.objects.new("rb_" + name, me); o.location = c; sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); r = o.rigid_body; r.collision_shape = shape; r.mass = mass; r.friction = .8; r.restitution = .10; r.use_margin = True; r.collision_margin = .004; r.linear_damping = .05; r.angular_damping = .35; o.hide_render = True
        mine = list(go).index(name) if name in go else None; r.collision_collections = [mine is None or i == mine for i in range(20)]; return o, c      # halves touch from the start: each meets only the ground and the vat
    q = 6.; solid("floor", [V((-q, -q, -.5)), V((q, -q, -.5)), V((q, q, -.5)), V((-q, q, -.5)), V((-q, -q, 0)), V((q, -q, 0)), V((q, q, 0)), V((-q, q, 0))], None, "PASSIVE", "BOX")
    n = 48; prof = [(.01, .05), (.62, .05), (.63, .60), (.74, .60), (.79, .36), (1.0, .18), (1.27, .01)]; co = [MID + V((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n) for r, z in prof]; m = len(prof)
    vat, c0 = solid("vat", co, [(m * i + k, m * i + k + 1, m * ((i + 1) % n) + k + 1, m * ((i + 1) % n) + k) for i in range(n) for k in range(m - 1)], "PASSIVE", "MESH"); vat.rigid_body.kinematic = True; vat.keyframe_insert("location", frame=HIT + 3); vat.location.z -= .10; vat.keyframe_insert("location", frame=HIT + 24)
    def led(b, fr):
        """the way of a piece until it is let go"""
        t = min(fr, go[b])
        if b == "bell": r = rot(.8 * t, "X"); return r, lambda p: J[b] + r @ (p - J[b])
        if b[:2] == "sb": r = rot((2.2 if b[-1] == "R" else -2.2) * t, "Y"); return r, lambda p: J[b] + r @ (p - J[b])
        if b == "crown": r = rot(1.2 * max(0, t - 5), "Z"); return r, lambda p: J[b] + r @ (p - J[b]) + V((0, 0, .004 * math.sin(t * 2.1)))
        k = int(b[-1]); u = V((J[b].x - MID.x, J[b].y - MID.y, 0)).normalized(); side = -1 if b in ("up0", "up2") else 1; ax = V((-u.y, u.x, 0)) * side      # two arches tip into the vat, two away from it
        t = max(0, t - (4 if b[0] == "u" else 22)); r = Matrix.Rotation(math.radians(.13 * t * t), 3, ax); foot = J[b]; return r, lambda p: foot + r @ (p - foot)
    for b in go:
        o, c = solid(b, W[b] + (W["clap"] if b == "bell" else []), None, "ACTIVE", "CONVEX_HULL", 8. if b == "bell" else 2., .95); hull[b] = (o, c); o.rotation_mode = "QUATERNION"
        for fr in range(0, min(go[b], L) + 1): r, M = led(b, fr); o.location = M(c); o.rotation_quaternion = r.to_quaternion(); o.keyframe_insert("location", frame=fr); o.keyframe_insert("rotation_quaternion", frame=fr)
        o.rigid_body.kinematic = True; o.rigid_body.keyframe_insert("kinematic", frame=0); o.rigid_body.kinematic = False; o.rigid_body.keyframe_insert("kinematic", frame=go[b])
    for fr in range(L + 1):
        sc.frame_set(fr); M = still(); shake = lambda k: .004 * math.sin(fr * 2.3 + k) * ease((fr - 4) / 8) * (1 - ease((fr - 50) / 12))
        for b, (o, c) in hull.items(): m = o.matrix_world.copy(); r = m.to_3x3().normalized(); M[b][:2] = [r, m.translation + r @ (J[b] - c)]
        M["clap"][:2] = [M["bell"][0].copy(), M["bell"][1] + M["bell"][0] @ (J["clap"] - J["bell"])]
        for k, (dz, deg, off) in enumerate(SINK): t = ease((fr - HIT - 2 - 1.5 * ((k * 3) % 8)) / 15); b = "sec%d" % k; M[b][0] = tilt(k, deg * t); M[b][1] = J[b] + away[k] * off * t + V((0, 0, -dz * t + shake(k)))
        fires(M, fr, (1 + .03 * fr) * (1 - ease((fr - HIT) / 12)))
        for b, k in ON.items():                                                  # what stands on a wedge goes with it
            if b in go: continue
            s = "sec%d" % k; M[b][:2] = [M[s][0] @ M[b][0], M[s][1] + M[s][0] @ (J[b] - J[s])]
        for s, sg in (("R", 1), ("L", -1)): b = "ch" + s; foot = V(S["CHAIN"][0 if s == "R" else 1][-1]); t = max(0, fr - 9); r = rot(min(.20 * t * t, 150) * sg, "Y"); M[b][:2] = [r, foot + r @ (J[b] - foot)]; M[b][2] = max(NONE, 1 - ease((fr - 30) / 5))      # a chain lets go above and whips down over the rim
        up = ease((fr - HIT + 3) / 5) * (1 - ease((fr - HIT - 3) / 12)); z = .40 + .09 * up - .33 * ease((fr - HIT - 4) / 34); level(M, z); [M["bub%d" % i].__setitem__(2, max(NONE, 1.2 * (1 - ease((fr - 20) / 8)))) for i in BUB]
        M["splash"][2] = max(NONE, 1.25 * up / S["SPILL"]); M["splash"][1] = J["splash"] + V((0, 0, .46 - J["splash"].z - .16 * (1 - up))); t = min(max((fr - HIT - 2) / 55, 0), 1); M["pud"][2] = max(NONE, (1 - (1 - t) ** 2.4) / S["SPILL"]); M["pud"][1] = J["pud"] + V((0, 0, .025)); M["mud"][1] = J["mud"] - V((0, 0, .03 * ease((fr - HIT) / 20))); P.append(M)
    for o, c in hull.values(): bpy.data.objects.remove(o)
    for n in ("rb_floor", "rb_vat"): bpy.data.objects.remove(bpy.data.objects[n])
    bpy.ops.rigidbody.world_remove(); return P


only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]; C = {k: v for k, v in CLIPS.items() if not only or k in only[0]}; arm.animation_data_create()
for nme, L in C.items():
    PO = fall(L) if nme == "die_1" else [{"idle_1": idle, "idle_toll": toll, "build_1": build, "fill_1": fill}[nme](fr, L) for fr in range(L + 1)]
    a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}
    for fr, M in enumerate(PO):
        pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h, s) in M.items()}
        for b in names:
            if nme == "fill_1" and b != "slime" and b[:2] != "st" and fr: continue
            pb = arm.pose.bones[b]; p = PAR[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); s = M[b][2]; pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.scale = s if isinstance(s, tuple) else (s, s, s); [pb.keyframe_insert(x, frame=fr) for x in ("location", "rotation_quaternion", "scale")]
    a.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = nme; t.strips.new(nme, 0, a); t.mute = True; arm.animation_data.action = None
    lo = min((M[b][1].z, b, fr) for fr, M in enumerate(PO) for b in M if not isinstance(M[b][2], tuple) and M[b][2] > .1); print("PART", nme, L, "frames, lowest joint", lo)
if "--keep" in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=D + "clips_test.blend")
def play(nme): a = bpy.data.actions[nme]; arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]
if "--glb" in sys.argv:
    for t in arm.animation_data.nla_tracks: t.mute = False
    arm.animation_data.action = None; sc.frame_set(0)
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.ops.wm.save_as_mainfile(filepath=D + "plague_cauldron_rigged.blend"); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in body]; arm.select_set(True); bpy.ops.export_scene.gltf(filepath=D + "plague_cauldron.glb", use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True)
    for t in arm.animation_data.nla_tracks: t.mute = True
st = [int(a[7:]) for a in sys.argv if a.startswith("--film=")]
if st:
    c = stage(480 if st[0] > 1 else 720, 30); sc.eevee.taa_render_samples = 8; os.makedirs(D + "film", exist_ok=True); aim(c, (-3.4, -8.4, 5.6), (0, 0, .80)); c.data.lens = 104
    for nme, L in C.items():
        play(nme)
        for fr in range(0, L + 1, st[0] * (3 if L > 100 else 1)): sc.frame_set(fr); sc.render.filepath = f"{D}film/{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
