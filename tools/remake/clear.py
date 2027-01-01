"""clear.py: do the guns of a model run through its hull when they turn and tilt? Old beside new, in numbers, no pictures.

    BLENDER -b --factory-startup -P tools/remake/clear.py -- <mapping.json> <model> <old.glb> <new.glb> [step]

Every "aim" entry of mapping.json is turned as plugin/Combat.cs does it: zero = first frame of the firing clip, yaw over the whole arc, tilt at
-15 (a foot soldier right beside the hull; or the gun's "down"), -8, 0, 20 and 45 degrees. A triangle of the gun that cuts a fixed one there but cut nothing at rest (mounts
and turret rings are sunk in on purpose) is a hit. Printed: the worst angle per tilt, how deep the gun's points lie under the other surface (m),
where (x right of the kit's view, y back, z up), and which bones. Lines start with CLEAR."""
import bpy, json, math, re, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args = sys.argv[sys.argv.index("--") + 1:]
spec = json.loads(re.sub(r"^\s*//.*$", "", open(args[0], encoding="utf-8").read(), flags=re.M))["models"][args[1]]
STEP = int(args[4]) if len(args) > 4 else 15


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=path); sc = bpy.context.scene
    A = max((o for o in sc.objects if o.type == "ARMATURE"), key=lambda o: len(o.data.bones))
    for t in A.animation_data.nla_tracks: t.mute = True
    clip = (spec.get("fire") or spec.get("idle"))[0].lower()
    a = next(a for a in bpy.data.actions if a.name.lower().startswith(clip)); A.animation_data.action = a
    A.animation_data.action_slot = next((s for s in a.slots if s.name_display == A.name), a.slots[0]); sc.frame_set(int(a.frame_range[0])); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); V, F, B, n = [], [], [], 0
    for o in sc.objects:
        if o.type != "MESH" or o.name.startswith("Icosphere"): continue
        names = [g.name for g in o.vertex_groups]; own = [names[max(v.groups, key=lambda g: g.weight).group] if v.groups else "" for v in o.data.vertices]
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles()
        V += [e.matrix_world @ v.co for v in me.vertices]; F += [[i + n for i in t.vertices] for t in me.loop_triangles]; B += own; n += len(own); e.to_mesh_clear()
    return np.array(V), np.array(F), np.array(B, object), A


def under(A, name):
    out, todo = set(), [A.data.bones[name]]
    while todo:
        b = todo.pop(); out.add(b.name); todo += list(b.children)
    return out


def rot(axis, deg):
    k = np.array(axis, float); k /= np.linalg.norm(k); c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) * c + s * K + (1 - c) * np.outer(k, k)


for label, path in (("old", args[2]), ("new", args[3])):
    V, F, B, A = load(path); W = A.matrix_world; at = lambda b: np.array((W @ A.pose.bones[b].matrix).translation)
    fb = B[F[:, 0]]
    for p in spec.get("aim", []):
        if p["yaw"] not in A.pose.bones: print("CLEAR", label, "no bone", p["yaw"]); continue
        arc = p.get("arc", 360); arc = 180 if arc >= 180 else arc
        left, right = (180, 180) if arc == 180 else (p.get("left", arc), p.get("right", arc))      # +yaw = to the model's left
        turning = np.isin(B, list(under(A, p["yaw"]))); ft = turning[F[:, 0]]
        if not ft.any(): print("CLEAR", label, p["yaw"], "nothing on it"); continue
        tilting = [(b, np.isin(B, list(under(A, b)))) for b in p.get("pitch", []) if b in A.pose.bones]
        fixed = BVHTree.FromPolygons([Vector(v) for v in V], F[~ft].tolist()); near = F[~ft]; nb = fb[~ft]; mv = F[ft]; mb = fb[ft]
        rest = {i for i, _ in BVHTree.FromPolygons([Vector(v) for v in V], mv.tolist()).overlap(fixed)}
        pivot = at(p["yaw"])
        for tilt in sorted({max(-p.get("down", 30), q) for q in (-15, -8)} | {0, 20, 45}) if tilting else (0,):
            worst, bad = None, []
            for yaw in range(-right, left + 1, STEP if arc > 60 else 5):
                P = V.copy()
                for b, sel in tilting:                       # forward is -y, so a positive tilt (up) turns about -x
                    c = at(b); P[sel] = (P[sel] - c) @ rot((-1, 0, 0), tilt).T + c
                P[turning] = (P[turning] - pivot) @ rot((0, 0, 1), yaw).T + pivot
                hit = [(i, j) for i, j in BVHTree.FromPolygons([Vector(v) for v in P], mv.tolist()).overlap(fixed) if i not in rest]
                if not hit: continue
                deep, where = 0., None
                for i in {i for i, _ in hit}:
                    for v in mv[i]:
                        h = fixed.find_nearest(Vector(P[v]), .8)
                        if h[0] is not None and (Vector(P[v]) - h[0]).dot(h[1]) < 0 and h[3] > deep: deep, where = h[3], P[v]
                bad.append((yaw, round(deep, 2)))
                if worst is None or (deep, len(hit)) > worst[:2]:
                    from collections import Counter
                    worst = (deep, len(hit), yaw, None if where is None else np.round(where, 2).tolist(), Counter(f"{mb[i]} in {nb[j]}" for i, j in hit).most_common(2))
            print("CLEAR", label, p["yaw"], f"{-right}..{left} tilt {tilt:+d}:", "free all round" if worst is None else
                  f"deeper than 0.05 m at {[y for y, q in bad if q > .05]}, worst yaw {worst[2]}: {worst[0]:.2f} m deep at {worst[3]}, {worst[1]} pairs, {worst[4][0][0]}", flush=True)
