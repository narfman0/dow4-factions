# World Eaters (pack wea): read by scene.py, uses its parts and those of subjects_csm.py and subjects_dae.py. main = dark red armour,
# trim = brass, dark = black iron, bone = skulls, glow = blood-red light.


def wea_shell(x, z, k=1.0, y=0.0):
    """One armour-piercing shell, point to the left."""
    tube([(x + 1.30 * k, y, z, 0.25 * k), (x + 0.10 * k, y, z, 0.25 * k)], "trim", 1, n=8, ring=28)
    tube([(x + 1.38 * k, y, z, 0.29 * k), (x + 1.28 * k, y, z, 0.29 * k)], "trim", 1, n=6, ring=28)
    tube([(x + 0.10 * k, y, z, 0.25 * k), (x - 0.08 * k, y, z, 0.19 * k), (x - 0.30 * k, y, z, 0.19 * k)], "main", 1, n=16, ring=28)
    csm_ring(x - 0.34 * k, 0.215 * k, 0.05 * k, "glow", z, y)
    tube([(x - 0.38 * k, y, z, 0.18 * k), (x - 0.80 * k, y, z, 0.13 * k), (x - 1.34 * k, y, z, 0.004)], "dark", 1, n=24, ring=28)


def wea_shells():
    """Armour-piercing shells: three in their belt, dark points."""
    for x, z in ((0.34, 0.60), (0.06, 0.0), (0.34, -0.60)):
        wea_shell(x, z)
    for z in (0.60, 0.0, -0.60):
        x = 0.92 if z else 0.64
        csm_box(x - 0.16, z - 0.30, x + 0.16, z + 0.30, 0.66, "dark", 0, 0.05)
    for z in (0.30, -0.30):
        csm_box(0.66, z - 0.10, 0.92, z + 0.10, 0.30, "dark", 0, 0.04)


def wea_grip(x0=1.95, x1=-1.60, z=0.0, r=0.10, mat="dark"):
    tube([(x0, 0, z, r), ((x0 + x1) / 2, 0, z, r), (x1, 0, z, r)], mat, 1, n=90, ribs=16, rib=0.18)
    for x in (x0 - 0.05, x0 - 1.30):
        csm_ring(x, r * 1.8, 0.07, "trim", z)


def wea_blade(w=0.80, up=1.0, mat="trim", hook=0.0):
    """An axe blade over (0, 0), edge up, points to both sides."""
    csm_slab([(-0.20, 0.0), (-0.26, 0.24 * up), (-w * 0.72, 0.42 * up), (-w - hook, 0.50 * up), (-w * 0.80, 0.80 * up), (-w * 0.35, 0.98 * up), (w * 0.35, 0.98 * up), (w * 0.80, 0.80 * up), (w, 0.50 * up), (w * 0.72, 0.42 * up), (0.26, 0.24 * up), (0.20, 0.0)], 0.14, mat, 0, 0.05)


def wea_brass_axe():
    """The lord's axe: two brass blades, a skull between them."""
    wea_grip()
    placed(lambda: wea_blade(0.66, 0.92), -1.12, 0.10, 1.0)
    placed(lambda: wea_blade(0.66, 0.92), -1.12, -0.10, 1.0, 180)
    for s in (1, -1):
        tube([(-1.46, -0.12, 0.62 * s, 0.03), (-1.12, -0.14, 0.72 * s, 0.05), (-0.78, -0.12, 0.62 * s, 0.03)], "main", 1)
    csm_box(-1.44, -0.24, -0.80, 0.24, 0.40, "main", 0, 0.06)
    csm_spike(-1.42, 0, -0.52, 0, 0.14)
    csm_skull(-1.12, 0.02, 0.30, -0.22, "glow")


def wea_executioner_axe():
    """The executioner's axe: one huge iron blade, its edge wet with light."""
    wea_grip()
    csm_slab([(-0.52, 0.02), (-0.60, 0.30), (-0.20, 0.56), (0.10, 0.92), (-0.60, 1.06), (-1.30, 0.98), (-1.98, 0.62), (-1.62, 0.44), (-1.44, 0.18), (-1.44, 0.02)], 0.16, "dark", 0, 0.05)
    tube([(0.08, -0.04, 0.95, 0.02), (-0.60, -0.06, 1.04, 0.075), (-1.30, -0.06, 0.96, 0.075), (-1.94, -0.04, 0.63, 0.02)], "glow", 0.9)
    for x, z in ((-0.42, 0.62), (-1.24, 0.54)):
        blob(x, -0.10, z, 0.09, 0.05, 0.09, "trim")
    csm_box(-1.52, -0.20, -0.46, 0.20, 0.40, "trim", 0, 0.06)
    for x, l in ((-1.30, 0.50), (-0.98, 0.66), (-0.66, 0.50)):
        csm_spike(x, -0.14, 0.0, -l, 0.13)
    csm_skull(-0.98, 0.04, 0.27, -0.24)
    csm_spike(-1.50, 0, -0.36, 0, 0.12)


