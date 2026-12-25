#!/usr/bin/env python3
"""How much of a converted model's visible surface is black. Read-only: nothing is converted or written.

    glb_black.py <file.glb | folder of GLBs | pack repo> ... [--json] [--all] [--names] [--allparts] [--dark N]

For every model (a pack repo means <repo>/out/glb/<model>.glb for the models in pack/sources.json, without the
<model>_allparts.glb files, which hold meshes the model does not show) the surface is measured the way the eye
meets it: every triangle of every exported mesh is sampled at seven points through its texture's own wrap mode
and weighs in with its area on the model. So a picture that is black where no triangle looks counts for nothing,
a material that only hidden meshes use is not in the file at all, and a small dark detail stays small.
Black = the brightest of red, green and blue is under --dark (default 4 of 255): what a bake leaves where it wrote
nothing, or wrote a faded mesh. Art that is merely dark (black armour under a dark team colour) sits above that.
Texels a cut-out material does not draw (alpha under its cutoff) are skipped.

A model is FLAGGED when one of these holds (each needs the black surface to be at least 1 % of the model):
    part      whole meshes are black: the meshes of one material that are at least 90 % black
    tile      the surface of a material that lies outside the 0..1 square of its picture is at least 90 % black
              (the bake wrote only the unit square; they sample what is not there through the repeat wrap)
    material  at least 60 % of a material's whole surface is black
One line per model and material that is black: the largest finding in words (the meshes, the share of that
surface that is black, how much of the model it is) and the other rules it met. Each folder ends with "flagged N: <model> <model> ...". --all adds one line per material
(black share, share of triangle corners outside 0..1, the picture's size and mean brightness). --names prints only
the flagged model names, one per line (tools/pack_rebake.sh reads that). --json prints everything as one JSON
object. Exit code 0 whether or not anything is flagged, 2 when a file could not be read.

As a module (tools/ua_convert.py judges what it has just baked with the same code):
    judge(parts, pictures) -> {"area", "materials", "findings"}       parts: [{"mesh", "material", "uv", "area"}]
    measure(path) -> the same for a GLB, plus "model" and "file"
"""
import io
import json
import os
import re
import struct
import sys

import numpy as np

DARK = 4            # of 255: the brightest channel of a texel that still counts as black
PART_BLACK = 0.9    # a mesh this black is a black mesh
MATERIAL_BLACK = 0.6
OF_MODEL = 0.01     # a finding's black surface must be at least this share of the model's surface
UV_EDGE = 0.01      # a triangle corner this far outside 0..1 is outside the picture's own square
# where a triangle is sampled: its middle, half way to each corner, and near the middle of each edge
BARY = np.array([[1 / 3, 1 / 3, 1 / 3],
                 [2 / 3, 1 / 6, 1 / 6], [1 / 6, 2 / 3, 1 / 6], [1 / 6, 1 / 6, 2 / 3],
                 [0.45, 0.45, 0.1], [0.45, 0.1, 0.45], [0.1, 0.45, 0.45]])
REPEAT, CLAMP, MIRROR = 10497, 33071, 33648
_CT = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}
_NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def _wrap(t, mode):
    if mode == CLAMP:
        return np.clip(t, 0.0, 1.0)
    if mode == MIRROR:
        t = np.mod(t, 2.0)
        return np.where(t > 1.0, 2.0 - t, t)
    return np.mod(t, 1.0)


def sample(uv, area, picture, dark=DARK, wrap=(REPEAT, REPEAT), cutoff=None):
    """uv: (n, 3, 2) texture coordinates of n triangles, v counted from the picture's first row; area: (n,) their
    sizes on the model; picture: (height, width, 3 or 4), values 0-255.
    -> per triangle: (area that is drawn, area of it that samples black, area sampled outside the picture's 0..1
    square, area of that which is black).
    cutoff: texels with alpha under it (0-255) are not drawn and count for nothing."""
    uv = np.asarray(uv, dtype=np.float64).reshape(-1, 3, 2)
    area = np.asarray(area, dtype=np.float64).reshape(-1)
    h, w = picture.shape[:2]
    pts = np.einsum("sk,nkc->nsc", BARY, uv)                       # (n, samples, 2)
    x = np.minimum((_wrap(pts[:, :, 0], wrap[0]) * w).astype(np.int64), w - 1)
    y = np.minimum((_wrap(pts[:, :, 1], wrap[1]) * h).astype(np.int64), h - 1)
    px = picture[y, x]
    black = px[:, :, :3].max(axis=2) < dark
    weight = np.repeat((area / len(BARY))[:, None], len(BARY), axis=1)
    if cutoff is not None and picture.shape[2] == 4:
        weight = np.where(px[:, :, 3] >= cutoff, weight, 0.0)
    outside = ((pts < -UV_EDGE) | (pts > 1.0 + UV_EDGE)).any(axis=2)
    return weight.sum(axis=1), (weight * black).sum(axis=1), (weight * outside).sum(axis=1), \
        (weight * (outside & black)).sum(axis=1)


