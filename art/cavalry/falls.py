"""The clips of the Death Rider. Gallop and idle come from the old skeleton (moves.py), strikes and falls are written by hand here: places in metres of the figure (2.9 high without the lance), 30 frames a second,
he faces -Y, his left is +X. In the falls horse, rider and lance are three bodies: each goes with what carries it until it is let go, flies, and comes to rest on the ground."""
import math
import numpy as np
import moves as M
from moves import E, curve, rx, ry, rz, about
UP = np.array((0, 0, 1.)); RIDER, HORSE, LANCE = "bip01 pelvis", "bip02 pelvis", "energie_lance"
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def turn(a, b):
    """the shortest turn of direction a onto b"""
    a, b = unit(a), unit(b); ax = np.cross(a, b); s = np.linalg.norm(ax); return np.eye(3) if s < 1e-6 else about(ax, math.degrees(math.atan2(s, a @ b)))
def whole(B, C, b, R, at=None):
    """bone b and all below it turned by R"""
    D, H = C; i = B.ix[b]; at = H[i].copy() if at is None else at
    for j in B.below(i): H[j] = at + R @ (H[j] - at); D[j] = R @ D[j]
def arm(B, C, s, hand, grip=None, elbow=(-.6, .5, -.6), last=None):
    """upper arm and forearm so that the hand is at `hand`; grip = turn of the hand (and of the lance in it). last: {} kept over a clip, the elbow goes along with the arm and does not jump to its other side"""
    D, H = C; u, f, h = (B.ix[f"bip01 {s} {x}"] for x in ("upperarm", "forearm", "hand")); ch = D[B.ix["bip01 spine2"]]; a, b = np.linalg.norm(B.new[f] - B.new[u]), np.linalg.norm(B.new[h] - B.new[f]); d = np.asarray(hand, float) - H[u]; L = min(np.linalg.norm(d), (a + b) * .985); w = unit(d); x = (a * a - b * b + L * L) / (2 * L); y = math.sqrt(max(a * a - x * x, 0)); e = ch @ np.array(elbow, float) * ((1, 1, 1) if s == "r" else (-1, 1, 1)); e = unit(e - w * (e @ w))
    if last is not None:
        if "e" in last: o = last["e"]; o = unit(o - w * (o @ w)); e = unit(o * .8 + e * .2)
        last["e"] = e
    k = H[u] + w * x + e * y; g = H[u] + w * L
    D[u] = turn(ch @ (B.new[f] - B.new[u]), k - H[u]) @ ch; H[f] = k; o = grip if grip is not None else D[u]; o = turn(o @ (B.new[h] - B.new[f]), g - k) @ o; z = B.new[h] - B.new[f]
    if last is not None: o = turn_between(turn(last["f"] @ z, g - k) @ last["f"], o, .15) if "f" in last else o; last["f"] = o
    D[f] = o; H[h] = g; D[h] = o if grip is not None else D[f]          # the sleeve rolls with the fist
    if s == "r" and grip is not None: l = B.ix[LANCE]; D[l] = grip; H[l] = g + grip @ (B.new[l] - B.new[h])
def copy(C): return C[0].copy(), C[1].copy()


def strike(B, base, keys, lean, nod, n):
    """keys: [(frame, (hand against the shoulder xyz, where the lance points xyz))], lean: [(frame, (pitch, yaw))] of his back, nod: [(frame, pitch)] of the horse's neck"""
    out, last = [], {}
    for f in [0] * 30 + list(range(n)):
        C = copy(base[f % len(base)]); p, y = curve(lean, f); whole(B, C, "bip01 spine2", E(p, y)); q = curve(nod, f)[0]; whole(B, C, "bip02 neck1", rx(q)); v = curve(keys, f); d = unit(v[3:]); arm(B, C, "r", C[1][B.ix["bip01 r upperarm"]] + v[:3], turn(UP, d), last=last); out.append(C)
    return M.smooth(out[30:], 1)


