#!/usr/bin/env python3
"""Puts the packs' models on the private LAN asset server: to look at in its viewer, and as the copy beside this disk.
Run it after ALL model work. Private: this is other people's art, never point it at a public host.

  tools/publish_viewer.sh [--dry] [--no-files] [race ...]      default: every sibling pack

On the server, below DEST ("dow4-factions"):
  <race>/<model>.glb          the model the game draws: what out/models/<model>.tyrm was built from (out/surface, an accepted
                              out/remake, or out/glb), told by the build's own record (out/glb/<model>.tyrm.stamp)
  <race>-<game>/<model>.glb   converted local stand-ins, by where they come from (battlesector, sm2, dow3, dow2, standin)
  _files/<race>/              the pack's out/ folder: finished .tyrm, voices, pictures, paint, and the working files (.blend, .glb,
                              textures). Without test runs, films, logs and Blender's backups. Nothing is deleted there
  _files/_<name>/             more working folders, from EXTRA="<name>=<folder> ..." in the settings
A model in the first two that is replaced or gone moves to _replaced/<date>/, so an earlier version can be fetched back.

The target is HOST (ssh name) and DEST (folder on it), from the environment or from ~/.config/dow4-viewer.env.
"""
import datetime
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

GAMES = ("battlesector", "sm2", "dow3", "dow2", "standin")
# in a pack's out/: test output, other mods' unpacked files (kept elsewhere), and what a build leaves lying about
LEAVE = ["/runs/", "/ua-survey/", "/check/", "/worker/", "film*/", "__pycache__/", "*.blend1", "*.blend2", "*.log", "*.part", "*.tmp",
         "*.mp4", "*.rgbz"]
# more for the EXTRA folders: the print kits themselves (they belong in the model library) and unpacked copies of them
LEAVE_EXTRA = ["kits/", "kit/", "/snap/", "/pics/", "/r/", "dl/", "parts/", "*.zip", "*.7z", "*.rar", "*.3mf", "*.stl", "home/"]


def settings():
    s = {}
    conf = os.path.expanduser("~/.config/dow4-viewer.env")
    if os.path.exists(conf):
        for line in open(conf, encoding="utf-8"):
            m = re.match(r"\s*(?:export\s+)?(\w+)=(.*)$", line)
            if m:
                s[m[1]] = os.path.expandvars(m[2].strip().strip("\"'"))
    for k in ("HOST", "DEST", "EXTRA"):
        s[k] = os.environ.get(k) or s.get(k, "")
    if not (s["HOST"] and s["DEST"]):
        sys.exit(f"set HOST and DEST (environment or {conf})")
    return s


def table(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path, encoding="utf-8").read(), flags=re.M))


def drawn(out, name, spec):
    """(GLB the built model came from, is it certain) or (None, False)"""
    source = spec.get("source", name)
    places = [f"{out}/surface/{source}.glb", f"{out}/remake/{name}/{name}.glb", f"{out}/glb/{source}.glb"]
    places = [p for p in places if os.path.exists(p)]
    stamp = f"{out}/glb/{name}.tyrm.stamp"
    if os.path.exists(stamp):
        size, mtime = json.load(open(stamp))["glb"]
        for same in (lambda s: (s.st_size, s.st_mtime_ns) == (size, mtime), lambda s: s.st_size == size):  # a copied file has a new time
            for p in places:
                if same(os.stat(p)):
                    return p, True
    return (places[0], False) if places else (None, False)


def rsync(*args):
    r = subprocess.run(["rsync", "-rt", "--chmod=D755,F644", *args], stdout=subprocess.PIPE, text=True)
    if r.returncode not in (0, 24):  # 24: a build replaced a file meanwhile
        sys.exit(f"rsync ended with {r.returncode}")
    return r.stdout


def main():
    args = sys.argv[1:]
    dry, files = "--dry" in args, "--no-files" not in args
    if set(a for a in args if a.startswith("-")) - {"--dry", "--no-files"}:
        sys.exit(__doc__)
    races = [a for a in args if not a.startswith("-")]
    s = settings()
    host, dest = s["HOST"], s["DEST"].rstrip("/")
    ws = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
    named = bool(races)
    if not races:
        races = [os.path.basename(d)[5:] for d in sorted(glob.glob(ws + "/dow4-*"))
                 if os.path.isdir(d + "/.git") and os.path.exists(d + "/pack/mapping.json") and os.path.isdir(d + "/out/models")]
    today = datetime.date.today().isoformat()
    stage = tempfile.mkdtemp(prefix=".viewer-stage.", dir=ws)  # same disk: hard links, no copies
    try:
        for r in races:
            repo = f"{ws}/dow4-{r}"
            out = repo + "/out"
            if not os.path.isdir(out + "/models"):
                print(f"{r}: no out/models, skipped")
                continue
            os.makedirs(f"{stage}/{r}")
            n, unsure, none = 0, [], []
            for name, spec in table(repo + "/pack/mapping.json")["models"].items():
                if not os.path.exists(f"{out}/models/{spec.get('file', name + '.tyrm')}") and not os.path.exists(f"{out}/models/{name}.tyrm"):
                    none.append(name + " (not built)")
                    continue
                p, sure = drawn(out, name, spec)
                if not p:
                    none.append(name + " (no GLB)")
                    continue
                os.link(p, f"{stage}/{r}/{name}.glb")
                n += 1
                if not sure:
                    unsure.append(name)
            local = {}
            for g in GAMES:
                for p in glob.glob(f"{out}/{g}/*.glb"):
                    os.makedirs(f"{stage}/{r}-{g}", exist_ok=True)
                    os.link(p, f"{stage}/{r}-{g}/{os.path.basename(p)}")
                    local[g] = local.get(g, 0) + 1
            print(f"{r}: {n} models" + "".join(f", {k} {g}" for g, k in local.items())
                  + (f"; GLB is not the one it was built from: {', '.join(unsure)}" if unsure else "")
                  + (f"; left out: {', '.join(none)}" if none else ""), flush=True)
        if dry:
            return
        subprocess.run(["ssh", "-n", host, f"mkdir -p '{dest}/_files'"], check=True)
        for d in sorted(os.listdir(stage)):
            if os.listdir(f"{stage}/{d}"):
                rsync("--delete", "--backup", f"--backup-dir={dest}/_replaced/{today}/{d}", f"{stage}/{d}/", f"{host}:{dest}/{d}/")
        if files:
            for r in races:
                if os.path.isdir(f"{ws}/dow4-{r}/out/models"):
                    rsync(*[f"--exclude={x}" for x in LEAVE], f"{ws}/dow4-{r}/out/", f"{host}:{dest}/_files/{r}/")
                    print(f"{r}: files up", flush=True)
            for e in ([] if named else s["EXTRA"].split()):
                name, folder = e.split("=", 1)
                rsync(*[f"--exclude={x}" for x in LEAVE + LEAVE_EXTRA], os.path.expanduser(folder).rstrip("/") + "/",
                      f"{host}:{dest}/_files/_{name}/")
                print(f"{name}: files up", flush=True)
    finally:
        shutil.rmtree(stage, ignore_errors=True)
    # the server only reindexes by itself when raw/ changes
    subprocess.run(["ssh", "-n", host, "docker exec asset-cooker env COOKED_DIR=/cooked RAW_DIR=/raw OUTPUT=/cooked/index.json "
                    "URL_PREFIX_COOKED=assets /usr/local/bin/updateIndex.sh"], check=True, stdout=subprocess.DEVNULL)
    print("index renewed")


main()
