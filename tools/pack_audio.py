#!/usr/bin/env python3
"""Build a pack's voice files from YOUR OWN copy of the source speech. Run this yourself; the results stay under
<pack repo>/out/audio/ (git-ignored) and are never part of a repository or release.

    pack_audio.py <pack repo> [--all] [-j N] [--list]

Reads <repo>/pack/voices.json (which voice set goes with which unit) and <repo>/pack/sources.json ("speech": the
race's speech folder name, default "race"). Looks for <root>/sound/speech/races/<speech>/<voice>/<event>/*.fda
under every root, later roots winning:
    SPEECH_ROOTS   colon-separated folders that hold a "sound" folder (an unpacked base-game sound archive, ...)
    DOWROOT        mod install; every <module>/data folder in it is a root (default: scratch ua/dowroot2)
Only the voice sets named in voices.json are built unless --all. --list prints which named sets were found and
which were not, and converts nothing.
A voice set of another race is written "<race folder>/<set>" in voices.json ("chaos_marines/brass_scorpion",
"tau/krootox"): it is looked up under sound/speech/races/<race folder>/<set>/, built into
out/audio/speech/<race folder>__<set>/ and indexed under the name exactly as voices.json writes it, so the plugin
finds it by that name. --list reports these with the others.
Output: out/audio/speech/<voice>/<event>/<name>.ogg (mono 24 kHz Vorbis) and out/audio/index.json.
Needs vgmstream-cli (env VGM) and ffmpeg.
"""
import argparse
import concurrent.futures as cf
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

SCR = os.path.join(os.environ.get("DOW4_SCRATCH", os.path.expanduser("~/.hermes/cache/scratch")), "ua")
VGM = os.environ.get("VGM", os.path.expanduser("~/.hermes/cache/scratch/vgmstream/build/cli/vgmstream-cli"))


def load_jsonc(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path).read(), flags=re.M))


def roots():
    out = [r for r in os.environ.get("SPEECH_ROOTS", "").split(":") if r]
    dow = os.environ.get("DOWROOT", os.path.join(SCR, "dowroot2"))
    out += sorted(glob.glob(os.path.join(dow, "*", "[Dd]ata")))
    return out


def wanted(voices):
    names = set(voices.get("default", [])) | set(voices.get("advisor", []))
    for v in voices.get("ids", {}).values():
        names |= set(v)
    b = voices.get("buildings", {}).get("voice")
    if b:
        names.add(b)
    return names


def subdir(parent, name):
    """parent/name, whatever letter case the folder has on disk; None when there is none."""
    direct = os.path.join(parent, name)
    if os.path.isdir(direct):
        return direct
    try:
        hit = next((e for e in os.listdir(parent) if e.lower() == name.lower()), None)
    except OSError:
        return None
    return os.path.join(parent, hit) if hit and os.path.isdir(os.path.join(parent, hit)) else None


def folder(voice):
    """Folder under out/audio/speech for a voice set: "race/set" (another race's set) becomes "race__set"."""
    return voice.lower().replace("/", "__")


def scan(base, found, seen, only, voice=None):
    """Collect the .fda files under base. voice=None: base is a race folder and its sub-folders are the voice sets;
    otherwise base is that one voice set's own folder."""
    for d, _, files in os.walk(base, followlinks=True):
        for f in files:
            if not f.lower().endswith(".fda"):
                continue
            parts = os.path.relpath(os.path.join(d, f), base).lower().split(os.sep)
            if voice is None:
                if len(parts) < 2:
                    continue
                v, parts = parts[0], parts[1:]
            else:
                v = voice
            seen.add(v)
            if only is not None and v not in only:
                continue
            event = parts[0] if len(parts) >= 2 else os.path.splitext(parts[0])[0]
            name = re.sub(r"[^a-z0-9_]+", "_", os.path.splitext(parts[-1])[0])
            found[(v, event, name)] = os.path.join(d, f)


def find(speech, only, names=()):
    """(files by (voice, event, name), voice sets seen). names: the sets voices.json names; those written
    "race/set" are looked up in that other race's folder and keep the name as written."""
    found, seen = {}, set()
    cross = sorted(n for n in names if "/" in n)
    for root in roots():
        races = os.path.join(root, "sound", "speech", "races")
        base = os.path.join(races, speech)
        if os.path.isdir(base):
            scan(base, found, seen, only)
        for n in cross:
            race, _, vset = n.partition("/")
            rdir = subdir(races, race)
            vdir = subdir(rdir, vset) if rdir else None
            if vdir:
                scan(vdir, found, seen, None, n)
    return found, seen


def convert(out, key, src):
    voice, event, name = key
    dst = os.path.join(out, "speech", folder(voice), event, name + ".ogg")
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
        return key, dst, None
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav", dir=os.environ.get("TMPDIR")) as t:
        r = subprocess.run([VGM, "-o", t.name, src], capture_output=True)
        if r.returncode != 0:
            return key, None, r.stderr.decode(errors="replace")[-200:]
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", t.name, "-ac", "1", "-ar", "24000",
                            "-af", "alimiter=limit=0.95", "-c:a", "libvorbis", "-q:a", "3", dst], capture_output=True)
        if r.returncode != 0:
            return key, None, r.stderr.decode(errors="replace")[-200:]
    return key, dst, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("-j", type=int, default=8)
    a = ap.parse_args()
    repo = os.path.abspath(os.path.expanduser(a.repo))
    src = load_jsonc(os.path.join(repo, "pack", "sources.json"))
    voices = load_jsonc(os.path.join(repo, "pack", "voices.json"))
    names = wanted(voices)
    todo, seen = find(src.get("speech", src["race"]), None if a.all else names, names)
    missing = sorted(names - seen)
    if a.list:
        print("found:", " ".join(sorted(names & seen)))
        print("not found:", " ".join(missing) or "-")
        print("other sets there:", " ".join(sorted(seen - names)))
        return
    # the decoders, before anything is touched: without them every clip would fail one by one
    if not (os.path.isfile(VGM) and os.access(VGM, os.X_OK)) and not shutil.which(VGM):
        sys.exit(f"pack_audio: the decoder vgmstream-cli is not at {VGM}\n"
                 "  build it (git clone https://github.com/vgmstream/vgmstream, cmake with every optional codec OFF,\n"
                 "  target vgmstream_cli) or point the VGM environment variable at your copy. Nothing was converted.")
    if not shutil.which("ffmpeg"):
        sys.exit("pack_audio: ffmpeg is not on the PATH. Nothing was converted.")
    out = os.path.join(repo, "out", "audio")
    index, bad = {}, 0
    with cf.ThreadPoolExecutor(a.j) as ex:
        for key, dst, err in ex.map(lambda kv: convert(out, *kv), todo.items()):
            if dst is None:
                bad += 1
                print("fail", key, err)
                continue
            voice, event, _ = key
            index.setdefault(voice, {}).setdefault(event, []).append(os.path.relpath(dst, out).replace(os.sep, "/"))
    for v in index.values():
        for ev in v:
            v[ev].sort()
    os.makedirs(out, exist_ok=True)
    json.dump({"speech": index}, open(os.path.join(out, "index.json"), "w"), indent=1, sort_keys=True)
    print(f"{len(todo) - bad} clips ({bad} failed) in {len(index)} voice sets -> {out}")
    if missing:
        print("named in voices.json but not found:", " ".join(missing))


if __name__ == "__main__":
    main()
