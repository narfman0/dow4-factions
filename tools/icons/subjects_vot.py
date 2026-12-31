# Leagues of Votann (pack vot): read by scene.py, uses its parts and the plain helpers of subjects_csm.py (csm_slab, csm_box, csm_ring,
# csm_ring_z, csm_bolt). dark = grey-blue steel, main = orange plates, trim = bone, glow = pale cyan light, bone = carved stone, ember =
# forge fire. Heavy bevelled blocks with cut corners, a plaited band for the Kin's knotwork, coils round every barrel.


def vot_oct(x0, z0, x1, z1, c=0.12, depth=0.5, mat="dark", y=0.0, bevel=0.04):
    """A block with its corners cut off."""
    return csm_slab([(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)], depth, mat, y, bevel)


def vot_bar(xa, xb, z0, z1, depth, mat, y=0.0, bevel=0.03):
    """A box whose left and right may come in either order: for mirrored parts."""
    return csm_box(min(xa, xb), z0, max(xa, xb), z1, depth, mat, y, bevel)


def vot_ngon(x, z, r, n=6, depth=0.3, mat="dark", y=0.0, turn=0.0, bevel=0.04):
    return csm_slab([(x + r * math.cos(math.radians(turn + 360 * i / n)), z + r * math.sin(math.radians(turn + 360 * i / n))) for i in range(n)], depth, mat, y, bevel)


def vot_hoop(x, z, r, w=0.05, mat="trim", y=0.0, rz=None, a0=0, a1=360):
    """A ring or a part of one in the picture plane; 0 degrees = right, 90 = up."""
    rz = r if rz is None else rz
    k, whole = max(8, int(abs(a1 - a0) / 15)), abs(a1 - a0) >= 360
    tube([(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / k)), y, z + rz * math.sin(math.radians(a0 + (a1 - a0) * i / k)), w) for i in range(k + (2 if whole else 1))], mat, 1, n=90)


def vot_knot(x0, x1, z, h=0.10, y=-0.3, turns=3, r=0.035, mat="trim"):
    """Knotwork: two strands plaited along a band."""
    k = turns * 8
    for s in (1, -1):
        tube([(x0 + (x1 - x0) * i / k, y - 0.03 * s * math.cos(2 * math.pi * turns * i / k), z + s * h * math.sin(2 * math.pi * turns * i / k), r) for i in range(k + 1)], mat, 1, n=k * 3, ring=10)


def vot_rune(x, z, k=1.0, y=-0.3, kind=0, mat="glow", r=0.045):
    """A mark of straight strokes, made up: no letter of any alphabet."""
    lines = (((0, -1, 0, 1), (0, 1, 0.55, 0.45), (0.55, 0.45, 0, 0.05), (0, -0.35, -0.5, -0.8)),
             ((-0.62, 1, 0.62, 1), (-0.62, 1, 0, 0.05), (0.62, 1, 0, 0.05), (0, 0.05, 0, -1), (-0.35, -0.5, 0.35, -0.5)),
             ((0, 1, 0.6, 0), (0.6, 0, 0, -1), (0, -1, -0.6, 0), (-0.6, 0, 0, 1), (0, 0.4, 0, -0.4)))[kind]
    for a, b, c, d in lines:
        tube([(x + a * k, y, z + b * k, r), (x + c * k, y, z + d * k, r)], mat, 1, n=6)


def vot_coil(x, r, z=0.0, w=0.09):
    """A magna-coil: a steel ring, a band of light beside it."""
    csm_ring(x, r, w, "dark", z)
    csm_ring(x - w * 1.45, r * 0.84, w * 0.5, "glow", z)


def vot_body(x0=0.0, x1=1.40, z0=-0.34, z1=0.40, grip=True):
    """What their guns share: a steel block, an orange plate, a plaited band, a grip."""
    vot_oct(x0, z0, x1, z1, 0.12, 0.54)
    vot_oct(x0 + 0.10, z0 + 0.07, x1 - 0.12, z1 - 0.24, 0.09, 0.62, "main", 0, 0.03)
    vot_knot(x0 + 0.12, x1 - 0.12, z1 - 0.12, 0.055, -0.31, 3, 0.028)
    if grip:
        csm_slab([(x1 - 0.52, z0 + 0.04), (x1 - 0.20, z0 + 0.04), (x1 - 0.06, z0 - 0.52), (x1 - 0.38, z0 - 0.56)], 0.32, "dark")
        csm_slab([(x1 - 0.42, z0 - 0.48), (x1 - 0.02, z0 - 0.44), (x1 - 0.02, z0 - 0.60), (x1 - 0.42, z0 - 0.64)], 0.38, "trim", 0, 0.025)


def vot_barrel(x0, x1, z, r, mat="dark"):
    tube([(x0, 0, z, r), ((x0 + x1) / 2, 0, z, r), (x1, 0, z, r)], mat, 1, n=10, ring=28)


def vot_muzzle(x, z, r, hole="dark"):
    """A six-sided muzzle at the left end."""
    tube([(x + 0.30, 0, z, r * 0.90), (x + 0.26, 0, z, r), (x + 0.02, 0, z, r), (x, 0, z, r * 0.90)], "trim", 1, n=12, ring=6)
    blob(x - 0.01, 0, z, 0.04, r * 0.6, r * 0.6, hole)


def vot_fire(x, z=0.0, k=1.0):
    """Forge fire out of a nozzle, to the left."""
    for z1, l, r in ((0.0, 1.10, 0.25), (0.34, 0.80, 0.18), (-0.32, 0.84, 0.18), (0.15, 0.98, 0.16)):
        tube([(x, 0.02, z + z1 * 0.15 * k, 0.08 * k), (x - 0.34 * l * k, 0.02, z + z1 * 0.7 * k, r * k), (x - 0.68 * l * k, 0.02, z + z1 * k, r * 0.75 * k), (x - l * k, 0.02, z + (z1 * 1.5 + 0.10) * k, 0.004)], "ember", 0.8)


# guns: the muzzle is on the left, wide = -2..2


def vot_autocannon():
    """The magna-coil autocannon: one long barrel through three coils, a drum."""
    vot_body(0.10, 1.60, -0.40, 0.46, False)
    vot_oct(1.50, -0.22, 1.90, 0.28, 0.08, 0.44)
    vot_barrel(0.15, -1.60, 0.06, 0.13)
    vot_oct(-0.16, -0.24, 0.16, 0.36, 0.08, 0.48, "trim")
    for x in (-0.34, -0.70, -1.06):
        vot_coil(x, 0.29, 0.06)
    vot_muzzle(-1.90, 0.06, 0.24)
    tube([(0.75, -0.34, -0.46, 0.36), (0.75, 0.22, -0.46, 0.36)], "dark", 1, n=8, ring=8)
    tube([(0.75, -0.35, -0.46, 0.22), (0.75, -0.42, -0.46, 0.22)], "main", 1, n=6, ring=8)
    blob(0.75, -0.43, -0.46, 0.09, 0.05, 0.09, "glow")


def vot_twin_beamer():
    """Two beamers on one mount, lenses lit."""
    vot_oct(0.55, -0.70, 1.75, 0.70, 0.24, 0.70)
    vot_oct(0.72, -0.44, 1.58, 0.44, 0.18, 0.80, "main")
    vot_hoop(1.15, 0, 0.29, 0.05, "trim", -0.42)
    vot_rune(1.15, 0, 0.18, -0.44, 2)
    for z in (0.38, -0.38):
        vot_oct(-0.70, z - 0.21, 0.65, z + 0.21, 0.08, 0.46)
        csm_box(-0.52, z - 0.10, 0.45, z + 0.10, 0.54, "main", 0, 0.03)
        for x in (0.30, -0.20):
            vot_oct(x - 0.07, z - 0.27, x + 0.07, z + 0.27, 0.05, 0.56, "trim", 0, 0.025)
        tube([(-0.62, 0, z, 0.19), (-0.96, 0, z, 0.21), (-1.04, 0, z, 0.27), (-1.16, 0, z, 0.27)], "dark", 1, n=16, ring=8)
        blob(-1.17, 0, z, 0.10, 0.19, 0.19, "glow")
        tube([(-1.16, 0, z, 0.10), (-1.60, 0, z, 0.07), (-1.98, 0, z, 0.02)], "glow", 1, n=8)


def vot_flamer():
    """The forge flamer: a furnace door, a wide nozzle, fuel in a drum."""
    vot_body(0.35, 1.60, -0.42, 0.50, False)
    vot_oct(0.62, -0.20, 1.18, 0.16, 0.08, 0.70, "trim")
    csm_box(0.70, -0.13, 1.10, 0.09, 0.74, "ember", 0, 0.03)
    for x in (0.80, 0.90, 1.00):
        csm_box(x - 0.018, -0.14, x + 0.018, 0.10, 0.80, "dark", 0, 0.01)
    tube([(0.40, 0, 0.06, 0.24), (-0.10, 0, 0.06, 0.22)], "dark", 1, n=6, ring=8)
    csm_ring(0.14, 0.29, 0.06, "trim", 0.06)
    tube([(-0.04, 0, 0.06, 0.22), (-0.20, 0, 0.06, 0.36), (-0.46, 0, 0.06, 0.40), (-0.56, 0, 0.06, 0.34)], "main", 1, n=20, ring=8)
    csm_ring(-0.50, 0.42, 0.05, "trim", 0.06)
    vot_fire(-0.48, 0.06, 1.35)
    tube([(1.30, 0.0, -0.62, 0.05), (1.22, 0.0, -0.62, 0.22), (0.30, 0.0, -0.62, 0.22), (0.22, 0, -0.62, 0.05)], "dark", 1)
    for x in (0.46, 1.06):
        csm_ring(x, 0.25, 0.05, "trim", -0.62)


def vot_ion_cannon():
    """The cyclic ion cannon: claws round a ball of ions, a turning core behind."""
    vot_oct(0.55, -0.66, 1.80, 0.66, 0.22, 0.80)
    vot_oct(0.98, -0.44, 1.62, 0.44, 0.14, 0.90, "main")
    vot_knot(0.70, 1.66, 0.55, 0.05, -0.42, 3, 0.03)
    vot_rune(1.30, 0, 0.26, -0.48, 1)
    tube([(0.60, 0, 0, 0.40), (-0.50, 0, 0, 0.32)], "dark", 1, n=10, ring=8)
    for x, r in ((0.40, 0.56), (0.04, 0.52), (-0.32, 0.48)):
        vot_coil(x, r, 0, 0.11)
    for s in (1, -1):
        csm_slab([(-0.50, 0.20 * s), (-0.62, 0.62 * s), (-1.30, 0.68 * s), (-1.80, 0.36 * s), (-1.62, 0.28 * s), (-1.22, 0.46 * s), (-0.84, 0.40 * s), (-0.70, 0.16 * s)], 0.34, "trim")
    blob(-1.16, 0, 0, 0.32, 0.28, 0.30, "glow")
    for z in (0.16, -0.12):
        csm_bolt([(-1.34, z), (-1.54, z * 0.2 + 0.08), (-1.66, z * 0.4 - 0.08), (-1.98, z * 0.4)], 0.06, -0.1)


