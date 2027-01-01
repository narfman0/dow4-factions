"""Clips of the Altar of the Four (after rotting_belfry/anim.py). Poses are places in the world for every bone; what falls is left to Blender's rigid bodies."""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)) + "/"; NAME = os.path.basename(H[:-1]); D = os.environ["LEADER_OUT"] + "/"; V = Vector; BODY = "body_fast.blend" if "--fast" in sys.argv else "body.blend"
exec(open(H + "../stage.py").read()); S = {}; exec(open(H + "skeleton.py").read(), S); exec(open(H + "clips.py").read())
J = {k: V(a) for k, (a, b) in S["J"].items()}; names = list(J); PAR = S["PAR"]; GODS, RISE, BEAM = S["GODS"], S["RISE"], S["BEAM"]; MID = V((*S["MID"], 0)); sc.render.fps = 30; STREAM = ["s%s%d" % (g, j) for g in GODS for j in range(4)]; PILLAR = ["bm" + g for g in GODS]
arm = next(o for o in sc.objects if o.type == "ARMATURE"); body = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
rot = lambda d, ax: Matrix.Rotation(math.radians(d), 3, ax); I3 = Matrix.Identity(3); ease = lambda x: (lambda t: t * t * (3 - 2 * t))(min(max(x, 0), 1)); sn = lambda fr, period, ph=0.: math.sin(2 * math.pi * (fr / period + ph))
def still(): return {b: [I3.copy(), J[b].copy(), 1.0] for b in names}
def level(M, f):
    """how full: god after god, each stream runs down its stairs in four lengths, then his pillar of light comes up beside the crown"""
    for g, god in enumerate(GODS):
        x = f * 4 - g
        for j in range(4): M["s%s%d" % (god, j)][1] = J["s%s%d" % (god, j)] - V((0, 0, RISE * (1 - ease((x - .17 * j) / .17))))
        M["bm" + god][1] = J["bm" + god] + V((0, 0, BEAM * .96 * ease((x - .66) / .34)))
def flames(M, fr, low, high):
    M["fire"][0] = rot(14 * sn(fr, 48) + 6 * sn(fr, 24, .3), "Z"); M["fire"][2] = low * (1 + .07 * sn(fr, 24, .1) + .05 * sn(fr, 12)); M["blaze"][0] = rot(16 * sn(fr, 48, .4) + 7 * sn(fr, 24), "Z") @ rot(3 * sn(fr, 24, .2), "X"); M["blaze"][2] = high * (1 + .08 * sn(fr, 24, .6) + .05 * sn(fr, 12, .3))
def idle(fr, L):
    M = still(); level(M, 0); M["crown"][0] = rot(2.5 * sn(fr, 240), "Z") @ rot(1.0 * sn(fr, 120), "X"); M["crown"][1] = J["crown"] + V((0, 0, .010 * sn(fr, 120, .2))); flames(M, fr, 1., 1.)
    for k, p in (("chA", 0), ("chB", .4)): M[k][0] = rot(1.6 * sn(fr, 120, p), "Z")
    return M
def toll(fr, L):
    M = still(); level(M, 1); M["crown"][0] = rot(360 * fr / L, "Z"); M["crown"][1] = J["crown"] + V((0, 0, .055 + .015 * sn(fr, 48))); flames(M, fr, 1.25, 1.55); M["blaze"][1] = J["blaze"] + V((0, 0, .05))
    for g, god in enumerate(GODS):                                         # a wave of light runs down the stairs, the pillars turn
        M["bm" + god][0] = rot(360 * fr / L * (1 if g % 2 else -1), "Z"); M["bm" + god][2] = 1.06 + .05 * sn(fr, 24, g / 4)
    for k, p in (("chA", 0), ("chB", .4)): M[k][0] = rot(3 * sn(fr, 48, p), "Z")
    return M
