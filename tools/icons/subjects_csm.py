# Chaos Space Marines (pack csm): read by scene.py, uses its parts (tube, blob, plate, placed). Heavy boxes with a gold edge, spikes,
# skulls and the eight-pointed star, one ember glow each. The four legions draw the same sculpts in their own colours.


def csm_slab(outline, depth=0.36, mat="main", y=0.0, bevel=0.045):
    """A block with straight edges: an outline in the picture plane, as thick as depth, its edges worn."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1])) < 0:
        outline = outline[::-1]
    n = len(outline)
    verts = [Vector((x, y - depth / 2, z)) for x, z in outline] + [Vector((x, y + depth / 2, z)) for x, z in outline]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = mesh("slab", verts, faces, mat)
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments, b.limit_method = bevel, 3, "NONE"
    s = o.modifiers.new("s", "SUBSURF")
    s.subdivision_type, s.levels, s.render_levels = "SIMPLE", 3, 3
    return o


def csm_box(x0, z0, x1, z1, depth=0.36, mat="main", y=0.0, bevel=0.045):
    return csm_slab([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], depth, mat, y, bevel)


def csm_spike(x, z, dx, dz, r=0.10, mat="trim", y=0.0, bend=0.0):
    tube([(x, y, z, r), (x + dx * 0.55 - dz * bend, y, z + dz * 0.55 + dx * bend, r * 0.62), (x + dx, y, z + dz, 0.004)], mat, 0.9)


def csm_ring(x, r, w=0.07, mat="trim", z=0.0, y=0.0):
    """A band round a barrel that lies along x."""
    tube([(x - w, y, z, r * 0.92), (x - w * 0.5, y, z, r), (x + w * 0.5, y, z, r), (x + w, y, z, r * 0.92)], mat, 1, n=12, ring=28)


def csm_star(x=0.0, z=0.0, r=1.0, mat="trim", y=0.0, w=0.075, crack=None):
    """The eight-pointed star: a ring and eight arrows."""
    n = 32
    tube([(x + 0.42 * r * math.cos(2 * math.pi * i / n), y, z + 0.42 * r * math.sin(2 * math.pi * i / n), w * r) for i in range(n + 1)], mat, 1, n=96)
    for i in range(8):
        a = math.pi * i / 4
        c, s = math.cos(a), math.sin(a)
        l = r if i % 2 == 0 else r * 0.88
        at = lambda u, v: (x + c * u - s * v, z + s * u + c * v)
        tube([at(0, 0)[:1] + (y,) + at(0, 0)[1:] + (w * r,), (at(l * 0.8, 0)[0], y, at(l * 0.8, 0)[1], w * r)], mat, 1, n=10)
        csm_slab([at(l * 0.70, -0.17 * r), at(l * 1.04, 0), at(l * 0.70, 0.17 * r), at(l * 0.76, 0)], 0.16 * r, mat, y, 0.02 * r)
    blob(x, y - 0.04 * r, z, 0.15 * r, 0.13 * r, 0.15 * r, mat)


def csm_skull(x=0.0, z=0.0, k=1.0, y=0.0, eyes="dark", mat="bone", jaw=True):
    """A skull from the front, about 2 k high."""
    blob(x, y, z + 0.28 * k, 0.60 * k, 0.55 * k, 0.56 * k, mat, 0, 0.02, 3)
    for s in (-1, 1):
        tube([(x + 0.50 * k * s, y - 0.20 * k, z + 0.12 * k, 0.16 * k), (x + 0.46 * k * s, y - 0.34 * k, z - 0.12 * k, 0.17 * k), (x + 0.20 * k * s, y - 0.44 * k, z - 0.26 * k, 0.13 * k)], mat, 0.9)
        tube([(x + 0.05 * k * s, y - 0.52 * k, z + 0.16 * k, 0.07 * k), (x + 0.28 * k * s, y - 0.52 * k, z + 0.28 * k, 0.11 * k), (x + 0.52 * k * s, y - 0.34 * k, z + 0.24 * k, 0.07 * k)], mat, 0.9)
        blob(x + 0.25 * k * s, y - 0.50 * k, z + 0.07 * k, 0.165 * k, 0.09 * k, 0.15 * k, "dark", 14 * s)
        if eyes == "glow":
            blob(x + 0.25 * k * s, y - 0.60 * k, z + 0.06 * k, 0.095 * k, 0.05 * k, 0.075 * k, "glow", 14 * s)
        tube([(x + 0.045 * k * s, y - 0.60 * k, z - 0.05 * k, 0.03 * k), (x + 0.075 * k * s, y - 0.60 * k, z - 0.18 * k, 0.045 * k)], "dark", 1)
    tube([(x - 0.30 * k, y - 0.34 * k, z - 0.36 * k, 0.13 * k), (x, y - 0.44 * k, z - 0.36 * k, 0.15 * k), (x + 0.30 * k, y - 0.34 * k, z - 0.36 * k, 0.13 * k)], mat, 1)
    for i in range(6):
        u = (-0.25 + 0.10 * i) * k
        tube([(x + u, y - 0.52 * k, z - 0.36 * k, 0.048 * k), (x + u, y - 0.54 * k, z - 0.56 * k, 0.036 * k)], mat, 1)
    if jaw:
        tube([(x - 0.42 * k, y - 0.20 * k, z - 0.30 * k, 0.11 * k), (x - 0.34 * k, y - 0.34 * k, z - 0.66 * k, 0.13 * k), (x, y - 0.44 * k, z - 0.76 * k, 0.15 * k), (x + 0.34 * k, y - 0.34 * k, z - 0.66 * k, 0.13 * k), (x + 0.42 * k, y - 0.20 * k, z - 0.30 * k, 0.11 * k)], mat, 1)


def csm_horn(s, x=0.42, z=0.30, k=1.0, mat="bone", y=0.0, up=1.0):
    """A ram's or bull's horn to one side."""
    tube([(x * s * k, y, z * k, 0.17 * k), ((x + 0.36) * s * k, y, (z + 0.06) * k, 0.16 * k), ((x + 0.52) * s * k, y, (z + 0.38 * up) * k, 0.11 * k), ((x + 0.34) * s * k, y, (z + 0.80 * up) * k, 0.004)], mat, 1, ribs=7, rib=0.12)


def csm_helmet():
    """A horned helmet from the front: dome, brow, two burning eyes, a grille of teeth."""
    blob(0, 0.05, 0.22, 0.52, 0.50, 0.54, "main", 0, 0.02, 2)
    plate([(-0.34, 0.12), (0.34, 0.12), (0.40, -0.20), (0.26, -0.70), (0.0, -0.84), (-0.26, -0.70), (-0.40, -0.20)], 0.26, "main", -0.26, 0.10)
    tube([(0, -0.34, 0.66, 0.05), (0, -0.52, 0.30, 0.09), (0, -0.58, 0.04, 0.09), (0, -0.62, -0.18, 0.05)], "trim", 0.8)
    for s in (-1, 1):
        csm_horn(s)
        tube([(0.05 * s, -0.56, 0.12, 0.07), (0.26 * s, -0.52, 0.20, 0.10), (0.48 * s, -0.30, 0.26, 0.06)], "trim", 0.8)
        blob(0.23 * s, -0.54, 0.02, 0.16, 0.08, 0.075, "glow", 18 * s)
        tube([(0.48 * s, -0.10, 0.02, 0.13), (0.46 * s, -0.20, -0.34, 0.12), (0.34 * s, -0.30, -0.62, 0.05)], "main", 1)
        for x in (0.07, 0.19):
            tube([(x * s, -0.56, -0.26, 0.045), (x * 0.9 * s, -0.54, -0.60, 0.035)], "trim", 1)


# guns: the muzzle is on the left, wide = -2..2


def csm_body(x0=-0.10, x1=1.25, z0=-0.30, z1=0.34, star=True):
    """What their guns share: a heavy receiver with a gold frame, grip, a spike at the back."""
    csm_slab([(x0, z0), (x1 - 0.22, z0), (x1, z0 + 0.20), (x1, z1 - 0.10), (x1 - 0.14, z1), (x0 + 0.12, z1), (x0, z1 - 0.12)], 0.50)
    csm_box(x0 + 0.04, z1 - 0.10, x1 - 0.14, z1 + 0.02, 0.56, "trim", 0, 0.03)
    csm_box(x0 + 0.04, z0 - 0.03, x1 - 0.26, z0 + 0.08, 0.56, "trim", 0, 0.03)
    tube([(x1 - 0.40, 0, z0, 0.15), (x1 - 0.28, 0, z0 - 0.30, 0.14), (x1 - 0.14, 0, z0 - 0.58, 0.13)], "dark", 0.9, ribs=4, rib=0.18)
    csm_spike(x1 - 0.05, 0.02, 0.62, 0.02, 0.17)
    if star:
        csm_star((x0 + x1) / 2 - 0.02, (z0 + z1) / 2, 0.24, "trim", -0.28, 0.12)


def csm_vents(x0, x1, z, r, n):
    """A perforated barrel sleeve."""
    tube([(x0, 0, z, r), (x1, 0, z, r)], "main", 1, n=12, ring=28)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        blob(x, -r, z, abs(x1 - x0) / n * 0.30, 0.05, r * 0.42, "dark")


def csm_autocannon():
    """The reaper autocannon: two long barrels, a drum, spikes on the shroud."""
    csm_body(0.10, 1.40, -0.34, 0.40, False)
    for z in (0.19, -0.13):
        tube([(0.16, 0, z, 0.155), (-0.70, 0, z, 0.135), (-1.62, 0, z, 0.125)], "main", 1, n=40)
        tube([(-1.60, 0, z, 0.13), (-1.68, 0, z, 0.19), (-1.86, 0, z, 0.19), (-1.94, 0, z, 0.15)], "trim", 1, n=16)
        blob(-1.95, 0, z, 0.03, 0.10, 0.10, "dark")
    for x in (-0.20, -0.72, -1.24):
        csm_box(x - 0.07, -0.34, x + 0.07, 0.40, 0.42, "trim", 0, 0.03)
    for x in (-0.46, -0.98):
        csm_spike(x, 0.36, -0.16, 0.36, 0.09)
    tube([(0.55, -0.34, -0.40, 0.36), (0.55, 0.20, -0.40, 0.36)], "main", 1, n=8, ring=32)
    csm_star(0.55, -0.40, 0.25, "trim", -0.40, 0.12)
    blob(0.84, -0.28, 0.14, 0.22, 0.05, 0.09, "glow")


def csm_autocannon_up():
    placed(csm_autocannon, 0, 0, 0.62, 32)


def csm_coil(x, r, w=0.06):
    csm_ring(x, r, w, "main")
    csm_ring(x - w * 1.9, r * 0.84, w * 0.55, "glow")


def csm_plasma_cannon():
    """A plasma cannon: glowing coils and a ball at the mouth."""
    csm_body(0.35, 1.50, -0.36, 0.42)
    tube([(0.40, 0, 0.02, 0.30), (-1.10, 0, 0.02, 0.24)], "dark", 1, n=12)
    for x, r in ((0.16, 0.46), (-0.16, 0.44), (-0.48, 0.42), (-0.80, 0.40)):
        csm_ring(x, r, 0.10, "main", 0.02)
        csm_ring(x - 0.16, r * 0.80, 0.05, "glow", 0.02)
    for s in (1, -1):
        csm_slab([(-0.90, 0.16 * s), (-0.96, 0.46 * s), (-1.50, 0.50 * s), (-1.90, 0.24 * s), (-1.46, 0.28 * s), (-1.10, 0.14 * s)], 0.30, "trim")
    blob(-1.38, 0, 0.02, 0.30, 0.26, 0.27, "glow")
    csm_box(0.30, -0.46, 0.42, 0.52, 0.60, "trim", 0, 0.03)


def csm_lascannon():
    """The hexfire gun of the Havocs: a long square barrel with a burning rune."""
    csm_body(0.20, 1.50, -0.34, 0.42, False)
    csm_box(-1.20, -0.17, 0.30, 0.25, 0.38)
    csm_box(-1.12, 0.17, 0.26, 0.29, 0.42, "trim", 0, 0.025)
    for x in (-1.26, -0.70, -0.14):
        csm_box(x - 0.08, -0.26, x + 0.08, 0.34, 0.46, "trim", 0, 0.03)
    tube([(-1.24, 0, 0.04, 0.17), (-1.66, 0, 0.04, 0.17), (-1.70, 0, 0.04, 0.23), (-1.92, 0, 0.04, 0.23)], "main", 1, n=20)
    blob(-1.93, 0, 0.04, 0.05, 0.13, 0.13, "glow")
    # the rune: a split diamond with two hooks, no letter
    for a, b in (((0.78, 0.34), (0.98, 0.10)), ((0.98, 0.10), (0.78, -0.12)), ((0.78, -0.12), (0.58, 0.10)), ((0.58, 0.10), (0.78, 0.34)), ((0.78, 0.36), (0.78, -0.28)), ((0.78, -0.26), (0.98, -0.16)), ((0.78, -0.26), (0.58, -0.16))):
        tube([(a[0], -0.30, a[1], 0.042), (b[0], -0.30, b[1], 0.042)], "glow", 1, n=6)
    for x in (-0.98, -0.42):
        csm_spike(x, 0.28, -0.14, 0.38, 0.09)
    tube([(0.90, 0.10, -0.40, 0.09), (0.50, 0.10, -0.66, 0.09), (-0.10, 0.10, -0.50, 0.08), (-0.40, 0.10, -0.20, 0.07)], "dark", 1, ribs=9, rib=0.25)


def csm_blastmaster():
    """The blastmaster: amplifier, strings and a horn that screams."""
    csm_body(0.40, 1.50, -0.36, 0.42)
    tube([(0.45, 0, 0.02, 0.24), (-0.40, 0, 0.02, 0.21), (-0.90, 0, 0.02, 0.25), (-1.30, 0, 0.02, 0.46), (-1.50, 0, 0.02, 0.62)], "main", 1, n=40, ring=32)
    tube([(-1.44, 0, 0.02, 0.60), (-1.52, 0, 0.02, 0.68), (-1.58, 0, 0.02, 0.62)], "trim", 1, n=12, ring=32)
    for i, (x, h) in enumerate(((-1.70, 0.42), (-1.86, 0.62))):
        tube([(x + 0.12, -0.1, 0.02 + h, 0.025), (x - 0.06, -0.1, 0.02, 0.055), (x + 0.12, -0.1, 0.02 - h, 0.025)], "glow", 1)
    for x in (-0.60, -0.20, 0.20):
        csm_ring(x, 0.31, 0.06, "trim", 0.02)
    for x, z in ((0.20, 0.44), (-0.20, 0.50), (-0.60, 0.44)):
        tube([(x, 0, 0.26, 0.05), (x, 0, z + 0.12, 0.05)], "trim", 1, n=6)
        blob(x, 0, z + 0.18, 0.10, 0.10, 0.10, "main")
    for z in (0.10, -0.04):
        tube([(0.30, -0.24, z, 0.025), (-0.80, -0.26, z, 0.025)], "glow", 1, n=6)


def csm_magazine(x, k=1.0, z=-0.28):
    csm_slab([(x - 0.17 * k, z), (x + 0.17 * k, z), (x + 0.06 * k, z - 0.62 * k), (x - 0.30 * k, z - 0.56 * k)], 0.30, "main")
    csm_slab([(x - 0.31 * k, z - 0.50 * k), (x + 0.10 * k, z - 0.56 * k), (x + 0.07 * k, z - 0.68 * k), (x - 0.35 * k, z - 0.62 * k)], 0.36, "trim", 0, 0.025)


def csm_bolter():
    """A bolter that fires fast: short, two barrels, a drum."""
    csm_body(-0.45, 1.20, -0.30, 0.42, False)
    csm_vents(-0.45, -1.35, 0.17, 0.20, 3)
    tube([(-1.30, 0, 0.17, 0.21), (-1.40, 0, 0.17, 0.25), (-1.62, 0, 0.17, 0.25), (-1.70, 0, 0.17, 0.20)], "trim", 1, n=16)
    blob(-1.71, 0, 0.17, 0.03, 0.13, 0.13, "dark")
    tube([(-0.45, 0, -0.16, 0.10), (-1.20, 0, -0.16, 0.09)], "main", 1, n=8)
    tube([(0.02, -0.30, -0.46, 0.38), (0.02, 0.18, -0.46, 0.38)], "main", 1, n=8, ring=32)
    tube([(0.02, -0.32, -0.46, 0.24), (0.02, -0.35, -0.46, 0.24)], "trim", 1, n=6, ring=32)
    csm_spike(-0.80, 0.34, -0.20, 0.34, 0.10)
    csm_skull(0.36, 0.08, 0.25, -0.26)
    blob(0.90, -0.27, 0.10, 0.12, 0.05, 0.08, "glow")


def csm_bolter_long():
    """A bolter for the long shot: one slim barrel, a scope."""
    csm_body(-0.10, 1.35, -0.28, 0.34)
    csm_box(-0.85, -0.14, 0.0, 0.24, 0.34)
    csm_box(-0.80, 0.16, -0.02, 0.27, 0.38, "trim", 0, 0.025)
    tube([(-0.80, 0, 0.05, 0.105), (-1.60, 0, 0.05, 0.10)], "main", 1, n=8)
    tube([(-1.58, 0, 0.05, 0.11), (-1.64, 0, 0.05, 0.17), (-1.88, 0, 0.05, 0.17), (-1.94, 0, 0.05, 0.12)], "trim", 1, n=16)
    csm_magazine(0.22, 0.9)
    for x in (0.10, 0.70):
        csm_box(x - 0.05, 0.32, x + 0.05, 0.52, 0.14, "trim", 0, 0.02)
    tube([(1.06, 0, 0.62, 0.12), (0.92, 0, 0.62, 0.15), (0.0, 0, 0.62, 0.13), (-0.12, 0, 0.62, 0.20), (-0.30, 0, 0.62, 0.20)], "main", 1, n=30)
    blob(-0.31, 0, 0.62, 0.04, 0.14, 0.14, "glow")


def csm_grenades():
    """A grenade launcher: a wide tube, a revolving drum."""
    def gun():
        csm_body(0.10, 1.35, -0.32, 0.36)
        for a in range(6):
            w = 2 * math.pi * a / 6
            tube([(0.05, -0.27 * math.cos(w), 0.02 + 0.27 * math.sin(w), 0.17), (-0.50, -0.27 * math.cos(w), 0.02 + 0.27 * math.sin(w), 0.17)], "main", 1, n=8)
        csm_ring(-0.24, 0.47, 0.07, "trim", 0.02)
        tube([(-0.50, 0, 0.12, 0.25), (-1.35, 0, 0.12, 0.24), (-1.42, 0, 0.12, 0.32), (-1.66, 0, 0.12, 0.32)], "main", 1, n=24)
        csm_ring(-1.56, 0.36, 0.06, "trim", 0.12)
        blob(-1.67, 0, 0.12, 0.04, 0.22, 0.22, "glow")
        csm_ring(-0.80, 0.29, 0.05, "trim", 0.12)
    placed(gun, 0, 0, 0.62, 32)


def csm_flames(x, z=0.0, k=1.0):
    """Fire out of a nozzle on the right of it."""
    for z1, l, r in ((0.0, 1.10, 0.24), (0.34, 0.80, 0.17), (-0.32, 0.84, 0.17), (0.15, 0.98, 0.15)):
        tube([(x, 0.02, z + z1 * 0.15 * k, 0.08 * k), (x - 0.34 * l * k, 0.02, z + z1 * 0.7 * k, r * k), (x - 0.68 * l * k, 0.02, z + z1 * k, r * 0.75 * k), (x - l * k, 0.02, z + (z1 * 1.5 + 0.10) * k, 0.004)], "glow", 0.8)


def csm_nozzle(x, z=0.0, k=1.0):
    tube([(x + 0.60 * k, 0, z, 0.20 * k), (x + 0.16 * k, 0, z, 0.17 * k), (x + 0.10 * k, 0, z, 0.27 * k), (x - 0.06 * k, 0, z, 0.27 * k), (x - 0.12 * k, 0, z, 0.19 * k)], "main", 1, n=30)
    csm_ring(x + 0.02 * k, 0.30 * k, 0.05 * k, "trim", z)


def csm_flamer():
    """A heavy flamer: tank, pipes, a jaw round the nozzle."""
    csm_body(0.25, 1.45, -0.34, 0.40)
    csm_nozzle(-0.62, 0.02)
    csm_box(-0.24, -0.20, 0.30, 0.24, 0.40)
    for s in (1, -1):
        csm_slab([(-0.30, 0.20 * s), (-0.50, 0.46 * s), (-0.92, 0.44 * s), (-1.16, 0.22 * s), (-0.80, 0.28 * s)], 0.26, "trim")
    csm_flames(-0.72, 0.02)
    tube([(0.80, 0.0, -0.44, 0.02), (0.72, 0.0, -0.46, 0.22), (-0.02, 0.0, -0.46, 0.22), (-0.10, 0, -0.46, 0.02)], "dark", 1)
    for x in (0.08, 0.56):
        csm_ring(x, 0.25, 0.04, "trim", -0.46)


def csm_flamer_twin():
    """Two of them on one mount."""
    csm_box(0.55, -0.62, 1.45, 0.62, 0.55)
    csm_box(0.48, -0.70, 0.62, 0.70, 0.62, "trim", 0, 0.03)
    csm_star(1.02, 0.0, 0.42, "trim", -0.32, 0.10)
    for z in (0.40, -0.40):
        tube([(0.60, 0, z, 0.24), (0.0, 0, z, 0.21)], "main", 1, n=8)
        csm_ring(0.30, 0.28, 0.05, "trim", z)
        csm_nozzle(-0.55, z, 0.95)
        csm_flames(-0.64, z, 0.95)
    csm_spike(1.40, 0.42, 0.50, 0.26, 0.13)
    csm_spike(1.40, -0.42, 0.50, -0.26, 0.13)


def csm_turret_gun():
    """The Predator's turret: a long autocannon out of a squat, spiked turret."""
    csm_slab([(0.05, -0.52), (1.60, -0.52), (1.78, -0.20), (1.50, 0.40), (0.42, 0.48), (0.05, 0.12)], 0.80)
    csm_slab([(0.0, -0.60), (1.66, -0.60), (1.72, -0.46), (0.0, -0.46)], 0.90, "trim", 0, 0.03)
    csm_star(0.98, -0.02, 0.36, "trim", -0.44, 0.10)
    csm_box(-0.30, -0.28, 0.12, 0.16, 0.50, "trim", 0, 0.04)
    tube([(-0.20, 0, -0.06, 0.20), (-0.62, 0, -0.06, 0.18), (-0.66, 0, -0.06, 0.13), (-1.50, 0, -0.06, 0.12)], "main", 1, n=30)
    tube([(-1.46, 0, -0.06, 0.13), (-1.54, 0, -0.06, 0.21), (-1.84, 0, -0.06, 0.21), (-1.94, 0, -0.06, 0.15)], "trim", 1, n=16)
    for x in (0.56, 0.96, 1.36):
        csm_spike(x, 0.40, 0.05, 0.42, 0.10, "bone")
    blob(0.40, -0.42, 0.10, 0.13, 0.05, 0.06, "glow", 30)


