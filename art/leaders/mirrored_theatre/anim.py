"""Clips of the Mirrored Theatre (after rotting_belfry and furnace_arena). Poses are places in the world for every bone; what falls is left to Blender's rigid bodies."""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)) + "/"; NAME = os.path.basename(H[:-1]); D = os.environ["LEADER_OUT"] + "/"; V = Vector; BODY = "body_fast.blend" if "--fast" in sys.argv else "body.blend"
exec(open(H + "../stage.py").read()); S = {}; exec(open(H + "skeleton.py").read(), S); exec(open(H + "clips.py").read())
J = {k: V(a) for k, (a, b) in S["J"].items()}; names = list(J); PAR = S["PAR"]; sc.render.fps = 30; SIX = range(6); ANG, MID = S["A"], S["MID"]
arm = next(o for o in sc.objects if o.type == "ARMATURE"); body = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
I3 = Matrix.Identity(3); ease = lambda x: (lambda t: t * t * (3 - 2 * t))(min(max(x, 0), 1)); sn = lambda fr, period, ph=0.: math.sin(2 * math.pi * (fr / period + ph)); rot = lambda d, ax: Matrix.Rotation(math.radians(d), 3, ax)
OUT = [V((*S["out"](a), 0)) for a in ANG]; lean = lambda i, d: Matrix.Rotation(math.radians(d), 3, V((0, 0, 1)).cross(OUT[i]))          # a piece of sector i tipped outwards by d degrees
LOOK = [V((*g[1], 0)).normalized() for g in S["GLASS"]]; LIT = ["li%d" % i for i in SIX] + ["lb%d" % i for i in SIX] + ["spot"]; PO_ = [math.fsum((a, b)) / 2 for a, b, _ in S["PIPE"]]
def still(): return {b: [I3.copy(), J[b].copy(), 1.0] for b in names}
def light(M, f):
    """the bright copies of the glass stand between the two sides of the wall; one after the other they come through"""
    for n, i in enumerate(S["ORDER"]): t = ease((f - n / 6 - .03) / .10); M["li%d" % i][1] = J["li%d" % i] - LOOK[i] * .0145 * (1 - t); M["lb%d" % i][1] = J["lb%d" % i] + LOOK[i] * .0145 * (1 - t)
    M["spot"][1] = J["spot"] - V((0, 0, .06 * (1 - ease((f - .955) / .04))))
def idle(fr, L):
    M = still(); light(M, 0)
    for i in SIX: M["hd%d" % i][0] = lean(i, -.9 + .9 * math.cos(2 * math.pi * (fr / 120 + i * .17)))
    return M
def toll(fr, L):
    M = still(); light(M, 1); beat = lambda p, ph=0.: abs(sn(fr, p, ph)) ** .7
    for i in SIX: M["hd%d" % i][0] = lean(i, -5.5 * beat(48, .08 * i)) @ Matrix.Rotation(math.radians(4.0 * sn(fr, 48, .5 * (i % 2))), 3, OUT[i]); k = ((fr - 8 * i) % 48) / 48; dim = ease(k / .05) * (1 - ease((k - .09) / .06)); M["li%d" % i][2] = M["lb%d" % i][2] = 1 - .97 * dim if i != 2 else 1 + .02 * sn(fr, 12)
    for i in range(4): M["pi%d" % i][1] += V((0, 0, .045 * beat(24, .25 * i) - .01))
    M["spot"][0] = rot(-30 * fr / L * 2, "Z"); return M
def build(fr, L):
    x = fr / L; M = still(); light(M, 0); e = lambda a, b: ease((x - a) / (b - a)); M["base"][1] = J["base"] - V((0, 0, .42 * (1 - e(-.05, .20))))
    for n, i in enumerate((2, 1, 3, 0, 4, 5)):                                 # the walls come up out of the stage like scenery, the tall one first; then the masks swing in, the pipes go up
        a = .16 + .075 * n; t = e(a, a + .20); up = V((0, 0, -(S["MASK"][i] + .05) * (1 - t)))
        for b in ("lo", "up"): M[b + str(i)][1] = J[b + str(i)] + up; M[b + str(i)][2] = 1. if x > a else .02
        a = .60 + .045 * n; t = e(a, a + .12); b = "hd%d" % i; M[b][2] = max(.02, t * (1 + .08 * math.sin(math.pi * t))) if x > a else .02; M[b][1] = J[b] - OUT[i] * .22 * (1 - t) + V((0, 0, .16 * (1 - t))); M[b][0] = lean(i, 40 * (1 - t)) @ rot(150 * (1 - t) * (-1) ** n, "Z")
    for i in range(4): a = .80 + .035 * i; t = e(a, a + .08); b = "pi%d" % i; M[b][1] = J[b] - V((0, 0, .5 * (1 - t))); M[b][2] = (.6 + .4 * t) if x > a else .02
    for b in LIT: M[b][2] = 1. if x > .985 else .02
    return M