def wea_axe_up(z=0.0, k=1.0):
    """An axe with one blade to the left, held upright; its head at height z, k large."""
    tube([(0.16, 0, -1.0, 0.075), (0.16, 0, z + 0.80 * k, 0.08)], "dark", 1, n=70, ribs=12, rib=0.18)
    blob(0.16, 0, -1.0, 0.12, 0.12, 0.12, "trim")
    placed(dae_axe_head, 0.16 * (1 - k), z, k)
    csm_spike(0.16, z + 0.76 * k, 0.0, 0.36 * k, 0.11 * k)
    for d in (0.22, -0.18):
        csm_spike(0.16 + 0.08 * k, z + d * k, 0.40 * k, d * 0.5 * k, 0.11 * k)


def wea_daemon_axe():
    """The prince's axe: a blade that looks back at you."""
    wea_axe_up()
    blob(-0.16, -0.34, 0.04, 0.25, 0.12, 0.20, "dark")
    blob(-0.16, -0.42, 0.04, 0.18, 0.07, 0.12, "glow")
    blob(-0.16, -0.49, 0.04, 0.04, 0.03, 0.10, "dark")
    for x, z, a, l in ((-0.70, 0.62, 118, 0.42), (-0.78, 0.10, 170, 0.36), (-0.70, -0.46, 214, 0.36)):
        dae_tongue(x, z, a, l, 0.12, 0.1)


def wea_skin_brass():
    """Skin of Brass: a body of brass, light in its seams."""
    csm_slab([(-0.50, 0.66), (0.50, 0.66), (0.60, 0.10), (0.44, -0.92), (-0.44, -0.92), (-0.60, 0.10)], 0.30, "glow", 0.14, 0.05)
    tube([(0, 0.05, 0.62, 0.24), (0, 0.05, 0.94, 0.20)], "trim", 1)
    for s in (1, -1):
        blob(0.28 * s, -0.10, 0.34, 0.30, 0.24, 0.27, "trim", 10 * s)
        blob(0.80 * s, 0.0, 0.46, 0.27, 0.27, 0.32, "trim", -14 * s)
        tube([(0.86 * s, 0, 0.18, 0.17), (0.92 * s, 0, -0.16, 0.18), (0.84 * s, 0, -0.50, 0.12)], "trim", 1)
        for i, (w, z) in enumerate(((0.19, -0.06), (0.18, -0.34), (0.16, -0.62))):
            blob(0.17 * s, -0.12, z, w, 0.17, 0.135, "trim")
        tube([(0.44 * s, -0.02, 0.04, 0.12), (0.42 * s, -0.04, -0.34, 0.12), (0.32 * s, -0.02, -0.80, 0.08)], "trim", 1, ribs=4, rib=0.22)
        tube([(0.10 * s, 0.0, 0.72, 0.10), (0.44 * s, 0.0, 0.74, 0.12), (0.72 * s, 0.0, 0.66, 0.08)], "trim", 1)


def wea_collar():
    """Collar of Brass: a heavy spiked collar on its chain."""
    ring_ = [(0.78 * math.cos(math.pi * i / 16), -0.62 * math.sin(math.pi * i / 16), 0.20 - 0.40 * math.sin(math.pi * i / 16)) for i in range(33)]
    for dz, mat, r in ((0.17, "trim", 0.10), (0.0, "dark", 0.17), (-0.17, "trim", 0.10)):
        tube([(x, y, z + dz, r) for x, y, z in ring_], mat, 1, n=120)
    for a in (8, 38, 142, 172):
        w = math.radians(a)
        x, y, z = 0.86 * math.cos(w), -0.70 * math.sin(w), 0.20 - 0.40 * math.sin(w)
        csm_spike(x, z, 0.42 * math.cos(w), -0.12 - 0.14 * math.sin(w), 0.16, "trim", y)
    for x, l in ((-0.55, 0.40), (0.0, 0.52), (0.55, 0.40)):
        csm_spike(x, 0.48 - 0.05 * (x == 0), x * 0.4, l, 0.12, "trim", 0.55)
    csm_skull(0, -0.30, 0.40, -0.72, "glow")


