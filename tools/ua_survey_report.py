#!/usr/bin/env python3
"""Join the UA rosters (tools/ua_roster.py) with the model probe (tools/ua_probe.py).

usage: ua_survey_report.py OUT_DIR [race ...]      (OUT_DIR = out/ua-survey)
Writes OUT_DIR/report.json and prints markdown tables: per race how many models load, rig sizes,
whether the clip slots our overlay needs (idle / move / melee / fire / die) can be filled from the
animation names alone, and a draft mapping entry per model (OUT_DIR/automap/<race>.json, same
shape as data/mapping.json "models").
Animations a model borrows from another model (.whe XREF, see tools/whe_anims.py; list in
OUT_DIR/xrefs.json) count as available when the source model loads; blender_dow does not load
them, so the converter has to copy those clips over by bone name.
"""
import json
import pathlib
import re
import statistics
import sys

out = pathlib.Path(sys.argv[1])
races = sys.argv[2:] or ['chaos', 'daemons', 'dark_eldar', 'eldar', 'guard', 'inquisition_daemonhunt', 'sisters', 'tau',
                         'necrons', 'orks', 'space_marines', 'tyranids']
probe = {}
for f in (out / 'probe').glob('*.json'):
    d = json.loads(f.read_text())
    probe[d['whm'].lower().split('/art/ebps/')[-1]] = d

xrefs = json.loads((out / 'xrefs.json').read_text()) if (out / 'xrefs.json').exists() else {}

SKIP = re.compile(r'sync|thrown|vis_|^zz|capture|flag|jump|teleport|deploy|build|spawn|special|ability|cover|underfire|knock|getup|get_up|pose', re.I)


def clips(names):
    """Pick clip names per overlay slot from DoW animation names."""
    n = [x for x in names if not SKIP.search(x)]
    idle = [x for x in n if re.search(r'idle', x, re.I) and not re.search(r'fir|aim|track|melee|combat|shoot|attack|move|damage', x, re.I)]
    move = [x for x in n if re.search(r'move|run|walk|fly', x, re.I) and not re.search(r'aim|fir|track|melee|charge|shoot|attack|die|idle|damage', x, re.I)]
    melee = [x for x in n if re.search(r'melee|attack', x, re.I) and not re.search(r'damage|dmg|idle|move|charge|block|track|aim|die|ranged', x, re.I)]
    fire = [x for x in n if re.search(r'fir(e|ing)|shoot|ranged_attack', x, re.I) and not re.search(r'move|run|die|melee|aim|track', x, re.I)]
    die = [x for x in n if re.search(r'die|death|dead', x, re.I) and not re.search(r'idle|move', x, re.I)]
    return {'idle': idle[:3], 'move': move[:2], 'melee': melee[:3], 'fire': fire[:2], 'die': die[:4]}


def is_biped(bones):
    b = ' '.join(bones).lower()
    return all(k in b for k in ('thigh', 'calf', 'upperarm', 'forearm')) or \
        all(k in b for k in ('pelvis', 'spine', 'l_leg', 'r_leg'))


def kind_of(armour, air):
    a = armour or ''
    if 'building' in a: return 'emplacement'
    if 'titan' in a: return 'titan'
    if 'air' in a or air: return 'aircraft'
    if 'vehicle' in a: return 'vehicle'
    if 'monster' in a: return 'monster'
    if 'commander' in a: return 'hero'
    return 'infantry'


