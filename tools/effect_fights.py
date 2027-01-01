#!/usr/bin/python3
"""Two packs against each other, filmed with their own effects off and on, or timed (docs/effects-plan.md). Two or three pairs fit into one launch.

  tools/effect_fights.py orders <slots> <pairs>            PlayerOrders for films of 14 s: "1:tso,2:tau,3:emc,4:tyr,6:dke" tso-tyr,emc-dke,tau-tyr
  tools/effect_fights.py cost <slots> <pairs> <rounds> [modes]  the same, with about 26 squads and vehicles a side and frame times: read with tools/effect_cost.py
  tools/effect_fights.py proof <slots> <pairs> <rounds> [modes] both in one launch: first the frame times, then the films
  tools/effect_fights.py films <run dir>                   <run>/film/<pair>.mp4, before on the left, after on the right, and stills

The map is Labyrinth of Steel with six slots (HiveCity_Manufactorum_HiveCity_01_Skirmish_6P_01): Space Marine donors in slots 1 and 3, Mechanicus in 2, Orks
in 4 and 6. Launch: tools/box_away.sh <pack in slot 1> <out> HumanPlayer=true "PlayerOrders=$(...)" EnemySlot=2 "Slots=<the other slots>", the packs in PACKS, the
map in EXTRA with "untilFinished": false. The units' ids come from the newest twins_<pack>.tsv under out/runs (any earlier run with that pack).
/usr/bin/python3: films need Pillow and ffmpeg. Delete the run's factions/uf_*.rgbz afterwards (about 1 GB a pair)."""
import glob, os, re, subprocess, sys, zlib

