#!/usr/bin/python3
"""wear.py <model.json> <raw.npz | folder of the finished pictures> <model.glb> <out dir> [fast]: dirt on a finished model of our own, pictures only.

Reads the finished GLB (so it knows where in the world each dot of its picture lies), paints the colours again from the bake's raw pictures (../infantry/coat.py with the file's "coat") and lays the
file's "wear" over them: mud and dust from the ground up, soot, rust, runs down the walls, chipped paint, worn stencils; for bare skin another complexion, bruises and scars.
With a folder ({base,orm,zone}.png as the build left them) instead of raw.npz nothing is painted again: the dirt goes over the model exactly as it stands, whatever coat.py does today. That way also for models without a bake of their own
(gun teams, a leader put together from two models). The pictures may be twice as wide as high.
Writes <out dir>/{base,orm,normal,zone}.png and <out dir>/<name>.glb: the same file with other pictures, every other byte of its data as it was (checked). About a minute, no Blender.
What lies over the paint is taken out of the army's share (zone), so mud stays mud in every colour scheme.

"wear" (metres, z up, he faces -y; k = metres per unit of the file):
  mud [height where it ends, width of the ragged edge], splash = how far above that single splashes fly, dust 0..1, grime 0..1 (dark in the gaps), runs 0..1 (down the walls), rust 0..1, chips 0..1, edge = width of the bare edges
  wheels {r, mud, at: {bone: [x, y, z of the axle, (its own r, its own mud)]}} = mud by the distance from the axle, because they turn
  soot [[x, y, z, radius, strength, (length along -y)] ...], marks [{kind: sign | claws, at, face: +x -x +y -y +z, size, spin, ink}]
  cloth {zones: [primary | secondary | trim], bones: [only on these]} = that share of the army colours is cloth: no chips and no rust on it, but damp, stained and dried mud; damp = how high the wet climbs from the hem, stain 0..1
  held [bones] = what he carries (weapons): it hangs near the ground only in the rest pose, so no mud by height on it
  earth {mud, dry, dust: [r, g, b]} = the ground he fights on, else the Cult's brown mine
  film 0..1 = thin uneven dirt over all paint, blood [[x, y, z, radius, strength] ...] = dried, bump = how much mud and chips stand out in the normal map
  skin {ramp: [[light 0..1, r, g, b] ...], keep = share of the old colour, light = how light the skin was taken for, bruise, sallow, scars = how many, clean = [x, y, z, radius] kept free of scars (the face)}"""
import io, json, math, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(H, "..", "infantry", "coat.py")).read())
s_ = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); mix = lambda a, b, t: a + (b - a) * t[..., None]; C = lambda *c: np.array(c, np.float32) / 255
MUD, MUD_DRY, DUST, SOOT, RUST, RUST_DARK, STEEL, GRIME = C(54, 42, 32), C(96, 79, 61), C(108, 95, 78), C(20, 18, 17), C(108, 54, 25), C(56, 30, 20), C(70, 65, 61), C(28, 23, 20)


class Glb:
    def __init__(s, path):
        d = open(path, "rb").read(); n = struct.unpack_from("<I", d, 12)[0]; s.j = json.loads(d[20:20 + n]); s.bin = d[28 + n:28 + n + struct.unpack_from("<I", d, 20 + n)[0]]; s.p = s.j["meshes"][0]["primitives"][0]
        assert len(s.j["meshes"]) == 1 and len(s.j["meshes"][0]["primitives"]) == 1 and len(s.j["images"]) == 3, "one mesh, one material, three pictures expected"
    def acc(s, i):
        a = s.j["accessors"][i]; v = s.j["bufferViews"][a["bufferView"]]; t = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; assert not v.get("byteStride")
        return np.frombuffer(s.bin, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    def view(s, i): v = s.j["bufferViews"][i]; o = v.get("byteOffset", 0); return s.bin[o:o + v["byteLength"]]
    def image(s, name): return next(x for x in s.j["images"] if x["name"].split("_")[-1] == name)
    def save(s, path, pics):
        """the same file with other pictures"""
        j = json.loads(json.dumps(s.j)); new = {s.image(n)["bufferView"]: p for n, p in pics.items()}; out = b""
        for i, v in enumerate(j["bufferViews"]): b = new.get(i) or s.view(i); out += b"\0" * (-len(out) % 4); v["byteOffset"] = len(out); v["byteLength"] = len(b); out += b
        out += b"\0" * (-len(out) % 4); j["buffers"] = [{"byteLength": len(out)}]; t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4)
        with open(path, "wb") as f: f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(out)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(out), b"BIN\0") + out)
        a = Glb(path); assert all(a.view(i) == s.view(i) for i in range(len(j["bufferViews"])) if i not in new), "something besides the pictures changed"
        assert {k: v for k, v in a.j.items() if k not in ("bufferViews", "buffers")} == {k: v for k, v in s.j.items() if k not in ("bufferViews", "buffers")}


