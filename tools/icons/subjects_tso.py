# Thousand Sons: sickle swords, single eyes, feathers, scarabs, tall striped crests; warp fire that curls like horn.
# Everything else in the pack takes the Chaos sculpts (csm_...), one the Daemons', one the Guard's, in this pack's colours.


def tso_eye(x=0.0, z=0.0, k=1.0, y=0.0, turn=0.0, lid="trim"):
    """The single eye: a gold lid with drawn-out corners, a burning iris, a slit."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    at = lambda u, v: (x + (u * c - v * s) * k, z + (u * s + v * c) * k)
    for d in (1, -1):
        pts = [(-1.0, -0.06), (-0.62, 0.26 * d), (0.0, 0.46 * d), (0.62, 0.26 * d), (1.0, 0.06)]
        tube([(at(u, v)[0], y - 0.10 * k, at(u, v)[1], r * k) for (u, v), r in zip(pts, (0.02, 0.10, 0.13, 0.10, 0.02))], lid, 0.9)
    blob(x, y + 0.04 * k, z, 0.72 * k, 0.10 * k, 0.38 * k, "dark", -turn)
    blob(x, y - 0.06 * k, z, 0.32 * k, 0.12 * k, 0.34 * k, "glow")
    blob(x, y - 0.18 * k, z, 0.07 * k, 0.05 * k, 0.26 * k, "dark", -turn)


def tso_curl(x, z, a, l, r, bend=0.5, y=0.0, mat="glow"):
    """A tongue of warp fire: goes off at a degrees and curls round at its end."""
    w = math.radians(a)
    c, s = math.cos(w), math.sin(w)
    pts = [(0, 0, 0.55), (0.30, 0.10 * bend, 1.0), (0.62, -0.06 * bend, 0.82), (0.92, 0.12 * bend, 0.50), (1.02, 0.42 * bend, 0.28), (0.86, 0.56 * bend, 0.02)]
    tube([(x + (u * c - v * s) * l, y, z + (u * s + v * c) * l, max(q * r, 0.004)) for u, v, q in pts], mat, 0.8, n=48)


def tso_khopesh():
    """A sickle sword, point up, its edge to the left."""
    tube([(0, 0, -1.0, 0.075), (0, 0, -0.42, 0.075)], "dark", 1, ribs=6, rib=0.22, n=60)
    blob(0, 0, -1.02, 0.11, 0.11, 0.11, "trim")
    for s in (1, -1):
        tube([(0, 0, -0.38, 0.09), (0.18 * s, 0, -0.36, 0.08), (0.32 * s, 0, -0.24, 0.004)], "trim", 1)
    tube([(0, 0, -0.38, 0.085), (0.02, 0, -0.02, 0.09), (0.0, 0, 0.16, 0.10)], "bone", 0.5, edge=0.3)
    tube([(0.0, 0, 0.10, 0.10), (-0.16, 0, 0.26, 0.15), (-0.26, 0, 0.50, 0.17), (-0.14, 0, 0.78, 0.14), (0.12, 0, 0.93, 0.08), (0.30, 0, 0.90, 0.004)], "bone", 0.35, edge=0.4, n=60)
    tube([(0.02, -0.07, -0.30, 0.025), (0.02, -0.07, 0.10, 0.028), (-0.14, -0.08, 0.36, 0.03), (-0.13, -0.08, 0.62, 0.028), (0.02, -0.07, 0.82, 0.01)], "glow", 1, n=40, ring=10)


def tso_sgt_plasma():
    """The Aspiring Sorcerer's khopesh and plasma pistol."""
    placed(tso_khopesh, 0.34, 0.08, 1.0, -26, 0.4)
    placed(csm_pistol_warpfire, -0.26, -0.32, 0.66, 0, -0.5)


