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
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from curve import spline  # noqa: E402

PAL = {}
MATS = {}


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1.0]


def material(name):
    """main = armour / chitin, trim = metal / bone, dark = joints and flesh, bone = skulls beside a metal trim, glow = lights itself."""
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    lo, hi = (srgb(c) for c in PAL.get(name) or PAL["trim"])  # bone: only where a pack's trim is metal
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


def placed(make, x=0.0, z=0.0, k=1.0, turn=0.0, y=0.0, mirror=False):
    """Another sculpt as a part of this one: moved, scaled, turned (degrees, a muzzle on the left goes up)."""
    old = set(bpy.data.objects)
    make()
    bpy.context.view_layer.update()
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Y") @ Matrix.Diagonal((-k if mirror else k, k, k, 1))
    for o in set(bpy.data.objects) - old:
        o.matrix_world = m @ o.matrix_world


def tyr_breech(x0=1.40, x1=-0.20, r=0.46, spikes=4, sac="glow", tail=True):
    """The back half all bio-weapons share: flesh sac, carapace plates with spikes, the claw that holds it."""
    if tail:
        blob(x0, 0.05, -0.02, 0.48, 0.40, r * 1.15, "dark", 8, 0.16, 3)
    tube([(x0, 0, 0, r * 0.94), ((x0 + x1) / 2, 0, 0, r), (x1, 0, 0, r * 0.72)], "main", 0.9)
    if sac:
        blob(x0 - 0.55, -0.34, -0.24, 0.27, 0.16, 0.21, sac, 10, 0.2, 5)
    for i in range(spikes):
        x = x0 + 0.06 - (x0 - x1) * i / max(1, spikes - 1)
        s = r / 0.42 * (1.12 if 0 < i < spikes - 1 else 0.98)
        plate([(x - 0.34 * s, 0.02), (x - 0.24 * s, 0.32 * s), (x + 0.10 * s, 0.50 * s), (x + 0.42 * s, 0.50 * s), (x + 0.30 * s, 0.20 * s), (x + 0.10 * s, -0.04)], 0.18, "main", -0.40 + 0.06 * x, 0.08)
        tube([(x + 0.06 * s, -0.12, 0.42 * s, 0.12), (x + 0.28 * s, -0.12, 0.62 * s, 0.07), (x + 0.52 * s, -0.12, 0.68 * s, 0.004)], "trim", 0.7)
    x = x0 - 0.42
    tube([(x, -0.1, -0.74 * r, 0.20), (x - 0.18, -0.14, -0.66, 0.15), (x - 0.50, -0.16, -0.76, 0.11)], "dark", 1, ribs=3, rib=0.2)
    for dx, dz in ((0.02, 0.02), (0.22, -0.10)):
        tube([(x - 0.44 + dx, -0.2, -0.76 + dz, 0.10), (x - 0.78 + dx, -0.2, -0.82 + dz, 0.075), (x - 1.05 + dx, -0.2, -0.54 + dz, 0.004)], "trim", 0.8)


def tyr_ring(x, z, r, n=8, long=0.24, y=-0.02):
    """Teeth round a muzzle that points left."""
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        c, s = -math.cos(a) * r, math.sin(a) * r
        if c > r * 0.4:
            continue
        tube([(x + 0.04, y + c, z + s, 0.075), (x - long * 0.55, y + c * 1.15, z + s * 1.15, 0.055), (x - long, y + c * 0.8, z + s * 0.8, 0.004)], "trim", 1)


def tyr_devourer():
    """Many shots: a short gun with three mouths, a living round in each."""
    tyr_breech(1.36, 0.0, 0.50, 4, "glow")
    for z, x, y in ((0.40, -1.30, 0.06), (-0.40, -1.20, 0.06), (0.0, -1.55, -0.24)):
        tube([(0.30, y, z * 0.7, 0.30), (-0.45, y, z, 0.25), (x + 0.10, y, z, 0.22), (x, y, z, 0.29)], "trim", 1, ribs=5, rib=0.25, n=60)
        tyr_ring(x, z, 0.24, 8, 0.24, y)
        tube([(x + 0.1, y, z, 0.17), (x - 0.12, y, z, 0.15), (x - 0.34, y, z, 0.02)], "glow", 1)


def tyr_rupture():
    """Against tanks: two long thin barrels bound by sinew."""
    tyr_breech(1.45, 0.25, 0.48, 4, "glow")
    for z, x in ((0.24, -1.92), (-0.22, -1.72)):
        tube([(0.50, 0, z * 1.1, 0.27), (-0.10, 0, z, 0.21), (-0.90, 0, z, 0.15), (x + 0.24, 0, z, 0.135), (x + 0.10, 0, z, 0.22), (x, 0, z, 0.20)], "trim", 1, ribs=11, rib=0.22, n=100)
        blob(x - 0.01, -0.02, z, 0.05, 0.15, 0.13, "glow")
    for x in (-0.25, -0.85):
        tube([(x + 0.10, 0.1, 0.52, 0.03), (x, -0.24, 0.26, 0.10), (x - 0.05, -0.27, 0.0, 0.11), (x, -0.24, -0.26, 0.10), (x + 0.10, 0.1, -0.50, 0.03)], "main", 0.9)
    tube([(0.35, 0.1, 0.42, 0.09), (-0.30, 0.1, 0.66, 0.07), (-0.95, 0.1, 0.58, 0.05), (-1.30, 0.1, 0.36, 0.03)], "dark", 1, ribs=8, rib=0.25)


def tyr_sabre():
    """A bone sabre in a clawed grip, edge down."""
    tube([(0.72, 0, -0.02, 0.13), (0.30, 0, 0.10, 0.27), (-0.50, 0, 0.16, 0.30), (-1.30, 0, 0.0, 0.23), (-1.95, 0, -0.42, 0.005)], "trim", 0.42, n=60, edge=0.7)
    tube([(0.74, -0.02, 0.06, 0.12), (0.30, -0.05, 0.29, 0.13), (-0.50, -0.05, 0.38, 0.11), (-1.25, -0.03, 0.22, 0.07), (-1.80, 0, -0.18, 0.01)], "dark", 0.9, ribs=12, rib=0.18, n=80)
    for x, z, l in ((0.16, -0.08, 0.34), (-0.14, -0.10, 0.24)):
        tube([(x + 0.10, -0.02, z + 0.10, 0.13), (x, -0.02, z - l * 0.55, 0.08), (x - 0.16, -0.02, z - l, 0.004)], "trim", 0.5)
    tube([(0.60, -0.02, 0.02, 0.17), (0.95, 0, -0.05, 0.16), (1.40, 0, -0.10, 0.18), (1.72, 0, -0.06, 0.26), (1.92, 0, 0.02, 0.05)], "main", 0.9, ribs=5, rib=0.18)
    for s in (-1, 1):
        tube([(0.66, -0.06, 0.0, 0.17), (0.52, -0.08, 0.30 * s, 0.13), (0.26, -0.06, 0.56 * s, 0.004)], "main", 0.9)
    for x in (0.92, 1.14, 1.36):
        tube([(x + 0.10, 0.10, 0.24, 0.08), (x + 0.02, -0.18, 0.10, 0.10), (x - 0.03, -0.24, -0.12, 0.09), (x - 0.10, -0.12, -0.36, 0.005)], "trim", 1)


