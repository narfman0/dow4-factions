#!/usr/bin/env python3
"""Which gun each model of a pack carries, what it looks like in the game, and what pack/effects.json makes of it. Without the game.

  tools/effect_guns.py <pack repo>...          the table, and what is wrong with effects.json (exit 1)
  tools/effect_guns.py --check <pack repo>...  only what is wrong

Read from the game's data: DOW4_DECOMP (default ../dow4-decomp, data/sim_data.json) and DOW4_EFFECTS (default ~/.cache/dow4-dump/effects/catalog.json:
"weapons" with the look of each gun, "visual" the looks, "effects" asset id to name). A gun that throws an object of its own (rocket, grenade, a psychic
storm) shows that object whatever the table says: marked "throws"."""
import fnmatch, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = os.environ.get('DOW4_EFFECTS', os.path.expanduser('~/.cache/dow4-dump/effects/catalog.json'))
SIM = os.path.join(os.environ.get('DOW4_DECOMP', os.path.join(ROOT, '..', 'dow4-decomp')), 'data', 'sim_data.json')
PRE = {'SpaceMarine': 'spm_', 'Ork': 'ork_', 'AdeptusMechanicus': 'adm_', 'Necron': 'nec_', 'ImperialGuard': 'imp_'}
SHOT_KEYS = {'gun', 'like', 'flash', 'hit', 'sound', 'colour', 'hitSize', 'light', 'speed', 'beam', 'burst', 'note'}
EXTRA_KEYS = {'for', 'effect', 'colour', 'form', 'size', 'below', 'seconds', 'pitch', 'at', 'note'}
BLAST_KEYS = {'what', 'like', 'effect', 'colour', 'size', 'form', 'note'}
FORM = {'size', 'speed', 'life', 'rate', 'grey', 'alpha', 'light', 'trail'}


def load(f):
    return json.loads(re.sub(r'^\s*//.*$', '', open(f).read(), flags=re.M))


def fits(globs, *names):
    return any(fnmatch.fnmatch(n.lower(), g.lower()) for g in ([globs] if isinstance(globs, str) else globs) for n in names if n)


