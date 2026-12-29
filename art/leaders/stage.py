"""Light, floor and camera for the pictures of the leaders. Reads D (output folder) and BODY (blend file) from the caller."""
import bpy, os, sys, math
from mathutils import Vector
V = Vector
bpy.ops.wm.open_mainfile(filepath=D + BODY); sc = bpy.context.scene
def stage(res, ground=18):
    sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.46, .49, .55, 1); b.inputs[1].default_value = 1.0
    for rot, en, col in (((.75, .15, .5), 5, (1, .95, .88)), ((1.1, 0, -1.2), 2, (.8, .88, 1)), ((-.9, .2, .3), 2.5, (.9, .93, 1))):
        l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); l.data.energy = en; l.data.color = col; l.rotation_euler = rot; sc.collection.objects.link(l)
    bpy.ops.mesh.primitive_plane_add(size=ground, location=(0, 0, 0)); g = bpy.context.object; g.name = "ground"
    m = bpy.data.materials.new("g"); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (.17, .16, .15, 1); p.inputs["Roughness"].default_value = 1; g.data.materials.append(m)
    c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 70
    sc.render.resolution_x = sc.render.resolution_y = res; sc.eevee.taa_render_samples = 16; return c
def aim(c, eye, at): c.location = V(eye); c.rotation_euler = (V(at) - c.location).to_track_quat("-Z", "Y").to_euler()