def tyr_sabres():
    """Two of them, crossed."""
    placed(tyr_sabre, 0.0, 0.02, 0.98, 21, 0.16)
    placed(tyr_sabre, 0.0, 0.02, 0.98, -21, -0.16, True)


def tyr_cleaver():
    """The heavy one: a broad toothed blade that splits armour."""
    plate([(0.62, 0.20), (0.10, 0.62), (-0.70, 0.78), (-1.50, 0.62), (-1.92, 0.16), (-1.50, -0.22), (-0.90, -0.40), (-0.20, -0.40), (0.50, -0.16)], 0.16, "trim", 0.0, 0.16)
    tube([(0.70, -0.14, 0.12, 0.17), (0.10, -0.20, 0.52, 0.18), (-0.70, -0.20, 0.70, 0.16), (-1.46, -0.16, 0.56, 0.11), (-1.86, -0.08, 0.20, 0.02)], "main", 0.9, ribs=6, rib=0.22, n=70)
    for x, z, l in ((0.22, -0.26, 0.40), (-0.36, -0.36, 0.52), (-0.98, -0.34, 0.50), (-1.52, -0.16, 0.36)):
        tube([(x + 0.06, -0.04, z + 0.16, 0.27), (x - 0.02, -0.04, z - l * 0.5, 0.15), (x - 0.18, -0.04, z - l, 0.004)], "trim", 0.5, edge=0.4)
    tube([(0.50, -0.16, 0.02, 0.05), (-0.10, -0.22, 0.24, 0.10), (-0.80, -0.22, 0.30, 0.10), (-1.50, -0.14, 0.16, 0.02)], "dark", 0.9, ribs=9, rib=0.25, n=70)
    tube([(0.45, 0, 0.0, 0.24), (0.90, 0, -0.04, 0.18), (1.40, 0, -0.08, 0.19), (1.74, 0, -0.04, 0.30), (1.94, 0, 0.04, 0.05)], "main", 0.9, ribs=5, rib=0.2)
    for x in (0.90, 1.14, 1.38):
        tube([(x + 0.10, 0.10, 0.28, 0.08), (x + 0.02, -0.20, 0.12, 0.11), (x - 0.03, -0.26, -0.12, 0.10), (x - 0.10, -0.12, -0.42, 0.005)], "trim", 1)


def tyr_sabre_gun():
    """Blade and gun together."""
    placed(tyr_sabre, -0.10, 0.46, 0.92, 8)
    placed(tyr_devourer, 0.30, -0.48, 0.70, 2, -0.5)


def tyr_rending():
    """Rending claws: a hand of long hooked claws."""
    tube([(1.95, 0.05, 0.30, 0.20), (1.30, 0.03, 0.22, 0.30), (0.80, 0, 0.10, 0.24), (0.45, 0, 0.04, 0.30)], "main", 0.9)
    for x, z in ((1.62, 0.28), (1.22, 0.24), (0.86, 0.14)):
        plate([(x - 0.24, z - 0.04), (x - 0.18, z + 0.24), (x + 0.10, z + 0.40), (x + 0.40, z + 0.40), (x + 0.26, z + 0.10), (x + 0.06, z - 0.10)], 0.14, "main", -0.26, 0.07)
    blob(0.32, 0, 0.02, 0.42, 0.26, 0.38, "dark", 0, 0.10, 2)
    for z0, z1, z2, z3, l in ((0.26, 0.60, 0.62, 0.26, 1.0), (0.06, 0.20, 0.16, -0.22, 1.12), (-0.16, -0.22, -0.34, -0.70, 0.98)):
        tube([(0.24, -0.10, z0, 0.17), (-0.20, -0.12, (z0 + z1) / 2 + 0.06, 0.13), (-0.52 * l, -0.12, z1, 0.17)], "main", 0.9)
        tube([(-0.44 * l, -0.13, z1, 0.17), (-0.95 * l, -0.13, z2 + 0.05, 0.16), (-1.42 * l, -0.12, (z2 + z3) / 2, 0.11), (-1.78 * l, -0.10, z3, 0.004)], "trim", 0.7, edge=0.35)
    tube([(0.50, -0.20, -0.22, 0.16), (0.30, -0.26, -0.56, 0.14), (-0.10, -0.28, -0.80, 0.11), (-0.52, -0.28, -0.92, 0.004)], "trim", 0.7, edge=0.35)


def tyr_pincer():
    """A crushing claw, open."""
    tube([(1.95, 0.05, 0.12, 0.26), (1.40, 0, 0.06, 0.34), (0.95, 0, 0.0, 0.30)], "dark", 0.9, ribs=4, rib=0.18)
    blob(0.45, 0, 0.02, 0.72, 0.40, 0.58, "main", 0, 0.08, 6)
    for s, l in ((1, 1.0), (-1, 0.92)):
        tube([(0.35, -0.08, 0.34 * s, 0.34), (-0.40, -0.10, 0.72 * s, 0.33), (-1.15, -0.08, 0.66 * s, 0.24), (-1.65 * l, -0.05, 0.36 * s, 0.14), (-1.92 * l, 0, 0.08 * s, 0.005)], "main", 0.8, edge=0.15)
        for i in range(5):
            x = -0.20 - 0.33 * i
            z = (0.42 - 0.02 * i - 0.018 * i * i) * s
            tube([(x + 0.05, -0.12, z + 0.06 * s, 0.13), (x, -0.13, z - 0.10 * s, 0.09), (x - 0.06, -0.13, z - 0.26 * s, 0.004)], "trim", 0.9)
    for x, z in ((0.80, 0.50), (0.35, 0.64), (-0.15, 0.86)):
        tube([(x, -0.06, z - 0.06, 0.13), (x + 0.16, -0.06, z + 0.12, 0.08), (x + 0.36, -0.06, z + 0.18, 0.004)], "trim", 0.8)
    blob(0.40, -0.40, 0.06, 0.24, 0.08, 0.17, "glow", 0)


