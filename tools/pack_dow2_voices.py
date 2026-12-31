#!/usr/bin/env python3
"""Make local stand-ins for a pack's voices from your own copy of Dawn of War II: Retribution.

    pack_dow2_voices.py <pack repo> <game folder> [--out DIR] [--check]

tools/better_models.py does this too, together with the models. The creatures' calls come from the sound lists that game
itself uses for its small, medium and big Tyranids; the advisor is its Tyranid announcer, whose spoken lines are matched
to Dawn of War IV's notifications one by one (tools/dow2_voices.json). The results go to <repo>/out/override/audio
(git-ignored, left out by tools/package_pack.py) and count once they are in
BepInEx/plugins/DoW4Factions/packs/<pack id>/audio/override/ in the game folder: index.json, voices.json, WAV files.

Nothing of that game is in this repository. Read its licence first (https://store.steampowered.com/eula/15620_eula_0): it
allows mods for that game only, not its content in another one, so running this is your decision. Do not pass the results
on. Needs: pip install numpy
"""
import argparse
import json
import os
import re
import shutil
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dow2_files as d2  # noqa: E402

LINES = 6         # the plugin plays the first six of a voice's event
LOUD = -12.0      # dB: the loudest quarter of a sound, as loud as the packs' other voices
IMA = 0x400000
INDEX = np.array([-1, -1, -1, -1, 2, 4, 6, 8] * 2)
STEP = np.array([7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118,
                 130, 143, 157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060,
                 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484,
                 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767])


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.loads(re.sub(r"^\s*//.*$", "", f.read(), flags=re.M))


