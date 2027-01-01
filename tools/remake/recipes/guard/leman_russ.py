"""Leman Russ battle tank. All numbers are the assembled tank's (see common_guard_vehicles.part), front = -y."""
from common_guard_vehicles import *
from leman_russ_parts import *            # own colours (materials) and the sculpted ornament

# flank outline (y, z), counter-clockwise, and the middle line of the track links round it
FLANK = [(-.70, .10), (2.44, .10), (2.87, .62), (2.78, .93), (1.06, 2.17), (-1.02, 2.17), (-1.95, 1.41), (-1.97, 1.17)]
BELT = [(-.72, .065), (2.47, .065), (2.93, .61), (2.85, .97), (1.08, 2.19), (-1.04, 2.19), (-2.02, 1.43), (-2.04, 1.15)]
X0, X1, XO = 1.02, 1.39, 1.50                                  # track from, to; outer skin
GUARD = [(-1.66, 1.76), (-1.03, 2.27), (1.07, 2.27), (2.09, 1.53)]


def hidden(p):
    y, z = p
    if z > 1.72 and y < 0 or z > 1.55 and y > 0:
        return 0
    return 1 if z < .12 and -.45 < y < 2.2 else 2


def guard(K, side=1):
    """Track guard: overlapping plates with a dark seam, clamps, rivets, lamp."""
    def sect(w, a, b): return [(-w, a), (w, a), (w, b - .05), (w - .05, b), (-w + .05, b), (-w, b - .05)]
    G = [(0, *p) for p in GUARD]
    xc = 1.195
    with K.at(T(xc, 0, 0)):
        K.sweep(G, sect(.262, -.07, .035), "deep")
        cuts = [(0, 1, 0, 1), (1, 2, .0, .31), (1, 2, .325, .655), (1, 2, .67, 1), (2, 3, 0, .50), (2, 3, .52, 1)]
        for k, (i, j, a, b) in enumerate(cuts):
            p, q = Vector(G[i]), Vector(G[j])
            p, q = p.lerp(q, a), p.lerp(q, b)
            d = (q - p).normalized()
            up = Vector((0, -d.z, d.y))
            lift = .012 * (k % 2)
            K.sweep([p + d * .012, q - d * .012], sect(.285, -.09, .07 + lift), "deep" if k == 0 else "camo", up=up)
            for e in (p + d * .06, q - d * .06) if k in (0, 4, 5) else (p + d * .06,):
                for x in (-.2, 0, .2) if k not in (4, 5) else (-.2, .2):
                    rivet(K, e + Vector((x, 0, 0)) + up * (.07 + lift), .017, "green", up, 5)
            for f in (.3, .7) if k in (1, 2, 3) else ():        # spring clamps on the outer lip
                c = p.lerp(q, f)
                for dy in (-.05, .05):
                    K.box(c + Vector((.285, dy, .0)), (.03, .05, .09), "black", 0)
        # lip at both ends
        for i, j in ((1, 0), (2, 3)):
            p, q = Vector(G[i]), Vector(G[j])
            d = (q - p).normalized()
            K.box(q + Vector((0, 0, .0)), (.59, .045, .13), "deep" if j == 0 else "green", .014, frame((0, 0, 0), (1, 0, 0), d))
    # lamp cluster with a tan visor on the front slope, skull relief on the rear one
    f = Vector(G[0]).lerp(Vector(G[1]), .38) + Vector((1.235, -.045, .055))
    d = (Vector(G[1]) - Vector(G[0])).normalized()
    with K.at(T(*f)):
        K.box((0, .05, .0), (.27, .16, .14), "deep", 0)
        with K.at(T(0, .0, .03)):
            lamps(K, .26, "tan", "lens", 3, .15, .15)
    p, q = Vector(G[2]), Vector(G[3])
    d = (q - p).normalized(); up = Vector((0, -d.z, d.y))
    mini_skull(K, p.lerp(q, .29) + up * .072 + Vector((xc + .015, 0, 0)), .27, up, -d, "relief")
    # ornament: skull above the lamps on both sides; left guard carries the engraved plate and a tarpaulin, right guard the tow cable
    a, b = Vector(G[0]), Vector(G[1])
    e = (b - a).normalized()
    mini_skull(K, a.lerp(b, .76) + Vector((0, -e.z, e.y)) * .066 + Vector((xc, 0, 0)), .185, (0, -e.z, e.y), e)
    if side > 0:
        with K.at(T(xc - .01, .02, 2.345), rz(90)):
            plaque(K, .50, .36, 4, crest=.30)
        c = p.lerp(q, .76) + up * (.07 + .088)
        tarp(K, c + Vector((xc - .25, 0, 0)), c + Vector((xc + .25, 0, 0)), .098)
    else:
        z = 2.361                                               # top under 2.385: the turning shield passes over it
        tow_cable(K, [(1.10, -.86, z), (1.06, -.55, z), (1.13, -.15, z), (1.05, .30, z), (1.12, .66, z), (1.08, .90, z)], .019, (.17, .5, .83))
        c = p.lerp(q, .76) + up * .068
        with K.at(frame(c + Vector((xc, 0, 0)), (1, 0, 0), d)):
            spare_links(K, 2, .40)


