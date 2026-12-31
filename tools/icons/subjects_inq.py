# Inquisition (pack inq): read by scene.py, uses its parts and those of subjects_csm.py (slab, box, ring, skull) and subjects_gua.py (rod).
# main = bright silver steel, trim = gold, dark = black iron, bone = parchment and skulls, glow = cold blue-white light, red = wax seals and
# lacquer (a colour of this pack's palette; a pack without it shows its trim there). Guns point to the left.
# The first seven (post, generator, expand, flamers, pistols) carry no sign of the Inquisition: the Sisters can draw them in their colours.


def inq_seal(x, z, k=1.0, y=-0.3, l=0.7, turn=0.0):
    """A purity seal: a disc of wax, two strips of parchment under it."""
    def one():
        for a, s in ((-9, 1.0), (10, 0.8)):
            w = math.radians(a)
            dx = math.sin(w)
            csm_slab([(-0.11, 0), (0.11, 0), (0.11 + dx * l * s, -l * s), (dx * l * s, -l * s + 0.08), (-0.11 + dx * l * s, -l * s)], 0.05, "bone", 0.06, 0.012)
            for i in range(3):
                h = -0.28 - 0.15 * i
                if -h < l * s - 0.08:
                    tube([(-0.07 + dx * -h, 0.02, h, 0.014), (0.07 + dx * -h, 0.02, h, 0.014)], "dark", 1, n=4, ring=8)
        blob(0, 0, 0, 0.21, 0.09, 0.21, "red", 0, 0.10, 3)
        blob(0, -0.06, 0, 0.11, 0.06, 0.11, "red")
    placed(one, x, z, k, turn, y)


def inq_wing(s, x=0.0, z=0.0, k=1.0, y=0.0, mat="trim", up=0.5):
    """Three feathers to one side."""
    for i, (l, a) in enumerate(((0.92, up), (0.76, up - 0.30), (0.56, up - 0.60))):
        c, d = math.cos(a), math.sin(a)
        tube([(x, y + 0.03 * i, z - 0.05 * i * k, 0.05 * k), (x + 0.45 * l * c * s * k, y + 0.03 * i, z + (0.45 * l * d - 0.06 * i) * k, 0.12 * k), (x + l * c * s * k, y + 0.03 * i, z + (l * d - 0.05 * i) * k, 0.01)], mat, 0.45, n=24)


def inq_halo(x=0.0, z=0.0, r=0.5, y=0.3, rays=12, l=0.26, mat="trim"):
    """An iron halo: a ring with rays."""
    tube([(x + r * math.cos(2 * math.pi * i / 36), y, z + r * math.sin(2 * math.pi * i / 36), 0.055) for i in range(37)], mat, 1, n=100)
    for i in range(rays):
        w = 2 * math.pi * (i + 0.5) / rays
        c, s = math.cos(w), math.sin(w)
        q = l if i % 2 else l * 0.65
        tube([(x + r * c, y, z + r * s, 0.075), (x + (r + q) * c, y, z + (r + q) * s, 0.004)], mat, 1, n=8)


def inq_bolt(points, r=0.07, y=-0.3):
    csm_bolt(points, r, y)


# points and buildings


def inq_post():
    """A taken point: a steel column with a skull in a gold halo, parchment on its foot, a lamp on top."""
    csm_slab([(-0.64, -1.0), (0.64, -1.0), (0.52, -0.80), (-0.52, -0.80)], 0.80)
    csm_box(-0.44, -0.82, 0.44, -0.70, 0.66, "trim", 0, 0.03)
    csm_slab([(-0.28, -0.72), (0.28, -0.72), (0.20, 0.52), (-0.20, 0.52)], 0.46)
    for s in (1, -1):
        csm_slab([(0.26 * s, -0.72), (0.46 * s, -0.72), (0.30 * s, -0.10), (0.23 * s, -0.10)], 0.30, "main", 0.05)
    inq_halo(0, 0.26, 0.42, 0.05, 12, 0.24)
    csm_skull(0, 0.26, 0.34, -0.26, "glow")
    csm_box(-0.26, 0.74, 0.26, 0.84, 0.50, "trim", 0, 0.03)
    blob(0, 0, 0.94, 0.13, 0.13, 0.16, "glow")
    inq_seal(0.0, -0.24, 0.85, -0.28, 0.62)


def inq_generator():
    """A power point: a plasma column between two armoured ribs."""
    csm_slab([(-0.78, -1.0), (0.78, -1.0), (0.64, -0.66), (-0.64, -0.66)], 0.90)
    csm_box(-0.70, -0.72, 0.70, -0.60, 0.94, "trim", 0, 0.03)
    tube([(0, 0, -0.60, 0.30), (0, 0, 0.0, 0.36), (0, 0, 0.60, 0.30)], "glow", 1)
    for z in (-0.30, 0.02, 0.34):
        tube([(-0.36, -0.18, z, 0.05), (0, -0.42, z, 0.055), (0.36, -0.18, z, 0.05)], "dark", 1)
    for s in (1, -1):
        csm_slab([(0.44 * s, -0.62), (0.80 * s, -0.62), (0.86 * s, -0.10), (0.66 * s, 0.70), (0.40 * s, 0.70), (0.50 * s, 0.0)], 0.56)
        csm_box(min(0.52 * s, 0.76 * s), -0.16, max(0.52 * s, 0.76 * s), -0.04, 0.62, "trim", 0, 0.025)
        blob(0.66 * s, -0.30, 0.22, 0.07, 0.05, 0.07, "glow")
    csm_box(-0.62, 0.64, 0.62, 0.80, 0.70, "trim", 0, 0.03)
    csm_slab([(-0.44, 0.78), (0.44, 0.78), (0.26, 1.0), (-0.26, 1.0)], 0.56)


def inq_expand():
    """A building gets larger: a gate between two square towers, light in the door."""
    for s in (1, -1):
        csm_box(min(0.46 * s, 0.96 * s), -0.90, max(0.46 * s, 0.96 * s), 0.44, 0.64)
        for x in (0.52, 0.71, 0.90):
            csm_box(min((x - 0.07) * s, (x + 0.07) * s), 0.44, max((x - 0.07) * s, (x + 0.07) * s), 0.62, 0.66, "main", 0, 0.025)
        csm_box(min(0.42 * s, 1.0 * s), 0.34, max(0.42 * s, 1.0 * s), 0.46, 0.74, "trim", 0, 0.03)
        csm_box(min(0.66 * s, 0.76 * s), -0.30, max(0.66 * s, 0.76 * s), 0.10, 0.66, "glow", -0.02, 0.02)
    csm_slab([(-0.50, -0.90), (-0.50, 0.30), (0.0, 0.86), (0.50, 0.30), (0.50, -0.90), (0.28, -0.90), (0.28, -0.20), (0.0, 0.08), (-0.28, -0.20), (-0.28, -0.90)], 0.50)
    tube([(-0.54, -0.28, 0.30, 0.05), (0.0, -0.28, 0.90, 0.055), (0.54, -0.28, 0.30, 0.05)], "trim", 1, n=2)
    csm_slab([(-0.28, -0.90), (0.28, -0.90), (0.28, -0.20), (0.0, 0.08), (-0.28, -0.20)], 0.16, "glow", 0.10, 0.03)
    csm_skull(0, 0.40, 0.21, -0.30)
    csm_box(-1.0, -1.0, 1.0, -0.86, 0.86, "trim", 0, 0.03)


# guns


def inq_flame(x, z=0.0, k=1.0):
    """Fire out of a nozzle, to the left; three clear tongues."""
    for z1, l, r in ((0.0, 1.15, 0.22), (0.26, 0.84, 0.15), (-0.26, 0.80, 0.15)):
        tube([(x, 0.02, z + z1 * 0.2 * k, 0.09 * k), (x - 0.40 * l * k, 0.02, z + z1 * 0.8 * k, r * k), (x - 0.72 * l * k, 0.02, z + z1 * 1.2 * k, r * 0.6 * k), (x - l * k, 0.02, z + (z1 * 1.5 + 0.07) * k, 0.004)], "glow", 0.8)


def inq_muzzle(x, z=0.0, r=0.2, w=0.24, y=0.0):
    """A heavy muzzle: a drum with a dark mouth, its left end at x."""
    gua_rod((x + w, y, z), (x, y, z), r)
    gua_rod((x + w * 0.62, y, z), (x + w * 0.38, y, z), r * 1.05, "dark")
    gua_rod((x + 0.004, y, z), (x - 0.01, y, z), r * 0.66, "dark")


