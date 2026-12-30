#!/usr/bin/python3
"""Has every unit its head? Looks at the finished models (out/models/*.tyrm, what the game loads), not at the GLBs they came from.

    tools/head_check.py <out dir> [pack repo[:model,model]] ...      (default: every ../dow4-*/ that has models and is no git worktree)

Writes to <out dir>:
  pages/<pack>-N.png   25 models a page: the head close up from the front, the whole model small in the corner. LOOK at them: a head
                       that is only half there, or a helmet floating over the collar, is not found by any number here.
                       A hole inside a deep collar looks like shadow from the front: turn figures made from print kits to the side as well.
                       "*" = no joint of the skeleton that holds the head is named so; the upper part of the model is shown instead
  heads.tsv            per model: vertices held by the head's joints; how far the head stands off the body in idle and at most in any
                       clip it plays (share of the head's own size); clips where it comes off or shrinks
Local stand-ins (out/override/models) are looked at too, as OVR-<model>. Buildings (bld_*) are left out.
Faces are drawn from their front only and holes are cut as in the game. A pack takes a few seconds, all fifteen about 10 minutes.

A missing body part has two usual causes: the automatic look of the converter takes ONE vis_* animation (Broodlord: put every
unconditional one into "vis" in pack/sources.json), or a print kit was cut at the neck and got another head (dow4-custodes art/neck.py).
"""
import glob, gzip, io, json, os, re, struct, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ("idle", "move", "melee", "fire", "die")


def load(p):
    b = gzip.open(p).read(); o = [8]
    def u(f): v = struct.unpack_from("<" + f, b, o[0]); o[0] += struct.calcsize("<" + f); return v
    def st(): n = u("H")[0]; s = b[o[0]:o[0] + n].decode(); o[0] += n; return s
    def arr(t, n): a = np.frombuffer(b, t, n, o[0]); o[0] += a.nbytes; return a
    J = [(st(),) + u("i10f") for _ in range(u("I")[0])]; T = []
    for _ in range(u("I")[0]): nm = st(); n = u("I")[0]; T.append((nm, b[o[0]:o[0] + n])); o[0] += n
    n = u("I")[0]; V = arr("<f4", 3 * n).reshape(-1, 3); arr("<f4", 3 * n); UV = arr("<f4", 2 * n).reshape(-1, 2)
    JI = arr("<u2", 4 * n).reshape(-1, 4); WT = arr("<f4", 4 * n).reshape(-1, 4); B = arr("<f4", 16 * len(J)).reshape(-1, 4, 4).transpose(0, 2, 1); S = []
    for _ in range(u("I")[0]): t, k = u("iI"); S.append((t, arr("<u4", k).reshape(-1, 3)))
    u("6f"); C = {}
    for _ in range(u("I")[0]): s = st(); fps, nf, lp = u("fIB"); C[s] = arr("<f4", nf * len(J) * 10).reshape(nf, len(J), 10)
    return J, T, V, UV, JI, WT, B, S, C


def pose(J, V, JI, WT, B, fr):
    x, y, z, w = fr[:, 3:7].T
    R = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w),
                  2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)
    L = np.zeros((len(fr), 4, 4)); L[:, 3, 3] = 1; L[:, :3, :3] = R * fr[:, None, 7:10]; L[:, :3, 3] = fr[:, :3]; G = np.empty_like(L)
    for i, j in enumerate(J): G[i] = L[i] if j[1] < 0 else G[j[1]] @ L[i]
    S = G @ B; H = np.c_[V, np.ones(len(V))]
    return sum(np.einsum("nij,nj->ni", S[JI[:, k]], H) * WT[:, k:k + 1] for k in range(4))[:, :3]


def near(a, b): return min(float(((a[i:i + 256, None] - b[None]) ** 2).sum(-1).min()) for i in range(0, len(a), 256)) ** .5
def picture(raw): im = Image.open(io.BytesIO(raw)); im.load(); im = im.convert("RGBA"); return im.transpose(Image.Transpose.FLIP_TOP_BOTTOM) if raw[:4] == b"DDS " else im