def tso_sgt_flame():
    """The Aspiring Sorcerer's khopesh and hand flamer."""
    placed(tso_khopesh, 0.34, 0.08, 1.0, -26, 0.4)

    def flamer():
        csm_slab([(-0.40, -0.12), (0.62, -0.12), (0.70, 0.30), (-0.40, 0.34)], 0.40)
        csm_box(-0.36, 0.26, 0.62, 0.38, 0.46, "trim", 0, 0.03)
        csm_slab([(0.30, -0.10), (0.64, -0.10), (0.84, -0.74), (0.50, -0.78)], 0.30, "dark")
        csm_nozzle(-0.62, 0.12, 0.8)
        for a, l, b in ((178, 0.86, 0.5), (158, 0.70, -0.6), (200, 0.66, 0.6)):
            tso_curl(-0.62, 0.12, a, l, 0.17, b)
        blob(-0.02, 0, -0.26, 0.26, 0.22, 0.20, "dark")
        csm_ring(-0.02, 0.22, 0.04, "trim", -0.26)
    placed(flamer, 0.0, -0.32, 0.74, 22, -0.5)


def tso_staff_head():
    """Two horns that curl round a burning eye, at (0, 0)."""
    for s in (1, -1):
        tube([(0.03 * s, 0, -0.42, 0.09), (0.40 * s, 0, -0.26, 0.12), (0.52 * s, 0, 0.12, 0.10), (0.34 * s, 0, 0.46, 0.07), (0.12 * s, 0, 0.44, 0.045), (0.14 * s, 0, 0.30, 0.004)], "trim", 0.9, n=60)
    blob(0, -0.02, 0.0, 0.25, 0.20, 0.25, "glow")
    blob(0, -0.22, 0.0, 0.05, 0.04, 0.17, "dark")


def tso_feather(x, z, a, l, w=0.11, y=0.0, mat="main"):
    """A long feather from (x, z) towards a degrees, its shaft gold."""
    t = math.radians(a)
    c, s = math.cos(t), math.sin(t)
    at = lambda u, v: (x + u * c - v * s, z + u * s + v * c)
    tube([(at(u * l, b)[0], y, at(u * l, b)[1], r * w) for u, b, r in ((0, 0, 0.35), (0.30, 0.02, 0.90), (0.70, 0.0, 1.0), (0.92, -0.03, 0.62), (1.0, -0.05, 0.03))], mat, 0.35, edge=0.3)
    tube([(at(u * l, b)[0], y - 0.05, at(u * l, b)[1], r) for u, b, r in ((0, 0, 0.026), (0.5, 0.01, 0.022), (0.93, -0.03, 0.006))], "trim", 1, n=12, ring=8)


def tso_change_staff():
    """The Lord of Change's staff: horned head, feathers, the eye in it."""
    def one():
        tube([(0, 0, -1.16, 0.055), (0, 0, 0.10, 0.07)], "dark", 1, ribs=12, rib=0.18, n=80)
        csm_spike(0, -1.10, 0, -0.22, 0.09)
        placed(tso_staff_head, 0, 0.52, 1.05)
        csm_box(-0.13, -0.02, 0.13, 0.10, 0.26, "trim", 0, 0.03)
        for a, l in ((-128, 0.52), (-106, 0.62), (-74, 0.62), (-52, 0.52)):
            tso_feather(0, 0.0, a, l, 0.10, -0.12)
    placed(one, 0.14, 0.02, 0.92, -28)


