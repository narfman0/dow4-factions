"""anim.py without Blender: the skin that build.py left in build/, and the clips written into a copy of build/body.glb."""
import json, os, struct
import numpy as np
from mathutils import Matrix, Vector
import glview


class _N:
    def __init__(s, **k): s.__dict__.update(k)


def load(W):
    """what build.py knows of the figure, and its skin in the shape Rig reads"""
    sc = json.load(open(os.path.join(W, "build", "rig.json"))); z = np.load(os.path.join(W, "build", "skin.npz")); w = z["weights"]
    vs = [_N(co=Vector(c), groups=[_N(group=int(i), weight=float(r[i])) for i in np.nonzero(r)[0]]) for c, r in zip(z["co"].tolist(), w)]
    return sc, _N(vertex_groups=[_N(index=i, name=str(n)) for i, n in enumerate(z["names"])], data=_N(vertices=vs))


def repaint(W, coat):
    """coat.py again on the bake's raw pictures, as recoat.py does in Blender: build/textures and the pictures inside build/body.glb"""
    import io
    from PIL import Image
    ns = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "coat.py")).read(), ns); raw = np.load(os.path.join(W, "build", "raw.npz")); new = dict(zip(("base", "orm", "zone"), ns["coat"](*(raw[k].astype(np.float32) for k in ("base", "orm", "ao")), {**coat, **({"edge": raw["edge"]} if "edge" in raw else {}), "_part": raw["part"] if "part" in raw else None})))
    g = glview.Glb(os.path.join(W, "build", "body.glb"), images=False); j, data = g.j, bytearray(g.bin); m = j["materials"][0]["pbrMetallicRoughness"]; used = {"base": m["baseColorTexture"]["index"], "orm": m["metallicRoughnessTexture"]["index"]}
    k = g.j["materials"][0].get("normalTexture")
    if k: q = np.asarray(g.image(k)).astype(np.float32)[::-1] / 255; new["normal"] = upright(q); used["normal"] = k["index"]
    for n, p in new.items():
        im = Image.fromarray((np.clip(p, 0, 1) * 255 + .5).astype(np.uint8)[::-1]); b = io.BytesIO(); im.save(b, "PNG", compress_level=3); open(os.path.join(W, "build", "textures", n + ".png"), "wb").write(b.getvalue())
        if n in used:
            while len(data) % 4: data.append(0)
            i = j["images"][j["textures"][used[n]]["source"]]; j["bufferViews"].append({"buffer": 0, "byteOffset": len(data), "byteLength": len(b.getvalue())}); data.extend(b.getvalue()); i["bufferView"] = len(j["bufferViews"]) - 1; i["mimeType"] = "image/png"
    save(os.path.join(W, "build", "body.glb"), compact(j, data)); e = new["base"][raw["base"].max(-1) > .004].mean(1) * 255; print("PART colour 5/50/95 %", np.percentile(e, (5, 50, 95)).round(), "army colours", new["zone"].reshape(-1, 3).mean(0).round(3))


def upright(n):
    """a normal map without the places that point into the surface: on thin cloth the bake hits the sheet's other side, and it glares white"""
    n = n.copy(); n[n[..., 2] < .6] = (.5, .5, 1); return n


def compact(j, data):
    """without the pictures that nothing uses any more"""
    use = {a["bufferView"] for a in j["accessors"]} | {i["bufferView"] for i in j.get("images", [])}; to, out, views = {}, bytearray(), []
    for k, v in enumerate(j["bufferViews"]):
        if k not in use: continue
        while len(out) % 4: out.append(0)
        to[k] = len(views); o = v.get("byteOffset", 0); views.append({**v, "byteOffset": len(out)}); out.extend(data[o:o + v["byteLength"]])
    for x in j["accessors"] + j.get("images", []): x["bufferView"] = to[x["bufferView"]]
    j["bufferViews"] = views; return j, out


def save(path, jd):
    j, data = jd
    while len(data) % 4: data.append(0)
    j["buffers"][0]["byteLength"] = len(data); h = json.dumps(j, separators=(",", ":")).encode(); h += b" " * (-len(h) % 4)
    open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(h) + len(data)) + struct.pack("<II", len(h), 0x4E4F534A) + h + struct.pack("<II", len(data), 0x004E4942) + bytes(data))


def write(W, name, J, clips):
    src = os.path.join(W, "build", "body.glb"); g = glview.Glb(src, images=False); rest = g.world(g.rest); node = {n.get("name"): i for i, n in enumerate(g.j["nodes"])}; j, data = g.j, bytearray(g.bin); inv = {b: np.array(Matrix.Translation(-Vector(J[b][0]))) for b in J}
    order = [b for b in (g.j["nodes"][i].get("name") for i in g.order) if b in J]; j["animations"] = []
    def put(a, kind):
        while len(data) % 4: data.append(0)
        a = np.asarray(a, np.float32); j["bufferViews"].append({"buffer": 0, "byteOffset": len(data), "byteLength": a.nbytes}); data.extend(a.tobytes()); x = {"bufferView": len(j["bufferViews"]) - 1, "componentType": 5126, "count": len(a), "type": kind}
        if kind == "SCALAR": x["min"], x["max"] = [float(a.min())], [float(a.max())]
        j["accessors"].append(x); return len(j["accessors"]) - 1
    for c, MM in clips.items():
        n = len(MM); t = put(np.arange(n) / 30, "SCALAR"); an = {"name": c, "channels": [], "samplers": []}; wd = {}
        for b in order:
            i = node[b]; D = np.stack([np.array(Matrix.Translation(M[b][1]) @ M[b][0].to_4x4()) for M in MM]) @ inv[b]; wd[i] = D @ rest[i]; p = g.par[i]; L = np.linalg.inv(wd[p] if p in wd else np.broadcast_to(rest[p], (n, 4, 4))) @ wd[i]
            q = np.array([(lambda q: (q.x, q.y, q.z, q.w))(Matrix(m[:3, :3].tolist()).to_quaternion().normalized()) for m in L])
            for f in range(1, n):
                if q[f] @ q[f - 1] < 0: q[f] = -q[f]
            for path, v, kind in (("translation", L[:, :3, 3], "VEC3"), ("rotation", q, "VEC4")): an["samplers"].append({"input": t, "output": put(v, kind), "interpolation": "LINEAR"}); an["channels"].append({"sampler": len(an["samplers"]) - 1, "target": {"node": i, "path": path}})
        j["animations"].append(an)
    out = os.path.join(W, name + ".glb"); save(out, (j, data)); print("PART", out, len(clips), "clips")
