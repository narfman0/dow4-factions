"""Pictures of a model of onepiece.py on a grid, to read places off: blender -b -P grid.py -- <src dir> <out prefix> <view>[:x0,x1,y0,y1] ...      (then /usr/bin/python3 grid.py <out prefix>)
view = front back left right top; the box is in the picture's own units (across, up); PARTS=1 colours the numbers of parts.npy, PARTS=owner those of owner.npy (one number a place, weights.py); ONLY=3,4 draws these alone; PX = size"""
import json, os, sys
import numpy as np
VIEW = {"front": ((1, 0), (2, 1), (1, -1)), "back": ((0, -1), (2, 1), (1, 1)), "left": ((1, 1), (2, 1), (0, 1)), "right": ((1, -1), (2, 1), (0, -1)), "top": ((0, 1), (1, 1), (2, 1))}      # axis and sign across, up, towards the eye
VIEW["front"] = ((0, 1), (2, 1), (1, -1))


def label(pre):
    from PIL import Image, ImageDraw
    for v, (f, (a0, a1, b0, b1), sg) in json.load(open(pre + ".json")).items():
        im = Image.open(f).convert("RGB"); d = ImageDraw.Draw(im); W, H = im.size; st = next(s for s in (.02, .05, .1, .2, .5) if max(a1 - a0, b1 - b0) / s < 22)
        for q in np.arange(np.ceil(a0 / st) * st, a1, st): x = (q - a0) / (a1 - a0) * W; d.line([(x, 0), (x, H)], fill=(90, 90, 40) if abs(q) > 1e-6 else (230, 60, 60)); d.text((x + 2, 2), f"{q * sg:.2f}", fill="yellow")
        for q in np.arange(np.ceil(b0 / st) * st, b1, st): y = H - (q - b0) / (b1 - b0) * H; d.line([(0, y), (W, y)], fill=(90, 90, 40)); d.text((2, y - 11), f"{q:.2f}", fill="cyan")
        im.save(f[:-4] + ".jpg", quality=90); os.remove(f); print(f[:-4] + ".jpg")


def main():
    import bpy
    from mathutils import Matrix
    a = sys.argv[sys.argv.index("--") + 1:]; d, pre = a[:2]; z = np.load(d + "/mesh.npz"); v, f, uv = z["v"], z["f"], z["uv"]; sc = bpy.context.scene; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; part = np.load(d + "/parts.npy") if os.path.exists(d + "/parts.npy") else np.zeros(len(f), int)
    num = part if os.environ.get("PARTS") != "owner" else np.load(d + "/owner.npy")[z["weld"][f[:, 0]]]
    if os.environ.get("ONLY"): k = np.isin(part, [int(x) for x in os.environ["ONLY"].split(",")]); f, uv, part, num = f[k], uv[k], part[k], num[k]
    me = bpy.data.meshes.new("m"); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True); me.uv_layers.new(name="u").uv.foreach_set("vector", uv.ravel()); me.shade_smooth()
    c = np.array([(.55, .55, .55), (.9, .2, .15), (.2, .7, .25), (.2, .35, .95), (.95, .8, .1), (.8, .2, .85), (.1, .8, .85), (.95, .5, .1), (.5, .3, .15), (.6, .9, .5), (.9, .6, .8), (.3, .3, .5), (.1, .4, .3), (.7, .1, .3), (.4, .6, .9), (.85, .85, .6)])[np.where(num < 0, 0, num) % 16]; c[part < 0] = (.02, .02, .02); ca = me.color_attributes.new("part", "FLOAT_COLOR", "CORNER"); ca.data.foreach_set("color", np.repeat(np.c_[c, np.ones(len(c))], 3, 0).astype(np.float32).ravel())
    m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; me.materials.append(m); o = bpy.data.objects.new("o", me); sc.collection.objects.link(o)
    if os.environ.get("PARTS"): n = nt.nodes.new("ShaderNodeVertexColor"); n.layer_name = "part"
    else: n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(d + "/base.png")
    nt.links.new(n.outputs["Color"], b.inputs["Base Color"]); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = float(os.environ.get("LIGHT", 1.3))
    l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); l.data.energy = 3; sc.collection.objects.link(l); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 50; sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "Standard"; sc.eevee.taa_render_samples = 16; out = {}
    for i, s in enumerate(a[2:]):
        n, _, box = s.partition(":"); (ax, sx), (ay, sy), (az, sz) = VIEW[n]; P = v[np.unique(f)]; x, y = P[:, ax] * sx, P[:, ay]; B = [float(t) for t in box.split(",")] if box else [float(t) for t in (x.min() - .04, x.max() + .04, y.min() - .04, y.max() + .04)]; px = int(os.environ.get("PX", 1000)); W, H = B[1] - B[0], B[3] - B[2]
        X, Y, Z = np.zeros(3), np.zeros(3), np.zeros(3); X[ax], Y[ay], Z[az] = sx, sy, sz; mid = X * (B[0] + B[1]) / 2 + Y * (B[2] + B[3]) / 2 + Z * 10; M = np.eye(4); M[:3, :3] = np.stack([X, Y, Z], 1); M[:3, 3] = mid; cam.matrix_world = Matrix(M.tolist()); cam.data.ortho_scale = max(W, H); l.matrix_world = Matrix(M.tolist()) @ Matrix.Rotation(.6, 4, "X") @ Matrix.Rotation(.5, 4, "Y")
        sc.render.resolution_x, sc.render.resolution_y = int(px * W / max(W, H)), int(px * H / max(W, H)); sc.render.filepath = f"{pre}_{i}_{n}.png"; bpy.ops.render.render(write_still=True); out[f"{i}{n}"] = (sc.render.filepath, B, sx)
    json.dump(out, open(pre + ".json", "w"))


if __name__ == "__main__": label(sys.argv[1]) if "--" not in sys.argv else main()
