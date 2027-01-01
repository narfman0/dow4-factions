#!/usr/bin/python3
"""How big every model of a pack is drawn, in metres, beside the room the simulation gives it and beside the game's own units. Without the game.

    tank_sizes.py <pack repo>...                  every unit model as a table for docs/tank-sizes.md, the largest first
    tank_sizes.py --local <pack repo>...          the local stand-ins (out/override) instead; the Tyranids have nothing else and are always measured there
    tank_sizes.py --stock <folder of glb files>   the game's own units (dow4-assets out/glb)
    tank_sizes.py --buildings ...                 the buildings instead of the units
    tank_sizes.py --sheet <picture.png> [--old <folder with the packs' earlier mapping.json>] <pack repo>...   a line-up of a pack's units at one scale
         with a grid of one metre; --stock-row <glb,...>[=<folder>] puts units of the game in front. With --old every changed model stands there twice

Width, height and length are those of the drawn figure standing idle (first picture of its first idle clip), weapons, masts and banners included. "height"
is the number in pack/mapping.json: the height of the model file as it was built, so a raised sword or a bent knee makes the two differ. "Head" is the top
of the head, for figures whose file has a joint of that name. "Room" is the donor's footprint (BodyWidth x BodyLength, or the radius of a man), which stays
whatever the height is. Needs numpy, Pillow for the sheet, and the numbers of the local dow4-decomp checkout (data/sim_data.json; env SIM=<file>).
"""
import fnmatch
import json
import os
import re
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import muzzles


def jsonc(path):
    return json.loads(re.sub(r'^\s*//.*$', '', open(path).read(), flags=re.M))


class Figure:
    """points (metres, x right, y up, z ahead), triangles, and the numbers of one drawn figure"""

    def __init__(self, label, at, tri, head=None, height=None):
        self.label, self.at, self.tri, self.head, self.height = label, at, tri, head, height
        used = at[np.unique(tri)]
        self.lo, self.hi = used.min(0), used.max(0)
        self.w, self.h, self.l = self.hi - self.lo


def packed(path, spec, label):
    m = muzzles.Model(path, dict(spec, fire=[]))
    heads = [j for j, n in enumerate(m.names) if re.search(r'head|helmet|skull', n, re.I) and not re.search(r'aim|eff_|light|nub|end$', n, re.I)]
    own = m.at[np.isin(m.owner, heads)]
    return Figure(label, m.at, m.tri, float(own[:, 1].max() - m.at[:, 1].min()) if len(own) > 30 else None, spec.get('height'))


def stock(path):
    """a unit of the game as dow4-assets exports it (.glb, one skin), in the first picture of its plain idle clip"""
    b = open(path, 'rb').read()
    n = struct.unpack_from('<I', b, 12)[0]
    j, blob = json.loads(b[20:20 + n]), b[28 + n:]

    def acc(i):
        a = j['accessors'][i]
        v, kind = j['bufferViews'][a['bufferView']], {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]
        k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
        o, size = v.get('byteOffset', 0) + a.get('byteOffset', 0), np.dtype(kind).itemsize * k
        step = v.get('byteStride', size)
        raw = np.lib.stride_tricks.as_strided(np.frombuffer(blob, np.uint8, offset=o, count=(a['count'] - 1) * step + size), (a['count'], size), (step, 1)) if step != size else np.frombuffer(blob, np.uint8, a['count'] * size, o).reshape(-1, size)
        out = np.ascontiguousarray(raw).view(kind).reshape(a['count'], k)
        return out / float(np.iinfo(out.dtype).max) if a.get('normalized') else out

    nodes, clips = j['nodes'], {a['name']: a for a in j.get('animations', [])}
    pose = [[np.array(x.get('translation', (0, 0, 0)), float), np.array(x.get('rotation', (0, 0, 0, 1)), float), np.array(x.get('scale', (1, 1, 1)), float)] for x in nodes]
    clip = next((c for c in ('default_idle', 'hostile_idle', 'altA_idle') if c in clips), None) or next((c for c in sorted(clips) if re.search('idle', c)), None)
    for ch in clips[clip]['channels'] if clip else []:
        k = {'translation': 0, 'rotation': 1, 'scale': 2}.get(ch['target']['path'])
        if k is not None:
            pose[ch['target']['node']][k] = acc(clips[clip]['samplers'][ch['sampler']]['output'])[0].astype(float)
    world, up = {}, {c: i for i, x in enumerate(nodes) for c in x.get('children', [])}

    def put(i):
        if i not in world:
            m = muzzles.trs([*pose[i][0], *pose[i][1], *pose[i][2]]) if 'matrix' not in nodes[i] else np.array(nodes[i]['matrix']).reshape(4, 4).T
            world[i] = put(up[i]) @ m if i in up else m
        return world[i]

    pts, tris, n = [], [], 0
    for i, x in enumerate(nodes):
        if 'mesh' not in x:
            continue
        for p in j['meshes'][x['mesh']]['primitives']:
            a = p['attributes']
            v = acc(a['POSITION']).astype(float)
            v4 = np.concatenate([v, np.ones((len(v), 1))], 1)
            if 'skin' in x and 'JOINTS_0' in a:
                s = j['skins'][x['skin']]
                m = np.array([put(k) for k in s['joints']]) @ acc(s['inverseBindMatrices']).astype(float).reshape(-1, 4, 4).transpose(0, 2, 1)
                J, W = acc(a['JOINTS_0']).astype(int), acc(a['WEIGHTS_0']).astype(float)
                v = sum(W[:, c:c + 1] * np.einsum('nij,nj->ni', m[J[:, c]], v4)[:, :3] for c in range(4))
            else:
                v = (v4 @ put(i).T)[:, :3]
            pts.append(v)
            tris.append(acc(p['indices']).reshape(-1, 3).astype(int) + n)
            n += len(v)
    at = np.concatenate(pts)
    return Figure(os.path.basename(path)[:-4], at, np.concatenate(tris))


