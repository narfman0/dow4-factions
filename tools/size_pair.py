#!/usr/bin/python3
"""One picture per faction: its vehicles at today's size above the same ones at the new size, with infantry of the faction and a tank of the game between them.

    size_pair.py <pack repo> <git ref with today's mapping.json> <out dir> [--dry]        the match, through box_away.sh (2 to 3 minutes)
    size_pair.py --page <out dir> <picture.jpg> ["today=Today" "new=New"]                 the page out of its pictures

The same units stand there the whole time and the camera does not move: only the drawn size changes ([Test] GroupShotHeights), so nothing but the size can
differ. What stands in the picture: ROWS below. The game's own tank is a unit of a copy of the pack that keeps the game's look ([Test] StockLook).
Another size as a third row: --more "name:model=metres,...".
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import tank_sizes as T

SPM = (['gladiator_reaper_default', 'gladiator_valiant', 'repulsorexec_lasdestroyer'], ['invictor_twinautocannon', 'dreadnoughtrdm_onsgatling_default', 'outrider_standard_default', 'terminator_stormbolter_default', 'intercessor_boltrifle_default', 'infiltrat_boltcarbine_default'])
# pack id -> (back row, front row): unit ids without "unit_<pack>_"
ROWS = {
    'csm': (['rhino'] + SPM[0], SPM[1]), 'wea': (['rhino'] + SPM[0], SPM[1]), 'dgu': (['rhino'] + SPM[0], SPM[1]), 'tso': (['rhino'] + SPM[0], SPM[1]), 'emc': (['rhino'] + SPM[0], SPM[1]),
    'sob': (['rhino'] + SPM[0], ['invictor_twinautocannon', 'intercessor_boltrifle_default', 'terminator_stormbolter_default']),
    'inq': (SPM[0], ['invictor_twinautocannon', 'dreadnoughtrdm_onsgatling_default', 'outrider_standard_default', 'terminator_stormbolter_default', 'intercessor_boltrifle_default']),
    'cus': (SPM[0], ['invictor_twinautocannon', 'dreadnoughtrdm_onsgatling_default', 'outrider_standard_default', 'terminator_stormbolter_default', 'intercessor_boltrifle_default']),
    'vot': (SPM[0], ['dreadnoughtrdm_onsgatling_default', 'outrider_standard_default', 'terminator_stormbolter_default', 'intercessor_boltrifle_default']),
    'eld': (SPM[0], ['invictor_twinautocannon', 'dreadnoughtrdm_onsgatling_default', 'outrider_standard_default', 'intercessor_boltrifle_default', 'terminator_stormbolter_default']),
    'dke': (['gunwagon_killkannon', 'gorkanaut_megashoota_default'], ['deffdread_megablasta', 'squighogboy_standard_default', 'alphasquiguniq_default', 'shootaboy_shoota_default', 'choppaboy_choppa_default']),
    'dae': (['gunwagon_killkannon', 'deffdread_megablasta', 'gorkanaut_megashoota_default'], ['bbosssquiguniq_default', 'alphasquiguniq_default', 'choppaboy_choppa_default', 'shootaboy_shoota_default']),
    'tyr': (['gorkanaut_megashoota_default', 'gunwagon_killkannon', 'deffdread_megablasta'], ['warbossuniq_default', 'deffkopta_rokkit_default', 'shootaboy_shoota_default', 'choppaboy_choppa_default']),
    'tau': (['devilfish', 'skorpius_ferrumitecannon', 'dunecrawler_daedalus'], ['knightcastellan_standard_default', 'ironstrider_cognisauto_default', 'kastelan_hvyphosphor', 'commander', 'skivanguard_radium_default']),
    'gua': (['chimera', 'dunecrawler_eradicbeamer_default', 'knightcastellan_standard_default'], ['sicarian_blades_default', 'katadestroy_gravcannon_default', 'electropriest_gauntlets_default']),
}
YARD = {'SpaceMarine': 'unit_spm_gladiator_reaper_default', 'Ork': 'unit_ork_gunwagon_kannon_default', 'AdeptusMechanicus': 'unit_adm_skorpius_ferrumitecannon'}
YARDBOX = {'SpaceMarine': (7.2, 11.5), 'Ork': (10.0, 15.1), 'AdeptusMechanicus': (6.7, 10.9)}
MID, BACK, FRONT = 246, -334, -313      # open ground between the headquarters of slots 2 and 3 of the OrkTest map; the camera stands at larger y


def page(out, picture, names):
    from PIL import Image, ImageDraw, ImageEnhance, ImageFont
    sets = [n.split('=', 1) for n in names] or [['today', 'Today'], ['new', 'New']]
    head = os.environ.get('HEADING', '0')
    ims = []
    for key, text in sets:
        im = Image.open(f'{out}/factions/group_{key}_{head}.png').convert('RGB')
        a, b, c, d = (float(x) for x in os.environ.get('CROP', '0,0.1,1,0.95').split(','))
        im = im.crop((int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height)))
        im = ImageEnhance.Brightness(im).enhance(float(os.environ.get('BRIGHT', '1.5')))
        g = ImageDraw.Draw(im)
        f = ImageFont.load_default(40)
        g.text((24, 14), text, font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
        ims.append(im)
    I = Image.new('RGB', (ims[0].width, sum(i.height for i in ims) + 6 * (len(ims) - 1)), (255, 255, 255))
    y = 0
    for i in ims:
        I.paste(i, (0, y))
        y += i.height + 6
    I.save(picture, quality=90)


def main():
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'):
        sys.exit(__doc__)
    if a[0] == '--page':
        return page(a[1], a[2], a[3:])
    dry = '--dry' in a and not a.remove('--dry')
    more = []
    while '--more' in a:
        i = a.index('--more')
        more.append(a[i + 1])
        del a[i:i + 2]
    repo, ref, out = os.path.realpath(a[0]), a[1], os.path.abspath(a[2])
    pack, new, units = (T.jsonc(f'{repo}/pack/{f}.json') for f in ('pack', 'mapping', 'units'))
    old = json.loads(re.sub(r'^\s*//.*$', '', subprocess.run(['git', '-C', repo, 'show', ref + ':pack/mapping.json'], check=True, capture_output=True, text=True).stdout, flags=re.M))
    sim = json.load(open(os.environ.get('SIM', os.path.expanduser('~/workspace/dow4-decomp/data/sim_data.json'))))
    pid, donor = pack['id'], pack['donor']
    dw = {'SpaceMarine': 'spm', 'Ork': 'ork', 'AdeptusMechanicus': 'adm'}[donor]

    copy = os.path.expanduser(f'~/.cache/dow4-build/size-pair/{pid}')
    shutil.rmtree(copy, ignore_errors=True)
    os.makedirs(copy)
    shutil.copytree(f'{repo}/pack', copy + '/pack')
    os.symlink(f'{repo}/out', copy + '/out')
    units.setdefault('extra', {})[f'unit_{pid}_yardstick'] = {'donor': YARD[donor]}
    json.dump(units, open(copy + '/pack/units.json', 'w'), indent=1)

    figs = dict(T.load(repo, new, pid == 'tyr', lambda m: True))
    keys = sorted(new['units'].items(), key=lambda kv: -len(kv[0]))

    def model(unit):
        """the pack's model of a unit, by its first vehicle or model"""
        import fnmatch
        names = [f'{pid}_{unit}']
        hero = next((h['donor'] for h in pack.get('heroes', []) if h['id'] == f'unit_{pid}_{unit}'), None)
        d = sim['units'].get(hero or f'unit_{dw}_{unit}')
        if d:
            names = [v['Vehicle'] for v in d['Vehicles']] + [m.get('Model') for m in d['Models']] + names
        for n in names:
            n = re.sub('^(vehicle|md)_', '', n)
            m = next((m for k, m in keys if fnmatch.fnmatchcase(n, k)), None)
            if m and m in figs:
                return m
        sys.exit(f'no model for {unit}: {names}')

    place, show = [], []
    for row, y, yard in ((ROWS[pid][0], BACK, True), (ROWS[pid][1], FRONT, False)):
        wide = []
        for u in row:
            m = model(u)
            f = figs[m]
            n = sum(x.get('Amount', 1) for x in (sim['units'].get(f'unit_{dw}_{u}') or {}).get('Models', []))
            s = math.sin(math.radians(35)) * f.l + math.cos(math.radians(35)) * f.w
            wide.append((f'unit_{pid}_{u}', max(s + 2.5, 11 if n > 1 else 0)))
            if m not in show:
                show.append(m)
        if yard:
            w, l = YARDBOX[donor]
            wide.insert(len(wide) // 2, (f'unit_{pid}_yardstick', .574 * l + .819 * w + 2.5))
        x = MID - sum(w for _, w in wide) / 2
        for u, w in wide:
            place.append((u, x + w / 2, y))
            x += w
    mid = min(range(len(place)), key=lambda i: abs(place[i][1] - MID) + abs(place[i][2] - BACK))
    place.insert(0, place.pop(mid))         # the game's camera looks at the first one
    sets = [f'{name}:' + ','.join(f"{m}={t['models'][m]['height']}" for m in show if t['models'][m].get('height')) for name, t in (('today', old), ('new', new))] + more
    if sets[0].split(':')[1] == sets[1].split(':')[1]:
        sets = sets[:1]         # nothing changed: one row
    env = dict(os.environ, PACKS=copy, FOLLOW='0', SPEED='1', SECS='45', SHOT='0', ALLIES='0', ENEMIES='0', PICTURE=os.environ.get('PICTURE', '1920x1080 medium'), EXTRA=json.dumps({'untilFinished': False}), DRY='1' if dry else '0')
    slot = {'Ork': 1, 'AdeptusMechanicus': 2, 'SpaceMarine': 3}[donor]
    cmd = [HERE + ('/boxmatch.sh' if dry else '/box_away.sh'), pid, out, f'SpawnSlot={slot}', 'SpawnAt=4', 'SpawnUnits=' + ','.join(u for u, _, _ in place),
           'UnitPositions=' + '|'.join(f'{x:.1f};{y}' for _, x, y in place), 'UnitAngle=145', 'StockLook=yardstick', 'GroupShot=' + ','.join(show),
           'GroupShotHeights=' + '|'.join(sets), 'GroupShotHeading=0', 'GroupShotDistance=' + os.environ.get('DIST', '1.0'), 'GroupShotPitch=' + os.environ.get('PITCH', '42')]
    print(' '.join(cmd), flush=True)
    sys.exit(subprocess.run(cmd, env=env).returncode)


if __name__ == '__main__':
    main()
