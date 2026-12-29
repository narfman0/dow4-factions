"""Icon subjects as small sculpts, rendered by Blender (run by draw_icons.py; everything here is our own work).

    blender -b --factory-startup -P tools/icons/scene.py -- <jobs.json>

jobs.json: {"palette": {...}, "out": dir, "jobs": [{"subject": name, "name": file, "wide": bool}]}. Writes <out>/<name>.png with
a transparent ground. Picture plane: x to the right, z up, the icon spans -1..1 (wide: -2..2 in x); y points away
from the viewer, so parts nearer to him have a smaller y.
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from curve import spline  # noqa: E402

PAL = {}
MATS = {}


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1.0]


def material(name):
    """main = armour / chitin, trim = metal / bone, dark = joints and flesh, glow = lights itself."""
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    lo, hi = (srgb(c) for c in PAL[name])
    if name == "glow":
        b.inputs["Base Color"].default_value = lo
        b.inputs["Emission Color"].default_value = hi
        b.inputs["Emission Strength"].default_value = 0.75
        MATS[name] = m
        return m
    # worn edges light, hollows dark: reads at 48 pixels where a texture does not
    geo, ramp = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.44, 0.60
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = lo, hi
    l.new(geo.outputs["Pointiness"], ramp.inputs[0])
    noise, bump, coord = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump"), n.new("ShaderNodeTexCoord")
    noise.inputs["Scale"].default_value = 9
    noise.inputs["Detail"].default_value = 6
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.05
    l.new(coord.outputs["Object"], noise.inputs["Vector"])
    l.new(noise.outputs[0], bump.inputs["Height"])
    l.new(bump.outputs[0], b.inputs["Normal"])
    shade, mul = n.new("ShaderNodeAmbientOcclusion"), n.new("ShaderNodeMixRGB")
    shade.inputs["Distance"].default_value = 0.35
    dark = n.new("ShaderNodeValToRGB")
    dark.color_ramp.elements[0].position, dark.color_ramp.elements[1].position = 0.25, 0.85
    dark.color_ramp.elements[0].color = (0.05, 0.05, 0.05, 1)
    mul.blend_type, mul.inputs[0].default_value = "MULTIPLY", 1
    l.new(shade.outputs["AO"], dark.inputs[0])
    l.new(ramp.outputs[0], mul.inputs[1])
    l.new(dark.outputs[0], mul.inputs[2])
    l.new(mul.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.32 if name == "main" else 0.45
    b.inputs["Metallic"].default_value = PAL.get("metal", 0.0) if name != "dark" else 0.0
    MATS[name] = m
    return m


def mesh(name, verts, faces, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(material(mat))
    return o


def tube(points, mat="main", flat=1.0, n=40, ring=20, edge=0.0, ribs=0, rib=0.0):
    """A body along (x, y, z, radius) points: horns, blades, barrels, skulls. flat squashes it towards the viewer, edge > 0 gives the
    section a sharp keel (a blade), ribs swells it that many times."""
    path = spline(points, n)
    verts, faces = [], []
    for i, (x, y, z, r) in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, n)]
        d = Vector((b[0] - a[0], b[1] - a[1], b[2] - a[2])).normalized()
        side = Vector((0, 1, 0)).cross(d)
        side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
        up = d.cross(side).normalized()
        r = max(r, 0.002) * (1 + (rib * (0.5 + 0.5 * math.cos(2 * math.pi * ribs * i / n)) if ribs else 0))
        for j in range(ring):
            w = 2 * math.pi * j / ring
            c, s = math.cos(w), math.sin(w)
            if edge:
                s *= (1 - edge) + edge * (1 - abs(c)) ** 0.8
            verts.append(Vector((x, y, z)) + side * (c * r) + up * (s * r * flat))
    for i in range(n):
        for j in range(ring):
            faces.append((i * ring + j, i * ring + (j + 1) % ring, (i + 1) * ring + (j + 1) % ring, (i + 1) * ring + j))
    faces += [tuple(range(ring))[::-1], tuple(range(n * ring, (n + 1) * ring))]
    return mesh("tube", verts, faces, mat)


def blob(x, y, z, sx, sy, sz, mat="main", turn=0.0, lumps=0.0, seed=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32)
    o = bpy.context.object
    rnd = random.Random(seed)
    k = [(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(), rnd.uniform(5, 12)) for _ in range(16)]
    for v in o.data.vertices:
        if lumps:
            v.co *= 1 + lumps * max(math.exp(-w * (1 - v.co.normalized().dot(d)) * 2) for d, w in k)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    o.scale, o.location, o.rotation_euler = (sx, sy, sz), (x, y, z), (0, math.radians(turn), 0)
    o.data.materials.append(material(mat))
    return o


def plate(outline, bulge, mat="main", y=0.0, thick=0.05, tilt=0.0):
    """An armour plate: a closed outline in the picture plane, domed towards the viewer, with a real edge."""
    cx, cz = sum(p[0] for p in outline) / len(outline), sum(p[1] for p in outline) / len(outline)
    pts = spline([tuple(p) for p in outline] + [tuple(outline[0])], len(outline) * 8)[:-1]
    rings, m = 10, len(pts)
    verts, faces = [Vector((cx, y - bulge, cz))], []
    for i in range(1, rings + 1):
        t = i / rings
        for x, z in pts:
            verts.append(Vector((cx + (x - cx) * t, y - bulge * (1 - t * t) + tilt * (z - cz) * t, cz + (z - cz) * t)))
    for j in range(m):
        faces.append((0, 1 + j, 1 + (j + 1) % m))
        for i in range(rings - 1):
            a, b = 1 + i * m, 1 + (i + 1) * m
            faces.append((a + j, b + j, b + (j + 1) % m, a + (j + 1) % m))
    o = mesh("plate", verts, faces, mat)
    s = o.modifiers.new("s", "SOLIDIFY")
    s.thickness, s.offset = thick, 0
    w = o.modifiers.new("b", "BEVEL")
    w.width, w.segments = thick * 0.4, 3
    return o


# ---- subjects: general ones first, then one block per faction ----


def tyr_head():
    """More of the brood: a gaunt's head, crest swept back."""
    tube([(-0.80, 0, -0.16, 0.07), (-0.58, 0, -0.04, 0.17), (-0.22, 0, 0.14, 0.29), (0.20, 0, 0.32, 0.31), (0.60, 0, 0.46, 0.20), (0.92, 0, 0.56, 0.03)], "main", 0.75)
    for x, z, k in ((-0.20, 0.12, 0.80), (0.12, 0.26, 0.95), (0.46, 0.38, 0.85)):
        plate([(x - 0.16 * k, z - 0.18 * k), (x - 0.20 * k, z + 0.16 * k), (x + 0.02 * k, z + 0.36 * k), (x + 0.46 * k, z + 0.48 * k), (x + 0.30 * k, z + 0.10 * k), (x + 0.12 * k, z - 0.16 * k)],
              0.12, "main", -0.20 + 0.02 * x, 0.06)
        tube([(x + 0.04 * k, -0.14, z + 0.26 * k, 0.10 * k), (x + 0.32 * k, -0.14, z + 0.46 * k, 0.06 * k), (x + 0.62 * k, -0.14, z + 0.50 * k, 0.004)], "trim", 0.7, edge=0.3)
    tube([(0.34, 0.02, -0.02, 0.20), (0.06, 0.0, -0.30, 0.17), (-0.26, 0, -0.52, 0.12), (-0.62, 0, -0.58, 0.05)], "main", 0.7)
    tube([(0.38, 0.12, 0.10, 0.30), (0.50, 0.14, -0.34, 0.25), (0.42, 0.14, -0.86, 0.22)], "dark", 0.8, ribs=5, rib=0.2)
    tube([(-0.60, 0.06, -0.24, 0.06), (-0.10, 0.06, -0.12, 0.17), (0.20, 0.06, -0.10, 0.16)], "dark", 0.6)
    for i in range(6):
        t = i / 5
        x, z = -0.70 + 0.62 * t, -0.16 + 0.10 * t
        tube([(x, -0.12, z, 0.055), (x - 0.01, -0.15, z - 0.12, 0.04), (x - 0.04, -0.15, z - 0.28 + 0.06 * abs(t - 0.3), 0.004)], "trim", 1)
        if i < 5:
            x, z = -0.58 + 0.52 * t, -0.52 + 0.17 * t
            tube([(x, -0.11, z - 0.04, 0.05), (x - 0.01, -0.13, z + 0.17, 0.004)], "trim", 1)
    blob(-0.36, -0.22, 0.10, 0.13, 0.06, 0.05, "glow", -26)


