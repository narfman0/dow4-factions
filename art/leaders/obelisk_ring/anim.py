"""Clips of the Ring of Obelisks. Poses are places in the world for every bone; stones that fall are left to Blender's rigid bodies. (Frame of it: rotting_belfry/anim.py.)"""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)) + "/"; D = os.environ["LEADER_OUT"] + "/"; V = Vector; BODY = "body_fast.blend" if "--fast" in sys.argv else "body.blend"
exec(open(H + "../stage.py").read()); S = {}; exec(open(H + "skeleton.py").read(), S); exec(open(H + "clips.py").read())
J = {k: V(a) for k, (a, b) in S["J"].items()}; names = list(J); PAR = S["PAR"]; OB, MID, CUTS, RISE = S["OB"], V((*S["MID"], 0)), S["CUTS"], S["RISE"]; sc.render.fps = 30
arm = next(o for o in sc.objects if o.type == "ARMATURE"); body = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
rot = lambda d, ax: Matrix.Rotation(math.radians(d), 3, ax); I3 = Matrix.Identity(3); ease = lambda x: (lambda t: t * t * (3 - 2 * t))(min(max(x, 0), 1)); sn = lambda fr, period, ph=0.: math.sin(2 * math.pi * (fr / period + ph)); OFF, NONE = .80, .02      # OFF: the bright signs lie inside the stone
out = [(J["ob%d" % i] - MID).normalized() * 1 for i in range(9)]; out = [V((v.x, v.y, 0)).normalized() for v in out]
def still(): M = {b: [I3.copy(), J[b].copy(), 1.0] for b in names}; M["star"][2] = NONE; [M["lt%d" % i].__setitem__(2, OFF) for i in range(9)]; return M
def stone(M, i, r=None, at=None, size=None):
    """stone i as a whole: its upper half and its light go with it"""
    b = "ob%d" % i; M[b][0] = r if r is not None else M[b][0]; M[b][1] = at if at is not None else M[b][1]; M[b][2] = size if size is not None else M[b][2]
    for q in ("up%d" % i, "lt%d" % i): M[q][:2] = [M[b][0].copy(), M[b][1] + M[b][0] @ (J[q] - J[b])]
def rings(M, fr, L, turns): [M["rg%d" % k].__setitem__(0, rot(360 * t * fr / L, "Z") @ rot(3 * (k - 1), "X")) for k, t in enumerate(turns)]
def flames(M, fr, size):
    for k in (0, 1): M["fl%d" % k][0] = rot(9 * sn(fr, 48, k * .4) + 5 * sn(fr, 24), "Z") @ rot(3 * sn(fr, 24, .3 + k * .3), "X"); M["fl%d" % k][2] = size * (1 + .09 * sn(fr, 24, k * .5) + .06 * sn(fr, 12, .2))
def idle(fr, L): M = still(); rings(M, fr, L, (1, -1, 1)); flames(M, fr, 1.); M["cr0"][2] = M["cr1"][2] = M["cr2"][2] = 1.; return M
def filled(M, x):
    """x = how full: stone after stone lights up, then rises"""
    for i in range(9): t = x * 9 - i; M["lt%d" % i][2] = OFF + (1 - OFF) * ease(t / .30); stone(M, i, at=J["ob%d" % i] + V((0, 0, RISE * ease((t - .15) / .85))))
def fill(fr, L): M = still(); filled(M, fr / L); return M
def full(fr, L):
    M = still(); filled(M, 1); rings(M, fr, L, (3, -4, 5)); flames(M, fr, 1.55); M["star"][1] = J["star"] + V((0, 0, RISE)); M["star"][2] = 1.0
    for i in range(9): stone(M, i, rot(360 * fr / L * (1 if i % 2 else -1), "Z"), J["ob%d" % i] + V((0, 0, RISE + .022 * sn(fr, 96, i / 9))))
    return M
