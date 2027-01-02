#!/usr/bin/python3
"""Put rebuilt buildings (stagekit.py) into a pack: mapping entry ("stages" from the clips the model has), out/models/<model>.tyrm and the Army Painter shares.

    flock <pack repo>/out/.install.lock tools/remake/install_staged.py <pack repo> [model ...]

Only final builds without a failed gate. Everything else of a mapping entry stays; EXTRA below sets what has to change with the building. The shares are made with the
functions of tools/pack_paint.py, not by that script, which would rewrite pack/schemes.json. They need Blender: PAINT=0 leaves them out (for a first look in the game: the
old ones, which no longer fit, are removed), PAINT=only makes nothing else."""
import json, os, re, shutil, struct, subprocess, sys
import numpy as np
TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, TOOLS)
import pack_models, pack_paint  # noqa: E402

EXTRA = {"dow4-tau": {"bld_kroot_nest": {"height": 14}}}


def clips(glb):
    b = open(glb, "rb").read(20 + struct.unpack("<I", open(glb, "rb").read(16)[12:])[0])
    return [a["name"] for a in json.loads(b[20:]).get("animations", [])]


STAGES = ("build", "door", "make", "work", "study")


def put(text, model, key, value):
    """One key of a model's entry set in the text of mapping.json: the rest keeps its layout."""
    a = text.index("{", re.search(r'^    "%s": \{' % model, text, re.M).start())
    b, depth = a, 0
    while True:
        depth += {"{": 1, "}": -1}.get(text[b], 0)
        if not depth:
            break
        b += 1
    body, new = text[a:b], f'"{key}": {json.dumps(value)}'
    m = re.search(r'^      "%s": ' % key, body, re.M)
    if m:
        _, end = json.JSONDecoder().raw_decode(body, m.end())
        return text[:a] + body[:m.start()] + "      " + new + body[end:] + text[b:]
    return text[:a] + "{\n      " + new + "," + body[1:] + text[b:]


def main():
    repo = os.path.abspath(sys.argv[1]); name = os.path.basename(repo)
    mp = f"{repo}/pack/mapping.json"; M = json.load(open(mp, encoding="utf-8"))
    todo = sys.argv[2:] or [m for m in M["models"] if m.startswith("bld_")]
    acc = pack_models.accepted(repo) | set(todo)
    with open(f"{repo}/out/remake/accepted.txt", "w") as f:
        f.write("# own buildings; tools/pack_models.py builds these from out/remake/<name>/<name>.glb\n" + "\n".join(sorted(acc)) + "\n")
    ok, text = [], open(mp, encoding="utf-8").read()
    for m in todo:
        glb, why = pack_models.remade(repo, m)
        if not glb:
            print(m, "left out:", why); continue
        c = clips(glb)
        if "build" not in c:
            print(m, "left out: no clip 'build'"); continue
        e = dict(EXTRA.get(name, {}).get(m, {}))
        e["stages"] = {k: k for k in STAGES if k in c}
        e["stages"]["pace"] = [2, 1] if "make" in c else [1, 1]
        idle = next((x for x in ("idle_1", "idle_own") if x in c), None)
        if idle and M["models"][m].get("idle") != [idle]:
            e["idle"] = [idle]
        for k, v in e.items():
            text = put(text, m, k, v)
        ok.append(m)
    json.loads(text)
    with open(mp + ".tmp", "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(mp + ".tmp", mp)
    for m in ok if os.environ.get("PAINT") == "0" else []:
        if os.path.exists(f"{repo}/out/models/{m}.paint"): os.remove(f"{repo}/out/models/{m}.paint")
    if os.environ.get("PAINT") != "only":
        subprocess.run(["/usr/bin/python3", f"{TOOLS}/pack_models.py", repo, *ok, "--force"], check=True)
    if os.environ.get("PAINT") == "0":
        return
    cfg = pack_models.load_jsonc(f"{repo}/pack/paint.json"); sch = pack_models.load_jsonc(f"{repo}/pack/schemes.json")
    first = np.array([sch[0][k] for k in ("primary", "secondary", "trim")], np.float32) / 255
    os.makedirs(f"{repo}/out/paint", exist_ok=True)
    for m in ok:
        tmp = f"{repo}/out/paint/work/{m}"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
        F, S, glow = pack_paint.building(repo, m, pack_models.remade(repo, m)[0], cfg, tmp, first)
        if glow is not None:
            S = S * np.clip(1 - glow.max(-1) * 4, 0, 1)[..., None]                    # what shines keeps its colour
        pack_paint.write(f"{repo}/out/models/{m}.paint", S); pack_paint.sheet(f"{repo}/out/paint/{m}.jpg", F, S, sch)
        print(m, "painted", [f"{(S[..., i] > .1).mean():.0%}" for i in range(3)], flush=True); shutil.rmtree(tmp)


main()
