"""The Altar of the Four from the model the owner chose (onepiece.py, cut.py -> $SRC): every piece an object of its own, the cuts closed with dark stone. The streams on the stairs are put out
(attribute cool) and come back as skins of their own, which the meter brings up out of the steps: red, blue, green, violet. Made here: the fire in the crown, the four pillars of light,
the rock inside. Army colours (node ZONE): z0 the banners, z2 the gold; the gods' colours stay."""
import math, os, sys
import bpy
import numpy as np
from leader import K, Leader
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avatars"))
from kit import Nodes, sstep, tube
from onepiece_bl import picture, smooth, zone
S = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "skeleton.py")).read(), S)
SRC = os.environ.get("SRC") or os.path.join(os.environ["LEADER_OUT"], "src"); CULL = False
#            dark edge, the colour, its white-hot heart
LIGHT = {"r": ((.16, .004, .001), (1., .060, .008), (1., .46, .10)), "b": ((.002, .018, .16), (.010, .22, 1.), (.38, .82, 1.)), "g": ((.010, .09, .002), (.13, .95, .010), (.72, 1., .22)), "v": ((.10, .002, .10), (.95, .020, .80), (1., .45, .95))}


def stone():
    m, nt, b = K._new("altar"); N = Nodes(nt); at = N.attr; g = N.node("ShaderNodeGamma"); N.link(picture(nt, SRC, "base", True), g.inputs[0]); g.inputs[1].default_value = .65; c = N.mix(1.0, g.outputs[0], (1.60, 1.56, 1.52), "MULTIPLY")
    c = N.mix(N.math("MULTIPLY", at("z2"), .7), c, N.mix(1.0, c, (1.40, 1.22, .90), "MULTIPLY")); c = N.mix(N.math("MULTIPLY", at("z0"), .7), c, N.mix(1.0, c, (1.9, 1.3, 1.3), "MULTIPLY"))
    lum = N.node("ShaderNodeRGBToBW"); N.link(c, lum.inputs[0]); c = N.mix(at("cool"), c, N.ramp(lum.outputs[0], [(.02, (.016, .015, .016)), (.6, (.10, .095, .10))])); c = N.mix(at("patch"), c, N.mix(N.noise(N.rest(), 14., 5., .6), (.030, .027, .026), (.20, .18, .17)))      # the cuts show dark stone
    sep = N.node("ShaderNodeSeparateColor"); N.link(picture(nt, SRC, "orm", False), sep.inputs[0]); N.link(c, b.inputs["Base Color"]); N.link(N.mix(at("patch"), sep.outputs[1], (.85, .85, .85)), b.inputs["Roughness"]); N.link(N.math("MULTIPLY", sep.outputs[2], .6), b.inputs["Metallic"])
    N.link(c, b.inputs["Emission Color"]); N.link(N.math("MULTIPLY", at("hot"), 1.8), b.inputs["Emission Strength"]); off = N.math("SUBTRACT", 1.0, N.math("MAXIMUM", at("patch"), at("hot"))); zone(N, (N.math("MULTIPLY", at("z0"), off), 0., N.math("MULTIPLY", at("z2"), off)))
    n = N.node("ShaderNodeNormalMap"); n.uv_map = "UVMap"; N.link(picture(nt, SRC, "normal", False), n.inputs["Color"]); N.link(n.outputs[0], b.inputs["Normal"]); return m


def light(name, tones, strength, uv=True):
    """a god's stream: the pattern of the model's picture, in one colour; without uv a plain glow, brighter upwards"""
    m, nt, b = K._new(name); N = Nodes(nt); k = N.attr("lum") if uv else N.attr("up"); c = N.ramp(k, [(.0, tones[0]), (.42, tones[1]), (1., tones[2])]); N.link(N.mix(1.0, c, (.35, .35, .35), "MULTIPLY"), b.inputs["Base Color"]); N.link(c, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = strength; K._set(b, rough=.6); zone(N, (0., 0., 0.)); return m


def rock():
    m, nt, b = K._new("inside"); N = Nodes(nt); N.link(N.mix(N.noise(N.rest(), 9., 5., .6), (.018, .016, .016), (.090, .080, .075)), b.inputs["Base Color"]); K._set(b, rough=.9); zone(N, (0., 0., 0.)); return m


def close(V, F, out):
    """closes every hole with broken stone: a fan round its middle in three rings, rough, and sunk under the skin (out = its normals), so that it never shows through the steps -> new places, new faces"""
    n = len(V); d = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); key = d[:, 0].astype(np.int64) * n + d[:, 1]; rim = d[~np.isin(d[:, 1].astype(np.int64) * n + d[:, 0], key)]; way, new, more = {}, [], []; n1 = n
    for p, q in rim.tolist(): way.setdefault(p, []).append(q)
    while way:
        p = next(iter(way)); loop = [p]
        while p in way:
            q = way[p].pop()
            if not way[p]: del way[p]
            p = q
            if p == loop[0]: break
            loop.append(p)
        m = len(loop)
        if m < 3: continue
        R = V[loop]; c = R.mean(0); big = m > 200
        if not big: more.append(c[None]); new.append(np.stack([np.roll(loop, -1), loop, np.full(m, n1)], 1)); n1 += 1; continue
        o = out[loop]; ring = np.array(loop); c = c - o.mean(0) * .05
        for t, deep, rough in ((.90, .050, .010), (.62, .060, .022), (.32, .030, .028)):
            X = c + (R - c) * t - o * deep; X = X + rough * np.stack([np.sin(X @ np.array(q) + k) for k, q in enumerate(((31., 17., 23.), (-19., 37., 13.), (41., -23., 29.)))], 1); nx = n1 + np.arange(m); more.append(X); n1 += m
            new += [np.stack([np.roll(ring, -1), ring, nx], 1), np.stack([np.roll(ring, -1), nx, np.roll(nx, -1)], 1)]; ring = nx
        more.append(c[None]); new.append(np.stack([np.roll(ring, -1), ring, np.full(m, n1)], 1)); n1 += 1
    return (np.concatenate(more), np.concatenate(new)) if more else (np.zeros((0, 3)), np.zeros((0, 3), int))


