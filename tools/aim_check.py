#!/usr/bin/env python3
"""Do the guns named in a pack's mapping.json ("aim") look ahead in the pose the plugin takes as their zero?

    aim_check.py <pack repo> [--override] [model ...]        --override: the local stand-ins in out/override

The plugin (plugin/Combat.cs, class Aim) turns a gun by the angle between the model's front and the target, starting
from the first frame of the firing clip, else of the idle clip, else the bind pose. That is right only when the gun
points along the model's front (+z) there. For every "aim" entry this poses the runtime model (out/models/*.tyrm) and
prints where the part's far end lies as seen from its joint: 0 = ahead, 90 = to the right, 180 = behind. `long` says how
much longer than wide the part is: under about 1.5 the direction means little (a round turret, a pair of guns side by
side), look at a picture then. Exit code 1 when a clearly long part looks elsewhere or a joint is missing.
"""
import gzip
import json
import os
import re
import struct
import sys

import numpy as np


def load(path):
    b = gzip.open(path).read()
    o = 8

    def u32():
        nonlocal o
        o += 4
        return struct.unpack_from("<I", b, o - 4)[0]

    def text():
        nonlocal o
        n = struct.unpack_from("<H", b, o)[0]
        o += 2 + n
        return b[o - n:o].decode()

    def arr(kind, n):
        nonlocal o
        a = np.frombuffer(b, kind, n, o)
        o += a.nbytes
        return a
    names, parents, rest = [], [], []
    for _ in range(u32()):
        names.append(text())
        parents.append(int(arr("<i4", 1)[0]))
        rest.append(arr("<f4", 10))
    for _ in range(u32()):
        text()
        size = u32()  # (not o += u32(): the old o would be added to)
        o += size
    nv, nj = u32(), len(names)
    pos = arr("<f4", nv * 3).reshape(-1, 3)
    arr("<f4", nv * 5)
    idx = arr("<u2", nv * 4).reshape(-1, 4)
    wgt = arr("<f4", nv * 4).reshape(-1, 4)
    bind = arr("<f4", nj * 16).reshape(-1, 4, 4).transpose(0, 2, 1)
    for _ in range(u32()):
        o += 4
        size = 4 * u32()
        o += size
    o += 24
    clips = {}
    for _ in range(u32()):
        n = text()
        _fps, frames, _loop = struct.unpack_from("<fIB", b, o)
        o += 9
        clips[n.lower()] = arr("<f4", frames * nj * 10).reshape(frames, nj, 10)
    return names, parents, np.array(rest), pos, idx, wgt, bind, clips


def worlds(parents, pose):
    out = []
    for i, (px, py, pz, x, y, z, w, sx, sy, sz) in enumerate(pose):
        m = np.eye(4)
        m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                              [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                              [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array([sx, sy, sz])
        m[:3, 3] = (px, py, pz)
        out.append(m if parents[i] < 0 else out[parents[i]] @ m)
    return np.array(out)


def look(model, spec, part):
    """-> (pose used, angle of the far end or None, how long the part is for its width)"""
    names, parents, rest, pos, idx, wgt, bind, clips = model
    src = next((c for c in spec.get("fire", []) + spec.get("idle", []) if c.lower() in clips), None)
    w = worlds(parents, clips[src.lower()][0] if src else rest)
    skin = w @ bind
    j = names.index(next((p for p in part.get("pitch", []) if p in names), part["yaw"]))
    below = np.zeros(len(names), bool)
    for i in range(len(names)):
        k = i
        while k >= 0 and k != j:
            k = parents[k]
        below[i] = k == j
    use = (below[idx] * wgt).sum(1) > 0.5
    if not use.any():
        return src, None, 0
    v = np.concatenate([pos[use], np.ones((use.sum(), 1))], 1)
    p = sum(wgt[use][:, c:c + 1] * np.einsum("nij,nj->ni", skin[idx[use][:, c]], v)[:, :3] for c in range(4))
    flat = (p - w[j][:3, 3])[:, [0, 2]]
    far = np.hypot(*flat.T)
    end = flat[far > far.max() * 0.9].mean(0)
    # as long as it is along that direction against across it
    d = end / max(np.hypot(*end), 1e-9)
    along, across = np.ptp(flat @ d), np.ptp(flat @ np.array([-d[1], d[0]]))
    return src, float(np.degrees(np.arctan2(end[0], end[1]))), float(along / max(across, 1e-6))


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    over = "--override" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--override"]
    repo, only = args[0], set(args[1:])
    text = re.sub(r"^\s*//.*$", "", open(os.path.join(repo, "pack", "mapping.json")).read(), flags=re.M)
    bad = 0
    for name, spec in json.loads(text)["models"].items():
        path = os.path.join(repo, "out", "models", (spec.get("file") or name) + ".tyrm")
        if over:
            path = os.path.join(repo, "out", "override", "models", name + ".tyrm")
            if not os.path.exists(path):
                continue
            spec = dict(spec, **json.load(open(path[:-5] + ".json")))
        if not spec.get("aim") or only and name not in only:
            continue
        if not os.path.exists(path):
            print(f"{name}: not built")
            continue
        m = load(path)
        for part in spec["aim"]:
            lost = [n for n in [part["yaw"]] + part.get("pitch", []) if n not in m[0]]
            if lost:
                bad += 1
                print(f"{name}: NO JOINT {', '.join(lost)}")
                if part["yaw"] in lost:
                    continue
            src, angle, long = look(m, spec, part)
            if angle is None:
                bad += 1
                print(f"{name}: {part['yaw']} moves nothing")
                continue
            off = abs((angle - part.get("front", 0) + 180) % 360 - 180)
            wrong = off > 25 and long > 1.5
            bad += wrong
            print(f"{name}: {part['yaw']} looks {angle:+.0f} degrees, long {long:.1f}, pose {src or 'bind'}{'   <-- NOT AHEAD' if wrong else ''}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