def inq_flamers():
    """Heavy flamers, a pair, tanks behind."""
    for z in (0.40, -0.40):
        gua_rod((1.55, 0, z), (0.55, 0, z), 0.30, "red")
        for x in (1.42, 0.68):
            gua_rod((x + 0.06, 0, z), (x - 0.06, 0, z), 0.34, "trim")
        blob(1.55, 0, z, 0.14, 0.29, 0.29, "red")
        gua_rod((0.56, 0, z), (-0.30, 0, z), 0.17)
        gua_rod((0.20, 0, z), (0.02, 0, z), 0.23, "trim")
        gua_rod((-0.24, 0, z), (-0.60, 0, z), 0.27, "main", 0.31)
        gua_rod((-0.60, 0, z), (-0.61, 0, z), 0.24, "dark")
        inq_flame(-0.58, z, 1.12)
    csm_box(-0.02, -0.72, 0.50, 0.72, 0.36, "main", 0.12)
    csm_box(0.90, -0.12, 1.24, 0.12, 0.40, "trim", 0, 0.03)


def inq_grip(x=0.42, z=-0.10, l=0.66):
    csm_slab([(x - 0.08, z), (x + 0.30, z), (x + 0.50, z - l), (x + 0.14, z - l - 0.04)], 0.32, "dark")
    csm_slab([(x + 0.10, z - l + 0.05), (x + 0.52, z - l + 0.09), (x + 0.52, z - l - 0.06), (x + 0.10, z - l - 0.10)], 0.38, "trim", 0, 0.03)


def inq_pistol_body():
    csm_slab([(-0.72, -0.10), (0.74, -0.10), (0.92, 0.12), (0.80, 0.46), (-0.60, 0.46), (-0.72, 0.34)], 0.44)
    csm_box(-0.58, 0.38, 0.72, 0.52, 0.50, "trim", 0, 0.03)
    csm_box(-0.40, -0.02, 0.30, 0.12, 0.50, "dark", 0, 0.03)
    csm_slab([(-0.40, -0.10), (-0.06, -0.10), (-0.10, -0.60), (-0.44, -0.60)], 0.32, "main")
    csm_box(-0.50, -0.68, -0.04, -0.58, 0.38, "trim", 0, 0.03)
    inq_grip()
    inq_muzzle(-1.08, 0.24, 0.20, 0.38)
    csm_skull(0.52, 0.22, 0.17, -0.26)


def inq_pistol():
    """A master-crafted bolt pistol."""
    placed(inq_pistol_body, 0.10, 0.12, 0.86, 20)


def inq_pistol_seal():
    """The same with the Inquisition's seals on it."""
    placed(inq_pistol_body, 0.10, 0.18, 0.86, 20)
    inq_seal(-0.34, 0.12, 1.05, -0.45, 0.86, 4)
    inq_seal(0.16, 0.34, 0.85, -0.42, 0.80, -4)


def inq_plasma_pistol():
    """A plasma pistol: coils that glow."""
    def gun():
        csm_slab([(-0.20, -0.12), (0.76, -0.12), (0.94, 0.12), (0.76, 0.50), (-0.20, 0.50)], 0.46)
        csm_box(-0.14, 0.42, 0.70, 0.56, 0.52, "trim", 0, 0.03)
        gua_rod((-0.18, 0, 0.20), (-0.80, 0, 0.20), 0.16, "dark")
        for x in (-0.28, -0.48, -0.68):
            csm_ring(x, 0.29, 0.055, "main", 0.20)
            csm_ring(x - 0.10, 0.23, 0.035, "glow", 0.20)
        gua_rod((-0.80, 0, 0.20), (-1.0, 0, 0.20), 0.22)
        blob(-1.06, 0, 0.20, 0.16, 0.17, 0.17, "glow")
        gua_rod((0.12, 0, 0.62), (0.56, 0, 0.62), 0.14, "glow")
        for x in (0.10, 0.58):
            gua_rod((x - 0.05, 0, 0.62), (x + 0.05, 0, 0.62), 0.18, "trim")
        inq_grip()
        for x in (0.04, 0.24, 0.44):
            csm_box(x - 0.05, 0.04, x + 0.05, 0.34, 0.52, "dark", 0, 0.02)
    placed(gun, 0.08, 0.06, 0.88, 20)


def inq_receiver(x0=0.20, x1=1.50, z0=-0.40, z1=0.44, seal=True):
    """What the heavy guns share: a square steel housing with a gold frame."""
    csm_slab([(x0, z0), (x1 - 0.20, z0), (x1, z0 + 0.22), (x1, z1 - 0.18), (x1 - 0.18, z1), (x0, z1)], 0.64)
    for z in (z0 + 0.03, z1 - 0.03):
        csm_box(x0 + 0.02, z - 0.06, x1 - 0.22, z + 0.06, 0.70, "trim", 0, 0.025)
    csm_box(x0 - 0.08, z0 - 0.08, x0 + 0.08, z1 + 0.08, 0.74, "trim", 0, 0.03)
    if seal:
        inq_seal((x0 + x1) / 2 + 0.14, (z0 + z1) / 2 + 0.08, 1.0, -0.42, 0.62)


def inq_gatling(r=0.30, n=6, z=0.02, x1=-1.86, tip="dark", br=0.105):
    """Barrels in a ring, held by two collars."""
    for i in range(n):
        w = 2 * math.pi * (i + 0.5) / n
        y, h = -r * math.cos(w), z + r * math.sin(w)
        gua_rod((0.24, y, h), (x1, y, h), br)
        gua_rod((x1 - 0.002, y, h), (x1 - 0.014, y, h), br * 0.7, tip)
    for x in (-0.30, -0.98, -1.60):
        gua_rod((x + 0.08, 0, z), (x - 0.08, 0, z), r + br * 1.25, "trim" if x != -0.98 else "dark")


def inq_assault():
    """The assault cannon: six barrels, a belt from below."""
    inq_receiver()
    inq_gatling()
    for i in range(7):
        x = 0.42 + 0.13 * i
        z = -0.62 - 0.10 * math.sin(i * 0.52)
        gua_rod((x, -0.16, z + 0.14), (x, -0.16, z - 0.16), 0.055, "trim", 0.03)


def inq_psilencer():
    """The gatling psilencer: eight thin barrels round a burning core, a psychic coil on the housing."""
    inq_receiver(0.30, 1.60, -0.46, 0.50, False)
    gua_rod((0.20, 0, 0.02), (-1.70, 0, 0.02), 0.17, "glow")
    inq_gatling(0.36, 8, 0.02, -1.70, "glow", 0.085)
    blob(0.92, -0.34, 0.02, 0.34, 0.12, 0.30, "glow")
    for x in (0.70, 0.92, 1.14):
        tube([(x, -0.36, 0.34, 0.045), (x, -0.50, 0.02, 0.05), (x, -0.36, -0.30, 0.045)], "main", 1)
    for z, k in ((0.02, 1.0), (0.30, 0.6), (-0.26, 0.6)):
        tube([(-1.72, 0, z, 0.08), (-1.84, 0, z, 0.06), (-1.72 - 0.30 * k, 0, z, 0.004)], "glow", 1)


def inq_psycannon():
    """The psycannon: one heavy square barrel with a rune, a drum of blessed shells."""
    inq_receiver(0.25, 1.50, -0.36, 0.44, False)
    csm_box(-1.12, -0.18, 0.25, 0.30, 0.44)
    for x in (-1.02, -0.44):
        csm_box(x - 0.08, -0.26, x + 0.08, 0.38, 0.54, "trim", 0, 0.03)
    csm_box(-0.88, 0.0, -0.58, 0.12, 0.50, "glow", 0, 0.02)
    csm_box(-0.30, 0.0, 0.12, 0.12, 0.50, "glow", 0, 0.02)
    inq_muzzle(-1.62, 0.06, 0.30, 0.52)
    tube([(-1.62, 0, 0.06, 0.14), (-1.74, 0, 0.06, 0.12), (-1.96, 0, 0.06, 0.004)], "glow", 1)
    gua_rod((0.78, -0.46, -0.44), (0.78, 0.20, -0.44), 0.40)
    gua_rod((0.78, -0.50, -0.44), (0.78, -0.44, -0.44), 0.27, "trim")
    gua_rod((0.78, -0.54, -0.44), (0.78, -0.48, -0.44), 0.11, "glow")
    inq_seal(1.18, 0.16, 0.80, -0.42, 0.60)


def inq_psycannon_up():
    placed(inq_psycannon, 0, 0, 0.60, 32)


