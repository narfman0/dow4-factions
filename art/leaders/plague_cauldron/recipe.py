"""The Rotting Belfry from the model the owner chose, taken apart (onepiece.py, cut.py -> $SRC): the vat in eight wedges, slime, five streams, four ribs sawn at their collars, clasp, three bells, chains.
Made here: the vat's inner wall and floor (the model is filled to the brim, the meter starts low), bubbles, green fires in the bowls, the slime that runs out at the end.
Army colours (node ZONE): z0 banners, collars, bells and the vat's upper band, z2 pipes and the bell's rims; the collars and the band get a coat of the army's colour, as the avatar's pads do."""
import importlib.util, math, os, sys
import bmesh
import numpy as np
from leader import K, Leader
H = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("SRC", os.path.join(os.environ["LEADER_OUT"], "src")); sys.path.insert(0, os.path.join(H, "..", "bell_giant"))
sp = importlib.util.spec_from_file_location("bell_giant", os.path.join(H, "..", "bell_giant", "recipe.py")); T = importlib.util.module_from_spec(sp); sys.modules.pop("skeleton", None); sp.loader.exec_module(T); piece, picture, zone, fan = T.piece, T.picture, T.zone, T.close
from kit import Nodes, lumps, sstep, tube
S = {}; exec(open(os.path.join(H, "skeleton.py")).read(), S); MID, CUTS, PIPES, FIRE, BUB, AX, LEVEL = (S[k] for k in ("MID", "CUTS", "PIPES", "FIRE", "BUB", "AX", "LEVEL")); SRC = os.environ["SRC"]; CULL = False
COAT = (.235, .285, .185); SLIME = ((.016, .062, .004), (.115, .300, .008), (.46, .78, .07))      # the Death Guard's green; slime: deep, body, light


