"""Blender script: DoW1 .whm (via amorgun/blender_dow) -> GLB with all animations.

Run (see notes/ua-tyranids.md for the exact env):
  blender -b --python tools/ua_convert.py -- MOD_FOLDER WHM OUT_GLB [--teamcolour F] [--bake-size N]
                                               [--vis a,b] [--xref "src.whm=anim,anim;..."] [--alpha auto|ignore] [--bake each|all] [--hide a,b | --show a,b]
                                               [--clips a,b] [--job FILE]

--job FILE: a JSON file with "show", "hide", "vis" and "clips" lists (tools/draft_art.py writes it from a pack's
sources.json; format in tools/ua_select.py). Its lists replace the comma options of the same name, and its names
are whole strings matched as the model spells them, so names with spaces or commas work. "clips": [] (or the old
--clips none) exports no animation.
The shadow copy of a mesh (<mesh>_shadow) is left out unless a show list names it. Every selection that did not do what was asked
prints a line starting UA_CONVERT_WARN (names not in the model, a list that matched nothing, the default look
replaced by "export everything", clips that do not exist), and so does a material whose baked picture came out
black ("UA_CONVERT_WARN black bake <material>") or failed to bake.

Writes OUT_GLB (meshes visible in the idle animation), OUT_GLB with
_allparts suffix when some meshes are hidden by default (every mesh), and a
sidecar OUT.json with bones, triangles, animations, per-animation mesh
visibility and loader warnings.
"""
import json
import pathlib
import sys
import time
import types

import addon_utils
import bpy
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ua_select  # noqa: E402

# Part of every model's stamp (tools/pack_convert.sh reads this line with grep): bump it whenever a change here
# alters what a conversion writes, so the next build converts every model again.
# 2: shadow copies left out, job files (name lists), no-animation export, warnings for selections and black bakes
CONVERTER_VERSION = "2"

argv = sys.argv[sys.argv.index('--') + 1:]
mod_folder, whm_path, out_glb = map(pathlib.Path, argv[:3])
opts = dict(zip(argv[3::2], argv[4::2]))
job = ua_select.load_job(opts['--job']) if opts.get('--job') else {}
warned = []


def warn(msg):
    """Something that was asked for did not happen: into the log (pack_convert.sh counts these) and the report."""
    warned.append(msg)
    messages.append('WARN: ' + msg)
    print('UA_CONVERT_WARN', msg, flush=True)


teamcolour = opts.get('--teamcolour')
max_bake = int(opts.get('--bake-size', '1024'))
bake_mode = opts.get('--bake', 'each')  # each = one bake per material (Tyranid set); all = one bake for everything
alpha_mode = opts.get('--alpha', 'auto')  # auto = diffuse alpha is opacity when it dips below 0.5; ignore = opaque

addon_utils.enable('bl_ext.user_default.blender_dow', default_set=True)
from bl_ext.user_default.blender_dow import importer  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.blender_dow', default_set=True)
scene = bpy.context.scene
t0 = time.time()


# ---- cameras an animation moves but the model lacks ------------------------
# blender_dow's animation reader looks each camera of a clip up by name and keys it without checking that it found
# one. A model's own clips name its own cameras, but a clip borrowed through --xref names the lender's: the Space
# Marine force commander's sync_kill_7 moves "killcam_1", and a model that borrows it and has no camera of its own
# died with "'NoneType' object has no attribute 'animation_data'". While a clip loads, a camera that is not there is
# answered with a stand-in that takes the keys and keeps none, and the slot the reader made for it in the clip is
# removed again; the clip keeps its bone and mesh tracks. A clip whose cameras all exist loads exactly as before.
class AbsentCamera:
    """Stands in for a camera object the model does not have."""

    def __init__(self, name):
        self.name = name
        self.animation_data = None
        self.location = (0.0, 0.0, 0.0)

    def animation_data_create(self):
        self.animation_data = types.SimpleNamespace(action=None, action_slot=None)

    @property
    def rotation_quaternion(self):
        import mathutils
        return mathutils.Quaternion()

    @rotation_quaternion.setter
    def rotation_quaternion(self, value):
        pass

    def keyframe_insert(self, *args, **kwargs):
        return False