def free(t0, t1, p0, v0, p1):
    """flight from p0 (speed v0 a frame) at t0 to p1 at t1: straight over the ground, a throw in height; returns place(t)"""
    T = t1 - t0; p0, v0, p1 = map(lambda x: np.asarray(x, float), (p0, v0, p1)); g = .0109 * 1.15; vz = (p1[2] - p0[2]) / T + g * T / 2
    def at(t): k = (t - t0) / T; q = p0 + (p1 - p0) * (k + (1 - k) * k * .15); q[2] = p0[2] + vz * (t - t0) - g * (t - t0) ** 2 / 2; return q
    return at


def fall(B, k, n=76):
    """k: the table of one fall. horse: [(frame, (pitch, yaw, roll, x, y, z of the middle of his body))]; legs, neck: turns against the body; rider: let go at frame, landing frame, place, turns; lance the same"""
    side = k.get("side", 1); S = np.array((side, 1, 1.)); flip = lambda r: np.diag(S) @ r @ np.diag(S); mid0 = np.array((0, .35, 1.40)); other = {"l": "r", "r": "l"}; C = []; held = {}
    bone = lambda b: b if side > 0 else b.replace(" l ", " # ").replace(" r ", " l ").replace(" # ", " r ")
    for f in range(n):
        p, y, r, *c = curve(k["horse"], f); R = flip(E(p, y, r)); c = np.array(c) * S; L = {bone(b): flip(E(*curve(v, f))) for b, v in k["turns"].items()}; i = B.ix; root = {HORSE: (R, c + R @ (B.new[i[HORSE]] - mid0))}
        a = B.pose(L, root); D, H = a; t0, t1 = k["rider"]["go"], k["rider"]["land"]
        if f >= t0:          # he leaves the saddle
            if "r" not in held: q0 = C[-1][1][i[RIDER]]; q1 = C[-2][1][i[RIDER]]; held["r"] = (free(t0 - 1, t1, q0, q0 - q1, np.array(k["rider"]["at"]) * S), C[-1][0][i[RIDER]].copy())
            way, R0 = held["r"]; to = np.array(k["rider"]["at"]) * S; slide = np.array(k["rider"].get("slide", (0, 0, 0))) * S; q = way(f) if f < t1 else to + slide * (1 - math.exp(-(f - t1) / 4.)); tr, a_ = curve(k["rider"]["turn"], f)[:3], curve(k["rider"]["turn"], f)[3]; Rr = flip(E(*tr) @ rz(a_)); u = min(1, (f - t0 + 1) / 6); u = u * u * (3 - 2 * u); w = turn_between(R0, Rr, u); root[RIDER] = (w, q)
        t0 = k["lance"]["go"]
        if f >= t0:
            b = i[LANCE]
            if "l" not in held: q0 = C[-1][1][b]; held["l"] = (q0, C[-1][0][b].copy())
            q0, R0 = held["l"]; t1 = k["lance"]["land"]; d1 = unit(np.array(k["lance"]["points"], float) * S); q = B.v[B.kind == "lance"]; ax = np.linalg.svd(q - q.mean(0), full_matrices=False)[2][0]; R1 = turn(ax * np.sign(ax[2]), d1); way = free(t0 - 1, t1, q0, 0, np.array((*k["lance"]["at"], .035)) * S); u = min(1, (f - t0 + 1) / (t1 - t0 + 1)); root[LANCE] = (turn_between(R0, R1, u), way(f) if f < t1 else np.array((*k["lance"]["at"], .035)) * S)
        D, H = B.pose(L, root)
        if f >= k["rider"]["go"]:          # arms and legs of a falling man: directions in his own frame
            u = min(1, (f - k["rider"]["go"]) / 9); base = D[i[RIDER]]
            for b, v in k["rider"]["limbs"].items():
                b_ = bone(b); j = i[b_]; kid = {"upperarm": "forearm", "forearm": "hand", "thigh": "calf", "calf": "foot"}[b_.split()[-1]]; j2 = i[" ".join([*b_.split()[:-1], kid])]; p = B.P[j]; d = base @ (unit(curve(v, f)) * S); now = D[p] @ (B.new[j2] - B.new[j]); want = turn(now, d); R_ = about_part(want, u) ; old = D[j].copy(); new_ = R_ @ D[p]
                for m in B.below(j):
                    if m == i[LANCE]: continue
                    H[m] = H[j] + new_ @ np.linalg.inv(old) @ (H[m] - H[j]) if m != j else H[j]; D[m] = new_ @ np.linalg.inv(old) @ D[m]
        C.append((D, H))
    # down to the ground and never through it: horse and rider each by themselves
    out = []; kind = B.kind; sel = {"horse": kind == "bip02", "rider": kind == "bip01", "lance": kind == "lance"}; mine = {"horse": B.below(B.ix[HORSE]), "rider": B.below(B.ix[RIDER]), "lance": [B.ix[LANCE]]}; mine["horse"] = [b for b in mine["horse"] if b not in mine["rider"]]; mine["rider"] = [b for b in mine["rider"] if b != B.ix[LANCE]]
    legs = {"horse": [f"bip02 {s} {x}" for s in "lr" for x in ("upperarm", "thigh", "forearm", "calf")] + ["bip02 neck1", "bip02 head", "bip02 tail1"], "rider": [f"bip01 {s} {x}" for s in "lr" for x in ("upperarm", "thigh", "forearm", "calf")] + ["bip01 head "]}; trunk = {"horse": [B.ix[x] for x in (HORSE, "bip02 spine2")], "rider": [B.ix[x] for x in (RIDER, "bip01 spine2")]}; z = {}
    for w in ("horse", "rider"):
        v = np.nonzero(sel[w] & np.isin(B.who, trunk[w]))[0]; lo = np.array([np.quantile(B.skin(D, H, v)[:, 2], .01) for D, H in C]); g = np.array([curve(k["ground"][w], f)[0] for f in range(n)]); d = -lo * np.where(lo < 0, 1, g); d = np.convolve(np.pad(d, 3, mode="edge"), (.05, .12, .2, .26, .2, .12, .05), "valid"); z[w] = d
    for f, (D, H) in enumerate(C):
        D, H = D.copy(), H.copy(); ride = f < k["rider"]["go"]
        for w in ("horse", "rider"): H[mine[w], 2] += z["horse" if ride else w][f]
        if f < k["lance"]["go"]: H[mine["lance"], 2] += z["horse"][f]
        for w in ("horse", "rider"): D, H = B.up(D, H, legs[w], sel[w])
        out.append((D, H))
    # what would hang in the air at the end sinks down: neck, tail, then every leg and arm about its own root joint
    D, H = out[-1][0].copy(), out[-1][1].copy(); sink = []
    for w in ("horse", "rider"):
        for b in [x for x in legs[w] if not x.endswith(("forearm", "calf"))]:
            i = B.ix[b]; c = [x for x in B.below(i) if x != B.ix[LANCE]]; v = np.nonzero(sel[w] & np.isin(B.who, c))[0]; end = B.skin(D, H, v); far = end[np.linalg.norm(end - H[i], axis=1).argmax()] - H[i]; ax = np.cross(far, (0, 0, -1.)); got = 0.
            if np.linalg.norm(ax) < .05: continue
            while got < 40 and B.skin(D, H, v)[:, 2].min() > .015:
                R = about(ax, 2); got += 2
                for j in c: H[j] = H[i] + R @ (H[j] - H[i]); D[j] = R @ D[j]
            if got: sink.append((i, c, ax, got, k["ground"][w][-1][0], w)); print("   sinks", b, got)
    for f, (D, H) in enumerate(out):
        for i, c, ax, got, t0, w in sink:
            u = min(1, max(0, (f - t0 + 2) / 14)); u = u * u * (3 - 2 * u)
            if u > 0:
                R = about(ax, got * u)
                for j in c: H[j] = H[i] + R @ (H[j] - H[i]); D[j] = R @ D[j]
    out = M.smooth(out, 2, keep=mine["lance"]); last = []
    for f, (D, H) in enumerate(out):          # the smoothing may have dipped something again
        for w in ("horse", "rider"): v = np.nonzero(sel[w])[0]; lo = B.skin(D, H, v)[:, 2].min(); H[mine[w], 2] += max(0, -.015 - lo)
        v = np.nonzero(sel["lance"])[0]; lo = B.skin(D, H, v)[:, 2].min(); t0, t1 = k["lance"]["go"], k["lance"]["land"]; u = min(1, max(0, (f - t0 + 1) / (t1 - t0 + 1))); H[mine["lance"], 2] += max(-.005 - lo, (-.005 - lo) * u ** 3) if f >= t0 else 0; last.append((D, H))
    return last
