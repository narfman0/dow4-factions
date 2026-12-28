#!/usr/bin/env python3
"""Prototype: play a DoW4 donor clip on a Biped ("bip01 ...") model. Offline, from GLBs that exist already.

    retarget.py <donor.glb> <clip> <target.glb> <height m> <out.npz>
Writes per frame the target's joint world matrices in metres in the donor object's space (ROOT travel included).
Method: the target's bind pose is first turned limb by limb to point like the donor's bind pose; then every mapped bone
takes the donor bone's world rotation change since its bind pose. Lengths stay the target's; the hips move by the
donor's hip offset times the leg length ratio, ROOT travel stays in metres, so both partners still meet.
"""
import json, struct, sys
import numpy as np

MAP = {  # target bone: donor bone
    'bip01 pelvis': 'Hip_JNT', 'bip01 spine': 'spline01_JNT', 'bip01 spine1': 'spline02_JNT', 'bip01 spine2': 'spline03_JNT',
    'bip01 neck': 'neck_JNT', 'bip01 head': 'head_JNT'}
for a, b in (('l', 'L'), ('r', 'R')):
    MAP.update({f'bip01 {a} clavicle': f'{b}_shoulder_JNT', f'bip01 {a} upperarm': f'{b}_arm_JNT', f'bip01 {a} forearm': f'{b}_elbow_JNT',
                f'bip01 {a} hand': f'{b}_hand_JNT', f'bip01 {a} thigh': f'{b}_leg_JNT', f'bip01 {a} calf': f'{b}_knee_JNT',
                f'bip01 {a} foot': f'{b}_ankle_JNT', f'bip01 {a} toe0': f'{b}_toe_JNT'})
NEXT = {'clavicle': 'upperarm', 'upperarm': 'forearm', 'forearm': 'hand', 'thigh': 'calf', 'calf': 'foot', 'foot': 'toe0'}


class Glb:
    def __init__(s, path):
        b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]
        s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]
        s.nodes = s.j['nodes']; s.par = {c: i for i, x in enumerate(s.nodes) for c in x.get('children', [])}
        s.id = {}
        for i, x in enumerate(s.nodes): s.id.setdefault(x.get('name'), i)
        s.order = []
        def walk(i):
            s.order.append(i)
            for c in s.nodes[i].get('children', []): walk(c)
        for r in s.j['scenes'][0]['nodes']: walk(r)
        sk = s.j['skins'][0]; s.joints = sk['joints']
        ib = s.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
        s.bind = {i: np.linalg.inv(m) for i, m in zip(s.joints, ib)}

    def acc(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]
        c = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16, 'VEC2': 2}[a['type']]
        dt = {5126: np.float32, 5122: np.int16, 5120: np.int8, 5121: np.uint8, 5123: np.uint16, 5125: np.uint32}[a['componentType']]
        x = np.frombuffer(s.b, dt, a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c).astype(float)
        return x / np.iinfo(dt).max if a.get('normalized') else x

    def rest(s, i):
        n = s.nodes[i]
        if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
        return trs(n.get('translation', [0, 0, 0]), n.get('rotation', [0, 0, 0, 1]), n.get('scale', [1, 1, 1]))

    def world(s, clip=None, fps=30):
        """[frames][node] world matrices"""
        if clip is None: tr, T = {}, [0.]
        else:
            an = next(a for a in s.j['animations'] if a['name'].split('__')[-1] == clip); tr = {}; end = 0
            for ch in an['channels']:
                sm = an['samplers'][ch['sampler']]; t = s.acc(sm['input'])[:, 0]; end = max(end, t[-1])
                tr.setdefault(ch['target']['node'], {})[ch['target']['path']] = (t, s.acc(sm['output']))
            T = np.arange(0, end + 1e-4, 1 / fps)
        out = np.zeros((len(T), len(s.nodes), 4, 4))
        for f, t in enumerate(T):
            for i in s.order:
                n = s.nodes[i]; m = s.rest(i)
                if i in tr:
                    v = {'translation': n.get('translation', [0, 0, 0]), 'rotation': n.get('rotation', [0, 0, 0, 1]), 'scale': n.get('scale', [1, 1, 1])}
                    for k, (ts, x) in tr[i].items(): v[k] = samp(ts, x, t, k == 'rotation')
                    m = trs(v['translation'], v['rotation'], v['scale'])
                out[f, i] = out[f, s.par[i]] @ m if i in s.par else m
        return T, out


def samp(ts, x, t, q):
    k = int(np.clip(np.searchsorted(ts, t) - 1, 0, len(ts) - 1)); k2 = min(k + 1, len(ts) - 1)
    w = 0 if k2 == k else float(np.clip((t - ts[k]) / (ts[k2] - ts[k]), 0, 1)); a, b = x[k], x[k2]
    if q and a @ b < 0: b = -b
    r = a + (b - a) * w
    return r / np.linalg.norm(r) if q else r


