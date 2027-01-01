"""Clips of the Furnace Arena (after rotting_belfry/anim.py). Poses are places in the world for every bone; what falls is left to Blender's rigid bodies."""
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
H = os.path.dirname(os.path.abspath(__file__)) + "/"; NAME = os.path.basename(H[:-1]); D = os.environ["LEADER_OUT"] + "/"; V = Vector; BODY = "body_fast.blend" if "--fast" in sys.argv else "body.blend"
exec(open(H + "../stage.py").read()); S = {}; exec(open(H + "skeleton.py").read(), S); exec(open(H + "clips.py").read())
J = {k: V(a) for k, (a, b) in S["J"].items()}; names = list(J); PAR = S["PAR"]; sc.render.fps = 30
arm = next(o for o in sc.objects if o.type == "ARMATURE"); body = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]; REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
rot = lambda d, ax: Matrix.Rotation(math.radians(d), 3, ax); I3 = Matrix.Identity(3); ease = lambda x: (lambda t: t * t * (3 - 2 * t))(min(max(x, 0), 1)); sn = lambda fr, period, ph=0.: math.sin(2 * math.pi * (fr / period + ph)); SIDES = (("R", -1), ("L", 1))
def still(): return {b: [I3.copy(), J[b].copy(), 1.0] for b in names}
def level(M, f):
    """the fire: first the maw lights up, then it runs over the jaw, then the ring fills from its middle"""
    M["throat"][1] = J["throat"] + V((0, .045 - .060 * ease(f / .30), 0)); q = ease((f - .25) / .25); M["stream"][1] = J["stream"] + V((0, .30 * (1 - q), .03 * (1 - q))); M["lava"][1] = J["lava"] + V((0, 0, -.030 + .088 * min(max((f - .30) / .70, 0), 1)))
def banners(M, fr, a=1.):
    for s, k in SIDES:
        t = sn(fr, 120, .25 * (k > 0)); M["ban" + s][0] = rot(.5 * a * t, "X"); base, top = J["ban" + s], J["clo" + s]; M["clo" + s][1] = base + M["ban" + s][0] @ (top - base); M["clo" + s][0] = rot(a * (4.5 * sn(fr, 80, .1 * k) + 3 * sn(fr, 48, .3)) if a < 2 else a * (4 * sn(fr, 48, .1 * k) + 2 * sn(fr, 24, .3)), "X") @ rot(1.5 * a * sn(fr, 240 if a < 2 else 48, .4), "Y")
def maw(M, jaw, skull): M["jaw"][0] = rot(jaw, "X"); M["skull"][0] = rot(-skull, "X"); [M.__setitem__("horn" + s, [rot(-skull, "X"), J["skull"] + rot(-skull, "X") @ (J["horn" + s] - J["skull"]), 1.]) for s in "RL"]
def idle(fr, L):
    M = still(); level(M, 0); banners(M, fr); maw(M, 1.6 - 1.6 * math.cos(2 * math.pi * fr / 120), .5 - .5 * math.cos(2 * math.pi * fr / 120)); M["lava"][0] = rot(3 * sn(fr, 240), "Z"); M["stream"][2] = 1 + .025 * sn(fr, 40); return M
def toll(fr, L):
    M = still(); level(M, 1); banners(M, fr, 2.); t = (fr % 48) / 48; o = ease(t / .45) * (1 - ease((t - .55) / .14)); maw(M, 11 * o, 5.5 * o); jolt = math.exp(-((t - .70) / .05) ** 2)
    for b, k in (("chimA", 1), ("chimB", -1)): M[b][0] = rot(1.6 * k * sn(fr, 12) * (.35 + jolt), "Y")
    M["lava"][0] = rot(4 * sn(fr, 96), "Z"); M["lava"][1] += V((0, 0, .010 * sn(fr, 48))); M["stream"][2] = 1.06 + .08 * sn(fr, 16); M["stream"][1] += V((0, -.02 * o, -.02 * o)); return M
