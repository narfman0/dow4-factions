# Adeptus Custodes (pack cus): read by scene.py, uses its parts (tube, blob, plate, placed) and the blocks of subjects_csm.py and
# subjects_gua.py (csm_slab, csm_box, csm_ring, csm_ring_z, csm_links, gua_flame). Gold plate, crimson enamel and horsehair, black
# grips, bright steel, eagles. Materials here: main = gold, trim = crimson, bone = steel, dark = black.


def cus_eagle(x=0.0, z=0.0, k=1.0, mat="main", y=0.0):
    """A two-headed eagle, about 2 k wide: straight wings with stepped feathers, a fan of a tail."""
    at = lambda pts: [(x + u * k, z + v * k) for u, v in pts]
    csm_slab(at([(-0.13, 0.26), (0.13, 0.26), (0.17, 0.0), (0.09, -0.26), (0.24, -0.62), (0.08, -0.56), (0.0, -0.70), (-0.08, -0.56), (-0.24, -0.62), (-0.09, -0.26), (-0.17, 0.0)]), 0.20 * k, mat, y - 0.02 * k, 0.03 * k)
    for s in (1, -1):
        csm_slab(at([(u * s, v) for u, v in ((0.12, 0.16), (0.40, 0.44), (1.04, 0.52), (0.98, 0.10), (0.84, 0.16), (0.80, -0.08), (0.65, 0.0), (0.61, -0.24), (0.46, -0.14), (0.42, -0.38), (0.28, -0.26), (0.14, -0.20))]), 0.13 * k, mat, y, 0.03 * k)
        tube([(x + u * s * k, y - 0.08 * k, z + v * k, r * k) for u, v, r in ((0.14, 0.20, 0.05), (0.40, 0.37, 0.07), (1.0, 0.45, 0.03))], mat, 0.6, n=16)
        tube([(x + u * s * k, y - 0.03 * k, z + v * k, r * k) for u, v, r in ((0.05, 0.18, 0.09), (0.08, 0.46, 0.085), (0.18, 0.60, 0.10), (0.30, 0.56, 0.06), (0.40, 0.46, 0.006))], mat, 0.9, n=18)


def cus_hair(x, z, dx, dz, k=1.0, n=6, spread=0.5, y=0.0, sag=0.3):
    """Crimson horsehair: strands from one point, falling."""
    for i in range(n):
        t = (i / (n - 1) - 0.5) * 2 * spread
        a = math.atan2(dz, dx) + t
        l = math.hypot(dx, dz) * (1 - 0.12 * (i % 2))
        ex, ez = math.cos(a) * l, math.sin(a) * l
        tube([(x, y, z, 0.05 * k), (x + ex * 0.45, y - 0.02, z + ez * 0.45 + 0.04 * k, 0.085 * k), (x + ex, y, z + ez - sag * l * 0.4, 0.004)], "trim", 0.8, n=14)


def cus_rays(x=0.0, z=0.0, r0=0.4, r1=1.0, n=14, y=0.5, w=0.07, a0=0.0):
    for i in range(n):
        a = a0 + 2 * math.pi * i / n
        l = r1 if i % 2 == 0 else r0 + (r1 - r0) * 0.72
        tube([(x + r0 * math.cos(a), y, z + r0 * math.sin(a), w), (x + l * math.cos(a), y, z + l * math.sin(a), 0.004)], "glow", 0.6, n=6)


def cus_circle(r, x=0.0, z=0.0, w=0.045, mat="main", y=0.4):
    tube([(x + r * math.cos(2 * math.pi * i / 36), y, z + r * math.sin(2 * math.pi * i / 36), w) for i in range(37)], mat, 1, n=108)


def cus_helmet(plume=True):
    """The tall pointed helmet from the front: brow, two eyes, cheek plates, a crimson crest."""
    if plume:
        for i in range(9):
            t = (i - 4) / 4
            tube([(0.05 * t, 0.16, 0.74, 0.06), (0.26 * t, 0.16, 1.04 - 0.05 * abs(t), 0.10), (0.62 * t, 0.18, 1.04 - 0.34 * t * t, 0.09), (0.94 * t, 0.2, 0.66 - 0.62 * abs(t), 0.004)], "trim", 0.8, n=20)
    tube([(0, 0.05, -0.20, 0.50), (0, 0.05, 0.14, 0.53), (0, 0.05, 0.44, 0.42), (0, 0.05, 0.72, 0.20), (0, 0.05, 0.92, 0.03)], "main", 0.95, n=50, ring=36)
    tube([(0, -0.40, 0.02, 0.06), (0, -0.42, 0.30, 0.08), (0, -0.24, 0.62, 0.07), (0, -0.02, 0.92, 0.03)], "main", 0.9)
    csm_slab([(-0.52, 0.16), (-0.40, 0.30), (0.0, 0.12), (0.40, 0.30), (0.52, 0.16), (0.46, 0.04), (0.10, -0.02), (0.0, -0.08), (-0.10, -0.02), (-0.46, 0.04)], 0.24, "main", -0.38, 0.05)
    for s in (1, -1):
        blob(0.24 * s, -0.46, -0.05, 0.17, 0.08, 0.075, "dark", 14 * s)
        blob(0.24 * s, -0.53, -0.05, 0.115, 0.05, 0.042, "glow", 14 * s)
        csm_slab([(0.08 * s, -0.16), (0.44 * s, -0.12), (0.52 * s, -0.34), (0.40 * s, -0.80), (0.16 * s, -0.98), (0.08 * s, -0.62)], 0.26, "main", -0.34, 0.06)
        for z in (-0.36, -0.52, -0.68):
            tube([(0.15 * s, -0.50, z, 0.022), (0.33 * s, -0.48, z + 0.05, 0.022)], "dark", 1, n=6)
        blob(0.52 * s, -0.10, 0.10, 0.10, 0.10, 0.10, "trim")
    csm_slab([(-0.055, -0.10), (0.055, -0.10), (0.04, -0.84), (-0.04, -0.84)], 0.10, "dark", -0.40, 0.02)


def cus_allarus():
    """The Allarus helmet: broad, deep in a high collar, a short stiff crest."""
    csm_slab([(-0.98, -0.66), (-0.90, 0.20), (-0.56, 0.52), (0.56, 0.52), (0.90, 0.20), (0.98, -0.66), (0.50, -0.98), (-0.50, -0.98)], 0.40, "main", 0.34, 0.07)
    for s in (1, -1):
        csm_slab([(0.56 * s, 0.40), (0.76 * s, 0.18), (0.80 * s, -0.56), (0.62 * s, -0.68)], 0.20, "trim", 0.10, 0.04)
    for i in range(7):
        t = (i - 3) / 3
        tube([(0.04 * t, 0.05, 0.50, 0.06), (0.12 * t, 0.0, 0.78, 0.075), (0.24 * t, 0.0, 1.0 - 0.08 * abs(t), 0.004)], "trim", 0.9, n=14)
    tube([(0, 0, -0.42, 0.44), (0, 0, -0.06, 0.50), (0, 0, 0.26, 0.44), (0, 0, 0.52, 0.18), (0, 0, 0.58, 0.04)], "main", 0.95, n=40, ring=36)
    csm_slab([(-0.50, 0.12), (-0.30, 0.28), (0.30, 0.28), (0.50, 0.12), (0.44, 0.02), (0.0, -0.06), (-0.44, 0.02)], 0.20, "main", -0.38, 0.05)
    for s in (1, -1):
        blob(0.23 * s, -0.44, -0.07, 0.17, 0.08, 0.07, "dark", 10 * s)
        blob(0.23 * s, -0.51, -0.07, 0.115, 0.05, 0.04, "glow", 10 * s)
        csm_slab([(0.05 * s, -0.20), (0.44 * s, -0.16), (0.46 * s, -0.46), (0.28 * s, -0.78), (0.05 * s, -0.84)], 0.24, "main", -0.34, 0.05)
        for x in (0.13, 0.25):
            csm_box(x * s - 0.03, -0.66, x * s + 0.03, -0.32, 0.10, "dark", -0.46, 0.015)
    cus_eagle(0, -0.86, 0.34, "main", -0.30)


def cus_crowd(make, k=0.60):
    """Three of them: a leader and two behind him."""
    placed(make, -0.52, 0.10, k, 0, 0.7)
    placed(make, 0.52, 0.10, k, 0, 0.7)
    placed(make, 0, -0.18, k * 1.28, 0, -0.5)


# polearms: the head is on the left, wide = -2..2


def cus_shaft(x0=1.92, x1=-0.60, rings=(1.5, 0.9, 0.3), r=0.065, butt=True):
    tube([(x0, 0, 0, r), (x1, 0, 0, r)], "dark", 1, n=12)
    for x in rings:
        csm_ring(x, r * 1.55, 0.06, "main")
    if butt:
        blob(x0, 0, 0, 0.13, 0.12, 0.12, "main")
        tube([(x0 + 0.02, 0, 0, 0.07), (x0 + 0.08, 0, 0, 0.06), (min(x0 + 0.26, 2.0), 0, 0, 0.004)], "bone", 1, n=8)


def cus_glaive(l=1.0, z=0.0):
    """The guardian spear's long blade, from x -0.66 to the left."""
    csm_slab([(-0.62, z + 0.17), (-1.06, z + 0.32), (-1.10 - 0.42 * l, z + 0.29), (-1.10 - 0.88 * l, z + 0.02), (-1.10 - 0.44 * l, z - 0.03), (-1.0, z - 0.02), (-0.62, z - 0.06)], 0.13, "bone", 0.02, 0.045)
    csm_slab([(-0.66, z + 0.12), (-1.08, z + 0.21), (-1.08 - 0.36 * l, z + 0.18), (-1.08 - 0.10 * l, z + 0.08), (-0.66, z + 0.03)], 0.17, "main", 0.02, 0.015)