def flank(K):
    """Outer side: rim, recessed field with paint bands, skirt with notches, bosses, door, louvre, tow shackle."""
    O = rounded(FLANK, .09, 2)
    with K.at(SIDE):
        K.prism(O, .93, 1.43, "deep", 0)
        K.loft([[(p.x, p.y, z) for p in rounded(inset(FLANK, d), max(.09 - d * .3, .03), 2)] for d, z in ((0, 1.42), (0, 1.485), (.012, 1.50), (.058, 1.50), (.066, 1.45))],
               ["green", "green", "tan", "deep"], caps=(False, False))
        K.prism(rounded(inset(FLANK, .05), .05, 2), 1.40, 1.452, "sand", 0)
        # paint bands at the nose
        F = clip([tuple(p) for p in inset(FLANK, .072)], (-3, .79), (3, .79))               # above the skirt
        for hi, lo, m in ((-.80, -1.13, "red"), (-1.145, -1.50, "white"), (-1.515, -2.3, "red")):
            K.prism(clip(clip(F, (hi, -3), (hi, 3)), (lo, 3), (lo, -3)), 1.44, 1.466, m, 0)
        # skirt with its notches
        sk = [(-.68, .15), (2.42, .15), (2.81, .63), (2.73, .90), (2.36, 1.10), (2.17, .84), (2.17, .36), (1.95, .36), (1.95, .71), (1.89, .775), (1.62, .775), (1.565, .71), (1.565, .36),
              (1.375, .36), (1.375, .71), (1.32, .775), (1.04, .775), (.985, .71), (.985, .36), (.79, .36), (.79, .71), (.735, .775), (.455, .775), (.40, .71), (.40, .36), (.21, .36),
              (.21, .71), (.15, .775), (-1.39, .775)]
        tail = [sk[i] for i in (1, 2, 3, 4, 5)] + [(2.17, .15)]
        K.box((1.19, .57, 1.4535), (1.96, .41, .012), "deep", 0)
        K.prism(tail, 1.42, 1.497, "green", .014)               # green tail and nose plates, sand skirt between
        K.prism([(-.68, .151), (.206, .151), (.206, .71), (.15, .776), (-1.39, .776)], 1.421, 1.497, "green", .014)
        K.prism([(.21, .15), (2.17, .15)] + sk[6:-3] + [(.21, .36)], 1.42, 1.490, "sand", .012)
        # louvre
        for c, s in (((-.278, .655), (.62, .05)), ((-.278, .175), (.62, .05)), ((.005, .415), (.05, .47)), ((-.561, .415), (.05, .47))):
            K.box((*c, 1.50), (*s, .05), "deep", 0)
        K.box((-.278, .42, 1.485), (.54, .46, .025), "black", 0)
        for i in range(7):
            K.box((-.278, .225 + i * .065, 1.503), (.53, .040, .014), "soot", 0, rx(-35))
        # door with hinges and lock
        K.box((1.055, 1.255, 1.462), (.44, .58, .03), "deep", 0)
        K.box((1.055, 1.255, 1.482), (.37, .51, .035), "green", .012)
        K.box((1.055, 1.25, 1.505), (.25, .36, .018), "green", 0)
        for v in (1.06, 1.45):
            K.box((1.275, v, 1.49), (.10, .09, .06), "deep", 0)
            K.cyl((1.29, v - .07, 1.50), (1.29, v + .07, 1.50), .026, "gun", n=6, bevel=0)
        K.box((.915, 1.25, 1.52), (.035, .16, .03), "gun", 0)
        # tow shackle in a steel eye
        W, H = .60, .30
        c = (-1.40, 1.32)
        ring = rounded([(c[0] - W / 2, c[1]), (c[0] - W * .28, c[1] - H / 2), (c[0] + W / 2, c[1] - H / 2), (c[0] + W / 2, c[1] + H / 2), (c[0] - W * .28, c[1] + H / 2)], .05, 1)
        with K.at(T(0, 0, 0)):
            K.plate([tuple(p) for p in ring], [(0, 1.45, "steel"), (0, 1.492, "steel"), (.045, 1.492, "steel"), (.045, 1.462, "black")], r=.05, seg=1)
        K.cyl((c[0] - .17, c[1], 1.485), (c[0] + .05, c[1], 1.485), .075, "green", n=10)
        K.box((c[0] + .10, c[1], 1.48), (.10, .11, .07), "deep", 0)
        # small panel behind the sponson's gun, unit badge
        K.box((-.70, 1.72, 1.462), (.16, .30, .02), "deep", 0)
        K.box((-.70, 1.72, 1.472), (.09, .22, .02), "green", 0)
        b = (1.835, 1.0)
        K.box((*b, 1.458), (.25, .25, .02), "white", 0)
        for u, v in ((-.058, .058), (.058, -.058)):
            K.box((b[0] + u, b[1] + v, 1.464), (.112, .112, .018), "redlens", 0)
        K.prism([(b[0] + (.085 if k % 2 == 0 else .035) * cos(radians(90 + 36 * k)), b[1] + (.085 if k % 2 == 0 else .035) * sin(radians(90 + 36 * k))) for k in range(10)], 1.46, 1.482, "black", 0)
        # riveted bar under the rim, seams of the field
        K.box((.0, 2.045, 1.468), (1.58, .07, .03), "sand", 0)
        for u in (1.60, .80, -.80):
            K.box((u, 1.42, 1.455), (.05, 1.15 if u < 1.5 else .78, .022), "sand", 0)
    n = (1, 0, 0)
    for y, z, r, m in ((.985, 1.90, .115, "sand"), (1.385, 1.62, .115, "sand"), (1.79, 1.32, .115, "sand"), (-.965, 1.90, .105, "red")):
        hub(K, (1.455, y, z), r, m, n)
    for y, z, r, m in ((2.40, .66, .14, "green"), (-.945, .62, .11, "green"), (1.765, .42, .125, "sand"), (1.18, .42, .125, "sand"), (.60, .42, .125, "sand")):
        hub(K, (1.49, y, z), r, m, n)
    for y in (2.06, 1.475, .89, .30):
        hub(K, (1.49, y, .235), .062, "sand", n, False, 7)
    rivets(K, (1.48, .72, 2.045), (1.48, -.74, 2.045), 7, .018, "sand", n)
    for u in (1.60, -.80):
        rivets(K, (1.465, u, .92), (1.465, u, 1.52 if u > 1 else 1.95), 4, .016, "sand", n)
    O2 = [p for p in inset(FLANK, .034)]                        # rim bolts
    for i, k in ((3, 7), (5, 5), (4, 6)):
        a, b = O2[i], O2[(i + 1) % 8]
        for j in range(k):
            q = a.lerp(b, (j + .5) / k)
            rivet(K, (1.50, q.x, q.y), .014, "green", n, 5)