def csm_demolisher():
    """The Vindicator's gun: short, very wide, a skull over the breech."""
    csm_slab([(0.45, -0.72), (1.70, -0.72), (1.80, -0.10), (1.40, 0.62), (0.45, 0.72)], 0.90)
    csm_slab([(0.36, -0.80), (0.56, -0.80), (0.56, 0.80), (0.36, 0.80)], 1.0, "trim", 0, 0.04)
    tube([(0.45, 0, 0, 0.56), (-0.60, 0, 0, 0.50), (-0.64, 0, 0, 0.66), (-1.16, 0, 0, 0.66), (-1.22, 0, 0, 0.56)], "main", 1, n=50, ring=36)
    csm_ring(-0.90, 0.72, 0.08, "trim")
    csm_ring(0.02, 0.60, 0.06, "trim")
    for a, l in ((0, 0.62), (22, 0.48), (-22, 0.48), (42, 0.34), (-42, 0.34)):
        w = math.radians(180 + a)
        tube([(-1.20, 0, 0.42 * math.sin(math.radians(a)), 0.17), (-1.20 + l * 0.5 * math.cos(w), 0, 0.42 * math.sin(math.radians(a)) - l * 0.5 * math.sin(w), 0.12), (-1.20 + l * 1.15 * math.cos(w), 0, 0.42 * math.sin(math.radians(a)) - l * 1.1 * math.sin(w), 0.004)], "glow", 1)
    csm_skull(1.10, 0.06, 0.40, -0.48, "glow")


