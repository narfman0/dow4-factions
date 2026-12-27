"""Convert a skinned, animated GLB (from tools/ua_convert.py) to the plugin's runtime format (.tyrm).

    glb2tyrm.py <in.glb> <out.tyrm> [--clips idle1,move1,...] [--clip NAME ...] [--no-clips] [--fps 30] [--maxtex 4096]

--clips omitted = every animation; --no-clips (or --clips "") = no clips (static model, e.g. a building without
idle). --clip NAME, repeatable, names one clip whole, so a name with a comma works; it adds to --clips.
A clip asked for is the GLB animation of exactly that name, else the one whose name differs only in letter case
(the source models mix IDLE_1 and idle_1); it is written under the name asked for. Clips asked for and not found
are listed on stderr and in the "missing" field of the JSON summary printed at the end. A clip loops when its
lower-cased name contains idle, move, run or walk.
The bounds written (bind pose) cover the vertices of the triangles in this file and nothing else: every mesh of
the GLB, which is what the converter exported (hidden wargear and shadow copies never reach the GLB); joints,
markers and animation poses do not count. The plugin sizes a model by the height of this box, so a banner pole or
a raised weapon that is part of the exported look is part of the height.
Rigid input works too: a GLB without a skin gets one identity joint "root"; unskinned primitives in a
skinned GLB are baked to their node's world transform and bound (weight 1) to the nearest joint ancestor
of their node (else joint 0).

Format (little endian, whole file gzip-compressed):
  b"TYRM" u32 version(1)
  u32 nJoints; per joint: str name, i32 parent, f32[3] pos, f32[4] rot(xyzw), f32[3] scale   (rest local TRS)
  u32 nTex;    per texture: str name, u32 nbytes, the picture: a PNG, or (starting with "DDS ") ready for the graphics
               card: DXT1 or DXT5 with every smaller size, bottom row first as Unity wants raw data
  u32 nVerts;  f32[3n] pos, f32[3n] normal, f32[2n] uv, u16[4n] joint index, f32[4n] weight
  f32[16 * nJoints] bindposes (Unity Matrix4x4 order m00,m10,m20,m30,m01,... i.e. column-major)
  u32 nSub;    per submesh: i32 texture index, u32 nIdx, u32[nIdx] indices
  f32[3] boundsMin, f32[3] boundsMax (bind pose, Unity space)
  u32 nClips;  per clip: str name, f32 fps, u32 nFrames, u8 loop,
               then nFrames * nJoints * (f32[3] pos, f32[4] rot, f32[3] scale)
  only when a material has more than a colour picture (a plugin that does not know this part ignores it):
  b"MAPS" u32 nSub; per submesh: i32 normal map, i32 mask map (texture indices, -1 = none)
str = u16 length + utf8.

The normal map is the GLB's normalTexture in the channel order 1, y, y, x. The mask map is the one of the game's unit
shader (R metallic, G occlusion, B glow, A smoothness), made of metallicRoughnessTexture, occlusionTexture, the
brightness of emissiveTexture and the material's factors. --maxmap limits their size. Pictures whose sides are powers
of two are stored as DXT (a 2048 set takes 14 MB of graphics memory instead of 64, and nothing has to be unpacked
while the game runs); --png keeps them as PNG.

Everything is converted from glTF (right-handed) to Unity (left-handed) by mirroring X:
position/normal x -> -x, quaternion (x,y,z,w) -> (x,-y,-z,w), matrix M -> S M S with S = diag(-1,1,1,1),
triangle winding reversed, uv v -> 1 - v.
"""
import argparse, gzip, io, json, struct, sys
import numpy as np