def build(fr, L):
    x = fr / L; M = still(); flames(M, 0, max(NONE, ease((x - .95) / .05)))
    for k in range(8):                                                           # the platform comes out of the ground piece by piece, the stairs last
        t = ease((x - .035 * ((k + 3) % 8)) / .12); a = math.radians((CUTS[k] + CUTS[(k + 1) % 8] + (360 if k == 7 else 0)) / 2); M["sec%d" % k][1] = J["sec%d" % k] - V((0, 0, .50 * (1 - t))); M["sec%d" % k][0] = Matrix.Rotation(math.radians(9 * (1 - t)), 3, V((-math.sin(a), math.cos(a), 0)))
    t = ease((x - .30) / .08); M["core"][2] = max(NONE, t)
    for k in range(3): u = (x - .33 - .035 * k) / .09; e = ease(u); M["cr%d" % k][2] = max(NONE, e * (1 + .12 * math.sin(math.pi * min(max((u - .5) * 2, 0), 1)))); M["cr%d" % k][1] = J["cr%d" % k] - V((0, 0, (J["cr%d" % k].z - .45) * (1 - e))); u = (x - .46 - .03 * k) / .07; M["rg%d" % k][2] = max(NONE, ease(u)); M["rg%d" % k][0] = rot(200 * (1 - ease(u)), "Z")
    for i in range(9):                                                           # a stone appears over its socket, hangs there and comes down
        t = (x - .44 - .049 * i) / .115; grow = ease(t / .35); down = min(max((t - .35) / .65, 0), 1); stone(M, i, rot(90 * (1 - ease(down * 1.1)), "Z"), J["ob%d" % i] + V((0, 0, .62 * (1 - down ** 2.2))), max(NONE, grow))
    return M