def vot_magna_rail():
    """The Hekaton's magna-rail cannon: two rails, light between them, a coil at the root."""
    vot_oct(0.70, -0.60, 1.85, 0.60, 0.20, 0.76)
    vot_oct(0.86, -0.42, 1.70, 0.24, 0.12, 0.86, "main")
    vot_knot(0.86, 1.70, 0.42, 0.055, -0.41, 3, 0.03)
    vot_rune(1.28, -0.09, 0.22, -0.46, 0)
    for s in (1, -1):
        csm_slab([(0.72, 0.13 * s), (0.72, 0.44 * s), (-0.30, 0.42 * s), (-1.70, 0.34 * s), (-1.94, 0.13 * s)], 0.42, "dark")
        for x in (0.30, -0.28, -0.86, -1.40):
            csm_slab([(x - 0.07, 0.12 * s), (x + 0.07, 0.12 * s), (x + 0.07, 0.48 * s), (x - 0.07, 0.46 * s)], 0.52, "trim", 0, 0.025)
    csm_box(-1.92, -0.075, 0.70, 0.075, 0.16, "glow", 0, 0.02)


def vot_rotary():
    """The Steeljack's rotary cannon: six barrels in rings, a belt."""
    vot_body(0.30, 1.60, -0.42, 0.50, False)
    vot_oct(1.52, -0.24, 1.90, 0.30, 0.08, 0.44)
    for i in range(6):
        w = math.radians(30 + 60 * i)
        tube([(0.34, -0.24 * math.cos(w), 0.04 + 0.26 * math.sin(w), 0.10), (-1.80, -0.24 * math.cos(w), 0.04 + 0.26 * math.sin(w), 0.095)], "dark", 1, n=8)
        blob(-1.81, -0.24 * math.cos(w), 0.04 + 0.26 * math.sin(w), 0.03, 0.06, 0.06, "glow")
    for x, r in ((0.16, 0.46), (-0.72, 0.43), (-1.56, 0.43)):
        csm_ring(x, r, 0.09, "main" if x < 0 else "trim", 0.04)
    for i in range(6):
        t = i / 5
        csm_box(0.52 + 0.80 * t, -0.86 + 0.30 * (2 * t - 1) ** 2, 0.62 + 0.80 * t, -0.48 + 0.16 * (2 * t - 1) ** 2, 0.36, "trim", 0, 0.03)


def vot_disintegrator():
    """The volkanite disintegrator: fins round a heat ray."""
    vot_body(0.30, 1.50, -0.36, 0.44)
    blob(0.06, 0, 0.06, 0.30, 0.34, 0.38, "main")
    csm_ring(0.30, 0.36, 0.07, "trim", 0.06)
    vot_barrel(0.0, -1.20, 0.06, 0.11)
    for x, h in ((-0.24, 0.42), (-0.48, 0.37), (-0.72, 0.32), (-0.96, 0.27)):
        tube([(x + 0.05, 0, 0.06, h * 0.86), (x, 0, 0.06, h), (x - 0.05, 0, 0.06, h * 0.86)], "dark", 1, n=8, ring=8)
        tube([(x - 0.08, 0, 0.06, 0.15), (x - 0.16, 0, 0.06, 0.15)], "ember", 1, n=4)
    tube([(-1.12, 0, 0.06, 0.13), (-1.22, 0, 0.06, 0.24), (-1.36, 0, 0.06, 0.22)], "trim", 1, n=12, ring=8)
    tube([(-1.34, 0, 0.06, 0.15), (-1.62, 0, 0.06, 0.10), (-1.98, 0, 0.06, 0.01)], "ember", 1)
    for x in (0.62, 0.82, 1.02):
        blob(x, -0.32, 0.02, 0.055, 0.04, 0.10, "glow")


def vot_grenade_pods():
    """The exo-armour's launcher: a box of tubes, two grenades on their way."""
    csm_slab([(-0.10, -0.62), (1.30, -0.62), (1.70, -0.30), (1.70, 0.30), (1.30, 0.62), (-0.10, 0.62)], 0.80, "dark")
    vot_oct(0.22, -0.46, 1.34, 0.36, 0.16, 0.90, "main")
    vot_knot(0.24, 1.26, 0.50, 0.05, -0.42, 3, 0.03)
    vot_rune(0.78, -0.05, 0.24, -0.48, 2)
    csm_box(-0.24, -0.70, 0.0, 0.70, 0.90, "trim", 0, 0.04)
    for z in (0.44, 0.0, -0.44):
        tube([(-0.16, 0, z, 0.19), (-0.42, 0, z, 0.19)], "dark", 1, n=6, ring=8)
        blob(-0.43, 0, z, 0.03, 0.13, 0.13, "glow")
    for x, z in ((-1.02, 0.42), (-1.52, -0.14)):
        tube([(x + 0.24, 0, z, 0.10), (x + 0.20, 0, z, 0.19), (x - 0.14, 0, z, 0.19), (x - 0.32, 0, z, 0.06)], "main", 1, n=24, ring=8)
        csm_ring(x + 0.04, 0.21, 0.045, "trim", z)
        tube([(x + 0.26, 0, z, 0.09), (x + 0.46, 0, z, 0.06), (x + 0.68, 0, z, 0.004)], "glow", 1, n=10)


def vot_graviton():
    """The heavy graviton cannon: rings that turn round a dark weight."""
    vot_body(0.45, 1.70, -0.44, 0.54, False)
    tube([(0.50, 0, 0.04, 0.34), (-0.20, 0, 0.04, 0.28)], "dark", 1, n=8, ring=8)
    csm_ring(0.24, 0.42, 0.09, "trim", 0.04)
    for s in (1, -1):
        csm_slab([(-0.10, 0.04 + 0.20 * s), (-0.20, 0.04 + 0.56 * s), (-0.74, 0.04 + 0.78 * s), (-0.98, 0.04 + 0.70 * s), (-0.56, 0.04 + 0.46 * s), (-0.34, 0.04 + 0.18 * s)], 0.40, "main")
    blob(-0.98, 0, 0.04, 0.27, 0.27, 0.27, "dark")
    vot_hoop(-0.98, 0.04, 0.52, 0.055, "trim", 0.0)
    vot_hoop(-0.98, 0.04, 0.66, 0.05, "glow", 0.05, 0.20)
    vot_hoop(-0.98, 0.04, 0.20, 0.05, "glow", -0.30, 0.66)
    tube([(-1.40, 0, 0.04, 0.06), (-1.70, 0, 0.04, 0.05), (-1.98, 0, 0.04, 0.004)], "glow", 1, n=8)


def vot_rail_rifle():
    """The magna-rail rifle: slim, two rails, a scope with a cyan eye."""
    vot_body(0.20, 1.35, -0.28, 0.32)
    csm_slab([(1.28, -0.18), (1.88, -0.36), (1.92, 0.12), (1.28, 0.20)], 0.36, "main")
    csm_slab([(1.82, -0.42), (1.98, -0.44), (2.0, 0.18), (1.84, 0.18)], 0.42, "trim", 0, 0.025)
    for s in (1, -1):
        csm_slab([(0.24, 0.04 + 0.06 * s), (0.24, 0.04 + 0.21 * s), (-1.70, 0.04 + 0.18 * s), (-1.94, 0.04 + 0.06 * s)], 0.26, "dark", 0, 0.025)
    csm_box(-1.92, 0.005, 0.24, 0.075, 0.12, "glow", 0, 0.015)
    for x in (-0.10, -0.62, -1.14, -1.62):
        vot_oct(x - 0.06, -0.21, x + 0.06, 0.29, 0.04, 0.34, "trim", 0, 0.02)
    for x in (0.44, 0.94):
        csm_box(x - 0.05, 0.28, x + 0.05, 0.50, 0.14, "trim", 0, 0.02)
    tube([(1.22, 0, 0.60, 0.13), (1.06, 0, 0.60, 0.14), (0.28, 0, 0.60, 0.13), (0.16, 0, 0.60, 0.19), (-0.02, 0, 0.60, 0.19)], "dark", 1, n=24, ring=8)
    blob(-0.03, 0, 0.60, 0.05, 0.14, 0.14, "glow")


def vot_carbine():
    """An ion carbine, muzzle up left."""
    def gun():
        vot_body(-0.20, 0.98, -0.28, 0.32)
        csm_slab([(0.92, -0.16), (1.36, -0.32), (1.40, 0.12), (0.92, 0.18)], 0.34, "dark")
        vot_oct(-0.80, -0.16, -0.14, 0.24, 0.08, 0.40, "dark")
        for x in (-0.34, -0.60):
            csm_ring(x, 0.28, 0.05, "trim", 0.04)
        blob(-1.06, 0, 0.04, 0.17, 0.15, 0.15, "glow")
        for s in (1, -1):
            csm_slab([(-0.78, 0.04 + 0.10 * s), (-0.84, 0.04 + 0.32 * s), (-1.22, 0.04 + 0.32 * s), (-1.42, 0.04 + 0.12 * s), (-1.18, 0.04 + 0.19 * s), (-0.92, 0.04 + 0.18 * s)], 0.26, "trim", 0, 0.03)
        csm_slab([(0.0, -0.24), (0.30, -0.24), (0.22, -0.66), (-0.08, -0.66)], 0.30, "main")
    placed(gun, 0.04, 0.04, 0.74, 32)


def vot_bolter():
    """The Kin's rapid-fire bolter: short and thick, a big drum."""
    vot_body(-0.30, 1.20, -0.34, 0.44)
    vot_oct(1.12, -0.20, 1.62, 0.26, 0.08, 0.40)
    vot_oct(1.54, -0.34, 1.72, 0.36, 0.05, 0.46, "trim", 0, 0.03)
    vot_oct(-1.10, -0.20, -0.22, 0.36, 0.10, 0.44)
    for x in (-0.44, -0.68, -0.92):
        csm_box(x - 0.06, -0.06, x + 0.06, 0.22, 0.50, "trim", 0, 0.03)
    for z in (0.20, -0.06):
        tube([(-1.05, 0, z, 0.10), (-1.36, 0, z, 0.10)], "dark", 1, n=6)
        vot_muzzle(-1.70, z, 0.15)
    tube([(0.16, -0.32, -0.52, 0.40), (0.16, 0.20, -0.52, 0.40)], "dark", 1, n=8, ring=8)
    tube([(0.16, -0.33, -0.52, 0.27), (0.16, -0.40, -0.52, 0.27)], "main", 1, n=6, ring=8)
    vot_rune(0.16, -0.52, 0.15, -0.44, 1, "glow", 0.035)