def wea_berserk():
    """Berserk Fury: two axes crossed before a blaze, a skull where they meet."""
    dae_blaze(0, -0.40, 90, 1.50, 0.26, 40, 5, 0.5)
    axe = lambda: wea_axe_up(0.56, 0.60)
    placed(axe, -0.02, -0.04, 1.0, -36, 0.1)
    placed(axe, 0.02, -0.04, 1.0, 36, -0.25, True)
    csm_skull(0, -0.18, 0.34, -0.60, "glow")


def wea_tally():
    """Skull Tally: the heads taken, each on its spike."""
    for x, h, k, y in ((-0.62, 0.14, 0.42, 0.1), (0.62, 0.14, 0.42, 0.1), (0.0, 0.42, 0.56, -0.2)):
        tube([(x, y + 0.1, -0.96, 0.07), (x, y + 0.1, h + 0.2, 0.06)], "dark", 1, ribs=8, rib=0.15)
        csm_spike(x, h + 0.62 * k, 0, 0.72 * k, 0.10, "trim", y + 0.05)
        csm_skull(x, h, k, y, "glow")
        blob(x, y, h - 1.02 * k, 0.20, 0.16, 0.07, "trim")
    csm_box(-0.98, -0.98, 0.98, -0.78, 0.46, "trim", 0, 0.05)
    for i in range(5):
        x = -0.36 + 0.18 * i
        csm_box(x - 0.035, -0.72, x + 0.035, -0.40, 0.10, "glow", -0.35, 0.02)


def wea_drop(x, z, r, y=-0.2, mat="glow"):
    tube([(x, y, z + r * 2.3, 0.004), (x, y, z + r * 0.9, r * 0.66), (x, y, z, r), (x, y, z - r * 0.9, r * 0.3)], mat, 1)


def wea_scent():
    """Scent of Blood: a hound's head over the trail."""
    placed(dae_hound_head, 0.12, 0.26, 0.82, 0, 0)
    for x, z, r in ((-0.78, -0.46, 0.20), (-0.24, -0.72, 0.15), (0.24, -0.82, 0.11)):
        wea_drop(x, z, r, -0.5)


def wea_helmet():
    """A butcher's helmet: the two tall crests of the legion, a grille of iron teeth."""
    for s in (1, -1):
        csm_slab([(0.16 * s, 0.50), (0.46 * s, 0.36), (0.92 * s, 0.98), (0.86 * s, 1.34), (0.56 * s, 1.14)], 0.14, "trim", 0.05, 0.045)
        csm_slab([(0.30 * s, 0.58), (0.44 * s, 0.52), (0.80 * s, 1.00), (0.76 * s, 1.16), (0.60 * s, 1.02)], 0.10, "main", -0.03, 0.03)
    blob(0, 0.05, 0.22, 0.54, 0.50, 0.52, "main", 0, 0.02, 2)
    plate([(-0.38, 0.14), (0.38, 0.14), (0.44, -0.22), (0.30, -0.72), (0.0, -0.84), (-0.30, -0.72), (-0.44, -0.22)], 0.26, "main", -0.26, 0.10)
    tube([(0, -0.34, 0.68, 0.07), (0, -0.54, 0.34, 0.10), (0, -0.60, 0.06, 0.09), (0, -0.62, -0.12, 0.05)], "trim", 0.8)
    for s in (1, -1):
        tube([(0.05 * s, -0.56, 0.12, 0.07), (0.26 * s, -0.52, 0.20, 0.10), (0.50 * s, -0.30, 0.28, 0.06)], "trim", 0.8)
        blob(0.23 * s, -0.54, 0.02, 0.17, 0.08, 0.08, "glow", 18 * s)
        tube([(0.50 * s, -0.10, 0.02, 0.13), (0.48 * s, -0.20, -0.34, 0.12), (0.36 * s, -0.30, -0.62, 0.05)], "main", 1)
    csm_slab([(-0.28, -0.22), (0.28, -0.22), (0.24, -0.62), (0.0, -0.74), (-0.24, -0.62)], 0.10, "dark", -0.50, 0.03)
    for i in range(4):
        x = -0.18 + 0.12 * i
        tube([(x, -0.58, -0.20, 0.06), (x * 0.9, -0.60, -0.46, 0.004)], "bone", 1)
        tube([(x + 0.03, -0.58, -0.68, 0.055), (x + 0.03, -0.60, -0.44, 0.004)], "bone", 1)


