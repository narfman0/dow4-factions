# Sisters of Battle (pack sob): read by scene.py, uses its parts (tube, blob, plate, placed) and the blocks of subjects_csm.py and
# subjects_gua.py (csm_slab, csm_box, csm_ring, gua_flame). Black plate with gold edges, white cloth, the lily, candles and wings.


def sob_lily(x=0.0, z=0.0, k=1.0, mat="trim", y=0.0):
    """A heraldic lily, about 2 k high."""
    at = lambda u, v, r, d=0.0: (x + u * k, y + d * k, z + v * k, r * k)
    tube([at(0, -0.30, 0.07), at(0, 0.10, 0.21), at(0, 0.48, 0.17), at(0, 1.0, 0.01)], mat, 0.6, edge=0.4)
    for s in (1, -1):
        tube([at(0.07 * s, -0.24, 0.07), at(0.26 * s, 0.14, 0.13), at(0.55 * s, 0.46, 0.14), at(0.84 * s, 0.24, 0.12), at(0.72 * s, -0.02, 0.05)], mat, 0.6)
        tube([at(0.05 * s, -0.36, 0.06), at(0.18 * s, -0.66, 0.09), at(0.42 * s, -0.78, 0.02)], mat, 0.6)
    tube([at(0, -0.34, 0.06), at(0, -0.62, 0.11), at(0, -0.98, 0.01)], mat, 0.6)
    tube([at(-0.38, -0.29, 0.07, -0.08), at(0.38, -0.29, 0.07, -0.08)], mat, 1, n=8)


def sob_halo(x=0.0, z=0.0, r=0.8, y=0.4, rays=12, mat="trim"):
    """A ring with rays, behind a head."""
    n = 36
    tube([(x + r * math.cos(2 * math.pi * i / n), y, z + r * math.sin(2 * math.pi * i / n), 0.055 * r / 0.8) for i in range(n + 1)], mat, 1, n=108)
    for i in range(rays):
        a = 2 * math.pi * (i + 0.5) / rays
        l = 1.34 if i % 2 else 1.20
        tube([(x + r * math.cos(a), y, z + r * math.sin(a), 0.06 * r / 0.8), (x + r * l * math.cos(a), y, z + r * l * math.sin(a), 0.004)], mat, 1, n=8)


def sob_wing(s=1, x=0.0, z=0.0, k=1.0, y=0.2, mat="bone", lift=0.0):
    """A feathered wing to one side: three rows, the longest at the top."""
    for row, (n, l0, l1, r, d) in enumerate(((7, 1.02, 0.46, 0.085, 0.0), (6, 0.66, 0.34, 0.080, -0.07), (4, 0.38, 0.24, 0.075, -0.13))):
        for i in range(n):
            t = i / (n - 1)
            a = math.radians(62 - 118 * t + lift)
            bx, bz = 0.10 + 0.34 * (1 - t), 0.30 * (1 - t) - 0.16 * t
            l = l0 + (l1 - l0) * t
            c, q = math.cos(a), math.sin(a)
            p = [(x + s * k * (bx + c * l * u), y + d, z + k * (bz + q * l * u - 0.10 * l * u * u), k * w) for u, w in ((0.0, r * 0.7), (0.45, r), (0.85, r * 0.8), (1.0, 0.004))]
            tube(p, mat, 0.45, n=16)
    tube([(x + s * k * 0.02, y - 0.16, z - 0.22 * k, 0.07 * k), (x + s * k * 0.20, y - 0.18, z + 0.10 * k, 0.11 * k), (x + s * k * 0.46, y - 0.12, z + 0.36 * k, 0.07 * k)], mat, 0.8)


def sob_helmet():
    """A Sister's closed helm from the front: a gold ridge, one slit to see through, breathing holes, a white veil over it."""
    blob(0, 0.24, 0.24, 0.68, 0.40, 0.68, "bone")
    for s in (1, -1):
        tube([(0.40 * s, 0.10, 0.62, 0.16), (0.66 * s, 0.02, 0.24, 0.20), (0.74 * s, 0.0, -0.30, 0.22), (0.86 * s, 0.02, -0.84, 0.24)], "bone", 0.8)
        tube([(0.60 * s, -0.16, 0.30, 0.03), (0.66 * s, -0.20, -0.30, 0.03), (0.76 * s, -0.20, -0.84, 0.03)], "dark", 1, n=12)
    csm_slab([(-0.44, 0.10), (-0.40, 0.52), (-0.20, 0.72), (0.0, 0.78), (0.20, 0.72), (0.40, 0.52), (0.44, 0.10)], 0.62, "main", -0.06, 0.10)
    csm_slab([(-0.46, -0.02), (0.46, -0.02), (0.44, -0.44), (0.24, -0.74), (0.0, -0.86), (-0.24, -0.74), (-0.44, -0.44)], 0.66, "main", -0.08, 0.09)
    csm_box(-0.41, -0.06, 0.41, 0.16, 0.40, "glow", -0.08, 0.02)
    for z in (0.17, -0.06):
        csm_box(-0.47, z - 0.045, 0.47, z + 0.045, 0.74, "trim", -0.08, 0.03)
    csm_slab([(-0.06, 0.82), (0.06, 0.82), (0.075, 0.0), (0.05, -0.90), (-0.05, -0.90), (-0.075, 0.0)], 0.84, "trim", -0.08, 0.03)
    for s in (1, -1):
        for x, z in ((0.17, -0.24), (0.31, -0.24), (0.17, -0.38), (0.31, -0.38), (0.17, -0.52)):
            blob(x * s, -0.41, z, 0.042, 0.04, 0.042, "dark")


def sob_strip(x, z, l=0.6, w=0.10, y=-0.36, turn=0.0, k=1.0):
    """A strip of prayers under a wax seal."""
    def one():
        csm_slab([(-w, 0), (w, 0), (w * 1.05, -l * 0.55), (w * 0.9, -l), (0.0, -l * 0.90), (-w * 1.0, -l * 1.02), (-w * 0.95, -l * 0.5)], 0.035, "bone", 0, 0.012)
        for i in range(4):
            csm_box(-w * 0.62, -l * (0.30 + 0.16 * i) - 0.012, w * 0.62, -l * (0.30 + 0.16 * i) + 0.012, 0.05, "dark", -0.012, 0.004)
        blob(0, -0.05, 0, w * 1.15, 0.05, w * 1.1, "trim")
    placed(one, x, z, k, turn, y)


def sob_candle(x, z, h=0.5, r=0.09, y=0.0):
    tube([(x, y, z, r), (x, y, z + h, r), (x, y, z + h + 0.02, r * 0.8)], "bone", 1, n=14)
    tube([(x + r * 0.7, y - r * 0.6, z + h, r * 0.35), (x + r * 0.75, y - r * 0.7, z + h * 0.55, r * 0.3)], "bone", 1, n=6)
    tube([(x, y, z + h + 0.03, r * 0.3), (x, y, z + h + r * 1.6, r * 0.75), (x + r * 0.2, y, z + h + r * 4.0, 0.004)], "glow", 1, n=14)


def sob_fire(x, z=0.0, k=1.0, spread=0.36):
    """Fire out of a nozzle, to the left."""
    for z1, l, r in ((0.0, 1.16, 0.24), (1.0, 0.86, 0.16), (-1.0, 0.86, 0.16), (0.45, 1.02, 0.15), (-0.5, 0.98, 0.14)):
        q = z1 * spread
        tube([(x, 0.02, z + q * 0.2 * k, 0.08 * k), (x - 0.34 * l * k, 0.02, z + q * 0.7 * k, r * k), (x - 0.70 * l * k, 0.02, z + q * k, r * 0.72 * k), (x - l * k, 0.02, z + (q * 1.3 + 0.07) * k, 0.004)], "glow", 0.8)


# guns: the muzzle is on the left, wide = -2..2


def sob_body(x0=-0.10, x1=1.25, z0=-0.30, z1=0.34, lily=True, grip=True):
    """What their guns share: a black receiver, gold frame, a lily on it."""
    csm_slab([(x0, z0), (x1 - 0.18, z0), (x1, z0 + 0.16), (x1, z1 - 0.10), (x1 - 0.12, z1), (x0 + 0.10, z1), (x0, z1 - 0.10)], 0.50)
    csm_box(x0 + 0.04, z1 - 0.08, x1 - 0.12, z1 + 0.03, 0.56, "trim", 0, 0.03)
    csm_box(x0 + 0.04, z0 - 0.03, x1 - 0.22, z0 + 0.07, 0.56, "trim", 0, 0.03)
    if grip:
        tube([(x1 - 0.42, 0, z0, 0.14), (x1 - 0.32, 0, z0 - 0.28, 0.13), (x1 - 0.20, 0, z0 - 0.54, 0.12)], "dark", 0.9, ribs=4, rib=0.18)
    if lily:
        sob_lily((x0 + x1) / 2, (z0 + z1) / 2 + 0.01, 0.42 * (z1 - z0), "trim", -0.29)