def donors(mapping, sim):
    """{pack model: [the game's units it stands for]}: the longest key wins, as in plugin/Mapping.cs"""
    keys, out = sorted(mapping['units'].items(), key=lambda kv: -len(kv[0])), {}
    for v in sim['models']:
        for key, model in keys:
            if fnmatch.fnmatchcase(v, key):
                out.setdefault(model, []).append(v)
                break
    return out


def room(sim, on):
    v = next((sim['models'][d] for d in on if sim['models'][d].get('$class') == 'VehicleSimulationData'), None)
    if v:
        return f"{v['BodyWidth']:.3g} x {v['BodyLength']:.3g}"
    v = next((sim['models'][d] for d in on if 'BodyRadius' in sim['models'][d]), None)
    return f"{2 * v['BodyRadius']:.2g} round" if v else '-'


def load(repo, mapping, local=False, want=lambda m: not m.startswith('bld_')):
    for model, spec in mapping['models'].items():
        if not want(model):
            continue
        path = f"{repo}/out/models/{spec.get('file', model + '.tyrm')}"
        if local:
            path = f'{repo}/out/override/models/{model}.tyrm'
            if os.path.exists(path[:-5] + '.json'):
                spec = dict(spec, **jsonc(path[:-5] + '.json'))
        if os.path.exists(path):
            yield model, packed(path, spec, model)


PX, YAW, PITCH = 26, np.radians(-38), np.radians(18)      # pixels a metre; seen from the front right, a little from above


def draw(fig, rng=np.random.default_rng(1)):
    """a figure as an image: its surface as shaded points, no perspective. Returns (image, pixel column of its middle, pixel row of its ground)"""
    from PIL import Image
    a, b, c = (fig.at[fig.tri[:, k]] for k in range(3))
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1) + 1e-12
    t = np.repeat(np.arange(len(area)), rng.multinomial(int(min(900000, 60000 + area.sum() * PX * PX * 2)), area / area.sum()))
    r, q = np.sqrt(rng.random(len(t)))[:, None], rng.random(len(t))[:, None]
    p, n = a[t] * (1 - r) + b[t] * r * (1 - q) + c[t] * r * q, (n / area[:, None])[t]
    p = p - [(fig.lo[0] + fig.hi[0]) / 2, 0, (fig.lo[2] + fig.hi[2]) / 2]
    cy, sy, cp, sp = np.cos(YAW), np.sin(YAW), np.cos(PITCH), np.sin(PITCH)
    right, ahead = np.array([-cy, 0, -sy]), np.array([-sy, 0, cy])      # the figure looks along +z, at us
    up, eye = np.array([0, cp, 0]) - ahead * sp, ahead * cp + np.array([0, sp, 0])
    u, v, d = p @ right, p @ up, p @ eye
    x0, y0 = u.min(), v.min()
    W, H = int((u.max() - x0) * PX) + 2, int((v.max() - y0) * PX) + 2
    light = np.abs(n @ (eye * 0.6 + up * 0.5 + right * -0.35)).clip(0, 1)
    g, o = np.zeros((H, W, 4), np.uint8), np.argsort(d)
    col = (50 + 190 * light[o]).astype(np.uint8)
    g[H - 1 - ((v[o] - y0) * PX).astype(int), ((u[o] - x0) * PX).astype(int)] = np.stack([col, col, col, np.full(len(col), 255, np.uint8)], 1)
    return Image.fromarray(g), -x0 * PX, H + y0 * PX


