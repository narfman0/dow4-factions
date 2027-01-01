#!/usr/bin/env python3
"""Read the files of an installed copy of Dawn of War II: Retribution: archives (.sga), models (.model), pictures (.dds)
and animation packs (.hkanim). Used by tools/dow2_glb.py; nothing of that game is part of this repository.

    dow2_files.py <game folder> [text]       list the files in the archives whose path holds text

Needs numpy; pictures need Pillow.
"""
import os
import struct
import sys
import zlib

import numpy as np

KINDS = ("data", "multiplayer", "campaign", "laststand", "extra")


# ------------------------------------------------------------------------------------------------ archives
def archive_folder(game):
    """The game's folder -> its archives folder (Windows: GameAssets/Archives, the Linux build: share/data/retribution/...)"""
    game = os.path.expanduser(game)
    for at, dirs, _ in os.walk(game):
        for d in dirs:
            if d.lower() == "archives" and os.path.basename(at).lower() == "gameassets":
                return os.path.join(at, d)
    sys.exit(f"no GameAssets/Archives folder under {game}")


class Game:
    """The files of the archives by path in lower case with forward slashes; a patch archive replaces older files."""

    def __init__(self, folder):
        self.files = {}
        at = archive_folder(folder)
        have = {n.lower(): os.path.join(at, n) for n in os.listdir(at)}
        for i in range(10):
            for kind in KINDS:
                name = f"{i:03}_{kind}.sga"
                if name in have:
                    self._index(have[name])

    def _index(self, path):
        with open(path, "rb") as f:
            head = f.read(196)
            if not head.startswith(b"_ARCHIVE") or struct.unpack_from("<H", head, 8)[0] != 5:
                sys.exit(f"{path} is not an archive this script knows")
            size, base, toc = struct.unpack_from("<3I", head, 172)
            f.seek(toc)
            b = f.read(size)
        _, _, d0, dirs, f0, _, s0, _ = struct.unpack_from("<IHIHIHIH", b)

        def text(n):
            return b[s0 + n:b.index(b"\0", s0 + n)].decode("latin1")
        for j in range(dirs):
            folder, _, _, first, end = struct.unpack_from("<I4H", b, d0 + 12 * j)
            for i in range(first, end):
                k, pos, stored, real, _, _ = struct.unpack_from("<5IH", b, f0 + 22 * i)
                self.files[(text(folder) + "/" + text(k)).replace("\\", "/").strip("/").lower()] = \
                    (path, base + pos, stored, real)

    def read(self, name):
        path, at, stored, real = self.files[name.replace("\\", "/").lower()]
        with open(path, "rb") as f:
            f.seek(at)
            b = f.read(stored)
        return zlib.decompress(b) if stored != real else b


# ------------------------------------------------------------------------------------------------ Relic Chunky
class Chunk:
    def __init__(self, b, tag, version, at, size, name, folder):
        self.b, self.tag, self.version, self.at, self.size, self.name = b, tag, version, at, size, name
        self.children = list(chunks(b, at, at + size)) if folder else []

    def data(self):
        return self.b[self.at:self.at + self.size]

    def all(self, tag):
        for c in self.children:
            if c.tag == tag:
                yield c
            yield from c.all(tag)

    def first(self, tag):
        return next(self.all(tag), None)


def chunks(b, at, end):
    while at < end:
        kind, tag, version, size, n, _, _ = struct.unpack_from("<4s4sIIIII", b, at)
        if kind not in (b"DATA", b"FOLD"):
            raise ValueError(f"no chunk at {at}")
        body = at + 28 + n
        yield Chunk(b, tag.strip(b"\0 ").decode("latin1"), version, body, size,
                    b[at + 28:body].rstrip(b"\0").decode("latin1"), kind == b"FOLD")
        at = body + size


def chunky(b):
    if not b.startswith(b"Relic Chunky"):
        raise ValueError("not a Relic Chunky file")
    root = Chunk(b, "ROOT", 0, 0, 0, "", False)
    root.children = list(chunks(b, 36, len(b)))
    return root


class Reader:
    def __init__(self, b, at=0):
        self.b, self.at = b, at

    def u(self, f="I"):
        r = struct.unpack_from("<" + f, self.b, self.at)
        self.at += struct.calcsize("<" + f)
        return r[0] if len(r) == 1 else r

    def text(self):
        n = self.u()
        self.at += n
        return self.b[self.at - n:self.at].rstrip(b"\0").decode("latin1")


# ------------------------------------------------------------------------------------------------ models (.model)
def matrix(v):
    """12 floats (three axes, then the place) -> 4x4 for column vectors"""
    m = np.eye(4)
    m[:3, :] = np.array(v, np.float64).reshape(4, 3).T
    return m


class Mesh:
    """One vertex buffer: parts = [(name, triangles)], a bone table with bind matrices, one material name."""


