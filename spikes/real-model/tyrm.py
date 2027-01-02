"""Reads the plugin's model format (.tyrm, described in tools/glb2tyrm.py)."""
import gzip, struct
import numpy as np


class R:
    def __init__(s, b): s.b, s.o = b, 0
    def u(s, f):
        v = struct.unpack_from("<" + f, s.b, s.o); s.o += struct.calcsize("<" + f); return v if len(v) > 1 else v[0]
    def st(s): n = s.u("H"); v = s.b[s.o:s.o + n].decode(); s.o += n; return v
    def a(s, t, n): v = np.frombuffer(s.b, t, n, s.o).copy(); s.o += v.nbytes; return v


def load(path):
    r = R(gzip.open(path, "rb").read()); assert r.b[:4] == b"TYRM"; r.o = 8
    m = {"joints": [], "tex": [], "sub": [], "clips": {}}
    for _ in range(r.u("I")):
        n = r.st(); p = r.u("i"); m["joints"].append((n, p, r.a("f4", 3), r.a("f4", 4), r.a("f4", 3)))
    for _ in range(r.u("I")):
        n = r.st(); k = r.u("I"); m["tex"].append((n, r.b[r.o:r.o + k])); r.o += k
    nv = r.u("I"); nj = len(m["joints"])
    m["pos"] = r.a("f4", 3 * nv).reshape(-1, 3); m["nrm"] = r.a("f4", 3 * nv).reshape(-1, 3); m["uv"] = r.a("f4", 2 * nv).reshape(-1, 2)
    m["ji"] = r.a("u2", 4 * nv).reshape(-1, 4); m["jw"] = r.a("f4", 4 * nv).reshape(-1, 4)
    m["bind"] = r.a("f4", 16 * nj).reshape(-1, 4, 4).transpose(0, 2, 1)
    for _ in range(r.u("I")):
        t = r.u("i"); k = r.u("I"); m["sub"].append((t, r.a("u4", k)))
    m["min"], m["max"] = r.a("f4", 3), r.a("f4", 3)
    for _ in range(r.u("I")):
        n = r.st(); fps = r.u("f"); nf = r.u("I"); loop = r.u("B")
        m["clips"][n] = (fps, loop, r.a("f4", nf * nj * 10).reshape(nf, nj, 10))
    if r.b[r.o:r.o + 4] == b"MAPS":
        r.o += 4; m["maps"] = [r.u("ii") for _ in range(r.u("I"))]
    return m


if __name__ == "__main__":
    import sys
    for p in sys.argv[1:]:
        m = load(p); print(p.split("/")[-1], len(m["joints"]), "joints", len(m["pos"]), "verts", [(t, len(i) // 3) for t, i in m["sub"]], m["min"], m["max"], m.get("maps"))
        for n, b in m["tex"]: print("  tex", n, len(b), b[:4], struct.unpack_from("<II", b, 12) if b[:4] == b"DDS " else "", b[84:88], struct.unpack_from("<I", b, 28))
        for n, (f, l, a) in m["clips"].items(): print("  clip", n, f, l, a.shape, "root travel", (a[-1, 1, :3] - a[0, 1, :3]).round(2))
        print("  ", [(j[0], j[1]) for j in m["joints"]])
