# Emperor's Children (pack emc): read by scene.py, uses its parts and those of subjects_csm.py. main = purple armour, trim = pale gold,
# dark = chrome, bone = pink enamel and skin, glow = hot pink light. Horns, pipes and slender blades; sound is drawn as rings and arcs.


def emc_oval(x, z, rx, rz, r=0.04, mat="glow", y=0.0, a0=0, a1=360, n=72):
    """A ring or a part of one in the picture plane: one wave of sound. 0 degrees = right, 90 = up."""
    k, whole = max(6, int(abs(a1 - a0) / 15)), abs(a1 - a0) >= 360
    pts = [math.radians(a0 + (a1 - a0) * i / k) for i in range(k + (2 if whole else 1))]
    tube([(x + rx * math.cos(w), y, z + rz * math.sin(w), r if whole or 0 < i < k else r * 0.25) for i, w in enumerate(pts)], mat, 1, n=n)


def emc_arcs(x, z, sizes, step=0.24, r=0.05, y=-0.1, open_=70, side=-1):
    """Waves that leave a horn to one side, the first one nearest."""
    for i, h in enumerate(sizes):
        emc_oval(x + side * step * i, z, h * 0.42, h, r * (1 - 0.12 * i), "glow", y, (180 if side < 0 else 0) - open_, (180 if side < 0 else 0) + open_)


def emc_mouth(x, z, r, y=-0.3, mat="main"):
    """The mouth of a horn seen from the front: rim, throat, light deep inside."""
    n = 28
    for q, w, m, d in ((1.0, 0.14, "trim", 0.0), (0.84, 0.13, mat, 0.03), (0.66, 0.10, "dark", 0.08)):
        tube([(x + q * r * math.cos(2 * math.pi * i / n), y + d, z + q * r * math.sin(2 * math.pi * i / n), w * r) for i in range(n + 2)], m, 1, n=87)
    blob(x, y + 0.14, z, 0.62 * r, 0.05, 0.62 * r, "dark")
    emc_oval(x, z, 0.44 * r, 0.44 * r, 0.05 * r, "glow", y + 0.06)
    emc_oval(x, z, 0.20 * r, 0.20 * r, 0.05 * r, "glow", y + 0.06)


# weapons


def emc_blastmaster():
    """The amplified blastmaster: the same gun, and rings of sound that roll out of it."""
    placed(csm_blastmaster, 0.42, 0, 0.80)
    for x, rz, r in ((-1.02, 0.60, 0.060), (-1.36, 0.78, 0.055), (-1.72, 0.96, 0.050)):
        emc_oval(x, 0.02, rz * 0.24, rz, r)


def emc_sonic(wave="mid"):
    """A sonic blaster: chrome resonator with two prongs, strings of light between them."""
    csm_body(0.35, 1.50, -0.34, 0.40, False)
    csm_slab([(0.44, -0.30), (0.44, 0.34), (-0.10, 0.46), (-0.42, 0.30), (-0.42, -0.26), (-0.10, -0.42)], 0.46, "dark", 0, 0.05)
    for s in (1, -1):
        tube([(0.10, 0, 0.02 + 0.32 * s, 0.13), (-0.40, 0, 0.02 + 0.46 * s, 0.15), (-0.90, 0, 0.02 + 0.44 * s, 0.13), (-1.24, 0, 0.02 + 0.62 * s, 0.09), (-1.40, 0, 0.02 + 0.86 * s, 0.004)], "main", 1, n=50)
        csm_ring(-0.44, 0.18, 0.05, "trim", 0.02 + 0.455 * s)
        csm_ring(-0.86, 0.16, 0.05, "trim", 0.02 + 0.44 * s)
    for x, h in ((-0.52, 0.32), (-0.70, 0.32), (-0.88, 0.31)):
        tube([(x, -0.06, 0.02 - h, 0.03), (x, -0.06, 0.02 + h, 0.03)], "glow", 1, n=6)
    tube([(-0.30, 0, 0.02, 0.15), (-0.92, 0, 0.02, 0.12), (-1.10, 0, 0.02, 0.21)], "dark", 1, n=20)
    for x in (0.62, 0.86, 1.10):
        blob(x, -0.27, 0.04, 0.085, 0.05, 0.12, "glow")
    if wave == "mid":
        emc_arcs(-1.22, 0.02, (0.34, 0.50, 0.64), 0.20, 0.06)
    elif wave == "wide":
        emc_arcs(-1.18, 0.02, (0.50, 0.80, 1.08), 0.28, 0.08)
    elif wave == "narrow":
        tube([(-1.10, -0.1, 0.02, 0.13), (-1.90, -0.1, 0.02, 0.08), (-2.40, -0.1, 0.02, 0.004)], "glow", 1)
        for x in (-1.42, -1.74):
            emc_oval(x, 0.02, 0.07, 0.27, 0.045, "glow", -0.1)


