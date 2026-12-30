# Eldar (pack eld): read by scene.py, uses its parts (tube, blob, plate, mesh, placed). Bone-white shells in long curves, black between
# them, round gems, one violet glow each; no straight edge, no rivet. Muzzles and points lie on the left.


def eld_solid(verts, faces, mat, smooth=True):
    """A closed mesh whose faces all look outwards (the worn edges of a material need that)."""
    import bmesh
    o = mesh("eld", verts, faces, mat)
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()
    o.data.polygons.foreach_set("use_smooth", [smooth] * len(o.data.polygons))
    return o


def eld_hull(stations, mat="main", y=0.0, n=70, ring=36, full=0.85):
    """A gun's shell from its side view: (x, top, bottom, depth) along x, the sections oval (full < 1: fuller than an ellipse)."""
    path = spline(stations, n)
    verts, faces = [], []
    for x, top, low, d in path:
        for j in range(ring):
            w = 2 * math.pi * j / ring
            c, s = math.cos(w), math.sin(w)
            c, s = math.copysign(abs(c) ** full, c), math.copysign(abs(s) ** full, s)
            verts.append(Vector((x, y + max(d, 0.003) * c, (top + low) / 2 + max((top - low) / 2, 0.003) * s)))
    for i in range(n):
        for j in range(ring):
            faces.append((i * ring + j, i * ring + (j + 1) % ring, (i + 1) * ring + (j + 1) % ring, (i + 1) * ring + j))
    return eld_solid(verts, faces + [tuple(range(ring)), tuple(range(n * ring, (n + 1) * ring))], mat)


def eld_blade(back, edge, mat="main", thick=0.10, y=0.0, n=60, keel=0.35):
    """A blade or a sheet between two curves of (x, z): thickest at keel, sharp on both sides. Crescents and hooks too."""
    a, b, m = spline(back, n), spline(edge, n), 12
    verts, faces = [], []
    for side in (-1, 1):
        for p, q in zip(a, b):
            for j in range(m + 1):
                t = j / m
                h = t / keel if t < keel else (1 - t) / (1 - keel)
                verts.append(Vector((p[0] + (q[0] - p[0]) * t, y + side * thick * (0.06 + 0.94 * h ** 0.8), p[1] + (q[1] - p[1]) * t)))
    w = m + 1
    at = lambda s, i, j: s * (n + 1) * w + i * w + j
    for i in range(n):
        for s in (0, 1):
            faces += [(at(s, i, j), at(s, i, j + 1), at(s, i + 1, j + 1), at(s, i + 1, j)) for j in range(m)]
        faces += [(at(0, i, j), at(0, i + 1, j), at(1, i + 1, j), at(1, i, j)) for j in (0, m)]
    for i in (0, n):
        faces += [(at(0, i, j), at(0, i, j + 1), at(1, i, j + 1), at(1, i, j)) for j in range(m)]
    return eld_solid(verts, faces, mat)


def eld_glass(o):
    """The glow, but lit from outside too: its faces and its bulge can be told apart."""
    if "eld_glass" not in MATS:
        m = material("glow").copy()
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = srgb(PAL["glow"][1])
        b.inputs["Emission Strength"].default_value = 0.22
        b.inputs["Roughness"].default_value = 0.22
        MATS["eld_glass"] = m
    o.data.materials[0] = MATS["eld_glass"]
    return o


def eld_crystal(points, ring=6, flat=1.0):
    """A cut stone along (x, y, z, radius): straight between the points, flat faces."""
    verts, faces = [], []
    for i, (x, y, z, r) in enumerate(points):
        p, q = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        d = Vector((q[0] - p[0], q[1] - p[1], q[2] - p[2])).normalized()
        side = Vector((0, 1, 0)).cross(d).normalized()
        up = d.cross(side)
        for j in range(ring):
            w = 2 * math.pi * (j + 0.25) / ring
            verts.append(Vector((x, y, z)) + side * (math.cos(w) * max(r, 0.003)) + up * (math.sin(w) * max(r, 0.003) * flat))
    k = len(points) - 1
    for i in range(k):
        faces += [(i * ring + j, i * ring + (j + 1) % ring, (i + 1) * ring + (j + 1) % ring, (i + 1) * ring + j) for j in range(ring)]
    return eld_glass(eld_solid(verts, faces + [tuple(range(ring)), tuple(range(k * ring, (k + 1) * ring))], "glow", False))


def eld_fin(points, mat="main", flat=0.45, edge=0.45, n=50):
    """A horn or fin: (x, y, z, radius), sharp along its sides."""
    tube(points, mat, flat, n=n, edge=edge)


def eld_ring(x, r, w=0.06, mat="trim", z=0.0, y=0.0):
    """A round band about a barrel along x."""
    tube([(x - w, y, z, r * 0.86), (x - w * 0.5, y, z, r), (x + w * 0.5, y, z, r), (x + w, y, z, r * 0.86)], mat, 1, n=14, ring=32)


def eld_hoop(x, z, r, w, mat="main", y=0.0, high=1.0):
    """A hoop seen from the front."""
    tube([(x + r * math.cos(2 * math.pi * i / 24), y, z + r * high * math.sin(2 * math.pi * i / 24), w) for i in range(25)], mat, 1, n=96, ring=16)


def eld_gem(x, z, r, y=-0.3, high=1.0, turn=0.0):
    """A round stone in a black setting."""
    blob(x, y, z, r * 1.38, r * 0.55, r * 1.38 * high, "trim", turn)
    blob(x, y - r * 0.40, z, r, r * 0.55, r * high, "glow", turn)


def eld_grip(x, z, k=1.0, y=-0.02):
    tube([(x, y, z + 0.08, 0.13 * k), (x + 0.08 * k, y, z - 0.24 * k, 0.135 * k), (x + 0.24 * k, y, z - 0.56 * k, 0.125 * k)], "dark", 0.9, ribs=4, rib=0.16)


def eld_disc(x, z, r, y=-0.10):
    """The round magazine of a shuriken weapon."""
    blob(x, y, z, r, r * 0.42, r, "main")
    eld_hoop(x, z, r * 0.74, r * 0.085, "trim", y - r * 0.30)
    eld_gem(x, z, r * 0.33, y - r * 0.42)


def eld_flames(x, z, k=1.0, y=-0.05, long=1.0):
    """Fire towards the left from (x, z)."""
    for z0, z1, l, r in ((0.0, 0.05, 1.0, 0.24), (0.12, 0.40, 0.72, 0.16), (-0.12, -0.36, 0.76, 0.16)):
        l *= long
        tube([(x + 0.04, y, z + z0 * 0.5 * k, 0.07 * k), (x - 0.30 * l * k, y, z + z0 * 1.4 * k, r * k), (x - 0.62 * l * k, y, z + (z0 * 0.6 + z1 * 0.5) * k, r * 0.66 * k), (x - 1.0 * l * k, y, z + z1 * k, 0.004)], "glow", 0.8)


def eld_yaw(make, a, x=0.0, z=0.0, k=1.0):
    """A sculpt whose muzzle turns towards the viewer by a degrees."""
    old = set(bpy.data.objects)
    make()
    bpy.context.view_layer.update()
    m = Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Diagonal((k, k, k, 1))
    for o in set(bpy.data.objects) - old:
        o.matrix_world = m @ o.matrix_world


# points and buildings


def eld_post():
    """A taken point: a listening shrine, one tall bent spire that holds a stone."""
    tube([(0.0, 0, -1.0, 0.62), (0.0, 0, -0.86, 0.50), (-0.06, 0, -0.62, 0.27), (-0.22, 0, -0.10, 0.21), (-0.20, 0, 0.36, 0.17), (0.04, 0, 0.78, 0.10), (0.40, 0, 1.08, 0.004)], "main", 0.8, n=70)
    tube([(0.12, -0.12, -0.78, 0.20), (0.46, -0.14, -0.44, 0.17), (0.56, -0.12, 0.02, 0.12), (0.36, -0.10, 0.46, 0.004)], "main", 0.8)
    tube([(-0.16, 0.06, -0.74, 0.18), (-0.52, 0.06, -0.52, 0.12), (-0.66, 0.06, -0.14, 0.004)], "trim", 0.8)
    eld_gem(0.13, 0.10, 0.21, -0.12, 1.15)


def eld_generator():
    """A tapped power point: a crystal between two horns."""
    tube([(0, 0, -1.0, 0.72), (0, 0, -0.84, 0.60), (0, 0, -0.66, 0.34)], "main", 0.8)
    tube([(0, 0, -0.70, 0.38), (0, 0, -0.60, 0.38), (0, 0, -0.52, 0.28)], "trim", 0.8)
    eld_crystal([(0, 0, -0.62, 0.16), (0, 0, -0.20, 0.33), (0, 0, 0.34, 0.27), (0, 0, 0.88, 0.0)], 6)
    for s in (-1, 1):
        eld_fin([(0.30 * s, -0.05, -0.84, 0.20), (0.70 * s, -0.05, -0.50, 0.21), (0.82 * s, -0.05, 0.06, 0.17), (0.66 * s, -0.05, 0.62, 0.10), (0.34 * s, -0.05, 1.0, 0.004)], "main", 0.7, 0.25)


def eld_portal():
    """The greater portal: two great horns that nearly meet, the webway open between them."""
    blob(0, 0.45, -0.06, 0.58, 0.10, 0.90, "glow")
    for a in (0, 120, 240):  # the way in turns
        w = [math.radians(a + 34 * i) for i in range(6)]
        tube([(0.09 * (i + 0.6) * math.cos(v), 0.33, -0.04 + 0.125 * (i + 0.6) * math.sin(v), (0.02, 0.035, 0.045, 0.045, 0.03, 0.004)[i]) for i, v in enumerate(w)], "trim", 0.6)
    for s in (-1, 1):
        eld_fin([(0.50 * s, 0, -1.0, 0.26), (0.78 * s, 0, -0.52, 0.23), (0.80 * s, 0, 0.10, 0.20), (0.56 * s, 0, 0.66, 0.15), (0.08 * s, 0, 1.02, 0.01)], "main", 0.8, 0.2)
        eld_fin([(0.42 * s, 0.14, -0.86, 0.12), (0.60 * s, 0.14, -0.40, 0.13), (0.60 * s, 0.14, 0.14, 0.12), (0.38 * s, 0.14, 0.60, 0.09), (0.03 * s, 0.14, 0.84, 0.01)], "trim", 0.8, 0.2)
        eld_fin([(0.84 * s, 0.05, -0.30, 0.12), (1.04 * s, 0.05, 0.04, 0.10), (1.02 * s, 0.05, 0.46, 0.004)], "main", 0.6, 0.3)
        eld_gem(0.76 * s, -0.40, 0.085, -0.20)
    eld_hull([(-1.04, -0.98, -1.04, 0.1), (-0.6, -0.80, -1.18, 0.4), (0.6, -0.80, -1.18, 0.4), (1.04, -0.98, -1.04, 0.1)], "main", -0.05)


# wide weapons