def tyr_cannon():
    """The long venom cannon: sac and carapace at the back, ribbed barrel, the claw that holds it."""
    blob(1.36, 0.05, -0.02, 0.52, 0.40, 0.56, "dark", 8, 0.16, 3)
    blob(0.80, -0.34, -0.26, 0.27, 0.16, 0.22, "glow", 10, 0.2, 5)
    tube([(1.40, 0, 0.0, 0.44), (0.70, 0, 0.0, 0.47), (0.05, 0, 0.0, 0.37), (-0.35, 0, 0.0, 0.27)], "main", 0.9)
    tube([(-0.05, 0, 0.0, 0.29), (-0.70, 0, 0.0, 0.23), (-1.30, 0, 0.0, 0.185), (-1.55, 0, 0.0, 0.22), (-1.76, 0, 0.0, 0.33)], "trim", 1, ribs=8, rib=0.30, n=90)
    blob(-1.77, -0.02, 0.0, 0.08, 0.24, 0.24, "dark")
    for a in (-1.0, -0.35, 0.35, 1.0):
        z = 0.34 * math.sin(a)
        tube([(-1.50, -0.24 * math.cos(a), z, 0.09), (-1.76, -0.28 * math.cos(a), z * 1.25, 0.07), (-1.98, -0.12, z * 0.75, 0.004)], "main", 1)
    for x, s in ((1.46, 1.12), (0.98, 1.26), (0.46, 1.16), (0.0, 0.92)):
        plate([(x - 0.34 * s, 0.02), (x - 0.24 * s, 0.32 * s), (x + 0.10 * s, 0.52 * s), (x + 0.42 * s, 0.52 * s), (x + 0.30 * s, 0.20 * s), (x + 0.10 * s, -0.04)], 0.18, "main", -0.40 + 0.06 * x, 0.08)
        tube([(x + 0.06 * s, -0.12, 0.44 * s, 0.12), (x + 0.28 * s, -0.12, 0.66 * s, 0.07), (x + 0.54 * s, -0.12, 0.72 * s, 0.004)], "trim", 0.7)
    tube([(0.98, -0.1, -0.34, 0.20), (0.80, -0.14, -0.66, 0.15), (0.44, -0.16, -0.76, 0.11)], "dark", 1, ribs=3, rib=0.2)
    for dx, dz in ((0.02, 0.02), (0.22, -0.10), (-0.12, 0.14)):
        tube([(0.52 + dx, -0.2, -0.76 + dz, 0.095), (0.20 + dx, -0.2, -0.82 + dz, 0.07), (-0.10 + dx, -0.2, -0.54 + dz, 0.004)], "trim", 0.8)
    tube([(0.10, -0.1, -0.24, 0.07), (-0.25, -0.14, -0.52, 0.065), (-0.70, -0.12, -0.44, 0.06), (-0.98, -0.1, -0.12, 0.04)], "dark", 1, ribs=8, rib=0.25)


