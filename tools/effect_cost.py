#!/usr/bin/env python3
"""What the packs' own effects cost (docs/effects-plan.md): one large battle, saved as it begins and loaded again and again with the effects off,
with the shots only and with everything, in turn, in one launch. The same battle each time, on the same machine, at normal speed. Eight vehicles of
the pack are damaged in every window, off or on, so that smoke and fire are part of what is measured.

  tools/effect_cost.py orders [rounds [modes]]      (modes: "off,on" or "off,shots,on") PlayerOrders for the run (Eldar in slot 1 against Orks)
  tools/effect_cost.py read <run dir>...    the table from factions.log
"""
import re, statistics, sys

ELD = ('intercessor_boltrifle_default ' * 5 + 'infiltrat_boltcarbine_default ' * 2 + 'eradic_meltarifle_default ' * 2 + 'eliminator_boltsniper_default ' * 2 +
       'terminator_stormbolter_default asintercessor_chainswd_default asintercessor_chainswd_default outrider_standard_default outrider_standard_default ' +
       'gladiator_reaper_default gladiator_reaper_default gladiator_valiant gladiator_valiant repulsorexec_plasmainci_default repulsorexec_lasdestroyer ' +
       'invictor_incendium_default invictor_twinautocannon dreadnoughtrdm_onsgatling_default').split()
ORK = ('shootaboy_shoota_default ' * 7 + 'choppaboy_choppa_default ' * 5 + 'flashgitz_snazzgun_default ' * 3 + 'meganob_kustomshoota_default ' * 3 +
       'deffdread_bigshoota_default ' * 3 + 'gunwagon_kannon_default gunwagon_kannon_default gorkanaut_megashoota_default').split()
MODES = ('off', 'shots', 'on')
HURT = (('gladiator_reaper_default', 0.5), ('gladiator_valiant', 0.28), ('repulsorexec_plasmainci_default', 0.5), ('repulsorexec_lasdestroyer', 0.5), ('invictor_incendium_default', 0.5),
        ('dreadnoughtrdm_onsgatling_default', 0.28))
X, Y, SECONDS = 12, 176, 25


def orders(rounds, modes=MODES):
    hurt = [f'health unit_eld_{u} {h}' for u, h in HURT]
    t = 420
    o = [f'{t} look {X} {Y}']
    for l, faction, x0, step, verb in ((ELD, 'eld', X - 16, -9, 'spawn'), (ORK, 'ork', X + 16, 9, 'foes')):
        for i, u in enumerate(l):
            o.append(f'{t + 2 + i // 6} {verb} unit_{faction}_{u} {x0 + step * (i // 8)} {Y - 28 + 8 * (i % 8)}')
    o += [f'{t + 30} save x', 'wait 100']
    first = True
    for r in range(rounds):
        for m in (modes if r % 2 == 0 else modes[::-1]):
            o += [f'own {m}', 'load x', 'wait 30', f'look {X} {Y}', 'select none']
            o += [f'ability unit_eld_{u} {a} self' for u, a in (('intercessor_boltrifle_default*', 'abi_eld_fleet_of_foot'), ('gladiator_reaper_default*', 'abi_eld_holo_fields'),
                                                               ('gladiator_valiant*', 'abi_eld_holo_fields'), ('eradic_meltarifle_default*', 'abi_eld_fleet_of_foot'))]
            wave = [f'foes unit_ork_{u} {X + 34 + 8 * (i % 2)} {Y - 24 + 8 * i}' for i, u in enumerate(ORK[4:16:2])]
            o += [f'frames {m}_{r} {SECONDS}'] + hurt + ['wait 120'] + wave + hurt + [f'shot {m}_{r}_a', 'wait 140'] + wave + hurt + [f'shot {m}_{r}_b', 'measured']
    # everything behind the first orders is given in turn: the same tick for all
    out, last = [], t + 30
    for x in o:
        if re.match(r'\d', x):
            out.append(x)
        else:
            out.append(f'{0} {x}')
    print('|'.join(out))


def read(runs):
    for run in runs:
        got = {}
        for m in re.finditer(r'frames (\w+)_(\d+): (\d+) in [\d.]+ s = ([\d.]+) ms each, the longest ([\d.]+) ms; median ([\d.]+), 95 of 100 under ([\d.]+), 99 under ([\d.]+) ms, effects playing (\d+) with (\d+)', open(run + '/factions/factions.log', errors='replace').read()):
            got.setdefault(m[1], []).append([float(x) for x in m.groups()[2:]])
        print(run)
        print('| Effects | Windows | Average ms | (lowest to highest) | Median | 95 of 100 | 99 of 100 | Particle systems at the end |')
        print('|---|---|---|---|---|---|---|---|')
        for m in list(MODES) + sorted(set(got) - set(MODES)):
            l = got.get(m)
            if l:
                c = list(zip(*l))
                f = lambda i: statistics.mean(c[i])
                exact = [w * 0 + a for w, a in zip(c[0], c[1])]
                print(f'| {m} | {len(l)} | {f(1):.2f} | {min(exact):.1f} to {max(exact):.1f} | {f(3):.2f} | {f(4):.2f} | {f(5):.2f} | {f(6):.0f} |')
        for m in [m for m in got if m != 'off' and got.get('off')]:
            d = [[y - x for x, y in zip(a, b)] for a, b in zip(got['off'], got[m])]
            print(m + ' against off, window by window, average ms: ' + ' '.join(f'{x[1]:+.1f}' for x in d) + f' = {statistics.mean(x[1] for x in d):+.2f}; 95 of 100: ' + ' '.join(f'{x[4]:+.1f}' for x in d) +
                  f' = {statistics.mean(x[4] for x in d):+.2f}')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'orders':
        orders(int(sys.argv[2]) if len(sys.argv) > 2 else 3, *([tuple(sys.argv[3].split(','))] if len(sys.argv) > 3 else []))
    elif len(sys.argv) > 2 and sys.argv[1] == 'read':
        read(sys.argv[2:])
    else:
        sys.exit(__doc__)