def eld_lance(fin=True):
    """Long and thin, a crystal between two prongs at its tip."""
    eld_hull([(1.90, 0.10, 0.02, 0.04), (1.50, 0.26, -0.16, 0.20), (0.95, 0.30, -0.24, 0.26), (0.40, 0.20, -0.17, 0.20), (0.05, 0.13, -0.12, 0.13)])
    tube([(0.30, 0, 0, 0.14), (-0.40, 0, 0, 0.115), (-1.05, 0, 0, 0.10)], "main", 1)
    for x, r in ((0.06, 0.17), (-0.50, 0.15), (-1.02, 0.17)):
        eld_ring(x, r, 0.06)
    for s in (1, -1):
        eld_fin([(-0.88, -0.03, 0.06 * s, 0.09), (-1.14, -0.03, 0.27 * s, 0.10), (-1.52, -0.03, 0.22 * s, 0.004)], "main", 0.6)
    eld_crystal([(-1.00, 0, 0, 0.08), (-1.28, 0, 0, 0.165), (-1.92, 0, 0, 0.0)], 6)
    if fin:
        eld_fin([(0.70, 0, 0.18, 0.17), (1.14, 0, 0.44, 0.15), (1.68, 0, 0.62, 0.004)], "main", 0.5)
        tube([(0.98, 0.02, -0.16, 0.19), (0.92, 0.02, -0.40, 0.12), (1.06, 0.02, -0.62, 0.22)], "trim", 0.9)
        eld_gem(0.96, 0.03, 0.115, -0.24)


def eld_bright_lance():
    eld_lance()


def eld_twin_lances():
    """Two of them, one above the other, on one yoke."""
    placed(lambda: eld_lance(False), 0, 0.36, 1.0, 0, -0.05)
    placed(lambda: eld_lance(False), 0, -0.36, 1.0, 0, -0.05)
    eld_blade([(1.02, 0.72), (0.44, 0.40), (0.30, 0.0), (0.44, -0.40), (1.02, -0.72)], [(1.02, 0.72), (0.98, 0.34), (0.90, 0.0), (0.98, -0.34), (1.02, -0.72)], "trim", 0.16, -0.26)
    eld_gem(0.62, 0, 0.14, -0.38)


def eld_dragon_flamer():
    """A flamer with a dragon's head for a muzzle."""
    eld_hull([(1.94, 0.26, 0.22, 0.02), (1.84, 0.34, 0.08, 0.08), (1.50, 0.34, -0.06, 0.18), (0.95, 0.30, -0.24, 0.26), (0.40, 0.24, -0.20, 0.22), (0.10, 0.20, -0.16, 0.18)])
    tube([(0.92, 0, -0.10, 0.16), (0.70, -0.02, -0.46, 0.25), (0.30, -0.02, -0.52, 0.21), (0.08, -0.02, -0.40, 0.05)], "trim", 0.9)
    eld_grip(1.24, -0.14)
    # head: upper jaw with a hooked beak, lower jaw, crest
    eld_hull([(0.34, 0.26, -0.16, 0.20), (0.02, 0.44, -0.08, 0.30), (-0.32, 0.46, 0.06, 0.28), (-0.72, 0.36, 0.13, 0.20), (-0.98, 0.26, 0.05, 0.10), (-1.08, 0.06, -0.02, 0.02)])
    eld_hull([(0.20, 0.02, -0.26, 0.20), (-0.10, -0.14, -0.38, 0.20), (-0.46, -0.27, -0.42, 0.15), (-0.80, -0.24, -0.32, 0.05)])
    for x0, z0, x1, z1, x2, z2, r in ((-0.10, 0.36, 0.30, 0.66, 0.92, 0.76, 0.13), (0.06, 0.20, 0.42, 0.40, 0.86, 0.44, 0.10)):
        eld_fin([(x0, -0.16, z0, r), (x1, -0.16, z1, r), (x2, -0.10, z2, 0.004)], "trim" if r < 0.12 else "main", 0.6)
    for x, z, l in ((-0.88, 0.10, -0.20), (-0.60, 0.12, -0.15), (-0.62, -0.24, 0.16)):
        tube([(x, -0.14, z, 0.055), (x - 0.03, -0.14, z + l, 0.004)], "main", 1)
    tube([(-0.12, -0.30, 0.26, 0.02), (-0.28, -0.33, 0.27, 0.065), (-0.44, -0.28, 0.22, 0.01)], "trim", 0.8)
    tube([(0.0, 0, -0.10, 0.12), (-0.50, 0, -0.08, 0.13), (-0.95, 0, -0.10, 0.20), (-1.40, 0, -0.06, 0.17), (-1.92, 0, 0.10, 0.004)], "glow", 0.9)
    for z1, x1, r in ((0.34, -1.72, 0.13), (-0.44, -1.66, 0.14)):
        tube([(-0.80, 0.02, -0.08, 0.10), (-1.10, 0.02, -0.08 + z1 * 0.35, r), (-1.40, 0.02, z1 * 0.72, r * 0.75), (x1, 0.02, z1 * 1.1, 0.004)], "glow", 0.8)


def eld_scatter_laser():
    """A round housing and a bundle of short barrels, a light in each."""
    eld_hull([(1.92, 0.20, 0.06, 0.04), (1.55, 0.44, -0.24, 0.24), (0.95, 0.58, -0.50, 0.42), (0.30, 0.56, -0.54, 0.44), (-0.06, 0.46, -0.46, 0.36)])
    eld_fin([(0.60, 0, 0.44, 0.17), (1.10, 0, 0.70, 0.15), (1.70, 0, 0.80, 0.004)], "main", 0.5)
    tube([(0.04, 0, 0, 0.45), (-0.10, 0, 0, 0.50), (-0.24, 0, 0, 0.42)], "trim", 0.9, ring=32)
    for z, y, x in ((0.33, 0.0, -1.42), (-0.33, 0.0, -1.42), (0.115, -0.24, -1.66), (-0.115, -0.24, -1.66)):
        tube([(-0.10, y, z, 0.115), (-0.60, y, z, 0.10), (x + 0.30, y, z, 0.095), (x + 0.12, y, z, 0.125), (x, y, z, 0.105)], "main", 1)
        tube([(x + 0.04, y, z, 0.085), (x - 0.10, y, z, 0.075), (x - 0.24, y, z, 0.004)], "glow", 1)
    tube([(-0.72, -0.08, 0, 0.40), (-0.80, -0.08, 0, 0.44), (-0.88, -0.08, 0, 0.40)], "trim", 0.85, ring=32)
    eld_gem(0.72, 0.02, 0.19, -0.42)


def eld_prism_cannon():
    """A long gun that ends in one great cut crystal."""
    eld_hull([(1.92, 0.12, 0.0, 0.04), (1.55, 0.38, -0.22, 0.24), (1.05, 0.42, -0.36, 0.34), (0.45, 0.26, -0.24, 0.24), (0.0, 0.17, -0.16, 0.16), (-0.42, 0.20, -0.20, 0.20)])
    eld_fin([(0.86, 0, 0.30, 0.18), (1.26, 0, 0.58, 0.15), (1.78, 0, 0.74, 0.004)], "main", 0.5)
    for x, r in ((0.28, 0.26), (-0.08, 0.23)):
        eld_ring(x, r, 0.07)
    for s in (1, -1):
        eld_fin([(-0.30, -0.05, 0.10 * s, 0.17), (-0.62, -0.05, 0.50 * s, 0.17), (-1.14, -0.05, 0.62 * s, 0.11), (-1.52, -0.05, 0.42 * s, 0.004)], "main", 0.7, 0.25)
    eld_crystal([(-0.42, 0, 0, 0.12), (-0.82, 0, 0, 0.40), (-1.24, 0, 0, 0.40), (-1.90, 0, 0, 0.0)], 6)
    eld_gem(1.10, 0.02, 0.15, -0.34)


def eld_starcannons():
    """Two guns, plasma in round bulbs along each barrel, a trumpet for a mouth."""
    for z in (0.40, -0.40):
        s = 1 if z > 0 else -1
        eld_hull([(1.92, z + 0.30 * s, z + 0.24 * s, 0.03), (1.50, z + 0.26, z - 0.16, 0.18), (1.05, z + 0.29, z - 0.27, 0.27), (0.66, z + 0.18, z - 0.18, 0.18)])
        tube([(0.80, 0, z, 0.13), (-1.30, 0, z, 0.11)], "trim", 1)
        for x, r in ((0.34, 0.29), (-0.42, 0.25)):
            eld_glass(blob(x, 0, z, r, r, r, "glow"))
            for d in (-1, 1):
                eld_ring(x + d * r * 0.92, r * 0.80, 0.085, "main", z)
        tube([(-0.78, 0, z, 0.14), (-1.20, 0, z, 0.13), (-1.56, 0, z, 0.19), (-1.84, 0, z, 0.32), (-1.86, 0, z, 0.24)], "main", 1, ring=32)
        eld_ring(-1.22, 0.17, 0.06, "trim", z)
    eld_blade([(1.30, 0.46), (0.86, 0.20), (0.78, 0.0), (0.86, -0.20), (1.30, -0.46)], [(1.30, 0.46), (1.24, 0.20), (1.18, 0.0), (1.24, -0.20), (1.30, -0.46)], "trim", 0.16, -0.22)


def eld_shuriken(long=0.0, disc=True):
    """The heavy shuriken gun: a broad flat shell bent like a wing, the disc on top."""
    eld_hull([(1.95, -0.23, -0.27, 0.02), (1.86, -0.12, -0.34, 0.09), (1.52, 0.10, -0.32, 0.20), (0.95, 0.28, -0.26, 0.30), (0.20, 0.32, -0.16, 0.32), (-0.60, 0.28, -0.04, 0.27), (-1.30, 0.18, 0.0, 0.20), (-1.70, 0.09, -0.04, 0.14)])
    eld_hull([(1.10, -0.10, -0.40, 0.16), (0.50, -0.06, -0.44, 0.24), (-0.30, 0.02, -0.34, 0.24), (-1.10, 0.06, -0.20, 0.18), (-1.86, 0.02, -0.13, 0.12)], "trim")
    eld_fin([(0.30, -0.06, -0.30, 0.13), (-0.40, -0.10, -0.42, 0.13), (-1.20, -0.08, -0.32, 0.10), (-1.80, -0.02, -0.12, 0.004)], "main", 0.6)
    eld_grip(1.10, -0.30, 1.0)
    eld_disc(0.42, 0.40, 0.44, -0.12)
    eld_fin([(0.90, 0, 0.18, 0.13), (1.30, 0, 0.36, 0.12), (1.76, 0, 0.40, 0.004)], "main", 0.5)


def eld_shuriken_cannon():
    eld_shuriken()