# Part of every runtime model's stamp (tools/pack_models.py): bump it whenever a change here alters the .tyrm
# written from the same GLB, so the next build writes every model again.
# 2: clips found ignoring letter case (they were dropped silently), loop flag for IDLE_1-style names, bounds from
#    the vertices triangles use
# 3: pictures as DXT with their smaller sizes; glow in the mask map
TYRM_VERSION = "3"

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def load_glb(path):
    data = open(path, "rb").read()
    magic, ver, length = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67, "not a glb"
    off = 12
    js = bin_ = None
    while off < length:
        clen, ctype = struct.unpack_from("<II", data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A:
            js = json.loads(chunk)
        elif ctype == 0x004E4942:
            bin_ = chunk
        off += 8 + clen
    return js, bin_


class Glb:
    def __init__(self, path):
        self.j, self.bin = load_glb(path)

    def acc(self, i):
        a = self.j["accessors"][i]
        bv = self.j["bufferViews"][a["bufferView"]]
        dt = np.dtype(CT[a["componentType"]])
        n = NC[a["type"]]
        start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = bv.get("byteStride", 0)
        cnt = a["count"]
        if stride and stride != dt.itemsize * n:
            raw = np.frombuffer(self.bin, dtype=np.uint8, count=stride * (cnt - 1) + dt.itemsize * n, offset=start)
            out = np.empty((cnt, n), dt)
            for k in range(cnt):
                out[k] = np.frombuffer(raw[k * stride: k * stride + dt.itemsize * n].tobytes(), dt)
            arr = out
        else:
            arr = np.frombuffer(self.bin, dtype=dt, count=cnt * n, offset=start).reshape(cnt, n)
        if a.get("normalized"):
            arr = arr.astype(np.float32) / np.iinfo(dt).max
        return arr

    def image_bytes(self, img_index):
        im = self.j["images"][img_index]
        bv = self.j["bufferViews"][im["bufferView"]]
        o = bv.get("byteOffset", 0)
        return self.bin[o: o + bv["byteLength"]], im.get("name", f"img{img_index}"), im.get("mimeType")


def quat_mul(a, b):
    ax, ay, az, aw = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    bx, by, bz, bw = b[..., 0], b[..., 1], b[..., 2], b[..., 3]
    return np.stack([aw * bx + ax * bw + ay * bz - az * by,
                     aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw,
                     aw * bw - ax * bx - ay * by - az * bz], -1)


def slerp(q0, q1, t):
    d = np.sum(q0 * q1, -1, keepdims=True)
    q1 = np.where(d < 0, -q1, q1)
    d = np.abs(d)
    res = q0 + (q1 - q0) * t
    lin = d > 0.9995
    th = np.arccos(np.clip(d, -1, 1))
    s = np.sin(th)
    with np.errstate(invalid="ignore", divide="ignore"):
        sl = (np.sin((1 - t) * th) * q0 + np.sin(t * th) * q1) / s
    out = np.where(lin, res, sl)
    return out / np.linalg.norm(out, axis=-1, keepdims=True)


def sample(times, values, t, interp, is_rot):
    if len(times) == 1 or t <= times[0]:
        return values[0]
    if t >= times[-1]:
        return values[-1]
    k = int(np.searchsorted(times, t, side="right")) - 1
    if interp == "STEP":
        return values[k]
    t0, t1 = times[k], times[k + 1]
    f = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
    if is_rot:
        return slerp(values[k], values[k + 1], f)
    return values[k] * (1 - f) + values[k + 1] * f


def wanted_clips(csv, single, none, have):
    """The clip names asked for, in order, once each: None for all three options = every animation of the GLB."""
    if none:
        return []
    if csv is None and not single:
        return list(have)
    out = []
    for c in [c for c in (csv or "").split(",") if c] + list(single or []):
        if c not in out:
            out.append(c)
    return out


def find_clip(name, have):
    """The GLB animation a clip name means: that exact name, else the one that differs only in letter case."""
    if name in have:
        return name
    low = name.lower()
    return next((h for h in have if h.lower() == low), None)


def loops(name):
    low = name.lower()
    return any(k in low for k in ("idle", "move", "run", "walk"))


def wstr(f, s):
    b = s.encode("utf-8")
    f.write(struct.pack("<H", len(b)))
    f.write(b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--clips", default=None)
    ap.add_argument("--clip", action="append", default=None, help="one clip name, whole (repeatable)")
    ap.add_argument("--no-clips", action="store_true", help="write no clips")
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--maxtex", type=int, default=4096)
    ap.add_argument("--maxmap", type=int, default=4096, help="largest side of normal and mask maps")
    ap.add_argument("--no-maps", action="store_true", help="colour pictures only")
    ap.add_argument("--png", action="store_true", help="keep every picture as PNG")
    ap.add_argument("--height", type=float, default=0.0, help="write bounds this high instead of the model's own: the "
                    "plugin sizes a model by them, and a remake must be drawn at its predecessor's scale")
    ap.add_argument("--keepall", action="store_true", help="keep joints that move no vertex")
    a = ap.parse_args()
    g = Glb(a.inp)
    j = g.j
    nodes = j["nodes"]
    skins = j.get("skins", [])
    if skins:
        skin = skins[0]
        joints = skin["joints"]
    else:  # rigid / static model: one identity root joint (a virtual node index past the end)
        skin = None
        joints = [len(nodes)]
        nodes = nodes + [{"name": "root"}]
        print("no skin: static model, one root joint", file=sys.stderr)
    jindex = {n: i for i, n in enumerate(joints)}
    parent_of = {}
    for i, n in enumerate(nodes):
        for c in n.get("children", []):
            parent_of[c] = i
    # rest TRS
    def trs(n):
        if "matrix" in n:
            raise SystemExit("matrix nodes not supported")
        return (np.array(n.get("translation", [0, 0, 0]), np.float32),
                np.array(n.get("rotation", [0, 0, 0, 1]), np.float32),
                np.array(n.get("scale", [1, 1, 1]), np.float32))
    jt = []
    for ji, ni in enumerate(joints):
        p = parent_of.get(ni)
        # walk up to the nearest joint ancestor; non-joint ancestors must be identity
        pj = -1
        while p is not None:
            if p in jindex:
                pj = jindex[p]
                break
            t, r, s = trs(nodes[p])
            if np.abs(t).max() > 1e-5 or np.abs(r - [0, 0, 0, 1]).max() > 1e-5 or np.abs(s - 1).max() > 1e-5:
                print(f"warn: non-joint ancestor {nodes[p].get('name')} of {nodes[ni].get('name')} has a transform",
                      file=sys.stderr)
            p = parent_of.get(p)
        jt.append((nodes[ni].get("name", f"j{ji}"), pj) + trs(nodes[ni]))
    # parents must come before children for the runtime; reorder if needed
    order = []
    seen = set()
    def visit(i):
        if i in seen:
            return
        if jt[i][1] >= 0:
            visit(jt[i][1])
        seen.add(i)
        order.append(i)
    for i in range(len(jt)):
        visit(i)
    remap = {old: new for new, old in enumerate(order)}
    jt = [jt[i] for i in order]
    jt = [(n, remap[p] if p >= 0 else -1, t, r, s) for (n, p, t, r, s) in jt]
    if skin is not None and "inverseBindMatrices" in skin:
        ibm = g.acc(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)  # glTF column-major -> row-major
    else:
        ibm = np.tile(np.eye(4, dtype=np.float32), (len(joints), 1, 1))
    ibm = ibm[order]

    def local_m(n):
        t, r, s_ = trs(n)
        x, y, z, w = (float(v) for v in r)
        R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        m = np.eye(4)
        m[:3, :3] = R * np.asarray(s_, np.float64)[None, :]
        m[:3, 3] = t
        return m

    def world_m(ni):
        m = np.eye(4)
        while ni is not None:
            m = local_m(nodes[ni]) @ m
            ni = parent_of.get(ni)
        return m

    def rigid_joint(ni):  # nearest joint ancestor (or self) of a mesh node, in final (reordered) indices
        p = ni
        while p is not None:
            if p in jindex:
                return remap[jindex[p]]
            p = parent_of.get(p)
        return 0

    # meshes: every primitive of every mesh node bound to this skin
    pos, nrm, uv, jn, wt, subs = [], [], [], [], [], []
    tex_of_mat = {}
    textures = []
    maps = {}  # colour texture index -> (normal map, mask map) texture indices
    base = 0
    for ni, n in enumerate(nodes):
        if "mesh" not in n:
            continue
        if n.get("skin", 0) != 0:
            continue
        for prim in j["meshes"][n["mesh"]]["primitives"]:
            at = prim["attributes"]
            p = g.acc(at["POSITION"]).astype(np.float32)
            nn = g.acc(at["NORMAL"]).astype(np.float32) if "NORMAL" in at else np.zeros_like(p)
            t = g.acc(at["TEXCOORD_0"]).astype(np.float32) if "TEXCOORD_0" in at else np.zeros((len(p), 2), np.float32)
            if "JOINTS_0" in at and "skin" in n:
                jj = g.acc(at["JOINTS_0"]).astype(np.int64)
                ww = g.acc(at["WEIGHTS_0"]).astype(np.float32)
                jj = np.vectorize(lambda x: remap[x])(jj) if len(jj) else jj
            else:  # rigid part: bake the node's world transform, bind to the nearest joint ancestor
                wm = world_m(ni)
                p = (p.astype(np.float64) @ wm[:3, :3].T + wm[:3, 3]).astype(np.float32)
                nm = np.linalg.inv(wm[:3, :3]).T
                nn = nn.astype(np.float64) @ nm.T
                ln = np.linalg.norm(nn, axis=1, keepdims=True); ln[ln == 0] = 1
                nn = (nn / ln).astype(np.float32)
                rj = rigid_joint(ni)
                jj = np.zeros((len(p), 4), np.int64); jj[:, 0] = rj
                ww = np.zeros((len(p), 4), np.float32); ww[:, 0] = 1
                print(f"rigid primitive on {n.get('name')} -> joint {jt[rj][0]}", file=sys.stderr)
            idx = g.acc(prim["indices"]).astype(np.uint32).reshape(-1) if "indices" in prim else np.arange(len(p), dtype=np.uint32)
            mat = prim.get("material", -1)
            if mat not in tex_of_mat:
                ti = -1
                if mat >= 0:
                    pbr = j["materials"][mat].get("pbrMetallicRoughness", {})
                    bct = pbr.get("baseColorTexture")
                    if bct is not None:
                        img = j["textures"][bct["index"]]["source"]
                        b, name, mime = g.image_bytes(img)
                        b = shrink(b, a.maxtex)
                        if j["materials"][mat].get("alphaMode") == "MASK":
                            name = (name or "colour") + "|holes"  # the plugin cuts the picture's holes out
                        textures.append((name, b))
                        ti = len(textures) - 1
                        if not a.no_maps:
                            nm, mask = surface_maps(g, j["materials"][mat], a.maxmap)
                            at_ = []
                            for m_ in (nm, mask):
                                if m_ is not None:
                                    textures.append(m_)
                                at_.append(len(textures) - 1 if m_ is not None else -1)
                            if max(at_) >= 0:
                                maps[ti] = tuple(at_)
                tex_of_mat[mat] = ti
            pos.append(p); nrm.append(nn); uv.append(t); jn.append(jj); wt.append(ww)
            subs.append((tex_of_mat[mat], idx + base))
            base += len(p)
    P = np.concatenate(pos); N = np.concatenate(nrm); UV = np.concatenate(uv)
    J = np.concatenate(jn); W = np.concatenate(wt)
    s = W.sum(1, keepdims=True); s[s == 0] = 1; W = W / s

    # prune joints that move no vertex and are no ancestor of one (markers, IK controls): fewer transforms per frame
    used = set(np.unique(J[W > 1e-4]).tolist())
    keep = set()
    for ju in used:
        while ju >= 0 and ju not in keep:
            keep.add(ju)
            ju = jt[ju][1]
    if not a.keepall and len(keep) < len(jt):
        order2 = [ji for ji in range(len(jt)) if ji in keep]
        rm = {old: new for new, old in enumerate(order2)}
        jt = [(n, rm[p] if p >= 0 else -1, t, r, s_) for (n, p, t, r, s_) in (jt[ji] for ji in order2)]
        ibm = ibm[order2]
        Jn = np.zeros_like(J)
        for old, new in rm.items():
            Jn[J == old] = new
        J = np.where(W > 1e-4, Jn, 0)
        old_to_new = rm
        print(f"pruned joints {len(order)} -> {len(jt)}", file=sys.stderr)
    else:
        old_to_new = {ji: ji for ji in range(len(jt))}
    # merge submeshes by texture
    merged = {}
    for ti, idx in subs:
        merged.setdefault(ti, []).append(idx)
    subs = [(ti, np.concatenate(v)) for ti, v in merged.items()]

    # to Unity
    P[:, 0] *= -1
    N[:, 0] *= -1
    UV[:, 1] = 1 - UV[:, 1]
    subs = [(ti, idx.reshape(-1, 3)[:, ::-1].reshape(-1)) for ti, idx in subs]
    S = np.diag([-1, 1, 1, 1]).astype(np.float64)
    ibm_u = np.array([S @ m @ S for m in ibm])

    def to_u_t(t):
        return np.array([-t[0], t[1], t[2]], np.float32)

    def to_u_q(q):
        return np.array([q[0], -q[1], -q[2], q[3]], np.float32)

    # clips
    anims = {an.get("name", f"anim{i}"): an for i, an in enumerate(j.get("animations", []))}
    names = wanted_clips(a.clips, a.clip, a.no_clips, list(anims))
    clips = []
    missing = []
    nodeidx_to_joint = {ni: old_to_new[remap[jindex[ni]]] for ni in joints if remap[jindex[ni]] in old_to_new}
    for cname in names:
        src = find_clip(cname, anims)
        if src is None:
            print(f"warn: clip {cname} missing", file=sys.stderr)
            missing.append(cname)
            continue
        an = anims[src]
        chans = {}
        tmax = 0.0
        for ch in an["channels"]:
            tgt = ch["target"]
            if tgt["node"] not in nodeidx_to_joint:
                continue
            smp = an["samplers"][ch["sampler"]]
            times = g.acc(smp["input"]).reshape(-1).astype(np.float64)
            vals = g.acc(smp["output"]).astype(np.float32)
            interp = smp.get("interpolation", "LINEAR")
            if interp == "CUBICSPLINE":
                vals = vals.reshape(len(times), 3, -1)[:, 1]
            tmax = max(tmax, float(times[-1]))
            chans[(nodeidx_to_joint[tgt["node"]], tgt["path"])] = (times, vals, interp)
        nf = max(1, int(round(tmax * a.fps)) + 1)
        frames = np.zeros((nf, len(jt), 10), np.float32)
        for fi in range(nf):
            t = fi / a.fps
            for ji, (nm, pj, rt, rr, rs) in enumerate(jt):
                tt = chans.get((ji, "translation"))
                rq = chans.get((ji, "rotation"))
                sc = chans.get((ji, "scale"))
                tv = sample(tt[0], tt[1], t, tt[2], False) if tt else rt
                rv = sample(rq[0], rq[1], t, rq[2], True) if rq else rr
                sv = sample(sc[0], sc[1], t, sc[2], False) if sc else rs
                frames[fi, ji, 0:3] = to_u_t(tv)
                frames[fi, ji, 3:7] = to_u_q(rv)
                frames[fi, ji, 7:10] = sv
        loop = 1 if loops(cname) else 0
        clips.append((cname, a.fps, nf, loop, frames))

    # the box the plugin sizes the model by: the vertices the triangles use (bind pose), nothing else
    drawn = np.unique(np.concatenate([idx for _, idx in subs])) if subs else np.arange(len(P))
    box = P[drawn] if len(drawn) else P
    bmin = box.min(0); bmax = box.max(0)
    if a.height > 0:
        bmax[1] = bmin[1] + a.height
    f = io.BytesIO()
    f.write(b"TYRM"); f.write(struct.pack("<I", 1))
    f.write(struct.pack("<I", len(jt)))
    for nm, pj, t, r, s_ in jt:
        wstr(f, nm); f.write(struct.pack("<i", pj))
        f.write(to_u_t(t).tobytes()); f.write(to_u_q(r).tobytes()); f.write(np.asarray(s_, np.float32).tobytes())
    f.write(struct.pack("<I", len(textures)))
    if not a.png:
        masks = {k for v in maps.values() for k in v}
        textures = [(n, dds(b, i in masks or n.endswith("|holes"))) for i, (n, b) in enumerate(textures)]
    for name, b in textures:
        wstr(f, name); f.write(struct.pack("<I", len(b))); f.write(b)
    f.write(struct.pack("<I", len(P)))
    f.write(P.astype(np.float32).tobytes()); f.write(N.astype(np.float32).tobytes()); f.write(UV.astype(np.float32).tobytes())
    f.write(J.astype(np.uint16).tobytes()); f.write(W.astype(np.float32).tobytes())
    for m in ibm_u:
        f.write(m.T.astype(np.float32).tobytes())  # column-major
    f.write(struct.pack("<I", len(subs)))
    for ti, idx in subs:
        f.write(struct.pack("<iI", ti, len(idx))); f.write(idx.astype(np.uint32).tobytes())
    f.write(bmin.astype(np.float32).tobytes()); f.write(bmax.astype(np.float32).tobytes())
    f.write(struct.pack("<I", len(clips)))
    for cname, fps, nf, loop, frames in clips:
        wstr(f, cname); f.write(struct.pack("<fIB", fps, nf, loop)); f.write(frames.tobytes())
    if maps:
        f.write(b"MAPS"); f.write(struct.pack("<I", len(subs)))
        for ti, _ in subs:
            f.write(struct.pack("<ii", *maps.get(ti, (-1, -1))))
    raw = f.getvalue()
    with gzip.open(a.out, "wb", compresslevel=6) as fo:
        fo.write(raw)
    print(json.dumps({"out": a.out, "joints": len(jt), "verts": int(len(P)), "tris": int(sum(len(i) for _, i in subs) // 3),
                      "textures": [(n, len(b)) for n, b in textures], "clips": [(c[0], c[2]) for c in clips],
                      "maps": len(maps), "missing": missing, "height": round(float(bmax[1] - bmin[1]), 3),
                      "bounds": [bmin.round(3).tolist(), bmax.round(3).tolist()], "raw_bytes": len(raw)}))


def surface_maps(g, mat, maxsize):
    """-> (name, png) of the normal map and of the HDRP mask map of a glTF material, None where it has none"""
    try:
        from PIL import Image
    except ImportError:
        return None, None

    def picture(ref):
        b, name, _ = g.image_bytes(g.j["textures"][ref["index"]]["source"])
        im = Image.open(io.BytesIO(b)).convert("RGB")
        im.thumbnail((maxsize, maxsize))
        return name, im

    def as_png(im):
        o = io.BytesIO(); im.save(o, "PNG")
        return o.getvalue()

    normal = mask = None
    if "normalTexture" in mat:
        name, im = picture(mat["normalTexture"])
        # laid out as Unity's compressed normal maps are (1, y, y, x): the game's own unit shader and HDRP/Lit both read it
        a = np.asarray(im)
        a = np.stack([np.full_like(a[..., 0], 255), a[..., 1], a[..., 1], a[..., 0]], -1)
        normal = (name, as_png(Image.fromarray(a, "RGBA")))
    pbr = mat.get("pbrMetallicRoughness", {})
    mr, ao = pbr.get("metallicRoughnessTexture"), mat.get("occlusionTexture")
    if mr or ao:
        name, im = picture(mr or ao)
        a = np.asarray(im, np.float32)
        out = np.zeros(a.shape[:2] + (4,), np.float32)
        out[..., 0] = (a[..., 2] if mr else 255) * pbr.get("metallicFactor", 1.0)
        out[..., 1] = 255
        if ao:
            out[..., 1] = np.asarray(picture(ao)[1].resize(im.size), np.float32)[..., 0]
        if "emissiveTexture" in mat:
            glow = picture(mat["emissiveTexture"])[1].resize(im.size)
            out[..., 2] = np.asarray(glow, np.float32).max(-1) * max(mat.get("emissiveFactor", [0]))
        out[..., 3] = 255 - (a[..., 1] if mr else 255) * pbr.get("roughnessFactor", 1.0)
        mask = (name + "_mask", as_png(Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8), "RGBA")))
    return normal, mask


def dds(png, four):
    """A PNG as DXT1 (DXT5 when four channels count) with every smaller size; the PNG itself when it cannot be."""
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(png)).convert("RGBA")
        w, h = im.size
        if min(w, h) < 8 or w & (w - 1) or h & (h - 1):
            return png
        kind = "DXT5" if four else "DXT1"
        im = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        head, body, n = None, b"", 0
        while True:
            # blocks are 4 x 4: the last sizes are stored as one block each
            o = io.BytesIO()
            block = im if min(im.size) >= 4 else im.resize((max(4, im.size[0]), max(4, im.size[1])), Image.NEAREST)
            (block if four else block.convert("RGB")).save(o, "DDS", pixel_format=kind)
            b = o.getvalue()
            if b[84:88] != kind.encode():  # a Pillow before 11.2 writes these unpacked
                return png
            head = head or b[:128]
            body += b[128:]
            n += 1
            if im.size == (1, 1):
                break
            im = im.resize((max(1, im.size[0] // 2), max(1, im.size[1] // 2)), Image.BOX)
        head = bytearray(head)
        struct.pack_into("<I", head, 28, n)
        return bytes(head) + body
    except (ImportError, ValueError, OSError, KeyError):
        return png


def shrink(png, maxsize):
    try:
        from PIL import Image
    except ImportError:
        return png
    im = Image.open(io.BytesIO(png))
    if max(im.size) <= maxsize:
        return png
    im.thumbnail((maxsize, maxsize))
    o = io.BytesIO(); im.save(o, "PNG")
    return o.getvalue()


if __name__ == "__main__":
    main()
