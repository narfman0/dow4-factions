# Imperial Guard (pack gua): read by scene.py, uses its parts (tube, blob, plate, placed). Hard edges, bolts and flat plates; the glow is a
# cold white-blue. Guns point to the left.


def gua_box(x0, x1, z0, z1, y0=-0.2, y1=0.2, mat="main", cut=0.03, top=0.0, front=0.0):
    """A block with worn edges. top narrows its upper side, front the left one (0..1)."""
    v = []
    for x in (x0, x1):
        for z in (z0, z1):
            for y in (y0, y1):
                k = (1 - (top if z == z1 else 0)) * (1 - (front if x == x0 else 0))
                t = 1 - (front if x == x0 else 0)
                cz, cx = (z0 + z1) / 2, (x0 + x1) / 2
                v.append(((x - cx) * (1 - (top if z == z1 else 0)) + cx, y * k, (z - cz) * t + cz))
    o = mesh("box", v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)
    o.data.polygons.foreach_set("use_smooth", [False] * 6)
    b = o.modifiers.new("b", "BEVEL")
    b.width, b.segments = cut, 3
    return o


def gua_rod(a, b, r, mat="main", r1=None, ring=32):
    """A straight round bar with flat ends, from a to b (x, y, z)."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    side = d.orthogonal().normalized()
    up = d.cross(side)
    v = [p + side * (math.cos(2 * math.pi * j / ring) * q) + up * (math.sin(2 * math.pi * j / ring) * q) for p, q in ((a, r), (b, r if r1 is None else r1)) for j in range(ring)]
    f = [(j, (j + 1) % ring, ring + (j + 1) % ring, ring + j) for j in range(ring)] + [tuple(range(ring))[::-1], tuple(range(ring, 2 * ring))]
    o = mesh("rod", v, f, mat)
    m = o.modifiers.new("b", "BEVEL")
    m.width, m.segments, m.limit_method = min(0.025, r * 0.3), 2, "ANGLE"
    return o


def gua_barrel(x0, x1, z=0.0, y=0.0, r=0.1, mat="main", rings=(), brake=0.0):
    """A gun barrel to the left, with collars at x (list) and a muzzle brake of that length."""
    gua_rod((x0, y, z), (x1, y, z), r, mat)
    for x in rings:
        gua_rod((x + 0.05, y, z), (x - 0.05, y, z), r * 1.35, "trim")
    if brake:
        gua_rod((x1 + brake, y, z), (x1, y, z), r * 1.55, "main")
        for i in range(2):
            gua_rod((x1 + brake * (0.30 + 0.4 * i) + 0.02, y, z), (x1 + brake * (0.30 + 0.4 * i) - 0.02, y, z), r * 1.60, "dark")
    gua_rod((x1 - 0.004, y, z), (x1 - 0.012, y, z), r * 0.8, "dark")


def gua_flash(points, r=0.05):
    """Lightning along (x, z) points."""
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        tube([(x0, -0.55, z0, r), ((x0 + x1) / 2, -0.55, (z0 + z1) / 2, r * 0.9), (x1, -0.55, z1, r)], "glow", 1, n=6, ring=10)


def gua_flame(x=0.0, z=0.0, k=1.0, y=0.0, lean=0.0):
    """A flame: tongues of three lengths."""
    for dx, h, r in ((0.0, 1.0, 0.30), (-0.26, 0.66, 0.20), (0.27, 0.74, 0.21)):
        tube([(x + dx * k, y, z, r * k * 0.7), (x + dx * 1.2 * k, y, z + 0.26 * h * k, r * k), (x + (dx * 0.8 + lean * 0.5 + 0.07) * k, y, z + 0.62 * h * k, r * 0.58 * k), (x + (dx * 1.1 + lean - 0.05) * k, y, z + 1.05 * h * k, 0.004)], "glow", 0.8)


# heads and helmets


def gua_skull(mat="trim", eyes="dark"):
    """A skull from the front."""
    blob(0, 0, 0.22, 0.56, 0.50, 0.56, mat)
    gua_box(-0.34, 0.34, -0.42, 0.02, -0.42, 0.2, mat, 0.10, -0.15)
    for s in (-1, 1):
        blob(0.23 * s, -0.43, 0.08, 0.17, 0.12, 0.17, eyes, 12 * s)
        blob(0.48 * s, -0.14, -0.04, 0.12, 0.2, 0.12, mat)
    tube([(0, -0.52, -0.06, 0.03), (0, -0.50, -0.18, 0.09)], "dark", 0.6)
    for i in range(5):
        gua_box(-0.27 + 0.108 * i + 0.01, -0.27 + 0.108 * (i + 1) - 0.01, -0.62, -0.38, -0.47, -0.2, mat, 0.02)


def gua_helmet():
    """A soldier's helmet from the front: round shell, brim, a badge, face in the dark."""
    tube([(0, 0, 0.72, 0.10), (0, 0, 0.62, 0.36), (0, 0, 0.38, 0.55), (0, 0, 0.10, 0.60), (0, 0, 0.02, 0.60)], "main", 0.95)
    gua_rod((0, 0, 0.06), (0, 0, -0.05), 0.68, "main", 0.72)
    blob(0, 0.06, -0.24, 0.44, 0.40, 0.44, "dark")
    for s in (-1, 1):
        gua_box(0.34 * s - 0.10, 0.34 * s + 0.10, -0.52, 0.0, -0.36, 0.3, "main", 0.05)
    gua_box(-0.30, 0.30, -0.24, -0.09, -0.52, -0.3, "glow", 0.04)
    plate([(0, 0.52), (0.13, 0.36), (0.36, 0.44), (0.16, 0.20), (0, 0.14), (-0.16, 0.20), (-0.36, 0.44), (-0.13, 0.36)], 0.05, "trim", -0.60, 0.06)
    gua_box(-0.20, 0.20, -0.66, -0.42, -0.44, 0, "main", 0.06)