def eld_wraithcannon():
    """Heavy and smooth: one great bulb, a muzzle of rings."""
    def gun():
        eld_hull([(1.95, 0.20, 0.0, 0.05), (1.60, 0.36, -0.20, 0.22), (1.15, 0.40, -0.36, 0.34), (0.70, 0.34, -0.30, 0.30)])
        blob(0.40, 0, 0.02, 0.66, 0.60, 0.62, "main")
        tube([(0.0, 0, 0, 0.34), (-0.50, 0, 0, 0.27), (-0.95, 0, 0, 0.29)], "trim", 1)
        for x, r in ((-0.44, 0.40), (-0.86, 0.45)):
            eld_ring(x, r, 0.10, "main")
        tube([(-1.08, 0, 0, 0.38), (-1.28, 0, 0, 0.54), (-1.46, 0, 0, 0.58), (-1.50, 0, 0, 0.44)], "main", 1, ring=36)
        blob(-1.50, 0, 0, 0.12, 0.44, 0.44, "glow")
        eld_grip(1.10, -0.32, 1.05)
        eld_fin([(0.60, 0, 0.46, 0.17), (1.06, 0, 0.70, 0.15), (1.66, 0, 0.76, 0.004)], "main", 0.5)
        eld_gem(0.46, 0.04, 0.19, -0.60)
    eld_yaw(gun, 24)


def eld_d_cannon():
    """Short and fat: a wide mouth, a hole in the light."""
    def gun():
        eld_hull([(1.70, 0.30, -0.10, 0.10), (1.36, 0.58, -0.38, 0.40), (0.80, 0.62, -0.56, 0.52), (0.20, 0.50, -0.48, 0.46), (-0.20, 0.44, -0.44, 0.44)])
        tube([(0.10, 0, 0, 0.46), (-0.12, 0, 0, 0.58), (-0.34, 0, 0, 0.60), (-0.56, 0, 0, 0.50)], "trim", 1, ring=36)
        tube([(-0.36, 0, 0, 0.48), (-0.70, 0, 0, 0.72), (-0.98, 0, 0, 0.86), (-1.10, 0, 0, 0.84), (-1.12, 0, 0, 0.70)], "main", 1, ring=40)
        blob(-1.10, 0, 0, 0.09, 0.68, 0.68, "glow")
        blob(-1.17, 0, 0, 0.07, 0.36, 0.36, "trim")
        eld_fin([(0.60, 0, 0.48, 0.20), (1.02, 0, 0.82, 0.17), (1.66, 0, 0.94, 0.004)], "main", 0.6)
    eld_yaw(gun, 40, -0.1)


def eld_d_scythe():
    """A fan instead of a barrel, a sheet of light before it."""
    eld_hull([(1.94, 0.22, 0.18, 0.02), (1.84, 0.32, 0.04, 0.09), (1.50, 0.34, -0.12, 0.20), (1.05, 0.32, -0.30, 0.30), (0.45, 0.30, -0.28, 0.28), (-0.05, 0.22, -0.22, 0.20)])
    eld_grip(1.20, -0.20)
    eld_blade([(-1.16, 0.96), (-0.46, 0.70), (-0.02, 0.0), (-0.46, -0.70), (-1.16, -0.96)], [(-1.16, 0.96), (-0.72, 0.50), (-0.52, 0.0), (-0.72, -0.50), (-1.16, -0.96)], "main", 0.20, -0.05)
    eld_blade([(-1.10, 0.84), (-0.70, 0.42), (-0.52, 0.0), (-0.70, -0.42), (-1.10, -0.84)], [(-1.16, 0.84), (-1.60, 0.50), (-1.80, 0.0), (-1.60, -0.50), (-1.16, -0.84)], "glow", 0.05, 0.08)
    eld_ring(0.16, 0.30, 0.09)
    eld_gem(0.80, 0.0, 0.17, -0.28)
    eld_fin([(0.60, 0, 0.22, 0.15), (1.02, 0, 0.50, 0.14), (1.60, 0, 0.62, 0.004)], "main", 0.5)


def eld_firepike():
    """Long and slender, one swelling, a tongue of flame."""
    eld_hull([(1.95, -0.16, -0.19, 0.02), (1.86, -0.05, -0.27, 0.09), (1.52, 0.10, -0.24, 0.16), (1.00, 0.26, -0.22, 0.24), (0.55, 0.20, -0.18, 0.20), (0.25, 0.13, -0.13, 0.13)])
    tube([(0.40, 0, 0, 0.13), (-0.60, 0, 0, 0.11), (-1.06, 0, 0, 0.11)], "trim", 1)
    blob(-0.05, 0, 0, 0.36, 0.25, 0.25, "main")
    tube([(-0.44, 0, 0, 0.12), (-0.64, 0, 0, 0.18), (-0.98, 0, 0, 0.16), (-1.20, 0, 0, 0.24), (-1.28, 0, 0, 0.18)], "main", 1)
    eld_flames(-1.24, 0, 0.68)
    eld_grip(1.12, -0.18)
    tube([(0.62, 0, -0.10, 0.10), (0.30, 0, -0.38, 0.11), (-0.20, 0, -0.38, 0.09), (-0.46, 0, -0.10, 0.05)], "dark", 1)
    eld_fin([(0.76, 0, 0.18, 0.13), (1.16, 0, 0.40, 0.12), (1.66, 0, 0.48, 0.004)], "main", 0.5)
    eld_gem(-0.05, 0.0, 0.12, -0.22)


def eld_starshot():
    """One sleek missile."""
    eld_hull([(-1.92, 0.01, -0.01, 0.01), (-1.55, 0.17, -0.17, 0.17), (-0.95, 0.32, -0.32, 0.32), (-0.10, 0.36, -0.36, 0.36), (0.70, 0.27, -0.27, 0.27), (1.24, 0.18, -0.18, 0.18)], full=1.0)
    eld_ring(-0.86, 0.35, 0.07, "dark")
    eld_ring(0.62, 0.30, 0.07, "dark")
    for s in (1, -1):
        eld_blade([(0.36, 0.22 * s), (1.00, 0.62 * s), (1.80, 0.84 * s)], [(1.30, 0.12 * s), (1.38, 0.38 * s), (1.80, 0.84 * s)], "main", 0.08)
        eld_blade([(-0.60, 0.28 * s), (-0.20, 0.50 * s), (0.30, 0.58 * s)], [(0.05, 0.30 * s), (0.06, 0.42 * s), (0.30, 0.58 * s)], "trim", 0.06)
    eld_fin([(0.55, -0.26, 0, 0.12), (1.05, -0.40, 0, 0.13), (1.66, -0.44, 0, 0.004)], "trim", 0.6)
    eld_ring(1.26, 0.22, 0.09)
    tube([(1.26, 0, 0, 0.15), (1.48, 0, 0, 0.17), (1.92, 0, 0, 0.004)], "glow", 1)
    eld_gem(-0.30, 0.0, 0.17, -0.32)


def eld_cat(muzzle=-1.88, sight=False, k=1.0):
    """The shuriken catapult: slim shell, flat muzzle, disc behind it."""
    at = lambda t: 0.10 + (muzzle - 0.10) * t
    eld_hull([(1.95, -0.22, -0.27, 0.02), (1.86, -0.09, -0.36, 0.09), (1.62, 0.06, -0.34, 0.15), (1.20, 0.22, -0.16, 0.22), (0.60, 0.28, -0.16, 0.25), (0.10, 0.24, -0.10, 0.22), (at(0.45), 0.19, -0.02, 0.17), (at(0.86), 0.17, 0.0, 0.14), (at(0.96), 0.13, 0.02, 0.11)])
    eld_hull([(0.90, 0.0, -0.30, 0.15), (0.30, -0.02, -0.32, 0.19), (at(0.45), 0.02, -0.18, 0.15), (at(1.0), 0.05, -0.09, 0.10)], "trim")
    eld_grip(0.98, -0.18, 1.0)
    eld_fin([(0.30, -0.06, -0.26, 0.12), (-0.10, -0.08, -0.48, 0.12), (-0.56, -0.06, -0.52, 0.004)], "main", 0.6)
    eld_disc(0.42, 0.26, 0.36, -0.16)
    if sight:
        tube([(0.02, 0, 0.18, 0.06), (-0.05, 0, 0.44, 0.06)], "trim", 1)
        eld_hull([(0.50, 0.66, 0.58, 0.05), (0.20, 0.70, 0.46, 0.13), (-0.30, 0.66, 0.46, 0.13), (-0.62, 0.68, 0.42, 0.13)])
        blob(-0.63, 0, 0.55, 0.05, 0.11, 0.11, "glow")


def eld_catapult():
    """Short in the barrel, big in the disc."""
    placed(lambda: eld_cat(-1.40), 0.0, 0.0, 1.0)


def eld_catapult_long():
    eld_cat(-2.75, True)


def eld_hilt(x, k=1.0, wings=True):
    """Grip and guard of a sword whose blade lies left of x."""
    tube([(x, 0, 0, 0.10 * k), (x + 0.30 * k, 0, 0, 0.115 * k), (x + 0.62 * k, 0, 0, 0.09 * k)], "dark", 1, ribs=5, rib=0.22)
    blob(x + 0.70 * k, 0, 0, 0.16 * k, 0.13 * k, 0.15 * k, "main")
    if wings:
        for s in (1, -1):
            eld_fin([(x + 0.02 * k, -0.06, 0.02 * s, 0.14 * k), (x - 0.04 * k, -0.06, 0.32 * s * k, 0.12 * k), (x - 0.34 * k, -0.06, 0.60 * s * k, 0.004)], "trim", 0.7, 0.25)
    eld_gem(x, 0, 0.12 * k, -0.14 * k)


def eld_khaine_blade():
    """The avatar's sword: a leaf as broad as a man, fire in its cracks."""
    tube([(0.98, 0, 0, 0.17), (0.66, 0, 0, 0.32), (0.10, 0, 0, 0.36), (-0.55, 0, 0, 0.52), (-1.10, 0, 0, 0.48), (-1.60, 0, 0, 0.22), (-1.95, 0, 0, 0.004)], "main", 0.30, n=80, edge=0.6)
    crack = [(0.80, 0.0), (0.42, 0.08), (0.14, -0.07), (-0.24, 0.08), (-0.60, -0.06), (-1.00, 0.05), (-1.42, -0.01)]
    tube([(x, -0.17, z, r) for (x, z), r in zip(crack, (0.03, 0.055, 0.06, 0.07, 0.07, 0.06, 0.004))], "glow", 1, n=70)
    for (x0, z0), (x1, z1) in (((-0.24, 0.08), (-0.52, 0.34)), ((-0.60, -0.06), (-0.92, -0.32)), ((0.14, -0.07), (-0.10, -0.26))):
        tube([(x0, -0.16, z0, 0.055), (x1, -0.11, z1, 0.004)], "glow", 1)
    placed(lambda: eld_hilt(1.0, 1.12), 0, 0, 1.0)


def eld_khaine_axe():
    """One great curved blade on a long haft."""
    tube([(1.80, 0, -0.26, 0.10), (0.60, 0, -0.24, 0.095), (-0.70, 0, -0.10, 0.10), (-1.50, 0, 0.12, 0.10)], "dark", 1, ribs=16, rib=0.14, n=100)
    blob(1.84, 0, -0.26, 0.15, 0.13, 0.15, "main")
    eld_blade([(0.10, 0.30), (-0.42, 0.20), (-0.92, 0.10), (-1.42, 0.22), (-1.80, 0.06)], [(0.10, 0.30), (-0.16, 0.76), (-0.92, 0.98), (-1.68, 0.72), (-1.80, 0.06)], "main", 0.16, -0.04)
    eld_fin([(-0.92, -0.04, -0.10, 0.18), (-0.78, -0.04, -0.42, 0.15), (-0.36, -0.04, -0.68, 0.004)], "main", 0.6)
    tube([(-0.44, -0.02, -0.12, 0.15), (-0.92, -0.02, 0.0, 0.20), (-1.40, -0.02, 0.12, 0.15)], "trim", 1)
    tube([(-0.44, -0.20, 0.42, 0.01), (-0.70, -0.20, 0.52, 0.05), (-1.00, -0.20, 0.54, 0.05), (-1.34, -0.18, 0.42, 0.01)], "glow", 1)
    eld_gem(-0.92, 0.0, 0.13, -0.18)