def emc_sonic_blaster():
    emc_sonic()


def emc_pair(wave):
    """The Seducer's two arms, one over the other."""
    for x, z in ((0.42, 0.38), (-0.34, -0.42)):
        placed(lambda: emc_sonic(wave), x + (0.20 if wave == "narrow" else 0.10), z, 0.70, 0, z)


def emc_wail():
    emc_pair("wide")


def emc_pierce():
    emc_pair("narrow")


def emc_blade(l=1.0, w=0.11, mat="dark"):
    """A slender blade, point up, from (0, 0) to (0, l), with one edge of light."""
    csm_slab([(-w, 0), (w, 0), (w * 1.05, l * 0.55), (w * 0.3, l * 0.92), (-w * 0.5, l), (-w * 1.0, l * 0.60)], 0.09, mat, 0, 0.03)
    tube([(-w * 0.1, -0.06, 0.04, 0.022), (0, -0.06, l * 0.5, 0.024), (-w * 0.15, -0.06, l * 0.88, 0.004)], "glow", 1, n=10)


def emc_duel_blade():
    """The duelling blade: a long sabre, a swept guard."""
    csm_slab([(0.92, -0.12), (0.92, 0.13), (0.0, 0.17), (-1.0, 0.06), (-1.70, -0.16), (-1.98, -0.34), (-1.50, -0.28), (-0.80, -0.14), (0.0, -0.08)], 0.12, "dark", 0, 0.04)
    tube([(0.86, -0.08, 0.03, 0.035), (0.0, -0.08, 0.05, 0.04), (-0.95, -0.08, -0.03, 0.032), (-1.70, -0.06, -0.22, 0.004)], "glow", 0.8)
    tube([(0.98, 0, 0, 0.10), (1.74, 0, -0.04, 0.09)], "main", 1, ribs=8, rib=0.22)
    blob(1.84, 0, -0.05, 0.14, 0.13, 0.14, "trim")
    blob(1.84, -0.12, -0.05, 0.07, 0.05, 0.07, "glow")
    for s in (1, -1):
        tube([(0.98, -0.02, 0.06 * s, 0.11), (0.88, -0.02, 0.34 * s, 0.09), (0.60, -0.02, 0.50 * s, 0.06), (0.42, -0.02, 0.40 * s, 0.004)], "trim", 0.9)
    tube([(0.94, -0.10, -0.34, 0.05), (1.24, -0.16, -0.48, 0.06), (1.62, -0.12, -0.36, 0.05), (1.80, -0.06, -0.14, 0.04)], "trim", 1)
    blob(0.94, -0.08, 0.02, 0.17, 0.12, 0.20, "trim")
    blob(0.94, -0.19, 0.02, 0.09, 0.05, 0.11, "glow")