def gua_cap(badge=True):
    """An officer in his peaked cap, collar up."""
    plate([(-0.74, 0.60), (-0.50, 0.86), (0, 0.96), (0.50, 0.86), (0.74, 0.60), (0.50, 0.36), (0, 0.28), (-0.50, 0.36)], 0.28, "main", -0.12, 0.10)
    tube([(-0.52, -0.12, 0.34, 0.08), (-0.28, -0.42, 0.27, 0.09), (0, -0.50, 0.25, 0.09), (0.28, -0.42, 0.27, 0.09), (0.52, -0.12, 0.34, 0.08)], "trim", 0.8)
    plate([(-0.48, 0.22), (0, 0.18), (0.48, 0.22), (0.36, 0.06), (0, 0.00), (-0.36, 0.06)], 0.10, "dark", -0.56, 0.05)
    blob(0, 0.0, -0.06, 0.43, 0.40, 0.44, "trim")
    gua_box(-0.25, 0.25, -0.60, -0.14, -0.36, 0.2, "trim", 0.11, -0.25)
    for s in (-1, 1):
        blob(0.17 * s, -0.40, -0.09, 0.085, 0.05, 0.05, "dark")
        blob(0.17 * s, -0.45, -0.09, 0.05, 0.03, 0.035, "glow")
        plate([(0.06 * s, -1.0), (0.24 * s, -0.66), (0.52 * s, -0.50), (0.86 * s, -0.66), (0.94 * s, -1.0)][::s], 0.10, "main", -0.30, 0.10)
    tube([(0, -0.42, -0.08, 0.05), (0, -0.50, -0.26, 0.075)], "trim", 0.8)
    gua_box(-0.15, 0.15, -0.45, -0.39, -0.43, -0.3, "dark", 0.01)
    if badge:
        placed(gua_skull, 0, 0.62, 0.23, 0, -0.55)


# points


def gua_post():
    """A listening post: a bunker, a lattice mast, a dish."""
    gua_box(-0.72, 0.72, -1.0, -0.56, -0.5, 0.4, "main", 0.05, 0.16)
    gua_box(-0.46, 0.46, -0.84, -0.70, -0.56, 0, "dark", 0.02)
    gua_box(-0.80, 0.80, -0.58, -0.46, -0.45, 0.4, "trim", 0.03)
    for s in (-1, 1):
        gua_rod((0.26 * s, 0, -0.48), (0.09 * s, 0, 0.72), 0.045, "main")
    for i in range(5):
        z = -0.40 + 0.24 * i
        w = 0.25 - 0.034 * i
        gua_rod((-w, 0, z), (w * 0.86, 0, z + 0.24), 0.028, "trim")
        gua_rod((-w, 0, z), (w, 0, z), 0.028, "trim")
    gua_rod((0, 0, 0.70), (0, 0, 1.08), 0.035, "trim")
    blob(0, 0, 1.08, 0.07, 0.07, 0.07, "glow")

    def dish():
        tube([(0.02, 0, 0, 0.10), (-0.06, 0, 0, 0.30), (-0.20, 0, 0, 0.46), (-0.26, 0, 0, 0.50)], "main", 1)
        gua_rod((-0.262, 0, 0), (-0.268, 0, 0), 0.43, "dark")
        gua_rod((-0.10, 0, 0), (-0.52, 0, 0), 0.03, "trim")
        blob(-0.54, 0, 0, 0.08, 0.08, 0.08, "glow")
    placed(dish, -0.10, 0.42, 1.0, 28, -0.25)
    for s, z in ((1, 0.30), (1, 0.52)):
        gua_box(0.12, 0.44, z, z + 0.13, -0.14, 0.1, "main", 0.02)


def gua_generator():
    """A plasma generator: a glass column of light in an iron cage, pipes at its sides."""
    gua_box(-0.78, 0.78, -1.0, -0.72, -0.5, 0.4, "main", 0.05, 0.10)
    gua_rod((0, 0, -0.74), (0, 0, -0.54), 0.52, "main", 0.44)
    gua_rod((0, 0, -0.54), (0, 0, 0.50), 0.31, "glow")
    for z in (-0.50, -0.16, 0.18, 0.50):
        gua_rod((0, 0, z - 0.055), (0, 0, z + 0.055), 0.42, "trim")
    gua_rod((0, 0, 0.55), (0, 0, 0.76), 0.46, "main", 0.34)
    gua_rod((0, 0, 0.76), (0, 0, 0.90), 0.20, "main", 0.16)
    for s in (-1, 1):
        gua_rod((0.22 * s, -0.36, -0.52), (0.22 * s, -0.36, 0.54), 0.045, "main")
        gua_rod((0.64 * s, 0, -0.74), (0.64 * s, 0, 0.28), 0.14, "main")
        tube([(0.64 * s, 0, 0.24, 0.14), (0.64 * s, 0, 0.52, 0.14), (0.42 * s, 0, 0.66, 0.12)], "main", 1)
        for z in (-0.44, 0.02):
            gua_rod((0.64 * s, 0, z - 0.04), (0.64 * s, 0, z + 0.04), 0.175, "trim")


# the big guns


def gua_tripod(x=0.25, z=-0.30, k=1.0):
    gua_rod((x, 0, z + 0.05), (x, 0, z - 0.14 * k), 0.13 * k, "dark")
    for dx, y in ((-0.72, -0.2), (0.12, -0.45), (0.70, 0.1)):
        gua_rod((x, y * 0.2, z - 0.10 * k), (x + dx * k, y, z - 0.62 * k), 0.055 * k, "main")
        blob(x + dx * k, y, z - 0.62 * k, 0.12 * k, 0.12 * k, 0.05 * k, "dark")


def gua_heavy_bolter():
    """A heavy bolter on its mount, the belt of shells hanging out."""
    gua_box(-0.16, 0.78, -0.10, 0.36, -0.24, 0.2, "main", 0.04)
    gua_box(0.02, 0.60, 0.36, 0.48, -0.14, 0.14, "trim", 0.03)
    gua_barrel(-0.10, -0.92, 0.14, 0, 0.15, "main", (-0.22,), 0.30)
    gua_barrel(-0.10, -0.52, -0.06, 0, 0.07, "dark")
    gua_box(0.08, 0.50, -0.02, 0.14, -0.27, -0.2, "dark", 0.02)
    for i in range(7):
        a = i / 6
        x, z = 0.30 + 0.40 * math.sin(a * 1.9), 0.02 - 0.78 * a
        gua_rod((x + 0.15, -0.40, z), (x - 0.05, -0.40, z), 0.052, "trim")
        tube([(x - 0.05, -0.40, z, 0.05), (x - 0.15, -0.40, z, 0.006)], "main", 1, n=6)
    for z in (0.28, 0.02):
        gua_rod((0.76, -0.1, z), (0.98, -0.1, z - 0.04), 0.05, "dark")
    gua_rod((0.96, -0.1, 0.32), (0.96, -0.1, -0.10), 0.055, "dark")
    gua_tripod(0.18, -0.14, 1.12)


