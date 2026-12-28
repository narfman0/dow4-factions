#!/usr/bin/env python3
"""die_check.py [--all] <pack repo>...: where the death clips of a pack's commanders (--all: of every unit) end.

A fallen commander lies on the field until he is revived, so his `die` clip must end on the floor: a demon that falls
out of the sky ends under it in the source games, and one without a clip stands. Reads the built out/models/*.tyrm.
Prints, per clip, the lowest and the highest point of the last frame as shares of the standing height; "UNDER" when more
than half of the body is below the floor, "SINKS" below 15 %, "STANDS" when it ends higher than 85 %, "NONE" without a clip."""
import gzip
import json
import os
import re
import struct
import sys

import numpy as np


def loads(f):
    s = open(f, encoding="utf-8").read()
    s = re.sub(r"^\s*//.*$", "", s, flags=re.M)
    s = re.sub(r"(?<=[\s,{\[\]}\"0-9])//[^\"\n]*$", "", s, flags=re.M)
    return json.loads(re.sub(r",(\s*[}\]])", r"\1", s))


class Tyrm:
    def __init__(self, path):
        raw = open(path, "rb").read()
        self.b = gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw
        self.p = 8
        assert self.b[:4] == b"TYRM"
        n = self.u32()
        self.parent, rest = [], []
        for _ in range(n):
            self.text()
            self.parent.append(struct.unpack_from("<i", self.b, self.p)[0])
            self.p += 4 + 40
        for _ in range(self.u32()):
            self.text()
            k = self.u32()
            self.p += k
        v = self.u32()
        self.pos = self.arr("<f4", 3 * v).reshape(-1, 3)
        self.p += 12 * v + 8 * v
        self.ji = self.arr("<u2", 4 * v).reshape(-1, 4)
        self.jw = self.arr("<f4", 4 * v).reshape(-1, 4)
        self.bind = self.arr("<f4", 16 * n).reshape(n, 4, 4).transpose(0, 2, 1)
        for _ in range(self.u32()):
            self.p += 4
            k = self.u32()
            self.p += 4 * k
        self.p += 24
        self.clips = {}
        for _ in range(self.u32()):
            name = self.text()
            fps, frames = struct.unpack_from("<fI", self.b, self.p)
            self.p += 9
            self.clips[name] = (fps, self.arr("<f4", frames * n * 10).reshape(frames, n, 10))

    def u32(self):
        self.p += 4
        return struct.unpack_from("<I", self.b, self.p - 4)[0]

    def text(self):
        k = struct.unpack_from("<H", self.b, self.p)[0]
        self.p += 2 + k
        return self.b[self.p - k:self.p].decode()

    def arr(self, t, k):
        a = np.frombuffer(self.b, t, k, self.p)
        self.p += a.nbytes
        return a

    def heights(self, clip, frame):
        """Height above the floor of every (7th) vertex in one frame."""
        q = self.clips[clip][1][frame]
        w = np.zeros((len(q), 4, 4))
        for j, r in enumerate(q):
            x, y, z, s = r[3:7] / max(1e-9, np.linalg.norm(r[3:7]))
            m = np.eye(4)
            m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * s), 2 * (x * z + y * s)], [2 * (x * y + z * s), 1 - 2 * (x * x + z * z), 2 * (y * z - x * s)],
                                  [2 * (x * z - y * s), 2 * (y * z + x * s), 1 - 2 * (x * x + y * y)]]) * r[7:10]
            m[:3, 3] = r[:3]
            w[j] = m if self.parent[j] < 0 else w[self.parent[j]] @ m
        s = w @ self.bind
        v = np.c_[self.pos[::7], np.ones(len(self.pos[::7]))]
        return sum(np.einsum("ij,ij->i", s[self.ji[::7, k], 1], v) * self.jw[::7, k] for k in range(4))


def main():
    every = "--all" in sys.argv
    bad = 0
    for repo in [a for a in sys.argv[1:] if not a.startswith("--")]:
        name = os.path.basename(os.path.abspath(repo))
        models = loads(os.path.join(repo, "pack", "mapping.json"))["models"]
        heroes = list(dict.fromkeys(h["card"] for h in loads(os.path.join(repo, "pack", "pack.json")).get("heroes", []) if h.get("card") in models))
        for m in [k for k in models if not k.startswith("bld_")] if every else heroes:
            f = os.path.join(repo, "out", "models", m + ".tyrm")
            if not os.path.exists(f):
                f = os.path.join(repo, "out", "tyrm", m + ".tyrm")
            die = models[m].get("die") or []
            if not die or not os.path.exists(f):
                print(f"{name:24} {m:20} {'NONE' if not die else 'not built'}")
                bad += not die
                continue
            t = Tyrm(f)
            idle = [c for c in models[m].get("idle", []) if c in t.clips]
            y = t.heights(idle[0], 0) if idle else t.pos[:, 1]
            top = np.percentile(y, 98) or 1
            for c in die:
                if c not in t.clips:
                    print(f"{name:24} {m:20} {c}: not in the model")
                    bad += 1
                    continue
                e = t.heights(c, -1) / top
                lo, mid, hi = np.percentile(e, (1, 50, 98))
                word = "UNDER" if mid < 0 else "SINKS" if lo < -.15 else "STANDS" if hi > .85 else "ok"
                bad += word != "ok"
                print(f"{name:24} {m:20} {c:16} low {lo:5.2f} middle {mid:5.2f} high {hi:5.2f}  {word}")
    print(f"{bad} to look at")


if __name__ == "__main__":
    main()
