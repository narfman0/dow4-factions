#!/usr/bin/env python3
"""The same figure with other gear: a model of the pack made out of two converted ones, without a source model of its own.

    pack_graft.py <pack repo> [--force] [model ...]
    pack_graft.py <pack repo> --names model ...            the models named and those made out of them, one a line (tools/pack_convert.sh)

An entry of pack/sources.json with "graft" has no "source" and no line in pack/art.tsv:

    "berzerker_jump": {"graft": {"on": "berzerker",                  the figure, a model of this pack (out/glb/<on>.glb)
                                 "drop": ["backpack_1"],              meshes of it that go
                                 "cut": {"korn_body": -0.3},          of this mesh go the separate pieces that lie wholly behind z (the model's metres,
                                                                      forward is +z): a backpack the source has in one mesh with the body
                                 "from": "raptor",                    the lender, another model of this pack
                                 "parts": ["chaos_jump_pack"],        its meshes that are put on, with their own pictures
                                 "clips": ["fly_launch", ...]},       its animations that are lent; the figure keeps all of its own
                       "donor": [...], "mapping": {...}}              as for every other model

Parts and clips are joined by the names of the bones, so both models have to come from one skeleton family. A part is moved where the two
skeletons hold a bone in different places. A bone the lender lacks (the figure's own weapon) keeps during a lent clip the place on its parent that it
has at the start of the figure's first idle clip.
Runs between the conversion and the surface step (tools/pack_convert.sh). tools/pack_paint.py grafts its two measuring conversions the same way.
Writes out/glb/<model>.glb and the record <model>.graft; done again when one of the two models or the entry changed.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from remake_colours import jsonc, read_glb, write_glb  # noqa: E402

GRAFT_VERSION = 1
TYPES = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def grafts(repo):
    """{model: its "graft" entry} of a pack."""
    path = os.path.join(repo, "pack", "sources.json")
    return {n: s["graft"] for n, s in jsonc(path).get("models", {}).items() if "graft" in s} if os.path.exists(path) else {}


class Model:
    def __init__(self, path):
        self.path = path
        self.j, blob = read_glb(path)
        self.b = bytes(blob)

    def array(self, i):
        a = self.j["accessors"][i]
        v, t, n = self.j["bufferViews"][a["bufferView"]], np.dtype(TYPES[a["componentType"]]), WIDTH[a["type"]]
        at, step = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride") or n * t.itemsize
        raw = np.frombuffer(self.b, np.uint8, (a["count"] - 1) * step + n * t.itemsize, at)
        rows = np.lib.stride_tricks.as_strided(raw, (a["count"], n * t.itemsize), (step, 1))
        return np.ascontiguousarray(rows).view(t).reshape(a["count"], n)

    def mesh_node(self, name):
        hit = [n for n in self.j["nodes"] if "mesh" in n and n.get("name") == name]
        if not hit:
            sys.exit(f"{self.path} has no mesh {name}: " + ", ".join(sorted(n["name"] for n in self.j["nodes"] if "mesh" in n)))
        return hit[0]

    def binds(self, skin):
        """{bone: (number in the skin, its inverse bind matrix)}"""
        s = self.j["skins"][skin]
        m = self.array(s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(np.float64)
        return {self.j["nodes"][k]["name"]: (i, m[i]) for i, k in enumerate(s["joints"])}


class Out:
    """A GLB put together from pieces of others."""

    def __init__(self):
        self.j, self.b, self.have = {"bufferViews": [], "accessors": []}, bytearray(), {}

    def view(self, raw, **more):
        self.b += b"\0" * (-len(self.b) % 4)
        self.j["bufferViews"].append(dict({"buffer": 0, "byteOffset": len(self.b), "byteLength": len(raw)}, **more))
        self.b += raw
        return len(self.j["bufferViews"]) - 1

    def accessor(self, m, i, new=None):
        """Accessor i of model m, or `new` with its type in its place."""
        key = (id(m), i)
        if new is None and key in self.have:
            return self.have[key]
        a = {k: v for k, v in m.j["accessors"][i].items() if k not in ("bufferView", "byteOffset")}
        x = m.array(i) if new is None else new
        if new is not None:
            a["count"] = len(x)
            if "min" in a:
                a["min"], a["max"] = x.min(0).tolist(), x.max(0).tolist()
        target = m.j["bufferViews"][m.j["accessors"][i]["bufferView"]].get("target")
        a["bufferView"] = self.view(x.astype(TYPES[a["componentType"]]).tobytes(), **({"target": target} if target else {}))
        self.j["accessors"].append(a)
        if new is None:
            self.have[key] = len(self.j["accessors"]) - 1
        return len(self.j["accessors"]) - 1

    def item(self, m, kind, i):
        """Material, texture, sampler or image i of model m with everything it names."""
        key = (id(m), kind, i)
        if key in self.have:
            return self.have[key]
        x = json.loads(json.dumps(m.j[kind][i]))
        if kind == "images":
            v = m.j["bufferViews"][x["bufferView"]]
            x["bufferView"] = self.view(m.b[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])
        elif kind == "textures":
            x["source"] = self.item(m, "images", x["source"])
            if "sampler" in x:
                x["sampler"] = self.item(m, "samplers", x["sampler"])
        elif kind == "materials":
            def refs(o):
                for v in o.values() if isinstance(o, dict) else o if isinstance(o, list) else ():
                    if isinstance(v, dict) and isinstance(v.get("index"), int):
                        v["index"] = self.item(m, "textures", v["index"])
                    refs(v)
            refs(x)
        self.j.setdefault(kind, []).append(x)
        self.have[key] = len(self.j[kind]) - 1
        return self.have[key]


def pieces(pos, tri):
    """The number of the separate piece each triangle belongs to; corners in one place count as joined."""
    _, at = np.unique(np.round(pos, 4), axis=0, return_inverse=True)
    t = at.ravel()[tri]
    label = np.arange(t.max() + 1)
    while True:
        low = label[t].min(1)
        new = label.copy()
        np.minimum.at(new, t.ravel(), np.repeat(low, 3))
        new = new[new]
        if (new == label).all():
            return label[t[:, 0]]
        label = new


def graft(base, lender, g, dst):
    """base, lender: GLB files; g: the "graft" entry. Writes dst, returns what was done in words."""
    a, d, o, said = Model(base), Model(lender), Out(), []
    o.j["asset"], nodes = a.j["asset"], json.loads(json.dumps(a.j["nodes"]))
    for k in ("scene", "scenes", "extensionsUsed", "extensionsRequired"):
        if k in a.j:
            o.j[k] = json.loads(json.dumps(a.j[k]))
    drop, cut = set(g.get("drop", [])), g.get("cut", {})
    for n in list(drop) + list(cut):
        a.mesh_node(n)

    def primitive(m, p, joints=None, move=None, keep=None):
        q = {k: v for k, v in p.items() if k not in ("attributes", "indices", "material", "targets")}
        q["attributes"] = {}
        for k, i in p["attributes"].items():
            x = None
            if k == "JOINTS_0" and joints is not None:
                x = joints[m.array(i)]
            elif k == "POSITION" and move is not None:
                x = move(m.array(i).astype(np.float64), 1)
            elif k == "NORMAL" and move is not None:
                x = move(m.array(i).astype(np.float64), 0)
                x /= np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9)
            q["attributes"][k] = o.accessor(m, i, x)
        q["indices"] = o.accessor(m, p["indices"], keep)
        if "material" in p:
            q["material"] = o.item(m, "materials", p["material"])
        return q

    o.j["meshes"] = []
    for n in nodes:
        if "mesh" not in n:
            continue
        mesh, prims = a.j["meshes"][n["mesh"]], []
        if n["name"] in drop:
            continue
        for p in mesh["primitives"]:
            keep = None
            if n["name"] in cut:
                pos, tri = a.array(p["attributes"]["POSITION"]), a.array(p["indices"]).reshape(-1, 3).astype(np.int64)
                part = pieces(pos, tri)
                front = np.full(part.max() + 1, -np.inf)
                np.maximum.at(front, part, pos[tri][..., 2].max(1))
                stays = front[part] >= cut[n["name"]]
                said.append(f"{int((~stays).sum())} triangles cut from {n['name']}")
                if stays.all():
                    sys.exit(f"{dst}: nothing of {n['name']} lies behind {cut[n['name']]}")
                keep = tri[stays].reshape(-1, 1)
            prims.append(primitive(a, p, keep=keep))
        o.j["meshes"].append(dict(mesh, primitives=prims))
        n["_mesh"] = len(o.j["meshes"]) - 1

    first = next(n for n in nodes if "mesh" in n)
    root = next((i for i, n in enumerate(nodes) if nodes.index(first) in n.get("children", [])), None)
    mine = a.binds(first["skin"])
    for name in g.get("parts", []):
        n = d.mesh_node(name)
        bones = d.binds(n["skin"])
        mesh, prims, worst = d.j["meshes"][n["mesh"]], [], 0.
        for p in mesh["primitives"]:
            J, W = d.array(p["attributes"]["JOINTS_0"]), d.array(p["attributes"]["WEIGHTS_0"]).astype(np.float64)
            J, used = J.astype(np.int64), {int(x) for x in np.unique(J[W > 0])}
            joints, shift = np.zeros(len(bones), np.int64), np.tile(np.eye(4), (len(bones), 1, 1))
            for bone, (i, inv) in bones.items():
                if i not in used:
                    continue
                if bone not in mine:
                    sys.exit(f"{dst}: {name} hangs on {bone}, which {base} does not have")
                joints[i] = mine[bone][0]
                shift[i] = np.linalg.inv(mine[bone][1]) @ inv
            w = W / np.maximum(W.sum(1, keepdims=True), 1e-9)

            def move(x, one):
                y = np.concatenate([x, np.full((len(x), 1), float(one))], 1)
                return np.einsum("vk,vkij,vj->vi", w, shift[J], y)[:, :3]
            pos = d.array(p["attributes"]["POSITION"]).astype(np.float64)
            worst = max(worst, float(np.linalg.norm(move(pos, 1) - pos, axis=1).max()))
            prims.append(primitive(d, p, joints, move if worst > 1e-5 else None))
        o.j["meshes"].append(dict(mesh, primitives=prims))
        nodes.append({"name": name, "skin": first["skin"], "_mesh": len(o.j["meshes"]) - 1})
        if root is None:
            o.j["scenes"][o.j.get("scene", 0)]["nodes"].append(len(nodes) - 1)
        else:
            nodes[root]["children"].append(len(nodes) - 1)
        said.append(f"{name} put on, moved by {worst:.3f}")

    o.j["skins"] = [dict(s, inverseBindMatrices=o.accessor(a, s["inverseBindMatrices"])) for s in a.j["skins"]]
    bone = {n.get("name"): i for i, n in enumerate(nodes) if "_mesh" not in n and "mesh" not in n}
    o.j["animations"], lent = [], set(g.get("clips", []))
    lost = lent - {x["name"] for x in d.j.get("animations", [])}
    if lost:
        sys.exit(f"{lender} has no clips {sorted(lost)}")
    idle = next((x for x in a.j.get("animations", []) if "idle" in x["name"].lower()), None)
    rest = [(bone[a.j["nodes"][c["target"]["node"]]["name"]], c["target"]["path"], idle["samplers"][c["sampler"]]) for c in idle["channels"]] if idle else []
    for m, x in [(a, x) for x in a.j.get("animations", []) if x["name"] not in lent] + [(d, x) for x in d.j["animations"] if x["name"] in lent]:
        sam, chan = [], []
        for c in x["channels"]:
            to = bone.get(m.j["nodes"][c["target"]["node"]].get("name"))
            if to is None:
                continue
            s = x["samplers"][c["sampler"]]
            sam.append(dict(s, input=o.accessor(m, s["input"]), output=o.accessor(m, s["output"])))
            chan.append({"sampler": len(sam) - 1, "target": dict(c["target"], node=to)})
        if m is d:
            keyed = {(c["target"]["node"], c["target"]["path"]) for c in chan}
            held = [(to, path, s) for to, path, s in rest if (to, path) not in keyed]
            for to, path, s in held:
                v = o.accessor(a, s["output"], a.array(s["output"])[[0]])
                t = o.accessor(a, s["input"], np.zeros((1, 1), np.float32))
                sam.append({"input": t, "output": v, "interpolation": "STEP"})
                chan.append({"sampler": len(sam) - 1, "target": {"node": to, "path": path}})
        o.j["animations"].append({"name": x["name"], "samplers": sam, "channels": chan})
    if lent:
        still = sorted({nodes[to]["name"] for to, *_ in held})
        said.append(f"{len(lent)} clips lent, {len(still)} bones held as at rest in them" + (f" ({', '.join(still[:8])}{', ...' if len(still) > 8 else ''})" if still else ""))

    # the nodes of dropped meshes stay as empty ones: numbers in skins, scenes and channels hold
    for n in nodes:
        if "mesh" in n or "_mesh" in n:
            n.pop("mesh", None)
            if "_mesh" in n:
                n["mesh"] = n.pop("_mesh")
            else:
                n.pop("skin", None)
                n["name"] += "_off"
    o.j["nodes"] = nodes
    o.j["buffers"] = [{"byteLength": len(o.b) + (-len(o.b) % 4)}]
    write_glb(dst, o.j, bytes(o.b))
    return "; ".join(said)


def main():
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not args:
        sys.exit(__doc__)
    repo, only = os.path.abspath(os.path.expanduser(args[0])), set(args[1:])
    if "--names" in sys.argv:
        print("\n".join(args[1:] + [n for n, g in grafts(repo).items() if n not in only and only & {g["on"], g["from"]}]))
        return
    force, glb = "--force" in sys.argv or os.environ.get("FORCE") == "1", os.path.join(repo, "out", "glb")
    done = fresh = 0
    for name, g in grafts(repo).items():
        if only and not only & {name, g["on"], g["from"]}:
            continue
        src = [os.path.join(glb, x + ".glb") for x in (g["on"], g["from"])]
        gone = [p for p in src if not os.path.exists(p)]
        if gone:
            sys.exit(f"{name}: {', '.join(gone)} is not converted yet")
        dst, stamp = os.path.join(glb, name + ".glb"), os.path.join(glb, name + ".graft")
        want = json.dumps({"version": GRAFT_VERSION, "graft": g, "of": [[os.stat(p).st_size, os.stat(p).st_mtime_ns] for p in src]}, sort_keys=True)
        if not force and os.path.exists(dst) and os.path.exists(stamp) and open(stamp).read() == want:
            fresh += 1
            continue
        said = graft(*src, g, dst)
        open(stamp, "w").write(want)
        print(f"ok   {name}: {g['on']} with {g['from']}'s gear: {said}", flush=True)
        done += 1
    print(f"grafted {done}, up to date {fresh}")


if __name__ == "__main__":
    main()