def inq_plasma():
    """A heavy plasma cannon: three coils, a split mouth with a ball of light."""
    inq_receiver(0.40, 1.60, -0.46, 0.50)
    gua_rod((0.40, 0, 0.02), (-1.0, 0, 0.02), 0.26, "dark")
    for x in (0.14, -0.26, -0.66):
        csm_ring(x, 0.48, 0.10, "main", 0.02)
        csm_ring(x - 0.19, 0.37, 0.055, "glow", 0.02)
    for s in (1, -1):
        csm_slab([(-0.92, 0.02 + 0.14 * s), (-0.92, 0.02 + 0.48 * s), (-1.54, 0.02 + 0.44 * s), (-1.84, 0.02 + 0.22 * s), (-1.40, 0.02 + 0.24 * s)], 0.42)
        csm_box(-1.12, min(0.02 + 0.20 * s, 0.02 + 0.52 * s), -1.0, max(0.02 + 0.20 * s, 0.02 + 0.52 * s), 0.50, "trim", 0, 0.025)
    blob(-1.34, 0, 0.02, 0.32, 0.26, 0.24, "glow")


def inq_twin_las():
    """A twin lascannon: two long square barrels, light at their ends."""
    inq_receiver(0.45, 1.60, -0.58, 0.58)
    for z in (0.32, -0.32):
        csm_box(-0.80, z - 0.15, 0.45, z + 0.15, 0.34)
        for x in (-0.76, -0.14):
            csm_box(x - 0.07, z - 0.21, x + 0.07, z + 0.21, 0.42, "trim", 0, 0.03)
        for x in (-0.58, -0.45, -0.32):
            csm_box(x - 0.035, z - 0.10, x + 0.035, z + 0.10, 0.38, "dark", 0, 0.015)
        gua_rod((-0.80, 0, z), (-1.40, 0, z), 0.12)
        inq_muzzle(-1.66, z, 0.18, 0.30)
        tube([(-1.64, 0, z, 0.10), (-1.76, 0, z, 0.11), (-1.98, 0, z, 0.004)], "glow", 1)


def inq_storm():
    """A storm bolter that fires fast: two short barrels, two magazines, a flash."""
    csm_slab([(-0.55, -0.34), (1.10, -0.34), (1.34, -0.08), (1.34, 0.32), (1.12, 0.54), (-0.55, 0.54)], 0.60)
    csm_box(-0.50, 0.46, 1.06, 0.60, 0.66, "trim", 0, 0.03)
    csm_box(-0.50, -0.40, 1.02, -0.28, 0.66, "trim", 0, 0.03)
    for z in (0.32, -0.10):
        gua_rod((-0.55, 0, z), (-1.10, 0, z), 0.15)
        inq_muzzle(-1.40, z, 0.20, 0.34)
        for a, l in ((180, 0.52), (155, 0.34), (205, 0.34)):
            w = math.radians(a)
            tube([(-1.42, 0, z, 0.10), (-1.42 + l * 0.5 * math.cos(w), 0, z + l * 0.5 * math.sin(w), 0.08), (-1.42 + l * math.cos(w), 0, z + l * math.sin(w), 0.004)], "glow", 1)
    for x in (-0.22, 0.34):
        csm_slab([(x - 0.17, -0.36), (x + 0.17, -0.36), (x + 0.10, -0.84), (x - 0.26, -0.80)], 0.36, "dark")
        csm_slab([(x - 0.28, -0.76), (x + 0.13, -0.80), (x + 0.10, -0.92), (x - 0.31, -0.88)], 0.42, "trim", 0, 0.025)
    csm_skull(0.34, 0.12, 0.22, -0.32)
    inq_seal(0.88, 0.18, 0.9, -0.38, 0.66)


def inq_storm_long():
    """The marksman's: long barrels, a scope."""
    csm_slab([(-0.10, -0.32), (1.20, -0.32), (1.44, -0.06), (1.44, 0.24), (1.22, 0.42), (-0.10, 0.42)], 0.54)
    csm_box(-0.06, 0.34, 1.16, 0.46, 0.60, "trim", 0, 0.03)
    for z in (0.22, -0.12):
        gua_rod((-0.10, 0, z), (-1.60, 0, z), 0.10)
        inq_muzzle(-1.90, z, 0.145, 0.34)
    for x in (-0.36, -1.0):
        csm_box(x - 0.07, -0.28, x + 0.07, 0.38, 0.34, "trim", 0, 0.03)
    csm_slab([(0.22, -0.34), (0.56, -0.34), (0.50, -0.82), (0.14, -0.78)], 0.36, "dark")
    for x in (0.14, 0.72):
        csm_box(x - 0.05, 0.42, x + 0.05, 0.62, 0.16, "trim", 0, 0.02)
    gua_rod((1.0, 0, 0.74), (-0.16, 0, 0.74), 0.13)
    gua_rod((-0.10, 0, 0.74), (-0.36, 0, 0.74), 0.20)
    blob(-0.37, 0, 0.74, 0.05, 0.15, 0.15, "glow")
    csm_skull(0.90, 0.06, 0.20, -0.30)


def inq_storm_up():
    placed(inq_storm, 0, 0, 0.62, 30)


def inq_launcher():
    """A grenade launcher under the wrist gun: a wide tube, a drum."""
    def gun():
        inq_receiver(0.20, 1.30, -0.30, 0.50, False)
        gua_rod((0.20, 0, 0.12), (-1.10, 0, 0.12), 0.25)
        inq_muzzle(-1.44, 0.12, 0.34, 0.40)
        for x in (-0.20, -0.72):
            csm_ring(x, 0.30, 0.06, "trim", 0.12)
        gua_rod((0.46, -0.36, -0.40), (0.46, 0.2, -0.40), 0.36)
        for i in range(6):
            w = math.pi * i / 3
            gua_rod((0.46 + 0.21 * math.cos(w), -0.42, -0.40 + 0.21 * math.sin(w)), (0.46 + 0.21 * math.cos(w), -0.30, -0.40 + 0.21 * math.sin(w)), 0.08, "trim")
        inq_grip(0.82, -0.28, 0.5)
    placed(gun, 0, 0.04, 0.66, 32)


def inq_missiles():
    """The small turret's missile launcher: that of subjects_csm.py with a purity seal in place of the star."""
    csm_missiles(star=False)
    inq_seal(0.80, 0.26, 1.35, -0.46, 0.60)


def inq_longlas():
    """A long-las: slim, a scope, power cable."""
    csm_slab([(0.10, -0.18), (1.10, -0.18), (1.84, -0.46), (1.90, -0.06), (1.20, 0.20), (0.10, 0.20)], 0.30, "dark")
    csm_box(-0.50, -0.14, 0.50, 0.18, 0.32)
    csm_box(-0.46, 0.12, 0.46, 0.22, 0.36, "trim", 0, 0.025)
    gua_rod((-0.50, 0, 0.03), (-1.64, 0, 0.03), 0.07)
    for x in (-0.66, -0.80, -0.94, -1.08):
        gua_rod((x + 0.03, 0, 0.03), (x - 0.03, 0, 0.03), 0.12, "glow")
    inq_muzzle(-1.86, 0.03, 0.12, 0.28)
    tube([(-1.86, 0, 0.03, 0.05), (-2.05, 0, 0.03, 0.004)], "glow", 1)
    for x in (-0.10, 0.40):
        csm_box(x - 0.04, 0.18, x + 0.04, 0.36, 0.12, "trim", 0, 0.02)
    gua_rod((0.70, 0, 0.46), (-0.30, 0, 0.46), 0.11)
    gua_rod((-0.24, 0, 0.46), (-0.46, 0, 0.46), 0.17)
    blob(-0.47, 0, 0.46, 0.05, 0.12, 0.12, "glow")
    csm_box(0.0, -0.46, 0.26, -0.14, 0.26, "red", 0, 0.03)
    tube([(0.13, -0.1, -0.46, 0.05), (0.50, -0.14, -0.66, 0.05), (1.00, -0.14, -0.48, 0.05), (1.10, -0.1, -0.20, 0.05)], "dark", 1, ribs=14, rib=0.25)
    inq_seal(0.76, 0.10, 0.62, -0.26, 0.6)


def inq_carbine():
    """The leader's carbine: the same maker, short."""
    def gun():
        csm_slab([(0.10, -0.16), (0.90, -0.16), (1.36, -0.36), (1.42, 0.10), (0.90, 0.26), (0.10, 0.26)], 0.34, "dark")
        csm_box(-0.60, -0.16, 0.40, 0.26, 0.38)
        csm_box(-0.56, 0.18, 0.60, 0.30, 0.42, "trim", 0, 0.03)
        gua_rod((-0.60, 0, 0.05), (-1.10, 0, 0.05), 0.10)
        for x in (-0.70, -0.84, -0.98):
            gua_rod((x + 0.035, 0, 0.05), (x - 0.035, 0, 0.05), 0.16, "glow")
        inq_muzzle(-1.40, 0.05, 0.17, 0.34)
        csm_box(-0.30, -0.62, 0.02, -0.12, 0.30, "red", 0, 0.03)
        csm_slab([(0.42, -0.14), (0.68, -0.14), (0.80, -0.62), (0.54, -0.66)], 0.28, "dark")
        gua_rod((0.34, 0, 0.48), (-0.34, 0, 0.48), 0.13)
        blob(-0.35, 0, 0.48, 0.05, 0.11, 0.11, "glow")
    placed(gun, 0, 0.02, 0.76, 28)