def piece(name, V, F, uv, mat, W, attrs, arm, shut=True):
    n_ = len(V); ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0]); ok[ok] = np.isin(np.arange(ok.sum()), np.unique(np.sort(F[ok], 1), axis=0, return_index=True)[1]); F, uv = F[ok], uv[ok]
    used, f = np.unique(F, return_inverse=True); f = f.reshape(-1, 3); mid, more = close(V[used], f, OUT[used]) if shut else (np.zeros((0, 3)), np.zeros((0, 3), int)); add = lambda x: np.concatenate([x[used], np.zeros(len(mid))]); n0 = len(f)
    V = np.concatenate([V[used], mid]); f = np.concatenate([f, more]); uv = np.concatenate([uv, np.zeros((len(more), 3, 2))]); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", uv.astype(np.float32).ravel())
    for k, x in {**attrs, "patch": np.zeros(n_)}.items():
        x = add(np.asarray(x, float))
        if k == "patch": x[len(used):] = 1
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", x.astype(np.float32))
    me.validate(); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for b, w in W.items(): o.vertex_groups.new(name=b).add(list(range(len(V))), w, "REPLACE")
    me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", V.astype(np.float32).ravel()); me.shade_smooth(); o.parent = arm; md = o.modifiers.new("Armature", "ARMATURE"); md.object = arm; print("PART", name, n0, "faces,", len(mid), "places of broken stone"); return o