def emc_glaive():
    """The dancer's glaive: a hooked blade on a ribboned shaft."""
    def one():
        tube([(0, 0, -1.10, 0.05), (0, 0, 0.30, 0.055)], "main", 1, ribs=12, rib=0.16, n=80)
        csm_spike(0, -1.06, 0, -0.26, 0.08, "dark")
        csm_slab([(-0.10, 0.26), (0.12, 0.26), (0.34, 0.50), (0.40, 0.80), (0.26, 1.12), (-0.10, 1.42), (0.0, 1.10), (-0.06, 0.80), (-0.16, 0.52)], 0.12, "dark", 0, 0.04)
        tube([(0.24, -0.08, 0.44, 0.02), (0.33, -0.08, 0.78, 0.04), (0.20, -0.08, 1.12, 0.03), (-0.04, -0.06, 1.36, 0.004)], "glow", 0.8)
        tube([(-0.06, 0, 0.30, 0.08), (-0.34, 0, 0.36, 0.08), (-0.46, 0, 0.60, 0.004)], "trim", 1)
        csm_box(-0.13, 0.14, 0.13, 0.32, 0.26, "trim", 0, 0.04)
        for s, l in ((1, 0.62), (-1, 0.46)):
            tube([(0, -0.08, 0.12, 0.05), (0.20 * s, -0.12, -0.06, 0.055), (0.12 * s, -0.12, -0.28, 0.05), (0.32 * s, -0.10, -l, 0.004)], "bone", 0.5)
    placed(one, 0.18, -0.10, 0.86, -30)


def emc_siren():
    """The doom siren: a mask whose mouth is a horn, pipes on both sides."""
    blob(0, 0.05, 0.26, 0.50, 0.44, 0.52, "main", 0, 0.02, 2)
    for s in (1, -1):
        for x, h, r in ((0.60, 0.72, 0.11), (0.82, 0.44, 0.10)):
            tube([(0.34 * s, 0.10, -0.52, r), (x * s, 0.06, -0.38, r), (x * s, 0.06, h - 0.22, r), (x * s, 0.06, h - 0.10, r * 1.1), (x * s, 0.06, h, r * 1.7)], "dark", 1, n=50)
            tube([(x * s, 0.06, h - 0.04, r * 1.7), (x * s, 0.06, h + 0.04, r * 1.8)], "trim", 1, n=6)
            blob(x * s, 0.0, h + 0.05, r * 1.3, 0.12, 0.05, "glow")
        tube([(0.05 * s, -0.40, 0.18, 0.05), (0.24 * s, -0.40, 0.26, 0.08), (0.44 * s, -0.24, 0.38, 0.04)], "trim", 0.8)
        blob(0.23 * s, -0.40, 0.10, 0.15, 0.07, 0.065, "glow", 18 * s)
    tube([(0, -0.24, 0.80, 0.05), (0, -0.44, 0.44, 0.08), (0, -0.46, 0.18, 0.05)], "trim", 0.8)
    emc_mouth(0, -0.42, 0.46, -0.50)


# the commanders' lasting bonuses


def emc_pain():
    """Pain is pleasure: a heart in barbed wire."""
    for s in (1, -1):
        tube([(0.04 * s, 0, -0.80, 0.10), (0.36 * s, 0, -0.26, 0.36), (0.34 * s, 0, 0.24, 0.38), (0.10 * s, 0, 0.32, 0.20)], "bone", 0.9)
    for pts in ([(-0.86, 0.36), (-0.30, 0.16), (0.30, 0.26), (0.86, 0.50)], [(-0.80, -0.16), (-0.24, -0.20), (0.30, -0.10), (0.78, 0.08)], [(-0.54, -0.60), (-0.06, -0.52), (0.40, -0.44), (0.66, -0.30)]):
        path = spline([(x, -0.42 + 0.35 * x * x, z, 0.0) for x, z in pts], 40)
        tube([(x, -0.42 + 0.30 * x * x, z, 0.055) for x, z in pts], "dark", 1, n=50, ribs=12, rib=0.25)
        for i in (7, 16, 25, 34):
            x, y, z, _ = path[i]
            for s in (1, -1):
                csm_spike(x, z, 0.05 * s, 0.17 * s, 0.05, "dark", y - 0.04)
    for x, z, r in ((-0.34, 0.86, 0.08), (0.0, 1.0, 0.10), (0.34, 0.86, 0.08)):
        tube([(x * 0.7, -0.1, 0.50, r), (x, -0.1, z * 0.86, r * 0.7), (x * 1.15, -0.1, z + 0.06, 0.004)], "glow", 1)
    for x, z in ((-0.30, -0.02), (0.18, -0.34)):
        tube([(x, -0.50, z + 0.10, 0.02), (x, -0.52, z - 0.06, 0.065), (x, -0.50, z - 0.16, 0.02)], "glow", 1)