# blades and hammers


def inq_blade(l=1.30, w=0.17, core="glow"):
    """A force sword, point up, its guard at z = 0."""
    csm_slab([(-w, 0.06), (w, 0.06), (w * 0.92, l * 0.80), (0, l), (-w * 0.92, l * 0.80)], 0.15, "main", 0, 0.05)
    csm_slab([(-w * 0.28, 0.14), (w * 0.28, 0.14), (w * 0.22, l * 0.74), (0, l * 0.84), (-w * 0.22, l * 0.74)], 0.20, core, 0, 0.02)
    csm_slab([(-0.44, 0.02), (-0.36, 0.16), (0.36, 0.16), (0.44, 0.02), (0.30, -0.08), (-0.30, -0.08)], 0.28, "trim", 0, 0.05)
    blob(0, -0.15, 0.04, 0.10, 0.08, 0.10, "red")
    tube([(0, 0, -0.08, 0.085), (0, 0, -0.56, 0.075)], "dark", 1, ribs=6, rib=0.25)
    blob(0, 0, -0.64, 0.13, 0.13, 0.13, "trim")


def inq_sword_wide():
    """A Nemesis force sword along the wide picture."""
    def one():
        inq_blade(2.50, 0.27)
    placed(one, 1.10, 0.0, 1.0, -90)
    for x, s in ((0.30, 1), (-0.40, -1), (-0.95, 1)):
        inq_bolt([(x, 0.10 * s), (x - 0.12, 0.40 * s), (x - 0.26, 0.28 * s), (x - 0.42, 0.56 * s)], 0.05, -0.1)


def inq_greatsword():
    """The greatsword: broader, a hooked blade, both edges lit."""
    def one():
        csm_slab([(-0.24, 0.10), (0.24, 0.10), (0.30, 1.75), (0.50, 2.05), (0.0, 2.62), (-0.36, 2.10), (-0.30, 1.75)], 0.18, "main", 0, 0.06)
        csm_slab([(-0.08, 0.24), (0.08, 0.24), (0.08, 1.90), (0, 2.10), (-0.08, 1.90)], 0.24, "trim", 0, 0.02)
        for s in (1, -1):
            tube([(0.235 * s, -0.06, 0.30, 0.03), (0.265 * s, -0.06, 1.0, 0.05), (0.29 * s, -0.06, 1.72, 0.03)], "glow", 1)
        csm_slab([(-0.58, 0.18), (-0.40, -0.06), (0.40, -0.06), (0.58, 0.18), (0.34, 0.16), (-0.34, 0.16)], 0.32, "trim", 0, 0.05)
        csm_skull(0, 0.06, 0.20, -0.20)
        tube([(0, 0, -0.08, 0.10), (0, 0, -0.66, 0.09)], "dark", 1, ribs=7, rib=0.25)
        blob(0, 0, -0.76, 0.16, 0.16, 0.16, "trim")
    placed(one, 1.06, 0.0, 1.0, -90)


def inq_sword():
    """The Librarian's force sword, lightning on it."""
    placed(lambda: inq_blade(1.55, 0.19), -0.40, -0.42, 0.92, 40)
    for pts in ([(-0.10, 0.10), (-0.36, 0.30), (-0.22, 0.48), (-0.52, 0.80)], [(0.34, 0.30), (0.62, 0.10), (0.56, -0.08), (0.90, -0.34)]):
        inq_bolt(pts, 0.075)


def inq_hammer_head(k=1.0):
    csm_slab([(-0.62, -0.26), (-0.50, -0.34), (0.50, -0.34), (0.62, -0.26), (0.62, 0.26), (0.50, 0.34), (-0.50, 0.34), (-0.62, 0.26)], 0.52, "main", 0, 0.06)
    for s in (1, -1):
        csm_box(min(0.42 * s, 0.56 * s), -0.38, max(0.42 * s, 0.56 * s), 0.38, 0.60, "trim", 0, 0.03)
        blob(0.64 * s, 0, 0, 0.06, 0.20, 0.22, "glow")
    csm_skull(0, 0.02, 0.24, -0.28, "glow")


def inq_hammer_up():
    """A daemon hammer, upright, its head at the top."""
    tube([(0, 0, -1.10, 0.075), (0, 0, 0.40, 0.08)], "dark", 1, n=60, ribs=12, rib=0.18)
    blob(0, 0, -1.12, 0.13, 0.13, 0.13, "trim")
    csm_ring_z(0.16, 0.14, 0.05, "trim")
    placed(inq_hammer_head, 0, 0.56, 1.0)


def inq_hammer():
    """The daemon hammer, lightning round its head."""
    placed(inq_hammer_up, 0.10, -0.06, 0.98, -34)
    for pts in ([(-0.72, 0.72), (-0.86, 0.94), (-0.62, 0.98), (-0.60, 1.18)], [(-0.80, 0.08), (-1.0, -0.06), (-0.90, -0.22), (-1.08, -0.44)], [(0.18, 0.86), (0.44, 0.96), (0.46, 0.78), (0.74, 0.80)]):
        inq_bolt(pts, 0.075)


def inq_hammer_gun():
    """Daemon hammer and wrist gun."""
    placed(inq_hammer_up, -0.02, 0.06, 0.94, -30, 0.3)
    placed(inq_storm, 0.22, -0.60, 0.46, 0, -0.4)


def inq_sword_fire():
    """Force sword and incinerator."""
    placed(lambda: inq_blade(1.50, 0.18), -0.34, -0.36, 0.94, 36, 0.3)

    def gun():
        gua_rod((1.0, 0, 0), (0.0, 0, 0), 0.24)
        for x in (0.86, 0.40):
            gua_rod((x + 0.06, 0, 0), (x - 0.06, 0, 0), 0.30, "trim")
        gua_rod((0.95, -0.05, -0.38), (0.25, -0.05, -0.38), 0.17, "red")
        gua_rod((0.0, 0, 0), (-0.26, 0, 0), 0.24, "main", 0.32)
        inq_flame(-0.24, 0, 0.95)
    placed(gun, 0.26, -0.56, 0.78, 0, -0.4)


# the Cult's rings


def inq_ring_hand(shot):
    """A digital weapon: a ring on a gloved finger, its stone fires."""
    csm_slab([(0.98, -0.98), (0.98, -0.18), (0.48, 0.12), (0.20, -0.16), (0.26, -0.70), (0.56, -0.98)], 0.42, "dark", 0.1, 0.12)
    for z, x, r in ((-0.40, -0.02, 0.13), (-0.66, 0.06, 0.12)):
        tube([(0.50, -0.10, z, r), (x + 0.18, -0.20, z + 0.05, r * 1.1), (x + 0.12, -0.24, z - 0.14, r)], "dark", 1)
    tube([(0.60, 0, 0.02, 0.19), (0.12, -0.05, 0.10, 0.175), (-0.24, -0.05, 0.12, 0.165), (-0.60, -0.05, 0.10, 0.12)], "dark", 1, ribs=3, rib=0.12)
    n = 24
    tube([(-0.06 + 0.02 * math.cos(2 * math.pi * i / n), -0.05 + 0.23 * math.cos(2 * math.pi * i / n), 0.12 + 0.23 * math.sin(2 * math.pi * i / n), 0.075) for i in range(n + 1)], "trim", 1, n=72)
    csm_slab([(-0.26, 0.34), (0.16, 0.34), (0.10, 0.60), (-0.20, 0.60)], 0.30, "trim", -0.05, 0.05)
    blob(-0.16, -0.10, 0.50, 0.20, 0.17, 0.15, "red")
    shot(-0.32, 0.50)


def inq_ring_beam():
    def shot(x, z):
        tube([(x, -0.1, z, 0.11), (x - 0.10, -0.1, z + 0.02, 0.075), (x - 0.72, -0.1, z + 0.12, 0.06)], "glow", 1)
        for a in (100, 150, 215, 260):
            w = math.radians(a)
            tube([(x, -0.1, z, 0.07), (x + 0.30 * math.cos(w), -0.1, z + 0.30 * math.sin(w), 0.004)], "glow", 1)
    inq_ring_hand(shot)


def inq_ring_flame():
    inq_ring_hand(lambda x, z: placed(lambda: inq_flame(0, 0, 0.72), x + 0.06, z, 1.0, 20, -0.1))


# heads