def cus_spear(kind="bolt"):
    """A guardian spear: blade, the gun under it, crimson hair. bolt, rapid, aimed, fire or heavy."""
    cus_shaft()
    cus_glaive()
    csm_slab([(0.16, 0.14), (0.16, -0.12), (0.02, -0.34), (-0.66, -0.34), (-0.76, -0.22), (-0.76, 0.12), (-0.62, 0.24), (-0.02, 0.24)], 0.40, "main")
    csm_slab([(0.02, 0.10), (0.02, -0.10), (-0.40, -0.10), (-0.52, 0.10)], 0.46, "trim", 0, 0.02)
    cus_eagle(-0.22, 0.0, 0.18, "main", -0.26)
    cus_hair(0.28, -0.06, 0.24, -0.62, 1.0, 6, 0.42, -0.06, 0.1)
    if kind in ("fire", "heavy"):
        for z in ((-0.24,) if kind == "fire" else (-0.20, -0.42)):
            tube([(-0.70, 0, z, 0.10), (-0.94, 0, z, 0.09), (-0.98, 0, z, 0.13), (-1.08, 0, z, 0.13)], "main", 1, n=20)
            csm_ring(-0.86, 0.13, 0.03, "dark", z)
            for q, l, r in ((0.0, 1.0, 0.17), (-0.16, 0.74, 0.12), (0.12, 0.66, 0.10)):
                tube([(-1.08, -0.04, z, 0.07), (-1.30, -0.04, z + q * 0.5, r), (-1.08 - 0.62 * l, -0.04, z + q - 0.10, r * 0.7), (-1.08 - 0.88 * l, -0.04, z + q * 1.3 - 0.06, 0.004)], "glow", 0.8, n=20)
        if kind == "heavy":
            tube([(0.0, -0.05, -0.50, 0.17), (-0.62, -0.05, -0.50, 0.17)], "trim", 1, n=10, ring=28)
            for x in (0.0, -0.31, -0.62):
                csm_ring(x, 0.20, 0.04, "main", -0.50, -0.05)
        else:
            tube([(-0.10, -0.05, -0.42, 0.12), (-0.56, -0.05, -0.42, 0.12)], "trim", 1, n=10)
            for x in (-0.10, -0.56):
                csm_ring(x, 0.145, 0.035, "main", -0.42, -0.05)
        return
    aimed = kind == "aimed"
    tube([(-0.70, 0, -0.22, 0.10), (-1.50 if aimed else -1.06, 0, -0.22, 0.085)], "main", 1, n=8)
    x = -1.46 if aimed else -1.02
    csm_ring(x, 0.13, 0.05, "main", -0.22)
    csm_ring(x + 0.12, 0.115, 0.025, "dark", -0.22)
    blob(x - 0.07, 0, -0.22, 0.03, 0.075, 0.075, "dark")
    if kind == "rapid":
        tube([(-0.34, -0.26, -0.50, 0.30), (-0.34, 0.16, -0.50, 0.30)], "main", 1, n=8, ring=36)
        tube([(-0.34, -0.29, -0.50, 0.20), (-0.34, -0.32, -0.50, 0.20)], "trim", 1, n=5, ring=36)
        for z, l in ((-0.22, 0.52), (-0.38, 0.42), (-0.10, 0.36)):
            tube([(x - 0.12, 0.02, -0.22, 0.05), (x - 0.12 - l * 0.45, 0.02, (z - 0.22) / 2, 0.10), (x - 0.12 - l, 0.02, z, 0.004)], "glow", 1, n=12)
    elif aimed:
        tube([(0.06, -0.02, 0.44, 0.10), (-0.10, -0.02, 0.44, 0.13), (-0.62, -0.02, 0.44, 0.11), (-0.72, -0.02, 0.44, 0.15), (-0.84, -0.02, 0.44, 0.15)], "main", 1, n=24)
        blob(-0.85, -0.02, 0.44, 0.03, 0.11, 0.11, "glow")
        for q in (-0.12, -0.52):
            csm_box(q - 0.05, 0.20, q + 0.05, 0.36, 0.14, "dark", 0, 0.02)
        csm_slab([(-0.14, -0.30), (-0.48, -0.30), (-0.44, -0.66), (-0.18, -0.66)], 0.26, "dark")
    else:
        csm_slab([(-0.14, -0.30), (-0.46, -0.30), (-0.50, -0.62), (-0.18, -0.62)], 0.26, "dark")


def cus_spear_rapid():
    cus_spear("rapid")


def cus_spear_aimed():
    cus_spear("aimed")


def cus_spear_fire():
    """A pyrithite spear."""
    cus_spear("fire")


def cus_spear_heavy():
    """The heavy one: two nozzles, a drum of fuel."""
    cus_spear("heavy")


def cus_spear_up():
    placed(cus_spear_fire, 0.10, -0.02, 0.64, 42)


def cus_axe(kind="bolt"):
    """A castellan axe: a great crescent, the gun behind it. bolt, auric, fire or adrathic."""
    cus_shaft(1.92, -1.72, (1.5, 0.9, 0.3))
    csm_slab([(-0.56, 0.10), (-0.40, 0.30), (-0.30, 0.66), (-0.42, 0.96), (-0.78, 0.84), (-1.18, 0.82), (-1.62, 0.98), (-1.80, 0.66), (-1.66, 0.32), (-1.44, 0.10)], 0.14, "bone", 0, 0.05)
    csm_slab([(-0.64, 0.10), (-0.58, 0.46), (-0.90, 0.58), (-1.16, 0.58), (-1.48, 0.48), (-1.38, 0.10)], 0.20, "main", 0, 0.03)
    csm_slab([(-0.78, -0.06), (-0.90, -0.34), (-1.06, -0.66), (-1.12, -0.34), (-1.26, -0.06)], 0.16, "bone", 0, 0.045)
    csm_slab([(-0.50, -0.20), (-1.52, -0.20), (-1.62, 0.0), (-1.52, 0.22), (-0.50, 0.22), (-0.38, 0.0)], 0.36, "main")
    csm_slab([(-0.62, -0.10), (-1.40, -0.10), (-1.40, 0.12), (-0.62, 0.12)], 0.42, "trim", 0, 0.02)
    cus_eagle(-1.0, 0.02, 0.22, "main", -0.24)
    tube([(-1.58, 0, 0.0, 0.10), (-1.82, 0, 0.0, 0.10)], "main", 1, n=6)
    csm_ring(-1.78, 0.13, 0.04, "main")
    blob(-1.86, 0, 0.0, 0.03, 0.075, 0.075, "dark" if kind in ("bolt", "auric") else "glow")
    cus_hair(-0.24, -0.06, 0.26, -0.60, 1.0, 6, 0.42, -0.06, 0.1)
    if kind == "auric":
        tube([(-0.36, -0.10, 0.90, 0.035), (-0.80, -0.10, 0.76, 0.045), (-1.18, -0.10, 0.74, 0.045), (-1.60, -0.10, 0.90, 0.035)], "glow", 1)
    elif kind == "fire":
        for x, k, l in ((-0.46, 0.36, 0.1), (-0.80, 0.42, 0.0), (-1.16, 0.44, 0.0), (-1.54, 0.38, -0.1)):
            gua_flame(x, 0.70 if x in (-0.80, -1.16) else 0.78, k, -0.12, l)
    elif kind == "adrathic":
        for i in range(4):
            csm_ring(-0.10 + 0.14 * i, 0.15, 0.035, "glow")
        for q in (0.26, 0.44):
            tube([(-0.62, -0.13, q, 0.028), (-1.42, -0.13, q, 0.028)], "glow", 1, n=8)
        tube([(-0.36, -0.10, 0.90, 0.03), (-0.80, -0.10, 0.76, 0.04), (-1.18, -0.10, 0.74, 0.04), (-1.60, -0.10, 0.90, 0.03)], "glow", 1)


def cus_axe_auric():
    cus_axe("auric")


def cus_axe_up():
    placed(cus_axe, 0.12, -0.10, 0.62, 42)


def cus_axe_fire_up():
    placed(lambda: cus_axe("fire"), 0.12, -0.10, 0.62, 42)


def cus_axe_adrathic_up():
    placed(lambda: cus_axe("adrathic"), 0.12, -0.10, 0.62, 42)


def cus_burning(x0, x1, z=0.0, h=0.40, n=6):
    """Fire along both edges of a blade that lies along x."""
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        for s in (1, -1):
            l = h * (0.72 if (i + (s > 0)) % 2 else 1.0)
            tube([(x, 0.08, z + 0.06 * s, 0.09), (x - 0.02, 0.08, z + 0.20 * s, 0.11), (x + 0.12, 0.08, z + (0.16 + l * 0.55) * s, 0.06), (x + 0.26, 0.08, z + (0.20 + l) * s, 0.004)], "glow", 0.7, n=16)


def cus_edge_light(pts, y=-0.10, r=0.035):
    tube([(x, y, z, r) for x, z in pts], "glow", 1, n=40)


