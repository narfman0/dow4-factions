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
Needs vgmstream-cli (env VGM; tools/vgmstream_setup.sh builds it) and ffmpeg.

What a .fda is, and the two kinds this handles (kind() reads the first bytes, nothing is decoded for that):
  a Relic Chunky file: 24-byte header, then chunks "DATAFBIF" (FileBurnInfo, written by Relic's own tool),
  "FOLDFDA " holding "DATAINFO" (channels, bits, bitrate, sample rate) and "DATADATA" (the sound, Relic's codec).
  vgmstream does not walk the chunks: it skips whatever chunk comes first, taking it for the FileBurnInfo, and
  expects "FOLDFDA " next. Files made with the community's encoder have no FileBurnInfo (the Daemons mod's speech,
  some of Ultimate Apocalypse's own): there it skipped the sound itself and said "failed opening". Such a file is
  handed to vgmstream as a temporary copy with an empty FileBurnInfo chunk put in front; the codec is the same
  one, so no optional codec of vgmstream is needed.
  A file that is really a WAV, AIFF, Ogg or MP3 under the .fda name goes straight to ffmpeg.
Every failure line ends with what the file's first bytes are, and the last lines count the failures per kind.
"""
import argparse
import concurrent.futures as cf
import glob
import json
import os
import re
import shutil
import struct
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
    return names - {"game"}   # "game" = the unit speaks its own stock lines (plugin/Voices.cs)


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


CHUNKY = b"Relic Chunky\r\n\x1a\0"
# an empty FileBurnInfo chunk: id, version 1, 0 bytes of data, 13 bytes of name
FBIF = b"DATAFBIF" + struct.pack("<3I", 1, 0, 13) + b"FileBurnInfo\0"


def kind(path):
    """What a speech file is by its first bytes: (kind, note).
    "fda"        Relic Chunky with FileBurnInfo, then the sound folder: what vgmstream reads
    "fda-bare"   Relic Chunky whose sound folder is not the second chunk (no FileBurnInfo, or more chunks before
                 it); note = byte offset of the "FOLDFDA " chunk
    "plain"      a WAV, AIFF, Ogg, FLAC or MP3 file under the .fda name
    "unknown"    anything else; note = the first bytes"""
    with open(path, "rb") as f:
        head = f.read(4096)
    if head[:16] != CHUNKY:
        if head[:4] in (b"RIFF", b"FORM", b"OggS", b"fLaC") or head[:3] == b"ID3" or \
                (len(head) > 1 and head[0] == 0xFF and head[1] & 0xE0 == 0xE0):
            return "plain", head[:4].decode("latin1")
        return "unknown", repr(head[:16])
    pos, n = 24, 0
    while pos + 20 <= len(head):
        cid = head[pos:pos + 8]
        if cid[:4] not in (b"FOLD", b"DATA"):
            break
        if cid == b"FOLDFDA ":
            return ("fda", pos) if n == 1 and head[24:32] == b"DATAFBIF" else ("fda-bare", pos)
        _ver, size, nlen = struct.unpack_from("<3I", head, pos + 8)
        pos += 20 + nlen + size
        n += 1
    return "unknown", "Relic Chunky without a sound folder in its first 4 KB: " + repr(head[24:32])


def with_burn_info(src, at, dst):
    """Copy src to dst as header + empty FileBurnInfo + the sound folder that starts at byte `at`."""
    with open(src, "rb") as f:
        data = f.read()
    with open(dst, "wb") as f:
        f.write(data[:24] + FBIF + data[at:])


def convert(out, key, src):
    voice, event, name = key
    dst = os.path.join(out, "speech", folder(voice), event, name + ".ogg")
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
        return key, dst, None
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    try:
        what, note = kind(src)
    except OSError as e:
        return key, None, f"cannot read {src}: {e} [unreadable]"
    tmp = os.environ.get("TMPDIR")
    with tempfile.NamedTemporaryFile(suffix=".wav", dir=tmp) as t, tempfile.NamedTemporaryFile(suffix=".fda", dir=tmp) as fixed:
        wav = t.name
        if what == "plain":
            wav = src  # ffmpeg reads it as it is
        else:
            given = src
            if what == "fda-bare":
                with_burn_info(src, note, fixed.name)
                given = fixed.name
            r = subprocess.run([VGM, "-o", t.name, given], capture_output=True)
            if r.returncode != 0:
                said = (r.stderr.decode(errors="replace") + r.stdout.decode(errors="replace")).strip()[-200:]
                return key, None, f"{said.replace(fixed.name, src)} [{what}{'' if what != 'unknown' else ': ' + str(note)}]"
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ac", "1", "-ar", "24000",
                            "-af", "alimiter=limit=0.95", "-c:a", "libvorbis", "-q:a", "3", dst], capture_output=True)
        if r.returncode != 0:
            return key, None, r.stderr.decode(errors="replace").strip()[-200:] + f" [{what}, ffmpeg]"
    return key, dst, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("-j", type=int, default=8)
    a = ap.parse_args()
    repo = os.path.abspath(os.path.expanduser(a.repo))
    if load_jsonc(os.path.join(repo, "pack", "pack.json"))["id"] == "tyr":
        sys.exit("Tyranids: voices only from Retribution, ../dow4-tyranids/better_models.py --build-only")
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
                 "  build it with tools/vgmstream_setup.sh (git clone, cmake with every optional codec OFF, target\n"
                 "  vgmstream_cli) or point the VGM environment variable at your copy. Nothing was converted.")
    if not shutil.which("ffmpeg"):
        sys.exit("pack_audio: ffmpeg is not on the PATH. Nothing was converted.")
    out = os.path.join(repo, "out", "audio")
    index, bad, reasons = {}, 0, {}
    with cf.ThreadPoolExecutor(a.j) as ex:
        for key, dst, err in ex.map(lambda kv: convert(out, *kv), todo.items()):
            if dst is None:
                bad += 1
                print("fail", key, err)
                why = err[err.rfind("[") + 1:].rstrip("]").split(":")[0] if "[" in err else "?"
                reasons[why] = reasons.get(why, 0) + 1
                continue
            voice, event, _ = key
            index.setdefault(voice, {}).setdefault(event, []).append(os.path.relpath(dst, out).replace(os.sep, "/"))
    for v in index.values():
        for ev in v:
            v[ev].sort()
    os.makedirs(out, exist_ok=True)
    json.dump({"speech": index}, open(os.path.join(out, "index.json"), "w"), indent=1, sort_keys=True)
    if reasons:
        print("failed, by what the file is: " + ", ".join(f"{n} {k}" for k, n in sorted(reasons.items())) +
              "  (fda = as vgmstream expects it; fda-bare = no FileBurnInfo, a copy with one was tried;"
              " plain = WAV/AIFF/Ogg/MP3, given to ffmpeg; unknown = see the line)")
    print(f"{len(todo) - bad} clips ({bad} failed) in {len(index)} voice sets -> {out}")
    if missing:
        print("named in voices.json but not found:", " ".join(missing))


if __name__ == "__main__":
    main()
