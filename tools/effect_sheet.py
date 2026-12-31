#!/usr/bin/env python3
"""The catalogue of the game's effects: orders for one run, and captioned sheets from its pictures (docs/effects-plan.md).

  tools/effect_sheet.py orders <list.txt>          prints PlayerOrders for the lines of the list
  tools/effect_sheet.py sheets <run dir> <out dir> <list.txt>   a caption on every effect, from the screen places in factions.log

List: one picture a line, "<name>: guns a b c" (guns of the game, ~#rrggbb and ~noflash after one) or "<name>: fx <asset id>=<caption> ...".
Run: PICTURE="1920x1080 medium" tools/box_away.sh <pack> <out> HumanPlayer=true "PlayerOrders=$(tools/effect_sheet.py orders list.txt)" (AT="x y" = the ground).
"""
import os, re, sys

AT = os.environ.get('AT', '15 175')
FIRST = int(os.environ.get('FIRST', 400))      # tick of the first order


def read(f):
    for l in open(f):
        l = l.strip()
        if l and l[0] != '#':
            name, rest = l.split(':', 1)
            kind, *what = rest.split()
            yield name, kind, [w.split('=', 1) if kind == 'fx' and '=' in w else (w, w) for w in what]


def orders(f):
    t = FIRST
    x, y = AT.split()
    out = [f'{t} look {x} {y}', f'{t + 16} select none']
    t += 40
    for name, kind, what in read(f):
        out.append(f"{t} {kind} {','.join(w[0] for w in what)} {x} {y} {6 if kind == 'guns' else 5.4}")
        for k, d in enumerate((44, 60, 76) if kind == 'guns' else (30, 38, 62)):
            out.append(f'{t + d} shot {name}_{k}')
        t += 116 if kind == 'guns' else 104
    print('|'.join(out))


def sheets(run, dst, f):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype('/usr/share/fonts/google-noto/NotoSans-Bold.ttf', 17) if os.path.exists('/usr/share/fonts/google-noto/NotoSans-Bold.ttf') else ImageFont.load_default(17)
    os.makedirs(dst, exist_ok=True)
    log = open(os.path.join(run, 'factions', 'factions.log'), errors='replace').read()
    at = {}
    for kind, key, p in re.findall(r'effect test: (gun|fx) (\S+)(?: \([^)]*\))? at (\S+)', log):
        at.setdefault(key, p)
    for name, kind, what in read(f):
        for k in range(3):
            src = os.path.join(run, 'factions', f'order_{name}_{k}.png')
            if not os.path.exists(src):
                continue
            im = Image.open(src).convert('RGB')
            d = ImageDraw.Draw(im)
            for key, cap in what:
                if key not in at or '?' in at[key]:
                    continue
                u, v = (float(z) for z in at[key].split(';'))
                px, py = u * im.width, v * im.height
                cap = cap.replace('weapon_', '')
                if kind == 'guns':
                    px -= d.textlength(cap, font) + 14; py -= 12
                else:
                    px -= d.textlength(cap, font) / 2; py += 26
                d.text((px, py), cap, (255, 255, 255), font, stroke_width=2, stroke_fill=(0, 0, 0))
            im.save(os.path.join(dst, f'{name}_{k}.jpg'), quality=88)


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == 'orders':
        orders(sys.argv[2])
    elif len(sys.argv) == 5 and sys.argv[1] == 'sheets':
        sheets(*sys.argv[2:])
    else:
        sys.exit(__doc__)
