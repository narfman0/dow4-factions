"""The converter's bake (tools/ua_bake.py) on a made-up scene: no DoW file, no pack, nothing outside the folder
given. Run by Blender:

    blender -b --factory-startup --python tools/bake_selftest.py -- <old|new|old-each|each|glue> <empty folder>

Builds materials wired the way blender_dow wires a DoW material (texture coordinate -> picture -> base colour,
object colour alpha x picture alpha -> alpha) on made-up pictures, and these meshes:
    plain        a square inside the picture's 0..1 square, a material of its own (must come out the same in
                 "old" and "new": a model that converts correctly today)
    in_tile      a square inside 0..1
    aa_faded, zz_faded   squares on the same texels as in_tile whose animation fades them to alpha 0 (hidden
                 wargear); not shown
    tile_1_0     a square whose coordinates lie one tile to the right
    mirror_b     a square at negative u (a mirrored half)
    crossing     a square that runs over the picture's right edge
    two_mats     one mesh, two materials: one face inside 0..1, one two tiles up on another picture
    no_faces     a mesh of vertices only
    no_picture   a material without any picture and a black default colour
old = the bake as it was (repair off; no_faces is left out, a first bake with it shows the failure), new = as it
is now with --bake all; old-each and each = the same two with one bake per material (in that mode the second
material of two_mats comes out cut away either way: baking the first material wipes the second one's source
picture, which is why packs convert with --bake all); glue = the lines of tools/ua_convert.py that call the bake
and replace the materials, run as they stand on this scene. Then the materials are replaced by the
baked pictures and the shown meshes exported to <folder>/<mode>.glb (tools/selftest.py measures that file with
tools/glb_black.py: the check must see what the converter saw).
Prints one line "BAKE_SELFTEST <json>": per mesh the black share of its surface and how far the baked colour is
from the picture at the same texel, the converter's notes and warnings, its own black findings, and a digest of
the plain material's baked picture. tools/selftest.py runs the four modes and compares.
"""
import hashlib
import json
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glb_black  # noqa: E402
import ua_bake  # noqa: E402

mode, out_dir = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
N = 64


def picture(name, shift):
    """A made-up picture: red rises with x, green with y, blue says which picture it is."""
    img = bpy.data.images.new(name, N, N, alpha=True)
    px = np.zeros((N, N, 4), np.float32)
    px[:, :, 0] = (np.arange(N)[None, :] * 3 + 40) / 255.0
    px[:, :, 1] = (np.arange(N)[:, None] * 3 + 40) / 255.0
    px[:, :, 2] = shift / 255.0
    px[:, :, 3] = 1.0
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img, (px * 255.0 + 0.5).astype(np.uint8)


def dow_like(name, img):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0, 0, 0, 1)
    info = nt.nodes.new("ShaderNodeObjectInfo")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 1.0
    nt.links.new(info.outputs["Alpha"], mul.inputs[0])
    nt.links.new(mul.outputs[0], bsdf.inputs["Alpha"])
    if img is not None:
        coord = nt.nodes.new("ShaderNodeTexCoord")
        mapping = nt.nodes.new("ShaderNodeMapping")
        mapping.label = "UV offset"
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.label = "diffuse"
        tex.interpolation = "Closest"
        nt.links.new(coord.outputs["UV"], mapping.inputs["Vector"])
        nt.links.new(mapping.outputs[0], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(tex.outputs["Alpha"], mul.inputs[1])
    return mat


def squares(name, faces, x):
    """faces: [(material, (u0, v0, u1, v1))]; each a unit square on the model, side by side from x."""
    verts, polys, uvs, slots, mats = [], [], [], [], []
    for i, (mat, (u0, v0, u1, v1)) in enumerate(faces):
        b = len(verts)
        verts += [(x + i * 1.2, 0, 0), (x + i * 1.2 + 1, 0, 0), (x + i * 1.2 + 1, 1, 0), (x + i * 1.2, 1, 0)]
        polys.append((b, b + 1, b + 2, b + 3))
        uvs += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        if mat not in mats:
            mats.append(mat)
        slots.append(mats.index(mat))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], polys)
    layer = me.uv_layers.new(name="UVMap")
    for li, uv in enumerate(uvs):
        layer.data[li].uv = uv
    for m in mats:
        me.materials.append(m)
    for p, s in zip(me.polygons, slots):
        p.material_index = s
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob


