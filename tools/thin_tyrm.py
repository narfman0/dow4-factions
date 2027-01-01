#!/usr/bin/env python3
"""Thins finished pack models without touching their pictures (docs/building-performance.md): fewer triangles over the same points, so the texture layout,
the normal map and the .paint file of the army colours stay right.

  tools/thin_tyrm.py <out/models> <name>=<share>[,<name>=<share>...] [model ...]     half=0.5 writes bld_hq~half.tyrm beside bld_hq.tyrm
  tools/thin_tyrm.py --count <file.tyrm> ...                                         triangles, points, joints, pictures, clips

The variants hold no pictures (the plugin's test BuildPerf takes those of the model). FULL=1 writes the pictures too: a file that can stand in for the model.
A share with an s behind it (shadow=0.1s) is for a mesh that only casts the shadow: its points are joined over the seams of the picture, so it gets thinner,
but it cannot be looked at. A share below what the shape allows stops earlier; the real number is printed. Needs the python package meshoptimizer (uv pip install meshoptimizer numpy)."""
import glob, gzip, os, struct, sys
import numpy as np


def read(path):
    b = gzip.open(path, 'rb').read()
    p = [8]

    def u32(): p[0] += 4; return struct.unpack_from('<I', b, p[0] - 4)[0]
    def i32(): p[0] += 4; return struct.unpack_from('<i', b, p[0] - 4)[0]
    def raw(n): p[0] += n; return b[p[0] - n:p[0]]
    def text(): n = struct.unpack_from('<H', b, p[0])[0]; p[0] += 2; return raw(n)
    def arr(t, n): a = np.frombuffer(b, t, n, p[0]).copy(); p[0] += a.nbytes; return a
    assert b[:4] == b'TYRM', path
    m = {'joints': [(text(), raw(44)) for _ in range(u32())]}
    m['tex'] = [(text(), raw(u32())) for _ in range(u32())]
    n = u32()
    m['pos'], m['nrm'], m['uv'] = arr('<f4', 3 * n).reshape(-1, 3), arr('<f4', 3 * n).reshape(-1, 3), arr('<f4', 2 * n).reshape(-1, 2)
    m['bi'], m['bw'] = arr('<u2', 4 * n).reshape(-1, 4), arr('<f4', 4 * n).reshape(-1, 4)
    m['bind'] = raw(64 * len(m['joints']))
    m['subs'] = []
    for _ in range(u32()):
        t = i32()
        m['subs'].append((t, arr('<u4', u32())))
    m['rest'] = b[p[0]:]                      # bounds, clips, maps: as they are
    return m


def write(m, path, pictures):
    n, o = len(m['pos']), [b'TYRM', struct.pack('<II', 1, len(m['joints']))]
    o += [struct.pack('<H', len(a)) + a + j for a, j in m['joints']]
    tex = m['tex'] if pictures else []
    o.append(struct.pack('<I', len(tex)))
    o += [struct.pack('<H', len(a)) + a + struct.pack('<I', len(t)) + t for a, t in tex]
    o.append(struct.pack('<I', n))
    o += [m[k].tobytes() for k in ('pos', 'nrm', 'uv', 'bi', 'bw')]
    o += [m['bind'], struct.pack('<I', len(m['subs']))]
    for t, i in m['subs']:
        o += [struct.pack('<iI', t, len(i)), i.astype('<u4').tobytes()]
    rest = m['rest']
    if not pictures and b'MAPS' in rest[-(8 + 8 * len(m['subs'])):]:
        rest = rest[:-(8 + 8 * len(m['subs']))]
    o.append(rest)
    with gzip.open(path, 'wb', 6) as f:
        f.write(b''.join(o))


