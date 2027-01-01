"""Local Tyranids conversion. Build in an empty directory; never layer art onto an old pack."""
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from hud_names import NEEDED

HERE = Path(__file__).resolve().parent
KINDS = ('models', 'cards', 'audio', 'hud')
PACKS = ('tyr',)  # packs whose art comes from Retribution and from nowhere else, whatever their pack.json says


def read(p):
    return json.loads(p.read_text(encoding='utf-8'))


def sculpts():
    """models whose shape is not from Retribution (tools/dow2_sculpt.py): {name: its "sculpt" block}. A player cannot make these, only keep the finished ones"""
    return {n: t['sculpt'] for n, t in read(HERE/'dow2.json')['tyr']['models'].items() if 'sculpt' in t}


def held():
    """sculpts the owner has not released: a download is made without them. "ship" in the block is his word on the maker's terms, never set it without that"""
    return sorted(n for n, s in sculpts().items() if s.get('ship') is not True)


def texts(repo):
    """-> {file of the pack folder: bytes} that differ in a download from the repository. README.md and CREDITS.md hold what is said about a sculpt
    as <!-- with <name>: ... -->: shown when it is in the zip, else gone. The tables lose a sculpt that is held back (without())"""
    repo, out = Path(repo), {}
    for f in ('README.md', 'CREDITS.md'):
        s = (repo/f).read_text(encoding='utf-8')
        for mark in (r'^<!-- with (\w+): (.*?) -->\n', r'<!-- with (\w+): (.*?) -->'):  # a line of its own goes with its line end
            end = '\n' if mark[0] == '^' else ''
            s = re.sub(mark, lambda m: '' if m[1] in held() else m[2] + end, s, flags=re.S | re.M)
        out[f] = s.encode()
    if held():
        pack = {f: read(repo/'pack'/f) for f in ('units.json', 'mapping.json', 'ai.json')}
        for name in held():
            without(name, sculpts()[name], pack)
        out.update({f: (json.dumps(t, ensure_ascii=False, indent=1) + '\n').encode() for f, t in pack.items()})
    return out


def without(name, sculpt, pack):
    """Takes a sculpt's unit off sale: no build button, no entry for the computer player, no model or picture of its own. The unit itself stays known
    and looks like "stand_in": a saved game with an id that the pack does not know cannot be loaded at all (docs/saved-games.md)"""
    unit, other = sculpt['unit'], sculpt['stand_in']
    units, mapping = pack['units.json'], pack['mapping.json']
    units['offers'] = [o for o in units['offers'] if o['unit'] != unit]
    units['extra'][unit]['card'] = other
    del mapping['models'][name]
    mapping['units'] = {k: other if v == name else v for k, v in mapping['units'].items()}
    mapping['cards'] = {k: v for k, v in mapping['cards'].items() if v != name}
    lists = {k for k, v in pack['ai.json']['lists'].items() if unit in v['units']}
    def drop(t):
        for v in (t.values() if isinstance(t, dict) else t if isinstance(t, list) else ()):
            drop(v)
        for k in lists & set(t) if isinstance(t, dict) else ():
            del t[k]
    drop(pack['ai.json'])


def files_of(name):
    return [f'models/{name}{ext}' for ext in ('.tyrm', '.paint', '.json')] + [f'cards/{name}.png', f'cards/cut/{name}.png']


def levels():
    """further meshes of our own for a model of this pack (tools/dow2_level.py): {(model, level): when it is shown}. Like a sculpt, a player cannot make them"""
    return {(n, l): {k: v for k, v in x.items() if k != 'sha256'} for n, t in read(HERE/'dow2.json')['tyr']['models'].items() for l, x in t.get('levels', {}).items()}


def level_files(model, level):
    return [f'models/{model}~{level}{ext}' for ext in ('.tyrm', '.paint')]


def without_levels(src):
    """levels of which src has no file at all: converted where their mesh is not"""
    return {x for x in levels() if not any((src/f).exists() for f in level_files(*x))}


def absent(src):
    """sculpts of which src has no file at all: converted without the sculpt"""
    return {n for n in sculpts() if not any((src/f).exists() for f in files_of(n))}