def wea_butcher():
    """Butchers Unleashed: the helmet in the high collar of the heavy armour, a broken chain across."""
    csm_slab([(-0.98, -0.98), (0.98, -0.98), (0.96, -0.24), (0.66, 0.20), (0.44, -0.04), (-0.44, -0.04), (-0.66, 0.20), (-0.96, -0.24)], 0.60, "main", 0.45, 0.08)
    for s in (1, -1):
        tube([(0.46 * s, 0.05, -0.04, 0.07), (0.68 * s, 0.05, 0.22, 0.08), (0.98 * s, 0.05, -0.24, 0.075), (1.0 * s, 0.05, -0.94, 0.07)], "trim", 1)
        for z in (-0.38, -0.68):
            csm_spike(0.86 * s, z, 0.22 * s, 0.18, 0.09, "trim", -0.05)
    placed(wea_helmet, 0, 0.02, 0.86, 0, -0.3)
    csm_links([(-0.96, -0.56), (-0.60, -0.82), (-0.18, -0.90)], 0.13, "dark", -0.86)
    csm_links([(0.96, -0.56), (0.60, -0.82), (0.24, -0.96)], 0.13, "dark", -0.86)


def wea_hatred_sorcery():
    """Hatred of Sorcery: a sorcerer's staff, snapped in two."""
    def head():
        tube([(0, 0, 0.0, 0.09), (0, 0, 0.62, 0.085)], "dark", 1, ribs=6, rib=0.18)
        csm_spike(-0.03, 0.04, -0.05, -0.22, 0.07, "dark")
        csm_ring_z(0.50, 0.15, 0.05, "trim")
        csm_star(0, 1.02, 0.50, "trim", 0, 0.10)
        blob(0, -0.12, 1.02, 0.17, 0.11, 0.17, "glow")

    def foot():
        tube([(0, 0, -0.96, 0.08), (0, 0, 0.0, 0.09)], "dark", 1, ribs=9, rib=0.18)
        csm_spike(0.03, -0.04, 0.05, 0.22, 0.07, "dark")
        csm_ring_z(-0.78, 0.14, 0.05, "trim")
        csm_spike(0, -0.94, 0, -0.26, 0.11)
    placed(head, 0.14, 0.12, 0.92, -40, 0)
    placed(foot, -0.04, -0.04, 0.92, -18, 0)
    for i in range(8):
        w = math.radians(18 + 45 * i)
        l = 0.52 if i % 2 else 0.34
        tube([(0.05 + 0.08 * math.cos(w), 0.25, 0.04 + 0.08 * math.sin(w), 0.10), (0.05 + l * math.cos(w), 0.25, 0.04 + l * math.sin(w), 0.004)], "glow", 1)


def wea_escort():
    """Blood-Mad Escort: his butchers, axes up."""
    axe = lambda: wea_axe_up(0.50, 0.62)
    placed(axe, -0.72, 0.16, 0.86, -8, 0.5)
    placed(axe, 0.72, 0.16, 0.86, 8, 0.5, True)
    placed(wea_helmet, -0.50, -0.46, 0.50, 0, 0.1)
    placed(wea_helmet, 0.50, -0.46, 0.50, 0, 0.1)
    placed(wea_helmet, 0, -0.14, 0.74, 0, -0.5)


def wea_endless():
    """Endless Slaughter: axe blades in a wheel that never stops, a skull its hub."""
    for i in range(6):
        w = 2 * math.pi * i / 6
        c, s = math.cos(w), math.sin(w)
        at = lambda u, v: (c * u - s * v, s * u + c * v)
        csm_slab([at(0.34, -0.10), at(0.62, -0.26), at(0.98, -0.40), at(1.08, 0.02), at(0.92, 0.42), at(0.76, 0.16), at(0.36, 0.14)], 0.12, "trim" if i % 2 else "dark", 0.05, 0.04)
        tube([(at(0.99, -0.38)[0], -0.03, at(0.99, -0.38)[1], 0.02), (at(1.07, 0.02)[0], -0.05, at(1.07, 0.02)[1], 0.05), (at(0.93, 0.40)[0], -0.03, at(0.93, 0.40)[1], 0.02)], "glow", 1)
    tube([(0.46 * math.cos(2 * math.pi * i / 32), -0.06, 0.46 * math.sin(2 * math.pi * i / 32), 0.09) for i in range(33)], "trim", 1, n=96)
    csm_skull(0, 0.05, 0.46, -0.30, "glow")