def about_part(R, u):
    """share u of a turn"""
    a = math.degrees(math.acos(max(-1, min(1, (np.trace(R) - 1) / 2)))); return np.eye(3) if a < 1e-3 else about((R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]) if a < 179 else (0, 0, 1), a * u)
def turn_between(A, B_, u): return about_part(B_ @ A.T, u) @ A


K = lambda *k: list(k)
# he is hit in the gallop: the forelegs give way, the horse goes over on its left side and slides; the man is thrown clear over its back
SIDE = dict(
    horse=K((0, (0, 0, 0, 0, .35, 1.40)), (5, (-7, 0, -2, 0, .33, 1.42)), (13, (12, 5, 14, .05, .18, 1.14)), (21, (9, 9, 56, .28, .02, .78)), (27, (2, 11, 94, .50, -.08, .42)), (32, (-1, 12, 84, .55, -.12, .42)), (39, (0, 12, 90, .56, -.14, .40))),
    turns={"bip02 neck1": K((0, (0, 0, 0)), (5, (-20, 0, 0)), (14, (22, -6, 0)), (22, (-6, -16, 0)), (28, (4, 22, 0)), (33, (0, 8, 0)), (40, (6, 20, 0))), "bip02 head": K((0, (0, 0, 0)), (5, (-14, 0, 0)), (16, (18, 0, 0)), (28, (-6, 12, 0)), (40, (4, 10, 0))),
           "bip02 l upperarm": K((0, (0, 0, 0)), (6, (-24, 0, 0)), (13, (-44, 0, 0)), (24, (-34, 0, 4)), (40, (-18, 0, 2))), "bip02 l forearm": K((0, (0, 0, 0)), (6, (30, 0, 0)), (13, (104, 0, 0)), (26, (80, 0, 0)), (40, (42, 0, 0))), "bip02 l hand": K((0, (0, 0, 0)), (13, (45, 0, 0)), (40, (30, 0, 0))),
           "bip02 r upperarm": K((0, (0, 0, 0)), (7, (-34, 0, 0)), (14, (-60, 0, 0)), (26, (-62, 0, -12)), (33, (-40, 0, -4)), (42, (-44, 0, -18))), "bip02 r forearm": K((0, (0, 0, 0)), (7, (48, 0, 0)), (14, (92, 0, 0)), (28, (48, 0, 0)), (42, (62, 0, 0))), "bip02 r hand": K((0, (0, 0, 0)), (14, (40, 0, 0)), (42, (35, 0, 0))),
           "bip02 l thigh": K((0, (0, 0, 0)), (8, (10, 0, 0)), (18, (-20, 0, 0)), (30, (6, 0, 2)), (42, (-6, 0, 2))), "bip02 l calf": K((0, (0, 0, 0)), (18, (26, 0, 0)), (42, (16, 0, 0))), "bip02 l horselink": K((0, (0, 0, 0)), (18, (-34, 0, 0)), (42, (-14, 0, 0))), "bip02 l foot": K((0, (0, 0, 0)), (18, (30, 0, 0)), (42, (24, 0, 0))),
           "bip02 r thigh": K((0, (0, 0, 0)), (8, (-8, 0, 0)), (18, (-34, 0, 0)), (29, (-12, 0, -14)), (34, (-30, 0, -6)), (43, (-26, 0, -17))), "bip02 r calf": K((0, (0, 0, 0)), (18, (40, 0, 0)), (29, (16, 0, 0)), (43, (34, 0, 0))), "bip02 r horselink": K((0, (0, 0, 0)), (18, (-44, 0, 0)), (43, (-26, 0, 0))), "bip02 r foot": K((0, (0, 0, 0)), (18, (30, 0, 0)), (43, (24, 0, 0))),
           "bip02 tail1": K((0, (0, 0, 0)), (8, (40, 0, 0)), (20, (20, 0, -20)), (30, (30, 30, 0)), (44, (4, 24, 0))), "bip01 spine2": K((0, (0, 0, 0)), (5, (-10, 0, 0)), (12, (24, -8, -14))), "bip01 head ": K((0, (0, 0, 0)), (5, (-12, 0, 0)), (12, (18, 0, 0)), (26, (-14, 0, 0)), (40, (10, 26, 0)))},
    rider=dict(go=13, land=27, at=(1.62, -.28, .26), slide=(.34, -.16, 0), turn=K((13, (10, 6, 20, 0)), (20, (6, 14, 62, 26)), (27, (4, 18, 96, 58)), (33, (0, 20, 90, 80)), (44, (0, 20, 90, 86))),
               limbs={"bip01 l upperarm": K((13, (.6, -.3, -.5)), (22, (.7, -.5, .5)), (34, (.55, -.35, .6)), (44, (.6, -.30, .55))), "bip01 l forearm": K((13, (.1, -.8, -.2)), (22, (.3, -.7, .6)), (34, (-.2, -.3, .9)), (44, (-.3, -.25, .9))), "bip01 r upperarm": K((13, (-.7, 0, -.4)), (22, (-.8, -.3, .3)), (34, (-.75, -.25, -.45)), (44, (-.7, -.25, -.55))), "bip01 r forearm": K((13, (-.5, -.5, -.1)), (22, (-.6, -.6, .4)), (34, (-.45, -.35, -.7)), (44, (-.35, -.3, -.8))),
                      "bip01 l thigh": K((13, (.5, -.4, -.7)), (24, (.42, -.35, -.75)), (34, (.26, -.10, -.95)), (44, (.24, -.06, -.97))), "bip01 l calf": K((13, (.2, .2, -.9)), (24, (.15, .6, -.7)), (34, (.14, .30, -.9)), (44, (.14, .16, -.95))), "bip01 r thigh": K((13, (-.5, -.4, -.7)), (24, (-.45, -.6, -.5)), (34, (-.40, -.42, -.75)), (44, (-.40, -.36, -.8))), "bip01 r calf": K((13, (-.2, .2, -.9)), (24, (-.1, .7, -.6)), (34, (-.1, .55, -.75)), (44, (-.1, .5, -.8)))}),
    lance=dict(go=10, land=25, at=(-.55, -1.75), points=(-.35, -1, 0)), ground=dict(horse=K((0, 0), (18, 0), (28, 1)), rider=K((0, 0), (22, 0), (30, 1))))