def tyr_carapace():
    """Tougher: the plates of a carapace, one over the other."""
    for i in range(5):
        z, w = 0.66 - 0.33 * i, (0.50, 0.70, 0.74, 0.60, 0.36)[i]
        for s in (-1, 1):
            plate([(0.02 * s, z + 0.24), (0.45 * w * s, z + 0.22), (0.98 * w * s, z + 0.02), (1.02 * w * s, z - 0.24), (0.50 * w * s, z - 0.20), (0.02 * s, z - 0.34)][::s], 0.16, "main", 0.12 * i, 0.07, 0.30)
            tube([(0.84 * w * s, 0.05 + 0.12 * i, z - 0.04, 0.10), (1.10 * w * s, 0.0 + 0.12 * i, z - 0.10, 0.07), (1.36 * w * s, 0.0 + 0.12 * i, z + 0.08, 0.004)], "trim", 0.8)
        tube([(0, -0.22 + 0.12 * i, z + 0.24, 0.07), (0, -0.30 + 0.12 * i, z, 0.11), (0, -0.26 + 0.12 * i, z - 0.36, 0.015)], "trim", 0.8, edge=0.3)


def tyr_spore():
    """Landing: a spore pod coming down, tendrils trailing behind."""
    blob(-0.18, 0, -0.22, 0.44, 0.42, 0.52, "dark", 38, 0.10, 4)
    for i, a in enumerate((-60, -28, 0, 28, 60)):
        w = math.radians(a)
        pts = []
        for t in (0.0, 0.25, 0.5, 0.75, 1.0):
            along, out = 0.60 - 1.15 * t, 0.50 * math.sin(w) * math.sin(math.pi * (0.12 + 0.80 * t))
            deep = -0.50 * math.cos(w) * math.sin(math.pi * (0.12 + 0.80 * t))
            c, s = math.cos(math.radians(52)), math.sin(math.radians(52))
            pts.append((-0.18 + along * c - out * s, deep, -0.22 + along * s + out * c, 0.135 * math.sin(math.pi * (0.10 + 0.84 * t)) + 0.01))
        tube(pts, "main", 0.8, edge=0.2)
    rnd = random.Random(7)
    for i in range(9):
        a = -0.9 + 1.8 * i / 8
        l = rnd.uniform(0.7, 1.1)
        bx, bz = 0.14 - 0.30 * a, 0.16 + 0.26 * a
        tube([(bx, 0, bz, 0.07), (bx + 0.30 * l, 0.05, bz + (0.26 + 0.22 * a) * l, 0.05), (bx + 0.56 * l, 0.05, bz + (0.70 + 0.10 * a) * l, 0.035), (bx + 0.92 * l, 0.05, bz + (0.86 + 0.42 * a) * l, 0.004)],
             "trim" if i % 3 == 1 else "dark", 1, ribs=7, rib=0.2)
    for x, z, k in ((-0.42, -0.02, 1.0), (-0.14, -0.40, 1.2), (-0.52, -0.42, 0.9)):
        blob(x, -0.52, z, 0.08 * k, 0.06, 0.08 * k, "glow")