def gua_lascannon_gun():
    """A lascannon: a long ribbed barrel, a glowing lens, the power pack."""
    gua_box(0.20, 1.20, -0.26, 0.28, -0.26, 0.24, "main", 0.05)
    gua_box(0.36, 0.86, 0.28, 0.42, -0.14, 0.14, "trim", 0.03)
    gua_box(0.72, 1.10, -0.58, -0.22, -0.30, 0.1, "main", 0.05)
    gua_box(0.78, 1.04, -0.48, -0.36, -0.33, -0.2, "glow", 0.02)
    gua_barrel(0.24, -1.34, 0, 0, 0.15, "main", (0.06, -0.24, -0.54, -0.84))
    for z, y in ((0.20, -0.05), (-0.20, -0.05)):
        gua_rod((0.24, y, z), (-0.90, y, z), 0.045, "trim")
    gua_rod((-0.98, 0, 0), (-1.40, 0, 0), 0.235, "main")
    gua_rod((-1.39, 0, 0), (-1.47, 0, 0), 0.17, "glow")
    tube([(1.02, -0.32, -0.40, 0.05), (0.60, -0.36, -0.56, 0.05), (0.26, -0.32, -0.30, 0.05)], "dark", 1, ribs=9, rib=0.25)


def gua_lascannon():
    """The crew's lascannon on its tripod."""
    placed(gua_lascannon_gun, 0.06, 0.24, 0.70, 14)
    gua_tripod(0.26, -0.04, 1.30)


def gua_lascannon_turret():
    """The same gun behind the shield of an emplacement."""
    placed(gua_lascannon_gun, 0.0, 0.30, 0.68, 6, -0.1)
    gua_emplacement()


def gua_emplacement():
    """Sandbags and a gun shield."""
    plate([(-0.14, 0.02), (-0.20, 0.52), (-0.02, 0.86), (0.20, 0.90), (0.20, -0.30), (-0.06, -0.30)], 0.06, "main", 0.16, 0.08)
    gua_rod((0.18, 0, -0.04), (0.18, 0, -0.48), 0.17, "dark")
    for row, (z, n, w) in enumerate(((-0.86, 5, 1.72), (-0.62, 4, 1.40), (-0.40, 3, 0.96))):
        for i in range(n):
            blob(-w / 2 + w * (i + 0.5) / n, -0.30 + 0.10 * row, z, w / n * 0.56, 0.24, 0.145, "trim" if (i + row) % 2 else "main", 0, 0.10, i + 5 * row)


def gua_bolter_turret():
    def gun():
        gua_box(-0.10, 0.72, -0.12, 0.34, -0.24, 0.2, "main", 0.04)
        for z, y in ((0.20, -0.02), (-0.02, -0.16)):
            gua_barrel(-0.06, -0.92, z, y, 0.105, "main", (-0.20,), 0.26)
        gua_box(0.06, 0.50, 0.34, 0.46, -0.14, 0.14, "trim", 0.03)
        for i in range(4):
            gua_rod((0.50, -0.34, 0.04 - 0.12 * i), (0.26, -0.34, 0.04 - 0.12 * i), 0.05, "trim")
    placed(gun, -0.02, 0.24, 0.98, 6, -0.1)
    gua_emplacement()


def gua_tank_turret(x=1.05):
    """The front of a tank's turret, side view."""
    plate([(x - 0.62, -0.30), (x - 0.72, 0.06), (x - 0.44, 0.48), (x + 0.55, 0.54), (x + 0.88, 0.20), (x + 0.84, -0.34)], 0.26, "main", -0.1, 0.16)
    gua_box(x - 0.74, x - 0.44, -0.26, 0.26, -0.36, 0.2, "main", 0.05)
    gua_box(x - 0.02, x + 0.48, 0.50, 0.66, -0.2, 0.2, "trim", 0.04)
    gua_rod((x + 0.22, 0, 0.64), (x + 0.22, 0, 0.74), 0.19, "main")
    for dx, z in ((-0.20, 0.30), (0.12, 0.36), (0.50, 0.30), (-0.16, -0.18), (0.20, -0.20), (0.56, -0.18)):
        blob(x + dx, -0.42, z, 0.045, 0.05, 0.045, "trim")
    gua_box(x - 0.76, x + 0.84, -0.50, -0.36, -0.4, 0.3, "dark", 0.04)


def gua_battle_cannon():
    """The Leman Russ battle cannon: short, fat, a heavy muzzle brake."""
    gua_tank_turret(1.06)
    gua_rod((0.40, 0, 0), (-0.10, 0, 0), 0.27, "main")
    gua_barrel(-0.05, -1.86, 0, 0, 0.185, "main", (-0.14, -0.70), 0.52)


def gua_vanquisher():
    """The Vanquisher cannon: long and slim, a bore evacuator, a stay above it."""
    gua_tank_turret(1.20)
    gua_rod((0.54, 0, 0), (0.18, 0, 0), 0.22, "main")
    gua_barrel(0.20, -1.96, 0, 0, 0.105, "main", (0.12, -0.42, -1.30), 0.22)
    gua_rod((-0.62, 0, 0), (-1.06, 0, 0), 0.17, "trim")
    gua_rod((0.42, 0, 0.30), (-0.42, 0, 0.12), 0.035, "trim")


def gua_earthshaker():
    """The Basilisk's Earthshaker cannon: a long howitzer raised over its open breech, with a gun shield and recoil cylinders."""
    def gun():
        gua_box(0.62, 1.42, -0.26, 0.26, -0.30, 0.26, "main", 0.06)
        gua_box(1.36, 1.62, -0.18, 0.18, -0.20, 0.16, "dark", 0.04)
        gua_rod((0.66, 0, 0), (0.10, 0, 0), 0.23, "main")
        gua_barrel(0.12, -1.98, 0, 0, 0.135, "main", (-0.02, -0.72), 0.40)
        for z in (0.30, -0.30):
            gua_rod((0.96, -0.06, z), (-0.42, -0.06, z), 0.075, "trim")
            gua_box(-0.46, -0.32, min(0, z), max(0, z), -0.10, 0.06, "main", 0.02)
    placed(gun, 0.02, 0.0, 0.98, 10)
    plate([(0.42, -0.62), (0.22, 0.10), (0.44, 0.62), (0.74, 0.66), (0.78, -0.62)], 0.12, "main", -0.40, 0.10)
    for x, z in ((0.40, 0.08), (0.54, 0.48), (0.54, -0.44), (0.68, 0.10)):
        blob(x, -0.56, z, 0.04, 0.05, 0.04, "trim")


