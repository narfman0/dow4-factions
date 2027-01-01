#!/usr/bin/env python3
"""What the packs' buildings cost a frame (docs/building-performance.md): one base, then eight, set down in an unattended match and drawn in many ways one after
the other (plugin/BuildPerf.cs), the same buildings over the same ground in one launch.

  tools/building_cost.py orders <pack id> [rounds [scene,scene...]]     PlayerOrders for the run; scenes: one, eight, away (eight bases, the camera elsewhere)
  tools/building_cost.py read <run dir>...                              milliseconds a frame of every way against "now", window by window
Env: WAYS="name:words;name:words..." instead of the built-in list, AT="x y", SECONDS=5, SHOTS=0 (no pictures)
Run: EXTRA, SLOT and the rest as in tools/building_cost.sh."""
import os, re, statistics, sys

X, Y = (float(v) for v in os.environ.get('AT', '12 176').split())
SECONDS = float(os.environ.get('SECONDS', 5))
# the finished buildings of a base on Space Marine rules, the pack's id in the place of %s
BASE = ['hq_s1', 'production1_s1', 'production1_s2', 'production2_s1', 'production2_s2', 'production3_s1', 'researchcenter_s1', 'redeployment_s1', 'droppod_unarmed_s1',
        'listeningpost_s1', 'listeningpost_s2', 'listeningpost_s3', 'powergenerator_s1', 'powernode_edge_s1', 'turretsmall_base_s1', 'turretsmall_twinlastalon_s1', 'turretlarge_base_s1']
LOD = 'half@60,quarter@130'
WAYS = [('now', 'now'), ('hidden', 'hidden'), ('stock', 'stock'), ('old', 'variant=old'), ('half', 'variant=half'), ('quarter', 'variant=quarter'), ('plain', 'plain'), ('now', 'now'),
        ('plainall', 'plainall'), ('onscreen', 'onscreen'), ('noshadow', 'noshadow'), ('thinshadow', 'thinshadow=shadow'), ('nodonor', 'nodonor'), ('nolights', 'nolights'), ('still', 'still'),
        ('lodgroup', 'lodgroup=' + LOD), ('lodswap', 'lodswap=' + LOD), ('now', 'now')]
if os.environ.get('WAYS'):
    WAYS = [tuple(w.split(':', 1)) for w in os.environ['WAYS'].split(';')]
AWAY = {'now', 'hidden', 'stock', 'old', 'onscreen', 'nodonor', 'still'}


def orders(pack, rounds, scenes):
    o = [f'300 look {X:g} {Y:g}', '0 select none']
    step, base = 20, []
    for i, b in enumerate(BASE):
        base.append((f'bdg_{pack}_{b}', X + step * (i % 5 - 2), Y + step * (i // 5 - 1.5)))
    o += [f'0 raise {b} {x:g} {y:g} 1 {(i * 40) % 360}' for i, (b, x, y) in enumerate(base)] + ['0 wait 160']
    done = False
    for s in scenes:
        if s != 'one' and not done:
            done = True
            for n in range(1, 8):           # seven more, between those that stand there and round them
                dx, dy = ((n % 3 - 1) * 7 + (n // 3) * 2, (n // 3 - 1) * 7 + (n % 3))
                o += [f'0 raise {b} {x + dx:g} {y + dy:g} 1 {(i * 40 + 50 * n) % 360}' for i, (b, x, y) in enumerate(base)] + ['0 wait 16']
            o.append('0 wait 160')
        o += [f'0 look {-X if s == "away" else X:g} {-Y if s == "away" else Y:g}', '0 wait 60']
        ways = [w for w in WAYS if s != 'away' or w[0] in AWAY]
        for r in range(rounds):
            for i, (name, words) in enumerate(ways if r % 2 == 0 else ways[::-1]):
                o += [f'0 buildings {words}', '0 wait 12', f'0 perf {s}-{name}_{r} {SECONDS:g}', '0 wait 4', '0 measured']
                if r == 0 and os.environ.get('SHOTS') != '0':
                    o += [f'0 shot {s}-{name}', '0 wait 6']
    print('|'.join(o + ['0 buildings now']))


def read(runs):
    for run in runs:
        got, more, order = {}, {}, []
        for l in open(run + '/factions/factions.log', errors='replace'):
            m = re.search(r' frames (\w+)-(\w+)_(\d+): (\d+) in [\d.]+ s = ([\d.]+) ms each.*?median ([\d.]+), 95 of 100 under ([\d.]+)', l)
            if m:
                got.setdefault(m[1], []).append((m[2], int(m[3]), float(m[5]), float(m[6]), float(m[7])))
            m = re.search(r' perf (\w+)-(\w+)_(\d+):(.*?)\| buildings of ours (\d+), on screen (\d+), switched off by the game (\d+) \| overlay ms a frame: .*?update ([\d.]+)', l)
            if m:
                w = m[4].split()
                d = {k: float(v) for k, v in zip(w[::2], w[1::2])}
                d.update(ours=int(m[5]), seen=int(m[6]), parked=int(m[7]), overlay=float(m[8]))
                more.setdefault((m[1], m[2]), []).append(d)
        print('\n' + run)
        for s, l in got.items():
            # against the middle of the "now" windows of the same round
            base = {r: statistics.median(x[3] for x in l if x[0] == 'now' and x[1] == r) for r in {x[1] for x in l if x[0] == 'now'}}
            names = list(dict.fromkeys(x[0] for x in l))
            print(f'\n### {s}\n| Way | Middle frame ms | against now | each round | 95 of 100 | main | render | card | triangles | draws | our poses |\n|' + '---|' * 11)
            for n in names:
                w = [x for x in l if x[0] == n]
                d = [x[3] - base[x[1]] for x in w if x[1] in base]
                k = more.get((s, n), [{}])
                f = lambda key, by=1, form='.2f': format(statistics.mean(x.get(key, 0) for x in k) / by, form)
                wait = statistics.mean(x.get('main', 0) - x.get('wait', 0) for x in k)
                print(f"| {n} | {statistics.median(x[3] for x in w):.2f} | {statistics.mean(d):+.2f} | {' '.join(f'{x:+.2f}' for x in d)} | {statistics.median(x[4] for x in w):.2f} | {wait:.2f} | {f('render')} | {f('gpu')} | {f('triangles', 1e6)} M | {f('draws', 1, '.0f')} | {f('overlay')} |")


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'orders':
        orders(a[1], int(a[2]) if len(a) > 2 else 3, a[3].split(',') if len(a) > 3 else ['one', 'eight', 'away'])
    elif len(a) >= 2 and a[0] == 'read':
        read(a[1:])
    else:
        sys.exit(__doc__)