def build(fr, L):
    x = fr / L; M = still(); level(M, 0); e = lambda a, b: ease((x - a) / (b - a)); bump = lambda a, b: 1 + .07 * math.sin(math.pi * min(max(((x - a) / (b - a) - .6) / .4, 0), 1))
    def rise(b, a, c, way, size=1.): t = e(a, c); M[b][1] = M[b][1] + V(way) * (1 - t); M[b][2] = max(.02, (size + (1 - size) * t) * (bump(a, c) if size < .5 else 1)) if x > a else .02
    M["base"][1] = J["base"] - V((0, 0, .52 * (1 - e(-.06, .22)))); rise("lowR", .14, .36, (0, 0, -.64), .97); rise("lowL", .20, .42, (0, 0, -.64), .97); rise("jaw", .38, .48, (0, .24, -.02), .75); rise("pilR", .42, .50, (.06, .10, -.1), .2); rise("pilL", .46, .54, (-.06, .10, -.1), .2)
    rise("topR", .44, .58, (0, 0, -.46), .93); rise("topL", .50, .64, (0, 0, -.46), .93); rise("skull", .60, .72, (0, .30, -.10), .72); rise("chimA", .66, .76, (0, 0, -.27), .9); rise("chimB", .71, .81, (0, 0, -.27), .9)
    for s, k in SIDES: a = .74 + .05 * (k > 0); t = e(a, a + .12); M["horn" + s][2] = max(.02, t * bump(a, a + .12)); M["horn" + s][0] = rot(-50 * k * (1 - t), "Y")
    for s, k in SIDES:
        a = .86 + .04 * (k > 0); t = e(a, a + .09); M["ban" + s][2] = max(.02, t); M["ban" + s][0] = rot(22 * (1 - t), "X"); M["clo" + s][1] = J["ban" + s] + M["ban" + s][0] @ (J["clo" + s] - J["ban" + s]) * M["ban" + s][2]; M["clo" + s][2] = M["ban" + s][2]; M["clo" + s][0] = M["ban" + s][0]
    for b in ("throat", "stream", "lava"): M[b][2] = 1. if x > .97 else .02
    return M
def fill(fr, L): M = still(); level(M, fr / L); return M


