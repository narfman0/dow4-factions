#!/usr/bin/python3
"""Before and after (docs/effects-plan.md): one battle, saved as it begins, filmed from the game's own camera with the pack's own effects off, then on.

  tools/effect_film.py orders               PlayerOrders for the run (Eldar in slot 1 against Orks)
  tools/effect_film.py make <run dir> <out dir> [names]   before.mp4, after.mp4, both.mp4 (one above the other) and a sheet of stills; TITLES="a|b"

/usr/bin/python3: needs Pillow; ffmpeg. Delete the run's factions/*.rgbz afterwards (2 to 5 GB)."""
import glob, os, re, subprocess, sys, zlib

X, Y, SECONDS = 14, 180, 32
W, H = 1280, 720
ELD = [('intercessor_boltrifle_default', 4, 172), ('intercessor_boltrifle_default', 2, 184), ('infiltrat_boltcarbine_default', -2, 164), ('eradic_meltarifle_default', 8, 196),
       ('eliminator_boltsniper_default', -8, 176), ('gladiator_reaper_default', -4, 192), ('gladiator_valiant', -10, 184), ('invictor_twinautocannon', 0, 178),
       ('repulsorexec_lasdestroyer', -12, 196), ('dreadnoughtrdm_onsgatling_default', 8, 188), ('outrider_standard_default', 6, 162)]
ORK = [('shootaboy_shoota_default', 28, 170), ('shootaboy_shoota_default', 30, 180), ('shootaboy_shoota_default', 28, 190), ('choppaboy_choppa_default', 32, 176), ('choppaboy_choppa_default', 32, 186),
       ('deffdread_bigshoota_default', 34, 172), ('deffdread_bigshoota_default', 36, 184), ('gunwagon_kannon_default', 42, 180), ('flashgitz_snazzgun_default', 36, 194)]


WAVE = [('shootaboy_shoota_default', 40, 168), ('shootaboy_shoota_default', 44, 178), ('choppaboy_choppa_default', 40, 186), ('meganob_kustomshoota_default', 46, 172), ('deffdread_bigshoota_default', 46, 186)]


def orders():
    t = 420
    o = [f'{t} look {X} {Y}'] + [f'{t + 2} spawn unit_eld_{u} {x} {y}' for u, x, y in ELD]
    o += [f'{t + 6} save x', '0 wait 100']
    foes = lambda l: [f'0 foes unit_ork_{u} {x} {y}' for u, x, y in l]
    # two tanks and a walker stay damaged, whatever they are hit by: below the limit of the smoke, and of the fire
    hurt = ['0 health unit_eld_gladiator_reaper_default 0.55', '0 health unit_eld_gladiator_valiant 0.28', '0 health unit_eld_invictor_twinautocannon 0.5']
    hold = lambda ticks: [x for _ in range(ticks // 25) for x in hurt + ['0 wait 22']]
    for n, m in enumerate(('off', 'on')):
        o += [f'0 own {m}', '0 load x', '0 wait 4', f'0 look {X} {Y}', '0 select none', f'0 screen {2 * n} {m} {SECONDS}', '0 wait 10'] + foes(ORK) + hold(50)
        o += [f'0 ability unit_eld_{u}* {a} self' for u, a in (('intercessor_boltrifle_default', 'abi_eld_fleet_of_foot'), ('gladiator_reaper_default', 'abi_eld_holo_fields'), ('gladiator_valiant', 'abi_eld_holo_fields'))]
        o += ['0 select none'] + hold(50) + foes(WAVE) + hold(100) + foes(WAVE[:3]) + [f'0 shot {m}_a'] + hold(150) + [
              '0 fell unit_eld_gladiator_valiant', '0 measured', '0 lookat bdg_eld_hq_s1', '0 health bdg_eld_hq_s1 0.4', f'0 screen {2 * n + 1} {m}base 8', '0 wait 40', '0 measured']
    print('|'.join(o))


def frames(run, name):
    from PIL import Image
    l = sorted((int(re.search(r'_(\d+)\.rgbz$', p)[1]), p) for p in glob.glob(f'{run}/factions/uf_[0-9][0-9]_{name}_*.rgbz'))
    if not l:
        sys.exit(f'no pictures of "{name}" in {run}')
    k = 0
    for i in range(int(l[-1][0] / 1000 * 24)):
        while k + 1 < len(l) and l[k + 1][0] <= i * 1000 / 24:
            k += 1
        yield i / 24, Image.frombytes('RGB', (W, H), zlib.decompress(open(l[k][1], 'rb').read())).transpose(Image.FLIP_TOP_BOTTOM)


def make(run, out, names=('off', 'on')):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(out, exist_ok=True)
    p = '/usr/share/fonts/open-sans/OpenSans-Bold.ttf'
    font = ImageFont.truetype(p, 30) if os.path.exists(p) else ImageFont.load_default(30)
    a, b = os.environ.get('TITLES', 'Before (0.6.0)|After').split('|')
    title = {names[0]: a, names[-1]: b}
    stills = {}
    for n in names:
        f = f'{out}/{"before" if n == names[0] else "after"}.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '20',
                               '-preset', 'fast', '-pix_fmt', 'yuv420p', f], stdin=subprocess.PIPE)
        for t, im in ((t + SECONDS * k, im) for k, part in enumerate((n, n + 'base')) for t, im in frames(run, part)):
            ImageDraw.Draw(im).text((24, 18), title[n], font=font, fill='white', stroke_width=3, stroke_fill='black')
            ff.stdin.write(im.tobytes())
            if abs(t / 3 - round(t / 3)) < 1e-6:
                stills.setdefault(round(t), {})[n] = im.resize((W // 2, H // 2), Image.LANCZOS)
        ff.stdin.close()
        if ff.wait():
            sys.exit('ffmpeg failed')
        print(f)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{out}/before.mp4', '-i', f'{out}/after.mp4', '-filter_complex', 'vstack=inputs=2:shortest=1', '-c:v', 'libx264', '-crf', '21',
                    '-preset', 'fast', '-pix_fmt', 'yuv420p', f'{out}/both.mp4'], check=True)
    rows = [s for _, s in sorted(stills.items()) if len(s) == 2]
    for k in range(0, len(rows), 4):
        sheet = Image.new('RGB', (W, H // 2 * len(rows[k:k + 4])))
        for i, s in enumerate(rows[k:k + 4]):
            for j, n in enumerate(names):
                sheet.paste(s[n], (j * W // 2, i * H // 2))
        sheet.save(f'{out}/sheet{k // 4 + 1}.jpg', quality=88)


if __name__ == '__main__':
    if sys.argv[1:] == ['orders']:
        orders()
    elif len(sys.argv) >= 4 and sys.argv[1] == 'make':
        make(sys.argv[2], sys.argv[3], *([sys.argv[4].split(',')] if len(sys.argv) > 4 else []))
    else:
        sys.exit(__doc__)