def sob_bolter_gun(drum):
    sob_body(-0.40, 1.15, -0.28, 0.40)
    csm_slab([(1.12, -0.10), (1.12, 0.30), (1.78, 0.24), (1.86, -0.38), (1.66, -0.42)], 0.32, "main")
    csm_slab([(1.74, 0.26), (1.90, 0.22), (1.94, -0.42), (1.80, -0.44)], 0.38, "trim", 0, 0.03)
    csm_box(-1.00, -0.14, -0.36, 0.32, 0.40)
    if drum:
        tube([(-1.00, 0, 0.10, 0.20), (-1.30, 0, 0.10, 0.20)], "dark", 1, n=6)
        for x in (-1.10, -1.26):
            csm_ring(x, 0.24, 0.05, "trim", 0.10)
        tube([(-1.32, 0, 0.10, 0.23), (-1.70, 0, 0.10, 0.23)], "main", 1, n=6)
        csm_ring(-1.66, 0.26, 0.05, "trim", 0.10)
        blob(-1.72, 0, 0.10, 0.04, 0.16, 0.16, "dark")
        tube([(0.10, -0.32, -0.50, 0.40), (0.10, 0.18, -0.50, 0.40)], "main", 1, n=8, ring=36)
        tube([(0.10, -0.34, -0.50, 0.30), (0.10, -0.38, -0.50, 0.30)], "trim", 1, n=6, ring=36)
        sob_lily(0.10, -0.49, 0.22, "dark", -0.40)
    else:
        tube([(-1.00, 0, 0.10, 0.12), (-1.62, 0, 0.10, 0.11)], "main", 1, n=6)
        csm_ring(-1.30, 0.15, 0.05, "trim", 0.10)
        tube([(-1.62, 0, 0.10, 0.17), (-1.90, 0, 0.10, 0.17)], "main", 1, n=6)
        csm_ring(-1.86, 0.20, 0.04, "trim", 0.10)
        csm_slab([(-0.05, -0.28), (0.28, -0.28), (0.20, -0.92), (-0.16, -0.88)], 0.30)
        csm_slab([(-0.19, -0.82), (0.23, -0.86), (0.21, -0.98), (-0.21, -0.94)], 0.36, "trim", 0, 0.025)
        for x in (0.00, 0.62):
            csm_box(x - 0.05, 0.40, x + 0.05, 0.60, 0.14, "trim", 0, 0.02)
        tube([(1.00, 0, 0.70, 0.13), (0.84, 0, 0.70, 0.16), (-0.06, 0, 0.70, 0.14), (-0.20, 0, 0.70, 0.21), (-0.40, 0, 0.70, 0.21)], "main", 1, n=30)
        csm_ring(-0.34, 0.24, 0.04, "trim", 0.70)
        blob(-0.41, 0, 0.70, 0.04, 0.15, 0.15, "glow")


def sob_bolter():
    """Fast bolters: a big drum, a wide muzzle."""
    sob_bolter_gun(True)


def sob_bolter_scope():
    """Bolters for the aimed shot: long barrel, scope."""
    sob_bolter_gun(False)


def sob_launcher():
    """A grenade launcher under a short bolter, a grenade beside it."""
    def gun():
        sob_body(-0.30, 1.05, -0.24, 0.40, True)
        tube([(-0.30, 0, 0.22, 0.13), (-0.95, 0, 0.22, 0.12)], "main", 1, n=6)
        csm_ring(-0.88, 0.17, 0.05, "trim", 0.22)
        tube([(0.55, 0, -0.26, 0.21), (-0.90, 0, -0.26, 0.21)], "main", 1, n=6)
        tube([(-0.88, 0, -0.26, 0.27), (-1.16, 0, -0.26, 0.27)], "main", 1, n=6)
        for x in (-0.94, -1.12):
            csm_ring(x, 0.30, 0.04, "trim", -0.26)
        blob(-1.17, 0, -0.26, 0.04, 0.20, 0.20, "glow")
    placed(gun, 0.10, 0.18, 0.80, 28)

    def shell():
        tube([(0, 0, -0.46, 0.20), (0, 0, 0.02, 0.20)], "trim", 1, n=6)
        tube([(0, 0, 0.0, 0.22), (0, 0, 0.22, 0.21), (0, 0, 0.46, 0.05)], "main", 1, n=16)
        csm_ring_z(0.02, 0.24)
    placed(shell, -0.40, -0.52, 0.86, 18, -0.5)


def sob_heavy_bolter():
    """The blessed heavy bolter: long ribbed barrel, belt, strips of prayers."""
    sob_body(0.10, 1.55, -0.36, 0.46, True)
    csm_box(-0.55, -0.24, 0.14, 0.34, 0.44)
    tube([(-0.55, 0, 0.06, 0.18), (-1.50, 0, 0.06, 0.17)], "dark", 1, n=6)
    for i in range(4):
        csm_ring(-0.68 - 0.22 * i, 0.24, 0.05, "main", 0.06)
    tube([(-1.46, 0, 0.06, 0.27), (-1.90, 0, 0.06, 0.27)], "main", 1, n=6)
    for x in (-1.52, -1.84):
        csm_ring(x, 0.30, 0.045, "trim", 0.06)
    blob(-1.91, 0, 0.06, 0.04, 0.18, 0.18, "dark")
    csm_box(-0.52, -0.98, 0.16, -0.44, 0.46)
    csm_box(-0.56, -0.52, 0.20, -0.42, 0.52, "trim", 0, 0.025)
    for i in range(5):
        tube([(-0.40 + 0.11 * i, -0.30, -0.40, 0.045), (-0.40 + 0.11 * i, -0.30, -0.20, 0.045), (-0.40 + 0.11 * i, -0.30, -0.12, 0.006)], "trim", 1, n=10)
    sob_strip(0.42, 0.30, 0.86, 0.12, -0.44, 6)
    sob_strip(-0.36, 0.20, 0.72, 0.10, -0.40, -7)
    sob_strip(1.24, 0.26, 0.66, 0.10, -0.42, -4)


def sob_bow(x, z, k=1.0, y=-0.1):
    """The limbs of a crossbow, across the muzzle, its string and a stake laid on it."""
    for s in (1, -1):
        tube([(x, y, z + 0.06 * s * k, 0.09 * k), (x - 0.10 * k, y, z + 0.40 * s * k, 0.075 * k), (x + 0.12 * k, y, z + 0.74 * s * k, 0.035 * k)], "trim", 0.9)
        tube([(x + 0.12 * k, y, z + 0.72 * s * k, 0.018), (x + 0.62 * k, y, z, 0.018)], "bone", 1, n=6)
    tube([(x + 0.60 * k, y - 0.06, z, 0.05 * k), (x - 0.40 * k, y - 0.06, z, 0.05 * k), (x - 0.72 * k, y - 0.06, z, 0.004)], "glow", 1, n=20)


def sob_condemnor():
    """The Condemnor: a boltgun under a crossbow with a silver stake."""
    def gun():
        sob_body(-0.35, 1.00, -0.30, 0.30)
        tube([(-0.35, 0, 0.0, 0.14), (-0.92, 0, 0.0, 0.13)], "main", 1, n=6)
        csm_ring(-0.86, 0.18, 0.05, "trim")
        csm_slab([(-0.05, -0.30), (0.24, -0.30), (0.18, -0.78), (-0.12, -0.74)], 0.28)
        sob_bow(-0.45, 0.48, 1.0, -0.12)
    placed(gun, 0.08, -0.02, 0.86, 26)


def sob_multimelta():
    """A multi-melta: two short fat barrels with cooling fins, heat in their mouths."""
    sob_body(0.20, 1.55, -0.44, 0.46, True)
    for z in (0.24, -0.22):
        tube([(0.24, 0, z, 0.19), (-1.30, 0, z, 0.18)], "main", 1, n=6)
        for i in range(5):
            csm_ring(-0.10 - 0.20 * i, 0.235, 0.035, "dark", z)
        tube([(-1.24, 0, z, 0.24), (-1.60, 0, z, 0.24)], "main", 1, n=6)
        for x in (-1.28, -1.56):
            csm_ring(x, 0.265, 0.04, "trim", z)
        blob(-1.62, 0, z, 0.10, 0.18, 0.18, "glow")
        tube([(-1.62, 0, z, 0.15), (-1.80, 0, z, 0.10), (-1.99, 0, z, 0.004)], "glow", 1, n=12)
    tube([(0.60, 0.02, 0.46, 0.14), (1.30, 0.02, 0.46, 0.14)], "dark", 1, n=6)
    for x in (0.66, 1.24):
        csm_ring(x, 0.18, 0.04, "trim", 0.46)


def sob_melta_jet():
    """A melta cannon on an engine's arm: one long white-hot jet."""
    csm_box(0.70, -0.48, 1.70, 0.48, 0.60)
    csm_box(0.62, -0.56, 0.78, 0.56, 0.66, "trim", 0, 0.03)
    sob_lily(1.24, 0.02, 0.36, "trim", -0.34)
    for s in (1, -1):
        tube([(1.60, 0.1, 0.40 * s, 0.08), (1.10, -0.1, 0.72 * s, 0.08), (0.40, 0, 0.44 * s, 0.08), (0.10, 0, 0.26 * s, 0.07)], "dark", 1, ribs=12, rib=0.2)
    tube([(0.70, 0, 0, 0.30), (0.10, 0, 0, 0.28), (-0.10, 0, 0, 0.36), (-0.46, 0, 0, 0.36), (-0.52, 0, 0, 0.26)], "main", 1, n=30)
    for x in (0.50, 0.28, -0.14, -0.42):
        csm_ring(x, 0.38 if x < 0 else 0.33, 0.05, "trim")
    tube([(-0.46, 0, 0, 0.22), (-0.90, 0, 0, 0.26), (-1.40, 0, 0, 0.16), (-1.98, 0, 0, 0.004)], "glow", 1)
    for s in (1, -1):
        tube([(-0.52, 0, 0.12 * s, 0.07), (-0.86, 0, 0.36 * s, 0.10), (-1.30, 0, 0.42 * s, 0.004)], "glow", 1)