# square weapons, diagonal


def eld_exarch_cannon():
    placed(eld_shuriken, 0, 0, 0.62, 30)


def eld_avenger_catapult():
    placed(lambda: eld_cat(-1.50), 0, 0, 0.66, 32)


def eld_grenades():
    """Plasma grenades: the launcher under a catapult, its shots big and round."""
    def gun():
        eld_cat(-1.50)
        eld_hull([(0.62, -0.20, -0.44, 0.10), (0.20, -0.22, -0.74, 0.28), (-0.50, -0.22, -0.74, 0.30), (-0.92, -0.24, -0.70, 0.27), (-1.04, -0.30, -0.64, 0.20)])
        eld_ring(-0.98, 0.27, 0.07, "trim", -0.47)
        for x, z, r in ((-1.42, -0.52, 0.27),):
            blob(x, -0.10, z, r, r, r, "glow")
            eld_hoop(x, z, r * 0.98, 0.05, "main", -0.12)
        for x in (-0.42, 0.06):
            blob(x, -0.26, -0.48, 0.19, 0.12, 0.19, "glow")
    placed(gun, 0, 0.08, 0.66, 32)


def eld_fusion():
    """A fat round body, a short nozzle, heat at its mouth."""
    eld_hull([(1.60, 0.02, -0.20, 0.05), (1.30, 0.28, -0.22, 0.20), (0.90, 0.36, -0.28, 0.28)])
    blob(0.45, 0, 0.02, 0.66, 0.46, 0.50, "main")
    tube([(-0.05, 0, 0, 0.32), (-0.40, 0, 0, 0.22), (-0.70, 0, 0, 0.20)], "trim", 1)
    for x, r in ((-0.26, 0.33), (-0.52, 0.29)):
        eld_ring(x, r, 0.08, "main")
    tube([(-0.68, 0, 0, 0.20), (-0.86, 0, 0, 0.32), (-1.02, 0, 0, 0.34), (-1.08, 0, 0, 0.25)], "main", 1)
    eld_grip(0.98, -0.26, 1.15)
    eld_fin([(0.50, 0, 0.40, 0.16), (0.96, 0, 0.62, 0.14), (1.46, 0, 0.66, 0.004)], "main", 0.5)


def eld_fusion_gun():
    def gun():
        eld_fusion()
        tube([(-1.02, 0, 0, 0.22), (-1.22, 0, 0, 0.25), (-1.60, 0, 0, 0.004)], "glow", 1)
        eld_gem(0.45, 0.04, 0.22, -0.44)
    placed(gun, 0, 0, 0.78, 32)


def eld_reaper_launcher():
    """A missile launcher, the missile's tip already out."""
    def gun():
        eld_hull([(1.62, 0.26, -0.10, 0.10), (1.30, 0.40, -0.26, 0.28), (0.50, 0.42, -0.34, 0.36), (-0.40, 0.38, -0.34, 0.35), (-0.84, 0.40, -0.38, 0.38), (-0.94, 0.34, -0.32, 0.32)])
        eld_ring(-0.90, 0.40, 0.07, "trim", 0.02)
        eld_hull([(-0.80, 0.24, -0.20, 0.22), (-1.20, 0.26, -0.22, 0.24), (-1.44, 0.18, -0.14, 0.16), (-1.72, 0.03, 0.01, 0.01)], "dark", full=1.0)
        eld_ring(-1.10, 0.26, 0.07, "glow", 0.02)
        eld_hull([(1.00, 0.70, 0.40, 0.10), (0.70, 0.82, 0.30, 0.22), (0.10, 0.76, 0.30, 0.22), (-0.24, 0.52, 0.32, 0.08)], "trim")
        eld_grip(0.72, -0.34, 1.1)
        eld_fin([(0.10, -0.06, -0.24, 0.14), (-0.34, -0.06, -0.56, 0.13), (-0.80, -0.06, -0.62, 0.004)], "main", 0.6)
        eld_fin([(1.00, 0, 0.30, 0.14), (1.34, 0, 0.60, 0.12), (1.76, 0, 0.72, 0.004)], "main", 0.5)
        eld_gem(0.10, 0.03, 0.15, -0.34)
    placed(gun, 0, 0, 0.74, 32)


def eld_glaive():
    """The executioner: a long hooked blade on a pole, point to the left."""
    tube([(1.80, 0, 0, 0.095), (0.10, 0, 0, 0.095)], "dark", 1, ribs=16, rib=0.16, n=100)
    eld_fin([(1.62, 0, 0, 0.10), (1.80, 0, 0, 0.16), (2.10, 0, 0, 0.004)], "main", 0.6)
    eld_blade([(0.02, -0.10), (-0.36, -0.14), (-0.90, -0.10), (-1.50, 0.22), (-1.92, 0.90)], [(0.02, 0.14), (-0.30, 0.52), (-0.86, 0.62), (-1.44, 0.70), (-1.92, 0.90)], "main", 0.12, -0.04)
    eld_fin([(0.06, -0.04, -0.04, 0.15), (-0.14, -0.04, -0.38, 0.13), (-0.60, -0.04, -0.56, 0.004)], "main", 0.6)
    tube([(0.34, 0, 0, 0.12), (0.12, 0, 0, 0.18), (-0.12, 0, 0, 0.12)], "trim", 1)


def eld_pistol():
    """A short gun with a round body, before its muzzle -0.95."""
    eld_hull([(0.95, 0.20, -0.02, 0.06), (0.66, 0.34, -0.16, 0.22), (0.20, 0.36, -0.24, 0.30), (-0.30, 0.24, -0.16, 0.20), (-0.55, 0.20, -0.12, 0.16)])
    tube([(-0.42, 0, 0.04, 0.16), (-0.66, 0, 0.04, 0.22), (-0.86, 0, 0.04, 0.26), (-0.92, 0, 0.04, 0.19)], "main", 1)
    eld_ring(-0.50, 0.23, 0.07, "trim", 0.04)
    eld_grip(0.50, -0.16, 1.25)
    eld_gem(0.18, 0.06, 0.15, -0.28)


def eld_leader_executioner():
    """Glaive and fusion pistol."""
    placed(eld_glaive, 0.02, 0.10, 0.68, 46, 0.4)

    def pistol():
        eld_pistol()
        tube([(-0.86, 0, 0.04, 0.16), (-1.02, 0, 0.04, 0.20), (-1.30, 0, 0.04, 0.004)], "glow", 1)
    placed(pistol, 0.34, -0.50, 0.58, -16, -0.5, True)


def eld_power_blade():
    """A slender sword, a little bent."""
    tube([(0.70, 0, 0, 0.15), (0.30, 0, 0.02, 0.22), (-0.50, 0, 0.10, 0.25), (-1.20, 0, 0.10, 0.20), (-1.85, 0, -0.06, 0.004)], "main", 0.32, n=70, edge=0.6)
    eld_hilt(0.76, 1.15)


def eld_leader_blade():
    """Power blade and flame pistol."""
    placed(eld_power_blade, 0.02, 0.06, 0.72, 48, 0.4)

    def pistol():
        eld_pistol()
        eld_flames(-0.90, 0.04, 0.86)
    placed(pistol, 0.16, -0.38, 0.66, -18, -0.5, True)


def eld_staff():
    """The seer's staff: a stone in a rune of bone."""
    def one():
        tube([(1.75, 0, 0, 0.10), (-0.40, 0, 0, 0.10)], "dark", 1, ribs=14, rib=0.18, n=90)
        eld_fin([(1.50, 0, 0, 0.13), (1.70, 0, 0, 0.17), (2.05, 0, 0, 0.004)], "main", 0.7)
        tube([(0.30, 0, 0, 0.12), (0.0, 0, 0, 0.19), (-0.42, 0, 0, 0.17)], "main", 1)
        for s in (1, -1):
            eld_fin([(-0.30, 0, 0.06 * s, 0.17), (-0.56, 0, 0.44 * s, 0.17), (-1.02, 0, 0.56 * s, 0.15), (-1.40, 0, 0.36 * s, 0.10), (-1.62, 0, 0.06 * s, 0.004)], "main", 0.8, 0.25)
            eld_fin([(-0.52, 0.02, 0.44 * s, 0.13), (-0.34, 0.02, 0.72 * s, 0.10), (0.02, 0.02, 0.86 * s, 0.004)], "main", 0.6)
        eld_gem(-0.94, 0, 0.27, -0.04)
    placed(one, 0, 0, 0.70, 46)


def eld_witchblade():
    """A long leaf of a sword, runes alight along it."""
    def one():
        tube([(0.80, 0, 0, 0.15), (0.40, 0, 0, 0.27), (-0.20, 0, 0, 0.25), (-0.85, 0, 0, 0.36), (-1.35, 0, 0, 0.27), (-1.90, 0, 0, 0.004)], "main", 0.32, n=80, edge=0.6)
        for x, k in ((0.34, 0.8), (-0.14, 0.9), (-0.64, 1.1), (-1.14, 0.95)):
            tube([(x + 0.13 * k, -0.13, 0.10 * k, 0.03), (x - 0.05 * k, -0.15, 0.06 * k, 0.05 * k), (x + 0.05 * k, -0.15, -0.06 * k, 0.05 * k), (x - 0.13 * k, -0.13, -0.10 * k, 0.03)], "glow", 1)
        eld_hilt(0.86, 1.2)
    placed(one, 0, 0, 0.70, 46)


def eld_khaine_spear():
    """The burning spear: a long narrow head, fire streaming back from its edges."""
    def one():
        tube([(1.90, 0, 0, 0.10), (-0.10, 0, 0, 0.10)], "dark", 1, ribs=16, rib=0.16, n=100)
        eld_fin([(1.66, 0, 0, 0.12), (1.86, 0, 0, 0.17), (2.15, 0, 0, 0.004)], "main", 0.6)
        tube([(0.30, -0.02, 0, 0.12), (0.02, -0.02, 0, 0.17), (-0.30, -0.02, 0, 0.32), (-0.80, -0.02, 0, 0.27), (-1.95, -0.02, 0, 0.004)], "main", 0.36, n=80, edge=0.6)
        for s in (1, -1):
            for x, l, h, r in ((-1.30, 0.80, 0.40, 0.13), (-0.80, 0.98, 0.64, 0.17), (-0.26, 0.92, 0.58, 0.16)):
                tube([(x, 0.25, 0.06 * s, 0.08), (x + 0.24 * l, 0.25, (0.06 + h * 0.52) * s, r), (x + 0.58 * l, 0.25, (0.06 + h * 0.72) * s, r * 0.62), (x + l, 0.25, (0.10 + h * 1.10) * s, 0.004)], "glow", 0.8)
        tube([(-0.02, -0.16, 0, 0.03), (-0.40, -0.17, 0, 0.055), (-1.30, -0.12, 0, 0.004)], "glow", 0.8)
        eld_ring(0.30, 0.17, 0.08, "trim")
    placed(one, 0, 0, 0.68, 46)