def build(fr, L):
    x = fr / L; M = still(); level(M, 0); e = lambda a, b: ease((x - a) / (b - a)); bump = lambda a, b: .035 * math.sin(math.pi * min(max(((x - a) / (b - a) - .7) / .3, 0), 1))
    def rise(b, a, c, deep, lean=0, ax="X"): t = e(a, c); M[b][1] = J[b] + V((0, 0, -deep * (1 - t) + bump(a, c))); M[b][0] = rot(lean * (1 - t), ax); M[b][2] = 1. if x > a else .02
    rise("base", -.05, .12, .16); rise("core", .06, .20, .85)
    for i, b in enumerate(("coBL", "coBR", "coFL", "coFR")): rise(b, .10 + .045 * i, .26 + .045 * i, .78, (-5, 5, 5, -5)[i], "Y")
    for i, b in enumerate(("stO", "stB", "stR", "stG")): rise(b, .28 + .04 * i, .40 + .04 * i, .76)
    for i, b in enumerate(("keN", "keE", "keW", "keS")): rise(b, .46 + .035 * i, .58 + .035 * i, .60)
    for i, k in enumerate("ABC"): rise("tow" + k, .50 + .05 * i, .62 + .05 * i, .62); rise("tip" + k, .60 + .05 * i, .70 + .05 * i, .60); M["tip" + k][2] = max(.02, M["tip" + k][2] * min(1, .2 + e(.58 + .05 * i, .66 + .05 * i)))
    for i, k in enumerate("AB"):
        rise("pos" + k, .66 + .04 * i, .78 + .04 * i, .76); t = (x - .88 - .03 * i) / .07; M["ch" + k][2] = max(.02, ease(t)); M["ch" + k][0] = rot(-35 * (1 - ease(t)), "Y")
    t = (x - .78) / .15; M["crown"][2] = max(.02, ease(t / .35)); M["crown"][1] = J["crown"] + V((0, 0, .55 * (1 - ease((t - .25) / .75)))); M["crown"][0] = rot(140 * (1 - ease(t)), "Z")
    for b, a in (("fire", .94), ("blaze", .96)): M[b][2] = max(.02, e(a, a + .04))
    if x < .97:
        for b in STREAM + PILLAR: M[b][2] = .02
    return M
def fill(fr, L): M = still(); level(M, fr / L); return M


