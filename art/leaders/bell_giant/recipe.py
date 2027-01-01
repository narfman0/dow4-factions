"""The Last Toll from the model the owner chose: body, belly bell and flail bell come from it (onepiece.py, cut.py, weights.py -> $SRC), the chain, the bell's crown and what the
saw left open are made here. The model's own pictures stay its colours, a little lighter; pads and straps get a coat of the army's colour, worn off at the edges.
Point attributes z0 z1 z2 say how much of the three army colours a place takes (node ZONE, bake.py -> zone.png -> .paint)."""
import os, sys
import bpy
import numpy as np
from leader import K, Leader
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avatars"))
import parts as B
from kit import Nodes, frame, sstep, tube, unit
from skeleton import CH, CROWN, GRIP, LINKS
SRC = os.environ.get("SRC") or os.path.join(os.environ["LEADER_OUT"], "src")
CULL = False; COAT = (.250, .300, .195)                                          # linear; the Death Guard's green


def zone(N, sockets):
    n = N.node("ShaderNodeCombineColor"); n.name = "ZONE"
    for i, s in enumerate(sockets):
        if hasattr(s, "links"): N.link(s, n.inputs[i])
        else: n.inputs[i].default_value = s


def picture(nt, name, colour):
    im = bpy.data.images.get(name + ".png") or bpy.data.images.load(os.path.join(SRC, name + ".png")); im.colorspace_settings.name = "sRGB" if colour else "Non-Color"; n = nt.nodes.new("ShaderNodeTexImage"); n.image = im; return n.outputs["Color"]


def surface(name, bell=False):
    m, nt, b = K._new(name); N = Nodes(nt); P = N.rest(); at = N.attr; g = N.node("ShaderNodeGamma"); N.link(picture(nt, "base", True), g.inputs[0]); g.inputs[1].default_value = .80
    c = N.mix(1.0, g.outputs[0], (1.16, 1.16, 1.14) if not bell else (1.42, 1.72, 1.52), "MULTIPLY"); sep = N.node("ShaderNodeSeparateColor"); N.link(picture(nt, "orm", False), sep.inputs[0]); rough = sep.outputs[1]
    if bell:                                                                     # its back was grown to the wall and has the wall's colour
        f = N.noise(P, 14.0, 5.0, .65); c = N.mix(at("back"), c, N.mix(B._mask(N, f, .42, .62), (.085, .150, .115), (.140, .070, .028))); N.link(N.mix(at("back"), rough, (.6, .6, .6)), b.inputs["Roughness"]); K._set(b, metal=.45); zone(N, (0., 0., .20))
    else:
        chip = N.ramp(N.math("ADD", N.noise(P, 22.0, 6.0, .72), N.math("MULTIPLY", N.noise(P, 90.0, 3.0), .12)), [(.46, (0, 0, 0)), (.58, (1, 1, 1))]); k = N.math("MULTIPLY", at("pad"), N.math("SUBTRACT", .72, N.math("MULTIPLY", chip, .5)))
        lum = N.node("ShaderNodeRGBToBW"); N.link(c, lum.inputs[0]); c = N.mix(k, c, N.mix(1.0, COAT, N.ramp(lum.outputs[0], [(.0, (.12, .12, .12)), (.14, (1, 1, 1)), (.45, (1.7, 1.7, 1.7))]), "MULTIPLY"))
        c = N.mix(N.math("MULTIPLY", at("wet"), .8), c, N.mix(1.0, c, (2.1, 1.05, 1.0), "MULTIPLY")); rough = N.math("SUBTRACT", rough, N.math("MULTIPLY", at("wet"), .30), True)      # raw flesh has to read from 105 m
        c = N.mix(at("patch"), c, N.mix(N.noise(P, 18.0, 4.0), (.050, .012, .010), (.120, .035, .025))); N.link(rough, b.inputs["Roughness"]); K._set(b, metal=0.0); zone(N, (at("z0"), at("z1"), 0.))
    n = N.node("ShaderNodeNormalMap"); n.uv_map = "UVMap"; N.link(picture(nt, "normal", False), n.inputs["Color"]); n.inputs["Strength"].default_value = 1.0; N.link(n.outputs[0], b.inputs["Normal"]); N.link(c, b.inputs["Base Color"]); return m