def cus_lance(burn):
    """The Venatari's lance: a straight leaf blade between two small wings."""
    cus_shaft(1.92, -0.50, (1.5, 1.0, 0.1))
    csm_slab([(-0.44, 0.12), (-0.78, 0.25), (-1.36, 0.17), (-1.98, 0.0), (-1.36, -0.17), (-0.78, -0.25), (-0.44, -0.12)], 0.14, "bone", 0, 0.055)
    csm_slab([(-0.46, 0.05), (-1.30, 0.05), (-1.50, 0.0), (-1.30, -0.05), (-0.46, -0.05)], 0.19, "main", 0, 0.015)
    csm_slab([(-0.10, -0.17), (-0.56, -0.17), (-0.64, 0.0), (-0.56, 0.17), (-0.10, 0.17), (0.0, 0.0)], 0.34, "main")
    blob(-0.32, -0.18, 0, 0.12, 0.06, 0.12, "glow")
    for s in (1, -1):
        for q, l in ((0.0, 0.62), (0.16, 0.50), (0.30, 0.38)):
            tube([(-0.38 + q, 0, 0.14 * s, 0.07), (-0.30 + q, 0, 0.36 * s * l / 0.5, 0.075), (-0.06 + q, 0, (0.18 + l * 0.9) * s, 0.004)], "main", 0.6, n=16)
    cus_hair(0.34, -0.04, 0.24, -0.50, 0.9, 5, 0.40, -0.06, 0.1)
    if burn:
        cus_burning(-0.80, -1.62, 0, 0.44, 5)
    else:
        for s in (1, -1):
            cus_edge_light([(-0.62, 0.20 * s), (-0.80, 0.255 * s), (-1.36, 0.17 * s), (-1.92, 0.01 * s)], -0.08, 0.05)


def cus_lance_tempered():
    placed(lambda: cus_lance(False), 0.08, -0.04, 0.66, 42)


def cus_lance_burning():
    placed(lambda: cus_lance(True), 0.08, -0.04, 0.66, 42)


def cus_greatblade(light="none"):
    """A Sister's executioner greatblade: long, one curved cutting edge."""
    tube([(0.98, 0, 0, 0.075), (1.72, 0, 0, 0.07)], "dark", 1, ribs=9, rib=0.2)
    blob(1.80, 0, 0, 0.13, 0.12, 0.13, "main")
    csm_slab([(0.86, 0.44), (1.00, 0.40), (1.04, 0.0), (1.00, -0.40), (0.86, -0.44), (0.88, 0.0)], 0.24, "main", 0, 0.05)
    blob(0.94, -0.14, 0, 0.11, 0.08, 0.11, "trim")
    csm_slab([(0.90, 0.17), (-1.30, 0.24), (-1.72, 0.34), (-1.98, 0.16), (-1.84, -0.12), (-1.40, -0.24), (0.90, -0.17)], 0.13, "bone", 0, 0.055)
    csm_slab([(0.84, 0.05), (-1.24, 0.08), (-1.36, 0.03), (-1.24, -0.03), (0.84, -0.05)], 0.18, "main", 0, 0.015)
    cus_hair(1.80, -0.06, 0.02, -0.56, 0.9, 5, 0.34, -0.04, 0.0)
    if light == "edge":
        cus_edge_light([(0.80, -0.17), (-1.38, -0.24), (-1.84, -0.12), (-1.98, 0.16)], -0.08, 0.065)
        cus_edge_light([(0.80, 0.02), (-1.30, 0.02)], -0.12, 0.035)
    elif light == "fire":
        cus_burning(0.56, -1.60, 0.02, 0.42, 8)


def cus_greatblade_up():
    placed(cus_greatblade, 0.02, 0.02, 0.64, 44)


def cus_greatblade_tempered():
    placed(lambda: cus_greatblade("edge"), 0.02, 0.02, 0.64, 44)


def cus_greatblade_burning():
    placed(lambda: cus_greatblade("fire"), 0.02, 0.02, 0.64, 44)


def cus_interceptor():
    """The jetbike's interceptor lance: a long cone, a round guard, light at its point."""
    def one():
        tube([(1.90, 0, 0, 0.08), (0.96, 0, 0, 0.08)], "dark", 1, ribs=6, rib=0.2)
        tube([(0.98, 0, 0, 0.18), (0.86, 0, 0, 0.42), (0.76, 0, 0, 0.46), (0.66, 0, 0, 0.30), (0.50, 0, 0, 0.23)], "main", 1, n=30, ring=32)
        csm_ring(0.80, 0.48, 0.04, "trim")
        tube([(0.52, 0, 0, 0.21), (-0.60, 0, 0, 0.15), (-1.40, 0, 0, 0.10)], "main", 1, ribs=6, rib=0.10)
        csm_slab([(-1.24, 0.17), (-1.50, 0.19), (-1.99, 0.0), (-1.50, -0.19), (-1.24, -0.17)], 0.14, "bone", 0, 0.05)
        for s in (1, -1):
            cus_edge_light([(-1.30, 0.18 * s), (-1.52, 0.18 * s), (-1.95, 0.01 * s)], -0.06, 0.03)
        for x in (0.30, -0.20, -0.70):
            csm_ring(x, 0.225 - 0.05 * (0.3 - x), 0.035, "trim")
    placed(one, 0.04, -0.02, 0.66, 40)


# guns: the muzzle is on the left


def cus_body(x0=0.0, x1=1.5, z0=-0.40, z1=0.40, eagle=True):
    """What the gun mounts share: a gold housing, black joints, a crimson field with the eagle."""
    csm_slab([(x0, z0 + 0.10), (x0 + 0.12, z0), (x1 - 0.24, z0), (x1, z0 + 0.22), (x1, z1 - 0.22), (x1 - 0.24, z1), (x0 + 0.12, z1), (x0, z1 - 0.10)], 0.56, "main", 0, 0.06)
    csm_box(x0 + 0.20, z0 + 0.13, x1 - 0.30, z1 - 0.13, 0.62, "trim", 0, 0.03)
    if eagle:
        cus_eagle((x0 + x1) / 2 - 0.05, (z0 + z1) / 2, 0.36 * (z1 - z0), "main", -0.34)


def cus_barrel(x0, x1, z, r, mat="main", tip="dark", bands=(), y=0.0):
    tube([(x0, y, z, r), (x1, y, z, r * 0.92)], mat, 1, n=10, ring=28)
    for x in bands:
        csm_ring(x, r * 1.28, 0.045, "dark", z, y)
    csm_ring(x1 + 0.05, r * 1.35, 0.06, "main", z, y)
    blob(x1 - 0.02, y, z, 0.04, r * 0.85, r * 0.85, tip)


def cus_twin_las():
    """The turret's twin lascannon."""
    cus_body(0.30, 1.80, -0.50, 0.50)
    for z in (0.26, -0.26):
        tube([(0.34, 0, z, 0.21), (-0.24, 0, z, 0.20)], "dark", 1, ribs=5, rib=0.16)
        cus_barrel(-0.20, -1.60, z, 0.13, "main", "glow", (-0.60, -0.95))
        tube([(-1.60, 0, z, 0.085), (-1.99, 0, z, 0.02)], "glow", 1, n=8)
    for x in (0.10, -0.30):
        csm_box(x - 0.06, -0.46, x + 0.06, 0.46, 0.40, "main", 0, 0.03)


def cus_fire_jet(x, z, k=1.0):
    """Fire out of a nozzle, to the left."""
    for q, l, r in ((0.0, 1.05, 0.22), (0.24, 0.80, 0.15), (-0.24, 0.80, 0.15)):
        tube([(x, 0.02, z, 0.09 * k), (x - 0.32 * l * k, 0.02, z + q * 0.6 * k, r * k), (x - 0.70 * l * k, 0.02, z + q * k, r * 0.7 * k), (x - l * k, 0.02, z + (q * 1.3 + 0.05) * k, 0.004)], "glow", 0.8, n=24)


def cus_heavy_flamers():
    """The bunker's heavy flamers."""
    cus_body(0.40, 1.80, -0.62, 0.62)
    for z in (0.36, -0.36):
        tube([(0.44, 0, z, 0.18), (-0.02, 0, z, 0.16), (-0.08, 0, z, 0.25), (-0.30, 0, z, 0.27)], "main", 1, n=30)
        for x in (0.24, 0.08):
            csm_ring(x, 0.21, 0.035, "dark", z)
        cus_fire_jet(-0.30, z, 1.45)


def cus_pallas():
    """The Pallas' cannons: two mounts of three barrels."""
    cus_body(0.50, 1.80, -0.54, 0.54)
    for z in (0.32, -0.32):
        tube([(0.54, 0, z, 0.25), (0.10, 0, z, 0.25)], "main", 1, n=8, ring=28)
        csm_ring(0.14, 0.28, 0.05, "trim", z)
        for a in (90, 210, 330):
            dy, dz = 0.11 * math.cos(math.radians(a)), 0.115 * math.sin(math.radians(a))
            tube([(0.12, dy, z + dz, 0.075), (-1.30, dy, z + dz, 0.07)], "main", 1, n=8)
            blob(-1.33, dy, z + dz, 0.03, 0.055, 0.055, "dark")
        for x in (-0.40, -1.10):
            csm_ring(x, 0.22, 0.06, "dark", z)
        for q, l in ((0.0, 0.60), (0.16, 0.38), (-0.16, 0.38)):
            tube([(-1.34, 0.02, z, 0.07), (-1.34 - l * 0.4, 0.02, z + q * 0.7, 0.11), (-1.34 - l, 0.02, z + q, 0.004)], "glow", 1, n=12)


