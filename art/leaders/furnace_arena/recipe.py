"""The Furnace Arena from the model the owner chose (onepiece.py, cut.py, pictures.py -> $SRC): every piece an object of its own, the cuts closed and glowing inside. The fire is taken out of the
maw and the ring (attribute cool) and comes back as skins of its own, which the meter brings to the front: throat, stream, lava."""
import os, sys
import bpy
import numpy as np
from leader import K, Leader
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avatars"))
from kit import Nodes, sstep
S = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "skeleton.py")).read(), S)
SRC = os.environ.get("SRC") or os.path.join(os.environ["LEADER_OUT"], "src"); CULL = False


def surface(name, hot=False):
    m, nt, b = K._new(name); N = Nodes(nt); at = N.attr
    def tex(f, srgb): n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(os.path.join(SRC, f + ".png"), check_existing=True); n.image.colorspace_settings.name = "sRGB" if srgb else "Non-Color"; return n.outputs["Color"]
    base, sep = tex("base2", True), nt.nodes.new("ShaderNodeSeparateColor"); N.link(tex("orm", False), sep.inputs[0]); b.inputs["Metallic"].default_value = 0.
    if hot:                                                                # brighter than the model's own: crust dark red, cracks orange and yellow
        lum = N.node("ShaderNodeRGBToBW"); N.link(base, lum.inputs[0]); c = N.ramp(lum.outputs[0], [(.04, (.10, .006, .001)), (.11, (.42, .035, .003)), (.24, (1., .20, .012)), (.55, (1., .50, .07))]); N.link(N.mix(1.0, c, (.30, .30, .30), "MULTIPLY"), b.inputs["Base Color"]); N.link(N.mix(1.0, c, (.85, .85, .85), "MULTIPLY"), b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.; N.link(sep.outputs[1], b.inputs["Roughness"]); zone = (0., 0., 0.)
    else:
        P = N.rest(); ember = B_mask(N, N.noise(P, 16., 5., .7)); cool, patch = at("cool"), at("patch")
        c = N.mix(cool, base, N.mix(1.0, base, (.20, .13, .12), "MULTIPLY")); c = N.mix(patch, c, N.mix(ember, (.030, .024, .022), (.60, .11, .010))); N.link(c, b.inputs["Base Color"])
        e = N.mix(cool, tex("emit", True), N.mix(1.0, tex("emit", True), (.10, .03, .01), "MULTIPLY")); e = N.mix(patch, e, N.mix(ember, (0., 0., 0.), (.55, .09, .006))); N.link(e, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.; N.link(N.mix(patch, sep.outputs[1], (.8, .8, .8)), b.inputs["Roughness"])
        zone = tex("zone", False)
    n = nt.nodes.new("ShaderNodeNormalMap"); n.uv_map = "UVMap"; N.link(tex("normal", False), n.inputs["Color"]); N.link(n.outputs[0], b.inputs["Normal"]); z = nt.nodes.new("ShaderNodeCombineColor"); z.name = "ZONE"
    if not hot: q = nt.nodes.new("ShaderNodeSeparateColor"); N.link(N.mix(at("patch"), zone, (0., 0., 0.)), q.inputs[0]); [N.link(q.outputs[i], z.inputs[i]) for i in range(3)]
    return m
def B_mask(N, f): return N.ramp(f, [(.46, (0, 0, 0)), (.64, (1, 1, 1))])


def close(F, n):
    """faces that close every hole with a fan round its middle"""
    d = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); key = d[:, 0].astype(np.int64) * n + d[:, 1]; rim = d[~np.isin(d[:, 1].astype(np.int64) * n + d[:, 0], key)]; way, new, mid = {}, [], []
    for p, q in rim.tolist(): way.setdefault(p, []).append(q)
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


def piece(name, V, F, uv, mat, W, attrs, arm, shut=True):
    ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0]); ok[ok] = np.isin(np.arange(ok.sum()), np.unique(np.sort(F[ok], 1), axis=0, return_index=True)[1]); F, uv = F[ok], uv[ok]
    used, f = np.unique(F, return_inverse=True); f = f.reshape(-1, 3); more, mid = close(f, len(used)) if shut else (np.zeros((0, 3), int), []); add = lambda x: np.concatenate([x[used], [x[used][l].mean(0) for l in mid]]) if mid else x[used]; n0 = len(f)
    V = add(V); f = np.concatenate([f, more]); uv = np.concatenate([uv, np.zeros((len(more), 3, 2))]); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", uv.astype(np.float32).ravel())
    for k, x in {**attrs, "patch": np.zeros(len(P_ALL))}.items():
        x = add(np.asarray(x, float))
        if k == "patch": x[len(used):] = 1
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", x.astype(np.float32))
    me.validate(); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for b, w in W.items():
        q = np.round(add(np.broadcast_to(np.asarray(w, float), len(P_ALL))) * 64).astype(int); g = o.vertex_groups.new(name=b); [g.add(np.nonzero(q == l)[0].tolist(), l / 64, "REPLACE") for l in np.unique(q[q > 0])]
    me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", V.astype(np.float32).ravel()); me.shade_smooth(); o.parent = arm; md = o.modifiers.new("Armature", "ARMATURE"); md.object = arm; print("PART", name, n0, "faces,", len(mid), "holes closed"); return o