def judge(parts, pictures, dark=DARK):
    """parts: [{"mesh": name, "material": name, "uv": (n, 3, 2) or None, "area": (n,)}], one per mesh and material,
    of the meshes the model shows. pictures: {material: {"picture": array (h, w, 3|4) 0-255 or None,
    "colour": (r, g, b) 0-255 drawn where there is no picture, "wrap": (s, t), "cutoff": alpha or None}}.
    -> {"area": the model's surface, "materials": [per material], "findings": [what is black]}."""
    mats, total = {}, 0.0
    for part in parts:
        info = pictures.get(part["material"]) or {}
        pic = info.get("picture")
        area = np.asarray(part["area"], dtype=np.float64).reshape(-1)
        if pic is None or part.get("uv") is None:
            colour = info.get("colour", (255, 255, 255))
            drawn = area
            black = area if max(colour[:3]) < dark else np.zeros_like(area)
            out = out_black = np.zeros_like(area)
            corners_out = 0.0
        else:
            drawn, black, out, out_black = sample(part["uv"], area, pic, dark, info.get("wrap", (REPEAT, REPEAT)),
                                                  info.get("cutoff"))
            uv = np.asarray(part["uv"], dtype=np.float64).reshape(-1, 2)
            corners_out = float(((uv < -UV_EDGE) | (uv > 1.0 + UV_EDGE)).any(axis=1).mean()) if len(uv) else 0.0
        m = mats.setdefault(part["material"], {"parts": [], "area": 0.0, "black": 0.0, "out": 0.0, "out_black": 0.0,
                                               "corners": [], "picture": pic})
        m["parts"].append((part["mesh"], float(drawn.sum()), float(black.sum())))
        m["area"] += float(drawn.sum())
        m["black"] += float(black.sum())
        m["out"] += float(out.sum())
        m["out_black"] += float(out_black.sum())
        m["corners"].append((corners_out, len(area)))
        total += float(drawn.sum())
    rows, findings = [], []
    floor = OF_MODEL * total
    for name, m in mats.items():
        pic = m["picture"]
        ntri = sum(n for _c, n in m["corners"])
        row = {"material": name, "meshes": sorted({p[0] for p in m["parts"]}), "area": m["area"],
               "black": m["black"] / m["area"] if m["area"] > 0 else 0.0,
               "of_model": m["black"] / total if total > 0 else 0.0,
               "uv_out": sum(c * n for c, n in m["corners"]) / ntri if ntri else 0.0,
               "picture": None if pic is None else {
                   "size": [int(pic.shape[1]), int(pic.shape[0])], "mean": round(float(pic[:, :, :3].mean()), 1),
                   "black": round(float((pic[:, :, :3].max(axis=2) < dark).mean()), 4)}}
        rows.append(row)
        if total <= 0:
            continue
        dark_parts = [p for p in m["parts"] if p[1] > 0 and p[2] >= PART_BLACK * p[1]]
        if dark_parts and sum(p[2] for p in dark_parts) >= floor:
            findings.append({"rule": "part", "material": name, "meshes": sorted({p[0] for p in dark_parts}),
                             "black": sum(p[2] for p in dark_parts) / sum(p[1] for p in dark_parts),
                             "of_model": sum(p[2] for p in dark_parts) / total})
        if m["out"] > 0 and m["out_black"] >= PART_BLACK * m["out"] and m["out_black"] >= floor:
            findings.append({"rule": "tile", "material": name, "meshes": row["meshes"],
                             "black": m["out_black"] / m["out"], "of_model": m["out_black"] / total})
        if m["area"] > 0 and m["black"] >= MATERIAL_BLACK * m["area"] and m["black"] >= floor:
            findings.append({"rule": "material", "material": name, "meshes": row["meshes"],
                             "black": row["black"], "of_model": row["of_model"]})
    rows.sort(key=lambda r: -r["of_model"])
    findings.sort(key=lambda f: -f["of_model"])
    return {"area": total, "materials": rows, "findings": findings}


def describe(finding):
    """One finding in words (the converter's warning and this tool's lines say the same)."""
    what = {"part": "whole meshes black", "tile": "black outside the picture's 0..1 square",
            "material": "mostly black"}[finding["rule"]]
    meshes = finding["meshes"]
    shown = ", ".join(meshes[:6]) + (f" and {len(meshes) - 6} more" if len(meshes) > 6 else "")
    return "%s: %.0f %% black, %.1f %% of the model (%s)" % (what, finding["black"] * 100, finding["of_model"] * 100, shown)