def fsb(b):
    """An FMOD bank (FSB4) with one mono sound in IMA ADPCM -> (samples as float -1..1, rate)"""
    if b[:4] != b"FSB4":
        raise ValueError("not an FSB4 bank")
    count, heads, size = struct.unpack_from("<3I", b, 4)
    samples, stored, _, _, mode, rate = struct.unpack_from("<6I", b, 48 + 32)
    channels = struct.unpack_from("<H", b, 48 + 62)[0]
    if count != 1 or not mode & IMA or channels != 1:
        raise ValueError(f"{count} sounds, {channels} channels, mode {mode:#x}: not a kind this script knows")
    data = b[48 + heads:48 + heads + min(size, stored)]
    # blocks of 36 bytes: first sample, step index, then 64 nibbles (low one first), the last of which is not played
    blocks = np.frombuffer(data[:len(data) // 36 * 36], np.uint8).reshape(-1, 36)
    value = blocks[:, :2].copy().view("<i2")[:, 0].astype(np.int64)
    index = np.clip(blocks[:, 2].astype(np.int64), 0, 88)
    nibbles = np.stack([blocks[:, 4:] & 15, blocks[:, 4:] >> 4], -1).reshape(len(blocks), 64).astype(np.int64)
    out = np.empty((len(blocks), 64))
    out[:, 0] = value
    for i in range(63):
        n, step = nibbles[:, i], STEP[index]
        diff = (step >> 3) + (step >> 2) * (n & 1) + (step >> 1) * (n >> 1 & 1) + step * (n >> 2 & 1)
        value = np.clip(value + np.where(n & 8, -diff, diff), -32768, 32767)
        index = np.clip(index + INDEX[n], 0, 88)
        out[:, i + 1] = value
    return out.reshape(-1)[:samples] / 32768, rate


def shape(x, rate):
    """Half the rate where it is 44 kHz, silence cut off the end, one loudness for all"""
    if rate > 30000:
        t = np.arange(-31, 32)
        low = np.sinc(t * 0.46) * 0.46 * np.hanning(65)[1:-1]
        x, rate = np.convolve(x, low / low.sum(), "same")[::2], rate // 2
    heard = np.flatnonzero(np.abs(x) > 0.003)
    if len(heard):
        x = x[:heard[-1] + rate // 50]
    n = max(1, len(x) // 500)
    power = np.sort([float(np.mean(p * p)) for p in np.array_split(x, n)])
    loud = 10 * np.log10(max(float(power[-max(1, n // 4):].mean()), 1e-9))
    return x * min(10 ** ((LOUD - loud) / 20), 0.98 / max(float(np.abs(x).max()), 1e-6)), rate


def wav(path, x, rate):
    pcm = np.round(x * 32767).astype("<i2").tobytes()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, 2 * rate, 2, 16)
                + b"data" + struct.pack("<I", len(pcm)) + pcm)


def sounds(folder):
    """The game's sound archives, and the speech archives of whichever language is installed"""
    at = d2.archive_folder(folder)
    game = d2.Game.__new__(d2.Game)
    game.files = {}
    places = [at]
    for base in (os.path.dirname(at), os.path.dirname(os.path.dirname(at))):
        for d in sorted(os.listdir(base)):
            if d.lower() == "locale":
                places += [os.path.join(base, d, lang) for lang in sorted(os.listdir(os.path.join(base, d)))]
    for place in filter(os.path.isdir, places):
        for n in sorted(os.listdir(place)):
            if re.search(r"(_sound|_speech|soundcontainers|speechcontainers)\.sga$", n.lower()):
                game._index(os.path.join(place, n))
    return game


def listed(game, name):
    """The sounds a sound list (.bsc) of the game names, in its order"""
    out = []
    for m in re.finditer(rb"(?i)(?<=\0)(?:speech|sfx)\\[ -~]+", game.read(name)):
        f = "wav/" + m[0].decode("latin1").replace("\\", "/").lower() + ".fsb"
        if f in game.files and f not in out:
            out.append(f)
    return out


def plan(game, table):
    """-> ({set: {event: [(file, pitch)]}}, [what is missing])"""
    sets, bad, race = {}, [], table["race"]
    for unit, u in table["units"].items():
        sets[unit] = {}
        for event, where in table["events"].items():
            for who in (u["size"], "xxx"):
                name = f"streamed_speech/mp/{race}/{u['size']}/{where.replace('*', who)}.bsc"
                pool = listed(game, name) if name in game.files else []
                if pool:
                    at = u["from"] % len(pool)
                    sets[unit][event] = [(f, u["pitch"]) for f in (pool[at:] + pool[:at])[:LINES]]
                    break
        for need in ("selection", "move", "attack", "die"):
            if need not in sets[unit]:
                bad.append(f"{unit}: no {need}")
    for name, events in table["sounds"].items():
        sets[name] = {e: [(f, 1.0) for f in files if f in game.files] for e, files in events.items()}
        bad += [f"{name}: {f}" for files in events.values() for f in files if f not in game.files]
    said = {}
    for f in game.files:
        m = re.match(rf"wav/speech/mp/{table['speech']}/{table['announcer_race']}/.*_(\d+)a?\.fsb$", f)
        if m:
            said[int(m[1])] = f
    sets["announcer"] = {e: [(said[n], 1.0) for n in lines if n in said] for e, lines in table["announcer"].items()}
    bad += [f"announcer: line {n}" for lines in table["announcer"].values() for n in lines if n not in said]
    return sets, bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("game")
    ap.add_argument("--out")
    ap.add_argument("--check", action="store_true", help="check names against the game's files, write nothing")
    a = ap.parse_args()
    repo = os.path.abspath(os.path.expanduser(a.repo))
    pack = read(os.path.join(repo, "pack", "pack.json"))["id"]
    table = read(os.path.join(HERE, "dow2_voices.json")).get(pack)
    if not isinstance(table, dict):
        sys.exit(f"tools/dow2_voices.json has nothing for pack '{pack}'")
    game = sounds(a.game)
    sets, bad = plan(game, table)
    if bad:
        print("not in the game's files: " + "; ".join(bad))
    lines = sum(len(v) for s in sets.values() for v in s.values())
    if a.check:
        print(f"{len(sets)} voices, {lines} lines")
        return 1 if bad else 0
    if not any(sets["announcer"].values()):
        print("no announcer found: the advisor stays silent")
    out = os.path.abspath(os.path.expanduser(a.out)) if a.out else os.path.join(repo, "out", "override", "audio")
    new, index, made = out + ".new", {}, {}
    shutil.rmtree(new, ignore_errors=True)
    for name, events in sets.items():
        index[name] = {}
        for event, files in events.items():
            for f, pitch in files:
                if (f, pitch) not in made:
                    x, rate = shape(*fsb(game.read(f)))
                    rel = f"{name}/{os.path.basename(f)[:-4]}.wav"
                    wav(os.path.join(new, rel), x, round(rate * pitch))
                    made[f, pitch] = rel
                index[name].setdefault(event, []).append(made[f, pitch])
    rules = {"ids": {k: [v] for k, v in table["ids"].items()}, "default": [table["default"]], "advisor": ["announcer"],
             "advisorExact": True, "buildings": table["buildings"]}
    for name, what in (("index.json", {"speech": index}), ("voices.json", rules)):
        with open(os.path.join(new, name), "w", encoding="utf-8") as f:
            json.dump(what, f, indent=1)
    shutil.rmtree(out, ignore_errors=True)
    os.rename(new, out)
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(out) for f in fs)
    print(f"{len(index)} voices, {lines} lines from {len(made)} sounds, {size / 1e6:.0f} MB, in {out}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