def trs(t, q, s):
    x, y, z, w = q; m = np.eye(4)
    m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(s)
    m[:3, 3] = t
    return m


def rot(m):
    u, _, v = np.linalg.svd(m[:3, :3]); r = u @ v
    return r if np.linalg.det(r) > 0 else u @ np.diag([1, 1, -1]) @ v


def between(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b
    if c < -0.9999: return -np.eye(3) + 2 * np.outer(*(2 * [np.cross(a, [1, 0, 0.1]) / np.linalg.norm(np.cross(a, [1, 0, 0.1]))]))
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def retarget(donor, clip, target, height):
    D, G = Glb(donor), Glb(target)
    T, W = D.world(clip); _, D0 = D.world(); _, G0 = G.world()
    d0 = {n: D.bind.get(D.id[n], D0[0, D.id[n]]) for n in set(MAP.values())}
    g0 = {G.nodes[i]['name']: G.bind.get(i, G0[0, i]) for i in G.joints}
    p = lambda m: m[:3, 3]
    # size: mapping.json "height" over the model's own box
    lo, hi = 1e9, -1e9
    for i in G.order:
        if 'mesh' in G.nodes[i]:
            for pr in G.j['meshes'][G.nodes[i]['mesh']]['primitives']:
                a = G.j['accessors'][pr['attributes']['POSITION']]; lo, hi = min(lo, a['min'][1]), max(hi, a['max'][1])
    s = height / (hi - lo)
    yaw = between(*[np.array([v[0], 0, v[2]]) for v in (p(g0['bip01 l thigh']) - p(g0['bip01 r thigh']), p(d0['L_leg_JNT']) - p(d0['R_leg_JNT']))])
    align = {}
    for g, d in MAP.items():
        if g not in g0: continue
        tail = NEXT.get(g.split()[-1]); a = yaw
        if tail:
            h = ' '.join(g.split()[:-1]) + ' ' + tail
            a = between(yaw @ (p(g0[h]) - p(g0[g])), p(d0[MAP[h]]) - p(d0[d])) @ yaw
        elif g.endswith('hand') or g.endswith('toe0'):
            a = align[g.replace('hand', 'forearm').replace('toe0', 'foot')]
        align[g] = a
    legs = lambda m, a, b, c: np.linalg.norm(p(m[a]) - p(m[b])) + np.linalg.norm(p(m[b]) - p(m[c]))
    ratio = s * legs(g0, 'bip01 l thigh', 'bip01 l calf', 'bip01 l foot') / legs(d0, 'L_leg_JNT', 'L_knee_JNT', 'L_ankle_JNT')
    names = [G.nodes[i]['name'] for i in G.joints]; idx = {n: k for k, n in enumerate(names)}
    par = [idx.get(G.nodes[G.par[i]]['name'], -1) if i in G.par else -1 for i in G.joints]
    seq = [k for i in G.order for k in [idx.get(G.nodes[i].get('name'), -1)] if k >= 0 and G.joints[k] == i]
    S = np.diag([s, s, s, 1.]); out = np.zeros((len(T), len(names), 4, 4))
    for f in range(len(T)):
        root = W[f, D.id['ROOT']]
        for k in seq:
            n = names[k]; b = S @ g0[n]
            q = par[k]
            base = out[f, q] @ np.linalg.inv(S @ g0[names[q]]) @ b if q >= 0 else root @ b
            if n in MAP:
                d = MAP[n]; R = rot(W[f, D.id[d]]) @ rot(d0[d]).T @ align[n]
                m = np.eye(4); m[:3, :3] = R @ rot(g0[n]) * np.linalg.norm(b[:3, 0]); m[:3, 3] = base[:3, 3]
                if n == 'bip01 pelvis':
                    loc = np.linalg.inv(root) @ np.append(p(W[f, D.id[d]]), 1); loc[:3] *= ratio
                    m[:3, 3] = (root @ loc)[:3]
                base = m
            out[f, k] = base
    return T, names, out, ratio, s


if __name__ == '__main__':
    donor, clip, target, height, o = sys.argv[1:6]
    T, names, m, ratio, s = retarget(donor, clip, target, float(height))
    np.savez(o, T=T, names=names, m=m, scale=s)
    i = names.index('bip01 l hand'); D = Glb(donor); _, W = D.world(clip)
    e = np.linalg.norm(m[:, i, :3, 3] - W[:, D.id['L_hand_JNT'], :3, 3], axis=1)
    print(f'{clip}: {len(T)} frames, leg ratio {ratio:.2f}, scale {s:.3f}, left hand off the donor hand by {e.mean():.2f} m mean, {e.max():.2f} max')