def sponson(K):
    """Side turret housing (on the track unit, as the old one): riveted cap and sill, back wall, open front quarter."""
    plan = [(1.40, -.50), (1.985, -.50), (1.985, .40), (1.40, .72)]
    def scaled(d): return [(p[0], p[1]) for p in inset(plan, d)]
    # cap with a slightly falling roof, sill with a chamfered belly
    def slab(loops, mat): K.loft([[(x, y, z(x)) for x, y in scaled(d)] for d, z in loops], mat)
    slab([(.05, lambda x: 1.76), (.0, lambda x: 1.79), (.0, lambda x: 1.87), (.03, lambda x: 1.965 - (x - 1.4) * .09)], "camo")
    slab([(.20, lambda x: .90 + (x - 1.4) * .10), (.01, lambda x: 1.03), (.0, lambda x: 1.05), (.0, lambda x: 1.16), (.03, lambda x: 1.19)], "green")
    # walls: solid behind, post at the front corner, tan door frame round the opening
    K.prism([(1.42, .04), (1.935, .04), (1.935, .375), (1.42, .655)], 1.17, 1.78, "sand", .012)
    K.box((1.945, .22, 1.475), (.03, .28, .50), "green", .01)
    K.box((1.93, .05, 1.475), (.06, .06, .60), "tan", 0)
    K.box((1.45, -.42, 1.475), (.06, .10, .60), "deep", 0)
    K.box((1.45, -.17, 1.475), (.06, .44, .60), "black", 0)
    for z in (1.83, 1.105):
        rivets(K, (1.985, -.44, z), (1.985, .36, z), 6, .024, "brass", (1, 0, 0))
        rivets(K, (1.50, -.50, z), (1.93, -.50, z), 3, .024, "brass", (0, -1, 0))
        nn = Vector((.32, .585, 0)).normalized()
        rivets(K, Vector((1.93, .43, z)), Vector((1.56, .632, z)), 3, .024, "brass", nn)


def sponson_seal(K):
    seal(K, (1.958, .215, 1.665), .33, .105)


def sponson_gun(K, muzzle):
    """Drum mount and heavy bolter; muzzle = where the shots leave."""
    x, y, z = muzzle
    K.cyl((x, -.20, 1.18), (x, -.20, 1.77), .225, "green", n=16)
    K.ring((x, -.20, 1.28), .225, .018, "deep", n=16, ns=3)
    K.ring((x, -.20, 1.68), .225, .018, "deep", n=16, ns=3)
    K.box((x, -.40, z + .06), (.22, .10, .36), "deep", .015)
    with K.at(T(x, y, z)):
        heavy_bolter(K, .78, 1)