def sob_nozzle(x, z=0.0, k=1.0):
    tube([(x + 0.66 * k, 0, z, 0.17 * k), (x + 0.14 * k, 0, z, 0.16 * k), (x + 0.08 * k, 0, z, 0.25 * k), (x - 0.10 * k, 0, z, 0.27 * k)], "main", 1, n=30)
    for q, r in ((0.0, 0.29), (0.34, 0.20), (0.54, 0.20)):
        csm_ring(x + q * k, r * k, 0.045 * k, "trim", z)


def sob_heavy_flamers():
    """Heavy flamers on a turret: two nozzles, fire."""
    csm_slab([(0.50, -0.66), (1.50, -0.66), (1.72, -0.30), (1.72, 0.34), (1.50, 0.66), (0.50, 0.66)], 0.60)
    csm_box(0.42, -0.72, 0.58, 0.72, 0.66, "trim", 0, 0.03)
    sob_lily(1.10, 0.02, 0.46, "trim", -0.34)
    for z in (0.40, -0.40):
        sob_nozzle(-0.24, z, 1.05)
        sob_fire(-0.36, z, 1.30, 0.26)


def sob_inferno_cannon():
    """The heavy inferno cannon: one great nozzle, a fuel drum, a wall of fire."""
    csm_box(0.50, -0.40, 1.40, 0.44, 0.60)
    csm_box(0.42, -0.48, 0.58, 0.52, 0.66, "trim", 0, 0.03)
    tube([(1.36, -0.05, 0.02, 0.60), (1.80, -0.05, 0.02, 0.58)], "main", 1, n=8, ring=32)
    for x in (1.40, 1.76):
        csm_ring(x, 0.62, 0.05, "trim", 0.02)
    sob_lily(0.94, 0.03, 0.32, "trim", -0.34)
    sob_nozzle(-0.10, 0.02, 1.65)
    sob_fire(-0.26, 0.02, 1.50, 0.44)


def sob_organ():
    """The Exorcist: organ pipes, missiles leave two of them."""
    csm_slab([(-1.50, -0.98), (1.50, -0.98), (1.36, -0.62), (-1.36, -0.62)], 0.80)
    csm_box(-1.44, -0.70, 1.44, -0.58, 0.86, "trim", 0, 0.03)
    for i in range(9):
        x = -1.20 + 0.30 * i
        h = 0.86 - 0.66 * math.sin(math.pi * i / 8) ** 0.8 if i not in (2, 6) else 0.10
        tube([(x, 0, -0.60, 0.05), (x, 0, -0.46, 0.13), (x, 0, h * 0.72, 0.13)], "trim", 1, n=20)
        csm_box(x - 0.07, -0.36, x + 0.07, -0.22, 0.20, "dark", -0.08, 0.03)
        blob(x, 0, h * 0.72, 0.10, 0.10, 0.03, "dark")
    for x in (-0.60, 0.60):
        tube([(x, -0.10, 0.36, 0.09), (x, -0.10, 0.70, 0.10), (x, -0.10, 0.84, 0.08), (x, -0.10, 0.99, 0.004)], "main", 1, n=24)
        tube([(x, -0.10, 0.38, 0.08), (x, -0.10, 0.20, 0.13), (x, -0.10, 0.02, 0.004)], "glow", 1, n=12)
    sob_lily(0, -0.20, 0.44, "trim", -0.35)


def sob_cage(inside):
    """The Incarcerator's cage, something burns in it."""
    for z in (0.78, -0.78):
        csm_slab([(-1.30, z - 0.12), (1.30, z - 0.12), (1.40, z), (1.30, z + 0.12), (-1.30, z + 0.12), (-1.40, z)], 0.80)
        csm_box(-1.32, z - 0.05, 1.32, z + 0.05, 0.90, "trim", 0, 0.02)
    for i in range(6):
        x = -1.16 + 0.464 * i
        tube([(x, -0.42, -0.74, 0.06), (x, -0.46, 0.0, 0.055), (x, -0.42, 0.74, 0.06)], "trim", 1, n=12)
        blob(x, -0.46, 0.0, 0.09, 0.09, 0.09, "trim")
    csm_box(-1.22, -0.05, 1.22, 0.05, 0.10, "main", -0.40, 0.02)
    inside()
    for s in (1, -1):
        sob_strip(1.02 * s, 0.70, 0.62, 0.10, -0.56, 5 * s)


def sob_cage_plasma():
    def ball():
        blob(0, 0.10, 0.0, 0.62, 0.34, 0.50, "glow", 0, 0.1)
        for s in (1, -1):
            tube([(0.40 * s, 0.10, 0.10, 0.20), (0.80 * s, 0.10, 0.30, 0.12), (1.16 * s, 0.10, 0.20, 0.004)], "glow", 1)
            tube([(0.40 * s, 0.10, -0.10, 0.20), (0.78 * s, 0.10, -0.34, 0.12), (1.12 * s, 0.10, -0.30, 0.004)], "glow", 1)
            blob(0.20 * s, -0.24, 0.08, 0.10, 0.05, 0.06, "dark", -18 * s)
    sob_cage(ball)


def sob_cage_lightning():
    def bolts():
        for s in (1, -1):
            csm_bolt([(0.06 * s, 0.60), (0.34 * s, 0.22), (0.10 * s, 0.10), (0.62 * s, -0.24), (0.44 * s, -0.34), (0.90 * s, -0.66)], 0.13, 0.0)
            csm_bolt([(0.34 * s, 0.22), (0.76 * s, 0.34), (0.70 * s, 0.14), (1.14 * s, 0.20)], 0.09, 0.0)
        csm_bolt([(0.06, 0.60), (-0.06, 0.12), (0.10, -0.06), (0.0, -0.66)], 0.12, 0.0)
    sob_cage(bolts)


# blades and wargear


def sob_hilt(x, z=0.0, k=1.0):
    """A sword's grip that goes right from x, wings as guard, a lily as pommel."""
    tube([(x, 0, z, 0.085 * k), (x + 0.58 * k, 0, z, 0.08 * k)], "dark", 1, ribs=7, rib=0.22)
    for s in (1, -1):
        for q, l in ((0.0, 0.56), (0.10, 0.44), (0.19, 0.32)):
            tube([(x + q * k, -0.02 - q * 0.2, z + 0.02 * s, 0.08 * k), (x + (q - 0.04) * k, -0.02 - q * 0.2, z + 0.30 * l / 0.5 * s * k, 0.075 * k), (x + (q - 0.20) * k, -0.02 - q * 0.2, z + l * s * k, 0.004)], "trim", 0.7)
    blob(x + 0.02 * k, -0.08, z, 0.13 * k, 0.12 * k, 0.13 * k, "trim")
    blob(x + 0.02 * k, -0.18, z, 0.07 * k, 0.05 * k, 0.07 * k, "glow")
    blob(x + 0.66 * k, 0, z, 0.12 * k, 0.12 * k, 0.12 * k, "trim")


def sob_great_sword():
    sob_hilt(1.02)
    csm_slab([(1.02, 0.20), (0.70, 0.17), (-1.30, 0.23), (-1.94, 0.0), (-1.30, -0.23), (0.70, -0.17), (1.02, -0.20)], 0.13, "bone", 0, 0.05)
    csm_slab([(0.92, 0.06), (-1.10, 0.05), (-1.24, 0.0), (-1.10, -0.05), (0.92, -0.06)], 0.17, "trim", 0, 0.015)


def sob_angel_sword():
    """The angel sword: long and pale, a gold fuller."""
    sob_great_sword()
    for x in (0.50, 0.0, -0.50, -1.0):
        blob(x, -0.10, 0, 0.055, 0.03, 0.055, "glow")


def sob_angel_sword_fire():
    """The same, burning."""
    sob_great_sword()
    for i in range(9):
        x = 0.70 - 0.30 * i
        for s in (1, -1):
            h = (0.42 if (i + (s > 0)) % 2 else 0.62) * (1 - 0.03 * i)
            tube([(x, 0.05, 0.10 * s, 0.10), (x - 0.02, 0.05, 0.26 * s, 0.12), (x + 0.12, 0.05, (0.18 + h * 0.6) * s, 0.06), (x + 0.26, 0.05, (0.22 + h) * s, 0.004)], "glow", 0.7)


def sob_blade():
    """The Palatine's blade: slim, engraved."""
    sob_hilt(0.96, 0, 1.1)
    csm_slab([(0.96, 0.15), (-1.40, 0.15), (-1.92, -0.10), (-1.44, -0.16), (0.96, -0.15)], 0.12, "main", 0, 0.045)
    tube([(0.86, -0.08, 0.0, 0.035), (-1.50, -0.07, -0.03, 0.02)], "glow", 0.8, n=20)
    sob_lily(0.52, 0.0, 0.13, "trim", -0.09)
    sob_strip(1.36, -0.06, 0.70, 0.09, -0.22, 12)


def sob_chain(x0, x1, w=0.24, n=8):
    """A chainsword's blade from x0 to the left, teeth on both edges."""
    csm_slab([(x0, w), (x1 + 0.16, w), (x1, w * 0.4), (x1, -w * 0.4), (x1 + 0.16, -w), (x0, -w)], 0.22, "main")
    csm_slab([(x0 - 0.08, w * 0.42), (x1 + 0.22, w * 0.42), (x1 + 0.22, -w * 0.42), (x0 - 0.08, -w * 0.42)], 0.28, "trim", 0, 0.025)
    for i in range(n):
        x = x0 - 0.10 + (x1 + 0.24 - x0) * i / (n - 1)
        for s in (1, -1):
            csm_slab([(x + 0.09, w * 0.92 * s), (x - 0.10, (w + 0.15) * s), (x - 0.07, w * 0.92 * s)], 0.09, "bone", 0, 0.012)