class CameraGuard(dict):
    """The loader's camera table while one clip loads: a name it does not hold gets a stand-in."""

    def __init__(self, own):
        super().__init__(own)
        self.absent = []

    def get(self, name, default=None):
        cam = dict.get(self, name)
        if cam is None:
            cam = AbsentCamera(name)
            self.absent.append(cam)
        return cam


camera_skips = []  # (clip, camera) for every camera track that was dropped


def guard_cameras(loader_class):
    read = loader_class.CH_FOLDANIM

    def CH_FOLDANIM(self, reader):
        own = self.created_cameras
        guard = self.created_cameras = CameraGuard(own)
        try:
            read(self, reader)
        finally:
            self.created_cameras = own
            for cam in guard.absent:
                data = cam.animation_data
                action = getattr(data, 'action', None)
                try:
                    action.slots.remove(data.action_slot)
                except Exception:  # an empty slot left in the clip is harmless: nothing is keyed on it
                    pass
                camera_skips.append((getattr(action, 'name', '?'), cam.name))

    loader_class.CH_FOLDANIM = CH_FOLDANIM


guard_cameras(importer.WhmLoader)


# ---- load the model ---------------------------------------------------------

def load_model(strict):
    with whm_path.open('rb') as f:
        reader = importer.ChunkReader(f)
        ld = importer.WhmLoader(mod_folder, load_wtp=bool(teamcolour), stric_mode=strict, context=bpy.context)
        ld.load(reader)
        if teamcolour:
            ld.apply_teamcolor(ld.load_teamcolor(teamcolour))
    return ld


strict_note = []
try:
    loader = load_model(True)
except AssertionError as e:  # e.g. THB gargoyle: non-zero reserved field in a mesh chunk
    strict_note.append(f'NOTE: strict load failed ({e}); reloaded with stric_mode=False')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable('bl_ext.user_default.blender_dow', default_set=True)
    loader = load_model(False)
    scene = bpy.context.scene


def load_xrefs(ld, spec):
    """Animations the model borrows from other models (.whe XREF; blender_dow leaves them out).
    spec = "src.whm=anim,anim;src2.whm=anim". The keys are absolute bone transforms, so feeding the
    source file's FOLDANIM chunks to this model's loader poses this model's own skeleton by bone name."""
    done = []
    for part in filter(None, spec.split(';')):
        src, _, names = part.partition('=')
        want = {x.lower() for x in names.split(',') if x}
        have = {a.name.lower() for a in bpy.data.actions}
        with open(src, 'rb') as f:
            reader = importer.ChunkReader(f)
            reader.skip_relic_chunky()
            header = reader.read_header()
            if header.typeid == 'DATAFBIF':
                reader.skip(header.size)
                reader.read_header('FOLDRSGM')
            spots = []
            for ch in reader.iter_chunks():
                if ch.typeid == 'FOLDANIM' and (not want or ch.name.lower() in want) and ch.name.lower() not in have:
                    spots.append((ch.name, reader.stream.tell()))
                reader.skip(ch.size)
            for name, pos in spots:
                reader.stream.seek(pos)
                ld.CH_FOLDANIM(reader)
                done.append(name)
    if ld.armature_obj.pose is not None:   # same clean-up WhmLoader.load does after its own animations
        for bone in ld.armature_obj.pose.bones:
            bone.matrix_basis.identity()
    for mesh in ld.created_meshes.values():
        mesh.color[3] = 1.
    return done


xref_loaded = load_xrefs(loader, opts['--xref']) if opts.get('--xref') else []
messages = strict_note + [f'{lvl}: {msg}' for lvl, msg in loader.messages]
if opts.get('--xref'):
    messages.append(f'NOTE: {len(xref_loaded)} XREF animations loaded from other models')
if camera_skips:
    warn('clips that move a camera this model does not have (the camera track is skipped, the clip keeps its bone '
         'tracks): ' + ', '.join(f'{clip} ({cam})' for clip, cam in camera_skips[:12])
         + (f' and {len(camera_skips) - 12} more' if len(camera_skips) > 12 else ''))

arm = loader.armature_obj
arm.hide_set(False)
meshes = [o for o in scene.objects if o.type == 'MESH']


def tri_count(objs):
    return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)


# ---- per-animation info and mesh visibility -------------------------------
def fcurve_value(action, slot, data_path, frame, index=0):
    from bpy_extras import anim_utils
    cb = anim_utils.action_get_channelbag_for_slot(action, slot)
    if cb is None:
        return None
    for fc in cb.fcurves:
        if fc.data_path == data_path and fc.array_index == index:
            return fc.evaluate(frame)
    return None


