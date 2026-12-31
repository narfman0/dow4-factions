#!/usr/bin/python3
"""hand_check.py [--sheet DIR] [pack ...]: which hand holds the weapon? A donor strikes with the hand his weapon is in, and plugin/SyncMoves.cs turns
his paired moves onto our figures limb by limb: a figure with its blade in the other hand then cuts with its pistol or shield. The cure for a blade in the
left hand is "leftHanded": true at the model in mapping.json (a local better model: in its own .json): where the donor strikes with the right
(SyncMoves.RightHanded) the plugin shows the move mirrored. "rightHanded": true is the same for a blade in the right hand on a donor that strikes with
the left (SyncMoves.LeftStriking). Which pairs of donor and model that are, and which lack the mark: tools/blade_check.py.

Counts, for every humanoid model with strikes of its own, what goes with each hand during them: how far it reaches from the hand (metres in the
game), and how far the hand travels in the strikes. LEFT = the left hand carries the longer thing AND strikes the wider, and the table does not say
yet what it is: look at it (--sheet DIR draws them in their strikes, left hand red, right hand blue) and write true or false. False: a weapon held in
both hands, a real blade in each, a gun that is no blade. Packs are looked for beside this checkout; HAND_ROOT=<dir> first (dow4-<pack> there)."""
import glob, json, os, re, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import sync_check as S
W = S.W