def tyr_plasma():
    """Bio-plasma: a ball of it between the jaws of the gun."""
    tyr_breech(1.45, 0.20, 0.52, 4, None)
    for s in (1, -1):
        tube([(0.50, 0, 0.18 * s, 0.38), (-0.20, 0, 0.44 * s, 0.33), (-0.85, 0, 0.64 * s, 0.23), (-1.45, 0, 0.56 * s, 0.14), (-1.85, 0, 0.30 * s, 0.005)], "main", 0.9)
        for i in range(4):
            x = -0.30 - 0.33 * i
            z = (0.38 + 0.12 * math.sin(i * 0.9)) * s
            tube([(x, -0.16, z + 0.06 * s, 0.10), (x - 0.05, -0.18, z - 0.10 * s, 0.06), (x - 0.10, -0.18, z - 0.22 * s, 0.004)], "trim", 1)
    blob(-0.92, -0.10, 0.0, 0.36, 0.34, 0.33, "glow", 0, 0.10, 9)
    for z, x in ((0.12, -0.30), (-0.14, -0.25)):
        tube([(0.40, -0.40, z, 0.05), (x, -0.30, z * 1.4, 0.09), (x - 0.42, -0.24, z * 0.5, 0.03)], "glow", 1)


def tyr_scythe():
    """One scything talon: a long hooked blade on a chitin arm."""
    tube([(0.78, 0.02, -0.80, 0.15), (0.88, 0, -0.30, 0.22), (0.74, 0, 0.22, 0.25), (0.50, 0, 0.52, 0.23)], "main", 0.9)
    tube([(0.62, -0.02, 0.44, 0.26), (0.20, -0.03, 0.72, 0.24), (-0.34, -0.03, 0.56, 0.20), (-0.74, -0.02, 0.06, 0.13), (-0.92, 0, -0.64, 0.004)], "trim", 0.5, n=60, edge=0.6)
    tube([(0.66, -0.08, 0.52, 0.17), (0.20, -0.10, 0.88, 0.13), (-0.38, -0.08, 0.72, 0.09), (-0.76, -0.04, 0.24, 0.02)], "main", 0.9, ribs=5, rib=0.2)
    blob(0.60, -0.10, 0.44, 0.22, 0.20, 0.22, "dark", 0, 0.1, 2)
    for x, z in ((0.98, -0.10), (0.92, 0.26)):
        tube([(x - 0.06, 0, z, 0.10), (x + 0.10, 0, z + 0.12, 0.06), (x + 0.20, 0, z + 0.30, 0.004)], "trim", 0.8)


def tyr_talons():
    """Two talons, spread wide."""
    placed(tyr_scythe, -1.10, 0.0, 1.0, -8)
    placed(tyr_scythe, 1.10, 0.0, 1.0, 8, 0.0, True)


def tyr_pod(x, y, z, r, seed=3):
    """A seed or mine: a ball with hooks."""
    blob(x, y, z, r, r, r, "main", 0, 0.08, seed)
    for i in range(10):
        a = 2 * math.pi * i / 10
        for f, dy in ((1.0, 0.0), (0.62, -0.74)):
            if dy and i % 2:
                continue
            c, s = math.cos(a + dy * 0.4) * f, math.sin(a + dy * 0.4) * f
            tube([(x + c * r * 0.9, y + dy * r, z + s * r * 0.9, r * 0.20), (x + c * r * 1.25, y + dy * r * 1.2, z + s * r * 1.25, r * 0.12), (x + c * r * 1.62, y + dy * r * 1.4, z + s * r * 1.62, 0.004)], "trim", 1)


def tyr_strangler():
    """A fat barrel with a barbed seed at the mouth."""
    tyr_breech(1.48, 0.45, 0.48, 3, "glow")
    tube([(0.60, 0, 0, 0.40), (0.05, 0, 0, 0.36), (-0.45, 0, 0, 0.50), (-0.80, 0, 0, 0.62)], "dark", 0.95, ribs=5, rib=0.14, n=60)
    for a in (-1.15, -0.55, 0.0, 0.55, 1.15):
        z, y = math.sin(a), -math.cos(a)
        tube([(0.05, y * 0.36, z * 0.36, 0.12), (-0.45, y * 0.56, z * 0.56, 0.15), (-0.95, y * 0.62, z * 0.70, 0.11), (-1.35, y * 0.50, z * 0.80, 0.004)], "main", 0.9)
    tyr_pod(-1.12, -0.06, 0.0, 0.42)


def tyr_flamer():
    """Flamespurt: a nozzle, a full sac, burning acid."""
    tyr_breech(1.48, 0.55, 0.44, 3, None)
    blob(0.86, -0.36, -0.16, 0.42, 0.20, 0.34, "glow", 6, 0.16, 5)
    tube([(0.70, 0, 0, 0.36), (0.20, 0, 0, 0.27), (-0.22, 0, 0, 0.19), (-0.42, 0, 0, 0.27)], "trim", 1, ribs=5, rib=0.25, n=60)
    tyr_ring(-0.42, 0.0, 0.25, 8, 0.24)
    for z1, z2, x, r in ((0.0, 0.0, -1.95, 0.26), (0.20, 0.52, -1.62, 0.19), (-0.20, -0.50, -1.66, 0.19), (0.10, 0.24, -1.88, 0.18), (-0.10, -0.26, -1.86, 0.18)):
        tube([(-0.45, 0.02, z1 * 0.4, 0.09), (-0.90, 0.02, z1 * 1.3, r), (-1.30, 0.02, z2 * 0.85, r * 0.85), (x, 0.02, z2 * 1.25, 0.004)], "glow", 0.7)


