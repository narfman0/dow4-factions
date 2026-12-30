# Dark Eldar (pack dke): read by scene.py, uses its parts (tube, blob, plate, placed). Narrow curved shapes, hooks, one glow each.


def dke_barb(x, z, dx, dz, r=0.10, mat="trim", y=-0.05, bend=0.0):
    """A hook: from (x, z) along (dx, dz), bent to its side."""
    tube([(x, y, z, r), (x + dx * 0.5 - dz * bend, y, z + dz * 0.5 + dx * bend, r * 0.72), (x + dx, y, z + dz, 0.004)], mat, 0.6, edge=0.4)


def dke_edge(points, mat="trim", flat=0.35, n=50):
    """A curved blade."""
    tube(points, mat, flat, n=n, edge=0.6)


def dke_stock(k=1.0):
    """What all their guns share: slim body with swept plates, hooked stock, grip and the blade under it. Muzzle on the left."""
    tube([(1.18, 0, 0.02, 0.20 * k), (0.70, 0, 0.04, 0.31 * k), (0.10, 0, 0.02, 0.30 * k), (-0.35, 0, 0, 0.21 * k)], "main", 0.85)
    dke_edge([(1.02, 0, 0.0, 0.22), (1.42, 0, -0.10, 0.20), (1.75, 0, 0.08, 0.15), (1.95, 0, 0.48, 0.004)], "main", 0.6)
    for x, s in ((0.82, 1.0), (0.38, 1.05), (-0.04, 0.85)):
        plate([(x - 0.32 * s, 0.06), (x - 0.20 * s, 0.30 * s * k), (x + 0.12 * s, 0.46 * s * k), (x + 0.44 * s, 0.56 * s * k), (x + 0.26 * s, 0.22 * s), (x + 0.10 * s, 0.0)], 0.14, "main", -0.30, 0.07)
    tube([(0.72, -0.05, -0.18, 0.16), (0.84, -0.05, -0.48, 0.13), (1.02, -0.05, -0.78, 0.11)], "dark", 0.9, ribs=5, rib=0.2)
    dke_edge([(0.40, -0.05, -0.18, 0.16), (0.20, -0.05, -0.46, 0.14), (-0.20, -0.05, -0.62, 0.09), (-0.55, -0.05, -0.56, 0.004)], "trim", 0.5)


def dke_leader():
    """The leader: a tall crested helmet from the front, two horns, a narrow visor."""
    for s in (-1, 1):
        plate([(0.02 * s, 0.70), (0.26 * s, 0.62), (0.44 * s, 0.30), (0.42 * s, -0.06), (0.30 * s, -0.40), (0.02 * s, -0.86)][::s], 0.26, "main", 0.0, 0.08)
        dke_edge([(0.36 * s, 0.05, 0.28, 0.16), (0.70 * s, 0.05, 0.44, 0.15), (0.86 * s, 0.05, 0.80, 0.09), (0.74 * s, 0.05, 1.05, 0.004)], "trim", 0.5)
        dke_edge([(0.36 * s, -0.02, -0.18, 0.12), (0.62 * s, -0.02, -0.34, 0.11), (0.70 * s, -0.02, -0.78, 0.004)], "main", 0.6)
        tube([(0.07 * s, -0.34, 0.02, 0.03), (0.22 * s, -0.31, 0.10, 0.075), (0.38 * s, -0.20, 0.24, 0.01)], "glow", 0.6)
    dke_edge([(0, -0.30, -0.10, 0.05), (0, -0.34, 0.34, 0.11), (0, -0.20, 0.78, 0.12), (0, 0, 1.12, 0.004)], "trim", 0.8)
    tube([(0, -0.24, -0.30, 0.04), (0, -0.22, -0.60, 0.06), (0, -0.12, -0.88, 0.01)], "trim", 0.8)


def dke_helmet():
    """One more of them: the helmet from the side, blade crest swept back."""
    tube([(0.40, 0, 0.06, 0.42), (0.10, 0, 0.12, 0.50), (-0.26, 0, 0.00, 0.40), (-0.44, 0, -0.30, 0.24), (-0.50, 0, -0.62, 0.05)], "main", 0.8)
    dke_edge([(-0.34, -0.12, 0.30, 0.10), (0.00, -0.14, 0.62, 0.20), (0.46, -0.10, 0.74, 0.19), (0.98, 0, 0.98, 0.004)], "trim", 0.5)
    dke_edge([(0.20, -0.30, 0.12, 0.13), (0.58, -0.28, 0.20, 0.16), (0.88, -0.20, 0.44, 0.09), (1.08, -0.1, 0.74, 0.004)], "main", 0.5)
    tube([(-0.62, -0.26, 0.06, 0.02), (-0.36, -0.40, 0.08, 0.08), (-0.08, -0.44, 0.02, 0.02)], "glow", 0.6)
    plate([(-0.10, -0.06), (0.24, 0.0), (0.34, -0.34), (0.06, -0.62), (-0.30, -0.80), (-0.36, -0.40)], 0.10, "main", -0.36, 0.07)
    tube([(0.42, 0.08, -0.16, 0.30), (0.40, 0.08, -0.60, 0.26), (0.48, 0.08, -0.96, 0.30)], "dark", 0.9, ribs=4, rib=0.15)
    dke_barb(0.10, -0.52, 0.52, -0.34, 0.12, "trim", -0.30, -0.15)


def dke_tower():
    """A taken point: a dark tower, one tall spire between two scythes."""
    tube([(0, 0, -0.98, 0.58), (0, 0, -0.70, 0.36), (0, 0, -0.20, 0.24), (0, 0, 0.20, 0.27), (0, 0, 0.42, 0.18), (0, 0, 1.02, 0.004)], "main", 1, n=60)
    tube([(0, 0, -0.72, 0.36), (0, 0, -0.62, 0.42), (0, 0, -0.54, 0.29)], "trim", 1)
    for s in (-1, 1):
        dke_edge([(0.10 * s, -0.1, -0.12, 0.12), (0.52 * s, -0.1, -0.16, 0.20), (0.82 * s, -0.1, 0.24, 0.19), (0.62 * s, -0.1, 0.86, 0.004)], "trim", 0.5)
        dke_edge([(0.36 * s, -0.1, -0.84, 0.14), (0.68 * s, -0.1, -0.72, 0.12), (0.92 * s, -0.1, -0.98, 0.004)], "main", 0.7)
    blob(0, -0.24, 0.14, 0.12, 0.08, 0.17, "glow")