# the horse breaks down in front at full speed and ploughs the ground with its chest; the man goes over its neck; then it rolls on its right side
OVER = dict(
    horse=K((0, (0, 0, 0, 0, .35, 1.40)), (6, (9, 0, 0, 0, .18, 1.28)), (12, (25, 0, -3, 0, -.10, 1.02)), (18, (30, -2, -8, -.02, -.34, .92)), (25, (16, -5, -34, -.12, -.52, .70)), (32, (4, -9, -76, -.36, -.60, .45)), (37, (0, -10, -94, -.46, -.62, .40)), (43, (0, -10, -86, -.46, -.62, .40)), (49, (0, -10, -90, -.46, -.62, .40))),
    turns={"bip02 neck1": K((0, (0, 0, 0)), (6, (12, 0, 0)), (12, (30, 0, 0)), (18, (-20, 6, 0)), (26, (-26, 10, 0)), (37, (2, -18, 0)), (43, (0, -8, 0)), (50, (6, -20, 0))), "bip02 head": K((0, (0, 0, 0)), (12, (24, 0, 0)), (18, (-26, 0, 0)), (30, (-10, 0, 0)), (50, (4, -10, 0))),
           "bip02 l upperarm": K((0, (0, 0, 0)), (6, (-30, 0, 0)), (12, (-62, 0, 0)), (20, (-66, 0, 0)), (37, (-58, 0, 12)), (43, (-38, 0, 5)), (52, (-42, 0, 18))), "bip02 l forearm": K((0, (0, 0, 0)), (6, (64, 0, 0)), (12, (138, 0, 0)), (22, (134, 0, 0)), (37, (64, 0, 0)), (52, (70, 0, 0))), "bip02 l hand": K((0, (0, 0, 0)), (12, (30, 0, 0)), (52, (35, 0, 0))),
           "bip02 r upperarm": K((0, (0, 0, 0)), (6, (-20, 0, 0)), (12, (-56, 0, 0)), (20, (-70, 0, 0)), (37, (-44, 0, -3)), (52, (-26, 0, -2))), "bip02 r forearm": K((0, (0, 0, 0)), (6, (46, 0, 0)), (12, (130, 0, 0)), (22, (140, 0, 0)), (37, (92, 0, 0)), (52, (52, 0, 0))), "bip02 r hand": K((0, (0, 0, 0)), (12, (30, 0, 0)), (52, (30, 0, 0))),
           "bip02 l thigh": K((0, (0, 0, 0)), (8, (14, 0, 0)), (18, (34, 0, 0)), (30, (-8, 0, 0)), (38, (-10, 0, 14)), (52, (-24, 0, 17))), "bip02 l calf": K((0, (0, 0, 0)), (18, (12, 0, 0)), (30, (30, 0, 0)), (52, (32, 0, 0))), "bip02 l horselink": K((0, (0, 0, 0)), (18, (-16, 0, 0)), (30, (-36, 0, 0)), (52, (-26, 0, 0))), "bip02 l foot": K((0, (0, 0, 0)), (18, (34, 0, 0)), (52, (24, 0, 0))),
           "bip02 r thigh": K((0, (0, 0, 0)), (8, (4, 0, 0)), (18, (22, 0, 0)), (30, (-20, 0, 0)), (52, (-4, 0, -2))), "bip02 r calf": K((0, (0, 0, 0)), (18, (16, 0, 0)), (30, (36, 0, 0)), (52, (14, 0, 0))), "bip02 r horselink": K((0, (0, 0, 0)), (18, (-20, 0, 0)), (30, (-40, 0, 0)), (52, (-14, 0, 0))), "bip02 r foot": K((0, (0, 0, 0)), (18, (34, 0, 0)), (52, (24, 0, 0))),
           "bip02 tail1": K((0, (0, 0, 0)), (12, (60, 0, 0)), (22, (70, 0, 10)), (38, (20, -24, 0)), (52, (4, -24, 0))), "bip01 spine2": K((0, (0, 0, 0)), (6, (-14, 0, 0)), (12, (30, 0, 0))), "bip01 head ": K((0, (0, 0, 0)), (6, (-10, 0, 0)), (12, (22, 0, 0)), (24, (-26, 0, 0)), (40, (0, -30, 0)))},
    rider=dict(go=11, land=25, at=(.16, -2.45, .26), slide=(.06, -.55, 0), turn=K((11, (26, 0, 0, 0)), (18, (70, 4, 6, 0)), (25, (104, 8, 6, 8)), (31, (88, 10, 0, 12)), (44, (90, 10, 0, 12))),
               limbs={"bip01 l upperarm": K((11, (.5, -.5, -.5)), (19, (.45, -.5, .7)), (34, (.6, -.1, .75)), (44, (.62, -.08, .72))), "bip01 l forearm": K((11, (.1, -.9, -.1)), (19, (.1, -.4, .9)), (34, (.1, -.1, 1)), (44, (-.2, -.1, 1))), "bip01 r upperarm": K((11, (-.6, -.5, -.3)), (19, (-.6, -.5, .6)), (34, (-.85, -.1, .1)), (44, (-.88, -.08, -.08))), "bip01 r forearm": K((11, (-.3, -.8, 0)), (19, (-.3, -.4, .9)), (34, (-.5, -.15, .8)), (44, (-.35, -.1, .9))),
                      "bip01 l thigh": K((11, (.5, -.4, -.7)), (20, (.45, .2, -.8)), (34, (.34, .10, -.95)), (44, (.34, .02, -.95))), "bip01 l calf": K((11, (.15, .3, -.9)), (20, (.1, .85, -.4)), (34, (.1, .5, -.8)), (44, (.16, .10, -.97))), "bip01 r thigh": K((11, (-.5, -.4, -.7)), (20, (-.5, .1, -.8)), (34, (-.55, -.04, -.8)), (44, (-.58, -.04, -.78))), "bip01 r calf": K((11, (-.15, .3, -.9)), (20, (-.1, .9, -.3)), (34, (.05, .4, -.85)), (44, (.1, .08, -.97)))}),
    lance=dict(go=9, land=24, at=(-1.15, -1.9), points=(-.18, -1, 0)), ground=dict(horse=K((0, 0), (10, 0), (16, .8), (34, 1)), rider=K((0, 0), (20, 0), (28, 1))))


