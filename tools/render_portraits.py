"""Blender script: unit portraits (3/4 front, idle pose) for every model in a pack's pack/mapping.json (or data/mapping.json).

usage: blender -b --python tools/render_portraits.py -- OUT_DIR SIZE ROOT [--heads] [model ...]
Writes OUT_DIR/<model>.png (RGBA, transparent background). Models face glTF +Z (Blender -Y).

--heads: the pack's commanders ("card" of pack.json "heroes") only, head and shoulders, for the lobby. The head is what hangs on
the skeleton's head bone; the picture is a square with the head in its middle, because the lobby cuts the middle out: the closed box
and the collapsed row show 57 % of its width and height, the opened list 43 %, so the head takes 38 % (HEAD).
tools/lobby_heads.json has the values for the models where that is not enough: "<pack id>/<model>": {"bone": name or [names],
"yaw": degrees round the model on top of _cardYaw, "zoom": 1.2 = head larger, "shift": [right, up] of the picture's middle in
head sizes, "up": degrees the camera stands higher, "size": metres of the model file = the head is this large and sits at the bone, for a model whose head hangs on
no bone of its own, "glb": a file under out/ to use instead of the pack's model, "show": its meshes to draw}.
"""
import json
import math
import os
import pathlib
import re
import sys

import bmesh
import bpy
import mathutils

argv = sys.argv[sys.argv.index('--') + 1:]
out_dir = pathlib.Path(argv[0])
size = int(argv[1])
root = pathlib.Path(argv[2])
heads = '--heads' in argv
only = set(argv[3:]) - {'--heads'}
HEAD = 0.38        # the head's part of a --heads picture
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

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pack_models import accepted, remade  # noqa: E402
switched = accepted(str(root))
hand, pack_id = {}, ''
if heads:
    pack = json.loads(re.sub(r'^\s*//.*$', '', (root / 'pack' / 'pack.json').read_text(), flags=re.M))
    pack_id = pack['id']
    commanders = {h.get('card') for h in pack.get('heroes', [])}
    only = (only & commanders or {''}) if only else commanders   # {''}: none of the named models is a commander
    hand = json.loads((pathlib.Path(__file__).resolve().parent / 'lobby_heads.json').read_text())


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
    if os.environ.get('NOSHINE'):          # a broad sheet of cloth catches the studio light and turns white
        sh.show_specular_highlight = False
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


def head_points(objs, arm, want):
    """-> the bones taken for the head, the world positions of the vertices that hang on them (posed)"""
    bones = arm.data.bones if arm is not None else []
    if want:
        roots = [b for b in bones if b.name in want]
    else:
        roots = sorted((b for b in bones if re.search(r'(^|[ _!])head( ?\d+)?$', b.name, re.I)), key=lambda b: (not b.name.lower().startswith('bip01'), len(b.name)))
    dg = bpy.context.evaluated_depsgraph_get()
    for group in ([roots] if want else [[r] for r in roots]):
        names = {b.name for r in group for b in [r, *r.children_recursive]}
        pts = []
        for o in objs:
            if o.type != 'MESH':
                continue
            idx = {g.index for g in o.vertex_groups if g.name in names}
            if not idx:
                continue
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            for v, src in zip(me.vertices, o.data.vertices):
                if sum(g.weight for g in src.groups if g.group in idx) > 0.5:
                    pts.append(ev.matrix_world @ v.co)
            ev.to_mesh_clear()
        if len(pts) > 20:
            return sorted(r.name for r in group), pts
    return [], []


