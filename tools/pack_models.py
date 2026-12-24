#!/usr/bin/env python3
"""Build a pack's runtime models from GLBs you converted yourself.

    pack_models.py <pack repo> [model ...]

Reads <repo>/pack/mapping.json "models" (name -> {source, file, idle, move, melee, fire, die, ...}) and writes
<repo>/out/models/<file or name>.tyrm from <repo>/out/glb/<source or name>.glb, keeping only the clips the
mapping names (the runtime format stores every frame of every clip, so unused clips are dropped).
A model whose GLB is missing is reported and skipped: the pack still loads, that unit just keeps its donor look.

Run with a python that has numpy + Pillow (tools/glb2tyrm.py needs them).
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP_KEYS = ("idle", "move", "melee", "fire", "die")


def load_jsonc(path):
    txt = re.sub(r"^\s*//.*$", "", open(path).read(), flags=re.M)
    return json.loads(txt)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    repo = os.path.abspath(os.path.expanduser(sys.argv[1]))
    only = set(sys.argv[2:])
    models = load_jsonc(os.path.join(repo, "pack", "mapping.json")).get("models", {})
    out = os.path.join(repo, "out", "models")
    os.makedirs(out, exist_ok=True)
    built, missing, failed = 0, [], []
    for name, spec in models.items():
        if only and name not in only:
            continue
        clips = []
        for k in CLIP_KEYS:
            for c in spec.get(k, []):
                if c not in clips:
                    clips.append(c)
        src = os.path.join(repo, "out", "glb", spec.get("source", name) + ".glb")
        dst = os.path.join(out, spec.get("file", name + ".tyrm"))
        if not os.path.exists(src):
            missing.append(name)
            continue
        cmd = [sys.executable, os.path.join(HERE, "glb2tyrm.py"), src, dst, "--clips", ",".join(clips)]
        if "maxtex" in spec:
            cmd += ["--maxtex", str(spec["maxtex"])]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            failed.append(name)
            print(f"FAILED {name}: {(r.stderr or r.stdout).strip().splitlines()[-1:]}")
            continue
        built += 1
        print(f"{name}: {os.path.getsize(dst) // 1024} KB, {len(clips)} clips")
    print(f"built {built}, missing GLB {len(missing)}, failed {len(failed)}")
    if missing:
        print("missing:", " ".join(missing))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