def tso_lance():
    """The cabal's warp lance: a horned staff head that sends one straight beam."""
    def head():
        placed(tso_staff_head, 0, 0, 1.15, -90)
        tube([(0.40, 0, 0, 0.09), (1.30, 0, 0, 0.075)], "dark", 1, ribs=9, rib=0.2, n=80)
        csm_ring(0.52, 0.14, 0.06)
        blob(1.32, 0, 0, 0.12, 0.10, 0.12, "trim")
    placed(head, 0.62, 0, 1.0)
    tube([(0.50, 0.05, 0, 0.14), (-0.40, 0.05, 0, 0.12), (-1.40, 0.05, 0, 0.09), (-1.96, 0.05, 0, 0.004)], "glow", 1)
    for k, r in ((1, 0.28), (-1, 0.28)):
        pts = [(0.20 - 1.75 * i / 24, -0.02 - 0.12 * math.cos(i * 0.72), k * r * (1 - i / 30) * math.sin(i * 0.72), 0.045 * (1 - i / 26)) for i in range(25)]
        tube(pts, "main" if k > 0 else "trim", 1, n=120, ring=10)


def tso_witchfire():
    """Witchfire: a gauntlet, palm up, with blue fire standing in it."""
    csm_slab([(-0.30, -1.0), (0.30, -1.0), (0.36, -0.66), (-0.36, -0.66)], 0.44)
    csm_box(-0.42, -0.74, 0.42, -0.60, 0.52, "trim", 0, 0.03)
    plate([(-0.34, -0.62), (0.34, -0.62), (0.46, -0.32), (0.20, -0.22), (-0.20, -0.22), (-0.46, -0.32)], 0.20, "main", -0.05, 0.20)
    for s in (1, -1):
        for x0, x1, x2, h, y in ((0.36, 0.72, 0.62, 0.22, -0.10), (0.22, 0.46, 0.40, 0.02, -0.30)):
            tube([(x0 * s, y, -0.36, 0.11), (x1 * s, y - 0.04, -0.22, 0.10), (x1 * 1.06 * s, y - 0.04, h * 0.4, 0.085), (x2 * s, y, h + 0.10, 0.02)], "main", 1)
            blob(x1 * s, y - 0.10, -0.20, 0.09, 0.07, 0.09, "trim")
    for x, a, l, r, b in ((0.0, 92, 1.12, 0.26, 0.35), (-0.14, 116, 0.84, 0.17, 0.6), (0.16, 66, 0.82, 0.17, -0.6)):
        tso_curl(x, -0.16, a, l, r, b, 0.08)


def tso_scarab(k=1.0):
    """A scarab from above, its shell split."""
    for s in (1, -1):
        plate([(0.02 * s, 0.22), (0.30 * s, 0.24), (0.42 * s, -0.10), (0.30 * s, -0.52), (0.03 * s, -0.66)][::s], 0.22, "main", -0.10, 0.08)
        for z, z1, x1 in ((0.26, 0.52, 0.62), (-0.04, -0.02, 0.74), (-0.34, -0.60, 0.60)):
            tube([(0.26 * s, 0, z, 0.06), (x1 * 0.9 * s, 0, (z + z1) / 2 + 0.06, 0.055), (x1 * s, 0, z1, 0.03)], "trim", 1)
    csm_slab([(-0.34, 0.24), (0.34, 0.24), (0.24, 0.46), (-0.24, 0.46)], 0.36, "trim", -0.05, 0.05)
    blob(0, -0.10, 0.52, 0.18, 0.16, 0.14, "dark")
    tube([(0, -0.34, 0.20, 0.02), (0, -0.36, -0.20, 0.035), (0, -0.28, -0.62, 0.01)], "glow", 1, ring=10)


def tso_wards():
    """Warp-Fed Wards: a winged scarab that lifts a burning disc."""
    placed(tso_scarab, 0, -0.30, 0.86, 0, -0.2)
    blob(0, -0.05, 0.60, 0.26, 0.12, 0.26, "glow")
    tube([(0.31 * math.cos(2 * math.pi * i / 16), -0.02, 0.60 + 0.31 * math.sin(2 * math.pi * i / 16), 0.05) for i in range(17)], "trim", 1, n=64)
    for s in (1, -1):
        for a, l in ((58, 0.98), (36, 1.0), (14, 0.92), (-8, 0.78)):
            tso_feather(0.20 * s, -0.22, a if s > 0 else 180 - a, l * 0.92, 0.13, 0.10 + 0.0015 * a, "main" if a in (58, 14) else "bone")


