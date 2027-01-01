#!/usr/bin/env python3
"""Build a pack's runtime models from GLBs you converted yourself.

    pack_models.py <pack repo> [--force] [model ...]

A model that has its surface maps (<repo>/out/surface/<name>.glb, tools/pack_surface.py) is built from that file.
A model named in <repo>/out/remake/accepted.txt (one name per line, # = comment) is built from its remake,
<repo>/out/remake/<name>/<name>.glb (tools/remake), once that is a final build without a failed gate. Take the name
out and run this again: the old model is back.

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
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import own_art  # noqa: E402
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
    for k in ("stages", "cast"):    # plugin/Stages.cs: {what: clip}
        out += [c for c in spec.get(k, {}).values() if isinstance(c, str) and c not in out]
    return list(dict.fromkeys(out))      # a name given twice is only played more often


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


def accepted(repo):
    """Names of the models whose remake the owner has accepted."""
    try:
        lines = open(os.path.join(repo, "out", "remake", "accepted.txt"), encoding="utf-8").read().splitlines()
    except FileNotFoundError:
        return set()
    return {x for x in (l.split("#")[0].strip() for l in lines) if x}


def remade(repo, name):
    """The finished remake of a model, or why there is none to use."""
    d = os.path.join(repo, "out", "remake", name)
    glb = os.path.join(d, name + ".glb")
    try:
        rep = json.load(open(os.path.join(d, "report.json")))
    except (OSError, ValueError):
        return None, "no report.json"
    if not rep.get("final") or rep.get("failed"):
        return None, "not a final build, or a gate failed"
    return (glb, "") if os.path.exists(glb) else (None, "no GLB")


def height_of(glb):
    """The height the plugin sizes a model by (bounds of its rest pose), from a trial conversion."""
    with tempfile.TemporaryDirectory() as tmp:
        q = subprocess.run([sys.executable, os.path.join(HERE, "glb2tyrm.py"), glb, os.path.join(tmp, "x.tyrm"), "--no-clips", "--no-maps"],
                           capture_output=True, text=True)
        return json.loads(q.stdout.strip().splitlines()[-1])["height"] if q.returncode == 0 else 0.0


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
    new = accepted(repo)
    for name in sorted(new - set(models)):
        print(f"accepted.txt names '{name}', which is no model of this pack")
    used = 0
    ours = own_art.switched_on(repo)          # figures of our own, built and put in by tools/own_art.py
    built, fresh, missing, failed, short = 0, 0, [], [], []
    for name, spec in models.items():
        if only and name not in only:
            continue
        if name in ours:
            print(f"{name}: a figure of our own stands in the pack (art/own-art.json), left alone")
            continue
        clips = clip_names(spec)
        src = os.path.join(repo, "out", "glb", spec.get("source", name) + ".glb")
        made = surfaced(repo, spec.get("source", name), src)
        if made == "old":
            print(f"{name}: its surface maps are older than its conversion and are left out (run tools/pack_surface.py)")
        elif made:
            src = made
        tall = 0.0
        if name in new:
            glb, why = remade(repo, name)
            if glb:
                # its own rest pose may be higher or lower than the old one's: same scale as the old model all the same
                tall = height_of(src) if os.path.exists(src) else 0.0
                src, used = glb, used + 1
            else:
                print(f"{name}: accepted, but its remake cannot be used ({why}): the old model is built")
        dst = os.path.join(out, spec.get("file", name + ".tyrm"))
        if not os.path.exists(src):
            missing.append(name)
            continue
        stamp_path = os.path.join(repo, "out", "glb", name + ".tyrm.stamp")
        want = stamp_for(spec, name, clips, src, version)
        if tall:
            want["height"] = tall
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
        if tall:
            cmd += ["--height", str(tall)]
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
          f"with clips not found {len(short)}" + (f", remakes {used} of {len(new)}" if new else ""))
    if missing:
        print("missing:", " ".join(missing))
    if short:
        print("clips not found in:", " ".join(short))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