def vot_blaster():
    """The ion blaster: one long barrel in coils, a cell that glows."""
    vot_body(0.05, 1.25, -0.30, 0.38)
    csm_slab([(1.18, -0.18), (1.72, -0.34), (1.76, 0.14), (1.18, 0.22)], 0.36, "main")
    csm_slab([(1.66, -0.40), (1.82, -0.42), (1.84, 0.20), (1.68, 0.20)], 0.42, "trim", 0, 0.025)
    vot_barrel(0.10, -1.40, 0.06, 0.12)
    for x in (-0.20, -0.56, -0.92):
        vot_coil(x, 0.25, 0.06, 0.08)
    tube([(-1.24, 0, 0.06, 0.15), (-1.34, 0, 0.06, 0.25), (-1.56, 0, 0.06, 0.25), (-1.62, 0, 0.06, 0.18)], "trim", 1, n=16, ring=8)
    tube([(-1.58, 0, 0.06, 0.14), (-1.74, 0, 0.06, 0.13), (-1.94, 0, 0.06, 0.01)], "glow", 1)
    vot_oct(0.18, -0.76, 0.50, -0.26, 0.07, 0.34, "trim")
    csm_box(0.26, -0.68, 0.42, -0.34, 0.40, "glow", 0, 0.03)


def vot_launcher():
    """A grenade launcher that hangs under a bolter."""
    def gun():
        vot_body(-0.25, 1.05, 0.06, 0.62, False)
        vot_barrel(-0.20, -1.00, 0.34, 0.10)
        vot_muzzle(-1.20, 0.34, 0.16)
        csm_slab([(0.62, 0.10), (0.94, 0.10), (1.10, -0.44), (0.78, -0.48)], 0.30, "dark")
        tube([(0.44, 0, -0.18, 0.12), (0.40, 0, -0.18, 0.27), (-0.10, 0, -0.18, 0.27), (-0.14, 0, -0.18, 0.22)], "main", 1, n=20, ring=8)
        tube([(-0.14, 0, -0.18, 0.22), (-0.86, 0, -0.18, 0.22), (-0.90, 0, -0.18, 0.29), (-1.14, 0, -0.18, 0.29)], "dark", 1, n=20, ring=28)
        csm_ring(-1.04, 0.33, 0.05, "trim", -0.18)
        csm_ring(-0.44, 0.26, 0.05, "trim", -0.18)
        blob(-1.15, 0, -0.18, 0.05, 0.20, 0.20, "glow")
    placed(gun, 0.02, 0.0, 0.80, 30)


def vot_missile_launcher():
    """The Warriors' missile launcher: a wide block with three tubes, a missile coming out."""
    def gun():
        vot_oct(-0.72, -0.42, 1.02, 0.52, 0.14, 0.66)
        vot_oct(-0.50, -0.26, 0.82, 0.20, 0.10, 0.76, "main")
        vot_knot(-0.46, 0.78, 0.36, 0.06, -0.36, 3, 0.03)
        csm_box(-0.86, -0.48, -0.66, 0.58, 0.76, "trim", 0, 0.04)
        csm_box(0.94, -0.40, 1.14, 0.50, 0.70, "trim", 0, 0.04)
        for z in (0.30, 0.02, -0.26):
            tube([(-0.80, 0, z, 0.13), (-1.02, 0, z, 0.13)], "dark", 1, n=8)
        for z in (0.30, -0.26):
            blob(-1.03, 0, z, 0.04, 0.09, 0.09, "glow")
        tube([(-0.98, 0, 0.02, 0.10), (-1.38, 0, 0.02, 0.10), (-1.52, 0, 0.02, 0.09), (-1.74, 0, 0.02, 0.01)], "trim", 1, n=20)
        csm_ring(-1.36, 0.115, 0.05, "main", 0.02)
        csm_slab([(0.30, -0.40), (0.62, -0.40), (0.78, -0.96), (0.46, -1.00)], 0.32, "dark")
        csm_slab([(-0.42, -0.40), (-0.14, -0.40), (-0.18, -0.80), (-0.40, -0.80)], 0.28, "dark")
        vot_oct(0.10, 0.50, 0.62, 0.78, 0.07, 0.34, "dark")
        blob(0.08, 0, 0.64, 0.05, 0.10, 0.10, "glow")
    placed(gun, 0.14, 0.06, 0.86, 24)


# hammers, axes, pistols


def vot_haft(z0, z1, r=0.07):
    tube([(0, 0, z0, r), (0, 0, z1, r)], "dark", 1, ribs=10, rib=0.18, n=60)
    vot_ngon(0, z0 - 0.02, r * 1.9, 6, 0.24, "trim", 0, 0, 0.03)


def vot_axe_head(k=1.0, z=0.0):
    """One broad blade to the left, a beak to the right, light in the edge."""
    def p(x, w):
        return x * k, z + w * k
    csm_slab([p(-0.10, -0.24), p(-0.10, 0.24), p(-0.42, 0.40), p(-0.62, 0.62), p(-0.78, 0.30), p(-0.82, 0.0), p(-0.78, -0.30), p(-0.62, -0.62), p(-0.42, -0.34)], 0.16 * k, "dark", 0, 0.04 * k)
    tube([(p(x, 0)[0], -0.03, p(0, w)[1], r * k) for x, w, r in ((-0.64, 0.60, 0.02), (-0.80, 0.30, 0.055), (-0.85, 0, 0.06), (-0.80, -0.30, 0.055), (-0.64, -0.60, 0.02))], "glow", 1)
    csm_slab([p(-0.30, -0.16), p(-0.30, 0.16), p(-0.54, 0.24), p(-0.60, 0.0), p(-0.54, -0.24)], 0.22 * k, "main", 0, 0.03 * k)
    csm_slab([p(0.08, -0.16), p(0.08, 0.16), p(0.46, 0.05), p(0.52, -0.16)], 0.16 * k, "dark", 0, 0.03 * k)
    vot_oct(-0.16 * k, z - 0.28 * k, 0.16 * k, z + 0.28 * k, 0.06 * k, 0.32 * k, "trim", 0, 0.03 * k)
    blob(0, -0.17 * k, z, 0.075 * k, 0.05 * k, 0.075 * k, "glow")


def vot_hammer_head(k=1.0, z=0.0):
    """A block on each side of the haft, light on the striking faces."""
    for s in (k, -k):
        csm_slab([(0.10 * s, z - 0.20 * k), (0.24 * s, z - 0.34 * k), (0.60 * s, z - 0.34 * k), (0.60 * s, z + 0.34 * k), (0.24 * s, z + 0.34 * k), (0.10 * s, z + 0.20 * k)], 0.56 * k, "dark", 0, 0.05 * k)
        vot_bar(0.56 * s, 0.70 * s, z - 0.38 * k, z + 0.38 * k, 0.62 * k, "trim", 0, 0.03 * k)
        vot_bar(0.70 * s, 0.77 * s, z - 0.27 * k, z + 0.27 * k, 0.44 * k, "glow", 0, 0.02 * k)
        vot_bar(0.24 * s, 0.48 * s, z - 0.18 * k, z + 0.18 * k, 0.64 * k, "main", 0, 0.03 * k)
    vot_oct(-0.18 * k, z - 0.30 * k, 0.18 * k, z + 0.38 * k, 0.06 * k, 0.60 * k, "trim", 0, 0.03 * k)
    vot_rune(0, z + 0.04 * k, 0.17 * k, -0.33 * k, 2, "glow", 0.032 * k)


def vot_lying(head, k=1.25, x=-1.05):
    """A long weapon lying across a wide picture, its head on the left."""
    def up():
        tube([(0, 0, 0, 0.09), (0, 0, -2.75, 0.085)], "dark", 1, ribs=16, rib=0.12, n=110)
        for z in (-0.62, -1.40):
            csm_ring_z(z, 0.14, 0.07, "trim")
        vot_ngon(0, -2.80, 0.18, 6, 0.30, "trim", 0, 0, 0.03)
        tube([(0, 0, -1.60, 0.11), (0, 0, -2.50, 0.11)], "main", 1, ribs=9, rib=0.14, n=60)
        head(k)
    placed(up, x, 0.06, 1.0, -90)


def vot_darkstar_axe():
    vot_lying(vot_axe_head, 1.10, -1.02)


def vot_shield(k=1.0):
    """A square Kin shield, plaited rim, an orange field."""
    out = [(-0.62, 0.62), (-0.42, 0.80), (0.42, 0.80), (0.62, 0.62), (0.62, -0.40), (0.0, -0.92), (-0.62, -0.40)]
    csm_slab([(x * k * 1.10, z * k * 1.08) for x, z in out], 0.14 * k, "trim", 0.06, 0.04 * k)
    csm_slab([(x * k * 0.96, z * k * 0.95) for x, z in out], 0.24 * k, "dark", 0.0, 0.05 * k)
    csm_slab([(x * k * 0.68, z * k * 0.66 - 0.02) for x, z in out], 0.32 * k, "main", 0.0, 0.05 * k)
    vot_knot(-0.42 * k, 0.42 * k, 0.65 * k, 0.05 * k, -0.15 * k, 3, 0.028 * k)


def vot_mass_hammer():
    """The mass hammer, and the shield that goes with it."""
    def shield():
        vot_shield(0.92)
        vot_ngon(0, 0.0, 0.25, 6, 0.44, "trim", 0, 0, 0.04)
        blob(0, -0.24, 0.0, 0.13, 0.08, 0.13, "glow")
    placed(shield, 0.98, -0.02, 1.0, 0, 0.5)
    vot_lying(vot_hammer_head, 1.02, -1.18)


