#!/usr/bin/env python3
"""Space Marine 2 models as local stand-ins for Dawn of War IV pack models. Private use only.

Nothing of that game is in this repository. Its licence does not allow taking its contents out, so running this is your
decision; do not pass the results on. tools/pack_sm2.py uses this for a pack.

  sm2.py index  <game folder>                    list every file of the game's paks into out/sm2/index.tsv (nothing unpacked)
  sm2.py find   <regex>                          search that list
  sm2.py show   <tpl>                            parts, triangles per detail level, materials, bones, clips
  sm2.py export <tpl> <out.glb> [options]        one skinned GLB, ready for dow4-factions/tools/pack_override.py
  sm2.py clips  <regex>                          frames, bones, events of matching clips
  sm2.py keep   <pak> <regex>                    cut a downloaded pak down to the matching files (for a disk too small for the game)
  sm2.py selftest                                clip round trip through Saber's reader (Mod Tools only, no game)

<tpl> is a name in the index (cc_warrior_melee) or a path to a loose .tpl file (the Mod Tools samples).
export options:
  --lod N          detail level 0 (full) to 5; --tris N picks the level nearest to N triangles instead
  --show a,b       only these parts (default: every part except gore caps, collision and cloth simulation)
  --hide a,b       leave these out
  --clips a=x,b=y  clip a of the game under the name x (or just a,b)
  --root           keep root motion (default: walk on the spot)
  --maxtex N       colour map size (default 1024), --maxmap N normal/mask size (default 512)

Needs: Steam app 3856330 (Mod Tools, free with the game) for Saber's converter, dotnet 8, and a python with numpy,
Pillow and texture2ddecoder (~/.cache/unitypy-venv/bin/python on ai).
"""
import argparse, glob, io, json, math, os, re, shutil, struct, subprocess, sys, tempfile, zipfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "out", "sm2")
INDEX = os.path.join(OUT, "index.tsv")
STEAM = os.path.expanduser("~/.local/share/Steam/steamapps/common")
TOOLS = os.environ.get("SM2_TOOLS", os.path.join(STEAM, "Warhammer 40,000 Space Marine 2 - Mod Tools"))
CONV = os.path.join(TOOLS, "ModEditor/tools/bin/ModelConverter")
DOTNET = shutil.which("dotnet") or os.path.expanduser("~/.dotnet/dotnet")
SKIP = re.compile(r"_cdt$|_caps(_|$)|_sim(_|$)|_gore|_dropped|^rb_", re.I)
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def dotnet(dll, *args, cwd=None):
    env = dict(os.environ, DOTNET_ROLL_FORWARD="Major", DOTNET_ROOT=os.path.dirname(os.path.realpath(DOTNET)), DOTNET_DbgEnableMiniDump="0")
    return subprocess.run([DOTNET, dll, *args], capture_output=True, text=True, cwd=cwd, env=env, stdin=subprocess.DEVNULL)


# ---------------------------------------------------------------- the game's paks (plain zip files)
def pak_files(game):
    """Every pak of the game, or of a folder that holds some of them. Patches (sorted last) win."""
    root = os.path.join(game, "client_pc/root/paks/client")
    paks = [p for p in sorted(glob.glob(os.path.join(root, "**/*.pak"), recursive=True)) if zipfile.is_zipfile(p)]
    if not paks:
        sys.exit(f"no paks below {root}")
    return paks


class Paks:
    def __init__(self, game=None):
        self.where, self.open_ = {}, {}
        if game:
            for pak in pak_files(game):
                for i in zipfile.ZipFile(pak).infolist():
                    if not i.is_dir():
                        self.where[i.filename] = (pak, i.file_size)
        elif os.path.exists(INDEX):
            for line in open(INDEX, encoding="utf-8"):
                pak, size, name = line.rstrip("\n").split("\t")
                self.where[name] = (pak, int(size))
        self.base = {}
        for n in self.where:
            self.base.setdefault(n.rsplit("/", 1)[-1], n)
        self.mips = {}                                    # picture name -> its files, one per size
        for n in self.where:
            m = re.search(r"([^/]+)_\d+\.pct_mip$", n)
            if m:
                self.mips.setdefault(m.group(1), []).append(n)

    def read(self, name):
        """name: full path in a pak, or just the file name"""
        full = name if name in self.where else self.base.get(name.rsplit("/", 1)[-1])
        if not full:
            return None
        pak = self.where[full][0]
        if pak not in self.open_:
            self.open_[pak] = zipfile.ZipFile(pak)
        return self.open_[pak].read(full)


def cmd_index(game):
    paks = Paks(game)
    os.makedirs(OUT, exist_ok=True)
    with open(INDEX, "w", encoding="utf-8") as f:
        for name, (pak, size) in paks.where.items():
            f.write(f"{pak}\t{size}\t{name}\n")
    print(f"{len(paks.where)} files -> {INDEX}")


def cmd_keep(pak, rx):
    """Replace a pak by keep_<pak> beside it with only the matching files (textures: 50 GB of paks, a few GB wanted)."""
    dst = os.path.join(os.path.dirname(pak), "keep_" + os.path.basename(pak))
    n = size = 0
    with zipfile.ZipFile(pak) as z, zipfile.ZipFile(dst + ".part", "w") as out:
        for i in z.infolist():
            if not i.is_dir() and re.search(rx, i.filename, re.I):
                out.writestr(i.filename, z.read(i)); n += 1; size += i.file_size
    os.replace(dst + ".part", dst) if n else os.remove(dst + ".part")
    os.remove(pak)
    print(f"{os.path.basename(pak)}: kept {n} files, {size >> 20} MB")