def emc_star(x, z, k, y=-0.4):
    """A spark: four rays."""
    for a in range(0, 360, 45):
        w, l = math.radians(a), k * (1 if a % 90 == 0 else 0.5)
        tube([(x, y, z, 0.20 * k), (x + l * math.cos(w), y, z + l * math.sin(w), 0.004)], "glow", 1, n=6)


def emc_parry():
    """The perfect parry: a blade across a shield, a spark where it was struck."""
    out = [(-0.70, 0.66), (0.0, 0.84), (0.70, 0.66), (0.70, -0.16), (0.40, -0.66), (0.0, -0.94), (-0.40, -0.66), (-0.70, -0.16)]
    csm_slab([(x * 1.12, z * 1.10) for x, z in out], 0.14, "trim", 0.16, 0.05)
    csm_slab(out, 0.18, "main", 0.08, 0.06)
    for s in (1, -1):
        tube([(0, -0.04, -0.70, 0.03), (0.30 * s, -0.06, -0.20, 0.05), (0.16 * s, -0.06, 0.20, 0.05), (0.42 * s, -0.04, 0.48, 0.01)], "bone", 0.7)

    def sword():
        emc_blade(1.50, 0.12)
        for s in (1, -1):
            tube([(0, -0.02, 0.0, 0.09), (0.24 * s, -0.02, 0.02, 0.07), (0.34 * s, -0.02, 0.20, 0.004)], "trim", 1)
        tube([(0, 0, -0.04, 0.08), (0, 0, -0.44, 0.07)], "main", 1, ribs=5, rib=0.25)
        blob(0, 0, -0.50, 0.10, 0.10, 0.10, "trim")
    placed(sword, 0.60, -0.56, 1.08, -45, -0.3)
    emc_star(-0.10, 0.14, 0.62, -0.6)


def emc_strikes():
    """Flawless strikes: three cuts, each as clean as the last, and the blade that made them."""
    for i, (x, z) in enumerate(((-0.46, -0.46), (0.0, 0.0), (0.46, 0.46))):
        tube([(x + 0.50, 0.3, z - 0.42, 0.004), (x + 0.14, 0.3, z - 0.18, 0.12), (x - 0.22, 0.3, z + 0.14, 0.12), (x - 0.50, 0.3, z + 0.52, 0.004)], "glow", 0.5)

    def sword():
        emc_blade(1.45, 0.14)
        for s in (1, -1):
            tube([(0, -0.02, 0.0, 0.10), (0.26 * s, -0.02, 0.0, 0.08), (0.36 * s, -0.02, -0.18, 0.004)], "trim", 1)
        tube([(0, 0, -0.04, 0.085), (0, 0, -0.44, 0.075)], "main", 1, ribs=5, rib=0.25)
        blob(0, 0, -0.50, 0.11, 0.11, 0.11, "trim")
    placed(sword, 0.60, -0.56, 1.10, -45, -0.3)


def emc_flashing():
    """Flashing blades: a fan of five, each with an edge of light."""
    for i, a in enumerate((-64, -32, 0, 32, 64)):
        placed(lambda: emc_blade(1.34 if a == 0 else 1.22, 0.14), 0, -0.52, 1.0, a, -0.03 * i)
    for s in (1, -1):
        tube([(0, -0.24, -0.52, 0.16), (0.30 * s, -0.24, -0.44, 0.12), (0.52 * s, -0.20, -0.20, 0.004)], "trim", 0.9)
    blob(0, -0.24, -0.56, 0.24, 0.18, 0.24, "trim")
    blob(0, -0.42, -0.56, 0.13, 0.06, 0.13, "glow")
    tube([(0, 0, -0.70, 0.10), (0, 0, -1.02, 0.09)], "main", 1, ribs=4, rib=0.25)


