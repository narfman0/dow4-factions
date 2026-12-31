#!/usr/bin/python3
"""hand_check.py [pack ...]: which hand holds the weapon? The donors of the game strike with the right hand, and plugin/SyncMoves.cs turns their
paired moves onto our figures limb by limb: a figure with its blade in the left hand then cuts with the shield. sync_check.py does not see that.

Counts, for every humanoid model with strikes of its own, what goes with each hand during them: how far it reaches from the hand (metres in the
game), and how far the hand travels in the strikes. LEFT = the left hand carries the longer thing AND strikes the wider: look at these.
Packs are looked for beside this checkout; HAND_ROOT=<dir> first (dow4-<pack> there)."""
import glob, json, os, re, sys
import numpy as np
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


def main():
    root = os.environ.get("HAND_ROOT", ""); n = 0; left = []
    packs = sys.argv[1:] or sorted(p.split("/")[-3][5:] for p in glob.glob(W + "dow4-*/pack/mapping.json"))
    for r in packs:
        d = next(x for x in (os.path.join(root, f"dow4-{r}"), W + f"dow4-{r}") if os.path.isdir(x))
        mp = json.loads(re.sub(r"^\s*//.*$", "", open(d + "/pack/mapping.json").read(), flags=re.M))["models"]
        for name, spec in mp.items():
            for sub in ("out/models", "out/override/models"):
                p = f"{d}/{sub}/{name}.tyrm"
                if not os.path.exists(p): continue
                e = dict(spec); o = p[:-5] + ".json"
                if "override" in sub and os.path.exists(o): e.update(json.load(open(o)))
                try: q = reach(S.load(p), e)
                except Exception as x: print(f"{r}/{name}: {type(x).__name__} {x}"); continue
                if q is None: continue
                n += 1; (l, g), (wl, wr) = q
                if l > g + .15 and l > .5 and wl > wr: left.append(name); print(f"LEFT {r}/{name}{'*' if 'override' in sub else ''}: left hand reaches {l:.2f} m, right {g:.2f}; travels {wl:.3f} / {wr:.3f} a frame")
    print(f"{n} humanoid models with strikes looked at, {len(left)} LEFT")


if __name__ == "__main__": main()