def gua_hydra():
    """Four long autocannons, two over two, raised at the sky."""
    def gun():
        gua_box(0.40, 1.50, -0.52, 0.52, -0.34, 0.3, "main", 0.07)
        gua_box(0.62, 1.26, -0.12, 0.12, -0.40, 0, "trim", 0.04)
        gua_rod((0.94, -0.2, 0), (0.94, -0.46, 0), 0.24, "dark")
        for z, y in ((0.36, -0.10), (0.16, 0.12), (-0.16, -0.10), (-0.36, 0.12)):
            gua_barrel(0.46, -1.70, z, y, 0.066, "main", (0.20, -0.50), 0.26)
        for z in (0.60, -0.60):
            gua_box(0.66, 1.22, min(z, z * 0.86), max(z, z * 0.86), -0.24, 0.2, "trim", 0.03)
    placed(gun, 0.05, 0.0, 0.98, 12)


# the Lord General's arm


def gua_arm():
    """A forearm in plate, the fist on the left."""
    tube([(1.90, 0, -0.26, 0.40), (1.40, 0, -0.26, 0.42), (0.70, 0, -0.26, 0.34), (0.14, 0, -0.26, 0.25)], "main", 0.95)
    for x, r in ((1.72, 0.46), (0.98, 0.42), (0.26, 0.33)):
        gua_rod((x + 0.06, 0, -0.26), (x - 0.06, 0, -0.26), r, "trim")
    blob(-0.16, 0, -0.28, 0.33, 0.30, 0.31, "dark")
    for i in range(4):
        tube([(-0.12, -0.26 + 0.0 * i, -0.06 - 0.15 * i, 0.09), (-0.42, -0.24, -0.06 - 0.15 * i, 0.10), (-0.46, -0.05, -0.08 - 0.15 * i, 0.08)], "main", 1, n=12)
    tube([(0.06, -0.30, -0.10, 0.10), (-0.16, -0.40, -0.24, 0.10), (-0.30, -0.38, -0.36, 0.08)], "main", 1, n=12)


def gua_wrist_mount():
    gua_box(0.40, 1.36, 0.10, 0.24, -0.22, 0.22, "dark", 0.03)


def gua_wrist_bolter():
    """One short bolter on the forearm."""
    gua_arm()
    gua_wrist_mount()
    gua_box(0.26, 1.30, 0.22, 0.62, -0.22, 0.2, "main", 0.05)
    gua_box(0.50, 1.06, 0.60, 0.70, -0.12, 0.12, "trim", 0.03)
    gua_barrel(0.30, -0.92, 0.42, 0, 0.12, "main", (0.12,), 0.34)
    gua_box(0.62, 0.92, 0.04, 0.32, -0.38, -0.2, "trim", 0.03)


def gua_wrist_storm():
    """Two barrels and a drum."""
    gua_arm()
    gua_wrist_mount()
    gua_box(0.20, 1.40, 0.20, 0.76, -0.24, 0.2, "main", 0.05)
    for z, y in ((0.62, 0.02), (0.34, -0.10)):
        gua_barrel(0.26, -1.10, z, y, 0.105, "main", (0.10, -0.40), 0.30)
    gua_rod((0.86, -0.18, 0.46), (0.86, -0.46, 0.46), 0.33, "trim")
    gua_rod((0.86, -0.44, 0.46), (0.86, -0.50, 0.46), 0.14, "dark")


def gua_wrist_plasma():
    """Glowing coils."""
    gua_arm()
    gua_wrist_mount()
    gua_box(0.56, 1.46, 0.20, 0.70, -0.24, 0.2, "main", 0.06)
    gua_rod((0.60, 0, 0.45), (-0.50, 0, 0.45), 0.15, "glow")
    for x in (0.44, 0.20, -0.04, -0.28):
        gua_rod((x + 0.05, 0, 0.45), (x - 0.05, 0, 0.45), 0.235, "main")
    gua_barrel(-0.44, -1.06, 0.45, 0, 0.13, "main", (-0.52,), 0.22)
    gua_box(0.72, 1.30, 0.38, 0.54, -0.28, -0.2, "glow", 0.03)


def gua_lightning_claw():
    """Four blades on the fist, power crawling over them."""
    gua_arm()
    gua_box(-0.34, 0.30, -0.02, 0.24, -0.34, 0.24, "trim", 0.05)
    for i in range(4):
        z = 0.40 - 0.24 * i
        tube([(-0.10, -0.30, 0.10 - 0.10 * i, 0.08), (-0.46, -0.32, z * 0.9, 0.12), (-1.10, -0.28, z * 1.10 + 0.02, 0.12), (-1.92, -0.20, z * 1.0 - 0.16, 0.004)], "trim", 0.4, edge=0.6)
    gua_flash([(-0.50, 0.50), (-0.80, 0.30), (-0.86, 0.56), (-1.20, 0.34), (-1.26, 0.56), (-1.60, 0.36)], 0.035)
    gua_flash([(-0.56, -0.12), (-0.86, 0.06), (-0.98, -0.18), (-1.30, 0.02), (-1.62, -0.20)], 0.035)


def gua_lasgun():
    """A lasgun from the side."""
    gua_box(-0.30, 0.42, -0.10, 0.14, -0.10, 0.1, "main", 0.03)
    gua_box(0.38, 1.10, -0.20, 0.08, -0.08, 0.08, "main", 0.05, 0.0, 0.35)
    gua_barrel(-0.26, -1.12, 0.05, 0, 0.05, "dark", (-0.40, -0.90))
    gua_box(-0.72, -0.26, -0.05, 0.14, -0.08, 0.08, "trim", 0.03)
    gua_box(-0.10, 0.10, -0.40, -0.08, -0.08, 0.08, "trim", 0.03)
    gua_box(0.24, 0.38, -0.36, -0.08, -0.07, 0.07, "dark", 0.03)
    gua_box(-0.20, 0.26, 0.17, 0.27, -0.07, 0.07, "dark", 0.03)


def gua_aimed_volleys():
    """Three guns, one mark."""
    for z, y in ((0.62, 0.3), (0.14, 0.0), (-0.34, -0.3)):
        placed(gua_lasgun, 0.24, z, 0.74, 24, y)
    for z in (0.62, 0.14, -0.34):
        x0, z0 = 0.24 - 0.84 * math.cos(math.radians(24)), z + 0.84 * math.sin(math.radians(24)) + 0.02
        blob(x0 - 0.03, -0.35, z0 + 0.02, 0.12, 0.08, 0.10, "glow", 24)
        tube([(x0, -0.35, z0, 0.045), (x0 - 0.30, -0.35, z0 + 0.13, 0.004)], "glow", 1)