def sob_chainsword():
    """A blessed chainsword."""
    sob_chain(0.50, -1.92, 0.27, 11)
    csm_slab([(0.46, -0.36), (1.06, -0.30), (1.12, 0.12), (1.00, 0.38), (0.46, 0.40)], 0.42)
    csm_box(0.42, -0.42, 0.56, 0.46, 0.48, "trim", 0, 0.03)
    sob_lily(0.80, 0.02, 0.24, "trim", -0.24)
    tube([(1.06, 0, -0.04, 0.10), (1.62, 0, -0.10, 0.09)], "dark", 1, ribs=6, rib=0.22)
    tube([(1.06, -0.04, -0.24, 0.05), (1.34, -0.04, -0.42, 0.055), (1.68, -0.04, -0.30, 0.055), (1.70, -0.04, -0.10, 0.05)], "trim", 1)
    sob_strip(-0.10, 0.06, 0.72, 0.10, -0.22, 8)


def sob_pistol(kind="bolt"):
    """A pistol, the muzzle up left: bolt, bow (a crossbow over it), plasma, inferno or flame."""
    def gun():
        csm_slab([(-0.50, -0.10), (0.66, -0.10), (0.80, 0.10), (0.66, 0.42), (-0.50, 0.42)], 0.42)
        csm_box(-0.47, 0.33, 0.62, 0.46, 0.48, "trim", 0, 0.03)
        csm_slab([(0.32, -0.08), (0.70, -0.08), (0.90, -0.78), (0.54, -0.82)], 0.32, "dark")
        csm_slab([(0.51, -0.76), (0.94, -0.72), (0.93, -0.90), (0.50, -0.92)], 0.38, "trim", 0, 0.03)
        if kind in ("bolt", "bow"):
            csm_slab([(-0.10, -0.08), (0.20, -0.08), (0.12, -0.58), (-0.20, -0.54)], 0.28)
            tube([(-0.50, 0, 0.17, 0.17), (-0.98, 0, 0.17, 0.16)], "main", 1, n=6)
            tube([(-0.96, 0, 0.17, 0.22), (-1.20, 0, 0.17, 0.22)], "main", 1, n=6)
            csm_ring(-1.02, 0.25, 0.04, "trim", 0.17)
            blob(-1.21, 0, 0.17, 0.04, 0.14, 0.14, "dark")
            sob_lily(0.10, 0.16, 0.20, "trim", -0.24)
            if kind == "bow":
                sob_bow(-0.66, 0.62, 0.92, -0.14)
        elif kind == "plasma":
            tube([(-0.50, 0, 0.16, 0.18), (-1.10, 0, 0.16, 0.16)], "dark", 1, n=6)
            for x in (-0.60, -0.82, -1.04):
                csm_ring(x, 0.26, 0.055, "trim", 0.16)
                csm_ring(x - 0.11, 0.21, 0.035, "glow", 0.16)
            blob(-1.26, 0, 0.16, 0.20, 0.18, 0.18, "glow")
            blob(-0.02, -0.23, 0.14, 0.30, 0.07, 0.12, "glow")
        else:
            wide = kind == "flame"
            tube([(-0.50, 0, 0.18, 0.18), (-0.80, 0, 0.18, 0.17)], "main", 1, n=6)
            for i in range(3):
                csm_ring(-0.54 - 0.12 * i, 0.215, 0.03, "trim", 0.18)
            tube([(-0.80, 0, 0.18, 0.22), (-1.02, 0, 0.18, 0.24)], "main", 1, n=6)
            sob_fire(-0.96, 0.18, 0.72 if wide else 0.62, 0.42 if wide else 0.08)
            blob(0.0, 0, -0.28, 0.28, 0.20, 0.18, "main")
            csm_ring(0.0, 0.20, 0.04, "trim", -0.28)
            sob_lily(0.10, 0.16, 0.20, "trim", -0.24)
    placed(gun, 0.12, 0.08, 0.84, 22)


def sob_pistol_bolt():
    sob_pistol("bolt")


def sob_pistol_bow():
    sob_pistol("bow")


def sob_pistol_plasma():
    sob_pistol("plasma")


def sob_pistol_inferno():
    sob_pistol("inferno")


def sob_pistol_flame():
    sob_pistol("flame")


def sob_sgt_chainsword():
    """The Superior's chainsword and inferno pistol."""
    placed(sob_chainsword, 0.20, 0.10, 0.60, 58, 0.4)
    placed(sob_pistol_inferno, -0.24, -0.36, 0.66, 0, -0.5)


def sob_sgt_sword():
    """The Superior's power sword and hand flamer."""
    placed(sob_blade, 0.20, 0.10, 0.62, 58, 0.4)
    placed(sob_pistol_flame, -0.24, -0.36, 0.66, 0, -0.5)


def sob_whip(points, tip):
    tube([(x, y, z, r) for x, y, z, r in points], "dark", 1, n=110, ribs=30, rib=0.35)
    p = spline(points, 24)
    for i in range(2, 24, 2):
        (x0, _, z0, _), (x, y, z, r) = p[i - 1], p[i]
        l = math.hypot(x - x0, z - z0) or 1
        s = 1 if i % 4 else -1
        nx, nz = -(z - z0) / l * s, (x - x0) / l * s
        tube([(x, y - 0.03, z, 0.045), (x + nx * 0.15, y - 0.05, z + nz * 0.15, 0.004)], "trim" if tip == "trim" else "glow", 1, n=6)


def sob_whips(tip="trim"):
    """The Mistress' two whips."""
    for s, y in ((1, 0.1), (-1, -0.2)):
        sob_whip([(0.42 * s, y, -0.62, 0.075), (0.72 * s, y, -0.10, 0.07), (0.30 * s, y, 0.40, 0.062), (-0.34 * s, y, 0.26, 0.055), (-0.30 * s, y, -0.18, 0.05), (-0.80 * s, y, 0.10, 0.042), (-0.92 * s, y, 0.80, 0.02)], tip)
        tube([(0.24 * s, y - 0.05, -0.99, 0.10), (0.42 * s, y - 0.05, -0.62, 0.09)], "main", 1, n=16)
        blob(0.42 * s, y - 0.05, -0.62, 0.13, 0.12, 0.10, "trim")
        blob(0.24 * s, y - 0.05, -0.98, 0.12, 0.12, 0.10, "trim")


def sob_whips_fire():
    """The same whips, burning along their length."""
    sob_whips("glow")
    for x, z, k in ((-0.72, 0.00, 0.44), (-0.36, 0.36, 0.40), (0.0, 0.44, 0.46), (0.36, 0.36, 0.40), (0.72, 0.00, 0.44)):
        gua_flame(x, z, k, 0.25)


def sob_saw():
    """An engine's circular saw on its arm."""
    csm_slab([(0.30, -0.24), (1.80, -0.40), (1.92, 0.0), (1.80, 0.40), (0.30, 0.24)], 0.44, "main", 0.12)
    for x in (0.80, 1.60):
        csm_box(x - 0.07, -0.42, x + 0.07, 0.42, 0.52, "trim", 0.10, 0.03)
    n, pts = 18, []
    for i in range(n):
        a = 2 * math.pi * i / n
        pts += [(-0.72 + 0.86 * math.cos(a), 0.86 * math.sin(a)), (-0.72 + 1.02 * math.cos(a + 0.05), 1.02 * math.sin(a + 0.05))]
    csm_slab(pts, 0.10, "bone", -0.18, 0.02)
    tube([(-0.72, -0.30, 0, 0.56), (-0.72, -0.24, 0, 0.60)], "main", 1, n=4, ring=40)
    tube([(-0.72, -0.40, 0, 0.26), (-0.72, -0.28, 0, 0.30)], "trim", 1, n=4, ring=36)
    blob(-0.72, -0.42, 0, 0.13, 0.08, 0.13, "glow")
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.3
        blob(-0.72 + 0.44 * math.cos(a), -0.33, 0.44 * math.sin(a), 0.045, 0.04, 0.045, "trim")
    tube([(0.60, -0.20, 0.10, 0.07), (0.20, -0.34, 0.30, 0.07), (-0.40, -0.34, 0.10, 0.06)], "dark", 1, ribs=8, rib=0.2)


def sob_mace():
    """The Confessor's mace: a flanged head, a book of prayers chained to it."""
    def one():
        tube([(0, 0, -1.10, 0.07), (0, 0, 0.20, 0.07)], "dark", 1, n=24)
        for z in (-1.08, -0.62, -0.10):
            csm_ring_z(z, 0.105, 0.045, "trim")
        for i in range(5):
            x = -0.42 + 0.21 * i
            y = -0.34 * math.cos(math.radians(-80 + 40 * i))
            csm_slab([(x * 0.35, 0.16), (x, 0.34), (x * 1.18, 0.62), (x, 0.90), (x * 0.35, 1.06)] if abs(x) > 0.01 else [(-0.05, 0.16), (-0.07, 0.62), (-0.05, 1.06), (0.05, 1.06), (0.07, 0.62), (0.05, 0.16)], 0.10, "main", y, 0.03)
        blob(0, 0, 0.62, 0.24, 0.24, 0.40, "trim")
        blob(0, 0, 1.12, 0.11, 0.11, 0.13, "trim")
        blob(0, -0.40, 0.62, 0.075, 0.05, 0.11, "glow")
    placed(one, 0.08, -0.06, 0.92, -34)
    sob_strip(0.16, 0.10, 0.72, 0.11, -0.60, -6)


