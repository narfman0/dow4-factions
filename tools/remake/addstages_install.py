#!/usr/bin/python3
"""Puts the buildings made with addstages.sh into their pack: model, army colours, the "stages" of pack/mapping.json and the "work" list of pack/effects.json.

    tools/remake/addstages_install.py <pack repo> [model ...]          env NOMODEL=1: the two tables only

<repo>/art/buildings/fx.py names them: B = {model: {"ids": [...], "stages": {...}, "work": [...], "small": True}}. The height is measured. Places in "work" are metres of the finished building as addstages.py counts them, (x to the right seen from behind, y with the front at -y, z above the ground); here they are
turned into the plugin's. What a stage clip does not move is taken out of it (docs/building-doors.md)."""
import gzip
import json
import os
import re
import runpy
import struct
import subprocess
import sys

import numpy as np

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)
sys.path.insert(0, os.path.join(TOOLS, "remake"))
import addstages_light  # noqa: E402
import pack_models  # noqa: E402
import pack_paint  # noqa: E402

OVER = ("build", "door", "make", "work", "study")
SPARKS = "1590c8aaef1cd134dbca0e3c184d8d79"


def read(path):
    b = open(path, "rb").read()
    n, = struct.unpack_from("<I", b, 12)
    return b, json.loads(b[20:20 + n]), b[20 + n:]