def tyr_sporegun():
    """A wide-mouthed launcher and the mine it throws."""
    tyr_breech(1.52, 0.65, 0.46, 3, "glow")
    tube([(0.80, 0, 0, 0.42), (0.25, 0, 0, 0.44), (-0.25, 0, 0, 0.50), (-0.52, 0, 0, 0.60), (-0.60, 0, 0, 0.56)], "main", 0.95, ribs=4, rib=0.16, n=60)
    for a in (-1.3, -0.8, -0.3, 0.3, 0.8, 1.3):
        z, y = math.sin(a) * 0.60, -math.cos(a) * 0.56
        tube([(-0.44, y, z, 0.11), (-0.68, y * 1.08, z * 1.10, 0.08), (-0.92, y * 0.95, z * 1.02, 0.004)], "trim", 1)
    blob(-1.36, 0, 0.10, 0.42, 0.40, 0.44, "dark", 0, 0.12, 4)
    for a in (-58, -20, 20, 58):
        w = math.radians(a)
        tube([(-1.36 + 0.46 * math.sin(w) * math.sin(math.pi * t), -0.44 * math.cos(w) * math.sin(math.pi * t), 0.10 + 0.48 * math.cos(math.pi * t), 0.02 + 0.09 * math.sin(math.pi * t)) for t in (0.05, 0.3, 0.5, 0.7, 0.95)], "main", 0.8)
    for i in range(5):
        x = -1.66 + 0.15 * i
        tube([(x, 0, -0.24 - 0.05 * (2 - abs(i - 2)), 0.05), (x + 0.10, 0, -0.55, 0.04), (x + 0.04, 0, -0.92 + 0.08 * abs(i - 2), 0.004)], "trim", 1, ribs=4, rib=0.2)
    for x, z in ((-1.50, 0.26), (-1.24, 0.0)):
        blob(x, -0.44, z, 0.08, 0.06, 0.08, "glow")


def tyr_impaler():
    """One long bone shard that goes through a tank."""
    tyr_breech(1.48, 0.45, 0.46, 3, "glow")
    tube([(0.65, 0, 0, 0.36), (0.15, 0, 0, 0.27), (-0.25, 0, 0, 0.24), (-0.42, 0, 0, 0.32)], "main", 0.95, ribs=4, rib=0.18)
    tube([(-0.20, 0, 0, 0.12), (-0.90, 0, 0, 0.13), (-1.35, 0, 0, 0.21), (-1.62, 0, 0, 0.14), (-1.98, 0, 0, 0.003)], "trim", 0.8, edge=0.3, n=60)
    for x, l in ((-1.32, 0.40), (-0.98, 0.30)):
        for s in (1, -1):
            tube([(x, 0, 0.08 * s, 0.13), (x + 0.16, 0, 0.26 * s, 0.09), (x + 0.42, 0, l * s, 0.004)], "trim", 0.7)
    for s in (1, -1):
        tube([(0.40, -0.05, 0.30 * s, 0.13), (-0.20, -0.08, 0.50 * s, 0.12), (-0.66, -0.06, 0.34 * s, 0.004)], "main", 0.9)


def tyr_twin():
    """Two guns, one over the other."""
    placed(tyr_devourer, 0.10, 0.44, 0.58, 24, 0.2)
    placed(tyr_devourer, -0.10, -0.42, 0.58, 24, -0.4)


def tyr_spitter():
    placed(tyr_devourer, 0, 0, 0.62, 32)


def tyr_barbed():
    placed(tyr_strangler, 0, 0, 0.62, 32)


def tyr_burner():
    placed(tyr_flamer, 0, 0, 0.62, 32)


def tyr_acid():
    """An acid maw, seen from the front."""
    tube([(0.66 * math.cos(2 * math.pi * i / 16), 0.05, 0.66 * math.sin(2 * math.pi * i / 16), 0.25) for i in range(17)], "main", 0.9, n=96, ribs=12, rib=0.20)
    blob(0, 0.30, 0, 0.56, 0.20, 0.56, "dark")
    blob(0, 0.02, -0.03, 0.24, 0.12, 0.24, "glow", 0, 0.15, 4)
    for i in range(10):
        a = 2 * math.pi * (i + 0.5) / 10
        c, s = math.cos(a), math.sin(a)
        tube([(0.62 * c, -0.20, 0.62 * s, 0.13), (0.46 * c, -0.26, 0.46 * s, 0.09), (0.25 * c, -0.22, 0.25 * s, 0.004)], "trim", 1)
    for x, z, k in ((-0.20, -0.86, 0.9), (0.10, -0.92, 1.25), (0.36, -0.80, 0.7)):
        tube([(x, -0.28, z + 0.22, 0.05), (x, -0.30, z, 0.09 * k), (x, -0.28, z - 0.13 * k, 0.03)], "glow", 1)


def tyr_warrior():
    """The leader of a brood: a warrior's head under a tall crest, seen from the front."""
    for s in (-1, 1):
        plate([(0.02 * s, 0.98), (0.30 * s, 0.86), (0.52 * s, 0.46), (0.46 * s, 0.10), (0.16 * s, 0.02), (0.02 * s, 0.06)][::s], 0.22, "main", 0.0, 0.08)
        tube([(0.44 * s, 0.05, 0.30, 0.15), (0.72 * s, 0.05, 0.48, 0.11), (0.90 * s, 0.05, 0.86, 0.004)], "trim", 0.8)
        tube([(0.40 * s, 0.05, 0.02, 0.13), (0.70 * s, 0.05, 0.06, 0.09), (0.94 * s, 0.05, 0.30, 0.004)], "trim", 0.8)
        blob(0.24 * s, -0.30, 0.02, 0.14, 0.08, 0.055, "glow", 24 * s)
        tube([(0.36 * s, -0.08, -0.04, 0.15), (0.40 * s, -0.10, -0.40, 0.13), (0.24 * s, -0.16, -0.72, 0.09), (0.10 * s, -0.18, -0.92, 0.004)], "main", 0.9)
        for x, z, l in ((0.10, -0.26, 0.34), (0.24, -0.24, 0.26)):
            tube([(x * s, -0.24, z, 0.065), (x * s, -0.28, z - l * 0.6, 0.045), (x * 0.9 * s, -0.27, z - l, 0.004)], "trim", 1)
    tube([(0, -0.20, 0.96, 0.05), (0, -0.30, 0.50, 0.10), (0, -0.34, 0.06, 0.10), (0, -0.36, -0.24, 0.08)], "trim", 0.8, edge=0.3)
    tube([(0, 0.02, 0.10, 0.40), (0, 0.0, -0.22, 0.34), (0, 0.05, -0.60, 0.22)], "dark", 0.7)


def tyr_toxin():
    """Toxin sacs, full, on a strip of hide."""
    tube([(-0.94, 0.15, -0.62, 0.10), (-0.40, 0.15, -0.50, 0.30), (0.30, 0.15, -0.50, 0.32), (0.94, 0.15, -0.66, 0.08)], "main", 0.8, ribs=6, rib=0.2)
    for x, z, r, y in ((-0.44, -0.02, 0.32, -0.05), (0.42, 0.0, 0.34, -0.05), (0.0, 0.36, 0.40, -0.12)):
        blob(x, y, z, r, r * 0.9, r * 1.12, "glow", 0, 0.05, 3)
        for a in (-52, 0, 52):
            w = math.radians(a)
            tube([(x + 1.05 * r * math.sin(w) * math.sin(math.pi * t), y - 0.98 * r * math.cos(w) * math.sin(math.pi * t), z + 1.18 * r * math.cos(math.pi * t), 0.015 + 0.030 * math.sin(math.pi * t)) for t in (0.04, 0.3, 0.6, 0.9, 0.98)], "dark", 1)
        tube([(x, y, z + 1.06 * r, 0.12), (x + 0.03, y, z + 1.32 * r, 0.08), (x + 0.10, y, z + 1.62 * r, 0.004)], "trim", 1)
    for x in (-0.72, -0.24, 0.26, 0.74):
        tube([(x, -0.12, -0.56, 0.10), (x, -0.16, -0.76, 0.07), (x - 0.05, -0.14, -0.96, 0.004)], "trim", 1)