def cus_caladius():
    """The Caladius' accelerator cannon: two long barrels between rails."""
    cus_body(0.55, 1.90, -0.46, 0.46)
    for z in (0.21, -0.21):
        tube([(0.60, 0, z, 0.17), (0.10, 0, z, 0.15)], "dark", 1, ribs=4, rib=0.18)
        cus_barrel(0.12, -1.80, z, 0.095, "bone", "dark")
        for i in range(5):
            csm_ring(-0.10 - 0.26 * i, 0.155, 0.045, "main", z)
    for z in (0.46, -0.46):
        csm_slab([(0.60, z - 0.07), (0.60, z + 0.07), (-1.20, z + 0.05), (-1.46, z), (-1.20, z - 0.05)], 0.26, "main", 0, 0.03)
    for x in (0.02, -0.78):
        csm_box(x - 0.05, -0.50, x + 0.05, 0.50, 0.34, "trim", 0, 0.03)


def cus_blaze():
    """Twin arachnus blaze cannons: prongs round a beam."""
    cus_body(0.50, 1.85, -0.58, 0.58)
    for z in (0.34, -0.34):
        tube([(0.54, 0, z, 0.24), (0.10, 0, z, 0.24), (0.02, 0, z, 0.16)], "main", 1, n=20)
        csm_ring(0.30, 0.27, 0.05, "trim", z)
        for s in (1, -1):
            csm_slab([(0.10, z + 0.10 * s), (-0.20, z + 0.25 * s), (-0.90, z + 0.25 * s), (-1.24, z + 0.10 * s), (-0.88, z + 0.14 * s), (-0.20, z + 0.13 * s)], 0.22, "main", 0, 0.03)
        for x in (-0.12, -0.44, -0.76):
            blob(x, 0, z, 0.10, 0.10, 0.10, "glow")
        tube([(0.04, 0, z, 0.055), (-1.10, 0, z, 0.075), (-1.98, 0, z, 0.02)], "glow", 1, n=14)


def cus_plasma():
    """The Coronus' plasma cannon: coils and a ball of light."""
    cus_body(0.50, 1.85, -0.52, 0.52)
    tube([(0.54, 0, 0, 0.30), (-1.0, 0, 0, 0.24)], "dark", 1, n=10)
    for x, r in ((0.34, 0.46), (0.0, 0.44), (-0.34, 0.42), (-0.68, 0.40)):
        csm_ring(x, r, 0.09, "main")
        csm_ring(x - 0.17, r * 0.78, 0.05, "glow")
    for s in (1, -1):
        csm_slab([(-0.80, 0.18 * s), (-0.84, 0.44 * s), (-1.40, 0.50 * s), (-1.84, 0.26 * s), (-1.40, 0.30 * s), (-1.02, 0.16 * s)], 0.28, "main", 0, 0.04)
    blob(-1.24, 0, 0, 0.29, 0.25, 0.25, "glow")


def cus_storm_bolter():
    """The lastrum storm bolter: two short barrels, two drums."""
    cus_body(0.0, 1.50, -0.34, 0.42)
    for z in (0.20, -0.12):
        cus_barrel(0.04, -1.20, z, 0.125, "main", "dark", (-0.30, -0.60))
        for q, l in ((0.0, 0.62), (0.14, 0.36), (-0.14, 0.36)):
            tube([(-1.24, 0.02, z, 0.06), (-1.24 - l * 0.4, 0.02, z + q * 0.6, 0.10), (-1.24 - l, 0.02, z + q, 0.004)], "glow", 1, n=12)
    for x in (0.36, 1.00):
        tube([(x, -0.32, -0.56, 0.29), (x, 0.20, -0.56, 0.29)], "main", 1, n=8, ring=36)
        tube([(x, -0.34, -0.56, 0.18), (x, -0.38, -0.56, 0.18)], "trim", 1, n=5, ring=30)


def cus_las_pulser():
    """The corvae las-pulser: a fat ribbed barrel, a lens."""
    cus_body(0.30, 1.75, -0.48, 0.48)
    tube([(0.34, 0, 0, 0.36), (-0.90, 0, 0, 0.32)], "dark", 1, ribs=9, rib=0.14, n=70)
    for x in (0.16, -0.36, -0.88):
        csm_ring(x, 0.44, 0.08, "main")
    for z in (0.40, -0.40):
        csm_box(-0.90, z - 0.05, 0.20, z + 0.05, 0.16, "main", 0, 0.03)
    tube([(-0.90, 0, 0, 0.30), (-1.16, 0, 0, 0.36), (-1.24, 0, 0, 0.36)], "main", 1, n=12, ring=32)
    blob(-1.26, 0, 0, 0.09, 0.28, 0.28, "glow")
    tube([(-1.24, 0, 0, 0.20), (-1.60, 0, 0, 0.11), (-1.98, 0, 0, 0.02)], "glow", 1, n=14)


def cus_plasma_fist():
    """The Telemon's fist, plasma between its fingers."""
    csm_slab([(0.40, -0.50), (1.60, -0.62), (1.84, -0.30), (1.84, 0.30), (1.60, 0.62), (0.40, 0.50)], 0.66, "main", 0, 0.07)
    csm_box(0.92, -0.42, 1.60, 0.42, 0.72, "trim", 0, 0.03)
    cus_eagle(1.26, 0.02, 0.32, "main", -0.38)
    csm_box(0.24, -0.52, 0.44, 0.52, 0.70, "dark", 0, 0.05)
    csm_slab([(0.28, -0.48), (0.28, 0.48), (-0.36, 0.54), (-0.46, 0.0), (-0.36, -0.54)], 0.56, "main", 0, 0.07)
    for z in (0.42, 0.14, -0.14, -0.42):
        tube([(-0.36, -0.10, z, 0.135), (-0.74, -0.14, z * 1.10, 0.13), (-1.04, -0.14, z * 0.98, 0.10)], "main", 1, n=16)
        blob(-0.72, -0.16, z * 1.10, 0.10, 0.15, 0.145, "dark")
    for z in (0.24, -0.24):
        tube([(-0.40, -0.34, z, 0.13), (-0.66, -0.36, z, 0.15)], "main", 1, n=8)
        blob(-0.70, -0.36, z, 0.07, 0.11, 0.11, "glow")
        cus_fire_jet(-0.76, z, 1.10)


def cus_particle():
    """The Telemon's particle lance: a gun like a spear, light running down its split barrel."""
    cus_body(0.60, 1.85, -0.44, 0.44)
    for s in (1, -1):
        csm_slab([(0.66, 0.15 * s), (0.66, 0.36 * s), (-0.30, 0.34 * s), (-1.30, 0.22 * s), (-1.72, 0.09 * s), (-1.24, 0.12 * s)], 0.30, "main", 0, 0.045)
    tube([(0.70, 0, 0, 0.085), (-1.10, 0, 0, 0.075), (-1.99, 0, 0, 0.02)], "glow", 1, n=20)
    for x in (0.30, -0.20, -0.70):
        csm_box(x - 0.06, -0.38 + 0.03 * (0.3 - x), x + 0.06, 0.38 - 0.03 * (0.3 - x), 0.40, "trim", 0, 0.03)


def cus_balistus():
    """The balistus launcher on an Allarus' wrist: a block of six tubes, one grenade out."""
    csm_slab([(0.50, -0.42), (1.70, -0.34), (1.86, 0.0), (1.70, 0.34), (0.50, 0.42)], 0.60, "main", 0, 0.07)
    csm_box(0.72, -0.24, 1.56, 0.24, 0.66, "trim", 0, 0.03)
    cus_eagle(1.14, 0.02, 0.28, "main", -0.35)
    csm_slab([(-0.72, -0.62), (0.56, -0.62), (0.56, 0.62), (-0.72, 0.62)], 0.62, "main", 0, 0.06)
    csm_box(-0.50, -0.50, 0.36, 0.50, 0.68, "dark", 0, 0.03)
    for z in (0.32, 0.0, -0.32):
        tube([(0.30, -0.34, z, 0.12), (-0.80, -0.34, z, 0.12)], "main", 1, n=8)
        csm_ring(-0.80, 0.155, 0.06, "main", z, -0.34)
        blob(-0.88, -0.34, z, 0.03, 0.10, 0.10, "dark")
    tube([(-1.24, -0.34, 0.0, 0.10), (-1.30, -0.34, 0.0, 0.17), (-1.62, -0.34, 0.0, 0.17), (-1.80, -0.34, 0.0, 0.06)], "trim", 1, n=20)
    csm_ring(-1.36, 0.19, 0.04, "main", 0.0, -0.34)
    tube([(-1.24, -0.34, 0, 0.09), (-1.06, -0.34, 0.02, 0.12), (-0.86, -0.34, 0, 0.01)], "glow", 1, n=12)


def cus_balistus_up():
    placed(cus_balistus, 0.04, 0.0, 0.56, 24)


