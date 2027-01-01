"""The model's own pictures made ready -> base2.png, emit.png, zone.png beside them:  python pictures.py <dir of onepiece.py>
Fire glows (furnace, cracks, blades), the skin gets lighter and redder (from 105 m it was brown), iron a little lighter; zone = share of the army's primary (skin), secondary (straps and cloth), trim (bronze)."""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, maximum_filter
d = sys.argv[1]; a = np.asarray(Image.open(os.path.join(d, "base.png")).convert("RGB"), np.float32) / 255; r, g, b = a[..., 0], a[..., 1], a[..., 2]; s = lambda lo, hi, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - lo) / (hi - lo), 0, 1)); mx, mn = a.max(2), a.min(2); q = r / np.maximum(g, .02); sat = (mx - mn) / np.maximum(mx, .03)
fire = s(.42, .68, r) * s(.52, .74, sat) * s(1.30, 1.55, q); near = maximum_filter(blur(fire, 2), 5)
skin = blur(s(1.7, 2.2, q) * s(.07, .13, r), 1.2) * (1 - np.clip(fire * 1.3, 0, 1)); bronze = blur(s(.20, .32, sat) * s(1.12, 1.25, q) * s(1.85, 1.65, q) * s(.16, .28, r), 1.2) * (1 - near) * (1 - skin)
out = np.clip(a, 1e-4, 1) ** .76 * 1.12; lum = (a @ [.3, .59, .11])[..., None]
red = np.clip(a ** .72 * np.array([1.34, .84, .74], np.float32) * 1.06, 0, 1); out = out * (1 - skin[..., None]) + red * skin[..., None]
br = np.clip(a ** .72 * np.array([1.26, 1.10, .84], np.float32), 0, 1); out = out * (1 - bronze[..., None]) + br * bronze[..., None]; out = np.clip(out, 0, 1)
emit = fire[..., None] * np.clip(a * np.array([1.15, .92, .6], np.float32), 0, 1)
zone = np.stack([skin * np.clip(out[..., 0] / .667, 0, 1), np.zeros_like(r), bronze * np.clip((out / np.array([.79, .68, .184])).min(2), 0, 1)], 2)
for n, p in (("base2", out), ("emit", emit), ("zone", zone)): Image.fromarray((np.clip(p, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(d, n + ".png"))
print("PART pictures: fire %.3f skin %.3f bronze %.3f of the picture, skin %s -> %s" % (fire.mean(), skin.mean(), bronze.mean(), (a[skin > .6].mean(0) * 255).round(), (out[skin > .6].mean(0) * 255).round()))