def tso_plate():
    """Ensorcelled Plate: a breastplate, runes burning in it, a scarab for its clasp."""
    out = [(0.0, 0.48), (0.16, 0.52), (0.27, 0.82), (0.58, 0.74), (0.55, 0.46), (0.60, 0.30), (0.80, 0.18), (0.74, -0.22), (0.58, -0.58), (0.32, -0.78), (0.0, -0.88)]
    whole = out + [(-x, z) for x, z in out[-2:0:-1]]
    csm_slab([(x * 1.10, z * 1.10 - 0.01) for x, z in whole], 0.30, "trim", 0.10, 0.05)
    csm_slab(whole, 0.40, "main", 0.0, 0.07)
    placed(tso_scarab, 0, 0.12, 0.42, 0, -0.30)
    for s in (1, -1):
        for pts in ([(0.34, 0.62), (0.40, 0.30), (0.60, 0.10), (0.56, -0.18)], [(0.12, -0.34), (0.34, -0.28), (0.46, -0.44), (0.30, -0.60)], [(0.0, -0.44), (0.12, -0.58), (0.0, -0.74)]):
            for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
                tube([(x0 * s, -0.22, z0, 0.036), (x1 * s, -0.22, z1, 0.036)], "glow", 1, n=6, ring=10)


def tso_blade():
    """Warp-Charged Blade: a khopesh in curling fire."""
    placed(tso_khopesh, 0.06, 0.02, 1.0, 0, -0.35)
    for x, z, a, l, r, b in ((0.16, -0.36, 62, 1.02, 0.16, -0.6), (-0.16, -0.40, 122, 1.0, 0.16, 0.6), (0.22, -0.44, 28, 0.72, 0.13, 0.7), (-0.22, -0.46, 156, 0.72, 0.13, -0.7), (0.0, -0.20, 90, 1.12, 0.20, -0.4)):
        tso_curl(x, z, a, l, r, b, 0.20)


def tso_talons():
    """Talons of Change: a bird's foot coming down, claws lit."""
    tube([(0.10, 0.05, 1.0, 0.24), (0.04, 0.0, 0.58, 0.18), (0.0, 0, 0.26, 0.22)], "main", 1, ribs=5, rib=0.14)
    blob(0, -0.02, 0.18, 0.30, 0.26, 0.24, "main")
    for x1, x2, z2, y in ((-0.58, -0.78, -0.42, -0.10), (-0.10, -0.16, -0.62, -0.34), (0.48, 0.70, -0.44, -0.10)):
        tube([(x1 * 0.3, y * 0.6, 0.14, 0.15), (x1 * 0.9, y, 0.10, 0.14), (x2, y - 0.05, -0.12, 0.13), (x2, y - 0.05, z2 * 0.7, 0.11)], "main", 1, ribs=5, rib=0.18, n=60)
        tube([(x2, y - 0.06, z2 * 0.62, 0.12), (x2 * 0.98, y - 0.08, z2 - 0.06, 0.09), (x2 * 0.62, y - 0.06, z2 - 0.42, 0.004)], "glow", 0.8, edge=0.3)
        csm_ring_at = [(x2 + 0.13 * math.cos(2 * math.pi * i / 10), y - 0.05 + 0.13 * math.sin(2 * math.pi * i / 10), z2 * 0.62, 0.035) for i in range(11)]
        tube(csm_ring_at, "trim", 1, n=30, ring=10)
    for s, a in ((1, 118), (1, 60), (-1, 90)):
        tso_feather(0.08 + 0.10 * math.cos(math.radians(a)), 0.60, a, 0.50, 0.11, -0.22, "bone" if s < 0 else "main")