def cus_adrastus(kind):
    """The Sagittarum's adrastus gun: a heavy stock, two muzzles, one over the other."""
    cus_body(0.10, 1.30, -0.34, 0.40)
    csm_slab([(1.24, 0.24), (1.84, 0.30), (1.92, -0.40), (1.66, -0.44), (1.24, -0.16)], 0.36, "main", 0, 0.05)
    tube([(0.92, 0, -0.34, 0.12), (1.06, 0, -0.76, 0.11)], "dark", 1, ribs=4, rib=0.18)
    if kind == "beam":
        for s in (1, -1):
            csm_slab([(0.14, 0.12 + 0.10 * s), (-0.20, 0.12 + 0.27 * s), (-1.00, 0.12 + 0.24 * s), (-1.30, 0.12 + 0.09 * s), (-0.96, 0.12 + 0.12 * s), (-0.18, 0.12 + 0.14 * s)], 0.26, "main", 0, 0.03)
        for x in (-0.10, -0.40, -0.70):
            csm_ring(x, 0.13, 0.05, "glow", 0.12)
        tube([(0.10, 0, 0.12, 0.05), (-1.20, 0, 0.12, 0.08), (-1.99, 0, 0.12, 0.02)], "glow", 1, n=16)
        cus_barrel(0.14, -0.70, -0.24, 0.10, "main", "dark", (-0.24,))
        csm_slab([(0.24, -0.34), (0.60, -0.34), (0.56, -0.74), (0.20, -0.74)], 0.30, "dark")
    else:
        cus_barrel(0.14, -0.80, 0.18, 0.13, "main", "dark", (-0.20, -0.46))
        cus_barrel(0.14, -0.56, -0.14, 0.12, "dark", "glow")
        tube([(0.44, -0.30, -0.56, 0.30), (0.44, 0.18, -0.56, 0.30)], "main", 1, n=8, ring=36)
        tube([(0.44, -0.32, -0.56, 0.19), (0.44, -0.36, -0.56, 0.19)], "trim", 1, n=5, ring=30)
        for q, l in ((0.0, 0.70), (0.18, 0.42), (-0.18, 0.42)):
            tube([(-0.86, 0.02, 0.18, 0.07), (-0.86 - l * 0.4, 0.02, 0.18 + q * 0.6, 0.12), (-0.86 - l, 0.02, 0.18 + q, 0.004)], "glow", 1, n=12)


def cus_disintegrator():
    cus_adrastus("beam")


def cus_carbine():
    placed(lambda: cus_adrastus("bolt"), 0.0, 0.02, 0.60, 26)


def cus_grenade():
    tube([(0, 0, -0.42, 0.20), (0, 0, -0.34, 0.27), (0, 0, 0.16, 0.27), (0, 0, 0.40, 0.16), (0, 0, 0.50, 0.02)], "main", 1, n=24, ring=28)
    csm_ring_z(-0.16, 0.30, 0.07, "trim")
    csm_ring_z(0.12, 0.29, 0.04, "glow")


def cus_launcher():
    """A grenade launcher under a spear's gun, a grenade beside it."""
    def gun():
        cus_body(-0.20, 1.00, -0.10, 0.52)
        cus_barrel(-0.16, -0.86, 0.26, 0.11, "main", "dark", (-0.44,))
        tube([(0.80, 0, -0.32, 0.23), (-0.70, 0, -0.32, 0.23)], "main", 1, n=8, ring=30)
        for x in (0.56, 0.0, -0.66):
            csm_ring(x, 0.28, 0.06, "trim" if x == 0.0 else "main", -0.32)
        blob(-0.74, 0, -0.32, 0.04, 0.18, 0.18, "dark")
    placed(gun, 0.10, 0.16, 0.86, 26)
    placed(cus_grenade, -0.44, -0.50, 0.92, 22, -0.6)


# points and buildings


def cus_post():
    """A taken point: a golden pylon under the eagle."""
    csm_slab([(-0.70, -1.0), (0.70, -1.0), (0.54, -0.74), (-0.54, -0.74)], 0.80, "main", 0, 0.05)
    csm_slab([(-0.40, -0.76), (0.40, -0.76), (0.24, 0.28), (-0.24, 0.28)], 0.50, "main", 0, 0.05)
    csm_slab([(-0.22, -0.62), (0.22, -0.62), (0.13, 0.12), (-0.13, 0.12)], 0.12, "trim", -0.26, 0.02)
    tube([(0, -0.36, -0.54, 0.05), (0, -0.36, 0.04, 0.05)], "glow", 1, n=8)
    csm_box(-0.36, 0.24, 0.36, 0.36, 0.60, "main", 0, 0.04)
    cus_eagle(0, 0.66, 0.74, "main", -0.10)
    for s in (1, -1):
        tube([(0.56 * s, -0.10, -0.76, 0.07), (0.56 * s, -0.10, -0.34, 0.06), (0.56 * s, -0.10, -0.18, 0.004)], "bone", 1, n=12)


def cus_generator():
    """A tapped power point: a bound sun between columns."""
    csm_slab([(-0.86, -1.0), (0.86, -1.0), (0.72, -0.72), (-0.72, -0.72)], 0.90, "main", 0, 0.05)
    csm_box(-0.74, -0.76, 0.74, -0.64, 0.80, "trim", 0, 0.03)
    blob(0, 0, -0.02, 0.42, 0.40, 0.42, "glow")
    for s in (1, -1):
        tube([(0.62 * s, 0, -0.66, 0.12), (0.62 * s, 0, 0.62, 0.11)], "main", 1, ribs=2, rib=0.1)
        csm_box(0.62 * s - 0.17, 0.58, 0.62 * s + 0.17, 0.72, 0.36, "main", 0, 0.04)
        tube([(0.62 * s, 0, 0.72, 0.10), (0.62 * s, 0, 0.98, 0.004)], "bone", 1, n=8)
        tube([(0.60 * s, 0, 0.20, 0.06), (0.42 * s, 0, 0.14, 0.07)], "dark", 1, n=6)
        tube([(0.60 * s, 0, -0.24, 0.06), (0.42 * s, 0, -0.18, 0.07)], "dark", 1, n=6)
    for a in (28, -28):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        tube([(0.50 * math.cos(w) * c, -0.50 * math.sin(w), -0.02 + 0.50 * math.cos(w) * q, 0.045) for w in [2 * math.pi * i / 24 for i in range(25)]], "main", 1, n=72)
    csm_box(-0.56, 0.60, 0.56, 0.70, 0.30, "main", 0, 0.03)


def cus_expand():
    """A building gets larger: a golden gate, towers, the eagle over it."""
    csm_box(-1.0, -1.0, 1.0, -0.86, 0.80, "main", 0, 0.04)
    csm_slab([(-0.46, -0.88), (0.46, -0.88), (0.46, 0.18), (0.0, 0.40), (-0.46, 0.18)], 0.56, "main", 0, 0.04)
    csm_slab([(-0.25, -0.88), (0.25, -0.88), (0.25, -0.30), (0.0, -0.06), (-0.25, -0.30)], 0.12, "glow", -0.28, 0.02)
    cus_eagle(0, 0.64, 0.52, "main", -0.10)
    for s in (1, -1):
        csm_slab([(0.50 * s, -0.88), (0.96 * s, -0.88), (0.90 * s, 0.30), (0.56 * s, 0.30)], 0.64, "main", 0, 0.05)
        csm_box(0.60 if s > 0 else -0.86, -0.72, 0.86 if s > 0 else -0.60, 0.10, 0.10, "trim", -0.32, 0.03)
        csm_box(0.48 if s > 0 else -0.98, 0.26, 0.98 if s > 0 else -0.48, 0.38, 0.72, "main", 0, 0.03)
        tube([(0.73 * s, 0, 0.38, 0.20), (0.73 * s, 0, 0.60, 0.16), (0.73 * s, 0, 0.96, 0.004)], "main", 1, n=20)


# commanders' lasting bonuses


def cus_shield_host():
    """The captain and his host."""
    cus_crowd(cus_helmet, 0.58)


def cus_conclave():
    cus_crowd(cus_allarus, 0.60)


def cus_tower(k=1.0, y=0.4, mark=True):
    """A praesidium shield."""
    csm_slab([(x * k, z * k) for x, z in ((-0.66, 0.84), (0.0, 0.98), (0.66, 0.84), (0.74, 0.0), (0.58, -0.74), (0.0, -1.0), (-0.58, -0.74), (-0.74, 0.0))], 0.18, "main", y + 0.04, 0.06)
    csm_slab([(x * k, z * k) for x, z in ((-0.52, 0.70), (0.0, 0.82), (0.52, 0.70), (0.58, 0.0), (0.45, -0.62), (0.0, -0.84), (-0.45, -0.62), (-0.58, 0.0))], 0.22, "trim", y, 0.03)
    if mark:
        csm_slab([(-0.06 * k, 0.82 * k), (0.06 * k, 0.82 * k), (0.06 * k, -0.82 * k), (-0.06 * k, -0.82 * k)], 0.28, "main", y, 0.03)
        cus_eagle(0, 0.16 * k, 0.52 * k, "main", y - 0.18)
        blob(0, y - 0.26, 0.10 * k, 0.09 * k, 0.06, 0.09 * k, "glow")


def cus_conclave_hard():
    """They do not give way: an Allarus helmet before a shield."""
    cus_tower(1.0, 0.7, False)
    placed(cus_allarus, 0, -0.06, 0.72, 0, -0.2)


def cus_bulwark():
    """Golden Bulwark: blows glance off a shield."""
    placed(lambda: cus_tower(1.0, 0.0), 0.10, -0.02, 0.92, -8)
    for x, z, a, l in ((-0.62, 0.62, 145, 0.34), (-0.74, 0.40, 172, 0.24), (-0.46, 0.80, 116, 0.22), (-0.70, 0.20, 200, 0.24)):
        w = math.radians(a)
        tube([(x, -0.3, z, 0.055), (x + l * math.cos(w), -0.3, z + l * math.sin(w), 0.004)], "glow", 1, n=6)