def thin(m, share):
    import ctypes as C
    from meshoptimizer._loader import lib
    f, P, Z, F = lib.meshopt_simplifyWithAttributes, C.c_void_p, C.c_size_t, C.c_float      # (the package's own wrapper leaves the types out)
    f.argtypes, f.restype = [P, P, Z, P, Z, Z, P, Z, P, Z, P, Z, F, C.c_uint, P], Z
    weight = np.array([.5, .5, .5, 1., 1.], np.float32)
    pos, subs = m['pos'].astype(np.float32), []
    size = float((pos.max(0) - pos.min(0)).max())
    att = np.hstack([m['nrm'], m['uv']]).astype(np.float32)
    worst = 0.0
    for t, idx in m['subs']:
        idx = idx.astype(np.uint32)
        out, err = np.zeros_like(idx), np.zeros(1, np.float32)
        want = max(36, int(len(idx) // 3 * share) * 3)
        # a turned normal counts as much as half a hundredth of the model's size, a shifted picture a little more; joints do not mix (a point keeps its own)
        k = f(out.ctypes.data, idx.ctypes.data, len(idx), pos.ctypes.data, len(pos), 12, att.ctypes.data, 20, weight.ctypes.data, 5, None, want, .05, 0, err.ctypes.data)
        subs.append((t, out[:k]))
        worst = max(worst, float(err[0]))
    used = np.unique(np.concatenate([i for _, i in subs]))
    new = np.zeros(len(pos), np.uint32)
    new[used] = np.arange(len(used), dtype=np.uint32)
    r = dict(m, subs=[(t, new[i]) for t, i in subs], **{k: m[k][used] for k in ('pos', 'nrm', 'uv', 'bi', 'bw')})
    return r, worst * size


def shadow(m, share):
    """Only the outline counts: points of one place (and one joint) are one, whatever their normal and picture place."""
    key = np.hstack([np.round(m['pos'] * 500).astype(np.int64), m['bi'].astype(np.int64)])
    _, first, same = np.unique(key, axis=0, return_index=True, return_inverse=True)
    subs = []
    for t, idx in m['subs']:
        i = first[same.reshape(-1)[idx]].reshape(-1, 3)
        subs.append((t, i[(i[:, 0] != i[:, 1]) & (i[:, 1] != i[:, 2]) & (i[:, 0] != i[:, 2])].reshape(-1).astype(np.uint32)))
    import ctypes as C
    from meshoptimizer._loader import lib
    f, P, Z, F = lib.meshopt_simplifySloppy, C.c_void_p, C.c_size_t, C.c_float
    f.restype = Z
    f.argtypes = [P, P, Z, P, Z, Z, Z, F, P]
    pos, out_subs, worst = m['pos'].astype(np.float32), [], 0.0
    for (t, idx), (_, old) in zip(subs, m['subs']):
        out, err = np.zeros_like(idx), np.zeros(1, np.float32)
        a = [out.ctypes.data, idx.ctypes.data, len(idx), pos.ctypes.data, len(pos), 12] + [max(36, int(len(old) // 3 * share) * 3), 1.0, err.ctypes.data]
        out_subs.append((t, out[:f(*a)]))
        worst = max(worst, float(err[0]))
    used = np.unique(np.concatenate([i for _, i in out_subs]))
    new = np.zeros(len(pos), np.uint32)
    new[used] = np.arange(len(used), dtype=np.uint32)
    return dict(m, subs=[(t, new[i]) for t, i in out_subs], **{k: m[k][used] for k in ('pos', 'nrm', 'uv', 'bi', 'bw')}), worst * float((pos.max(0) - pos.min(0)).max())


def tris(m): return sum(len(i) for _, i in m['subs']) // 3


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == '--count':
        for f in a[1:]:
            m = read(f)
            print(f"{os.path.basename(f):34} {tris(m):7} triangles {len(m['pos']):7} points {len(m['joints']):4} joints {len(m['subs'])} parts {len(m['tex'])} pictures {sum(len(t) for _, t in m['tex']) / 1e6:6.1f} MB, file {os.path.getsize(f) / 1e6:.1f} MB")
    elif len(a) >= 2:
        names = a[2:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(a[0] + '/bld_*.tyrm') if '~' not in f)
        for n in names:
            m, line = read(f'{a[0]}/{n}.tyrm'), ''
            for v in a[1].split(','):
                name, share = v.split('=')
                x, err = shadow(m, float(share[:-1])) if share.endswith('s') else thin(m, float(share))
                f = f'{a[0]}/{n}~{name}.tyrm'
                write(x, f, bool(os.environ.get('FULL')))
                line += f"   {name}: {tris(x)} ({tris(x) / tris(m):.0%}), {len(x['pos'])} points, off by {err * 100:.0f} cm of model size, {os.path.getsize(f) / 1e3:.0f} kB"
            print(f"{n}: {tris(m)}, {len(m['pos'])} points" + line, flush=True)
    else:
        sys.exit(__doc__)