def clips(B, only=None):
    I = {k: v for k, v in B.old.items() if k.startswith(("IDLE", "RUN"))}; C = {}
    for k, c in {**I, "REAR": B.old["MELEE_3"]}.items():          # no hoof in the ground: the old horse was shorter in the leg
        n = len(c); z = np.array([max(0, -B.skin(D, H)[:, 2].min()) for D, H in c]); z = np.array([max(z[(f + d) % n] for d in (-1, 0, 1)) for f in range(n)]); z = (np.roll(z, 1) + 2 * z + np.roll(z, -1)) / 4; C[k] = [(D, H + (0, 0, z[f])) for f, (D, H) in enumerate(c)]
    idle, rear = C["IDLE_1"], C.pop("REAR"); G = (-.20, .12, -.40, .05, -1, .02)          # the lance under his arm
    C["MELEE_1"] = strike(B, idle, K((0, G), (9, (-.24, .40, -.26, .03, -1, .0)), (15, (-.16, -.50, -.10, .10, -1, -.17)), (20, (-.15, -.51, -.12, .10, -1, -.20)), (31, (-.20, .0, -.36, .05, -1, -.04)), (44, G)), K((0, (0, 0)), (9, (-7, -16)), (15, (20, 14)), (21, (21, 14)), (34, (4, 0)), (44, (0, 0))), K((0, 0), (9, -9), (16, 13), (28, 2), (44, 0)), 45)
    C["MELEE_2"] = strike(B, idle, K((0, G), (11, (-.34, .18, .30, -.05, -1, -.28)), (14, (-.34, .16, .32, -.08, -1, -.32)), (20, (-.30, -.44, -.14, -.16, -1, -.62)), (25, (-.30, -.44, -.17, -.16, -1, -.64)), (37, (-.24, .05, -.30, .0, -1, -.10)), (48, G)), K((0, (0, 0)), (12, (-9, -20)), (20, (25, 10)), (26, (25, 10)), (39, (4, 0)), (48, (0, 0))), K((0, 0), (12, -8), (20, 9), (34, 0)), 49)
    C["MELEE_3"] = strike(B, rear, K((0, G), (12, (-.30, .34, .05, .0, -1, .05)), (30, (-.32, .34, .16, -.03, -1, -.08)), (38, (-.20, -.48, -.10, -.02, -1, -.34)), (43, (-.20, -.46, -.14, .0, -1, -.34)), (48, (-.21, -.20, -.28, .02, -1, -.20))), K((0, (0, 0)), (12, (4, -14)), (30, (2, -14)), (38, (22, 10)), (48, (12, 4))), K((0, 0)), 49)
    C["DIE_1"] = fall(B, SIDE); C["DIE_2"] = fall(B, OVER); return {k: v for k, v in C.items() if not only or k in only}