def csm_twin_las():
    """The Land Raider's twin lascannon."""
    csm_slab([(0.35, -0.60), (1.45, -0.60), (1.70, -0.30), (1.70, 0.30), (1.45, 0.60), (0.35, 0.60)], 0.70)
    csm_box(0.26, -0.68, 0.42, 0.68, 0.80, "trim", 0, 0.03)
    csm_star(1.02, 0.0, 0.42, "trim", -0.38, 0.10)
    for z in (0.34, -0.34):
        csm_box(-0.95, z - 0.17, 0.35, z + 0.17, 0.36)
        for x in (-0.95, -0.40, 0.10):
            csm_box(x - 0.07, z - 0.23, x + 0.07, z + 0.23, 0.44, "trim", 0, 0.03)
        tube([(-0.95, 0, z, 0.13), (-1.46, 0, z, 0.13), (-1.50, 0, z, 0.19), (-1.72, 0, z, 0.19)], "main", 1, n=20)
        tube([(-1.66, -0.02, z, 0.11), (-1.80, -0.02, z, 0.12), (-1.98, -0.02, z, 0.02)], "glow", 1)


def csm_destroyer():
    """The Land Raider's plasma destroyer: three coils over a furnace, a wide mouth."""
    csm_slab([(0.45, -0.66), (1.60, -0.66), (1.80, -0.30), (1.60, 0.62), (0.45, 0.66)], 0.80)
    csm_box(0.36, -0.74, 0.52, 0.74, 0.90, "trim", 0, 0.03)
    blob(1.06, -0.36, -0.02, 0.36, 0.14, 0.34, "glow")
    for x in (0.84, 1.06, 1.28):
        tube([(x, -0.44, 0.34, 0.045), (x, -0.54, -0.02, 0.045), (x, -0.44, -0.38, 0.045)], "main", 1, n=12)
    tube([(0.45, 0, 0, 0.36), (-0.95, 0, 0, 0.30)], "dark", 1, n=8)
    for x, r in ((0.20, 0.58), (-0.22, 0.55), (-0.64, 0.52)):
        csm_ring(x, r, 0.13, "main")
        csm_ring(x - 0.21, r * 0.78, 0.06, "glow")
    tube([(-0.86, 0, 0, 0.42), (-1.20, 0, 0, 0.44), (-1.40, 0, 0, 0.56), (-1.52, 0, 0, 0.58)], "main", 1, n=24, ring=32)
    csm_ring(-1.48, 0.62, 0.06, "trim")
    blob(-1.62, 0, 0, 0.26, 0.40, 0.40, "glow")


def csm_hellfire():
    """The tower's flamers: a daemon's head with fire in its mouth, a nozzle on each side."""
    csm_slab([(0.62, -0.60), (1.70, -0.72), (1.86, 0.0), (1.70, 0.72), (0.62, 0.60)], 0.80)
    csm_star(1.24, 0.0, 0.44, "trim", -0.44, 0.10)
    csm_box(0.54, -0.72, 0.70, 0.72, 0.90, "trim", 0, 0.03)
    for z in (0.42, -0.42):
        tube([(0.60, 0, z, 0.27), (0.10, 0, z, 0.24)], "main", 1, n=8)
        csm_nozzle(-0.30, z, 1.05)
    csm_flames(-0.42, 0.40, 1.35)
    csm_flames(-0.42, -0.40, 1.35)
    csm_flames(-0.20, 0.0, 1.60)
    for z in (0.62, -0.62):
        csm_spike(0.30, z, -0.40, 0.30 if z > 0 else -0.30, 0.13)


def csm_missiles(star=True):
    """The turret's missile launcher: six tubes, one missile leaving. star=False for a pack that is not Chaos."""
    csm_slab([(-0.05, -0.62), (1.40, -0.62), (1.62, -0.36), (1.62, 0.36), (1.40, 0.62), (-0.05, 0.62)], 0.80)
    csm_box(-0.16, -0.72, 0.04, 0.72, 0.90, "trim", 0, 0.035)
    if star:
        csm_star(0.80, 0.0, 0.42, "trim", -0.44, 0.10)
    for z in (0.40, 0.0, -0.40):
        tube([(-0.05, 0, z, 0.18), (-0.36, 0, z, 0.18)], "main", 1, n=6)
        blob(-0.37, 0, z, 0.03, 0.13, 0.13, "dark")
    for z, x in ((0.40, -0.98), (-0.40, -0.50)):
        tube([(x + 0.46, 0, z, 0.11), (x, 0, z, 0.12), (x - 0.42, 0, z, 0.12), (x - 0.66, 0, z, 0.10), (x - 0.92, 0, z, 0.004)], "bone", 1, n=30)
        csm_ring(x - 0.30, 0.14, 0.05, "trim", z)
        for s in (1, -1):
            csm_slab([(x + 0.44, z + 0.08 * s), (x + 0.56, z + 0.26 * s), (x + 0.40, z + 0.26 * s), (x + 0.16, z + 0.08 * s)], 0.06, "trim", 0, 0.012)
        tube([(x + 0.44, 0, z, 0.10), (x + 0.62, 0, z, 0.09), (x + 0.92, 0, z, 0.004)], "glow", 1)


# blades and mauls


