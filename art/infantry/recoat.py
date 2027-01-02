"""Only the colours again (coat.py), from the bake's raw pictures: blender -b -P recoat.py -- <figure.json> <work dir>. Seconds instead of a new bake."""
import bpy, json, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import figure; a = sys.argv[sys.argv.index("--") + 1:]; FIG = figure.read(a[0]); W = os.path.abspath(a[1]); NAME = os.path.splitext(os.path.basename(a[0]))[0]; f = os.path.join(W, "build", "body.blend")
bpy.ops.wm.open_mainfile(filepath=f); raw = np.load(os.path.join(W, "build", "raw.npz")); exec(open(os.path.join(H, "coat.py")).read()); base, orm, zone = coat(*(raw[k].astype(np.float32) for k in ("base", "orm", "ao")), {**FIG["coat"], **({"edge": raw["edge"]} if "edge" in raw else {}), "_part": raw["part"] if "part" in raw else None})
for n, p in (("base", base), ("orm", orm), ("zone", zone)):
    i = bpy.data.images.get(f"{NAME}_{n}"); q = np.ones((*p.shape[:2], 4), np.float32); q[..., :3] = p
    if i is None: i = bpy.data.images.new(f"{NAME}_{n}", *p.shape[:2])
    i.pixels.foreach_set(q.ravel()); i.update(); i.filepath_raw = os.path.join(W, "build", "textures", n + ".png"); i.file_format = "PNG"; i.save(); d = open(i.filepath_raw, "rb").read(); i.pack(data=d, data_len=len(d))          # pack() alone keeps the old picture
bpy.ops.wm.save_as_mainfile(filepath=f); p = base[raw["base"].max(-1) > .004].mean(1) * 255; print("PART colour 5/50/95 %", np.percentile(p, (5, 50, 95)).round(), "army colours", zone.reshape(-1, 3).mean(0).round(3))