img1, src1 = picture("texture_one", 60)
img2, src2 = picture("texture_two", 200)
img4, src4 = picture("texture_plain", 120)
M1, M2, M3, M4 = dow_like("one", img1), dow_like("two", img2), dow_like("none", None), dow_like("plain", img4)
sources = {"one": src1, "two": src2, "plain": src4}
objs = {
    "plain": squares("plain", [(M4, (0.10, 0.10, 0.90, 0.90))], 0),
    "in_tile": squares("in_tile", [(M1, (0.10, 0.10, 0.40, 0.40))], 2),
    "aa_faded": squares("aa_faded", [(M1, (0.10, 0.10, 0.25, 0.40))], 4),
    "zz_faded": squares("zz_faded", [(M1, (0.25, 0.10, 0.40, 0.40))], 6),
    "tile_1_0": squares("tile_1_0", [(M1, (1.55, 0.10, 1.90, 0.40))], 8),
    "mirror_b": squares("mirror_b", [(M1, (-0.55, 0.55, -0.90, 0.90))], 10),
    "crossing": squares("crossing", [(M1, (0.80, 0.60, 1.30, 0.90))], 12),
    "two_mats": squares("two_mats", [(M1, (0.45, 0.05, 0.55, 0.15)), (M2, (0.20, 2.20, 0.80, 2.80))], 14),
    "no_picture": squares("no_picture", [(M3, (0.1, 0.1, 0.9, 0.9))], 18),
}
empty = bpy.data.meshes.new("no_faces")
empty.from_pydata([(0, 0, 0), (1, 0, 0), (0, 1, 0)], [], [])
empty.materials.append(M1)
objs["no_faces"] = bpy.data.objects.new("no_faces", empty)
scene.collection.objects.link(objs["no_faces"])
# hidden wargear the way blender_dow leaves it: the last animation assigned, object colour alpha keyed to 0
for name in ("aa_faded", "zz_faded"):
    ob = objs[name]
    act = bpy.data.actions.new("vis_" + name)
    ob.animation_data_create()
    ob.animation_data.action = act
    ob.color[3] = 0.0
    ob.keyframe_insert(data_path="color", frame=0, index=3)
    ob.keyframe_insert(data_path="color", frame=40, index=3)
    ob.color[3] = 1.0  # blender_dow sets the property back; the keys still say 0
bpy.context.view_layer.update()

meshes = [o for o in scene.objects if o.type == "MESH"]
shown = [o for o in meshes if o.name not in ("aa_faded", "zz_faded")]
notes, warns, failure = [], [], None
if mode == "old":
    # with the faceless mesh the old bake fails as a whole: show that, then go on without it
    res = ua_bake.bake_materials(bpy, meshes, shown, "all", warn=warns.append, note=notes.append, repair=False)
    failure = {"baked": len(res["baked"]), "warnings": list(warns)}
    del warns[:], notes[:]
if mode in ("old", "old-each"):
    meshes = [o for o in meshes if o.name != "no_faces"]
    shown = [o for o in shown if o.name != "no_faces"]
    res = ua_bake.bake_materials(bpy, meshes, shown, "all" if mode == "old" else "each", warn=warns.append,
                                 note=notes.append, repair=False)