# ---------------------------------------------------------------- tpl -> glTF by Saber's converter, then a clean read
class Model:
    @classmethod
    def once(cls, tpl, paks, _seen={}):
        """The same model for every unit that uses it: the converter needs a minute and a half for the Marines' parts"""
        if tpl not in _seen:
            _seen[tpl] = cls(tpl, paks)
        return _seen[tpl]

    def __init__(self, tpl, paks):
        self.tmp = tempfile.TemporaryDirectory(prefix="sm2_")
        self.name = os.path.basename(tpl)[:-4] if tpl.endswith(".tpl") else tpl
        for ext in (".tpl", ".tpl_data", ".lods_base", ".geom_dbg", ".cdt", ".tpl_markup"):
            dst = os.path.join(self.tmp.name, self.name + ext)
            if tpl.endswith(".tpl"):
                src = tpl[:-4] + ext
                if os.path.exists(src):
                    shutil.copy(src, dst)
            else:
                b = paks.read(self.name + ext)
                if b is not None:
                    open(dst, "wb").write(b)
        src = os.path.join(self.tmp.name, self.name + ".tpl")
        if not os.path.exists(src):
            sys.exit(f"no {self.name}.tpl")
        # the converter ends in "press any key" and then dies without a console: judge by its output, not its exit code
        r = dotnet(os.path.join(CONV, "ModelConverter.dll"), src, cwd=self.tmp.name)
        path = src[:-4] + ".gltf"
        if not os.path.exists(path):
            sys.exit("Saber's converter wrote nothing:\n" + (r.stdout + r.stderr)[-1500:])
        self.g = json.load(open(path))
        self.buf = [open(os.path.join(self.tmp.name, b["uri"]), "rb").read() for b in self.g["buffers"]]
        self.meshes = {}
        for n in self.g["nodes"]:
            if "mesh" in n:
                m = self.g["meshes"][n["mesh"]]
                self.meshes.setdefault(m["name"], (m, n.get("skin")))
        self.parts = {}
        for name in self.meshes:
            m = re.match(r"(.+)_lod(\d)$", name, re.I)
            base, lod = (m.group(1), int(m.group(2))) if m else (name, 0)
            self.parts.setdefault(base, {})[lod] = name

    def acc(self, i):
        a = self.g["accessors"][i]
        bv = self.g["bufferViews"][a["bufferView"]]
        dt, n = np.dtype(CT[a["componentType"]]), NC[a["type"]]
        off, stride = bv.get("byteOffset", 0) + a.get("byteOffset", 0), bv.get("byteStride") or dt.itemsize * n
        raw = np.frombuffer(self.buf[bv["buffer"]], np.uint8, stride * (a["count"] - 1) + dt.itemsize * n, off)
        idx = np.arange(a["count"])[:, None] * stride + np.arange(dt.itemsize * n)
        v = raw[idx].reshape(-1).view(dt).reshape(a["count"], n)
        return v.astype(np.float32) / np.iinfo(dt).max if a.get("normalized") else v

    def tris(self, name):
        return sum(self.g["accessors"][p["indices"]]["count"] // 3 for p in self.meshes[name][0]["primitives"])

    def rest(self):
        return {n["name"]: node_trs(n) for n in self.g["nodes"] if "name" in n}

    def pick(self, lod, show=(), hide=()):
        for s in list(show) + list(hide):
            if s not in self.parts:
                sys.exit(f"no part {s}; there are: {', '.join(self.parts)}")
        base = list(show) or [p for p in self.parts if not SKIP.search(p)]
        return [self.parts[p][max([k for k in self.parts[p] if k <= lod] or [min(self.parts[p])])] for p in base if p not in hide]

    def nearest(self, tris, show=(), hide=()):
        """the detail level whose triangle count is nearest"""
        return min(range(6), key=lambda k: abs(math.log(max(1, sum(self.tris(n) for n in self.pick(k, show, hide))) / tris)))

    def texture(self, material):
        m = self.g["materials"][material]
        ex = m.get("extras") or {}
        return ex.get("texture") or re.sub(r"_mat\d+$", "", m.get("name", "")), ex.get("submaterial", "")


def trs(m):
    """row-vector 4x4 (translation in the last row, as glTF stores it) -> t, quaternion xyzw, s"""
    m = np.asarray(m, float).reshape(4, 4)
    s = np.linalg.norm(m[:3, :3], axis=1)
    if np.linalg.det(m[:3, :3]) < 0:
        s[0] = -s[0]
    r = (m[:3, :3] / s[:, None]).T
    w = math.sqrt(max(0, 1 + r[0, 0] + r[1, 1] + r[2, 2])) / 2
    x = math.sqrt(max(0, 1 + r[0, 0] - r[1, 1] - r[2, 2])) / 2
    y = math.sqrt(max(0, 1 - r[0, 0] + r[1, 1] - r[2, 2])) / 2
    z = math.sqrt(max(0, 1 - r[0, 0] - r[1, 1] + r[2, 2])) / 2
    i = int(np.argmax([w, x, y, z]))
    if i == 0:
        q = [(r[2, 1] - r[1, 2]) / 4 / w, (r[0, 2] - r[2, 0]) / 4 / w, (r[1, 0] - r[0, 1]) / 4 / w, w]
    elif i == 1:
        q = [x, (r[0, 1] + r[1, 0]) / 4 / x, (r[0, 2] + r[2, 0]) / 4 / x, (r[2, 1] - r[1, 2]) / 4 / x]
    elif i == 2:
        q = [(r[0, 1] + r[1, 0]) / 4 / y, y, (r[1, 2] + r[2, 1]) / 4 / y, (r[0, 2] - r[2, 0]) / 4 / y]
    else:
        q = [(r[0, 2] + r[2, 0]) / 4 / z, (r[1, 2] + r[2, 1]) / 4 / z, z, (r[1, 0] - r[0, 1]) / 4 / z]
    q = np.array(q)
    return m[3, :3], q / np.linalg.norm(q), s


def compose(t, q, s):
    x, y, z, w = q
    r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)],
                  [2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)],
                  [2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)]])
    m = np.eye(4); m[:3, :3] = r * np.asarray(s)[:, None]; m[3, :3] = t
    return m


