#!/usr/bin/env python3
"""Tech-tree roster of every Ultimate Apocalypse race, read from the attrib .rgd files.

For each race: buildable structures -> the squads they produce -> the entities in those
squads -> the model (.whm) each entity loads and where that file lives (UA loose file,
required mod, or base Soulstorm SGA). Writes one JSON per race plus summary.json.

usage: ua_roster.py INSTALL_DIR SCRATCH_DIR OUT_DIR
  INSTALL_DIR  portable UA install (src/ua/install)
  SCRATCH_DIR  holds base_attrib*/ (attrib trees extracted from DXP2Data.sga, DXP2Data-New.sga,
               W40kData.sga with tools/sga_tool.py) and sga_<archive>.txt listings
  OUT_DIR      out/ua-survey
RGD keys are Jenkins lookup2 hashes; names come from the ["key"] strings in the .lua sources
that ship beside the .rgd files.
"""
import json
import os
import pathlib
import re
import struct
import sys

M = 0xffffffff


def _mix(a, b, c):
    a = (a - b - c) & M; a ^= c >> 13
    b = (b - c - a) & M; b ^= (a << 8) & M
    c = (c - a - b) & M; c ^= b >> 13
    a = (a - b - c) & M; a ^= c >> 12
    b = (b - c - a) & M; b ^= (a << 16) & M
    c = (c - a - b) & M; c ^= b >> 5
    a = (a - b - c) & M; a ^= c >> 3
    b = (b - c - a) & M; b ^= (a << 10) & M
    c = (c - a - b) & M; c ^= b >> 15
    return a, b, c


def rgd_hash(s):
    k = s.encode('latin1')
    length = n = len(k)
    a = b = 0x9e3779b9
    c = 0
    i = 0
    while n >= 12:
        a = (a + struct.unpack_from('<I', k, i)[0]) & M
        b = (b + struct.unpack_from('<I', k, i + 4)[0]) & M
        c = (c + struct.unpack_from('<I', k, i + 8)[0]) & M
        a, b, c = _mix(a, b, c)
        i += 12
        n -= 12
    c = (c + length) & M
    t = k[i:]
    for j, sh in ((10, 24), (9, 16), (8, 8)):
        if n > j: c = (c + (t[j] << sh)) & M
    for j, sh in ((7, 24), (6, 16), (5, 8), (4, 0)):
        if n > j: b = (b + (t[j] << sh)) & M
    for j, sh in ((3, 24), (2, 16), (1, 8), (0, 0)):
        if n > j: a = (a + (t[j] << sh)) & M
    return _mix(a, b, c)[2]


DIC = {rgd_hash('$REF'): '$REF'}


def _table(buf, off):
    cnt = struct.unpack_from('<I', buf, off)[0]
    base = off + 4 + 12 * cnt
    out = {}
    for i in range(cnt):
        h, t, o = struct.unpack_from('<IiI', buf, off + 4 + 12 * i)
        p = base + o
        if t == 0: v = struct.unpack_from('<f', buf, p)[0]
        elif t == 1: v = struct.unpack_from('<i', buf, p)[0]
        elif t == 2: v = bool(buf[p])
        elif t == 3: v = buf[p:buf.index(b'\0', p)].decode('latin1')
        elif t == 4:
            e = p
            while buf[e:e + 2] != b'\0\0': e += 2
            v = buf[p:e].decode('utf-16le', 'replace')
        elif t in (100, 101): v = _table(buf, p)
        else: v = None
        out[DIC.get(h, '#%08x' % h)] = v
    return out


def load_rgd(path):
    b = pathlib.Path(path).read_bytes()
    i = b.index(b'DATAAEGD')
    nl = struct.unpack_from('<I', b, i + 16)[0]
    return _table(b, i + 20 + nl + 8)


INSTALL, SCRATCH, OUT = (pathlib.Path(a).resolve() for a in sys.argv[1:4])
OUT.mkdir(parents=True, exist_ok=True)

# attrib lookup order = game module order: UA, then its required mods, then base game
ATTRIB_ROOTS = [
    ('UA', INSTALL / 'UltimateApocalypse_THB/data/attrib'),
    ('Tyranids', INSTALL / 'Tyranids/Data/attrib'),
    ('Chaos_Daemons', INSTALL / 'Chaos_Daemons/Data/attrib'),
    ('DXP2-New', SCRATCH / 'base_attrib_new/attrib'),
    ('DXP2', SCRATCH / 'base_attrib/attrib'),
    ('W40k', SCRATCH / 'base_attrib_w40k/attrib'),
]
ART_ROOTS = [
    ('UA', INSTALL / 'UltimateApocalypse_THB/data'),
    ('Tyranids_Art', INSTALL / 'Tyranids_Art/Data'),
    ('Tyranids', INSTALL / 'Tyranids/Data'),
    ('Chaos_Daemons', INSTALL / 'Chaos_Daemons/Data'),
]
ART_SGAS = ['DXP2Data-Whm-High-New', 'DXP2Data-Whm-High', 'DXP2Data-New', 'DXP2Data', 'W40kData-Whm-High',
            'W40kData', 'W40kDataGOTY']