def gua_extra_charges():
    """Three power packs, fully charged, on a strap."""
    for x, z, t, y in ((-0.56, -0.06, 14, 0.2), (0.56, -0.06, -14, 0.2), (0.0, 0.06, 0, -0.2)):
        def pack():
            gua_box(-0.27, 0.27, -0.62, 0.46, -0.18, 0.18, "main", 0.05)
            gua_box(-0.29, 0.29, 0.30, 0.52, -0.21, 0.2, "trim", 0.04)
            gua_box(-0.15, -0.05, 0.50, 0.68, -0.08, 0.08, "dark", 0.02)
            gua_box(0.05, 0.15, 0.50, 0.68, -0.08, 0.08, "dark", 0.02)
            for i in range(4):
                gua_box(-0.17, 0.17, -0.50 + 0.19 * i, -0.38 + 0.19 * i, -0.22, -0.1, "glow", 0.02)
        placed(pack, x, z, 1.12, t, y)


# the psyker


def gua_staff_head(k=1.0):
    """The head of a force staff, pointing left: a winged skull and a crystal."""
    gua_rod((0.42, 0, 0), (0.0, 0, 0), 0.10, "trim")
    for s in (1, -1):
        for a, l in ((8, 0.72), (30, 0.62), (54, 0.48)):
            w = math.radians(a)
            tube([(-0.04, 0.02, 0.10 * s, 0.09), (-0.04 - 0.5 * l * math.sin(w) * 0.6, 0.02, (0.10 + 0.55 * l * math.cos(w)) * s, 0.09), (-0.10 - l * math.sin(w), 0.02, (0.10 + l * math.cos(w)) * s, 0.01)], "trim", 0.4, edge=0.4)
    placed(gua_skull, -0.10, 0.0, 0.40, -90, -0.18)
    for s in (1, -1):
        tube([(-0.30, 0, 0.10 * s, 0.05), (-0.46, 0, 0.26 * s, 0.06), (-0.74, 0, 0.16 * s, 0.01)], "main", 0.8)
    tube([(-0.36, -0.05, 0, 0.05), (-0.52, -0.05, 0, 0.13), (-0.84, -0.05, 0, 0.006)], "glow", 1, ring=6)


def gua_staff():
    gua_rod((1.94, 0, 0), (-0.96, 0, 0), 0.062, "dark")
    for x in (1.60, 0.90, 0.20, -0.50):
        gua_rod((x + 0.05, 0, 0), (x - 0.05, 0, 0), 0.10, "trim")
    tube([(1.92, 0, 0, 0.10), (2.10, 0, 0, 0.004)], "trim", 1)
    placed(gua_staff_head, -1.10, 0, 1.0)


def gua_staff_alone():
    """The force staff."""
    placed(gua_staff, 0.05, 0, 0.98, 6)


def gua_staff_short(x=0.72, z=0.0, k=0.86, turn=0):
    def cut_():
        gua_rod((1.20, 0, 0), (-0.02, 0, 0), 0.075, "dark")
        for a in (0.90, 0.30):
            gua_rod((a + 0.05, 0, 0), (a - 0.05, 0, 0), 0.115, "trim")
        gua_staff_head()
    placed(cut_, x, z, k, turn)


def gua_warp_lash():
    """A whip of light from the staff."""
    gua_staff_short(0.90, -0.14, 0.86, 8)
    tube([(0.20, -0.2, -0.04, 0.06), (-0.20, -0.2, 0.44, 0.10), (-0.70, -0.2, 0.34, 0.10), (-0.76, -0.2, -0.22, 0.09), (-1.16, -0.2, -0.48, 0.08), (-1.56, -0.2, -0.12, 0.07), (-1.50, -0.2, 0.36, 0.055), (-1.92, -0.2, 0.58, 0.004)], "glow", 1, n=120, ribs=26, rib=0.30)


def gua_witchfire():
    """A burst of small bolts."""
    gua_staff_short(0.98, 0, 0.90, 0)
    for x, z, k in ((-0.20, 0.0, 1.0), (-0.66, 0.40, 0.80), (-0.72, -0.36, 0.80), (-1.18, 0.10, 0.86), (-1.66, 0.46, 0.60), (-1.62, -0.36, 0.60)):
        blob(x, -0.1, z, 0.17 * k, 0.17 * k, 0.17 * k, "glow", 0, 0.1, 4)
        for dz in (0.10, 0.0, -0.10):
            tube([(x + 0.04, 0, z + dz * k, 0.09 * k), (x + 0.26 * k, 0, z + dz * 1.4 * k, 0.05 * k), (x + (0.60 - abs(dz) * 2) * k, 0, z + dz * 2 * k, 0.004)], "glow", 1, n=12)


def gua_warp_lance():
    """One straight lance of light."""
    gua_staff_short(1.02, 0, 0.90, 0)
    tube([(0.30, -0.1, 0, 0.10), (0.05, -0.1, 0, 0.19), (-0.80, -0.1, 0, 0.13), (-1.50, -0.1, 0, 0.10), (-1.98, -0.1, 0, 0.004)], "glow", 1)
    for x, r in ((0.02, 0.40), (-0.50, 0.32), (-1.0, 0.24)):
        p = [(x, -0.02 - r * math.cos(a) * 0.9, r * math.sin(a), 0.035) for a in [i * math.pi / 6 for i in range(13)]]
        tube(p, "trim", 1, n=40, ring=8)


def gua_charged_strikes():
    """The staff's head, upright, lightning all round it."""
    placed(gua_staff_head, 0.0, 0.0, 1.10, 90)
    gua_rod((0, 0, -0.40), (0, 0, -1.0), 0.085, "dark")
    for s in (-1, 1):
        gua_flash([(0.20 * s, 0.86), (0.52 * s, 0.62), (0.44 * s, 0.42), (0.92 * s, 0.24)], 0.05)
        gua_flash([(0.24 * s, -0.24), (0.56 * s, -0.34), (0.46 * s, -0.56), (0.86 * s, -0.78)], 0.05)


def gua_warp_flame():
    """An open hand, a flame over it."""
    gua_flame(0.0, -0.22, 1.12, 0.0)
    blob(0, 0, -0.62, 0.40, 0.24, 0.20, "main")
    gua_rod((0, 0, -0.70), (0, 0, -1.02), 0.26, "trim", 0.32)
    for x, x1, l in ((-0.36, -0.60, 0.42), (-0.16, -0.26, 0.26), (0.12, 0.22, 0.24), (0.32, 0.52, 0.34)):
        tube([(x, -0.14, -0.58, 0.10), (x1, -0.26, -0.40, 0.095), (x1 * 1.06, -0.24, -0.40 + l, 0.04)], "main", 1, n=16)


# stratagems


