"""Looking at a figure without Blender: reads a GLB (also Tripo's packed ones) and draws it on the graphics card, in seconds, beside a game test and outside the art queue.

    ~/.cache/dow4-build/own-art/ve-gl/bin/python glview.py turn <file.glb> <out.jpg> [yaw]                      six plain views
    ... glview.py parts <seg.glb> <out.jpg> [yaw]                                                                a cut model, every part with its number, and a table
    ... glview.py poses <figure.glb> <out.jpg> clip:frame ...    (AZ=25,115 EL=18 SIZE=500 COLS=6)               poses of a finished figure
The environment: uv venv; uv pip install numpy pillow scipy moderngl meshoptimizer mathutils. Used as a module by reel.py."""
import io, json, math, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
FONT = lambda s: ImageFont.truetype("/usr/share/fonts/open-sans/OpenSans-Bold.ttf", s)


def qmat(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
def trs(t, r, s): m = np.zeros(np.shape(t)[:-1] + (4, 4)); m[..., :3, :3] = qmat(r) * np.asarray(s)[..., None, :]; m[..., :3, 3] = t; m[..., 3, 3] = 1; return m


class Glb:
    """meshes in the turned world of Blender: Z up, he faces -Y"""
    def __init__(s, path, yaw=0., images=True):
        d = open(path, "rb").read(); n = struct.unpack_from("<I", d, 12)[0]; s.j = j = json.loads(d[20:20 + n]); s.bin = d[28 + n:]; s.cache = {}; N = j["nodes"]; s.par = [-1] * len(N)
        for i, x in enumerate(N):
            for c in x.get("children", []): s.par[c] = i
        s.rest = np.stack([np.array(x["matrix"], float).reshape(4, 4).T if "matrix" in x else trs(np.array(x.get("translation", (0, 0, 0)), float), np.array(x.get("rotation", (0, 0, 0, 1)), float), np.array(x.get("scale", (1, 1, 1)), float)) for x in N])
        s.order = []; st = [i for i in range(len(N)) if s.par[i] < 0]
        while st: i = st.pop(); s.order.append(i); st += N[i].get("children", [])
        a = math.radians(yaw); s.up = np.array([[math.cos(a), -math.sin(a), 0, 0], [math.sin(a), math.cos(a), 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]) @ np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]); s.prims = []; W = s.world(s.rest)
        for i, x in enumerate(N):
            if "mesh" not in x or x.get("name", "").startswith("Icosphere"): continue
            for p in j["meshes"][x["mesh"]]["primitives"]:
                A = p["attributes"]; q = dict(name=x.get("name", str(i)), node=i, pos=s.acc(A["POSITION"]), idx=s.acc(p["indices"]).reshape(-1, 3).astype(np.int64)); q["uv"] = s.acc(A["TEXCOORD_0"]) if "TEXCOORD_0" in A else np.zeros((len(q["pos"]), 2)); skin = x.get("skin")
                if "JOINTS_0" in A and skin is not None: q["joints"], w = s.acc(A["JOINTS_0"], raw=True).astype(int), s.acc(A["WEIGHTS_0"]); q["weights"] = w / w.sum(1, keepdims=True); q["skin"] = skin
                q["nrm"] = s.acc(A["NORMAL"]) if "NORMAL" in A else normals(q["pos"], q["idx"]); q["mat"] = p.get("material")
                if skin is None: m = W[i]; q["pos"] = q["pos"] @ m[:3, :3].T + m[:3, 3]; r = q["nrm"] @ np.linalg.inv(m[:3, :3]); q["nrm"] = r / np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9)
                s.prims.append(q)
        s.pics = {k: {} for k in {q["mat"] for q in s.prims}}
        if images:
            for k in s.pics:
                if k is None: continue
                m = j["materials"][k]; pbr = m.get("pbrMetallicRoughness", {}); s.pics[k] = {"base": s.image(pbr.get("baseColorTexture")), "orm": s.image(pbr.get("metallicRoughnessTexture")), "normal": s.image(m.get("normalTexture"))}
        s.clips = {a["name"]: a for a in j.get("animations", [])}
    def view(s, i):
        if i in s.cache: return s.cache[i]
        v = s.j["bufferViews"][i]; e = v.get("extensions", {}).get("EXT_meshopt_compression")
        if not e: o = v.get("byteOffset", 0); b = s.bin[o:o + v["byteLength"]], v.get("byteStride", 0)
        else:
            import meshoptimizer._loader as L, ctypes
            src = np.frombuffer(s.bin, np.uint8, e["byteLength"], e.get("byteOffset", 0)).copy(); c, st = e["count"], e["byteStride"]; out = np.zeros(c * st, np.uint8); P = lambda a: a.ctypes.data_as(ctypes.c_void_p); f = {"ATTRIBUTES": "meshopt_decodeVertexBuffer", "TRIANGLES": "meshopt_decodeIndexBuffer", "INDICES": "meshopt_decodeIndexSequence"}[e["mode"]]
            fn = getattr(L.lib, f); fn.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t]; fn.restype = ctypes.c_int; r = fn(P(out), c, st, P(src), len(src)); assert r == 0, (f, r); g = e.get("filter", "NONE")
            if g != "NONE": fn = getattr(L.lib, {"OCTAHEDRAL": "meshopt_decodeFilterOct", "QUATERNION": "meshopt_decodeFilterQuat", "EXPONENTIAL": "meshopt_decodeFilterExp"}[g]); fn.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t]; fn.restype = None; fn(P(out), c, st)
            b = out.tobytes(), st
        s.cache[i] = b; return b
    def acc(s, i, raw=False):
        a = s.j["accessors"][i]; t = CT[a["componentType"]]; k = NC[a["type"]]; b, st = s.view(a["bufferView"]); o = a.get("byteOffset", 0); size = np.dtype(t).itemsize * k; st = st or size; c = a["count"]
        q = np.frombuffer(b, t, c * k, o).reshape(c, k) if st == size else np.lib.stride_tricks.as_strided(np.frombuffer(b, np.uint8)[o:], (c, size), (st, 1)).copy().view(t).reshape(c, k)
        if raw or t == np.uint32: return q
        q = q.astype(float); return np.maximum(q / np.iinfo(t).max, -1) if a.get("normalized") and t != np.float32 else q
    def image(s, ref):
        if not ref: return None
        t = s.j["textures"][ref["index"]]; k = t.get("source", t.get("extensions", {}).get("EXT_texture_webp", {}).get("source")); return Image.open(io.BytesIO(s.view(s.j["images"][k]["bufferView"])[0])).convert("RGB")
    def world(s, local):
        W = np.empty_like(local)
        for i in s.order: W[i] = (W[s.par[i]] if s.par[i] >= 0 else s.up) @ local[i]
        return W
    def length(s, clip): return max(s.acc(x["input"])[-1, 0] for x in s.clips[clip]["samplers"])
    def pose(s, clip, t):
        """local transforms of all nodes at a second of a clip"""
        T = {i: [np.array(x.get("translation", (0, 0, 0)), float), np.array(x.get("rotation", (0, 0, 0, 1)), float), np.array(x.get("scale", (1, 1, 1)), float)] for i, x in enumerate(s.j["nodes"])}; a = s.clips[clip]
        for c in a["channels"]:
            m = a["samplers"][c["sampler"]]; k = (clip, c["sampler"])
            if k not in s.cache: s.cache[k] = s.acc(m["input"])[:, 0], s.acc(m["output"])
            x, y = s.cache[k]; i = min(max(int(np.searchsorted(x, t, "right")) - 1, 0), len(x) - 1); n = min(i + 1, len(x) - 1); u = 0 if n == i else min(max((t - x[i]) / (x[n] - x[i]), 0), 1); p, q = y[i], y[n]; w = {"translation": 0, "rotation": 1, "scale": 2}[c["target"]["path"]]
            if w == 1: q = -q if p @ q < 0 else q; v = p + (q - p) * u; v = v / np.linalg.norm(v)
            else: v = p + (q - p) * u
            T[c["target"]["node"]][w] = v
        return np.stack([trs(*T[i]) for i in range(len(T))])
    def skinned(s, clip=None, t=0.):
        """(prim, places, normals) in a pose"""
        W = s.world(s.rest if clip is None else s.pose(clip, t)); out = []
        for q in s.prims:
            if "skin" not in q: out.append((q, q["pos"], q["nrm"])); continue
            k = s.j["skins"][q["skin"]]; key = ("ibm", q["skin"])
            if key not in s.cache: s.cache[key] = s.acc(k["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
            M = W[k["joints"]] @ s.cache[key]; B = np.einsum("vk,vkij->vij", q["weights"], M[q["joints"]]); p = np.einsum("vij,vj->vi", B[:, :3, :3], q["pos"]) + B[:, :3, 3]; n = np.einsum("vij,vj->vi", B[:, :3, :3], q["nrm"]); out.append((q, p, n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)))
        return out


def normals(p, f): n = np.zeros_like(p); c = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); [np.add.at(n, f[:, k], c) for k in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


VS = """#version 330
in vec3 p; in vec3 n; in vec2 u; uniform mat4 mvp; uniform mat4 sun; out vec3 P; out vec3 N; out vec2 U; out vec4 S;
void main(){ P = p; N = n; U = u; S = sun * vec4(p, 1); gl_Position = mvp * vec4(p, 1); }"""
FS = """#version 330
in vec3 P; in vec3 N; in vec2 U; in vec4 S; out vec4 C; uniform vec3 eye; uniform vec3 L; uniform sampler2D tb; uniform sampler2D to; uniform sampler2D tn; uniform sampler2DShadow sh; uniform vec4 flat_; uniform int mode; uniform vec3 key; uniform vec3 sky; uniform vec3 ground; uniform float gloss;
vec3 lin(vec3 c){ return pow(c, vec3(2.2)); }
float shade(vec3 n){ vec3 s = S.xyz / S.w * .5 + .5; float b = .0016 + .004 * (1 - max(dot(n, L), 0)), a = 0; for (int i = -1; i < 2; i++) for (int j = -1; j < 2; j++) a += texture(sh, vec3(s.xy + vec2(i, j) / 2048., s.z - b)); return any(lessThan(s.xy, vec2(0))) || any(greaterThan(s.xy, vec2(1))) ? 1. : a / 9; }
vec3 env(vec3 d, float r){ float t = smoothstep(-.35 - r * .5, .35 + r * .5, d.z); return mix(ground, sky, t) * (1 + .6 * (1 - r) * smoothstep(.5, .9, d.z)); }
void main(){ vec3 n = normalize(N), v = normalize(eye - P); if (!gl_FrontFacing) n = -n; vec3 b = flat_.rgb; float r = .85, m = 0, ao = 1;
 if (mode == 1) { b = lin(texture(tb, U).rgb); vec3 o = texture(to, U).rgb; ao = o.r; r = clamp(o.g, .08, 1); m = o.b; vec3 t = texture(tn, U).rgb * 2 - 1; vec3 dp1 = dFdx(P), dp2 = dFdy(P); vec2 d1 = dFdx(U), d2 = dFdy(U); vec3 q1 = cross(dp2, n), q2 = cross(n, dp1); vec3 T = q1 * d1.x + q2 * d2.x, B = q1 * d1.y + q2 * d2.y; float k = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); n = normalize(mat3(T * k, -B * k, n) * vec3(t.x, t.y, t.z)); }
 if (mode == 2) { C = vec4(pow(flat_.rgb * (.45 + .55 * max(dot(n, v), 0)), vec3(1)), 1); return; }
 if (mode == 3) { C = vec4(flat_.rgb, 1); return; }
 vec3 h = normalize(v + L), f0 = mix(vec3(.04), b, m), d = b * (1 - m); float nl = max(dot(n, L), 0), nv = max(dot(n, v), 1e-3), nh = max(dot(n, h), 0), a = r * r, a2 = a * a; float D = a2 / (3.1416 * pow(nh * nh * (a2 - 1) + 1, 2)), k = a / 2, G = 1 / ((nl * (1 - k) + k) * (nv * (1 - k) + k) * 4);
 vec3 F = f0 + (1 - f0) * pow(1 - max(dot(h, v), 0), 5); float s = shade(n); vec3 c = (d / 3.1416 + D * G * F) * nl * key * s; vec3 Fa = f0 + (max(vec3(1 - r), f0) - f0) * pow(1 - nv, 5);
 c += ao * (d * env(n, 1.) + Fa * env(reflect(-v, n), r) * (1 - .5 * r)); c = mix(c, c / (1 + c) * 1.25, .5); C = vec4(pow(clamp(c, 0, 1), vec3(1 / 2.2)), 1); }"""


class View:
    """draw(list of things, camera) -> picture. A thing: (places, normals, uv, faces, pictures or colour). Light: a pale day, or "dusk" """
    LIGHT = {"day": ((3.6, 3.4, 3.1), (.62, .68, .78), (.30, .28, .26)), "dusk": ((1.5, 1.25, 1.0), (.16, .18, .23), (.07, .06, .06))}
    def __init__(s, w, h, light="day", aa=8):
        import moderngl as gl
        s.gl = gl; s.c = c = gl.create_standalone_context(backend="egl"); s.w, s.h = w, h; s.p = c.program(vertex_shader=VS, fragment_shader=FS); s.ms = c.framebuffer([c.renderbuffer((w, h), 4, samples=aa)], c.depth_renderbuffer((w, h), samples=aa)); s.out = c.framebuffer([c.renderbuffer((w, h), 4)])
        s.sh = c.depth_texture((2048, 2048)); s.sh.compare_func = "<="; s.sf = c.framebuffer(depth_attachment=s.sh); s.tex = {}; s.light = s.LIGHT[light]; c.enable(gl.DEPTH_TEST); s.L = np.array((.45, -.55, .9)); s.L = s.L / np.linalg.norm(s.L)
    def texture(s, im, data):
        k = id(im)
        if k not in s.tex: t = s.c.texture(im.size, 3, im.tobytes(), alignment=1); t.build_mipmaps(); t.anisotropy = 8.; s.tex[k] = t, im
        return s.tex[k][0]
    def draw(s, things, eye, mid, fov=0., high=1.05, bg=(.55, .58, .62), floor=(.20, .19, .175), span=3.):
        """fov 0 = straight view "high" metres high; span: how much around `mid` the shadow covers"""
        gl, c = s.gl, s.c; eye, mid = np.array(eye, float), np.array(mid, float); V = look(eye, mid); A = s.w / s.h
        if fov: f = 1 / math.tan(math.radians(fov) / 2); n_, f_ = .05, 200.; P = np.array([[f / A, 0, 0, 0], [0, f, 0, 0], [0, 0, (f_ + n_) / (n_ - f_), 2 * f_ * n_ / (n_ - f_)], [0, 0, -1, 0]])
        else: P = np.diag((2 / (high * A), 2 / high, -2 / 100, 1.)); P[2, 3] = 0
        SV = look(mid + s.L * 20, mid); SP = np.diag((2 / span, 2 / span, -2 / 60, 1.)); SUN = SP @ SV; MVP = P @ V; u = s.p; todo = list(things)
        if floor is not None: g = span * 8; q = np.array([(-g, -g, 0), (g, -g, 0), (g, g, 0), (-g, g, 0)], float) + (mid[0], mid[1], 0); todo.append((q, np.tile((0, 0, 1.), (4, 1)), np.zeros((4, 2)), np.array([(0, 1, 2), (0, 2, 3)]), tuple(floor)))
        bufs = []
        for p, n, uv, f, look_ in todo: vb = c.buffer(np.hstack([p, n, uv]).astype("f4").tobytes()); ib = c.buffer(np.asarray(f).astype("u4").tobytes()); bufs.append((vb, ib, c.vertex_array(u, [(vb, "3f 3f 2f", "p", "n", "u")], ib), look_))
        u["sun"].write(SUN.T.astype("f4").tobytes()); u["L"].value = tuple(s.L); u["eye"].value = tuple(eye); u["key"].value, u["sky"].value, u["ground"].value = s.light
        for k, i in (("tb", 0), ("to", 1), ("tn", 2), ("sh", 3)): u[k].value = i
        s.sf.use(); s.sf.clear(depth=1.); u["mvp"].write(SUN.T.astype("f4").tobytes()); u["mode"].value = 3; dummy = s.texture(WHITE, 0); [dummy.use(i) for i in range(3)]
        x = s.c.depth_texture((1, 1)); x.compare_func = "<="; x.use(3)
        for _, _, a, _ in bufs: a.render()
        s.sh.use(3); s.ms.use(); s.ms.clear(*bg, 1., depth=1.); u["mvp"].write(MVP.T.astype("f4").tobytes())
        for _, _, a, l in bufs:
            if isinstance(l, dict) and l.get("base"): s.texture(l["base"], 0).use(0); s.texture(l.get("orm") or GREY, 1).use(1); s.texture(l.get("normal") or FLAT, 1).use(2); u["mode"].value = 1
            else: l = l if isinstance(l, tuple) else (.5, .5, .5); u["flat_"].value = (*l[:3], 1); u["mode"].value = l[3] if len(l) > 3 else 0
            a.render()
        c.copy_framebuffer(s.out, s.ms); im = Image.frombytes("RGB", (s.w, s.h), s.out.read(components=3, alignment=1)).transpose(Image.FLIP_TOP_BOTTOM); s.at = lambda q: ((MVP @ (*q, 1.))[0] / (MVP @ (*q, 1.))[3] * .5 + .5) * s.w * 1. if False else project(MVP, q, s.w, s.h)
        for vb, ib, a, _ in bufs: a.release(); vb.release(); ib.release()
        x.release(); return im
WHITE, GREY, FLAT = Image.new("RGB", (4, 4), "white"), Image.new("RGB", (4, 4), (255, 170, 0)), Image.new("RGB", (4, 4), (128, 128, 255))
def project(M, q, w, h): r = M @ np.array((*q, 1.)); return ((r[0] / r[3] * .5 + .5) * w, (.5 - r[1] / r[3] * .5) * h)
def look(e, m): d = e - m; d = d / np.linalg.norm(d); r = np.cross((0, 0, 1.), d); r = r / np.linalg.norm(r) if np.linalg.norm(r) > 1e-6 else np.array((1., 0, 0)); M = np.eye(4); M[:3, :3] = r, np.cross(d, r), d; M[:3, 3] = -M[:3, :3] @ e; return M
def way(az, el): a, e = math.radians(az), math.radians(el); return np.array((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
def things(g, clip=None, t=0., at=(0, 0, 0), turn=0., size=1.):
    a = math.radians(turn); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); return [(p @ R.T * size + at, n @ R.T, q["uv"], q["idx"], g.pics[q["mat"]] or (.5, .5, .5)) for q, p, n in g.skinned(clip, t)]
def grid(L, cols): w, h = L[0].size; o = Image.new("RGB", (w * cols, h * -(-len(L) // cols)), "white"); [o.paste(x, (i % cols * w, i // cols * h)) for i, x in enumerate(L)]; return o


def main():
    a = sys.argv[1:]; S = int(os.environ.get("SIZE", 700)); v = View(S, S)
    if a[0] == "turn":
        g = Glb(a[1], float(a[3]) if len(a) > 3 else 0); T = things(g); q = np.concatenate([t[0] for t in T]); lo, hi = q.min(0), q.max(0); m = (lo + hi) / 2; r = (hi - lo).max() * 1.08; print("box", lo.round(3), hi.round(3), "faces", sum(len(t[3]) for t in T))
        grid([v.draw(T, m + way(z, e) * 10, m, high=r, floor=None, span=r * 1.5, bg=(.78, .8, .83)) for z, e in ((0, 0), (90, 0), (180, 0), (270, 0), (35, 45), (0, 89))], 3).save(a[2], quality=92)
    elif a[0] == "parts":
        import colorsys
        g = Glb(a[1], float(a[3]) if len(a) > 3 else 0, images=False); num = lambda q: int("".join(c for c in q["name"].split(".")[0].split("_")[-1] if c.isdigit()) or 0); P = sorted(g.prims, key=num); q = np.concatenate([p["pos"] for p in P]); lo, hi = q.min(0), q.max(0); k = 1 / (hi[2] - lo[2]); L = []
        for p in P: p["pos"] = (p["pos"] - (0, 0, lo[2])) * k; i = num(p); b0, b1 = p["pos"].min(0), p["pos"].max(0); print(i, len(p["idx"]), "mid", p["pos"].mean(0).round(3), "box", b0.round(3), b1.round(3))
        col = lambda i: (*colorsys.hsv_to_rgb((i * .381966) % 1, .35 + .6 * ((i * 7) % 5) / 5, .95), 2); F = FONT(int(S / 55))
        for z in (0, 90, 180, 270):
            T = [(p["pos"], p["nrm"], p["uv"], p["idx"], col(num(p))) for p in P]; m = np.array((0, 0, .5)); e = m + way(z, 0) * 5; im = v.draw(T, e, m, high=1.04, floor=None); ids = np.asarray(v.draw([(t[0], t[1], t[2], t[3], (num(p) // 16 * 16 / 255, num(p) % 16 * 16 / 255, .5, 3)) for p, t in zip(P, T)], e, m, high=1.04, floor=None, bg=(0, 0, 0))).astype(int); d = ImageDraw.Draw(im)
            for p in P:
                i = num(p); y, x = np.nonzero((abs(ids[..., 0] - i // 16 * 16) < 3) & (abs(ids[..., 1] - i % 16 * 16) < 3) & (abs(ids[..., 2] - 128) < 3))
                if len(x) > 12: c = np.argmin((x - x.mean()) ** 2 + (y - y.mean()) ** 2); d.text((x[c], y[c]), str(i), font=F, fill="white", stroke_width=3, stroke_fill="black", anchor="mm")
            L.append(im)
        grid(L, 2).save(a[2], quality=92)
    else:
        g = Glb(a[1]); L = []; AZ = [float(x) for x in os.environ.get("AZ", "25,115").split(",")]
        for w in a[3:]:
            c, f = w.split(":")
            for z in AZ: m = np.array((0, 0, .5)); im = v.draw(things(g, c, float(f) / 30), m + way(z, float(os.environ.get("EL", 18))) * float(os.environ.get("DIST", 5)), m, fov=18); ImageDraw.Draw(im).text((8, 6), w, font=FONT(18), fill="white"); L.append(im)
        grid(L, int(os.environ.get("COLS", 6))).save(a[2], quality=92)
if __name__ == "__main__": main()