anims = []
for act in bpy.data.actions:
    fs, fe = act.frame_range
    fps = float(act.get('fps', 30.0))
    vis = {}
    for slot in act.slots:
        if slot.target_id_type != 'OBJECT' or slot.name_display == 'Skeleton':
            continue
        name = slot.name_display
        inv = fcurve_value(act, slot, '["force_invisible"]', 0)
        alpha = fcurve_value(act, slot, 'color', 0, 3)
        vis[name] = {'force_invisible': bool(inv) if inv is not None else None,
                     'alpha0': None if alpha is None else round(alpha, 3)}
    anims.append({'name': act.name, 'frames': int(round(fe - fs)) + 1, 'fps': round(fps, 3),
                  'seconds': round((fe - fs + 1) / fps, 3) if fps else None, 'mesh_visibility': vis})

idle = None
# own animations first: a borrowed (XREF) idle carries the lender's mesh list and would hide this model's body
_borrowed = {n.lower() for n in xref_loaded}
names = [a['name'] for a in anims if a['name'].lower() not in _borrowed] + \
        [a['name'] for a in anims if a['name'].lower() in _borrowed]
for cand in names:
    if cand.lower() == 'idle':
        idle = cand
if idle is None:
    idle = next((n for n in names if 'idle' in n.lower() and 'combat' not in n.lower()), None) \
        or next((n for n in names if 'idle' in n.lower()), None)


def hidden_in(anim_name):
    a = next(x for x in anims if x['name'] == anim_name)
    out = set()
    for mname, v in a['mesh_visibility'].items():
        if v['force_invisible'] or (v['alpha0'] is not None and v['alpha0'] <= 0.01):
            out.add(mname.lower())
    return out


hidden_default = hidden_in(idle) if idle and idle.lower() not in _borrowed else set()


# ---- .whe (Object Editor events file): motions, clauses, conditions, events --
def read_whe(path):
    import re
    import struct
    res = {'motions': {}, 'clauses': {}, 'conditions': {}, 'events': [], 'actions': []}
    if path is None or not path.exists():
        return None
    data = path.read_bytes()
    pos = data.find(b'Relic Chunky')
    pos = pos + 24 if pos >= 0 else 0  # magic(16) + version(4) + platform(4)

    def strings(b):
        return [s.decode('latin1') for s in re.findall(rb'[\x20-\x7e]{2,}', b)]

    def walk(start, end):
        p = start
        while p + 20 <= end:
            kind, cid = data[p:p + 4], data[p + 4:p + 8]
            if kind not in (b'FOLD', b'DATA'):
                break
            _ver, size, nlen = struct.unpack_from('<3I', data, p + 8)
            name = data[p + 20:p + 20 + nlen].rstrip(b'\0').decode('latin1')
            body = p + 20 + nlen
            if kind == b'FOLD':
                walk(body, body + size)
            else:
                payload = data[body:body + size]
                toks = strings(payload)
                if cid == b'MTON':
                    res['motions'][name] = toks
                elif cid == b'CLAS':
                    res['clauses'][name] = toks
                elif cid == b'COND':
                    res['conditions'][name] = toks
                elif cid == b'EVNT':
                    res['events'].append(name)
                elif cid == b'ACTS':
                    res['actions'] = toks
            p = body + size
    walk(pos, len(data))
    return res


whe_path = next((p for p in whm_path.parent.iterdir()
                 if p.stem.lower() == whm_path.stem.lower() and p.suffix.lower() == '.whe'), None)
whe = read_whe(whe_path)
anim_names = {a['name'] for a in anims}
if whe:
    whe['motion_anims'] = {m: [t for t in toks if t in anim_names] for m, toks in whe['motions'].items()}