def tyr_spire():
    """A taken point: a capillary tower. One tall shape, three rings, two hooks: more than that is lost at HUD size."""
    tube([(0, 0, -0.96, 0.52), (0, 0, -0.62, 0.36), (0, 0, -0.10, 0.27), (0, 0, 0.44, 0.17), (0, 0, 1.0, 0.004)], "main", 1, n=60)
    for z, r in ((-0.52, 0.41), (0.0, 0.33), (0.42, 0.25)):
        tube([(0, 0, z - 0.10, r * 0.86), (0, 0, z, r * 1.12), (0, 0, z + 0.07, r * 0.70)], "trim", 1)
    for s in (-1, 1):
        tube([(0.26 * s, -0.1, -0.86, 0.22), (0.66 * s, -0.1, -0.66, 0.18), (0.80 * s, -0.1, -0.24, 0.12), (0.60 * s, -0.1, 0.20, 0.004)], "trim", 0.8)
    blob(0, -0.36, -0.26, 0.12, 0.08, 0.17, "glow")


def tyr_pool():
    """A tapped power point: a digestion pool, brimming."""
    blob(0, 0, -0.40, 0.86, 0.60, 0.46, "main", 0, 0.05, 3)
    blob(0, -0.10, -0.06, 0.70, 0.52, 0.26, "glow", 0, 0.06, 8)
    tube([(0.80 * math.cos(math.pi * (1 + i / 10)), -0.42 * math.sin(math.pi * i / 10) - 0.12, -0.06 - 0.20 * math.sin(math.pi * i / 10), 0.13) for i in range(11)], "trim", 1, n=80, ribs=12, rib=0.18)
    for x, h in ((-0.78, 0.92), (0.78, 0.92)):
        k = -1 if x < 0 else 1
        tube([(x * 1.02, 0, -0.62, 0.24), (x * 1.12, 0, -0.10, 0.20), (x * 1.02, 0, 0.42, 0.13), (x * 0.62, 0, h, 0.004)], "main", 1, ribs=5, rib=0.22)
    for x, z, r in ((-0.22, 0.34, 0.12), (0.18, 0.54, 0.16), (0.0, 0.84, 0.08)):
        blob(x, -0.10, z, r, r, r, "glow")


# passives


def tyr_brain():
    """The synapse: a brain in its shell, light in the folds."""
    for s in (-1, 1):
        blob(0.34 * s, 0, 0.18, 0.44, 0.44, 0.56, "dark", 10 * s, 0.05, 5)
        for i, (r, z0) in enumerate(((0.16, 0.24), (0.30, 0.22), (0.43, 0.18))):
            tube([(0.34 * s + r * math.cos(w) * s, -0.40 + 0.42 * r, z0 + r * 1.22 * math.sin(w), 0.085) for w in (-1.9, -1.1, -0.3, 0.5, 1.3, 2.1, 2.9)], "dark", 1, n=60, ribs=6, rib=0.15)
        tube([(0.10 * s, -0.1, -0.44, 0.18), (0.60 * s, -0.1, -0.36, 0.17), (0.94 * s, -0.1, 0.02, 0.13), (0.92 * s, -0.1, 0.50, 0.09), (0.64 * s, -0.1, 0.90, 0.004)], "main", 0.9)
        for x, z in ((0.80, -0.20), (0.96, 0.22)):
            tube([(x * s, -0.1, z, 0.10), ((x + 0.14) * s, -0.1, z + 0.04, 0.07), ((x + 0.26) * s, -0.1, z + 0.20, 0.004)], "trim", 1)
    tube([(0, -0.40, 0.70, 0.02), (0.03, -0.44, 0.40, 0.055), (-0.03, -0.46, 0.10, 0.06), (0, -0.40, -0.26, 0.03)], "glow", 1)
    for s in (-1, 1):
        for z0, z1 in ((0.46, 0.60), (0.12, 0.10)):
            tube([(0, -0.45, z0, 0.04), (0.24 * s, -0.50, (z0 + z1) / 2 + 0.03, 0.045), (0.56 * s, -0.44, z1, 0.005)], "glow", 1)
    tube([(0, -0.05, -0.30, 0.20), (0.02, -0.05, -0.64, 0.15), (-0.02, -0.05, -0.98, 0.10)], "trim", 1, ribs=5, rib=0.35)


def tyr_forearm():
    """A plated arm from the lower left to the upper right, claws up."""
    tube([(-0.86, 0, -0.80, 0.24), (-0.40, 0, -0.38, 0.30), (0.06, 0, 0.04, 0.27), (0.42, 0, 0.38, 0.17)], "main", 0.85)
    for t in (0.0, 0.36, 0.72):
        x, z = -0.56 + 0.72 * t, -0.52 + 0.66 * t
        plate([(x - 0.30, z + 0.14), (x - 0.12, z + 0.42), (x + 0.16, z + 0.40), (x + 0.40, z + 0.08), (x + 0.26, z - 0.20), (x, z - 0.10)], 0.14, "main", -0.26, 0.08)
        tube([(x - 0.08, -0.16, z + 0.32, 0.12), (x - 0.22, -0.16, z + 0.52, 0.08), (x - 0.24, -0.16, z + 0.76, 0.004)], "trim", 0.8)
    blob(0.46, -0.02, 0.44, 0.20, 0.17, 0.20, "dark", 0, 0.1, 2)
    for x, z, u, w in ((0.34, 0.74, 0.28, 1.02), (0.60, 0.74, 0.70, 1.06), (0.78, 0.54, 1.04, 0.80)):
        tube([(0.46, -0.08, 0.44, 0.11), ((0.46 + 2 * x) / 3, -0.12, (0.44 + 2 * z) / 3, 0.10), (x, -0.12, z, 0.085), (u, -0.08, w, 0.004)], "trim", 0.8, edge=0.3)