def fall(L):
    """the crown drops through the altar, the upper part bursts into its four faces, the towers go over outwards; corners and stairs stay as a broken stump that settles -> poses per frame"""
    P, W = [], {}
    for o in body:
        gi = {g.index: g.name for g in o.vertex_groups}
        for v in o.data.vertices: W.setdefault(gi[max(v.groups, key=lambda g: g.weight).group], []).append(o.matrix_world @ v.co)
    go = {"chA": 6, "chB": 8, "crown": 9, "posA": 16, "posB": 13, "keS": 22, "keE": 25, "keW": 20, "keN": 27, "tipB": 24, "towB": 29, "tipC": 20, "towC": 25, "tipA": 29, "towA": 34}
    bpy.ops.rigidbody.world_add(); rw = sc.rigidbody_world; rw.substeps_per_frame = 40; rw.solver_iterations = 40; sc.gravity = (0, 0, -2.0); rw.point_cache.frame_start, rw.point_cache.frame_end = 0, L; hull = {}
    def solid(name, co, faces=None, kind="ACTIVE", shape="CONVEX_HULL", mass=1., shrink=1.):
        me = bpy.data.meshes.new(name); bm = bmesh.new(); c = sum(co, V()) / len(co)
        if faces is None: [bm.verts.new((p - c) * shrink) for p in co]; bmesh.ops.convex_hull(bm, input=bm.verts[:]); [bm.verts.remove(v) for v in [v for v in bm.verts if not v.link_faces]]; bm.to_mesh(me)
        else: me.from_pydata([tuple(p - c) for p in co], [], faces)
        bm.free(); o = bpy.data.objects.new("rb_" + name, me); o.location = c; sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); r = o.rigid_body; r.collision_shape = shape; r.mass = mass; r.friction = 1.; r.restitution = .05; r.use_margin = True; r.collision_margin = .004; r.linear_damping = .10; r.angular_damping = .88 if name == "crown" or name[:3] in ("pos", "tip") else .6; o.hide_render = True
        mine = list(go).index(name) if name in go else None; r.collision_collections = [mine is None or i == mine for i in range(20)]; return o, c      # pieces touch from the start: each meets only ground and stump
    q = 6.; solid("floor", [V((a, b, c)) for c in (-.5, 0) for a, b in ((-q, -q), (q, -q), (q, q), (-q, q))], None, "PASSIVE", "BOX")
    # the stump: a stepped pyramid, close enough to terraces and stairs
    ring = lambda a, z: [V((MID.x + a * i, MID.y + a * j, z)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; co = ring(1.16, 0) + ring(1.12, .12) + ring(.95, .14) + ring(.64, .66) + ring(.42, .70); fs = [(4 * a + i, 4 * a + (i + 1) % 4, 4 * a + 4 + (i + 1) % 4, 4 * a + 4 + i) for a in range(4) for i in range(4)] + [(16, 17, 18, 19)]; stump, _ = solid("stump", co, fs, "PASSIVE", "MESH"); stump.rigid_body.kinematic = True; stump.keyframe_insert("location", frame=26); stump.location.z -= .22; stump.keyframe_insert("location", frame=60)
    foot = {b: J[b].copy() for b in go}; away = {b: (J[b] - MID) * 1. for b in go}; away["crown"] = V((-.5, -1, 0)); away["chA"], away["chB"] = V((-1, .3, 0)), V((.4, -1, 0)); push = {"crown": 14, "chA": 8, "chB": 8, "posA": 9, "posB": 9, "tipA": 11, "tipB": 11, "tipC": 11}
    for b in go:
        d = away[b]; d.z = 0; d = d.normalized(); ax = V((-d.y, d.x, 0)); foot[b] = J[b] + (d * .16 if b[:2] == "ke" else d * .08)
        o, c = solid(b, W[b], None, "ACTIVE", "CONVEX_HULL", {"ke": 6., "cr": 5.}.get(b[:2], 2.), .88 if b[:2] in ("ke", "cr") else .94); hull[b] = (o, c); o.rotation_mode = "QUATERNION"
        for fr in range(0, go[b] + 1): u = fr / go[b]; r = Matrix.Rotation(math.radians(push.get(b, 15) * u ** 2.4), 3, ax); up = .05 * math.sin(math.pi * u * .6) if b == "crown" else 0; o.location = foot[b] + r @ (c - foot[b]) + V((0, 0, up)) + d * (.05 * u ** 3 if b[:2] == "ke" else 0); o.rotation_quaternion = r.to_quaternion(); o.keyframe_insert("location", frame=fr); o.keyframe_insert("rotation_quaternion", frame=fr)
        o.rigid_body.kinematic = True; o.rigid_body.keyframe_insert("kinematic", frame=0); o.rigid_body.kinematic = False; o.rigid_body.keyframe_insert("kinematic", frame=go[b])
    sink = {"coFL": (.30, 15, 30), "coFR": (.20, 10, 32), "coBL": (.24, 12, 28), "coBR": (.32, 15, 35), "stR": (.16, 8, 34), "stG": (.27, 12, 29), "stB": (.14, 7, 38), "stO": (.22, 10, 33), "core": (.34, 0, 24)}
    for fr in range(L + 1):
        sc.frame_set(fr); M = still(); level(M, 0); flames(M, fr % 48, max(.02, 1 - ease(fr / 9)), max(.02, (1 + .5 * ease(fr / 6)) * (1 - ease((fr - 9) / 9))))
        for b, (o, c) in hull.items(): m = o.matrix_world.copy(); r = m.to_3x3().normalized(); M[b][:2] = [r, m.translation + r @ (J[b] - c)]
        for b, (dz, tilt, t0) in sink.items():
            t = ease((fr - t0) / 18); d = J[b] - MID; d.z = 0; d = d.normalized() if d.length > .01 else V((1, 0, 0)); shake = .004 * math.sin(fr * 2.1 + len(b) + t0) * ease((fr - 8) / 6) * (1 - ease((fr - 52) / 10)); M[b][0] = Matrix.Rotation(math.radians(tilt * t), 3, V((-d.y, d.x, 0))); M[b][1] = J[b] + d * .05 * t + V((0, 0, -dz * t + shake))
        for b in STREAM + PILLAR: M[b][2] = max(.02, 1 - ease(fr / 5))
        P.append(M)
    for o, c in hull.values(): bpy.data.objects.remove(o)
    for n in ("rb_floor", "rb_stump"): bpy.data.objects.remove(bpy.data.objects[n])
    bpy.ops.rigidbody.world_remove(); print("PART fall, where each piece ends:", {b: tuple(round(x, 2) for x in P[-1][b][1]) for b in go}); return P


only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]; C = {k: v for k, v in CLIPS.items() if not only or k in only[0]}; arm.animation_data_create()
for nme, L in C.items():
    PO = fall(L) if nme == "die_1" else [{"idle_1": idle, "idle_toll": toll, "build_1": build, "fill_1": fill}[nme](fr, L) for fr in range(L + 1)]
    a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}
    for fr, M in enumerate(PO):
        pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() for b, (r, h, s) in M.items()}
        for b in names:
            if nme == "fill_1" and b not in STREAM and b not in PILLAR and fr: continue
            pb = arm.pose.bones[b]; p = PAR[b]; m = ((pose[p] @ REST[p].inverted() @ REST[b]) if p else REST[b]).inverted() @ pose[b]; pb.rotation_mode = "QUATERNION"; q = m.to_quaternion()
            if b in last and q.dot(last[b]) < 0: q.negate()
            last[b] = q.copy(); s = M[b][2]; pb.location = m.to_translation(); pb.rotation_quaternion = q; pb.scale = (s, s, s); [pb.keyframe_insert(x, frame=fr) for x in ("location", "rotation_quaternion", "scale")]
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
    c = stage(480 if st[0] > 1 else 720, 30); sc.eevee.taa_render_samples = 8; os.makedirs(D + "film", exist_ok=True); aim(c, (-6.0, -6.0, 6.2), (-.04, -.06, .80)); c.data.lens = 105
    for nme, L in C.items():
        play(nme)
        for fr in range(0, L + 1, st[0] * (3 if L > 100 else 1)): sc.frame_set(fr); sc.render.filepath = f"{D}film/{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