def read_meshes(b, state="healthy", least=False):
    """-> [Mesh] of a .model in the game's own space (Y up), the most detailed ones of the undamaged unit; least = the coarsest ones that are in the file.
    The levels have numbers with gaps (0 and 2, 0 and 1); a mesh with one level only gives that one. Mesh.level says which."""
    out = []
    groups = [g for top in chunky(b).children[0].children if top.tag == "MESH"
              for mgrp in top.children for g in mgrp.children if g.tag == "MESH"]
    for g in [g for g in groups if g.name.lower() == state] or groups[:1]:
        lods = [(struct.unpack_from("<I", imod.children[0].data())[0], imod)
                for imod in g.all("IMOD") if imod.children and imod.children[0].tag == "DATA"]
        best = (max if least else min)((n for n, _ in lods), default=0)
        for sub in [s for n, imod in lods if n == best for s in imod.children if s.tag == "MESH"]:
            trim = sub.first("TRIM")
            if trim is None:
                continue
            r, m = Reader(trim.first("DATA").data()), Mesh()
            m.level = best
            elements, at = {}, 0
            for _ in range(r.u()):
                what, _, kind = r.u("3I")
                elements[what] = (at, kind)
                at += {2: 4, 3: 8, 4: 12, 14: 4}[kind]
            n, stride = r.u("2I")
            if stride != at:
                raise ValueError(f"vertex layout {elements} does not fill {stride} bytes")
            raw = np.frombuffer(r.b, "u1", n * stride, r.at).reshape(n, stride)
            r.at += n * stride

            def floats(what, k):
                return raw[:, elements[what][0]:elements[what][0] + 4 * k].copy().view("<f4").reshape(n, k)

            def bytes4(what):
                return raw[:, elements[what][0]:elements[what][0] + 4]
            m.pos, m.uv = floats(0, 3).astype(np.float64), floats(8, 2).astype(np.float64)
            if 1 in elements and 2 in elements:  # weights and normals are stored like colours, blue first
                m.joints = bytes4(1).astype(np.int64)
                m.weights = bytes4(2)[:, [2, 1, 0, 3]].astype(np.float64) / 255
            else:  # a rigid mesh: all of it on the first entry of its bone table
                m.joints, m.weights = np.zeros((n, 4), np.int64), np.tile([1.0, 0, 0, 0], (n, 1))
            m.normal = bytes4(3)[:, [2, 1, 0]].astype(np.float64) / 127.5 - 1 if elements[3][1] == 2 else \
                floats(3, 3).astype(np.float64)
            r.u()
            count = r.u()
            r.u("2I")
            m.parts = [(sub.name or "mesh", np.frombuffer(r.b, "<u2", count, r.at).astype(np.int64).reshape(-1, 3))]
            r.at += 2 * count
            m.material = r.text()
            m.bones = []  # (name, bone in model space, its inverse)
            for _ in range(r.u()):
                world, inverse = matrix(r.u("12f")), matrix(r.u("12f"))
                m.bones.append((r.text().lower(), world, inverse))
            if not m.bones:  # hangs on nothing: stands where the model stands
                m.bones, m.joints = [("identity", np.eye(4), np.eye(4))], np.zeros_like(m.joints)
            out.append(m)
    return out


def read_materials(b):
    """-> {material: {variable: value}} of a .model"""
    out = {}
    for mtrl in chunky(b).children[0].all("MTRL"):
        v = {"shader": Reader(mtrl.first("INFO").data()).text()}
        for var in mtrl.all("VAR"):
            r = Reader(var.data())
            name, kind, n = r.text(), r.u(), r.u()
            raw = r.b[r.at:r.at + n]
            v[name.lower()] = raw.rstrip(b"\0").decode("latin1").replace("\\", "/") if kind == 9 else raw
        out[mtrl.name] = v
    return out


def read_skeleton(b):
    """-> [(name, parent, local matrix)], parents first"""
    return [(c.name.lower(), struct.unpack_from("<i", c.data())[0], matrix(struct.unpack_from("<12f", c.data(), 8)))
            for c in chunky(b).children[0].all("BONE")]


# ------------------------------------------------------------------------------------------------ animations (.hkanim)
def read_pack(b):
    """-> {set/clip: Havok file} of a .hkanim"""
    out = {}
    for haws in chunky(b).all("HAWS"):
        r = Reader(haws.data())
        names = [r.text() for _ in range(r.u())]
        for n in names:
            size = r.u()
            if size:
                out[n.replace("\\", "/").lower()] = r.b[r.at:r.at + size]
            r.at += size
    return out