def dke_generator():
    """A tapped power point: a caged ball of plasma between swept wings."""
    tube([(0, 0, -0.98, 0.66), (0, 0, -0.74, 0.44), (0, 0, -0.46, 0.36)], "main", 1)
    blob(0, 0, -0.04, 0.42, 0.40, 0.44, "glow")
    for a in (-0.62, 0.0, 0.62):
        tube([(0.44 * math.sin(a) * math.sin(math.pi * t), -0.44 * math.cos(a) * math.sin(math.pi * t), -0.04 - 0.48 * math.cos(math.pi * t), 0.035 + 0.02 * math.sin(math.pi * t)) for t in (0.04, 0.3, 0.5, 0.7, 0.96)], "main", 1)
    for s in (-1, 1):
        for k, (dx, top) in enumerate(((0.0, 1.0), (0.20, 0.62), (0.34, 0.24))):
            dke_edge([((0.28 + dx * 0.4) * s, -0.05 * k, -0.62, 0.13), ((0.62 + dx) * s, -0.05 * k, -0.30, 0.17), ((0.70 + dx) * s, -0.05 * k, 0.5 * top, 0.13), ((0.44 + dx * 1.3) * s, -0.05 * k, top, 0.004)], "trim" if k == 0 else "main", 0.4)


# weapons


def dke_splinter_pistol():
    """Slender, a needle barrel and a blade under it."""
    dke_stock()
    tube([(-0.20, 0, 0.04, 0.17), (-0.80, 0, 0.04, 0.12), (-1.50, 0, 0.04, 0.09), (-1.92, 0, 0.04, 0.05)], "main", 1, ribs=7, rib=0.25, n=80)
    dke_edge([(-0.10, -0.04, -0.12, 0.10), (-0.70, -0.04, -0.20, 0.13), (-1.30, -0.04, -0.14, 0.08), (-1.70, -0.04, 0.02, 0.004)], "trim", 0.5)
    tube([(0.36, -0.34, 0.02, 0.03), (0.10, -0.36, 0.05, 0.10), (-0.22, -0.28, 0.04, 0.02)], "glow", 0.7)


def dke_maw(x, r, n=6, long=0.34, mat="trim"):
    """Claws round a muzzle that points left."""
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        c, s = -math.cos(a) * r, math.sin(a) * r
        if c > r * 0.5:
            continue
        tube([(x + 0.18, c * 0.8, s * 0.8, 0.09), (x - long * 0.35, c * 1.35, s * 1.35, 0.075), (x - long, c * 0.7, s * 0.7, 0.004)], mat, 0.8)


def dke_blast_pistol():
    """Short and heavy: a wide mouth that glows."""
    dke_stock(1.15)
    tube([(-0.10, 0, 0.0, 0.30), (-0.55, 0, 0.0, 0.24), (-0.95, 0, 0.0, 0.30), (-1.15, 0, 0, 0.36)], "main", 1, ribs=3, rib=0.18)
    dke_maw(-1.20, 0.34, 6, 0.42)
    blob(-1.30, -0.04, 0, 0.24, 0.26, 0.26, "glow")


def dke_blaster():
    """A dark-light gun: two long prongs, the beam gathering between them."""
    dke_stock(1.1)
    tube([(-0.20, 0, 0, 0.27), (-0.50, 0, 0, 0.22), (-0.72, 0, 0, 0.30)], "main", 1)
    for s in (1, -1):
        dke_edge([(-0.40, -0.02, 0.16 * s, 0.17), (-0.90, -0.02, 0.44 * s, 0.17), (-1.50, -0.02, 0.38 * s, 0.12), (-1.96, -0.02, 0.10 * s, 0.004)], "trim", 0.6)
    tube([(-0.62, -0.06, 0, 0.16), (-0.95, -0.06, 0, 0.20), (-1.35, -0.06, 0, 0.11), (-1.80, -0.06, 0, 0.004)], "glow", 1)


def dke_blaster_up():
    placed(dke_blaster, 0, 0, 0.62, 32)


def dke_rifle():
    """A splinter rifle: long, a sickle blade under the barrel, a drum of poison."""
    dke_stock()
    tube([(-0.20, 0, 0.05, 0.20), (-0.80, 0, 0.05, 0.15), (-1.55, 0, 0.05, 0.12), (-1.95, 0, 0.05, 0.10)], "main", 1, ribs=6, rib=0.22, n=80)
    dke_edge([(-0.60, -0.03, -0.06, 0.13), (-1.05, -0.03, -0.34, 0.17), (-1.55, -0.03, -0.44, 0.11), (-1.95, -0.03, -0.30, 0.004)], "trim", 0.5)
    blob(-0.18, -0.24, -0.22, 0.24, 0.16, 0.24, "glow")


def dke_twin():
    """Two rifles, one over the other."""
    placed(dke_rifle, 0.08, 0.44, 0.60, 26, 0.2)
    placed(dke_rifle, -0.08, -0.44, 0.60, 26, -0.4)


def dke_cannon():
    """The splinter cannon: three barrels in a collar of blades."""
    def gun():
        dke_stock(1.25)
        for z, y in ((0.20, 0), (-0.18, 0), (0.0, -0.24)):
            tube([(-0.10, y, z, 0.18), (-1.00, y, z, 0.14), (-1.70, y, z, 0.13), (-1.90, y, z, 0.17)], "main", 1, ribs=6, rib=0.15, n=70)
        for x in (-0.55, -1.20):
            tube([(x + 0.08, 0, 0, 0.40), (x, 0, 0, 0.44), (x - 0.08, 0, 0, 0.40)], "trim", 1)
        dke_barb(-0.56, 0.36, -0.50, 0.38, 0.14)
        dke_barb(-1.18, 0.36, -0.46, 0.34, 0.12)
        blob(0.10, -0.28, -0.30, 0.34, 0.18, 0.30, "glow")
    placed(gun, 0, 0, 0.60, 30)