def hull(K):
    with K.at(SIDE):                                            # body: belly, nose, glacis, deck, rear
        K.prism([(-1.60, .80), (2.10, .72), (2.20, .85), (2.20, 1.60), (1.90, 1.66), (.95, 2.20), (.95, 2.26), (-.90, 2.26), (-1.74, 1.29), (-1.74, .80)], -.94, .94, "camo", .0)
    # superstructure under the turret: sloping sides
    K.prism([(-.90, -.93), (.90, -.93), (.90, 1.02), (-.90, 1.02)], 2.24, 2.42, "camo", .02, top=.86)
    K.revolve([(.80, 2.40), (.80, 2.455), (.72, 2.47)], "gun", 24)                          # turret ring
    # ---- glacis
    G = frame((0, -1.755, 1.29), (1, 0, 0), (0, .855, .97))
    with K.at(G):
        K.box((0, .645, .008), (1.86, 1.25, .03), "sand", .01)
        K.box((-.565, .60, .03), (.64, .98, .035), "sand", .015)                            # driver's hatch, two steps
        K.box((-.565, .60, .055), (.56, .88, .035), "tan", .015)
        K.box((-.565, .56, .08), (.40, .72, .035), "sand", .015)
        K.cyl((-.76, 1.00, .09), (-.38, 1.00, .09), .030, "deep", n=8)
        for x in (-.70, -.44):
            K.box((x, 1.00, .085), (.06, .10, .06), "tan", 0)
        rivets(K, (-.82, .17, .07), (-.31, .17, .07), 4, .016, "tan")
    with K.at(T(-.555, -1.475, 1.865)):                           # vision slit: visor and glass
        K.box((0, .06, -.10), (.22, .18, .25), "tan", .012)
        K.box((0, -.04, -.10), (.15, .05, .10), "lens", 0)
        with K.at(SIDE):
            K.prism([(.10, .02), (.10, .07), (-.16, .035), (-.16, .012)], -.13, .13, "tan", 0)
        for s in (-1, 1):
            K.box((s * .115, -.05, -.07), (.025, .12, .17), "tan", 0)
        K.box((0, -.05, -.19), (.24, .09, .03), "tan", 0)
    # ---- casemate of the hull gun
    c = .362
    K.prism([(c - .31, -1.69), (c - .20, -1.69), (c - .20, -1.20), (c + .20, -1.20), (c + .20, -1.69), (c + .31, -1.69), (c + .575, -1.10), (c + .575, -.95), (c - .62, -.95), (c - .62, -1.10)], 1.22, 2.10, "camo", .012)
    K.prism([(c - .33, -1.715), (c + .33, -1.715), (c + .59, -1.11), (c + .59, -.95), (c - .64, -.95), (c - .64, -1.11)], 2.05, 2.16, "green", .02)
    K.box((c, -1.215, 1.68), (.36, .03, .86), "black", 0)
    for s in (-1, 1):
        K.box((c + s * .185, -1.68, 1.67), (.035, .05, .76), "deep", 0)
        nn = Vector((s * .60, -.27, 0)).normalized()
        rivets(K, Vector((c + s * .345, -1.68, 2.105)), Vector((c + s * .56, -1.19, 2.105)), 3, .018, "brass", nn)
    K.ball((c, -1.18, 2.15), (.34, .30, .13), "green", 16, 4, half=True)
    # ---- nose: tan armour box to the right, dark recess with lamps to the left
    with K.at(SIDE):
        K.prism([(-1.62, .72), (-1.74, .72), (-1.90, .87), (-1.90, 1.27), (-1.62, 1.27)], -.20, .90, "tan", .018)
    K.box((.35, -1.905, .93), (1.06, .03, .035), "tan", 0)
    for x in (.07, .63):                                        # tow brackets
        K.box((x, -1.92, 1.10), (.12, .06, .25), "tan", .012)
        K.box((x, -1.955, 1.10), (.05, .03, .15), "deep", 0)
    rivets(K, (-.13, -1.90, 1.215), (.83, -1.90, 1.215), 7, .016, "brass", (0, -1, 0))
    with K.at(frame((.35, -1.905, 1.075), (1, 0, 0), (0, 0, 1))):  # name plate between the tow brackets
        plaque(K, .40, .185, 3, 8)
    for x in (-.905, .905):                                      # edge of the glacis
        rivets(K, (x, -1.66, 1.425), (x, -1.03, 2.14), 7, .016, "brass", (0, -.75, .66))
    with K.at(T(.755, 1.535, 2.010), rx(-31)):                   # spare links on the right deck plate
        spare_links(K, 4, .27, .17)
    K.box((-.57, -1.745, 1.05), (.70, .03, .40), "soot", 0)
    for x in (-.84, -.57, -.30):
        K.box((x, -1.765, 1.05), (.05, .05, .40), "deep", 0)
    with K.at(T(-.545, -1.86, 1.08)):
        K.box((0, .08, .01), (.27, .12, .12), "tan", 0)
        lamps(K, .27, "tan", "lens", 3, .13, .13)
    # ---- engine deck
    E0, E1 = (1.02, 2.335), (1.90, 2.11)                         # low enough for shield and gun to pass when the turret looks back
    with K.at(SIDE):
        K.prism([(.80, 2.0), (2.16, 1.60), (1.93, 2.06), (1.02, 2.285), (.80, 2.30)], -.31, .55, "camo", .02)
    L = sqrt((E1[0] - E0[0]) ** 2 + (E1[1] - E0[1]) ** 2)
    with K.at(frame((.12, (E0[0] + E1[0]) / 2, (E0[1] + E1[1]) / 2 - .035), (1, 0, 0), (0, E1[0] - E0[0], E1[1] - E0[1]))):   # grille faces up
        K.box((0, 0, 0), (.86, L + .02, .06), "green", .015)
        with K.at(T(0, 0, .03)):
            grille(K, .74, L - .08, 7, "tan", "tan", "black", .07, .065, 38)
            for s in (-1, 1):
                rivets(K, (s * .345, -L * .42, .068), (s * .345, L * .42, .068), 5, .014, "green")
    for x in (-.14, .12, .38):                                  # ribs between turret ring and engine deck
        K.box((x, .97, 2.305), (.16, .20, .05), "gun", 0)
        K.box((x, .97, 2.335), (.10, .16, .03), "deep", 0)
    # ---- stowage bin on the left of the engine
    with K.at(SIDE):
        side = [(1.02, 1.95), (1.02, 2.27), (1.10, 2.27), (1.99, 2.05), (1.99, 1.66), (1.60, 1.66)]
        K.prism(side, -.86, -.82, "tan", 0)
        K.prism([(y + .0, z) for y, z in side], -.35, -.31, "tan", 0)
    K.box((-.585, 1.975, 1.86), (.55, .04, .40), "tan", 0)
    K.box((-.585, 1.55, 1.80), (.50, .84, .03), "soot", 0, rx(-22))
    for p, q in (((-.84, 1.06, 2.285), (-.84, 1.99, 2.06)), ((-.33, 1.06, 2.285), (-.33, 1.99, 2.06)), ((-.86, 1.985, 2.065), (-.31, 1.985, 2.065))):
        K.tube([p, q], .020, "tan", 5)
    K.box((-.585, 2.005, 1.85), (.07, .05, .36), "deep", 0)
    tarp(K, (-.80, 1.72, 2.02), (-.37, 1.72, 2.02), .108)
    K.box((-.66, 1.40, 2.08), (.27, .26, .22), "green", .015, rx(-10))
    K.box((-.66, 1.40, 2.20), (.20, .05, .03), "deep", 0, rx(-10))
    # ---- right deck plate and the rear
    K.box((.755, 1.55, 1.97), (.34, 1.0, .05), "camo", .012, rx(-31))
    rivets(K, (.64, 1.93, 1.77), (.88, 1.93, 1.77), 3, .018, "green", (0, .5, .86))
    K.prism([(-.94, 1.95), (.94, 1.95), (.94, 2.10), (.80, 2.27), (-.80, 2.27), (-.94, 2.10)], 1.55, 1.655, "camo", .02)
    rivets(K, (-.74, 2.20, 1.655), (-.10, 2.20, 1.655), 5, .016, "tan")
    for x in (.353, .742):
        exhaust(K, x, 2.42, .72, 1.63, .185, 1.99)
    for z in (.98, 1.40):                                       # clamps of the silencers
        K.box((.55, 2.27, z), (.74, .09, .06), "gun", 0)
    K.box((-.36, 2.46, 1.36), (.82, .44, .60), "camo", .03)     # rear box
    K.box((-.36, 2.46, 1.645), (.86, .48, .05), "camo", .012)
    K.box((-.36, 2.685, 1.35), (.66, .03, .46), "sand", .01)
    for z in (1.20, 1.55):
        K.cyl((-.70, 2.68, z), (-.70, 2.78, z), .032, "tan", n=8, bevel=.008)
        K.box((-.70, 2.79, z), (.10, .03, .07), "tan", 0)
    with K.at(aim((-.36, 2.70, 1.36), (-.36, 3, 1.36))):        # laurel round the skull
        for s in (-1, 1):
            for k in range(6):
                a = radians(-68 + k * 27)
                with K.at(T(s * .165 * cos(a), .165 * sin(a), 0), rz(degrees(a) + 62 if s > 0 else 180 - degrees(a) - 62)):
                    K.prism([(-.045, 0), (0, -.022), (.055, 0), (0, .022)], -.005, .016, "brass", 0)
    mini_skull(K, (-.36, 2.697, 1.37), .17, (0, 1, 0), (0, 0, 1))