def spread(g, k, size):
    """for every dot of the picture: place, normal, strongest bone, distance to the next sharp outer edge of the mesh"""
    up = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); P, N = g.acc(g.p["attributes"]["POSITION"]) @ up.T * k, g.acc(g.p["attributes"]["NORMAL"]) @ up.T; uv = g.acc(g.p["attributes"]["TEXCOORD_0"]).astype(float) * size - .5; F = g.acc(g.p["indices"]).reshape(-1, 3).astype(int)
    J, W = g.acc(g.p["attributes"]["JOINTS_0"]), g.acc(g.p["attributes"]["WEIGHTS_0"]); bone = J[np.arange(len(J)), W.argmax(1)]; key = np.unique((P / k * 20000).round().astype(np.int64), axis=0, return_inverse=True)[1].ravel(); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); pair = {}
    for f, t in enumerate(F):
        for i in range(3): a, b = key[t[i]], key[t[(i + 1) % 3]]; pair.setdefault((min(a, b), max(a, b)), []).append((f, i))
    sharp = np.zeros((len(F), 3), bool)
    for l in pair.values():
        if len(l) != 2: continue
        (f, i), (q, m) = l; o = P[F[q, (m + 2) % 3]] - P[F[f, i]]
        if fn[f] @ fn[q] < .8 and o @ fn[f] < 0: sharp[f, i] = sharp[q, m] = True
    wP, wN, wB, wE, hit = np.zeros((size, size, 3), np.float32), np.zeros((size, size, 3), np.float32), np.full((size, size), -1, np.int16), np.full((size, size), 9, np.float32), np.zeros((size, size), bool)
    for f, t in enumerate(F):
        q = uv[t]; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 1, size); d = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
        if abs(d) < 1e-9 or x1 <= x0 or y1 <= y0: continue
        y, x = np.mgrid[y0:y1, x0:x1]; a = ((q[1, 1] - q[2, 1]) * (x - q[2, 0]) + (q[2, 0] - q[1, 0]) * (y - q[2, 1])) / d; b = ((q[2, 1] - q[0, 1]) * (x - q[2, 0]) + (q[0, 0] - q[2, 0]) * (y - q[2, 1])) / d; m = (a > -.02) & (b > -.02) & (a + b < 1.02)
        if not m.any(): continue
        y, x, w = y[m], x[m], np.stack([a[m], b[m], 1 - a[m] - b[m]], 1); p = w @ P[t]; wP[y, x] = p; n = w @ N[t]; wN[y, x] = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); wB[y, x] = bone[t[0]]; hit[y, x] = True
        for i in np.nonzero(sharp[f])[0]: A, B = P[t[i]], P[t[(i + 1) % 3]]; e = B - A; u = np.clip((p - A) @ e / max(e @ e, 1e-12), 0, 1); wE[y, x] = np.minimum(wE[y, x], np.linalg.norm(p - A - u[:, None] * e, axis=1))
    return wP, wN, wB, wE, hit


def rnd(i, seed):
    i = i.astype(np.uint32); h = i[..., 0] * np.uint32(374761393) + i[..., 1] * np.uint32(668265263) + i[..., 2] * np.uint32(2147483647) + np.uint32(seed * 974711); h = (h ^ (h >> np.uint32(13))) * np.uint32(1274126177); return ((h ^ (h >> np.uint32(16))) & np.uint32(0xffffff)).astype(np.float32) / 0xffffff