def build(fast):
    global P_ALL
    R = Leader("furnace_arena"); z = np.load(SRC + "/mesh.npz"); part = np.load(SRC + "/parts.npy"); w = z["weld"]; n = w.max() + 1; P = np.zeros((n, 3)); P[w] = z["v"]; F = w[z["f"]]; uv, col = z["uv"], z["col"]; P_ALL = P; x, y, zz = P.T; X = np.abs(x); C = P[F].mean(1); cx, cy, cz = C.T
    ring = sstep(.42, .39, np.hypot(x, y + .46)) * sstep(.27, .24, zz); maw = sstep(.27, .24, X) * sstep(-.40, -.36, y) * sstep(.14, .10, y) * sstep(.93, .88, zz) * sstep(.30, .33, zz); cool = np.maximum(ring, maw); body, hot = surface("arena"), surface("molten", True)
    for i, name in enumerate(S["PIECES"]):
        m = part == i
        if name == "stream": piece(name, P + (0, -.004, 0), F[m], uv[m], hot, {name: 1.}, {}, R.arm, False); continue
        W = {name: 1.}
        if name.startswith("ban"): c = sstep(.95, .88, zz) * sstep(.575, .60, X) * (np.abs(y + .04) < .06); W = {name: 1 - c, "clo" + name[-1]: c}
        piece(name, P, F[m], uv[m], body, W, {"cool": cool}, R.arm)
    nrm = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); nrm /= np.maximum(np.linalg.norm(nrm, axis=1), 1e-12)[:, None]; r = np.hypot(cx, cy + .46)
    red = col[:, 0] > 1.25 * col[:, 1]; m = (part == 0) & (r < .385) & (cz < .238) & (cz > .13) & (nrm[:, 2] > .35) & (cy < -.16); hub = np.hypot(x, y + .42); dome = .006 - .055 * sstep(.05, .40, hub)
    piece("lava", P + np.stack([0 * x, 0 * x, dome], 1), F[m], uv[m], hot, {"lava": 1.}, {}, R.arm, False)      # a shallow dome: as it rises, its bright part spreads from the middle
    m = (np.isin(part, [0, 1, 2])) & (np.abs(cx) < .235) & (cy > -.19) & (cy < .10) & (cz > .48) & (cz < .90) & (col[:, 0] > .30) & (col[:, 0] > 2.2 * col[:, 2]) & red; piece("throat", P, F[m], uv[m], hot, {"throat": 1.}, {}, R.arm, False); return R