# ---- turret -----------------------------------------------------------------------------------------------------------
TP = [(-.57, -1.36), (.57, -1.36), (.90, -.38), (.90, .30), (.80, .62), (.62, 1.03), (-.62, 1.03), (-.80, .62), (-.90, .30), (-.90, -.38)]


def turret_body(K):
    def ring(d, z, front=0.0, rear=0.0):
        L = []
        for p in rounded(inset(TP, d), .035, 1):
            f = max(0, min(1, (-p.y - .75) / .55))             # 1 at the nose
            b = max(0, min(1, (p.y - .35) / .5))               # 1 at the bustle
            L.append((p.x, p.y + front * f, z + rear * b))
        return L
    K.loft([ring(.16, 2.43, .16, .20), ring(.03, 2.55, .05, .11), ring(0, 2.64, .0, .04), ring(0, 2.86, .0), ring(.02, 2.94, .05), ring(.05, 2.975, .09), ring(.09, 2.985, .12)], "green")


def turret(K):
    turret_body(K)
    # cheek plates with bolts; the number on the right-hand one
    for s in (-1, 1):
        a, b = Vector((s * .905, -.36, 0)), Vector((s * .585, -1.335, 0))
        L = (b - a).length
        up = Vector((-s * .05, .0, 1))
        with K.at(MIRROR_X if s > 0 else Matrix()):
            # local x = forward along the cheek, y = up, z = out (written for the -x side)
            m = frame((-.745, -.845, 2.70), (.32, -.975, 0), (0, 0, 1))
            if (m.to_3x3() @ Vector((0, 0, 1))).x > 0:
                m = m @ scale(1, 1, -1)
            with K.at(m):
                P = [(-.50, -.17), (-.40, -.235), (.36, -.235), (.50, -.10), (.50, .11), (.38, .225), (-.50, .225)]
                K.prism([(x * 1.03, y * 1.05) for x, y in P], -.03, .018, "deep", 0)
                K.prism(P, -.02, .042, "green", .012)
                K.box((.16, 0, .044), (.018, .43, .012), "deep", 0)
                for x, y in ((-.44, .17), (.10, .17), (.23, .16), (.42, .07), (.42, -.08), (.31, -.18), (.10, -.18), (-.42, -.13)):
                    rivet(K, (x, y, .042), .018, "brass")
                if s > 0:                                       # eagle on the left cheek, the number on the right one
                    with K.at(T(-.180, -.008, .046)):
                        aquila(K, .575, 1.05)
                if s < 0:                                       # the 8, stencilled
                    for cy, r in ((.084, .070), (-.080, .082)):
                        for st in (-78, 102):
                            arc_bar(K, (-.15, cy), r, st, 156, .032, .041, .051, "white")
    # bins on the shoulders
    for s in (-1, 1):
        with K.at(MIRROR_X if s < 0 else Matrix()):
            K.prism([(.76, .63), (1.03, .50), (1.03, .03), (.84, -.13), (.76, -.13)], 2.56, 2.96, "green", .03)
            K.prism([(.80, .60), (1.045, .49), (1.045, .04), (.85, -.11), (.80, -.11)], 2.90, 2.945, "deep", 0)
            K.prism([(.79, .615), (1.05, .50), (1.05, .03), (.85, -.13), (.79, -.13)], 2.945, 2.995, "green", .014)
            K.box((1.035, .27, 2.80), (.03, .10, .10), "gun", 0)
            for y in (.10, .43):
                K.box((1.04, y, 2.93), (.03, .06, .07), "gun", 0)
    # roof: raised hexagon with a groove round it
    R = [(-.50, -.95), (.50, -.95), (.74, .08), (.40, .61), (-.40, .61), (-.74, .08)]
    K.plate(R, [(-.035, 2.98, "deep"), (-.035, 2.992, "deep"), (0, 2.992, "deep"), (0, 3.024, "green"), (.022, 3.036, "green"), (.10, 3.036, "green"), (.11, 3.028, "olive")], r=.05, seg=2)
    for i in range(6):
        a, b = Vector((*inset(R, .062)[i], 3.036)), Vector((*inset(R, .062)[(i + 1) % 6], 3.036))
        rivets(K, a.lerp(b, .12), a.lerp(b, .88), 3, .017, "brass")
    # hood over the gun, weld beads of the front roof
    with K.at(SIDE):
        K.prism([(-1.19, 2.97), (-.93, 2.97), (-.93, 3.105), (-1.00, 3.125)], -.16, .16, "green", .016)
    for s in (-1, 1):
        K.box((s * .30, -1.06, 2.983), (.03, .24, .025), "deep", 0, rz(s * 20))
    # bustle: eagle, lifting eyes, seams running to the corners, rear rack plate
    with K.at(T(0, .815, 2.988)):
        aquila(K, .86, .72)
    for s in (-1, 1):
        K.box((s * .555, .80, 2.983), (.022, .48, .022), "deep", 0, rz(s * 26))
        hoop(K, (s * .18, .655, 3.0), (s * .27, .655, 3.0), .055, .014, "gun")
        hoop(K, (s * .52, .55, 3.0), (s * .58, .47, 3.0), .055, .014, "gun")
    K.box((0, 1.035, 2.83), (.98, .03, .20), "green", .012)
    for x in (-.42, -.14, .14, .42):
        rivet(K, (x, 1.05, 2.83), .018, "brass", (0, 1, 0))
    K.cyl((-.5, -1.03, 2.67), (.5, -1.03, 2.67), .225, "black", n=12)                     # trunnion drum behind the shield; clears the plate on the guard
    # ---- cupola
    c = (0, -.18)
    with K.at(T(*c, 0)):
        K.revolve([(.56, 3.02), (.55, 3.040, "deep"), (.475, 3.040, "deep"), (.455, 3.11, "green"), (.42, 3.138, "green"), (.345, 3.138, "green"), (.345, 3.10, "black")], "green", 24)
        for k, a in enumerate((47, -8, -87, 186)):
            with K.at(rz(a)):
                K.box((.435, 0, 3.105), (.14, .14, .105), "deep", .012)
                K.box((.505, 0, 3.105), (.02, .09, .06), "lens", 0)
        for a in (20, 110, 150, 215, 245, 325):
            with K.at(rz(a)):
                rivet(K, (.425, 0, 3.13), .015, "brass", (.3, 0, 1))