def retired(src):
    """files of the art that was withdrawn on 2026-12-31, under any name"""
    known = {s for s in (HERE/'tyr_retired_art.txt').read_text(encoding='utf-8').split('\n') if s and s[0] != '#'}
    return sorted(p.relative_to(src).as_posix() for p in src.rglob('*')
                  if p.suffix in ('.tyrm', '.paint', '.png') and p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()[:16] in known)


def art(repo):
    """-> {kind/override/file: path}: the complete conversion in out/override for a release zip. Never looks at out/models, out/cards, out/audio, out/hud."""
    repo = Path(repo)
    if read(repo/'pack/pack.json').get('localArt') != 'retribution':
        raise ValueError('pack.json has lost "localArt": "retribution": this pack has no other art')
    src = repo/'out/override'
    if not src.is_dir():
        raise ValueError('no out/override: run better_models.py --build-only first')
    validate(src)
    gone = absent(src) - set(held())
    if gone:
        raise ValueError(f'models missing: {sorted(gone)}: convert on the machine that has the sculpts')
    gone = without_levels(src)
    if gone:
        raise ValueError(f'levels missing: {sorted("~".join(x) for x in gone)}: convert on the machine that has their meshes')
    files = {f'{k}/override/{p.relative_to(src/k).as_posix()}': str(p) for k in KINDS for p in sorted((src/k).rglob('*')) if p.is_file()}
    if held():
        voices, index, units = read(src/'audio/voices.json'), read(src/'audio/index.json'), read(HERE/'dow2_voices.json')['tyr']['ids']
        for n in held():  # not one file of it; who loads it from a saved game hears the stand-in
            own, other = '_' + n, sculpts()[n]['stand_in']
            for f in files_of(n):
                files.pop(f.replace('/', '/override/', 1), None)
            voices['ids'][own] = [other]
            for f in {f for e in index['speech'].pop(units[own], {}).values() for f in e}:
                files.pop('audio/override/' + f)
        files['audio/override/voices.json'], files['audio/override/index.json'] = json.dumps(voices).encode(), json.dumps(index).encode()
    return files


def validate(src):
    old = retired(src)
    if old:
        raise ValueError(f'withdrawn art, not from Retribution: {old[:5]} ({len(old)} files)')
    names = set(read(HERE/'dow2.json')['tyr']['models']) - absent(src)
    models = src/'models'
    expect = {name+ext for name in names for ext in ('.tyrm','.paint','.json')}
    made = {x: w for x, w in levels().items() if x not in without_levels(src)}
    expect |= {f.split('/')[1] for x in made for f in level_files(*x)}
    cards = {prefix+name+'.png' for name in names for prefix in ('','cut/')}
    cards.update('lobby/'+name+'.png' for name in ('broodlord','swarmlord','hive_tyrant','zoanthrope'))
    cards.add('faction.png')
    for name in names:
        spec = read(models/(name+'.json'))
        if len(spec.get('paintedIn', [])) != 9 or (name in {'biovore','carnifex','trygon','swarmlord'} and not spec.get('muzzle')):
            raise ValueError(f'{name}: missing colour or muzzle data')
        if spec.get('levels', {}) != {l: w for (n, l), w in made.items() if n == name}:  # a file of a trial is stopped below as unexpected
            raise ValueError(f'{name}: its levels are not those of tools/dow2.json that are here; a trial (tools/dow2_level.py) may be in no download')
    audio = src/'audio'
    index = read(audio/'index.json')['speech']
    voices = read(audio/'voices.json')
    table = read(HERE/'dow2_voices.json')['tyr']
    want = set(table['units']) | set(table['sounds']) | {'announcer'}
    if not index.get('announcer') or set(index) | {table['ids']['_'+n] for n in absent(src)} != want:
        raise ValueError('incomplete speech index')
    if any(v not in index for ids in voices['ids'].values() for v in ids):
        raise ValueError('missing speech set')
    clips = {f for events in index.values() for files in events.values() for f in files}
    if not clips or not all(f.endswith('.wav') for f in clips):
        raise ValueError('missing or invalid sounds')
    hud = {p.stem for p in (src/'hud').glob('*.png') if p.stat().st_size}
    if not NEEDED <= hud:
        raise ValueError(f'the pictures of the Biomass meter are missing: {sorted(NEEDED - hud)[:5]}')
    for folder, wanted in [(models, expect), (src/'cards', cards), (audio, clips | {'index.json','voices.json'})]:
        got = {p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file() and p.stat().st_size}
        if got != wanted:
            raise ValueError(f'{folder}: unexpected or missing files: {sorted(got ^ wanted)[:10]}')