def dke_shredder():
    """A wide mouth that throws a net of wire."""
    def gun():
        dke_stock(1.15)
        tube([(-0.10, 0, 0, 0.28), (-0.45, 0, 0, 0.26), (-0.75, 0, 0, 0.44), (-0.90, 0, 0, 0.56)], "main", 1, ribs=2, rib=0.15)
        dke_maw(-0.92, 0.52, 8, 0.40)
        for i in range(-2, 3):
            tube([(-0.80, -0.1, 0.10 * i, 0.04), (-1.30, -0.1, 0.28 * i, 0.05), (-1.95, -0.1, 0.40 * i, 0.035)], "glow", 1)
        for x, h in ((-1.35, 0.62), (-1.72, 0.80)):
            tube([(x + 0.10, -0.1, h, 0.03), (x - 0.06, -0.1, 0, 0.05), (x + 0.10, -0.1, -h, 0.03)], "glow", 1)
    placed(gun, 0, 0, 0.62, 32)


def dke_haywire():
    """Haywire blaster: a fork, lightning between its tines."""
    dke_stock(1.2)
    tube([(-0.10, 0, 0, 0.32), (-0.50, 0, 0, 0.28), (-0.70, 0, 0, 0.36)], "main", 1, ribs=2, rib=0.2)
    for s in (1, -1):
        dke_edge([(-0.50, 0, 0.20 * s, 0.18), (-0.90, 0, 0.62 * s, 0.17), (-1.50, 0, 0.72 * s, 0.13), (-1.90, 0, 0.52 * s, 0.004)], "trim", 0.6)
    bolt = [(-0.62, 0.06), (-0.98, 0.34), (-1.02, -0.10), (-1.36, 0.22), (-1.42, -0.24), (-1.92, 0.10)]
    for (x0, z0), (x1, z1) in zip(bolt, bolt[1:]):
        tube([(x0, -0.1, z0, 0.10), ((x0 + x1) / 2, -0.1, (z0 + z1) / 2, 0.085), (x1, -0.1, z1, 0.10)], "glow", 1)


def dke_scalpels():
    """Three long surgeon's blades on one arm."""
    tube([(1.95, 0, 0.10, 0.20), (1.50, 0, 0.0, 0.28), (1.05, 0, 0.0, 0.30), (0.72, 0, 0.0, 0.40)], "main", 0.9, ribs=4, rib=0.16)
    blob(0.58, -0.02, 0, 0.36, 0.30, 0.44, "dark", 0, 0.08, 2)
    for z0, z1, z2 in ((0.26, 0.72, 0.30), (0.0, 0.10, -0.12), (-0.26, -0.56, -0.86)):
        tube([(0.50, -0.10, z0, 0.13), (0.16, -0.12, (z0 + z1) / 2, 0.11), (-0.18, -0.12, z1, 0.16)], "main", 0.9)
        dke_edge([(-0.12, -0.12, z1, 0.15), (-0.75, -0.12, z1 + 0.06, 0.20), (-1.40, -0.12, (z1 + z2) / 2 + 0.05, 0.15), (-1.95, -0.12, z2, 0.004)], "trim", 0.4)
    blob(0.58, -0.32, 0.0, 0.15, 0.06, 0.15, "glow")


def dke_heat_lance():
    """A long lance with a hot tip."""
    dke_stock(1.1)
    tube([(-0.10, 0, 0, 0.25), (-0.80, 0, 0, 0.17), (-1.30, 0, 0, 0.15)], "main", 1, ribs=5, rib=0.35, n=70)
    for s in (1, -1):
        dke_edge([(-0.95, 0, 0.12 * s, 0.12), (-1.25, 0, 0.36 * s, 0.13), (-1.60, 0, 0.30 * s, 0.004)], "trim", 0.6)
    tube([(-1.20, -0.03, 0, 0.16), (-1.45, -0.03, 0, 0.24), (-1.70, -0.03, 0, 0.13), (-1.98, -0.03, 0, 0.004)], "glow", 1)
    tube([(0.40, -0.34, 0.0, 0.10), (-0.10, -0.32, 0.0, 0.09), (-0.50, -0.26, 0.0, 0.02)], "glow", 1)


def dke_liquifier():
    """A glass tank of acid and the jet out of the nozzle."""
    dke_stock(1.1)
    blob(0.62, -0.30, 0.10, 0.46, 0.22, 0.34, "glow", 0, 0.08, 5)
    for x in (0.30, 0.62, 0.94):
        tube([(x, -0.10, 0.46, 0.05), (x, -0.54, 0.10, 0.05), (x, -0.10, -0.28, 0.05)], "main", 1)
    tube([(-0.10, 0, 0, 0.24), (-0.50, 0, 0, 0.16), (-0.66, 0, 0, 0.25)], "main", 1, ribs=2, rib=0.2)
    dke_maw(-0.62, 0.22, 6, 0.28)
    for z1, x, r in ((0.0, -1.95, 0.22), (0.44, -1.70, 0.16), (-0.44, -1.72, 0.16)):
        tube([(-0.66, 0, 0, 0.08), (-1.05, 0, z1 * 0.5, r), (-1.40, 0, z1 * 0.9, r * 0.8), (x, 0, z1 * 1.25, 0.004)], "glow", 0.8)


def dke_mount(x=1.0):
    """A ship's gun: breech block, swivel and fins."""
    tube([(x + 0.85, 0, 0, 0.26), (x + 0.45, 0, 0, 0.42), (x - 0.35, 0, 0, 0.44), (x - 0.80, 0, 0, 0.30)], "main", 0.9)
    dke_edge([(x + 0.40, 0, 0.26, 0.20), (x + 0.62, 0, 0.60, 0.17), (x + 0.96, 0, 0.92, 0.004)], "trim", 0.5)
    dke_edge([(x + 0.0, 0, 0.30, 0.18), (x + 0.20, 0, 0.62, 0.14), (x + 0.48, 0, 0.90, 0.004)], "main", 0.5)
    tube([(x, 0.05, -0.30, 0.20), (x, 0.05, -0.60, 0.15), (x, 0.05, -0.92, 0.32)], "dark", 1, ribs=3, rib=0.2)