def emc_opening():
    """The opening step: a clawed foot comes down, and everybody falls."""
    for a in (8, 36, 64, 92, 120, 148, 172):
        w = math.radians(a)
        tube([(-0.10 + 0.42 * math.cos(w), 0.3, -0.66 + 0.26 * math.sin(w), 0.09), (-0.10 + 0.98 * math.cos(w), 0.3, -0.66 + 0.84 * math.sin(w), 0.004)], "glow", 0.8)
    tube([(0.74, 0, 1.0, 0.30), (0.50, 0, 0.56, 0.27), (0.42, 0, 0.22, 0.17), (0.18, 0, -0.10, 0.14), (0.02, 0, -0.42, 0.15), (-0.06, 0, -0.62, 0.18)], "bone", 0.95, n=70)
    csm_slab([(0.30, 0.44), (0.72, 0.30), (0.98, 0.72), (0.62, 0.92)], 0.60, "main", -0.02, 0.08)
    tube([(0.22, -0.22, 0.40, 0.05), (0.48, -0.36, 0.28, 0.06), (0.74, -0.22, 0.24, 0.05)], "trim", 1)
    for x0, x1, x2 in ((-0.10, -0.42, -0.70), (0.0, -0.18, -0.30), (0.06, 0.18, 0.30)):
        tube([(x0, -0.12, -0.62, 0.13), (x1, -0.20, -0.66, 0.12), (x2, -0.22, -0.92, 0.004)], "dark", 1)
    tube([(0.06, 0.05, -0.58, 0.10), (0.34, 0.05, -0.56, 0.09), (0.46, 0.05, -0.80, 0.004)], "dark", 1)
    tube([(-0.92, -0.05, -0.96, 0.03), (0.0, -0.05, -1.0, 0.05), (0.88, -0.05, -0.96, 0.03)], "trim", 0.8)


def emc_mask():
    """The last dance: a dancer's mask, cracked, still smiling."""
    out = [(0.0, 0.94), (0.42, 0.80), (0.62, 0.36), (0.54, -0.20), (0.28, -0.72), (0.0, -0.94), (-0.28, -0.72), (-0.54, -0.20), (-0.62, 0.36), (-0.42, 0.80)]
    plate([(x * 1.14, z * 1.08) for x, z in out], 0.10, "trim", 0.22, 0.06)
    plate(out, 0.46, "bone", 0.10, 0.08)
    for s in (1, -1):
        blob(0.25 * s, -0.27, 0.16, 0.19, 0.09, 0.085, "dark", -16 * s)
        blob(0.25 * s, -0.35, 0.16, 0.12, 0.05, 0.045, "glow", -16 * s)
        tube([(0.08 * s, -0.34, 0.32, 0.02), (0.26 * s, -0.32, 0.46, 0.045), (0.48 * s, -0.16, 0.38, 0.01)], "main", 0.9)
        tube([(0.52 * s, 0.05, 0.74, 0.13), (0.86 * s, 0.05, 0.88, 0.10), (0.96 * s, 0.05, 0.50, 0.004)], "main", 1, ribs=4, rib=0.15)
    tube([(0, -0.38, 0.22, 0.03), (0, -0.46, -0.08, 0.075), (0, -0.40, -0.18, 0.05)], "bone", 1)
    tube([(-0.32, -0.20, -0.30, 0.01), (-0.16, -0.32, -0.46, 0.06), (0.16, -0.32, -0.46, 0.06), (0.32, -0.20, -0.30, 0.01)], "main", 0.8)
    for pts in ([(-0.10, 0.92), (-0.18, 0.66), (-0.04, 0.50), (-0.14, 0.30)], [(-0.14, -0.10), (-0.30, -0.28), (-0.22, -0.50), (-0.36, -0.66)]):
        tube([(x, -0.40 + 0.5 * x * x + 0.30 * z * z, z, 0.04 if 0 < i < 3 else 0.01) for i, (x, z) in enumerate(pts)], "glow", 1)
    tube([(0.25, -0.34, 0.06, 0.03), (0.27, -0.34, -0.10, 0.055), (0.27, -0.30, -0.20, 0.004)], "glow", 1)