def arc_bar(K, c, r, start, arc, w, z0, z1, mat, n=6):
    """Flat curved stroke on the local xy plane (letters, numbers)."""
    o = [(c[0] + (r + w / 2) * cos(radians(start + arc * i / n)), c[1] + (r + w / 2) * 1.1 * sin(radians(start + arc * i / n))) for i in range(n + 1)]
    q = [(c[0] + (r - w / 2) * cos(radians(start + arc * i / n)), c[1] + (r - w / 2) * 1.1 * sin(radians(start + arc * i / n))) for i in range(n, -1, -1)]
    K.prism(o + q, z0, z1, mat, 0)


def hatch(K):
    """Round lid on its own bone: domed, split, with ridge, hinges and handles."""
    with K.at(T(0, -.18, 0)):
        K.revolve([(.335, 3.10), (.335, 3.138), (.318, 3.154, "green"), (.285, 3.154, "green"), (.278, 3.148, "green"), (.15, 3.155, "green"), (.002, 3.157, "green")], "green", 20)
        K.box((0, .165, 3.157), (.022, .27, .02), "gun", 0)
        K.box((0, -.15, 3.154), (.012, .30, .012), "deep", 0)
        for s in (-1, 1):
            K.box((s * .335, .03, 3.135), (.075, .11, .05), "tan", .01)
            K.cyl((s * .345, -.05, 3.145), (s * .345, .11, 3.145), .020, "gun", n=6, bevel=0)
            hoop(K, (s * .09, -.17, 3.154), (s * .20, -.08, 3.154), .012, .010, "gun")
            K.ball((s * .10, -.20, 3.152), (.03, .03, .014), "deep", 8, 2, half=True)
        for a in range(6):
            with K.at(rz(30 + a * 60)):
                rivet(K, (.30, 0, 3.154), .011, "green", n=5)


