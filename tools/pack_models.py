#!/usr/bin/env python3
"""Build a pack's runtime models from GLBs you converted yourself.

    pack_models.py <pack repo> [--force] [model ...]

A model that has its surface maps (<repo>/out/surface/<name>.glb, tools/pack_surface.py) is built from that file.

Reads <repo>/pack/mapping.json "models" (name -> {source, file, idle, move, melee, fire, die, ...}) and writes
<repo>/out/models/<file or name>.tyrm from <repo>/out/glb/<source or name>.glb, keeping only the clips the
mapping names (the runtime format stores every frame of every clip, so unused clips are dropped).
A model whose GLB is missing is reported and skipped: the pack still loads, that unit just keeps its donor look.

Incremental: a model is written again only when its GLB changed (size or time), when what the mapping asks of the
file changed (its clip names, "source", "file", "maxtex"; not "fit", "height" and the like, which the plugin reads
from mapping.json), or when tools/glb2tyrm.py's TYRM_VERSION changed. The record is <repo>/out/glb/<name>.tyrm.stamp.
--force, or FORCE=1 in the environment, writes every model again.

Per model the line says how many clips were WRITTEN out of how many the mapping names, and lists the names that
are not in the GLB (a clip is found by its exact name, else ignoring letter case); the last line counts the models
with such missing clips. A model without any clip name in its mapping is written without animation.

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


def clip_names(spec):
    """The clips a mapping entry plays: the five states first, then any other list of names in it."""
    out = []
    for k in [k for k in CLIP_KEYS if k in spec] + [k for k in spec if k not in CLIP_KEYS]:
        v = spec[k]
        if isinstance(v, list) and all(isinstance(x, str) for x in v):
            out += [c for c in v if c not in out]
    return out


def tyrm_version():
    m = re.search(r'^TYRM_VERSION\s*=\s*"([^"]*)"', open(os.path.join(HERE, "glb2tyrm.py")).read(), flags=re.M)
    return m.group(1) if m else ""


def stamp_for(spec, name, clips, src, version):
    st = os.stat(src)
    return {"tyrm": version, "glb": [st.st_size, st.st_mtime_ns], "clips": clips,
            "source": spec.get("source", name), "file": spec.get("file", name + ".tyrm"), "maxtex": spec.get("maxtex")}


def surfaced(repo, name, glb):
    """The model with its surface maps, None without one, "old" when the conversion has changed since."""
    p = os.path.join(repo, "out", "surface", name)
    if not (os.path.exists(p + ".glb") and os.path.exists(p + ".stamp") and os.path.exists(glb)):
        return None
    st = os.stat(glb)
    try:
        was = json.loads(open(p + ".stamp").read().split("\n")[0])["glb"]
    except (ValueError, KeyError):
        return "old"
    return p + ".glb" if was == [st.st_size, st.st_mtime_ns] else "old"


def main():
    args = [a for a in sys.argv[1:] if a != "--force"]
    if not args:
        sys.exit(__doc__)
    force = "--force" in sys.argv or os.environ.get("FORCE") == "1"
    repo = os.path.abspath(os.path.expanduser(args[0]))
    only = set(args[1:])
    models = load_jsonc(os.path.join(repo, "pack", "mapping.json")).get("models", {})
    out = os.path.join(repo, "out", "models")
    os.makedirs(out, exist_ok=True)
    version = tyrm_version()
    built, fresh, missing, failed, short = 0, 0, [], [], []
    for name, spec in models.items():
        if only and name not in only:
            continue
        clips = clip_names(spec)
        src = os.path.join(repo, "out", "glb", spec.get("source", name) + ".glb")
        made = surfaced(repo, spec.get("source", name), src)
        if made == "old":
            print(f"{name}: its surface maps are older than its conversion and are left out (run tools/pack_surface.py)")
        elif made:
            src = made
        dst = os.path.join(out, spec.get("file", name + ".tyrm"))
        if not os.path.exists(src):
            missing.append(name)
            continue
        stamp_path = os.path.join(repo, "out", "glb", name + ".tyrm.stamp")
        want = stamp_for(spec, name, clips, src, version)
        if not force and os.path.exists(dst) and os.path.exists(stamp_path):
            try:
                was = json.load(open(stamp_path))
            except ValueError:
                was = None
            if was is not None and {k: was.get(k) for k in want} == want:
                fresh += 1
                lost = was.get("missing") or []
                if lost:
                    short.append(name)
                print(f"{name}: up to date, {was.get('written', '?')} of {len(clips)} clips written"
                      + (f", NOT in the GLB: {', '.join(lost)}" if lost else ""))
                continue
        if os.path.exists(stamp_path):
            os.remove(stamp_path)  # no record while it builds: a run that dies is never taken for a finished one
        cmd = [sys.executable, os.path.join(HERE, "glb2tyrm.py"), src, dst]
        for c in clips:
            cmd += ["--clip", c]
        if not clips:
            cmd.append("--no-clips")
        if "maxtex" in spec:
            cmd += ["--maxtex", str(spec["maxtex"])]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            failed.append(name)
            print(f"FAILED {name}: {(r.stderr or r.stdout).strip().splitlines()[-1:]}")
            continue
        try:
            info = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            info = {}
        written = len(info.get("clips", []))
        lost = info.get("missing", [])
        built += 1
        if lost:
            short.append(name)
        print(f"{name}: {os.path.getsize(dst) // 1024} KB, {written} of {len(clips)} clips written, "
              f"height {info.get('height', '?')}" + (f", NOT in the GLB: {', '.join(lost)}" if lost else ""))
        with open(stamp_path, "w") as f:
            json.dump(dict(want, written=written, missing=lost), f)
    print(f"built {built}, up to date {fresh}, missing GLB {len(missing)}, failed {len(failed)}, "
          f"with clips not found {len(short)}")
    if missing:
        print("missing:", " ".join(missing))
    if short:
        print("clips not found in:", " ".join(short))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