def sob_lance():
    """The Saint's lance, a pennon and wings under its head."""
    def one():
        tube([(0, 0, -1.40, 0.055), (0, 0, 0.42, 0.055)], "dark", 1, n=24)
        csm_slab([(-0.05, 0.40), (-0.19, 0.62), (-0.10, 1.00), (0.0, 1.42), (0.10, 1.00), (0.19, 0.62), (0.05, 0.40)], 0.10, "bone", 0, 0.035)
        tube([(0, -0.07, 0.46, 0.035), (0, -0.07, 1.20, 0.012)], "glow", 1, n=14)
        for s in (1, -1):
            sob_wing(s, 0.0, 0.32, 0.42, 0.0, "trim", 6)
        blob(0, -0.12, 0.34, 0.11, 0.09, 0.11, "trim")
        for z in (-1.36, -0.60, 0.16):
            csm_ring_z(z, 0.09, 0.045, "trim")
    placed(one, 0.02, -0.04, 0.80, -34)


# points and buildings


def sob_post():
    """A taken point: a shrine, a lily over candles."""
    csm_slab([(-0.72, -1.0), (0.72, -1.0), (0.58, -0.70), (-0.58, -0.70)], 0.80)
    csm_box(-0.62, -0.76, 0.62, -0.66, 0.86, "trim", 0, 0.03)
    csm_slab([(-0.36, -0.70), (0.36, -0.70), (0.36, 0.30), (0.0, 0.66), (-0.36, 0.30)], 0.44)
    csm_slab([(-0.22, -0.56), (0.22, -0.56), (0.22, 0.22), (0.0, 0.44), (-0.22, 0.22)], 0.10, "glow", -0.22, 0.02)
    for s in (1, -1):
        tube([(0.36 * s, -0.10, -0.68, 0.06), (0.36 * s, -0.10, 0.30, 0.06)], "trim", 1, n=6)
        csm_slab([(0.36 * s, 0.24), (0.44 * s, 0.34), (0.0, 0.80), (0.0, 0.66)], 0.52, "trim", 0, 0.03)
        sob_candle(0.52 * s, -0.68, 0.36, 0.075, -0.20)
    sob_lily(0, -0.14, 0.30, "main", -0.32)
    sob_lily(0, 0.94, 0.26, "trim", 0.0)


def sob_generator():
    """A tapped power point: plasma behind church windows."""
    csm_slab([(-0.78, -1.0), (0.78, -1.0), (0.66, -0.66), (-0.66, -0.66)], 0.90)
    csm_box(-0.72, -0.72, 0.72, -0.60, 0.96, "trim", 0, 0.03)
    csm_box(-0.60, -0.66, 0.60, 0.56, 0.50, "main", 0.20)
    for x in (-0.36, 0.0, 0.36):
        csm_slab([(x - 0.12, -0.54), (x + 0.12, -0.54), (x + 0.12, 0.22), (x, 0.42), (x - 0.12, 0.22)], 0.16, "glow", -0.10, 0.03)
    for x in (-0.56, -0.18, 0.18, 0.56):
        tube([(x, -0.16, -0.62, 0.055), (x, -0.16, 0.50, 0.055)], "trim", 1, n=6)
        tube([(x, -0.05, 0.60, 0.075), (x, -0.05, 0.74, 0.06), (x, -0.05, 0.99, 0.004)], "main", 1, n=10)
    csm_box(-0.68, 0.50, 0.68, 0.64, 0.70, "trim", 0.10, 0.03)


def sob_expand():
    """A building gets larger: a church front with two towers, light in the door."""
    csm_box(-1.0, -1.0, 1.0, -0.86, 0.80, "trim", 0, 0.03)
    csm_slab([(-0.42, -0.88), (0.42, -0.88), (0.42, 0.14), (0.0, 0.58), (-0.42, 0.14)], 0.56)
    csm_slab([(-0.22, -0.88), (0.22, -0.88), (0.22, -0.36), (0.0, -0.10), (-0.22, -0.36)], 0.10, "glow", -0.30, 0.02)
    tube([(0.17 * math.cos(2 * math.pi * i / 20), -0.32, 0.14 + 0.17 * math.sin(2 * math.pi * i / 20), 0.035) for i in range(21)], "trim", 1, n=60)
    blob(0, -0.28, 0.14, 0.14, 0.04, 0.14, "glow")
    for s in (1, -1):
        csm_slab([(0.46 * s, -0.88), (0.92 * s, -0.88), (0.88 * s, 0.30), (0.50 * s, 0.30)], 0.62)
        csm_box(0.44 if s > 0 else -0.94, 0.24, 0.94 if s > 0 else -0.44, 0.36, 0.70, "trim", 0, 0.03)
        csm_slab([(0.48 * s, 0.36), (0.90 * s, 0.36), (0.69 * s, 0.99)], 0.46, "main", 0, 0.03)
        csm_slab([(0.60 * s, -0.46), (0.78 * s, -0.46), (0.78 * s, 0.0), (0.69 * s, 0.14), (0.60 * s, 0.0)], 0.08, "glow", -0.32, 0.02)
        csm_slab([(0.44 * s, 0.10), (0.46 * s, 0.22), (0.0, 0.70), (0.0, 0.56)], 0.62, "trim", 0, 0.03)
    sob_lily(0, 0.84, 0.20)


# commanders' lasting bonuses


def sob_retinue():
    """Three of them: the Canoness and her squad."""
    placed(sob_helmet, -0.52, 0.24, 0.62, 0, 0.6)
    placed(sob_helmet, 0.52, 0.24, 0.62, 0, 0.6)
    placed(sob_helmet, 0, -0.20, 0.90, 0, -0.4)


def sob_shell():
    tube([(0, 0, -0.74, 0.26), (0, 0, -0.08, 0.26)], "trim", 1, n=8, ring=28)
    tube([(0, 0, -0.80, 0.30), (0, 0, -0.70, 0.30)], "trim", 1, n=6, ring=28)
    tube([(0, 0, -0.08, 0.24), (0, 0, 0.20, 0.23), (0, 0, 0.52, 0.15), (0, 0, 0.78, 0.004)], "main", 1, n=30, ring=28)
    csm_ring_z(0.02, 0.27)
    sob_lily(0, -0.40, 0.20, "main", -0.27)


def sob_honed():
    """The condemning shot, honed: a blessed shell in a ray of light."""
    placed(sob_shell, 0.0, -0.08, 1.10, -34, -0.2)
    for i in range(10):
        a = 2 * math.pi * (i + 0.5) / 10
        l = 0.98 if i % 2 else 0.80
        tube([(0.44 * math.cos(a), 0.4, 0.44 * math.sin(a), 0.09), (l * math.cos(a), 0.4, l * math.sin(a), 0.004)], "glow", 0.6, n=8)


def sob_war_of_faith():
    """A war of faith: a banner with the lily over a burning horizon."""
    tube([(-0.62, 0, -1.0, 0.055), (-0.62, 0, 0.92, 0.055)], "dark", 1)
    tube([(-0.62, 0, 0.90, 0.11), (-0.62, 0, 1.08, 0.004)], "trim", 1, n=8)
    csm_slab([(-0.58, 0.82), (0.10, 0.72), (0.86, 0.84), (0.66, 0.28), (0.90, -0.30), (0.12, -0.20), (-0.58, -0.28)], 0.07, "bone", -0.05, 0.03)
    tube([(-0.60, -0.06, 0.80, 0.045), (0.10, -0.06, 0.71, 0.045), (0.84, -0.06, 0.82, 0.045)], "trim", 1)
    tube([(-0.60, -0.06, -0.26, 0.045), (0.12, -0.06, -0.19, 0.045), (0.86, -0.06, -0.29, 0.045)], "trim", 1)
    sob_lily(0.10, 0.28, 0.40, "main", -0.14)
    for x, k in ((-0.24, 0.50), (0.22, 0.62), (0.66, 0.46)):
        gua_flame(x, -0.98, k, -0.2)


def sob_judgement():
    """Marked for judgement: a scale before a burning ring."""
    tube([(0.92 * math.cos(2 * math.pi * i / 36), 0.4, 0.92 * math.sin(2 * math.pi * i / 36), 0.05) for i in range(37)], "glow", 1, n=108)
    tube([(0, 0, -0.76, 0.06), (0, 0, 0.56, 0.05)], "trim", 1, n=10)
    csm_slab([(-0.36, -0.86), (0.36, -0.86), (0.22, -0.70), (-0.22, -0.70)], 0.40, "trim")
    tube([(-0.62, 0, 0.36, 0.045), (0.0, 0, 0.48, 0.065), (0.62, 0, 0.60, 0.045)], "trim", 1)
    sob_lily(0, 0.68, 0.20)
    for x, z in ((-0.60, 0.36), (0.60, 0.60)):
        for s in (1, -1):
            tube([(x, -0.02, z, 0.018), (x + 0.24 * s, -0.02, z - 0.56, 0.018)], "trim", 1, n=6)
        tube([(x, -0.02, z - 0.80, 0.05), (x, -0.02, z - 0.70, 0.20), (x, -0.02, z - 0.56, 0.29)], "main", 1, n=14)
        sob_ring_at(x, z - 0.56, 0.29)
    gua_flame(-0.60, -0.16, 0.30, -0.1)