SINK = [(.13, 8, 0), (.05, 5, 30), (.18, 10, -20), (.08, 6, 15), (.16, 9, -25), (.06, 5, 10), (.19, 9, 20), (.14, 7, 0)]                      # the platform's pieces: how far each drops, tilts, and which way off outwards
def fall(L):
    """the crystal bursts, the stones lean and break, the platform comes apart -> poses per frame"""
    P, W = [], {}
    for o in body:
        gi = {g.index: g.name for g in o.vertex_groups}
        for v in o.data.vertices: W.setdefault(gi[max(v.groups, key=lambda g: g.weight).group], []).append(o.matrix_world @ v.co)
    start = {i: 12 + 3 * ((i * 4) % 9) for i in range(9)}; stump = (1, 4, 7); go = {"cr1": 13, "cr2": 11, "rg0": 14, "rg1": 13, "rg2": 12}
    for i in range(9): go["up%d" % i] = start[i] + 11; go["ob%d" % i] = 999 if i in stump else start[i] + 15
    bpy.ops.rigidbody.world_add(); rw = sc.rigidbody_world; rw.substeps_per_frame = 40; rw.solver_iterations = 40; sc.gravity = (0, 0, -2.0); rw.point_cache.frame_start, rw.point_cache.frame_end = 0, L; hull = {}
    def solid(name, co, faces=None, kind="ACTIVE", shape="CONVEX_HULL", mass=1., shrink=1.):
        me = bpy.data.meshes.new(name); bm = bmesh.new(); c = sum(co, V()) / len(co)
        if faces is None: [bm.verts.new((p - c) * shrink) for p in co]; bmesh.ops.convex_hull(bm, input=bm.verts[:]); [bm.verts.remove(v) for v in [v for v in bm.verts if not v.link_faces]]; bm.to_mesh(me)
        else: me.from_pydata([tuple(p - c) for p in co], [], faces)
        bm.free(); o = bpy.data.objects.new("rb_" + name, me); o.location = c; sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); r = o.rigid_body; r.collision_shape = shape; r.mass = mass; r.friction = .8; r.restitution = .10; r.use_margin = True; r.collision_margin = .004; r.linear_damping = .05; r.angular_damping = .35; o.hide_render = True
        mine = list(go).index(name) if name in go else None; r.collision_collections = [mine is None or i == mine % 20 for i in range(20)]; return o, c      # halves touch from the start: each meets only the ground
    q = 6.; solid("floor", [V((-q, -q, -.5)), V((q, -q, -.5)), V((q, q, -.5)), V((-q, q, -.5)), V((-q, -q, 0)), V((q, -q, 0)), V((q, q, 0)), V((-q, q, 0))], None, "PASSIVE", "BOX")
    n = 60; prof = lambda a: [(0, .40), (.80, .37), (1.42, 0)] if 250 < a % 360 < 290 else [(0, .40), (1.0, .36), (1.06, .22), (1.16, 0)]; co = []
    for i in range(n): a = 360 * i / n; p = prof(a); p = p if len(p) == 4 else p[:2] + [(1.1, .19)] + p[2:]; co += [MID + V((max(r, .01) * math.cos(math.radians(a)), max(r, .01) * math.sin(math.radians(a)), z)) for r, z in p]
    plat, c0 = solid("plat", co, [(4 * i + k, 4 * i + k + 1, 4 * ((i + 1) % n) + k + 1, 4 * ((i + 1) % n) + k) for i in range(n) for k in range(3)], "PASSIVE", "MESH"); plat.rigid_body.kinematic = True; plat.keyframe_insert("location", frame=34); plat.location.z -= .12; plat.keyframe_insert("location", frame=58)
    g = np.random.default_rng(5); side = {i: (rot(float(g.uniform(-38, 38)), "Z") @ out[i]) * (1 if i not in (3, 5) else -1) for i in range(9)}
    def led(b, fr):
        """the way of a piece until it is let go: turn and shift about its own foot"""
        k = b[:2]; i = int(b[2:])
        if k in ("ob", "up"):
            t = max(0, min(fr, go[b] if go[b] < L else start[i] + 14) - start[i]); ax = V((-side[i].y, side[i].x, 0)); r = Matrix.Rotation(math.radians((.085 if go["ob%d" % i] < L else .020) * t * t), 3, ax); foot = J["ob%d" % i] + side[i] * .09; M = lambda p: foot + r @ (p - foot); R_ = r
            if k == "up": r2 = Matrix.Rotation(math.radians(.11 * t * t), 3, ax); c1 = J[b] + side[i] * .07; M = lambda p: foot + r @ (c1 + r2 @ (p - c1) - foot); R_ = r @ r2
            return R_, M
        t = min(fr, go[b]); u = V((.6, -.5, 0)) if b == "cr2" else V((-.7, .2, 0)); ax = V((-u.y, u.x, 0)).normalized()
        if k == "cr": r = Matrix.Rotation(math.radians(0 if t < 8 else 1.6 * (t - 8) ** 1.6), 3, ax); return r, lambda p: J[b] + r @ (p - J[b]) + V((0, 0, .012 * max(0, t - 8)))
        r = rot(4 * max(0, t - 8), "Z") @ rot(1.5 * max(0, t - 8) * (1 if i % 2 else -1), "X"); return r, lambda p: J[b] + r @ (p - J[b]) + V((0, 0, .010 * max(0, t - 8)))
    for b in go:
        o, c = solid(b, W[b], None, "ACTIVE", "CONVEX_HULL", 2., .95); hull[b] = (o, c); o.rotation_mode = "QUATERNION"
        for fr in range(0, min(go[b], L) + 1): r, M = led(b, fr); o.location = M(c); o.rotation_quaternion = r.to_quaternion(); o.keyframe_insert("location", frame=fr); o.keyframe_insert("rotation_quaternion", frame=fr)
        o.rigid_body.kinematic = True; o.rigid_body.keyframe_insert("kinematic", frame=0)
        if go[b] < L: o.rigid_body.kinematic = False; o.rigid_body.keyframe_insert("kinematic", frame=go[b])
    for fr in range(L + 1):
        sc.frame_set(fr); M = still(); flames(M, fr % 48, max(NONE, 1.7 * (1 - ease((fr - 8) / 8)) if fr > 8 else 1 + .09 * fr)); gone = ease((fr - 9) / 6); sw = 1 + .14 * ease(fr / 8)
        for b, (o, c) in hull.items(): m = o.matrix_world.copy(); r = m.to_3x3().normalized(); M[b][:2] = [r, m.translation + r @ (J[b] - c)]
        for i in range(9): a = "ob%d" % i; M["lt%d" % i][:2] = [M[a][0].copy(), M[a][1] + M[a][0] @ (J["lt%d" % i] - J[a])]
        for k in range(3): M["cr%d" % k][2] = sw if fr < 10 else 1.0
        for k, (dz, tilt, off) in enumerate(SINK):
            t = ease((fr - 30 - 2.2 * ((k * 3) % 8)) / 16) if fr > 30 else 0; a = math.radians((CUTS[k] + CUTS[(k + 1) % 8] + (360 if k == 7 else 0)) / 2 + off); shake = .004 * math.sin(fr * 2.3 + k) * ease((fr - 10) / 8) * (1 - ease((fr - 46) / 12)); M["sec%d" % k][0] = Matrix.Rotation(math.radians(tilt * t), 3, V((-math.sin(a), math.cos(a), 0))); M["sec%d" % k][1] = J["sec%d" % k] + V((math.cos(a) * .08 * t, math.sin(a) * .08 * t, -dz * t + shake))
            for i in stump:                                                      # a stump goes with the piece it stands on
                if ((math.degrees(math.atan2(OB[i][1] - MID.y, OB[i][0] - MID.x)) - CUTS[k]) % 360) < ((CUTS[(k + 1) % 8] - CUTS[k]) % 360): b = "ob%d" % i; M[b][:2] = [M["sec%d" % k][0] @ M[b][0], M["sec%d" % k][1] + M["sec%d" % k][0] @ (M[b][1] - J["sec%d" % k])]; M["lt%d" % i][:2] = [M[b][0].copy(), M[b][1].copy()]
        t = ease((fr - 34) / 16); M["core"][1] = J["core"] - V((0, 0, .09 * t)); M["cr0"][1] = J["cr0"] - V((0, 0, .30 * t)); M["cr0"][0] = rot(8 * t, "X") @ rot(-5 * t, "Y"); P.append(M)
    for o, c in hull.values(): bpy.data.objects.remove(o)
    for n in ("rb_floor", "rb_plat"): bpy.data.objects.remove(bpy.data.objects[n])
    bpy.ops.rigidbody.world_remove(); return P