def tyr_spire():
    """A taken point: a grown spire inside a ring of hooks."""
    r = 0.70
    tube([(r * math.cos(2 * math.pi * i / 16), 0.1, r * math.sin(2 * math.pi * i / 16), 0.10) for i in range(17)], "main", 0.9, n=96, ribs=24, rib=0.22)
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        tube([(k * r * math.cos(a + d), 0.0, k * r * math.sin(a + d), w) for d, k, w in ((-0.16, 0.98, 0.03), (0.0, 1.06, 0.11), (0.16, 1.20, 0.07), (0.24, 1.42, 0.004))], "trim", 0.8, edge=0.2)
    for x, h, r in ((0.0, 0.92, 0.23), (-0.25, 0.22, 0.14), (0.26, 0.36, 0.14)):
        tube([(x * 1.2, -0.1, -0.56, r * 1.5), (x, -0.1, -0.24, r), (x * 0.9, -0.1, h * 0.4, r * 0.62), (x * 1.1, -0.1, h, 0.02)], "trim", 1, ribs=5, rib=0.22)
    blob(0, -0.40, -0.26, 0.09, 0.05, 0.15, "glow")


SUBJECTS = {k: v for k, v in globals().items() if callable(v) and k.startswith(("tyr_", "gen_"))}


# the camera sees a little more than the icon: draw_icons.py crops to the subject
def main():
    doc = json.load(open(sys.argv[sys.argv.index("--") + 1]))
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    for job in doc["jobs"]:
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.object.delete()
        MATS.clear()
        PAL.clear()
        PAL.update(doc["palette"])
        SUBJECTS[job["subject"]]()
        wide = job.get("wide")
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        bpy.context.collection.objects.link(cam)
        cam.location, cam.rotation_euler = (0, -10, 0), (math.pi / 2, 0, 0)
        cam.data.type, cam.data.ortho_scale = "ORTHO", 5.2 if wide else 2.8
        sc.camera = cam
        for at, power, size, col in (((-4, -5, 6), 700, 3, (1, 0.95, 0.88)), ((5, 1.5, 3), 900, 2, srgb(PAL["rim"])[:3]), ((-2, -6, -5), 90, 6, srgb(PAL["rim"])[:3])):
            l = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA"))
            bpy.context.collection.objects.link(l)
            l.data.energy, l.data.size, l.data.color, l.location = power, size, col, at
            l.rotation_euler = (-Vector(at)).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x, sc.render.resolution_y = (1000, 540) if wide else (540, 540)
        sc.render.filepath = f"{doc['out']}/{job['name']}.png"
        bpy.ops.render.render(write_still=True)


main()
