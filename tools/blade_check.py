#!/usr/bin/python3
"""blade_check.py [pack ...]: which donor's paired moves suit a model whose blade is in this hand? (plugin/SyncMoves.cs)

Without the game: puts every strike of a donor (SG_*, SE_*oppA in dow4-assets out/glb) on the pack model as the plugin does, as it is and in the
mirror, and measures how far the tip of the model's own blade travels. Its blade is whatever goes with that hand in its own strikes and reaches
farthest from it. A blade that belongs to the blow travels far, one in the idle hand is only carried along.
Models marked "leftHanded" are asked for their left hand, those marked "rightHanded" or whose right hand clearly holds the longer thing
(tools/hand_check.py) for the right. A * is a local better model (out/override), with the marks of its own .json.
Per donor and model: middle values of the tip's top speed and way, and what the plugin does. "<-- other way" = the way it is not shown is better by
a quarter in both: a mark is missing, or it is a gun and no blade. Packs beside this checkout, HAND_ROOT=<dir> first. All packs take about 15 minutes in three processes."""
import collections, fnmatch, glob, json, multiprocessing, os, re, sys
import numpy as np
import hand_check, sync_check as S
G = S.W + "dow4-assets/out/glb/"
SRC = open(os.path.join(os.path.dirname(os.path.realpath(__file__)), "../plugin/SyncMoves.cs")).read()
RIGHT, LEFT = (tuple(re.findall(r'"([^"]+)"', re.search(k + r" = \{(.*?)\};", SRC).group(1))) for k in ("RightHanded", "LeftStriking"))
JOBS = collections.defaultdict(list)


def table(d): return json.loads(re.sub(r"^\s*//.*$", "", open(d + "/pack/mapping.json").read(), flags=re.M))


def packs(): return sorted(p.split("/")[-3][5:] for p in glob.glob(S.W + "dow4-*/pack/mapping.json") if os.path.isdir(p[:-17] + ".git"))


def jobs(packs):
    """Per donor file: pack, model, its file, its table entry, the hand asked for (9 left, 17 right), shown mirrored on this donor."""
    donors = {os.path.basename(f)[:-4]: f for d in ("spacemarines", "orks", "adeptusmechanicus", "imperialguards") for f in glob.glob(G + d + "/*.glb") if "wreck" not in f}
    for r in packs:
        d = next(x for x in (os.path.join(os.environ.get("HAND_ROOT", ""), f"dow4-{r}"), S.W + f"dow4-{r}") if os.path.isdir(x)); t = table(d); known = {}
        for g in sorted(donors):
            k = max((k for k in t["units"] if fnmatch.fnmatch(g, k)), key=len, default=None); m = t["units"].get(k); m = m.get("model") if isinstance(m, dict) else m
            if not m or m not in t["models"]: continue
            for star, p in (("", f"{d}/out/models/{m}.tyrm"), ("*", f"{d}/out/override/models/{m}.tyrm")):
                if not os.path.exists(p): continue
                if (m, star) not in known:
                    spec = t["models"][m]; q = None; js = p[:-5] + ".json"
                    if star: spec = {**spec, "leftHanded": False, "rightHanded": False, **(json.load(open(js)) if os.path.exists(js) else {})}
                    try: q = hand_check.reach(S.load(p), spec)
                    except Exception as x: print(f"{r}/{m}{star}: {type(x).__name__} {x}")
                    known[m, star] = spec, None if q is None else 9 if spec.get("leftHanded") else 17 if spec.get("rightHanded") or q[0][1] > q[0][0] + .15 and q[0][1] > .5 else None
                spec, hand = known[m, star]
                if hand: JOBS[donors[g]].append((r, m + star, p, spec, hand, g.startswith(RIGHT) if spec.get("leftHanded") else bool(spec.get("rightHanded")) and g.startswith(LEFT)))


def tip(M, spec, hand):
    J, pos, bi, w, B, T, C = M; h = S.roles(J)[hand]; own = bi[np.arange(len(bi)), w.argmax(1)]; low = {k.lower(): k for k in C}
    P = np.array([S.world(J, f) for c in spec["melee"] if c.lower() in low for f in C[low[c.lower()]][::3]]); inv = np.linalg.inv(P[:, h]); best = (0, None, None)
    for j in set(own.tolist()):
        up = j
        while up >= 0 and up != h: up = J[up][1]
        v = np.c_[pos[own == j], np.ones((own == j).sum())]; q = np.einsum("fij,jk,nk->fni", P[:, j], B[j], v)[..., :3]; l = np.einsum("fij,fnj->fni", inv[:, :3, :3], q) + inv[:, None, :3, 3]
        if l.std(0).max() < (.35 if up == h != j else .1):   # a weapon on a joint of the hand may turn in it
            far = np.linalg.norm(l.mean(0), axis=1); i = int(far.argmax())
            if far[i] > best[0]: best = (far[i], j, B[j] @ v[i])
    return best


def donor(f):
    name = os.path.basename(f)[:-4]; out = []; seen = set()
    try: don = S.Donor(f)
    except Exception as x: return [f"{name}: no humanoid ({type(x).__name__} {x})"]
    g = don.g; r0 = don.u(g.bind[don.root]); clips = []
    for c in sorted({a["name"].split("__")[-1] for a in g.j.get("animations", [])}):
        if c.startswith("SG") or (c.startswith("SE") and "oppA" in c):
            clips.append([[r0 @ np.linalg.inv(don.u(w[don.root])) @ don.u(w[i]) for i in don.ix] for w in g.world(c, fps=15)[1]])
    if not clips: return []
    for r, m, p, spec, hand, shown in JOBS[f]:
        try:
            M = S.load(p); far, j, v = tip(M, spec, hand)
            if j is None or (m, M[1].shape, float(M[1].sum())) in seen: continue
            seen.add((m, M[1].shape, float(M[1].sum()))); rows = []
            for ps in clips:
                a = []
                for mirrored in (0, 1):
                    t = np.array([(S.turn(M, spec, don, S.mirror(don, q) if mirrored else q)[0][j] @ v)[:3] for q in ps]); s = np.linalg.norm(np.diff(t, axis=0), axis=1); a += [s.max() * 15, s.sum()]
                rows.append(a)
            a = np.median(rows, 0); now, other = (a[2:], a[:2]) if shown else (a[:2], a[2:])
            out.append(f"{name}\t{r}/{m}\t{'left' if hand == 9 else 'right'}\t{len(rows)} strikes\tas it is {a[0]:.1f} m/s {a[1]:.1f} m\tmirrored {a[2]:.1f} m/s {a[3]:.1f} m\t{'shown mirrored' if shown else 'shown as it is'}{'  <-- other way' if (other > 1.25 * now).all() else ''}")
        except Exception as x: out.append(f"{name}\t{r}/{m}: {type(x).__name__} {x}")
    return out


def main():
    jobs(sys.argv[1:] or packs())
    n = bad = 0
    with multiprocessing.get_context("fork").Pool(3) as pool:
        for o in pool.imap(donor, sorted(JOBS)):
            for l in o: print(l, flush=True); n += "strikes" in l; bad += "<--" in l
    print(f"{n} pairs of donor and model, {bad} would be better the other way")


if __name__ == "__main__": main()