# ---- mesh selection: vis animations, show/hide lists, shadow copies ---------
vis_anims = sorted(n for n in anim_names if n.lower().startswith('vis_'))
# the vis_* animations asked for: the job file's list (whole names), else the comma option
vis_exact = 'vis' in job
vis_asked = job['vis'] if vis_exact else (ua_select.split_csv(opts['--vis']) if opts.get('--vis') else None)
vis_names = list(vis_asked) if vis_asked else []
_guess = not vis_asked and opts.get('--vis') is None  # an empty --vis still means "no guessed vis animation"
if _guess and vis_anims and whe:
    # Clause "vis_x | hardpoint | weapon | default weapon": the one where weapon == default is the stock look.
    for cname, toks in whe['clauses'].items():
        if cname.lower().startswith('vis_') and len(toks) >= 2 and toks[-1] == toks[-2]:
            cand = whe['motion_anims'].get(cname) or ([cname] if cname in anim_names else [])
            if cand:
                vis_names = [cand[0]]
                break
if _guess and not vis_names and vis_anims:
    vis_names = [vis_anims[0]]
if not vis_asked:
    # base-body vis anims (DoW2-style rigs) always belong to the default look
    base = [n for n in vis_anims if n.lower() in ('vis_normal', 'vis_base', 'vis_body')]
    vis_names = list(dict.fromkeys(vis_names + base))
default_vis = ','.join(vis_names) or None
_vis_missing, _vis_shown = [], 0
for v in vis_names:
    a = next((x for x in anims if x['name'] == v), None)
    if a is None and vis_exact:  # a job file's name that differs only in case still means that animation
        a = next((x for x in anims if x['name'].lower() == v.lower()), None)
    if a is None:
        _vis_missing.append(v)
        continue
    for mname, vv in a['mesh_visibility'].items():
        if vv['force_invisible'] is False:
            hidden_default.discard(mname.lower())
            _vis_shown += 1
# --hide a,b / --show a,b, or the job file's "show"/"hide" lists: explicit mesh lists. show = exactly these meshes;
# hide = everything but these. Either replaces the vis_* heuristics: UA models carry every wargear option, and a
# hand-picked list is the only dependable way to get one loadout. The comma options compare lower-cased names (as
# in the probe report); a job file's names are whole strings, so spaces and commas in a name are fine.
show_exact, hide_exact = 'show' in job, 'hide' in job
show_list = job['show'] if show_exact else ua_select.split_csv(opts.get('--show'))
# hide: None = not given; an empty list (or the old "--hide none") = hide nothing, export every mesh
hide_list = job['hide'] if hide_exact else (ua_select.split_csv(opts['--hide']) if opts.get('--hide') else None)
if show_list and hide_list is not None and not (show_exact or hide_exact):
    hide_list = None  # the two comma options together always meant --show alone
if vis_asked and not show_list and hide_list is None:
    if _vis_missing:
        warn('vis names that are no animation of the model: ' + ua_select.show_names(_vis_missing))
    if not _vis_shown:
        warn('the vis animations asked for name no visible mesh: the look is the idle animation alone')
mesh_rows = [(o.name, o.data.name, tri_count([o])) for o in meshes]
picked = ua_select.select_meshes(mesh_rows, hidden_default, show_list, hide_list, show_exact, hide_exact)
if show_list:
    default_vis = 'show:' + (ua_select.show_names(show_list) if show_exact else opts['--show'])
    if hide_list:
        default_vis += ' hide:' + ua_select.show_names(hide_list)
elif hide_list is not None:
    default_vis = 'hide:' + (ua_select.show_names(hide_list) if hide_exact else opts['--hide'])
messages.extend(picked['notes'])
for w in picked['warns']:
    warn(w)
hidden_objs = {meshes[i].name for i in picked['hidden']}  # object names (unique in a Blender file)
# what "every mesh" means for the _allparts file: the shadow copies stay out of that too
shadow_objs = {meshes[i].name for i in picked['shadows']}

# ---- bake each material's final colour into one image (glTF base colour) --
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 1
scene.render.bake.use_pass_direct = False
scene.render.bake.use_pass_indirect = False
scene.render.bake.use_pass_color = True
scene.render.bake.margin = 4

mat_users = {}
for o in meshes:
    for s in o.material_slots:
        if s.material:
            mat_users.setdefault(s.material.name, []).append(o)

baked = {}


def bake_size(diffuse):
    w, h = (diffuse.image.size if diffuse else (256, 256))
    if not w or not h:
        w, h = 256, 256
    scale = min(1.0, max_bake / max(w, h))
    return max(8, int(w * scale)), max(8, int(h * scale))


def diffuse_node(nt):
    return next((n for n in nt.nodes if n.bl_idname == 'ShaderNodeTexImage' and n.label == 'diffuse' and n.image), None)


