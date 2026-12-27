#!/usr/bin/env python3
"""Read the files of an installed copy of Dawn of War III: archives (.sga), meshes and skeletons (.rgm), pictures (.rgt)
and animation packs (.rhka). Used by tools/dow3_glb.py; nothing of that game is part of this repository.

    dow3_files.py <game folder> [text]       list the files in the archives whose path holds text

Needs numpy; pictures need Pillow and texture2ddecoder (comes with UnityPy).
"""
import glob
import os
import struct
import sys
import zlib

import numpy as np


# ------------------------------------------------------------------------------------------------ archives
def archive_folder(game):
    """The game's folder -> its archives folder (Windows: DoW3/archives, the Linux build: share/data/dow3/archives)"""
    game = os.path.expanduser(game)
    for root in (game, os.path.join(game, "share", "data")):
        if not os.path.isdir(root):
            continue
        for d in os.listdir(root):
            for sub in ("archives", "Archives"):
                at = os.path.join(root, d, sub)
                if d.lower() == "dow3" and os.path.isdir(at):
                    return at
    sys.exit(f"no DoW3/archives folder under {game}")


class Game:
    """The files of the art archives by path in lower case with forward slashes. Meshes come in full detail."""

    def __init__(self, folder):
        self.files = {}
        have = {os.path.basename(p).lower(): p for p in glob.glob(os.path.join(glob.escape(archive_folder(folder)), "*"))}
        for name in ("art.sga", "arteldar.sga", "artork.sga", "artspacemarine.sga", "arthigh.sga"):
            if name in have:
                self._index(have[name])

    def _index(self, path):
        with open(path, "rb") as f:
            head = f.read(428)
            if not head.startswith(b"_ARCHIVE"):
                sys.exit(f"{path} is not an archive this script knows")
            toc, size, base = struct.unpack_from("<QIQ", head, 140)
            f.seek(toc)
            b = f.read(size)
        _, _, d0, dirs, f0, _, s0, _ = struct.unpack_from("<8I", b)

        def text(n):
            return b[s0 + n:b.index(b"\0", s0 + n)].decode("latin1")
        for j in range(dirs):
            folder, _, _, first, end = struct.unpack_from("<5I", b, d0 + j * 20)
            for i in range(first, end):
                k, _, pos, stored, real = struct.unpack_from("<IIQII", b, f0 + 34 * i)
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
        kind, tag, version, size, n = struct.unpack_from("<4s4sIII", b, at)
        if kind not in (b"DATA", b"FOLD"):
            raise ValueError(f"no chunk at {at}")
        body = at + 20 + n
        yield Chunk(b, tag.strip(b"\0 ").decode("latin1"), version, body, size,
                    b[at + 20:body].rstrip(b"\0").decode("latin1"), kind == b"FOLD")
        at = body + size


def chunky(b):
    if not b.startswith(b"Relic Chunky"):
        raise ValueError("not a Relic Chunky file")
    root = Chunk(b, "ROOT", 0, 0, 0, "", False)
    root.children = list(chunks(b, 24, len(b)))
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
        return self.b[self.at - n:self.at].decode("latin1")


# ------------------------------------------------------------------------------------------------ meshes (.rgm)
def matrix(v):
    """12 floats (three axes, then the place) -> 4x4 for column vectors"""
    m = np.eye(4)
    m[:3, :] = np.array(v, np.float64).reshape(4, 3).T
    return m


class Mesh:
    """One vertex buffer: parts = [(name, triangles)], a bone table with bind matrices, one material name."""


def read_meshes(b):
    """-> [Mesh] of a .rgm in the game's own space (Y up)"""
    out = []
    for mrgm in chunky(b).children[0].all("MRGM"):
        d = next((c for c in mrgm.children if c.tag == "DATA"), None)
        if d is None:
            continue
        r = Reader(d.data(), 1)
        m = Mesh()
        m.parts = []
        for _ in range(r.u()):
            n = r.u()
            tris = np.frombuffer(r.b, "<u2", n, r.at).astype(np.int64).reshape(-1, 3)
            r.at += 2 * n + 13  # a point and a flag
            m.parts.append((r.text(), tris))
        elements = {}
        at = 0
        for _ in range(r.u()):
            what, _, kind = r.u("3I")
            elements[what] = (at, kind)
            at += {2: 4, 3: 8, 4: 12}[kind]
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
        if 1 not in elements:  # a rigid mesh: all of it on the first entry of its bone table
            m.joints, m.weights = np.zeros((n, 4), np.int64), np.tile([1.0, 0, 0, 0], (n, 1))
        else:
            m.joints = bytes4(1).astype(np.int64)  # weights and normals are stored like colours, blue first
            m.weights = bytes4(2)[:, [2, 1, 0, 3]].astype(np.float64) / 255
        m.normal = bytes4(3)[:, [2, 1, 0]].astype(np.float64) / 127.5 - 1
        r.u()
        m.material = r.text()
        m.bones = []  # (name, bone in model space, its inverse)
        for _ in range(r.u()):
            world, inverse = matrix(r.u("12f")), matrix(r.u("12f"))
            m.bones.append((r.text(), world, inverse))
        out.append(m)
    return out