RUNS = os.environ.get('RUNS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'dow4-factions', 'out', 'runs'))
X, Y, SECONDS = 222, 16, 14   # open ground without cover, far from every base
MARINES = {
    '': 'intercessor_boltrifle_default infernus_pyreblaster|intercessor_pyreblaster gladiator_valiant dreadnoughtrdm_onsgatling_default invictor_incendium_default terminator_hvyflamer',
    'tso': 'intercessor_boltrifle_default infernus_pyreblaster|intercessor_pyreblaster eliminator_boltsniper_default terminator_hvyflamer gladiator_valiant dreadnoughtrdm_onsgatling_default',
    'emc': 'eradic_meltarifle_default eliminator_boltsniper_default eradic_heavymeltarifle eliminator_boltsniper_default gladiator_valiant dreadnoughtrdm_plasmainci',
    'dgu': 'infernus_pyreblaster|intercessor_pyreblaster eliminator_boltsniper_default terminator_hvyflamer intercessor_boltrifle_default gladiator_valiant invictor_incendium_default',
    'vot': 'infernus_pyreblaster|intercessor_pyreblaster eradic_meltarifle_default eliminator_boltsniper_default intercessor_stalker_boltrifle gladiator_valiant repulsorexec_lasdestroyer '
           'dreadnoughtrdm_onsgatling_default',
    'cus': 'eliminator_boltsniper_default intercessor_boltrifle_default eliminator_boltsniper_default outrider_standard_default gladiator_valiant repulsorexec_lasdestroyer invictor_twinautocannon',
    'inq': 'infernus_pyreblaster|intercessor_pyreblaster terminator_hvyflamer intercessor_boltrifle_default infernus_pyreblaster|intercessor_pyreblaster gladiator_valiant invictor_incendium_default',
    'eld': 'intercessor_boltrifle_default eliminator_boltsniper_default infiltrat_boltcarbine_default gladiator_reaper_default gladiator_valiant repulsorexec_lasdestroyer invictor_twinautocannon'}
ORKS = 'shootaboy_shoota_default flashgitz_snazzgun_default deffkopta_rokkit_default deffdread_bigshoota_default gunwagon_zzapgun gunwagon_kannon_default meganob_kombiskorcha|meganob_kustomshoota_default'
MECHANICUS = 'skivanguard_radium_default skiranger_arquebus skorpius_ferrumitecannon skorpius_belleroscannon_default kastelan_hvyphosphor dunecrawler_eradicbeamer_default ironstrider_cognislas'
DONOR = {'spm': 'spm', 'tau': 'adm', 'gua': 'adm', 'tyr': 'ork', 'dke': 'ork', 'dae': 'ork', 'ork': 'ork'}
# kept damaged, whatever they are hit by: the first of each below the limit of the fire, the others below that of the smoke
HURT = {'spm': ['gladiator_valiant', 'dreadnoughtrdm_onsgatling_default', 'dreadnoughtrdm_plasmainci', 'invictor_incendium_default', 'invictor_twinautocannon'],
        'ork': ['gunwagon_kannon_default', 'deffdread_bigshoota_default'], 'adm': ['skorpius_belleroscannon_default', 'kastelan_hvyphosphor']}


def twins(pack):
    files = sorted(glob.glob(f'{RUNS}/*/factions/twins_{pack}.tsv'), key=os.path.getmtime)
    if not files:
        sys.exit(f'no run with {pack} under {RUNS}: its unit ids are not known')
    text = open(files[-1], errors='replace').read()
    first = {}
    for m in re.finditer(r'^unit\t(\S+)\t(\S+)', text, re.M):
        first.setdefault(m[1], m[2])
    return first, set(re.findall(rf'unit_{pack}_\w+', text))


def units(pack):
    """[(donor's name, id in the battle)]: the plain twin where there is one, else the unit that took its place."""
    donor = DONOR.get(pack, 'spm')
    names = (MARINES.get(pack, MARINES['']) if donor == 'spm' else ORKS if donor == 'ork' else MECHANICUS).split()
    if pack in ('ork', 'spm'):   # the game's own armies
        return donor, [(n.split('|')[0], f'unit_{pack}_' + n.split('|')[0]) for n in names]
    first, known = twins(pack)
    r = []
    for n in names:
        for a in n.split('|'):
            i = f'unit_{pack}_{a}' if f'unit_{pack}_{a}' in known else first.get(f'unit_{donor}_{a}')
            if i:
                r.append((a, i))
                break
        else:
            print(f'{pack} has no {n}', file=sys.stderr)
    return donor, r


def slots_of(text):
    s = {p: int(n) for n, p in (x.split(':') for x in text.split(','))}
    s.setdefault('ork', 4)
    s.setdefault('spm', 1)
    return s


def begin(mode):
    return [f'0 own {mode}', '0 load x', '0 wait 6', f'0 look {X} {Y}', '0 select none']


def health(slot, donor, army):
    return list(dict.fromkeys(f'0 health {slot}:{u}* {(0.5 if HURT[donor].index(n) else 0.28) if n in HURT[donor] else 1}' for n, u in army))


def orders(slots, pairs):
    s = slots_of(slots)
    o, n = [], 0
    for pair in pairs.split(','):
        for mode in ('off', 'on'):
            o += begin(mode)
            keep, name = [], f'{mode}_{pair.replace("-", "_")}'
            for p, side in zip(pair.split('-'), (-1, 1)):
                donor, army = units(p)
                o += [f'0 foes {u} {X + side * (9 + 9 * (i // 4))} {Y - 15 + 10 * (i % 4)} {s[p]}' for i, (_, u) in enumerate(army)]
                keep += health(s[p], donor, army)
            o += ['0 wait 3', f'0 screen {n} {name} {SECONDS}']
            for p in pair.split('-'):
                if s[p] == 1:   # nobody plays slot 1: it is told to fight
                    o += [f'0 attackmove {u}* {X - 3} {Y - 15 + 10 * i}' for i, (_, u) in enumerate(units(p)[1][:4])]
            for _ in range(7):
                o += keep + ['0 wait 12']
            o += [f'0 shot {name}'] + keep + ['0 wait 60', '0 measured']
            n += 1
    return o


def cost(slots, pairs, rounds, modes='off,on'):
    modes = modes.split(',')   # off, shots, on, or the name of a table: x = pack/effects_x.json
    s = slots_of(slots)
    o = []
    for k, pair in enumerate(pairs.split(',')):
        for r in range(int(rounds)):
            for mode in modes if r % 2 == 0 else modes[::-1]:
                o += ([] if mode in ('off', 'shots', 'on') else [f'0 own table {mode}']) + begin(mode if mode in ('off', 'shots') else 'on')
                keep = []
                for p, side in zip(pair.split('-'), (-1, 1)):
                    donor, kinds = units(p)
                    army = (kinds * 4)[:22] + [x for x in kinds if x[0] in HURT[donor]] * 2
                    o += [f'0 foes {u} {X + side * (10 + 8 * (i // 7))} {Y - 27 + 9 * (i % 7)} {s[p]}' for i, (_, u) in enumerate(army)]
                    keep += [h for h in health(s[p], donor, army) if not h.endswith(' 1')]
                o += ['0 wait 20'] + keep + [f'0 frames {mode}_{100 * k + r} 25']
                for q in range(3):
                    o += ['0 wait 110'] + keep + ([f'0 shot {pair.replace("-", "_")}_{mode}_{r}'] if q == 1 else [])
                o += ['0 measured']
    return o


def proof(slots, pairs, rounds, modes='off,on'):
    return cost(slots, pairs, rounds, modes) + orders(slots, pairs)


def films(run):
    from PIL import Image, ImageDraw
    os.makedirs(run + '/film', exist_ok=True)

    def frames(name):
        return sorted((int(re.search(r'_(\d+)\.rgbz$', p)[1]), p) for p in glob.glob(f'{run}/factions/uf_[0-9][0-9]_{name}_*.rgbz'))

    def near(l, ms):
        return Image.frombytes('RGB', (1280, 720), zlib.decompress(open(min(l, key=lambda x: abs(x[0] - ms))[1], 'rb').read())).transpose(Image.FLIP_TOP_BOTTOM)

    for pair in sorted({re.sub(r'^uf_\d\d_on_|_\d+\.rgbz$', '', os.path.basename(p)) for p in glob.glob(run + '/factions/uf_[0-9][0-9]_on_*.rgbz')}):
        both = [(t, l) for t, l in (('before', frames('off_' + pair)), ('after', frames('on_' + pair))) if l]
        w, h = 960 * len(both), 540
        out = f'{run}/film/{pair}.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '21', '-preset', 'fast',
                               '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(int(min(l[-1][0] for _, l in both) * 24 / 1000)):
            s = Image.new('RGB', (w, h))
            for k, (title, l) in enumerate(both):
                im = near(l, i * 1000 / 24).resize((960, 540))
                ImageDraw.Draw(im).text((16, 12), title, fill='white', font_size=28, stroke_width=3, stroke_fill='black')
                s.paste(im, (k * 960, 0))
            ff.stdin.write(s.tobytes())
        ff.stdin.close()
        s = Image.new('RGB', (880 * len(both), 510 * 4))
        for k, (_, l) in enumerate(both):
            for i, t in enumerate((1500, 4000, 8000, 11000)):
                s.paste(near(l, t).crop((200, 90, 1080, 600)), (k * 880, i * 510))
        s.save(out[:-4] + '.jpg', quality=88)
        print(out, 'ffmpeg', ff.wait())


if __name__ == '__main__':
    what = {'orders': (orders, 2), 'cost': (cost, 3), 'proof': (proof, 3), 'films': (films, 1)}.get(sys.argv[1] if len(sys.argv) > 1 else '')
    if not what or not 2 + what[1] <= len(sys.argv) <= 2 + what[1] + (what[0] in (cost, proof)):
        sys.exit(__doc__)
    o = what[0](*sys.argv[2:])
    if o:
        print('|'.join([f'380 look {X} {Y}', '400 save x', '0 wait 100'] + o))
