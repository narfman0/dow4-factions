"""The Ring of Obelisks from the Tripo model, taken apart (onepiece.py, cut.py -> $SRC): platform in eight pieces, seven stones sawn off their sockets and cracked through, crystal, rings, flames.
Two stones are copies, so that there are nine. The signs on the stones are dark; the same signs, bright, hang on a bone of their own (ltI) and come out when a stone is filled. Made here: the light
under a stone, the lines of light between the nine, the rock inside the platform. Army colours: z0 the blue stone, z2 the gold (node ZONE, bake.py)."""
import importlib.util, math, os, sys
import numpy as np
from leader import K, Leader
H = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("SRC", os.path.join(os.environ["LEADER_OUT"], "src")); sys.path.insert(0, os.path.join(H, "..", "bell_giant"))
sp = importlib.util.spec_from_file_location("bell_giant", os.path.join(H, "..", "bell_giant", "recipe.py")); T = importlib.util.module_from_spec(sp); sys.modules.pop("skeleton", None); sp.loader.exec_module(T); piece, picture, zone, fan = T.piece, T.picture, T.zone, T.close
from kit import Nodes, sstep, tube
S = {}; exec(open(os.path.join(H, "skeleton.py")).read(), S); OB, MID, CUTS, SEVEN = S["OB"], S["MID"], S["CUTS"], S["SEVEN"]; SRC = os.environ["SRC"]; CULL = False


