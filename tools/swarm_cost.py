#!/usr/bin/env python3
"""What a Tyranid swarm costs a frame (docs/swarm-performance.md): gaunts, half Termagants, half Hormagaunts, in an unattended match, drawn in many ways one
after the other (plugin/SwarmPerf.cs), the same animals on the same ground in one launch. Run it with tools/swarm_cost.sh.

  tools/swarm_cost.py orders [rounds [scene,scene...]]     PlayerOrders; scenes: <150|300><normal|near|away> standing, fight<150|300><normal|near>: a saved
                                                           battle against Orks, loaded again for every window (the looks of a battle's start are over by then); scan<150|300><normal|near>: the look through the whole scene
  tools/swarm_cost.py read <run dir>...                    every way against the "now" windows right before and behind it
Env: WAYS="name:words;name:words..." instead of the built-in lists, WINDOW=4 (seconds), SHOTS=0 (no pictures), AT="x y\""""
import os, re, statistics, sys

X, Y = (float(v) for v in os.environ.get('AT', '12 176').split())
SECONDS = float(os.environ.get('WINDOW', 4))
T, H = 'unit_tyr_termagant', 'unit_tyr_hormagaunt'
ALL = ['hidden', 'stock', 'low:level=low', 'far:level=far', 'noshadow', 'onscreen', 'still', 'bones2', 'nomotion', 'nodonor', 'scan', 'nolook']
FEW = ['hidden', 'stock', 'low:level=low', 'far:level=far', 'noshadow', 'onscreen']
AWAY = ['hidden', 'stock', 'onscreen', 'still', 'nodonor', 'nolook']
FIGHT = ['hidden', 'stock', 'low:level=low', 'far:level=far', 'noshadow', 'onscreen', 'still', 'neither:hidden+still']
SMOOTH = ['scan']
ORKS = ['unit_ork_choppaboy_choppa_default', 'unit_ork_shootaboy_shoota_default', 'unit_ork_deffdread_bigshoota_default']


def ways(default):
    l = os.environ['WAYS'].split(';') if os.environ.get('WAYS') else default
    return [tuple(w.split(':', 1)) if ':' in w else (w, w) for w in l]


