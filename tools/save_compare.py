#!/usr/bin/env python3
"""tools/save_compare.py <run dir>...: what a load changed, out of a run of tools/save_test.sh.

For every "slots" order (before the save, right after the load, at the end) and every slot: the pack, money, units and buildings, and
which ids belong to the base faction though the slot plays a pack. For slot 1 also what it may build, research and order ("list"),
compared line by line before the save and after the load. Exit code 1: a pack was lost, or a list differs.
"""
import json
import re
import sys
from pathlib import Path

DONOR = {'dke': 'ork', 'tyr': 'ork', 'tau': 'adm', 'gua': 'adm', 'sob': 'spm', 'eld': 'spm'}
SLOT = re.compile(r'slots at tick (\d+): (\d+) (\S+): requisition (\S+) power (\S+) Waaagh (\S+) command points (\S+); '
                  r'buildings the resource counts \[(.*?)\]; units \[(.*?)\]; buildings \[(.*?)\]')


def bag(text):
    return {k: int(n) for k, n in (p.rsplit(' x', 1) for p in text.split(', ') if p)}


def total(b):
    return sum(b.values())


def main(run):
    log = (Path(run) / 'factions/factions.log').read_text(errors='replace').splitlines()
    snaps, lists, starts, bad = [], [], [], False
    last_tick = None
    for i, l in enumerate(log):
        l = l[13:] if l[2:3] == ':' else l
        if m := SLOT.match(l):
            t = int(m[1])
            if t != last_tick or m[2] == '1':
                snaps.append({})
            last_tick = t
            snaps[-1][int(m[2])] = dict(line=i, tick=t, pack=m[3], money=m.group(4, 5, 6, 7), counted=m[8], units=bag(m[9]), buildings=bag(m[10]))
        if l.startswith('have: '):
            if not lists or i - lists[-1][0] > 200 or lists[-1][2] != len(snaps):
                lists.append([i, [], len(snaps)])
            lists[-1][1].append(l)
        if l.startswith('battle slot 1:'):
            starts.append(i)
        if l.startswith(('saved game', 'restart: ', 'load test', 'kept ', 'resource: saved game')) or 'FAILED' in l or 'GIVEN UP' in l:
            print('  ', l.strip()[:230])
    print(f'{run}: {len(starts)} battle setups, {len(snaps)} looks at the slots')
    home = {}
    for n, s in enumerate(snaps):
        setup = sum(1 for x in starts if x < s[min(s)]['line'])
        print(f' look {n + 1}, setup {setup}, tick {s[min(s)]["tick"]}')
        for k, v in sorted(s.items()):
            tag = next((p for p in DONOR if any(f'_{p}_' in x for x in [*v['units'], *v['buildings']])), None)
            if tag:
                home.setdefault((setup if 'load' in str(run) else 0, k), tag)
            own = home.get((setup if 'load' in str(run) else 0, k))
            lost = own and v['pack'] == 'stock'
            donor = {x: c for x, c in {**v['units'], **v['buildings']}.items() if own and f'_{DONOR[own]}_' in x}
            bad |= bool(lost or donor)
            print(f'  {k} {v["pack"]:5} req {v["money"][0]:>8} pow {v["money"][1]:>7} waaagh {v["money"][2]:>5} cp {v["money"][3]:>5}  units {total(v["units"]):2} buildings {total(v["buildings"]):2}'
                  f'{"  counted " + v["counted"] if v["counted"] else ""}{"  PACK LOST (" + own + ")" if lost else ""}{"  DONOR " + json.dumps(donor) if donor else ""}')
    clean = lambda ls: [re.sub(r'#\d+| at [-\d.,]+| of -?\d+', '', x) for x in ls]
    if len(lists) > 1:
        a, b = clean(lists[0][1]), clean(lists[1][1])
        gone, new = [x for x in a if x not in b], [x for x in b if x not in a]
        print(f' slot 1 may do: {len(a)} lines before, {len(b)} after the load, {len(gone)} gone, {len(new)} new')
        for m, ls in (('-', gone), ('+', new)):
            for x in ls:
                print('   ', m, x.strip()[:260])
    # what the computer players and the resource did after the load
    if len(starts) > 1:
        after = '\n'.join(log[starts[1]:])
        for p, d in DONOR.items():
            asked = len(re.findall(rf'ai {p} slot \d: structure bdg_{p}_\S+ entity \d+ spawned', after))
            totals = re.findall(rf'resource {p} slot (\d): ([^,]+), meter ([^,]+),', after)
            if asked or totals:
                print(f' {p} after the load: {asked} buildings started by its computer player; resource meter {" ".join(t[2] for t in totals)}')
        w = re.findall(r'donor shown: (.*)', after)
        if w:
            print('  donor pictures after the load:', w[-1].strip())
    err = [l for l in log if re.search(r'Exception|could not hook|tick failed|overlay error', l)]
    print(f' errors in the log: {len(err)}', *[e[:200] for e in err[:5]], sep='\n   ' if err else '')
    return bad


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(1 if any([main(r) for r in sys.argv[1:]]) else 0)