def surface(name, signs=1., cap="stone", light=0., tone=(1., 1., 1.)):
    """the model's own picture, lighter; signs = how bright the blue signs stay; cap = what the sawn places show"""
    m, nt, b = K._new(name); N = Nodes(nt); at = N.attr; g = N.node("ShaderNodeGamma"); N.link(picture(nt, "base", True), g.inputs[0]); g.inputs[1].default_value = .80; c = N.mix(1.0, g.outputs[0], tuple(1.28 * t for t in tone), "MULTIPLY"); q = N.node("ShaderNodeSeparateColor"); N.link(c, q.inputs[0]); r, gr, bl = q.outputs
    sign = N.ramp(N.math("SUBTRACT", bl, r), [(.16, (0, 0, 0)), (.32, (1, 1, 1))]); navy = N.ramp(N.math("SUBTRACT", N.math("MULTIPLY", bl, 1.0), N.math("MULTIPLY", r, 1.15)), [(.0, (0, 0, 0)), (.035, (1, 1, 1))]); c = N.mix(N.math("MULTIPLY", navy, N.math("SUBTRACT", 1.0, sign)), c, N.mix(1.0, c, (1.35, 1.70, 2.05), "MULTIPLY"))
    if light == 0: c = N.mix(N.math("MULTIPLY", sign, 1 - signs), c, (.016, .040, .085)); glow = N.math("MULTIPLY", sign, signs)
    else: glow = light
    dark = (.030, .034, .046) if cap == "stone" else (.030, .25, .55); c = N.mix(at("patch"), c, dark); glow = N.math("MAXIMUM", glow, at("patch")) if cap == "light" else N.math("MULTIPLY", glow, N.math("SUBTRACT", 1.0, at("patch")))
    o = N.node("ShaderNodeSeparateColor"); N.link(picture(nt, "orm", False), o.inputs[0]); N.link(c, b.inputs["Base Color"]); N.link(N.math("MAXIMUM", o.outputs[1], .45), b.inputs["Roughness"]); N.link(N.math("MULTIPLY", o.outputs[2], .6), b.inputs["Metallic"])
    N.link(N.mix(glow, (0, 0, 0), N.mix(1.0, c, (.85, 1.25, 1.45), "MULTIPLY")), b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 2.0
    off = N.math("SUBTRACT", 1.0, N.math("MAXIMUM", sign, at("patch"))); zone(N, (N.math("MULTIPLY", N.math("MULTIPLY", navy, off), at("z0")), 0., N.math("MULTIPLY", at("z2"), off)) if light == 0 else (0., 0., 0.))
    n = N.node("ShaderNodeNormalMap"); n.uv_map = "UVMap"; N.link(picture(nt, "normal", False), n.inputs["Color"]); N.link(n.outputs[0], b.inputs["Normal"]); return m


def shine(name, colour, strength):
    m, nt, b = K._new(name); N = Nodes(nt); K._set(b, rough=.5); b.inputs["Base Color"].default_value = (*colour, 1); b.inputs["Emission Color"].default_value = (*colour, 1); b.inputs["Emission Strength"].default_value = strength; zone(N, (0., 0., 0.)); return m


def panel(name):
    """the lit side of a stone: the signs blaze, the field round them glows"""
    m, nt, b = K._new(name); N = Nodes(nt); c = picture(nt, "base", True); q = N.node("ShaderNodeSeparateColor"); N.link(c, q.inputs[0]); sign = N.ramp(N.math("SUBTRACT", q.outputs[2], q.outputs[0]), [(.14, (0, 0, 0)), (.34, (1, 1, 1))]); c = N.mix(sign, N.mix(.45, N.mix(1.0, c, (.9, 1.5, 2.2), "MULTIPLY"), (.006, .050, .16)), (.16, .72, 1.0))
    N.link(c, b.inputs["Base Color"]); N.link(c, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.9; K._set(b, rough=.6); zone(N, (0., 0., 0.)); return m


def rock():
    m, nt, b = K._new("inside"); N = Nodes(nt); P = N.rest(); N.link(N.mix(N.noise(P, 9.0, 5.0, .6), (.020, .023, .032), (.085, .088, .105)), b.inputs["Base Color"]); K._set(b, rough=.9); zone(N, (0., 0., 0.)); return m


def sockets(F_, m):
    """of the platform's holes only the sockets get a lid; through the others the rock inside shows"""
    f, mid = fan(F_, m); keep = [i for i, l in enumerate(mid) if len(l) > 20 and np.ptp(HERE_[l, 2]) < 2e-4 and HERE_[l[0], 2] > .5]; new = []
    for j, i in enumerate(keep): q = f[f[:, 2] == m + i].copy(); q[:, 2] = m + j; new.append(q)
    return (np.concatenate(new) if new else np.zeros((0, 3), int)), [mid[i] for i in keep]


def build(fast):
    R = Leader("obelisk_ring"); z = np.load(SRC + "/mesh.npz"); part = np.load(SRC + "/parts.npy"); P = np.load(SRC + "/places.npy"); w = z["weld"]; n = len(P); F = w[z["f"]]; uv, col = z["uv"], z["col"]; T.P_ALL = P
    c, k = np.zeros((n, 3)), np.zeros(n); [np.add.at(c, F[:, i], col) for i in range(3)]; [np.add.at(k, F[:, i], 1) for i in range(3)]; c /= np.maximum(k, 1)[:, None]; r, g, b = c.T; mx = c.max(1); gold = sstep(1.5, 2.0, r / np.maximum(b, .01)) * sstep(.18, .30, mx)
    A_ = dict(z0=np.full(n, .85), z2=gold * .85, patch=np.zeros(n))
    def put(name, faces, mat, bones, V=None, lid=fan, attrs=A_):
        global HERE_
        Q = P if V is None else V; fs = F[faces]; ok = (fs[:, 0] != fs[:, 1]) & (fs[:, 1] != fs[:, 2]) & (fs[:, 2] != fs[:, 0]); HERE_ = Q[np.unique(fs[ok])]; T.close = lid; o = piece(name, Q, fs, uv[faces], mat, bones, attrs, R.arm); T.close = fan; return o
    plat, stone, rim, crys, ring, flame, lit, rest = surface("platform", .75, "light"), surface("stone", .0), surface("rocks", .8), surface("crystal", 1., "light", .55, (1.0, 1.05, 1.1)), surface("rings", 0., tone=(1.9, 1.45, .8)), surface("flame", 1., light=1.), panel("signs"), rock()
    of = lambda *k: np.isin(part, k); C = P[F].mean(1); Nf = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); Nf /= np.maximum(np.linalg.norm(Nf, axis=1), 1e-15)[:, None]; under = (Nf[:, 2] < -.9) & (C[:, 2] < .012)       # its sole is never seen
    for i in range(8): put("sector%d" % i, of(i) & ~under, plat, {"sec%d" % i: 1.}, lid=sockets)
    put("rocks", of(8), rim, {"core": 1.}, lid=lambda F_, m: (np.zeros((0, 3), int), []))
    for i in range(3): put("crystal%d" % i, of(9 + i), crys, {"cr%d" % i: 1.}); put("ring%d" % i, of(12 + i), ring, {"rg%d" % i: 1.})
    for i in range(2): put("flame%d" % i, of(15 + i), flame, {"fl%d" % i: 1.})
    names = list(SEVEN); blue = shine("underlight", (.05, .42, .95), 2.0); lines = shine("lines", (.10, .55, 1.0), 2.0); more = K.Part("spikes"); star = K.Part("starlines")
    for i, (ox, oy, zc, co, src, turn) in enumerate(OB):
        q = SEVEN[src]; j = names.index(src); a = math.radians(turn); M = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); o = np.array((*MID, 0)); V = (P - o) @ M.T + o if turn else P
        put("stoneA%d" % i, of(20 + j), stone, {"ob%d" % i: 1.}, V); put("stoneB%d" % i, of(30 + j), stone, {"up%d" % i: 1.}, V)
        t = [math.radians(q[3] + 45 + 90 * s) for s in range(4)]; away = np.array([(math.cos(x), math.sin(x), 0) for x in t]); D = C - (q[0], q[1], 0); d = D @ away.T; s = d.argmax(1); side = np.take_along_axis(d, s[:, None], 1)[:, 0]; across = np.take_along_axis(d, ((s + 1) % 4)[:, None], 1)[:, 0]; wide = (.105 if src not in ("fl", "fr") else .118) - .052 * (C[:, 2] - .6)
        facing = (Nf * away[s]).sum(1) > .35; face = of(20 + j, 30 + j) & (np.abs(across) < wide * .66) & (C[:, 2] > zc + .075) & (C[:, 2] < 1.25 + (.02 if src in ("fl", "fr") else -.035)) & facing & (side > wide * .72)
        push = np.zeros((n, 3)); np.add.at(push, F[face].ravel(), np.repeat(away[s[face]], 3, 0)); push /= np.maximum(np.linalg.norm(push, axis=1), 1e-9)[:, None]; L = P + push * .0045; L = (L - o) @ M.T + o if turn else L
        put("lit%d" % i, face, lit, {"lt%d" % i: 1.}, L, lid=lambda F_, m: (np.zeros((0, 3), int), []))
        h, wd = .165, .062; cs = [(ox + wd * math.cos(math.radians(co + 90 * s)), oy + wd * math.sin(math.radians(co + 90 * s)), zc - .002) for s in range(4)]; more.add((np.array(cs + [(ox, oy, zc - h)]), [np.array([[1, 0, 4], [2, 1, 4], [3, 2, 4], [0, 3, 4]])]), blue, bone="ob%d" % i)
        p = OB[(i + 4) % 9]; star.add(tube([(ox, oy, S["STAR_Z"]), (p[0], p[1], S["STAR_Z"])], .0105, 4), lines, bone="star")
        if turn:                                                                 # a copy stands on a copy of the socket
            own = of(*range(8)) & (np.abs(D @ away[0]) < .137) & (np.abs(D @ away[1]) < .137) & (C[:, 2] > .386); put("socket%d" % i, own, plat, {"sec%d" % (6 if ox < 0 else 0): 1.}, V - (0, 0, .008), lid=sockets)
    more.object(R.arm); star.object(R.arm); fill = K.Part("inside")
    for i in range(8):                                                           # a wedge of rock behind the shell of each piece
        a0, a1 = CUTS[i] + .7, CUTS[(i + 1) % 8] + (360 if i == 7 else 0) - .7; an = np.radians(np.linspace(a0, a1, 5)); far = .93 if i != 7 else .62; prof = [(0., .012), (far, .012), (far, .20), (far - .04, .325), (0., .365)]; V = [(MID[0] + q_ * math.cos(t) + .012 * math.cos(math.radians((a0 + a1) / 2)), MID[1] + q_ * math.sin(t) + .012 * math.sin(math.radians((a0 + a1) / 2)), h) for t in an for q_, h in prof]
        fs = [np.array([[u * 5 + e, (u + 1) * 5 + e, (u + 1) * 5 + e + 1, u * 5 + e + 1] for u in range(4) for e in range(1, 4)])]; fill.add((np.array(V), fs + [np.array([[0, 1, 2, 3, 4]]), np.array([[24, 23, 22, 21, 20]])]), rest, bone="sec%d" % i)
    fill.object(R.arm); return R