def csm_hilt(x, z=0.0, k=1.0):
    """A sword's grip that goes right from x, a pair of horns as guard."""
    tube([(x, 0, z, 0.10 * k), (x + 0.62 * k, 0, z, 0.09 * k)], "dark", 1, ribs=7, rib=0.25)
    csm_skull(x + 0.76 * k, z + 0.02 * k, 0.20 * k)
    for s in (1, -1):
        tube([(x + 0.02, -0.02, z, 0.13 * k), (x - 0.02 * k, -0.02, z + 0.26 * s * k, 0.11 * k), (x - 0.22 * k, -0.02, z + 0.46 * s * k, 0.004)], "trim", 0.9)


def csm_daemon_blade():
    """A daemon blade: wide, notched, a burning eye in it."""
    csm_hilt(1.02)
    csm_slab([(1.04, 0.24), (0.55, 0.30), (0.42, 0.44), (0.24, 0.30), (-0.30, 0.32), (-0.42, 0.46), (-0.60, 0.31), (-1.20, 0.27), (-1.96, -0.14), (-1.16, -0.22), (-0.72, -0.24), (-0.58, -0.38), (-0.42, -0.25), (0.20, -0.25), (0.36, -0.38), (0.50, -0.25), (1.04, -0.22)], 0.14, "main", 0, 0.045)
    tube([(0.98, -0.08, 0.02, 0.07), (0.0, -0.09, 0.03, 0.06), (-1.0, -0.08, 0.02, 0.045), (-1.72, -0.05, -0.08, 0.004)], "glow", 0.7)
    blob(0.62, -0.10, 0.02, 0.27, 0.11, 0.20, "trim")
    blob(0.62, -0.20, 0.02, 0.17, 0.06, 0.12, "glow")
    blob(0.62, -0.26, 0.02, 0.045, 0.04, 0.10, "dark")


def csm_daemon_maul():
    """A daemon maul: a horned skull in a cage of spikes."""
    tube([(1.95, 0, 0, 0.09), (-0.40, 0, 0, 0.10)], "dark", 1, ribs=16, rib=0.18, n=90)
    csm_ring(1.20, 0.16, 0.05)
    csm_ring(0.30, 0.17, 0.05)
    csm_spike(1.86, 0, 0.16, 0, 0.13)
    csm_box(-1.42, -0.46, -0.42, 0.46, 0.80, "main", 0, 0.12)
    csm_box(-0.52, -0.54, -0.36, 0.54, 0.90, "trim", 0, 0.04)
    csm_box(-1.50, -0.54, -1.34, 0.54, 0.90, "trim", 0, 0.04)
    for x in (-1.16, -0.72):
        for s in (1, -1):
            csm_spike(x, 0.44 * s, -0.04, 0.46 * s, 0.15)
    for z in (0.28, -0.28):
        csm_spike(-1.46, z, -0.48, z * 0.3, 0.15)
    csm_skull(-0.94, 0.04, 0.42, -0.36, "glow")


def csm_sword_up():
    """A power sword, point up."""
    csm_slab([(-0.13, -0.36), (0.13, -0.36), (0.15, 0.62), (0.0, 0.98), (-0.15, 0.62)], 0.10, "bone", 0, 0.04)
    tube([(0, -0.07, -0.30, 0.03), (0, -0.07, 0.60, 0.025)], "glow", 1, n=6)
    for s in (1, -1):
        tube([(0, -0.03, -0.40, 0.09), (0.26 * s, -0.03, -0.40, 0.08), (0.42 * s, -0.03, -0.22, 0.004)], "trim", 1)
    tube([(0, 0, -0.44, 0.07), (0, 0, -0.84, 0.065)], "dark", 1, ribs=5, rib=0.25)
    blob(0, 0, -0.90, 0.10, 0.10, 0.10, "trim")


def csm_maul_up():
    """A power maul, head up."""
    tube([(0, 0, -0.96, 0.065), (0, 0, 0.30, 0.07)], "dark", 1, ribs=10, rib=0.18, n=60)
    blob(0, 0, -0.96, 0.10, 0.10, 0.10, "trim")
    csm_box(-0.24, 0.26, 0.24, 0.84, 0.46, "main", 0, 0.07)
    for s in (1, -1):
        csm_spike(0.20 * s, 0.68, 0.32 * s, 0.06, 0.10)
        csm_spike(0.20 * s, 0.42, 0.32 * s, -0.04, 0.10)
        tube([(0.10 * s, -0.27, 0.36, 0.025), (0.10 * s, -0.27, 0.74, 0.025)], "glow", 1, n=6)
    csm_spike(0, 0.80, 0, 0.32, 0.12)


def csm_pistol(glow="none"):
    """A heavy pistol, the muzzle up left."""
    def gun():
        csm_slab([(-0.55, -0.12), (0.70, -0.12), (0.82, 0.10), (0.70, 0.42), (-0.55, 0.42)], 0.44)
        csm_box(-0.52, 0.32, 0.66, 0.46, 0.50, "trim", 0, 0.03)
        csm_slab([(0.34, -0.10), (0.74, -0.10), (0.96, -0.80), (0.58, -0.84)], 0.34, "dark")
        csm_slab([(0.55, -0.78), (1.00, -0.74), (0.98, -0.92), (0.54, -0.94)], 0.40, "trim", 0, 0.03)
        if glow != "plasma":
            csm_slab([(-0.12, -0.10), (0.20, -0.10), (0.12, -0.62), (-0.24, -0.58)], 0.30)
            csm_slab([(-0.27, -0.54), (0.16, -0.58), (0.14, -0.70), (-0.29, -0.66)], 0.36, "trim", 0, 0.025)
            tube([(-0.55, 0, 0.16, 0.19), (-1.02, 0, 0.16, 0.18), (-1.06, 0, 0.16, 0.24), (-1.28, 0, 0.16, 0.24)], "main", 1, n=24)
            csm_ring(-1.18, 0.27, 0.05, "trim", 0.16)
            blob(-1.29, 0, 0.16, 0.04, 0.15, 0.15, "glow" if glow == "cursed" else "dark")
        else:
            tube([(-0.55, 0, 0.14, 0.20), (-1.10, 0, 0.14, 0.17)], "dark", 1, n=6)
            for x in (-0.62, -0.84, -1.06):
                csm_ring(x, 0.27, 0.06, "main", 0.14)
                csm_ring(x - 0.11, 0.22, 0.035, "glow", 0.14)
            blob(-1.30, 0, 0.14, 0.24, 0.20, 0.20, "glow")
            blob(-0.10, -0.24, 0.12, 0.30, 0.08, 0.13, "glow")
        csm_spike(0.74, 0.30, 0.34, 0.20, 0.10)
        if glow == "none":
            csm_star(0.12, 0.14, 0.20, "trim", -0.25, 0.13)
        if glow == "cursed":
            for a, b in (((-0.30, 0.02), (-0.10, 0.24)), ((-0.10, 0.24), (0.10, 0.02)), ((0.10, 0.02), (0.30, 0.24)), ((0.30, 0.24), (0.50, 0.02))):
                tube([(a[0], -0.25, a[1], 0.045), (b[0], -0.25, b[1], 0.045)], "glow", 1, n=6)
    placed(gun, 0.10, 0.10, 0.80, 22)


def csm_pistol_cursed():
    csm_pistol("cursed")


def csm_pistol_warpfire():
    csm_pistol("plasma")


def csm_sgt_maul():
    """The champion's maul and plasma pistol."""
    placed(csm_maul_up, 0.36, 0.06, 0.98, -26, 0.4)
    placed(csm_pistol_warpfire, -0.26, -0.30, 0.68, 0, -0.5)


def csm_sgt_sword():
    """The champion's sword and hand flamer."""
    placed(csm_sword_up, 0.36, 0.06, 1.0, -26, 0.4)

    def flamer():
        csm_slab([(-0.40, -0.12), (0.62, -0.12), (0.70, 0.30), (-0.40, 0.34)], 0.40)
        csm_box(-0.36, 0.26, 0.62, 0.38, 0.46, "trim", 0, 0.03)
        csm_slab([(0.30, -0.10), (0.64, -0.10), (0.84, -0.74), (0.50, -0.78)], 0.30, "dark")
        csm_nozzle(-0.62, 0.12, 0.8)
        csm_flames(-0.70, 0.12, 0.85)
        blob(-0.02, 0, -0.26, 0.26, 0.22, 0.20, "dark")
        csm_ring(-0.02, 0.22, 0.04, "trim", -0.26)
    placed(flamer, -0.02, -0.30, 0.74, 22, -0.5)


def csm_sonic_pistol():
    """The noise champion's pistol: its muzzle is a horn."""
    def gun():
        csm_slab([(-0.40, -0.12), (0.70, -0.12), (0.82, 0.10), (0.70, 0.42), (-0.40, 0.42)], 0.44)
        csm_box(-0.36, 0.32, 0.66, 0.46, 0.50, "trim", 0, 0.03)
        csm_slab([(0.34, -0.10), (0.74, -0.10), (0.96, -0.80), (0.58, -0.84)], 0.34, "dark")
        csm_slab([(0.55, -0.78), (1.00, -0.74), (0.98, -0.92), (0.54, -0.94)], 0.40, "trim", 0, 0.03)
        tube([(-0.36, 0, 0.14, 0.17), (-0.62, 0, 0.14, 0.15), (-0.86, 0, 0.14, 0.26), (-1.04, 0, 0.14, 0.44)], "main", 1, n=30, ring=32)
        csm_ring(-1.03, 0.47, 0.05, "trim", 0.14)
        for x, h in ((-1.20, 0.30), (-1.36, 0.46)):
            tube([(x + 0.10, -0.1, 0.14 + h, 0.03), (x - 0.05, -0.1, 0.14, 0.055), (x + 0.10, -0.1, 0.14 - h, 0.03)], "glow", 1)
        for x in (-0.16, 0.08, 0.32):
            blob(x, -0.24, 0.12, 0.08, 0.05, 0.08, "glow")
    placed(gun, 0.14, 0.10, 0.80, 22)


def csm_staff_head(k=1.0):
    csm_star(0, 0.44, 0.50, "trim", 0, 0.085)
    blob(0, -0.10, 0.44, 0.17, 0.14, 0.17, "glow")