def inq_helmet():
    """A Grey Knight's helmet from the front: a tall steel dome, a gold brow, narrow eyes, a grille."""
    blob(0, 0.05, 0.22, 0.54, 0.50, 0.58, "main")
    csm_slab([(-0.10, 0.10), (0.10, 0.10), (0.08, 0.80), (-0.08, 0.80)], 0.20, "trim", -0.36, 0.04)
    plate([(-0.40, 0.10), (0.40, 0.10), (0.44, -0.24), (0.30, -0.70), (0.0, -0.82), (-0.30, -0.70), (-0.44, -0.24)], 0.24, "main", -0.28, 0.10)
    for s in (1, -1):
        tube([(0.04 * s, -0.56, 0.10, 0.08), (0.27 * s, -0.52, 0.22, 0.09), (0.50 * s, -0.28, 0.26, 0.05)], "trim", 0.8)
        blob(0.23 * s, -0.53, 0.04, 0.17, 0.08, 0.065, "glow", 14 * s)
        blob(0.52 * s, -0.02, -0.04, 0.12, 0.22, 0.22, "main")
        blob(0.60 * s, -0.10, -0.04, 0.06, 0.12, 0.12, "trim")
        tube([(0.42 * s, -0.28, -0.24, 0.09), (0.30 * s, -0.46, -0.58, 0.07)], "main", 1)
    csm_slab([(-0.22, -0.26), (0.22, -0.26), (0.17, -0.64), (-0.17, -0.64)], 0.10, "dark", -0.50, 0.03)
    for x in (-0.13, -0.043, 0.043, 0.13):
        tube([(x, -0.58, -0.30, 0.028), (x * 0.9, -0.57, -0.60, 0.026)], "main", 1)


def inq_hat():
    """An inquisitor: a tall hat with a buckle, a high collar, two eyes in the shade."""
    csm_slab([(-0.86, -0.98), (0.86, -0.98), (0.78, -0.46), (0.40, 0.02), (0.22, -0.40), (-0.22, -0.40), (-0.40, 0.02), (-0.78, -0.46)], 0.60, "red", 0.10, 0.08)
    for s in (1, -1):
        tube([(0.24 * s, -0.24, -0.42, 0.045), (0.42 * s, -0.24, 0.02, 0.05), (0.80 * s, -0.22, -0.46, 0.05), (0.88 * s, -0.20, -0.94, 0.05)], "trim", 1)
    blob(0, 0, -0.04, 0.33, 0.30, 0.42, "dark")
    for s in (1, -1):
        blob(0.13 * s, -0.31, 0.02, 0.075, 0.04, 0.04, "glow", 10 * s)
    blob(0, -0.06, 0.24, 0.86, 0.50, 0.09, "dark")
    csm_slab([(-0.40, 0.26), (0.40, 0.26), (0.32, 0.96), (-0.32, 0.96)], 0.56, "dark", 0, 0.08)
    csm_slab([(-0.41, 0.30), (0.41, 0.30), (0.39, 0.48), (-0.39, 0.48)], 0.62, "red", 0, 0.03)
    csm_box(-0.15, 0.26, 0.15, 0.52, 0.10, "trim", -0.33, 0.03)
    csm_box(-0.07, 0.33, 0.07, 0.45, 0.12, "dark", -0.35, 0.02)


def inq_shield(mat="main", k=1.0, y=0.4):
    """A tall shield with a gold edge."""
    out = [(-0.72, 0.80), (0.0, 0.94), (0.72, 0.80), (0.72, -0.16), (0.40, -0.72), (0.0, -1.0), (-0.40, -0.72), (-0.72, -0.16)]
    csm_slab([(x * k, z * k) for x, z in out], 0.16, "trim", y, 0.05)
    csm_slab([(x * k * 0.86, z * k * 0.87) for x, z in out], 0.20, mat, y - 0.06, 0.05)


# commanders' lasting bonuses


def inq_fury():
    """Sanctified Fury: a gauntlet closed on a book of oaths, white fire on it."""
    gua_flame(0, 0.06, 0.94, 0.3)
    csm_slab([(-0.40, -1.0), (0.40, -1.0), (0.46, -0.48), (-0.46, -0.48)], 0.54)
    csm_box(-0.52, -0.58, 0.52, -0.42, 0.62, "trim", 0, 0.04)
    for x in (-0.34, -0.115, 0.115, 0.34):
        tube([(x, -0.12, -0.32, 0.135), (x, -0.32, -0.02, 0.145), (x, -0.20, 0.22, 0.13), (x, 0.02, 0.26, 0.12)], "main", 1)
        blob(x, -0.36, 0.10, 0.09, 0.06, 0.09, "trim")
    tube([(0.48, -0.10, -0.32, 0.13), (0.40, -0.42, -0.16, 0.135), (0.04, -0.48, -0.12, 0.115)], "main", 1)
    inq_seal(-0.16, -0.62, 0.72, -0.40, 0.5)


def inq_warding():
    """Rites of Warding: a shield, a ward burning on it."""
    inq_shield("main", 1.0, 0.2)
    n = 32
    tube([(0.40 * math.cos(2 * math.pi * i / n), -0.10, 0.08 + 0.40 * math.sin(2 * math.pi * i / n), 0.055) for i in range(n + 1)], "glow", 1, n=90)
    for i in range(3):
        w = math.radians(90 + 120 * i)
        v = math.radians(210 + 120 * i)
        tube([(0.38 * math.cos(w), -0.12, 0.08 + 0.38 * math.sin(w), 0.045), (0.38 * math.cos(v), -0.12, 0.08 + 0.38 * math.sin(v), 0.045)], "glow", 1, n=6)
    csm_skull(0, 0.10, 0.17, -0.20)


def inq_wrath():
    """Rites of Wrath: a sword in white flames."""
    gua_flame(0, -0.62, 1.45, 0.4)
    placed(lambda: inq_blade(1.60, 0.20, "trim"), 0, -0.44, 0.92, 0, -0.1)


def inq_swift():
    """Swift Charge: a helmet low, wings of light behind."""
    for z, l, r in ((0.52, 0.92, 0.12), (0.18, 1.20, 0.15), (-0.18, 1.12, 0.14), (-0.52, 0.80, 0.11)):
        tube([(0.0, 0.4, z * 0.7, r * 1.2), (0.36 * l, 0.4, z * 0.9, r), (0.98 * l, 0.4, z + 0.10, 0.004)], "glow", 0.5)
    placed(inq_helmet, -0.24, 0.0, 0.96, 14, -0.1)


def inq_hammerhand():
    """Hammerhand: a fist, light bursting from its knuckles."""
    for a, l in ((90, 0.52), (62, 0.44), (118, 0.44), (36, 0.34), (144, 0.34)):
        w = math.radians(a)
        c, s = math.cos(w), math.sin(w)
        tube([(0.30 * c, 0, 0.20 + 0.18 * s, 0.13), ((0.34 + l * 0.6) * c, 0, 0.24 + (0.20 + l * 0.8) * s, 0.10), ((0.34 + l * 1.2) * c, 0, 0.24 + (0.20 + l * 1.5) * s, 0.004)], "glow", 1)
    csm_slab([(-0.44, -1.0), (0.44, -1.0), (0.54, -0.44), (-0.54, -0.44)], 0.60)
    csm_box(-0.60, -0.56, 0.60, -0.38, 0.70, "trim", 0, 0.04)
    for x in (-0.38, -0.13, 0.13, 0.38):
        csm_box(x - 0.115, -0.36, x + 0.115, 0.30, 0.50, "main", -0.08, 0.07)
        csm_box(x - 0.115, 0.06, x + 0.115, 0.16, 0.56, "trim", -0.08, 0.03)
    tube([(0.56, -0.20, -0.30, 0.14), (0.44, -0.44, -0.18, 0.15), (0.02, -0.48, -0.16, 0.13)], "main", 1)


def inq_refuse():
    """Refuse to Fall: a cracked helmet, its eyes still lit, a halo behind."""
    inq_halo(0, 0.10, 0.78, 0.4, 14, 0.24)
    placed(inq_helmet, 0, -0.02, 0.92, -8)
    for pts in ([(0.30, 0.86), (0.12, 0.58), (0.30, 0.42), (0.14, 0.14)], [(0.30, 0.42), (0.46, 0.32)]):
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            tube([(x0, -0.62, z0, 0.045), (x1, -0.64, z1, 0.035)], "dark", 1, n=6)