for _, root in ATTRIB_ROOTS[:3]:
    for p in root.rglob('*.lua'):
        for w in re.findall(r'\["([^"\]]+)"\]', p.read_text('latin1')):
            DIC[rgd_hash(w)] = w

# case-insensitive file indexes
attrib_idx = {}
for tag, root in ATTRIB_ROOTS:
    for p in root.rglob('*.rgd'):
        attrib_idx.setdefault(str(p.relative_to(root)).lower().replace('\\', '/'), (tag, p))
art_idx = {}
for tag, root in ART_ROOTS:
    for p in (root / 'art').rglob('*') if (root / 'art').exists() else []:
        if p.suffix.lower() in ('.whm', '.whe'):
            art_idx.setdefault(str(p.relative_to(root)).lower(), (tag, str(p), p.stat().st_size))
for name in ART_SGAS:
    f = SCRATCH / f'sga_{name}.txt'
    for line in f.read_text('latin1').splitlines() if f.exists() else []:
        size, rest = line.split('\t', 1)
        path = rest.split(':', 1)[1].lower()
        if path.endswith(('.whm', '.whe')):
            art_idx.setdefault(path, (name + '.sga', path, int(size)))

# text
TEXT = {}
for ucs in list(INSTALL.glob('*/Locale/[Ee]nglish/*.ucs')):
    try:
        t = ucs.read_bytes().decode('utf-16')
    except UnicodeError:
        continue
    for line in t.splitlines():
        m = re.match(r'\s*(\d+)\s+(.*)', line)
        if m:
            TEXT.setdefault(m.group(1), m.group(2).strip())


def text(v):
    if isinstance(v, str) and v.startswith('$'):
        return TEXT.get(v[1:], '')
    return v or ''


_cache = {}


def attrib(ref):
    """ref like 'sbps\\races\\tau\\x.lua' or 'Data\\attrib\\ebps\\...' or bare name -> (tag, dict)"""
    key = ref.lower().replace('\\', '/')
    key = re.sub(r'^(data/)?attrib/', '', key)
    key = re.sub(r'\.(lua|rgd|nil)$', '', key) + '.rgd'
    if key not in _cache:
        hit = attrib_idx.get(key)
        try:
            _cache[key] = (hit[0], load_rgd(hit[1])) if hit else (None, None)
        except Exception as e:  # noqa: BLE001
            _cache[key] = ('ERR ' + str(e), None)
    return key, _cache[key]


def model_of(e):
    a = (e.get('entity_blueprint_ext') or {}).get('animator') or ''
    if not a:
        return None, None
    rel = re.sub('/+', '/', 'art/ebps/' + a.lower().replace('\\', '/').strip('/') + '.whm')
    return rel, art_idx.get(rel)


def cost(d):
    c = ((d.get('cost_ext') or {}).get('time_cost') or {})
    k = c.get('cost') or {}
    return {'req': k.get('requisition', 0), 'power': k.get('power', 0), 'time': c.get('time_seconds', 0)}


def entity_info(ref):
    key, (tag, e) = attrib(ref)
    if e is None:
        return {'ebps': key, 'missing': True}
    rel, hit = model_of(e)
    ui = (e.get('ui_ext') or {}).get('ui_info') or {}
    hp = e.get('health_ext') or {}
    mv = e.get('moving_ext') or {}
    ty = e.get('type_ext') or {}
    weapons = []
    for hpn, h in sorted(((e.get('combat_ext') or {}).get('hardpoints') or {}).items()):
        if isinstance(h, dict):
            for wn, w in sorted((h.get('weapon_table') or {}).items()):
                if isinstance(w, dict) and w.get('weapon'):
                    weapons.append(re.sub(r'^weapon\\|\.lua$', '', w['weapon']))
    return {
        'ebps': key[:-4], 'attrib_from': tag, 'name': text(ui.get('screen_name_id')),
        'model': rel, 'model_from': hit[0] if hit else None, 'model_file': hit[1] if hit else None,
        'model_bytes': hit[2] if hit else None,
        'hp': hp.get('hitpoints'), 'armour': re.sub(r'^type_armour\\|\.lua$', '', (ty.get('type_armour') or {}).get('$REF', '')),
        'speed': mv.get('speed_max'), 'air': mv.get('air_unit'), 'cost': cost(e), 'weapons': weapons,
        'sp_only': ty.get('single_player_only'),
    }