def tso_wing(s):
    for a, l, m in ((74, 1.06, "main"), (56, 1.14, "bone"), (38, 1.10, "main"), (20, 0.98, "bone"), (2, 0.80, "main"), (-16, 0.60, "bone")):
        tso_feather(0.14 * s, -0.22, a if s > 0 else 180 - a, l, 0.14, 0.10 + 0.002 * a, m)
    tube([(0.06 * s, -0.10, -0.26, 0.11), (0.26 * s, -0.10, 0.06, 0.12), (0.36 * s, -0.08, 0.42, 0.08), (0.46 * s, -0.05, 0.74, 0.004)], "trim", 0.9)


def tso_onslaught():
    """Winged Onslaught: a daemon bird stoops, wings up, beak first."""
    for s in (1, -1):
        tso_wing(s)
    blob(0, -0.20, -0.22, 0.25, 0.24, 0.30, "main")
    for s in (1, -1):
        blob(0.13 * s, -0.42, -0.24, 0.075, 0.05, 0.05, "glow", 24 * s)
        tube([(0.05 * s, -0.40, -0.12, 0.04), (0.18 * s, -0.40, -0.12, 0.05), (0.30 * s, -0.24, 0.06, 0.004)], "trim", 1)
    tube([(0, -0.36, -0.34, 0.17), (0, -0.44, -0.58, 0.13), (0.03, -0.42, -0.84, 0.06), (0.07, -0.38, -1.0, 0.004)], "trim", 0.9, edge=0.2)


def tso_hourglass():
    """Death Foreseen: a skull waits in the glass, the sand is burning."""
    for z in (0.86, -0.86):
        csm_box(-0.62, z - 0.10, 0.62, z + 0.10, 0.70, "trim", 0, 0.04)
        for s in (1, -1):
            csm_spike(0.56 * s, z, 0.26 * s, 0.12 if z > 0 else -0.12, 0.09)
    for s in (1, -1):
        tube([(0.52 * s, -0.10, -0.80, 0.055), (0.56 * s, -0.10, 0, 0.075), (0.52 * s, -0.10, 0.80, 0.055)], "main", 1, ribs=5, rib=0.3, n=60)
    csm_skull(0, 0.42, 0.40, -0.10, "glow")
    tube([(0, 0, 0.12, 0.26), (0, 0, 0.02, 0.07), (0, 0, -0.10, 0.035), (0, 0, -0.36, 0.035)], "glow", 1)
    tube([(0, 0, -0.26, 0.02), (0, 0, -0.46, 0.17), (0, 0, -0.76, 0.42)], "glow", 1)
    for k in (1, -1):
        for s in (1, -1):
            tube([(0.07 * s, -0.05, 0, 0.035), (0.30 * s, -0.05, 0.22 * k, 0.035), (0.44 * s, -0.05, 0.50 * k, 0.035), (0.44 * s, -0.05, 0.78 * k, 0.035)], "bone", 1, ring=10)


def tso_shears():
    """Thread Cut Short: a thread of light, shears closing on it."""
    def half(s):
        tube([(0, 0, 0, 0.12), (0.12 * s, 0, 0.36, 0.14), (0.20 * s, 0, 0.74, 0.09), (0.20 * s, 0, 1.0, 0.004)], "bone", 0.4, edge=0.4)
        tube([(0, 0, 0.02, 0.10), (-0.14 * s, 0, -0.26, 0.085)], "trim", 1, n=8)
        tube([(-0.30 * s + 0.21 * math.cos(2 * math.pi * i / 14), 0, -0.48 + 0.25 * math.sin(2 * math.pi * i / 14), 0.075) for i in range(15)], "trim", 1, n=60)
    placed(lambda: half(1), 0.0, -0.12, 1.0, 16, -0.20)
    placed(lambda: half(-1), 0.0, -0.12, 1.0, -16, -0.32)
    blob(0, -0.46, -0.12, 0.11, 0.08, 0.11, "dark")
    tube([(-1.0, 0.05, 0.22, 0.055), (-0.62, 0.05, 0.40, 0.06), (-0.30, 0.05, 0.40, 0.06), (-0.10, 0.05, 0.44, 0.02)], "glow", 1)
    tube([(1.0, 0.05, 0.50, 0.055), (0.66, 0.05, 0.34, 0.06), (0.34, 0.05, 0.44, 0.06), (0.20, 0.05, 0.28, 0.05), (0.26, 0.05, 0.12, 0.004)], "glow", 1)