def main(args):
    quiet = '--check' in args
    repos = [a for a in args if a != '--check']
    if not repos:
        sys.exit(__doc__)
    cat, sim = json.load(open(CAT)), json.load(open(SIM))
    weapons, looks = cat['weapons'], {(w['VisualWeapon'] or '').replace('.asset', '') for w in cat['weapons'].values()}
    beams = {v for v, x in cat['visual'].items() if 'TargetAdjustmentSpeed' in x}
    bad = 0
    for repo in repos:
        pack = load(repo + '/pack/pack.json')
        table = load(repo + '/pack/effects.json') if os.path.exists(repo + '/pack/effects.json') else {}
        units = load(repo + '/pack/mapping.json')
        names = set(units.get('models', {})) | {v for v in units['units'].values() if isinstance(v, str)}
        faults, used = [], set()

        def model(mid):
            hits = [(len(k), v) for k, v in units['units'].items() if fnmatch.fnmatch(mid.lower(), k.lower())]
            return max(hits)[1] if hits else None

        guns = {}
        for mid, m in sim['models'].items():
            if not mid.startswith(PRE.get(pack['donor'], '?')):
                continue
            for w in m.get('Weapons', []):
                x = weapons.get(w['Weapon'])
                if x and x['VisualWeapon'] and 'codi' not in w['Weapon'] and 'targetDummy' not in w['Weapon'] and not x['VisualWeapon'].startswith('weapon_melee'):
                    guns.setdefault(w['Weapon'], set()).add(model(mid) or f'({mid})')
        for w, x in weapons.items():   # turrets and what the buildings carry; guns only an ability has
            if x['VisualWeapon'] and not x['VisualWeapon'].startswith('weapon_melee') and re.match(r'wpn_(bdg_)?' + PRE.get(pack['donor'], '?'), w) and ('bdg' in w or 'abi' in w):
                guns.setdefault(w, set()).add('(building)' if 'bdg' in w else '(ability)')
        if not quiet:
            print('##', pack['id'], pack['name'])
        for w in sorted(guns, key=lambda g: (weapons[g]['VisualWeapon'], g)):
            look = weapons[w]['VisualWeapon'].replace('.asset', '')
            rule = next((r for r in table.get('shots', []) if fits(r['gun'], w, look)), None)
            says = '-'
            if rule:
                used.add(id(rule))
                says = rule.get('note') or rule.get('like') or 'recoloured'
                like = rule.get('like')
                to = like and (like if like in looks else (weapons.get(like, {}).get('VisualWeapon') or '').replace('.asset', ''))
                if like and to not in looks:
                    faults.append(f'no gun {like}')
                if look in beams and to and to not in beams and 'beam' in look or look.startswith('weapon_flamethrower') and to and to not in beams:
                    faults.append(f'{w} fires without a break ({look}), {to} does not')
            if not quiet:
                print(f"  {look.replace('weapon_', ''):34} {w.replace('wpn_', ''):52} {'throws ' if weapons[w].get('Projectile') else ''}{', '.join(sorted(guns[w]))[:90]:60} => {says}")
        for r in table.get('shots', []):
            for k in set(r) - SHOT_KEYS:
                faults.append(f'shots: key {k}')
            for k in ('hit', 'sound'):
                if isinstance(r.get(k), str) and r[k] not in looks and r[k] not in weapons:
                    faults.append(f'{k}: no gun {r[k]}')
            if id(r) not in used:
                faults.append(f"never used: {r.get('note') or r['gun']}")
        for kind in ('aura', 'glow', 'damage', 'engine'):
            for r in table.get(kind, []):
                for k in set(r) - EXTRA_KEYS:
                    faults.append(f'{kind}: key {k}')
                if r['effect'] not in cat.get('effects', {r['effect']: 1}):
                    faults.append(f"{kind}: no effect {r['effect']}")
                for w in r.get('form', '').split():
                    if w.split('=')[0] not in FORM:
                        faults.append(f'{kind}: form {w}')
                for g in r['for'] if kind != 'glow' else []:
                    if g != 'bdg_*' and not any(fits(g, n) for n in names):
                        faults.append(f'{kind}: no model {g}')
        for kind, ids in (('flying', set(cat['projectiles']) | set(sim['projectiles'])), ('blasts', set(sim['areas']) | set(sim['explosions']))):
            for r in table.get(kind, []):
                for k in set(r) - BLAST_KEYS:
                    faults.append(f'{kind}: key {k}')
                if r.get('like') and r['like'] not in ids:
                    faults.append(f"{kind}: no such thing {r['like']}")
                if r.get('effect') and r['effect'] not in cat.get('effects', {r['effect']: 1}):
                    faults.append(f"{kind}: no effect {r['effect']}")
                for g in [r['what']] if isinstance(r['what'], str) else r['what']:
                    hits = [i for i in ids if fits(g, i)]
                    if not hits:
                        faults.append(f'{kind}: nothing is called {g}')
                    elif not quiet:
                        print(f"  {kind}: {g} = {', '.join(sorted(hits))}")
        for r in table.get('bursts', []):
            for k in set(r) - {'effect', 'colour', 'size', 'note'}:
                faults.append(f'bursts: key {k}')
            if r['effect'] not in cat.get('effects', {r['effect']: 1}):
                faults.append(f"bursts: no effect {r['effect']}")
        for k in set(table) - {'shots', 'flying', 'blasts', 'bursts', 'aura', 'glow', 'damage', 'engine', 'fall'}:
            faults.append(f'key {k}')
        for f in dict.fromkeys(faults):
            print(f"{pack['id']}: {f}")
        bad += len(faults)
        print(f"{pack['id']}: {len(guns)} guns, {len(table.get('shots', []))} lines for shots, {len(faults)} faults")
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