def gua_shell(k=1.0):
    """An artillery shell, nose down to the left, its trail behind."""
    c, s = math.cos(math.radians(52)), math.sin(math.radians(52))
    at = lambda t, r, y=0.0: (t * c, y, t * s, r)
    tube([at(-0.52, 0.004), at(-0.34, 0.10), at(-0.12, 0.165), at(0.02, 0.17)], "trim", 1)
    gua_rod(at(0.0, 0)[:3], at(0.36, 0)[:3], 0.17, "main")
    gua_rod(at(0.26, 0)[:3], at(0.32, 0)[:3], 0.19, "trim")
    tube([at(0.36, 0.14, 0.1), at(0.70, 0.12, 0.1), at(1.10, 0.004, 0.1)], "glow", 1)


def gua_barrage():
    """Shells coming down on a trench."""
    for x, z, k in ((-0.42, -0.02, 1.05), (0.24, 0.24, 0.85), (0.72, -0.12, 0.66), (-0.12, 0.72, 0.50)):
        placed(lambda: gua_shell(), x, z, k)
    for i in range(8):
        x = -1.0 + 0.285 * i
        blob(x, -0.1, -0.86 + 0.05 * (i % 2), 0.20, 0.16, 0.13, "main" if i % 3 else "trim", 0, 0.12, i)
    for i in range(7):
        blob(-0.86 + 0.285 * i, 0.1, -0.68, 0.18, 0.14, 0.11, "main", 0, 0.12, i + 9)
    for a, l in ((-50, 0.40), (-18, 0.55), (18, 0.50), (52, 0.38)):
        w = math.radians(a)
        tube([(-0.72, 0.2, -0.66, 0.12), (-0.72 + 0.5 * l * math.sin(w), 0.2, -0.66 + 0.5 * l * math.cos(w), 0.09), (-0.72 + l * math.sin(w), 0.2, -0.66 + l * math.cos(w), 0.004)], "glow", 1)


def gua_banner():
    """The regiment's banner over its helmets."""
    gua_rod((0, 0.1, -0.9), (0, 0.1, 1.0), 0.045, "trim")
    gua_rod((-0.62, 0.05, 0.86), (0.62, 0.05, 0.86), 0.045, "trim")
    plate([(-0.54, 0.82), (0, 0.84), (0.54, 0.82), (0.56, 0.20), (0.52, -0.34), (0.26, -0.18), (0, -0.40), (-0.26, -0.18), (-0.52, -0.34), (-0.56, 0.20)], 0.06, "main", -0.05, 0.05)
    placed(gua_skull, 0, 0.36, 0.36, 0, -0.20)
    for s in (-1, 1):
        for a, l in ((66, 0.40), (88, 0.42), (112, 0.36)):
            w = math.radians(a)
            tube([(0.15 * s, -0.16, 0.34, 0.05), (0.32 * s, -0.16, 0.34 + 0.2 * math.cos(w), 0.06), ((0.10 + l) * s * math.sin(w), -0.16, 0.34 + l * math.cos(w), 0.01)], "trim", 0.5)
    tube([(0, 0.1, 0.98, 0.07), (0, 0.1, 1.22, 0.004)], "trim", 0.6)
    placed(gua_helmet, -0.62, -0.62, 0.50, 0, -0.5)
    placed(gua_helmet, 0.62, -0.62, 0.50, 0, -0.5)
    placed(gua_helmet, 0.0, -0.70, 0.56, 0, -0.9)


def gua_track(x0, x1, z0, z1, y0=-0.6, y1=0.2):
    """A tank's track from the front."""
    gua_box(x0, x1, z0, z1, y0, y1, "dark", 0.05)
    n = 6
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 0.5) / n
        gua_box(x0 - 0.02, x1 + 0.02, z - 0.045, z + 0.045, y0 - 0.05, y0 + 0.05, "trim", 0.02)


def gua_tank_front():
    """A battle tank, nose on."""
    for s in (-1, 1):
        x = sorted((0.52 * s, 0.92 * s))
        gua_track(x[0], x[1], -0.90, 0.02)
        x = sorted((0.46 * s, 0.96 * s))
        gua_box(x[0], x[1], 0.0, 0.12, -0.6, 0.2, "main", 0.04)
    gua_box(-0.54, 0.54, -0.72, 0.02, -0.45, 0.3, "main", 0.06)
    gua_box(-0.16, 0.16, -0.50, -0.22, -0.55, -0.3, "trim", 0.05)
    gua_rod((0, -0.5, -0.36), (0, -0.9, -0.36), 0.06, "dark")
    gua_box(-0.50, 0.50, 0.04, 0.52, -0.4, 0.3, "main", 0.09, 0.22)
    gua_rod((0, -0.35, 0.26), (0, -0.62, 0.26), 0.22, "main")
    gua_rod((0, -0.6, 0.26), (0, -0.95, 0.26), 0.165, "trim")
    gua_rod((0, -0.95, 0.26), (0, -0.96, 0.26), 0.115, "dark")
    gua_rod((0.20, 0, 0.50), (0.20, 0, 0.62), 0.15, "main")
    for s in (-1, 1):
        blob(0.40 * s, -0.48, -0.12, 0.07, 0.05, 0.07, "glow")


def gua_smoke():
    """A tank half gone in smoke."""
    placed(gua_tank_front, 0.0, 0.14, 0.94, 0, 0.0)
    r = random.Random(4)
    for i in range(15):
        x = -1.05 + 0.15 * i
        h = 0.10 + 0.40 * abs(x) ** 1.5
        blob(x, -1.4 - 0.02 * i, -0.86 + h * 0.6, r.uniform(0.20, 0.30), 0.2, r.uniform(0.18, 0.28) + h * 0.5, "smoke", 0, 0.22, i)
    for x, z, k in ((-0.92, 0.30, 0.26), (-1.02, -0.02, 0.30), (0.98, 0.20, 0.27), (0.80, 0.56, 0.18), (-0.70, 0.62, 0.15)):
        blob(x, -1.3, z, k, 0.2, k * 0.95, "smoke", 0, 0.22, int(k * 100))


def gua_valkyrie_drop():
    """A Valkyrie from the front, a gun platform slung under it."""
    tube([(0, 0, 0.92, 0.10), (0, 0, 0.78, 0.26), (0, 0, 0.46, 0.33), (0, 0, 0.16, 0.24)], "main", 1.3)
    plate([(-0.18, 0.56), (-0.12, 0.80), (0.12, 0.80), (0.18, 0.56), (0.10, 0.44), (-0.10, 0.44)], 0.08, "glow", -0.36, 0.04)
    gua_rod((0, -0.40, 0.28), (0, -0.72, 0.26), 0.055, "dark")
    for s in (-1, 1):
        plate([(0.22 * s, 0.70), (1.02 * s, 0.62), (1.06 * s, 0.50), (0.22 * s, 0.46)][::s], 0.06, "main", 0.05, 0.08)
        gua_rod((0.52 * s, 0.1, 0.66), (0.52 * s, -0.36, 0.66), 0.19, "main")
        gua_rod((0.52 * s, -0.36, 0.66), (0.52 * s, -0.37, 0.66), 0.14, "dark")
        gua_box(min(0.95 * s, 1.08 * s), max(0.95 * s, 1.08 * s), 0.36, 0.78, -0.2, 0.2, "trim", 0.03)
        gua_rod((0.80 * s, -0.05, 0.44), (0.80 * s, -0.42, 0.42), 0.075, "trim")
        gua_rod((0.20 * s, 0, 0.20), (0.42 * s, 0, -0.30), 0.022, "trim")
    placed(gua_bolter_turret_small, 0.0, -0.56, 0.62, 0, -0.1)


