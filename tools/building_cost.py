#!/usr/bin/env python3
"""What the packs' buildings cost a frame (docs/building-performance.md): one base, then eight, set down in an unattended match and drawn in many ways one after
the other (plugin/BuildPerf.cs), the same buildings over the same ground in one launch.

  tools/building_cost.py orders <pack id> [rounds [scene,scene...]]     PlayerOrders for the run; scenes: one, eight, away (eight bases, the camera elsewhere)
  tools/building_cost.py read <run dir>...                              milliseconds a frame of every way against "now", window by window
NOWS=1 puts a "now" window between every two ways.
Env: WAYS="name:words;name:words..." instead of the built-in list, AT="x y", WINDOW=5 (seconds), SHOTS=0 (no pictures)
Run: EXTRA, SLOT and the rest as in tools/building_cost.sh."""
import os, re, statistics, sys

X, Y = (float(v) for v in os.environ.get('AT', '12 176').split())
SECONDS = float(os.environ.get('WINDOW', 5))
# the finished buildings of a base on Space Marine rules, the pack's id in the place of %s
BASE = ['hq_s1', 'production1_s1', 'production1_s2', 'production2_s1', 'production2_s2', 'production3_s1', 'researchcenter_s1', 'redeployment_s1', 'droppod_unarmed_s1',
        'listeningpost_s1', 'listeningpost_s2', 'listeningpost_s3', 'powergenerator_s1', 'powernode_edge_s1', 'turretsmall_base_s1', 'turretsmall_twinlastalon_s1', 'turretlarge_base_s1']
LOD = 'half@60,quarter@130'
WAYS = [('now', 'now'), ('hidden', 'hidden'), ('stock', 'stock'), ('old', 'variant=old'), ('half', 'variant=half'), ('quarter', 'variant=quarter'), ('plain', 'plain'), ('now', 'now'),
        ('plainall', 'plainall'), ('onscreen', 'onscreen'), ('noshadow', 'noshadow'), ('thinshadow', 'thinshadow=shadow'), ('nodonor', 'nodonor'), ('nolights', 'nolights'), ('still', 'still'),
        ('lodgroup', 'lodgroup=' + LOD), ('lodswap', 'lodswap=' + LOD), ('now', 'now')]
if os.environ.get('WAYS'):
    WAYS = [tuple(w.split(':', 1)) for w in os.environ['WAYS'].split(';')]
if os.environ.get('NOWS'):
    WAYS = [('now', 'now')] + [x for w in WAYS if w[0] != 'now' for x in (w, ('now', 'now'))]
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
    """Every window against the "now" windows right before and behind it, in the order they were played: the match itself gets slower and faster over the minutes."""
    for run in runs:
        seq, more = {}, {}
        for l in open(run + '/factions/factions.log', errors='replace'):
            m = re.search(r' frames (\w+)-(\w+)_(\d+): (\d+) in [\d.]+ s = ([\d.]+) ms each.*?median ([\d.]+), 95 of 100 under ([\d.]+)', l)
            if m:
                seq.setdefault(m[1], []).append({'way': m[2], 'mid': float(m[6]), 'high': float(m[7])})
            m = re.search(r' perf (\w+)-(\w+)_(\d+):(.*?)\| buildings of ours (\d+), on screen (\d+), switched off by the game (\d+) \| overlay ms a frame: .*?update ([\d.]+)', l)
            if m:
                w = m[4].split()
                d = {k: float(v) for k, v in zip(w[::2], w[1::2])}
                d.update(ours=int(m[5]), seen=int(m[6]), parked=int(m[7]), overlay=float(m[8]))
                more.setdefault(m[1], []).append(d)
        print('\n' + run)
        for s, l in seq.items():
            k = more.get(s, [])
            if len(k) == len(l) + 1 or len(k) == len(l) - 1:       # (the log's last window was cut off)
                k = l = None
            if k is None or len(k) != len(l):
                print(f'{s}: {len(seq[s])} windows, {len(more.get(s, []))} of them with their shares: not read')
                continue
            for x, y in zip(l, k):
                x.update(y)
            now = [i for i, x in enumerate(l) if x['way'] == 'now']
            for i, x in enumerate(l):
                near = [j for j in now if j != i]
                near = [j for j in (max((j for j in near if j < i), default=None), min((j for j in near if j > i), default=None)) if j is not None]
                for key in ('mid', 'high', 'gpu'):
                    x['d_' + key] = x[key] - statistics.mean(l[j][key] for j in near) if near else 0.0
            # another test on the same card throws whole windows off (24 ms, then 40): the calm ones are those within 0.6 ms of the fastest "now", or faster
            floor = min(l[i]['mid'] for i in now) if now else 0.0
            calm = lambda w: [x['mid'] for x in w if x['mid'] <= floor + 0.6]
            calm_now = statistics.median(calm([l[i] for i in now])) if now else 0.0
            print(f"\n### {s}: {max(x['seen'] for x in l)} buildings on the screen\n| Way | windows | frame ms | against now (middle, spread) | 95 of 100 against now | graphics card ms | against now (middle, spread) | triangles | draws | our poses ms | calm windows only, ms against calm now |\n|" + '---|' * 11)
            for n in dict.fromkeys(x['way'] for x in l):
                w = [x for x in l if x['way'] == n]
                f = lambda key, by=1, form='.2f': format(statistics.median(x.get(key, 0) for x in w) / by, form)
                spread = lambda key: f"{min(x[key] for x in w):+.2f} to {max(x[key] for x in w):+.2f}"
                print(f"| {n} | {len(w)} | {f('mid')} | **{f('d_mid', 1, '+.2f')}** ({spread('d_mid')}) | {f('d_high', 1, '+.2f')} | {f('gpu')} | **{f('d_gpu', 1, '+.2f')}** ({spread('d_gpu')}) | {f('triangles', 1e6, '.1f')} M | {f('draws', 1, '.0f')} | {f('overlay')} | {(format(statistics.median(calm(w)) - calm_now, '+.2f') + f' ({len(calm(w))})') if calm(w) else '-'} |")


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'orders':
        orders(a[1], int(a[2]) if len(a) > 2 else 3, a[3].split(',') if len(a) > 3 else ['one', 'eight', 'away'])
    elif len(a) >= 2 and a[0] == 'read':
        read(a[1:])
    else:
        sys.exit(__doc__)