def sheet(rows, path, wide=2300):
    """rows: [(title, [Figure])]; a row goes on in the next line when it is too long"""
    from PIL import Image, ImageDraw
    lines = []
    for title, figs in rows:
        now, x = [], 20
        for f in figs:
            im, _, ground = draw(f)
            w = max(im.width, 90)
            if now and x + w > wide:
                lines.append((title, now))
                now, x, title = [], 20, ''
            now.append((f, im, ground, x + (w - im.width) // 2))
            x += w + 16
        lines.append((title, now))
    tall = [int(max(g for _, _, g, _ in l)) + 20 for _, l in lines]
    low = [int(max(i.height - g for _, i, g, _ in l)) + 48 for _, l in lines]
    I = Image.new('RGB', (wide + 20, sum(tall) + sum(low)), (26, 28, 34))
    d, y = ImageDraw.Draw(I), 0
    for (title, l), t, b in zip(lines, tall, low):
        base = y + t
        for m in range(0, int(t / PX / np.cos(PITCH)) + 1):
            yy = base - m * PX * np.cos(PITCH)
            d.line([0, yy, wide + 20, yy], fill=(70, 74, 86) if m % 5 == 0 else (40, 43, 52))
        d.text((6, y + 2), title, fill=(255, 220, 120))
        for n, (f, im, ground, x) in enumerate(l):
            I.paste(im, (x, int(base - ground)), im)
            d.text((x, base + b - 46 + (n % 2) * 22), f'{f.label}\n{f.w:.1f} x {f.h:.1f} x {f.l:.1f}', fill=(200, 206, 218), spacing=0)
        y = base + b
    I.save(path)


def main():
    a = sys.argv[1:]
    if not a or '-h' in a or '--help' in a:
        sys.exit(__doc__)

    def take(key, default=None):
        if key not in a:
            return default
        i = a.index(key)
        v = a[i + 1]
        del a[i:i + 2]
        return v

    def flag(key):
        return key in a and not a.remove(key)
    picture, old, stock_row = take('--sheet'), take('--old'), take('--stock-row')
    local, buildings = flag('--local'), flag('--buildings')
    if flag('--stock'):
        import glob
        print('| The game\'s own | Width | Height | Length |\n|---|---|---|---|')
        for f in sorted(glob.glob(a[0] + '/**/*.glb', recursive=True)):
            if 'wreck' not in f:
                s = stock(f)
                print(f'| {s.label} | {s.w:.1f} | {s.h:.1f} | {s.l:.1f} |', flush=True)
        return
    sim = json.load(open(os.environ.get('SIM', os.path.expanduser('~/workspace/dow4-decomp/data/sim_data.json'))))
    want = (lambda m: m.startswith(('bld_', 'belfry'))) if buildings else (lambda m: not m.startswith(('bld_', 'belfry')))
    rows = []
    if stock_row:
        names, _, folder = stock_row.partition('=')
        folder = folder or os.path.expanduser('~/workspace/dow4-assets/out/glb')
        rows.append(("the game's own", [stock(next(p for p in (f'{folder}/{s}/{n}.glb' for s in os.listdir(folder)) if os.path.exists(p))) for n in names.split(',')]))
    if not picture:
        print('| Pack | Model | "height" | Width | Height | Length | Head | Stands on (donor) | Room, width x length |\n|---|---|---|---|---|---|---|---|---|')
    for repo in a:
        pack, m = jsonc(repo + '/pack/pack.json'), jsonc(repo + '/pack/mapping.json')
        here = local or pack['id'] == 'tyr'
        on, figs = donors(m, sim), sorted(load(repo, m, here, want), key=lambda f: -f[1].w * f[1].l)
        if picture:
            was = {}
            if old:
                om = jsonc(f"{old}/{os.path.basename(os.path.realpath(repo))}/pack/mapping.json")
                for model, f in load(repo, om, here, lambda x: want(x) and om['models'][x].get('height') != m['models'].get(x, {}).get('height')):
                    f.label += ', today'
                    was[model] = f
            rows.append((pack['name'], [x for model, f in figs for x in ([was[model]] if model in was else []) + [f]]))
            continue
        for model, f in figs:
            head = f'{f.head:.1f}' if f.head else '-'
            d = on.get(model, [])
            print(f"| {pack['name']} | {model} | {f.height if f.height else 'by the donor'} | {f.w:.1f} | {f.h:.1f} | {f.l:.1f} | {head} | {d[0] if d else '-'} | {room(sim, d)} |", flush=True)
    if picture:
        sheet(rows, picture)


if __name__ == '__main__':
    main()
