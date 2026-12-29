"""recipe -> hero.blend:  make.py -- <leader> [fast]"""
import bpy, bmesh, sys, os, json, time, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from leader import K
a = sys.argv[sys.argv.index("--") + 1:]; name = a[0]; fast = "fast" in a; OUT = os.environ["LEADER_OUT"]
bpy.ops.wm.read_factory_settings(use_empty=True); K.SCALE = 1.0; K.DROP = 0.0; t = time.time()
sys.path.insert(0, os.path.join(HERE, name))
sp = importlib.util.spec_from_file_location("recipe", os.path.join(HERE, name, "recipe.py")); rec = importlib.util.module_from_spec(sp); sp.loader.exec_module(rec)
R = rec.build(fast); tris, lo, hi = 0, 9., -9.
names = set(R.J)
for o in bpy.data.objects:
    if o.type != "MESH": continue
    n = sum(len(p.vertices) - 2 for p in o.data.polygons); tris += n; z = [(o.matrix_world @ v.co).z for v in o.data.vertices]; lo, hi = min(lo, *z), max(hi, *z)
    bad = {g.name for g in o.vertex_groups} - names
    print("PART", o.name, n, "tris", "UNKNOWN BONES " + str(bad) if bad else ""); assert not bad and len(o.vertex_groups)
used = {g.name for o in bpy.data.objects if o.type == "MESH" for g in o.vertex_groups}
print("PART bones that move nothing:", sorted(names - used))
def cull(keep=("cape", "tabard", "wing", "membrane", "cloth", "hair", "head", "sword", "skirt", "robe")):
    """drop faces nobody can see: every ray out of them meets another surface within 35 cm. Undersides of plates cost half the triangles."""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    obs = [o for o in bpy.data.objects if o.type == "MESH"]; VV, FF, n0 = [], [], 0
    for o in obs: VV += [tuple(v.co) for v in o.data.vertices]; FF += [tuple(i + n0 for i in p.vertices) for p in o.data.polygons]; n0 += len(o.data.vertices)
    B = BVHTree.FromPolygons(VV, FF); g = np.arange(36) + .5; z = 1 - g / 36 * .96; a = g * 2.39996; D = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1); gone = 0; al = 0
    for o in obs:
        al += len(o.data.polygons)
        if any(k in o.name for k in keep + tuple(getattr(rec, "KEEP", ()))): continue
        hid = np.zeros(len(o.data.vertices), bool)
        for v in o.data.vertices:
            q = Vector((0, 0, 1)).rotation_difference(v.normal); p = v.co + v.normal * .003
            for d in D:
                if B.ray_cast(p, q @ Vector(d), .35)[0] is None: break
            else: hid[v.index] = True
        e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2)
        for _ in range(3): seen = ~hid; hid[e[seen[e[:, 0]], 1]] = False; hid[e[seen[e[:, 1]], 0]] = False      # three rings of margin: no ragged edge in sight
        bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); f = [x for x in bm.faces if all(hid[w.index] for w in x.verts)]
        if len(f) < len(bm.faces): bmesh.ops.delete(bm, geom=f, context="FACES"); bm.to_mesh(o.data); gone += len(f)
        bm.free()
    print("PART hidden faces dropped:", gone, "of", al, round(time.time() - t), "s")
if getattr(rec, "CULL", False): cull()
K.finish(os.path.join(OUT, "hero_fast.blend" if fast else "hero.blend"))
print("PART BUILT", name, tris, "tris, z", round(lo, 3), "to", round(hi, 3), round(time.time() - t), "s")