def fall(L):
    P, W, T = [], {}, []
    for o in body:
        gi = {g.index: g.name for g in o.vertex_groups}; own = [gi[max(v.groups, key=lambda g: g.weight).group] for v in o.data.vertices]; co = [o.matrix_world @ v.co for v in o.data.vertices]
        for b, c in zip(own, co): W.setdefault(b, []).append(c)
        T += [[co[i] for i in p.vertices] for p in o.data.polygons if all(own[i] == "base" for i in p.vertices)]
    go = {"chimA": 7, "chimB": 9, "jaw": 11, "skull": 19, "hornR": 12, "hornL": 16, "banR": 12, "banL": 9, "pilR": 20, "pilL": 23, "topR": 18, "topL": 21, "lowR": 999, "lowL": 999}; go["jaw"] = 999
    bpy.ops.rigidbody.world_add(); rw = sc.rigidbody_world; rw.substeps_per_frame = 40; rw.solver_iterations = 40; sc.gravity = (0, 0, -1.9); rw.point_cache.frame_start, rw.point_cache.frame_end = 0, L; hull = {}
    def solid(name, co, faces=None, kind="ACTIVE", shape="CONVEX_HULL", mass=1., shrink=1.):
        me = bpy.data.meshes.new(name); bm = bmesh.new(); c = sum(co, V()) / len(co)
        if faces is None: [bm.verts.new((p - c) * shrink) for p in co]; bmesh.ops.convex_hull(bm, input=bm.verts[:]); [bm.verts.remove(v) for v in [v for v in bm.verts if not v.link_faces]]; bm.to_mesh(me)
        else: me.from_pydata([tuple(p - c) for p in co], [], faces)
        bm.free(); o = bpy.data.objects.new("rb_" + name, me); o.location = c; sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); r = o.rigid_body; r.collision_shape = shape; r.mass = mass; r.friction = .85; r.restitution = .08; r.use_margin = True; r.collision_margin = .004; r.linear_damping = .08; r.angular_damping = .75 if name == "skull" else .45; o.hide_render = True
        mine = list(go).index(name) if name in go else None; r.collision_collections = [(mine is None or i == mine) and not (name == "rocks" and i < len(go) and list(go)[i][:3] == "pil") for i in range(20)]; return o, c      # pieces overlap from the start: each meets only floor and rocks
    q = 6.; solid("floor", [V((x, y, z)) for z in (-.5, 0) for x, y in ((-q, -q), (q, -q), (q, q), (-q, q))], None, "PASSIVE", "BOX"); solid("rocks", [p for t in T for p in t], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(T))], "PASSIVE", "MESH")
    way = {"skull": (26, 4), "jaw": (10, 0), "chimA": (7, -8), "chimB": (9, 9), "hornR": (0, -16), "hornL": (0, 16), "banR": (-6, -16), "banL": (-4, 18), "pilR": (8, -14), "pilL": (8, 14), "topR": (4, -9), "topL": (4, 9), "lowR": (2, -7), "lowL": (2, 7)}      # how the bursting furnace pushes each piece before it lets go: forward, sideways (degrees)
    foot = {b: V((0, .05, .45)) for b in go}; foot.update(skull=V((0, -.12, .95)), jaw=V((0, -.10, .35)), chimA=J["chimA"], chimB=J["chimB"], hornR=J["hornR"], hornL=J["hornL"], banR=J["banR"], banL=J["banL"], lowR=V((-.50, .2, .40)), lowL=V((.50, .2, .40)), topR=V((-.5, .2, .8)), topL=V((.5, .2, .8)))
    def lean(b, fr): u = (min(fr, go[b]) / go[b]) ** 2.2; f, s = way[b]; return rot(f * u, "X") @ rot(s * u, "Y")
    for b in [b for b in go if go[b] < L]:
        o, c = solid(b, W[b] + (W.get("clo" + b[-1], []) if b.startswith("ban") else []), None, "ACTIVE", "CONVEX_HULL", {"low": 8., "top": 6., "sku": 5.}.get(b[:3], 2.), .88 if b[:3] in ("low", "top") else .72 if b[:3] == "pil" else .95); hull[b] = (o, c); o.rotation_mode = "QUATERNION"
        for fr in range(0, go[b] + 1): r = lean(b, fr); up = .05 * (fr / go[b]) ** 2 if b in ("skull", "chimA", "chimB") else 0; o.location = foot[b] + r @ (c - foot[b]) + V((0, 0, up)); o.rotation_quaternion = r.to_quaternion(); o.keyframe_insert("location", frame=fr); o.keyframe_insert("rotation_quaternion", frame=fr)
        o.rigid_body.kinematic = True; o.rigid_body.keyframe_insert("kinematic", frame=0); o.rigid_body.kinematic = False; o.rigid_body.keyframe_insert("kinematic", frame=go[b])
    for fr in range(L + 1):
        sc.frame_set(fr); M = still(); level(M, 0)
        for b, (o, c) in hull.items():
            m = o.matrix_world.copy(); r = m.to_3x3().normalized(); M[b][:2] = [r, m.translation + r @ (J[b] - c)]
            if b.startswith("ban"): k = "clo" + b[-1]; M[k][:2] = [r, M[b][1] + r @ (J[k] - J[b])]
        for s, k in SIDES:                                                 # the two halves of the stump open like a shell and go down between the rocks; the jaw drops into the ring
            t = ease((fr - 16) / 12) * .25 + .75 * min(max((fr - 26) / 24, 0), 1) ** 2; u = ease((fr - 50) / 10) - ease((fr - 56) / 12); a = V((k * .46, .20, .40)); r = rot(k * (34 * t - 2 * u), "Y") @ rot(-6 * t, "X"); M["low" + s][:2] = [r, a + r @ (J["low" + s] - a) + V((k * .03, .02, -.17)) * t]
        t = min(max((fr - 6) / 20, 0), 1) ** 2; r = rot(62 * t, "X"); M["jaw"][:2] = [r, J["jaw"] + V((0, -.16 * t, -.20 * t - .10 * ease((fr - 30) / 70)))]
        s = ease((fr - 4) / 10) * (1 - ease((fr - 34) / 50)); M["lava"][1] = J["lava"] + V((0, 0, -.03 + .11 * s - .10 * ease((fr - 90) / 60))); M["throat"][2] = max(.02, 1 - ease((fr - 8) / 8)); M["stream"][2] = max(.02, 1 - ease(fr / 8)); M["stream"][1] = J["stream"]; P.append(M)
    for o, c in hull.values(): bpy.data.objects.remove(o)
    for n in ("rb_floor", "rb_rocks"): bpy.data.objects.remove(bpy.data.objects[n])
    bpy.ops.rigidbody.world_remove(); print("PART fall, where each piece ends:", {b: tuple(round(x, 2) for x in P[-1][b][1]) for b in go}); return P


only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]; C = {k: v for k, v in CLIPS.items() if not only or k in only[0]}; arm.animation_data_create()
for nme, L in C.items():
    PO = fall(L) if nme == "die_1" else [{"idle_1": idle, "idle_toll": toll, "build_1": build, "fill_1": fill}[nme](fr, L) for fr in range(L + 1)]
    a = bpy.data.actions.new(nme); arm.animation_data.action = a; last = {}
    for fr, M in enumerate(PO):
        pose = {b: Matrix.Translation(h) @ (r @ REST[b].to_3x3()).to_4x4() @ Matrix.Scale(s, 4) for b, (r, h, s) in M.items()}
        for b in names:
            if nme == "fill_1" and b not in ("throat", "stream", "lava") and fr: continue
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
    c = stage(480 if st[0] > 1 else 720, 30); sc.eevee.taa_render_samples = 8; os.makedirs(D + "film", exist_ok=True); aim(c, (-3.2, -7.4, 5.6), (0, -.15, .72)); c.data.lens = 105
    for nme, L in C.items():
        play(nme)
        for fr in range(0, L + 1, st[0] * (3 if L > 100 else 1)): sc.frame_set(fr); sc.render.filepath = f"{D}film/{nme}_{fr:03d}.png"; bpy.ops.render.render(write_still=True)