def inq_wounded():
    """Wrath of the Wounded: a breastplate run through by a sword of light."""
    out = [(0.0, 0.44), (0.18, 0.50), (0.30, 0.80), (0.62, 0.70), (0.58, 0.40), (0.80, 0.14), (0.72, -0.26), (0.54, -0.62), (0.0, -0.88)]
    csm_slab(out + [(-x, z) for x, z in out[-2:0:-1]], 0.40, "main", 0.1, 0.07)
    for s in (1, -1):
        inq_wing(s, 0.06 * s, 0.10, 0.62, -0.16, "trim", 0.35)
    csm_skull(0, 0.06, 0.18, -0.22)
    csm_slab([(0.94, 0.90), (1.0, 0.76), (-0.72, -0.72), (-1.0, -0.98), (-0.80, -0.62)], 0.12, "glow", -0.42, 0.03)
    for x, z, r in ((-0.30, -0.66, 0.10), (-0.10, -0.50, 0.07)):
        tube([(x, -0.52, z + r * 2.2, 0.004), (x, -0.52, z + r * 0.8, r * 0.7), (x, -0.52, z, r), (x, -0.52, z - r * 0.9, r * 0.3)], "red", 1)


def inq_sanctity():
    """Aura of Sanctity: a censer, its smoke of light in rings."""
    for r, z in ((0.98, 0.0), (0.74, 0.0)):
        n = 40
        tube([(r * math.cos(2 * math.pi * i / n), 0.4, z + r * math.sin(2 * math.pi * i / n), 0.045) for i in range(n + 1)], "glow", 1, n=110)
    for s in (1, -1):
        csm_links([(0.30 * s, -0.02), (0.18 * s, 0.40), (0.0, 0.86)], 0.10, "dark", -0.1)
    blob(0, -0.1, -0.30, 0.42, 0.40, 0.36, "trim")
    for i in range(5):
        x = -0.28 + 0.14 * i
        csm_slab([(x - 0.045, -0.38), (x + 0.045, -0.38), (x + 0.045, -0.20), (x, -0.10), (x - 0.045, -0.20)], 0.10, "glow", -0.46 + abs(x) * 0.35, 0.015)
    csm_box(-0.46, -0.06, 0.46, 0.04, 0.60, "main", -0.1, 0.03)
    tube([(0, -0.1, 0.0, 0.34), (0, -0.1, 0.22, 0.20), (0, -0.1, 0.40, 0.05)], "trim", 1)
    tube([(0, -0.1, -0.62, 0.14), (0, -0.1, -0.80, 0.07), (0, -0.1, -0.94, 0.004)], "trim", 1)


def inq_retinue():
    """The Inquisitor and his people."""
    placed(inq_hat, 0, 0.30, 0.80, 0, 0.4)
    placed(inq_helmet, -0.56, -0.50, 0.54, 0, -0.5)
    placed(inq_helmet, 0.56, -0.50, 0.54, 0, -0.5)


def inq_retinue_covert():
    """The same under hoods."""
    placed(inq_hat, 0, 0.30, 0.80, 0, 0.4)
    placed(csm_hood, -0.56, -0.46, 0.66, 0, -0.6)
    placed(csm_hood, 0.56, -0.46, 0.66, 0, -0.6)


def inq_shell():
    """A blessed shell, point up."""
    gua_rod((0, 0, -0.76), (0, 0, -0.06), 0.27, "trim")
    gua_rod((0, 0, -0.84), (0, 0, -0.72), 0.31, "trim")
    tube([(0, 0, -0.08, 0.25), (0, 0, 0.20, 0.24), (0, 0, 0.54, 0.15), (0, 0, 0.80, 0.004)], "main", 1, n=30, ring=28)
    csm_ring_z(0.02, 0.28)


def inq_executioner():
    """Improved Executioner Shot: a shell with a seal, stars where it points."""
    placed(inq_shell, 0.06, -0.06, 1.10, -34)
    inq_seal(0.20, -0.24, 1.0, -0.42, 0.66)
    for x, z, k in ((-0.80, 0.86, 0.32), (0.44, 0.72, 0.24), (-0.76, 0.06, 0.20)):
        for a in (0, 90, 180, 270):
            w = math.radians(a)
            tube([(x, -0.2, z, 0.075 * k * 3), (x + k * math.cos(w), -0.2, z + k * math.sin(w), 0.004)], "glow", 1)


def inq_strategist():
    """Master Strategist: a map, three markers, one of them lit."""
    csm_slab([(-0.94, -0.72), (0.76, -0.86), (0.94, 0.30), (-0.78, 0.46)], 0.08, "bone", 0.25, 0.03)
    for s in (1, -1):
        pts = [(-0.96, -0.72), (-0.80, 0.46)] if s < 0 else [(0.78, -0.86), (0.96, 0.30)]
        gua_rod((pts[0][0], 0.18, pts[0][1] - 0.06), (pts[1][0], 0.18, pts[1][1] + 0.06), 0.08, "trim")
    for pts in ([(-0.60, -0.40), (-0.30, -0.12), (0.10, -0.08)], [(0.10, -0.08), (0.44, -0.24), (0.60, -0.60)]):
        tube([(x, 0.16, z, 0.035) for x, z in pts], "red", 1)

    def pawn(mat):
        tube([(0, 0, -0.10, 0.20), (0, 0, 0.0, 0.17), (0, 0, 0.12, 0.08), (0, 0, 0.44, 0.09), (0, 0, 0.50, 0.15)], mat, 1)
        blob(0, 0, 0.62, 0.17, 0.17, 0.17, mat)
    for x, z, k, m in ((-0.60, -0.36, 0.9, "main"), (0.60, -0.56, 0.9, "main"), (0.10, -0.02, 1.30, "glow")):
        placed(lambda: pawn(m), x, z, k, 0, -0.2)


def inq_heretic():
    """Marked as Heretic: a skull with a brand on its brow, a sealed writ nailed under it."""
    inq_halo(0, 0.14, 0.80, 0.5, 8, 0.30, "red")
    csm_skull(0, 0.10, 0.82, 0)
    for a in ((-0.17, 0.58, 0.17, 0.30), (-0.17, 0.30, 0.17, 0.58)):
        tube([(a[0], -0.46, a[1], 0.05), (0, -0.52, (a[1] + a[3]) / 2, 0.06), (a[2], -0.46, a[3], 0.05)], "glow", 1, n=8)
    inq_seal(-0.48, -0.36, 0.95, -0.60, 0.68, 8)
    inq_seal(0.48, -0.36, 0.95, -0.60, 0.68, -8)


def inq_auspex():
    """Auspex Scan: a scanner in its frame, a sweep and two marks on the glass."""
    csm_slab([(-0.72, 0.64), (-0.52, 0.86), (0.52, 0.86), (0.72, 0.64), (0.72, -0.40), (0.50, -0.62), (-0.50, -0.62), (-0.72, -0.40)], 0.40, "main", 0.1, 0.06)
    gua_rod((0, -0.10, 0.12), (0, -0.16, 0.12), 0.60, "trim")
    gua_rod((0, -0.12, 0.12), (0, -0.19, 0.12), 0.52, "dark")
    n = 28
    for r in (0.44, 0.24):
        tube([(r * math.cos(2 * math.pi * i / n), -0.21, 0.12 + r * math.sin(2 * math.pi * i / n), 0.022) for i in range(n + 1)], "glow", 1, n=70, ring=8)
    csm_slab([(0, 0.12), (0.12, 0.56), (0.32, 0.45), (0.44, 0.24)], 0.03, "glow", -0.21, 0.01)
    for x, z in ((-0.24, 0.26), (0.14, -0.14)):
        blob(x, -0.24, z, 0.075, 0.05, 0.075, "red")
    csm_slab([(-0.20, -0.60), (0.20, -0.60), (0.16, -1.0), (-0.16, -1.0)], 0.32, "dark", 0.1)
    for s in (1, -1):
        gua_rod((0.52 * s, 0.1, 0.80), (0.62 * s, 0.1, 1.06), 0.04, "trim")
        blob(0.63 * s, 0.1, 1.08, 0.07, 0.07, 0.07, "glow")


# stratagems