class Havok:
    """A Havok 4.5.1 packfile, 32 bit: data, links between places in it, and the class of the objects."""

    def __init__(self, b):
        if b[40:51] != b"Havok-4.5.1":
            raise ValueError(f"animation file of another Havok version: {b[40:54]}")
        sec = {}
        for i in range(struct.unpack_from("<i", b, 20)[0]):
            h = 64 + 48 * i
            sec[b[h:h + 19].split(b"\0")[0]] = struct.unpack_from("<7I", b, h + 20)
        base, local, far, virtual, exports, _, _ = sec[b"__data__"]
        names = sec[b"__classnames__"][0]
        self.b, self.link, self.kind = b[base:base + local], {}, {}
        for p in range(base + local, base + far - 7, 8):
            a, to = struct.unpack_from("<ii", b, p)
            if a >= 0:
                self.link[a] = to
        for p in range(base + far, base + virtual - 11, 12):
            a, _, to = struct.unpack_from("<iii", b, p)
            if a >= 0:
                self.link[a] = to
        for p in range(base + virtual, base + exports - 11, 12):
            a, _, to = struct.unpack_from("<iii", b, p)
            if a >= 0:
                self.kind[a] = b[names + to:b.index(b"\0", names + to)].decode()

    def u(self, p, f="I"):
        r = struct.unpack_from("<" + f, self.b, p)
        return r[0] if len(r) == 1 else r

    def text(self, p):
        p = self.link.get(p)
        return "" if p is None else self.b[p:self.b.index(b"\0", p)].decode("latin1")

    def numbers(self, p, n, t):
        return np.frombuffer(self.b, t, n, p)

    def the(self, kind):
        return next((a for a, k in self.kind.items() if k == kind), None)

    # -------------------------------------------------------------------------------------------- one clip
    def clip(self):
        """-> [bone names], [parents], rest [bones, 12], length in seconds, values [frames, bones, 12], added on top of
        another clip?   The 12: place xyz_, turn xyzw, size xyz_, each bone against its parent."""
        s, bind = self.the("hkSkeleton"), self.the("hkAnimationBinding")
        if bind is None:
            raise ValueError("no animation in it")
        n = self.u(s + 16)
        table = self.link[s + 12]
        names = [self.text(self.link[table + 4 * i]) for i in range(n)]
        parents = self.numbers(self.link[s + 4], n, "<i2").tolist()
        rest = self.numbers(self.link[s + 20], 12 * n, "<f4").reshape(n, 12).astype(np.float64)
        anim = self.link[bind]
        length, tracks = self.u(anim + 12, "f"), self.u(anim + 16)
        at = self.link.get(bind + 4)
        bones = self.numbers(at, tracks, "<i2") if at is not None and self.u(bind + 8) == tracks else np.arange(tracks)
        if self.kind[anim] == "hkDeltaCompressedSkeletalAnimation":
            got = self._delta(anim, tracks)
        elif self.kind[anim] == "hkInterleavedSkeletalAnimation":
            count = self.u(anim + 36)
            got = self.numbers(self.link[anim + 32], 12 * count, "<f4").reshape(-1, tracks, 12).astype(np.float64)
        else:
            raise ValueError(f"animation of an unknown kind, {self.kind[anim]}")
        values = np.tile(rest, (len(got), 1, 1))
        values[:, bones] = got
        return names, parents, rest, length, values, self.u(bind + 12, "b") != 0

    def _delta(self, a, tracks):
        """Every channel that moves: blocks of frames, each one whole float and then 8 bit steps to the next frame. What
        moves, what stands still and what is zero (size: one) is in 16 bits per bone."""
        frames, block = self.u(a + 32, "2I")
        bits, whole = self.u(a + 40, "2B")
        moving, low, span, width, q, stored, mask, _, fixed, _ = self.u(a + 44, "10I")
        buf = self.link[a + 92]
        v = np.zeros((frames, tracks, 12))
        v[..., 7] = 1
        v[..., 8:11] = 1
        run = np.zeros((frames, moving))
        if moving:
            if bits != 8 or whole != 1 or set(self.numbers(buf + width, moving, "u1").tolist()) != {8}:
                raise ValueError("animation steps are not 8 bit")
            low, span = (self.numbers(buf + p, moving, "<f4").astype(np.float64) for p in (low, span))
            at, first = buf + q, 0
            while first < frames:
                n = min(block, frames - first)
                raw = self.numbers(at, moving * (n + 3), "u1").reshape(moving, n + 3)
                head = raw[:, :4].copy().view("<f4")[:, 0].astype(np.float64)
                steps = low[:, None] + span[:, None] * raw[:, 4:] / 255
                run[first] = head
                run[first + 1:first + n] = (head[:, None] + np.cumsum(steps, 1)).T
                at += moving * (n + 3)
                first += n
            if at != buf + q + stored:
                raise ValueError("animation data does not add up")
        flags = self.numbers(buf + mask, tracks, "<u2")
        still, m, f = self.numbers(buf + fixed, (self.u(a + 96) - fixed) // 4, "<f4"), 0, 0
        #        first bit of the moving parts, how many, bit for "stands still", place in the 12
        for t in range(tracks):
            w = int(flags[t])
            for first, count, bit, to in ((6, 3, 0, 0), (9, 4, 2, 4), (13, 3, 4, 8)):
                moves = [w >> (first + count - 1 - k) & 1 for k in range(count)]  # x is the highest bit
                if not any(moves) and not w >> bit & 1:
                    continue
                for k in range(count):
                    if moves[k]:
                        v[:, t, to + k] = run[:, m]
                        m += 1
                    else:
                        v[:, t, to + k] = still[f]
                        f += 1
        if m != moving:
            raise ValueError(f"{m} moving channels found, {moving} stored")
        return v


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for name, (path, _, _, real) in sorted(Game(sys.argv[1]).files.items()):
        if len(sys.argv) < 3 or sys.argv[2].lower() in name:
            print(real, os.path.basename(path), name)