def fill(fr, L): M = still(); light(M, fr / L); return M


def fall(L):
    """the masks drop first, the upper halves of the walls break off and go over the stage, the lower ones over backwards"""
    P, W, T = [], {}, []
    for o in body:
        gi = {g.index: g.name for g in o.vertex_groups}; own = [gi[max(v.groups, key=lambda g: g.weight).group] for v in o.data.vertices]; co = [o.matrix_world @ v.co for v in o.data.vertices]
        for b, c in zip(own, co): W.setdefault(b, []).append(c)
        T += [[co[i] for i in p.vertices] for p in o.data.polygons if all(own[i] == "base" for i in p.vertices)]
    late = {2: 9, 1: 5, 3: 6, 0: 1, 4: 2, 5: 0}; go, way, foot = {}, {}, {}
    for i in SIX:
        q = late[i]; go["hd%d" % i], go["up%d" % i], go["lo%d" % i] = 7 + q, 14 + q, 24 + q; way["hd%d" % i], way["up%d" % i], way["lo%d" % i] = (-20, 12 * (-1) ** i), (-(13, 9, 14, 10, 12, 9)[i], 5 * (-1) ** i), (11, 3 * (-1) ** i); foot["hd%d" % i], foot["up%d" % i], foot["lo%d" % i] = J["hd%d" % i], J["lo%d" % i], J["lo%d" % i]
    for i in range(4): go["pi%d" % i] = 5 + 2 * i; way["pi%d" % i] = (16, 9 * (-1) ** i); foot["pi%d" % i] = J["pi%d" % i]
    sect = lambda b: int(b[2]) if b[:2] != "pi" else (0, 1, 3, 4)[int(b[2])]
    bpy.ops.rigidbody.world_add(); rw = sc.rigidbody_world; rw.substeps_per_frame = 40; rw.solver_iterations = 40; sc.gravity = (0, 0, -1.9); rw.point_cache.frame_start, rw.point_cache.frame_end = 0, L; hull = {}
    def solid(name, co, faces=None, kind="ACTIVE", shape="CONVEX_HULL", mass=1., shrink=1.):
        me = bpy.data.meshes.new(name); bm = bmesh.new(); c = sum(co, V()) / len(co)
        if faces is None: [bm.verts.new((p - c) * shrink) for p in co]; bmesh.ops.convex_hull(bm, input=bm.verts[:]); [bm.verts.remove(v) for v in [v for v in bm.verts if not v.link_faces]]; bm.to_mesh(me)
        else: me.from_pydata([tuple(p - c) for p in co], [], faces)
        bm.free(); o = bpy.data.objects.new("rb_" + name, me); o.location = c; sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); r = o.rigid_body; r.collision_shape = shape; r.mass = mass; r.friction = .8; r.restitution = .10; r.use_margin = True; r.collision_margin = .004; r.linear_damping = .06; r.angular_damping = .35; o.hide_render = True
        mine = list(go).index(name) % 20 if name in go else None; r.collision_collections = [mine is None or i == mine for i in range(20)]; return o, c      # pieces overlap from the start: each meets only floor and stage
    q = 6.; solid("floor", [V((x, y, z)) for z in (-.5, 0) for x, y in ((-q, -q), (q, -q), (q, q), (-q, q))], None, "PASSIVE", "BOX"); solid("stage", [p for t in T for p in t], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(T))], "PASSIVE", "MESH")
    def tip(b, fr): i = sect(b); u = (min(fr, go[b]) / go[b]) ** 2.2; f, s = way[b]; return lean(i, f * u) @ Matrix.Rotation(math.radians(s * u), 3, OUT[i])
    for b in [b for b in go if b[:2] != "lo"]:
        o, c = solid(b, W[b], None, "ACTIVE", "CONVEX_HULL", {"lo": 8., "up": 6., "hd": 4.}.get(b[:2], 2.), .93 if b[:2] in ("lo", "up") else .90); hull[b] = (o, c); o.rotation_mode = "QUATERNION"
        for fr in range(0, go[b] + 1): r = tip(b, fr); o.location = foot[b] + r @ (c - foot[b]) + (V((0, 0, .03)) * (fr / go[b]) ** 2 if b[:2] in ("hd", "pi") else V()); o.rotation_quaternion = r.to_quaternion(); o.keyframe_insert("location", frame=fr); o.keyframe_insert("rotation_quaternion", frame=fr)
        o.rigid_body.kinematic = True; o.rigid_body.keyframe_insert("kinematic", frame=0); o.rigid_body.kinematic = False; o.rigid_body.keyframe_insert("kinematic", frame=go[b])
    for fr in range(L + 1):
        sc.frame_set(fr); M = still(); light(M, 0)
        for b, (o, c) in hull.items(): m = o.matrix_world.copy(); r = m.to_3x3().normalized(); M[b][:2] = [r, m.translation + r @ (J[b] - c)]
        for i in SIX:                                                      # the lower halves tip over the edge of the plinth and lean against it
            t = max(fr - go["up%d" % i], 0) / (20 + 3 * (i % 3)); a = 4 * min(fr / go["up%d" % i], 1) ** 2 + 106 * min(t, 1) ** 2 - 7 * math.sin(math.pi * min(max((t - 1) / .45, 0), 1)) + 5 * ease(t - 1); k = V((*S["on"](ANG[i], 1.235, .26),)); r = lean(i, a) @ Matrix.Rotation(math.radians((-1) ** i * 7 * min(t, 1) ** 2), 3, OUT[i]); M["lo%d" % i][:2] = [r, k + r @ (J["lo%d" % i] - k) + (OUT[i] * .05 - V((0, 0, .03))) * min(t, 1)]
        for b in LIT: M[b][2] = .02
        for b in LIT[:12]: M[b][1] = V((0, 0, -.3))
        M["spot"][1] = J["spot"] - V((0, 0, .1)); P.append(M)
    for o, c in hull.values(): bpy.data.objects.remove(o)
    for n in ("rb_floor", "rb_stage"): bpy.data.objects.remove(bpy.data.objects[n])
    bpy.ops.rigidbody.world_remove(); print("PART fall, where each piece ends:", {b: tuple(round(x, 2) for x in P[-1][b][1]) for b in hull}); return P