def gua_bolter_turret_small():
    """The platform: a twin gun on a round base, from the front."""
    gua_rod((0, 0, -0.66), (0, 0, -0.44), 0.86, "main", 0.72)
    gua_rod((0, 0, -0.44), (0, 0, -0.36), 0.60, "trim")
    gua_box(-0.46, 0.46, -0.38, 0.32, -0.3, 0.3, "main", 0.09, 0.18)
    for s in (-1, 1):
        gua_rod((0.24 * s, -0.3, 0.0), (0.24 * s, -0.9, -0.04), 0.13, "main")
        gua_rod((0.24 * s, -0.9, -0.04), (0.24 * s, -0.91, -0.04), 0.085, "dark")
        gua_box(min(0.46 * s, 0.76 * s), max(0.46 * s, 0.76 * s), -0.30, 0.10, -0.3, 0.2, "trim", 0.05)


def gua_baneblade():
    """The Baneblade, nose on: broad tracks, two guns in the hull, the great cannon above."""
    for s in (-1, 1):
        x = sorted((0.60 * s, 1.0 * s))
        gua_track(x[0], x[1], -0.92, -0.04)
        x = sorted((0.52 * s, 1.04 * s))
        gua_box(x[0], x[1], -0.06, 0.08, -0.6, 0.2, "main", 0.04)
        gua_box(min(0.66 * s, 0.98 * s), max(0.66 * s, 0.98 * s), 0.08, 0.32, -0.5, 0.1, "main", 0.05)
        gua_rod((0.82 * s, -0.45, 0.20), (0.82 * s, -0.95, 0.18), 0.055, "dark")
        gua_rod((0.82 * s + 0.0, -0.95, 0.18), (0.82 * s, -0.97, 0.18), 0.075, "trim")
        blob(0.44 * s, -0.55, 0.0, 0.07, 0.05, 0.07, "glow")
    gua_box(-0.62, 0.62, -0.76, 0.10, -0.45, 0.3, "main", 0.07)
    gua_rod((-0.20, -0.45, -0.36), (-0.20, -0.95, -0.38), 0.20, "main", 0.17)
    gua_rod((-0.20, -0.95, -0.38), (-0.20, -0.96, -0.38), 0.13, "dark")
    gua_box(0.16, 0.50, -0.54, -0.22, -0.55, -0.3, "trim", 0.05)
    for x in (0.26, 0.40):
        gua_rod((x, -0.5, -0.38), (x, -0.9, -0.38), 0.05, "dark")
    gua_box(-0.60, 0.60, 0.10, 0.66, -0.4, 0.3, "main", 0.10, 0.20)
    gua_rod((-0.06, -0.35, 0.36), (-0.06, -0.66, 0.36), 0.27, "main")
    gua_rod((-0.06, -0.6, 0.36), (-0.06, -1.05, 0.36), 0.215, "trim")
    gua_rod((-0.06, -1.05, 0.36), (-0.06, -1.06, 0.36), 0.155, "dark")
    gua_rod((0.30, -0.35, 0.42), (0.30, -0.8, 0.42), 0.055, "dark")
    gua_rod((0.24, 0, 0.64), (0.24, 0, 0.80), 0.19, "main")
    gua_rod((-0.36, 0, 0.64), (-0.36, 0, 1.12), 0.018, "trim")


# commanders' and officers' lasting bonuses, and abilities of their own


def gua_command_squad():
    """The officer between two of his men."""
    placed(gua_helmet, -0.60, -0.50, 0.58, 0, -0.9)
    placed(gua_helmet, 0.60, -0.50, 0.58, 0, -0.9)
    placed(gua_cap, 0, 0.14, 0.84, 0, 0.0)


def gua_larger_squad():
    """The officer and four men."""
    for x, z, k, y in ((-0.76, 0.02, 0.42, 0.9), (0.76, 0.02, 0.42, 0.9), (-0.44, -0.60, 0.50, -0.9), (0.44, -0.60, 0.50, -0.9)):
        placed(gua_helmet, x, z, k, 0, y)
    placed(gua_cap, 0, 0.30, 0.68, 0, -0.1)


def gua_instructors():
    """A helmet with a wreath: they have seen it all before."""
    placed(gua_helmet, 0, 0.08, 0.80, 0, 0)
    for s in (-1, 1):
        for i in range(7):
            a = math.radians(-78 + 21 * i)
            x, z = 0.86 * math.cos(a) * s, 0.02 + 0.88 * math.sin(a)
            t = (-math.sin(a) * s, math.cos(a))
            for o in (0.14, -0.10):
                n = (math.cos(a) * s * o, math.sin(a) * o)
                tube([(x, -0.2, z, 0.03), (x + t[0] * 0.13 + n[0] * 0.8, -0.24, z + t[1] * 0.13 + n[1] * 0.8, 0.075), (x + t[0] * 0.30 + n[0], -0.2, z + t[1] * 0.30 + n[1], 0.004)], "trim", 0.5, n=10)


def gua_voice():
    """An order over the vox: a horn, and the sound of it."""
    def horn():
        tube([(0.62, 0, 0, 0.10), (0.34, 0, 0, 0.13), (0.0, 0, 0, 0.22), (-0.26, 0, 0, 0.42), (-0.36, 0, 0, 0.56)], "main", 1)
        gua_rod((-0.35, 0, 0), (-0.42, 0, 0), 0.59, "trim")
        gua_rod((-0.42, 0, 0), (-0.425, 0, 0), 0.48, "dark")
        blob(-0.42, 0, 0, 0.12, 0.13, 0.13, "trim")
        gua_box(0.52, 0.84, -0.22, 0.22, -0.2, 0.2, "main", 0.05)
        gua_box(0.40, 0.56, -0.62, -0.12, -0.1, 0.1, "dark", 0.04)
    placed(horn, 0.26, -0.08, 0.94, 16)
    for r, w in ((0.44, 0.045), (0.68, 0.055)):
        tube([(-0.20 - r * math.cos(math.radians(a)), -0.3, 0.08 + r * math.sin(math.radians(a)), w) for a in range(-22, 56, 13)], "glow", 1)