def sob_ring_at(x, z, r, mat="trim", w=0.035):
    tube([(x, -0.02, z - w, r), (x, -0.02, z + w, r)], mat, 1, n=6, ring=28)


def sob_vigilance():
    """Sees further: a lantern held up in the dark."""
    tube([(0.13 * math.cos(2 * math.pi * i / 16), 0, 0.88 + 0.13 * math.sin(2 * math.pi * i / 16), 0.035) for i in range(17)], "trim", 1, n=48)
    csm_slab([(-0.12, 0.74), (0.12, 0.74), (0.46, 0.44), (-0.46, 0.44)], 0.60, "main")
    csm_box(-0.50, 0.36, 0.50, 0.46, 0.70, "trim", 0, 0.03)
    csm_box(-0.50, -0.72, 0.50, -0.58, 0.70, "trim", 0, 0.03)
    csm_slab([(-0.42, -0.72), (0.42, -0.72), (0.26, -0.92), (-0.26, -0.92)], 0.50)
    for x in (-0.42, 0.42):
        tube([(x, -0.24, -0.60, 0.05), (x, -0.24, 0.40, 0.05)], "trim", 1, n=6)
    tube([(0, 0, -0.60, 0.13), (0, 0, -0.30, 0.13)], "bone", 1, n=6)
    tube([(0, 0, -0.30, 0.09), (0, 0, -0.08, 0.20), (0, 0, 0.12, 0.12), (0, 0, 0.36, 0.004)], "glow", 1)
    for s in (1, -1):
        for a, l in ((28, 0.44), (0, 0.52), (-28, 0.44)):
            w = math.radians(a)
            tube([(0.56 * s, 0.1, -0.10 + 0.36 * math.sin(w), 0.06), ((0.56 + l * math.cos(w)) * s, 0.1, -0.10 + (0.36 + l) * math.sin(w), 0.004)], "glow", 1, n=6)


def sob_book(k=1.0, y=0.0):
    """An open book of prayers, from the front."""
    for s in (1, -1):
        csm_slab([(0.0, -0.46), (0.86 * s, -0.34), (0.86 * s, 0.42), (0.0, 0.30)], 0.10, "main", 0.10, 0.03)
        csm_slab([(0.02 * s, -0.38), (0.78 * s, -0.27), (0.78 * s, 0.40), (0.02 * s, 0.30)], 0.14, "bone", 0, 0.05)
        for i in range(5):
            z = 0.22 - 0.115 * i
            tube([(0.14 * s, -0.09, z, 0.016), (0.68 * s, -0.09, z + 0.085, 0.016)], "dark", 1, n=6)
    tube([(0, -0.05, -0.44, 0.05), (0, -0.05, 0.32, 0.05)], "trim", 1, n=6)


def sob_castigation():
    """The Litany of Castigation: a book, a scourge over it."""
    placed(sob_book, 0, -0.42, 1.06, 0, 0.3)
    tube([(0.70, -0.4, 0.94, 0.08), (0.30, -0.4, 0.52, 0.075)], "dark", 1, ribs=6, rib=0.25)
    blob(0.28, -0.4, 0.50, 0.12, 0.11, 0.12, "trim")
    for x, z, m in ((-0.82, 0.34, 0.30), (-0.62, -0.10, 0.06), (-0.16, -0.40, -0.10)):
        sob_whip([(0.26, -0.45, 0.48, 0.05), ((0.26 + x) / 2 - 0.02, -0.5, (0.48 + z) / 2 + m, 0.045), (x, -0.5, z, 0.035)], "trim")
        blob(x, -0.5, z, 0.085, 0.08, 0.085, "glow")


def sob_zeal():
    """The Litany of Zeal: a book whose pages burn."""
    placed(sob_book, 0, -0.46, 1.10, 0, 0.0)
    gua_flame(0, -0.34, 1.20, -0.22)


def sob_martyrdom():
    """The Litany of Martyrdom: a heart in flames, a sword through it."""
    for s in (1, -1):
        tube([(0.0, 0, -0.66, 0.02), (0.22 * s, -0.02, -0.34, 0.26), (0.36 * s, -0.04, 0.08, 0.33), (0.14 * s, -0.02, 0.30, 0.18)], "main", 0.8)
    gua_flame(0, 0.24, 0.66, 0.05)

    def sword():
        csm_slab([(-0.09, 0.30), (0.09, 0.30), (0.08, -0.90), (0.0, -1.14), (-0.08, -0.90)], 0.10, "bone", 0, 0.035)
        csm_box(-0.30, 0.28, 0.30, 0.38, 0.16, "trim", 0, 0.03)
        tube([(0, 0, 0.36, 0.06), (0, 0, 0.72, 0.055)], "dark", 1, ribs=5, rib=0.2)
        blob(0, 0, 0.78, 0.09, 0.09, 0.09, "trim")
    placed(sword, 0.10, 0.12, 0.94, 48, -0.44)
    tube([(-0.12, -0.40, -0.14, 0.05), (-0.10, -0.42, -0.34, 0.07), (-0.10, -0.42, -0.50, 0.004)], "glow", 1, n=8)


def sob_spirit():
    """The Spirit of the Martyr: a skull with a halo, candles burnt low."""
    sob_halo(0, 0.24, 0.66, 0.4)
    csm_skull(0, 0.20, 0.52, 0.0, "glow")
    for x, h in ((-0.62, 0.34), (-0.34, 0.18), (0.36, 0.24), (0.64, 0.12)):
        sob_candle(x, -0.98, h, 0.095, -0.4)


def sob_fear():
    """The Fear of Judgement: a severe face under a hood, light behind it."""
    sob_halo(0, 0.20, 0.72, 0.6, 16, "glow")
    placed(csm_hood, 0, -0.10, 1.0, 0, 0.0)


def sob_breast(y=0.0):
    """A breastplate from the front."""
    for s in (1, -1):
        plate([(0.0, 0.50), (0.34 * s, 0.62), (0.64 * s, 0.40), (0.60 * s, -0.10), (0.42 * s, -0.56), (0.0, -0.78)][::s], 0.26, "main", y, 0.09)
        tube([(0.04 * s, y - 0.10, 0.52, 0.05), (0.34 * s, y - 0.12, 0.64, 0.055), (0.66 * s, y - 0.05, 0.42, 0.05)], "trim", 1)
        plate([(0.56 * s, 0.62), (0.98 * s, 0.50), (1.04 * s, 0.10), (0.80 * s, -0.08), (0.58 * s, 0.14)][::s], 0.24, "main", y + 0.05, 0.08)
        tube([(0.58 * s, y - 0.10, 0.12, 0.045), (0.80 * s, y - 0.10, -0.09, 0.045), (1.04 * s, y, 0.10, 0.045)], "trim", 1)
    csm_slab([(-0.44, -0.62), (0.44, -0.62), (0.38, -0.82), (0.0, -0.98), (-0.38, -0.82)], 0.36, "trim", y, 0.04)


def sob_armour_martyrs():
    """The Armour of Martyrs: a breastplate, a burning heart on it."""
    sob_breast()
    for s in (1, -1):
        tube([(0.0, -0.32, -0.36, 0.02), (0.12 * s, -0.36, -0.14, 0.13), (0.15 * s, -0.36, 0.06, 0.13), (0.03 * s, -0.36, 0.10, 0.06)], "glow", 0.7)
    gua_flame(0, 0.12, 0.40, -0.34)


def sob_blessed_plate():
    """Blessed plate: the same with a lily, prayers sealed on it."""
    sob_halo(0, 0.36, 0.74, 0.6)
    sob_breast()
    sob_lily(0, 0.02, 0.40, "trim", -0.34)
    sob_strip(0.42, 0.06, 0.72, 0.10, -0.42, -6)
    sob_strip(-0.42, 0.06, 0.62, 0.10, -0.42, 7)


def sob_wrath():
    """Righteous wrath: a mailed fist round a burning hilt."""
    csm_slab([(-0.34, -0.98), (0.34, -0.98), (0.40, -0.46), (-0.40, -0.46)], 0.50)
    csm_box(-0.46, -0.56, 0.46, -0.42, 0.58, "trim", 0, 0.04)
    for x in (-0.33, -0.11, 0.11, 0.33):
        tube([(x, -0.12, -0.36, 0.13), (x, -0.32, -0.10, 0.135), (x, -0.22, 0.12, 0.12), (x, 0.0, 0.16, 0.11)], "main", 1)
        csm_box(x - 0.09, -0.16, x + 0.09, -0.06, 0.14, "trim", -0.40, 0.03)
    tube([(0.46, -0.10, -0.36, 0.13), (0.38, -0.42, -0.22, 0.125), (0.04, -0.48, -0.18, 0.10)], "main", 1)
    gua_flame(0, 0.02, 0.96, 0.15)
    for s in (1, -1):
        gua_flame(0.46 * s, -0.10, 0.60, 0.2, 0.2 * s)


# stratagems