def ready(root, replace):
    """Raises what would stop install() later. -> the folders of art there now"""
    cfg = read(root/'pack.json')
    if root.name != 'tyr' or root.parent.name != 'packs' or cfg.get('id') != 'tyr' or cfg.get('localArt') != 'retribution':
        raise ValueError(f'{root}: install the Retribution-only Tyranids tables first')
    old = [k for k in KINDS if (root/k).exists() or (root/k).is_symlink()]
    if old and not replace:
        raise ValueError('Existing art or custom overrides found. Use --force to archive them before replacement.')
    return old


def install(root, src, replace):
    """Only touch the four art folders of the new pack. Keep a reversible backup outside plugin discovery."""
    root = root.resolve()
    old = ready(root, replace)
    if src is not None:
        validate(src)
    archive = root.parents[3]/'DoW4-art-backups'
    archive.mkdir(exist_ok=True)
    backup = Path(tempfile.mkdtemp(prefix='tyr-', dir=archive))
    moved, added = [], []
    with tempfile.TemporaryDirectory(prefix='.tyr-new-', dir=root) as tmp:
        stage = Path(tmp)
        if src is not None:
            for k in KINDS:
                shutil.copytree(src/k, stage/k/'override')
            for f in (f for n in absent(src) for f in files_of(n)):  # what the conversion cannot make stays as the download brought it
                kind, _, rest = f.partition('/')
                if (root/kind/'override'/rest).is_file():
                    shutil.copy2(root/kind/'override'/rest, stage/kind/'override'/rest)
            for model, level in sorted(without_levels(src)):
                old_ones = [root/f.replace('/', '/override/', 1) for f in level_files(model, level)]
                if all(p.is_file() for p in old_ones):
                    for p in old_ones:
                        shutil.copy2(p, stage/'models/override')
                    js = stage/'models/override'/(model + '.json')
                    spec = read(js)
                    spec.setdefault('levels', {})[level] = levels()[model, level]
                    js.write_text(json.dumps(spec, indent=1), encoding='utf-8')
        try:
            for k in old:
                (root/k).rename(backup/k)
                moved.append(k)
            if src is not None:
                for k in KINDS:
                    (stage/k).rename(root/k)
                    added.append(k)
        except BaseException:
            for k in reversed(added):
                (root/k).rename(stage/k)
            for k in reversed(moved):
                (backup/k).rename(root/k)
            raise
    if old:
        print(f'Previous art and overrides archived in {backup}')
    else:
        backup.rmdir()
    return backup


def build(repo, game, dow4, python, maxtex, targets, force):
    out = repo/'out'
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='retribution-', dir=out) as tmp:
        tmp = Path(tmp)
        shutil.copytree(repo/'pack', tmp/'pack')
        for tool, args in [('pack_dow2.py',[game,'--maxtex',str(maxtex),'--maxmap',str(maxtex)]),
                           ('pack_dow2_voices.py',[game]), ('dow2_cards.py',[]),
                           ('make_hud.py',['--local','--game',dow4])]:  # last: it puts the faction badge of the cards on the meter
            subprocess.run([python, '-B', HERE/tool, tmp, *args], check=True)
        src = tmp/'out/override'
        validate(src)
        for root in targets:
            install(root, src, force)
            print(f'Installed in {root}')
        # No mixed conversion cache, even on a checkout used for older builds.
        for kind in ('dow2','override'):
            dest = out/kind
            if dest.exists() or dest.is_symlink():
                old = Path(tempfile.mkdtemp(prefix='previous-', dir=out))/kind
                dest.rename(old)
                print(f'Previous local output saved in {old}')
            (tmp/'out'/kind).rename(dest)
        print(f'Local conversion in {out}/override; do not distribute.')
    return 0