def reach(M, spec):
    J, pos, bi, w, B, T, C = M; at = S.roles(J); low = {k.lower(): k for k in C}
    names = [low[c.lower()] for c in spec.get("melee", []) if c.lower() in low]
    if not at or not names or 9 not in at or 17 not in at or not S.stands(M, at): return None
    own = bi[np.arange(len(bi)), w.argmax(1)]; tall = np.ptp(pos[:, 1]); k = (spec.get("height") or tall) / tall; limbs = {j for r, j in at.items() if r not in (9, 17)}
    fr = [f for n in names for f in C[n][::3]]; P = np.array([S.world(J, f) for f in fr]); inv = [np.linalg.inv(P[:, at[h]]) for h in (9, 17)]; far = [0., 0.]
    for j in set(own.tolist()) - limbs:
        v = np.c_[pos[own == j], np.ones((own == j).sum())]
        if len(v) < 12: continue
        v = v[:: max(1, len(v) // 60)]; q = np.einsum("fij,jk,nk->fni", P[:, j], B[j], v)[..., :3]
        loc = [np.einsum("fij,fnj->fni", i[:, :3, :3], q) + i[:, None, :3, 3] for i in inv]; wob = [float(x.std(0).max()) for x in loc]; s = int(wob[1] < wob[0])
        if wob[s] * k < .06: far[s] = max(far[s], float(np.linalg.norm(loc[s], axis=2).max()) * k)
    way = [float(np.linalg.norm(np.diff(P[:, at[h]][:, :3, 3], axis=0), axis=1).sum()) * k / len(fr) for h in (9, 17)]
    return far, way


def draw(v, T, col, yaw, h, size=300):
    """One small picture: grey body, the left hand and what goes with it red, the right hand blue."""
    a = np.radians(yaw); R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); v = v @ R.T; k = size * .62 / h
    P = np.stack([size / 2 - v[:, 0] * k, size * .9 - v[:, 1] * k], 1); t = v[T]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
    c = (np.array([[150, 150, 150], [255, 70, 50], [60, 120, 255]])[col[T].max(1)] * (.35 + .65 * np.abs(n @ np.array([.3, .5, .81])))[:, None]).astype(int)
    im = Image.new("RGB", (size, size), (20, 20, 24)); d = ImageDraw.Draw(im)
    for i in np.argsort(v[:, 2][T].mean(1)): d.polygon([tuple(p) for p in P[T[i]]], fill=tuple(c[i]))
    return im


def row(M, spec, label):
    """The model standing, then before and after the fastest moment of its first three strikes."""
    J, pos, bi, w, B, T, C = M; at = S.roles(J); low = {k.lower(): k for k in C}; pick = lambda k: [low[c.lower()] for c in spec.get(k, []) if c.lower() in low]
    own = bi[np.arange(len(bi)), w.argmax(1)]; tall = np.ptp(pos[:, 1]); names = pick("melee"); P = np.array([S.world(J, f) for n in names for f in C[n][::3]])
    inv = [np.linalg.inv(P[:, at[h]]) for h in (9, 17)]; side = {j: 0 for j in at.values()}; side[at[9]] = 1; side[at[17]] = 2
    for j in set(own.tolist()) - set(side):
        v = np.c_[pos[own == j], np.ones((own == j).sum())]; q = np.einsum("fij,jk,nk->fni", P[:, j], B[j], v[:: max(1, len(v) // 30)])[..., :3]
        wob = [float((np.einsum("fij,fnj->fni", i[:, :3, :3], q) + i[:, None, :3, 3]).std(0).max()) for i in inv]; s = int(wob[1] < wob[0]); side[j] = s + 1 if wob[s] < .03 * tall else 0
    col = np.array([side[j] for j in own.tolist()]); y = np.linalg.inv(B)[:, 1, 3]; h = max(.1, (y[at[0]] - min(y[at[r]] for r in (11, 12, 19, 20) if r in at)) * 2.1)
    fr = [C[n][0] for n in pick("idle")[:1]]
    for n in names[:3]:
        c = C[n]; ps = np.array([S.world(J, f)[[at[9], at[17]], :3, 3] for f in c]); k = int(np.linalg.norm(np.diff(ps, axis=0), axis=2).max(1).argmax()) + 1; fr += [c[max(0, k - 3)], c[min(k + 2, len(c) - 1)]]
    im = Image.new("RGB", (2100, 320)); ImageDraw.Draw(im).text((4, 304), label + " | " + " ".join(names[:3]), fill=(255, 255, 0))
    for i, f in enumerate(fr):
        v = S.skin(pos, bi, w, S.world(J, f), B); im.paste(draw(v - [v[:, 0].mean(), 0, v[:, 2].mean()], T, col, 20, h), (300 * i, 0))
    return im


def main():
    a = sys.argv[1:]; sheet = a.pop(a.index("--sheet") + 1) if "--sheet" in a else None; a = [x for x in a if x != "--sheet"]
    root = os.environ.get("HAND_ROOT", ""); n = marked = known = 0; new = []; rows = []
    # a git worktree holds unfinished work: it is looked at only when it is named
    packs = a or sorted(p.split("/")[-3][5:] for p in glob.glob(W + "dow4-*/pack/mapping.json") if os.path.isdir(p[:-17] + ".git"))
    for r in packs:
        d = next(x for x in (os.path.join(root, f"dow4-{r}"), W + f"dow4-{r}") if os.path.isdir(x))
        mp = json.loads(re.sub(r"^\s*//.*$", "", open(d + "/pack/mapping.json").read(), flags=re.M))["models"]
        for name, spec in mp.items():
            for sub in ("out/models", "out/override/models"):
                p = f"{d}/{sub}/{name}.tyrm"
                if not os.path.exists(p): continue
                e = dict(spec); o = p[:-5] + ".json"; own = "override" in sub
                if own: e.pop("leftHanded", None); e.pop("rightHanded", None)      # as the plugin: a better model has a mark of its own or none
                if own and os.path.exists(o): e.update(json.load(open(o)))
                try: M = S.load(p); q = reach(M, e)
                except Exception as x: print(f"{r}/{name}: {type(x).__name__} {x}"); continue
                if q is None: continue
                n += 1; (l, g), (wl, wr) = q; label = f"{r}/{name}{'*' if own else ''}"; mark = e.get("leftHanded")
                left = l > g + .15 and l > .5 and wl > wr; marked += mark is True; known += mark is False
                if mark and not left: print(f"marked {label}: the hands alone do not say so (left {l:.2f} m, right {g:.2f}; travels {wl:.3f} / {wr:.3f})")
                if left and mark is None: new.append(label); print(f"LEFT {label}: left hand reaches {l:.2f} m, right {g:.2f}; travels {wl:.3f} / {wr:.3f} a frame")
                if sheet and (left or mark): rows.append(row(M, e, f"{label} leftHanded: {mark}"))
    for i in range(0, len(rows), 6):
        im = Image.new("RGB", (2100, 320 * 6))
        for k, x in enumerate(rows[i:i + 6]): im.paste(x, (0, 320 * k))
        os.makedirs(sheet, exist_ok=True); im.save(os.path.join(sheet, f"hands_{i // 6:02d}.png"))
    print(f"{n} humanoid models with strikes looked at: {marked} marked left-handed, {known} looked at and not, {len(new)} LEFT without either")


if __name__ == "__main__": main()