def mantlet(K):
    """Curved tan gun shield with rims, recessed middle, rail with its clamp, and the collar of the barrel."""
    prof = [(-1.24, 3.01), (-1.37, 3.005), (-1.45, 2.955), (-1.495, 2.85), (-1.505, 2.70), (-1.49, 2.56), (-1.44, 2.45), (-1.36, 2.40), (-1.24, 2.40)]
    with K.at(SIDE):
        def sl(x, d): return [(y + (d if y < -1.25 else 0), z + (d if z < 2.7 else -d) * .8, x) for y, z in prof]
        K.loft([sl(-.545, .03), sl(-.53, 0), sl(-.47, 0), sl(-.465, .028), sl(.465, .028), sl(.47, 0), sl(.53, 0), sl(.545, .03)], "tan")
    K.box((0, -1.492, 2.945), (.96, .05, .035), "brass", 0, rx(35))
    K.box((0, -1.505, 2.845), (.90, .05, .085), "tan", .012)                                # rail
    for x in (-.40, .41):
        K.box((x, -1.515, 2.845), (.07, .075, .12), "gun", .01)
    K.box((.23, -1.525, 2.845), (.17, .07, .11), "steel", .012)
    K.cyl((-.34, -1.545, 2.855), (.14, -1.545, 2.855), .020, "canvas", n=6, bevel=0)
    rivets(K, (-.42, -1.44, 2.475), (.42, -1.44, 2.475), 6, .018, "tan", (0, -.85, -.5))
    for s in (-1, 1):
        rivets(K, (s * .5, -1.50, 2.62), (s * .5, -1.49, 2.86), 3, .017, "brass", (0, -1, 0))
    with K.at(aim((-.006, -1.40, 2.642), (-.006, -3, 2.642))):  # collar
        K.revolve([(.255, 0), (.255, .10), (.235, .135), (.185, .14)], "green", 20)
        for M in radial(8):
            with K.at(M):
                rivet(K, (.255, 0, .07), .018, "green", (1, 0, 0), 5)


