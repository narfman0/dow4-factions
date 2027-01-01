"""Same light, same camera, textured and grey: compare GLBs. blender -b -P shots.py -- <out dir> <name=glb[:yaw]> ...
Writes <name>_<view>_<tex|clay>.png and stats.json. Every model is scaled to the same length of its longest side."""
import bpy, json, math, sys
from mathutils import Vector
args = sys.argv[sys.argv.index("--") + 1:]
out, items = args[0], args[1:]
VIEWS = {"front34": (35, 24), "rear34": (145, 28), "game": (35, 45)}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.samples = 32; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1600, 1200
sc.view_settings.view_transform = "Khronos PBR Neutral" if "Khronos PBR Neutral" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.78, 0.82, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
def sun(rx, rz, e):
    l = bpy.data.lights.new("s", "SUN"); l.energy = e; l.angle = 0.15; o = bpy.data.objects.new("s", l); o.rotation_euler = (math.radians(rx), 0, math.radians(rz)); sc.collection.objects.link(o)
sun(50, 60, 4.0); sun(60, -70, 1.2)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 70
clay = bpy.data.materials.new("clay"); clay.use_nodes = True
b = next(n for n in clay.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (0.42, 0.42, 0.44, 1); b.inputs["Roughness"].default_value = 0.65
stats = {}
for it in items:
    name, path = it.split("=", 1); path, _, yaw = path.partition(":"); yaw = float(yaw or 0)
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.animation_data: o.animation_data.action = None if "idle" not in " ".join(a.name.lower() for a in bpy.data.actions) else next(a for a in bpy.data.actions if "idle" in a.name.lower())
    sc.frame_set(1); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); ms = [o for o in new if o.type == "MESH" and not o.name.startswith("Icosphere")]
    root = bpy.data.objects.new("root", None); sc.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    def pts():
        dg.update(); P = []
        for o in ms:
            e = o.evaluated_get(dg); me = e.to_mesh(); step = max(1, len(me.vertices) // 20000); P += [e.matrix_world @ me.vertices[i].co for i in range(0, len(me.vertices), step)]; e.to_mesh_clear()
        return Vector(map(min, *P)), Vector(map(max, *P))
    tris = sum(len(p.vertices) - 2 for o in ms for p in o.data.polygons)
    lo, hi = pts(); size = hi - lo
    root.rotation_euler.z = math.radians(yaw); k = 4 / max(size); root.scale = (k, k, k); bpy.context.view_layer.update()
    lo, hi = pts(); root.location -= Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)); bpy.context.view_layer.update()
    lo, hi = pts(); mid = (lo + hi) / 2; rad = (hi - lo).length / 2
    imgs = sorted({(i.size[0], i.size[1]) for m in {s.material for o in ms for s in o.material_slots if s.material} if m.use_nodes for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and (i := n.image)}, reverse=True)
    stats[name] = {"triangles": tris, "size_LxWxH_rel": [round(x / max(size), 3) for x in size], "meshes": len(ms), "materials": len({s.material.name for o in ms for s in o.material_slots if s.material}), "textures": imgs, "bones": sum(len(o.data.bones) for o in new if o.type == "ARMATURE")}
    for mode in ("tex",):
        sc.view_layers[0].material_override = clay if mode == "clay" else None
        for v, (az, el) in VIEWS.items():
            if mode == "clay" and v != "front34": continue
            a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
            cam.location = mid + d * rad * 3.35; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = f"{out}/{name}_{v}_{mode}.png"; bpy.ops.render.render(write_still=True)
    for o in new + [root]: bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
json.dump(stats, open(out + "/stats.json" if len(items) > 2 else f"{out}/stats_{items[0].split('=')[0]}.json", "w"), indent=1); print("STATS", json.dumps(stats))