def vot_gun_gauntlet():
    """An exo-armour fist with a gun on its back."""
    def arm():
        vot_oct(0.05, -0.62, 1.05, 0.34, 0.16, 0.70)
        vot_oct(0.22, -0.46, 0.92, 0.12, 0.10, 0.80, "main")
        vot_knot(0.18, 0.96, 0.22, 0.05, -0.37, 3, 0.028)
        csm_box(-0.06, -0.70, 0.12, 0.42, 0.80, "trim", 0, 0.04)
        vot_oct(-0.62, -0.60, 0.0, 0.16, 0.12, 0.62)
        for z in (0.02, -0.17, -0.36, -0.54):
            tube([(-0.40, -0.26, z, 0.10), (-0.74, -0.22, z, 0.11), (-0.80, 0.02, z, 0.10)], "main", 1, n=16)
        for z in (0.62, 0.40):
            tube([(0.70, 0, z, 0.12), (-0.86, 0, z, 0.11)], "dark", 1, n=8)
            csm_ring(-0.92, 0.15, 0.09, "trim", z)
            blob(-1.02, 0, z, 0.04, 0.08, 0.08, "glow")
        vot_oct(0.10, 0.28, 0.80, 0.78, 0.10, 0.44, "dark")
        csm_box(0.24, 0.44, 0.66, 0.64, 0.50, "glow", 0, 0.03)
    placed(arm, 0.02, 0.0, 0.92, 14)


def vot_pistol(kind="plasma"):
    """A blunt Kin pistol, muzzle to the left."""
    vot_oct(-0.45, -0.12, 0.72, 0.44, 0.10, 0.46)
    csm_box(-0.30, -0.02, 0.58, 0.22, 0.54, "main", 0, 0.03)
    csm_box(-0.40, 0.34, 0.66, 0.46, 0.52, "trim", 0, 0.03)
    csm_slab([(0.32, -0.10), (0.68, -0.10), (0.86, -0.72), (0.50, -0.76)], 0.32, "dark")
    csm_slab([(0.46, -0.70), (0.90, -0.66), (0.90, -0.84), (0.46, -0.88)], 0.38, "trim", 0, 0.025)
    if kind == "plasma":
        vot_barrel(-0.42, -0.90, 0.16, 0.15)
        for x in (-0.54, -0.74):
            vot_coil(x, 0.25, 0.16, 0.06)
        blob(-1.06, 0, 0.16, 0.21, 0.18, 0.18, "glow")
    else:
        tube([(-0.42, 0, 0.16, 0.17), (-0.58, 0, 0.16, 0.24), (-0.80, 0, 0.16, 0.26)], "trim", 1, n=14, ring=8)
        vot_fire(-0.72, 0.16, 0.95)
        tube([(0.18, 0, -0.26, 0.05), (0.14, 0, -0.26, 0.17), (-0.32, 0, -0.26, 0.17), (-0.36, 0, -0.26, 0.05)], "dark", 1)


def vot_leader_hammer():
    """The Theyn's concussion hammer and plasma pistol."""
    def ham():
        vot_haft(-1.05, 0.40)
        vot_hammer_head(0.78, 0.62)
    placed(ham, 0.22, 0.02, 0.98, 26, 0.4)
    placed(vot_pistol, -0.14, -0.38, 0.62, 14, -0.5)


def vot_leader_gauntlet():
    """The Theyn's concussion gauntlet and plasma pistol."""
    def fist():
        vot_oct(0.18, -0.52, 1.10, 0.52, 0.18, 0.80)
        vot_oct(0.34, -0.34, 0.96, 0.22, 0.12, 0.90, "main")
        vot_knot(0.30, 1.00, 0.36, 0.06, -0.43, 3, 0.03)
        csm_box(0.02, -0.62, 0.22, 0.62, 0.92, "trim", 0, 0.05)
        vot_oct(-0.62, -0.58, 0.06, 0.54, 0.14, 0.76)
        for z in (0.38, 0.12, -0.14, -0.40):
            csm_box(-0.92, z - 0.11, -0.52, z + 0.11, 0.70, "dark", 0, 0.05)
            csm_box(-1.02, z - 0.08, -0.90, z + 0.08, 0.52, "glow", 0, 0.03)
        tube([(-0.30, -0.42, -0.56, 0.13), (-0.66, -0.44, -0.62, 0.13), (-0.80, -0.36, -0.48, 0.11)], "main", 1, n=16)
        tube([(0.92, 0.1, 0.50, 0.09), (1.20, 0.1, 0.72, 0.09), (1.42, 0.1, 0.44, 0.09), (1.40, 0.1, 0.0, 0.09)], "dark", 1, ribs=9, rib=0.2, n=70)
        for i, r in enumerate((0.34, 0.54)):
            vot_hoop(-0.92, 0.0, r, 0.045 - 0.008 * i, "glow", -0.2, None, 140, 220)
    placed(fist, 0.10, 0.30, 0.86, 18, 0.4)
    placed(vot_pistol, -0.04, -0.56, 0.62, 14, -0.5)


def vot_leader_axe():
    """The Theyn's plasma axe and hand flamer."""
    def axe():
        vot_haft(-1.05, 0.50)
        vot_axe_head(0.80, 0.56)
    placed(axe, 0.46, 0.08, 0.98, 20, 0.4)
    placed(lambda: vot_pistol("fire"), 0.06, -0.42, 0.66, 14, -0.5)


def vot_maul():
    """The Beserks' concussion maul: a drum on a long haft, rings of shock."""
    def one():
        vot_haft(-1.15, 0.30)
        tube([(-0.62, 0, 0.58, 0.30), (-0.56, 0, 0.58, 0.36), (0.56, 0, 0.58, 0.36), (0.62, 0, 0.58, 0.30)], "dark", 1, n=20, ring=8)
        for x in (-0.50, 0.50):
            csm_ring(x, 0.42, 0.07, "trim", 0.58)
        csm_ring(0, 0.40, 0.14, "main", 0.58)
        for s in (1, -1):
            blob(0.63 * s, 0, 0.58, 0.05, 0.22, 0.22, "glow")
        csm_box(-0.13, 0.12, 0.13, 0.34, 0.30, "trim", 0, 0.03)
    placed(one, 0.12, -0.04, 0.94, 24)
    for i, r in enumerate((0.26, 0.44)):
        vot_hoop(-0.72, 0.28, r, 0.045 - 0.008 * i, "glow", -0.2, None, 150, 250)


def vot_stave():
    """The Grimnyr's ward stave: a forked head, a light held in it."""
    def one():
        tube([(0, 0, -1.10, 0.06), (0, 0, 0.12, 0.07)], "dark", 1, ribs=12, rib=0.16, n=80)
        for z in (-0.66, -0.14):
            csm_ring_z(z, 0.12, 0.06, "trim")
        csm_slab([(-0.16, 0.10), (0.16, 0.10), (0.26, 0.24), (-0.26, 0.24)], 0.30, "trim", 0, 0.03)
        for s in (1, -1):
            csm_slab([(0.10 * s, 0.20), (0.50 * s, 0.30), (0.62 * s, 0.62), (0.50 * s, 0.98), (0.20 * s, 1.10), (0.20 * s, 0.94), (0.38 * s, 0.84), (0.44 * s, 0.62), (0.34 * s, 0.42), (0.08 * s, 0.34)], 0.26, "main", 0, 0.04)
            csm_slab([(0.58 * s, 0.50), (0.80 * s, 0.62), (0.58 * s, 0.76)], 0.18, "trim", 0, 0.03)
        blob(0, -0.02, 0.64, 0.23, 0.21, 0.25, "glow")
        vot_rune(0, 0.64, 0.14, -0.26, 0, "dark", 0.026)
    placed(one, 0.14, -0.12, 0.88, 24)


def vot_shotgun():
    """The Trailmaster's bolt shotgun: two wide barrels, short stock."""
    def gun():
        vot_body(0.0, 0.95, -0.26, 0.36)
        csm_slab([(0.90, -0.16), (1.42, -0.36), (1.46, 0.10), (0.90, 0.20)], 0.34, "main")
        csm_slab([(1.38, -0.42), (1.52, -0.44), (1.54, 0.16), (1.40, 0.16)], 0.40, "trim", 0, 0.025)
        for z in (0.22, -0.06):
            tube([(0.05, 0, z, 0.15), (-1.20, 0, z, 0.15)], "dark", 1, n=8, ring=28)
            csm_ring(-1.14, 0.19, 0.07, "trim", z)
            blob(-1.22, 0, z, 0.03, 0.11, 0.11, "glow")
        for x in (-0.24, -0.76):
            csm_box(x - 0.06, -0.24, x + 0.06, 0.40, 0.40, "trim", 0, 0.03)
        vot_oct(-0.66, -0.40, -0.32, -0.16, 0.05, 0.40, "main")
    placed(gun, 0.02, 0.04, 0.74, 32)


def vot_grav_rifle(end="ring"):
    """The Iron-master's graviton rifle, muzzle up left."""
    def gun():
        vot_body(-0.05, 0.98, -0.26, 0.32)
        csm_slab([(0.92, -0.16), (1.38, -0.34), (1.42, 0.10), (0.92, 0.18)], 0.34, "main")
        vot_barrel(0.0, -0.86, 0.04, 0.11)
        for x in (-0.20, -0.46):
            csm_ring(x, 0.21, 0.06, "trim", 0.04)
        if end == "plasma":
            for x in (-0.66, -0.84):
                vot_coil(x, 0.28, 0.04, 0.07)
            blob(-1.20, 0, 0.04, 0.27, 0.23, 0.23, "glow")
        else:
            vot_hoop(-1.10, 0.04, 0.28, 0.06, "trim")
            blob(-1.10, 0, 0.04, 0.13, 0.13, 0.13, "glow")
            vot_hoop(-1.10, 0.04, 0.12, 0.04, "glow", -0.12, 0.34)
        if end == "lamp":
            tube([(0.60, 0, 0.56, 0.12), (0.0, 0, 0.56, 0.12), (-0.10, 0, 0.56, 0.20), (-0.24, 0, 0.56, 0.20)], "dark", 1, n=20)
            csm_box(0.16, 0.30, 0.34, 0.50, 0.16, "trim", 0, 0.02)
            blob(-0.25, 0, 0.56, 0.05, 0.15, 0.15, "glow")
            tube([(-0.26, 0, 0.56, 0.07), (-1.50, 0, 0.56, 0.16)], "glow", 0.4, n=6)
        else:
            for x in (0.18, 0.56):
                csm_box(x - 0.04, 0.28, x + 0.04, 0.46, 0.12, "trim", 0, 0.02)
            tube([(0.80, 0, 0.54, 0.09), (0.0, 0, 0.54, 0.09), (-0.06, 0, 0.54, 0.13), (-0.18, 0, 0.54, 0.13)], "dark", 1, n=20)
    placed(gun, 0.04, 0.02, 0.76, 32)


def vot_grav_lamp():
    vot_grav_rifle("lamp")


def vot_grav_plasma():
    vot_grav_rifle("plasma")


# points and buildings


