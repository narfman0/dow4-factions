"""The pictures inside a DoW1 .rsh material: colour, shine (specular mask), glow (self-illumination).

tools/ua_convert.py bakes the colour with the team colours in it and leaves the rest behind; tools/surface_glb.py
fetches the rest with this. Reads the player's own files, writes nothing.

    ua_rsh.py <file.rsh>      say what is in it
"""
import io
import os
import re
import struct
import sys

COLOUR, SHINE, REFLECTION, GLOW, OPACITY, GLOW_COLOUR = 0, 1, 2, 3, 4, 6
FOURCC = {8: b"DXT1", 10: b"DXT3", 11: b"DXT5"}


def _head(b, at):
    """(size, offset of the body) of the chunk whose eight-letter name starts at `at`."""
    _version, size, name = struct.unpack_from("<3I", b, at + 8)
    return size, at + 20 + name


def _text(b, at, n):
    return b[at:at + n].split(b"\0")[0].decode("latin1").lower().replace("\\", "/")


def read(path):
    """-> {channel number: (PIL picture RGBA, stored bottom row first?)} of the channels that have a picture"""
    from PIL import Image
    b = open(path, "rb").read()
    names, pictures = {}, {}
    for m in re.finditer(b"DATACHAN", b):
        _size, q = _head(b, m.start())
        channel = struct.unpack_from("<l", b, q)[0]
        length = struct.unpack_from("<I", b, q + 12)[0]
        if length < 1000:
            names[channel] = _text(b, q + 16, length)
    for m in re.finditer(b"FOLDTXTR", b):
        _size, q = _head(b, m.start())
        name = _text(b, m.start() + 20, q - m.start() - 20)
        at = b.find(b"DATAATTR", q)
        if at < 0:
            continue
        kind, w, h, _mips = struct.unpack_from("<4l", b, _head(b, at)[1])
        at = b.find(b"DATADATA", at)
        size, q = _head(b, at)
        data = b[q:q + size]
        if kind in FOURCC:
            head = struct.pack("<4s7I44x", b"DDS ", 124, 0x1007, h, w, 0, 0, 1) \
                + struct.pack("<2I4s5I", 32, 4, FOURCC[kind], 0, 0, 0, 0, 0) + struct.pack("<5I", 0x1000, 0, 0, 0, 0)
            pictures[name] = (Image.open(io.BytesIO(head + data)).convert("RGBA"), False)
        elif len(data) >= w * h * 4:
            pictures[name] = (Image.frombytes("RGBA", (w, h), data[:w * h * 4], "raw", "BGRA"), True)
    return {c: pictures[n] for c, n in names.items() if n in pictures}


class Library:
    """Finds a material's .rsh by the path the converter noted in the GLB ("full_path"), in unpacked mod folders."""

    def __init__(self, roots):
        self.by_path, self.by_name = {}, {}
        for root in roots:
            for folder, _dirs, files in os.walk(os.path.expanduser(root), followlinks=True):
                for f in files:
                    if not f.lower().endswith(".rsh"):
                        continue
                    p = os.path.join(folder, f)
                    low = p.lower().replace("\\", "/")
                    at = low.rfind("/art/")
                    self.by_path.setdefault(low[at + 1:-4] if at >= 0 else low[:-4], []).append(p)
                    self.by_name.setdefault(f[:-4].lower(), []).append(p)

    def find(self, full_path, name):
        full = (full_path or "").lower().replace("\\", "/")
        full = full[:-4] if full.endswith(".rsh") else full
        hit = self.by_path.get(full) or self.by_name.get(re.sub(r"\.\d+$", "", name).lower())
        return hit[-1] if hit else None


if __name__ == "__main__":
    for channel, (picture, _flip) in sorted(read(sys.argv[1]).items()):
        print(channel, picture.size)