def dke_disintegrator():
    """Disintegrator cannon: three fat coils and a ball of plasma."""
    dke_mount(1.05)
    tube([(0.35, 0, 0, 0.26), (-0.95, 0, 0, 0.22)], "dark", 1)
    for x in (0.12, -0.32, -0.76):
        tube([(x + 0.13, 0, 0, 0.34), (x, 0, 0, 0.46), (x - 0.13, 0, 0, 0.34)], "main", 1)
        tube([(x - 0.20, 0, 0, 0.29), (x - 0.24, 0, 0, 0.29)], "glow", 1)
    dke_maw(-1.10, 0.40, 6, 0.46)
    blob(-1.38, -0.04, 0, 0.32, 0.32, 0.32, "glow")


def dke_dark_lance():
    """The dark lance: a very long barrel that ends in a blade."""
    dke_mount(1.15)
    tube([(0.45, 0, 0, 0.25), (-0.40, 0, 0, 0.16), (-1.20, 0, 0, 0.13)], "main", 1, ribs=8, rib=0.22, n=90)
    dke_edge([(0.25, -0.02, 0.18, 0.12), (-0.40, -0.02, 0.34, 0.12), (-1.10, -0.02, 0.26, 0.09), (-1.95, -0.02, 0.06, 0.004)], "trim", 0.6)
    dke_edge([(0.05, -0.02, -0.18, 0.12), (-0.60, -0.02, -0.30, 0.12), (-1.25, -0.02, -0.22, 0.08), (-1.80, -0.02, -0.06, 0.004)], "trim", 0.6)
    tube([(-1.05, -0.1, 0, 0.09), (-1.40, -0.1, 0, 0.13), (-1.95, -0.1, 0, 0.004)], "glow", 1)
    blob(1.05, -0.40, 0, 0.26, 0.10, 0.15, "glow")


# blades and whips


def dke_lash(points, r0=0.13, r1=0.05, links=13, tip=0.40):
    """A whip of blades: links along a curve, a hooked tip."""
    p = spline(points, links * 2)
    for i in range(links):
        t = i / (links - 1)
        a, b = p[i * 2], p[i * 2 + 2]
        r = r0 + (r1 - r0) * t
        dx, dz = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dz) or 1
        tube([(a[0], 0, a[1], r * 0.45), (a[0] + dx * 0.4, 0, a[1] + dz * 0.4, r), (b[0], 0, b[1], r * 0.35)], "main", 0.9, n=12)
        if i % 2 == 0 and i:
            for s in (1, -1):
                dke_barb(a[0] + dx * 0.3, a[1] + dz * 0.3, (-dz * s * 0.9 + dx * 0.7) / l * r * 3.0, (dx * s * 0.9 + dz * 0.7) / l * r * 3.0, r * 0.6)
    a, b = p[-3], p[-1]
    l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
    dke_edge([(b[0], 0, b[1], r1 * 1.4), (b[0] + (b[0] - a[0]) / l * tip * 0.5, 0, b[1] + (b[1] - a[1]) / l * tip * 0.5, r1 * 2.4), (b[0] + (b[0] - a[0]) / l * tip, 0, b[1] + (b[1] - a[1]) / l * tip, 0.004)], "trim", 0.6)


def dke_hilt(x, z, k=1.0):
    """A whip's grip, pointing left."""
    tube([(x + 0.62 * k, 0, z - 0.06, 0.10 * k), (x + 0.30 * k, 0, z - 0.03, 0.12 * k), (x, 0, z, 0.13 * k)], "dark", 1, ribs=5, rib=0.25)
    blob(x + 0.68 * k, 0, z - 0.07, 0.15 * k, 0.13 * k, 0.15 * k, "trim")
    for s in (1, -1):
        dke_barb(x + 0.02, z, -0.22 * k, 0.40 * s * k, 0.13 * k, "trim", -0.05, 0.12 * s)


def dke_agoniser():
    """A lash that burns the nerves: one curl, its tip alight."""
    dke_hilt(1.20, -0.30)
    dke_lash([(1.15, -0.28), (0.55, -0.10), (0.10, 0.42), (-0.45, 0.62), (-0.80, 0.20), (-0.60, -0.36), (-1.00, -0.62), (-1.50, -0.30)], 0.16, 0.08, 15, 0.42)
    for x, z, dx, dz in ((-1.62, -0.20, -0.30, 0.30), (-1.62, -0.24, -0.32, -0.14), (-1.55, -0.12, 0.02, 0.44)):
        tube([(x, -0.2, z, 0.08), (x + dx * 0.5, -0.2, z + dz * 0.6, 0.06), (x + dx, -0.2, z + dz, 0.004)], "glow", 1)
    blob(1.30, -0.16, -0.30, 0.11, 0.08, 0.09, "glow")


def dke_whip():
    """The beastmaster's whip: long, coiled twice."""
    dke_hilt(1.25, -0.42)
    pts = [(1.20, -0.42), (0.70, -0.20), (0.62, 0.35), (0.18, 0.62), (-0.18, 0.25), (0.05, -0.25), (-0.35, -0.60), (-0.85, -0.25), (-0.75, 0.30), (-1.15, 0.62), (-1.75, 0.42)]
    tube([(x, 0.08 * (-1) ** i, z, 0.15 - 0.009 * i) for i, (x, z) in enumerate(pts)] + [(-1.98, 0, 0.18, 0.004)], "dark", 1, n=160, ribs=40, rib=0.35)
    for x, z, dx, dz in ((-1.70, 0.44, -0.24, -0.34), (-1.62, 0.48, -0.30, 0.12), (-1.55, 0.50, -0.14, -0.40)):
        dke_barb(x, z, dx, dz, 0.09)