only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]; C = {k: v for k, v in CLIPS.items() if not only or k in only[0]}; arm.animation_data_create()
for nme, L in C.items():
    PO = fall(L) if nme == "die_1" else [{"idle_1": idle, "idle_toll": toll, "build_1": build, "fill_1": fill}[nme](fr, L) for fr in range(L + 1)]
    a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}
    for fr, M in enumerate(PO):
        pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() @ Matrix.Scale(s, 4) for b, (r, h, s) in M.items()}
        for b in names:
            if nme == "fill_1" and b not in LIT and fr: continue
            pb = arm.pose.bones[b]; p = PAR[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; at, q, sz = m.decompose()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); pb.location = at; pb.rotation_quaternion = q; pb.scale = sz; [pb.keyframe_insert(x, frame=fr) for x in ("location", "rotation_quaternion", "scale")]
    a.use_fake_user = True; t = arm.animation_data.nla_tracks.new(); t.name = nme; t.strips.new(nme, 0, a); t.mute = True; arm.animation_data.action = None; print("PART", nme, L, "frames")
def play(nme): a = bpy.data.actions[nme]; arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]
if "--glb" in sys.argv:
    for t in arm.animation_data.nla_tracks: t.mute = False
    arm.animation_data.action = None; sc.frame_set(0)
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    bpy.ops.wm.save_as_mainfile(filepath=D + NAME + "_rigged.blend"); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in body]; arm.select_set(True); bpy.ops.export_scene.gltf(filepath=D + NAME + ".glb", use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True)
    for t in arm.animation_data.nla_tracks: t.mute = True
st = [int(a[7:]) for a in sys.argv if a.startswith("--film=")]
if st:
    c = stage(480 if st[0] > 1 else 720, 30); sc.eevee.taa_render_samples = 8; os.makedirs(D + "film", exist_ok=True); aim(c, (-2.6, -7.2, 6.0), (0, 0, .72)); c.data.lens = 92
    for nme, L in C.items():
        play(nme)
        for fr in range(0, L + 1, st[0]): sc.frame_set(fr); sc.render.filepath = f"{D}film/{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