def tyr_guard():
    """The guard takes the blow: two plated arms crossed before the body."""
    placed(tyr_forearm, 0, 0, 1.0, 0, 0.4)
    placed(tyr_forearm, 0, 0, 1.0, 0, -0.4, True)


def tyr_hunt():
    """None gets away: two talons striking down across each other."""
    placed(tyr_scythe, 0.26, 0.0, 1.0, 0, 0.3)
    placed(tyr_scythe, -0.26, 0.0, 1.0, 0, -0.3, True)


def tyr_curl():
    """Shots glance off: a back curled up like a woodlouse."""
    n = 8
    for i in range(n):
        a = math.radians(205 - 34 * i)
        r, w = 0.44, 0.40 - 0.022 * i
        c, s = math.cos(a), math.sin(a)
        tube([(r * c * 0.35, 0.0, r * s * 0.35, 0.10), (r * c, -0.12, r * s, w), (r * c * 1.62, -0.06, r * s * 1.62, w * 0.72), (r * c * 1.95, 0, r * s * 1.95, w * 0.30)], "main", 0.7 + 0.03 * i, edge=0.1)
        tube([(r * c * 1.75, 0, r * s * 1.75, 0.10), (r * 2.12 * math.cos(a + 0.10), 0, r * 2.12 * math.sin(a + 0.10), 0.07), (r * 2.45 * math.cos(a + 0.28), 0, r * 2.45 * math.sin(a + 0.28), 0.004)], "trim", 0.9)
    blob(0, -0.30, 0, 0.22, 0.12, 0.22, "dark", 0, 0.1, 2)
    blob(0.0, -0.42, 0.0, 0.09, 0.05, 0.09, "glow")


def tyr_patriarch():
    """The broodlord's will: a ridged, swollen head seen from the front."""
    blob(0, 0.05, 0.34, 0.60, 0.50, 0.60, "main", 0, 0.04, 3)
    for s in (-1, 1):
        for k in (0.24, 0.50):
            tube([(k * 0.7 * s, -0.46 + 0.34 * k, 0.02 + 0.10 * k, 0.05), (k * 1.10 * s, -0.42 + 0.34 * k, 0.40, 0.11), (k * 0.86 * s, -0.24 + 0.3 * k, 0.80, 0.07), (k * 0.3 * s, 0.05, 0.98, 0.01)], "main", 1, ribs=4, rib=0.2)
        tube([(0.06 * s, -0.48, 0.02, 0.09), (0.30 * s, -0.46, 0.10, 0.12), (0.62 * s, -0.24, 0.24, 0.05)], "trim", 0.9)
        blob(0.27 * s, -0.44, -0.06, 0.14, 0.09, 0.07, "glow", 22 * s)
        tube([(0.46 * s, -0.10, -0.06, 0.16), (0.44 * s, -0.14, -0.40, 0.13), (0.26 * s, -0.24, -0.74, 0.12), (0, -0.28, -0.84, 0.11)], "main", 0.9)
        for x, l in ((0.08, 0.26), (0.20, 0.34), (0.31, 0.24)):
            tube([(x * s, -0.34, -0.22, 0.06), (x * s, -0.38, -0.22 - l * 0.6, 0.042), (x * s, -0.36, -0.22 - l, 0.004)], "trim", 1)
        for x in (0.12, 0.25):
            tube([(x * s, -0.34, -0.72, 0.05), (x * s, -0.38, -0.60, 0.035), (x * s, -0.38, -0.48, 0.004)], "trim", 1)
    tube([(0, -0.44, 0.02, 0.08), (0, -0.50, 0.40, 0.11), (0, -0.30, 0.82, 0.07), (0, 0.05, 1.0, 0.01)], "trim", 0.9, ribs=4, rib=0.25)
    tube([(0, 0.05, 0.0, 0.42), (0, 0.05, -0.40, 0.38), (0, 0.05, -0.74, 0.24)], "dark", 0.8)


def tyr_charge():
    """The charge: a lowered head, horns first."""
    tube([(0.95, 0.10, 0.40, 0.34), (0.50, 0.05, 0.40, 0.42), (0.05, 0, 0.16, 0.38), (-0.30, 0, -0.18, 0.24), (-0.52, 0, -0.46, 0.09)], "main", 0.9)
    for x, z in ((0.66, 0.46), (0.36, 0.36), (0.08, 0.16)):
        plate([(x - 0.26, z - 0.10), (x - 0.20, z + 0.24), (x + 0.08, z + 0.44), (x + 0.46, z + 0.46), (x + 0.32, z + 0.12), (x + 0.10, z - 0.16)], 0.16, "main", -0.36, 0.08)
    tube([(0.02, -0.34, 0.24, 0.19), (-0.42, -0.42, 0.44, 0.16), (-0.84, -0.40, 0.30, 0.10), (-1.02, -0.34, -0.12, 0.004)], "trim", 0.9, ribs=6, rib=0.14)
    tube([(-0.08, 0.20, 0.34, 0.15), (-0.46, 0.24, 0.66, 0.12), (-0.88, 0.24, 0.66, 0.07), (-1.10, 0.24, 0.36, 0.004)], "trim", 0.9, ribs=6, rib=0.14)
    tube([(0.44, 0.02, -0.02, 0.24), (0.16, 0, -0.40, 0.18), (-0.16, 0, -0.68, 0.13), (-0.44, 0, -0.74, 0.03)], "main", 0.8)
    for x, z, l in ((-0.34, -0.36, 0.26), (-0.20, -0.26, 0.24), (-0.04, -0.14, 0.22)):
        tube([(x, -0.20, z, 0.06), (x - 0.05, -0.22, z - l * 0.6, 0.04), (x - 0.10, -0.22, z - l, 0.004)], "trim", 1)
    blob(-0.10, -0.36, -0.02, 0.12, 0.06, 0.05, "glow", 40)


# abilities