# ---------------------------------------------------------------- GLB reading
def read_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] != b"glTF":
        raise ValueError(f"{path}: not a GLB file")
    off, js, binc = 12, None, b""
    while off + 8 <= len(data):
        clen, ctype = struct.unpack_from("<I4s", data, off)
        body = data[off + 8: off + 8 + clen]
        if ctype == b"JSON":
            js = json.loads(body)
        elif ctype == b"BIN\0":
            binc = body
        off += 8 + clen
    if js is None:
        raise ValueError(f"{path}: no JSON chunk")
    return js, binc


def accessor(js, binc, i):
    a = js["accessors"][i]
    n = _NC[a["type"]]
    dt = np.dtype("<" + _CT[a["componentType"]])
    if "bufferView" not in a:
        return np.zeros((a["count"], n), dtype=dt)
    bv = js["bufferViews"][a["bufferView"]]
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride") or dt.itemsize * n
    if stride == dt.itemsize * n:
        arr = np.frombuffer(binc, dt, a["count"] * n, start).reshape(a["count"], n)
    else:
        raw = np.frombuffer(binc, np.uint8, (a["count"] - 1) * stride + dt.itemsize * n, start)
        idx = np.arange(a["count"])[:, None] * stride + np.arange(dt.itemsize * n)[None, :]
        arr = raw[idx].copy().view(dt).reshape(a["count"], n)
    if a.get("normalized") and dt.kind in "ui":
        arr = arr.astype(np.float64) / np.iinfo(dt).max
    return arr


def _picture(js, binc, index, cache):
    if index not in cache:
        from PIL import Image
        im = js["images"][index]
        if "bufferView" not in im:
            cache[index] = None
        else:
            bv = js["bufferViews"][im["bufferView"]]
            raw = binc[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
            cache[index] = np.asarray(Image.open(io.BytesIO(raw)).convert("RGBA"))
    return cache[index]


def _node_scales(js):
    """World scale per node, so a part drawn larger weighs in larger (rotation does not change an area)."""
    nodes = js.get("nodes", [])
    parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}

    def own(n):
        if "matrix" in n:
            m = np.array(n["matrix"], dtype=np.float64).reshape(4, 4).T[:3, :3]
            return float(np.abs(np.linalg.det(m)) ** (1 / 3))
        s = n.get("scale", [1, 1, 1])
        return float(abs(s[0] * s[1] * s[2]) ** (1 / 3))

    scale = []
    for i in range(len(nodes)):
        s, j, seen = 1.0, i, 0
        while j is not None and seen < 64:
            s *= own(nodes[j])
            j = parent.get(j)
            seen += 1
        scale.append(s)
    return scale


def measure(path, dark=DARK):
    """judge() for the meshes of a GLB file."""
    js, binc = read_glb(path)
    scales = _node_scales(js)
    cache, parts, pictures = {}, [], {}
    for ni, node in enumerate(js.get("nodes", [])):
        if "mesh" not in node:
            continue
        mesh = js["meshes"][node["mesh"]]
        for prim in mesh.get("primitives", []):
            if prim.get("mode", 4) != 4 or "POSITION" not in prim["attributes"]:
                continue
            pos = accessor(js, binc, prim["attributes"]["POSITION"]).astype(np.float64)
            idx = accessor(js, binc, prim["indices"]).ravel().astype(np.int64) if "indices" in prim \
                else np.arange(len(pos))
            tri = idx[: len(idx) // 3 * 3].reshape(-1, 3)
            if not len(tri):
                continue
            p = pos[tri]
            area = 0.5 * np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) * scales[ni] ** 2
            mi = prim.get("material")
            mat = js["materials"][mi] if mi is not None else {}
            # two materials of one name (Blender allows it after a rename) stay two rows
            key = mat.get("name", "-") if mi is None or [m.get("name") for m in js["materials"]].count(mat.get("name")) < 2 \
                else "%s #%d" % (mat.get("name"), mi)
            pbr = mat.get("pbrMetallicRoughness", {})
            tex = pbr.get("baseColorTexture")
            uv = None
            if key not in pictures:
                factor = pbr.get("baseColorFactor", [1, 1, 1, 1])
                info = {"picture": None, "colour": tuple(int(round(c * 255)) for c in factor[:3])}
                if tex is not None:
                    t = js["textures"][tex["index"]]
                    pic = _picture(js, binc, t["source"], cache) if "source" in t else None
                    if pic is not None:
                        if min(factor[:3]) < 0.999:
                            pic = np.concatenate([(pic[:, :, :3] * np.array(factor[:3])[None, None, :]).astype(np.uint8),
                                                  pic[:, :, 3:]], axis=2)
                        s = js.get("samplers", [{}])[t["sampler"]] if "sampler" in t else {}
                        info.update(picture=pic, wrap=(s.get("wrapS", REPEAT), s.get("wrapT", REPEAT)))
                        if mat.get("alphaMode") == "MASK":
                            info["cutoff"] = mat.get("alphaCutoff", 0.5) * 255
                        elif mat.get("alphaMode") == "BLEND":
                            info["cutoff"] = 1
                pictures[key] = info
            if tex is not None and pictures[key]["picture"] is not None:
                attr = "TEXCOORD_%d" % tex.get("texCoord", 0)
                if attr in prim["attributes"]:
                    uv = accessor(js, binc, prim["attributes"][attr]).astype(np.float64)[tri]
            parts.append({"mesh": node.get("name") or mesh.get("name") or "?", "material": key, "uv": uv, "area": area})
    out = judge(parts, pictures, dark)
    name = os.path.basename(path)
    out.update(model=name[:-4] if name.lower().endswith(".glb") else name, file=path)
    return out


