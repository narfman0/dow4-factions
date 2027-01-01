#!/usr/bin/python3
"""schemes.py <pack copy> <out dir> <model>[,<model>] <scheme id>[,<scheme id>] ...      finished models in other army colours, as GLBs to photograph

Mixes the picture as plugin/Recolour.cs does (pack_paint.recolour with the .paint shares): what a player gets who picks that scheme. Needs pack_models.py and
pack_paint.py to have run on the copy. Photos: mini/look.py."""
import io, json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))
from pack_paint import recolour, shares_in  # noqa: E402
from surface_glb import Glb  # noqa: E402
repo, out, models, ids = sys.argv[1], sys.argv[2], sys.argv[3].split(","), sys.argv[4].split(",")
table = json.load(open(repo + "/pack/schemes.json", encoding="utf-8")); os.makedirs(out, exist_ok=True)
for m in models:
    share = shares_in(f"{repo}/out/models/{m}.paint")[::-1]
    for i in ids:
        g = Glb(f"{repo}/out/remake/{m}/{m}.glb"); j = g.j; k = j["textures"][j["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]
        F = np.asarray(Image.open(io.BytesIO(bytes(g.view(j["images"][k]["bufferView"])))).convert("RGB"), np.float32) / 255
        v = recolour(F, share, table, next(n for n, t in enumerate(table) if t["id"] == i)); f = io.BytesIO()
        Image.fromarray((np.nan_to_num(np.clip(v, 0, 1)) * 255).astype(np.uint8)).save(f, "PNG", compress_level=1)
        j["images"][k].update(bufferView=g.add_view(f.getvalue()), mimeType="image/png"); g.save(f"{out}/{m}-{i}.glb"); print(f"{out}/{m}-{i}.glb")
