#!/usr/bin/env python3
"""Animation table of a DoW1 .whe (Object Editor events file): which animations a model uses and
which of them are XREFs, i.e. stored in another model's .whm (blender_dow does not load those).

usage: whe_anims.py FILE.whe [...]   -> JSON {file: {"own": [...], "xref": {source model: [anims]}, "motions": n}}
As a module: read(path) -> same dict.
"""
import json
import struct
import sys


def read(path):
    data = open(path, 'rb').read()
    pos = data.find(b'Relic Chunky')
    pos = pos + 24 if pos >= 0 else 0
    res = {'own': [], 'xref': {}, 'motions': 0}

    def walk(start, end, anim=None):
        p = start
        while p + 20 <= end:
            kind, cid = data[p:p + 4], data[p + 4:p + 8]
            if kind not in (b'FOLD', b'DATA'):
                break
            _ver, size, nlen = struct.unpack_from('<3I', data, p + 8)
            name = data[p + 20:p + 20 + nlen].rstrip(b'\0').decode('latin1')
            body = p + 20 + nlen
            if kind == b'FOLD':
                if cid == b'ANIM':
                    before = sum(len(v) for v in res['xref'].values())
                    walk(body, body + size, name)
                    if sum(len(v) for v in res['xref'].values()) == before:
                        res['own'].append(name)
                else:
                    walk(body, body + size, anim)
            elif cid == b'XREF' and anim is not None:
                n = struct.unpack_from('<I', data, body)[0]
                src = data[body + 4:body + 4 + n].decode('latin1')
                n2 = struct.unpack_from('<I', data, body + 4 + n)[0]
                src_anim = data[body + 8 + n:body + 8 + n + n2].decode('latin1')
                res['xref'].setdefault(src.lower().replace('\\', '/'), []).append(src_anim or anim)
            elif cid == b'MTON':
                res['motions'] += 1
            p = body + size
    walk(pos, len(data))
    return res


if __name__ == '__main__':
    print(json.dumps({f: read(f) for f in sys.argv[1:]}, indent=1))
