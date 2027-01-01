#!/usr/bin/env python3
"""Surface maps for a pack's converted models: tools/surface_glb.py over <pack repo>/out/glb/*.glb.

    pack_surface.py <pack repo> [--force] [--dry] [model ...]

Writes <repo>/out/surface/<model>.glb; tools/pack_models.py, the sheets and the cards take that file instead of the
plain conversion when it is there. A model is done again only when its GLB, its options or SURFACE_VERSION changed
(record: out/surface/<model>.stamp). Delete out/surface/ to go back to the colour-only models.

Options per model come from pack/sources.json: top-level "surface" for the whole pack, "surface" in a model's entry on
top of it. Keys are tools/surface_glb.py's options without the dashes: {"organic": true, "lift": 0.5, "size": 2048};
"surface": false leaves a model as it was converted. Models named bld_* are done with "building".

The source's own shine and glow maps are read from the unpacked mod (env RSH: folders, separated by ':'; default the
converter's DOWROOT and ../dow4-tyranids/src/ua/sga_rsh, the .rsh files of the base game's archives, which
tools/sga_tool.py unpacks; without them metal and shine come from the colours alone).
env: JOBS      models at a time (default 6)      BLENDER, PY as in the other tools
     UPSCALE=1 upscale the old pictures first (tools/upscale.py, needs `upscale.py --setup` once). Off: compared in the
               game it showed no gain for 60 % more texture data. "surface": {"upscale": true} does it for one model;
               a 4096 px model then takes about 5 GB of memory
"""
import concurrent.futures
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import upscale  # noqa: E402
ROOT = os.path.dirname(HERE)


def load_jsonc(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path).read(), flags=re.M))


def version():
    return re.search(r'^SURFACE_VERSION\s*=\s*"([^"]*)"', open(os.path.join(HERE, "surface_glb.py")).read(), flags=re.M).group(1)


def rsh_roots():
    if os.environ.get("RSH"):
        return [p for p in os.environ["RSH"].split(":") if p]
    scr = os.environ.get("DOW4_SCRATCH", os.path.expanduser("~/.hermes/cache/scratch"))
    # later folders win: the mod's own files over the base game's
    return [p for p in (os.path.join(ROOT, "..", "dow4-tyranids", "src", "ua", "sga_rsh"),
                        os.environ.get("DOWROOT", os.path.join(scr, "ua", "dowroot2"))) if os.path.isdir(p)]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    force, dry = "--force" in sys.argv or os.environ.get("FORCE") == "1", "--dry" in sys.argv or os.environ.get("DRY") == "1"
    repo, only = os.path.abspath(os.path.expanduser(args[0])), set(args[1:])
    src = load_jsonc(os.path.join(repo, "pack", "sources.json"))
    whole = src.get("surface", {})
    out = os.path.join(repo, "out", "surface")
    roots = rsh_roots()
    if not roots:
        print("note: no unpacked .rsh files found, metal and shine come from the colours alone")
    sharp = os.environ.get("UPSCALE") == "1"
    ver, jobs, fresh, off, missing = version(), [], 0, 0, []
    for name, spec in src.get("models", {}).items():
        if only and name not in only or spec.get("lender"):
            continue
        own = spec.get("surface", {})
        dst, stamp = os.path.join(out, name + ".glb"), os.path.join(out, name + ".stamp")
        if whole is False and "surface" not in spec or own is False:
            off += 1
            for p in (dst, stamp):
                if os.path.exists(p) and not dry:
                    os.remove(p)
            continue
        glb = os.path.join(repo, "out", "glb", name + ".glb")
        if not os.path.exists(glb):
            missing.append(name)
            continue
        opts = dict({"building": True} if name.startswith("bld_") else {}, **(whole or {}))
        if sharp:
            opts.setdefault("upscale", True)
        opts.update(own if isinstance(own, dict) else {})
        if opts.get("building"):
            opts.pop("organic", None)
        st = os.stat(glb)
        want = json.dumps({"surface": ver, "glb": [st.st_size, st.st_mtime_ns], "opts": opts}, sort_keys=True)
        if not force and os.path.exists(dst) and os.path.exists(stamp) and open(stamp).read().split("\n")[0] == want:
            fresh += 1
            continue
        flags = []
        for k, v in opts.items():
            flags += ["--" + k] if v is True else [] if v is False else ["--" + k, str(v)]
        jobs.append((name, glb, dst, stamp, want, flags))
    if dry:
        for n, *_r, f in jobs:
            print("would do", n, *f)
        print(f"dry run: {len(jobs)} to do, up to date {fresh}, left plain {off}, missing GLB {len(missing)}")
        return
    os.makedirs(out, exist_ok=True)
    # all pictures in one go: the program loads once, and the models' own runs then find them made
    todo = [im for _n, glb, *_r, f in jobs if "--upscale" in f for im in upscale.pictures_of(glb)]
    if todo:
        print(f"upscaled {upscale.fill(todo)} pictures ({len(todo)} in use)", flush=True)
    n_jobs = max(1, int(os.environ.get("JOBS", "6")))
    env = dict(os.environ)
    env.setdefault("THREADS", str(max(2, (os.cpu_count() or 8) // n_jobs)))

    def one(job):
        name, glb, dst, stamp, want, flags = job
        if os.path.exists(stamp):
            os.remove(stamp)
        cmd = [sys.executable, os.path.join(HERE, "surface_glb.py"), glb, dst] + flags
        for r in roots:
            cmd += ["--rsh", r]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=900)
            line = (r.stdout.strip().splitlines() or [""])[-1]
            info = json.loads(line) if r.returncode == 0 else None
        except (subprocess.TimeoutExpired, ValueError) as e:
            return name, None, str(e)
        if info is None:
            return name, None, (r.stderr or r.stdout).strip()[-400:]
        with open(stamp, "w") as f:
            f.write(want + "\n" + line + "\n")
        return name, info, ""

    bad = []
    with concurrent.futures.ThreadPoolExecutor(n_jobs) as ex:
        for name, info, err in ex.map(one, jobs):
            if info is None:
                bad.append(name)
                print(f"FAILED {name}: {err}", flush=True)
                continue
            odd = [f"{k} {info[k]}" for k, lim in (("overlap", 0.03), ("see_through", 0.05), ("glow", 0.05)) if info[k] > lim]
            if info["points_per_old_point"] < 0.8:
                odd.append(f"coarser than the source ({info['points_per_old_point']})")
            print(f"ok   {name}: {info['size']} px, {info['materials']} materials, {info['islands']} islands, brightness "
                  f"{info['middle'][0]}->{info['middle'][1]}, metal {info['metal']}, glow {info['glow']}, shine maps "
                  f"{len(info['shine_maps'])}" + (f", no .rsh for {', '.join(map(str, info['no_rsh']))}" if info["no_rsh"] else "")
                  + (" | LOOK: " + "; ".join(odd) if odd else ""), flush=True)
    print(f"surfaced {len(jobs) - len(bad)}, up to date {fresh}, left plain {off}, missing GLB {len(missing)}, failed {len(bad)}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
