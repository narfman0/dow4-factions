"""Turn raw Blender portraits (out/portraits/*.png, RGBA) into unit-card pictures (out/cards/<model>.png).

Crops to the creature, brightens, and puts it on a dark gradient in the pack's colour. Run with the unitypy-venv python (Pillow).

    make_cards.py <pack repo> [r,g,b] [--heads]      background colour, default 70,28,64

The commanders' heads (out/portraits/lobby/*.png, render_portraits.py --heads) become out/cards/lobby/<model>.png, for the commander
boxes of the lobby. --heads: only these, on the background of the model's card; no card is written.
"""
import glob, os, sys
from PIL import Image, ImageEnhance, ImageDraw, ImageFilter

HEADS = "--heads" in sys.argv
sys.argv = [a for a in sys.argv if a != "--heads"]
ROOT = os.path.abspath(os.path.expanduser(sys.argv[1])) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# background colour: make_cards.py <pack repo> [r,g,b]
TINT = tuple(int(x) for x in sys.argv[2].split(",")) if len(sys.argv) > 2 else (70, 28, 64)
SRC = os.path.join(ROOT, "out", "portraits")
DST = os.path.join(ROOT, "out", "cards")
os.makedirs(os.path.join(DST, "cut"), exist_ok=True)
S = 256


def background(w, h, tint=TINT):
    bg = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(bg)
    for y in range(h):
        t = y / (h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(c * (1 - 0.55 * t)) for c in tint))
    glow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glow).ellipse([w * 0.15, h * 0.1, w * 0.85, h * 0.8], fill=90)
    glow = glow.filter(ImageFilter.GaussianBlur(w // 6))
    bg = Image.composite(Image.new("RGB", (w, h), tuple(min(255, c * 2 + 10) for c in tint)), bg, glow)
    return bg


# portraits of models that pack/sources.json no longer has get no card (the files stay; nothing is deleted)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ua_select  # noqa: E402
KNOWN = ua_select.pack_models(ROOT)

for f in sorted(glob.glob(os.path.join(SRC, "lobby", "*.png"))):
    name = os.path.basename(f)
    if KNOWN is not None and name[:-4] not in KNOWN:
        continue
    im = Image.open(f).convert("RGBA").resize((S, S), Image.LANCZOS)
    col = ImageEnhance.Contrast(ImageEnhance.Brightness(im.convert("RGB")).enhance(1.7)).enhance(1.15)
    card = os.path.join(DST, name)
    out = background(S, S, Image.open(card).convert("RGB").getpixel((0, 0)) if HEADS and len(sys.argv) < 3 and os.path.exists(card) else TINT)
    out.paste(col, (0, 0), im)
    os.makedirs(os.path.join(DST, "lobby"), exist_ok=True)
    out.save(os.path.join(DST, "lobby", name))
    print("lobby/" + name)
for f in [] if HEADS else sorted(glob.glob(os.path.join(SRC, "*.png"))):
    if KNOWN is not None and os.path.basename(f)[:-4] not in KNOWN:
        print("left out, no longer in pack/sources.json: " + os.path.basename(f), file=sys.stderr)
        continue
    im = Image.open(f).convert("RGBA")
    box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    if not box:
        continue
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    side = int(max(w, h) * 1.08)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    crop = im.crop((cx - side // 2, cy - side // 2, cx - side // 2 + side, cy - side // 2 + side)).resize((S, S), Image.LANCZOS)
    rgb = ImageEnhance.Brightness(crop.convert("RGB")).enhance(1.7)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.15)
    crop = Image.merge("RGBA", (*rgb.split(), crop.getchannel("A")))
    # the unit panel shows the creature without a background
    big = im.crop((cx - side // 2, cy - side // 2, cx - side // 2 + side, cy - side // 2 + side)).resize((384, 384), Image.LANCZOS)
    col = ImageEnhance.Contrast(ImageEnhance.Brightness(big.convert("RGB")).enhance(1.7)).enhance(1.15)
    Image.merge("RGBA", (*col.split(), big.getchannel("A"))).save(os.path.join(DST, "cut", os.path.basename(f)))
    out = background(S, S)
    out.paste(crop, (0, 0), crop)
    out.save(os.path.join(DST, os.path.basename(f)))
    print(os.path.basename(f))