def brake(K, z, n=18):
    """Slotted muzzle brake on the local z axis, starting at z, .465 long: collars, shells, slanted fins, steel lip, bore."""
    K.revolve([(.14, z - .02), (.170, z), (.170, z + .385, "black"), (.114, z + .385, "black"), (.110, z + .125, "black")], "deep", n)
    for a, b in ((z, z + .07), (z + .315, z + .385)):
        K.revolve([(.165, a), (.203, a + .008), (.203, b - .008), (.165, b)], "green", n, caps=False)
    for st in (50, 230):
        o = [(.201 * cos(radians(st + 80 * i / 5)), .201 * sin(radians(st + 80 * i / 5))) for i in range(6)]
        q = [(.165 * cos(radians(st + 80 * i / 5)), .165 * sin(radians(st + 80 * i / 5))) for i in range(5, -1, -1)]
        K.prism(o + q, z + .055, z + .335, "green", 0)
    for s in (0, 180):
        for k in range(3):
            with K.at(T(0, 0, z + .12 + k * .075), rz(s), rx(18)):
                fin = [(r * cos(radians(a)), r * sin(radians(a))) for r, A in ((.198, (-46, -16, 16, 46)), (.150, (46, 0, -46))) for a in A]
                K.prism(fin, -.014, .014, "green", 0)
    K.revolve([(.165, z + .375), (.188, z + .385), (.188, z + .44), (.172, z + .465), (.130, z + .465), (.116, z + .45), (.116, z + .375, "black"), (.165, z + .375, "black")], "steel", n, caps=False)


def clamp_bolts(K, r, z, n=6):
    for M in radial(n, 30):
        with K.at(M):
            rivet(K, (r, 0, z), .016, "green", (1, 0, 0), 5)


def barrel(K):
    """Battle cannon: stepped sleeve with clamps, tan neck, muzzle brake. Ends at y = -2.98."""
    with K.at(aim((-.006, -1.30, 2.642), (-.006, -3, 2.642))):
        K.revolve([(.15, 0), (.15, .30), (.185, .315), (.205, .33), (.205, .39), (.19, .405), (.19, .79), (.207, .805), (.207, .87), (.19, .885), (.185, .925), (.160, .94), (.157, 1.20, "tan"), (.14, 1.22, "deep")], "green", 18)
        clamp_bolts(K, .207, .838)
        brake(K, 1.215)


def build(model, gun, aims=None, limit=25000):
    K = Kit("guard", model)
    L = K.pose["left_tread"].translation; H = K.pose["leman_body"].translation
    def tr(x, y, z, r): return (x + L.x, y + L.y, z + L.z, r)
    def hu(x, y, z, r): return (x + H.x, y + H.y, z + H.z, r)
    onsand = [tr(s * 1.5, *p) for s in (-1, 1) for p in ((1.15, 1.3, .36), (.75, 1.5, .30), (1.18, .5, .24), (-.55, 1.1, .30), (.62, 2.05, .25), (-.35, 1.95, .22), (1.95, 1.6, .16))]
    onsand += [hu(-.95, -1.35, 1.75, .25), hu(.9, -1.3, 1.9, .3), hu(-.2, -1.75, 1.3, .2), hu(-.62, 2.72, 1.2, .16), hu(-.1, 2.72, 1.5, .17)]
    ongreen = [tr(1.2, -.15, 2.35, .30), tr(1.3, .85, 2.35, .20), tr(1.15, 2.0, 1.6, .16), tr(-1.15, -.05, 2.35, .27), 
               hu(-.9, .2, 2.3, .40), hu(.9, .5, 2.3, .42), hu(-.75, 2.1, 1.65, .36), hu(-.62, 2.5, 1.65, .26), hu(.05, -1.45, 1.5, .30), hu(.75, -1.35, 1.5, .32), hu(.95, 1.4, 2.0, .25)]
    materials(K, onsand, ongreen)
    for bone, gunbone, M, muzzle in (("left_tread", "sponson_left_bone", Matrix(), (1.723, -1.161, 1.491)), ("right_tread", "sponson_right_bone", MIRROR_X, (1.727, -1.162, 1.490))):
        side = 1 if bone == "left_tread" else -1
        with part(K, bone), K.at(M):
            with tally(K, "track"):
                track(K, BELT, X0, X1, pitch=.197, state=hidden)
            with tally(K, "guard"):
                guard(K, side)
            with tally(K, "flank"):
                flank(K)
            with tally(K, "sponson"):
                sponson(K)
                sponson_seal(K)
        with part(K, gunbone), K.at(M), tally(K, "sponson gun"):
            sponson_gun(K, muzzle)
    with part(K, "leman_body"), tally(K, "hull"):
        hull(K)
    with part(K, "aim_horz_hull"), tally(K, "hull gun"):
        K.ball((.362, -1.33, 1.78), (.17, .17, .26), "deep", 12, 6)
        with K.at(T(.362, -2.341, 1.759)):
            heavy_bolter(K, .98, -1)
    with part(K, "aim_horz_main"), tally(K, "turret"):
        turret(K)
    with part(K, "closed_hatch"), tally(K, "hatch"):
        hatch(K)
    with part(K, "aim_vert_main"), tally(K, "mantlet"):
        mantlet(K)
    gun(K)
    from grime import grime
    grime(K, .7, lift=1.3, rusty=.5, patch=.15, low=(112, 92, 64))
    K.finish(tris=(8000, limit))
    return K


def battlecannon(K):
    with part(K, "battlecannon_barrel"), tally(K, "barrel"):
        barrel(K)


if __name__ == "__main__":
    build("leman_russ", battlecannon)