def dke_impaler():
    """A double spear, one point ahead, one behind."""
    tube([(1.30, 0, 0, 0.075), (-1.0, 0, 0, 0.075)], "dark", 1, ribs=18, rib=0.18, n=100)
    dke_edge([(-0.72, -0.02, 0, 0.12), (-1.02, -0.02, 0, 0.27), (-1.40, -0.02, 0, 0.19), (-1.98, -0.02, 0, 0.004)], "trim", 0.4)
    dke_edge([(0.95, -0.02, 0, 0.10), (1.22, -0.02, 0, 0.20), (1.52, -0.02, 0, 0.14), (1.95, -0.02, 0, 0.004)], "trim", 0.4)
    for s in (1, -1):
        dke_edge([(-0.62, -0.02, 0.05 * s, 0.13), (-0.84, -0.02, 0.36 * s, 0.13), (-1.24, -0.02, 0.52 * s, 0.004)], "main", 0.5)
        dke_edge([(0.88, -0.02, 0.05 * s, 0.10), (1.02, -0.02, 0.28 * s, 0.10), (1.34, -0.02, 0.38 * s, 0.004)], "main", 0.5)
    for x in (-0.60, 0.88):
        blob(x, -0.08, 0, 0.15, 0.13, 0.17, "main")
    blob(-0.60, -0.20, 0, 0.08, 0.05, 0.09, "glow")


def dke_hellglaive():
    """A blade as long as its bearer at both ends of a grip."""
    tube([(0.55, 0, -0.02, 0.10), (-0.45, 0, -0.02, 0.10)], "dark", 1, ribs=9, rib=0.22, n=60)
    dke_edge([(-0.36, -0.02, -0.02, 0.16), (-0.78, -0.02, 0.14, 0.32), (-1.40, -0.02, 0.10, 0.27), (-1.96, -0.02, -0.40, 0.004)], "trim", 0.35)
    dke_edge([(0.46, -0.02, -0.02, 0.16), (0.88, -0.02, -0.18, 0.32), (1.45, -0.02, -0.14, 0.26), (1.96, -0.02, 0.36, 0.004)], "trim", 0.35)
    for s in (-1, 1):
        dke_edge([(0.50 * s, -0.10, 0.0, 0.17), (0.92 * s, -0.12, -0.36 * -s * -1, 0.10), (1.35 * s, -0.10, -0.30 * s * 1.6, 0.004)], "main", 0.6)
        blob(0.48 * s, -0.08, -0.02, 0.17, 0.15, 0.20, "main")
        dke_barb(0.52 * s, 0.12 * s, 0.22 * s, 0.44 * s, 0.12)
    blob(0, -0.12, -0.02, 0.10, 0.06, 0.08, "glow")


def dke_splinter_pods():
    """Two pods side by side, a blade between them."""
    for z in (0.40, -0.40):
        tube([(1.30, 0, z, 0.12), (0.90, 0, z, 0.30), (0.10, 0, z, 0.31), (-0.40, 0, z, 0.20)], "main", 0.9)
        for dz in (0.11, -0.11):
            tube([(-0.25, -0.05, z + dz, 0.11), (-1.35, -0.05, z + dz, 0.085)], "main", 1, ribs=7, rib=0.22, n=60)
        tube([(0.85, -0.28, z, 0.03), (0.45, -0.32, z, 0.10), (0.05, -0.28, z, 0.03)], "glow", 1)
        s = 1 if z > 0 else -1
        dke_edge([(0.85, 0, z + 0.18 * s, 0.14), (1.30, 0, z + 0.42 * s, 0.14), (1.85, 0, z + 0.44 * s, 0.004)], "main", 0.5)
    dke_edge([(1.60, -0.04, 0, 0.10), (0.60, -0.04, 0, 0.17), (-0.90, -0.04, 0, 0.15), (-1.95, -0.04, 0, 0.004)], "trim", 0.5)


def dke_flails():
    """Two razorflails, crossed."""
    def one():
        dke_hilt(0.52, -0.62, 0.62)
        dke_lash([(0.50, -0.62), (0.20, -0.40), (0.02, 0.0), (-0.30, 0.30), (-0.52, 0.72)], 0.15, 0.10, 8, 0.34)
    placed(one, 0, 0, 1.0, 0, 0.2)
    placed(one, 0, 0, 1.0, 0, -0.2, True)


def dke_wing_bird(k=1.0):
    """A razorwing: beak first, two fans of narrow blades."""
    tube([(0.62, 0, 0.30, 0.02), (0.28, -0.05, 0.08, 0.15), (-0.10, -0.08, -0.10, 0.17), (-0.32, -0.10, -0.22, 0.13), (-0.66, -0.10, -0.54, 0.004)], "dark", 0.9)
    for i in range(5):
        a = math.radians(98 - 15 * i)
        l = 1.05 - 0.09 * i
        for flip in (0, 1):  # above and below the body, mirrored along its own line
            c, s = math.cos(a), math.sin(a)
            if flip:
                b = math.radians(62) - a
                c, s = math.cos(b), math.sin(b)
            x, z = 0.02 + 0.05 * i, -0.04 + 0.04 * i
            dke_edge([(x, 0.03 * i, z, 0.07), (x + 0.55 * l * c, 0.03 * i - 0.05, z + 0.55 * l * s, 0.095), (x + l * c, 0.03 * i, z + l * s, 0.004)], "trim" if i % 2 == 0 else "main", 0.4)
    blob(-0.28, -0.22, -0.13, 0.05, 0.03, 0.05, "glow")


def dke_razorwings():
    """A flock of three, diving."""
    placed(dke_wing_bird, -0.18, -0.16, 0.92, 0, -0.4)
    placed(dke_wing_bird, 0.52, 0.58, 0.46, 10, 0.4)
    placed(dke_wing_bird, -0.52, 0.66, 0.38, -6, 0.4)


# commanders' lasting bonuses


