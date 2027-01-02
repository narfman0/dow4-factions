"""Solver for our infantry skeletons: a pose in words (trunk turns, ankles, where the weapon is held) -> every bone. Runs inside Blender (mathutils); used by anim.py.

Pose P, in units of the figure's height: p pelvis offset, tr {bone: turn} for pelvis spine chest neck head; f{l,r} (ankle place, foot turn, knee direction); gun (grip place as if
the chest stood at rest, muzzle direction, top direction, share of the world 0..1: 0 = moves with the chest, 1 = keeps its direction in the world) ; free {l,r}: 0 = hand on the
weapon .. 1 = arm hangs as arm{l,r} (upper arm direction, forearm direction) says; loose: (turn, place) of a weapon that has left the hand; close: how near to the trunk a free
arm may come (.22 for broad armour); arm3, arm4: turns of upper arm, forearm and hand of a third and fourth arm (uarm3, farm3, hand3) against the chest; reach {l,r,3,4}:
(wrist place in the world, direction the elbow goes, turn of the hand or None), for an arm that leans on the ground or strikes at a place; extra {bone: turn}: joints beyond the body
(tail, jaw, a beast on the shoulder) against the bone they hang on, else they just go with it; over: arms that go up over the head."""
import math
import numpy as np
from mathutils import Matrix, Quaternion, Vector
V = Vector; I3 = Matrix.Identity(3); A = lambda v: np.array(v, float); M3 = lambda m: A([list(r) for r in m]); SIDES = (("r", -1), ("l", 1))
def rot(d, ax): return Matrix.Rotation(math.radians(d), 3, ax)
def E(p=0, y=0, r=0): return rot(y, "Z") @ rot(p, "X") @ rot(r, "Y")          # pitch forward, yaw to his left, roll
def mix(a, b, t): return a.to_quaternion().slerp(b.to_quaternion(), t).to_matrix()
def frame(m, up): m = m.normalized(); u = (up - m * up.dot(m)).normalized(); return Matrix((m, u, m.cross(u))).transposed()


def limb(root, tgt, l1, l2, hint):
    """two bones from root to tgt, the joint between them towards hint -> joint, end"""
    d = tgt - root; full = l1 + l2; x = d.length / full; x = x if x < .94 else .94 + .055 * (1 - math.exp((.94 - x) / .055))          # a limb never snaps straight
    L = max(x * full, abs(l1 - l2) + .004); u = d.normalized(); a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0))
    q = hint - u * hint.dot(u); q = q.normalized() if q.length > 1e-5 else u.orthogonal().normalized(); return root + u * a + q * h, root + u * L


