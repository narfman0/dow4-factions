#!/usr/bin/python3
"""Ground speed of the walk clips of a pack's built models: the value for "moveSpeed" in mapping.json. Without the game.

    leg_speed.py <pack repo> [model ...] [--override] [--height M] [--joints] [--runs <folder of test runs>]

For every model of pack/mapping.json with a "move" clip and a file in out/models: how fast the planted foot goes back under
the body, at the model's size in the game, is the speed the clip was made for. The plugin plays the clip at unit speed /
moveSpeed, so with a wrong value the feet slide and the legs race. A model without the value counts as 3 m/s, while most run
clips are made for 4 to 12.

Columns: ground = measured, set = moveSpeed in the table (- = none), and a word when something is to be done:
  WRITE     no moveSpeed: write the measured value (into mapping.json and the "mapping" block of sources.json)
  DIFFERS   set and measured are more than 1.25x apart
  BY EYE    no foot found, or the numbers of a step do not fit together (flyers, robes, crawlers): look at it with --joints.
            A model that floats gets its unit's run speed, then the clip runs at its own pace.
  slow clip the clip is made for 3.3 m/s or less: with the true value the legs go faster than with 3. Decide by eye.

--override  the local stand-ins of out/override/models instead (their .json, then the pack's entry)
--height M  the model's height in the game, when mapping.json has none and no test run logged it
--joints    also list the lowest joints: height, travel, median and 90th percentile of the backward speed near the ground
Needs numpy (/usr/bin/python3).
"""
import argparse
import glob
import gzip
import json
import os
import re
import struct

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FOOT = re.compile(r"foot|ankle|hoof|toe|calf|shin|lowerleg|leg", re.I)
DEFAULT = 3.0      # plugin/Mapping.cs MoveSpeed
SLOW = 3.3
HEIGHT = re.compile(rb"height (\w+)/([\w-]+) on (\S+): donor [\d.]+ x fit [\d.]+ = ([\d.]+)")


def load_jsonc(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path, encoding="utf-8").read(), flags=re.M))


def load(path):
    """A .tyrm (tools/glb2tyrm.py): joint names, parents, height, {clip: (fps, frames x joints x 10: place, turn, scale)}"""
    b, o = gzip.open(path, "rb").read(), 8

    def num(fmt):
        nonlocal o
        v = struct.unpack_from("<" + fmt, b, o)[0]
        o += struct.calcsize(fmt)
        return v

    def text():
        nonlocal o
        n = num("H")
        o += n
        return b[o - n:o].decode()

    if b[:4] != b"TYRM":
        raise ValueError(f"{path} is no .tyrm file")
    names, parents, clips = [], [], {}
    joints = num("I")
    for _ in range(joints):
        names.append(text())
        parents.append(num("i"))
        o += 40
    for _ in range(num("I")):      # pictures
        text()
        n = num("I")
        o += n
    n = num("I")                   # vertices
    o += n * 56 + 64 * joints
    for _ in range(num("I")):      # parts
        num("i")
        n = num("I")
        o += 4 * n
    box = np.frombuffer(b, np.float32, 6, o)
    o += 24
    for _ in range(num("I")):
        name, fps, frames = text(), num("f"), num("I")
        o += 1
        n = frames * joints * 10
        clips[name] = (fps, np.frombuffer(b, np.float32, n, o).reshape(frames, joints, 10).astype(float))
        o += 4 * n
    return names, parents, float(box[4] - box[1]), clips


def places(parents, d):
    """Joint places in the model's space, frames x joints x 3."""
    P, Q, S = {}, {}, {}

    def turn(q, v):
        t = 2 * np.cross(q[:, :3], v)
        return v + q[:, 3:] * t + np.cross(q[:, :3], t)

    def go(j):
        if j in P:
            return
        p, q, s, k = d[:, j, :3], d[:, j, 3:7], d[:, j, 7:10], parents[j]
        if k >= 0:
            go(k)
            a = Q[k]
            p = P[k] + turn(a, p * S[k])
            s = S[k] * s
            q = np.concatenate([a[:, 3:] * q[:, :3] + q[:, 3:] * a[:, :3] + np.cross(a[:, :3], q[:, :3]),
                                a[:, 3:] * q[:, 3:] - (a[:, :3] * q[:, :3]).sum(1, keepdims=True)], 1)
        P[j], Q[j], S[j] = p, q, s

    for j in range(len(parents)):
        go(j)
    return np.stack([P[j] for j in range(len(parents))], 1)


