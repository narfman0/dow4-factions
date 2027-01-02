#!/usr/bin/python3
"""Does the fixed box of a unit (plugin/Lod.cs Room: the rest pose with 1.25 of the model's length to spare on every side, 2.25 when it dies) hold every pose of its own clips?
Whatever sticks out can vanish at the edge of the screen. Paired moves and jumps have a measured box; what else a match does (blends, commanders lying, bodies): order "units box".

  tools/box_check.py <pack repo> [model ...]        out/override/models before out/models, buildings (bld_*) left out; exit code 1 when a pose sticks out"""
import glob, json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from thin_tyrm import read


def local(p):
    """joints' matrices of poses (..., 10): place, turn (x y z w), size"""
    x, y, z, w = np.moveaxis(p[..., 3:7] / np.maximum(np.linalg.norm(p[..., 3:7], axis=-1, keepdims=True), 1e-9), -1, 0)
    m = np.zeros(p.shape[:-1] + (4, 4))
    m[..., 0, 0], m[..., 0, 1], m[..., 0, 2] = 1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)
    m[..., 1, 0], m[..., 1, 1], m[..., 1, 2] = 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)
    m[..., 2, 0], m[..., 2, 1], m[..., 2, 2] = 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)
    m[..., :3, :3] *= p[..., None, 7:10]
    m[..., :3, 3] = p[..., :3]
    m[..., 3, 3] = 1
    return m


def clips(m):
    nj, b = len(m['joints']), m['rest']
    lo, hi = np.frombuffer(b, '<f4', 3, 0), np.frombuffer(b, '<f4', 3, 12)
    n, at, out = struct.unpack_from('<I', b, 24)[0], 28, []
    for _ in range(n):
        k = struct.unpack_from('<H', b, at)[0]; name = b[at + 2:at + 2 + k].decode(); at += 2 + k
        frames = struct.unpack_from('<fI', b, at)[1]; at += 9
        out.append((name, np.frombuffer(b, '<f4', frames * nj * 10, at).reshape(frames, nj, 10))); at += frames * nj * 40
    return lo, hi, out


SPARE, DYING = 1.25, 2.25                                     # as in Lod.Room


def check(path, die):
    m = read(path); lo, hi, cl = clips(m); nj = len(m['joints'])
    parent = [struct.unpack_from('<i', j)[0] for _, j in m['joints']]
    bind = np.frombuffer(m['bind'], '<f4').reshape(nj, 4, 4).transpose(0, 2, 1).astype(float)
    size = float((hi - lo).max()); mid = (lo + hi) / 2; half = (hi - lo) / 2
    pos = np.c_[m['pos'], np.ones(len(m['pos']))].astype(float)
    worst = {False: (-1e9, '', 0), True: (-1e9, '', 0)}
    for name, d in cl:
        L = local(d.astype(float)); W = np.zeros_like(L)
        for j in range(nj): W[:, j] = L[:, j] if parent[j] < 0 else W[:, parent[j]] @ L[:, j]
        S = (W @ bind)[:, :, :3]
        for f in range(len(d)):
            v = np.einsum('vk,vkij,vj->vi', m['bw'], S[f][m['bi']], pos)
            out = float((np.abs(v - mid) - half).max()) / size
            if out > worst[name in die][0]: worst[name in die] = (out, name, f)
    ok = all(worst[k][0] <= (DYING if k else SPARE) for k in worst)
    print(f"{os.path.basename(path)[:-5]:16} length {size:6.2f}, {len(cl):3} clips, {sum(len(d) for _, d in cl):5} poses; furthest out of the rest pose, in lengths: "
          + "; ".join(f"{'dying' if k else 'alive'} {max(w, 0):.2f} of {DYING if k else SPARE} ({n}, picture {f})" for k, (w, n, f) in worst.items() if n) + ("" if ok else "   STICKS OUT"), flush=True)
    return ok


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    repo = sys.argv[1]; table = json.load(open(repo + '/pack/mapping.json'))['models']; ok = True
    for name in sorted(table):
        p = next((p for p in (f'{repo}/out/override/models/{name}.tyrm', f'{repo}/out/models/{name}.tyrm') if os.path.exists(p)), None)
        if name.startswith('bld_') or (sys.argv[2:] and name not in sys.argv[2:]) or not p: continue
        own = p[:-5] + '.json'                                   # a stand-in brings its own clip lists
        t = json.load(open(own)) if 'override' in p and os.path.exists(own) else table[name]
        ok &= check(p, set(t.get('die') or table[name].get('die') or []))
    sys.exit(0 if ok else 1)
