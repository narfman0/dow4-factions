"""Bake the army colour zones of a remade building into one picture, in the layout of its finished model.

    blender -b <repo>/out/remake/<model>/<model>.blend --python tools/paint_zones.py -- <out.png> <size> <zones.json>
    blender -b --python tools/paint_zones.py -- <jobs.json>          many in one go: [[blend, out.png, size, zones], ...], for a machine where every start of Blender has to queue

The .blend is the one tools/remake/kit.py saves after unwrapping, so the picture fits the .glb built from it.
zones.json: material name -> 0 (primary), 1 (secondary), 2 (tertiary); a material that is not named keeps its colours.
Red, green and blue of the picture are the three zones, for tools/pack_paint.py.
"""
import json
import os
import sys

import bpy


def bake(out, size, zones):
    S = bpy.context.scene
    obs = [o for o in S.objects if o.type == "MESH" and o.data.uv_layers and len(o.data.materials)]
    ob = max(obs, key=lambda o: len(o.data.polygons))
    im = bpy.data.images.new("zones", size, size, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    seen = {}
    for m in ob.data.materials:
        n, l = m.node_tree.nodes, m.node_tree.links
        z = zones.get(m.name.split(".")[0])
        e = n.new("ShaderNodeEmission")
        e.inputs[0].default_value = [1.0 if i == z else 0.0 for i in range(3)] + [1]
        l.new(e.outputs[0], next(x for x in n if x.type == "OUTPUT_MATERIAL").inputs["Surface"])
        t = n.new("ShaderNodeTexImage")
        t.image = im
        n.active = t
        seen[m.name] = z
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    S.render.engine = "CYCLES"
    S.cycles.device, S.cycles.samples, S.cycles.use_denoising = "CPU", 1, False
    S.render.bake.margin = 6
    S.render.threads_mode, S.render.threads = "FIXED", 6
    bpy.ops.object.bake(type="EMIT")
    im.filepath_raw, im.file_format = out + ".tmp.png", "PNG"
    im.save()
    os.replace(out + ".tmp.png", out)
    print("ZONES", json.dumps(seen), "unknown names:", [k for k in zones if k not in {x.split(".")[0] for x in seen}], flush=True)


A = sys.argv[sys.argv.index("--") + 1:]
if len(A) == 1:
    for blend, out, size, zones in json.load(open(A[0])):
        bpy.ops.wm.open_mainfile(filepath=blend)
        bake(out, size, zones)
else:
    bake(A[0], int(A[1]), json.load(open(A[2])))