def glow(name, tubes, mat, bone, arm):
    """tubes as one object, with attribute up = 0 at the foot .. 1 at the point"""
    V, F, up, n = [], [], [], 0
    for pts, r in tubes:
        v, fs = tube(pts, r, 7); V.append(v); F += [tuple(int(i) + n for i in q) for f in fs for q in np.asarray(f)]; z = v[:, 2]; up.append((z - z.min()) / np.ptp(z)); n += len(v)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in np.concatenate(V)], [], F); me.attributes.new("up", "FLOAT", "POINT").data.foreach_set("value", np.concatenate(up).astype(np.float32)); me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.concatenate(V).astype(np.float32).ravel())
    me.uv_layers.new(name="UVMap"); me.materials.append(mat); me.shade_smooth(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.vertex_groups.new(name=bone).add(list(range(n)), 1., "REPLACE"); o.parent = arm; o.modifiers.new("Armature", "ARMATURE").object = arm; return o


def build(fast):
    global OUT
    R = Leader("altar_of_four"); z = np.load(SRC + "/mesh.npz"); part, st = np.load(SRC + "/parts.npy"), np.load(SRC + "/streams.npy"); w = z["weld"]; n = w.max() + 1; P = np.zeros((n, 3)); P[w] = z["v"]; F = w[z["f"]]; uv, col = z["uv"], z["col"]; C = P[F].mean(1); J = R.J
    e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); k = np.maximum(np.bincount(F.ravel(), minlength=n), 1); at = lambda x: np.bincount(F.ravel(), np.repeat(np.asarray(x, float), 3), n) / k; r, g, b = (at(col[:, i]) for i in range(3)); mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b); sat = (mx - mn) / np.maximum(mx, .03)
    x, y, zz = P.T; fire = (np.hypot(x - S["MID"][0], y - S["MID"][1]) < .235) & (zz > 1.36) & (r > .60) & (r > 1.9 * b); cool = np.clip(smooth(at(st > 0), e, n, 3) * 1.6, 0, 1); cloth = sstep(1.9, 2.6, r / np.maximum(g, .01)) * sstep(.13, .22, r) * sstep(.14, .10, g) * (zz > .18) * (1 - cool) * ~fire; gold = sstep(1.5, 2.0, r / np.maximum(b, .01)) * sstep(2.3, 1.9, r / np.maximum(g, .01)) * sstep(.20, .34, mx) * sstep(.30, .42, sat) * (1 - cool) * ~fire
    A = dict(cool=cool, z0=smooth(cloth, e, n, 2), z2=smooth(gold, e, n, 1), hot=smooth(fire * 1., e, n, 2)); mat = stone()
    N = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); vn = np.stack([np.bincount(F.ravel(), np.repeat(N[:, i], 3), n) for i in range(3)], 1); vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-15)[:, None]; vn = np.stack([smooth(vn[:, i], e, n, 6) for i in range(3)], 1); OUT = vn
    for i, name in enumerate(S["PIECES"]): piece(name, P, F[part == i], uv[part == i], mat, {name: 1.}, A, R.arm, name != "base")
    # ---- the streams: what was lit, a little before the steps, each in four lengths from the top down; in the steps' fold they stay together
    lum = smooth(np.clip(mx * .75 + mn * .5, 0, 1), e, n, 1)
    out = P - (*S["MID"], 0); out[:, 2] = 0; out /= np.maximum(np.linalg.norm(out, axis=1), 1e-9)[:, None]; Q = P + vn * .012 + (0, 0, .008) + out * .002
    for i, god in enumerate(S["GODS"]):                                     # ("star" in a name: bake.py gives it more triangles)
        m = light("stream_" + god, LIGHT[god], 2.2); beam = light("beam_" + god, (LIGHT[god][1], LIGHT[god][1], LIGHT[god][2]), 2.6, False); t = C[:, 2]; top = [.9, .56, .40, .25, -1]
        for j in range(4): f = (st == i + 1) & (t <= top[j]) & (t > top[j + 1]); piece("starlight_%s%d" % (god, j), Q, F[f], uv[f], m, {"s%s%d" % (god, j): 1.}, {"lum": lum}, R.arm, False)
        q = np.array(J["bm" + god][0]); s = np.linspace(0, 1, 9); ways = []
        for a in (0, 2.1, 4.2): ways.append((np.stack([q[0] + .016 * np.cos(a + 7 * s), q[1] + .016 * np.sin(a + 7 * s), q[2] + S["BEAM"] * (.84 + .16 * (a == 0)) * s], 1), .017 * (1 - s ** 3) + .002))
        glow("beam_" + god, ways, beam, "bm" + god, R.arm)
    # ---- the fire: tongues under the crown and above it
    rng = np.random.default_rng(4); hot = light("flame", ((1., .12, .008), (1., .26, .018), (1., .62, .16)), 2.2, False); mx_, my_ = S["MID"]; s = np.linspace(0, 1, 10)
    def tongue(x0, y0, z0, h, rad, turn): a = rng.uniform(0, 6.3); way = .30 * h * s ** 1.4; return np.stack([x0 + way * .5 * np.cos(a + turn * s * 4), y0 + way * .5 * np.sin(a + turn * s * 4), z0 + h * s], 1), rad * np.sin(np.pi * np.clip(s * .86 + .14, 0, 1)) ** .8 + .002
    glow("fire", [tongue(mx_ + .05 * math.cos(a), my_ + .05 * math.sin(a), 1.235, h, .034, 1) for a, h in ((0, .20), (2.1, .17), (4.2, .23))] + [tongue(mx_, my_, 1.235, .30, .040, -1)], hot, "fire", R.arm)
    glow("blaze", [tongue(mx_ + q * math.cos(a), my_ + q * math.sin(a), 1.60, h, .045, t) for a, q, h, t in ((0, 0, .40, 1), (.5, .09, .30, -1), (1.8, .10, .33, 1), (3.0, .09, .27, -1), (4.2, .10, .31, 1), (5.3, .09, .25, -1))], hot, "blaze", R.arm)
    p = K.Part("inside"); rk = rock(); import kit as kk; [p.add(K.superbox(size, kk.move(c) @ kk.rotz(a), .3, 16), rk, bone="core") for size, c, a in (((2.02, 1.72, .09), (mx_, my_, .05), 0), ((1.72, 2.02, .09), (mx_, my_, .05), 0), ((.80, .80, .62), (mx_, my_, .40), 0), ((.50, .46, .20), (mx_ + .05, my_, .74), 20), ((.26, .22, .22), (mx_ - .22, my_ + .18, .74), 50), ((.20, .26, .18), (mx_ + .20, my_ - .22, .73), 75))]; p.object(R.arm); return R