def cus_breast(y=0.0):
    """A breastplate from the front, the eagle on it."""
    for s in (1, -1):
        plate([(0.0, 0.52), (0.34 * s, 0.64), (0.64 * s, 0.42), (0.60 * s, -0.10), (0.42 * s, -0.56), (0.0, -0.78)][::s], 0.26, "main", y, 0.09)
        plate([(0.56 * s, 0.64), (0.98 * s, 0.52), (1.04 * s, 0.10), (0.80 * s, -0.08), (0.58 * s, 0.14)][::s], 0.24, "main", y + 0.05, 0.08)
        tube([(0.58 * s, y - 0.10, 0.12, 0.05), (0.80 * s, y - 0.10, -0.09, 0.05), (1.04 * s, y, 0.10, 0.05)], "trim", 1)
        for i in range(3):
            csm_slab([((0.06 + 0.17 * i) * s, -0.64), ((0.20 + 0.17 * i) * s, -0.62), ((0.20 + 0.17 * i) * s, -0.92 + 0.05 * i), ((0.13 + 0.17 * i) * s, -1.0 + 0.05 * i), ((0.06 + 0.17 * i) * s, -0.92 + 0.05 * i)], 0.10, "trim", y - 0.05, 0.02)
    csm_slab([(-0.48, -0.52), (0.48, -0.52), (0.44, -0.68), (-0.44, -0.68)], 0.40, "dark", y, 0.04)
    cus_eagle(0, 0.08, 0.50, "main", y - 0.34)


def cus_warding():
    """Rites of Warding: a breastplate in a ring of light."""
    cus_circle(0.96, 0, 0, 0.05, "glow", 0.6)
    placed(cus_breast, 0, 0.06, 0.84)


def cus_wrath():
    """Rites of Wrath: a gauntlet holds a spear up into the light."""
    cus_rays(0, 0.50, 0.24, 0.98, 14, 0.7, 0.08, 0.2)
    tube([(0, 0, -0.98, 0.06), (0, 0, 0.16, 0.06)], "dark", 1, n=8)
    csm_slab([(-0.07, 0.14), (-0.21, 0.36), (-0.12, 0.66), (0.0, 1.0), (0.12, 0.66), (0.21, 0.36), (0.07, 0.14)], 0.14, "bone", 0, 0.05)
    csm_box(-0.15, 0.06, 0.15, 0.20, 0.24, "main", 0, 0.03)
    csm_slab([(0.16, -0.99), (0.66, -0.99), (0.44, -0.44), (0.10, -0.44)], 0.42, "main", 0.05, 0.05)
    csm_slab([(0.12, -0.60), (0.52, -0.60), (0.48, -0.46), (0.08, -0.46)], 0.50, "trim", 0.05, 0.03)
    for i in range(4):
        z = -0.40 + 0.135 * i
        tube([(0.24, -0.02, z, 0.085), (0.04, -0.20, z, 0.085), (-0.16, -0.12, z, 0.075), (-0.17, 0.04, z, 0.05)], "main", 1, n=16)
    tube([(0.26, -0.04, -0.34, 0.10), (0.16, -0.24, -0.10, 0.09), (0.0, -0.28, 0.02, 0.07)], "main", 1, n=16)


def cus_bolt_shell():
    tube([(0, 0, -0.80, 0.29), (0, 0, -0.70, 0.29)], "main", 1, n=6, ring=28)
    tube([(0, 0, -0.72, 0.25), (0, 0, -0.06, 0.25)], "main", 1, n=8, ring=28)
    csm_ring_z(-0.44, 0.27, 0.07, "trim")
    tube([(0, 0, -0.06, 0.23), (0, 0, 0.20, 0.23), (0, 0, 0.52, 0.15), (0, 0, 0.80, 0.004)], "bone", 1, n=30, ring=28)
    csm_ring_z(0.02, 0.26, 0.045)


def cus_honed():
    """The executioner's shot, honed."""
    cus_circle(0.92, 0, 0, 0.05, "glow", 0.5)
    for i in range(4):
        a = math.pi * i / 2
        tube([(0.70 * math.cos(a), 0.4, 0.70 * math.sin(a), 0.05), (1.0 * math.cos(a), 0.4, 1.0 * math.sin(a), 0.05)], "glow", 1, n=6)
    placed(cus_bolt_shell, 0.0, 0.0, 0.98, -36, -0.2)


def cus_laurel(r=0.86, n=8, y=0.3, z=0.0, mat="main"):
    """A wreath, open at the top."""
    for s in (1, -1):
        for i in range(n):
            a = math.radians(-82 + 142 * i / (n - 1))
            x0, z0 = r * math.cos(a), r * math.sin(a)
            for q in (0.62, -0.42):
                b = a + math.pi / 2 - q
                tube([(x0 * s, y, z + z0, 0.03), ((x0 + 0.13 * math.cos(b)) * s, y - 0.04, z + z0 + 0.13 * math.sin(b), 0.065), ((x0 + 0.29 * math.cos(b)) * s, y, z + z0 + 0.29 * math.sin(b), 0.004)], mat, 0.6, n=10)
        tube([(r * math.cos(math.radians(-90 + 150 * i / 10)) * s, y, z + r * math.sin(math.radians(-90 + 150 * i / 10)), 0.028) for i in range(11)], mat, 1, n=30)


def cus_strategist():
    """Master Strategist: a spear on a map of stars, a wreath round it."""
    cus_laurel(0.84, 8, 0.2, -0.04)
    pts = [(-0.44, -0.34), (-0.22, 0.10), (0.10, -0.16), (0.40, 0.26)]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        tube([(x0, 0, z0, 0.03), (x1, 0, z1, 0.03)], "glow", 1, n=6)
    for x, z in pts:
        blob(x, -0.05, z, 0.10, 0.08, 0.10, "glow")
    csm_slab([(-0.08, 0.44), (-0.16, 0.58), (0.0, 1.0), (0.16, 0.58), (0.08, 0.44)], 0.12, "bone", -0.1, 0.04)
    csm_box(-0.18, 0.36, 0.18, 0.46, 0.22, "main", -0.1, 0.03)


def cus_marked():
    """Marked by the Emperor: the eagle burnt over a foe's head."""
    csm_skull(0, -0.42, 0.52, 0.0)
    cus_rays(0, 0.46, 0.30, 0.94, 12, 0.6, 0.06, 0.26)
    cus_eagle(0, 0.44, 0.74, "glow", -0.1)


def cus_auspex():
    """An auspex: a screen in a golden case, what it found."""
    csm_slab([(-0.66, -0.56), (0.66, -0.56), (0.74, 0.0), (0.56, 0.62), (-0.56, 0.62), (-0.74, 0.0)], 0.40, "main", 0, 0.07)
    csm_box(-0.18, -0.99, 0.18, -0.54, 0.30, "dark", 0, 0.05)
    tube([(0, -0.18, 0.05, 0.47), (0, -0.23, 0.05, 0.47)], "dark", 1, n=4, ring=44)
    for r in (0.40, 0.24):
        cus_circle(r, 0, 0.05, 0.022, "glow", -0.28)
    tube([(0, -0.30, 0.05, 0.03), (0.28, -0.30, 0.32, 0.03)], "glow", 1, n=6)
    for x, z in ((-0.20, 0.20), (0.13, -0.17), (0.24, 0.10)):
        blob(x, -0.30, z, 0.055, 0.04, 0.055, "glow")
    for s in (1, -1):
        blob(0.56 * s, -0.22, -0.40, 0.08, 0.06, 0.08, "trim")
        tube([(0.40 * s, 0, 0.60, 0.045), (0.40 * s, 0, 0.92, 0.035)], "main", 1, n=6)
        blob(0.40 * s, 0, 0.94, 0.07, 0.07, 0.07, "glow")


def cus_wing(s, x=0.0, z=0.0, k=1.0, y=0.2, up=30, mat="main"):
    """A wing of metal feathers to one side."""
    for row, (n, l0, l1, r, d) in enumerate(((6, 1.0, 0.50, 0.09, 0.0), (4, 0.58, 0.34, 0.085, -0.08))):
        for i in range(n):
            t = i / (n - 1)
            a = math.radians(up - 78 * t)
            l = l0 + (l1 - l0) * t
            bx, bz = 0.06 + 0.10 * (1 - t), 0.16 - 0.30 * t
            tube([(x + s * k * bx, y + d, z + k * bz, 0.06 * k), (x + s * k * (bx + 0.5 * l * math.cos(a)), y + d, z + k * (bz + 0.5 * l * math.sin(a) + 0.03), r * k), (x + s * k * (bx + l * math.cos(a)), y + d, z + k * (bz + l * math.sin(a)), 0.004)], mat, 0.5, n=16)


def cus_bike():
    """A Dawneagle jetbike, nose on: eagle prow, wings, the rider's helmet."""
    for s in (1, -1):
        cus_wing(s, 0.12 * s, -0.20, 0.96, 0.25, 30)
        tube([(0.24 * s, 0.1, -0.52, 0.10), (0.50 * s, 0.05, -0.62, 0.16), (0.60 * s, 0.0, -0.60, 0.15)], "main", 1, n=14)
        blob(0.60 * s, -0.10, -0.60, 0.10, 0.08, 0.10, "glow")
    placed(cus_helmet, 0, 0.46, 0.44, 0, 0.3)
    csm_slab([(-0.28, 0.10), (0.28, 0.10), (0.34, -0.30), (0.14, -0.84), (0.0, -0.96), (-0.14, -0.84), (-0.34, -0.30)], 0.50, "main", -0.10, 0.08)
    csm_slab([(-0.12, 0.00), (0.12, 0.00), (0.15, -0.28), (0.0, -0.74), (-0.15, -0.28)], 0.12, "trim", -0.36, 0.03)
    tube([(0, -0.40, -0.06, 0.10), (0, -0.52, -0.22, 0.10), (0, -0.54, -0.44, 0.05), (0, -0.48, -0.56, 0.004)], "main", 0.9, n=16)
    for s in (1, -1):
        blob(0.13 * s, -0.42, -0.14, 0.05, 0.04, 0.035, "glow", 16 * s)