def sob_fighter():
    """A fighter diving, bombs falling."""
    def plane():
        tube([(0, 0, -0.95, 0.03), (0, -0.05, -0.55, 0.13), (0, -0.05, 0.05, 0.19), (0, 0, 0.62, 0.15), (0, 0, 0.78, 0.12)], "main", 0.9)
        blob(0, -0.18, -0.34, 0.08, 0.08, 0.20, "glow")
        for s in (1, -1):
            csm_slab([(0.10 * s, -0.20), (0.92 * s, 0.36), (0.92 * s, 0.58), (0.10 * s, 0.42)], 0.07, "main", 0, 0.02)
            csm_slab([(0.88 * s, 0.30), (0.98 * s, 0.34), (0.98 * s, 0.66), (0.88 * s, 0.62)], 0.12, "trim", 0, 0.02)
            csm_slab([(0.08 * s, 0.52), (0.40 * s, 0.78), (0.40 * s, 0.92), (0.08 * s, 0.78)], 0.06, "main", 0, 0.02)
            tube([(0.34 * s, -0.05, -0.16, 0.05), (0.34 * s, -0.05, 0.36, 0.08), (0.34 * s, -0.05, 0.56, 0.07)], "trim", 1, n=12)
            tube([(0.34 * s, -0.05, 0.58, 0.07), (0.34 * s, -0.05, 0.98, 0.004)], "glow", 1, n=8)
        sob_lily(0, 0.22, 0.14, "trim", -0.22)
    placed(plane, 0.16, 0.22, 0.92, 142 - 180, 0.0)
    for x, z in ((-0.74, -0.30), (-0.38, -0.62), (0.06, -0.86)):
        placed(lambda: (tube([(0, 0, -0.18, 0.02), (0, 0, -0.06, 0.08), (0, 0, 0.12, 0.07)], "dark", 1, n=12), csm_box(-0.10, 0.10, 0.10, 0.20, 0.03, "trim", 0, 0.01)), x, z, 1.0, -24, -0.3)


def sob_pillar():
    """A pillar of fire out of the clouds."""
    tube([(0, 0, 1.0, 0.16), (0, 0, 0.40, 0.20), (0, 0, -0.30, 0.24), (0, 0, -0.72, 0.40)], "glow", 1)
    for s in (1, -1):
        for x, h, r in ((0.40, 0.60, 0.17), (0.72, 0.36, 0.13)):
            tube([(x * 0.7 * s, -0.1, -0.86, 0.12), (x * s, -0.1, -0.62, r), (x * 1.05 * s, -0.1, -0.86 + h, r * 0.5), (x * 0.9 * s, -0.1, -0.80 + h * 1.5, 0.004)], "glow", 0.8)
        for x, z, r in ((0.30, 0.80, 0.24), (0.62, 0.86, 0.22), (0.90, 0.80, 0.15), (0.48, 0.64, 0.17)):
            blob(x * s, 0.10, z, r, 0.2, r * 0.62, "dark", 0, 0.25, int(x * 100))
    for z, r in ((0.34, 0.36), (-0.06, 0.44)):
        tube([(r * math.cos(2 * math.pi * i / 28), -r * 0.6 * math.sin(2 * math.pi * i / 28), z + 0.10 * math.sin(2 * math.pi * i / 28), 0.035) for i in range(29)], "trim", 1, n=84)
    for i in range(9):
        x = -0.88 + 0.22 * i
        blob(x, -0.30, -0.96, 0.15, 0.14, 0.10 + 0.04 * (i % 3), "dark", 20 * (i % 3), 0.3, i + 1)


def sob_praying():
    """Hands joined in prayer, light behind them."""
    for i in range(9):
        a = math.radians(10 + 20 * i)
        l = 1.0 if i % 2 == 0 else 0.84
        tube([(0.50 * math.cos(a), 0.5, 0.10 + 0.50 * math.sin(a), 0.06), (l * math.cos(a), 0.5, 0.10 + l * math.sin(a) * 0.9, 0.004)], "glow", 0.7, n=6)
    for s in (1, -1):
        csm_slab([(0.06 * s, -0.98), (0.62 * s, -0.98), (0.46 * s, -0.40), (0.05 * s, -0.40)], 0.46, "main", 0, 0.06)
        csm_slab([(0.03 * s, -0.48), (0.50 * s, -0.48), (0.47 * s, -0.34), (0.03 * s, -0.34)], 0.52, "trim", 0, 0.03)
        tube([(0.20 * s, 0, -0.40, 0.17), (0.17 * s, -0.02, -0.10, 0.19), (0.12 * s, -0.02, 0.16, 0.15)], "bone", 1)
        for q, h, y in ((0.0, 0.92, 0.02), (0.05, 0.84, -0.14), (0.09, 0.70, -0.27)):
            tube([((0.12 + q) * s, y, 0.06, 0.085), ((0.09 + q * 0.6) * s, y, 0.44, 0.078), (0.045 * s, y, h, 0.03)], "bone", 1)
        tube([(0.24 * s, -0.24, -0.20, 0.09), (0.15 * s, -0.36, 0.08, 0.075), (0.05 * s, -0.38, 0.32, 0.04)], "bone", 1)
    tube([(-0.20, -0.42, -0.18, 0.03), (0.0, -0.46, -0.34, 0.03), (0.20, -0.42, -0.18, 0.03)], "trim", 1)
    sob_lily(0, -0.62, 0.20, "trim", -0.42)


def sob_edict():
    """An edict, sealed, in flames."""
    csm_slab([(-0.50, 0.66), (0.52, 0.72), (0.46, 0.10), (0.54, -0.52), (-0.48, -0.58), (-0.54, 0.06)], 0.06, "bone", -0.1, 0.02)
    for z, s in ((0.70, 1), (-0.56, 1)):
        tube([(-0.66, -0.12, z - 0.03, 0.115), (0.66, -0.12, z + 0.03, 0.115)], "bone", 1, n=6)
        for x in (-0.70, 0.70):
            blob(x, -0.12, z + 0.04 * x, 0.09, 0.13, 0.13, "trim")
    for i in range(5):
        l = 0.34 if i != 4 else 0.10
        tube([(-0.34, -0.15, 0.46 - 0.15 * i, 0.022), (l, -0.15, 0.48 - 0.15 * i, 0.022)], "dark", 1, n=6)
    blob(0.24, -0.22, -0.32, 0.22, 0.07, 0.21, "main", 0, 0.12, 3)
    sob_lily(0.24, -0.31, 0.13, "trim", -0.30)
    for x, k in ((-0.80, 0.72), (-0.42, 0.58), (0.02, 0.52), (0.44, 0.60), (0.80, 0.74)):
        gua_flame(x, -0.96, k, -0.34 if abs(x) < 0.7 else 0.1)


def sob_eye():
    """Guidance: an open eye over a candle."""
    for s in (1, -1):
        tube([(-0.82, 0, 0.30, 0.02), (-0.42, -0.08, 0.30 + 0.30 * s, 0.09), (0.0, -0.10, 0.30 + 0.40 * s, 0.10), (0.42, -0.08, 0.30 + 0.30 * s, 0.09), (0.82, 0, 0.30, 0.02)], "trim", 1)
    blob(0, 0.10, 0.30, 0.64, 0.14, 0.32, "bone")
    blob(0, -0.02, 0.30, 0.27, 0.12, 0.27, "glow")
    blob(0, -0.14, 0.30, 0.11, 0.05, 0.11, "dark")
    for i in range(7):
        a = math.radians(30 + 20 * i)
        tube([(0.66 * math.cos(a), 0.2, 0.30 + 0.52 * math.sin(a), 0.05), (0.96 * math.cos(a), 0.2, 0.30 + 0.72 * math.sin(a), 0.004)], "glow", 1, n=6)
    csm_slab([(-0.34, -1.0), (0.34, -1.0), (0.24, -0.88), (-0.24, -0.88)], 0.40, "trim")
    sob_candle(0, -0.88, 0.40, 0.15, -0.1)


def sob_descent():
    """The Legatines come down: a winged great sword, point down."""
    for s in (1, -1):
        sob_wing(s, 0.02 * s, 0.32, 0.92, 0.2, "bone", 8)
    csm_slab([(-0.12, 0.34), (0.12, 0.34), (0.11, -0.66), (0.0, -1.0), (-0.11, -0.66)], 0.12, "main", -0.20, 0.045)
    tube([(0, -0.30, 0.26, 0.032), (0, -0.30, -0.70, 0.014)], "glow", 1, n=10)
    csm_slab([(-0.40, 0.42), (0.40, 0.42), (0.30, 0.30), (0.0, 0.24), (-0.30, 0.30)], 0.20, "trim", -0.20, 0.03)
    tube([(0, -0.2, 0.42, 0.065), (0, -0.2, 0.82, 0.06)], "dark", 1, ribs=6, rib=0.2)
    blob(0, -0.2, 0.90, 0.11, 0.11, 0.11, "trim")
    blob(0, -0.34, 0.34, 0.075, 0.05, 0.075, "glow")


# abilities of their own


def sob_open_hand(k=1.0):
    """A gauntleted hand held out, palm to the viewer."""
    csm_slab([(-0.30, -0.98), (0.30, -0.98), (0.36, -0.52), (-0.36, -0.52)], 0.40, "main", 0, 0.05)
    csm_box(-0.42, -0.60, 0.42, -0.46, 0.48, "trim", 0, 0.03)
    plate([(-0.32, -0.48), (0.32, -0.48), (0.40, -0.06), (0.34, 0.14), (-0.34, 0.14), (-0.40, -0.06)], 0.14, "bone", 0, 0.22)
    for x, x1, h, r in ((-0.30, -0.44, 0.58, 0.085), (-0.10, -0.14, 0.76, 0.09), (0.11, 0.15, 0.76, 0.09), (0.30, 0.44, 0.58, 0.085)):
        tube([(x, -0.02, 0.04, r * 1.1), ((x + x1) / 2, -0.06, h * 0.55, r), (x1, -0.08, h, r * 0.7)], "bone", 1)
    tube([(0.32, -0.04, -0.30, 0.12), (0.56, -0.10, -0.10, 0.10), (0.68, -0.12, 0.16, 0.07)], "bone", 1)


