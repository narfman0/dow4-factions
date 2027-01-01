"""The model's own pictures made ready -> base2.png, emit.png, zone.png beside them:  python pictures.py <dir of onepiece.py>
Stone and iron lighter (from 105 m they were black), fire glows; zone = share of the army's primary (banners), secondary (none), trim (bronze)."""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, maximum_filter
d = sys.argv[1]; a = np.asarray(Image.open(os.path.join(d, "base.png")).convert("RGB"), np.float32) / 255; r, g, b = a[..., 0], a[..., 1], a[..., 2]; s = lambda lo, hi, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - lo) / (hi - lo), 0, 1)); mx, mn = a.max(2), a.min(2); q = r / np.maximum(g, .02); sat = (mx - mn) / np.maximum(mx, .03)
fire = s(.45, .68, r) * s(.55, .76, sat) * s(.13, .22, g); near = maximum_filter(blur(fire, 2), 5)
cloth = blur(s(3.0, 4.5, q) * s(.22, .34, r) * s(.13, .09, g), 1.2) * (1 - near); bronze = blur(s(.24, .36, sat) * s(1.15, 1.28, q) * s(1.95, 1.75, q) * s(.20, .32, r), 1.2) * (1 - near) * (1 - cloth)
out = np.clip(a, 1e-4, 1) ** .74 * 1.14; br = np.clip(a ** .74 * np.array([1.26, 1.10, .84], np.float32), 0, 1); out = np.clip(out * (1 - bronze[..., None]) + br * bronze[..., None], 0, 1)
emit = fire[..., None] * np.clip(a * np.array([1.15, .92, .6], np.float32), 0, 1); zone = np.stack([cloth * np.clip(out[..., 0] / .667, 0, 1), np.zeros_like(r), bronze * np.clip((out / np.array([.79, .68, .184])).min(2), 0, 1)], 2)
for n, p in (("base2", out), ("emit", emit), ("zone", zone)): Image.fromarray((np.clip(p, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(d, n + ".png"))
print("PART pictures: fire %.3f cloth %.3f bronze %.3f of the picture" % (fire.mean(), cloth.mean(), bronze.mean()))
