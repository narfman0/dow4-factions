"""Local Tyranids conversion. Build in an empty directory; never layer art onto an old pack."""
import hashlib
import json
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
    """sculpts the owner has not released: "ship" in the block is his word on the maker's terms, never set it without that"""
    return sorted(n for n, s in sculpts().items() if s.get('ship') is not True)


def files_of(name):
    return [f'models/{name}{ext}' for ext in ('.tyrm', '.paint', '.json')] + [f'cards/{name}.png', f'cards/cut/{name}.png']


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
    if absent(src):
        raise ValueError(f'models missing: {sorted(absent(src))}: convert on the machine that has the sculpts')
    if held():
        raise ValueError(f'not released for a download yet: {held()} ("ship" in tools/dow2.json)')
    return {f'{k}/override/{p.relative_to(src/k).as_posix()}': str(p) for k in KINDS for p in sorted((src/k).rglob('*')) if p.is_file()}


def validate(src):
    old = retired(src)
    if old:
        raise ValueError(f'withdrawn art, not from Retribution: {old[:5]} ({len(old)} files)')
    names = set(read(HERE/'dow2.json')['tyr']['models']) - absent(src)
    models = src/'models'
    expect = {name+ext for name in names for ext in ('.tyrm','.paint','.json')}
    cards = {prefix+name+'.png' for name in names for prefix in ('','cut/')}
    cards.update('lobby/'+name+'.png' for name in ('broodlord','swarmlord','hive_tyrant','zoanthrope'))
    cards.add('faction.png')
    for name in names:
        spec = read(models/(name+'.json'))
        if len(spec.get('paintedIn', [])) != 9 or (name in {'biovore','carnifex','trygon','swarmlord'} and not spec.get('muzzle')):
            raise ValueError(f'{name}: missing colour or muzzle data')
    audio = src/'audio'
    index = read(audio/'index.json')['speech']
    voices = read(audio/'voices.json')
    table = read(HERE/'dow2_voices.json')['tyr']
    if not index.get('announcer') or set(index) != set(table['units']) | set(table['sounds']) | {'announcer'}:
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
        for tool, args in [('pack_dow2.py',[game,'--maxtex',str(maxtex)]),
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
