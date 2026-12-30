# Tau Empire (pack tau): read by scene.py, uses its parts (tube, blob, plate, placed). Smooth ochre housings with hard edges, dark red panels,
# off-white trim, gunmetal, one cyan light each. A palette for these needs a fifth colour, "panel".


def tau_mesh(verts, faces, mat, angle=32):
    o = mesh("tau", verts, faces, mat)
    o.data.set_sharp_from_angle(angle=math.radians(angle))
    return o


def tau_lathe(a, b, profile, mat="main", y=0.0, y1=None, ring=36, flat=1.0):
    """A turned part with hard steps: along a -> b in the picture plane, profile = (0..1 along it, radius)."""
    y1 = y if y1 is None else y1
    p, q = Vector((a[0], y, a[1])), Vector((b[0], y1, b[1]))
    d = (q - p).normalized()
    side = Vector((0, 1, 0)).cross(d)
    side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
    up = d.cross(side).normalized()
    verts, faces, n = [], [], len(profile)
    for t, r in profile:
        c = p + (q - p) * t
        for j in range(ring):
            w = 2 * math.pi * j / ring
            verts.append(c + side * (math.cos(w) * max(r, 0.002)) + up * (math.sin(w) * max(r, 0.002) * flat))
    for i in range(n - 1):
        for j in range(ring):
            faces.append((i * ring + j, i * ring + (j + 1) % ring, (i + 1) * ring + (j + 1) % ring, (i + 1) * ring + j))
    faces += [tuple(range(ring))[::-1], tuple(range((n - 1) * ring, n * ring))]
    return tau_mesh(verts, faces, mat)


def tau_rod(x0, z0, x1, z1, r, mat="dark", y=0.0, r1=None):
    """A barrel or pipe with a small bevel at both ends."""
    r1 = r if r1 is None else r1
    k = min(0.2, 0.25 * r / max(0.01, math.hypot(x1 - x0, z1 - z0)))
    return tau_lathe((x0, z0), (x1, z1), [(0, r * 0.78), (k, r), (1 - k, r1), (1, r1 * 0.78)], mat, y)