def read_materials(b):
    """-> {material: {variable: value}} of a .rgm"""
    out = {}
    for mtrl in chunky(b).children[0].all("MTRL"):
        v = {"shader": Reader(mtrl.first("INFO").data()).text()}
        for var in mtrl.all("VAR"):
            r = Reader(var.data())
            name, kind, n = r.text(), r.u(), r.u()
            raw = r.b[r.at:r.at + n]
            v[name] = raw.rstrip(b"\0").decode("latin1").replace("\\", "/") if kind == 9 else raw
        out[mtrl.name] = v
    return out


def read_skeleton(b):
    """-> [(name, parent, local matrix)], parents first"""
    out = []
    for c in chunky(b).children[0].all("BONE"):
        parent = struct.unpack_from("<i", c.data())[0]
        out.append((c.name, parent, matrix(struct.unpack_from("<12f", c.data(), 8))))
    return out


# ------------------------------------------------------------------------------------------------ pictures (.rgt)
def read_picture(b):
    """-> Pillow RGBA image, largest mip"""
    import texture2ddecoder as dec
    from PIL import Image
    root = chunky(b).children[0]
    head, body = root.first("TMAN"), root.first("TDAT").data()
    r = Reader(head.data(), 4)
    w, h = r.u("2I")
    r.at = 24
    kind = r.u()
    r.at = 29
    pieces = r.u()  # tiles of the picture data; each counts the blocks it is stored in
    count = sum(r.u(f"{pieces}I")) if pieces > 1 else r.u()
    data, at = b"", 4
    for _ in range(count):
        real, stored = r.u("2I")
        block = body[at:at + stored]
        at += stored
        data += block if real == stored else zlib.decompress(block)
    if at != len(body):
        raise ValueError("picture data does not add up")
    size = max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * (8 if kind in (18, 19) else 16)
    level, x, y, _ = struct.unpack_from("<4I", data, len(data) - size - 16)
    if (level, x, y) != (0, w, h):
        raise ValueError(f"unknown picture layout, kind {kind}: {level} {x}x{y}, expected {w}x{h}")
    f = {18: dec.decode_bc1, 19: dec.decode_bc1, 22: dec.decode_bc3, 23: dec.decode_bc3, 28: dec.decode_bc7}.get(kind)
    if f is None:
        raise ValueError(f"unknown picture kind {kind}")
    im = Image.frombytes("RGBA", (w, h), f(data[-size:], w, h), "raw", "BGRA")
    im.info["kind"] = kind
    return im


# ------------------------------------------------------------------------------------------------ animations (.rhka)
class Havok:
    """A Havok 2014 packfile, 64 bit: data, links between places in it, and the class of the objects."""

    def __init__(self, b):
        if b[40:50] != b"hk_2014.2.":
            raise ValueError(f"animation file of another Havok version: {b[40:54]}")
        if b[16] != 8:
            raise ValueError("a 32 bit animation file")
        at, sec = b.index(b"__classnames__"), {}
        for i in range(3):
            sec[b[at + 64 * i:at + 64 * i + 19].split(b"\0")[0]] = struct.unpack_from("<7I", b, at + 64 * i + 20)
        base, local, far, virtual, exports, _, end = sec[b"__data__"]
        names = sec[b"__classnames__"][0]
        self.b = b[base:base + end]
        self.link, self.kind = {}, {}
        for p in range(local, far - 7, 8):
            a, to = struct.unpack_from("<ii", self.b, p)
            if a >= 0:
                self.link[a] = to
        for p in range(far, virtual - 11, 12):
            a, _, to = struct.unpack_from("<iii", self.b, p)
            if a >= 0:
                self.link[a] = to
        for p in range(virtual, exports - 11, 12):
            a, _, to = struct.unpack_from("<iii", self.b, p)
            if a >= 0:
                self.kind[a] = b[names + to:b.index(b"\0", names + to)].decode()

    def u(self, p, f="I"):
        r = struct.unpack_from("<" + f, self.b, p)
        return r[0] if len(r) == 1 else r

    def text(self, p):
        p = self.link.get(p)
        return "" if p is None else self.b[p:self.b.index(b"\0", p)].decode("latin1")

    def array(self, p):
        return self.link.get(p), self.u(p + 8) & 0x3FFFFFFF

    def numbers(self, p, n, t):
        return np.frombuffer(self.b, t, n, p)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for name, (path, _, _, real) in sorted(Game(sys.argv[1]).files.items()):
        if len(sys.argv) < 3 or sys.argv[2].lower() in name:
            print(real, os.path.basename(path), name)
