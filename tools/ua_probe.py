"""Blender script: load many DoW1 .whm files (amorgun/blender_dow) and record what is in them.

No baking and no export: this is the quick "does it load, what rig, which animations" pass used
to size up a whole race before converting anything (tools/ua_convert.py does the real conversion).

  blender -b --python tools/ua_probe.py -- MOD_FOLDER JOBS.json
JOBS.json = [{"name": ..., "whm": path, "out": path.json}, ...]; finished jobs are skipped, a job
that killed Blender leaves OUT.started behind (rerun skips it and reports it as a crash).
"""
import json
import pathlib
import re
import struct
import sys
import time
import traceback

import addon_utils
import bpy

argv = sys.argv[sys.argv.index('--') + 1:]
mod_folder = pathlib.Path(argv[0])
jobs = json.loads(pathlib.Path(argv[1]).read_text())

addon_utils.enable('bl_ext.user_default.blender_dow', default_set=True)
from bl_ext.user_default.blender_dow import importer  # noqa: E402


# One factory reset at start, then datablocks are removed by hand between models:
# read_factory_settings uninstalls the addon's Pillow wheel and enabling the addon reinstalls it,
# so parallel workers sharing one BLENDER_USER_RESOURCES break each other (give each its own copy).
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('bl_ext.user_default.blender_dow', default_set=True)


def reset():
    d = bpy.data
    for coll in (d.objects, d.meshes, d.armatures, d.actions, d.materials, d.images, d.textures,
                 d.node_groups, d.cameras, d.lights):
        for b in list(coll):
            coll.remove(b)
    for c in list(d.collections):
        d.collections.remove(c)


def read_whe(path):
    res = {'motions': {}, 'clauses': {}, 'events': 0}
    data = path.read_bytes()
    pos = data.find(b'Relic Chunky')
    pos = pos + 24 if pos >= 0 else 0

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
            elif cid == b'MTON':
                res['motions'][name] = strings(data[body:body + size])
            elif cid == b'CLAS':
                res['clauses'][name] = strings(data[body:body + size])
            elif cid == b'EVNT':
                res['events'] += 1
            p = body + size
    walk(pos, len(data))
    return res


def probe(job):
    whm = pathlib.Path(job['whm'])
    t0 = time.time()
    notes = []

    def load(strict):
        with whm.open('rb') as f:
            ld = importer.WhmLoader(mod_folder, load_wtp=False, stric_mode=strict, context=bpy.context)
            ld.load(importer.ChunkReader(f))
        return ld
    reset()
    try:
        loader = load(True)
    except AssertionError as e:
        notes.append(f'strict load failed ({e}); non-strict used')
        reset()
        loader = load(False)
    scene = bpy.context.scene
    arm = loader.armature_obj
    meshes = [o for o in scene.objects if o.type == 'MESH']
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes}
    co = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    bounds = None
    if co:
        bounds = [[round(min(c[i] for c in co), 3) for i in range(3)], [round(max(c[i] for c in co), 3) for i in range(3)]]
    anims = []
    for act in bpy.data.actions:
        fs, fe = act.frame_range
        anims.append({'name': act.name, 'frames': int(round(fe - fs)) + 1})
    mats = {}
    for m in bpy.data.materials:
        nt = m.node_tree
        imgs = [n for n in (nt.nodes if nt else []) if n.bl_idname == 'ShaderNodeTexImage']
        mats[m.name] = {'images': sum(1 for n in imgs if n.image and n.image.size[0] > 0), 'nodes': len(imgs)}
    whe_path = next((p for p in whm.parent.iterdir()
                     if p.stem.lower() == whm.stem.lower() and p.suffix.lower() == '.whe'), None)
    whe = read_whe(whe_path) if whe_path else None
    names = {a['name'] for a in anims}
    return {
        'name': job['name'], 'whm': str(whm), 'ok': True,
        'bones': len(arm.data.bones) if arm else 0,
        'bone_names': [b.name for b in arm.data.bones] if arm else [],
        'meshes': tris, 'tris_total': sum(tris.values()), 'bounds': bounds,
        'anim_count': len(anims), 'animations': anims,
        'materials': mats,
        'whe': bool(whe), 'motions': {m: [t for t in toks if t in names] for m, toks in whe['motions'].items()} if whe else {},
        'whe_events': whe['events'] if whe else 0,
        'messages': notes + [f'{lvl}: {msg}' for lvl, msg in loader.messages],
        'seconds': round(time.time() - t0, 1),
    }


for job in jobs:
    out = pathlib.Path(job['out'])
    started = out.with_suffix('.started')
    if out.exists():
        continue
    if started.exists():
        out.write_text(json.dumps({'name': job['name'], 'whm': job['whm'], 'ok': False, 'error': 'Blender died on this file'}))
        started.unlink()
        continue
    out.parent.mkdir(parents=True, exist_ok=True)
    started.write_text('')
    try:
        res = probe(job)
    except Exception as e:  # noqa: BLE001
        res = {'name': job['name'], 'whm': job['whm'], 'ok': False, 'error': f'{type(e).__name__}: {e}',
               'trace': traceback.format_exc()[-1500:]}
    out.write_text(json.dumps(res, indent=1))
    started.unlink()
    print('UA_PROBE', job['name'], res.get('ok'), res.get('bones'), res.get('anim_count'), res.get('error', ''), flush=True)