def tyr_mind_lance():
    """One hard blow of the mind: a zoanthrope's swollen head from the side, the beam leaving its brow."""
    blob(0.40, 0.02, 0.36, 0.66, 0.44, 0.50, "dark", -12, 0.04, 5)
    for i, (z, x0, x1, up) in enumerate(((0.02, -0.10, 0.96, 0.10), (0.24, -0.20, 1.02, 0.14), (0.46, -0.14, 0.98, 0.18), (0.66, 0.02, 0.84, 0.16))):  # folds, front to back
        n = 9
        tube([(x0 + (x1 - x0) * k / n, -0.44 + 0.10 * i + 0.30 * (2 * k / n - 1) ** 2, z + up * math.sin(math.pi * k / n) + 0.045 * (-1) ** k, 0.105) for k in range(n + 1)], "dark", 1, n=80, ribs=9, rib=0.12)
    # the shell under it, spikes at the neck
    tube([(-0.30, -0.16, -0.16, 0.13), (0.14, -0.22, -0.20, 0.23), (0.62, -0.18, -0.16, 0.24), (1.00, -0.08, 0.10, 0.17), (1.14, 0, 0.44, 0.05)], "main", 0.9)
    for x, z, dx, dz in ((0.56, -0.28, 0.20, -0.30), (0.88, -0.10, 0.34, -0.20), (1.08, 0.18, 0.30, 0.02)):
        tube([(x, -0.2, z, 0.14), (x + dx * 0.6, -0.2, z + dz * 0.7, 0.09), (x + dx, -0.2, z + dz, 0.004)], "trim", 0.9)
    # face and jaw
    tube([(0.34, -0.14, -0.26, 0.26), (-0.10, -0.16, -0.30, 0.23), (-0.52, -0.14, -0.42, 0.15), (-0.76, -0.12, -0.54, 0.04)], "main", 0.85)
    tube([(0.40, -0.02, -0.46, 0.20), (0.10, -0.04, -0.82, 0.17), (-0.30, -0.04, -0.98, 0.12), (-0.62, -0.04, -0.94, 0.01)], "main", 0.85)
    for x, z, l in ((-0.60, -0.52, 0.28), (-0.36, -0.48, 0.32), (-0.12, -0.44, 0.30)):
        tube([(x, -0.26, z, 0.085), (x - 0.02, -0.28, z - l, 0.004)], "trim", 1)
    blob(-0.12, -0.38, -0.24, 0.16, 0.07, 0.075, "glow", -14)
    # the beam and what it strikes
    tube([(-0.10, -0.55, 0.30, 0.06), (-0.30, -0.55, 0.38, 0.20), (-0.60, -0.52, 0.52, 0.17), (-0.90, -0.50, 0.66, 0.14)], "glow", 1)
    for a, l in ((8, 0.34), (60, 0.44), (112, 0.38), (160, 0.40), (212, 0.40), (262, 0.44), (312, 0.34)):
        w = math.radians(a + 14)
        tube([(-0.92, -0.55, 0.68, 0.15), (-0.92 + 0.5 * l * math.cos(w), -0.55, 0.68 + 0.5 * l * math.sin(w), 0.085), (-0.92 + l * math.cos(w), -0.55, 0.68 + l * math.sin(w), 0.004)], "glow", 1)


def tyr_mind_storm():
    """The mind strikes on all sides: the same head from the front, lightning around it."""
    blob(0, 0.10, 0.34, 0.60, 0.42, 0.46, "dark", 0, 0.03, 5)
    for m in (1, -1):  # the two halves of the brain, folds from the middle outwards
        for i, (x, top, r) in enumerate(((0.10, 0.80, 0.115), (0.29, 0.74, 0.115), (0.47, 0.60, 0.105))):
            n = 8
            tube([(m * (x + 0.035 * (-1) ** k + 0.05 * math.sin(math.pi * k / n)), -0.34 + 0.09 * i + 0.24 * (2 * k / n - 1) ** 2, 0.02 + (top - 0.02) * k / n, r) for k in range(n + 1)], "dark", 1, n=70, ribs=8, rib=0.12)
        # the shell at its sides, with spikes
        tube([(m * 0.20, -0.20, -0.14, 0.16), (m * 0.50, -0.14, 0.00, 0.17), (m * 0.68, -0.06, 0.28, 0.11), (m * 0.70, 0, 0.56, 0.02)], "main", 0.9)
        for x, z, dx, dz in ((0.62, 0.16, 0.30, 0.02), (0.54, -0.06, 0.32, -0.14)):
            tube([(m * x, -0.12, z, 0.11), (m * (x + dx * 0.6), -0.14, z + dz * 0.5, 0.07), (m * (x + dx), -0.14, z + dz, 0.004)], "trim", 0.9)
        # cheek, eye, tusk
        tube([(m * 0.34, -0.22, -0.12, 0.17), (m * 0.38, -0.26, -0.42, 0.16), (m * 0.30, -0.30, -0.70, 0.11), (m * 0.14, -0.32, -0.90, 0.03)], "main", 0.9)
        blob(m * 0.25, -0.56, -0.20, 0.17, 0.06, 0.085, "glow", 24 * m)
        for x, l in ((0.08, 0.30), (0.22, 0.24)):
            tube([(m * x, -0.48, -0.52, 0.07), (m * x, -0.50, -0.52 - 0.6 * l, 0.05), (m * x * 0.9, -0.50, -0.52 - l, 0.004)], "trim", 1)
    tube([(0, -0.30, 0.06, 0.12), (0, -0.42, -0.14, 0.20), (0, -0.44, -0.36, 0.25), (0, -0.40, -0.54, 0.20)], "main", 0.7)
    # lightning
    for a, l, k in ((90, 0.58, 1), (38, 0.66, -1), (142, 0.66, 1), (-14, 0.50, 1), (194, 0.50, -1)):
        w = math.radians(a)
        d, s, r = (math.cos(w), math.sin(w)), (-math.sin(w) * k, math.cos(w) * k), 0.80
        cx, cz = 0, 0.12
        at = lambda u, v: (cx + d[0] * (r + u) + s[0] * v, cz + d[1] * (r + u) + s[1] * v)
        p = [at(0, 0), at(0.46 * l, 0.16), at(0.42 * l, -0.10), at(l, 0.03)]
        for (x0, z0), (x1, z1), r0, r1 in zip(p, p[1:], (0.11, 0.10, 0.09), (0.10, 0.09, 0.004)):
            tube([(x0, -0.5, z0, r0), ((x0 + x1) / 2, -0.5, (z0 + z1) / 2, (r0 + r1) / 2), (x1, -0.5, z1, r1)], "glow", 1)


# stratagems


def tyr_mine():
    blob(0, 0, 0.18, 0.52, 0.50, 0.56, "dark", 0, 0.10, 4)
    for a in (-62, -22, 22, 62):
        w = math.radians(a)
        tube([(0.56 * math.sin(w) * math.sin(math.pi * t), -0.54 * math.cos(w) * math.sin(math.pi * t), 0.18 + 0.60 * math.cos(math.pi * t), 0.02 + 0.11 * math.sin(math.pi * t)) for t in (0.04, 0.3, 0.5, 0.7, 0.96)], "main", 0.8)
    rnd = random.Random(5)
    for i in range(7):
        x = -0.36 + 0.12 * i
        l = rnd.uniform(0.75, 1.15)
        tube([(x, 0, -0.26 - 0.10 * (1 - abs(x) / 0.4), 0.06), (x + 0.10, 0, -0.55 * l, 0.045), (x - 0.02, 0, -0.80 * l, 0.03), (x + 0.10, 0, -1.10 * l, 0.004)], "trim" if i % 2 else "dark", 1, ribs=6, rib=0.2)
    for x, z in ((-0.02, 0.22), (-0.30, 0.02), (0.28, 0.42)):
        blob(x, -0.55, z, 0.09, 0.07, 0.09, "glow")