def emc_flourish():
    """The final flourish: a blade comes down on the wounded, a ribbon of light round it."""
    def knife():
        emc_blade(1.50, 0.17)
        for s in (1, -1):
            tube([(0, -0.02, 0.0, 0.11), (0.28 * s, -0.02, 0.02, 0.09), (0.42 * s, -0.02, 0.24, 0.004)], "trim", 1)
        tube([(0, 0, -0.04, 0.09), (0, 0, -0.40, 0.08)], "main", 1, ribs=5, rib=0.25)
        blob(0, 0, -0.46, 0.12, 0.12, 0.12, "trim")
    placed(knife, 0.10, 0.48, 0.96, 172, -0.1)
    for i in range(4):
        z, w = 0.26 - 0.32 * i, 0.60 - 0.10 * i
        emc_oval(0.0, z, w, 0.13, 0.055, "glow", -0.35, 180, 360)
        emc_oval(0.0, z - 0.06, w, 0.13, 0.05, "glow", 0.35, 0, 180)
    for x, l in ((-0.62, 0.20), (-0.30, 0.30), (0.30, 0.30), (0.62, 0.20)):
        tube([(x * 0.6, 0.0, -0.98, 0.06), (x, 0.0, -0.98 + l, 0.004)], "glow", 1)


def emc_crescendo():
    """The grand crescendo: organ pipes, each taller than the last."""
    for i, h in enumerate((-0.22, 0.06, 0.34, 0.62, 0.90)):
        x = -0.72 + 0.36 * i
        tube([(x, 0, -0.84, 0.07), (x, 0, -0.62, 0.15), (x, 0, h - 0.10, 0.15), (x, 0, h, 0.16)], "dark" if i % 2 else "main", 1, n=40)
        tube([(x, 0, h - 0.04, 0.18), (x, 0, h + 0.04, 0.18)], "trim", 1, n=6)
        blob(x, -0.13, -0.44, 0.075, 0.05, 0.12, "glow")
        blob(x, -0.10, h + 0.05, 0.13, 0.12, 0.05, "glow")
    csm_box(-0.98, -0.98, 0.98, -0.76, 0.50, "trim", 0, 0.05)
    tube([(-0.92, -0.2, 0.22, 0.03), (-0.40, -0.2, 0.56, 0.05), (0.10, -0.2, 0.92, 0.05), (0.42, -0.2, 1.08, 0.004)], "glow", 1)


def emc_pitch():
    """Perfect pitch: a tuning fork that rings."""
    for s in (1, -1):
        tube([(0, 0, -0.30, 0.12), (0.24 * s, 0, -0.18, 0.125), (0.28 * s, 0, 0.14, 0.12), (0.28 * s, 0, 0.90, 0.115)], "dark", 1, n=60)
        blob(0.28 * s, 0, 0.92, 0.13, 0.12, 0.10, "trim")
        emc_arcs(0.52 * s, 0.42, (0.28, 0.44, 0.58), 0.17, 0.06, -0.1, 60, s)
    tube([(0, 0, -0.30, 0.13), (0, 0, -0.92, 0.10)], "main", 1, ribs=6, rib=0.2)
    blob(0, 0, -0.30, 0.19, 0.17, 0.17, "trim")
    blob(0, -0.16, -0.30, 0.09, 0.05, 0.09, "glow")
    blob(0, 0, -0.98, 0.15, 0.14, 0.13, "trim")


def emc_dancer():
    """The dance: a slender figure turning on one foot, a ribbon of light round it."""
    tube([(0.0, 0, -0.20, 0.17), (0.05, 0, 0.02, 0.11), (0.0, 0, 0.28, 0.18), (-0.02, 0, 0.44, 0.07)], "main", 0.9)
    blob(-0.04, 0, 0.62, 0.14, 0.14, 0.17, "bone")
    tube([(0.02, 0.05, 0.74, 0.10), (0.26, 0.05, 0.74, 0.10), (0.44, 0.05, 0.52, 0.07), (0.60, 0.05, 0.58, 0.004)], "dark", 0.8, ribs=5, rib=0.15)
    tube([(-0.12, 0, 0.36, 0.085), (-0.36, 0, 0.52, 0.07), (-0.38, 0, 0.82, 0.06), (-0.16, 0, 1.06, 0.03)], "bone", 1)
    tube([(0.12, 0, 0.34, 0.085), (0.42, 0, 0.24, 0.07), (0.78, 0, 0.32, 0.03)], "bone", 1)
    tube([(0.05, 0, -0.18, 0.15), (0.06, 0, -0.58, 0.10), (0.0, 0, -0.92, 0.055), (-0.04, 0, -1.08, 0.02)], "bone", 1)
    tube([(-0.05, 0, -0.18, 0.15), (-0.46, -0.08, -0.22, 0.11), (-0.34, -0.08, -0.60, 0.07), (-0.10, -0.08, -0.66, 0.03)], "bone", 1)
    turn = [(0.78, 0.32), (0.98, 0.06), (0.50, -0.12), (-0.50, 0.0), (-0.94, -0.26), (-0.40, -0.50), (0.46, -0.44), (0.80, -0.68), (0.30, -0.90), (-0.60, -0.84)]
    depth = [0.0, -0.1, -0.4, -0.4, 0.0, 0.4, 0.4, 0.0, -0.4, -0.3]
    tube([(x, y, z, 0.065 if 0 < i < len(turn) - 1 else 0.01) for i, ((x, z), y) in enumerate(zip(turn, depth))], "glow", 1, n=140)
    for x, z, k in ((-0.78, 0.42, 0.20), (0.66, 0.86, 0.16)):
        emc_star(x, z, k, -0.1)