def tau_slab(outline, depth=0.3, mat="main", y=0.0, bevel=0.04):
    """A plate with straight edges and a bevel: the outline in the picture plane, as deep as given, its middle at y."""
    pts = []
    for (x0, z0), (x1, z1) in zip(outline, outline[1:] + outline[:1]):
        n = max(1, round(math.hypot(x1 - x0, z1 - z0) / 0.12))
        pts += [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
    cx, cz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    size = max(math.hypot(x - cx, z - cz) for x, z in pts)
    rings = [(1.0, depth / 2), (1.0, -depth / 2 + bevel), (1 - bevel / size, -depth / 2), (1 - 2.4 * bevel / size, -depth / 2 - 0.004), (0.55, -depth / 2 - 0.012), (0.2, -depth / 2 - 0.014)]
    verts, faces, m = [], [], len(pts)
    for t, dy in rings:
        verts += [Vector((cx + (x - cx) * t, y + dy, cz + (z - cz) * t)) for x, z in pts]
    for i in range(len(rings) - 1):
        for j in range(m):
            faces.append((i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m))
    verts.append(Vector((cx, y - depth / 2 - 0.014, cz)))
    c, k = len(verts) - 1, (len(rings) - 1) * m
    faces += [(k + j, c, k + (j + 1) % m) for j in range(m)] + [tuple(range(m))]  # closed at the back too: cuts need a solid
    o = tau_mesh(verts, faces, mat)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    return o


def tau_box(x, z, w, h, depth=0.3, mat="main", y=0.0, turn=0.0, bevel=0.04, cut=0.0):
    """A box from its middle; cut > 0 takes its corners off."""
    a, b, k = w / 2, h / 2, cut
    pts = [(-a + k, -b), (a - k, -b), (a, -b + k), (a, b - k), (a - k, b), (-a + k, b), (-a, b - k), (-a, -b + k)] if k else [(-a, -b), (a, -b), (a, b), (-a, b)]
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return tau_slab([(x + u * c - v * s, z + u * s + v * c) for u, v in pts], depth, mat, y, bevel)


def tau_dial(x, z, profile, mat="main", ring=40, hole=False):
    """A disc that looks at the viewer, or with hole a ring: profile = (radius, y)."""
    verts, faces, n = [], [], len(profile)
    for r, y in profile:
        verts += [Vector((x + max(r, 0.002) * math.cos(2 * math.pi * j / ring), y, z + max(r, 0.002) * math.sin(2 * math.pi * j / ring))) for j in range(ring)]
    for i in range(n - 1):
        for j in range(ring):
            faces.append((i * ring + j, i * ring + (j + 1) % ring, (i + 1) * ring + (j + 1) % ring, (i + 1) * ring + j))
    if not hole:
        faces.append(tuple(range((n - 1) * ring, n * ring)))
    return tau_mesh(verts, faces, mat)


def tau_lens(x, z, r, y=-0.4, rim="dark"):
    tau_dial(x, z, [(r * 1.45, y + 0.12), (r * 1.45, y), (r * 1.1, y - 0.03), (r * 1.0, y)], rim)
    blob(x, y, z, r, r * 0.45, r, "glow")


def tau_saucer(x, z, r, h, mat="main", y=0.0):
    """A disc seen from the side, domed above: a drone, a roof."""
    tau_lathe((x, z - h), (x, z + h), [(0, r * 0.45), (0.12, r * 0.62), (0.30, r * 0.94), (0.42, r), (0.55, r), (0.60, r * 0.93), (0.80, r * 0.66), (0.94, r * 0.30), (1, 0.01)], mat, y, ring=56)


# squads, points, turrets


def tau_helmet():
    """One of them: the Fire Warrior's helmet, one lens beside the middle, the antenna."""
    tube([(0, 0.10, -0.95, 0.30), (0, 0.10, -0.45, 0.27)], "dark", 0.8, ribs=4, rib=0.12)
    blob(0, 0.08, 0.26, 0.56, 0.50, 0.58, "main")
    tau_slab([(-0.50, 0.16), (0.50, 0.16), (0.44, -0.44), (0.20, -0.74), (-0.20, -0.74), (-0.44, -0.44)], 0.50, "main", -0.14, 0.06)
    tau_box(0, 0.20, 0.92, 0.17, 0.30, "dark", -0.36)
    tau_slab([(-0.10, 0.86), (0.10, 0.86), (0.13, 0.32), (-0.13, 0.32)], 0.26, "trim", -0.32, 0.04)
    tau_lens(0.20, 0.20, 0.105, -0.54)
    tau_box(-0.24, 0.20, 0.20, 0.06, 0.06, "glow", -0.52)
    for s in (-1, 1):
        tau_slab([(0.16 * s, -0.10), (0.38 * s, -0.10), (0.32 * s, -0.42), (0.16 * s, -0.56)][::s], 0.10, "panel", -0.40, 0.03)
        tau_dial(0.56 * s, 0.10, [(0.18, 0.2), (0.18, -0.20), (0.13, -0.25)], "trim")
    tau_rod(0.62, 0.10, 0.70, 1.05, 0.045, "dark", 0.0, 0.025)
    tau_rod(0.60, 0.10, 0.635, 0.50, 0.075, "main", 0.0)


def tau_legs(k=1.0, z0=-0.98):
    """Buttresses round a tower, two at the sides and one in front."""
    for s in (-1, 1):
        tau_slab([(0.34 * s, z0 + 0.62 * k), (0.62 * s, z0 + 0.72 * k), (0.86 * s, z0 + 0.40 * k), (0.98 * s, z0), (0.50 * s, z0), (0.44 * s, z0 + 0.30 * k)][::s], 0.42, "main", 0.0, 0.05)
        tau_slab([(0.62 * s, z0 + 0.44 * k), (0.76 * s, z0 + 0.36 * k), (0.84 * s, z0 + 0.12 * k), (0.64 * s, z0 + 0.12 * k)][::s], 0.10, "panel", -0.20, 0.02)


def tau_post():
    """A taken point: a listening tower under a saucer roof with a ring of light, a dish on top."""
    tau_lathe((0, -0.98), (0, 0.42), [(0, 0.52), (0.10, 0.52), (0.14, 0.42), (0.90, 0.27), (1, 0.27)], "main")
    tau_legs(1.0)
    tau_box(0, -0.42, 0.24, 0.66, 0.16, "panel", -0.36)
    tau_box(0, -0.30, 0.08, 0.34, 0.06, "glow", -0.46)
    tau_lathe((0, 0.28), (0, 0.42), [(0, 0.34), (1, 0.34)], "glow")
    tau_lathe((0, 0.38), (0, 0.66), [(0, 0.40), (0.25, 0.78), (0.50, 0.80), (0.62, 0.74), (1, 0.30)], "main", ring=56)
    tau_lathe((0, 0.62), (0, 0.76), [(0, 0.22), (1, 0.17)], "dark")
    tau_lathe((0.02, 0.80), (-0.26, 1.02), [(0, 0.05), (0.30, 0.20), (0.75, 0.36), (1, 0.42), (1, 0.36), (0.7, 0.10)], "trim", -0.05)
    tau_rod(-0.06, 0.86, -0.40, 1.13, 0.035, "dark", -0.05)
    for s in (-1, 1):
        tau_rod(0.60 * s, 0.56, 0.66 * s, 1.02, 0.03, "dark")


def tau_generator():
    """A tapped power point: a column of plasma held by clamps."""
    tau_lathe((0, -1.0), (0, -0.52), [(0, 0.62), (0.2, 0.62), (0.3, 0.50), (0.75, 0.40), (1, 0.36)], "main")
    tau_lathe((0, -0.56), (0, 0.66), [(0, 0.23), (1, 0.23)], "glow")
    for z in (-0.20, 0.10, 0.40):
        tau_lathe((0, z - 0.03), (0, z + 0.03), [(0, 0.26), (1, 0.26)], "dark")
    tau_lathe((0, 0.60), (0, 1.0), [(0, 0.34), (0.22, 0.52), (0.45, 0.54), (0.55, 0.42), (0.8, 0.38), (1, 0.24)], "main")
    for s in (-1, 1):
        tau_slab([(0.30 * s, 0.66), (0.54 * s, 0.60), (0.68 * s, 0.24), (0.64 * s, -0.30), (0.46 * s, -0.56), (0.34 * s, -0.50), (0.36 * s, 0.0)][::s], 0.30, "main", -0.06, 0.05)
        tau_slab([(0.42 * s, 0.40), (0.56 * s, 0.22), (0.54 * s, -0.22), (0.43 * s, -0.10)][::s], 0.08, "panel", -0.22, 0.02)
        tau_slab([(0.44 * s, -0.66), (0.72 * s, -0.62), (1.02 * s, -0.86), (1.02 * s, -1.0), (0.44 * s, -1.0)][::s], 0.40, "main", -0.05, 0.05)
    tau_box(0, -0.78, 0.36, 0.20, 0.10, "panel", -0.52)


def tau_turret(gun):
    """A drone turret: a buttressed stump, the saucer roof, the gun between them."""
    tau_lathe((0, -1.0), (0, -0.08), [(0, 0.56), (0.12, 0.56), (0.90, 0.42), (1, 0.38)], "main")
    tau_legs(1.1, -1.0)
    tau_box(0, -0.55, 0.26, 0.46, 0.12, "panel", -0.50)
    tau_lens(0, -0.50, 0.075, -0.58)
    tau_lathe((0, -0.10), (0, 0.66), [(0, 0.24), (1, 0.24)], "dark")
    tau_lathe((0.02, 0.60), (0.02, 0.98), [(0, 0.40), (0.25, 0.88), (0.48, 0.92), (0.58, 0.86), (0.85, 0.42), (1, 0.02)], "main", ring=56)
    gun()


def tau_turret_burst():
    def gun():
        tau_box(0.10, 0.26, 0.60, 0.44, 0.60, "main", -0.12)
        tau_rod(-0.10, 0.27, -0.52, 0.27, 0.17, "main", -0.42)
        placed(tau_barrels, -0.40, 0.27, 0.52, 0, -0.42)
    tau_turret(gun)


def tau_turret_missile():
    def gun():
        for s in (-1, 1):
            placed(tau_pod, 0.40 * s, 0.26, 0.62, 0, -0.42)
    tau_turret(gun)


def tau_turret_flamer():
    def gun():
        tau_box(0.10, 0.26, 0.60, 0.44, 0.60, "main", -0.12)
        tau_rod(-0.10, 0.26, -0.50, 0.26, 0.13, "dark", -0.42)
        tau_rod(-0.46, 0.26, -0.62, 0.26, 0.10, "trim", -0.42, 0.18)
        placed(tau_flame, -0.60, 0.26, 0.55, 0, -0.44)
    tau_turret(gun)


def tau_turret_plasma():
    def gun():
        tau_box(0.12, 0.26, 0.60, 0.48, 0.60, "main", -0.12)
        tau_rod(-0.10, 0.26, -0.98, 0.26, 0.15, "main", -0.40)
        tau_rod(-0.30, 0.26, -0.86, 0.26, 0.17, "glow", -0.40)
        tau_rod(-0.90, 0.26, -1.06, 0.26, 0.21, "dark", -0.40)
        for x in (-0.44, -0.60, -0.76):
            tau_rod(x + 0.03, 0.26, x - 0.03, 0.26, 0.20, "dark", -0.40)
    tau_turret(gun)


# parts of weapons


def tau_barrels():
    """Six barrels in a bundle, from the side, muzzle left: from x = 0 to -1.3."""
    for i in range(6):
        a = 2 * math.pi * (i + 0.5) / 6
        y, z = -0.19 * math.cos(a), 0.19 * math.sin(a)
        tau_rod(0.10, z, -1.25, z, 0.082, "dark", y)
    for x, r in ((-0.10, 0.32), (-0.62, 0.30), (-1.14, 0.30)):
        tau_rod(x + 0.07, 0, x - 0.07, 0, r, "trim" if x < -1 else "main")


def tau_pod():
    """A box of missiles, seen from the front."""
    tau_box(0, 0, 0.92, 0.92, 0.60, "main", 0.0, 0, 0.06, 0.10)
    tau_box(0, 0, 0.76, 0.76, 0.10, "dark", -0.30)
    for x in (-0.23, 0.0, 0.23):
        for z in (-0.23, 0.0, 0.23):
            blob(x, -0.38, z, 0.092, 0.10, 0.092, "panel" if (x + z) else "glow")


def tau_flame():
    """A jet of plasma fire to the left."""
    for z1, x, r in ((0.0, -1.30, 0.24), (0.40, -1.02, 0.17), (-0.40, -1.04, 0.17)):
        tube([(0.05, 0, 0, 0.07), (-0.34, 0, z1 * 0.45, r), (-0.70, 0, z1 * 0.85, r * 0.82), (x, 0, z1 * 1.25, 0.004)], "glow", 0.8)


def tau_housing(x0=-0.3, x1=1.3, h=0.36, light=True):
    """The body most of their guns share: a long case with a sloped back, a red panel, a white stripe, a slit of light."""
    tau_slab([(x0, -h * 0.72), (x1 - 0.25, -h * 0.80), (x1, -h * 0.30), (x1, h * 0.50), (x1 - 0.30, h), (x0 + 0.20, h), (x0, h * 0.62)], 0.56, "main", 0.0, 0.06)
    tau_slab([(x0 + 0.24, -h * 0.40), (x1 - 0.46, -h * 0.46), (x1 - 0.30, h * 0.06), (x0 + 0.24, h * 0.06)], 0.10, "panel", -0.29, 0.03)
    tau_box((x0 + x1) / 2, h * 0.52, (x1 - x0) * 0.60, h * 0.24, 0.08, "trim", -0.29, 0, 0.02)
    if light:
        tau_box(x0 + 0.52, -h * 0.17, 0.34, h * 0.18, 0.08, "glow", -0.36, 0, 0.015)


def tau_grip(x=0.75, z=-0.30):
    tau_slab([(x - 0.13, z + 0.10), (x + 0.15, z + 0.10), (x + 0.30, z - 0.46), (x + 0.04, z - 0.50)], 0.22, "dark", 0.0, 0.04)
    tau_slab([(x - 0.46, z + 0.06), (x - 0.10, z + 0.06), (x - 0.12, z - 0.16), (x - 0.40, z - 0.16)], 0.10, "dark", 0.0, 0.03)


def tau_stock(x=1.25):
    tau_slab([(x - 0.05, 0.22), (x + 0.65, 0.14), (x + 0.72, -0.40), (x + 0.50, -0.46), (x + 0.36, -0.10), (x - 0.05, -0.14)], 0.26, "main", 0.0, 0.05)
    tau_box(x + 0.63, -0.14, 0.12, 0.52, 0.30, "dark", 0.0, 5)


# weapons of the commanders


def tau_plasma_rifle():
    """Long twin rails with a coil of plasma between them."""
    tau_housing(-0.10, 1.50, 0.40)
    tau_rod(-0.05, 0.02, -1.45, 0.02, 0.15, "glow")
    for x in (-0.30, -0.62, -0.94, -1.26):
        tau_rod(x + 0.06, 0.02, x - 0.06, 0.02, 0.23, "dark")
    for s in (1, -1):
        tau_slab([(0.0, 0.02 + 0.40 * s), (-1.62, 0.02 + 0.32 * s), (-1.88, 0.02 + 0.20 * s), (-1.62, 0.02 + 0.17 * s), (0.0, 0.02 + 0.20 * s)][::s], 0.26, "main", 0.0, 0.04)
    tau_rod(1.45, 0.02, 1.86, 0.02, 0.24, "dark", 0.05)
    tau_rod(0.50, 0.44, 1.10, 0.44, 0.10, "dark")


def tau_gauntlet():
    """The Onager Gauntlet: a huge fist, a field crackling over the knuckles."""
    tau_lathe((1.95, 0), (0.75, 0), [(0, 0.40), (0.06, 0.46), (0.55, 0.60), (0.75, 0.68), (0.90, 0.68), (1, 0.52)], "main")
    tau_rod(1.62, 0, 1.44, 0, 0.56, "trim")
    tau_box(1.10, 0.0, 0.42, 0.40, 0.14, "panel", -0.62, 0)
    tau_lens(1.10, 0.0, 0.11, -0.72)
    tau_box(0.30, 0.0, 0.95, 1.10, 0.70, "dark", 0.0, 0, 0.10, 0.12)
    for i, z in enumerate((0.42, 0.14, -0.14, -0.42)):
        tau_box(-0.28, z, 0.62, 0.25, 0.62, "main", -0.06, 0, 0.05, 0.05)
        tau_box(-0.72, z, 0.34, 0.24, 0.56, "main", -0.06, 0, 0.06, 0.06)
        tau_box(-0.50, z, 0.06, 0.20, 0.66, "dark", -0.06, 0, 0.01)
    tau_slab([(0.42, -0.24), (0.36, 0.10), (-0.20, 0.16), (-0.34, 0.0), (-0.20, -0.16)], 0.28, "trim", -0.48, 0.05)
    for z, l in ((0.62, 0.9), (0.24, 1.15), (-0.16, 1.05), (-0.56, 0.9)):
        p = [(-0.92, z * 0.8), (-1.14 * l, z + 0.16), (-1.24 * l, z - 0.10), (-1.62 * l, z * 1.25 + 0.05)]
        for (xa, za), (xb, zb), ra, rb in zip(p, p[1:], (0.08, 0.075, 0.07), (0.075, 0.07, 0.004)):
            tube([(xa, -0.2, za, ra), ((xa + xb) / 2, -0.2, (za + zb) / 2, (ra + rb) / 2), (xb, -0.2, zb, rb)], "glow", 1, n=12)


def tau_burst_cannon():
    """A bundle of short barrels: many shots."""
    tau_housing(-0.20, 1.50, 0.46)
    placed(tau_barrels, -0.28, 0.0, 1.26, 0, 0.0)
    tau_rod(1.45, 0.0, 1.88, 0.0, 0.28, "dark", 0.05)
    tau_lathe((0.62, -0.30), (0.62, -0.78), [(0, 0.24), (0.1, 0.30), (0.9, 0.30), (1, 0.22)], "dark", -0.05)


def tau_burst_up():
    placed(tau_burst_cannon, 0, 0, 0.56, 32)


def tau_fusion_blaster():
    """A short square gun with a white-hot mouth: melts armour."""
    tau_housing(-0.10, 1.50, 0.46)
    tau_box(-0.45, 0.02, 0.80, 0.62, 0.52, "dark", 0.0, 0, 0.06, 0.08)
    for x in (-0.26, -0.48, -0.70):
        tau_box(x, 0.02, 0.09, 0.74, 0.60, "main", 0.0, 0, 0.03)
    for s in (1, -1):
        tau_slab([(-0.80, 0.02 + 0.40 * s), (-1.30, 0.02 + 0.36 * s), (-1.46, 0.02 + 0.20 * s), (-0.80, 0.02 + 0.15 * s)][::s], 0.44, "trim", 0.0, 0.05)
    tube([(-0.78, -0.02, 0.02, 0.15), (-1.12, -0.02, 0.02, 0.20), (-1.50, -0.02, 0.02, 0.13), (-1.96, -0.02, 0.02, 0.004)], "glow", 1)
    tau_rod(1.45, 0.0, 1.84, 0.0, 0.28, "dark", 0.05)


def tau_fusion_up():
    placed(tau_fusion_blaster, 0, 0, 0.56, 32)


def tau_honour_blade():
    """The Ethereal's staff: a curved blade at either end."""
    tau_rod(-0.95, 0.0, 0.95, 0.0, 0.075, "main")
    for x in (-0.50, 0.0, 0.50):
        tau_rod(x - 0.10, 0.0, x + 0.10, 0.0, 0.11, "panel")
    for s in (-1, 1):
        tau_rod(0.84 * s, 0, 1.02 * s, 0, 0.17, "trim")
        tube([(0.96 * s, 0, 0.0, 0.10), (1.24 * s, 0, 0.10 * s, 0.24), (1.62 * s, 0, 0.05 * s, 0.19), (1.98 * s, 0, -0.30 * s, 0.004)], "trim", 0.35, edge=0.6)
        tube([(1.04 * s, -0.05, 0.0, 0.03), (1.30 * s, -0.10, 0.07 * s, 0.055), (1.66 * s, -0.08, 0.0, 0.01)], "glow", 0.7)
        blob(0.93 * s, -0.18, 0, 0.09, 0.06, 0.09, "glow")


def tau_equalizer():
    tube([(0.20, 0, 0.0, 0.14), (-0.45, 0, 0.06, 0.24), (-1.20, 0, 0.02, 0.19), (-1.85, 0, -0.26, 0.004)], "trim", 0.35, edge=0.6, n=60)
    tube([(0.0, -0.05, 0.02, 0.03), (-0.60, -0.10, 0.05, 0.055), (-1.35, -0.07, -0.05, 0.01)], "glow", 0.7)
    tau_box(0.28, 0.0, 0.16, 0.56, 0.30, "main", 0.0, 0, 0.05, 0.05)
    tau_rod(0.34, 0.0, 1.05, 0.0, 0.11, "dark")
    for x in (0.52, 0.70, 0.88):
        tau_rod(x - 0.035, 0.0, x + 0.035, 0.0, 0.135, "panel")
    tau_rod(1.0, 0.0, 1.20, 0.0, 0.16, "trim")


def tau_equalizers():
    """Two short stave blades, crossed."""
    placed(tau_equalizer, 0.42, 0.02, 1.05, 21, 0.16)
    placed(tau_equalizer, -0.42, 0.02, 1.05, -21, -0.20, True)


# drones: one body, what hangs under it differs


def tau_drone_body(x=0.0, z=0.0, k=1.0):
    def body():
        tau_saucer(0, 0.0, 1.0, 0.30)
        tau_lathe((0, -0.05), (0, 0.02), [(0, 1.015), (1, 1.015)], "trim", ring=56)
        tau_lathe((0, 0.16), (0, 0.27), [(0, 0.50), (1, 0.34)], "panel", ring=48)
        tau_lathe((0, -0.40), (0, -0.16), [(0, 0.30), (0.6, 0.42), (1, 0.50)], "dark", ring=48)
        for s in (-1, 1):
            tau_rod(0.52 * s, 0.16, 0.62 * s, 0.66, 0.032, "dark")
        tau_lens(0.0, -0.02, 0.12, -0.98)
    placed(body, x, z, k)


def tau_drone_gun():
    """Gun drone: twin pulse carbines under the disc."""
    tau_drone_body(0.35, 0.34, 1.15)
    for z, y in ((-0.26, 0.10), (-0.44, -0.30)):
        tau_box(0.30, z, 1.20, 0.26, 0.24, "main", y, 0, 0.04, 0.05)
        tau_rod(-0.28, z, -1.55, z, 0.085, "dark", y)
        tau_rod(-1.45, z, -1.72, z, 0.13, "trim", y)
        tau_box(0.10, z, 0.40, 0.07, 0.06, "glow", y - 0.13, 0, 0.01)


def tau_drone_missile():
    """Missile drone: a rack under the disc, one shot on its way."""
    tau_drone_body(0.55, 0.40, 1.10)
    tau_box(0.50, -0.36, 1.10, 0.52, 0.60, "main", -0.10, 0, 0.05, 0.06)
    for z in (-0.24, -0.48):
        placed(tau_missile, 0.10, z, 0.50, 0, -0.42)
    placed(tau_missile, -1.10, -0.30, 0.72, 0, -0.2)
    tube([(-0.62, -0.2, -0.30, 0.10), (-0.40, -0.2, -0.30, 0.07), (-0.12, -0.2, -0.30, 0.004)], "glow", 1)


def tau_missile():
    """A missile, nose left, one unit and a half long."""
    tau_lathe((0.60, 0), (-0.85, 0), [(0, 0.12), (0.05, 0.19), (0.68, 0.19), (0.70, 0.21), (0.76, 0.21), (0.88, 0.14), (0.97, 0.05), (1, 0.01)], "trim")
    tau_rod(0.36, 0, 0.18, 0, 0.205, "panel")
    for s in (-1, 1):
        tau_slab([(0.62, 0.14 * s), (0.62, 0.44 * s), (0.42, 0.44 * s), (0.18, 0.14 * s)][::s], 0.06, "main", 0.0, 0.02)
    tau_slab([(0.62, 0.05), (0.62, -0.05), (0.20, -0.02), (0.20, 0.02)], 0.10, "main", -0.22, 0.02)


def tau_drone_flamer():
    """Flamer drone."""
    tau_drone_body(0.14, 0.42, 0.82)
    tau_box(0.10, -0.08, 0.62, 0.26, 0.40, "main", -0.10, 0, 0.04, 0.05)
    tau_rod(-0.18, -0.14, -0.42, -0.34, 0.09, "dark", -0.2)
    tau_rod(-0.36, -0.29, -0.50, -0.41, 0.08, "trim", -0.2, 0.15)
    placed(tau_flame, -0.44, -0.36, 0.62, -38, -0.25)


def tau_repair_drone():
    """Repair drone: two jointed arms, a torch at work."""
    tau_drone_body(0.0, 0.46, 0.84)
    for s in (-1, 1):
        tau_rod(0.30 * s, 0.10, 0.62 * s, -0.22, 0.075, "main", -0.15)
        blob(0.63 * s, -0.17, -0.24, 0.11, 0.11, 0.11, "dark")
        tau_rod(0.62 * s, -0.24, 0.26 * s, -0.58, 0.06, "trim", -0.18)
    tau_slab([(-0.24, -0.50), (-0.10, -0.66), (-0.14, -0.76), (-0.36, -0.62)], 0.12, "dark", -0.2, 0.02)
    tau_rod(0.28, -0.56, 0.14, -0.70, 0.07, "dark", -0.2, 0.04)
    for a in range(0, 360, 45):
        w, l = math.radians(a + 10), 0.30 if a % 90 else 0.42
        tube([(0.04, -0.25, -0.80, 0.09), (0.04 + 0.5 * l * math.cos(w), -0.25, -0.80 + 0.5 * l * math.sin(w), 0.045), (0.04 + l * math.cos(w), -0.25, -0.80 + l * math.sin(w), 0.004)], "glow", 1, n=10)


def tau_marker_drone():
    """Marker drone: a beam that paints the target."""
    tau_drone_body(0.22, 0.44, 0.80)
    tau_box(0.10, -0.02, 0.36, 0.24, 0.36, "main", -0.1, 0, 0.04, 0.04)
    tau_rod(0.0, -0.06, -0.24, -0.24, 0.10, "dark", -0.2, 0.13)
    tube([(-0.22, -0.2, -0.22, 0.05), (-0.50, -0.2, -0.44, 0.045), (-0.86, -0.2, -0.72, 0.04)], "glow", 1)
    tau_dial(-0.70, -0.62, [(0.36, 0.0), (0.36, -0.10), (0.27, -0.10), (0.27, 0.0)], "glow", 40, True)
    blob(-0.70, -0.05, -0.62, 0.10, 0.08, 0.10, "glow")


# weapons of the squads


def tau_up(make, k=0.58, turn=32):
    placed(make, 0, 0, k, turn)


def tau_pulse_carbine():
    """Short, with a drum of a launcher under the barrel."""
    def gun():
        tau_housing(-0.45, 1.20, 0.40)
        tau_stock(1.10)
        tau_grip(0.70)
        tau_rod(-0.40, 0.08, -1.45, 0.08, 0.13, "dark")
        tau_box(-0.92, 0.10, 0.80, 0.34, 0.36, "main", 0.0, 0, 0.05, 0.05)
        tau_rod(-1.40, 0.08, -1.62, 0.08, 0.18, "trim")
        tau_rod(-0.36, -0.32, -1.20, -0.32, 0.20, "dark", -0.04)
        tau_rod(-1.10, -0.32, -1.28, -0.32, 0.24, "panel", -0.04)
    tau_up(gun, 0.60)


def tau_rail_rifle():
    """Two long bare rails, light between them."""
    def gun():
        tau_housing(-0.10, 1.20, 0.36)
        tau_stock(1.10)
        tau_grip(0.62)
        for s in (1, -1):
            tau_slab([(0.0, 0.06 + 0.20 * s), (-2.05, 0.06 + 0.15 * s), (-2.05, 0.06 + 0.055 * s), (0.0, 0.06 + 0.055 * s)][::s], 0.20, "dark", 0.0, 0.03)
        tau_box(-1.0, 0.06, 2.0, 0.07, 0.10, "glow", 0.0, 0, 0.01)
        for x in (-0.45, -1.05, -1.65):
            tau_box(x, 0.06, 0.16, 0.50, 0.30, "main", 0.0, 0, 0.04, 0.04)
        tau_rod(0.10, 0.52, 0.85, 0.52, 0.12, "dark")
        tau_rod(0.10, 0.52, 0.02, 0.52, 0.15, "trim")
    tau_up(gun, 0.54)


def tau_kroot_gun():
    """The heavy Kroot gun: wood, iron bands, two blades and trophy feathers."""
    def gun():
        tube([(1.75, 0, -0.42, 0.16), (1.35, 0, -0.18, 0.24), (0.70, 0, 0.0, 0.26), (0.0, 0, 0.04, 0.24)], "panel", 0.8, n=50)
        tau_rod(0.40, 0.10, -1.75, 0.10, 0.17, "dark")
        tau_rod(-1.60, 0.10, -1.92, 0.10, 0.25, "dark")
        for x in (0.10, -0.50, -1.10):
            tau_rod(x + 0.08, 0.08, x - 0.08, 0.08, 0.26, "main")
        tube([(-1.30, -0.05, -0.06, 0.13), (-1.55, -0.05, -0.34, 0.17), (-1.95, -0.05, -0.60, 0.13), (-2.30, -0.05, -0.62, 0.004)], "trim", 0.35, edge=0.6)
        tube([(1.62, -0.05, -0.50, 0.14), (1.60, -0.05, -0.80, 0.17), (1.30, -0.05, -1.10, 0.004)], "trim", 0.35, edge=0.6)
        tau_box(0.45, 0.36, 0.50, 0.24, 0.24, "dark", 0.0, 0, 0.04)
        blob(0.45, -0.18, 0.36, 0.09, 0.06, 0.09, "glow")
        for dx, l in ((0.0, 0.62), (0.16, 0.50), (-0.16, 0.48)):
            tube([(0.15 + dx * 0.4, -0.22, -0.16, 0.04), (0.15 + dx, -0.24, -0.16 - l * 0.55, 0.095), (0.15 + dx * 1.6, -0.22, -0.16 - l, 0.004)], "main" if dx else "trim", 0.3)
    tau_up(gun, 0.54, 30)


def tau_smart_missiles():
    """A flat launcher with four tubes, two missiles turning in flight."""
    tau_box(1.05, 0.0, 1.40, 0.92, 0.70, "main", 0.0, 0, 0.07, 0.12)
    tau_box(1.18, 0.0, 0.66, 0.42, 0.10, "panel", -0.36)
    tau_box(1.18, 0.0, 0.36, 0.09, 0.08, "glow", -0.43, 0, 0.01)
    for z in (0.27, -0.27):
        tau_rod(0.40, z, 0.12, z, 0.20, "dark", -0.10)
    for z, t in ((0.46, 14), (-0.46, -14)):
        def one():
            tau_missile()
            tube([(0.66, 0, 0, 0.13), (0.95, 0, 0, 0.09), (1.35, 0, 0, 0.004)], "glow", 1)
        placed(one, -1.02, z, 0.92, t, -0.1)


def tau_smart_missiles_up():
    placed(tau_smart_missiles, 0, 0, 0.60, 32)


def tau_missile_pods():
    """Two full boxes of missiles on one mount."""
    tau_rod(-0.50, 0.0, 0.50, 0.0, 0.16, "dark", 0.15)
    tau_slab([(-0.24, 0.10), (0.24, 0.10), (0.34, -0.90), (-0.34, -0.90)], 0.36, "main", 0.25, 0.05)
    placed(tau_pod, -0.52, 0.22, 1.02, 6, -0.1)
    placed(tau_pod, 0.52, 0.02, 1.02, 6, -0.2)


def tau_crisis_flamer():
    """A suit's flamer: fuel tank, shielded nozzle, the jet."""
    def gun():
        tau_housing(0.0, 1.55, 0.44, False)
        tau_lathe((0.30, -0.56), (1.30, -0.56), [(0, 0.14), (0.08, 0.24), (0.92, 0.24), (1, 0.14)], "dark")
        tau_rod(0.75, -0.56, 0.90, -0.56, 0.26, "trim")
        tau_rod(0.05, 0.02, -0.60, 0.02, 0.18, "dark")
        for x in (-0.20, -0.40):
            tau_rod(x + 0.04, 0.02, x - 0.04, 0.02, 0.24, "main")
        tau_rod(-0.56, 0.02, -0.80, 0.02, 0.18, "trim", 0.0, 0.28)
        placed(tau_flame, -0.76, 0.02, 1.05, 0, -0.05)
    tau_up(gun, 0.60)


# weapons of the vehicles


def tau_velocity_tracker():
    """Against flyers and everything else: a slim fast missile over a tracking dish."""
    placed(tau_missile, -0.55, 0.40, 1.55, 8, -0.2)
    tube([(0.46, -0.2, 0.54, 0.22), (1.05, -0.2, 0.62, 0.15), (1.90, -0.2, 0.74, 0.004)], "glow", 1)
    tau_box(0.30, -0.66, 1.30, 0.34, 0.60, "main", 0.0, 0, 0.06, 0.08)
    tau_box(0.30, -0.66, 0.60, 0.12, 0.08, "panel", -0.32)
    tau_rod(1.10, -0.60, 1.26, -0.20, 0.08, "dark")
    tau_lathe((1.24, -0.22), (0.92, -0.02), [(0, 0.08), (0.35, 0.28), (0.8, 0.42), (1, 0.46), (1, 0.40), (0.6, 0.12)], "trim", -0.1)
    tau_rod(1.16, -0.16, 0.78, 0.08, 0.04, "dark", -0.1)


def tau_seeker_rack():
    """Three heavy missiles on one rail."""
    tau_box(0.10, -0.62, 2.50, 0.24, 0.50, "dark", 0.0, 0, 0.05, 0.05)
    tau_box(0.10, -0.60, 0.70, 0.12, 0.08, "panel", -0.27)
    for x, z, y in ((0.28, 0.48, 0.15), (0.05, 0.10, -0.12), (-0.18, -0.28, -0.40)):
        placed(tau_missile, x, z, 1.55, 0, y)
    for x in (-0.72, 0.92):
        tau_slab([(x - 0.13, -0.56), (x + 0.13, -0.56), (x + 0.22, 0.62), (x + 0.02, 0.62)], 0.16, "main", 0.42, 0.03)


def tau_vehicle_mount(x=1.05):
    tau_lathe((x, -0.92), (x, -0.44), [(0, 0.72), (0.25, 0.72), (0.40, 0.50), (1, 0.44)], "main", ring=48)
    tau_lathe((x, -0.62), (x, -0.55), [(0, 0.55), (1, 0.53)], "panel", ring=48)


def tau_railgun():
    """The great railgun: two rails of a length nothing else has, light between them."""
    tau_vehicle_mount(1.10)
    tau_slab([(0.35, -0.38), (1.90, -0.38), (1.98, 0.10), (1.70, 0.42), (0.55, 0.42), (0.35, 0.22)], 0.70, "main", 0.0, 0.07)
    tau_slab([(0.75, -0.18), (1.55, -0.18), (1.70, 0.12), (0.75, 0.12)], 0.10, "panel", -0.36, 0.03)
    tau_lens(1.62, 0.26, 0.07, -0.38)
    for s in (1, -1):
        tau_slab([(0.45, 0.02 + 0.27 * s), (-1.98, 0.02 + 0.21 * s), (-1.98, 0.02 + 0.07 * s), (0.45, 0.02 + 0.07 * s)][::s], 0.30, "dark", 0.0, 0.04)
    tau_box(-0.78, 0.02, 2.40, 0.09, 0.14, "glow", 0.0, 0, 0.01)
    for x in (0.10, -0.55, -1.20):
        tau_box(x, 0.02, 0.24, 0.66, 0.44, "main", 0.0, 0, 0.05, 0.06)
    tau_box(-1.86, 0.02, 0.20, 0.56, 0.38, "trim", 0.0, 0, 0.04, 0.05)


def tau_ion_cannon():
    """The ion cannon: a fat barrel of rings, a ball of energy at its mouth."""
    tau_vehicle_mount(1.10)
    tau_slab([(0.30, -0.42), (1.90, -0.42), (1.98, 0.10), (1.66, 0.52), (0.55, 0.52), (0.30, 0.30)], 0.76, "main", 0.0, 0.07)
    tau_slab([(0.75, -0.20), (1.55, -0.20), (1.70, 0.16), (0.75, 0.16)], 0.10, "panel", -0.39, 0.03)
    tau_lathe((0.40, 0.04), (-0.90, 0.04), [(0, 0.34), (0.2, 0.36), (0.8, 0.28), (1, 0.28)], "dark")
    for x, r in ((0.10, 0.47), (-0.24, 0.44), (-0.58, 0.41)):
        tau_rod(x + 0.08, 0.04, x - 0.08, 0.04, r, "main")
    tau_lathe((-0.80, 0.04), (-1.16, 0.04), [(0, 0.30), (0.5, 0.42), (1, 0.48), (1, 0.38), (0.6, 0.2)], "trim")
    blob(-1.26, -0.05, 0.04, 0.34, 0.34, 0.34, "glow")
    for a, l in ((180, 0.72), (140, 0.62), (220, 0.62), (105, 0.56), (255, 0.56)):
        w = math.radians(a)
        tube([(-1.30, -0.1, 0.04, 0.13), (-1.30 + 0.6 * l * math.cos(w), -0.1, 0.04 + 0.6 * l * math.sin(w), 0.08), (-1.30 + l * math.cos(w), -0.1, 0.04 + l * math.sin(w), 0.004)], "glow", 1, n=12)


# lasting bonuses of the commanders


def tau_extra_charges():
    """More orders in reserve: three charged cells in a holder."""
    for x, z, y in ((-0.52, 0.0, 0.1), (0.52, 0.0, 0.1), (0.0, 0.16, -0.25)):
        tau_lathe((x, z - 0.62), (x, z + 0.62), [(0, 0.20), (0.05, 0.25), (0.20, 0.25), (0.22, 0.19), (0.78, 0.19), (0.80, 0.25), (0.95, 0.25), (1, 0.18)], "main", y)
        tau_lathe((x, z - 0.34), (x, z + 0.34), [(0, 0.215), (1, 0.215)], "glow", y)
        tau_rod(x, z + 0.60, x, z + 0.78, 0.09, "trim", y)
    tau_slab([(-0.92, -0.50), (0.92, -0.50), (0.80, -0.92), (-0.80, -0.92)], 0.50, "main", -0.25, 0.06)
    tau_box(0, -0.72, 0.90, 0.14, 0.08, "panel", -0.52)


def tau_markerlit():
    """His shots find the gap: a painted plate, struck through."""
    tau_slab([(-0.62, 0.70), (0.62, 0.70), (0.74, 0.10), (0.42, -0.60), (0.0, -0.92), (-0.42, -0.60), (-0.74, 0.10)], 0.22, "dark", 0.15, 0.07)
    tau_dial(0, 0.05, [(0.56, -0.02), (0.56, -0.10), (0.46, -0.10), (0.46, -0.02)], "glow", 56, True)
    for a in (45, 135, 225, 315):
        w = math.radians(a)
        c, s = math.cos(w), math.sin(w)
        tau_rod(0.36 * c, 0.05 + 0.36 * s, 0.74 * c, 0.05 + 0.74 * s, 0.045, "glow", -0.08)
    blob(0, -0.06, 0.05, 0.12, 0.08, 0.12, "glow")
    tau_lathe((0.98, 0.86), (0.10, 0.14), [(0, 0.05), (0.03, 0.10), (0.70, 0.10), (0.80, 0.13), (1, 0.01)], "main", -0.35)


def tau_blade_mastery():
    """The honour blade in a circle of light."""
    n = 14
    tube([(0.80 * math.cos(math.radians(a)), 0.1, 0.80 * math.sin(math.radians(a)), 0.02 + 0.085 * i / n) for i, a in enumerate(range(-100, 181, 20))], "glow", 0.6, n=70)
    placed(tau_honour_blade, 0, 0, 0.60, 45, -0.2)


def tau_head(lens=1):
    """A small Fire Warrior: helmet and shoulders."""
    placed(tau_helmet, 0, 0.28, 0.62)
    tau_slab([(-0.36, -0.20), (0.36, -0.20), (0.52, -0.92), (-0.52, -0.92)], 0.46, "main", 0.12, 0.06)
    tau_box(0, -0.52, 0.30, 0.34, 0.10, "panel", -0.16)
    for s in (-1, 1):
        tau_slab([(0.36 * s, -0.10), (0.66 * s, -0.06), (0.84 * s, -0.30), (0.80 * s, -0.68), (0.46 * s, -0.72)][::s], 0.40, "main", -0.02, 0.07)


def tau_bodyguard():
    """Fire Warriors at his side: one with the shield of the guard."""
    placed(tau_head, 0, 0.06, 0.96)
    tau_slab([(-0.86, -0.02), (-0.36, 0.10), (0.02, -0.12), (-0.02, -0.66), (-0.42, -0.98), (-0.84, -0.62)], 0.12, "trim", -0.75, 0.05)
    tau_slab([(-0.72, -0.12), (-0.38, -0.03), (-0.12, -0.20), (-0.15, -0.58), (-0.42, -0.80), (-0.71, -0.54)], 0.08, "panel", -0.84, 0.03)
    blob(-0.42, -0.90, -0.38, 0.12, 0.06, 0.12, "glow")


def tau_more_bodyguards():
    """Two more of them."""
    placed(tau_head, -0.46, 0.24, 0.72, 0, 0.5)
    placed(tau_head, 0.46, 0.24, 0.72, 0, 0.5)
    placed(tau_head, 0, -0.16, 0.90, 0, -0.5)


def tau_battle_records():
    """What was learned: a data slate, lines of light."""
    tau_slab([(-0.66, 0.92), (0.50, 0.92), (0.68, 0.74), (0.68, -0.92), (-0.50, -0.92), (-0.68, -0.74)], 0.20, "main", 0.05, 0.07)
    tau_slab([(-0.52, 0.76), (0.44, 0.76), (0.54, 0.66), (0.54, -0.58), (-0.54, -0.58), (-0.54, 0.70)], 0.08, "dark", -0.08, 0.03)
    for z, a, b in ((0.58, -0.42, 0.10), (0.38, -0.42, 0.36), (0.18, -0.42, -0.04)):
        tau_box((a + b) / 2, z, b - a, 0.09, 0.06, "glow", -0.14, 0, 0.01)
    p = [(-0.42, -0.42), (-0.18, -0.20), (0.02, -0.32), (0.40, 0.06)]
    for (x0, z0), (x1, z1) in zip(p, p[1:]):
        tau_rod(x0, z0, x1, z1, 0.055, "trim", -0.18)
    tau_slab([(0.24, 0.10), (0.50, 0.18), (0.44, -0.10)], 0.08, "trim", -0.18, 0.01)
    tau_box(0, -0.76, 0.42, 0.13, 0.08, "panel", -0.08)
    tau_box(0.44, -0.76, 0.14, 0.13, 0.08, "glow", -0.08)


def tau_bonding():
    """The bond of blood: a ritual knife over linked rings."""
    for x, z in ((-0.40, -0.28), (0.40, -0.28), (0.0, 0.36)):
        n = 24
        tube([(x + 0.42 * math.cos(2 * math.pi * i / n), 0.14 * math.sin(6 * math.pi * i / n), z + 0.42 * math.sin(2 * math.pi * i / n), 0.075) for i in range(n + 1)], "main", 1, n=90)
    tube([(0, -0.45, 0.22, 0.10), (0, -0.45, -0.20, 0.17), (0, -0.45, -0.60, 0.13), (0, -0.45, -1.0, 0.004)], "trim", 0.35, edge=0.6)
    tube([(0, -0.52, 0.10, 0.02), (0, -0.55, -0.24, 0.045), (0, -0.52, -0.66, 0.01)], "glow", 0.7)
    tau_box(0, 0.28, 0.48, 0.13, 0.24, "main", -0.45, 0, 0.04, 0.03)
    tau_rod(0, 0.32, 0, 0.84, 0.085, "panel", -0.45)
    tau_rod(0, 0.80, 0, 0.96, 0.13, "trim", -0.45)


def tau_shared_sight():
    """What the drones see, all see: a lens with its light passed on to two more."""
    tau_dial(0, 0.18, [(0.60, 0.15), (0.60, -0.18), (0.48, -0.26), (0.44, -0.16)], "main", 56)
    tau_dial(0, 0.18, [(0.46, -0.10), (0.44, -0.20), (0.32, -0.22), (0.30, -0.12)], "dark", 56)
    blob(0, -0.12, 0.18, 0.29, 0.18, 0.29, "glow")
    for a in range(0, 360, 60):
        w = math.radians(a + 30)
        tau_box(0.54 * math.cos(w), 0.18 + 0.54 * math.sin(w), 0.12, 0.10, 0.08, "panel", -0.24, a + 30, 0.02)
    for s in (-1, 1):
        tau_rod(0.42 * s, -0.24, 0.62 * s, -0.56, 0.05, "glow", -0.05)
        tau_dial(0.70 * s, -0.70, [(0.27, 0.05), (0.27, -0.16), (0.20, -0.22), (0.17, -0.14)], "trim")
        blob(0.70 * s, -0.14, -0.70, 0.16, 0.10, 0.16, "glow")


def tau_sense_of_stone():
    """He does not feel it: a carved standing stone, its cracks closing with light."""
    tau_slab([(-0.44, 0.62), (-0.16, 0.98), (0.26, 0.90), (0.50, 0.48), (0.60, -0.86), (-0.60, -0.86)], 0.52, "trim", 0.0, 0.10)
    p = [(0.10, 0.84), (-0.06, 0.52), (0.14, 0.26), (-0.10, -0.06), (0.08, -0.36), (-0.04, -0.72)]
    for (x0, z0), (x1, z1) in zip(p, p[1:]):
        tube([(x0, -0.27, z0, 0.055), ((x0 + x1) / 2, -0.27, (z0 + z1) / 2, 0.07), (x1, -0.27, z1, 0.055)], "glow", 0.6, n=8)
    for x0, z0, x1, z1 in ((0.14, 0.26, 0.40, 0.36), (-0.10, -0.06, -0.42, 0.04), (0.08, -0.36, 0.42, -0.46)):
        tube([(x0, -0.27, z0, 0.05), ((x0 + x1) / 2, -0.27, (z0 + z1) / 2, 0.045), (x1, -0.27, z1, 0.004)], "glow", 0.6, n=8)
    tau_slab([(-0.84, -0.78), (0.84, -0.78), (0.96, -1.0), (-0.96, -1.0)], 0.70, "main", -0.05, 0.06)


# abilities


def tau_markerlights():
    """Beams that meet on one target."""
    tau_dial(0.0, -0.10, [(0.50, 0.0), (0.50, -0.10), (0.37, -0.10), (0.37, 0.0)], "trim", 56, True)
    blob(0, -0.10, -0.10, 0.17, 0.12, 0.17, "glow")
    for a in (90, 210, 330):
        w = math.radians(a)
        c, s = math.cos(w), math.sin(w)
        tube([(1.0 * c, -0.05, -0.10 + 1.0 * s, 0.11), (0.6 * c, -0.05, -0.10 + 0.6 * s, 0.075), (0.16 * c, -0.05, -0.10 + 0.16 * s, 0.04)], "glow", 1)
        placed(lambda: (tau_lathe((0, 0.34), (0, -0.20), [(0, 0.14), (0.1, 0.19), (0.7, 0.19), (0.75, 0.24), (1, 0.24)], "main"), tau_rod(0, 0.12, 0, 0.02, 0.205, "panel")), 1.0 * c, -0.10 + 1.0 * s, 0.9, 90 - a, -0.1)


def tau_nova_charge():
    """The reactor overcharged: a caged star that breaks out."""
    blob(0, 0, 0, 0.44, 0.40, 0.44, "glow")
    for a in range(0, 360, 30):
        w, l = math.radians(a), 1.05 if a % 60 == 0 else 0.76
        tube([(0.34 * math.cos(w), -0.1, 0.34 * math.sin(w), 0.12), (0.62 * math.cos(w), -0.1, 0.62 * math.sin(w), 0.07), (l * math.cos(w), -0.1, l * math.sin(w), 0.004)], "glow", 1, n=12)
    for a in (30, 150, 270):
        n, pts = 12, []
        outer = [(0.80 * math.cos(math.radians(a - 42 + 84 * i / n)), 0.80 * math.sin(math.radians(a - 42 + 84 * i / n))) for i in range(n + 1)]
        inner = [(x * 0.70, z * 0.70) for x, z in outer]
        for i in range(n):
            tau_slab([outer[i], outer[i + 1], inner[i + 1], inner[i]], 0.24, "main" if 0 < i < n - 1 else "trim", -0.28, 0.01)


# stratagems


def tau_ion_strike():
    """A beam out of orbit."""
    tau_lathe((0.24, 1.05), (-0.10, -0.52), [(0, 0.20), (1, 0.20)], "glow")
    for s in (-1, 1):
        tau_lathe((0.24 + 0.34 * s, 1.05), (-0.10 + 0.27 * s, -0.40), [(0, 0.05), (1, 0.04)], "glow", 0.1)
    blob(-0.10, -0.05, -0.58, 0.44, 0.36, 0.26, "glow")
    for a, l in ((8, 1.0), (38, 0.86), (66, 0.6), (114, 0.6), (142, 0.86), (172, 1.0)):
        w = math.radians(a)
        tube([(-0.10, -0.2, -0.60, 0.16), (-0.10 + 0.55 * l * math.cos(w), -0.2, -0.60 + 0.55 * l * math.sin(w) * 0.8, 0.09), (-0.10 + l * math.cos(w), -0.2, -0.60 + l * math.sin(w) * 0.8, 0.004)], "glow", 1, n=12)
    rnd = random.Random(4)
    for i in range(9):
        x = -1.0 + 0.225 * i
        blob(x, -0.30, -0.92, rnd.uniform(0.13, 0.20), 0.14, rnd.uniform(0.10, 0.17), "dark", rnd.uniform(-30, 30), 0.3, i)


def tau_kauyon():
    """The patient trap: drones closing round a light."""
    blob(0, 0, -0.04, 0.22, 0.20, 0.22, "glow")
    tau_dial(0, -0.04, [(0.40, 0.0), (0.40, -0.06), (0.34, -0.06), (0.34, 0.0)], "glow", 56, True)
    for a, k in ((90, 0.40), (18, 0.38), (162, 0.38), (-54, 0.42), (234, 0.42)):
        w = math.radians(a)
        x, z = 0.80 * math.cos(w), -0.02 + 0.78 * math.sin(w)
        tube([(x * 0.80, 0.1, z * 0.80, 0.05), (x * 0.5, 0.1, z * 0.5, 0.03), (x * 0.3, 0.1, z * 0.3, 0.004)], "glow", 1, n=12)
        placed(lambda: tau_drone_body(), x, z, k, 0, -0.3)


def tau_suit():
    """A battlesuit to the waist, from the front; a dark frame behind it joins the parts."""
    tau_slab([(-0.62, 0.62), (0.62, 0.62), (0.90, 0.16), (0.84, -0.72), (0.60, -0.72), (0.52, -0.16), (0.26, -0.80), (-0.26, -0.80), (-0.52, -0.16), (-0.60, -0.72), (-0.84, -0.72), (-0.90, 0.16)], 0.20, "dark", 0.34, 0.04)
    tau_slab([(-0.40, 0.30), (0.40, 0.30), (0.46, -0.10), (0.24, -0.62), (-0.24, -0.62), (-0.46, -0.10)], 0.56, "main", 0.0, 0.07)
    tau_slab([(-0.20, 0.10), (0.20, 0.10), (0.14, -0.40), (-0.14, -0.40)], 0.10, "panel", -0.30, 0.03)
    tau_box(0, 0.54, 0.42, 0.34, 0.44, "main", -0.12, 0, 0.05, 0.08)
    tau_box(0, 0.54, 0.30, 0.11, 0.10, "dark", -0.33)
    tau_box(0.05, 0.54, 0.13, 0.07, 0.06, "glow", -0.40, 0, 0.01)
    for s in (-1, 1):
        tau_slab([(0.42 * s, 0.40), (0.84 * s, 0.34), (0.96 * s, 0.02), (0.80 * s, -0.20), (0.46 * s, -0.06)][::s], 0.50, "main", -0.05, 0.07)
        tau_slab([(0.54 * s, 0.24), (0.76 * s, 0.20), (0.80 * s, 0.02), (0.56 * s, 0.06)][::s], 0.08, "trim", -0.32, 0.03)
        tau_box(0.44 * s, 0.76, 0.22, 0.64, 0.34, "main", 0.28, -10 * s, 0.05, 0.05)
        tau_box(0.50 * s, 1.06, 0.18, 0.10, 0.28, "glow", 0.28, -10 * s, 0.02)
        tau_box(0.76 * s, -0.42, 0.26, 0.42, 0.36, "dark", -0.05, 4 * s, 0.05)
        tau_box(0.78 * s, -0.80, 0.30, 0.44, 0.40, "main", -0.08, 0, 0.06, 0.06)


def tau_stealth_field():
    """A battlesuit, half gone: bands of it are missing where the field takes hold."""
    tau_suit()
    bpy.context.view_layer.update()
    for z in (0.80, 0.42, 0.04, -0.34, -0.72):
        cut = mesh("cut", [Vector((x, y, z + h)) for x in (0.16, 2.0) for y in (-3, 3) for h in (-0.075, 0.075)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], "dark")
        for o in list(bpy.data.objects):
            if o.type != "MESH" or o.name.startswith("cut"):
                continue
            m = o.modifiers.new("cut", "BOOLEAN")
            m.operation, m.object = "DIFFERENCE", cut
        cut.hide_render = True


def tau_turret_drop():
    """A drone turret coming down on its thrusters."""
    placed(tau_turret_burst, 0.06, 0.26, 0.74, 8)
    for x, l in ((-0.42, 0.62), (0.08, 0.80), (0.56, 0.62)):
        tube([(x, -0.1, -0.42 - 0.10 * x, 0.13), (x - 0.06, -0.1, -0.42 - l * 0.5, 0.11), (x - 0.12, -0.1, -0.42 - l, 0.004)], "glow", 1)


def tau_riptide():
    """The Riptide lands: its round reactor shield, the great gun, missiles on its back."""
    placed(tau_suit, 0.10, 0.10, 0.80, 0, 0.0)
    tau_dial(0.66, -0.10, [(0.44, -0.30), (0.44, -0.42), (0.34, -0.50), (0.30, -0.42)], "main", 48)
    tau_dial(0.66, -0.10, [(0.31, -0.40), (0.29, -0.46), (0.22, -0.46), (0.20, -0.40)], "dark", 48)
    blob(0.66, -0.44, -0.10, 0.19, 0.10, 0.19, "glow")
    for s in (-1, 1):
        placed(tau_pod, 0.10 + 0.52 * s, 0.86, 0.36, 0, -0.1)
    placed(tau_burst_cannon, -0.52, -0.40, 0.42, -24, -0.7)
    for x, l in ((-0.14, 0.50), (0.34, 0.50)):
        tube([(x, 0.2, -0.52, 0.15), (x, 0.2, -0.52 - l * 0.5, 0.12), (x, 0.2, -0.52 - l, 0.004)], "glow", 1)