def node_trs(n):
    if "matrix" in n:
        return trs(n["matrix"])
    return (np.array(n.get("translation", [0, 0, 0]), float), np.array(n.get("rotation", [0, 0, 0, 1]), float),
            np.array(n.get("scale", [1, 1, 1]), float))


# ---------------------------------------------------------------- textures
FORMATS = {51: "bc7", 52: "bc7", 36: "bc5", 37: "bc4", 17: "bc3", 0: "rgba"}


def picture(name, paks):
    """name without extension -> RGBA picture of the largest stored size, or None"""
    import texture2ddecoder as td
    from PIL import Image
    head = paks.read(name + ".pct.resource")
    if head is None:
        return None
    head = head.decode("utf-8", "replace")
    num = lambda k: int(re.search(rf"^\s*{k}:\s*(\d+)", head, re.M).group(1))
    fmt, sx, sy = num("format"), num("sx"), num("sy")
    kind = FORMATS.get(fmt)
    if not kind:
        print(f"  {name}: picture format {fmt} not known"); return None
    # the sizes lie in <name>_N.pct_mip files, the largest file is the largest size; small pictures are one .pct file
    mips = paks.mips.get(name)
    if mips:
        raw = paks.read(max(mips, key=lambda n: paks.where[n][1]))
    else:
        raw = paks.read(name + ".pct")
        if raw is None:
            return None
        raw = raw[int(re.search(r"^imageOffset:\s*(\d+)", head, re.M).group(1)):]
    size = lambda w, h: w * h * 4 if kind == "rgba" else ((w + 3) // 4) * ((h + 3) // 4) * (8 if kind == "bc4" else 16)
    w, h = sx, sy
    while size(w, h) > len(raw) and w > 4 and h > 4:
        w, h = w // 2, h // 2
    raw = raw[:size(w, h)]
    if kind == "rgba":
        return Image.frombytes("RGBA", (w, h), raw, "raw", "BGRA")
    return Image.frombytes("RGBA", (w, h), getattr(td, "decode_" + kind)(raw, w, h), "raw", "BGRA")


def painted(d, mask, tint):
    """Armour the game paints in the player's colours: its mask (r = plates, g = second colour, b = trim) says where.
    tint = {"r": "rrggbb", ...}; the picture's own light and dark stays, so do scratches, where the mask is weak."""
    a = np.asarray(d.convert("RGB"), np.float32) / 255
    m = np.asarray(mask.convert("RGB").resize(d.size), np.float32) / 255
    out, light = a.copy(), a.mean(-1)
    for k, c in enumerate("rgb"):
        if c not in tint or m[..., k].max() < 0.1:
            continue
        w = np.clip(m[..., k] * 1.5, 0, 1)
        usual = float((light * w).sum() / max(w.sum(), 1e-6))
        want = np.array([int(tint[c][i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
        new = want * np.clip(light / max(usual, 0.02), 0.35, 2.2)[..., None] ** 0.8
        out = out * (1 - w[..., None]) + new * w[..., None]
    from PIL import Image
    return Image.fromarray((np.clip(out, 0, 1) * 255).round().astype(np.uint8))


def swapped(d, swap):
    """swap = [[from hue, to hue, colour]]: paint of these hues (degrees) that is in the picture itself gets another colour"""
    v = np.asarray(d.convert("RGB"), np.float32) / 255
    top, low = v.max(-1), v.min(-1)
    span = np.maximum(top - low, 1e-6)
    r, g, b = (v[..., i] for i in range(3))
    hue = 60 * np.where(top == r, ((g - b) / span) % 6, np.where(top == g, (b - r) / span + 2, (r - g) / span + 4))
    for lo, hi, colour in swap:
        want = np.array([int(colour[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
        m = np.clip((span / np.maximum(top, 1e-6) - 0.2) / 0.2, 0, 1) * ((hue >= lo) & (hue <= hi))
        usual = float((top * m).sum() / max(m.sum(), 1e-6))
        v = v * (1 - m[..., None]) + m[..., None] * want * np.clip(top / max(usual, 0.02), 0.3, 2.2)[..., None]
    from PIL import Image
    return Image.fromarray((np.clip(v, 0, 1) * 255).round().astype(np.uint8))


def material(tex, paks, maxtex, maxmap, tint=None, swap=()):
    """SM2 set -> glTF pictures: colour, normal (green flipped, z rebuilt), occlusion/roughness/metal"""
    from PIL import Image

    def fit(im, m):
        k = m / max(im.size)
        return im.resize((max(4, round(im.width * k)), max(4, round(im.height * k))), Image.LANCZOS) if k < 1 else im
    out = {}
    d = picture(tex, paks)
    if d is None:
        return out
    mask = picture(tex + "_cc", paks) if tint else None
    if mask is not None:
        d = painted(d, mask, tint)
    if swap:
        d = swapped(d, swap)
    out["color"] = fit(d.convert("RGB"), maxtex)      # alpha is the skin glow mask on creatures, not a cut-out
    n = picture(tex + "_nm", paks)
    if n is not None:
        a = np.asarray(fit(n.convert("RGB"), maxmap), np.float32) / 127.5 - 1
        x, y = a[..., 0], -a[..., 1]
        z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
        out["normal"] = Image.fromarray(((np.stack([x, y, z], -1) + 1) * 127.5).round().astype(np.uint8))
    s = picture(tex + "_spec", paks)
    if s is not None:
        a = np.asarray(fit(s.convert("RGB"), maxmap))     # R metal, G roughness, B occlusion
        ao = a[..., 2] if a[..., 2].max() > 0 else np.full(a.shape[:2], 255, np.uint8)   # two-channel maps have no B
        out["orm"] = Image.fromarray(np.stack([ao, a[..., 1], a[..., 0]], -1))
    return out


# ---------------------------------------------------------------- clips
def anim_tool():
    dll = os.path.join(HERE, "sm2anim/bin/Release/net8.0/sm2anim.dll")
    if not os.path.exists(dll):
        # SaberTools goes in as an environment variable: MSBuild takes the comma in the folder name for a separator
        r = subprocess.run([DOTNET, "build", "-c", "Release", os.path.join(HERE, "sm2anim/sm2anim.csproj")],
                           capture_output=True, text=True, env=dict(os.environ, SaberTools=CONV))
        if r.returncode:
            sys.exit(r.stdout[-2000:])
    return dll


def read_anim(path):
    b, o = open(path, "rb").read(), 4
    frames, n, fps, root = struct.unpack_from("<iifi", b, o); o += 16
    names = []
    for _ in range(n):
        k, = struct.unpack_from("<i", b, o); names.append(b[o + 4:o + 4 + k].decode()); o += 4 + k
    a = np.frombuffer(b, "<f4", frames * n * 7, o).reshape(frames, n, 7).astype(float); o += frames * n * 28
    r = None
    if root:
        r = np.frombuffer(b, "<f4", frames * 7, o).reshape(frames, 7).astype(float); o += frames * 28
    ev = []
    for _ in range(struct.unpack_from("<i", b, o)[0]):
        if not ev: o += 4
        k, = struct.unpack_from("<i", b, o); t = b[o + 4:o + 4 + k].decode(); o += 4 + k
        ev.append((t, *struct.unpack_from("<ffI", b, o))); o += 12
    return dict(frames=frames, names=names, fps=fps, pos=a[..., :3], rot=a[..., 3:], root=r, events=ev)


def speed(clip):
    """how fast the clip's root travels over the ground, metres per second"""
    if clip["root"] is None or clip["frames"] < 2:
        return 0.0
    d = clip["root"][-1, :3] - clip["root"][0, :3]
    return float(math.hypot(d[0], d[2]) / ((clip["frames"] - 1) / clip["fps"]))


def load_clips(names, paks, tmp, quiet=False):
    files = []
    for n in names:
        if os.path.exists(n):
            files.append(n); continue
        for ext in (".sani", ".sani_data"):
            b = paks.read(n + ext)
            if b is not None:
                p = os.path.join(tmp, n + ext); open(p, "wb").write(b)
                if ext == ".sani": files.append(p)
    if not files:
        return {}
    r = dotnet(anim_tool(), "read", tmp, *files)
    if not quiet or "FAIL" in r.stdout or r.stderr.strip():
        print("\n".join(x for x in r.stdout.splitlines() if not quiet or "FAIL" in x) or r.stderr.strip())
    return {os.path.basename(f)[:-5]: read_anim(os.path.join(tmp, os.path.basename(f)[:-5] + ".anim"))
            for f in files if os.path.exists(os.path.join(tmp, os.path.basename(f)[:-5] + ".anim"))}


def gripped(clip, live, bone, rest, parents, hand):
    """A death clip lets go of the weapon and the game's physics takes it: keep it in the hand as in the first frame of live"""
    def world(c, n, f):
        t, q, s = rest[n]
        if n in c["names"]:
            i = c["names"].index(n)
            t, q = c["pos"][f, i], c["rot"][f, i]
        m = compose(t, q, s)
        return m @ world(c, parents[n], f) if parents.get(n) in rest else m
    if bone not in clip["names"]:
        return
    hold, i = world(live, bone, 0) @ np.linalg.inv(world(live, hand, 0)), clip["names"].index(bone)
    for f in range(clip["frames"]):
        clip["pos"][f, i], clip["rot"][f, i], _ = trs(hold @ world(clip, hand, f) @ np.linalg.inv(world(clip, parents[bone], f)))


def borrow(clip, own, model):
    """A clip of a relative (the Ravener's run for the Trygon): its turns, with this model's own bone lengths; the body's
    height and travel are scaled by how high the two carry their CENTRE bone."""
    k = float(np.linalg.norm(model["CENTRE"][0]) / np.linalg.norm(own["CENTRE"][0]))
    keep = [i for i, n in enumerate(clip["names"]) if n in model and n in own]
    c = dict(clip, names=[clip["names"][i] for i in keep], pos=clip["pos"][:, keep].copy(), rot=clip["rot"][:, keep].copy())
    for i, n in enumerate(c["names"]):
        c["pos"][:, i] = c["pos"][:, i] * k if n == "CENTRE" else model[n][0]
    if clip["root"] is not None:
        c["root"] = clip["root"].copy(); c["root"][:, :3] *= k
    return c


def handedness(clip, rest):
    """Is a clip's quaternion the model's or its inverse? Bones a clip never moves keep the model's own pose: ask them.
    Returns (+1 or -1, mean error in degrees that way, the other way, bones asked)."""
    err = {1: [], -1: []}
    for i, n in enumerate(clip["names"]):
        if n not in rest or np.abs(np.diff(clip["rot"][:, i], axis=0)).max(initial=0) > 1e-5:
            continue
        q, r = clip["rot"][0, i], rest[n][1]
        if abs(r[3]) > 0.9999:
            continue
        for s in err:
            d = abs(np.dot(q * [s, s, s, 1], r))
            err[s].append(math.degrees(2 * math.acos(min(1, d))))
    if not err[1]:
        return 1, 0, 0, 0
    a, b = float(np.median(err[1])), float(np.median(err[-1]))
    return (1, a, b, len(err[1])) if a <= b else (-1, b, a, len(err[1]))


# ---------------------------------------------------------------- GLB writer: one skin, one mesh, a primitive per material
class Glb:
    def __init__(self):
        self.bin, self.j = bytearray(), dict(asset={"version": "2.0", "generator": "sm2.py"}, scene=0, scenes=[], nodes=[],
                                             meshes=[], skins=[], accessors=[], bufferViews=[], materials=[], animations=[],
                                             images=[], textures=[], samplers=[{}])

    def view(self, b, **k):
        while len(self.bin) % 4: self.bin.append(0)
        self.j["bufferViews"].append(dict(buffer=0, byteOffset=len(self.bin), byteLength=len(b), **k)); self.bin += b
        return len(self.j["bufferViews"]) - 1

    def acc(self, a, typ, bounds=False):
        ct = {v: k for k, v in CT.items()}[a.dtype.type]
        d = dict(bufferView=self.view(a.tobytes()), componentType=ct, count=len(a), type=typ)
        if bounds:
            f = a.reshape(len(a), -1); d.update(min=f.min(0).tolist(), max=f.max(0).tolist())
        self.j["accessors"].append(d)
        return len(self.j["accessors"]) - 1

    def image(self, im):
        b = io.BytesIO(); im.save(b, "PNG")
        self.j["images"].append(dict(bufferView=self.view(b.getvalue()), mimeType="image/png"))
        self.j["textures"].append(dict(source=len(self.j["images"]) - 1, sampler=0))
        return len(self.j["textures"]) - 1

    def save(self, path):
        j = {k: v for k, v in self.j.items() if v or k == "scene"}
        while len(self.bin) % 4: self.bin.append(0)
        j["buffers"] = [dict(byteLength=len(self.bin))]
        t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4)
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(t) + len(self.bin)) + struct.pack("<II", len(t), 0x4E4F534A) + t
                    + struct.pack("<II", len(self.bin), 0x004E4942) + self.bin)


def held(weapon, names):
    """A weapon's parts as plain triangles in its own space (origin = the grip)"""
    out = []
    g, parent = weapon.g, {c: i for i, n in enumerate(weapon.g["nodes"]) for c in n.get("children", [])}
    holder = {g["meshes"][n["mesh"]]["name"]: i for i, n in reversed(list(enumerate(g["nodes"]))) if "mesh" in n}

    def world(i):
        m = np.array(g["nodes"][i].get("matrix") or compose(*node_trs(g["nodes"][i])), float).reshape(4, 4)
        return m @ world(parent[i]) if i in parent else m
    for n in names:
        mesh, sk = weapon.meshes[n]
        m = np.eye(4) if sk is not None else world(holder[n])
        m[:3, :3] /= np.linalg.norm(m[:3, :3], axis=1, keepdims=True)      # the chain axe's file says 100, for its own editor
        for p in mesh["primitives"]:
            a = p["attributes"]
            pos = (np.c_[weapon.acc(a["POSITION"]), np.ones(g["accessors"][a["POSITION"]]["count"])] @ m)[:, :3]
            nor = weapon.acc(a["NORMAL"]) @ np.linalg.inv(m[:3, :3]).T
            out.append((pos, nor, weapon.acc(a["TEXCOORD_0"]).astype(np.float32), weapon.acc(p["indices"]).reshape(-1, 3).astype(np.uint32),
                        weapon.texture(p["material"])))
    return out


def export(mod, paks, out, lod, show, hide, clips, root, maxtex, maxmap, weapons=(), tint=None, bones=None, swap=(), detail=0):
    """weapons: (bone, Model, part names) each. bones: at most so many; the end bones that carry least go into their parents.
    detail: pixels over the height of the model that are enough (0 = every picture as large as maxtex allows)"""
    g, w = mod.g, Glb()
    names = mod.pick(lod, show, hide)
    skin = next((mod.meshes[n][1] for n in names if mod.meshes[n][1] is not None), None)
    parent = {c: i for i, n in enumerate(g["nodes"]) for c in n.get("children", [])}
    holder = {}                                          # rigid part -> its node
    for i, n in enumerate(g["nodes"]):
        if "mesh" in n and "skin" not in n:
            holder.setdefault(g["meshes"][n["mesh"]]["name"], i)
    if skin is not None:                                 # the rigs hold the skeleton twice; weapon bones hang on the one that stays still
        moving = {g["nodes"][i].get("name"): i for i in g["skins"][skin]["joints"]}
        parent = {c: moving.get(g["nodes"][i].get("name"), i) if c not in moving.values() else i for c, i in parent.items()}
    fold = {}
    if skin is None:                                     # vehicle, prop: one bone per part, so a turret can still turn
        joints = []
        for n in names:
            chain, i = [], holder[n]
            while i is not None:
                chain.append(i); i = parent.get(i)
            joints += [i for i in reversed(chain) if i not in joints]
        source = joints
    else:
        source = g["skins"][skin]["joints"]
        used = {next(i for i, n in enumerate(g["nodes"]) if n.get("name") == bone) for bone, _, _ in weapons}
        # only bones that carry something, and all bones above them: the skin leaves out some in between (the hips of a Warrior)
        for n in names:
            mesh, sk = mod.meshes[n]
            if sk is None:
                used.add(holder[n]); continue
            for p in mesh["primitives"]:
                j, wt = mod.acc(p["attributes"]["JOINTS_0"]), mod.acc(p["attributes"]["WEIGHTS_0"])
                used |= {g["skins"][sk]["joints"][k] for k in np.unique(j[wt > 0])}
        joints = []
        for n in sorted(used):
            chain = []
            while n is not None and n not in joints:
                chain.append(n); n = parent.get(n)
            joints += reversed(chain)
        if bones and len(joints) > bones:
            load, kids = dict.fromkeys(joints, 0.0), {n: sum(parent.get(k) == n for k in joints) for n in joints}
            for n in names:
                mesh, sk = mod.meshes[n]
                if sk is None:
                    load[holder[n]] += 1e9; continue
                for p in mesh["primitives"]:
                    j, wt = mod.acc(p["attributes"]["JOINTS_0"]), mod.acc(p["attributes"]["WEIGHTS_0"])
                    for k, x in enumerate(np.bincount(j.reshape(-1), wt.reshape(-1).astype(float), len(source))):
                        if x: load[g["skins"][sk]["joints"][k]] += x
            for bone, _, _ in weapons:
                load[next(i for i, n in enumerate(g["nodes"]) if n.get("name") == bone)] += 1e9
            while len(joints) > bones:
                end = min((n for n in joints if not kids[n] and parent.get(n) in load), key=load.get)
                up = parent[end]
                fold[end] = up; load[up] += load.pop(end); kids[up] -= 1; joints.remove(end)
    slot = {n: i for i, n in enumerate(joints)}

    def carried(n):
        while n in fold: n = fold[n]
        return slot.get(n, 0)
    rest = {}
    for i, n in enumerate(joints):
        t, q, s = node_trs(g["nodes"][n])
        rest[g["nodes"][n].get("name", f"node{n}")] = (t, q, s)
        w.j["nodes"].append(dict(name=g["nodes"][n].get("name", f"node{n}"), translation=t.tolist(), rotation=q.tolist(), scale=s.tolist()))
    roots = []
    for i, n in enumerate(joints):
        if parent.get(n) in slot:
            w.j["nodes"][slot[parent[n]]].setdefault("children", []).append(i)
        else:
            roots.append(i)
    def world(i):
        m = np.array(g["nodes"][i].get("matrix") or compose(*node_trs(g["nodes"][i])), float).reshape(4, 4)
        return m @ world(parent[i]) if i in parent else m
    if skin is None:
        ibm = np.array([np.linalg.inv(world(i)).reshape(16) for i in joints], np.float32)
    else:
        own = dict(zip(source, mod.acc(g["skins"][skin]["inverseBindMatrices"])))
        ibm = np.array([own[i] if i in own else np.linalg.inv(world(i)).reshape(16) for i in joints], np.float32)
        remap = np.array([carried(i) for i in source], np.uint16)
    w.j["skins"].append(dict(joints=list(range(len(joints))), inverseBindMatrices=w.acc(ibm, "MAT4")))

    groups, flipped, total, low, high = {}, 0, 0, 1e9, -1e9
    for n in names:
        mesh, sk = mod.meshes[n]
        carrier = None
        if sk is None:
            carrier = holder[n]
            while carrier is not None and carrier not in slot: carrier = parent.get(carrier)
            if carrier is None: carrier = joints[0]
        elif g["skins"][sk]["joints"] != source:
            sys.exit(f"{n} hangs on another skeleton")
        for p in mesh["primitives"]:
            a = p["attributes"]
            pos, nor = mod.acc(a["POSITION"]).astype(np.float32), mod.acc(a["NORMAL"]).astype(np.float32)
            if carrier is None:
                j, wt = remap[mod.acc(a["JOINTS_0"])], mod.acc(a["WEIGHTS_0"]).astype(np.float32)
            else:
                m = world(holder[n])
                pos = (np.c_[pos, np.ones(len(pos))] @ m)[:, :3].astype(np.float32)
                nor = nor @ np.linalg.inv(m[:3, :3]).T
                nor = (nor / np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-9)).astype(np.float32)
                j, wt = np.zeros((len(pos), 4), np.uint16), np.zeros((len(pos), 4), np.float32)
                j[:, 0], wt[:, 0] = slot[carrier], 1
            f = mod.acc(p["indices"]).reshape(-1, 3).astype(np.uint32)
            face = np.cross(pos[f[:, 1]] - pos[f[:, 0]], pos[f[:, 2]] - pos[f[:, 0]])
            if np.sum(np.einsum("ij,ij->i", face, nor[f].sum(1)) < 0) > len(f) / 2:      # the converter turns faces inside out
                f = f[:, ::-1]; flipped += len(f)
            total += len(f); low, high = min(low, pos[:, 1].min()), max(high, pos[:, 1].max())
            wt = wt / np.maximum(wt.sum(1, keepdims=True), 1e-9)
            groups.setdefault(mod.texture(p["material"]), []).append((pos, nor, mod.acc(a["TEXCOORD_0"]).astype(np.float32), j, wt, f))
    for bone, weapon, parts in weapons:
        at = next(i for i, n in enumerate(g["nodes"]) if n.get("name") == bone)
        m = world(at)
        for pos, nor, uv, f, tex in held(weapon, parts):
            pos = (np.c_[pos, np.ones(len(pos))] @ m)[:, :3].astype(np.float32)
            nor = nor @ np.linalg.inv(m[:3, :3]).T
            nor = (nor / np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-9)).astype(np.float32)
            face = np.cross(pos[f[:, 1]] - pos[f[:, 0]], pos[f[:, 2]] - pos[f[:, 0]])
            if np.sum(np.einsum("ij,ij->i", face, nor[f].sum(1)) < 0) > len(f) / 2:
                f = f[:, ::-1]
            j, wt = np.zeros((len(pos), 4), np.uint16), np.zeros((len(pos), 4), np.float32)
            j[:, 0], wt[:, 0] = slot[at], 1
            total += len(f)
            groups.setdefault(tex, []).append((pos, nor, uv, j, wt, f))
    prims, sets, missing = [], {}, []
    for (tex, sub), ps in groups.items():
        base = np.cumsum([0] + [len(p[0]) for p in ps])
        cat = [np.concatenate([p[i] for p in ps]) for i in range(5)]
        f = np.concatenate([p[5] + b for p, b in zip(ps, base)]).astype(np.uint32).reshape(-1, 1)
        if tex not in sets:
            side = maxtex
            if detail:                                   # as many pixels as the surface needs, not 2048 for every buckle
                skin_, paper = 0.0, 0.0
                for (other, _), qs in groups.items():
                    for q in qs if other == tex else ():
                        a, b, c = (q[0][q[5][:, k]] for k in range(3))
                        skin_ += np.linalg.norm(np.cross(b - a, c - a), axis=1).sum() / 2
                        a, b, c = (q[2][q[5][:, k]] for k in range(3))
                        paper += np.abs((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]).sum() / 2
                if skin_ > 0 and paper > 0:
                    side = int(np.clip(2 ** math.ceil(math.log2(detail / max(high - low, 0.1) * math.sqrt(skin_ / paper))), 128, maxtex))
            m = material(tex, paks, side, min(maxmap, side), tint, swap)
            sets[tex] = {k: w.image(v) for k, v in m.items()}
            if not m: missing.append(tex)
        s, pbr = sets[tex], dict(metallicFactor=0.0, roughnessFactor=0.55)
        mat = dict(name=f"{tex}.{sub}", pbrMetallicRoughness=pbr, extras=dict(submaterial=sub))
        if "color" in s: pbr["baseColorTexture"] = dict(index=s["color"])
        else: pbr["baseColorFactor"] = [0.30, 0.08, 0.16, 1] if sub == "chitin" else [0.62, 0.50, 0.42, 1]
        if "orm" in s:
            pbr.update(metallicRoughnessTexture=dict(index=s["orm"]), metallicFactor=1.0, roughnessFactor=1.0)
            mat["occlusionTexture"] = dict(index=s["orm"])
        if "normal" in s: mat["normalTexture"] = dict(index=s["normal"])
        w.j["materials"].append(mat)
        prims.append(dict(attributes=dict(POSITION=w.acc(cat[0], "VEC3", True), NORMAL=w.acc(cat[1], "VEC3"), TEXCOORD_0=w.acc(cat[2], "VEC2"),
                                          JOINTS_0=w.acc(cat[3], "VEC4"), WEIGHTS_0=w.acc(cat[4], "VEC4")),
                          indices=w.acc(f, "SCALAR"), material=len(w.j["materials"]) - 1))
    w.j["meshes"].append(dict(name=mod.name, primitives=prims))
    w.j["nodes"].append(dict(name=mod.name + "_mesh", mesh=0, skin=0))
    w.j["scenes"].append(dict(nodes=roots + [len(w.j["nodes"]) - 1]))

    where = {n["name"]: i for i, n in enumerate(w.j["nodes"][:len(joints)])}
    for new, c in clips.items():
        sign, err, other, asked = handedness(c, rest)
        hit = [n for n in c["names"] if n in where]
        print(f"  clip {new}: {len(hit)} of {len(where)} bones, still bones are {err:.2f} deg off the model "
              f"({other:.1f} with the rotation reversed, {asked} asked)")
        t = w.acc((np.arange(c["frames"]) / c["fps"]).astype(np.float32), "SCALAR", True)
        an = dict(name=new, samplers=[], channels=[])
        for i, n in enumerate(c["names"]):
            if n not in where: continue
            pos, rot = c["pos"][:, i].copy(), c["rot"][:, i] * [sign, sign, sign, 1]
            if root and c["root"] is not None and where[n] in roots:
                pos = pos + c["root"][:, :3] - c["root"][0, :3]
            for v, typ, path in ((pos, "VEC3", "translation"), (rot, "VEC4", "rotation")):
                an["samplers"].append(dict(input=t, output=w.acc(v.astype(np.float32), typ), interpolation="LINEAR"))
                an["channels"].append(dict(sampler=len(an["samplers"]) - 1, target=dict(node=where[n], path=path)))
        w.j["animations"].append(an)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    w.save(out)
    print(f"{out}: {total} triangles, {len(joints)} bones, {len(prims)} materials, {len(clips)} clips, {os.path.getsize(out) // 1024} KB"
          + (f"; no pictures for {', '.join(missing)}" if missing else "") + (f"; {flipped} faces turned" if flipped else ""))
    return dict(tris=total, height=float(high - low), bones=len(joints), missing=missing)


def selftest():
    """No clip ships with the Mod Tools: make one on the sample Hormagaunt with Saber's own writer, read it back."""
    tpl = os.path.join(TOOLS, "ModelConverter/Tutorials/assets/example_04/result/tpl/cc_hormagaunt.tpl/cc_hormagaunt.tpl")
    mod, paks = Model(tpl, Paks()), Paks()
    with tempfile.TemporaryDirectory() as tmp:
        skin = mod.g["skins"][0]["joints"]
        names = [mod.g["nodes"][n]["name"] for n in skin]
        rest = [node_trs(mod.g["nodes"][n]) for n in skin]
        frames, fps = 31, 30.0
        a = np.zeros((frames, len(names), 7), np.float32)
        for i, (t, q, s) in enumerate(rest):
            a[:, i, :3], a[:, i, 3:] = t, q
        swing = {"HEAD": .35, "jaw": .4, "ARM1L": .6, "ARM1R": -.6, "LEG1L": .45, "LEG1R": -.45, "TAIL1": .3, "TAIL3": .3}
        for n, k in swing.items():
            i, (x, y, z, c) = names.index(n), rest[names.index(n)][1]
            h = k / 2 * np.sin(np.arange(frames) / (frames - 1) * 2 * np.pi)
            s2, c2 = np.sin(h), np.cos(h)                       # rest * turn about the bone's own z axis
            a[:, i, 3:] = np.stack([x * c2 + y * s2, y * c2 - x * s2, z * c2 + c * s2, c * c2 - z * s2], -1)
        a[:, names.index("CENTRE"), 1] += .06 * np.sin(np.arange(frames) / (frames - 1) * 4 * np.pi)
        src = os.path.join(tmp, "in.anim")
        with open(src, "wb") as f:
            f.write(b"SANM" + struct.pack("<iifi", frames, len(names), fps, 0))
            for n in names: f.write(struct.pack("<i", len(n)) + n.encode())
            f.write(a.tobytes() + struct.pack("<i", 0))
        ok, clips = True, {}
        for kind in ("inline", "stream"):
            p = os.path.join(tmp, f"test_{kind}.sani")
            r = dotnet(anim_tool(), "write", src, p, *(["stream"] if kind == "stream" else []))
            if r.returncode: sys.exit(r.stderr)
            c = load_clips([p], paks, tmp)[f"test_{kind}"]
            dp = np.abs(c["pos"] - a[..., :3]).max() * 1000
            dq = np.degrees(2 * np.arccos(np.clip(np.abs((c["rot"] * a[..., 3:]).sum(-1)), 0, 1))).max()
            print(f"  {kind}: largest error {dp:.3f} mm, {dq:.3f} deg"); ok &= dp < .5 and dq < .1
            clips["idle" if kind == "inline" else "move"] = c
        for lod in (0, 1, 2, 3):
            export(mod, paks, os.path.join(OUT, f"selftest_hormagaunt_lod{lod}.glb"), lod,
                   ["hormagaunt_mesh", "head_04", "blades_01", "chest_armor_default"], [], clips, False, 1024, 512)
    print("PASS" if ok else "FAIL"); return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["index", "find", "show", "export", "clips", "keep", "selftest"])
    ap.add_argument("arg", nargs="?"); ap.add_argument("out", nargs="?")
    ap.add_argument("--lod", type=int, default=1); ap.add_argument("--tris", type=int)
    ap.add_argument("--show", default=""); ap.add_argument("--hide", default=""); ap.add_argument("--clips", default="")
    ap.add_argument("--root", action="store_true")
    ap.add_argument("--maxtex", type=int, default=1024); ap.add_argument("--maxmap", type=int, default=512)
    a = ap.parse_args()
    lst = lambda s: [x for x in s.split(",") if x]
    if a.cmd == "selftest": sys.exit(selftest())
    if not a.arg: ap.error("what?")
    if a.cmd == "keep": return cmd_keep(a.arg, a.out)
    if a.cmd == "index": return cmd_index(os.path.expanduser(a.arg))
    paks = Paks()
    if a.cmd == "find":
        for n, (p, s) in sorted(paks.where.items()):
            if re.search(a.arg, n, re.I): print(f"{s:>11}  {os.path.basename(p):28} {n}")
        return
    if a.cmd == "clips":
        with tempfile.TemporaryDirectory() as tmp:
            hits = sorted({n.rsplit("/", 1)[-1][:-5] for n in paks.where if n.endswith(".sani") and re.search(a.arg, n, re.I)})
            for i in range(0, len(hits), 200):
                for n, c in load_clips(hits[i:i + 200], paks, tmp, quiet=True).items():
                    print(f"{n:70} {c['frames']:4} frames {(c['frames'] - 1) / c['fps']:5.2f} s {len(c['names']):4} bones  root moves {speed(c):5.2f} m/s")
        return
    mod = Model(os.path.expanduser(a.arg), paks)
    if a.cmd == "show":
        n = max(max(v) for v in mod.parts.values()) + 1
        print(f"{'part':34}" + "".join(f"{'LOD' + str(i):>9}" for i in range(n)) + "  materials")
        for p, v in mod.parts.items():
            if p.endswith("_cdt"): continue
            mats = sorted({"%s.%s" % mod.texture(q["material"]) for q in mod.meshes[v[0] if 0 in v else v[min(v)]][0]["primitives"]})
            print(f"{p + (' *' if SKIP.search(p) else ''):34}" + "".join(f"{mod.tris(v[i]) if i in v else '-':>9}" for i in range(n)) + "  " + ", ".join(mats))
        print("* left out unless asked for with --show")
        return
    show, hide = lst(a.show), lst(a.hide)
    if a.tris:
        a.lod = mod.nearest(a.tris, show, hide)
        print(f"level {a.lod} is nearest to {a.tris} triangles")
    want = {c.split("=")[0]: c.split("=")[-1] for c in lst(a.clips)}
    with tempfile.TemporaryDirectory() as tmp:
        clips = load_clips(list(want), paks, tmp) if want else {}
        export(mod, paks, a.out or os.path.join(OUT, mod.name + ".glb"), a.lod, show, hide,
               {want.get(k, k): v for k, v in clips.items()}, a.root, a.maxtex, a.maxmap)


if __name__ == "__main__":
    main()