# ---- bonuses, stratagems, abilities ----



def eldb_sweep(points, mat="main", flat=0.5, y=0.0):
    """A long pointed curve through (x, z, radius): blades, feathers, flames."""
    tube([(x, y, z, r) for x, z, r in points], mat, flat, edge=0.3)


def eldb_stroke(points, y=-0.30, line=0.05, mat="glow"):
    """A stroke of a rune: light, with a black line round it that keeps it apart from the white stone."""
    tube([(x, y + 0.08, z, r + line) for x, z, r in points], "trim", 0.5)
    tube([(x, y, z, r) for x, z, r in points], mat, 0.7)


def eldb_leaf(outline, y=-0.30, line=0.05, mat="glow"):
    """A filled part of a rune, lined the same way."""
    cx, cz = sum(p[0] for p in outline) / len(outline), sum(p[1] for p in outline) / len(outline)
    far = max(math.hypot(x - cx, z - cz) for x, z in outline)
    k = 1 + line * 1.4 / far
    plate([(cx + (x - cx) * k, cz + (z - cz) * k) for x, z in outline], 0.03, "trim", y + 0.08, 0.04)
    plate(outline, 0.08, mat, y, 0.04)


def eldb_zigzag(points, r=0.10, mat="glow", y=-0.4, line=0.0):
    """Lightning: one faceted ribbon with sharp corners, running to a point."""
    n = len(points) - 1
    p = [Vector((x, 0, z)) for x, z in points]
    dirs = [(b - a).normalized() for a, b in zip(p, p[1:])]
    if line:
        eldb_zigzag(points, r + line, "trim", y + 0.14)
    verts = []
    for i, at in enumerate(p):
        a, b = dirs[max(i - 1, 0)], dirs[min(i, n - 1)]
        na, nb = Vector((-a.z, 0, a.x)), Vector((-b.z, 0, b.x))
        side = (na + nb).normalized() if (na + nb).length > 0.1 else na
        w = 0.003 if i == n else r * (1.0 - 0.5 * i / n) * (0.7 if i == 0 else 1.0)
        reach = min(1.0 / max(side.dot(na), 0.4), 2.2)
        verts += [at + side * w * reach + Vector((0, y, 0)), at + Vector((0, y - w * 0.6, 0)), at - side * w * reach + Vector((0, y, 0)), at + Vector((0, y + w * 0.6, 0))]
    faces = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(n) for j in range(4)] + [(3, 2, 1, 0)]
    o = mesh("bolt", verts, faces, mat)
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    if mat != "glow":  # the worn-edge shader needs vertices between the corners, else all of it counts as edge
        s = o.modifiers.new("s", "SUBSURF")
        s.subdivision_type, s.levels, s.render_levels = "SIMPLE", 3, 3


def eldb_hoop(x, z, rx, rz, r, mat="main", y=0.0, a0=0, a1=360, deep=0.0):
    n = 32
    p = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    tube([(x + rx * math.cos(a), y - deep * math.sin(a), z + rz * math.sin(a), r) for a in p], mat, 1, n=96)


def eldb_stone():
    """The body of every rune: a smooth oval stone with a fine groove."""
    blob(0, 0.10, 0, 0.84, 0.30, 1.0, "main")
    eldb_hoop(0, 0, 0.75, 0.90, 0.022, "trim", -0.03)


def eldb_flames(tongues, mat="glow", y=0.3, flat=0.5):
    """Tongues of flame: (x, z, angle from upright, length, width)."""
    for x, z, a, l, r in tongues:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        side = 1 if a >= 0 else -1
        at = lambda u, v: (x + s * u * l + c * v * l * side, z + c * u * l - s * v * l * side)
        eldb_sweep([at(0, 0) + (r * 0.8,), at(0.32, 0.10) + (r,), at(0.66, 0.02) + (r * 0.6,), at(1.0, 0.16) + (0.004,)], mat, flat, y)


def eldb_helm():
    """A tall slender helmet from the front, long cheeks, slanting eyes."""
    tube([(0, 0.0, -0.90, 0.07), (0, 0, -0.62, 0.22), (0, 0, -0.15, 0.40), (0, 0.04, 0.28, 0.43), (0, 0.10, 0.66, 0.28), (0, 0.16, 1.02, 0.03)], "main", 0.95)
    tube([(0, -0.44, -0.16, 0.05), (0, -0.46, 0.20, 0.07), (0, -0.30, 0.66, 0.06), (0, 0.0, 1.04, 0.01)], "main", 0.9)
    for s in (-1, 1):
        tube([(0.03 * s, -0.40, -0.20, 0.06), (0.21 * s, -0.39, -0.05, 0.14), (0.42 * s, -0.24, 0.12, 0.05)], "trim", 0.6)
        tube([(0.07 * s, -0.50, -0.15, 0.015), (0.21 * s, -0.48, -0.05, 0.08), (0.38 * s, -0.34, 0.09, 0.01)], "glow", 0.7)
        tube([(0.04 * s, -0.48, 0.04, 0.05), (0.25 * s, -0.44, 0.18, 0.08), (0.46 * s, -0.18, 0.38, 0.05), (0.50 * s, 0, 0.62, 0.004)], "main", 0.8)
        tube([(0.44 * s, -0.08, 0.12, 0.10), (0.40 * s, -0.18, -0.28, 0.12), (0.20 * s, -0.26, -0.76, 0.03)], "main", 0.9)
        tube([(0.13 * s, -0.42, -0.36, 0.045), (0.07 * s, -0.28, -0.74, 0.015)], "trim", 1)


def eldb_wings():
    """The commander's crest: three feathers to each side, swept up."""
    for s in (-1, 1):
        for i, (x, z, w) in enumerate(((1.02, 1.16, 0.16), (1.22, 0.66, 0.15), (1.20, 0.18, 0.13))):
            eldb_sweep([(0.36 * s, 0.22 - 0.16 * i, 0.10), (0.72 * s, 0.24 - 0.20 * i, w), ((x - 0.08) * s, z - 0.42, w * 0.9), (x * s, z, 0.004)], "main", 0.4, 0.22 + 0.08 * i)


def eldb_plume(top=1.35, spread=0.34, y=0.35):
    """A red plume standing behind the head."""
    for k in (-1, -0.5, 0, 0.5, 1):
        eldb_sweep([(0.16 * k, 0.35, 0.13), (0.30 * k, 0.80, 0.17), (spread * 1.3 * k, top - 0.22 * abs(k) - 0.18, 0.11), (spread * 1.9 * k, top - 0.24 * abs(k), 0.004)], "dark", 0.6, y + 0.05 * abs(k))


def eldb_crested():
    eldb_plume()
    eldb_helm()


def eldb_seer():
    """The helmet of a warlock: no plume but two horns like a lyre, a gem on the brow, black tears under the eyes."""
    eldb_helm()
    for s in (-1, 1):
        eldb_sweep([(0.26 * s, 0.50, 0.13), (0.60 * s, 0.70, 0.15), (0.64 * s, 1.08, 0.11), (0.34 * s, 1.48, 0.004)], "main", 0.6, 0.05)
        tube([(0.27 * s, -0.46, -0.16, 0.05), (0.25 * s, -0.42, -0.36, 0.035), (0.20 * s, -0.38, -0.56, 0.004)], "trim", 1)
    blob(0, -0.42, 0.50, 0.14, 0.12, 0.19, "glow")


def eldb_hand():
    """An open armoured hand, palm to the viewer; what it holds sits at (0, 0.20) before the fingers."""
    tube([(0, 0.05, -1.30, 0.34), (0, 0.05, -1.04, 0.27), (0, 0.05, -0.82, 0.21)], "main", 0.9)
    tube([(0, 0.05, -0.90, 0.25), (0, 0.05, -0.82, 0.29), (0, 0.05, -0.74, 0.24)], "trim", 0.9)
    blob(0, 0.10, -0.34, 0.50, 0.24, 0.46, "main")
    for x0, x1, x2, top in ((-0.36, -0.62, -0.74, 0.74), (-0.13, -0.26, -0.30, 1.12), (0.12, 0.14, 0.16, 1.18), (0.36, 0.52, 0.60, 0.94)):
        mid = (top - 0.1) * 0.5
        tube([(x0, 0.14, -0.14, 0.14), (x1, 0.16, mid - 0.06, 0.13)], "main", 0.9)
        blob(x1, 0.14, mid, 0.115, 0.12, 0.09, "trim")
        tube([(x1, 0.14, mid + 0.04, 0.13), ((x1 + x2) / 2, 0.08, (mid + top) / 2 + 0.02, 0.125), (x2, 0.0, top - 0.06, 0.08), (x2 * 0.96, -0.06, top + 0.10, 0.004)], "main", 0.9)
    tube([(0.30, 0.0, -0.52, 0.17), (0.66, -0.10, -0.34, 0.16), (0.90, -0.14, -0.06, 0.12), (0.92, -0.16, 0.24, 0.004)], "main", 0.9)


def eldb_orb(z=0.30, r=0.36, y=0.0):
    """The seer's gem: an eye of light with a black slit."""
    blob(0, y, z, r, r, r, "glow")
    tube([(0, y - r * 0.95, z - r * 0.66, 0.004), (0, y - r * 1.04, z, r * 0.20), (0, y - r * 0.95, z + r * 0.66, 0.004)], "trim", 0.5)


def eldb_mask(roar=False):
    """The burning god's face: hard brows, hollow cheeks; roaring it has a mouth full of fire."""
    jaw = -0.34 if roar else 0.0
    low = [(0, 0.0, -0.24, 0.38), (0, 0.0, -0.44, 0.24)] if roar else [(0, -0.05, -0.28, 0.43), (0, -0.08, -0.62, 0.32), (0, -0.06, -0.92, 0.10)]
    tube([(0, 0.10, 1.02, 0.01), (0, 0.06, 0.80, 0.26), (0, 0.04, 0.48, 0.45), (0, 0.02, 0.10, 0.50)] + low, "main", 0.85)
    for s in (-1, 1):
        tube([(0.05 * s, -0.42, 0.02, 0.08), (0.24 * s, -0.42, 0.12, 0.15), (0.46 * s, -0.26, 0.26, 0.05)], "trim", 0.6)
        tube([(0.08 * s, -0.52, 0.05, 0.03), (0.24 * s, -0.52, 0.12, 0.09), (0.41 * s, -0.38, 0.24, 0.01)], "glow", 0.7)
        tube([(0.02 * s, -0.56, 0.12, 0.09), (0.26 * s, -0.50, 0.30, 0.11), (0.52 * s, -0.22, 0.52, 0.07), (0.60 * s, 0, 0.80, 0.004)], "main", 0.8)
        tube([(0.50 * s, -0.08, 0.30, 0.10), (0.46 * s, -0.20, -0.10, 0.13), (0.38 * s, -0.24, -0.46 + jaw * 0.6, 0.12), (0.14 * s, -0.30, -0.82 + jaw, 0.10) if roar else (0.10 * s, -0.24, -0.96, 0.03)], "main", 0.9)
        if not roar:
            tube([(0.34 * s, -0.44, -0.10, 0.02), (0.27 * s, -0.46, -0.34, 0.045), (0.32 * s, -0.40, -0.60, 0.01)], "trim", 1)
    tube([(0, -0.46, 0.26, 0.05), (0, -0.54, 0.02, 0.08), (0, -0.60, -0.18, 0.09)], "main", 0.9)
    if roar:
        tube([(-0.18, -0.28, -0.80 + jaw, 0.10), (0, -0.36, -0.88 + jaw, 0.13), (0.18, -0.28, -0.80 + jaw, 0.10)], "main", 0.9)
        plate([(0, -0.30), (0.26, -0.36), (0.30, -0.70), (0.16, -1.04), (-0.16, -1.04), (-0.30, -0.70), (-0.26, -0.36)], 0.06, "glow", -0.16, 0.06)
        for s in (-1, 1):
            for x, z, l in ((0.08, -0.32, -0.20), (0.21, -0.32, -0.30), (0.08, -1.06, 0.18), (0.19, -1.00, 0.24)):
                tube([(x * s, -0.36, z, 0.065), (x * s, -0.38, z + l, 0.004)], "main", 1)
    else:
        tube([(-0.25, -0.44, -0.58, 0.01), (-0.12, -0.48, -0.47, 0.05), (0.12, -0.48, -0.47, 0.05), (0.25, -0.44, -0.58, 0.01)], "trim", 0.8)


