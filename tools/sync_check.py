#!/usr/bin/env python3
"""Offline check of plugin/SyncMoves.cs: turns a donor's knockdown and kill onto every humanoid pack model, the way the
plugin does (same reference pose, limb turning, loose parts, spare limbs), and measures how far the skin is stretched
against the model's own idle pose. A torn model (a bind pose that is no assembled body, a wrong bone table) shows as edges
many times their length. Needs the exported donors (dow4-assets out/glb) and the packs' built models.

  tools/sync_check.py [--old] [pack ...]        --old: always the bind pose as reference (before the fix)
"""
import glob, gzip, json, os, re, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'spikes/synckill'))
from retarget import Glb
W = os.path.expanduser('~/workspace/')
SRC = open(os.path.join(HERE, 'plugin/SyncMoves.cs')).read()
MUST = [0, 7, 10, 11, 15, 18, 19]
NEXT = [-1, -1, -1, -1, -1, -1, 7, 8, 9, -1, 11, 12, 13, -1, 15, 16, 17, -1, 19, 20, 21, -1]
LIKE = {9: 8, 13: 12, 17: 16, 21: 20}

def families():
    body = SRC[SRC.index('static readonly string[][] Families'):SRC.index('static string[] Sides(')]
    out = []
    for m in re.finditer(r'Sides\("([^"]*)",\s*"([^"]*)", "(\w+)", "(\w+)"\)|\("([^"]*)"\s*\+ "([^"]*)"\)\.Split', body):
        out.append(((m[1] + ',' + m[2].replace('#', m[3]) + ',' + m[2].replace('#', m[4])) if m[1] else m[5] + m[6]).split(','))
    return out
FAM = families()
LIMB, LEG, TRUNK = [re.compile(x) for x in re.findall(r'Regex\(@"([^"]+)"\)', SRC)]
PAIRS = re.findall(r'"([^"]+)"', re.search(r'Pairs = \{([^}]*)\}', SRC)[1])

