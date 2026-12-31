#!/usr/bin/python3
"""mirror_check.py [donor ...]: where does the blade land when a paired move is shown mirrored? (plugin/SyncMoves.cs, models marked "leftHanded")

Without the game, from its own exported clips (dow4-assets out/glb): both halves of a move stand in one scene there, so the opponent (oppB) can be
measured from the striker (oppA). For every move whose right hand, with a blade of 1 m, comes nearer than REACH to the opponent's body: how near the
mirrored blade comes within 0.2 s of that moment. The unit's own way and turn are not mirrored, as in the game. Listed: moves whose mirrored blade
stays more than LIMIT away (the middle one of all donors that have the move); those belong into SyncMoves.NotMirrored. Donors are
"spacemarines/spm_bladeguard_powerswd"; without any all of SyncMoves.RightHanded are measured (about a minute). Only for donors that strike with the right."""
import collections, glob, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); sys.path.insert(0, HERE + "/spikes/synckill")
from retarget import Glb
G = os.path.expanduser("~/workspace/dow4-assets/out/glb/"); REACH, LIMIT = .8, 1.2


def near(p, q, a, b):
    s = np.linspace(0, 1, 9)[:, None]; return np.linalg.norm((p + (q - p) * s)[:, None] - (a + (b - a) * s)[None], axis=2).min()


def moves(u):
    g = Glb(G + u + ".glb"); low = {k.lower(): v for k, v in g.id.items() if k}; hand = next((low[x] for x in ("att_r_hand", "eff_r_hand", "r_hand_jnt") if x in low), None)
    if hand is None or not {"root", "hip_jnt", "head_jnt"} <= low.keys(): return
    names = {a["name"].split("__")[-1] for a in g.j.get("animations", [])}; root = low["root"]; rest = np.linalg.inv(g.bind[root]) if root in g.bind else np.eye(4)
    for n in sorted(names):
        if "vs" not in n or "oppA" not in n or n.replace("oppA", "oppB") not in names: continue
        A, B = g.world(n, fps=20)[1], g.world(n.replace("oppA", "oppB"), fps=20)[1]; O = A[:, root] @ rest; own, mirrored, side = [], [], []
        for t in range(min(len(A), len(B))):
            h = A[t, hand]; p = h[:3, 3]; q = p + h[:3, 1] / np.linalg.norm(h[:3, 1]); hip, head = (B[t, low[x], :3, 3] for x in ("hip_jnt", "head_jnt")); inv = np.linalg.inv(O[t])
            flip = lambda x: (O[t] @ (np.append((inv @ np.append(x, 1))[:3] * [-1, 1, 1], 1)))[:3]; v = inv @ np.append((hip + head) / 2, 1)
            own.append(near(p, q, hip, head)); mirrored.append(near(flip(p), flip(q), hip, head)); side.append(np.degrees(np.arctan2(v[0], v[2])))
        k = int(np.argmin(own)); yield n, own[k], min(mirrored[max(0, k - 4):k + 5]), side[k]


def main():
    text = open(HERE + "/plugin/SyncMoves.cs").read(); right = tuple(re.findall(r'"([^"]+)"', re.search(r"RightHanded = \{(.*?)\};", text).group(1)))
    donors = sys.argv[1:] or ["spacemarines/" + os.path.basename(f)[:-4] for f in sorted(glob.glob(G + "spacemarines/*.glb")) if os.path.basename(f).startswith(right)]
    by = collections.defaultdict(list); n = 0; known = set(re.findall(r'"(S\w+)"', text[text.index("NotMirrored = new"):].split("};")[0]))
    for u in donors:
        for name, own, mirrored, side in moves(u):
            n += 1
            if own < REACH: by[name].append((mirrored, side, own, u.split("/")[-1]))
    mid = {k: sorted(v)[len(v) // 2] for k, v in by.items()}; far = {k for k, v in mid.items() if v[0] > LIMIT}
    print(f"{n} moves of {len(donors)} donors measured, {sum(map(len, by.values()))} reach the opponent, {len(by)} different ones; mirrored, {len(by) - len(far)} still do")
    for k in sorted(far | (known & by.keys())):
        m, side, own, u = mid[k]; print(f"{k}: mirrored blade {m:.2f} m off (as it is {own:.2f}), opponent {side:.0f} degrees from the front, {u}; {'in the list' if k in known else 'NOT IN THE LIST'}{'' if k in far else ', near enough'}")


if __name__ == "__main__": main()