def surface(name, cap, tone=(1., 1., 1.), coat=.85, metal=.5):
    """the model's own picture, lighter; its slime glows; cap = what the sawn places show"""
    m, nt, b = K._new(name); N = Nodes(nt); at = N.attr; g = N.node("ShaderNodeGamma"); N.link(picture(nt, "base", True), g.inputs[0]); g.inputs[1].default_value = .78; c = N.mix(1.0, g.outputs[0], tuple(1.34 * t for t in tone), "MULTIPLY"); q = N.node("ShaderNodeSeparateColor"); N.link(c, q.inputs[0]); r, gr, bl = q.outputs
    wet = N.math("MULTIPLY", N.ramp(N.math("SUBTRACT", gr, N.math("MAXIMUM", N.math("MULTIPLY", r, 1.12), N.math("MULTIPLY", bl, 2.2))), [(.02, (0, 0, 0)), (.10, (1, 1, 1))]), N.math("SUBTRACT", 1.0, at("patch")))
    lum = N.node("ShaderNodeRGBToBW"); N.link(c, lum.inputs[0]); chip = N.ramp(N.noise(N.rest(), 24.0, 6.0, .72), [(.44, (1, 1, 1)), (.60, (.35, .35, .35))]); k = N.math("MULTIPLY", N.math("MULTIPLY", at("z0"), coat), N.math("MULTIPLY", chip, N.math("SUBTRACT", 1.0, wet)))
    c = N.mix(k, c, N.mix(1.0, COAT, N.ramp(lum.outputs[0], [(.0, (.20, .20, .20)), (.12, (.88, .88, .88)), (.45, (1.35, 1.35, 1.35))]), "MULTIPLY")); zc = N.node("ShaderNodeSeparateXYZ"); N.link(N.rest(), zc.inputs[0]); c = N.mix(at("patch"), c, cap if name != "vat" else N.mix(N.math("GREATER_THAN", zc.outputs[2], .45), cap, (.050, .035, .022))); off = N.math("SUBTRACT", 1.0, N.math("MAXIMUM", wet, at("patch")))
    o = N.node("ShaderNodeSeparateColor"); N.link(picture(nt, "orm", False), o.inputs[0]); N.link(c, b.inputs["Base Color"]); N.link(N.mix(wet, o.outputs[1], (.22, .22, .22)), b.inputs["Roughness"]); N.link(N.math("MULTIPLY", o.outputs[2], metal), b.inputs["Metallic"])
    N.link(N.mix(wet, (0, 0, 0), c), b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .9; zone(N, (N.math("MULTIPLY", at("z0"), off), 0., N.math("MULTIPLY", at("z2"), off)))
    n = N.node("ShaderNodeNormalMap"); n.uv_map = "UVMap"; N.link(picture(nt, "normal", False), n.inputs["Color"]); N.link(n.outputs[0], b.inputs["Normal"]); return m


def slime(name, strength, own=False):
    """own = the model's picture carries the pattern, else noise does"""
    m, nt, b = K._new(name); N = Nodes(nt)
    if own: g = N.node("ShaderNodeSeparateColor"); N.link(picture(nt, "base", True), g.inputs[0]); f = N.math("ADD", N.math("MULTIPLY", g.outputs[1], 1.1), N.math("MULTIPLY", N.attr("patch"), .35)); n = N.node("ShaderNodeNormalMap"); n.uv_map = "UVMap"; N.link(picture(nt, "normal", False), n.inputs["Color"]); N.link(n.outputs[0], b.inputs["Normal"])
    else: f = N.ramp(N.noise(N.rest(), 7.0, 4.0, .6), [(.30, (.12, .12, .12)), (.70, (.75, .75, .75))])
    c = N.ramp(f, [(.05, SLIME[0]), (.40, SLIME[1]), (.85, SLIME[2])]); N.link(c, b.inputs["Base Color"]); N.link(c, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = strength; K._set(b, rough=.30 if strength > .3 else .55); zone(N, (0., 0., 0.)); return m


def wall():
    """inside of the vat: dark stone, slimy towards the floor"""
    m, nt, b = K._new("inside"); N = Nodes(nt); P = N.rest(); z = N.node("ShaderNodeSeparateXYZ"); N.link(P, z.inputs[0]); c = N.mix(N.noise(P, 9.0, 5.0, .6), (.018, .020, .012), (.095, .095, .062)); k = N.math("MULTIPLY", N.ramp(z.outputs[2], [(.10, (1, 1, 1)), (.52, (.15, .15, .15))]), N.ramp(N.noise(P, 16.0, 4.0, .65), [(.42, (0, 0, 0)), (.58, (1, 1, 1))]))
    N.link(N.mix(k, c, (.060, .17, .012)), b.inputs["Base Color"]); K._set(b, rough=.55); zone(N, (0., 0., 0.)); return m


def fire():
    m, nt, b = K._new("fire"); N = Nodes(nt); z = N.node("ShaderNodeSeparateXYZ"); N.link(N.rest(), z.inputs[0]); c = N.ramp(N.math("DIVIDE", N.math("SUBTRACT", z.outputs[2], .58), .28), [(.0, (.50, .95, .14)), (.30, (.17, .62, .025)), (.85, (.02, .20, .008))]); N.link(c, b.inputs["Base Color"]); N.link(c, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 2.0; zone(N, (0., 0., 0.)); return m


def small(F_, m):
    """of a wedge's holes only the small ones get a lid (pipe mouths, pools, bowls); the long rims of the cuts stay open, the wall behind closes them"""
    f, mid = fan(F_, m); at = [HERE_[l].mean(0) for l in mid]; keep = [i for i, l in enumerate(mid) if np.ptp(HERE_[l], 0).max() < .05 or (np.ptp(HERE_[l], 0).max() < .24 and (at[i][2] > .55 or min(math.hypot(at[i][0] - p[0], at[i][1] - p[1]) for p in PIPES) < .09))]; new = []
    for j, i in enumerate(keep): q = f[f[:, 2] == m + i].copy(); q[:, 2] = m + j; new.append(q)
    return (np.concatenate(new) if new else np.zeros((0, 3), int)), [mid[i] for i in keep]


def split(o):
    """edges with more than two faces are parted here: export_game.py parts them too, but then closes the slit, and where it runs into a cut the wedge's whole open side gets a lid"""
    bm = bmesh.new(); bm.from_mesh(o.data); nm = [e for e in bm.edges if not e.is_manifold and not e.is_boundary]; bmesh.ops.split_edges(bm, edges=nm); bm.to_mesh(o.data); bm.free(); print("PART", o.name, len(nm), "edges with more than two faces parted")


def build(fast):
    R = Leader("plague_cauldron"); z = np.load(SRC + "/mesh.npz"); part = np.load(SRC + "/parts.npy"); P = np.load(SRC + "/places.npy"); w = z["weld"]; n = len(P); F = w[z["f"]]; uv, col = z["uv"], z["col"]; T.P_ALL = P; g_ = np.random.default_rng(4)
    c, k = np.zeros((n, 3)), np.zeros(n); [np.add.at(c, F[:, i], col) for i in range(3)]; [np.add.at(k, F[:, i], 1) for i in range(3)]; c /= np.maximum(k, 1)[:, None]; e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); dg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)
    def soft(a, r):
        for _ in range(r): a = (np.bincount(e[:, 0], a[e[:, 1]], n) + np.bincount(e[:, 1], a[e[:, 0]], n)) / dg
        return a
    own = np.full(n, -1); own[F.ravel()] = np.repeat(part, 3); cs = np.stack([soft(q, 4) for q in c.T], 1); r, g, b = cs.T; x, y, zz = P.T; mx = cs.max(1); rr = np.hypot(x - MID[0], y - MID[1]); teal = sstep(.55, .80, b / np.maximum(r, .01)) * sstep(.95, 1.08, g / np.maximum(r, .01))
    banner = np.maximum.reduce([sstep(.105, .09, np.abs(x - p[0])) * sstep(-1.02, -1.04, y) * sstep(.20, .22, zz) * sstep(.52, .50, zz) for p in FIRE]) * sstep(1.5, 1.9, r / np.maximum(g, .01)); rib = (own >= 20) & (own < 28)
    Nf = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); Nf /= np.maximum(np.linalg.norm(Nf, axis=1), 1e-15)[:, None]; nv = np.zeros((n, 3)); [np.add.at(nv, F[:, i], Nf) for i in range(3)]; nv /= np.maximum(np.linalg.norm(nv, axis=1), 1e-9)[:, None]
    band = sstep(.455, .475, zz) * sstep(.715, .700, zz) * sstep(.59, .61, rr) * sstep(.82, .79, rr) * (own < 8) * sstep(2.6, 2.0, r / np.maximum(b, .01)); pipe = np.maximum.reduce([sstep(.16, .13, np.hypot(x - p[0] * .94, y - (MID[1] + (p[1] - MID[1]) * .94))) for p in PIPES]) * sstep(.28, .30, zz) * sstep(.47, .45, zz) * sstep(1.25, 1.5, r / np.maximum(g, .01)) * (own < 8)
    bell = own == 30; lip = bell * np.maximum(sstep(1.30, 1.28, zz) * sstep(1.255, 1.27, zz), sstep(1.20, 1.18, zz) * sstep(1.15, 1.16, zz)); z0 = np.clip(soft(banner, 1) + soft(rib * teal, 3) * 1.25 + .85 * bell * (1 - lip) * sstep(1.15, 1.17, zz) + soft(band, 2) + .8 * ((own == 32) | (own == 33)) * teal, 0, 1); z2 = np.clip(.8 * lip + .7 * soft(pipe, 2) + .7 * (own == 28) * (1 - teal), 0, 1)
    A_ = dict(z0=z0, z2=z2, patch=np.zeros(n)); print("PART army colours: places with z0", (z0 > .4).sum(), "z2", (z2 > .4).sum())
    def put(name, faces, mat, bone, lid=fan, attrs=A_, V=None):
        global HERE_
        Q = P if V is None else V
        fs = F[faces]; ok = (fs[:, 0] != fs[:, 1]) & (fs[:, 1] != fs[:, 2]) & (fs[:, 2] != fs[:, 0]); HERE_ = Q[np.unique(fs[ok])]; T.close = lid; o = piece(name, Q, fs, uv[faces], mat, {bone: 1.}, attrs, R.arm); T.close = fan; return o
    of = lambda *q: np.isin(part, q); under = (Nf[:, 2] < -.9) & (P[F].mean(1)[:, 2] < .012)      # its sole is never seen
    vat, bone_, bronze, iron = surface("vat", SLIME[1], (1.08, 1.06, 1.03)), surface("bone", (.10, .045, .028), (.90, .86, .79)), surface("bronze_t", (.05, .05, .04), (1.05, 1.14, 1.05), .45), surface("iron_t", (.05, .04, .03), (1.3, 1.2, 1.1)); goo, stream, free_ = slime("goo", .60, True), slime("stream", .9, True), slime("goo2", .60)
    for i in range(8): split(put("sector%d" % i, of(i) & ~under, vat, "sec%d" % i, small))
    none = lambda F_, m: (np.zeros((0, 3), int), []); calm = np.zeros(n, bool); calm[F[of(8)].ravel()] = True; flat = zz.copy()
    for _ in range(40): flat = np.where(calm & (rr < .58), (np.bincount(e[:, 0], flat[e[:, 1]], n) + np.bincount(e[:, 1], flat[e[:, 0]], n)) / dg, flat)
    P[:, 2] = np.where(calm, flat, P[:, 2]); put("surface_star", of(8), goo, "slime", small, V=P - np.array((0, 0, LEVEL - S["LOW"])))      # its small bubbles would be thinned to splinters: the picture shows them, the big ones are made below. (bake.py gives a name with "star" more triangles)
    for i in range(5): put("stream%d" % i, of(10 + i), stream, "st%d" % i)
    for i in range(4): put("riblow%d" % i, of(20 + i), bone_, "lo%d" % i); put("ribup%d" % i, of(24 + i), bone_, "up%d" % i)
    put("crown", of(28), iron, "crown"); put("bell", of(30), bronze, "bell"); put("knob", of(31), iron, "clap")
    for i, s in enumerate("RL"): put("smallbell" + s, of(32 + i), bronze, "sb" + s); put("links" + s, of(34 + i), iron, "ch" + s)
    # ---- the vat's inside: the rim the slime left gives its outline
    q = np.zeros(n, bool); q[F[of(8)]] = True; e2 = np.zeros(n, bool); e2[F[of(*range(8))]] = True; q = np.nonzero(q & e2)[0]; an = np.degrees(np.arctan2(y[q] - MID[1], x[q] - MID[0])) % 360; grid = np.arange(0, 360, 4.); edge = np.array([np.median(rr[q][np.abs((an - a + 180) % 360 - 180) < 4]) for a in grid]); print("PART vat's inner radius", edge.min().round(3), edge.max().round(3))
    rad = lambda a: np.interp(np.asarray(a) % 360, np.r_[grid, 360], np.r_[edge, edge[:1]]); inside, fill = wall(), K.Part("inside")
    for i in range(8):
        a0, a1 = CUTS[i] + .25, CUTS[(i + 1) % 8] + (360 if i == 7 else 0) - .25; A = np.linspace(a0, a1, max(4, int((a1 - a0) / 6) + 1)); prof = [(None, .03), (None, .25), (None, .575), (.680, .585), (.690, .44), (.685, .25), (.670, .03)]; V = [(MID[0] + (rad(a) + .006 if q_ is None else q_) * math.cos(math.radians(a)), MID[1] + (rad(a) + .006 if q_ is None else q_) * math.sin(math.radians(a)), h) for a in A for q_, h in prof]; m = len(prof)
        fs = [np.array([[u * m + e_, (u + 1) * m + e_, (u + 1) * m + e_ + 1, u * m + e_ + 1][::-1] for u in range(len(A) - 1) for e_ in range(m - 1)]), np.array([list(range(m))]), np.array([[(len(A) - 1) * m + e_ for e_ in range(m)][::-1]])]; fill.add((np.array(V), fs), inside, bone="sec%d" % i)
    disc = lambda R_, h, rings=(1, .75, .5, .25, .02), m=64: (np.array([(MID[0] + R_(a) * t * math.cos(a), MID[1] + R_(a) * t * math.sin(a), h(t, a)) for t in rings for a in np.linspace(0, 2 * np.pi, m, endpoint=False)]), [K.grid_quads(len(rings), m, closed_v=True), np.arange(m)[None] + m * (len(rings) - 1)])
    fill.add(disc(lambda a: .66, lambda t, a: .05, (1, .4, .02), 40), inside, bone="mud"); fill.object(R.arm)
    more = K.Part("bubbles"); dome = lambda c_, r_: (lambda VF: (VF[0], VF[1]))(K.ball(c_, r_, 12, (1, 1, .85)))
    for i, (bx, by, br) in enumerate(BUB): more.add(dome((bx, by, S["LOW"] - br * .15), br), free_, bone="bub%d" % i)
    at0 = np.array(S["J"]["splash"][0]); small_ = lambda VF: (at0 + (np.asarray(VF[0]) - at0) * S["SPILL"], VF[1])
    for i in range(16):                                                          # what the bell throws up: a crown of slime round the place where it falls in
        a = i / 16 * 2 * math.pi + g_.uniform(-.12, .12); h = g_.uniform(.16, .34); o = np.array((math.cos(a), math.sin(a), 0)); p0 = np.array((AX, .11, .03)) + o * .36; more.add(small_(tube([p0, p0 + o * .05 + (0, 0, h * .6), p0 + o * .12 + (0, 0, h)], [.055, .035, .012], 7)), free_, bone="splash"); more.add(small_(K.ball(p0 + o * .17 + (0, 0, h * 1.2), g_.uniform(.016, .030), 8)), free_, bone="splash")
    more.object(R.arm)
    spilt = slime("spilt", .22); run = K.Part("spill"); far = lambda a: 1.40 + .12 * math.sin(3 * a + 1) + .09 * math.sin(7 * a) + .05 * math.sin(13 * a + 2); run.add(disc(lambda a: far(a) * S["SPILL"], lambda t, a: .018 + .004 * (1 - t ** 6), (1, .97, .9, .75, .5, .02), 72), spilt, bone="pud"); run.object(R.arm)
    burn, fl = fire(), K.Part("flames_star")
    for i, p in enumerate(FIRE):
        for j, (off, rad_, h) in enumerate(((.0, .040, .235), (.034, .024, .165), (.036, .026, .190), (.032, .022, .140), (.040, .018, .110))):
            ph = j * 2.2 + i; t = np.linspace(0, 1, 14); cen = np.stack([p[0] + off * math.cos(ph) * (1 - .5 * t) + .026 * np.sin(t * 7 + ph) * t, p[1] + off * math.sin(ph) * (1 - .5 * t) + .024 * np.cos(t * 6 + ph) * t, .590 + t * h], 1); fl.add(tube(cen, rad_ * np.maximum(np.sin(np.pi * (t * .72 + .28)) ** .9, .02), 9), burn, bone="fl%d" % i)
    fl.object(R.arm); return R