def eldb_mark(kind, x, z, k, y=-0.3):
    """A small rune stone for scenes: one simple sign each."""
    blob(x, y, z, 0.80 * k, 0.40 * k, 1.0 * k, "main")
    if kind == 0:
        s = [[(0, -0.5, 0.10), (0, 0.5, 0.14)], [(-0.36, 0.0, 0.04), (0, 0.5, 0.15), (0.36, 0.0, 0.04)]]
    elif kind == 1:
        s = [[(-0.34, 0.45, 0.13), (0.30, 0.10, 0.15), (-0.30, -0.15, 0.14), (0.30, -0.50, 0.08)]]
    else:
        s = [[(0.36 * math.cos(a), 0.42 * math.sin(a), 0.13) for a in (0.9, 1.9, 2.9, 3.9, 4.9, 5.7)], [(0, 0, 0.17), (0.02, 0, 0.17), (0.04, 0, 0.17)]]
    for p in s:
        tube([(x + a * k, y - 0.44 * k, z + b * k, r * k) for a, b, r in p], "glow", 0.7)


# the runes of the warlock


def eld_rune_empower():
    """Strike harder: a blade pointing up."""
    eldb_stone()
    eldb_leaf([(0, 0.76), (0.20, 0.30), (0.15, -0.10), (0, -0.18), (-0.15, -0.10), (-0.20, 0.30)])
    for s in (-1, 1):
        eldb_stroke([(0.04 * s, -0.32, 0.08), (0.30 * s, -0.22, 0.10), (0.50 * s, 0.14, 0.01)])
    eldb_stroke([(0, -0.30, 0.09), (0, -0.52, 0.09), (0, -0.72, 0.02)])


def eld_rune_quicken():
    """Faster: three strokes swept the same way."""
    eldb_stone()
    for x, z, k in ((0.02, 0.44, 0.86), (0.0, 0.0, 1.08), (-0.04, -0.46, 0.86)):
        eldb_stroke([(x - 0.54 * k, z - 0.16 * k, 0.012), (x - 0.10 * k, z - 0.12 * k, 0.09), (x + 0.28 * k, z + 0.04 * k, 0.12), (x + 0.52 * k, z + 0.32 * k, 0.012)])


def eld_rune_defiant():
    """Stands when it should fall: a closed shield with a heart of stone."""
    eldb_stone()
    for s in (-1, 1):
        eldb_stroke([(0.0, 0.40, 0.08), (0.28 * s, 0.50, 0.09), (0.48 * s, 0.58, 0.08), (0.46 * s, 0.06, 0.10), (0.26 * s, -0.40, 0.10), (0.0, -0.68, 0.08)])
    eldb_leaf([(0, 0.24), (0.17, 0.0), (0, -0.32), (-0.17, 0.0)])


def eld_rune_jinx():
    """Ill luck: a spiral that breaks off, hooks on it, the stone cracked."""
    eldb_stone()
    p = [(0.12 * math.cos(a) * (1 + 0.62 * a), 0.02 + 0.13 * math.sin(a) * (1 + 0.62 * a), 0.05 + 0.009 * a) for a in (0.2, 1.2, 2.2, 3.2, 4.2, 5.2)]
    eldb_stroke(p)
    eldb_stroke([(0.44, 0.10, 0.10), (0.42, 0.42, 0.10), (0.10, 0.66, 0.09), (-0.30, 0.58, 0.01)])
    eldb_stroke([(-0.42, -0.22, 0.09), (-0.56, -0.42, 0.06), (-0.52, -0.62, 0.01)])
    eldb_zigzag([(0.74, -0.36), (0.50, -0.34), (0.44, -0.56), (0.18, -0.52), (0.14, -0.74), (-0.08, -0.88)], 0.080, "trim", -0.22)


def eld_rune_life():
    """Life returns: a sprout with two leaves out of a drop."""
    eldb_stone()
    eldb_stroke([(0, -0.62, 0.10), (0.03, -0.30, 0.07), (0, 0.10, 0.06)])
    eldb_leaf([(0.02, -0.06), (0.30, 0.02), (0.54, 0.30), (0.50, 0.56), (0.22, 0.42), (0.04, 0.18)])
    eldb_leaf([(-0.02, -0.20), (-0.30, -0.16), (-0.52, 0.06), (-0.52, 0.30), (-0.24, 0.20), (-0.04, 0.00)])
    blob(0, -0.30, -0.60, 0.17, 0.10, 0.17, "glow")


# commanders' lasting bonuses


def eld_command():
    """The Autarch: helmet, plume and two swept wings."""
    eldb_wings()
    eldb_plume(1.30, 0.22)
    eldb_helm()


def eld_veiled():
    """The same head, half of it behind a cloak."""
    eld_command()
    plate([(-0.02, 1.28), (0.62, 1.10), (1.14, 0.30), (1.24, -0.60), (1.10, -1.16), (0.20, -1.16), (0.02, -0.60), (0.12, 0.20)], 0.30, "dark", -0.80, 0.08)
    for x0, x1, x2, r in ((0.02, 0.10, 0.06, 0.09), (0.36, 0.44, 0.44, 0.08), (0.66, 0.84, 0.86, 0.08)):
        tube([(x0, -1.0, 1.24 - 0.3 * x0, 0.03), (x1, -1.12, 0.30, r), (x1 * 0.9, -1.14, -0.40, r), (x2, -1.0, -1.16, r * 1.2)], "dark", 0.9)


def eld_honed():
    """One shot, exactly placed: a slender dart through a ring."""
    def aim():
        eldb_hoop(-0.10, 0, 0.26, 0.74, 0.085, "main", 0.0, 90, 270, 0.0)
        eldb_hoop(-0.10, 0, 0.26, 0.74, 0.085, "main", -0.7, -90, 90, 0.0)
        for z in (0.74, -0.74):
            eldb_sweep([(-0.10, z * 0.92, 0.13), (-0.10, z * 1.18, 0.10), (-0.10, z * 1.46, 0.004)], "main", 0.8, -0.3)
        eldb_sweep([(-1.34, 0, 0.004), (-0.94, 0, 0.17), (-0.62, 0, 0.13), (-0.30, 0, 0.10), (0.10, 0, 0.09)], "main", 0.9, -0.35)
        for s in (-1, 1):
            eldb_sweep([(-0.62, 0.06 * s, 0.07), (-0.46, 0.24 * s, 0.07), (-0.18, 0.34 * s, 0.004)], "main", 0.6, -0.38)
        tube([(0.0, -0.35, 0, 0.11), (0.40, -0.35, 0, 0.14), (0.90, -0.35, 0, 0.09), (1.34, -0.35, 0, 0.004)], "glow", 1)
    placed(aim, 0, 0, 0.94, 38)


def eld_strategist():
    """The plan: a raised banner, three markers set round it."""
    tube([(0, 0.1, -0.86, 0.06), (0, 0.1, 1.16, 0.06)], "main", 1)
    eldb_sweep([(-0.72, 1.30, 0.004), (-0.40, 1.02, 0.10), (0, 0.96, 0.13), (0.40, 1.02, 0.10), (0.72, 1.30, 0.004)], "main", 0.8, -0.1)
    blob(0, -0.05, 1.20, 0.13, 0.12, 0.19, "main")
    cloth = [(-0.52, 0.92), (0, 0.88), (0.52, 0.92), (0.50, 0.30), (0.44, -0.20), (0.0, -0.62), (-0.44, -0.20), (-0.50, 0.30)]
    plate(cloth, 0.06, "main", 0.05, 0.06)
    plate([(x * 0.80, 0.24 + (z - 0.24) * 0.84) for x, z in cloth], 0.10, "dark", -0.03, 0.06)
    tube([(0.02, -0.2, 0.68, 0.09), (0.22, -0.2, 0.40, 0.11), (-0.20, -0.2, 0.12, 0.11), (0.02, -0.2, -0.32, 0.01)], "main", 0.6)
    eldb_hoop(0, -0.60, 0.94, 0.34, 0.055, "glow", -0.1)
    for i, (x, z) in enumerate(((-0.92, -0.46), (0.0, -0.96), (0.92, -0.46))):
        eldb_mark(i, x, z, 0.38, -0.4)


def eld_mark():
    """Marked for death: four blades pointing at a gem."""
    eldb_hoop(0, 0, 0.72, 0.72, 0.085, "main", 0.1)
    for a in (45, 135, 225, 315):
        def blade():
            eldb_sweep([(0, 0.30, 0.004), (0, 0.62, 0.17), (0, 0.92, 0.13), (0, 1.30, 0.004)], "main", 0.6, -0.15)
            for s in (-1, 1):
                eldb_sweep([(0.06 * s, 0.92, 0.07), (0.24 * s, 0.98, 0.07), (0.34 * s, 1.18, 0.004)], "main", 0.6, -0.12)
        placed(blade, 0, 0, 1, a)
    blob(0, -0.10, 0, 0.27, 0.24, 0.27, "glow")