def noise(p, seed=0):
    i = np.floor(p).astype(np.int32); f = (p - i).astype(np.float32); f = f * f * (3 - 2 * f); o = 0
    for c in range(8): d = np.array([c & 1, c >> 1 & 1, c >> 2]); a, b, e = (f[..., n] if d[n] else 1 - f[..., n] for n in range(3)); o = o + rnd(i + d.astype(np.int32), seed) * (a * b * e)
    return o
def fbm(p, n=4, seed=0):
    """0..1 around .5, stretched so that it really gets to both ends"""
    o = sum(noise(p * 2 ** i, seed + 7 * i) * .5 ** i for i in range(n)) / (2 - .5 ** (n - 1)); return np.clip((o - .5) * 1.7 + .5, 0, 1)
def drops(p, seed=0):
    """distance to the nearest of one dot per cell, in cells, and that dot's own chance number"""
    i = np.floor(p).astype(np.int32); best, who = np.full(p.shape[:-1], 9, np.float32), np.zeros(p.shape[:-1], np.float32)
    near = np.where(p - i > .5, 1, -1).astype(np.int32)
    for c in range(8): d = i + near * np.array([c & 1, c >> 1 & 1, c >> 2], np.int32); q = np.stack([rnd(d, seed + a) for a in (1, 2, 3)], -1); r = np.linalg.norm(d + q - p, axis=-1); m = r < best; best = np.where(m, r, best); who = np.where(m, rnd(d, seed + 4), who)
    return best, who


def on(hit, f):
    """f worked out only where the model is, 0 elsewhere: half of the picture is empty"""
    def g(p, *a):
        r = f(p[hit].astype(np.float32), *a); one = not isinstance(r, tuple); out = []
        for x in (r,) if one else r: y = np.zeros(hit.shape, np.float32); y[hit] = x; out.append(y)
        return out[0] if one else tuple(out)
    return g


def stencil(kind, n=512):
    """the Cult's own sign (three claw marks through a hazard triangle, as on the pack's badge), or only the claw marks: how much of it is there, 0..1"""
    im = Image.new("L", (n, n)); d = ImageDraw.Draw(im); S = n; k = n / 1024
    def tri(r): p = [(S / 2 + r * math.sin(2 * math.pi * i / 3), S * .60 - r * math.cos(2 * math.pi * i / 3)) for i in range(3)]; return [(a[0] + (b[0] - a[0]) * .09, a[1] + (b[1] - a[1]) * .09) for a, b in ((p[0], p[2]), (p[0], p[1]), (p[1], p[0]), (p[1], p[2]), (p[2], p[1]), (p[2], p[0]))]
    def claw(x, top, low, w):
        l, r = [], []
        for i in range(41): t = i / 40; cx, cy, h = x + 120 * (1 - t) - 110 * t + 34 * math.sin(math.pi * t), top + (low - top) * t, w * math.sin(math.pi * t ** .8) ** .8 if 0 < t < 1 else 0; l.append(((cx - h) * k, cy * k)); r.append(((cx + h) * k, cy * k))
        return l + r[::-1]
    if kind == "sign":
        d.polygon(tri(n * .56), fill=255); d.polygon(tri(n * .33), fill=0)
        for a in ((402, 300, 830), (512, 130, 930), (622, 300, 830)): d.polygon(claw(*a, 62), fill=0); d.polygon(claw(*a, 36), fill=255)
    else:
        for a in ((330, 120, 860), (512, 40, 980), (694, 170, 900)): d.polygon(claw(*a, 40), fill=255)
    return np.asarray(im, np.float32) / 255
AX = {"+x": ((1, 0, 0), (0, 1, 0)), "-x": ((-1, 0, 0), (0, -1, 0)), "+y": ((0, 1, 0), (-1, 0, 0)), "-y": ((0, -1, 0), (1, 0, 0)), "+z": ((0, 0, 1), (1, 0, 0))}     # the face a mark lies on, and what is right on it for somebody who looks at it


