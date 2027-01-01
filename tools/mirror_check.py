#!/usr/bin/python3
"""mirror_check.py [donor ...]: where does our blade land when a paired move is shown mirrored? (plugin/SyncMoves.cs, "leftHanded" and "rightHanded")

Without the game, from its own exported clips (dow4-assets out/glb): both halves of a move stand in one scene there, so the opponent (oppB) can be
measured from the striker (oppA). For every move whose striking hand, with what the donor holds in it, comes nearer than REACH to the opponent's
body, the pack models that are mirrored on that donor are put into the move as the plugin does, as it is and mirrored: how near does their own blade
come within 0.2 s of that moment? The unit's own way and turn are not mirrored, as in the game. Listed: moves whose mirrored blade stays more than
LIMIT away and farther than as it is (the middle one of all pairs of donor and model); those belong into SyncMoves.NotMirroredLeft (donors that strike
with the left) or NotMirrored (with the right). Donors are "spm_bladeguard_powerswd"; without any all of both lists (3 minutes). HAND_ROOT=<dir>:
look for packs there first. The first version laid a blade of 1 m across the right hand instead of along it; NotMirrored is from that one."""
import collections, glob, multiprocessing, os, re, sys
import numpy as np
import blade_check as C, sync_check as S
REACH, LIMIT = .8, 1.2


def held(donor, left):
    """How far the donor's weapon reaches from his striking hand (along z of its attachment point): a chainsword or sword 1.5 m, a choppa 0.7, a fist 0.35."""
    if donor.startswith("ork_choppaboy_choppa"): return .7
    return 1.5 if ("asintercessor" in donor and "pwrflame" not in donor or not left and "chflibr" not in donor) else .35


def near(p, q, a, b):
    s = np.linspace(0, 1, 9)[:, None]; return np.linalg.norm((p + (q - p) * s)[:, None] - (a + (b - a) * s)[None], axis=2).min()


def moves(f, name, left):
    don = S.Donor(f); g = don.g; low = {k.lower(): v for k, v in g.id.items() if k}; hand = low["att_l_hand" if left else "att_r_hand"]; r0 = don.u(g.bind[don.root])
    names = {a["name"].split("__")[-1] for a in g.j.get("animations", [])}; out = []; L = held(name, left) * (-1 if left else 1)
    for n in sorted(names):
        if "vs" not in n or "oppA" not in n or n.replace("oppA", "oppB") not in names: continue
        A, B = g.world(n, fps=20)[1], g.world(n.replace("oppA", "oppB"), fps=20)[1]; T = range(min(len(A), len(B))); inv = [r0 @ np.linalg.inv(don.u(A[t][don.root])) for t in T]
        him = [[(inv[t] @ don.u(B[t][low[x]]))[:3, 3] for x in ("hip_jnt", "head_jnt")] for t in T]; own = []
        for t in T:
            h = inv[t] @ don.u(A[t][hand]); own.append(near(h[:3, 3], h[:3, 3] + L * h[:3, 2] / np.linalg.norm(h[:3, 2]), *him[t]))
        k = int(np.argmin(own)); v = sum(him[k]); around = range(max(0, k - 4), min(len(T), k + 5))
        if own[k] < REACH: out.append((n, own[k], np.degrees(np.arctan2(-v[0], v[2])), [([inv[t] @ don.u(A[t][i]) for i in don.ix], him[t]) for t in around]))
    return don, out


def donor(f):
    name = os.path.basename(f)[:-4]; left = name.startswith(C.LEFT); jobs = [j for j in C.JOBS[f] if j[5]]; out = []
    don, ms = moves(f, name, left)
    for r, m, p, spec, hand, _ in jobs:
        M = S.load(p); at = S.roles(M[0])[hand]; far, j, v = C.tip(M, spec, hand)
        for n, own, side, poses in ms:
            d = []
            for flip in (False, True):
                W = [S.turn(M, spec, don, S.mirror(don, q) if flip else q)[0] for q, _ in poses]; d.append(min(near(w[at][:3, 3], (w[j] @ v)[:3], *him) for w, (_, him) in zip(W, poses)))
            out.append((next(x for x in (C.LEFT if left else C.RIGHT) if name.startswith(x)), n, d[1], d[0], own, side, f"{name} {r}/{m}", left))
    return out


def main():
    C.jobs(C.packs()); fs = [f for f in sorted(C.JOBS) if any(j[5] for j in C.JOBS[f]) and (not sys.argv[1:] or os.path.basename(f)[:-4] in sys.argv[1:])]
    known = [set(re.findall(r'"([\w/]*S[EGKU]_\w+)"', re.search(k + r" = new.*?\{(.*?)\};", C.SRC, re.S).group(1))) for k in ("NotMirrored", "NotMirroredLeft")]
    by = collections.defaultdict(list); bad = 0
    with multiprocessing.get_context("fork").Pool(3) as pool:
        for o in pool.imap(donor, fs):
            for x in o: by[x[:2]].append(x)
    for left in (False, True):
        rows = {k: sorted(v, key=lambda x: x[2] - x[3])[len(v) // 2] for k, v in by.items() if v[0][7] == left}; a = [x for v in by.values() for x in v if x[7] == left]
        if not a: continue
        far = {k for k, x in rows.items() if x[2] > LIMIT and x[2] > x[3]}
        print(f"donors that strike with the {'left' if left else 'right'}: {len(rows)} moves that reach the opponent, {len(a)} pairs of move and model; our blade within {LIMIT} m of him "
              f"in {sum(x[3] <= LIMIT for x in a)} as it is, in {sum(x[2] <= LIMIT for x in a)} mirrored; {len(far)} moves miss him mirrored and are better as they are")
        for k, x in sorted(rows.items()):
            n = "/".join(k) if left else k[1]; listed = n in known[left]
            if k not in far and not listed: continue
            bad += (k in far) != listed; print(f"  {n}{'' if left else ' (' + k[0] + ')'}: mirrored {x[2]:.2f} m off, as it is {x[3]:.2f}, opponent {x[5]:.0f} degrees from the front ({x[6]}); {'in the list' if listed else 'NOT IN THE LIST'}{'' if k in far else ', near enough'}")
    return bad


if __name__ == "__main__": main()