def vot_post():
    """A claimed point: a drill tower, its bit in the ground, a light on top."""
    csm_slab([(-0.86, -1.0), (0.86, -1.0), (0.70, -0.76), (-0.70, -0.76)], 0.90, "dark")
    csm_box(-0.76, -0.80, 0.76, -0.70, 0.96, "trim", 0, 0.03)
    for s in (1, -1):
        csm_slab([(0.72 * s, -0.74), (0.50 * s, -0.74), (0.14 * s, 0.62), (0.28 * s, 0.62)], 0.24, "main", 0.0, 0.03)
    for z, w in ((-0.36, 0.58), (0.06, 0.45)):
        csm_box(-w, z - 0.05, w, z + 0.05, 0.20, "trim", 0.06, 0.02)
    tube([(0, -0.1, 0.60, 0.13), (0, -0.1, -0.20, 0.13)], "dark", 1, n=8)
    tube([(0, -0.1, -0.16, 0.27), (0, -0.1, -0.50, 0.19), (0, -0.1, -0.78, 0.01)], "trim", 1, ribs=5, rib=0.35, n=70)
    vot_oct(-0.38, 0.56, 0.38, 0.86, 0.08, 0.60, "dark")
    csm_box(-0.24, 0.64, 0.24, 0.78, 0.66, "glow", 0, 0.03)
    tube([(0, 0, 0.84, 0.05), (0, 0, 1.06, 0.05)], "dark", 1, n=6)
    blob(0, 0, 1.08, 0.09, 0.09, 0.09, "glow")


def vot_core():
    """The core generator: a ring of steel round a caged light."""
    csm_slab([(-0.86, -1.0), (0.86, -1.0), (0.66, -0.68), (-0.66, -0.68)], 0.90, "dark")
    vot_knot(-0.62, 0.62, -0.84, 0.055, -0.48, 4, 0.03)
    for s in (1, -1):
        csm_slab([(0.86 * s, -0.72), (0.96 * s, -0.10), (0.86 * s, 0.52), (0.50 * s, 0.92), (0.40 * s, 0.70), (0.62 * s, 0.38), (0.70 * s, -0.06), (0.60 * s, -0.72)], 0.60, "main", 0.05, 0.05)
    csm_box(-0.46, 0.68, 0.46, 0.94, 0.66, "dark", 0.0, 0.05)
    vot_hoop(0, 0.02, 0.54, 0.10, "dark", -0.05)
    vot_hoop(0, 0.02, 0.44, 0.045, "trim", -0.16)
    blob(0, 0, 0.02, 0.33, 0.30, 0.33, "glow")
    for a in (45, 135, 225, 315):
        w = math.radians(a)
        tube([(0.52 * math.cos(w), -0.14, 0.02 + 0.52 * math.sin(w), 0.06), (0.26 * math.cos(w), -0.34, 0.02 + 0.26 * math.sin(w), 0.055)], "trim", 1, n=6)


def vot_expand():
    """A building gets larger: a hall with a stepped roof, two new wings, light in the door."""
    for s in (1, -1):
        csm_slab([(0.40 * s, -0.90), (1.0 * s, -0.90), (1.0 * s, -0.12), (0.88 * s, 0.10), (0.40 * s, 0.10)], 0.50, "main", 0.12)
        csm_slab([(0.36 * s, 0.04), (0.94 * s, 0.04), (0.82 * s, 0.24), (0.36 * s, 0.24)], 0.58, "trim", 0.12, 0.03)
        vot_bar(0.60 * s, 0.82 * s, -0.60, -0.22, 0.56, "glow", 0.12)
    csm_slab([(-0.50, -0.90), (0.50, -0.90), (0.50, 0.40), (0.28, 0.74), (-0.28, 0.74), (-0.50, 0.40)], 0.70, "dark")
    csm_slab([(-0.34, 0.68), (0.34, 0.68), (0.20, 0.98), (-0.20, 0.98)], 0.50, "trim", 0, 0.04)
    vot_oct(-0.32, -0.90, 0.32, 0.12, 0.10, 0.78, "trim", 0, 0.03)
    csm_slab([(-0.22, -0.90), (0.22, -0.90), (0.22, -0.10), (0.12, 0.02), (-0.12, 0.02), (-0.22, -0.10)], 0.84, "glow", 0, 0.02)
    vot_knot(-0.34, 0.34, 0.34, 0.07, -0.38, 2, 0.035)
    csm_box(-1.06, -1.02, 1.06, -0.86, 0.86, "dark", 0, 0.03)


# the commanders' lasting bonuses


def vot_plaits(x, z, k=1.0, y=-0.3, mat="trim", fall=1.0):
    """A beard: three plaits, each with a ring."""
    for dx, l, w in ((-0.27, 0.62, 0.13), (0.27, 0.62, 0.13), (0.0, 0.84, 0.16)):
        l *= fall
        tube([(x + dx * 0.8 * k, y, z, w * 1.1 * k), (x + dx * 1.1 * k, y - 0.06 * k, z - 0.34 * l * k, w * 1.2 * k), (x + dx * k, y, z - 0.80 * l * k, w * 0.8 * k), (x + dx * 0.9 * k, y, z - l * k, 0.02)], mat, 0.8, ribs=6, rib=0.22, n=60)
        blob(x + dx * 1.02 * k, y - 0.06 * k, z - 0.76 * l * k, w * 1.05 * k, w * 0.9 * k, 0.045 * k, "main")


def vot_helm(beard=True):
    """A Kin helmet from the front: a low dome, two round lenses, a snout with vents."""
    blob(0, 0.05, 0.26, 0.60, 0.52, 0.54, "dark", 0, 0.01, 2)
    csm_slab([(-0.11, 0.28), (0.11, 0.28), (0.13, 0.80), (-0.13, 0.80)], 0.24, "main", -0.36, 0.04)
    tube([(-0.60, 0.0, 0.24, 0.08), (-0.34, -0.44, 0.24, 0.10), (0, -0.56, 0.22, 0.10), (0.34, -0.44, 0.24, 0.10), (0.60, 0.0, 0.24, 0.08)], "trim", 1)
    for s in (1, -1):
        blob(0.25 * s, -0.46, 0.02, 0.20, 0.12, 0.17, "dark")
        vot_hoop(0.25 * s, 0.02, 0.17, 0.04, "trim", -0.56)
        blob(0.25 * s, -0.56, 0.02, 0.125, 0.06, 0.125, "glow")
        csm_slab([(0.44 * s, 0.16), (0.68 * s, 0.10), (0.66 * s, -0.34), (0.42 * s, -0.46)], 0.40, "main", -0.12, 0.04)
    csm_slab([(-0.22, -0.12), (0.22, -0.12), (0.30, -0.38), (0.18, -0.56), (-0.18, -0.56), (-0.30, -0.38)], 0.40, "dark", -0.44, 0.05)
    for x in (-0.12, 0.0, 0.12):
        csm_box(x - 0.03, -0.46, x + 0.03, -0.24, 0.10, "trim", -0.64, 0.015)
    if beard:
        vot_plaits(0, -0.52, 0.62, -0.42)


def vot_hearthguard():
    """The Hearthguard's helmet: a round shell, one slit, deep in its collar."""
    csm_slab([(-0.98, -0.98), (0.98, -0.98), (1.0, -0.06), (0.68, 0.40), (0.48, 0.10), (-0.48, 0.10), (-0.68, 0.40), (-1.0, -0.06)], 0.60, "main", 0.45, 0.08)
    for s in (1, -1):
        tube([(0.48 * s, 0.05, 0.12, 0.07), (0.70 * s, 0.05, 0.42, 0.08), (1.02 * s, 0.05, -0.06, 0.075), (1.02 * s, 0.05, -0.90, 0.07)], "trim", 1)
    blob(0, 0.0, 0.10, 0.60, 0.52, 0.62, "dark", 0, 0.01, 4)
    csm_box(-0.44, 0.04, 0.44, 0.20, 0.20, "trim", -0.46, 0.04)
    csm_box(-0.36, 0.075, 0.36, 0.165, 0.20, "glow", -0.52, 0.02)
    csm_slab([(-0.30, 0.0), (0.30, 0.0), (0.38, -0.34), (0.22, -0.58), (-0.22, -0.58), (-0.38, -0.34)], 0.36, "main", -0.40, 0.05)
    for z in (-0.16, -0.30, -0.44):
        csm_box(-0.18, z - 0.03, 0.18, z + 0.03, 0.12, "dark", -0.58, 0.015)
    csm_slab([(-0.09, 0.22), (0.09, 0.22), (0.11, 0.70), (-0.11, 0.70)], 0.24, "trim", -0.38, 0.03)
    vot_knot(-0.62, 0.62, -0.80, 0.08, 0.10, 3, 0.04)


def vot_crest():
    """The Weavefield Crest: a fan of steel over the shoulders, a field between its ribs."""
    vot_hoop(0, -0.40, 0.98, 0.035, "glow", 0.20, 1.24, 8, 172)
    vot_hoop(0, -0.40, 0.74, 0.030, "glow", 0.20, 0.96, 8, 172)
    for a in (-66, -33, 0, 33, 66):
        w = math.radians(a)
        c, s = math.cos(w), math.sin(w)

        def at(u, v):
            return s * u + c * v, -0.44 + c * u - s * v
        l = 1.34 - 0.18 * abs(a) / 66
        csm_slab([at(0.10, -0.10), at(0.10, 0.10), at(l * 0.75, 0.13), at(l, 0), at(l * 0.75, -0.13)], 0.16, "main" if a % 66 == 0 else "dark", 0, 0.03)
        x, z = at(l * 0.72, 0)
        blob(x, -0.10, z, 0.07, 0.05, 0.07, "glow")
    vot_ngon(0, -0.46, 0.44, 6, 0.40, "dark", -0.10, 0, 0.05)
    vot_ngon(0, -0.46, 0.30, 6, 0.50, "trim", -0.10, 0, 0.04)
    blob(0, -0.36, -0.46, 0.17, 0.08, 0.17, "glow")
    vot_oct(-0.62, -0.98, 0.62, -0.76, 0.08, 0.50, "trim")


