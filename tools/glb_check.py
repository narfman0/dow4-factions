#!/usr/bin/env python3
"""Summarise GLB files: nodes, joints, meshes/tris, images, animations (+ keyframes/duration).

usage: glb_check.py file.glb [...]   (prints one JSON line per file)
"""
import json
import struct
import sys


def read_glb(path):
    data = open(path, 'rb').read()
    magic, _ver, _length = struct.unpack_from('<4sII', data, 0)
    assert magic == b'glTF', path
    off, js, binc = 12, None, None
    while off < len(data):
        clen, ctype = struct.unpack_from('<I4s', data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == b'JSON':
            js = json.loads(chunk)
        elif ctype == b'BIN\0':
            binc = chunk
        off += 8 + clen
    return js, binc


def accessor_minmax(js, idx):
    a = js['accessors'][idx]
    return a.get('count'), a.get('min'), a.get('max')


for path in sys.argv[1:]:
    js, _ = read_glb(path)
    tris = 0
    for m in js.get('meshes', []):
        for p in m['primitives']:
            if 'indices' in p:
                tris += js['accessors'][p['indices']]['count'] // 3
    joints = sum(len(s['joints']) for s in js.get('skins', []))
    anims = []
    for a in js.get('animations', []):
        frames, dur, targets = 0, 0.0, set()
        for ch in a['channels']:
            s = a['samplers'][ch['sampler']]
            cnt, _mn, mx = accessor_minmax(js, s['input'])
            frames = max(frames, cnt)
            dur = max(dur, (mx or [0])[0])
            targets.add(ch['target'].get('node'))
        anims.append({'name': a['name'], 'channels': len(a['channels']), 'nodes': len(targets),
                      'keys': frames, 'seconds': round(dur, 3)})
    mats = js.get('materials', [])
    textured = sum(1 for m in mats if 'baseColorTexture' in m.get('pbrMetallicRoughness', {}))
    print(json.dumps({
        'file': path, 'nodes': len(js.get('nodes', [])), 'skins': len(js.get('skins', [])), 'joints': joints,
        'meshes': len(js.get('meshes', [])), 'tris': tris, 'materials': len(mats), 'textured_materials': textured,
        'images': [(i.get('name'), i.get('mimeType')) for i in js.get('images', [])],
        'animation_count': len(anims), 'animations': anims,
    }))