def only_own(path):
    """Takes the joints a stage clip leaves alone out of it; names the clips by their plain names."""
    b, g, rest = read(path)

    def values(a, c):
        x = g["accessors"][a["samplers"][c["sampler"]]["output"]]
        v, w = g["bufferViews"][x["bufferView"]], {"VEC3": 3, "VEC4": 4}[x["type"]]
        return np.frombuffer(rest, "<f4", x["count"] * w, 8 + v.get("byteOffset", 0) + x.get("byteOffset", 0)).reshape(-1, w)
    # where every joint stands in the finished building, from the skin (a node's own numbers are those of whatever pose was on when it was written)
    world, up = {}, {c: i for i, n in enumerate(g["nodes"]) for c in n.get("children", [])}
    for k in g.get("skins", []):
        x = g["accessors"][k["inverseBindMatrices"]]
        v = g["bufferViews"][x["bufferView"]]
        M = np.frombuffer(rest, "<f4", x["count"] * 16, 8 + v.get("byteOffset", 0) + x.get("byteOffset", 0)).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
        world.update(zip(k["joints"], np.linalg.inv(M)))

    def changes(a, c):
        q, n, what = values(a, c), c["target"]["node"], c["target"]["path"]
        if float(np.ptp(q, 0).max()) > 1e-4:
            return True
        if n not in world:
            return False
        L = np.linalg.inv(world.get(up.get(n), np.eye(4))) @ world[n]
        if what == "translation":
            return float(np.abs(q[0] - L[:3, 3]).max()) > 1e-3
        if what == "scale":
            return float(np.abs(q[0] - np.linalg.norm(L[:3, :3], axis=0)).max()) > 1e-3
        x, y, z, w = q[0]
        R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        return float(np.abs(R - L[:3, :3] / np.linalg.norm(L[:3, :3], axis=0)).max()) > 2e-3
    for a in list(g.get("animations", [])):
        if a["name"].split("_")[0] in OVER:
            own = {c["target"]["node"] for c in a["channels"] if changes(a, c)}
            a["channels"] = [c for c in a["channels"] if c["target"]["node"] in own]
            if not own:
                g["animations"].remove(a)
    j = json.dumps(g, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    with open(path + ".tmp", "wb") as f:
        f.write(b[:8] + struct.pack("<II", 20 + len(j) + len(rest), len(j)) + b"JSON" + j + rest)
    os.replace(path + ".tmp", path)
    return {a["name"]: len({c["target"]["node"] for c in a["channels"]}) for a in g.get("animations", [])}


def tall(path):
    """The height a .tyrm gives itself: that of the finished, idle building, without scaffold and masts."""
    b, o = gzip.open(path).read(), 8

    def u(f):
        nonlocal o
        v = struct.unpack_from("<" + f, b, o)
        o += struct.calcsize("<" + f)
        return v

    def name():
        nonlocal o
        n, = u("H")
        o += n
    n, = u("I")
    for _ in range(n):
        name(); u("i10f")
    k = n
    for _ in range(u("I")[0]):
        name(); s, = u("I"); o += s
    n, = u("I")
    o += (12 + 12 + 8 + 8 + 16) * n + 64 * k
    for _ in range(u("I")[0]):
        _, c = u("iI"); o += 4 * c
    q = u("6f")
    return q[4] - q[1]


def entry(text, model, line):
    """The model's entry in mapping.json as text, so that the file keeps its layout and notes."""
    m = re.search(r'"%s": *\{' % re.escape(model), text[text.index('"models"'):])
    i = text.index('"models"') + m.end() - 1
    d, k = 0, i
    while True:
        d += {"{": 1, "}": -1}.get(text[k], 0)
        k += 1
        if not d:
            break
    old = json.loads(text[i:k])
    ind = re.search(r"\n( *)\"%s\": *\{" % re.escape(model), text).group(1)
    new = json.dumps({**old, **line}, indent=2, ensure_ascii=False).replace("\n", "\n" + ind)
    new = re.sub(r"\[\s+([^\[\]{}]*?)\s+\]", lambda q: "[" + re.sub(r"\s*\n\s*", " ", q.group(1)) + "]", new)
    return text[:i] + new + text[k:]


def main():
    repo = os.path.realpath(sys.argv[1])
    B = runpy.run_path(f"{repo}/art/buildings/fx.py")["B"]
    names = sys.argv[2:] or list(B)
    mp, fp = f"{repo}/pack/mapping.json", f"{repo}/pack/effects.json"
    text = open(mp, encoding="utf-8").read()
    fx = json.loads(re.sub(r"^\s*//.*$", "", open(fp, encoding="utf-8").read(), flags=re.M))
    made = {}
    if not os.environ.get("NOMODEL"):
        for m in names:
            print(m, "masonry", addstages_light.light(f"{repo}/out/remake/{m}/{m}.glb"), flush=True)      # (some minutes each; several at once: addstages_light.py first)
            made[m] = only_own(f"{repo}/out/remake/{m}/{m}.glb")
            print(m, "joints", made[m], flush=True)
            idle = [n for n in made[m] if n.startswith(("idle", "main_idle"))]
            st = {k: k for k in OVER if k in made[m]}
            text = entry(text, m, {"stages": {**st, **B[m].get("stages", {})}, **({"idle": idle} if idle else {})})
        json.loads(re.sub(r"^\s*//.*$", "", text, flags=re.M))
        open(mp, "w", encoding="utf-8").write(text)             # (pack_models.py keeps the clips the mapping names)
        subprocess.run(["/usr/bin/python3", f"{TOOLS}/pack_models.py", repo, *names, "--force"], check=True)
        if not os.environ.get("NOPAINT"):
            cfg, sch = pack_models.load_jsonc(f"{repo}/pack/paint.json"), pack_models.load_jsonc(f"{repo}/pack/schemes.json")
            sch = sch["schemes"] if isinstance(sch, dict) else sch
            first, jobs = np.array([sch[0][k] for k in ("primary", "secondary", "trim")], np.float32) / 255, []
            one = pack_paint.run
            for now in (False, True):                           # all zones in one Blender, then the pictures
                pack_paint.run = (lambda *a, **k: None) if now else (lambda cmd, log, **k: jobs.extend([cmd[3], *cmd[-3:]]))
                for m in names:
                    tmp = f"{repo}/out/paint/work/{m}"
                    os.makedirs(tmp, exist_ok=True)
                    if not now and os.path.exists(f"{tmp}/zones.png"):
                        os.remove(f"{tmp}/zones.png")
                    try:
                        F, S, glow = pack_paint.building(repo, m, f"{repo}/out/remake/{m}/{m}.glb", cfg, tmp, first)
                    except RuntimeError:
                        if now:
                            raise
                        continue
                    if glow is not None:
                        S = S * np.clip(1 - glow.max(-1) * 4, 0, 1)[..., None]      # what shines keeps its colour
                    pack_paint.write(f"{repo}/out/models/{m}.paint", S)
                    pack_paint.sheet(f"{repo}/out/paint/{m}.jpg", F, S, sch)
                    print(m, "painted", [f"{(S[..., i] > .1).mean():.0%}" for i in range(3)], flush=True)
                if not now:
                    one([pack_paint.BLENDER, "-b", "--factory-startup", "--python", f"{TOOLS}/remake/zones_batch.py", "--", *jobs], f"{repo}/out/paint/work/zones.log",
                        env={"HOME": os.environ["HOME"], "PATH": "/usr/bin:/bin"})
    work, sparks = [], {False: [], True: []}
    for m in B:
        d = B[m]
        like, scale = f"{repo}/out/models/{m}.tyrm", f"{repo}/out/remake/{m}/staged.json"
        if not os.path.exists(scale):
            print(m, "is not built with addstages.sh yet: left out")
            continue
        h = round(json.load(open(scale))["scale"] * tall(like), 2)
        if m in names:
            text = entry(text, m, {"height": h})
            print(m, h, "m high", flush=True)
        sparks[bool(d.get("small"))] += d["ids"]
        for w in d.get("work", []):
            work.append({"for": d["ids"], **w, "at": [[round(-x, 2), round(z / h, 4), round(-y, 2)] for x, y, z in w["at"]]})
    work = [{"for": i, "when": "build", "at": "set", "count": 2 if k else 3, "effect": SPARKS, "form": "light=0", "size": 1 if k else 1.6} for k, i in sparks.items() if i] + work
    json.loads(re.sub(r"^\s*//.*$", "", text, flags=re.M))
    open(mp, "w", encoding="utf-8").write(text)
    src = open(fp, encoding="utf-8").read()
    body = '"work": [\n' + ",\n".join("    " + json.dumps(w) for w in work) + "\n  ]"
    if re.search(r'"work": *\[', src):
        i = re.search(r'"work": *\[', src).start()
        d, k = 0, src.index("[", i)
        while True:
            d += {"[": 1, "]": -1}.get(src[k], 0)
            k += 1
            if not d:
                break
        src = src[:i] + body + src[k:]
    else:
        i = src.rstrip().rindex("}")
        src = src[:i].rstrip() + ",\n  " + body + "\n}\n"
    json.loads(re.sub(r"^\s*//.*$", "", src, flags=re.M))
    open(fp, "w", encoding="utf-8").write(src)


if __name__ == "__main__":
    main()