def vot_vengeance():
    """The weight of vengeance: a hammer comes down on an anvil."""
    csm_slab([(-0.74, -0.18), (0.62, -0.18), (0.98, -0.30), (0.62, -0.46), (0.26, -0.50), (0.26, -0.72), (0.50, -0.98), (-0.50, -0.98), (-0.26, -0.72), (-0.26, -0.50), (-0.74, -0.46)], 0.56, "dark", 0.1)
    csm_box(-0.76, -0.22, 0.60, -0.12, 0.64, "trim", 0.1, 0.03)

    def ham():
        vot_haft(-1.15, 0.0, 0.075)
        vot_hammer_head(0.80, 0.10)
    placed(ham, -0.20, 0.50, 0.92, -68, -0.2)
    for a, l in ((8, 0.62), (32, 0.50), (150, 0.50), (172, 0.62), (-14, 0.40), (194, 0.40)):
        w = math.radians(a)
        tube([(-0.12 + 0.28 * math.cos(w), -0.4, -0.10 + 0.10 * math.sin(w), 0.075), (-0.12 + (0.28 + l) * math.cos(w), -0.4, -0.10 + (0.10 + l) * math.sin(w), 0.004)], "ember", 1, n=8)


def vot_grit():
    """Einhyr grit: an armoured fist, closed, that holds."""
    vot_oct(-0.46, -1.0, 0.46, -0.44, 0.10, 0.60)
    csm_box(-0.56, -0.56, 0.56, -0.38, 0.72, "trim", 0, 0.04)
    vot_knot(-0.40, 0.40, -0.78, 0.08, -0.34, 2, 0.04)
    vot_oct(-0.56, -0.38, 0.56, 0.46, 0.16, 0.56)
    for i, x in enumerate((-0.42, -0.14, 0.14, 0.42)):
        vot_oct(x - 0.135, -0.02, x + 0.135, 0.62 - 0.05 * abs(i - 1.5), 0.07, 0.40, "main", -0.26, 0.05)
        vot_oct(x - 0.12, -0.24, x + 0.12, 0.02, 0.05, 0.34, "dark", -0.32, 0.04)
        blob(x, -0.48, 0.44, 0.055, 0.04, 0.055, "glow")
    csm_slab([(0.62, -0.22), (0.62, 0.10), (0.10, 0.0), (0.0, -0.14), (0.10, -0.30)], 0.30, "main", -0.52, 0.05)
    for a in (40, 65, 90, 115, 140):
        w = math.radians(a)
        tube([(0.74 * math.cos(w), 0.2, 0.10 + 0.70 * math.sin(w), 0.06), (1.06 * math.cos(w), 0.2, 0.10 + 1.0 * math.sin(w), 0.004)], "glow", 1, n=6)


def vot_wheel():
    """A magna-coil disc, as under a trike: steel, spokes, light round the rim."""
    vot_hoop(0, 0, 0.70, 0.15, "dark")
    vot_hoop(0, 0, 0.52, 0.055, "glow", -0.10)
    vot_ngon(0, 0, 0.24, 6, 0.40, "trim")
    for i in range(6):
        w = math.radians(60 * i)
        c, s = math.cos(w), math.sin(w)
        tube([(0.20 * c, 0, 0.20 * s, 0.075), (0.62 * c, 0, 0.62 * s, 0.075)], "main", 1, n=6)
        csm_slab([(0.70 * c - 0.13 * s, 0.70 * s + 0.13 * c), (0.90 * c - 0.10 * s, 0.90 * s + 0.10 * c), (0.90 * c + 0.10 * s, 0.90 * s - 0.10 * c), (0.70 * c + 0.13 * s, 0.70 * s - 0.13 * c)], 0.34, "trim", 0, 0.03)
    blob(0, -0.24, 0, 0.10, 0.06, 0.10, "glow")


def vot_overdrive():
    """Coil Overdrive: the disc runs hot, light and sparks fly back."""
    placed(vot_wheel, -0.20, 0.06, 0.88, 12)
    for z, l, r in ((0.60, 0.72, 0.09), (0.24, 0.52, 0.08), (-0.14, 0.60, 0.09), (-0.50, 0.90, 0.11)):
        x = -0.20 + math.sqrt(max(0.0, 0.66 - (z - 0.06) ** 2))
        tube([(x, 0.2, z, r), (x + l * 0.5, 0.2, z - 0.04, r * 0.7), (x + l, 0.2, z - 0.02, 0.004)], "glow", 1, n=12)
    for x, z, dx, dz in ((-0.30, -0.80, 0.52, -0.16), (-0.10, -0.78, 0.86, 0.02), (-0.44, -0.74, 0.30, -0.30)):
        tube([(x, -0.2, z, 0.06), (x + dx, -0.2, z + dz, 0.004)], "ember", 1, n=8)


def vot_close_claim():
    """Close the claim: a pick driven into the marker stone."""
    csm_slab([(-0.86, -1.0), (0.50, -1.0), (0.56, -0.40), (0.26, 0.06), (-0.30, 0.16), (-0.78, -0.20)], 0.60, "bone", 0.15, 0.07)
    vot_rune(-0.36, -0.50, 0.24, -0.18, 1, "dark", 0.05)
    for pts in ([(0.06, 0.02), (0.12, -0.22), (0.02, -0.42), (0.20, -0.66), (0.12, -0.94)], [(0.02, -0.42), (-0.10, -0.60)]):
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            tube([(x0, -0.17, z0, 0.045), (x1, -0.17, z1, 0.04)], "glow", 1, n=6)

    def pick():
        """Head at the origin, haft down."""
        vot_haft(-1.35, 0.10, 0.075)
        tube([(-0.84, 0, -0.34, 0.01), (-0.54, 0, -0.04, 0.12), (0, 0, 0.12, 0.16), (0.50, 0, 0.0, 0.12), (0.78, 0, -0.24, 0.01)], "dark", 0.9)
        tube([(-0.84, -0.04, -0.34, 0.01), (-0.70, -0.08, -0.18, 0.05), (-0.50, -0.12, -0.02, 0.03)], "glow", 1)
        vot_oct(-0.18, -0.08, 0.18, 0.30, 0.06, 0.40, "main")
    placed(pick, 0.42, 0.62, 0.92, -52, -0.35)


def vot_stubborn():
    """Too stubborn to fall: helmet cracked, eyes still lit."""
    for s in (1, -1):
        csm_slab([(0.40 * s, -0.40), (0.98 * s, -0.30), (1.04 * s, -0.78), (0.52 * s, -1.0)], 0.44, "main", 0.25, 0.06)
    placed(vot_helm, 0.0, 0.12, 0.90)
    for pts in ([(-0.38, 0.84), (-0.22, 0.66), (-0.36, 0.54), (-0.20, 0.38)], [(0.94, -0.36), (0.78, -0.54), (0.90, -0.72)]):
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            tube([(x0, -0.52, z0, 0.05), (x1, -0.52, z1, 0.045)], "ember", 1, n=6)


def vot_grudge():
    """A grudge kept: the open ledger, a line struck out in light."""
    csm_slab([(-0.98, -0.62), (0.98, -0.62), (0.98, 0.62), (-0.98, 0.62)], 0.14, "main", 0.22, 0.05)
    for s in (1, -1):
        csm_slab([(0.03 * s, -0.56), (0.90 * s, -0.50), (0.90 * s, 0.60), (0.03 * s, 0.52)], 0.20, "trim", 0.10, 0.04)
        for i in range(4):
            z = 0.32 - 0.22 * i
            tube([(0.16 * s, -0.02, z, 0.032), ((0.74 - 0.10 * (i % 2)) * s, -0.02, z + 0.03, 0.032)], "dark", 1, n=6)
        for z in (0.56, -0.56):
            vot_ngon(0.92 * s, z, 0.15, 6, 0.30, "dark", 0.14, 0, 0.03)
    tube([(0, 0.0, -0.62, 0.075), (0, 0.0, 0.60, 0.075)], "dark", 1, n=8)
    tube([(-0.92, -0.12, -0.02, 0.02), (-0.46, -0.14, 0.12, 0.085), (-0.10, -0.12, 0.24, 0.01)], "glow", 1)

    def knife():
        csm_slab([(-0.10, 0.0), (0.10, 0.0), (0.10, 0.50), (0.0, 0.72), (-0.10, 0.50)], 0.10, "dark", 0, 0.03)
        csm_box(-0.22, -0.10, 0.22, 0.02, 0.24, "trim", 0, 0.03)
        tube([(0, 0, -0.10, 0.08), (0, 0, -0.52, 0.08)], "main", 1, ribs=5, rib=0.2)
        vot_ngon(0, -0.56, 0.13, 6, 0.22, "trim", 0, 0, 0.03)
    placed(knife, 0.50, 0.40, 1.05, 168, -0.45)


def vot_dust():
    """Dust in their eyes: the trike's disc throws up a wall of it."""
    for i, (x, z, r) in enumerate(((-0.10, -0.62, 0.30), (0.26, -0.42, 0.34), (0.58, -0.10, 0.36), (0.74, 0.32, 0.30), (0.42, 0.26, 0.28), (0.82, -0.52, 0.28), (0.60, 0.68, 0.22), (0.46, -0.76, 0.26), (0.92, 0.74, 0.14))):
        blob(x, 0.15, z, r, r * 0.8, r * 0.9, "trim", 0, 0.24, i + 5)
    placed(vot_wheel, -0.46, -0.24, 0.72, 0, -0.35)
    for x, z in ((0.40, 0.98), (1.02, 0.10), (0.10, 0.10), (0.18, 0.60)):
        blob(x, -0.1, z, 0.06, 0.06, 0.06, "bone", 20, 0.3, 3)


def vot_crew():
    """The Iron-master's crew: three helmets."""
    placed(lambda: vot_helm(False), -0.54, 0.34, 0.58, 0, 0.6)
    placed(lambda: vot_helm(False), 0.54, 0.34, 0.58, 0, 0.6)
    placed(vot_helm, 0, -0.10, 0.82, 0, -0.4)


def vot_weight():
    """The improved graviton shot: a dark weight, rings round it, everything falls in."""
    blob(0, 0, 0, 0.34, 0.34, 0.34, "dark")
    vot_hoop(0, 0, 0.40, 0.045, "glow", -0.05)
    placed(lambda: vot_hoop(0, 0, 0.86, 0.07, "trim", 0, 0.30), 0, 0, 1.0, 28, -0.3)
    placed(lambda: vot_hoop(0, 0, 0.86, 0.07, "main", 0, 0.30), 0, 0, 1.0, -28, -0.2)
    for i in range(8):
        w = math.radians(22.5 + 45 * i)
        c, s = math.cos(w), math.sin(w)
        tube([(1.06 * c, 0, 1.06 * s, 0.004), (0.84 * c - 0.05 * s, 0, 0.84 * s + 0.05 * c, 0.05), (0.58 * c, 0, 0.58 * s, 0.085), (0.50 * c, 0, 0.50 * s, 0.004)], "glow", 1, n=14)