def bake_target(nt, mname, w, h):
    img = bpy.data.images.new(f'bake_{mname}', w, h, alpha=True)
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    for n in nt.nodes:
        n.select = False
    node.select = True
    nt.nodes.active = node
    return img, node


def select_only(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.hide_set(False)
        o.hide_render = False
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


for mname in mat_users:
    nt = bpy.data.materials[mname].node_tree
    if nt is not None and alpha_mode == 'ignore':
        # blender_dow wires diffuse alpha into Principled Alpha; where it is 0 the colour pass bakes black
        for n in nt.nodes:
            if n.bl_idname == 'ShaderNodeBsdfPrincipled':
                for l in list(n.inputs['Alpha'].links):
                    nt.links.remove(l)
                n.inputs['Alpha'].default_value = 1.0

# --bake all: give EVERY material its bake image first, then bake all meshes in one call. Baking one
# material at a time (the default, kept because the Tyranid set was made with it) also bakes the other
# materials of any shared mesh into whatever image node is active in them, which can be their own
# diffuse texture: that texture is cleared and the material later bakes black (wraithlord body,
# Grey Knight dreadnought torso, ...).
prepared = {}
if bake_mode == 'all':
    for mname in mat_users:
        nt = bpy.data.materials[mname].node_tree
        if nt is None:
            continue
        diffuse = diffuse_node(nt)
        w, h = bake_size(diffuse)
        alpha = None
        if diffuse is not None and tuple(diffuse.image.size) == (w, h):
            dpx = np.empty(w * h * 4, dtype=np.float32)
            diffuse.image.pixels.foreach_get(dpx)
            alpha = dpx.reshape(h, w, 4)[:, :, 3].copy()
        prepared[mname] = bake_target(nt, mname, w, h) + (w, h, alpha)
    if prepared:
        select_only(sorted({o for m in prepared for o in mat_users[m]}, key=lambda o: o.name))
        try:
            bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=True, margin=4)
        except RuntimeError as e:
            messages.append(f'BAKE ERROR (all materials): {e}')
            warn(f'bake failed for all materials: {e}')
            for mname, (img, node, *_rest) in prepared.items():
                bpy.data.materials[mname].node_tree.nodes.remove(node)
            prepared = {}

for mname, users in mat_users.items():
    mat = bpy.data.materials[mname]
    nt = mat.node_tree
    if nt is None:
        continue
    diffuse = diffuse_node(nt)
    alpha = None
    if bake_mode == 'all':
        if mname not in prepared:
            continue
        img, node, w, h, alpha = prepared[mname]
    else:
        w, h = bake_size(diffuse)
        img, node = bake_target(nt, mname, w, h)
        # Bake needs a principled colour without alpha cut; DIFFUSE colour pass reads Base Color.
        select_only(users)
        try:
            bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=True, margin=4)
        except RuntimeError as e:
            messages.append(f'BAKE ERROR {mname}: {e}')
            warn(f'bake failed {mname}: {e}')
            nt.nodes.remove(node)
            continue
        if diffuse is not None and diffuse.image.size[0] == w and diffuse.image.size[1] == h:
            dpx = np.empty(w * h * 4, dtype=np.float32)
            diffuse.image.pixels.foreach_get(dpx)
            alpha = dpx.reshape(h, w, 4)[:, :, 3]
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    # a bake that came out black (a wiped diffuse texture, a material the bake could not read) still "succeeds"
    _black = ua_select.black_share(px)
    if _black > 0.98:
        warn(f'black bake {mname} ({_black * 100:.1f} % of its baked pixels are black)')
    has_alpha = False
    # DoW uses diffuse alpha as opacity only when the alpha link is live
    if alpha_mode != 'ignore' and alpha is not None and alpha.min() < 0.5:
        px[:, :, 3] = alpha
        has_alpha = True
    elif alpha is None or alpha_mode == 'ignore' or bake_mode == 'all':
        px[:, :, 3] = 1.0
    img.pixels.foreach_set(px.ravel())
    img.pack()
    nt.nodes.remove(node)
    baked[mname] = (img, has_alpha)