def ground(names, P, fps):
    """(ground speed, do the numbers of a step fit together, foot) or None: median backward speed of the legs' joints near the floor."""
    n = len(P)
    if n < 6:
        return None
    lo, tall = P[:, :, 1].min(), P[:, :, 1].max() - P[:, :, 1].min()
    legs = [(np.ptp(P[:, j, 2]), j, P[:, j, 1].min()) for j, name in enumerate(names) if FOOT.search(name)]
    if not legs:
        return None
    floor = min(y for _, _, y in legs)
    legs = sorted((x for x in legs if x[2] < floor + 0.12 * tall and x[0] > 0.02 * tall), reverse=True)[:4]
    if not legs:
        return None
    speed, beat = [], []
    for _, j, _ in legs:
        y, z = P[:, j, 1], P[:, j, 2]
        low = y[:-1] < y.min() + 0.15 * np.ptp(y) + 0.01
        speed.append(np.median(-np.diff(z)[low] * fps))
        beat.append((np.argmax(np.abs(np.fft.rfft(z[:-1] - z[:-1].mean()))[1:]) + 1) * fps / (n - 1))
    v, steps = float(np.median(speed)), float(np.median(beat))
    ratio = v / (legs[0][0] * steps)      # a step's length against the leg's swing: 2 for a walk, up to 4 for a run
    return v, 1.5 <= ratio <= 4.5 and v > 1, names[legs[0][1]]


def heights(roots, pid):
    """{model: height} as the newest test runs logged it (models that take their donor's height)"""
    out = {}
    for f in sorted((f for r in roots for f in glob.glob(os.path.join(r, "*", "factions", "factions.log"))), key=os.path.getmtime):
        for p, model, on, h in HEIGHT.findall(open(f, "rb").read()):
            if p.decode() == pid and not on.startswith(b"bdg"):
                out.setdefault(model.decode(), {})[on] = float(h)
    return {m: float(np.median(list(v.values()))) for m, v in out.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("models", nargs="*")
    ap.add_argument("--override", action="store_true")
    ap.add_argument("--height", type=float)
    ap.add_argument("--joints", action="store_true")
    ap.add_argument("--runs", action="append")
    a = ap.parse_args()
    pack = os.path.join(a.repo, "pack")
    pid = load_jsonc(os.path.join(pack, "pack.json"))["id"]
    table = load_jsonc(os.path.join(pack, "mapping.json"))["models"]
    logged = heights(a.runs or [os.path.join(HERE, "..", "out", "runs"), os.path.join(HERE, "..", "..", "dow4-factions", "out", "runs")], pid)
    folder = os.path.join(a.repo, "out", "override" if a.override else "", "models")
    todo = 0
    print(f"{'model':24}{'clip':32}{'height':>7}{'ground':>8}{'set':>6}")
    for name, spec in table.items():
        if a.models and name not in a.models:
            continue
        path = os.path.join(folder, name + ".tyrm" if a.override else spec.get("file", name + ".tyrm"))
        if not os.path.exists(path):
            if a.models:
                print(f"{name:24}no file {path}")
            continue
        own = os.path.join(folder, name + ".json")
        if a.override and os.path.exists(own):
            spec = dict(spec, **load_jsonc(own))
        names, parents, tall, clips = load(path)
        clip = next((c for c in spec.get("move", []) if c in clips), None)
        if not clip:
            continue
        h, sure = a.height or spec.get("height") or logged.get(name), True
        if not h:
            h, sure = tall, False
        fps, d = clips[clip]
        P = places(parents, d) * (h / tall)
        got, have = ground(names, P, fps), spec.get("moveSpeed")
        if not got or not got[1]:
            word = "BY EYE" if have is None else ""
        elif have is None:
            word = "slow clip" if got[0] <= SLOW else "WRITE"
        else:
            word = "" if max(have / got[0], got[0] / have) <= 1.25 else "slow clip" if got[0] <= SLOW and have == DEFAULT else "DIFFERS"
        todo += word in ("WRITE", "BY EYE", "DIFFERS")
        shown = "-" if have is None else f"{have:g}"
        print(f"{name:24}{clip:32}{h:7.2f}{f'{got[0]:.2f}' if got and got[1] else '?':>8}{shown:>6}  {word}" + ("" if sure else "  (height unknown: give --height)"))
        if a.joints:
            y, back = P[:-1, :, 1], -np.diff(P[:, :, 2], axis=0) * fps
            for j in np.argsort(y.min(0))[:8]:
                low = y[:, j] < y[:, j].min() + 0.2 * np.ptp(y[:, j]) + 0.01
                print(f"    {names[j]:28} lowest {y[:, j].min():5.2f}  up {np.ptp(y[:, j]):5.2f}  swing {np.ptp(P[:, j, 2]):5.2f}  "
                      f"back near the ground {np.median(back[low, j]):6.2f}  fastest {np.percentile(back[:, j], 90):6.2f}")
    print(f"SUMMARY {pid}: {todo} to do")


if __name__ == "__main__":
    main()