def vot_foresight():
    """The guild's foresight: a surveyor's circle over a seam of light."""
    csm_slab([(-0.92, -0.98), (0.92, -0.98), (0.92, -0.46), (0.40, -0.62), (-0.10, -0.36), (-0.50, -0.56), (-0.92, -0.34)], 0.40, "bone", 0.2, 0.05)
    tube([(-0.88, -0.05, -0.78, 0.04), (-0.40, -0.05, -0.84, 0.07), (0.10, -0.05, -0.72, 0.07), (0.88, -0.05, -0.84, 0.04)], "glow", 1)
    vot_hoop(0, 0.34, 0.50, 0.07, "trim", 0)
    for i in range(12):
        w = math.radians(30 * i)
        l = 0.14 if i % 3 == 0 else 0.08
        tube([(0.44 * math.cos(w), -0.08, 0.34 + 0.44 * math.sin(w), 0.028), ((0.44 - l) * math.cos(w), -0.08, 0.34 + (0.44 - l) * math.sin(w), 0.028)], "dark" if i % 3 else "main", 1, n=4)
    for s in (1, -1):
        csm_slab([(-0.05 * s, 0.92), (0.10 * s, 0.92), (0.50 * s, -0.52), (0.42 * s, -0.56)], 0.12, "main", -0.12, 0.025)
    vot_ngon(0, 0.90, 0.14, 6, 0.26, "trim", -0.12, 0, 0.03)
    blob(0, -0.12, 0.34, 0.15, 0.10, 0.15, "glow")


def vot_weakpoint():
    """Weak point found: a plate, a crack in it, and the mark that shows where."""
    csm_slab([(-0.72, 0.76), (0.72, 0.76), (0.80, 0.0), (0.52, -0.74), (-0.52, -0.74), (-0.80, 0.0)], 0.24, "dark", 0.12, 0.07)
    csm_slab([(-0.56, 0.60), (0.56, 0.60), (0.62, 0.0), (0.40, -0.58), (-0.40, -0.58), (-0.62, 0.0)], 0.30, "main", 0.12, 0.05)
    for a, l in ((70, 0.52), (150, 0.44), (215, 0.50), (300, 0.56), (20, 0.40)):
        w = math.radians(a)
        c, s = math.cos(w), math.sin(w)
        p = [(0.10, 0.02), (0.10 + 0.4 * l * c - 0.06 * s, 0.02 + 0.4 * l * s + 0.06 * c), (0.10 + 0.7 * l * c + 0.05 * s, 0.02 + 0.7 * l * s - 0.05 * c), (0.10 + l * c, 0.02 + l * s)]
        for (x0, z0), (x1, z1), r in zip(p, p[1:], (0.055, 0.045, 0.03)):
            tube([(x0, -0.06, z0, r), (x1, -0.06, z1, r)], "glow", 1, n=5)
    vot_hoop(0.10, 0.02, 0.62, 0.055, "trim", -0.30)
    for a in (0, 90, 180, 270):
        w = math.radians(a)
        tube([(0.10 + 0.40 * math.cos(w), -0.30, 0.02 + 0.40 * math.sin(w), 0.055), (0.10 + 0.84 * math.cos(w), -0.30, 0.02 + 0.84 * math.sin(w), 0.055)], "trim", 1, n=5)


def vot_spectral():
    """The spectral scan: a lens on an arm, rings go out from it."""
    for s in (1, -1):
        csm_slab([(0.20 * s, -0.26 * s), (0.40 * s, -0.12 * s), (0.92 * s, -0.72 * s), (0.70 * s, -0.94 * s)], 0.30, "main", 0.05, 0.05)
    vot_ngon(0, 0, 0.44, 8, 0.44, "dark", 0, 22.5, 0.05)
    vot_ngon(0, 0, 0.36, 8, 0.54, "trim", 0, 22.5, 0.04)
    blob(0, -0.20, 0, 0.26, 0.20, 0.26, "glow")
    blob(0, -0.39, 0, 0.075, 0.04, 0.075, "dark")
    for a in (48, 228):
        for r, w in ((0.66, 0.06), (0.86, 0.055), (1.06, 0.045)):
            vot_hoop(0, 0, r, w, "glow", 0.1, None, a - 36, a + 36)


# stratagems


def vot_barrage():
    """A blocky gunship from the side, bombs falling."""
    csm_slab([(-0.98, 0.28), (-0.72, 0.10), (0.70, 0.10), (0.98, 0.34), (0.98, 0.72), (0.60, 0.72), (0.44, 0.56), (-0.40, 0.62), (-0.80, 0.52)], 0.60, "dark", 0.1, 0.06)
    csm_slab([(-0.42, 0.20), (0.62, 0.20), (0.70, 0.44), (-0.34, 0.48)], 0.72, "main", 0.1, 0.05)
    csm_slab([(-0.86, 0.34), (-0.56, 0.34), (-0.46, 0.52), (-0.74, 0.50)], 0.68, "glow", 0.1, 0.03)
    csm_slab([(0.62, 0.60), (0.98, 0.60), (1.04, 1.02), (0.84, 1.02)], 0.16, "trim", 0.1, 0.03)
    vot_knot(-0.20, 0.52, 0.33, 0.05, -0.28, 3, 0.03)
    for x in (-0.24, 0.40):
        vot_oct(x - 0.22, -0.08, x + 0.22, 0.16, 0.06, 0.50, "trim", 0.1, 0.03)
        blob(x, 0.05, -0.10, 0.15, 0.14, 0.06, "glow")
    for x, z, k in ((-0.52, -0.40, 1.0), (0.06, -0.62, 1.1), (0.62, -0.36, 0.9)):
        tube([(x, -0.3, z + 0.22 * k, 0.05), (x, -0.3, z + 0.14 * k, 0.13 * k), (x, -0.3, z - 0.12 * k, 0.14 * k), (x, -0.3, z - 0.34 * k, 0.01)], "main", 1)
        for s in (1, -1):
            csm_slab([(x + 0.06 * s, z + 0.12 * k), (x + 0.20 * k * s, z + 0.32 * k), (x + 0.06 * s, z + 0.30 * k)], 0.06, "trim", -0.3, 0.015)


def vot_mining_laser():
    """A beam out of the sky bores into rock."""
    tube([(0, 0, 1.10, 0.24), (0, 0, 0.30, 0.20), (0, 0, -0.42, 0.17)], "glow", 1, n=10)
    for z, r in ((0.78, 0.50), (0.44, 0.42), (0.10, 0.34)):
        vot_hoop(0, z, r, 0.055, "trim", 0.05, 0.13, 0, 180)
        vot_hoop(0, z, r, 0.055, "trim", -0.35, 0.13, 180, 360)
    for s in (1, -1):
        csm_slab([(0.16 * s, -0.98), (1.02 * s, -0.98), (1.04 * s, -0.40), (0.70 * s, -0.18), (0.46 * s, -0.44), (0.26 * s, -0.50)], 0.56, "bone", 0.0, 0.07)
        tube([(0.24 * s, -0.30, -0.56, 0.04), (0.42 * s, -0.32, -0.72, 0.045), (0.36 * s, -0.32, -0.90, 0.01)], "ember", 1, n=10)
    csm_box(-0.20, -0.98, 0.20, -0.44, 0.30, "ember", 0.0, 0.03)
    for a, l in ((24, 0.86), (46, 0.74), (68, 0.52), (112, 0.52), (134, 0.74), (156, 0.86)):
        w = math.radians(a)
        tube([(0.10 * math.cos(w), -0.4, -0.42, 0.09), (0.55 * l * math.cos(w), -0.4, -0.42 + 0.60 * l * math.sin(w), 0.05), (l * math.cos(w), -0.4, -0.42 + 0.85 * l * math.sin(w), 0.004)], "ember", 1, n=10)


def vot_ancestor():
    """A bearded face cut in stone."""
    vot_oct(-0.60, -0.30, 0.60, 0.86, 0.20, 0.50, "bone", 0.10, 0.07)
    csm_slab([(-0.66, 0.40), (0.66, 0.40), (0.60, 0.70), (0.0, 0.62), (-0.60, 0.70)], 0.34, "bone", -0.28, 0.06)
    csm_slab([(-0.44, 0.82), (0.44, 0.82), (0.30, 1.06), (-0.30, 1.06)], 0.50, "trim", 0.05, 0.05)
    csm_slab([(-0.10, 0.42), (0.10, 0.42), (0.18, -0.02), (-0.18, -0.02)], 0.36, "bone", -0.40, 0.05)
    for s in (1, -1):
        vot_bar(0.16 * s, 0.48 * s, 0.16, 0.36, 0.20, "dark", -0.12)
        blob(0.31 * s, -0.24, 0.26, 0.13, 0.05, 0.065, "glow")
        tube([(0.04 * s, -0.52, -0.06, 0.09), (0.30 * s, -0.46, -0.14, 0.11), (0.56 * s, -0.34, -0.42, 0.10), (0.60 * s, -0.28, -0.66, 0.02)], "trim", 0.9, ribs=4, rib=0.15)
        csm_slab([(0.52 * s, 0.30), (0.74 * s, 0.24), (0.74 * s, -0.14), (0.52 * s, -0.10)], 0.30, "main", 0.0, 0.04)
    vot_plaits(0, -0.16, 1.02, -0.34, "trim", 0.92)


def vot_reckoning():
    """The Ancestors' reckoning: the stone face in a ray of light."""
    for x0, x1 in ((-0.46, -0.80), (0.46, 0.80), (-0.16, -0.26), (0.16, 0.26)):
        tube([(x0 * 0.6, 0.6, 1.10, 0.05), (x1, 0.6, -0.96, 0.13)], "glow", 0.5, n=6)
    placed(vot_ancestor, 0, -0.06, 0.94)


def vot_eye():
    """The eye of the Ancestors in a ring of runes."""
    vot_hoop(0, 0, 0.92, 0.10, "dark", 0.1)
    vot_hoop(0, 0, 0.78, 0.035, "trim", 0.0)
    for i in range(8):
        w = math.radians(22.5 + 45 * i)
        placed(lambda: vot_rune(0, 0, 0.115, 0, i % 3, "glow", 0.026), 0.92 * math.cos(w), 0.92 * math.sin(w), 1.0, 90 - math.degrees(w), -0.06)
    for s in (1, -1):
        tube([(-0.70, 0, 0.0, 0.03), (-0.36, -0.1, 0.32 * s, 0.10), (0.0, -0.12, 0.43 * s, 0.12), (0.36, -0.1, 0.32 * s, 0.10), (0.70, 0, 0.0, 0.03)], "main", 1)
    blob(0, 0.12, 0, 0.56, 0.20, 0.32, "dark")
    blob(0, -0.08, 0, 0.27, 0.20, 0.27, "glow")
    vot_ngon(0, 0, 0.10, 6, 0.10, "dark", -0.27, 0, 0.01)


