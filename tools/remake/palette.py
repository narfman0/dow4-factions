"""The old model's main colours (sRGB, share of the painted area): palette.py <race> <model>"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import surface_glb
g = surface_glb.Glb(f"{os.environ.get('DOW4_WS') or os.path.expanduser('~/workspace')}/dow4-{sys.argv[1]}/out/surface/{sys.argv[2]}.glb")
for m in g.j["materials"]:
    p = m["pbrMetallicRoughness"]
    a = np.asarray(g.picture(p["baseColorTexture"]["index"]).convert("RGB").resize((512, 512)))
    a = a[a.sum(2) > 6]
    q = Image.fromarray(a[None]).quantize(8, kmeans=4)
    c = np.array(q.getpalette()[:24]).reshape(-1, 3)
    for n, i in sorted(q.getcolors(), reverse=True):
        print(f"{100 * n / len(a):4.0f} %  {tuple(int(x) for x in c[i])}")
