#!/usr/bin/env python3
"""What one look or one effect costs a frame, without a battle (docs/effects-plan.md): the same few shown over empty ground, one kind after the other, with empty
windows between them. A battle differs by several ms from one window to the next; this does not, so it says in one launch where the time goes.

  tools/effect_price.py orders <list.txt> [rounds]    PlayerOrders for the run
  tools/effect_price.py read <run dir>... [LIMIT=x]   ms a frame above the best empty window of the run, the best round of each line, dearest first

Lines of the list: "name: fx <asset id>[~#rrggbb][~x0.5][~form:light=0_rate=0.5] 12"    twelve of them, those that run out started again every 1.5 s
                   "name: guns <gun of the game>[~every0.5] 10"                          ten of them firing side by side
                   "name: guns =<name>/<gun>[~every0.5] 10"                              the same as the line with "gun": "<name>" in a pack's effects.json shows that gun
Run: PICTURE="1920x1080 medium" tools/box_away.sh <pack> <out> HumanPlayer=true "PlayerOrders=$(tools/effect_price.py orders list.txt)" (AT="x y" = the ground).
Other programs on the machine spoil it: of the rounds of one line the cheapest counts."""
import os, re, statistics, sys

AT, SECONDS = os.environ.get('AT', '12 176'), 2.5


def orders(f, rounds):
    lines = []
    for l in open(f):
        l = l.strip()
        if l and l[0] != '#':
            name, rest = l.split(':', 1)
            kind, what, n = rest.split()
            lines.append((name, kind, what, int(n)))
    out = [f'400 look {AT}', '416 select none', '0 wait 40']
    for r in range(rounds):
        for i, (name, kind, what, n) in enumerate(lines if r % 2 == 0 else lines[::-1]):
            if i % 4 == 0:
                out += [f'0 frames none_{r}_{i} {SECONDS}', '0 wait 4', '0 measured']
            out += [f'0 {kind} {",".join([what] * n)} {AT} {SECONDS + 4.5}', f'0 frames {name}_{r} {SECONDS}']
            out += (['0 wait 50', f'0 shot {name}'] if r == 0 else ['0 wait 4']) + ['0 measured', '0 wait 10']
        out += [f'0 frames none_{r}_end {SECONDS}', '0 wait 4', '0 measured']
    print('|'.join(out))


def read(runs, limit):
    got = {}
    for run in runs:
        seq = []
        for l in open(run + '/factions/factions.log', errors='replace'):
            m = re.search(r' frames (\S+?)_(\d+)(_\w+)?: .* = ([\d.]+) ms each.*median ([\d.]+), 95 of 100 under ([\d.]+)', l)
            if m:
                seq.append((m[1], float(m[5]), float(m[6])))
        empty = min(x[1] for x in seq if x[0] == 'none')   # the machine has slower spells of a minute or so (empty windows 11.0 or 12.8 ms): compare best with best
        for name, mid, high in seq:
            if name != 'none':
                got.setdefault(name, []).append((mid - empty, high - empty))
        z = [x[1] for x in seq if x[0] == 'none']
        print(f'{run}: {len(z)} empty windows, {min(z):.2f} to {max(z):.2f} ms, middle {statistics.median(z):.2f}')
    for name, l in sorted(got.items(), key=lambda x: -min(a for a, _ in x[1])):
        c = min(a for a, _ in l)
        if c >= limit:
            print(f'{name:28} {c:+6.2f} ms   all rounds: {" ".join(f"{a:+.2f}" for a, _ in l)}   95 of 100: {min(b for _, b in l):+.2f}')


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'orders':
        orders(a[1], int(a[2]) if len(a) > 2 else 2)
    elif len(a) >= 2 and a[0] == 'read':
        read([x for x in a[1:] if not x.startswith('LIMIT=')], next((float(x[6:]) for x in a if x.startswith('LIMIT=')), -99))
    else:
        sys.exit(__doc__)