def eld_iron_blood():
    """Iron and blood: a clenched gauntlet, blood running down from the knuckles."""
    tube([(0, 0.05, -1.10, 0.50), (0, 0.05, -0.74, 0.40), (0, 0.05, -0.40, 0.31)], "main", 0.85)
    tube([(0, 0.05, -0.46, 0.34), (0, 0.05, -0.38, 0.37), (0, 0.05, -0.30, 0.33)], "trim", 0.85)
    blob(0, 0.08, 0.18, 0.60, 0.36, 0.52, "main")
    for x in (-0.45, -0.15, 0.15, 0.45):
        top = 0.62 - 0.10 * abs(x)
        tube([(x, 0.0, top + 0.06, 0.13), (x, -0.30, top, 0.17), (x, -0.42, top - 0.28, 0.16), (x, -0.36, top - 0.50, 0.12)], "main", 1)
    tube([(0.62, -0.20, -0.14, 0.15), (0.38, -0.52, -0.08, 0.17), (0.02, -0.60, -0.01, 0.15), (-0.22, -0.58, 0.02, 0.06)], "main", 1)
    for x, z, l, r in ((-0.46, 0.64, 1.10, 0.18), (-0.15, 0.68, 0.46, 0.18), (0.15, 0.68, 0.70, 0.18), (0.46, 0.64, 0.40, 0.18)):  # from every knuckle a stream
        blob(x, -0.34, z + 0.05, r, 0.22, 0.12, "dark")
        tube([(x, -0.48, z + 0.04, r * 0.75), (x, -0.64, z - l * 0.35, r * 0.42), (x, -0.80, z - l * 0.75, r * 0.42), (x, -0.80, z - l, r * 0.62), (x, -0.78, z - l - 0.10, 0.02)], "dark", 0.7)
    for x, z, r in ((-0.46, -0.86, 0.13), (0.15, -0.50, 0.12), (0.17, -0.94, 0.10)):
        tube([(x, -0.9, z + r * 2.2, 0.004), (x, -0.9, z + r * 0.7, r * 0.72), (x, -0.9, z, r), (x, -0.9, z - r * 0.9, r * 0.3)], "dark", 1)
    for s in (-1, 1):
        eldb_flames([(0.62 * s, -0.20, 24 * s, 0.90, 0.13), (0.50 * s, -0.62, 44 * s, 0.86, 0.13)], "glow", 0.35)


def eld_wrath():
    """Khaine's wrath: the mask roaring, fire rising all round it."""
    placed(lambda: eldb_mask(True), 0, 0.02, 0.92, 0, -0.2)
    eldb_sweep([(-0.04, 0.60, 0.24), (0.08, 0.98, 0.22), (-0.10, 1.16, 0.12), (0.06, 1.36, 0.004)], "glow", 0.5, 0.2)
    for s in (-1, 1):
        for p in ([(0.22, 0.60, 0.20), (0.44, 0.86, 0.17), (0.36, 1.08, 0.10), (0.52, 1.34, 0.004)], [(0.34, 0.16, 0.22), (0.72, 0.42, 0.20), (0.70, 0.72, 0.12), (0.92, 1.04, 0.004)],
                  [(0.36, -0.36, 0.22), (0.84, -0.16, 0.20), (0.92, 0.18, 0.12), (1.18, 0.50, 0.004)], [(0.24, -0.86, 0.18), (0.70, -0.72, 0.18), (0.90, -0.46, 0.11), (1.18, -0.24, 0.004)]):
            eldb_sweep([(x * s, z, r) for x, z, r in p], "glow", 0.5, 0.35)


def eld_guidance():
    """The seer guides: an eye of light held in an open hand."""
    eldb_hand()
    eldb_orb(0.16, 0.40, -0.35)


def eld_guidance_fury():
    """The same, ablaze: fire over the fingers, lightning to both sides."""
    eldb_hand()
    eldb_orb(0.10, 0.36, -0.4)
    eldb_flames([(0.0, 0.42, 3, 0.94, 0.32), (0.32, 0.30, 24, 0.98, 0.26), (-0.36, 0.30, -24, 0.94, 0.26)], "glow", 0.45)
    for s in (-1, 1):
        eldb_zigzag([(0.70 * s, 0.02), (1.06 * s, 0.30), (0.96 * s, 0.44), (1.36 * s, 0.86)], 0.12, "glow", -0.2)
        eldb_zigzag([(0.50 * s, -0.56), (0.92 * s, -0.52), (0.88 * s, -0.70), (1.32 * s, -0.86)], 0.11, "glow", -0.2)


def eld_escort():
    """The warlock walks with them: his mask before two helmets."""
    placed(eldb_crested, -0.66, 0.16, 0.66, -6, 0.6)
    placed(eldb_crested, 0.66, 0.16, 0.66, 6, 0.6)
    placed(eldb_seer, 0, -0.20, 0.84, 0, -0.6)


def eldb_sword():
    """A long leaf blade, point up."""
    eldb_sweep([(0, -0.40, 0.14), (0, -0.05, 0.19), (0, 0.55, 0.27), (0, 0.98, 0.19), (0, 1.40, 0.004)], "main", 0.4)
    for s in (-1, 1):
        eldb_sweep([(0.02 * s, -0.42, 0.11), (0.28 * s, -0.40, 0.11), (0.50 * s, -0.16, 0.004)], "main", 0.7, -0.05)
    tube([(0, 0, -0.46, 0.08), (0, 0, -0.96, 0.07)], "dark", 1, ribs=6, rib=0.3)
    blob(0, 0, -1.04, 0.13, 0.12, 0.13, "main")
    blob(0, -0.12, -0.42, 0.10, 0.07, 0.11, "glow")


def eld_runes_battle():
    """Runes of battle: three stones circling a sword."""
    eldb_sword()
    eldb_hoop(0, -0.02, 0.92, 0.42, 0.045, "glow", -0.1, 0, 360, 0.5)
    for i, (x, z, y) in enumerate(((-0.88, 0.22, -0.3), (0.90, 0.20, -0.3), (0.34, -0.52, -0.7))):
        eldb_mark(i, x, z, 0.40, y)


def eldb_god():
    """The stern mask, a high crest, a mane of red."""
    for s in (-1, 1):
        for x, z, w in ((1.06, 0.46, 0.17), (1.04, -0.08, 0.17), (0.86, -0.58, 0.15)):
            eldb_sweep([(0.30 * s, z * 0.5, 0.16), (0.66 * s, z * 0.7 - 0.06, w), (x * s, z, 0.004)], "dark", 0.6, 0.35)
        eldb_sweep([(0.32 * s, 0.50, 0.14), (0.64 * s, 0.68, 0.16), (0.72 * s, 1.04, 0.12), (0.52 * s, 1.50, 0.004)], "main", 0.6, 0.1)
    eldb_sweep([(0, 0.56, 0.13), (0, 1.00, 0.16), (0, 1.62, 0.004)], "main", 0.7, 0.05)
    eldb_mask()


def eld_presence():
    """The god among them."""
    placed(eldb_god, 0, -0.26, 0.96)


def eld_presence_hide():
    """The same, and nothing gets through: a shield of molten stone before the chin."""
    placed(eldb_god, 0, 0.12, 0.76, 0, 0.3)
    outline = [(0, 0.10), (0.42, 0.20), (0.86, 0.16), (0.80, -0.46), (0.46, -0.98), (0, -1.28), (-0.46, -0.98), (-0.80, -0.46), (-0.86, 0.16), (-0.42, 0.20)]
    plate(outline, 0.20, "main", -0.75, 0.10)
    plate([(x * 0.80, -0.48 + (z + 0.48) * 0.80) for x, z in outline], 0.20, "trim", -0.84, 0.05)
    for p, r in (([(0, -0.06), (0.10, -0.28), (-0.10, -0.46), (0.06, -0.72), (0, -1.04)], 0.09), ([(0.08, -0.30), (0.30, -0.24), (0.38, -0.02), (0.60, 0.02)], 0.075), ([(-0.09, -0.46), (-0.34, -0.40), (-0.42, -0.14), (-0.62, -0.10)], 0.075), ([(0.05, -0.70), (0.26, -0.66), (0.46, -0.50)], 0.065)):
        eldb_zigzag(p, r, "glow", -1.08)


# stratagems


def eldb_wing_craft():
    """The aircraft from above, nose down: a needle body, wide wings swept back in a crescent."""
    tube([(0, 0, -1.30, 0.004), (0, -0.05, -0.86, 0.09), (0, -0.09, -0.30, 0.17), (0, -0.05, 0.24, 0.17), (0, 0, 0.66, 0.08)], "main", 0.9)
    for s in (-1, 1):
        plate([(0.04 * s, -0.62), (0.44 * s, -0.40), (0.92 * s, 0.00), (1.24 * s, 0.46), (1.36 * s, 1.02), (1.02 * s, 0.70), (0.62 * s, 0.50), (0.06 * s, 0.44)][::s], 0.10, "main", 0.08, 0.07)
        plate([(0.30 * s, -0.24), (0.66 * s, 0.04), (0.98 * s, 0.40), (0.62 * s, 0.32), (0.30 * s, 0.24)][::s], 0.04, "trim", -0.04, 0.04)
        eldb_sweep([(0.10 * s, 0.34, 0.09), (0.28 * s, 0.66, 0.11), (0.30 * s, 1.10, 0.004)], "main", 0.5, -0.06)
        tube([(0.44 * s, 0.12, 0.40, 0.10), (0.47 * s, 0.12, 0.80, 0.10), (0.52 * s, 0.12, 1.36, 0.004)], "glow", 1)
    tube([(0, -0.18, -0.76, 0.02), (0, -0.26, -0.44, 0.085), (0, -0.24, -0.10, 0.02)], "glow", 0.7)


def eld_nightwing():
    placed(eldb_wing_craft, -0.05, -0.05, 0.82, 44)


def eld_eldritch_storm():
    """The storm called down: a whirl seen from below, lightning breaking out of its eye."""
    for k in range(3):
        for off, mat, y, w in ((0.0, "main", 0.0, 0.15), (0.62, "trim", 0.15, 0.17)):
            p = []
            for i in range(8):
                u = i / 7
                a, r = 2 * math.pi * k / 3 + off + 3.7 * u, 0.20 + 1.06 * u
                p.append((r * math.cos(a), r * math.sin(a), 0.004 if i == 7 else w * (0.45 + 0.75 * math.sin(math.pi * u))))
            eldb_sweep(p, mat, 0.7, y)
    blob(0, -0.2, 0, 0.30, 0.24, 0.30, "glow")
    for a in (62, 182, 302):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        at = lambda u, v: (u * c - v * s, u * s + v * c)
        eldb_zigzag([at(0.10, 0), at(0.52, 0.16), at(0.50, -0.10), at(0.92, 0.10), at(0.88, -0.08), at(1.40, 0.02)], 0.15, "glow", -0.5, 0.05)


def eldb_side_helm():
    """The helmet from the side, looking left."""
    plate([(0.12, 0.80), (-0.34, 0.58), (-0.56, 0.20), (-0.68, -0.10), (-0.66, -0.50), (-0.46, -0.86), (-0.16, -0.62), (0.22, -0.56), (0.52, -0.30), (0.64, 0.16), (0.48, 0.62)], 0.40, "main", 0.0, 0.12)
    tube([(0.26, 0.10, -0.40, 0.28), (0.30, 0.10, -0.90, 0.24)], "trim", 0.9, ribs=4, rib=0.12)
    tube([(-0.62, -0.18, 0.02, 0.06), (-0.36, -0.36, 0.08, 0.14), (-0.02, -0.42, 0.24, 0.02)], "trim", 0.6)
    tube([(-0.60, -0.30, 0.03, 0.03), (-0.38, -0.46, 0.08, 0.08), (-0.10, -0.50, 0.19, 0.01)], "glow", 0.7)
    eldb_sweep([(-0.62, 0.16, 0.06), (-0.30, 0.30, 0.10), (0.10, 0.42, 0.11), (0.60, 0.40, 0.09), (0.98, 0.18, 0.004)], "main", 0.7, -0.40)
    eldb_sweep([(0.28, 0.04, 0.16), (0.10, -0.22, 0.16), (-0.24, -0.54, 0.12), (-0.52, -0.88, 0.02)], "main", 0.6, -0.36)
    for z, x in ((-0.34, -0.56), (-0.50, -0.54)):
        tube([(x - 0.06, -0.16, z, 0.03), (x + 0.16, -0.30, z + 0.04, 0.03)], "trim", 1)