def cus_escort():
    """The captain's escort: three jetbikes."""
    placed(cus_bike, -0.52, 0.34, 0.50, 0, 0.8)
    placed(cus_bike, 0.52, 0.34, 0.50, 0, 0.8)
    placed(cus_bike, 0, -0.16, 0.80, 0, -0.5)


def cus_swift_charge():
    """Swift Charge: a lance head with wings, the wind behind it."""
    def one():
        for s in (1, -1):
            cus_wing(s, 0.0, -0.18, 0.74, 0.1, -8)
        csm_slab([(-0.10, -0.10), (-0.25, 0.20), (-0.12, 0.60), (0.0, 1.06), (0.12, 0.60), (0.25, 0.20), (0.10, -0.10)], 0.16, "bone", -0.1, 0.055)
        csm_slab([(-0.05, -0.06), (-0.06, 0.40), (0.0, 0.66), (0.06, 0.40), (0.05, -0.06)], 0.22, "main", -0.1, 0.02)
        csm_box(-0.20, -0.24, 0.20, -0.06, 0.34, "main", -0.1, 0.05)
        tube([(0, -0.1, -0.22, 0.09), (0, -0.1, -0.80, 0.08)], "dark", 1, n=8)
    placed(one, 0.08, 0.06, 0.88, -44)
    for x, z, l in ((-0.62, -0.20, 0.50), (-0.30, -0.56, 0.52), (-0.80, -0.62, 0.30)):
        tube([(x + 0.1, 0.3, z + 0.1, 0.055), (x + 0.1 - l * 0.7, 0.3, z + 0.1 - l * 0.7, 0.004)], "glow", 1, n=6)


def cus_rendax():
    """Rendax Stance: an axe comes down, the arc of its blow behind it."""
    tube([(0.94 * math.cos(math.radians(158 - 12 * i)), 0.5, -0.10 + 0.94 * math.sin(math.radians(158 - 12 * i)), 0.02 + 0.014 * i) for i in range(10)], "glow", 0.7, n=60)
    def head():
        tube([(0, 0, -1.06, 0.065), (0, 0, 0.66, 0.065)], "dark", 1, n=8)
        csm_slab([(0.08, 0.02), (0.36, -0.20), (0.62, -0.18), (0.80, 0.16), (0.76, 0.52), (0.52, 0.80), (0.34, 0.66), (0.08, 0.50)], 0.14, "bone", 0, 0.05)
        csm_slab([(0.05, 0.08), (0.34, 0.02), (0.42, 0.26), (0.34, 0.50), (0.05, 0.44)], 0.20, "main", 0, 0.03)
        csm_slab([(-0.08, 0.12), (-0.40, 0.26), (-0.08, 0.40)], 0.14, "bone", 0, 0.045)
        csm_box(-0.13, 0.04, 0.13, 0.48, 0.30, "main", 0, 0.04)
        blob(0, -0.18, 0.26, 0.08, 0.05, 0.08, "glow")
        for z in (-0.9, -0.4):
            csm_ring_z(z, 0.10, 0.05, "main")
    placed(head, 0.0, -0.06, 0.94, 38)


def cus_refuse():
    """Refuse to Fall: a cracked helmet, light in the cracks."""
    cus_circle(0.94, 0, 0, 0.05, "glow", 0.7)
    placed(lambda: cus_helmet(False), 0, 0.06, 0.94)
    for pts in ([(0.46, 0.50), (0.30, 0.34), (0.36, 0.22), (0.20, 0.10)], [(0.30, 0.34), (0.16, 0.42), (0.10, 0.56)], [(-0.44, -0.24), (-0.30, -0.36), (-0.36, -0.50), (-0.22, -0.66)]):
        csm_bolt(pts, 0.055, -0.62)


def cus_execution():
    """Swift Execution: a blade through a skull."""
    csm_skull(0, -0.34, 0.60, 0.0)
    csm_slab([(-0.16, 0.98), (0.16, 0.98), (0.15, 0.30), (0.0, -0.10), (-0.15, 0.30)], 0.14, "bone", -0.62, 0.05)
    csm_slab([(-0.055, 0.98), (0.055, 0.98), (0.05, 0.34), (0.0, 0.18), (-0.05, 0.34)], 0.20, "main", -0.62, 0.02)
    for s in (1, -1):
        csm_bolt([(0.05 * s, 0.10), (0.20 * s, 0.00), (0.16 * s, 0.12), (0.36 * s, 0.10)], 0.05, -0.64)
        for x, a, l in ((0.40, 62, 0.44), (0.62, 40, 0.34)):
            w = math.radians(a)
            tube([(x * s, 0.3, 0.30, 0.06), ((x + l * math.cos(w)) * s, 0.3, 0.30 + l * math.sin(w), 0.004)], "glow", 1, n=6)


def cus_blinding():
    """Blinding Speed: a golden wing before the sun."""
    blob(-0.16, 0.6, 0.12, 0.44, 0.12, 0.44, "glow")
    cus_rays(-0.16, 0.12, 0.46, 1.0, 16, 0.6, 0.09)
    placed(lambda: cus_wing(1, 0, 0, 1.0, 0.0, 34), -0.60, -0.30, 1.42, 0, -0.3)
    blob(-0.48, -0.40, -0.32, 0.17, 0.14, 0.24, "main", 20)


def cus_example():
    """Golden Example: a helmet before the sun."""
    cus_rays(0, 0.02, 0.60, 1.04, 20, 0.7, 0.08)
    cus_circle(0.70, 0, 0.02, 0.07, "main", 0.6)
    placed(cus_helmet, 0, -0.08, 0.78, 0, -0.1)


def cus_sister():
    """A Sister of Silence: shorn head, a high crest of hair, the grille over her mouth."""
    for i in range(7):
        t = (i - 3) / 3
        tube([(0.05 * t, 0.10, 0.66, 0.06), (0.16 * t, 0.10, 0.96 - 0.03 * abs(t), 0.09), (0.42 * t, 0.16, 0.92 - 0.24 * abs(t), 0.07), (0.60 * t, 0.2, 0.48 - 0.34 * abs(t), 0.004)], "trim", 0.8, n=20)
    csm_ring_z(0.66, 0.13, 0.05, "main")
    blob(0, 0.06, 0.24, 0.45, 0.46, 0.50, "bone")
    for s in (1, -1):
        tube([(0.44 * s, 0.05, 0.20, 0.09), (0.40 * s, -0.10, -0.20, 0.13), (0.22 * s, -0.26, -0.50, 0.12)], "bone", 1)
        blob(0.18 * s, -0.36, 0.17, 0.125, 0.07, 0.055, "dark", 8 * s)
        tube([(0.06 * s, -0.42, 0.25, 0.03), (0.18 * s, -0.42, 0.31, 0.035), (0.32 * s, -0.32, 0.27, 0.02)], "dark", 1, n=12)
        tube([(0.17 * s, -0.42, 0.10, 0.022), (0.18 * s, -0.42, -0.04, 0.012)], "trim", 1, n=6)
        csm_slab([(0.42 * s, -0.36), (0.94 * s, -0.62), (1.0 * s, -1.0), (0.30 * s, -1.0)], 0.40, "main", 0.05, 0.06)
    tube([(0, -0.44, 0.20, 0.04), (0, -0.52, 0.02, 0.055)], "bone", 1, n=8)
    csm_slab([(-0.40, -0.02), (-0.22, 0.00), (0.0, -0.05), (0.22, 0.00), (0.40, -0.02), (0.36, -0.42), (0.16, -0.72), (-0.16, -0.72), (-0.36, -0.42)], 0.40, "main", -0.26, 0.06)
    for i in range(5):
        x = -0.20 + 0.10 * i
        csm_box(x - 0.022, -0.54 + 0.5 * abs(x), x + 0.022, -0.16, 0.10, "dark", -0.45, 0.012)
    csm_slab([(-0.40, -0.62), (0.40, -0.62), (0.34, -1.0), (-0.34, -1.0)], 0.44, "main", 0.05, 0.06)


def cus_vigil():
    """Centura's Vigil: the silent face, a ring nothing passes."""
    cus_circle(0.92, 0, 0, 0.07, "main", 0.7)
    placed(cus_sister, 0, -0.06, 0.80)


def cus_vigil_hunt():
    """Witch Hunt: the same, her blade drawn and burning."""
    placed(cus_sister, -0.18, -0.06, 0.84)
    def blade_():
        csm_slab([(-0.10, -0.40), (0.10, -0.40), (0.11, 0.70), (0.02, 1.02), (-0.10, 0.80)], 0.10, "bone", 0, 0.04)
        csm_box(-0.28, -0.52, 0.28, -0.40, 0.18, "main", 0, 0.03)
        tube([(0, 0, -0.50, 0.06), (0, 0, -0.92, 0.055)], "dark", 1, ribs=5, rib=0.2)
        for i in range(5):
            for s in (1, -1):
                z = -0.24 + 0.24 * i + 0.06 * s
                tube([(0.08 * s, 0.05, z, 0.07), (0.20 * s, 0.05, z + 0.08, 0.075), (0.27 * s, 0.05, z + 0.32, 0.004)], "glow", 0.8, n=10)
    placed(blade_, 0.62, -0.02, 0.92, 10, -0.7)


