"""The Unquenched from the model the owner chose, in one piece: shape and pictures are the model's (onepiece.py, pictures.py, weights.py -> $SRC), nothing is added."""
import os, sys
import bpy
import numpy as np
from leader import K, Leader
SRC = os.environ.get("SRC") or os.path.join(os.environ["LEADER_OUT"], "src"); CULL = False


def surface():
    m, nt, b = K._new("furnace"); tex = lambda f, srgb: (lambda n, im: (setattr(n, "image", im), setattr(im.colorspace_settings, "name", "sRGB" if srgb else "Non-Color"), n.outputs["Color"])[2])(nt.nodes.new("ShaderNodeTexImage"), bpy.data.images.load(os.path.join(SRC, f + ".png")))
    L = nt.links.new; L(tex("base2", True), b.inputs["Base Color"]); L(tex("emit", True), b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.0
    sep = nt.nodes.new("ShaderNodeSeparateColor"); L(tex("orm", False), sep.inputs[0]); L(sep.outputs[1], b.inputs["Roughness"]); b.inputs["Metallic"].default_value = 0.0
    n = nt.nodes.new("ShaderNodeNormalMap"); n.uv_map = "UVMap"; L(tex("normal", False), n.inputs["Color"]); L(n.outputs[0], b.inputs["Normal"])
    z = nt.nodes.new("ShaderNodeSeparateColor"); c = nt.nodes.new("ShaderNodeCombineColor"); c.name = "ZONE"; L(tex("zone", False), z.inputs[0]); [L(z.outputs[i], c.inputs[i]) for i in range(3)]; return m


def build(fast):
    R = Leader("unquenched"); z = np.load(SRC + "/mesh.npz"); wz = np.load(SRC + "/weights.npz"); w = z["weld"]; n = w.max() + 1; P = np.zeros((n, 3)); P[w] = z["v"]; F = w[z["f"]]; uv = z["uv"]
    ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0]); ok[ok] = np.isin(np.arange(ok.sum()), np.unique(np.sort(F[ok], 1), axis=0, return_index=True)[1]); print("PART", (~ok).sum(), "folded or double faces dropped"); F, uv = F[ok], uv[ok]      # welding leaves such, and they stall the thinning
    B = {str(b): wz["w"][:, i] for i, b in enumerate(wz["names"])}; join = np.zeros(n, bool)
    for p, q in (("handR", "calfR"), ("calfL", "clB2"), ("calfR", "clB2"), ("handR", "thighR")): join |= (np.minimum(B[p], B[q]) > .04)
    print("PART", join[F].any(1).sum(), "faces cut where the axe and the cloth touch the legs"); ok = ~join[F].any(1); F, uv = F[ok], uv[ok]
    used, f = np.unique(F, return_inverse=True); f = f.reshape(-1, 3); V = P[used]; me = bpy.data.meshes.new("body"); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True)
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", uv.astype(np.float32).ravel()); me.validate(); me.materials.append(surface()); o = bpy.data.objects.new("body", me); bpy.context.scene.collection.objects.link(o)
    for i, b in enumerate(wz["names"]):
        q = np.round(wz["w"][used, i] * 64).astype(int); g = o.vertex_groups.new(name=str(b)); [g.add(np.nonzero(q == l)[0].tolist(), l / 64, "REPLACE") for l in np.unique(q[q > 0])]
    me.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", V.astype(np.float32).ravel()); me.shade_smooth(); o.parent = R.arm; md = o.modifiers.new("Armature", "ARMATURE"); md.object = R.arm; return R
