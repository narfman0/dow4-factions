"""hero.blend -> one skinned, decimated, baked mesh, body.blend:  bake.py -- <leader> <tris> <tex> [fast]

Runs monster-forge's export_game.py (decimate per part, unwrap, cage, bake of colour, roughness, metal, glow, normals, occlusion)
with six changes: every part is baked for itself, moved 8 m apart, so that a plate never takes the colour of the trim lying on it (only the
occlusion sees them together), no monster registry, no mirror symmetry in the decimation, the figure keeps facing -Y, output names, the layout of the picture (unwrap.py)."""
import os, sys, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from leader import MF
a = sys.argv[sys.argv.index("--") + 1:]; name, fast = a[0], "fast" in a; OUT = os.environ["LEADER_OUT"]
f = os.path.join(MF, "tools", "build", "export_game.py"); s = open(f).read()
RUBBLE = {"plague_cauldron": 25}        # leaders whose open, rough pieces shrink away when they are smoothed as a body is; then every face got an island of its own: smoothed this many rounds, gently
def sub(old, new, s):
    assert s.count(old) == 1, (s.count(old), old); return s.replace(old, new)
# the sculpt's pictures lie beside it, not in it: without them the bake runs to its end and the figure comes out pink
gone = '''
_gone = [i.filepath for i in bpy.data.images if i.source == "FILE" and i.filepath and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
if _gone: raise SystemExit("pictures of the sculpt are missing: " + ", ".join(_gone))
'''
s = sub('mon = next(r for r in reg if r["id"] == mid)', 'mon = {"size": "large"}', s)
s = sub("md.use_symmetry = True;", "md.use_symmetry = False;", s)
s = sub('R = Matrix.Rotation(math.pi, 4, "Z")', "R = Matrix.Identity(4)", s)
s = sub('d = os.path.join(os.environ.get("MF_OUT") or os.path.join(ROOT, "out", "srd-built"), mid)', f"d = {OUT!r}", s)
s = sub('os.path.join(d, "game.blend")', 'os.path.join(d, "%s")' % ("body_fast.blend" if fast else "body.blend"), s)
s = sub('k = 3.0 if "head" in n else 1.6 if ("hand" in n or "claw" in n) else 1.0', 'k = next((x for q, x in WEIGHT if q in n), 1.0)', s)   # share of the triangles, by part name
s = "WEIGHT = [('head_', 1.2), ('head', 4.5), ('star', 2.6), ('trim', 2.3), ('skull', 1.5), ('finger', 1.5), ('blade', 1.8), ('hand', 1.6), ('fur', 1.6), ('under', .35), ('sole', .3), ('pack', .6), ('hair', 1.3)]\n" + s
apart = """
def _explode(objs):
    for i, o in enumerate(objs): o.data.transform(Matrix.Translation((8.0 * (i % 9 - 4), 8.0 * (i // 9 - 4), 0)))
def _together(o):
    n = len(o.data.vertices); c = np.empty(n * 3); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); c[:, :2] -= np.round(c[:, :2] / 8.0) * 8.0; o.data.vertices.foreach_set("co", c.ravel()); o.data.update()
_explode(parts)
"""
s = sub("def area(o):", apart + "\n\ndef area(o):", s)
s = sub("H = max(_ext[2], 0.5 * max(_ext[0], _ext[1]))", "H = 1.1", s)                                    # reach of the rays: 2.4 cm
s = sub('bake("AO", "ao", False', '[_together(o) for o in (hi, low, cage)]\nbake("AO", "ao", False', s)
zone = '''
if any(n.name == "ZONE" for m in {s.material for s in hi.material_slots if s.material} for n in m.node_tree.nodes):      # how much of the army's three colours a place takes, for .paint
    undo = []
    for m in {s.material for s in hi.material_slots if s.material}:
        nt = m.node_tree; out = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeOutputMaterial" and n.is_active_output); old = out.inputs["Surface"].links[0].from_socket; em = nt.nodes.new("ShaderNodeEmission"); z = nt.nodes.get("ZONE")
        if z: nt.links.new(z.outputs[0], em.inputs["Color"])
        else: em.inputs["Color"].default_value = (0, 0, 0, 1)
        nt.links.new(em.outputs[0], out.inputs["Surface"]); undo.append((nt, em, old, out))
    bake("EMIT", "zone", False, samples=4); unswap(undo)
if has_emission():
'''
s = sub("\nif has_emission():\n", zone, s); s = sub('for name in ("base", "normal", "orm", "emit", "ao"):', 'for name in ("base", "normal", "orm", "emit", "ao", "zone"):', s)
if name in RUBBLE: s = sub("md.iterations = 40; md.lambda_factor = 1.0", "md.iterations = 1; md.lambda_factor = 0.0", s); s = sub("md2.iterations = 20; md2.factor = 0.8", "md2.iterations = %d; md2.factor = 0.5" % RUBBLE[name], s); s = sub("_raw = _a1 < 0.6 * _a0", "_raw = _a1 < 0.15 * _a0", s)
if fast:
    s = sub('os.path.join(d, "hero.blend")', 'os.path.join(d, "hero_fast.blend")', s); s = sub('samples=48', 'samples=12', s)
# the layout of the picture: unwrap.py instead of Blender's own, which left most of the picture empty
TRI = 'import bmesh as _b; _m = _b.new(); _m.from_mesh(low.data); _b.ops.triangulate(_m, faces=_m.faces[:]); _m.to_mesh(low.data); _m.free()\n'
layout = '''
def _layout(me):
    import subprocess
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); f = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", f); p = os.path.join(d, "unwrap.npz")
    np.savez(p, v=v.reshape(-1, 3), f=f.reshape(-1, 3)); r = subprocess.run([os.path.expanduser("~/.cache/xatlas-venv/bin/python"), UNWRAP, p, str(TEX)], capture_output=True, text=True)
    if r.returncode: raise SystemExit("unwrap.py: " + r.stderr[-800:])
    me.uv_layers.active.uv.foreach_set("vector", np.load(p)["uv"].ravel()); me.update(); os.remove(p); log("uv: " + r.stdout.strip())
_layout(low.data)
'''.replace("UNWRAP", repr(os.path.join(HERE, "unwrap.py")))
s = sub("# ---------------------------------------------------------------- 3. UVs\n", gone + TRI, s)
s = sub('bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")\nbpy.ops.uv.average_islands_scale() if hg is None else None\nbpy.ops.uv.pack_islands(rotate=True, margin=0.003)\nbpy.ops.object.mode_set(mode="OBJECT")\n', layout, s)
s = sub("mat = bpy.data.materials.new(f\"{mid}_mat\")", TRI + "mat = bpy.data.materials.new(f\"{mid}_mat\")", s)
s = sub("bpy.ops.wm.save_as_mainfile(", "arm.name = 'rig'; low.name = mid; [i.pack() for i in imgs.values() if not i.packed_file]\nbpy.ops.wm.save_as_mainfile(", s)
sys.argv = sys.argv[:sys.argv.index("--") + 1] + a[:3]
exec(compile(s, f, "exec"), {"__file__": f, "__name__": "__main__"})
import bpy, numpy as np
b = bpy.data.images[f"{name}_base"]; p = np.array(b.pixels[:], np.float32).reshape(-1, 4)[:, :3]; p = p[p.max(1) > .002].mean(1) * 255
print("PART colour 5/50/95 % (stock units: 50/80/140):", np.percentile(p, (5, 50, 95)).round())