def dke_shadow_field():
    """A ball of darkness round a crowned head, its edge burning."""
    blob(0, 0.35, 0, 0.62, 0.30, 0.62, "dark")
    for i in range(9):
        a = 2 * math.pi * i / 9
        p = [(0.80 * math.cos(a + d), -0.05, 0.80 * math.sin(a + d)) for d in (0.0, 0.32, 0.66)]
        tube([p[0] + (0.02,), p[1] + (0.13,), (p[2][0] * 1.22, -0.05, p[2][2] * 1.22, 0.004)], "glow" if i % 3 == 0 else "main", 0.5, edge=0.3)
    placed(dke_leader, 0, -0.04, 0.58, 0, -0.4)


def dke_retinue():
    """Somebody else takes the blow: two helmets before a third."""
    placed(dke_leader, 0, 0.36, 0.64, 0, 0.6)
    placed(dke_helmet, -0.52, -0.44, 0.50, 0, -0.5)
    placed(dke_helmet, 0.52, -0.44, 0.50, 0, -0.5, True)


def dke_dagger():
    dke_edge([(0, 0, 0.22, 0.14), (0.05, 0, -0.10, 0.23), (0.03, 0, -0.52, 0.17), (-0.16, 0, -1.02, 0.004)], "trim", 0.4)
    for s in (1, -1):
        dke_edge([(0, -0.04, 0.24, 0.13), (0.30 * s, -0.04, 0.20, 0.12), (0.52 * s, -0.04, 0.42, 0.004)], "main", 0.6)
    tube([(0, 0, 0.26, 0.10), (0, 0, 0.72, 0.085)], "dark", 1, ribs=5, rib=0.25)
    dke_barb(0, 0.70, 0.14, 0.32, 0.13, "trim", 0, 0.2)
    blob(0, -0.14, 0.24, 0.09, 0.06, 0.09, "glow")


def dke_cruelty():
    """A stab for those who run: a dagger from above, three drops falling."""
    placed(dke_dagger, 0.10, 0.12, 0.98, -28)
    for x, z, r in ((-0.52, -0.34, 0.12), (-0.68, -0.72, 0.15), (-0.30, -0.80, 0.10)):
        tube([(x, -0.2, z + r * 2.1, 0.004), (x, -0.2, z + r * 0.7, r * 0.72), (x, -0.2, z, r), (x, -0.2, z - r * 0.9, r * 0.3)], "glow", 1)


def dke_overlord():
    """The kabal's master: a crown of blades over the helmet."""
    placed(dke_leader, 0, -0.26, 0.82, 0, 0.0)
    for a, l in ((-64, 0.72), (-34, 0.86), (34, 0.86), (64, 0.72)):
        w = math.radians(a)
        c, s = math.cos(w), math.sin(w)
        dke_edge([(0.46 * s, 0.30, -0.06 + 0.46 * c, 0.13), (0.75 * s, 0.30, -0.06 + 0.75 * c, 0.15), ((0.46 + l) * s * 0.9, 0.30, -0.06 + (0.46 + l) * c * 0.9, 0.004)], "trim", 0.4)


def dke_dancer_blade():
    dke_edge([(0.34, 0, -0.62, 0.11), (0.52, 0, -0.10, 0.20), (0.26, 0, 0.46, 0.17), (-0.34, 0, 0.88, 0.004)], "trim", 0.4)
    tube([(0.36, 0, -0.58, 0.09), (0.16, 0, -0.94, 0.08)], "dark", 1, ribs=4, rib=0.25)
    dke_barb(0.36, -0.58, 0.36, -0.08, 0.11, "main", -0.03, -0.2)


def dke_blade_dancer():
    """Two curved blades circling a light."""
    placed(dke_dancer_blade, 0.10, 0, 0.98, 0, 0.1)
    old = set(bpy.data.objects)
    placed(dke_dancer_blade, 0, 0, 0.98, 180, -0.1)
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - old:
        o.matrix_world = Matrix.Translation((-0.10, 0, 0)) @ o.matrix_world
    blob(0, -0.05, 0, 0.17, 0.15, 0.17, "glow")


def dke_khymera():
    """A khymera's head: skull face, spines along the neck, jaws open."""
    tube([(0.96, 0.10, 0.20, 0.36), (0.54, 0.05, 0.26, 0.40), (0.12, 0, 0.20, 0.36), (-0.30, -0.02, 0.14, 0.27), (-0.66, -0.02, 0.06, 0.18), (-0.84, -0.02, -0.02, 0.10)], "dark", 0.85, ribs=5, rib=0.08)
    plate([(-0.90, 0.06), (-0.62, 0.30), (-0.18, 0.50), (0.24, 0.52), (0.30, 0.20), (0.00, 0.02), (-0.40, -0.06), (-0.76, -0.10)], 0.14, "trim", -0.24, 0.08)
    tube([(0.34, 0.0, -0.10, 0.24), (0.02, 0, -0.42, 0.18), (-0.34, 0, -0.62, 0.13), (-0.66, 0, -0.62, 0.05)], "dark", 0.8)
    for x, z, l in ((-0.76, -0.04, 0.34), (-0.54, -0.04, 0.26), (-0.32, -0.02, 0.24), (-0.10, 0.0, 0.18)):
        tube([(x, -0.20, z, 0.075), (x - 0.02, -0.22, z - l, 0.004)], "trim", 1)
    for x, z, l in ((-0.56, -0.56, 0.26), (-0.36, -0.54, 0.24), (-0.16, -0.44, 0.20)):
        tube([(x, -0.14, z, 0.065), (x - 0.02, -0.16, z + l, 0.004)], "trim", 1)
    for x, z, dx, dz in ((-0.06, 0.44, 0.30, 0.52), (0.24, 0.50, 0.34, 0.52), (0.54, 0.52, 0.32, 0.44), (0.80, 0.44, 0.28, 0.32)):
        dke_edge([(x, 0, z, 0.13), (x + dx * 0.4, 0, z + dz * 0.6, 0.11), (x + dx, 0, z + dz, 0.004)], "trim", 0.6)
    blob(-0.24, -0.38, 0.22, 0.13, 0.05, 0.065, "glow", 18)


