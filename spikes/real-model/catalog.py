"""Reads and writes an Addressables content catalog in the binary form (catalog_*.bin, version 2).

The format was read off the game's own catalog_base.bin. Every value is found by its offset; an array has its
byte length in the four bytes before it. Strings: bit 31 of the offset = UTF-16, bit 30 = a chain of pieces.
"""
import struct, sys

NONE = 0xFFFFFFFF


class Catalog:
    def __init__(self, path):
        self.b = open(path, "rb").read()
        self.magic, self.version, self.keys, self.idoff, self.instprov, self.sceneprov, self.init, self.hash = \
            struct.unpack_from("<2i6I", self.b, 0)
        self._s = {}

    def u32(self, off, n=1):
        return struct.unpack_from(f"<{n}I", self.b, off)

    def array(self, off):
        n, = self.u32(off - 4)
        return self.u32(off, n // 4)

    def raw(self, off):
        n, = self.u32(off - 4)
        return self.b[off:off + n]

    def string(self, off, sep="/"):
        if off == NONE:
            return None
        k = (off, sep)
        if k in self._s:
            return self._s[k]
        uni, dyn, o = off & 0x80000000, off & 0x40000000, off & 0x3FFFFFFF
        if dyn:
            parts, cur = [], o
            while cur != NONE:
                sid, nxt = self.u32(cur, 2)
                parts.append(self.string(sid))
                cur = nxt
            r = sep.join(reversed(parts))
        else:
            r = self.raw(o).decode("utf-16le" if uni else "ascii")
        self._s[k] = r
        return r

    def obj(self, off):
        """a key or other value with its type in front"""
        t, o = self.u32(off, 2)
        return self.type(t), o

    def type(self, off):
        a, c = self.u32(off, 2)
        return self.string(a, "."), self.string(c, ".")

    def entries(self):
        a = self.array(self.keys)
        return [(a[i], a[i + 1]) for i in range(0, len(a), 2)]

    def location(self, off):
        pk, iid, prov, deps, dhash, extra, typ = struct.unpack_from("<4Ii2I", self.b, off)
        return dict(key=pk, id=iid, prov=prov, deps=deps, dhash=dhash, extra=extra, type=typ)


class Writer:
    def __init__(self): self.b = bytearray(); self.s = {}; self.t = {}
    def raw(self, data): o = len(self.b); self.b += data; return o
    def arr(self, data): self.b += struct.pack("<I", len(data)); return self.raw(data)
    def u32s(self, v): return self.arr(struct.pack(f"<{len(v)}I", *v))
    def string(self, s):
        if s is None: return NONE
        if s not in self.s: self.s[s] = self.arr(s.encode("ascii"))
        return self.s[s]
    def type(self, asm, cls):
        if (asm, cls) not in self.t: self.t[asm, cls] = self.raw(struct.pack("<2I", self.string(asm), self.string(cls)))
        return self.t[asm, cls]


CORE, ANIM = "UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null", "UnityEngine.AnimationModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
KINDS = {"go": (CORE, "UnityEngine.GameObject"), "lying": (CORE, "UnityEngine.GameObject"), "clip": (ANIM, "UnityEngine.AnimationClip"), "mask": (ANIM, "UnityEngine.AvatarMask"),
         "paint": ("KingArt.Dow.ArmyPainter.Runtime, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null", "KingArt.Dow.ArmyPainter.ArmyPainterModelData")}


def write_catalog(out, name, stock, bundle, assets, needs, needs_all, library):
    """assets: (path in the bundle, GUID, kind). Stock bundles they need are listed just as the game's catalog has them."""
    import hashlib, os
    w = Writer(); head = w.raw(b"\0" * 32)
    sb = {}
    for k, l in stock.entries():
        L = stock.location(stock.array(l)[0])
        if L["extra"] != NONE and stock.string(L["key"]) not in sb: sb[stock.string(L["key"])] = L
    some = next(iter(sb.values())); btype = stock.type(some["type"]); otype = stock.type(stock.u32(some["extra"])[0])
    common = stock.u32(stock.u32(some["extra"], 2)[1] + 16)[0]; common = stock.b[common:common + 8]
    bprov, aprov = "UnityEngine.ResourceManagement.ResourceProviders.AssetBundleProvider", "UnityEngine.ResourceManagement.ResourceProviders.BundledAssetProvider"
    st, keys, locs = w.type("mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089", "System.String"), [], {}
    k0 = stock.entries()[0][0]; st = w.type(*stock.type(stock.u32(k0)[0]))
    def key(s, where): o = w.raw(struct.pack("<2I", w.string(s), ord("."))); keys.append((w.raw(struct.pack("<2I", st, o)), w.u32s(where)))
    def loc(k, i, prov, deps, extra, typ): return w.raw(struct.pack("<4Ii2I", w.string(k), w.string(i), w.string(prov), deps, 0, extra, typ))
    def bloc(file, iid, h, bname, crc, size, com):
        d = w.raw(struct.pack("<5I", w.raw(h), w.string(bname), crc, size, w.raw(com))); return loc(file, iid, bprov, NONE, w.raw(struct.pack("<2I", w.type(*otype), d)), w.type(*btype))
    data = open(bundle, "rb").read(); f = os.path.basename(bundle)
    locs[f] = bloc(f, "{AddressablesPaths.GameDataPath}\\Addressables\\" + name + "\\" + f, hashlib.md5(data).digest(), name.lower(), 0, len(data), common)
    for n in sorted({x for v in needs.values() for x in v} | set(needs_all)):
        L = sb[n]; o = stock.u32(L["extra"], 2)[1]; h, bn, crc, size, com = stock.u32(o, 5)
        locs[n] = bloc(n, stock.string(L["id"]), stock.b[h:h + 16], stock.string(bn), crc, size, stock.b[com:com + 8])
    for path, g, kind in assets:
        dep = [f] + [x for x in needs.get(kind, needs_all if kind == "go" else [])]
        L = loc(path, path, aprov, w.u32s([locs[x] for x in dep]), NONE, w.type(*KINDS[kind])); key(path, [L]); key(g, [L])
    for n, L in locs.items():
        if n == f: key(n, [L])
    def provider(off):
        a = stock.u32(off, 3); return w.raw(struct.pack("<3I", w.string(stock.string(a[0], ".")), w.type(*stock.type(a[1])), w.string("") if a[2] != NONE and stock.string(a[2]) == "" else NONE))
    ip, sp = provider(stock.instprov), provider(stock.sceneprov); ini = w.u32s([])
    ks = w.u32s([x for k in keys for x in k]); h = hashlib.md5(data).hexdigest()
    struct.pack_into("<2i6I", w.b, 0, stock.magic, stock.version, ks, w.string(name + "ContentCatalog"), ip, sp, ini, w.string(h))
    open(out, "wb").write(w.b); open(out[:-4] + ".hash", "w").write(h)


if __name__ == "__main__":
    c = Catalog(sys.argv[1])
    print(hex(c.magic & 0xFFFFFFFF), c.version, c.keys, c.idoff, c.instprov, c.sceneprov, c.init, c.hash, len(c.b))
    e = c.entries()
    print(len(e), "keys")
    for k, l in e[:4]:
        print(k, l, c.b[k - 8:k + 24].hex(), c.b[l - 4:l + 16].hex())
