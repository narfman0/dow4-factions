"""Blender script: contact sheet of GLBs (front / side / animated pose), Workbench flat light.

usage: blender -b --python tools/render_sheet.py -- OUT.png TILE_PX [--buildings] a.glb b.glb ...
Per model one row: front (rest/idle frame 0), side, and a mid-frame of an attack/move action,
proving textures and skinned animation came through the GLB round trip.
--buildings: 3/4 views from above instead: bind pose (what a clip-less .tyrm shows), the idle clip
at mid-length (what the runtime loops), and the build/construction clip at 45 %.
"""
import math
import pathlib
import sys

import bpy
import mathutils

argv = sys.argv[sys.argv.index('--') + 1:]
out_png = pathlib.Path(argv[0])
tile = int(argv[1])
buildings = '--buildings' in argv[2:]
glbs = [pathlib.Path(p) for p in argv[2:] if p != '--buildings']
tmp = out_png.parent / '_tiles'
tmp.mkdir(parents=True, exist_ok=True)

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


def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light = 'FLAT'
    sh.color_type = 'TEXTURE'
    sh.show_backface_culling = False
    sc.render.resolution_x = sc.render.resolution_y = tile
    sc.render.film_transparent = False
    sc.world = bpy.data.worlds.new('w')
    sc.world.color = (0.18, 0.18, 0.2)
    sh.background_type = 'WORLD'
    sc.render.image_settings.file_format = 'PNG'
    return sc


def world_bbox(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        pts += [ev.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
    if not pts:
        return mathutils.Vector((0, 0, 0)), 1.0
    mn = mathutils.Vector([min(p[i] for p in pts) for i in range(3)])
    mx = mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
    return (mn + mx) / 2, max(max(mx - mn), 1e-3)


def render_view(sc, cam, center, size, yaw, path, elev=0.3, fit=1.1):
    d = size * 3.0
    direction = mathutils.Vector((math.sin(yaw), -math.cos(yaw), elev)).normalized()
    cam.location = center + direction * d
    cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = size * fit
    cam.data.clip_end = d * 4
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


rows = []
for glb in glbs:
    sc = setup_scene()
    bpy.ops.import_scene.gltf(filepath=str(glb))
    show_colours()
    meshes = [o for o in sc.objects if o.type == 'MESH']
    arm = next((o for o in sc.objects if o.type == 'ARMATURE'), None)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    actions = list(bpy.data.actions)
    names = [a.name for a in actions]

    def pick(*keys):
        for k in keys:
            for n in names:
                if n.lower().startswith(k):
                    return bpy.data.actions[n]
        return None

    rest = pick('idle1', 'idle')
    pose = pick('melee1', 'melee', 'attack', 'move1', 'move', 'run') or (actions[0] if actions else None)

    def use(action, frac):
        if arm is None or action is None:
            return 0
        if arm.animation_data is None:
            arm.animation_data_create()
        arm.animation_data.action = action
        if action.slots:
            slot = next((s for s in action.slots if s.target_id_type == 'OBJECT'), action.slots[0])
            arm.animation_data.action_slot = slot
        fs, fe = action.frame_range
        f = int(fs + (fe - fs) * frac)
        sc.frame_set(f)
        return f

    stem = glb.stem
    paths = []
    if buildings:
        if arm is not None and arm.animation_data:
            arm.animation_data.action = None
        for b in (arm.pose.bones if arm else []):
            b.matrix_basis.identity()
        sc.frame_set(0)
        center, size = world_bbox(meshes)
        p = tmp / f'{stem}_bind.png'
        render_view(sc, cam, center, size, math.pi / 4, p, 0.7, 1.6)
        paths.append(('bind pose', p))
        idle = pick('idle_1', 'idle1', 'idle')
        build = pick('build', 'construct', 'drop')
        for label, act, frac, yaw in [('idle', idle, 0.5, -3 * math.pi / 4), ('build', build, 0.45, math.pi / 4)]:
            p = tmp / f'{stem}_{label}.png'
            if act is None:
                render_view(sc, cam, center, size, yaw, p, 0.7, 1.6)  # same bind pose, other side
                paths.append((f'(no {label} clip) bind, other side', p))
                continue
            f = use(act, frac)
            c2, s2 = world_bbox(meshes)
            render_view(sc, cam, c2, max(size, s2), yaw, p, 0.7, 1.6)
            paths.append((f'{act.name} f{f}', p))
        rows.append((stem, len(actions), paths))
        continue
    use(rest, 0.0)
    center, size = world_bbox(meshes)
    for label, yaw in [('front', 0.0), ('side', math.pi / 2)]:
        p = tmp / f'{stem}_{label}.png'
        render_view(sc, cam, center, size, yaw, p)
        paths.append((label, p))
    f = use(pose, 0.45)
    c2, s2 = world_bbox(meshes)
    p = tmp / f'{stem}_anim.png'
    render_view(sc, cam, c2, max(size, s2), math.pi / 4, p)
    paths.append((f'{pose.name if pose else "-"} f{f}', p))
    rows.append((stem, len(actions), paths))

# ---- compose with Pillow (shipped as a wheel with blender_dow; factory reset uninstalls it) --
import addon_utils  # noqa: E402
import site  # noqa: E402
addon_utils.enable('bl_ext.user_default.blender_dow', default_set=True)
for sp in pathlib.Path(bpy.utils.user_resource('EXTENSIONS')).glob('.local/lib/python3*/site-packages'):
    site.addsitedir(str(sp))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

label_h = 22
W = tile * 3
H = len(rows) * (tile + label_h)
sheet = Image.new('RGB', (W, H), (30, 30, 30))
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype('/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf', 15)
except OSError:
    font = ImageFont.load_default()
for r, (stem, nact, paths) in enumerate(rows):
    y = r * (tile + label_h)
    for c, (label, p) in enumerate(paths):
        im = Image.open(p).convert('RGB').resize((tile, tile))
        sheet.paste(im, (c * tile, y + label_h))
        txt = f'{stem}  ({nact} anims)  {label}' if c == 0 else label
        draw.text((c * tile + 4, y + 3), txt, fill=(235, 235, 235), font=font)
sheet.save(out_png)
print('SHEET_OK', out_png, len(rows))