class Rig:
    def __init__(s, J, body, barrel, top, front, shaft=False):
        s.shaft = shaft          # a weapon held round its shaft (hammer, staff), not by a grip across it
        s.J = {k: (V(h), V(t)) for k, (h, t, p) in J.items()}; s.par = {k: p for k, (h, t, p) in J.items()}; s.names = list(J); s.over = {}; s.front = V(front); s.grip = s.J["gun"][0]
        s.G0 = frame(V(barrel), V(top)); s.barrel = s.G0.col[0].copy(); s.top = s.G0.col[1].copy(); P, W, C = [], [], []
        gi = {g.index: g.name for g in body.vertex_groups}; vs = body.data.vertices; step = max(1, len(vs) // 5000)
        for v in (vs[i] for i in range(0, len(vs), step)):
            w = {gi[g.group]: g.weight for g in v.groups if g.weight > .02}; C.append(w.pop("_cloth", 0) > 0); P.append(tuple(v.co)); W.append(w)
        s.P = A(P); s.W = np.array([[w.get(k, 0) for k in s.names] for w in W]); s.W /= s.W.sum(1, keepdims=True); own = s.W.argmax(1); s.own = np.where(C, "cloth", np.array(s.names, dtype=object)[own])
        s.ln = {k: (t - h).length for k, (h, t) in s.J.items()}

    def wrist(s, d, deg):
        """the fist bent in the plane of the forearm and the handle it closes round (at rest the handle runs forwards): + the blade goes back over the forearm, - towards the line of the arm"""
        u = (s.J["farm" + d][1] - s.J["farm" + d][0]).normalized(); return Matrix.Rotation(math.radians(deg), 3, u.cross(V((0, -1, 0))).normalized())

    def turn(s, par, b, new): return (par @ (s.J[b][1] - s.J[b][0])).rotation_difference(new).to_matrix() @ par
    def raised(s, c, b, new):
        """the same for an upper arm, by way of straight ahead: a hanging arm that goes up over the head has no one shortest turn, and it rolled by half a circle within a frame"""
        a = c @ V((0, -1, 0)); return a.rotation_difference(new).to_matrix() @ s.turn(c, b, a)
    def low(s, M, *bones):
        """lowest place of the skin of these bones"""
        sel = np.isin(s.own, bones)
        if not sel.any(): return 9.          # legs all hidden under a robe: nothing of theirs to lay down
        R = A([M3(M[k][0]) for k in s.names]); T = A([M[k][1] - M[k][0] @ s.J[k][0] for k in s.names]); w = s.W[sel]; return float((np.einsum("nk,kj,nj->n", w, R[:, 2], s.P[sel]) + w @ T[:, 2]).min())
    def skin(s, M):
        """all measured places of the skin in this pose"""
        R = A([M3(M[k][0]) for k in s.names]); T = A([M[k][1] - M[k][0] @ s.J[k][0] for k in s.names]); return np.einsum("nk,kij,nj->ni", s.W, R, s.P) + s.W @ T
    def foot_low(s, side, r):
        q = s.P[s.own == "foot" + side] - A(s.J["foot" + side][0]); return float((q @ M3(r)[2]).min())

    def solve(s, P, name="", fr=0, lift=0., raise_=None, deep=0):
        J = s.J; M = {}; at = lambda b, x: M[b][1] + M[b][0] @ (x - J[b][0]); up_ = raise_ or {"l": 0., "r": 0.}
        M["pelvis"] = (P["tr"]["pelvis"], J["pelvis"][0] + V(P["p"]) + V((0, 0, lift)))
        for b in ("spine", "chest", "neck", "head"): M[b] = (P["tr"][b], at(s.par[b], J[b][0]))
        c = M["chest"][0]
        for d, k in SIDES:
            an, fr_, knee = P["f" + d]; hip = at("pelvis", J["thigh" + d][0]); an = V(an); an.z = max(an.z, -s.foot_low(d, fr_)); least = .46 * (s.ln["thigh" + d] + s.ln["calf" + d]); back = V((-knee[0], -knee[1], 0))
            if P.get("slow") and name: knee = s.carried(name, d, fr, (an - hip).normalized(), V(knee), P["slow"]); back = V((-knee.x, -knee.y, 0))
            if P.get("knees") and (an - hip).length < least and back.length > .05:          # greaves fold only so far: the foot slides back along the ground, away from the knee
                back.normalize(); h_ = an - hip; b_ = h_.dot(back); an = an + back * (-b_ + math.sqrt(max(0, b_ * b_ - h_.length_squared + least * least)))
            kn, a2 = limb(hip, an, s.ln["thigh" + d], s.ln["calf" + d], V(knee)); s.miss(name, "leg" + d, fr, a2 - an)
            th = s.turn(M["pelvis"][0], "thigh" + d, kn - hip); M["thigh" + d] = (th, hip); M["calf" + d] = (s.turn(th, "calf" + d, a2 - kn), kn); M["foot" + d] = (fr_, a2)
            rel = M["pelvis"][0].inverted() @ th; M["hip" + d] = (M["pelvis"][0] @ mix(I3, rel, .55), at("pelvis", J["hip" + d][0]))
        # weapon
        g, mz, top, world = P["gun"]; c_ = mix(c, P.get("heading", I3), world); gr = at("chest", V(g)); R = frame(c_ @ V(mz), c_ @ V(top)) @ s.G0.transposed()
        gr = gr + V((0, 0, up_["r"])) ; axes = {"r": R @ (s.barrel if s.shaft else s.top), "l": R @ s.barrel}; grips = {"r": gr, "l": gr + R @ (s.front - s.grip)}
        sl = at("chest", J["uarml"][0]); far = s.ln["uarml"] + s.ln["farml"] + s.ln["handl"] * .55          # the left hand slides back along the weapon as far as his arm needs
        if (grips["l"] - sl).length > far:
            way = [((gr + R @ (s.front - s.grip) * t - sl).length, t) for t in np.linspace(1, .3, 71)]; t = next((t for d, t in way if d <= far), min(way)[1]); grips["l"] = gr + R @ (s.front - s.grip) * float(t)
        for d, k in SIDES:
            sh = at("chest", J["uarm" + d][0]); hr, tip = J["hand" + d][0], J["hand" + d][1]; free = P["free"][d]; l1, l2 = s.ln["uarm" + d], s.ln["farm" + d]; hint = c @ V((k * P["elbow"][d][0], P["elbow"][d][1], P["elbow"][d][2]))
            base = R if d == "r" else frame(R @ s.barrel, R @ V((0, 0, 1))) @ frame(V((0, -1, 0)), V((0, 0, 1))).transposed()          # the left fist closes round the fore-end: its hollow runs front to back at rest
            best = None
            for ang in range(-70, 71, 10) if d == "r" and not s.shaft else range(-180, 180, 15):
                hm = Matrix.Rotation(math.radians(ang), 3, axes[d]) @ base; w = grips[d] - hm @ (tip - hr); el, w2 = limb(sh, w, l1, l2, hint); bend = (hm @ (J["farm" + d][1] - J["farm" + d][0])).angle(w2 - el, 0); cost = bend + (w2 - w).length * 30 + abs(ang if d == "r" and not s.shaft else 0) * .002
                if best is None or cost < best[0]: best = (cost, hm, w, bend, ang)
            hm, w = s.calm(name, d, best[1], best[2], grips[d], tip - hr, axes[d], base, best[4])
            el, w2 = limb(sh, w, l1, l2, hint)
            if free < .5: s.miss(name, "arm" + d, fr, w2 - w)
            u = s.raised(c, "uarm" + d, (el - sh).normalized()) if P.get("over") else s.turn(c, "uarm" + d, el - sh); f = s.turn(u, "farm" + d, w2 - el)
            tw = f.inverted() @ hm; q = tw.to_quaternion(); ax = (J["farm" + d][1] - J["farm" + d][0]).normalized(); t = 2 * math.atan2(V((q.x, q.y, q.z)).dot(ax), q.w); t = (t + math.pi) % (2 * math.pi) - math.pi
            if P.get("over") and name:          # the wrist does not jump from one side round to the other
                a = s.last.get((name, d, "wrist"), t); t = a + (t - a + math.pi) % (2 * math.pi) - math.pi; t = t - 2 * math.pi if t > 4.2 else t + 2 * math.pi if t < -4.2 else t; s.last[name, d, "wrist"] = t
            f = f @ Matrix.Rotation(t * .6, 3, ax); u = u @ Matrix.Rotation(t * .15, 3, (J["uarm" + d][1] - J["uarm" + d][0]).normalized())
            if free > 0:          # let go: the arm swings over to the way the motion carries it
                got = P.get("reach", {}).get(d)
                if got: el_, w_ = limb(sh, V(got[0]), l1, l2, V(got[1])); P["arm" + d] = (el_ - sh, w_ - el_); s.miss(name, "reach" + d, fr, w_ - V(got[0]))
                ua, fa = (s.clear(V(x).normalized(), c, k, -9 if got else P.get("close", .22)) for x in P["arm" + d]); r = up_[d]; l3, l5 = P.get("lift", (3, 5)); ua, fa = (ua + V((0, 0, r * l3))).normalized(), (fa + V((0, 0, r * l5))).normalized()
                u_ = (s.raised if P.get("over") else s.turn)(c, "uarm" + d, ua); f_ = Matrix.Rotation(math.radians(P.get("roll", {}).get(d, 0)), 3, fa) @ s.turn(u_, "farm" + d, fa); u, f, hm = mix(u, u_, free), mix(f, f_, free), mix(hm, got[2] if got and got[2] else f_ @ s.wrist(d, P["wrist"][d]) if P.get("wrist", {}).get(d) else f_, free); el = sh + u @ (J["farm" + d][0] - J["uarm" + d][0]); w2 = el + f @ (J["hand" + d][0] - J["farm" + d][0])
            s.bend.setdefault((name, d), []).append((round(math.degrees((f.inverted() @ hm).to_quaternion().angle)), fr)); M["uarm" + d] = (u, sh); M["farm" + d] = (f, el); M["hand" + d] = (hm, w2); M["pad" + d] = (c @ mix(I3, c.inverted() @ u, .45), sh)
        hr = M["handr"]; M["gun"] = (R, hr[1] + hr[0] @ (s.grip - J["handr"][0])) if P["free"]["r"] == 0 else (hr[0], hr[1] + hr[0] @ (s.grip - J["handr"][0]))
        if P["free"]["r"] > 0 and P["free"]["r"] < 1: M["gun"] = (mix(R, hr[0], P["free"]["r"]), M["gun"][1])
        for b in s.names:
            if b not in M and b[:-1] not in ("uarm", "farm", "hand"): p = s.par[b]; M[b] = (M[p][0] @ P.get("extra", {}).get(b, I3), at(p, J[b][0]))
        for e in "34":
            if "uarm" + e in J: M.update({x + e: M["chest"] for x in ("uarm", "farm", "hand")})          # so that every joint is there when the skin is measured
        for e in "34":
            if "uarm" + e not in J: continue
            arm = tuple(x + e for x in ("uarm", "farm", "hand")); way = [c @ r @ (J[b][1] - J[b][0]).normalized() for b, r in zip(arm, P.get("arm" + e, (I3, I3, I3)))]; got = P.get("reach", {}).get(e)
            if got: x = at("chest", J[arm[0]][0]); el_, w_ = limb(x, V(got[0]), s.ln[arm[0]], s.ln[arm[1]], V(got[1])); way[:2] = [(el_ - x).normalized(), (w_ - el_).normalized()]
            if got and got[2]: way[2] = got[2] @ (J[arm[2]][1] - J[arm[2]][0]).normalized()
            for _ in range(12):          # it does not go through the floor either
                x = at("chest", J[arm[0]][0])
                for b, d in zip(arm, way): r = s.turn(c, b, d); M[b] = (r, x); x = x + r @ (J[b][1] - J[b][0])
                if not name or s.low(M, *arm) > -.004: break
                way = [(d + V((0, 0, h))).normalized() for d, h in zip(way, (.12, .2, .25))]
        if s.par["gun"] == "hand3": M["gun"] = (M["hand3"][0], at("hand3", s.grip))          # the weapon is in the third hand
        if P.get("loose"): M["gun"] = (P["loose"][0], V(P["loose"][1]))
        if name and deep < 5 and max(P["free"].values()) > 0:          # a falling arm must not go through the floor
            dip = {d: s.low(M, "farm" + d, "hand" + d, "uarm" + d, *(["held" + d] if "held" + d in J and not P.get("open") else [])) for d in "lr"}
            if min(dip.values()) < -.004: return s.solve(P, name, fr, lift, {d: up_[d] - min(0, dip[d]) * 1.3 for d in "lr"}, deep + 1)
        return M
    bend = {}; last = {}
    def calm(s, name, d, hm, w, grip, arm, axis, base, ang):
        """the hand may turn about what it holds; from frame to frame it does so slowly"""
        a = s.last.get((name, d)); a = ang if a is None else a + max(-4, min(4, (ang - a + 180) % 360 - 180)); s.last[name, d] = a; hm = Matrix.Rotation(math.radians(a), 3, axis) @ base; return hm, grip - hm @ arm
    def carried(s, name, d, fr, u, want, most):
        """the knee goes along with the leg and turns about it by no more than `most` degrees a frame: a leg that swings past its own knee direction has no clear side, and the knee jumped to the other one"""
        flat = lambda q: q - u * q.dot(u); want = flat(want.normalized()); old = s.last.get((name, d, "knee", fr - 1))
        if old is not None and flat(old).length > .05:
            old = flat(old).normalized(); t = 0. if want.length < .05 else math.degrees(math.atan2(u.dot(old.cross(want)), old.dot(want))); want = Matrix.Rotation(math.radians(max(-most, min(most, t))), 3, u) @ old
        s.last[name, d, "knee", fr] = want = want.normalized(); return want
    def clear(s, d, c, k, near=.22):
        """an arm in broad armour cannot lie against the trunk"""
        q = c.inverted() @ d; q.x = k * max(k * q.x, near); return (c @ q).normalized()
    def miss(s, name, what, fr, d):
        if d.length > .012 and name: s.over.setdefault((name, what), []).append((round(d.length, 3), fr))


def curve(keys, t, loop=False):
    """smooth way through keys [(frame, value or tuple)], without overshoot"""
    T = np.array([k[0] for k in keys], float); Y = np.array([np.atleast_1d(k[1]) for k in keys], float)
    if len(T) == 1: return Y[0]
    h = np.diff(T)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y); hm = lambda a, b: np.where(a * b > 0, 2 * a * b / np.where(a + b == 0, 1, a + b), 0)
    if len(T) > 2: m[1:-1] = hm(d[:-1], d[1:])
    if loop and len(T) > 2: m[0] = m[-1] = hm(d[-1], d[0])
    i = min(max(np.searchsorted(T, t, "right") - 1, 0), len(T) - 2); H = h[i, 0]; x = min(max((t - T[i]) / H, 0), 1)
    return Y[i] * (2 * x**3 - 3 * x**2 + 1) + m[i] * H * (x**3 - 2 * x**2 + x) + Y[i + 1] * (3 * x**2 - 2 * x**3) + m[i + 1] * H * (x**3 - x**2)