def dke_arena_beasts():
    """The beasts of the arena, harder to kill: the head in a spiked collar and plates."""
    placed(dke_khymera, -0.06, 0.04, 0.90, 0)
    for x in (0.44, 0.74):
        plate([(x - 0.18, 0.62), (x + 0.10, 0.66), (x + 0.22, 0.20), (x + 0.12, -0.36), (x - 0.12, -0.50), (x - 0.06, 0.05)], 0.12, "main", -0.42, 0.08)
        for z in (0.36, -0.06):
            tube([(x + 0.04, -0.52, z, 0.10), (x + 0.02, -0.80, z - 0.04, 0.05), (x, -1.0, z - 0.08, 0.004)], "trim", 1)


def dke_beast_charge():
    """The charge: the head low, the wind behind it."""
    placed(dke_khymera, -0.20, -0.10, 0.84, -16)
    for z, x0, x1, r in ((0.56, 0.10, 1.05, 0.06), (-0.52, 0.20, 1.05, 0.07), (-0.78, -0.20, 0.85, 0.05)):
        tube([(x0, 0.2, z, 0.004), ((x0 + x1) / 2, 0.2, z + 0.03, r), (x1, 0.2, z + 0.10, 0.004)], "glow", 1)


# stratagems


def dke_drone():
    """A shredder drone, nose down: a slim body, four long scythes hooked forward."""
    tube([(0, 0, -0.80, 0.004), (0, -0.02, -0.46, 0.13), (0, 0, 0.0, 0.21), (0, 0, 0.40, 0.17), (0, 0, 0.62, 0.05)], "main", 0.9)
    for s in (-1, 1):
        dke_edge([(0.10 * s, 0, 0.02, 0.10), (0.54 * s, 0, 0.30, 0.12), (0.86 * s, 0, 0.02, 0.10), (0.78 * s, 0, -0.62, 0.004)], "trim", 0.4)
        dke_edge([(0.10 * s, 0, 0.34, 0.08), (0.40 * s, 0, 0.72, 0.10), (0.78 * s, 0, 0.72, 0.08), (0.98 * s, 0, 0.34, 0.004)], "main", 0.5)
    tube([(0, -0.16, -0.34, 0.02), (0, -0.22, -0.12, 0.09), (0, -0.20, 0.14, 0.02)], "glow", 0.7)


def dke_drones():
    """Three of them, diving."""
    placed(dke_drone, -0.28, -0.24, 0.80, 38, -0.4)
    placed(dke_drone, 0.50, 0.12, 0.52, 38, 0.2)
    placed(dke_drone, -0.02, 0.66, 0.40, 38, 0.4)


def dke_lances():
    """Black beams from above, light where they strike."""
    for x, k in ((-0.30, 1.0), (0.36, 0.72), (-0.80, 0.55)):
        z = -0.62 + 0.18 * (1 - k)
        tube([(x + 0.62, 0.1 * k, 1.12, 0.10 * k), (x, 0, z, 0.13 * k)], "main", 1)
        for s in (-1, 1):
            tube([(x + 0.62 + 0.15 * k * s, 0.12, 1.12, 0.035 * k), (x + 0.10 * k * s, 0.02, z + 0.05, 0.045 * k)], "glow", 1)
        for a in (0, 38, 72, 108, 142, 180):
            w = math.radians(a)
            l = (0.44 if a in (0, 180) else 0.36) * k
            tube([(x, -0.1, z, 0.12 * k), (x + l * 0.5 * math.cos(w), -0.1, z + l * 0.5 * math.sin(w), 0.07 * k), (x + l * math.cos(w), -0.1, z + l * math.sin(w), 0.004)], "glow", 1)
        blob(x, -0.12, z, 0.18 * k, 0.15 * k, 0.13 * k, "glow")
    for i in range(9):
        x = -0.95 + 0.235 * i
        blob(x, 0.05, -0.86 - 0.05 * (i % 2), 0.17, 0.12, 0.16, "dark", 17 * i, 0.3, i)


def dke_soul(k=1.0):
    """A soul: a drawn-out skull, screaming, its tail torn to strips."""
    tube([(0, 0, 0.66, 0.16), (0, -0.02, 0.44, 0.31), (0, -0.04, 0.18, 0.31), (0, -0.04, -0.06, 0.22), (0, -0.04, -0.36, 0.17), (0, -0.02, -0.52, 0.09)], "glow", 0.8)
    for s, l in ((-1, 0.62), (0, 0.42), (1, 0.50)):
        tube([(0.10 * s, 0.05, -0.40, 0.10), (0.24 * s + 0.05, 0.05, -0.62, 0.08), (0.18 * s - 0.05, 0.05, -0.48 - l, 0.004)], "glow", 0.7)
        if s:
            tube([(0.26 * s, 0.05, 0.40, 0.14), (0.46 * s, 0.05, 0.20, 0.09), (0.44 * s, 0.05, -0.20, 0.004)], "glow", 0.6)
            blob(0.135 * s, -0.27, 0.27, 0.12, 0.05, 0.085, "dark", 28 * s)
    blob(0, -0.24, -0.16, 0.095, 0.06, 0.22, "dark")


def dke_souls():
    """A soul cage, full, and what rises from it."""
    tube([(0, 0, -1.0, 0.60), (0, 0, -0.80, 0.42), (0, 0, -0.72, 0.44)], "main", 1)
    blob(0, 0.05, -0.38, 0.34, 0.30, 0.42, "glow")
    for a in (-0.95, -0.32, 0.32, 0.95):
        tube([(0.40 * math.sin(a), -0.38 * math.cos(a), -0.76, 0.05), (0.42 * math.sin(a), -0.40 * math.cos(a), -0.36, 0.045), (0.24 * math.sin(a), -0.22 * math.cos(a), 0.06, 0.04)], "main", 1)
    for s in (-1, 1):
        dke_edge([(0.40 * s, 0, -0.84, 0.14), (0.74 * s, 0, -0.52, 0.16), (0.70 * s, 0, 0.04, 0.12), (0.46 * s, 0, 0.44, 0.004)], "trim", 0.5)
    placed(dke_soul, 0.0, 0.66, 0.42, 0, -0.3)
    placed(dke_soul, -0.60, 0.72, 0.30, -14, 0.2)
    placed(dke_soul, 0.62, 0.76, 0.30, 14, 0.2)


