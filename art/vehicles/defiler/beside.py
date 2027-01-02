"""beside.py -- <old.glb> <scale> <new.glb> <scale> <out folder>: today's model and the new one, each alone, same place, light and camera, in the size of the game (scale = height in pack/mapping.json : height of the resting model); standing (idle_1). beside_sheet.py makes the page."""
import bpy, sys, math, os
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; out = a[4]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 48; sc.view_settings.view_transform = "Khronos PBR Neutral"; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .66, .72, 1)
for rx, rz, e in ((45, 40, 4), (60, -70, 1.2), (55, 180, 1)): l = bpy.data.lights.new("s", "SUN"); l.energy = e; x = bpy.data.objects.new("s", l); x.rotation_euler = (math.radians(rx), 0, math.radians(rz)); sc.collection.objects.link(x)
bpy.ops.mesh.primitive_plane_add(size=300); fl = bpy.context.object; m = bpy.data.materials.new("floor"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.23, .21, .185, 1); b.inputs["Roughness"].default_value = 1; fl.data.materials.append(m); cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; G = {}
for tag, path, h in (("old", a[0], float(a[1])), ("new", a[2], float(a[3]))):
    was, acts = set(sc.objects), set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=path); ob = [o for o in sc.objects if o not in was]; ms = [o for o in ob if o.type == "MESH" and not o.name.startswith("Icosphere")]
    for o in ob:
        if o.name.startswith("Icosphere"): o.hide_render = True
    k = h; e = bpy.data.objects.new(tag, None); sc.collection.objects.link(e); [setattr(o, "parent", e) for o in ob if not o.parent]; e.scale = (k, k, k); rig = next(o for o in ob if o.type == "ARMATURE"); act = next(x for x in bpy.data.actions if x not in acts and "idle_1" in x.name); rig.animation_data_create()
    for t in rig.animation_data.nla_tracks: t.mute = True
    rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]; G[tag] = [o for o in ms if not o.hide_render]
sc.frame_set(0)
for tag in G:
    for t, ms in G.items(): [setattr(o, "hide_render", t != tag) for o in ms]
    for n, az, el, lens, dist, res in (("front", -35, 13, 50, 15.5, (1150, 800)), ("back", 145, 16, 50, 15.5, (1150, 800)), ("side", 90, 6, 50, 15.5, (1150, 800)), ("above", -30, 45, 50, 15.5, (1150, 800)), ("game", -30, 45, 48.5, 105, (230, 160))):
        x, e = math.radians(az), math.radians(el); d = Vector((math.sin(x) * math.cos(e), -math.cos(x) * math.cos(e), math.sin(e))); cam.location = Vector((0, -.4, 2.0)) + d * dist; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens * (1920 / res[0] if n == "game" else 1); cd.sensor_width = 36; cd.clip_end = 1000; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f"{out}/{tag}_{n}.png"; bpy.ops.render.render(write_still=True); print("PART", tag, n)