def sob_hand_light():
    """A hand of light."""
    sob_open_hand()
    blob(0, -0.26, -0.12, 0.20, 0.10, 0.20, "glow")
    for i in range(12):
        a = 2 * math.pi * i / 12
        l = 0.98 if i % 2 == 0 else 0.72
        tube([(0.24 * math.cos(a), 0.45, -0.02 + 0.24 * math.sin(a), 0.13), (l * math.cos(a), 0.45, -0.02 + l * math.sin(a), 0.004)], "glow", 0.6, n=8)


def sob_hand_lightning():
    """The same, lightning from its fingers."""
    placed(sob_open_hand, 0, -0.20, 0.80)
    for x0, z0, pts in ((-0.35, 0.28, [(-0.62, 0.42), (-0.52, 0.58), (-0.94, 0.80)]), (-0.11, 0.42, [(-0.26, 0.62), (-0.08, 0.70), (-0.20, 1.0)]),
                        (0.12, 0.42, [(0.28, 0.60), (0.12, 0.72), (0.30, 1.0)]), (0.35, 0.28, [(0.62, 0.40), (0.54, 0.58), (0.96, 0.78)]), (0.55, -0.06, [(0.76, 0.02), (0.74, -0.14), (1.0, -0.14)])):
        csm_bolt([(x0, z0)] + pts, 0.085, -0.30)
        blob(x0, -0.28, z0, 0.085, 0.06, 0.085, "glow")
    blob(0, -0.30, -0.30, 0.13, 0.08, 0.13, "glow")


def sob_ardent():
    """The ardent blade: a sword upright in flames."""
    csm_slab([(-0.13, -0.34), (0.13, -0.34), (0.12, 0.66), (0.0, 0.98), (-0.12, 0.66)], 0.12, "bone", -0.10, 0.045)
    csm_slab([(-0.42, -0.30), (-0.30, -0.44), (0.30, -0.44), (0.42, -0.30), (0.0, -0.34)], 0.20, "trim", -0.12, 0.03)
    tube([(0, -0.1, -0.42, 0.07), (0, -0.1, -0.84, 0.065)], "dark", 1, ribs=6, rib=0.2)
    blob(0, -0.1, -0.90, 0.11, 0.11, 0.10, "trim")
    for s in (1, -1):
        for x, z, h, r in ((0.20, -0.24, 0.90, 0.17), (0.44, -0.20, 0.66, 0.16), (0.16, 0.24, 0.62, 0.12)):
            tube([(x * 0.7 * s, 0.1, z, 0.12), (x * 1.2 * s, 0.1, z + h * 0.35, r), (x * 0.95 * s, 0.1, z + h * 0.75, r * 0.55), (x * 1.3 * s, 0.1, z + h * 1.15, 0.004)], "glow", 0.8)


def sob_figure():
    """A winged woman in armour, arms spread, from the front; small and clear."""
    tube([(0, 0, -0.96, 0.02), (0, 0, -0.60, 0.17), (0, 0, -0.20, 0.17), (0, 0, 0.06, 0.13), (0, 0, 0.32, 0.19), (0, 0, 0.44, 0.09)], "main", 0.8)
    blob(0, -0.02, 0.60, 0.13, 0.13, 0.16, "bone")
    for s in (1, -1):
        tube([(0.17 * s, -0.04, 0.36, 0.09), (0.36 * s, -0.10, 0.12, 0.07), (0.60 * s, -0.16, 0.04, 0.055)], "main", 1)
        tube([(0.06 * s, 0.02, 0.72, 0.05), (0.15 * s, 0.0, 0.58, 0.06), (0.13 * s, 0.0, 0.40, 0.03)], "trim", 1)
    tube([(-0.16, -0.12, -0.10, 0.03), (0.0, -0.16, -0.16, 0.035), (0.16, -0.12, -0.10, 0.03)], "trim", 1)


def sob_miracle():
    """The miracle: she rises again, winged, out of the light."""
    for s in (1, -1):
        sob_wing(s, 0.04 * s, 0.22, 0.90, 0.25, "bone", 14)
    placed(sob_figure, 0, 0.12, 0.92, 0, -0.1)
    tube([(0.20 * math.cos(2 * math.pi * i / 20), -0.05, 0.90 + 0.07 * math.sin(2 * math.pi * i / 20), 0.028) for i in range(21)], "glow", 1, n=60)
    for x, k in ((-0.46, 0.44), (0.0, 0.40), (0.46, 0.44)):
        gua_flame(x, -0.98, k, -0.3 if x else 0.3)


def sob_shield_shape(k=1.0, y=0.4):
    csm_slab([(-0.72 * k, 0.76 * k), (0.0, 0.88 * k), (0.72 * k, 0.76 * k), (0.70 * k, -0.10 * k), (0.42 * k, -0.62 * k), (0.0, -0.98 * k), (-0.42 * k, -0.62 * k), (-0.70 * k, -0.10 * k)], 0.16, "trim", y + 0.05, 0.05)
    csm_slab([(-0.62 * k, 0.66 * k), (0.0, 0.77 * k), (0.62 * k, 0.66 * k), (0.60 * k, -0.08 * k), (0.36 * k, -0.55 * k), (0.0, -0.86 * k), (-0.36 * k, -0.55 * k), (-0.60 * k, -0.08 * k)], 0.18, "main", y, 0.05)


def sob_protection():
    """The Saint's protection: wings folded round a helmet."""
    placed(sob_helmet, 0, 0.18, 0.66, 0, 0.0)
    sob_halo(0, 0.24, 0.62, 0.6)
    for s in (1, -1):
        for i in range(5):
            tube([((0.94 - 0.03 * i) * s, -0.10 - 0.09 * i, 0.44 - 0.16 * i, 0.09), ((0.86 - 0.11 * i) * s, -0.30 - 0.09 * i, -0.10 - 0.12 * i, 0.13), ((0.52 - 0.12 * i) * s, -0.36 - 0.09 * i, -0.52 - 0.08 * i, 0.10), ((0.12 - 0.05 * i) * s, -0.36 - 0.09 * i, -0.78 - 0.04 * i, 0.004)], "bone", 0.5)


def sob_protection_zeal():
    """The same, burning with zeal."""
    sob_protection()
    for x, z, k in ((-0.62, 0.36, 0.52), (0.0, 0.62, 0.46), (0.62, 0.36, 0.52)):
        gua_flame(x, z, k, 0.35 if x == 0 else -0.05)


def sob_guard():
    """The Palatine's guard: crossed swords behind a helmet."""
    for s in (1, -1):
        placed(lambda: (csm_slab([(-0.09, -0.40), (0.09, -0.40), (0.08, 0.98), (0.0, 1.20), (-0.08, 0.98)], 0.10, "bone", 0, 0.035), csm_box(-0.28, -0.50, 0.28, -0.40, 0.16, "trim", 0, 0.03), tube([(0, 0, -0.50, 0.06), (0, 0, -0.84, 0.055)], "dark", 1, n=8), blob(0, 0, -0.90, 0.09, 0.09, 0.09, "trim")), 0, -0.06, 0.92, 42 * s, 0.5 + 0.1 * s)
    placed(sob_helmet, 0, -0.02, 0.84, 0, -0.2)


def sob_guard_unbroken():
    """They do not break: a helmet before a shield."""
    sob_shield_shape(1.0, 0.45)
    placed(sob_helmet, 0, 0.0, 0.70, 0, -0.2)


def sob_fire_of_faith():
    """The fire of faith: a brazier."""
    gua_flame(0, 0.0, 0.92, 0.0)
    for s in (1, -1):
        gua_flame(0.36 * s, 0.0, 0.62, 0.1, 0.12 * s)
    tube([(0, -0.1, -0.44, 0.12), (0, -0.1, -0.30, 0.34), (0, -0.1, -0.06, 0.60), (0, -0.1, 0.06, 0.62)], "main", 0.9)
    tube([(0, -0.1, 0.00, 0.64), (0, -0.1, 0.09, 0.64)], "trim", 0.9, n=6)
    tube([(0, 0, -0.44, 0.09), (0, 0, -0.78, 0.09)], "trim", 1, n=8)
    csm_slab([(-0.48, -1.0), (0.48, -1.0), (0.26, -0.78), (-0.26, -0.78)], 0.50, "trim")
    sob_lily(0, -0.20, 0.22, "trim", -0.62)


def sob_flock():
    """The Confessor's flock: candles held up round a lily."""
    sob_halo(0, 0.40, 0.44, 0.6)
    sob_lily(0, 0.38, 0.40, "trim", 0.3)
    for x, z, y in ((-0.66, -0.30, 0.0), (0.66, -0.30, 0.0), (0.0, -0.42, -0.4)):
        tube([(x, y, -1.0, 0.16), (x, y, z - 0.22, 0.13)], "dark", 1, ribs=4, rib=0.1)
        for q in (-0.10, 0.02, 0.14):
            tube([(x + q - 0.02, y - 0.06, z - 0.20, 0.075), (x + q - 0.02, y - 0.18, z - 0.06, 0.08), (x + q - 0.02, y - 0.04, z + 0.04, 0.07)], "bone", 1)
        sob_candle(x, z - 0.10, 0.40, 0.085, y - 0.02)