def dke_splinters():
    """A flight of poisoned splinters coming down."""
    c, s = math.cos(math.radians(52)), math.sin(math.radians(52))
    for x, z, k in ((-0.50, -0.56, 1.0), (0.10, -0.44, 0.88), (-0.48, 0.10, 0.80), (0.60, -0.16, 0.72), (0.12, 0.34, 0.66), (0.66, 0.50, 0.52)):
        dke_edge([(x - 0.24 * c * k, -0.1, z - 0.24 * s * k, 0.004), (x + 0.06 * c * k, -0.1, z + 0.06 * s * k, 0.12 * k), (x + 0.42 * c * k, -0.1, z + 0.42 * s * k, 0.06 * k)], "trim", 0.6)
        tube([(x + 0.34 * c * k, 0, z + 0.34 * s * k, 0.055 * k), (x + 0.75 * c * k, 0, z + 0.75 * s * k, 0.05 * k), (x + 1.15 * c * k, 0, z + 1.15 * s * k, 0.004)], "glow", 1)


def dke_reaver():
    """A jetbike, nose on: the prow, two blade vanes, the rider behind."""
    tube([(0, -0.8, -0.62, 0.02), (0, -0.5, -0.40, 0.16), (0, -0.1, -0.16, 0.30), (0, 0.4, 0.0, 0.34)], "main", 1)
    plate([(0, -0.86), (0.22, -0.36), (0.26, 0.02), (0, 0.16), (-0.26, 0.02), (-0.22, -0.36)], 0.24, "main", -0.45, 0.08)
    for s in (-1, 1):
        dke_edge([(0.14 * s, 0.1, -0.14, 0.17), (0.60 * s, 0.05, -0.04, 0.19), (0.92 * s, 0.0, -0.32, 0.13), (1.02 * s, 0, -0.80, 0.004)], "trim", 0.45)
        dke_edge([(0.22 * s, 0.1, -0.02, 0.11), (0.62 * s, 0.1, 0.24, 0.12), (0.98 * s, 0.1, 0.30, 0.004)], "main", 0.6)
        tube([(0.16 * s, 0.0, 0.10, 0.12), (0.34 * s, 0.0, 0.34, 0.15), (0.20 * s, 0.05, 0.50, 0.13)], "main", 0.9)
        blob(0.13 * s, -0.66, -0.22, 0.055, 0.05, 0.11, "glow", 16 * s)
    placed(dke_leader, 0, 0.64, 0.36, 0, -0.1)


# abilities


def dke_soul_trap():
    """A soul caught in a hooked prism."""
    placed(dke_soul, 0.0, 0.06, 0.62, 0, 0)
    corners = [(0.0, 0.92), (-0.86, -0.62), (0.86, -0.62)]
    for i in range(3):
        a, b = corners[i], corners[(i + 1) % 3]
        tube([(a[0], -0.1, a[1], 0.10), ((a[0] + b[0]) / 2, -0.1, (a[1] + b[1]) / 2, 0.085), (b[0], -0.1, b[1], 0.10)], "main", 0.9)
    for (x, z), (dx, dz) in zip(corners, ((0.0, 0.26), (-0.24, -0.20), (0.24, -0.20))):
        blob(x, -0.12, z, 0.15, 0.13, 0.15, "main")
        dke_barb(x, z, dx * 1.3, dz * 1.3, 0.12)
    for x, z, dx, dz in ((-0.50, 0.12, 0.26, -0.10), (0.50, 0.12, -0.26, -0.10), (0.0, -0.66, 0.0, 0.26)):
        dke_barb(x, z, dx, dz, 0.10, "trim", -0.2)


def dke_crucible():
    """A hooked cup, souls screaming out of it."""
    tube([(0, 0, -0.98, 0.34), (0, 0, -0.84, 0.13), (0, 0, -0.66, 0.16), (0, 0, -0.44, 0.44), (0, 0, -0.16, 0.54)], "main", 0.9)
    tube([(0, 0, -0.20, 0.52), (0, 0, -0.12, 0.60), (0, 0, -0.04, 0.54)], "trim", 0.9)
    for s in (-1, 1):
        dke_edge([(0.46 * s, 0, -0.40, 0.12), (0.82 * s, 0, -0.30, 0.13), (0.86 * s, 0, 0.08, 0.004)], "trim", 0.5)
    placed(dke_soul, 0.0, 0.44, 0.66, 0, -0.1)
    placed(dke_soul, -0.56, 0.34, 0.42, -26, 0.2)
    placed(dke_soul, 0.56, 0.34, 0.42, 26, 0.2)


def dke_shardnet():
    """A net of wire with a blade at every knot of its rim."""
    n = 8
    rim = [(0.70 * math.cos(2 * math.pi * (i + 0.5) / n), 0.70 * math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    for k, r in ((1.0, 0.055), (0.62, 0.045), (0.28, 0.04)):
        for i in range(n):
            (x0, z0), (x1, z1) = rim[i], rim[(i + 1) % n]
            tube([(x0 * k, -0.05, z0 * k, r), ((x0 + x1) * 0.46 * k, -0.05, (z0 + z1) * 0.46 * k, r), (x1 * k, -0.05, z1 * k, r)], "glow", 1)
    for x, z in rim:
        tube([(0, 0, 0, 0.035), (x, 0, z, 0.05)], "main", 1)
        dke_edge([(x * 0.92, -0.1, z * 0.92, 0.10), (x * 1.18 - z * 0.08, -0.1, z * 1.18 + x * 0.08, 0.11), (x * 1.46, -0.1, z * 1.46, 0.004)], "trim", 0.5)
    blob(0, -0.1, 0, 0.12, 0.10, 0.12, "trim")