elif mode == "glue":
    # the lines of tools/ua_convert.py that call the bake, run as they stand on this scene with stand-ins for
    # what the converter has at that point (a loader that kept the team colour table, the hidden meshes)
    import enum
    import types

    import mathutils

    class Layer(str, enum.Enum):   # blender_dow's team-colour layer names are an enum like this one
        PRIMARY = "primary"
        TRIM = "trim"

    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ua_convert.py")).read()
    start = src.index("# ---- bake each material")
    env = {"bpy": bpy, "ua_bake": ua_bake, "meshes": meshes, "hidden_objs": {"aa_faded", "zz_faded"},
           "loader": types.SimpleNamespace(ua_teamcolour={Layer.TRIM: mathutils.Color((1, 1, 1)),
                                                          Layer.PRIMARY: mathutils.Color((0.2, 0.4, 0.6))}),
           "bake_mode": "all", "alpha_mode": "auto", "max_bake": 1024, "warn": warns.append, "messages": notes}
    exec(src[start:src.index("\n# ---- scene fps", start)], env)
    res = dict(env["bake"], materials_replaced=True)
else:
    res = ua_bake.bake_materials(bpy, meshes, shown, "all" if mode == "new" else "each", flat_colour=(0.2, 0.4, 0.6),
                                 warn=warns.append, note=notes.append)

# per shown mesh and material: black share and distance from the source picture at the same texel
rows, pics = {}, {}
for mname, (img, _alpha) in res["baked"].items():
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    pics[mname] = ua_bake.picture(px.reshape(h, w, 4))


def encoded(v):
    """sRGB-encode 0-255 values (a Blender without its colour configuration reads the made-up pictures as linear
    and still writes the bake encoded; the texel a face gets is what this test is about)."""
    c = v / 255.0
    return 255.0 * np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(np.maximum(c, 1e-9), 1 / 2.4) - 0.055)


def compare(part, pic, transfer):
    pts = np.einsum("sk,nkc->nsc", glb_black.BARY, part["uv"]).reshape(-1, 2)
    x = np.minimum((np.mod(pts[:, 0], 1.0) * N).astype(int), N - 1)
    y = np.minimum((np.mod(pts[:, 1], 1.0) * N).astype(int), N - 1)
    want = transfer(sources[part["material"]][::-1][y, x][:, :3].astype(float))   # the source: bottom row first
    return float(np.abs(want - pic[y, x][:, :3].astype(float)).max(axis=1).mean())


all_parts = ua_bake.parts([o for o in shown if len(o.data.polygons)])
transfer, colours = (lambda v: v), "as stored"
ref = next((p for p in all_parts if p["material"] == "plain" and "plain" in pics), None)
if ref is not None and compare(ref, pics["plain"], encoded) < compare(ref, pics["plain"], transfer):
    transfer, colours = encoded, "read as linear (no colour configuration in this Blender)"
for part in all_parts:
    pic = pics.get(part["material"])
    key = part["mesh"] + "/" + part["material"]
    if pic is None:
        rows[key] = {"black": None, "error": None}
        continue
    drawn, black, _out, _ob = glb_black.sample(part["uv"], part["area"], pic)
    share = round(float(black.sum() / drawn.sum()), 3) if drawn.sum() > 0 else None
    rows[key] = {"black": share, "error": round(compare(part, pic, transfer), 2) if pic.shape[0] == N else None}
plain_digest = hashlib.sha1(pics["plain"].tobytes()).hexdigest() if "plain" in pics else None

if not res.get("materials_replaced"):
    ua_bake.plain_materials(bpy, res["baked"], res["flat"])
bpy.ops.object.select_all(action="DESELECT")
for o in shown:
    if len(o.data.polygons):
        o.select_set(True)
glb = os.path.join(out_dir, mode + ".glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_animations=False,
                          export_image_format="AUTO", export_yup=True, export_apply=False)
print("BAKE_SELFTEST " + json.dumps({
    "mode": mode, "blender": bpy.app.version_string, "colours": colours, "frame": scene.frame_current, "rows": rows,
    "notes": notes, "warnings": warns, "failure_with_faceless_mesh": failure,
    "tiles": res["tiles"], "unfaded": res["unfaded"], "faceless": res["faceless"],
    "flat": {k: list(v) for k, v in res["flat"].items()},
    "bake_findings": [[f["rule"], f["material"], f["meshes"]] for f in res["findings"]],
    "plain_digest": plain_digest, "glb": glb}))