def one(a):
    out, tag, path, spec = a
    J, T, V, UV, JI, WT, B, S, C = load(path); rest = np.array([j[2:12] for j in J], np.float32); P = {}
    for k, at in zip(KINDS, (0, .4, .45, .4, .99)):
        c = [c for c in spec.get(k, []) if c in C]
        if c: P[k] = pose(J, V, JI, WT, B, C[c[0]][min(len(C[c[0]]) - 1, int(at * len(C[c[0]])))])
    P.setdefault("idle", pose(J, V, JI, WT, B, rest))
    used = np.zeros(len(V), bool); used[np.concatenate([x.ravel() for _, x in S])] = 1; dom = JI[np.arange(len(JI)), WT.argmax(1)]
    hs = {i for i, j in enumerate(J) if re.search("head|skull", j[0], re.I) and not re.search("band", j[0], re.I)}
    for i, j in enumerate(J):
        if j[1] in hs: hs.add(i)
    h = np.where(used & np.isin(dom, list(hs)))[0]; b = np.where(used & ~np.isin(dom, list(hs)))[0]
    d = {"uv": UV, "yaw": spec.get("yaw", 0) or 0, "n": len(S), "p_idle": P["idle"].astype("f4")}
    for i, (t, x) in enumerate(S): d[f"s{i}"], d[f"t{i}"] = x, t
    if len(h) >= 8: q = P["idle"][h]; lo, hi = np.percentile(q, 3, 0), np.percentile(q, 97, 0); d["head"] = np.r_[(lo + hi) / 2, np.linalg.norm(hi - lo)].astype("f4")
    np.savez(f"{out}/work/{tag}.npz", **d)
    for t in {t for t, _ in S if t >= 0}:
        im = picture(T[t][1]); im.putalpha(im.getchannel("A").point(lambda v: 255 if v >= 128 else 0) if "|holes" in T[t][0] else 255); im.save(f"{out}/work/{tag}_{t}.png", compress_level=1)
    if len(h) < 8 or len(b) < 8: return tag, len(h), "", "", ""
    h, b = h[::len(h) // 2000 + 1], b[::len(b) // 5000 + 1]; ids = np.r_[h, b]
    def off(fr): v = pose(J, V[ids], JI[ids], WT[ids], B, fr); H = v[:len(h)]; s = np.linalg.norm(np.ptp(H, 0)); return near(H, v[len(h):]) / max(s, 1e-6), s
    idle = [c for c in spec.get("idle", []) if c in C]; g0, s0 = off(C[idle[0]][0] if idle else rest); worst, bad = g0, []
    for c, F in C.items():
        r = [off(F[int(i)]) for i in np.linspace(0, len(F) - 1, min(6, len(F)))]; g, s = max(x[0] for x in r), min(x[1] for x in r); worst = max(worst, g)
        if g > g0 * 1.5 + .12: bad.append(f"{c} off {g:.2f}")
        if s < s0 * .5: bad.append(f"{c} size x{s / s0:.2f}")
    return tag, len(h), f"{g0:.3f}", f"{worst:.3f}", ", ".join(bad)


def pages(out):
    os.makedirs(out + "/pages", exist_ok=True); S = 160; f = ImageFont.load_default(13); by = {}
    for p in sorted(glob.glob(out + "/work/*.idle.png")): t = os.path.basename(p)[:-9]; by.setdefault(t.split("__")[0], []).append(t)
    for p, T in by.items():
        T.sort(key=lambda t: ("__OVR-" in t, t))
        for k in range(0, len(T), 25):
            im = Image.new("RGB", (800, 800)); d = ImageDraw.Draw(im)
            for i, t in enumerate(T[k:k + 25]):
                x, y = i % 5 * S, i // 5 * S; im.paste(Image.open(f"{out}/work/{t}.head.png").convert("RGB").resize((S, S)), (x, y))
                im.paste(Image.open(f"{out}/work/{t}.idle.png").convert("RGB").resize((56, 56)), (x + S - 56, y + S - 56)); d.rectangle((x, y, x + S - 1, y + S - 1), outline=(0, 0, 0))
                star = "" if "head" in np.load(f"{out}/work/{t}.npz") else " *"; d.text((x + 3, y + 1), t.split("__")[1] + star, fill=(255, 255, 0), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
            im.save(f"{out}/pages/{p}-{k // 25 + 1}.png")


def main():
    out = os.path.abspath(sys.argv[1]); os.makedirs(out + "/work", exist_ok=True); L = []
    repos = sys.argv[2:] or [r for r in sorted(glob.glob(HERE + "/../../dow4-*")) if glob.glob(r + "/out/models/*.tyrm") and os.path.isdir(r + "/.git")]
    for r in repos:
        r, _, only = r.partition(":"); only = only.split(",") if only else None; r = os.path.realpath(r); p = os.path.basename(r)[5:]
        m = json.loads(re.sub(r"^\s*//.*$", "", open(r + "/pack/mapping.json").read(), flags=re.M))["models"]
        for f in sorted(glob.glob(r + "/out/models/*.tyrm")) + sorted(glob.glob(r + "/out/override/models/*.tyrm")):
            n = os.path.basename(f)[:-5]; o = "/override/" in f; s = dict(m.get(n, {})); j = f[:-5] + ".json"
            if n.startswith("bld_") or n not in m or (only and n not in only): continue
            if o and os.path.exists(j): s.update(json.load(open(j)))
            L.append((out, f"{p}__{'OVR-' if o else ''}{n}", f, s))
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 4) // 3)) as ex: R = list(ex.map(one, L))
    with open(out + "/heads.tsv", "w") as f:
        f.write("model\thead vertices\toff the body, idle\tat most\tclips to look at\n"); f.writelines("\t".join(str(x) for x in r) + "\n" for r in R)
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV")}
    subprocess.run([os.environ.get("BLENDER", HERE + "/blender_away.py"), "-b", "--factory-startup", "--python", HERE + "/head_render.py", "--", out + "/work"] + [r[0] for r in R], check=True, stdout=subprocess.DEVNULL, env=env)
    pages(out); print(f"{len(R)} models, {sum(1 for r in R if r[2] == '')} without a joint named head, {sum(1 for r in R if r[4])} with clips to look at; now look at {out}/pages")


if __name__ == "__main__": main()