def tso_victory():
    """Victory Foreseen: the eye in a wreath."""
    for s in (1, -1):
        tube([(0.06 * s, 0.05, -0.84, 0.05), (0.62 * s, 0.05, -0.56, 0.05), (0.84 * s, 0.05, 0.06, 0.045), (0.60 * s, 0.05, 0.70, 0.02)], "trim", 1)
        for i in range(8):
            t = math.radians(-74 + 19 * i)
            x, z = 0.80 * math.cos(t), 0.80 * math.sin(t) - 0.02
            for d in (34, -30):
                a = math.radians(math.degrees(t) + 90 + d)
                l = 0.30 - 0.012 * i
                tube([(x * s, -0.04, z, 0.03), ((x + l * 0.55 * math.cos(a)) * s, -0.10, z + l * 0.55 * math.sin(a), 0.075), ((x + l * math.cos(a)) * s, -0.06, z + l * math.sin(a), 0.004)], "trim", 0.5)
    tso_eye(0, 0.0, 0.62, -0.15)
    for a in (60, 90, 120):
        w = math.radians(a)
        tube([(0.40 * math.cos(w), -0.05, 0.40 * math.sin(w), 0.05), (0.62 * math.cos(w), -0.05, 0.66 * math.sin(w), 0.004)], "glow", 1, n=8)


def tso_helmet():
    """A Scarab Occult helmet: a grille, burning eyes, the tall striped crest falling to both sides."""
    for s in (1, -1):
        for i in range(6):  # the striped cloth of iron
            z = 0.42 - 0.24 * i
            w = 0.50 + 0.075 * i
            csm_slab([(0.26 * s, z + 0.14), ((w - 0.02) * s, z + 0.08), ((w + 0.06) * s, z - 0.15), (0.30 * s, z - 0.10)], 0.34 - 0.02 * i, "main" if i % 2 else "trim", 0.10, 0.035)
        tube([(0.10 * s, 0.05, 0.62, 0.16), (0.22 * s, 0.05, 0.86, 0.13), (0.50 * s, 0.05, 1.0, 0.07), (0.66 * s, 0.05, 0.90, 0.004)], "trim", 0.8)
    blob(0, 0, 0.22, 0.42, 0.40, 0.48, "main")
    csm_slab([(-0.34, 0.14), (0.34, 0.14), (0.28, -0.34), (0.12, -0.52), (-0.12, -0.52), (-0.28, -0.34)], 0.40, "main", -0.26, 0.06)
    csm_box(-0.42, 0.34, 0.42, 0.46, 0.30, "trim", -0.28, 0.03)
    for s in (1, -1):
        blob(0.17 * s, -0.46, 0.18, 0.125, 0.06, 0.065, "glow", 14 * s)
        tube([(0.03 * s, -0.46, 0.27, 0.035), (0.20 * s, -0.48, 0.30, 0.045), (0.36 * s, -0.40, 0.24, 0.02)], "trim", 1)
    for x in (-0.18, -0.09, 0.0, 0.09, 0.18):
        tube([(x, -0.48, 0.0, 0.028), (x * 0.8, -0.50, -0.36, 0.028)], "dark", 1, n=8, ring=10)
    tube([(0, -0.34, 0.44, 0.10), (0, -0.36, 0.66, 0.12), (0, -0.20, 0.90, 0.08), (0, -0.05, 1.08, 0.004)], "trim", 0.8, edge=0.2)
    blob(0, -0.48, 0.52, 0.08, 0.06, 0.10, "glow")