def csm_staff():
    """The sorcerer's staff: a star with a burning eye."""
    def one():
        tube([(0, 0, -1.10, 0.06), (0, 0, 0.10, 0.075)], "dark", 1, ribs=12, rib=0.18, n=80)
        csm_spike(0, -1.06, 0, -0.24, 0.10)
        csm_staff_head()
        csm_box(-0.13, -0.14, 0.13, -0.02, 0.26, "trim", 0, 0.03)
        for s in (1, -1):
            tube([(0.05 * s, 0, -0.06, 0.08), (0.36 * s, 0, 0.0, 0.09), (0.56 * s, 0, 0.26, 0.004)], "bone", 1)
    placed(one, 0.16, 0.06, 0.92, -28)


def csm_chainsword():
    """A cursed chainsword: hooked teeth on both edges."""
    def one():
        csm_slab([(-0.20, -0.28), (0.20, -0.28), (0.22, 0.78), (0.10, 0.96), (-0.10, 0.96), (-0.22, 0.78)], 0.22, "main")
        csm_slab([(-0.09, -0.16), (0.09, -0.16), (0.09, 0.72), (-0.09, 0.72)], 0.28, "trim", 0, 0.025)
        for i in range(6):
            z = -0.14 + 0.19 * i
            for s in (1, -1):
                csm_spike(0.20 * s, z, 0.17 * s, 0.12 * s, 0.075, "bone")
        csm_spike(0, 0.92, 0.04, 0.22, 0.08, "bone")
        csm_box(-0.32, -0.52, 0.32, -0.26, 0.36, "trim", 0, 0.05)
        blob(0, -0.20, -0.39, 0.10, 0.05, 0.08, "glow")
        tube([(0, 0, -0.52, 0.09), (0, 0, -0.98, 0.08)], "dark", 1, ribs=5, rib=0.25)
        csm_skull(0, -1.06, 0.15)
    placed(one, 0.10, 0.04, 0.96, -32)


# points and buildings


def csm_post():
    """A taken point: a spiked iron pillar under the star, a skull on it."""
    csm_slab([(-0.62, -1.0), (0.62, -1.0), (0.48, -0.74), (-0.48, -0.74)], 0.80)
    csm_slab([(-0.30, -0.78), (0.30, -0.78), (0.20, 0.16), (-0.20, 0.16)], 0.50)
    csm_box(-0.36, -0.60, 0.36, -0.48, 0.60, "trim", 0, 0.03)
    csm_star(0, 0.50, 0.52, "trim", 0.10, 0.085)
    csm_skull(0, -0.08, 0.26, -0.24, "glow")
    for s in (1, -1):
        csm_spike(0.26 * s, -0.54, 0.62 * s, 0.34, 0.14, "trim", 0, 0.12 * s)
        csm_spike(0.50 * s, -0.84, 0.44 * s, 0.10, 0.12)


def csm_generator():
    """A tapped power point: plasma in an iron cage."""
    csm_slab([(-0.74, -1.0), (0.74, -1.0), (0.60, -0.62), (-0.60, -0.62)], 0.90)
    csm_box(-0.68, -0.70, 0.68, -0.56, 0.96, "trim", 0, 0.03)
    blob(0, 0, 0.02, 0.44, 0.40, 0.58, "glow")
    for x in (-0.40, 0.0, 0.40):
        tube([(x, -0.30, -0.62, 0.075), (x * 1.25, -0.46, 0.0, 0.07), (x * 0.9, -0.28, 0.62, 0.075)], "main", 1)
    csm_box(-0.50, 0.54, 0.50, 0.72, 0.80, "main", 0, 0.05)
    csm_box(-0.54, 0.50, 0.54, 0.58, 0.86, "trim", 0, 0.025)
    for x, h in ((-0.42, 0.36), (0.0, 0.46), (0.42, 0.36)):
        csm_spike(x, 0.68, x * 0.4, h, 0.12)
    for s in (1, -1):
        csm_spike(0.60 * s, -0.40, 0.36 * s, 0.56, 0.14, "trim", 0, 0.2 * s)


def csm_expand():
    """A building gets larger: a gate between two spiked towers, light in the door."""
    for s in (1, -1):
        csm_slab([(0.42 * s, -0.90), (0.94 * s, -0.90), (0.86 * s, 0.34), (0.48 * s, 0.34)], 0.60)
        csm_box(0.40 if s > 0 else -0.94, 0.28, 0.94 if s > 0 else -0.40, 0.42, 0.70, "trim", 0, 0.03)
        csm_spike(0.67 * s, 0.38, 0, 0.62, 0.20, "main")
        for x in (0.46, 0.88):
            csm_spike(x * s, 0.38, 0.03 * s, 0.34, 0.08)
    csm_slab([(-0.50, -0.90), (-0.50, 0.06), (0.0, 0.40), (0.50, 0.06), (0.50, -0.90), (0.30, -0.90), (0.30, -0.10), (0.0, 0.08), (-0.30, -0.10), (-0.30, -0.90)], 0.56)
    csm_box(-0.30, -0.90, 0.30, -0.04, 0.20, "glow", 0.10, 0.03)
    csm_star(0, 0.50, 0.36, "trim", -0.10, 0.10)
    csm_box(-1.0, -1.0, 1.0, -0.86, 0.80, "trim", 0, 0.03)


# commanders' lasting bonuses


def csm_thrive():
    """Every kill feeds him: a skull that drinks, drops falling into it."""
    csm_skull(0, -0.22, 0.86, 0, "glow")
    for s in (1, -1):
        csm_horn(s, 0.50, 0.02, 0.92)
    for x, z, r in ((0.0, 0.62, 0.17), (-0.26, 0.92, 0.10), (0.24, 0.98, 0.09)):
        tube([(x, -0.2, z + r * 2.2, 0.004), (x, -0.2, z + r * 0.8, r * 0.7), (x, -0.2, z, r), (x, -0.2, z - r * 0.9, r * 0.3)], "glow", 1)


def csm_fleshmetal():
    """Fleshmetal: a breastplate grown over living meat, an eye in it."""
    out = [(0.0, 0.48), (0.16, 0.52), (0.27, 0.82), (0.58, 0.74), (0.55, 0.46), (0.60, 0.30), (0.80, 0.18), (0.74, -0.22), (0.58, -0.58), (0.32, -0.78), (0.0, -0.88)]
    whole = out + [(-x, z) for x, z in out[-2:0:-1]]
    csm_slab([(x * 1.09, z * 1.09 - 0.01) for x, z in whole], 0.30, "trim", 0.10, 0.05)
    csm_slab(whole, 0.40, "main", 0.0, 0.07)
    for s in (1, -1):
        for z, k in ((-0.40, 1.0), (-0.62, 0.80)):
            tube([(0.05 * s, -0.22, z - 0.05, 0.05), (0.34 * k * s, -0.24, z, 0.055), (0.60 * k * s, -0.20, z + 0.12, 0.03)], "trim", 0.9)
        for pts in ([(0.22, 0.02), (0.44, 0.16), (0.42, 0.42), (0.40, 0.70)], [(0.24, -0.08), (0.48, -0.02), (0.72, 0.06)], [(0.14, -0.16), (0.22, -0.40), (0.10, -0.74)]):
            tube([(x * s, -0.26, z, 0.10 - 0.02 * i) for i, (x, z) in enumerate(pts)], "dark", 1, ribs=6, rib=0.25)
    blob(0, -0.24, 0.04, 0.38, 0.14, 0.30, "dark", 0, 0.08, 4)
    blob(0, -0.36, 0.04, 0.27, 0.08, 0.17, "glow")
    blob(0, -0.44, 0.04, 0.055, 0.04, 0.155, "dark")


def csm_hatred():
    """Ten thousand years of hatred: a fist round a burning blade."""
    placed(csm_sword_up, 0.0, 0.10, 1.0, 0, 0.2)
    for z, r in ((-0.30, 0.17), (-0.50, 0.18), (-0.70, 0.17)):
        tube([(-0.36, -0.16, z, r * 0.8), (-0.10, -0.26, z + 0.02, r), (0.26, -0.20, z, r * 0.86)], "main", 1)
    csm_slab([(-0.52, -0.94), (0.50, -0.94), (0.44, -0.78), (-0.44, -0.78)], 0.56, "trim", 0, 0.05)
    tube([(0.38, -0.20, -0.24, 0.13), (0.40, -0.24, -0.52, 0.14), (0.14, -0.34, -0.62, 0.11)], "main", 1)
    for s, x, h in ((1, 0.30, 0.70), (-1, 0.30, 0.62), (1, 0.52, 0.40), (-1, 0.52, 0.46)):
        tube([(x * 0.8 * s, 0.1, -0.16, 0.10), (x * 1.25 * s, 0.1, 0.12, 0.13), (x * 0.9 * s, 0.1, h * 0.75, 0.08), (x * 1.2 * s, 0.1, h * 1.2, 0.004)], "glow", 0.8)


def csm_litany_slaughter():
    """Hits harder in melee: a clawed gauntlet, its talons lit."""
    csm_slab([(-0.44, -0.98), (0.44, -0.98), (0.52, -0.36), (-0.52, -0.36)], 0.60)
    csm_box(-0.56, -0.44, 0.56, -0.30, 0.68, "trim", 0, 0.04)
    csm_box(-0.50, -0.92, 0.50, -0.82, 0.66, "trim", 0, 0.03)
    plate([(-0.42, -0.30), (0.42, -0.30), (0.48, 0.10), (0.30, 0.22), (-0.30, 0.22), (-0.48, 0.10)], 0.26, "main", -0.10, 0.12)
    for x, x1, h in ((-0.36, -0.56, 0.72), (-0.12, -0.18, 0.92), (0.12, 0.18, 0.92), (0.36, 0.56, 0.72)):
        tube([(x, -0.16, 0.10, 0.12), ((x + x1) / 2, -0.22, 0.32, 0.12), (x1, -0.20, h * 0.58, 0.10)], "main", 1)
        tube([(x1, -0.22, h * 0.52, 0.09), (x1 * 1.08, -0.24, h * 0.85, 0.07), (x1 * 0.86, -0.22, h * 1.12, 0.004)], "glow", 0.8, edge=0.3)
    csm_star(0, -0.66, 0.24, "trim", -0.32, 0.12)