only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]; C = {k: v for k, v in CLIPS.items() if not only or k in only[0]}; arm.animation_data_create()
for nme, L in C.items():
    PO = fall(L) if nme == "die_1" else [{"idle_1": idle, "idle_full": full, "build_1": build, "fill_1": fill}[nme](fr, L) for fr in range(L + 1)]
    a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}
    for fr, M in enumerate(PO):
        pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h, s) in M.items()}
        for b in names:
            if nme == "fill_1" and b[:2] not in ("ob", "lt") and fr: continue
            pb = arm.pose.bones[b]; p = PAR[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); s = M[b][2]; pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.scale = (s, s, s); [pb.keyframe_insert(x, frame=fr) for x in ("location", "rotation_quaternion", "scale")]
    a.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = nme; t.strips.new(nme, 0, a); t.mute = True; arm.animation_data.action = None
    lo = min((M[b][1].z, b, fr) for fr, M in enumerate(PO) for b in M if M[b][2] > .1); print("PART", nme, L, "frames, lowest joint", lo)
if "--keep" in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=D + "clips_test.blend")
def play(nme): a = bpy.data.actions[nme]; arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]
if "--glb" in sys.argv:
    for t in arm.animation_data.nla_tracks: t.mute = False
    arm.animation_data.action = None; sc.frame_set(0)
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.ops.wm.save_as_mainfile(filepath=D + "obelisk_ring_rigged.blend"); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in body]; arm.select_set(True); bpy.ops.export_scene.gltf(filepath=D + "obelisk_ring.glb", use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True)
    for t in arm.animation_data.nla_tracks: t.mute = True
st = [int(a[7:]) for a in sys.argv if a.startswith("--film=")]
if st:
    c = stage(480 if st[0] > 1 else 720, 30); sc.eevee.taa_render_samples = 8; os.makedirs(D + "film", exist_ok=True); aim(c, (-3.4, -8.4, 5.6), (0, 0, .72)); c.data.lens = 108
    for nme, L in C.items():
        play(nme)
        for fr in range(0, L + 1, st[0] * (3 if L > 100 else 1)): sc.frame_set(fr); sc.render.filepath = f"{D}film/{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