# stratagem and abilities


def emc_terminator():
    """A terminator of the legion: his helmet's mouth is a siren."""
    csm_terminator()
    emc_mouth(0, -0.40, 0.40, -1.10)
    for s in (1, -1):
        for x, h in ((0.74, 0.62), (0.94, 0.38)):
            tube([(x * s, 0.35, -0.10, 0.09), (x * s, 0.35, h - 0.10, 0.09), (x * s, 0.35, h, 0.15)], "dark", 1, n=24)
            blob(x * s, 0.30, h + 0.02, 0.12, 0.10, 0.05, "glow")


def emc_scream():
    """A screaming mouth in rings of sound."""
    for a0, a1 in ((-62, 62), (118, 242)):
        emc_oval(0, 0, 0.78, 0.86, 0.065, "glow", 0.2, a0, a1)
        emc_oval(0, 0, 1.0, 1.06, 0.05, "glow", 0.2, a0 * 0.8 if a0 < 0 else 180 - 50, a1 * 0.8 if a0 < 0 else 180 + 50)
    blob(0, 0.05, 0, 0.42, 0.10, 0.58, "dark")
    n = 28
    tube([(0.45 * math.cos(2 * math.pi * i / n), -0.10, 0.62 * math.sin(2 * math.pi * i / n), 0.13) for i in range(n + 1)], "bone", 1, n=90)
    for x in (-0.24, -0.08, 0.08, 0.24):
        h = 0.52 - 1.3 * x * x
        csm_spike(x, h, 0, -0.26, 0.085, "trim", -0.12)
        csm_spike(x, -h, 0, 0.24, 0.085, "trim", -0.12)
    tube([(0, -0.05, -0.50, 0.17), (0.02, -0.20, -0.24, 0.16), (0.0, -0.26, 0.0, 0.05)], "glow", 0.8)


def emc_duel():
    """The perfect duel: two blades crossed, one of them broken."""
    def sword(broken):
        if broken:
            csm_slab([(-0.13, 0), (0.13, 0), (0.13, 0.72), (0.03, 0.58), (-0.04, 0.80), (-0.13, 0.64)], 0.10, "dark", 0, 0.03)
            placed(lambda: csm_slab([(-0.12, 0.0), (0.0, 0.14), (0.05, -0.04), (0.13, 0.12), (0.10, 0.44), (-0.05, 0.62)], 0.10, "dark", 0, 0.03), -0.04, 0.96, 1.0, -24)
        else:
            emc_blade(1.62, 0.14, "bone")
        for s in (1, -1):
            tube([(0, -0.02, 0.0, 0.10), (0.24 * s, -0.02, 0.02, 0.08), (0.36 * s, -0.02, 0.20, 0.004)], "trim", 1)
        tube([(0, 0, -0.04, 0.085), (0, 0, -0.40, 0.075)], "main", 1, ribs=5, rib=0.25)
        blob(0, 0, -0.46, 0.11, 0.11, 0.11, "trim")
    placed(lambda: sword(True), -0.62, -0.56, 1.10, 45, 0.1)
    placed(lambda: sword(False), 0.62, -0.56, 1.10, -45, -0.2)
    emc_star(0.0, 0.06, 0.40, -0.6)