def csm_litany_wrath():
    """Bursts into the melee: a horned head low, flames behind."""
    for x0, z0, x1, z1, r in ((-0.20, 0.50, 0.42, 1.10, 0.20), (0.10, 0.36, 0.86, 0.86, 0.26), (0.24, 0.0, 1.08, 0.42, 0.24), (0.20, -0.36, 0.96, -0.02, 0.19), (0.0, -0.66, 0.64, -0.44, 0.15)):
        tube([(x0, 0.5, z0, r * 0.8), ((x0 + x1) / 2 + 0.03, 0.5, (z0 + z1) / 2 - 0.08, r), (x0 * 0.2 + x1 * 0.8, 0.5, z0 * 0.2 + z1 * 0.8, r * 0.5), (x1, 0.5, z1, 0.004)], "glow", 0.6)
    placed(csm_helmet, -0.20, -0.16, 0.80, 24, -0.2)


def csm_defiance():
    """Will not die: a cracked skull bound in chains, its eyes still lit."""
    csm_skull(0, 0.10, 0.90, 0.0, "glow")
    tube([(0.10, -0.52, 0.86, 0.03), (0.02, -0.60, 0.66, 0.04), (0.14, -0.62, 0.52, 0.035), (0.06, -0.62, 0.38, 0.01)], "dark", 1)
    csm_links([(-1.0, 0.16), (-0.44, -0.20), (0.24, -0.62), (0.92, -0.92)], 0.15, "trim", -0.72)
    csm_links([(1.0, 0.16), (0.44, -0.20), (-0.24, -0.62), (-0.92, -0.92)], 0.15, "trim", -0.86)


def csm_fervour():
    """Finishes the wounded: a heart run through by a spike."""
    for s in (1, -1):
        tube([(0.04 * s, 0, -0.72, 0.10), (0.34 * s, 0, -0.24, 0.34), (0.32 * s, 0, 0.20, 0.36), (0.10 * s, 0, 0.26, 0.20)], "dark", 0.9)
    for s, x in ((1, 0.16), (-1, 0.22)):
        tube([(x * s, -0.05, 0.34, 0.12), (x * 1.5 * s, -0.05, 0.64, 0.11), (x * 2.2 * s, -0.05, 0.80, 0.10)], "dark", 1, ribs=3, rib=0.2)
    csm_slab([(0.86, 0.86), (0.98, 0.72), (-0.60, -0.60), (-0.98, -0.94), (-0.70, -0.50)], 0.12, "trim", -0.46, 0.035)
    blob(0.10, -0.46, 0.08, 0.17, 0.10, 0.13, "glow", -45)
    for x, z, r in ((-0.62, -0.30, 0.09), (-0.40, -0.84, 0.10), (0.36, -0.78, 0.08)):
        tube([(x, -0.4, z + r * 2.2, 0.004), (x, -0.4, z + r * 0.8, r * 0.7), (x, -0.4, z, r), (x, -0.4, z - r * 0.9, r * 0.3)], "glow", 1)


def csm_dread():
    """Fear all round: a screaming face with rays."""
    for i in range(12):
        a = 2 * math.pi * (i + 0.5) / 12
        c, s = math.cos(a), math.sin(a)
        tube([(0.66 * c, 0.3, 0.66 * s, 0.10), (0.84 * c, 0.3, 0.84 * s, 0.07), ((1.10 if i % 2 else 0.98) * c, 0.3, (1.10 if i % 2 else 0.98) * s, 0.004)], "glow", 0.8)
    csm_skull(0, 0.16, 0.74, 0, "glow", "bone", False)
    blob(0, -0.10, -0.40, 0.27, 0.16, 0.30, "dark")
    tube([(-0.34, -0.10, 0.0, 0.07), (-0.34, -0.20, -0.44, 0.09), (-0.20, -0.30, -0.74, 0.11), (0.20, -0.30, -0.74, 0.11), (0.34, -0.20, -0.44, 0.09), (0.34, -0.10, 0.0, 0.07)], "bone", 1, n=60)
    for x in (-0.15, -0.05, 0.05, 0.15):
        tube([(x, -0.40, -0.70, 0.042), (x, -0.42, -0.54, 0.03)], "bone", 1)


def csm_warband():
    """The champion's warband: three helmets."""
    placed(csm_helmet, -0.52, 0.28, 0.58, 0, 0.6)
    placed(csm_helmet, 0.52, 0.28, 0.58, 0, 0.6)
    placed(csm_helmet, 0, -0.22, 0.86, 0, -0.4)


def csm_hood():
    """A hooded head and shoulders, two eyes in the dark."""
    tube([(0, 0.05, 0.62, 0.05), (0, 0.02, 0.40, 0.30), (0, 0, 0.0, 0.42), (0, 0, -0.40, 0.52), (0, 0, -0.80, 0.62)], "dark", 0.8)
    blob(0, -0.30, 0.10, 0.21, 0.14, 0.28, "main")
    for s in (1, -1):
        blob(0.085 * s, -0.43, 0.10, 0.055, 0.03, 0.035, "glow", 14 * s)
        tube([(0, -0.24, 0.56, 0.04), (0.24 * s, -0.32, 0.22, 0.05), (0.26 * s, -0.36, -0.14, 0.05), (0.08 * s, -0.42, -0.42, 0.04)], "trim", 1)


def csm_warband_shroud():
    """The same under hoods: horns are all one sees of them."""
    def one():
        for s in (1, -1):
            csm_horn(s, 0.22, 0.34, 0.95, "bone", 0.1)
        csm_hood()
    placed(one, -0.50, 0.24, 0.70, 0, 0.4)
    placed(one, 0.50, 0.24, 0.70, 0, 0.4)
    placed(one, 0, -0.16, 1.05, 0, -0.4)


def csm_round():
    """A cursed shell, point up."""
    tube([(0, 0, -0.70, 0.26), (0, 0, -0.10, 0.26)], "trim", 1, n=8, ring=28)
    tube([(0, 0, -0.76, 0.30), (0, 0, -0.66, 0.30)], "trim", 1, n=6, ring=28)
    tube([(0, 0, -0.08, 0.24), (0, 0, 0.20, 0.23), (0, 0, 0.52, 0.15), (0, 0, 0.78, 0.004)], "main", 1, n=30, ring=28)
    csm_ring_z(0.02, 0.27)
    csm_skull(0, -0.38, 0.22, -0.18, "glow")


def csm_ring_z(z, r, w=0.05, mat="glow"):
    tube([(0, 0, z - w, r * 0.92), (0, 0, z, r), (0, 0, z + w, r * 0.92)], mat, 1, n=10, ring=28)


def csm_honed():
    """The killing shot, honed: one shell, three stars of light where it points."""
    placed(csm_round, 0.10, -0.10, 1.05, -34, 0)
    for x, z, k in ((0.78, 0.78, 0.34), (-0.60, 0.52, 0.24), (0.66, -0.60, 0.20)):
        for a in (0, 90, 180, 270):
            w = math.radians(a)
            tube([(x, -0.2, z, 0.10 * k * 2), (x + k * math.cos(w), -0.2, z + k * math.sin(w), 0.004)], "glow", 1)


def csm_raid():
    """The raid is planned: a map with a route and a dagger in it."""
    csm_slab([(-0.86, -0.62), (0.70, -0.80), (0.86, 0.46), (-0.72, 0.64)], 0.08, "bone", 0.10, 0.03)
    for pts in ([(-0.62, 0.36), (-0.30, 0.20), (-0.34, -0.10), (0.02, -0.18)], [(0.02, -0.18), (0.34, -0.22), (0.44, -0.50)]):
        tube([(x, 0.02, z, 0.035) for x, z in pts], "dark", 1)
    for x, z in ((-0.62, 0.38), (0.46, -0.54)):
        blob(x, -0.02, z, 0.10, 0.06, 0.10, "glow")

    def dagger():
        csm_slab([(-0.12, 0.10), (0.12, 0.10), (0.10, -0.40), (0.0, -0.66), (-0.10, -0.40)], 0.10, "main", 0, 0.035)
        for s in (1, -1):
            csm_spike(0.02 * s, 0.14, 0.34 * s, 0.10, 0.09)
        tube([(0, 0, 0.16, 0.085), (0, 0, 0.56, 0.08)], "dark", 1, ribs=5, rib=0.25)
        csm_skull(0, 0.70, 0.17)
    placed(dagger, 0.26, 0.34, 1.15, -30, -0.4)


def csm_mark():
    """Marked to die: a skull under a burning star of eight."""
    csm_star(0, 0, 0.98, "glow", 0.35, 0.055)
    csm_skull(0, 0.02, 0.62, -0.10)


def csm_omen():
    """Sees further: a burning eye in a ring of spikes."""
    for s in (1, -1):
        tube([(-0.90, 0, 0.0, 0.03), (-0.46, -0.1, 0.42 * s, 0.13), (0.0, -0.12, 0.56 * s, 0.15), (0.46, -0.1, 0.42 * s, 0.13), (0.90, 0, 0.0, 0.03)], "main", 1)
        tube([(-0.80, -0.12, 0.02 * s, 0.02), (-0.44, -0.24, 0.32 * s, 0.05), (0.0, -0.28, 0.42 * s, 0.055), (0.44, -0.24, 0.32 * s, 0.05), (0.80, -0.12, 0.02 * s, 0.02)], "trim", 1)
        for x, h in ((-0.46, 0.34), (0.0, 0.46), (0.46, 0.34)):
            csm_spike(x, (0.48 if x else 0.62) * s, x * 0.3, h * s, 0.11)
    blob(0, 0.12, 0, 0.72, 0.20, 0.40, "dark")
    blob(0, -0.08, 0, 0.31, 0.20, 0.31, "glow")
    blob(0, -0.27, 0, 0.065, 0.05, 0.24, "dark")


# stratagems