def inq_stormraven():
    """A Stormraven, nose down to the left, two missiles away."""
    def craft():
        # seen from the front quarter: a blunt nose, a high back, stub wings with engines
        csm_slab([(-0.92, -0.10), (-0.70, -0.30), (0.42, -0.32), (0.80, -0.08), (0.84, 0.34), (0.30, 0.44), (-0.12, 0.40), (-0.48, 0.18), (-0.88, 0.08)], 0.46, "main", 0, 0.06)
        csm_slab([(-0.52, 0.17), (-0.14, 0.40), (0.06, 0.40), (-0.04, 0.14), (-0.46, 0.08)], 0.50, "glow", 0, 0.03)
        csm_box(-0.60, -0.24, 0.60, -0.14, 0.52, "trim", 0, 0.03)
        csm_slab([(0.50, 0.40), (0.88, 0.40), (1.04, 0.92), (0.80, 0.92)], 0.14, "main", 0.1, 0.04)
        csm_slab([(0.80, 0.80), (1.00, 0.80), (1.04, 0.92), (0.82, 0.92)], 0.18, "red", 0.1, 0.02)
        csm_slab([(-0.12, 0.08), (0.62, 0.08), (0.92, -0.62), (0.40, -0.62)], 0.16, "main", -0.36, 0.05)
        csm_slab([(0.42, -0.50), (0.88, -0.50), (0.94, -0.64), (0.38, -0.64)], 0.20, "red", -0.36, 0.03)
        gua_rod((0.86, -0.48, -0.10), (0.06, -0.48, -0.10), 0.18)
        gua_rod((0.12, -0.48, -0.10), (0.04, -0.48, -0.10), 0.20, "trim")
        tube([(0.88, -0.48, -0.10, 0.15), (1.06, -0.48, -0.08, 0.10), (1.34, -0.48, -0.06, 0.004)], "glow", 1)
        gua_rod((-0.84, -0.10, -0.24), (-1.12, -0.10, -0.24), 0.06, "dark")
    placed(craft, 0.10, 0.22, 0.88, -34)
    for x, z in ((-0.62, -0.42), (0.02, -0.66)):
        def one():
            tube([(0.26, 0, 0, 0.075), (-0.20, 0, 0, 0.08), (-0.42, 0, 0, 0.004)], "main", 1, n=20)
            csm_ring(-0.10, 0.095, 0.03, "red")
            tube([(0.26, 0, 0, 0.07), (0.44, 0, 0, 0.07), (0.80, 0, 0, 0.004)], "glow", 1)
        placed(one, x, z, 0.92, -40, -0.6)


def inq_orbital():
    """Orbital Bombardment: a ship's prow in the clouds, a lance of light under it."""
    csm_slab([(-0.98, 0.72), (-0.74, 0.56), (0.70, 0.52), (0.98, 0.66), (0.98, 0.92), (0.40, 0.98), (-0.30, 0.90)], 0.40, "main", 0.1, 0.05)
    for x, h in ((0.24, 0.24), (0.48, 0.34), (0.72, 0.26)):
        csm_box(x - 0.09, 0.90, x + 0.09, 0.92 + h, 0.24, "main", 0.1, 0.03)
        csm_slab([(x - 0.09, 0.92 + h), (x + 0.09, 0.92 + h), (x, 1.02 + h)], 0.20, "trim", 0.1, 0.02)
    csm_slab([(-1.10, 0.76), (-0.80, 0.52), (-0.56, 0.62), (-0.60, 0.88)], 0.44, "trim", 0.05, 0.05)
    csm_box(-0.44, 0.62, 0.90, 0.68, 0.48, "trim", 0.05, 0.02)
    tube([(0.0, -0.1, 0.56, 0.24), (0.0, -0.1, 0.30, 0.13), (0.0, -0.1, -0.40, 0.13), (0.0, -0.1, -0.76, 0.30)], "glow", 1)
    for a in (4, 34, 66, 114, 146, 176):
        w = math.radians(a)
        tube([(0, -0.2, -0.80, 0.16), (0.34 * math.cos(w), -0.2, -0.80 + 0.28 * math.sin(w), 0.10), (0.78 * math.cos(w), -0.2, -0.80 + 0.56 * math.sin(w), 0.004)], "glow", 1)
    for i in range(9):
        blob(-0.92 + 0.23 * i, 0.05, -0.98 - 0.04 * (i % 2), 0.17, 0.12, 0.15, "dark", 17 * i, 0.3, i)


def inq_purity():
    """Rites of Purity: one great seal, its wax alight."""
    inq_halo(0, 0.34, 0.62, 0.5, 14, 0.30, "glow")
    for s, x1 in ((1, 0.46), (-1, -0.40)):
        csm_slab([(-0.24 + 0.12 * s, 0.10), (0.24 + 0.12 * s, 0.10), (x1 + 0.22, -1.0), (x1, -0.86), (x1 - 0.24, -1.0)], 0.07, "bone", 0.10 - 0.06 * s, 0.02)
        for i in range(4):
            z = -0.24 - 0.17 * i
            c = 0.12 * s + (x1 - 0.12 * s) * (0.10 - z) / 1.1
            tube([(c - 0.15, 0.02 - 0.06 * s, z, 0.025), (c + 0.15, 0.02 - 0.06 * s, z, 0.025)], "dark", 1, n=4, ring=8)
    blob(0, 0, 0.34, 0.54, 0.16, 0.54, "red", 0, 0.10, 5)
    tube([(0.36 * math.cos(2 * math.pi * i / 32), -0.15, 0.34 + 0.36 * math.sin(2 * math.pi * i / 32), 0.05) for i in range(33)], "red", 1, n=90)
    csm_skull(0, 0.36, 0.26, -0.20, "glow", "trim")


def inq_word():
    """Word of the Emperor: an open book, light rising from its pages."""
    for a, l in ((90, 1.05), (66, 0.96), (114, 0.96), (42, 0.84), (138, 0.84)):
        w = math.radians(a)
        c, s = math.cos(w), math.sin(w)
        tube([(0.10 * c, 0.5, -0.16 + 0.10 * s, 0.05), (l * c, 0.5, -0.16 + l * s, 0.12)], "glow", 0.5, n=6)
    for s in (1, -1):
        csm_slab([(0.0, -0.72), (0.98 * s, -0.52), (0.98 * s, 0.20), (0.0, 0.0)], 0.12, "red", 0.16, 0.04)
        for i, (d, m) in enumerate(((0.0, "bone"), (0.07, "bone"))):
            csm_slab([(0.02 * s, -0.60 + d), (0.46 * s, -0.44 + d), (0.90 * s, -0.44 + d), (0.90 * s, 0.18 + d * 0.5), (0.46 * s, 0.20 + d * 0.5), (0.02 * s, 0.04 + d * 0.5)], 0.08, m, 0.02 - 0.07 * i, 0.02)
        for i in range(4):
            z = 0.10 - 0.13 * i
            tube([(0.16 * s, -0.12, z - 0.05, 0.022), (0.46 * s, -0.12, z + 0.02, 0.022), (0.78 * s, -0.12, z + 0.02, 0.022)], "dark", 1, n=8, ring=8)
        blob(0.98 * s, 0.06, 0.18, 0.08, 0.10, 0.08, "trim")
        blob(0.98 * s, 0.06, -0.52, 0.08, 0.10, 0.08, "trim")
    csm_slab([(-0.05, 0.0), (0.05, 0.0), (0.05, -0.86), (0.0, -0.78), (-0.05, -0.86)], 0.05, "red", -0.20, 0.01)


def inq_scrying():
    """Psychic Scrying: an eye over a card."""
    def one():
        csm_slab([(-0.44, -0.72), (0.44, -0.72), (0.44, 0.62), (-0.44, 0.62)], 0.06, "trim", 0.1, 0.04)
        csm_slab([(-0.37, -0.65), (0.37, -0.65), (0.37, 0.55), (-0.37, 0.55)], 0.10, "bone", 0.08, 0.02)
    placed(one, -0.36, -0.28, 0.92, -20, 0.5)
    placed(one, 0.36, -0.28, 0.92, 20, 0.4)
    placed(one, 0, -0.28, 0.98, 0, 0.2)
    csm_skull(0, -0.52, 0.26, 0.10)
    for s in (1, -1):
        tube([(-0.92, -0.2, 0.42, 0.02), (-0.46, -0.3, 0.42 + 0.34 * s, 0.09), (0.0, -0.32, 0.42 + 0.44 * s, 0.10), (0.46, -0.3, 0.42 + 0.34 * s, 0.09), (0.92, -0.2, 0.42, 0.02)], "trim", 1)
    blob(0, -0.10, 0.42, 0.74, 0.16, 0.34, "main")
    blob(0, -0.26, 0.42, 0.29, 0.14, 0.29, "glow")
    blob(0, -0.40, 0.42, 0.11, 0.06, 0.11, "dark")
    for a in (60, 90, 120):
        w = math.radians(a)
        tube([(0.56 * math.cos(w), -0.2, 0.42 + 0.56 * math.sin(w), 0.06), (0.86 * math.cos(w), -0.2, 0.42 + 0.80 * math.sin(w), 0.004)], "glow", 1)