# ---- replace materials with plain Principled + baked texture ---------------
for mname, (img, has_alpha) in baked.items():
    mat = bpy.data.materials[mname]
    nt = mat.node_tree
    for n in list(nt.nodes):
        if n.bl_idname == 'ShaderNodeGroup' or n.bl_idname != 'ShaderNodeOutputMaterial':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    if has_alpha:
        nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
        mat.blend_method = 'CLIP' if hasattr(mat, 'blend_method') else None
    bsdf.inputs['Roughness'].default_value = 0.8
    bsdf.inputs['Metallic'].default_value = 0.0
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

# ---- scene fps from the animations ------------------------------------------
fps_vals = sorted({a['fps'] for a in anims})
if fps_vals:
    fps = max(set(a['fps'] for a in anims), key=lambda v: sum(1 for a in anims if a['fps'] == v))
    scene.render.fps = int(round(fps))
    scene.render.fps_base = scene.render.fps / fps
# rest pose for the static parts of the export
for b in arm.pose.bones:
    b.matrix_basis.identity()
if arm.animation_data:
    arm.animation_data.action = None

# ---- clip selection ---------------------------------------------------------
# --clips a,b or the job file's "clips" list: export only these animations (every exported clip is sampled per bone
# and frame, so the kitchen-sink models with 100-300 clips otherwise take 10-16 minutes). An empty job list, or the
# old made-up name "--clips none", exports no animation at all (buildings without an idle, turrets).
clips_kept = None
clips_exact = 'clips' in job
clips_asked = job['clips'] if clips_exact else (ua_select.split_csv(opts['--clips']) if opts.get('--clips') is not None else None)
if clips_asked is not None:
    clips_kept, _lost = ua_select.select_clips([act.name for act in bpy.data.actions], clips_asked, clips_exact)
    for act in list(bpy.data.actions):
        if act.name not in clips_kept:
            bpy.data.actions.remove(act)
    if _lost:
        warn('clips not in the model: ' + ua_select.show_names(_lost))
    if not clips_kept:
        messages.append('NOTE: no animation exported' + ('' if not _lost else ' (none of the clips asked for exist)'))

# make sure every action's skeleton slot exports onto the armature
for act in bpy.data.actions:
    act.use_fake_user = True


def export(path, objs):
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    for o in objs:
        o.hide_set(False)
        o.select_set(True)
    for o in meshes:
        if o.animation_data:
            o.animation_data.action = None
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(
        filepath=str(path), export_format='GLB', use_selection=True,
        export_animations=True, export_animation_mode='ACTIONS',
        export_force_sampling=True, export_anim_single_armature=True,
        export_optimize_animation_size=False, export_skins=True,
        export_def_bones=False, export_image_format='AUTO', export_extras=True,
        export_yup=True, export_apply=False)


out_glb.parent.mkdir(parents=True, exist_ok=True)
visible = [o for o in meshes if o.name not in hidden_objs]
export(out_glb, visible)
allparts = None
every = [o for o in meshes if o.name not in shadow_objs]
if len(visible) != len(every) and opts.get('--allparts', '1') == '1':
    allparts = out_glb.with_name(out_glb.stem + '_allparts.glb')
    export(allparts, every)

report = {
    'whm': str(whm_path), 'glb': str(out_glb), 'allparts_glb': str(allparts) if allparts else None,
    'teamcolour': teamcolour,
    'bones': len(arm.data.bones), 'bone_names': [b.name for b in arm.data.bones],
    'meshes': {o.name: {'tris': tri_count([o]), 'hidden_in_idle': o not in visible,
                        'materials': [s.material.name for s in o.material_slots if s.material]} for o in meshes},
    'tris_total': tri_count(meshes), 'tris_visible': tri_count(visible),
    'shadow_meshes_left_out': len(shadow_objs), 'job': opts.get('--job'), 'warnings': warned,
    'idle_anim': idle, 'default_vis_anim': default_vis, 'anim_count': len(anims), 'animations': anims,
    'whe': str(whe_path) if whe_path else None, 'whe_data': whe,
    'materials_baked': {k: {'size': list(v[0].size), 'alpha': v[1]} for k, v in baked.items()},
    'xref_animations': xref_loaded, 'clips_exported': clips_kept,
    'messages': messages, 'seconds': round(time.time() - t0, 1),
}
out_glb.with_suffix('.json').write_text(json.dumps(report, indent=1))
print('UA_CONVERT_OK', out_glb, report['bones'], report['tris_visible'], len(anims))
