"""Turn raw Blender portraits (out/portraits/*.png, RGBA) into unit-card pictures (out/cards/<model>.png).

Crops to the creature, brightens, and puts it on a dark hive-fleet gradient. Run with the unitypy-venv python (Pillow).
"""
import glob, os, sys
from PIL import Image, ImageEnhance, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "out", "portraits")
DST = os.path.join(ROOT, "out", "cards")
os.makedirs(DST, exist_ok=True)
S = 256


def background(w, h):
    bg = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(bg)
    for y in range(h):
        t = y / (h - 1)
        d.line([(0, y), (w, y)], fill=(int(70 - 40 * t), int(28 - 14 * t), int(64 - 30 * t)))
    glow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glow).ellipse([w * 0.15, h * 0.1, w * 0.85, h * 0.8], fill=90)
    glow = glow.filter(ImageFilter.GaussianBlur(w // 6))
    bg = Image.composite(Image.new("RGB", (w, h), (150, 70, 120)), bg, glow)
    return bg


for f in sorted(glob.glob(os.path.join(SRC, "*.png"))):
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
    out = background(S, S)
    out.paste(crop, (0, 0), crop)
    out.save(os.path.join(DST, os.path.basename(f)))
    print(os.path.basename(f))