def tso_occult():
    """Scarabs from the Warp: the helmet in the high collar of the heavy armour."""
    csm_slab([(-0.98, -0.98), (0.98, -0.98), (0.96, -0.30), (0.62, -0.02), (-0.62, -0.02), (-0.96, -0.30)], 0.50, "main", 0.45, 0.08)
    for s in (1, -1):
        tube([(0.60 * s, 0.10, -0.06, 0.07), (0.98 * s, 0.10, -0.30, 0.08), (1.0 * s, 0.10, -0.94, 0.07)], "trim", 1)
    placed(tso_helmet, 0, 0.06, 0.88, 0, -0.35)
    placed(tso_scarab, 0, -0.80, 0.26, 0, -0.95)


def tso_storm():
    """Crimson Storm: the king's one eye, lightning breaking out of it."""
    tso_eye(0, 0, 0.66, -0.25)
    for a, k in ((90, 1), (48, -1), (132, 1), (-90, -1), (-48, 1), (-132, -1)):
        w = math.radians(a)
        c, s = math.cos(w), math.sin(w)
        at = lambda u, v: (c * u - s * v * k, s * u + c * v * k)
        csm_bolt([at(0.34, 0), at(0.60, 0.15), at(0.64, -0.09), at(1.05, 0.04)], 0.10, 0.0)
        csm_bolt([at(0.60, 0.15), at(0.86, 0.30)], 0.05, 0.0)


def tso_threads():
    """Threads of Fate: a clawed hand, the threads running through its fingers."""
    csm_slab([(-0.30, -1.0), (0.30, -1.0), (0.36, -0.66), (-0.36, -0.66)], 0.40, "main", 0, 0.06)
    csm_box(-0.42, -0.74, 0.42, -0.62, 0.48, "trim", 0, 0.03)
    plate([(-0.36, -0.64), (0.34, -0.64), (0.44, -0.18), (0.36, 0.04), (-0.38, 0.06), (-0.44, -0.24)], 0.16, "main", 0, 0.24)
    for x, x1, h in ((-0.32, -0.54, 0.60), (-0.10, -0.18, 0.84), (0.13, 0.20, 0.82), (0.33, 0.54, 0.56)):
        tube([(x, -0.02, -0.04, 0.11), ((x + x1) / 2, -0.10, h * 0.45, 0.105), (x1, -0.06, h * 0.80, 0.08)], "main", 1, ribs=3, rib=0.16)
        tube([(x1, -0.07, h * 0.76, 0.08), (x1 * 1.05, -0.10, h, 0.055), (x1 * 0.92, -0.08, h + 0.20, 0.004)], "trim", 0.9)
    tube([(0.34, -0.04, -0.44, 0.13), (0.64, -0.10, -0.22, 0.11), (0.78, -0.12, 0.04, 0.07), (0.76, -0.12, 0.20, 0.004)], "main", 1)
    for z0, z1, z2, z3, f in ((0.62, 0.34, 0.40, 0.16, 1), (0.22, 0.20, 0.10, -0.16, -1), (-0.16, 0.06, 0.30, 0.66, 1)):
        pts = []
        for i, (x, z) in enumerate(((-1.0, z0), (-0.62, (z0 + z1) / 2), (-0.32, z1), (-0.08, (z1 + z2) / 2), (0.16, z2), (0.42, (z2 + z3) / 2 + 0.04), (1.0, z3))):
            y = -0.30 if i in (0, 1, 5, 6) else (-0.32 if (i % 2 == 0) == (f > 0) else 0.12)
            pts.append((x, y, z, 0.045))
        tube(pts, "glow", 1, n=70, ring=10)


def tso_lance_up():
    """The warp lance for a square place: the beam goes up to the left."""
    placed(tso_lance, 0.0, 0.0, 0.60, 45)
