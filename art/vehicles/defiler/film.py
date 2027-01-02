"""film.py -- <v_defiler.blend> <out folder> clip:seconds:azimuth:elevation:distance ... : frames of the clips at 15 a second, clip after clip, for a film (ffmpeg); needs a graphics card, on the processor a picture takes half a minute. A loop clip may run longer than it is; the walk passes over a marked floor
at the speed it is made for, so that a sliding foot would show."""
import bpy, sys, math, os
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); sc = bpy.context.scene; out = a[1]; os.makedirs(out, exist_ok=True); arm = bpy.data.objects["rig"]; SPEED = float(os.environ.get("SPEED") or 6.8)
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 24; sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
w = bpy.data.worlds.new("w2"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.50, .55, .62, 1)
for rx, rz, e in ((45, 40, 4), (60, -70, 1.2), (55, 180, 1)): l = bpy.data.lights.new("s", "SUN"); l.energy = e; x = bpy.data.objects.new("s", l); x.rotation_euler = (math.radians(rx), 0, math.radians(rz)); sc.collection.objects.link(x)
bpy.ops.mesh.primitive_plane_add(size=400); fl = bpy.context.object; m = bpy.data.materials.new("floor"); m.use_nodes = True; t = m.node_tree; ck = t.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 200; ck.inputs["Color1"].default_value = (.20, .185, .165, 1); ck.inputs["Color2"].default_value = (.245, .23, .205, 1); t.links.new(ck.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"]); t.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1; fl.data.materials.append(m)
cd = bpy.data.cameras.new("c"); cd.lens = 50; cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam; arm.animation_data_create()
for s in a[2:]:
    n, secs, az, el, dist = s.split(":"); az, el = math.radians(float(az)), math.radians(float(el)); act = bpy.data.actions[n]; arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]; T = act.frame_range[1]; loop = n.startswith(("idle", "run", "fire")); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); cam.location = Vector((0, -.4, 1.9)) + d * float(dist); cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    for i in range(int(float(secs) * 15)):
        p = f"{out}/{n}_{i:04d}.jpg"; fr = i * 2; fr = fr % T if loop else min(fr, T)
        if os.path.exists(p): continue
        sc.frame_set(int(fr), subframe=fr % 1); fl.location.y = (i / 15 * SPEED) % 4 if n == "run_1" else 0; sc.render.filepath = p; bpy.ops.render.render(write_still=True)
print("PART frames", a[2:])