def vot_survey():
    """A seismic survey: a probe strikes, waves run through layers of rock."""
    for i, (z, m) in enumerate(((-0.16, "main"), (-0.46, "bone"), (-0.76, "dark"))):
        csm_slab([(-1.0, z - 0.20), (1.0, z - 0.20), (1.0, z + 0.02 + 0.06 * (i % 2)), (0.40, z + 0.08), (-0.10, z), (-0.60, z + 0.07), (-1.0, z)], 0.40, m, 0.10, 0.03)
    for r in (0.34, 0.60, 0.88):
        vot_hoop(0, -0.08, r, 0.05, "glow", -0.18, None, 200, 340)
    vot_oct(-0.30, 0.44, 0.30, 0.84, 0.10, 0.50, "dark")
    csm_box(-0.18, 0.56, 0.18, 0.72, 0.58, "glow", 0, 0.03)
    tube([(0, 0, 0.46, 0.12), (0, 0, 0.10, 0.11), (0, 0, -0.14, 0.01)], "trim", 1, ribs=4, rib=0.2, n=50)
    for s in (1, -1):
        csm_slab([(0.24 * s, 0.56), (0.36 * s, 0.62), (0.80 * s, 0.0), (0.66 * s, -0.04)], 0.16, "trim", 0, 0.03)
    tube([(0, 0, 0.82, 0.06), (0, 0, 1.04, 0.06)], "main", 1, n=6)


def vot_lightning(spots, r=0.10, y=0.1, x0=0.62, z0=0.60, mid=0.16):
    """Bolts away from the middle: (degrees, length, side)."""
    for a, l, k in spots:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))

        def at(u, v):
            return c * (x0 + u) - s * v * k, mid + s * (z0 + u) + c * v * k
        csm_bolt([at(0, 0), at(0.36 * l, 0.13), at(0.45 * l, -0.08), at(l, 0.03)], r, y)


def vot_crest_strike():
    """Hearthguard by teleport crest: the round helmet under a crest, lightning round it."""
    vot_lightning(((90, 0.44, 1), (52, 0.50, -1), (128, 0.50, 1), (16, 0.44, 1), (164, 0.44, -1)))
    vot_hoop(0, -0.04, 0.80, 0.07, "main", 0.40, 0.86, 10, 170)
    placed(vot_hearthguard, 0, -0.18, 0.78, 0, -0.3)


# abilities


def vot_fist_of_light():
    """Ancestral wrath: a fist of light over a stave."""
    tube([(0, 0.05, -1.06, 0.07), (0, 0.05, -0.40, 0.08)], "dark", 1, ribs=6, rib=0.2)
    csm_slab([(-0.16, -0.56), (0.16, -0.56), (0.44, -0.34), (0.40, -0.18), (-0.40, -0.18), (-0.44, -0.34)], 0.34, "trim", 0, 0.04)
    vot_oct(-0.42, -0.14, 0.42, 0.42, 0.12, 0.40, "glow", 0.05, 0.05)
    for x in (-0.33, -0.11, 0.11, 0.33):
        vot_oct(x - 0.10, 0.14, x + 0.10, 0.68, 0.05, 0.36, "glow", -0.18, 0.04)
    csm_slab([(0.50, 0.0), (0.50, 0.24), (0.06, 0.18), (0.0, 0.08), (0.08, -0.04)], 0.24, "glow", -0.42, 0.04)
    for x in (-0.22, 0.0, 0.22):
        csm_box(x - 0.012, 0.16, x + 0.012, 0.64, 0.10, "dark", -0.33, 0.005)
    tube([(0.0, -0.56, -0.02, 0.018), (0.02, -0.56, 0.20, 0.018), (0.46, -0.56, 0.27, 0.018)], "dark", 1, n=12)
    for a, l in ((90, 0.32), (58, 0.36), (122, 0.36), (24, 0.34), (156, 0.34)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        tube([(0.62 * c, 0.1, 0.30 + 0.56 * s, 0.07), ((0.62 + l) * c, 0.1, 0.30 + (0.56 + l) * s, 0.004)], "glow", 1, n=6)


def vot_fist_lightning():
    """The same struck wide: lightning from the stave's head into the ground."""
    csm_slab([(-0.34, 0.50), (0.34, 0.50), (0.46, 0.72), (0.34, 0.96), (-0.34, 0.96), (-0.46, 0.72)], 0.34, "trim", 0, 0.05)
    blob(0, -0.14, 0.73, 0.20, 0.12, 0.18, "glow")
    for pts in ([(0.0, 0.52), (-0.16, 0.20), (0.10, 0.04), (-0.08, -0.40), (0.04, -0.94)], [(-0.24, 0.50), (-0.56, 0.18), (-0.38, 0.02), (-0.78, -0.62)], [(0.24, 0.50), (0.56, 0.18), (0.38, 0.02), (0.78, -0.62)], [(-0.08, -0.40), (-0.36, -0.86)], [(0.10, 0.04), (0.36, -0.42), (0.34, -0.86)]):
        csm_bolt(pts, 0.12, -0.1)


def vot_storm():
    """The storm of the Fane: lightning turns round a carved pillar."""
    vot_oct(-0.22, -0.98, 0.22, 0.52, 0.06, 0.40, "bone")
    csm_slab([(-0.32, 0.48), (0.32, 0.48), (0.20, 0.82), (-0.20, 0.82)], 0.46, "trim", 0, 0.04)
    for z, kind in ((0.20, 0), (-0.24, 1), (-0.66, 2)):
        vot_rune(0, z, 0.13, -0.24, kind, "glow", 0.035)
    for r, z, rz, a0, a1, y in ((0.86, 0.10, 0.34, 200, 345, -0.4), (0.70, -0.44, 0.26, 190, 330, -0.4), (0.86, 0.10, 0.34, 20, 160, 0.4), (0.70, -0.44, 0.26, 15, 150, 0.4)):
        vot_hoop(0, z, r, 0.075, "glow", y, rz, a0, a1)
    for s in (1, -1):
        csm_bolt([(0.84 * s, 0.10), (0.68 * s, 0.38), (0.89 * s, 0.49), (0.65 * s, 0.98)], 0.075, 0.0)
        csm_bolt([(0.66 * s, -0.44), (0.90 * s, -0.62), (0.76 * s, -0.94)], 0.075, 0.0)


def vot_echo():
    """The interface echo: a face of light speaks out of the machine, and again."""
    for r in (1.0, 0.74):
        vot_hoop(0, 0, r, 0.05, "glow", 0.30, None, 118, 242)
        vot_hoop(0, 0, r, 0.05, "glow", 0.30, None, -62, 62)
    vot_oct(-0.44, -0.86, 0.44, 0.86, 0.16, 0.40, "dark")
    vot_oct(-0.33, -0.64, 0.33, 0.72, 0.12, 0.46, "main")
    for s in (1, -1):
        blob(0.15 * s, -0.26, 0.30, 0.10, 0.05, 0.065, "glow")
        tube([(0.03 * s, -0.27, -0.04, 0.04), (0.18 * s, -0.27, -0.12, 0.05), (0.24 * s, -0.27, -0.36, 0.01)], "glow", 1, n=12)
    tube([(0, -0.27, -0.12, 0.06), (0, -0.27, -0.50, 0.01)], "glow", 1, n=8)
    tube([(0, -0.27, 0.32, 0.03), (0, -0.28, 0.06, 0.045)], "glow", 1, n=6)
    csm_box(-0.52, -0.98, 0.52, -0.80, 0.52, "trim", 0, 0.03)


def vot_ward():
    """The Grimnyr's ward: a shield with his mark, light behind it."""
    for a in range(15, 360, 30):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        tube([(0.74 * c, 0.3, 0.02 + 0.80 * s, 0.06), (1.02 * c, 0.3, 0.02 + 1.06 * s, 0.004)], "glow", 1, n=6)
    placed(vot_shield, 0, 0.04, 0.94)
    vot_rune(0, 0.02, 0.30, -0.26, 0, "glow", 0.055)


def vot_ward_fury():
    """The Ancestors' fury in the ward: the stone face in lightning."""
    vot_lightning(((90, 0.34, 1), (44, 0.52, -1), (136, 0.52, 1), (2, 0.50, 1), (178, 0.50, -1), (-38, 0.50, -1), (218, 0.50, 1)), 0.10, 0.2, 0.50, 0.58, 0.06)
    placed(vot_ancestor, 0, -0.02, 0.80, 0, -0.2)


def vot_oathguard():
    """The Champion and his oathguard."""
    placed(vot_hearthguard, -0.54, -0.36, 0.46, 0, 0.4)
    placed(vot_hearthguard, 0.54, -0.36, 0.46, 0, 0.4)
    placed(vot_crest, 0, 0.36, 0.66, 0, 0.8)
    placed(vot_hearthguard, 0, -0.20, 0.72, 0, -0.4)


def vot_oathguard_hard():
    """Unyielding: the helmet before the shield."""
    placed(vot_shield, 0, 0.02, 1.12, 0, 0.6)
    placed(vot_hearthguard, 0, -0.06, 0.60, 0, -0.3)


def vot_kinship():
    """Kinship: two links of one chain, a light where they meet."""
    vot_hoop(0, 0, 1.0, 0.05, "glow", 0.45)
    for s, m in ((1, "main"), (-1, "dark")):
        x = 0.30 * s
        out = [(x + 0.52 * math.cos(math.radians(22.5 + 45 * i)), 0.52 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
        for i in range(8):
            (x0, z0), (x1, z1) = out[i], out[(i + 1) % 8]
            back = (s > 0) == ((z0 + z1) / 2 > 0)  # each passes over the other once
            y = 0.22 if back else -0.22
            tube([(x0, y, z0, 0.15), ((x0 + x1) / 2, y, (z0 + z1) / 2, 0.15), (x1, y, z1, 0.15)], m, 1, n=8, ring=8)
            blob(x1, y, z1, 0.155, 0.155, 0.155, m)
    blob(0, -0.20, 0, 0.15, 0.12, 0.15, "glow")


def vot_riders():
    """The Trailmaster's crew: his helmet over two trikes' discs."""
    placed(vot_wheel, -0.56, -0.40, 0.56, 0, 0.3)
    placed(vot_wheel, 0.56, -0.40, 0.56, 0, 0.3)
    placed(vot_helm, 0, 0.16, 0.84, 0, -0.3)