def squad_info(ref):
    key, (tag, s) = attrib(ref)
    if s is None:
        return {'sbps': key, 'missing': True}
    lo = s.get('squad_loadout_ext') or {}
    ui = (s.get('squad_ui_ext') or {}).get('ui_info') or {}
    cap = s.get('squad_cap_ext') or {}
    out = {'sbps': key[:-4], 'attrib_from': tag, 'name': text(ui.get('screen_name_id')),
           'min': lo.get('unit_min'), 'max': lo.get('unit_max'),
           'squad_cap': cap.get('squad_cap_usage'), 'support_cap': cap.get('support_cap_usage'),
           'trooper': None, 'leaders': []}
    tb = (lo.get('trooper_base') or {}).get('type')
    if tb:
        out['trooper'] = entity_info(tb)
    for k, v in sorted((s.get('squad_leader_ext') or {}).items()):
        if isinstance(v, dict) and isinstance(v.get('leader'), dict) and v['leader'].get('type'):
            out['leaders'].append(entity_info(v['leader']['type']))
    return out


def refs(table):
    return [v for k, v in sorted(table.items()) if k != '$REF' and isinstance(v, str) and v]


RACES = {
    'chaos_marine_race': 'chaos', 'deamons_race': 'daemons', 'dark_eldar_race': 'dark_eldar', 'eldar_race': 'eldar',
    'guard_race': 'guard', 'inquisition_daemonhunt_race': 'inquisition_daemonhunt', 'sisters_race': 'sisters',
    'tau_race': 'tau', 'necron_race': 'necrons', 'ork_race': 'orks', 'space_marine_race': 'space_marines',
    'tyranids_race': 'tyranids',
}
summary = {}
for racebp, folder in RACES.items():
    _, (rtag, race) = attrib(f'racebps/{racebp}')
    race = race or {}
    structures = {}
    squads = {}
    queue = []
    # every buildable structure blueprint in the race folder (the build menu is folder-driven)
    for key, (tag, p) in sorted(attrib_idx.items()):
        if key.startswith(f'ebps/races/{folder}/structures/'):
            _, (t2, e) = attrib(key)
            if e is None:
                continue
            info = entity_info(key)
            info['buildable'] = 'structure_buildable_ext' in e
            info['produces'] = [re.sub(r'\.lua$', '', r.replace('\\', '/')).lower()
                                for r in refs((e.get('spawner_ext') or {}).get('squad_table') or {})]
            info['research'] = len(refs((e.get('research_ext') or {}).get('research_table') or {}))
            info['addons'] = len(refs((e.get('addon_ext') or {}).get('addons') or {}))
            reqs = []
            for rk, rv in ((e.get('requirement_ext') or {}).get('requirements') or {}).items():
                if isinstance(rv, dict) and rv.get('structure_name'):
                    reqs.append(re.sub(r'.*\\|\.lua$', '', rv['structure_name']))
            info['requires'] = sorted(set(reqs))
            structures[info['ebps']] = info
            for s in info['produces']:
                squads.setdefault(s, []).append(info['ebps'].rsplit('/', 1)[1])
    for s in refs(race.get('starting_squads') or {}):
        squads.setdefault(f'sbps/races/{folder}/{s}'.lower(), []).append('(start)')
    squad_rows = []
    for s, where in sorted(squads.items()):
        row = squad_info(s)
        row['built_at'] = sorted(set(where))
        squad_rows.append(row)
    models = {}

    def note(ent, kind):
        if ent and ent.get('model'):
            m = models.setdefault(ent['model'], {'from': ent['model_from'], 'file': ent['model_file'],
                                               'bytes': ent['model_bytes'], 'kind': kind, 'used_by': []})
            m['used_by'].append(ent['ebps'].rsplit('/', 1)[1])
    for st in structures.values():
        note(st, 'structure')
    for r in squad_rows:
        note(r.get('trooper'), 'unit')
        for l in r.get('leaders', []):
            note(l, 'unit')
    for m in models.values():
        m['used_by'] = sorted(set(m['used_by']))
    doc = {
        'race': folder, 'racebps': racebp, 'racebps_from': rtag,
        'name': text((race.get('race_details') or {}).get('name_id')),
        'playable': (race.get('race_details') or {}).get('playable'),
        'starting_buildings': refs(race.get('starting_buildings') or {}),
        'teamcolour_preview': refs(race.get('teamcolour_preview') or {}),
        'structures': structures, 'squads': squad_rows, 'models': models,
    }
    (OUT / f'{folder}.json').write_text(json.dumps(doc, indent=1))
    um = [m for m in models.values() if m['kind'] == 'unit']
    sm = [m for m in models.values() if m['kind'] == 'structure']
    src = {}
    for m in models.values():
        src[m['from'] or 'MISSING'] = src.get(m['from'] or 'MISSING', 0) + 1
    summary[folder] = {
        'name': doc['name'], 'structures': len(structures),
        'buildable_structures': sum(1 for s in structures.values() if s['buildable']),
        'squads': len(squad_rows), 'squads_missing': sum(1 for r in squad_rows if r.get('missing')),
        'unit_models': len(um), 'structure_models': len(sm), 'model_sources': src,
        'model_mb': round(sum(m['bytes'] or 0 for m in models.values()) / 1e6, 1),
    }
(OUT / 'summary.json').write_text(json.dumps(summary, indent=1))
for k, v in summary.items():
    print(k, json.dumps(v))