def roles(J):
    low = [j[0].lower() for j in J]
    for f in FAM:
        d = {}
        for j, x in enumerate(low):
            if x and x in f: d[f.index(x)] = j
        if all(r in d for r in MUST) and (f[0] != 'centre' or all(r in d for r in (4, 9, 17))) and (f[8] != 'bip01 ul lowerarm' or 'bip01 ven chain01' in low): return d
    n = ['_' + x.split(':')[-1] for x in low]; d = {}; used = set()
    def put(j, r):
        if j is not None and r not in d and j not in used: d[r] = j; used.add(j)
    root = next((j for j, x in enumerate(n) if x.endswith('_rootshjnt')), None)
    if root is None: return None
    put(root, 0); pair = next((p for p in PAIRS if any((k := LIMB.search(x)) and k[2] == p for x in n)), None); sp = []
    for j, x in enumerate(n):
        a = LIMB.search(x)
        if a and a[2] == pair: put(j, (6 if a[1][0] == 'l' else 14) + {'c': 0, 's': 1, 'e': 2}.get(a[3][0], 3))
        l = LEG.search(x)
        if l: put(j, (10 if l[1][0] == 'l' else 18) + {'h': 0, 'k': 1, 'a': 2}.get(l[2][0], 3))
        if TRUNK.search(x): sp.append(j)
    if sp: put(sp[0], 1)
    if len(sp) > 1: put(sp[-1], 3)
    if len(sp) > 2: put(sp[len(sp) // 2], 2)
    def named(*ends): return next((j for e in ends for j, x in enumerate(n) if x.endswith(e)), None)
    put(named('_neck_01_01shjnt', '_neck_auxshjnt'), 4); put(named('_head_auxshjnt', '_head_01_01shjnt', '_neck_01_02shjnt'), 5)
    return d if all(r in d for r in MUST) else None

def load(p):
    b = gzip.open(p).read(); o = 8
    def u():
        nonlocal o; v = struct.unpack_from('<I', b, o)[0]; o += 4; return v
    def s():
        nonlocal o; n = struct.unpack_from('<H', b, o)[0]; v = b[o + 2:o + 2 + n].decode(); o += 2 + n; return v
    def f(n):
        nonlocal o; a = np.frombuffer(b, '<f4', n, o); o += 4 * n; return a
    nj = u(); J = []
    for _ in range(nj):
        n = s(); q = struct.unpack_from('<i', b, o)[0]; o += 4; J.append((n, q, f(10).astype(float)))
    for _ in range(u()): s(); k = u(); o += k
    nv = u(); pos = f(nv * 3).reshape(nv, 3); f(nv * 5)
    bi = np.frombuffer(b, '<u2', nv * 4, o).reshape(nv, 4); o += nv * 8; w = f(nv * 4).reshape(nv, 4)
    B = f(16 * nj).reshape(nj, 4, 4).transpose(0, 2, 1).astype(float); T = []
    for _ in range(u()): o += 4; k = u(); T.append(np.frombuffer(b, '<u4', k, o).reshape(-1, 3)); o += 4 * k
    f(6); C = {}
    for _ in range(u()):
        n = s(); fps, nf, _l = struct.unpack_from('<fIB', b, o); o += 9; C[n] = f(nf * nj * 10).reshape(nf, nj, 10).astype(float)
    return J, pos, bi, w, B, np.concatenate(T), C

def qm(q):
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def world(J, loc, scale=True):
    M = []
    for i, (n, p, _) in enumerate(J):
        r = loc[i]; m = np.eye(4); m[:3, :3] = qm(r[3:7]) * (r[7:10] if scale else 1); m[:3, 3] = r[:3]; M.append(m if p < 0 else M[p] @ m)
    return np.array(M)
def skin(pos, bi, w, M, B):
    S = M @ B; return np.einsum('vk,vkij,vj->vi', w, S[bi], np.c_[pos, np.ones(len(pos))])[:, :3]
def between(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); c = a @ b; v = np.cross(a, b)
    if c < -.9999:
        x = np.cross(a, [0, 1, 0] if abs(a[1]) < .9 else [1, 0, 0]); x /= np.linalg.norm(x); return 2 * np.outer(x, x) - np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def angle(A, B): return np.degrees(np.arccos(np.clip((np.trace(A.T @ B) - 1) / 2, -1, 1)))
def slerp(A, B, t):
    if t <= 0: return A
    D = A.T @ B; a = np.arccos(np.clip((np.trace(D) - 1) / 2, -1, 1))
    if a < 1e-5: return B
    if a > 3.1: return A if t < .5 else B
    K = (D - D.T) / (2 * np.sin(a)); s = a * t; return A @ (np.eye(3) + np.sin(s) * K + (1 - np.cos(s)) * K @ K)

class Donor:
    """Joints by role in Unity's space (the GLB is mirrored in x)."""
    def __init__(s, p):
        s.g = g = Glb(p); names = re.findall(r'"([^"]*)"', SRC[SRC.index('string[] Donor ='):SRC.index('/// <summary>Other names')])
        low = {k.lower(): v for k, v in g.id.items() if k}; s.ix = [low[x.lower()] for x in names]; s.root = g.id['ROOT']; s.bind = [s.u(g.bind[i]) for i in s.ix]
    F = np.diag([-1., 1, 1, 1])
    def u(s, m): return s.F @ m @ s.F
    def pose(s, clip, k):
        _, w = s.g.world(clip); k = min(int(k * (len(w) - 1)), len(w) - 1); r0 = s.u(s.g.bind[s.root]); r = s.u(w[k][s.root]); inv = r0 @ np.linalg.inv(r)
        return [inv @ s.u(w[k][i]) for i in s.ix]

F3 = np.diag([-1., 1, 1])
def mirror(d, pose):
    """The donor's pose in a mirror, as the plugin shows it on a model whose blade is in the other hand (SyncMoves.cs Turn.Now)."""
    out = []
    for r in range(22):
        o = r if r < 6 else r + 8 if r < 14 else r - 8; m = np.eye(4)
        m[:3, :3] = F3 @ pose[o][:3, :3] @ d.bind[o][:3, :3].T @ F3 @ d.bind[r][:3, :3]; m[:3, 3] = F3 @ pose[o][:3, 3]; out.append(m)
    return out

def stands(M, at):
    J, B = M[0], M[4]; y = np.linalg.inv(B)[:, 1, 3]; h = np.sort(y)[int((len(y) - 1) * .98)] - min(0, y.min()); feet = 12 in at
    low = min(y[at[12 if feet else 11]], y[at[20 if feet and 20 in at else 19]])
    return not any(j[0].lower().startswith('bip02 pelvis') or j[0] == 'DISC' for j in J) and y[at[10]] - y[at[11]] > .04 * h and low < (.3 if feet else .45) * h and y[at[0]] - low > .1 * h

def turn(model, spec, d, pose, old=False):
    J, pos, bi, w, B, T, C = model; at = roles(J); nj = len(J); par = [j[1] for j in J]
    I = np.linalg.inv(B); idle = next((C[c] for c in spec.get('idle', []) if c in C), None); H = np.ptp(pos[:, 1])
    R = world(J, [j[2] for j in J], False)
    off = [r for r, j in at.items() if np.linalg.norm(I[j][:3, 3] - R[j][:3, 3]) > .02 * H or angle(I[j][:3, :3], R[j][:3, :3]) > 8]
    ref = I
    posed = bool(off) and idle is not None and not old
    if posed: ref = world(J, idle[0], False)
    P = lambda r: ref[at[r]][:3, 3]; D0 = d.bind; flat = lambda v: v * [1, 0, 1]
    tn = np.eye(3) if posed else between(flat(P(10) - P(18)), flat(D0[10][:3, 3] - D0[18][:3, 3])); al = {}
    for r in range(22):
        al[r] = tn
        if r not in at: continue
        n = NEXT[r]
        if n >= 0 and n in at: al[r] = between(tn @ (P(n) - P(r)), D0[n][:3, 3] - D0[r][:3, 3]) @ tn
        elif r in LIKE and LIKE[r] in at: al[r] = al[LIKE[r]]
    # a hunched trunk, hips included, is laid down as one piece (joint by joint it tears round bodies)
    lie_al = {}; hunch = 0; top = next((x for x in (4, 3, 5, 2, 1) if x in at), None)
    if top is not None:
        q = between(tn @ (P(top) - P(0)), D0[top][:3, 3] - D0[0][:3, 3]); hunch = angle(np.eye(3), q)
        lie_al = {r: q @ tn for r in range(6) if r in at}
    role = {j: r for r, j in at.items()}; loc = []
    for j in range(nj): loc.append(np.linalg.inv(ref[par[j]]) @ ref[j] if par[j] >= 0 else ref[j].copy())
    carries = set()
    for j in at.values():
        a = par[j]
        while a >= 0: carries.add(a); a = par[a]
    lieloc = {}; die = next((C[c] for c in spec.get('die', []) if c in C and len(C[c]) > 1), None)
    for j in range(nj):
        if j in role or j in carries or par[j] < 0 or idle is None: continue
        q = idle[0][j]
        if abs(q[7] - 1) > .02 or abs(J[j][2][7] - 1) > .02: continue
        loc[j] = np.eye(4); loc[j][:3, :3] = qm(q[3:7]); loc[j][:3, 3] = q[:3]
        if die is not None: lieloc[j] = qm(die[-1][j][3:7])
    pel = at[0]; above = {-1}; a = par[pel]
    while a >= 0: above.add(a); a = par[a]
    wit = list(par)
    for j in range(nj):
        if j != pel and j not in above and par[j] in above: wit[j] = pel; loc[j] = np.linalg.inv(ref[pel]) @ ref[j]
    tail = lambda j: j >= 0 and 'tail' in J[j][0].lower()
    for j in range(nj):
        if top is None or not tail(j) or wit[j] < 0 or tail(wit[j]) or j in role: continue
        rot = {j: loc[j][:3, :3]}; ps = {j: np.zeros(3)}; tip = np.zeros(3)
        for k in range(j + 1, nj):
            if tail(k) and wit[k] in rot:
                rot[k] = rot[wit[k]] @ loc[k][:3, :3]; ps[k] = ps[wit[k]] + rot[wit[k]] @ loc[k][:3, 3]
                if np.linalg.norm(ps[k]) > np.linalg.norm(tip): tip = ps[k]
        along = ref[wit[j]][:3, :3].T @ (P(0) - P(top))
        if np.linalg.norm(tip) < 1e-3: continue
        lieloc[j] = between(tip, along) @ loc[j][:3, :3]
        for k in rot:
            if k != j: lieloc.pop(k, None)
    order = []; seen = set()
    def add(j):
        if j < 0 or j in seen: return
        seen.add(j); add(wit[j]); order.append(j)
    for j in range(nj): add(j)
    s = 1.; lie = np.clip((.75 - pose[0][1, 3] / D0[0][1, 3]) / .35, 0, 1); M = [None] * nj
    for j in order:
        r = role.get(j); m = np.eye(4)
        if r is not None:
            pre = D0[r][:3, :3].T @ al[r] @ ref[j][:3, :3]
            if lie > 0 and hunch >= 25 and r in lie_al: pre = slerp(pre, D0[r][:3, :3].T @ lie_al[r] @ ref[j][:3, :3], lie)
            m[:3, :3] = pose[r][:3, :3] @ pre
        else: m[:3, :3] = (M[wit[j]][:3, :3] @ slerp(loc[j][:3, :3], lieloc.get(j, loc[j][:3, :3]), lie)) if wit[j] >= 0 else ref[j][:3, :3]
        m[:3, 3] = M[wit[j]][:3, 3] + M[wit[j]][:3, :3] @ loc[j][:3, 3] if wit[j] >= 0 else loc[j][:3, 3]
        M[j] = m
    return np.array(M), len(off), hunch

def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; old = '--old' in sys.argv; G = W + 'dow4-assets/out/glb/'
    don = {'ork': Donor(G + 'orks/ork_choppaboy_choppa.glb'), 'spm': Donor(G + 'spacemarines/spm_asintercessor_chainswd.glb')}
    ps = {k: [('lying', d.pose('SE_1vs1_HI_KDb_oppB', 1)), ('falling', d.pose('SE_1vs1_HI_KDb_oppB', .35)), ('killing', d.pose('SE_1vs1_CF_KDb_oppA_var03', .4))] for k, d in don.items()}
    n = bad = 0
    # every pack beside this checkout, by its folder's name (dow4-<name>); an unknown name is an error, not an empty result
    packs = {}
    for f in sorted(glob.glob(W + 'dow4-*/pack/pack.json')):
        q = re.search(r'"donor"\s*:\s*"(\w+)"', open(f).read())
        packs[f.split('/')[-3][5:]] = 'ork' if q and q[1] == 'Ork' else 'spm'
    if set(a) - set(packs): sys.exit(f"no such pack: {sorted(set(a) - set(packs))}; there are {sorted(packs)}")
    for r, k in packs.items():
        if a and r not in a: continue
        own = []
        mp = json.load(open(W + f'dow4-{r}/pack/mapping.json'))['models']
        for q, t in (('out/models', ''), ('out/override/models', '*')):
            for m, spec in mp.items():
                p = W + f'dow4-{r}/{q}/{m}.tyrm'
                if m.startswith('bld_') or not os.path.exists(p): continue
                js = p[:-5] + '.json'
                if t: spec = {**spec, 'leftHanded': False, 'rightHanded': False, **(json.load(open(js)) if os.path.exists(js) else {})}
                M = load(p)
                if not (g := roles(M[0])) or not stands(M, g):
                    own.append(m + t + ('' if g else ' (skeleton not known)') + ('' if spec.get('melee') else ' NO MELEE CLIP') + ('' if spec.get('die') else ' NO DIE CLIP')); continue
                idle = next((M[6][c] for c in spec.get('idle', []) if c in M[6]), None)
                if idle is None: print(r, m + t, 'no idle clip'); continue
                J, pos, bi, w, B, T, C = M; v0 = skin(pos, bi, w, world(J, idle[0]), B); H = np.ptp(v0[:, 1])
                E = np.unique(np.sort(np.r_[T[:, :2], T[:, 1:], T[:, ::2]], axis=1), axis=0); l0 = np.linalg.norm(v0[E[:, 0]] - v0[E[:, 1]], axis=1)
                out = []; n += 1
                for name, pose in ps[k]:
                    if spec.get('leftHanded') or spec.get('rightHanded'): pose = mirror(don[k], pose)
                    X, off, hunch = turn(M, spec, don[k], pose, old); v = skin(pos, bi, w, X, B); l = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1)
                    out.append((name, ((l - l0) > .12 * H).mean() * 100, (l - l0).max() / H, np.ptp(v[:, 1]) / H))
                torn = max(x[1] for x in out)
                if torn > .5 or '-v' in sys.argv or '--all' in sys.argv:
                    bad += torn > .5; print(f"{r}/{m + t}: {off} joints off the bind pose, back bent {hunch:.0f}; " + ', '.join(f'{x[0]} {x[1]:.1f}% torn, worst {x[2]:.2f}, height {x[3]:.2f}' for x in out))
        if own: print(f'{r}: own melee and die clips instead of paired moves: ' + ', '.join(own))
    print(n, 'models,', bad, 'torn (more than 0.5 % of the edges longer by 12 % of the height)')
if __name__ == '__main__': main()