def main():
    job = json.load(open(sys.argv[1])); K, w = job.get("coat", {}), job["wear"]; g = Glb(sys.argv[3]); out = sys.argv[4]; name = os.path.splitext(os.path.basename(sys.argv[1]))[0]; os.makedirs(out, exist_ok=True); done = os.path.isdir(sys.argv[2]); broad = 1
    if done:
        rgb, orm, ready = (np.asarray(Image.open(os.path.join(sys.argv[2], q + ".png")).convert("RGB"), np.float32)[::-1] / 255 for q in ("base", "orm", "zone")); broad = rgb.shape[1] // rgb.shape[0]; rgb, orm, ready = (np.repeat(x, broad, 0) for x in (rgb, orm, ready)); ao = np.clip((orm[..., 0] - .35) / .65, 0, 1) ** 1.25
    else: raw = np.load(sys.argv[2]); rgb, orm, ao = (raw[q].astype(np.float32) for q in ("base", "orm", "ao"))
    for q, n in (("mud", "MUD"), ("dry", "MUD_DRY"), ("dust", "DUST")):
        if q in w.get("earth", {}): globals()[n] = C(*w["earth"][q])
    nrm = np.asarray(Image.open(io.BytesIO(g.view(g.image("normal")["bufferView"]))).convert("RGB"), np.float32) / 127.5 - 1; nrm = np.repeat(nrm, broad, 0); raw_up = lambda a: a[::-1]       # the bake's arrays count from below
    step = 2 if "fast" in sys.argv else 1; base, o, zone = (rgb.copy(), orm.copy(), ready) if done else coat(rgb, orm, ao, {**K, "_part": raw["part"]} if "part" in raw.files else K); empty = rgb.max(-1) < .004
    if not done and ("lift" in K or "sculpts" in job): under, by = K.get("lift", (.30, .10)); lum = (base * (.3, .59, .11)).sum(-1, keepdims=True); free = 1 - np.clip(zone.sum(-1, keepdims=True), 0, 1); base = np.clip(base + free * by * np.clip(1 - lum / under, 0, 1) * ~empty[..., None], 0, 1)
    rgb, base, o, zone, ao = (raw_up(x).astype(np.float32)[::step, ::step] for x in (rgb, base, o, zone, ao)); nrm = nrm[::step, ::step]; size = len(base); k = w.get("k", 1); P, N, B, E, hit = spread(g, k, size); T = {}
    bones = [g.j["nodes"][i]["name"] for i in g.j["skins"][0]["joints"]]
    # slopes of the picture on the model: along a row (right) and along a column (down), not over the border of a piece
    def slope(a, ax):
        d = np.zeros_like(a); n, p = np.roll(a, -1, ax), np.roll(a, 1, ax); ok = hit & np.roll(hit, -1, ax) & np.roll(hit, 1, ax) & (np.linalg.norm(np.roll(P, -1, ax) - np.roll(P, 1, ax), axis=-1) < TEX * 7); d[ok] = ((n - p) / 2)[ok]; return d
    area = lambda: np.median(np.linalg.norm(P[hit & np.roll(hit, -1, 1)] - np.roll(P, -1, 1)[hit & np.roll(hit, -1, 1)], axis=-1)); TEX = float(area()); du, dv = slope(P, 1), slope(P, 0); lu, lv = (np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), TEX * .2) for x in (du, dv)); tu, tv = du / lu, -dv / lv
    full = nrm[..., :1] * tu + nrm[..., 1:2] * tv + nrm[..., 2:] * N; full /= np.maximum(np.linalg.norm(full, axis=-1, keepdims=True), 1e-6); bend = (slope(full, 1) * du).sum(-1) / lu[..., 0] ** 2 + (slope(full, 0) * dv).sum(-1) / lv[..., 0] ** 2
    for ax in (0, 1): bend = (np.roll(bend, 1, ax) + bend * 2 + np.roll(bend, -1, ax)) / 4
    lo, hi = np.percentile(bend[hit], (84, 97)); inner = np.percentile(bend[hit], 6); ridge = s_(lo, hi, bend) * hit; gap = np.clip(s_(.72, .28, ao) + .8 * s_(0, inner, bend), 0, 1); flat = np.abs(N[..., 2]); up = s_(.25, .85, N[..., 2]); z = P[..., 2]; Q = P + 31.7
    plate, suit, stripe = (zone[..., i] for i in range(3)); painted = np.clip(zone.sum(-1), 0, 1); fbm, drops = (on(hit, q) for q in (globals()["fbm"], globals()["drops"])); n1, n3, n9, n25 = (fbm(Q * f, 4, sd) for f, sd in ((1.1, 1), (3.1, 2), (9., 3), (27., 4))); over = np.zeros((size, size), np.float32); high = np.zeros((size, size), np.float32); rough, metal = o[..., 1].copy(), o[..., 2].copy(); out_c = base.copy()
    def lay(c, a, r=None, m=0., takes=1.):
        nonlocal out_c, over, rough, metal
        a = np.clip(a, 0, 1).astype(np.float32); out_c = mix(out_c, c, a); over = 1 - (1 - over) * (1 - a * takes)
        if r is not None: rough = rough + (r - rough) * a; metal = metal + (m - metal) * a
    # ---- bare skin: another complexion, bruises, scars
    skin = None
    if w.get("skin"):
        q = w["skin"]; hi_, lo_ = rgb.max(-1), rgb.min(-1); d = np.maximum(hi_ - lo_, 1e-4); h = np.where(hi_ == rgb[..., 0], ((rgb[..., 1] - rgb[..., 2]) / d) % 6, np.where(hi_ == rgb[..., 1], (rgb[..., 2] - rgb[..., 0]) / d + 2, (rgb[..., 0] - rgb[..., 1]) / d + 4)) * 60; sat = d / np.maximum(hi_, 1e-3)
        skin = s_(268, 284, h) * s_(.07, .15, sat) * s_(.03, .08, hi_); skin = np.maximum(skin, s_(346, 352, h) * s_(.16, .24, sat) * s_(.5, .4, sat) * s_(.2, .3, hi_)); lum = (base * (.3, .59, .11)).sum(-1) * q.get("light", 1); R = np.array(q["ramp"], np.float32); col = np.stack([np.interp(lum, R[:, 0], R[:, i] / 255) for i in (1, 2, 3)], -1); col = col * (1 - q["keep"]) + base * q["keep"] * .9 * q.get("light", 1)
        low = fbm(Q * 2.3 / q.get("grain", 1), 3, 11); br = s_(.60, .80, low) * q["bruise"]; ye = s_(.42, .22, low) * q["sallow"]; tone = lambda t, c: np.clip(t * np.array(c, np.float32), 0, 1); col = mix(col, tone(col, (.66, .50, .78)), br); ring = s_(.50, .60, low) * s_(.72, .60, low) * q["bruise"]; col = mix(col, tone(col, (.92, .94, .62)), ring * .8); col = mix(col, tone(col, (1.02, 1.04, .80)), ye); col = mix(col, tone(col, (1.0, .68, .70)), s_(.66, .80, fbm(Q * 5, 3, 12)) * .5 * q["sallow"])
        pore = drops(Q * 26 / k * 1.0, 40); col = mix(col, tone(col, (.62, .50, .50)), s_(.24, .10, pore[0]) * (pore[1] > .72) * .7); out_c = mix(out_c, col, skin); rough = rough + (np.clip(.66 - .10 * ridge, 0, 1) - rough) * skin
        ys, xs = np.nonzero((skin > .9) & hit); r = np.random.default_rng(q.get("seed", 5)); cut, lip, stitch = (np.zeros((size, size), np.float32) for _ in range(3)); cl = q.get("clean"); made = 0
        while made < q["scars"]:
            i = r.integers(len(ys)); c, n = P[ys[i], xs[i]], N[ys[i], xs[i]]
            if cl and np.linalg.norm(c - cl[:3]) < cl[3]: continue
            made += 1; L = r.uniform(*q.get("long", (.14, .36))); a = np.cross(n, r.normal(size=3)); a /= np.linalg.norm(a); b = np.cross(n, a); box = np.linalg.norm(P - c, axis=-1) < L * .75; box &= hit & (B == B[ys[i], xs[i]]) | (box & hit & ((N * n).sum(-1) > .3)); v = P[box] - c; x, y = v @ a, v @ b; t = np.clip(x / (L / 2), -1, 1); wide = r.uniform(.006, .013) * (1 - .8 * t * t); y = y - r.uniform(-.25, .25) * L * (1 - t * t) - .004 * np.sin(x * 70 + made); live = (np.abs(x) < L / 2) & ((N[box] * n).sum(-1) > .15)
            cut[box] = np.maximum(cut[box], s_(1, .5, np.abs(y) / wide) * live); lip[box] = np.maximum(lip[box], s_(3.2, 1.4, np.abs(y) / wide) * live)
            if r.random() < .45: stitch[box] = np.maximum(stitch[box], (np.abs(((x / .038) % 1) - .5) < .13) * (np.abs(y) < .026) * (np.abs(x) < L * .42) * live)
        cut, lip, stitch = (x * skin for x in (cut, lip, stitch)); out_c = mix(out_c, np.clip(out_c * .55 + C(128, 84, 78) * .62, 0, 1), lip * .75); out_c = mix(out_c, C(58, 18, 20), cut * .9); out_c = mix(out_c, C(22, 18, 18), stitch * .9); high += lip * .004 - cut * .007
    hard = np.clip(painted + (o[..., 2] > .25), 0, 1) if skin is None else np.clip(plate + stripe, 0, 1); cloth = suit if skin is not None else np.zeros_like(suit); tex = w.get("cloth")
    if tex:
        cloth = sum(dict(primary=plate, secondary=suit, trim=stripe)[q] for q in tex["zones"])
        if "bones" in tex: cloth = cloth * np.isin(B, [bones.index(b) for b in tex["bones"]])
        hard = np.clip(hard - cloth, 0, 1)
    # ---- marks of the Cult, painted by hand and worn with the plate under them
    for m in w.get("marks", []):
        n, e = (np.array(x, float) for x in AX[m["face"]]); u = np.cross(n, e); t = math.radians(m.get("spin", 0)); e, u = e * math.cos(t) + u * math.sin(t), u * math.cos(t) - e * math.sin(t); v = P - np.array(m["at"]); a, b = v @ e / m["size"] + .5, .5 - v @ u / m["size"]; here = hit & (N @ n > .55) & (np.abs(v @ n) < m.get("deep", .5)) & (a > 0) & (a < 1) & (b > 0) & (b < 1); S = stencil(m["kind"]); q = np.zeros_like(over); q[here] = S[(b[here] * 511).astype(int), (a[here] * 511).astype(int)]
        if m["kind"] == "claws": lay(STEEL * .55, q * .95, .5, .6); high -= q * .02; rim = np.zeros_like(q); rim[here] = S[np.clip(b[here] * 511 + 9, 0, 511).astype(int), np.clip(a[here] * 511 + 7, 0, 511).astype(int)]; lay(STEEL * 1.6, np.clip(rim - q, 0, 1) * .55, .5, .5)
        else: lay(C(*m.get("ink", (206, 198, 180))), q * s_(.14, .34, n9) * s_(.05, .22, n25) * .93, .85)
    # ---- paint gone: along edges, and in flakes
    c = w.get("chips", 0) * hard * (1 - gap * .5); wide = w.get("edge", .03); bare = np.clip(np.maximum(s_(wide * 1.6, wide * .2, E), ridge * .8) * s_(.34, .62, n9 * .6 + n3 * .4), 0, 1); flake = s_(.745, .785, n3 * .40 + n9 * .60) + s_(.80, .84, n9 * .5 + n25 * .5) * .8; chip = np.clip(np.maximum(s_(.30, .55, bare), np.clip(flake, 0, 1)), 0, 1) * np.clip(c * 1.1, 0, 1); near = np.clip(np.maximum(bare * 1.3, s_(.68, .75, n3 * .40 + n9 * .60)), 0, 1) * np.clip(c, 0, 1)
    lay(RUST_DARK, near * .55, .85, .0, .8); lay(STEEL * (.55 + .9 * n25[..., None]), chip * .92, .52, .55); lay(RUST, chip * s_(.50, .72, n9 * .5 + n1 * .5) * .8 * w.get("rust", 0), .9); high -= chip * .004
    # ---- rust out of the gaps, runs down the walls
    wall = s_(.75, .35, flat); col = np.stack([Q[..., 0] * 9, Q[..., 1] * 9, Q[..., 2] * .55], -1); run = s_(.56, .80, fbm(col, 3, 21)) * wall * s_(.25, .6, fbm(Q * (1.6, 1.6, .9), 3, 22)); lay(RUST_DARK * (.7 + .9 * n9[..., None]), np.clip(gap * 1.15 * s_(.34, .62, n3) * (1 - cloth), 0, 1) * w.get("rust", 0) * .85, .92)
    lay(RUST_DARK * 1.25, run * s_(.45, .75, n1) * w.get("runs", 0) * .55 * (1 - (skin if skin is not None else 0)) * (1 - (cloth if tex else 0)), .88, 0, .9); lay(GRIME * 1.5, run * s_(.55, .25, n1) * w.get("runs", 0) * .8, .88, 0, .9); lay(GRIME, gap * w.get("grime", 0) * .8, .92, 0, .9)
    # a thin uneven film over everything painted: no clean field of colour anywhere
    film = np.clip(.10 + .55 * s_(.38, .78, n1 * .55 + n3 * .45), 0, 1) * w.get("film", .5); lay(GRIME * 2.1, film * ((painted if skin is None else np.clip(painted + .5 * skin, 0, 1)) - (.7 * cloth if tex else 0)) * .55, .88, 0, .8)
    # ---- cloth: sweat, oil and mine dust in big uneven patches with a darker rim
    if skin is not None: v = n1 * .5 + n3 * .5; lay(C(92, 76, 54), cloth * np.clip(.30 + .55 * s_(.44, .62, v), 0, 1) * w.get("film", .5) * 1.25, .95, 0, .8); lay(C(56, 42, 30), cloth * s_(.40, .50, v) * s_(.60, .51, v) * .55, .95, 0, .9)
    if tex:
        v = n1 * .5 + n3 * .5; e = tex.get("stain", .6); rise_ = s_(tex.get("damp", .6) * 1.25, tex.get("damp", .6) * .55, z + (n1 - .5) * .5 + (n3 - .5) * .25); lay(MUD * .55, cloth * rise_ * .62, .80, 0, .55); lay(GRIME * 1.3, cloth * s_(.50, .72, v) * e * .55, .93, 0, .6); lay(MUD_DRY * .8, cloth * s_(.44, .30, v) * s_(.35, .65, n9) * e * .5, .96, 0, .8); lay(MUD_DRY * .62, cloth * s_(.46, .50, v) * s_(.55, .51, v) * e * .5, .95, 0, .8)
    for x, y, zz, r, a in w.get("blood", []): d = np.linalg.norm(P - np.array((x, y, zz)), axis=-1) / r; lay(C(46, 12, 10) * (.6 + .8 * n9[..., None]), s_(1, .55, d + (n9 - .5) * 1.3) * a, .5, 0)
    # ---- soot
    for x, y, zz, r, a, *l in w.get("soot", []): v = P - np.array((x, y, zz)); v[..., 1] -= np.clip(v[..., 1], 0, l[0]) if l and l[0] > 0 else (np.clip(v[..., 1], l[0], 0) if l else 0); d = np.linalg.norm(v, axis=-1) / r; lay(SOOT, s_(1.05, .25, d + (n3 - .5) * .8) * a, .95, 0)
    # ---- dust from above and below, mud from the ground up
    held = np.isin(B, [i for i, b in enumerate(bones) if b in w.get("held", [])])
    top, soft = w.get("mud", (0, .3)); wheel = np.zeros((size, size), bool); rise = np.where(held, -9, np.clip((top + soft - z) / max(soft, 1e-3), -9, 2))
    if w.get("wheels"):
        q = w["wheels"]; ctr = np.zeros((size, size, 3), np.float32); R_ = np.ones((size, size), np.float32); much = np.zeros((size, size), np.float32)
        for i, b in enumerate(bones):
            if b in q["at"]: c = q["at"][b]; u = B == i; wheel |= u; ctr[u], R_[u], much[u] = c[:3], c[3] if len(c) > 3 else q["r"], c[4] if len(c) > 4 else q.get("mud", .35)
        r = np.hypot(P[..., 1] - ctr[..., 1], P[..., 2] - ctr[..., 2]) / R_; rise = np.where(wheel, much + .55 * s_(.55, .95, r) - .25 * s_(.97, 1.0, r), rise)
    dust = w.get("dust", 0) * np.clip(.12 + .50 * s_(-1.5, .6, rise) + .55 * up * s_(.3, .7, n3) + .25 * gap, 0, 1) * (.55 + .7 * n9); lay(DUST * (.82 + .3 * n3[..., None]), dust * .8, .95, 0, .9)
    m = s_(.42, .62, rise * .62 + (n3 - .5) * .95 + (n9 - .5) * .35 + gap * .18) * (top > 0); far = w.get("splash", 0); Qd, f1, f2 = (Q + (np.stack([fbm(Q * 14, 2, 70 + i) for i in range(3)], -1) - .5) * (.07, .07, .16), 17, 37) if tex else (Q, 9, 21); dr, who = drops(Qd * f1, 50); dr2, who2 = drops(Qd * f2, 60); fly = np.clip(1 - np.clip(z - top, 0, 9) / max(far, 1e-3), 0, 1) ** 1.6 * (far > 0) * ~wheel * ~held; sp = np.maximum(s_(.34, .20, dr + (n25 - .5) * .3) * (who < fly * .75), s_(.36, .22, dr2) * (who2 < fly * .9)); wet = s_(.35, .75, n1 * .5 + n9 * .5)
    lay(MUD_DRY * (.72 + .5 * n25[..., None]), sp * .85, .96); lay(mix(MUD_DRY * (.8 + .4 * n25[..., None]), MUD * (.8 + .5 * n9[..., None]), np.clip(wet + gap * .5, 0, 1)), m * .96, .95); high += m * (.010 + .022 * n9 + .010 * n25) + sp * .006
    zone = zone * np.clip(1 - over, 0, 1)[..., None]; o = np.stack([o[..., 0], rough, metal], -1); g_u, g_v = slope(high, 1) / lu[..., 0], slope(high, 0) / lv[..., 0]; bump = w.get("bump", 1.); q = nrm.copy(); q[..., 0] -= np.clip(g_u * bump, -.7, .7); q[..., 1] += np.clip(g_v * bump, -.7, .7); q /= np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-6)
    # what lies outside the pieces takes the colour of its neighbours, so that no clean line shows where the picture is drawn smaller
    L = [out_c, o, zone, q]; full_ = hit.copy()
    for _ in range(24 // step):
        cnt = np.zeros((size, size), np.float32); acc = [np.zeros_like(x) for x in L]
        for ax, r in ((0, 1), (0, -1), (1, 1), (1, -1)): f = np.roll(full_, r, ax) & ~full_; cnt += f; acc = [a + np.roll(x, r, ax) * f[..., None] for a, x in zip(acc, L)]
        n = cnt > 0; L = [np.where(n[..., None], a / np.maximum(cnt, 1)[..., None], x) for a, x in zip(acc, L)]; full_ |= n
    light = np.percentile(L[0][hit].mean(1) * 255, (5, 50, 95)).round()
    if broad > 1: L = [x.reshape(size // broad, broad, size, -1).mean(1) for x in L]
    pics = {}
    for n, p in (("base", L[0]), ("orm", L[1]), ("zone", L[2]), ("normal", L[3] * .5 + .5)): im = Image.fromarray((np.clip(p, 0, 1) * 255 + .5).astype(np.uint8)); b = io.BytesIO(); im.save(b, "PNG"); open(os.path.join(out, n + ".png"), "wb").write(b.getvalue()); pics[n] = b.getvalue()
    was = Image.open(io.BytesIO(g.view(g.image("base")["bufferView"]))).size; assert step > 1 or im.size == was, f"pictures {im.size}, before {was}"
    pics.pop("zone"); g.save(os.path.join(out, name + ".glb"), pics); print(name, "dot %.1f mm" % (TEX * 1000), "colour 5/50/95 %", light, "army colours", zone[hit].mean(0).round(3), "covered", round(float(over[hit].mean()), 2), "mud", round(float(m[hit].mean()), 2), "chips", round(float(chip[hit].mean()), 3))


if __name__ == "__main__":
    if "MALLOC_MMAP_MAX_" not in os.environ: os.execve(sys.executable, [sys.executable] + sys.argv, dict(os.environ, MALLOC_MMAP_MAX_="0", MALLOC_TRIM_THRESHOLD_="8000000000", MALLOC_TOP_PAD_="268435456"))     # keeps its memory instead of asking anew for every step: one minute instead of four
    main()
