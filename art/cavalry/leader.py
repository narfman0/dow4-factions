"""The leader of the riders: the finished rider with a brush crest across his helmet and a torn pennon under the head of the lance: blender -b -P leader.py -- <rider's work dir> <crest.glb> <out dir>
Both take their colour from quiet places of the rider's own picture (crest: black leather, pennon: coat cloth, so that it follows the army's colour), so there is one set of pictures for both figures."""
import bpy, math, os, sys
import numpy as np
from mathutils import Matrix, Vector
R, CREST, OUT = (os.path.abspath(x) for x in sys.argv[sys.argv.index("--") + 1:][:3]); NAME = "krieg_rider_leader"; V = Vector
bpy.ops.wm.open_mainfile(filepath=os.path.join(R, "build", "rigged.blend")); sc = bpy.context.scene; arm = next(o for o in sc.objects if o.type == "ARMATURE"); L = next(o for o in sc.objects if o.type == "MESH"); gi = {g.index: g.name for g in L.vertex_groups}
def of(bone): return np.array([v.co[:] for v in L.data.vertices if any(gi[g.group] == bone and g.weight > .6 for g in v.groups)])
pic = {n: np.array(bpy.data.images.load(os.path.join(R, "build", "textures", n + ".png"), check_existing=False).pixels[:], np.float32).reshape(2048, 2048, 4)[..., :3] for n in ("base", "zone")}
def quiet(want, army, B=72):
    """the calmest square of the picture with this brightness that is the army's colour, or nobody's"""
    best = None
    for y in range(0, 2048 - B, 24):
        for x in range(0, 2048 - B, 24):
            b = pic["base"][y:y + B, x:x + B].mean(-1); z = pic["zone"][y:y + B, x:x + B]; ok = z[..., 0].mean() > .8 if army else z.max() < .15
            if b.min() > .02 and ok: c = abs(b.mean() - want) + b.std() * 2; best = min(best or (9,), (c, x, y))
    print("PART quiet place", best); return (best[1] + 6) / 2048, (best[2] + 6) / 2048, (B - 12) / 2048
def dress(o, bone, patch, uv=None):
    u0, v0, s = patch; q = np.array([v.co[:] for v in o.data.vertices]); lo, hi = q.min(0), q.max(0); ax = np.argsort(-(hi - lo))[:2]; [o.data.uv_layers.remove(x) for x in list(o.data.uv_layers)]; l = o.data.uv_layers.new(name=L.data.uv_layers[0].name)
    for lp in o.data.loops: p = (q[lp.vertex_index] - lo)[ax] / (hi - lo)[ax]; l.data[lp.index].uv = (u0 + p[0] * s, v0 + p[1] * s)
    o.data.materials.clear(); o.data.materials.append(L.data.materials[0]); o.vertex_groups.clear(); o.vertex_groups.new(name=bone).add(list(range(len(q))), 1, "REPLACE"); return o
head = of("bip01 head "); top = head[head[:, 2] > np.quantile(head[:, 2], .97)]; c = top.mean(0); print("PART helmet top", c.round(3), "head", head.min(0).round(2), head.max(0).round(2))
had = set(sc.objects); bpy.ops.import_scene.gltf(filepath=os.path.realpath(CREST)); new = [o for o in sc.objects if o not in had]; o = next(x for x in new if x.type == "MESH"); o.data.transform(Matrix.Rotation(math.radians(-90), 4, "Z") @ o.matrix_world); o.parent = None; o.matrix_world = Matrix.Identity(4); [bpy.data.objects.remove(x) for x in new if x is not o]
bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; m = o.modifiers.new("m", "WELD"); m.merge_threshold = 1e-4; bpy.ops.object.modifier_apply(modifier="m"); m = o.modifiers.new("m", "DECIMATE"); m.ratio = 600 / len(o.data.polygons); bpy.ops.object.modifier_apply(modifier="m")
q = np.array([v.co[:] for v in o.data.vertices]); k = .27 / np.ptp(q[:, 0]); mid = (q.min(0) + q.max(0)) / 2; o.data.transform(Matrix.Translation(V((c[0], c[1], head[:, 2].max() - .065))) @ Matrix.Scale(k, 4) @ Matrix.Translation((-mid[0], -mid[1], -q[:, 2].min()))); dress(o, "bip01 head ", quiet(.10, False))
# the pennon: a strip with two torn tails and a slight wave, two-sided; it hangs down along the shaft, so it trails back when the lance is lowered and does not stand up like a fin
lance = of("energie_lance"); tip = lance[:, 2].max(); ax = np.median(lance[lance[:, 2] > tip - .9], 0); z0, high, long = tip - .62, .30, .62; n, m = 12, 6; P = []; F = []
for i in range(n + 1):
    t = i / n
    for j in range(m + 1):
        s = j / m * 2 - 1; cut = max(0, (t - .55) / .45); gap = .5 * cut; s2 = math.copysign(gap + (1 - gap) * abs(s), s) if s else 0.; ragged = .035 * math.sin(7 * s + 11 * t) * cut; along, over = long * t + ragged, high / 2 * (s2 + 1) * (1 - .25 * t); P.append((ax[0] + .035 * math.sin(5.2 * t + .5 * s) * t, ax[1] + .012 + along * .42 + over * .55, z0 + .16 - along * .9 + over * .2))
for i in range(n):
    for j in range(m):
        if i >= n * .55 and j in (m // 2 - 1, m // 2): continue
        a = i * (m + 1) + j; F += [(a, a + 1, a + m + 2, a + m + 1)]
me = bpy.data.meshes.new("pennon"); me.from_pydata(P, [], F); w = bpy.data.objects.new("pennon", me); sc.collection.objects.link(w); bpy.ops.object.select_all(action="DESELECT"); w.select_set(True); bpy.context.view_layer.objects.active = w; x = w.modifiers.new("m", "SOLIDIFY"); x.thickness = .006; bpy.ops.object.modifier_apply(modifier="m"); x = w.modifiers.new("m", "TRIANGULATE"); bpy.ops.object.modifier_apply(modifier="m"); dress(w, "energie_lance", quiet(.22, True, 48))
bpy.ops.object.select_all(action="DESELECT"); [x.data.shade_smooth() for x in (o, w)]; [x.select_set(True) for x in (o, w, L)]; bpy.context.view_layer.objects.active = L; bpy.ops.object.join(); L.name = NAME; print("PART triangles", len(L.data.polygons))
for t in arm.animation_data.nla_tracks: t.mute = False
arm.animation_data.action = None; sc.frame_set(0)
for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0)
bpy.ops.object.select_all(action="DESELECT"); L.select_set(True); arm.select_set(True); os.makedirs(OUT, exist_ok=True); bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, NAME + ".glb"), use_selection=True, export_animation_mode="NLA_TRACKS", export_yup=True); print("PART", NAME + ".glb")