def cus_vigil_swift():
    """Swift Vigil: the same face between wings."""
    for s in (1, -1):
        cus_wing(s, 0.12 * s, 0.10, 0.92, 0.6, 46)
    placed(cus_sister, 0, -0.12, 0.76)


# an ability of their own


def cus_shackle():
    """Moment Shackle: an hourglass in chains."""
    for z in (0.80, -0.80):
        csm_slab([(-0.54, z - 0.10), (0.54, z - 0.10), (0.60, z), (0.54, z + 0.10), (-0.54, z + 0.10), (-0.60, z)], 0.60, "main", 0, 0.05)
    for s in (1, -1):
        tube([(0.46 * s, 0, -0.72, 0.055), (0.46 * s, 0, 0.72, 0.055)], "main", 1, ribs=3, rib=0.3)
        tube([(0, 0, 0.0, 0.06), (0, 0, 0.16 * s, 0.12), (0, 0, 0.42 * s, 0.33), (0, 0, 0.70 * s, 0.36)], "bone", 1, n=30, ring=32)
    tube([(0, -0.16, -0.68, 0.32), (0, -0.16, -0.52, 0.26), (0, -0.14, -0.34, 0.03)], "glow", 1, n=16)
    tube([(0, -0.16, 0.16, 0.05), (0, -0.16, 0.34, 0.23), (0, -0.16, 0.46, 0.27)], "glow", 1, n=16)
    for a, y in ((1, -0.52), (-1, -0.60)):
        csm_links([(-0.90, 0.62 * a), (-0.45, 0.32 * a), (0.0, 0.0), (0.45, -0.32 * a), (0.90, -0.62 * a)], 0.13, "dark", y)
    csm_slab([(-0.17, -0.19), (0.17, -0.19), (0.17, 0.09), (-0.17, 0.09)], 0.16, "main", -0.78, 0.04)
    tube([(-0.10, -0.78, 0.08, 0.035), (-0.09, -0.78, 0.24, 0.035), (0.09, -0.78, 0.24, 0.035), (0.10, -0.78, 0.08, 0.035)], "main", 1, n=20)
    blob(0, -0.88, -0.04, 0.045, 0.03, 0.06, "glow")


# stratagems


def cus_orion():
    """An Orion gunship diving, missiles away."""
    def ship():
        tube([(0, 0, -0.98, 0.04), (0, -0.05, -0.66, 0.17), (0, -0.05, -0.10, 0.27), (0, 0, 0.60, 0.25), (0, 0, 0.84, 0.17)], "main", 0.8)
        csm_slab([(-0.11, -0.72), (0.11, -0.72), (0.15, -0.36), (-0.15, -0.36)], 0.12, "glow", -0.17, 0.04)
        cus_eagle(0, 0.16, 0.24, "trim", -0.27)
        for s in (1, -1):
            csm_slab([(0.18 * s, -0.16), (0.98 * s, 0.22), (1.0 * s, 0.50), (0.18 * s, 0.50)], 0.10, "main", 0, 0.03)
            csm_slab([(0.36 * s, 0.14), (0.86 * s, 0.32), (0.86 * s, 0.42), (0.36 * s, 0.38)], 0.14, "trim", 0, 0.02)
            tube([(0.56 * s, -0.08, -0.06, 0.05), (0.56 * s, -0.08, 0.10, 0.12), (0.56 * s, -0.08, 0.64, 0.12)], "main", 1, n=16)
            tube([(0.56 * s, -0.08, 0.64, 0.10), (0.56 * s, -0.08, 0.80, 0.12), (0.56 * s, -0.08, 1.16, 0.004)], "glow", 1, n=12)
            csm_slab([(0.12 * s, 0.64), (0.40 * s, 0.86), (0.40 * s, 1.0), (0.12 * s, 0.88)], 0.08, "main", 0, 0.02)
    placed(ship, 0.24, 0.22, 0.86, -40, 0.0)
    for x, z in ((-0.80, -0.36), (-0.44, -0.78)):
        def missile():
            tube([(0, 0, -0.30, 0.004), (0, 0, -0.16, 0.07), (0, 0, 0.14, 0.07)], "bone", 1, n=14)
            csm_box(-0.12, 0.08, 0.12, 0.16, 0.03, "trim", 0, 0.01)
            tube([(0, 0, 0.14, 0.06), (0, 0, 0.28, 0.09), (0, 0, 0.60, 0.004)], "glow", 1, n=12)
        placed(missile, x, z, 0.92, -40, -0.4)


def cus_orbital():
    """A lance of light from a ship in the clouds."""
    csm_slab([(-0.94, 0.84), (-0.60, 0.98), (0.70, 0.98), (0.92, 0.88), (0.60, 0.74), (0.10, 0.66), (-0.10, 0.66), (-0.60, 0.72)], 0.40, "main", 0.1, 0.05)
    csm_slab([(-0.62, 0.90), (0.62, 0.90), (0.50, 0.80), (-0.52, 0.80)], 0.46, "trim", 0.1, 0.02)
    tube([(0, 0, 0.70, 0.07), (0, 0, 0.10, 0.10), (0, 0, -0.56, 0.13), (0, 0, -0.80, 0.24)], "glow", 1)
    for r, z in ((0.26, 0.30), (0.34, -0.14)):
        tube([(r * math.cos(2 * math.pi * i / 28), -r * 0.6 * math.sin(2 * math.pi * i / 28), z + 0.08 * math.sin(2 * math.pi * i / 28), 0.03) for i in range(29)], "main", 1, n=84)
    for i in range(9):
        a = math.radians(14 + 19 * i)
        l = 0.66 if i % 2 else 0.90
        tube([(0.14 * math.cos(a), -0.2, -0.84 + 0.10 * math.sin(a), 0.10), (l * math.cos(a), -0.2, -0.84 + 0.62 * l * math.sin(a), 0.004)], "glow", 0.8, n=8)
    for i in range(9):
        x = -0.92 + 0.23 * i
        blob(x, -0.40, -0.98, 0.16, 0.14, 0.09 + 0.05 * (i % 3), "dark", 20 * (i % 3), 0.3, i + 1)


def cus_rites():
    """Rites of the Ten Thousand: a plumed helmet in a ray of light."""
    csm_slab([(-0.16, 1.0), (0.16, 1.0), (0.80, -1.0), (-0.80, -1.0)], 0.04, "glow", 0.9, 0.01)
    placed(cus_helmet, 0, -0.10, 0.88)


def cus_word():
    """The Word of the Emperor: an open book, rays out of it."""
    for i in range(9):
        a = math.radians(18 + 18 * i)
        l = 1.12 if i % 2 == 0 else 0.90
        tube([(0.20 * math.cos(a), 0.5, -0.26 + 0.20 * math.sin(a), 0.08), (l * math.cos(a), 0.5, -0.26 + l * math.sin(a), 0.004)], "glow", 0.7, n=6)
    cus_eagle(0, 0.50, 0.46, "main", 0.0)
    for s in (1, -1):
        csm_slab([(0.0, -0.90), (0.96 * s, -0.70), (0.96 * s, 0.10), (0.0, -0.10)], 0.12, "trim", 0.10, 0.04)
        csm_slab([(0.02 * s, -0.80), (0.86 * s, -0.62), (0.86 * s, 0.10), (0.02 * s, -0.08)], 0.16, "glow", 0, 0.05)
        for i in range(5):
            z = -0.17 - 0.115 * i
            tube([(0.14 * s, -0.10, z, 0.018), (0.74 * s, -0.10, z + 0.12, 0.018)], "dark", 1, n=6)
        csm_slab([(0.86 * s, -0.72), (1.0 * s, -0.70), (1.0 * s, -0.52), (0.94 * s, -0.54)], 0.16, "main", 0.0, 0.03)
    tube([(0, -0.06, -0.90, 0.06), (0, -0.06, -0.06, 0.06)], "main", 1, n=6)


def cus_eyes():
    """The Eyes of the Emperor: a golden eye in a sunburst."""
    cus_rays(0, 0, 0.52, 1.06, 24, 0.6, 0.08)
    for s in (1, -1):
        tube([(-0.92, 0, 0.0, 0.02), (-0.46, -0.08, 0.34 * s, 0.10), (0.0, -0.10, 0.48 * s, 0.12), (0.46, -0.08, 0.34 * s, 0.10), (0.92, 0, 0.0, 0.02)], "main", 1)
    blob(0, 0.10, 0.0, 0.72, 0.14, 0.38, "bone")
    blob(0, -0.02, 0.0, 0.32, 0.12, 0.32, "trim")
    blob(0, -0.10, 0.0, 0.20, 0.08, 0.20, "glow")
    blob(0, -0.17, 0.0, 0.10, 0.04, 0.10, "dark")


def cus_terra():
    """Allarus from Terra: the helmet in a ring of golden light."""
    for i in range(16):
        a = 2 * math.pi * i / 16
        tube([(0.86 * math.cos(a), 0.6, 0.86 * math.sin(a), 0.07), (1.04 * math.cos(a), 0.6, 1.04 * math.sin(a), 0.004)], "glow", 1, n=6)
    cus_circle(0.86, 0, 0, 0.08, "glow", 0.6)
    for x, h in ((-0.62, 0.60), (-0.36, 0.86), (0.36, 0.86), (0.62, 0.60)):
        tube([(x, 0.7, -0.90, 0.05), (x, 0.7, h, 0.05)], "glow", 0.5, n=6)
    placed(cus_allarus, 0, -0.08, 0.84, 0, -0.1)