def rust():
    m, nt, b = K._new("rust"); N = Nodes(nt); P = N.rest(); r = B._mask(N, N.noise(P, 14.0, 6.0, .72), .36, .60); f = N.noise(P, 70.0, 4.0, .7); c = N.mix(r, (.045, .034, .029), N.mix(f, (.080, .030, .014), (.165, .066, .028)))
    N.link(N.edges(c, .5, 1.8), b.inputs["Base Color"]); N.link(N.math("SUBTRACT", .70, N.math("MULTIPLY", r, .55)), b.inputs["Metallic"]); K._set(b, rough=.62); N.link(N.bump(f, .5, .010), b.inputs["Normal"]); return m


def close(F, n):
    """faces that close every hole with a fan round its middle -> (new faces, for each new vertex the rim it stands in)"""
    d = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); key = d[:, 0].astype(np.int64) * n + d[:, 1]; rim = d[~np.isin(d[:, 1].astype(np.int64) * n + d[:, 0], key)]; way = {}
    for p, q in rim.tolist(): way.setdefault(p, []).append(q)
    new, mid = [], []
    while way:
        p = next(iter(way)); loop = [p]
        while p in way:
            q = way[p].pop()
            if not way[p]: del way[p]
            p = q
            if p == loop[0]: break
            loop.append(p)
        if len(loop) > 2: c = n + len(mid); mid.append(loop); new += [(loop[(i + 1) % len(loop)], loop[i], c) for i in range(len(loop))]
    return np.array(new, int).reshape(-1, 3), mid


def piece(name, V, F, uv, mat, W, attrs, arm):
    """a part of the model as an object: its own UVs, weights {bone: values}; holes the saw left are closed, the faces there have patch = 1"""
    ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0]); ok[ok] = np.isin(np.arange(ok.sum()), np.unique(np.sort(F[ok], 1), axis=0, return_index=True)[1]); print("PART", name, (~ok).sum(), "folded or double faces dropped"); F, uv = F[ok], uv[ok]      # welding leaves such, and they stall the thinning
    used, f = np.unique(F, return_inverse=True); f = f.reshape(-1, 3); more, mid = close(f, len(used)); add = lambda x: np.concatenate([x[used], [x[used][l].mean(0) for l in mid]]) if mid else x[used]
    V = add(V); f = np.concatenate([f, more]); uv = np.concatenate([uv, np.zeros((len(more), 3, 2))]); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", uv.astype(np.float32).ravel())
    for k, x in attrs.items():
        x = add(np.asarray(x, float))
        if k == "patch": x[len(used):] = 1; x[np.unique(more[more < len(used)])] = 1
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", x.astype(np.float32))
    me.validate(); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for b, w in W.items():
        q = np.round(add(np.broadcast_to(np.asarray(w, float), len(P_ALL))) * 64).astype(int)
        if q.max() == 0: continue
        g = o.vertex_groups.new(name=b)
        for l in np.unique(q[q > 0]): g.add(np.nonzero(q == l)[0].tolist(), l / 64, "REPLACE")
    print("PART", name, len(mid), "holes closed, the largest rims", sorted(map(len, mid))[-3:])
    me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", V.astype(np.float32).ravel()); me.shade_smooth(); o.parent = arm; md = o.modifiers.new("Armature", "ARMATURE"); md.object = arm; return o