def head_camera(sc, objs, arm, spec, hint):
    """a camera on the head; its picture is wider than what the lobby shows"""
    want = hint.get('bone')
    want = [want] if isinstance(want, str) else want
    if 'size' in hint and arm is not None and want and want[0] in arm.pose.bones:
        at, r = arm.matrix_world @ arm.pose.bones[want[0]].head, hint['size'] / 2
        bones, pts = want[:1], [at + mathutils.Vector(v) * r for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    else:
        bones, pts = head_points(objs, arm, want)
    if not pts:
        return None
    yaw, up = math.radians(spec.get('_cardYaw', 0) + hint.get('yaw', 0)), math.radians(8 + hint.get('up', 0))
    away = mathutils.Matrix.Rotation(yaw, 3, 'Z') @ mathutils.Vector((0.55, -0.83, 0)).normalized()
    away = (away * math.cos(up) + mathutils.Vector((0, 0, math.sin(up)))).normalized()
    turn = (-away).to_track_quat('-Z', 'Y')
    right, top = turn @ mathutils.Vector((1, 0, 0)), turn @ mathutils.Vector((0, 1, 0))

    def span(axis):   # without the outermost vertices: a hair or a crest is no reason to stand further off
        v = sorted(p.dot(axis) for p in pts)
        cut = int(len(v) * 0.02)
        return v[cut], v[-1 - cut]
    (x0, x1), (y0, y1), (z0, z1) = span(right), span(top), span(away)
    size = max(y1 - y0, (x1 - x0) * 0.9)
    sx, sy = hint.get('shift', (0, 0))
    look = right * ((x0 + x1) / 2 + sx * size) + top * ((y0 + y1) / 2 + (sy) * size) + away * ((z0 + z1) / 2)
    frame = size / HEAD / hint.get('zoom', 1)
    cam_data = bpy.data.cameras.new('cam')
    cam_data.lens = 70
    cam_data.clip_start = 0.001
    cam = bpy.data.objects.new('cam', cam_data)
    sc.collection.objects.link(cam)
    cam.location = look + away * (frame * cam_data.lens / cam_data.sensor_width)
    cam.rotation_euler = turn.to_euler()
    sc.camera = cam
    return bones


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
    if name in switched:  # out/remake/accepted.txt: the card shows what the match shows
        glb = pathlib.Path(remade(str(root), name)[0] or glb)
    hint = hand.get(pack_id + '/' + name, {})
    if 'glb' in hint:
        if (root / 'out' / hint['glb']).exists():
            glb = root / 'out' / hint['glb']
        else:
            print('NO FILE', name, 'out/' + hint['glb'], '(tools/lobby_heads.json): the picture shows the pack model')
            hint = {k: v for k, v in hint.items() if k not in ('glb', 'show')}
    if not glb.exists():
        print('NO MODEL', name)
        continue
    sc = setup()
    bpy.ops.import_scene.gltf(filepath=str(glb))
    show_colours()
    objs = list(sc.objects)
    if spec.get('_cardSmooth'):      # mapping "_cardSmooth": rounds of smoothing for a figure whose thinned mesh shades in hard, jagged pieces from close by
        for o in [o for o in objs if o.type == 'MESH']:
            bpy.context.view_layer.objects.active = o
            if o.data.has_custom_normals:
                bpy.ops.mesh.customdata_custom_splitnormals_clear()
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)      # the seams of the picture part the points
            for f in bm.faces:
                f.smooth = True
            for e in bm.edges:
                e.smooth = True
            bm.to_mesh(o.data)
            bm.free()
            m = o.modifiers.new('even', 'SMOOTH')
            m.iterations, m.factor = int(spec['_cardSmooth']), .5
            m = o.modifiers.new('round', 'SUBSURF')
            m.levels = m.render_levels = 2
    arm = next((o for o in objs if o.type == 'ARMATURE'), None)
    idle = spec.get('_cardClip') or (spec.get('idle') or [None])[0]      # an altar is shown full, with its lights
    if arm is not None and spec.get('stages'):                            # the reader leaves the last clip's first frame, for "build" an empty site: the finished building first
        if arm.animation_data:
            arm.animation_data.action = None
        for b in arm.pose.bones:
            b.matrix_basis.identity()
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
    if heads:
        for o in objs:
            if o.type == 'MESH' and 'show' in hint and o.name not in hint['show']:
                o.hide_render = True
        found = head_camera(sc, [o for o in objs if not o.hide_render], arm, spec, hint)
        if not found:
            print('NO HEAD', name, '(name its bone in tools/lobby_heads.json):', ', '.join(b.name for b in arm.data.bones)[:1500] if arm else 'no skeleton')
            continue
        sc.render.filepath = str(out_dir / (name + '.png'))
        bpy.ops.render.render(write_still=True)
        print('PORTRAIT', name, 'head', '+'.join(found))
        continue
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