def csm_heldrake():
    """A heldrake diving, jaws open, fire in its throat."""
    # wings
    for s, k in ((1, 1.0), (-1, 0.86)):
        root = (0.34, 0.36)
        for i, (dx, dz) in enumerate(((0.10, 0.78), (0.42, 0.52), (0.58, 0.22))):
            x1, z1 = (root[0] + dx * k, root[1] + dz * k) if s > 0 else (root[0] - 0.30 - dz * k * 1.05, root[1] - 0.10 + dx * k * 0.75)
            tube([(root[0], 0.2, root[1], 0.10), ((root[0] + x1) / 2 + 0.05 * s, 0.2, (root[1] + z1) / 2 + 0.06, 0.09), (x1, 0.2, z1, 0.004)], "trim", 0.8)
        pts = [(0.30, 0.30), (0.46, 1.06), (0.66, 0.74), (0.84, 0.84), (0.84, 0.52), (1.0, 0.44), (0.62, 0.16)] if s > 0 else [(0.20, 0.44), (-0.76, 0.46), (-0.42, 0.62), (-0.52, 0.86), (-0.20, 0.78), (-0.06, 1.0), (0.24, 0.62)]
        csm_slab(pts, 0.06, "main", 0.28, 0.02)
    tube([(0.92, 0.1, 0.92, 0.02), (0.62, 0.05, 0.60, 0.17), (0.28, 0, 0.26, 0.25), (0.02, -0.05, 0.02, 0.19), (-0.12, -0.1, -0.12, 0.19)], "main", 1, ribs=6, rib=0.14)
    # head
    csm_slab([(0.10, 0.06), (-0.10, 0.16), (-0.40, -0.02), (-0.86, -0.40), (-0.58, -0.36), (-0.20, -0.22), (0.06, -0.16)], 0.34, "main", -0.2, 0.05)
    csm_slab([(0.14, -0.16), (-0.12, -0.36), (-0.34, -0.72), (-0.40, -0.92), (-0.12, -0.70), (0.18, -0.40)], 0.28, "main", -0.2, 0.05)
    for x, z, l in ((-0.70, -0.40, 0.20), (-0.50, -0.32, 0.20), (-0.30, -0.24, 0.18)):
        csm_spike(x, z, 0.06, -l, 0.05, "bone", -0.3)
    for x, z, l in ((-0.36, -0.76, 0.16), (-0.24, -0.58, 0.17), (-0.12, -0.42, 0.14)):
        csm_spike(x, z, -0.10, l, 0.045, "bone", -0.3)
    tube([(-0.06, -0.2, -0.24, 0.13), (-0.34, -0.2, -0.46, 0.15), (-0.66, -0.2, -0.70, 0.13), (-1.0, -0.2, -1.0, 0.004)], "glow", 0.8)
    blob(-0.24, -0.40, 0.02, 0.09, 0.05, 0.05, "glow", 36)
    for dx, dz in ((0.36, 0.16), (0.26, 0.34)):
        csm_spike(-0.06, 0.12, dx, dz, 0.09, "trim", -0.3)


def csm_warpstorm():
    """The sky torn open, a beam coming down."""
    n = 18
    for r, w, y in ((0.86, 0.10, 0.2), (0.62, 0.09, 0.1)):
        tube([(r * math.cos(2 * math.pi * i / n), y, 0.60 + 0.26 * r * math.sin(2 * math.pi * i / n) + 0.03 * (-1) ** i, w * (0.7 + 0.3 * (i % 3))) for i in range(n + 1)], "main", 1, n=90, ribs=9, rib=0.25)
    blob(0, 0.15, 0.60, 0.52, 0.20, 0.13, "glow")
    tube([(0, 0, 0.62, 0.30), (0, 0, 0.10, 0.20), (0, 0, -0.50, 0.17), (0, 0, -0.74, 0.30)], "glow", 1)
    for s in (1, -1):
        p = [(0.34 * s, 0.44), (0.52 * s, 0.10), (0.36 * s, 0.04), (0.60 * s, -0.44)]
        for i in range(3):
            tube([(p[i][0], -0.1, p[i][1], 0.055), (p[i + 1][0], -0.1, p[i + 1][1], 0.055 if i < 2 else 0.004)], "glow", 1, n=6)
    for a in (0, 32, 64, 116, 148, 180):
        w = math.radians(a)
        tube([(0, -0.1, -0.74, 0.16), (0.28 * math.cos(w), -0.1, -0.74 + 0.22 * math.sin(w), 0.10), (0.62 * math.cos(w), -0.1, -0.74 + 0.46 * math.sin(w), 0.004)], "glow", 1)
    for i in range(9):
        x = -0.92 + 0.23 * i
        blob(x, 0.05, -0.92 - 0.04 * (i % 2), 0.17, 0.12, 0.14, "dark", 17 * i, 0.3, i)


def csm_favour():
    """The gods look on him: a crowned skull in a ray of light."""
    for x0, x1 in ((-0.42, -0.70), (0.42, 0.70), (-0.14, -0.22), (0.14, 0.22)):
        tube([(x0 * 0.6, 0.5, 1.08, 0.06), (x1, 0.5, -0.90, 0.13)], "glow", 0.5, n=6)
    csm_skull(0, -0.22, 0.80, 0, "glow")
    tube([(-0.52, -0.10, 0.34, 0.09), (0.0, -0.62, 0.30, 0.10), (0.52, -0.10, 0.34, 0.09)], "trim", 1)
    for x, y, h in ((-0.48, -0.16, 0.42), (-0.25, -0.44, 0.52), (0.0, -0.54, 0.64), (0.25, -0.44, 0.52), (0.48, -0.16, 0.42)):
        csm_spike(x, 0.34, x * 0.25, h, 0.11, "trim", y)


def csm_curse():
    """The star, cracked, fire in the cracks."""
    csm_star(0, 0, 1.0, "main", 0, 0.10)
    csm_star(0, 0, 0.99, "trim", 0.06, 0.125)
    for pts in ([(-0.62, 0.70), (-0.34, 0.40), (-0.42, 0.18), (-0.06, 0.02), (0.02, -0.28), (0.34, -0.40), (0.52, -0.78)], [(-0.06, 0.02), (0.28, 0.18), (0.40, 0.46)], [(0.02, -0.28), (-0.30, -0.42)]):
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            tube([(x0, -0.18, z0, 0.055), (x1, -0.18, z1, 0.05)], "glow", 1, n=6)
    csm_skull(0, 0.04, 0.34, -0.14, "glow")


def csm_warpsight():
    """The eye in the sky: it burns."""
    placed(csm_omen, 0, -0.16, 0.92)
    for x, h, r in ((-0.52, 0.60, 0.14), (-0.20, 0.90, 0.17), (0.16, 0.98, 0.17), (0.50, 0.66, 0.14)):
        tube([(x, 0.4, 0.12, 0.10), (x * 1.15 + 0.04, 0.4, 0.40, r), (x * 0.95 - 0.05, 0.4, h * 0.85, r * 0.6), (x * 1.1, 0.4, h * 1.1, 0.004)], "glow", 0.8)


def csm_terminator():
    """A terminator's helmet, horned, in its high collar."""
    csm_slab([(-0.98, -0.98), (0.98, -0.98), (0.96, -0.10), (0.62, 0.34), (0.42, 0.10), (-0.42, 0.10), (-0.62, 0.34), (-0.96, -0.10)], 0.60, "main", 0.45, 0.08)
    for s in (1, -1):
        tube([(0.44 * s, 0.05, 0.10, 0.07), (0.64 * s, 0.05, 0.36, 0.08), (0.98 * s, 0.05, -0.10, 0.075), (1.0 * s, 0.05, -0.90, 0.07)], "trim", 1)
        for z in (-0.30, -0.62):
            csm_spike(0.86 * s, z, 0.20 * s, 0.20, 0.08, "trim", -0.05)
    placed(csm_helmet, 0, 0.10, 0.84, 0, -0.3)
    csm_star(0, -0.80, 0.22, "trim", -0.60, 0.12)


# abilities


def csm_hand():
    """The bargain: an open hand, cut, bleeding light."""
    csm_slab([(-0.34, -0.98), (0.30, -0.98), (0.36, -0.62), (-0.38, -0.62)], 0.40, "main", 0, 0.06)
    csm_box(-0.42, -0.70, 0.40, -0.58, 0.48, "trim", 0, 0.03)
    plate([(-0.38, -0.60), (0.34, -0.60), (0.44, -0.10), (0.36, 0.12), (-0.40, 0.14), (-0.44, -0.20)], 0.16, "bone", 0, 0.24)
    for x, x1, h, r in ((-0.33, -0.46, 0.66, 0.095), (-0.10, -0.14, 0.88, 0.10), (0.13, 0.18, 0.84, 0.10), (0.33, 0.46, 0.62, 0.09)):
        tube([(x, -0.02, 0.02, r * 1.1), ((x + x1) / 2, -0.06, h * 0.5, r), (x1, -0.10, h, r * 0.75)], "bone", 1)
    tube([(0.34, -0.04, -0.40, 0.13), (0.62, -0.10, -0.16, 0.11), (0.74, -0.14, 0.14, 0.08)], "bone", 1)
    tube([(-0.36, -0.24, 0.02, 0.02), (-0.04, -0.30, -0.18, 0.09), (0.30, -0.24, -0.30, 0.02)], "glow", 1)
    for x, z0, z1 in ((-0.12, -0.18, -0.66), (0.10, -0.24, -0.50)):
        tube([(x, -0.32, z0, 0.05), (x, -0.34, (z0 + z1) / 2, 0.045), (x, -0.34, z1, 0.075), (x, -0.32, z1 - 0.08, 0.02)], "glow", 1)


def csm_bolt(points, r=0.10, y=-0.2):
    """Lightning along points."""
    for i, ((x0, z0), (x1, z1)) in enumerate(zip(points, points[1:])):
        t0, t1 = 1 - i / len(points), 1 - (i + 1) / len(points)
        tube([(x0, y, z0, r * (0.4 + 0.6 * t0)), (x1, y, z1, r * (0.4 + 0.6 * t1) if i < len(points) - 2 else 0.004)], "glow", 1, n=6)