def link(p, q, turn, wire=.0135, wide=.030, n=26):
    """one link of a chain between two joints"""
    p, q = np.array(p), np.array(q); L = np.linalg.norm(q - p) / 2 + wire * 1.05; a = np.linspace(0, 2 * np.pi, n, endpoint=False); s = np.stack([wide * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .75, 0 * a, L * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .75], 1); M = frame((p + q) / 2, q - p, (1, 0, 0)); c, d = np.cos(turn), np.sin(turn)
    ring = s @ np.array([[c, d, 0], [-d, c, 0], [0, 0, 1]]) @ M[:3, :3].T + M[:3, 3]; G = []
    for i in range(n):
        t = unit(ring[(i + 1) % n] - ring[i - 1]); u = unit(np.cross(t, M[:3, :3] @ np.array([-d, c, 0]))); v = np.cross(t, u); b = np.linspace(0, 2 * np.pi, 10, endpoint=False); G.append(ring[i] + wire * (np.cos(b)[:, None] * u + np.sin(b)[:, None] * v))
    return np.concatenate(G), K.grid_quads(n, 10, closed_u=True, closed_v=True)


def build(fast):
    global P_ALL
    R = Leader("bell_giant"); z = np.load(SRC + "/mesh.npz"); part = np.load(SRC + "/parts.npy"); wz = np.load(SRC + "/weights.npz"); w = z["weld"]; n = w.max() + 1; P = np.zeros((n, 3)); P[w] = z["v"]; F = w[z["f"]]; uv, col = z["uv"], z["col"]; P_ALL = P; x, y, zz = P.T
    c = np.zeros((n, 3)); k = np.zeros(n)
    for i in range(3): np.add.at(c, F[:, i], col); np.add.at(k, F[:, i], 1)
    c /= np.maximum(k, 1)[:, None]; e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); dg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)
    def soft(a, r):
        for _ in range(r): a = (np.bincount(e[:, 0], a[e[:, 1]], n) + np.bincount(e[:, 1], a[e[:, 0]], n)) / dg
        return a
    cs = np.stack([soft(q, 6) for q in c.T], 1); r, g, b = cs.T; mx = cs.max(1); sat = (mx - cs.min(1)) / np.maximum(mx, .02); X = np.abs(x)
    red = sstep(.05, .11, r - g); green = sstep(-.02, .02, g - r) * sstep(.38, .55, sat); moss = np.maximum(green, sstep(.52, .66, sat))
    # pads and straps: brown and dark at the places where he wears them
    where = np.maximum.reduce([sstep(.42, .47, X) * sstep(1.33, 1.38, zz) * sstep(1.68, 1.62, zz) * sstep(.30, .22, y), sstep(.60, .64, X) * sstep(1.14, 1.18, zz) * sstep(1.40, 1.36, zz), sstep(.60, .56, zz) * sstep(.30, .34, zz) * sstep(.10, .02, y) * sstep(.2, .24, X)])
    brown = sstep(1.06, 1.16, r / np.maximum(g, .01)) * sstep(.46, .36, mx) * sstep(.25, .33, sat); pad = np.clip(soft(np.clip(where * brown * (1 - green), 0, 1), 5) * 1.35, 0, 1)
    flesh = np.clip((1 - moss) * (1 - red) * (1 - pad) * sstep(.10, .22, mx), 0, 1); belly = sstep(-.1, -.25, y) * sstep(.45, .35, X) * sstep(.65, .8, zz) * sstep(1.45, 1.3, zz); up = sstep(1.62, 1.72, zz)
    flesh *= 1 - np.maximum(sstep(.2, .16, X) * sstep(-.1, -.2, y) * sstep(1.55, 1.45, zz) * sstep(.5, .6, zz), sstep(.12, .08, X) * sstep(1.5, 1.6, zz) * sstep(-.1, -.2, y)); z0 = soft(flesh, 4) * (.36 - .18 * belly) * (1 - .6 * up)
    wet = soft(np.clip(red * sstep(.20, .15, X) * sstep(-.06, -.12, y) * sstep(1.52, 1.44, zz) * sstep(.55, .62, zz), 0, 1), 3)
    W = {str(b_): wz["w"][:, i] for i, b_ in enumerate(wz["names"])}; body, bell = surface("giant"), surface("bronze_t", True); of = lambda k: part == k
    arm_, trunk = sum(W[b_ + s] for b_ in ("uarm", "farm") for s in "RL"), W["chest"] + W["spine"] + W["pelvis"] + W["gutL"] + W["gutR"]; thread = (np.minimum(arm_, trunk) > .10) & (zz < 1.42) & (X > .34) & wz["thin"]      # moss that hangs from arm to flank tears when the arm goes up: cut through
    print("PART threads cut", (thread[F].any(1) & of(0)).sum(), "faces"); part = np.where(thread[F].any(1) & (part == 0), -1, part); at_ = np.nonzero(part == 0)[0]; lab = np.arange(n); f_ = F[at_]
    while 1:                                                                     # crumbs the cut left hanging in the air go
        l2 = lab.copy(); np.minimum.at(l2, f_.ravel(), np.repeat(lab[f_].min(1), 3)); l2 = l2[l2]
        if (l2 == lab).all(): break
        lab = l2
    s_ = lab[f_[:, 0]]; part[at_[np.bincount(s_, minlength=n)[s_] < 5000]] = -1; print("PART shells of the body", len(np.unique(s_))); of = lambda k: part == k
    piece("body", P, F[of(0)], uv[of(0)], body, W, dict(pad=pad, z0=z0, z1=pad * .85, wet=wet, patch=np.zeros(n)), R.arm)
    back = np.clip(np.maximum(sstep(-.27, -.21, y), sstep(.01, .05, r - g) * sstep(-.33, -.29, y)) * (zz < 1.13), 0, 1); piece("bell_belly", P, F[of(1)], uv[of(1)], bell, {"bbell": 1.}, dict(back=back), R.arm)
    piece("bell_flail", P, F[of(3)], uv[of(3)], bell, {"fbell": 1.}, dict(back=np.zeros(n)), R.arm); piece("knob_belly", P, F[of(2)], uv[of(2)], bell, {"bclap": 1.}, dict(back=np.zeros(n)), R.arm); piece("knob_flail", P, F[of(4)], uv[of(4)], bell, {"fclap": 1.}, dict(back=np.zeros(n)), R.arm)
    # own iron: links, the crown of the flail's bell, rods of the clappers, the ring in the fist where a chain begins
    iron = rust(); bronze = B.bronze("bronze"); p = K.Part("chain")
    for ch in "ab":
        for i in range(LINKS[ch]): p.add(link(CH[ch][i], CH[ch][i + 1], (i % 2) * np.pi / 2 + (.3 if ch == "b" else 0)), iron, bone="%s%d" % (ch, i))
        p.add(K.hoop(GRIP[ch], (1, 0, 0), .030, .0125, 18, 8), iron, bone="handR")
    p.object(R.arm); a, t = np.array(CROWN), np.array(R.J["fbell"][1]); ax = unit(t - a); p = K.Part("crown"); o = a + ax * .012; p.add(K.hoop(o, np.cross(ax, (1, 0, 0)), .040, .0155, 22, 9), iron, bone="fbell"); q = K.lathe([(.001, .030), (.030, .026), (.048, .008), (.060, -.012), (.058, -.03)], 24, caps=True); p.add(q, bronze, bone="fbell", M=frame(a + ax * .064, -ax, (1, 0, 0))); p.object(R.arm)
    p = K.Part("rods"); h, t = (np.array(v, float) for v in R.J["bclap"]); p.add(tube([h, h + (t - h) * .9], .012, 8), iron, bone="bclap"); h, t = (np.array(v, float) for v in R.J["fclap"]); p.add(tube([h, h + (t - h) * .85], .012, 8), iron, bone="fclap"); p.object(R.arm)
    return R
