"""Blender script: unit portraits (3/4 front, idle pose) for every model in a pack's pack/mapping.json (or data/mapping.json).

usage: blender -b --python tools/render_portraits.py -- OUT_DIR SIZE ROOT
Writes OUT_DIR/<model>.png (RGBA, transparent background). Models face glTF +Z (Blender -Y).
"""
import json
import math
import pathlib
import re
import sys

import bpy
import mathutils

argv = sys.argv[sys.argv.index('--') + 1:]
out_dir = pathlib.Path(argv[0])
size = int(argv[1])
root = pathlib.Path(argv[2])
only = set(argv[3:])
out_dir.mkdir(parents=True, exist_ok=True)
# a pack repo keeps its table in pack/ and its converted models in out/glb/
mpath = root / 'pack' / 'mapping.json'
if not mpath.exists():
    mpath = root / 'data' / 'mapping.json'
mapping = json.loads(re.sub(r'^\s*//.*$', '', mpath.read_text(), flags=re.M))
# a mapping drafted before a model was taken out of pack/sources.json may still list it: no picture for it
known = None
spath = root / 'pack' / 'sources.json'
if spath.exists():
    try:
        known = set(json.loads(re.sub(r'^\s*//.*$', '', spath.read_text(), flags=re.M)).get('models', {}))
    except ValueError:
        known = None

def show_colours():
    """Workbench draws a material's active picture, and an import leaves the last one active (a glow map draws a black
    model): make it the one that feeds the base colour."""
    for m in bpy.data.materials:
        nt = m.node_tree
        for n in (nt.nodes if nt else []):
            links = n.inputs['Base Color'].links if n.bl_idname == 'ShaderNodeBsdfPrincipled' else []
            for l in links:
                src = l.from_node
                while src.bl_idname != 'ShaderNodeTexImage':
                    up = [k for i in src.inputs for k in i.links]
                    if not up:
                        break
                    src = up[0].from_node
                if src.bl_idname == 'ShaderNodeTexImage':
                    for o in nt.nodes:
                        o.select = False
                    src.select = True
                    nt.nodes.active = src


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light = 'STUDIO'
    sh.color_type = 'TEXTURE'
    sh.show_backface_culling = False
    sh.show_cavity = True
    sh.cavity_type = 'BOTH'
    sh.show_shadows = True
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    return sc


def bbox(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    mn = mathutils.Vector((1e9, 1e9, 1e9))
    mx = -mn
    for o in objs:
        if o.type != 'MESH':
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        for v in me.vertices:
            w = ev.matrix_world @ v.co
            mn = mathutils.Vector(map(min, mn, w))
            mx = mathutils.Vector(map(max, mx, w))
        ev.to_mesh_clear()
    return mn, mx


for name, spec in mapping['models'].items():
    if only and name not in only:
        continue
    if known is not None and name not in known:
        print('NO MODEL', name, '(no longer in pack/sources.json: left out)')
        continue
    glb = root / 'out' / 'surface' / (spec.get('source', name) + '.glb')  # with its surface maps, if made
    if not glb.exists():
        glb = root / 'out' / 'glb' / (spec.get('source', name) + '.glb')
    if not glb.exists():
        glb = root / 'out' / 'ua' / (spec.get('source', name) + '.glb')
    if not glb.exists():
        print('NO MODEL', name)
        continue
    sc = setup()
    bpy.ops.import_scene.gltf(filepath=str(glb))
    show_colours()
    objs = list(sc.objects)
    arm = next((o for o in objs if o.type == 'ARMATURE'), None)
    idle = (spec.get('idle') or [None])[0]
    if arm is not None and idle and idle in bpy.data.actions:
        act = bpy.data.actions[idle]
        arm.animation_data_create()
        arm.animation_data.action = act
        try:
            slots = [s for s in act.slots if s.identifier.startswith('OB')]
            if slots:
                arm.animation_data.action_slot = slots[0]
        except AttributeError:
            pass
        sc.frame_set(int(act.frame_range[0]) + 5)
    mn, mx = bbox(objs)
    c = (mn + mx) / 2
    h = mx.z - mn.z
    ext = max(mx.x - mn.x, mx.y - mn.y, h)
    # portrait: focus on the upper body
    look = mathutils.Vector((c.x, c.y, mn.z + h * 0.55))
    cam_data = bpy.data.cameras.new('cam')
    cam_data.lens = 70
    cam = bpy.data.objects.new('cam', cam_data)
    sc.collection.objects.link(cam)
    d = ext * 2.4
    # mapping "_cardYaw": degrees to walk round the model, for an idle that looks away from the usual side
    side = mathutils.Matrix.Rotation(math.radians(spec.get('_cardYaw', 0)), 3, 'Z') @ mathutils.Vector((d * 0.55, -d * 0.83, 0))
    cam.location = look + side + mathutils.Vector((0, 0, h * 0.35))
    cam.rotation_euler = (look - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    sc.render.filepath = str(out_dir / (name + '.png'))
    bpy.ops.render.render(write_still=True)
    print('PORTRAIT', name, round(h, 2))
