#!/usr/bin/python3
"""How big each pack's vehicles are drawn, in metres, beside the room the simulation gives them. Without the game.

    tank_sizes.py <pack repo>...

For every built model that stands on a vehicle of the donor: height in the game (mapping.json), width and length at that height (guns
included, the rest pose of out/models/<model>.tyrm), and the donor's footprint (BodyWidth x BodyLength), which stays whatever the height is.
Needs numpy and the numbers of the local dow4-decomp checkout (data/sim_data.json; env SIM=<file>). Results: docs/tank-sizes.md
"""
import fnmatch
import gzip
import json
import os
import re
import struct
import sys


def box(path):
    """Bounding box of a .tyrm (plugin/TyrModel.cs): x, y, z sizes of the model as it was built."""
    d = gzip.open(path).read()
    assert d[:4] == b'TYRM', path
    p = 8

    def u32():
        nonlocal p
        p += 4
        return struct.unpack_from('<I', d, p - 4)[0]

    def skip_name():
        nonlocal p
        p += 2 + struct.unpack_from('<H', d, p)[0]
    nj = u32()
    for _ in range(nj):
        skip_name()
        p += 44
    for _ in range(u32()):
        skip_name()
        n = u32()
        p += n
    nv = u32()
    p += nv * (12 + 12 + 8 + 8 + 16) + nj * 64
    for _ in range(u32()):
        p += 4
        n = u32()
        p += n * 4
    b = struct.unpack_from('<6f', d, p)
    return [b[i + 3] - b[i] for i in range(3)]


def jsonc(path):
    return json.loads(re.sub(r'^\s*//.*$', '', open(path).read(), flags=re.M))


if len(sys.argv) < 2:
    sys.exit(__doc__)
sim = json.load(open(os.environ.get('SIM', os.path.expanduser('~/workspace/dow4-decomp/data/sim_data.json'))))
vehicles = {k: v for k, v in sim['models'].items() if v.get('$class') == 'VehicleSimulationData'}
print('| Pack | Model | Width | Height | Length | Stands on (donor) | Footprint, width x length |\n|---|---|---|---|---|---|---|')
for repo in sys.argv[1:]:
    pack, m = jsonc(repo + '/pack/pack.json'), jsonc(repo + '/pack/mapping.json')
    pats = sorted(m['units'].items(), key=lambda kv: -len(kv[0]))
    rows, taken = {}, {}
    for v in vehicles:
        # the pack model of a donor vehicle: the longest key wins, as in plugin/Mapping.cs; "tau_x*" is the twin of "<donor>_x*"
        for key, model in pats:
            if fnmatch.fnmatchcase(v, key):
                taken.setdefault(model, []).append(v)
                break
    for model, on in taken.items():
        f = f'{repo}/out/models/{model}.tyrm'
        h = m['models'].get(model, {}).get('height')
        if not os.path.exists(f):
            continue
        x, y, z = box(f)
        k = h / y if h else 0
        v = vehicles[on[0]]
        rows[model] = (h or 0, f"| {pack['name']} | {model} | " + (f'{x * k:.1f} | {h:.1f} | {z * k:.1f}' if h else '- | by the donor | -') + f" | {on[0]} | {v['BodyWidth']:g} x {v['BodyLength']:g} |")
    for _, line in sorted(rows.values(), key=lambda r: -r[0]):
        print(line)