def pack_models(repo):
    """The model names of a pack's sources.json, None when the folder is not a pack repo."""
    path = os.path.join(repo, "pack", "sources.json")
    if not os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return set(json.loads(re.sub(r"^\s*//.*$", "", f.read(), flags=re.M)).get("models", {}))
    except (OSError, ValueError):
        return None


def glbs_of(arg, allparts=False):
    """The GLB files an argument stands for: (label, [files], [GLBs left out because sources.json dropped them])."""
    if os.path.isfile(arg):
        return os.path.dirname(arg) or ".", [arg], []
    folder = os.path.join(arg, "out", "glb") if os.path.isdir(os.path.join(arg, "out", "glb")) else arg
    files = sorted(os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(".glb"))
    if not allparts:
        files = [f for f in files if not f[:-4].endswith("_allparts")]
    known, dropped = pack_models(arg), []
    if known is not None:
        def model(f):
            n = os.path.basename(f)[:-4]
            return n[:-len("_allparts")] if n.endswith("_allparts") else n
        dropped = [model(f) for f in files if model(f) not in known]
        files = [f for f in files if model(f) in known]
    return arg.rstrip("/"), files, dropped


def main():
    argv = sys.argv[1:]
    dark = DARK
    if "--dark" in argv:
        i = argv.index("--dark")
        dark = float(argv[i + 1])
        del argv[i:i + 2]
    flags = {a for a in argv if a.startswith("--")}
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    report, bad = {}, 0
    for arg in args:
        if not os.path.exists(arg):
            print(f"no such file or folder: {arg}", file=sys.stderr)
            bad += 1
            continue
        label, files, dropped = glbs_of(arg, "--allparts" in flags)
        models, gone = report.setdefault(label, ([], []))
        gone += dropped
        for f in files:
            try:
                models.append(measure(f, dark))
            except (ValueError, KeyError, IndexError, OSError) as e:
                print(f"unreadable {f}: {e}", file=sys.stderr)
                bad += 1
    if "--json" in flags:
        def plain(m):
            return {k: v for k, v in m.items()}
        print(json.dumps({k: {"flagged": [m["model"] for m in v if m["findings"]], "not_in_sources": d,
                              "models": [plain(m) for m in v]} for k, (v, d) in report.items()}, indent=1))
        return 2 if bad else 0
    for label, (models, dropped) in report.items():
        hit = [m["model"] for m in models if m["findings"]]
        if "--names" in flags:
            if hit:
                print("\n".join(hit))
            continue
        for m in models:
            seen = {}
            for f in m["findings"]:  # one line per material: its largest finding, and which rules it met
                seen.setdefault(f["material"], [f, []])[1].append(f["rule"])
            for name, (f, rules) in seen.items():
                print("BLACK %-24s %-34s %s%s" % (m["model"][:24], name[:34], describe(f),
                                                  "" if len(rules) == 1 else " [also: %s]" % ", ".join(rules[1:])))
            if "--all" in flags:
                for r in m["materials"]:
                    pic = r["picture"]
                    print("      %-24s %-34s black %5.1f %% of its surface, %5.1f %% of the model, uv-out %3.0f %%, %s"
                          % (m["model"][:24], r["material"][:34], r["black"] * 100, r["of_model"] * 100,
                             r["uv_out"] * 100, "no picture" if pic is None else "picture %dx%d mean %.0f, %.0f %% black"
                             % (pic["size"][0], pic["size"][1], pic["mean"], pic["black"] * 100)))
        if dropped:
            print(f"{label}: left out, no longer in pack/sources.json: {' '.join(sorted(set(dropped)))}")
        print(f"{label}: {len(models)} models, flagged {len(hit)}: {' '.join(hit) if hit else '-'}")
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