def tyr_mines():
    """A drift of spore mines."""
    placed(tyr_mine, -0.36, 0.02, 0.72, 0, -0.6)
    placed(tyr_mine, 0.50, 0.46, 0.50, 0, 0.4)
    placed(tyr_mine, 0.54, -0.52, 0.42, 0, 0.0)


def tyr_surge():
    """The hive mind unleashed: a synapse spire, crowned with light."""
    tube([(0, 0, -1.0, 0.46), (0, 0, -0.66, 0.30), (0, 0, -0.16, 0.20), (0, 0, 0.22, 0.15)], "main", 1, ribs=5, rib=0.25, n=60)
    for s in (-1, 1):
        tube([(0.20 * s, -0.1, -0.86, 0.17), (0.56 * s, -0.1, -0.62, 0.14), (0.68 * s, -0.1, -0.22, 0.09), (0.52 * s, -0.1, 0.12, 0.004)], "main", 0.9)
        tube([(0.08 * s, -0.05, 0.10, 0.12), (0.38 * s, -0.05, 0.28, 0.12), (0.42 * s, -0.05, 0.66, 0.08), (0.16 * s, -0.05, 0.98, 0.004)], "trim", 0.9)
    blob(0, -0.05, 0.48, 0.24, 0.24, 0.27, "glow", 0, 0.08, 3)
    for a in (-78, -42, 42, 78):
        w = math.radians(a)
        c, s = math.cos(w), math.sin(w)
        tube([(0.44 * s, 0.1, 0.48 + 0.44 * c, 0.01), (0.66 * s, 0.1, 0.48 + 0.62 * c, 0.05), (0.98 * s, 0.1, 0.48 + 0.84 * c, 0.004)], "glow", 1)


def tyr_volley():
    """A volley of bio-acid, coming down."""
    for x, z, k in ((-0.42, -0.36, 1.0), (0.34, -0.10, 0.80), (-0.20, 0.50, 0.66), (0.62, 0.62, 0.50)):
        blob(x - 0.06 * k, 0, z - 0.08 * k, 0.29 * k, 0.28 * k, 0.29 * k, "glow", 0, 0.12, 4)
        for d, l, r, m in ((0.0, 1.0, 0.23, "glow"), (0.18, 0.72, 0.12, "glow"), (-0.18, 0.72, 0.12, "glow")):
            c, s = math.cos(math.radians(52)), math.sin(math.radians(52))
            tube([(x - d * s * k, 0.05, z + d * c * k, r * k), (x - d * s * k * 1.2 + 0.42 * l * c * k, 0.05, z + d * c * k * 1.2 + 0.42 * l * s * k, r * 0.62 * k), (x - d * s * k * 0.8 + 0.92 * l * c * k, 0.05, z + d * c * k * 0.8 + 0.92 * l * s * k, 0.004)], m, 1)


def tyr_stealer():
    """Genestealers out of the dark: the head and two raised claws."""
    placed(tyr_patriarch, 0, -0.08, 0.68, 0)
    for s in (-1, 1):
        tube([(0.50 * s, 0.2, -1.0, 0.13), (0.72 * s, 0.1, -0.62, 0.14), (0.66 * s, 0.0, -0.20, 0.13)], "main", 0.9)
        blob(0.66 * s, -0.04, -0.10, 0.18, 0.14, 0.17, "dark", 0, 0.1, 2)
        for x1, z1, x2, z2 in ((0.50, 0.32, 0.36, 0.56), (0.72, 0.40, 0.66, 0.74), (0.92, 0.28, 1.0, 0.60)):
            tube([(0.66 * s, -0.08, -0.02, 0.09), ((0.3 * 0.66 + 0.7 * x1) * s, -0.14, 0.10, 0.085), (x1 * s, -0.16, z1, 0.075), (x2 * s, -0.12, z2, 0.004)], "trim", 0.8, edge=0.3)


def tyr_ravener():
    """A ravener rearing up out of the ground."""
    tube([(0.80, 0.2, -1.0, 0.14), (0.62, 0.12, -0.62, 0.28), (0.16, 0.05, -0.44, 0.33), (0.0, 0, 0.02, 0.33), (0.12, 0, 0.38, 0.26), (-0.02, 0, 0.60, 0.18)], "dark", 0.85, ribs=9, rib=0.10, n=80)
    for x, z, k, t in ((0.50, -0.50, 0.9, 0), (0.30, -0.12, 1.0, 0), (0.36, 0.24, 1.0, 0), (0.30, 0.56, 0.9, 0)):
        plate([(x - 0.22 * k, z - 0.14 * k), (x - 0.20 * k, z + 0.18 * k), (x + 0.06 * k, z + 0.34 * k), (x + 0.40 * k, z + 0.36 * k), (x + 0.30 * k, z + 0.04 * k), (x + 0.10 * k, z - 0.20 * k)], 0.14, "main", -0.16, 0.07)
    placed(tyr_head, -0.22, 0.56, 0.46, 12, -0.3)
    for y, x, z, k in ((-0.45, -0.32, -0.12, 0.62), (0.25, -0.52, 0.10, 0.52)):
        placed(tyr_scythe, x, z, k, 6, y)
    rnd = random.Random(3)
    for i in range(9):
        x = -0.86 + 0.215 * i
        blob(x, -0.30 + 0.1 * (i % 2), -0.96, rnd.uniform(0.12, 0.19), 0.14, rnd.uniform(0.10, 0.18), "dark", rnd.uniform(-30, 30), 0.3, i)


# the other factions' sculpts: one file each, subjects_<pack>.py, its functions named <pack>_...; they use the parts above
PACKS = sorted(f[9:-3] for f in os.listdir(os.path.dirname(os.path.abspath(__file__))) if f.startswith("subjects_") and f.endswith(".py"))
for _pack in PACKS:
    _path = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"subjects_{_pack}.py")
    exec(compile(open(_path, encoding="utf-8").read(), _path, "exec"), globals())
SUBJECTS = {k: v for k, v in globals().items() if callable(v) and k.startswith(("tyr_", "gen_") + tuple(p + "_" for p in PACKS))}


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