report = {}
(out / 'automap').mkdir(exist_ok=True)
for race in races:
    doc = json.loads((out / f'{race}.json').read_text())
    rows, automap = [], {}
    model_kinds = {}
    for q in doc['squads']:
        for e in [q.get('trooper')] + q.get('leaders', []):
            if e and e.get('model'):
                model_kinds.setdefault(e['model'], set()).add(kind_of(e.get('armour'), e.get('air')))
    for rel, m in doc['models'].items():
        key = rel.split('art/ebps/')[-1]
        p = probe.get(key)
        users = m['used_by']
        row = {'model': key, 'kind': m['kind'], 'from': m['from'], 'used_by': users, 'probed': p is not None,
               'ok': bool(p and p.get('ok')), 'error': (p or {}).get('error'),
               'unit_kinds': sorted(model_kinds.get(rel, []))}
        if row['ok']:
            names = [a['name'] for a in p['animations']]
            own = len(names)
            xr_ok = xr_bad = 0
            sources = {}
            mybones = {b.lower() for b in p['bone_names']}
            for src, anims in (xrefs.get(rel) or {}).items():
                sp = probe.get(src.split('art/ebps/')[-1] + '.whm')
                if sp and sp.get('ok'):
                    have = {a['name'].lower() for a in sp['animations']}
                    good = [a for a in anims if a.lower() in have]
                    sb = {b.lower() for b in sp['bone_names']}
                    sources[src] = {'anims': len(anims), 'found': len(good),
                                    'bones_shared': round(len(sb & mybones) / max(1, len(sb)), 2)}
                    names += good
                    xr_ok += len(good)
                    xr_bad += len(anims) - len(good)
                else:
                    sources[src] = {'anims': len(anims), 'found': 0, 'error': (sp or {}).get('error', 'no file')}
                    xr_bad += len(anims)
            c = clips(names)
            b = p['bounds'] or [[0, 0, 0], [0, 0, 0]]
            row.update(bones=p['bones'], tris=p['tris_total'], anims=own, xref_anims=xr_ok, xref_unresolved=xr_bad,
                       xref_sources=sources, biped=is_biped(p['bone_names']),
                       height=round(b[1][2] - b[0][2], 2), clips={k: len(v) for k, v in c.items()},
                       messages=len(p['messages']))
            if m['kind'] == 'unit':
                rigid = bool(row['unit_kinds']) and all(k in ('vehicle', 'aircraft', 'titan', 'emplacement') for k in row['unit_kinds'])
                row['rigid'] = rigid
                # walkers and creatures need idle + move + an attack; tanks/skimmers/flyers only need to exist
                row['mappable'] = True if rigid and not row['biped'] else bool(c['idle'] and c['move'] and (c['melee'] or c['fire']))
                row['has_die'] = bool(c['die'])
            name = key.rsplit('/', 1)[-1][:-4]
            automap[name] = {'height': row['height'], **{k: v for k, v in c.items() if v}}
            if sources:
                automap[name]['xref'] = sorted(sources)
        rows.append(row)
    (out / 'automap' / f'{race}.json').write_text(json.dumps(automap, indent=1))
    # unit categories from the squads
    cats = {}
    for q in doc['squads']:
        t = q.get('trooper') or {}
        if q.get('missing') or t.get('missing') or not t.get('model'):
            continue
        cats.setdefault(kind_of(t.get('armour'), t.get('air')), []).append(q['sbps'].rsplit('/', 1)[1])
    units = [r for r in rows if r['kind'] == 'unit']
    structs = [r for r in rows if r['kind'] == 'structure']
    ok_u = [r for r in units if r['ok']]
    report[race] = {
        'name': doc['name'], 'squads': len([q for q in doc['squads'] if not q.get('missing')]),
        'squad_kinds': {k: len(v) for k, v in sorted(cats.items())},
        'unit_models': len(units), 'unit_models_ok': len(ok_u),
        'unit_models_failed': [(r['model'], r['error'] or 'not probed') for r in units if not r['ok']],
        'structure_models': len(structs), 'structure_models_ok': sum(1 for r in structs if r['ok']),
        'structure_models_failed': [(r['model'], r['error'] or 'not probed') for r in structs if not r['ok']],
        'biped_unit_models': sum(1 for r in ok_u if r['biped']),
        'mappable_unit_models': sum(1 for r in ok_u if r.get('mappable')),
        'unmappable': [(r['model'].rsplit('/', 1)[-1], r['clips'], r['anims']) for r in ok_u if not r.get('mappable')],
        'bones_median': int(statistics.median([r['bones'] for r in ok_u])) if ok_u else 0,
        'bones_max': max([r['bones'] for r in ok_u], default=0),
        'tris_median': int(statistics.median([r['tris'] for r in ok_u])) if ok_u else 0,
        'tris_max': max([r['tris'] for r in ok_u], default=0),
        'anims_total': sum(r['anims'] for r in ok_u),
        'xref_models': sum(1 for r in ok_u if r['xref_anims'] or r['xref_unresolved']),
        'xref_anims': sum(r['xref_anims'] for r in ok_u), 'xref_unresolved': sum(r['xref_unresolved'] for r in ok_u),
        'no_die_clip': sum(1 for r in ok_u if not r.get('has_die') and not r.get('rigid')),
        'from_base_game': sum(1 for r in rows if (r['from'] or '').endswith('.sga')),
        'from_mod': sum(1 for r in rows if r['from'] and not r['from'].endswith('.sga')),
        'no_model_file': [r['model'] for r in rows if not r['from']],
        'rows': rows,
    }
(out / 'report.json').write_text(json.dumps(report, indent=1))

print('| race | squads | inf / hero / monster / vehicle / air / titan | unit models (load ok) | biped rigs | clips fill by name | models using XREF clips (unresolved clips) | bones med / max | tris med / max | structure models (ok) | art from base game / mods |')
print('|---|---|---|---|---|---|---|---|---|---|---|')
for race, r in report.items():
    k = r['squad_kinds']
    print(f"| {r['name']} | {r['squads']} | {k.get('infantry', 0)} / {k.get('hero', 0)} / {k.get('monster', 0)} / {k.get('vehicle', 0)} / "
          f"{k.get('aircraft', 0)} / {k.get('titan', 0)} | {r['unit_models']} ({r['unit_models_ok']}) | {r['biped_unit_models']} | "
          f"{r['mappable_unit_models']} of {r['unit_models_ok']} | {r['xref_models']} ({r['xref_unresolved']}) | {r['bones_median']} / {r['bones_max']} | {r['tris_median']} / {r['tris_max']} | "
          f"{r['structure_models']} ({r['structure_models_ok']}) | {r['from_base_game']} / {r['from_mod']} |")
print()
for race, r in report.items():
    for kind in ('unit_models_failed', 'structure_models_failed'):
        for m, e in r[kind]:
            print(f'FAILED {race} {kind.split("_")[0]} {m}: {e}')
    for m in r['no_model_file']:
        print(f'NO FILE {race} {m}')