def swarm(n, x, y):
    """n gaunts in squads of 15, five squads a row, the two kinds by turns."""
    return [f'0 spawn {(T, H)[i % 2]} {x + 9.5 * (i % 5 - 2):g} {y + 9.5 * (i // 5 - 1.5):g}' for i in range(n // 15)]


def orders(rounds, scenes):
    o, there, foes, shots = [f'300 look {X:g} {Y:g}', '0 select none'], 0, False, os.environ.get('SHOTS') != '0'
    for s in scenes:
        m = re.fullmatch(r'(fight|scan)?(\d+)(\w+)', s)
        fight, n, view = m[1] == 'fight', int(m[2]), m[3]
        if fight:
            # one saved battle, both sides standing apart; every window loads it again and lets them run into each other
            o += [f'0 look {X:g} {Y:g}'] + [f'0 foes {u} {X + 28 + 7 * (i // 6):g} {Y + 8 * (i % 6 - 2.5):g} 2' for i, u in enumerate((ORKS[:2] * 9 + ORKS[2:] * 6)[:n // 15 + 4])] if not foes else []
            foes = True
            if there < n:
                o += [f'0 select none', f'0 look {X:g} {Y:g}'] + swarm(n, X - 14, Y)
                there = n
            o += ['0 wait 20', '0 save x', '0 wait 100']
            for r in range(rounds):
                seq = [('now', 'now')] + [x for w in ways(FIGHT) for x in (w, ('now', 'now'))][:-1]
                for name, words in seq if r % 2 == 0 else seq[::-1]:
                    o += ['0 load x', '0 wait 220', '0 zoom ' + ('0.35' if view == 'near' else 'home'), f'0 look {X + 6:g} {Y:g}', f'0 units {words}', f'0 attackmove {T}* {X + 22:g} {Y:g}', f'0 attackmove {H}* {X + 26:g} {Y:g}',
                          '0 wait 20', f'0 perf {s}-{name}_{r} {SECONDS:g}'] + ([f'0 wait 90', f'0 shot {s}-{name}'] if shots and r == 0 else ['0 wait 10']) + ['0 measured']
            continue
        if there < n:
            o += swarm(n, X, Y)[there // 15:] + ['0 wait 160']
            there = n
        o += [f'0 zoom {"0.35" if view == "near" else "home"}', f'0 look {-X if view == "away" else X:g} {-Y if view == "away" else Y:g}', '0 wait 60']
        for r in range(rounds):
            w = ways(SMOOTH if m[1] else AWAY if view == 'away' else ALL if s == '300normal' else FEW)
            for name, words in [('now', 'now')] + [x for v in (w if r % 2 == 0 else w[::-1]) for x in (v, ('now', 'now'))]:
                o += [f'0 units {words}', '0 wait 8', f'0 perf {s}-{name}_{r} {SECONDS:g}', '0 wait 10', '0 measured']
                if shots and r == 0:
                    o += [f'0 shot {s}-{name}', '0 wait 6']
    print('|'.join(o + ['0 units now', '0 slots x']))


FRAMES = re.compile(r' frames (\w+)-(\w+)_(\d+): (\d+) in [\d.]+ s = ([\d.]+) ms each, the longest ([\d.]+) ms; median ([\d.]+), 95 of 100 under ([\d.]+), 99 under ([\d.]+)')
PERF = re.compile(r' perf (\w+)-(\w+)_(\d+):(.*?)\| buildings.*?\| overlay ms a frame: scan ([\d.]+) update ([\d.]+) \[valid ([\d.]+) decide ([\d.]+) sample ([\d.]+) apply ([\d.]+)\].*?\| units of ours (\d+), shown \d+, on screen (\d+) with (\d+) triangles, switched off by the game (\d+), bodies (\d+)')


def windows(run):
    """{scene: [window]} in the order they were played"""
    seq = {}
    for l in open(run + '/factions/factions.log', errors='replace'):
        if m := FRAMES.search(l):
            seq.setdefault(m[1], []).append({'way': m[2], 'round': int(m[3]), 'mean': float(m[5]), 'worst': float(m[6]), 'mid': float(m[7]), 'p95': float(m[8]), 'p99': float(m[9])})
        elif m := PERF.search(l):
            w = m[4].split()
            d = {k: float(v) for k, v in zip(w[::2], w[1::2])}
            d.update(zip(('scan', 'update', 'valid', 'decide', 'sample', 'apply', 'ours', 'seen', 'tris', 'parked', 'bodies'), map(float, m.groups()[4:])))
            for x in seq.get(m[1], []):
                if (x['way'], x['round']) == (m[2], int(m[3])) and 'gpu' not in x:
                    x.update(d)
                    break
    return {s: [x for x in l if 'gpu' in x] for s, l in seq.items()}


def read(runs):
    for run in runs:
        print('\n' + run)
        for l in open(run + '/factions/factions.log', errors='replace'):
            if ' perf: frame timing' in l:
                print(l.split(' perf: ')[1].strip())
                break
        for s, l in windows(run).items():
            now = [i for i, x in enumerate(l) if x['way'] == 'now']
            if not now:
                continue
            for i, x in enumerate(l):
                near = [j for j in (max((j for j in now if j < i), default=None), min((j for j in now if j > i), default=None)) if j is not None]
                for k in ('mid', 'p95', 'main', 'render', 'gpu'):
                    x['d_' + k] = x[k] - statistics.mean(l[j][k] for j in near) if near else 0.0
            a = [l[i] for i in now]
            print(f"\n### {s}: {max(x['ours'] for x in a):.0f} of ours, {statistics.median(x['seen'] for x in a):.0f} on the screen; \"now\" alone goes from {min(x['mid'] for x in a):.2f} to {max(x['mid'] for x in a):.2f} ms\n"
                  "| Way | windows | frame ms, middle | 95 of 100 under | against now (spread) | 95 of 100 against now | longest frame | main thread | render thread | graphics card | graphics card against now (spread) | our poses | triangles, all passes | draws | memory MB |\n|" + '---|' * 15)
            for n in dict.fromkeys(x['way'] for x in l):
                w = [x for x in l if x['way'] == n]
                f = lambda k, by=1, form='.2f': format(statistics.median(x.get(k, 0) for x in w) / by, form)
                spread = lambda k: f"{min(x[k] for x in w):+.2f} to {max(x[k] for x in w):+.2f}"
                print(f"| {n} | {len(w)} | {f('mid')} | {f('p95')} | **{f('d_mid', 1, '+.2f')}** ({spread('d_mid')}) | {f('d_p95', 1, '+.2f')} | {f('worst', 1, '.0f')} | {f('main')} | {f('render')} | {f('gpu')} | **{f('d_gpu', 1, '+.2f')}** ({spread('d_gpu')}) | "
                      f"{f('update')} | {f('triangles', 1e6)} M | {f('draws', 1, '.0f')} | {f('used_bytes', 1e6, '.0f')} + {f('gfx_bytes', 1e6, '.0f')} |")


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'orders':
        orders(int(a[1]) if len(a) > 1 else 3, a[2].split(',') if len(a) > 2 else ['150normal', '300normal', '300near', '300away'])
    elif len(a) >= 2 and a[0] == 'read':
        read(a[1:])
    else:
        sys.exit(__doc__)