def csm_doombolt():
    """A bolt of the warp with a skull for its head."""
    csm_skull(-0.36, -0.36, 0.52, -0.2, "dark", "glow")
    for z1, z2, r in ((0.0, 0.0, 0.30), (0.30, 0.34, 0.17), (-0.30, -0.30, 0.17)):
        c = math.cos(math.radians(45))
        at = lambda u, v: (-0.30 + u * c - v * c, -0.26 + u * c + v * c)
        a, b, d, e = at(0.0, z1), at(0.40, z1), at(0.90, (z1 + z2) / 2), at(1.50 if z1 == 0 else 1.20, z2)
        tube([(a[0], 0.1, a[1], r), (b[0], 0.1, b[1], r * 0.9), (d[0], 0.1, d[1], r * 0.55), (e[0], 0.1, e[1], 0.004)], "glow", 0.8)
    for s in (1, -1):
        placed(lambda: csm_horn(1, 0.42, 0.30, 1.0, "trim"), -0.36, -0.36, 0.52, 0, -0.1, s < 0)


def csm_lightning():
    """The same, branching: lightning out of a clawed hand's star."""
    csm_star(0, 0, 0.46, "trim", -0.2, 0.10)
    blob(0, -0.30, 0, 0.17, 0.10, 0.17, "glow")
    for a, k in ((90, 1), (18, -1), (-54, 1), (-126, -1), (162, 1)):
        w = math.radians(a)
        c, s = math.cos(w), math.sin(w)
        at = lambda u, v: (c * u - s * v * k, s * u + c * v * k)
        csm_bolt([at(0.36, 0), at(0.62, 0.15), at(0.66, -0.09), at(1.02, 0.04)], 0.095, 0.0)
        csm_bolt([at(0.62, 0.15), at(0.84, 0.32)], 0.05, 0.0)


def csm_links(points, k=0.13, mat="trim", y=0.0):
    """A chain along points."""
    n = max(2, round(sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:])) / (k * 1.7)))
    p = spline(points, n * 2)
    for i in range(n):
        a, m, b = p[i * 2], p[i * 2 + 1], p[min(i * 2 + 2, len(p) - 1)]
        l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        c, s = (b[0] - a[0]) / l, (b[1] - a[1]) / l
        wide = 0.62 if i % 2 == 0 else 0.18
        ring_ = []
        for j in range(13):
            w = 2 * math.pi * j / 12
            u, v = k * 1.15 * math.cos(w), k * wide * math.sin(w)
            ring_.append((m[0] + c * u - s * v, y - (k * 0.6 * math.sin(w) if i % 2 else 0), m[1] + s * u + c * v, k * 0.27))
        tube(ring_, mat, 1, n=26, ring=8)


def csm_chains():
    """Chains of torment: they close round a soul."""
    blob(0, 0.10, 0.10, 0.34, 0.28, 0.42, "glow")
    tube([(0, 0.10, -0.10, 0.30), (0.05, 0.10, -0.55, 0.20), (-0.08, 0.10, -0.92, 0.004)], "glow", 1)
    for s in (1, -1):
        blob(0.13 * s, -0.17, 0.22, 0.07, 0.05, 0.10, "dark", -14 * s)
    blob(0, -0.18, -0.06, 0.08, 0.05, 0.13, "dark")
    csm_links([(-0.98, 0.72), (-0.44, 0.56), (0.20, 0.52), (0.96, 0.80)], 0.15, "trim", -0.40)
    csm_links([(-1.0, -0.10), (-0.40, -0.26), (0.30, -0.22), (1.0, 0.04)], 0.15, "trim", -0.46)
    csm_links([(-0.86, -0.82), (-0.30, -0.62), (0.34, -0.66), (0.86, -0.90)], 0.15, "trim", -0.40)
    for x, z, dx, dz in ((-0.34, 0.60, 0.12, -0.34), (0.36, -0.28, -0.12, 0.34)):
        csm_spike(x, z, dx, dz, 0.08, "bone", -0.5)


def csm_retinue():
    """The lord and those who stand beside him."""
    placed(csm_helmet, -0.56, -0.34, 0.54, 0, 0.3)
    placed(csm_helmet, 0.56, -0.34, 0.54, 0, 0.3)
    csm_star(0, 0.42, 0.62, "trim", 0.9, 0.08)
    placed(csm_helmet, 0, 0.12, 0.84, 0, -0.3)


def csm_retinue_hard():
    """They are harder to kill: the helmet before a spiked shield."""
    csm_slab([(-0.76, 0.72), (0.0, 0.88), (0.76, 0.72), (0.76, -0.20), (0.42, -0.72), (0.0, -1.0), (-0.42, -0.72), (-0.76, -0.20)], 0.16, "trim", 0.45, 0.05)
    csm_slab([(-0.66, 0.62), (0.0, 0.77), (0.66, 0.62), (0.66, -0.17), (0.36, -0.64), (0.0, -0.88), (-0.36, -0.64), (-0.66, -0.17)], 0.18, "main", 0.38, 0.05)
    placed(csm_helmet, 0, -0.02, 0.72, 0, -0.2)


def csm_warptime():
    """Time bends for him: an hourglass whose sand burns upwards."""
    for z in (0.86, -0.86):
        csm_box(-0.62, z - 0.09, 0.62, z + 0.09, 0.60, "trim", 0, 0.04)
        for s in (1, -1):
            csm_spike(0.54 * s, z, 0.24 * s, 0.22 if z > 0 else -0.22, 0.10)
    for s in (1, -1):
        tube([(0.50 * s, 0, -0.80, 0.075), (0.54 * s, 0, 0.0, 0.065), (0.50 * s, 0, 0.80, 0.075)], "main", 1, ribs=6, rib=0.2)
    tube([(0, 0, 0.74, 0.40), (0, 0, 0.44, 0.36), (0, 0, 0.10, 0.10), (0, 0, -0.02, 0.06)], "glow", 1)
    tube([(0, 0, 0.0, 0.06), (0, 0, -0.14, 0.12), (0, 0, -0.46, 0.36), (0, 0, -0.74, 0.40)], "dark", 1)
    for x, h in ((-0.14, 0.24), (0.14, 0.30)):
        tube([(x, -0.36, -0.62, 0.08), (x * 1.4, -0.40, -0.46, 0.07), (x * 0.6, -0.36, -0.62 + h * 1.6, 0.004)], "glow", 1)


def csm_coven():
    """The coven: three hooded heads round a flame."""
    placed(csm_hood, -0.52, 0.04, 0.80, 0, 0.2)
    placed(csm_hood, 0.52, 0.04, 0.80, 0, 0.2)
    for x, h, r in ((-0.12, 0.34, 0.15), (0.12, 0.44, 0.15), (0.0, 0.70, 0.20)):
        tube([(x, -0.6, -0.66, 0.14), (x * 1.8, -0.6, -0.36, r), (x * 0.6, -0.6, h * 0.5, r * 0.6), (x, -0.6, h, 0.004)], "glow", 0.8)
    tube([(0, -0.6, -1.0, 0.22), (0, -0.6, -0.80, 0.14), (0, -0.6, -0.64, 0.36)], "trim", 0.8)


def csm_coven_fury():
    """The warp's fury in their hands: a fist in lightning."""
    csm_slab([(-0.36, -0.98), (0.36, -0.98), (0.40, -0.46), (-0.40, -0.46)], 0.50)
    csm_box(-0.46, -0.56, 0.46, -0.40, 0.58, "trim", 0, 0.04)
    for i, x in enumerate((-0.33, -0.11, 0.11, 0.33)):
        tube([(x, -0.12, -0.30, 0.13), (x, -0.30, 0.0, 0.14), (x, -0.20, 0.24, 0.125), (x, 0.02, 0.28, 0.12)], "main", 1)
    tube([(0.46, -0.10, -0.30, 0.13), (0.38, -0.40, -0.14, 0.13), (0.02, -0.46, -0.08, 0.11)], "main", 1)
    for a, l, k in ((90, 0.62, 1), (48, 0.70, -1), (132, 0.70, 1), (6, 0.60, 1), (174, 0.60, -1)):
        w = math.radians(a)
        c, s = math.cos(w), math.sin(w)
        at = lambda u, v: (c * (0.42 + u) - s * v * k, 0.02 + s * (0.36 + u) + c * v * k)
        csm_bolt([at(0, 0), at(0.28 * l, 0.13), at(0.42 * l, -0.09), at(l, 0.03)], 0.11, -0.1)


def csm_icon():
    """The icon of the dark gods: the star on a pole, skulls and a banner."""
    tube([(0, 0.1, -1.0, 0.06), (0, 0.1, 0.40, 0.07)], "dark", 1)
    csm_slab([(-0.44, -0.10), (0.44, -0.10), (0.44, -0.80), (0.22, -0.66), (0.0, -0.94), (-0.22, -0.66), (-0.44, -0.80)], 0.08, "dark", -0.05, 0.03)
    csm_box(-0.56, -0.18, 0.56, -0.04, 0.24, "trim", -0.05, 0.03)
    csm_star(0, 0.44, 0.58, "trim", -0.05, 0.09)
    blob(0, -0.20, 0.44, 0.14, 0.08, 0.14, "glow")
    for x in (-0.50, 0.50):
        csm_skull(x, -0.30, 0.17, -0.20)
    csm_skull(0, -0.42, 0.24, -0.16, "glow")


def csm_congregation():
    """The faithful: raised fists before the star."""
    csm_star(0, 0.36, 0.64, "trim", 0.6, 0.085)
    blob(0, 0.40, 0.36, 0.16, 0.10, 0.16, "glow")

    def arm():
        tube([(0, 0, -1.0, 0.20), (0, 0, -0.20, 0.17)], "dark", 1, ribs=4, rib=0.12)
        csm_box(-0.24, -0.30, 0.24, -0.14, 0.44, "trim", 0, 0.03)
        for x in (-0.17, 0.0, 0.17):
            tube([(x, -0.10, -0.06, 0.10), (x, -0.20, 0.14, 0.11), (x, -0.05, 0.28, 0.10)], "bone", 1)
        tube([(0.24, -0.08, -0.04, 0.09), (0.18, -0.26, 0.08, 0.09), (-0.06, -0.28, 0.10, 0.08)], "bone", 1)
    placed(arm, 0.0, -0.06, 0.92, 0, -0.3)
    placed(arm, -0.56, -0.24, 0.80, 10, 0.0)
    placed(arm, 0.56, -0.24, 0.80, -10, 0.0)