def eld_warrior():
    """One who has walked the path long: the crested helmet before a ring of light."""
    placed(eldb_side_helm, -0.12, -0.30, 1.0, 0, -0.2)
    for i, (x, z, w) in enumerate(((0.16, 1.36, 0.17), (0.66, 1.30, 0.19), (1.08, 1.02, 0.19), (1.28, 0.50, 0.18), (1.24, -0.08, 0.15))):
        eldb_sweep([(-0.28 + 0.14 * i, 0.38 + 0.02 * i - 0.03 * i * i, 0.13), (-0.22 + 0.25 * i, 0.86 - 0.04 * i - 0.025 * i * i, w), (x, z, 0.004)], "dark", 0.6, 0.03 * i)
    eldb_hoop(0.0, 0.05, 1.12, 1.12, 0.075, "glow", 0.8)


def eldb_broken(s):
    """One half of a rune stone, broken along a jagged line."""
    cut = [(-1.0, 0.0), (-0.62, 0.10), (-0.28, -0.12), (0.08, 0.14), (0.46, -0.12), (1.0, 0.04)]
    rows, cols = 60, 14
    verts, faces = [], []
    for side in (-1, 1):
        for i in range(rows + 1):
            z = -0.985 + 1.97 * i / rows
            (z0, x0), (z1, x1) = next((a, b) for a, b in zip(cut, cut[1:]) if z <= b[0])
            c = x0 + (x1 - x0) * (z - z0) / (z1 - z0)
            rim = 0.84 * math.sqrt(1 - z * z) * s
            c = c if abs(c) < abs(rim) else rim * 0.9
            for j in range(cols + 1):
                x = c + (rim - c) * j / cols
                verts.append(Vector((x, side * 0.34 * math.sqrt(max(0, 1 - z * z - (x / 0.84) ** 2)), z)))
    w, half = cols + 1, (rows + 1) * (cols + 1)
    for i in range(rows):
        for j in range(cols):
            a = i * w + j
            faces += [(a, a + 1, a + w + 1, a + w), (half + a, half + a + w, half + a + w + 1, half + a + 1)]
        faces.append((i * w, i * w + w, half + i * w + w, half + i * w))
    mesh("broken", verts, faces, "main")
    p = [(0.26 * s, 0.56, 0.02), (0.52 * s, 0.34, 0.08), (0.50 * s, -0.10, 0.09), (0.24 * s, -0.34, 0.02)]
    tube([(x, -0.28, z, r) for x, z, r in p], "trim", 0.6)


def eld_doom():
    """Doom: a rune breaks, and a man falls head first."""
    for s in (-1, 1):
        placed(lambda: eldb_broken(s), -0.34 + 0.15 * s, 0.40, 0.88, 8 * s)
    eldb_zigzag([(-0.30, 1.32), (-0.44, 0.84), (-0.20, 0.50), (-0.44, 0.18), (-0.26, -0.14), (-0.36, -0.66)], 0.14, "glow", -0.1)
    def man():
        blob(0, -0.5, 0.10, 0.15, 0.15, 0.18, "trim")
        tube([(0, -0.5, -0.06, 0.08), (0, -0.5, -0.20, 0.20), (0, -0.5, -0.46, 0.14), (0, -0.5, -0.60, 0.15)], "trim", 0.8)
        for s in (-1, 1):
            tube([(0.14 * s, -0.5, -0.16, 0.10), (0.42 * s, -0.5, -0.10, 0.085), (0.58 * s, -0.5, 0.26, 0.05)], "trim", 1)
            tube([(0.08 * s, -0.5, -0.58, 0.12), (0.34 * s, -0.5, -0.78, 0.10), ((0.30 if s > 0 else 0.52) * s, -0.5, -1.16, 0.05)], "trim", 1)
    placed(man, 0.74, -1.02, 0.82, 152)
    for x, z, l in ((0.62, -0.02, 0.60), (0.86, 0.02, 0.86), (1.06, -0.24, 0.62)):  # the way he came
        tube([(x, 0.2, z, 0.045), (x + 0.02, 0.2, z + l * 0.5, 0.035), (x + 0.04, 0.2, z + l, 0.004)], "main", 1)


def eld_farsight():
    """Farsight: an eye drawn like a rune."""
    eldb_sweep([(-1.30, -0.16, 0.004), (-0.80, 0.18, 0.12), (0.0, 0.62, 0.19), (0.76, 0.26, 0.15), (1.06, -0.24, 0.08), (1.30, -0.56, 0.004)], "main", 0.6, -0.1)
    eldb_sweep([(1.30, 0.22, 0.004), (0.80, -0.20, 0.10), (0.0, -0.58, 0.17), (-0.76, -0.24, 0.12), (-1.04, 0.16, 0.07), (-1.22, 0.50, 0.004)], "main", 0.6, -0.1)
    plate([(-0.84, 0.02), (-0.40, 0.36), (0, 0.48), (0.42, 0.36), (0.84, 0.0), (0.42, -0.34), (0, -0.46), (-0.42, -0.34)], 0.08, "trim", 0.2, 0.05)
    blob(0, 0.0, 0.0, 0.38, 0.26, 0.40, "glow")
    tube([(0, -0.28, -0.30, 0.004), (0, -0.32, 0, 0.09), (0, -0.28, 0.30, 0.004)], "trim", 0.5)
    for x, z, dx, dz in ((0, 0.78, 0, 0.56), (-0.50, 0.70, -0.24, 0.44), (0.50, 0.70, 0.24, 0.44), (0, -0.74, 0, -0.60)):
        eldb_sweep([(x, z, 0.05), (x + dx * 0.4, z + dz * 0.4, 0.10), (x + dx, z + dz, 0.004)], "main", 0.7)


def eldb_wraith():
    """A long smooth head with a black slit for a face, on wide shoulders with rising vanes."""
    plate([(-0.66, -0.62), (0, -0.52), (0.66, -0.62), (0.60, -1.12), (-0.60, -1.12)], 0.20, "main", 0.0, 0.08)
    for s in (-1, 1):
        eldb_sweep([(0.52 * s, -0.56, 0.12), (0.76 * s, -0.24, 0.14), (0.78 * s, 0.14, 0.09), (0.62 * s, 0.56, 0.004)], "main", 0.6, 0.15)
        eldb_sweep([(0.16 * s, -0.66, 0.10), (0.52 * s, -0.56, 0.20), (0.86 * s, -0.70, 0.19), (0.98 * s, -1.16, 0.05)], "main", 0.8, -0.2)
        eldb_sweep([(0.22 * s, -0.10, 0.09), (0.42 * s, 0.22, 0.11), (0.42 * s, 0.60, 0.08), (0.26 * s, 1.00, 0.004)], "main", 0.7, 0.0)
    tube([(0, 0, -0.62, 0.05), (0, 0, -0.34, 0.24), (0, 0, 0.04, 0.32), (0, 0.04, 0.40, 0.32), (0, 0.10, 0.74, 0.20), (0, 0.14, 1.04, 0.01)], "main", 1)
    plate([(0, 0.12), (0.15, 0.02), (0.18, -0.20), (0.08, -0.46), (0, -0.56), (-0.08, -0.46), (-0.18, -0.20), (-0.15, 0.02)], 0.10, "trim", -0.28, 0.04)
    blob(0, -0.32, 0.36, 0.13, 0.08, 0.17, "glow")
    blob(0, -0.24, -0.86, 0.13, 0.08, 0.13, "glow")


def eld_webway_guard():
    """A wraithguard steps out of the webway, an arch of light."""
    plate([(-0.90, -1.16), (-0.96, -0.20), (-0.76, 0.66), (0, 1.22), (0.76, 0.66), (0.96, -0.20), (0.90, -1.16)], 0.05, "glow", 0.9, 0.04)
    for s in (-1, 1):
        eldb_sweep([(1.10 * s, -1.30, 0.13), (1.16 * s, -0.30, 0.12), (0.88 * s, 0.70, 0.11), (0.24 * s, 1.24, 0.08), (-0.12 * s, 1.36, 0.004)], "main", 0.8, 0.5)
    placed(eldb_wraith, 0, -0.04, 1.13, 0, -0.2)


# abilities


def eldb_cut(make, s):
    """Only one side (s = -1 or 1) of a sculpt made of tubes, cut along its middle."""
    import bmesh
    old = set(bpy.data.objects)
    make()
    for o in set(bpy.data.objects) - old:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(-s, 0, 0), clear_outer=True)
        if bm.verts:
            bm.to_mesh(o.data)
        else:
            bpy.data.objects.remove(o)
        bm.free()


def eld_mind_war():
    """Mind against mind: a head split by a straight ray."""
    def split():
        for s in (-1, 1):
            placed(lambda: eldb_cut(eldb_helm, s), 0.19 * s, 0.10 * s, 1.08, 7 * s)
        tube([(0, -0.3, 1.34, 0.004), (0, -0.3, 0.80, 0.10), (0, -0.3, 0, 0.14), (0, -0.3, -0.80, 0.10), (0, -0.3, -1.34, 0.004)], "glow", 1)
    placed(split, 0, 0, 1.0, 18)


def eld_lightning():
    """Eldritch lightning: a forked bolt that breaks out of a rune."""
    blob(0.02, 0.1, 0.40, 0.80, 0.26, 0.90, "main")
    eldb_hoop(0.02, 0.40, 0.69, 0.78, 0.03, "trim", -0.06)
    eldb_zigzag([(0.10, -0.12), (0.56, -0.40), (0.48, -0.58), (0.98, -1.06)], 0.15, "glow", -0.3)
    eldb_zigzag([(-0.20, -0.34), (-0.56, -0.56), (-0.48, -0.70), (-0.82, -1.10)], 0.12, "glow", -0.3)
    eldb_zigzag([(0.34, 1.02), (-0.26, 0.34), (0.24, 0.30), (-0.24, -0.42), (0.16, -0.46), (-0.14, -1.36)], 0.24, "glow", -0.5, 0.06)


def eld_destructor():
    """Destructor: a hand throwing a cone of the mind's fire."""
    def throw():
        placed(eldb_hand, 0, -0.42, 0.72, 0, -0.2)
        eldb_flames([(0.0, -0.50, 3, 2.05, 0.30), (0.12, -0.46, 17, 1.80, 0.25), (-0.12, -0.46, -17, 1.80, 0.25), (0.16, -0.46, 33, 1.36, 0.17), (-0.16, -0.46, -33, 1.36, 0.17)], "glow", 0.2)
    placed(throw, 0.10, -0.10, 1.0, -42)