def inq_terminator():
    """Terminators from Titan: the helmet in its high collar, a ring of lightning round it."""
    for i in range(10):
        a, b = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10
        m = (a + b) / 2
        r = 1.0
        inq_pts = [(r * math.cos(a), 0.12 + r * 0.92 * math.sin(a)), ((r - 0.16) * math.cos(m - 0.05), 0.12 + (r - 0.16) * 0.92 * math.sin(m - 0.05)), ((r + 0.10) * math.cos(m + 0.05), 0.12 + (r + 0.10) * 0.92 * math.sin(m + 0.05)), (r * math.cos(b), 0.12 + r * 0.92 * math.sin(b))]
        for (x0, z0), (x1, z1) in zip(inq_pts, inq_pts[1:]):
            tube([(x0, 0.7, z0, 0.055), (x1, 0.7, z1, 0.055)], "glow", 1, n=4, ring=10)
    csm_slab([(-0.96, -0.98), (0.96, -0.98), (0.94, -0.16), (0.64, 0.44), (0.42, 0.16), (-0.42, 0.16), (-0.64, 0.44), (-0.94, -0.16)], 0.60, "main", 0.35, 0.08)
    for s in (1, -1):
        tube([(0.44 * s, 0.0, 0.16, 0.06), (0.66 * s, 0.0, 0.46, 0.075), (0.96 * s, 0.0, -0.16, 0.07), (0.98 * s, 0.0, -0.94, 0.07)], "trim", 1)
        inq_seal(0.72 * s, -0.34, 0.66, -0.08, 0.6, -6 * s)
    placed(inq_helmet, 0, 0.02, 0.82, 0, -0.3)
    csm_box(-0.44, -0.92, 0.44, -0.72, 0.10, "trim", -0.50, 0.03)


# abilities


def inq_purging():
    """Purging Flame: a gauntlet, palm out, white fire in it."""
    csm_slab([(-0.36, -1.0), (0.36, -1.0), (0.42, -0.62), (-0.42, -0.62)], 0.44, "main", 0, 0.06)
    csm_box(-0.48, -0.70, 0.48, -0.56, 0.54, "trim", 0, 0.03)
    csm_slab([(-0.38, -0.58), (0.38, -0.58), (0.44, -0.10), (0.38, 0.04), (-0.38, 0.04), (-0.44, -0.10)], 0.30, "main", 0, 0.08)
    for x, x1, h in ((-0.32, -0.52, 0.48), (-0.11, -0.16, 0.66), (0.11, 0.16, 0.66), (0.32, 0.52, 0.48)):
        tube([(x, 0, 0.0, 0.11), ((x + x1) / 2, -0.06, h * 0.5, 0.11), (x1, -0.14, h, 0.08)], "main", 1, ribs=3, rib=0.14)
    tube([(0.40, -0.04, -0.40, 0.13), (0.70, -0.12, -0.18, 0.12), (0.82, -0.20, 0.10, 0.09)], "main", 1, ribs=2, rib=0.14)
    gua_flame(0, -0.32, 1.14, -0.42)


def inq_purging_bolt():
    """Warp Lightning: the same hand, lightning from every finger."""
    placed(inq_hammerhand_base, 0, -0.16, 0.86)
    for pts in ([(-0.40, 0.14), (-0.62, 0.40), (-0.48, 0.54), (-0.86, 1.0)], [(-0.12, 0.24), (-0.26, 0.56), (-0.08, 0.66), (-0.20, 1.14)], [(0.14, 0.24), (0.30, 0.54), (0.14, 0.70), (0.34, 1.14)], [(0.42, 0.14), (0.70, 0.36), (0.56, 0.52), (0.94, 0.96)]):
        inq_bolt(pts, 0.11)


def inq_hammerhand_base():
    csm_slab([(-0.40, -1.0), (0.40, -1.0), (0.46, -0.52), (-0.46, -0.52)], 0.50)
    csm_box(-0.54, -0.62, 0.54, -0.46, 0.60, "trim", 0, 0.04)
    for x in (-0.36, -0.12, 0.12, 0.36):
        tube([(x, -0.10, -0.40, 0.14), (x, -0.30, -0.06, 0.145), (x, -0.20, 0.22, 0.13), (x, 0.0, 0.28, 0.12)], "main", 1)
    tube([(0.50, -0.10, -0.36, 0.13), (0.42, -0.40, -0.20, 0.135), (0.04, -0.46, -0.16, 0.115)], "main", 1)


def inq_holocaust():
    """Holocaust: a ring of white fire, a skull of ash in it."""
    for i in range(12):
        w = 2 * math.pi * i / 12
        c, s = math.cos(w), math.sin(w)
        l = 0.44 if i % 2 else 0.32
        tube([(0.62 * c, 0, 0.62 * s, 0.17), ((0.70 + l * 0.3) * c - 0.07 * s, 0, (0.70 + l * 0.3) * s + 0.07 * c, 0.14), ((0.66 + l) * c + 0.04 * s, 0, (0.66 + l) * s - 0.04 * c, 0.004)], "glow", 0.8)
    n = 36
    tube([(0.60 * math.cos(2 * math.pi * i / n), 0, 0.60 * math.sin(2 * math.pi * i / n), 0.12) for i in range(n + 1)], "glow", 0.8, n=100)
    csm_skull(0, 0.04, 0.44, -0.2, "glow", "dark")


def inq_quicksilver():
    """Quicksilver: a winged gauntlet's trace: a drop of silver with wings."""
    for s in (1, -1):
        inq_wing(s, 0.20 * s, -0.02, 1.0, 0.2, "trim", 0.62)
    tube([(0, -0.1, 0.92, 0.004), (0, -0.1, 0.48, 0.17), (0, -0.1, 0.02, 0.36), (0, -0.1, -0.30, 0.38), (0, -0.1, -0.66, 0.12)], "main", 1, ring=30)
    blob(-0.12, -0.46, -0.06, 0.07, 0.04, 0.16, "glow", 14)
    for x, l in ((-0.40, 0.28), (0.0, 0.40), (0.40, 0.28)):
        tube([(x, 0.1, -0.70, 0.05), (x, 0.1, -0.70 - l, 0.004)], "glow", 1)


def inq_dome(r=0.96, z=-0.62):
    """A half sphere of light, drawn by its ribs."""
    n = 24
    for k in (1.0, 0.55):
        tube([(r * k * math.cos(math.pi * i / n), 0.3 - 0.5 * (1 - k), z + r * 1.45 * math.sin(math.pi * i / n) * (1.0 if k == 1.0 else 1.0), 0.055 if k == 1.0 else 0.035) for i in range(n + 1)], "glow", 1, n=70)
    for h, k in ((0.45, 0.92), (0.95, 0.72)):
        tube([(-r * k, 0.2, z + h, 0.03), (0, -0.2, z + h - 0.10, 0.035), (r * k, 0.2, z + h, 0.03)], "glow", 1)
    csm_box(-r - 0.04, z - 0.14, r + 0.04, z, 0.50, "trim", 0.1, 0.03)


def inq_sanctuary():
    """Sanctuary: a helmet under a dome of light."""
    inq_dome()
    placed(inq_helmet, 0, -0.08, 0.72, 0, -0.1)


def inq_sanctuary_hand():
    """Sanctuary: Hammerhand: a hammer under the same dome."""
    inq_dome()
    placed(inq_hammer_up, 0, -0.02, 0.62, 0, -0.3)


def inq_gm_guard():
    """Grand Master's Guard: his helmet in a halo, two at his sides."""
    placed(inq_helmet, -0.60, -0.38, 0.52, 0, 0.4)
    placed(inq_helmet, 0.60, -0.38, 0.52, 0, 0.4)
    inq_halo(0, 0.22, 0.66, 0.6, 14, 0.26)
    placed(inq_helmet, 0, 0.12, 0.84, 0, -0.3)


def inq_gm_guard_ward():
    """Guard: Warded: the helmet before a shield."""
    inq_shield("red", 1.0, 0.5)
    placed(inq_helmet, 0, 0.02, 0.74, 0, -0.1)


def inq_brotherhood():
    """Brotherhood Unbroken: three swords, points up, one ring."""
    placed(lambda: inq_blade(1.35, 0.17, "trim"), -0.24, -0.40, 0.84, -24, 0.2)
    placed(lambda: inq_blade(1.35, 0.17, "trim"), 0.24, -0.40, 0.84, 24, 0.1)
    placed(lambda: inq_blade(1.55, 0.18), 0, -0.44, 0.90, 0, -0.2)
    n = 32
    tube([(0.50 * math.cos(2 * math.pi * i / n), -0.45 + 0.20 * math.sin(2 * math.pi * i / n), -0.04 + 0.16 * math.sin(2 * math.pi * i / n), 0.06) for i in range(n + 1)], "glow", 1, n=90)


def inq_captain_squad():
    """Brother-Captain's Squad: a hammer raised over three helmets."""
    placed(inq_hammer_up, 0, 0.44, 0.60, 0, 0.6)
    placed(inq_helmet, -0.58, -0.34, 0.50, 0, 0.2)
    placed(inq_helmet, 0.58, -0.34, 0.50, 0, 0.2)
    placed(inq_helmet, 0, -0.44, 0.62, 0, -0.3)