def gua_psyker_head(eye=True):
    """A bald head wired into a hood of iron, a third eye on the brow."""
    blob(0, 0, 0.16, 0.44, 0.42, 0.50, "trim")
    gua_box(-0.27, 0.27, -0.50, -0.05, -0.34, 0.2, "trim", 0.12, -0.25)
    for s in (-1, 1):
        blob(0.17 * s, -0.40, 0.06, 0.10, 0.06, 0.055, "glow", 10 * s)
        plate([(0.42 * s, -0.40), (0.40 * s, 0.10), (0.50 * s, 0.62), (0.80 * s, 0.76), (0.86 * s, 0.10), (0.72 * s, -0.56)][::s], 0.10, "main", 0.05, 0.12)
        for z in (0.44, 0.16, -0.12):
            tube([(0.60 * s, -0.12, z, 0.045), (0.50 * s, -0.36, z + 0.04, 0.045), (0.33 * s, -0.36, z + 0.08, 0.04)], "dark", 1, n=12)
    tube([(0, -0.42, 0.04, 0.05), (0, -0.48, -0.14, 0.075)], "trim", 0.8)
    gua_box(-0.14, 0.14, -0.33, -0.28, -0.42, -0.3, "dark", 0.01)
    gua_box(-0.80, 0.80, -0.86, -0.52, -0.3, 0.3, "main", 0.12, 0.25)
    if eye:
        blob(0, -0.42, 0.40, 0.13, 0.08, 0.09, "glow")


def gua_prescience():
    """The third eye open, rays from it."""
    placed(gua_psyker_head, 0, -0.18, 0.94, 0, 0)
    for a, l in ((-74, 0.42), (-44, 0.56), (-15, 0.66), (15, 0.66), (44, 0.56), (74, 0.42)):
        w = math.radians(a)
        c, s = math.cos(w), math.sin(w)
        tube([(0.24 * s, -0.55, 0.22 + 0.24 * c, 0.012), (0.55 * s, -0.55, 0.22 + 0.5 * c, 0.05), ((0.24 + l) * s, -0.5, 0.22 + (0.24 + l) * c, 0.004)], "glow", 1)


def gua_warp_open():
    """A skull burning from inside."""
    gua_flame(0.0, 0.0, 1.0, 0.4)
    gua_flame(-0.42, -0.16, 0.74, 0.5, -0.1)
    gua_flame(0.42, -0.16, 0.74, 0.5, 0.1)
    placed(lambda: gua_skull("trim", "glow"), 0, -0.22, 0.98, 0, -0.1)


def gua_iron_will():
    """A head bound in iron: rivets, a clenched grille."""
    placed(lambda: gua_psyker_head(False), 0, 0.0, 1.0, 0, 0)
    gua_box(-0.48, 0.48, 0.28, 0.46, -0.50, 0.3, "main", 0.05)
    gua_box(-0.09, 0.09, 0.24, 0.86, -0.50, 0.3, "main", 0.05)
    gua_box(-0.30, 0.30, -0.48, -0.16, -0.50, -0.2, "main", 0.05)
    for x in (-0.18, -0.06, 0.06, 0.18):
        gua_box(x - 0.025, x + 0.025, -0.43, -0.21, -0.53, -0.4, "dark", 0.01)
    for x in (-0.36, -0.20, 0.20, 0.36):
        blob(x, -0.51, 0.37, 0.04, 0.04, 0.04, "trim")


def gua_iron_discipline():
    """The Commissar's cap and skull over crossed blade and pistol."""
    for s in (-1, 1):
        def sword():
            tube([(0, 0, -0.62, 0.10), (0, 0, 0.30, 0.11), (0, 0, 0.98, 0.004)], "trim", 0.4, edge=0.6)
            gua_box(-0.24, 0.24, -0.70, -0.60, -0.08, 0.08, "main", 0.03)
            gua_rod((0, 0, -0.70), (0, 0, -0.98), 0.06, "dark")
        placed(sword, 0, -0.06, 0.98, 46 * s, 0.6 + 0.1 * s)
    plate([(-0.80, 0.56), (-0.54, 0.86), (0, 0.98), (0.54, 0.86), (0.80, 0.56), (0.56, 0.32), (0, 0.24), (-0.56, 0.32)], 0.30, "main", -0.3, 0.10)
    tube([(-0.58, -0.30, 0.30, 0.09), (0, -0.66, 0.21, 0.10), (0.58, -0.30, 0.30, 0.09)], "trim", 0.8)
    plate([(-0.54, 0.18), (0, 0.15), (0.54, 0.18), (0.40, 0.02), (0, -0.05), (-0.40, 0.02)], 0.12, "dark", -0.70, 0.06)
    placed(gua_skull, 0, 0.58, 0.32, 0, -0.70)
    placed(gua_skull, 0, -0.34, 0.80, 0, -0.1)


def gua_psychic_storm():
    """Lightning breaks out of a mind in every direction."""
    placed(gua_psyker_head, 0, -0.02, 0.66, 0, 0.0)
    for a in (0, 52, 104, 152, 208, 256, 308):
        w = math.radians(a)
        c, s = math.cos(w), math.sin(w)
        at = lambda u, v: (u * s + v * c, 0.04 + u * c - v * s)
        gua_flash([at(0.50, 0.0), at(0.74, 0.12), at(0.80, -0.10), at(1.18, 0.05)], 0.06)


def gua_servo_skull():
    """A servo-skull: one lens, an antenna, claws hanging down."""
    placed(gua_skull, 0, 0.10, 0.98, 0, 0)
    gua_rod((0.24, -0.40, 0.18), (0.24, -0.66, 0.18), 0.23, "main")
    gua_rod((0.24, -0.66, 0.18), (0.24, -0.70, 0.18), 0.155, "glow")
    gua_box(0.40, 0.68, 0.10, 0.46, -0.3, 0.2, "main", 0.05)
    gua_rod((0.58, 0, 0.44), (0.66, 0, 1.0), 0.025, "trim")
    blob(0.66, 0, 1.0, 0.055, 0.055, 0.055, "glow")
    gua_rod((0, 0.05, -0.36), (0, 0.05, -0.62), 0.24, "main", 0.16)
    for x, x1 in ((-0.16, -0.40), (0.02, 0.06), (0.18, 0.46)):
        tube([(x, 0, -0.56, 0.05), (x1, 0, -0.76, 0.05), (x1 * 0.8, 0, -1.04, 0.012)], "dark", 1, ribs=5, rib=0.3, n=30)
