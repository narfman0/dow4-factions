"""Chaos Predator: Rhino hull, autocannon turret, heavy bolter sponsons, hatch closed. Same place, size and bones as the old model."""
from common_chaos_vehicles import *

K = Kit("chaos", "predator")
materials(K)
count = watch(K, globals())


def roof(K):
    """What lies on the deck: front plate with emblem and driver's hatch, engine cover, rear fittings, daemon star."""
    P = [(-.955, -1.50), (.955, -1.50), (.955, -.75), (.81, -.60), (-.81, -.60), (-.955, -.75)]
    K.prism(P, 1.85, 1.930, "armour", .020)
    trim_edge(K, [(-.93, -1.492, 1.925), (.93, -1.492, 1.925)], .030, "trim")
    bolts(K, [(x * s, y, 1.932) for s in (-1, 1) for x, y in ((.87, -1.40), (.87, -.79), (.05, -1.40), (.05, -.69))], .024)
    with K.at(T(-.53, -1.05, 1.930)):
        disc_star(K, .395)
    with K.at(T(.54, -1.05, 1.930)):
        K.revolve([(.395, -.02), (.395, .035), (.365, .060), (.325, .060), (.295, .022), (.290, .012, "dark"), (.205, .012, "dark"), (.200, .030, "armour"), (.180, .050, "armour"), (.01, .054, "armour")], "trim", 24)
        bolts(K, [(.345 * cos(radians(a)), .345 * sin(radians(a)), .060) for a in range(0, 360, 45)], .013, "emblem")
        for M in radial(8, 22.5):
            with K.at(M):
                K.box((.248, 0, .018), (.075, .045, .030), "metal", 0)
        periscope(K, (0, -.03, .050), .23, .24, .165)
    # engine cover under the turret
    K.prism(rect(1.31, 2.05, 0, .895), 1.85, 1.915, "panel", .016)
    with K.at(T(.03, 1.60, 1.913)):
        grille(K, 1.10, .58, 0)
    bolts(K, [(s * .61, y, 1.917) for s in (-1, 1) for y in (-.06, .45, .95, 1.45, 1.85)], .020)
    with K.at(T(0, .713, 0)):                                   # lower turret race
        K.revolve([(.80, 1.90), (.80, 1.930), (.76, 1.940)], "metal", 18)
    # rear deck
    K.box((-.52, 2.10, 1.880), (.42, .32, .030), "dark", 0)
    for x in (-.61, -.43):
        for y in (2.03, 2.17):
            K.box((x, y, 1.942), (.150, .130, .115), "metal", 0, taper=.14)
    K.box((.44, 2.10, 1.880), (.44, .32, .030), "dark", 0)
    with K.at(T(.54, 2.10, 1.89)):
        K.revolve([(.145, 0), (.145, .050), (.120, .062), (.104, .030), (.104, .02, "dark"), (.01, .02, "dark")], "trim", 20)
        for i in range(4):
            K.box((0, (i - 1.5) * .048, .032), (.19 - .03 * abs(i - 1.5), .020, .012), "metal", 0)
    K.box((.315, 2.09, 1.950), (.115, .15, .15), "optic", .014)
    K.box((.315, 2.09, 2.028), (.060, .090, .012), "dark", 0)
    K.sweep([(-.28, 2.16, 1.875), (-.06, 2.16, 1.875), (.02, 2.08, 1.875), (.20, 2.08, 1.875)], [(-.03, -.01), (.03, -.01), (.03, .018), (.018, .03), (-.018, .03), (-.03, .018)], "trim")
    with K.at(T(1.14, .54, 1.888), rz(78)):
        daemon_star(K, .27)


def outline(P, r=.07, seg=2):
    return rounded(P, r, seg)


def turret_body(K):
    """Cast turret: sloped cheeks to a belt line, undercut below; then ribs, roof plates, cupola, sights, aerials."""
    half = [(.50, -.44), (.77, .0), (.875, .42), (.91, .88), (.74, 1.40)]
    belt = half + [(-x, y) for x, y in half[::-1]]
    h2 = [(.43, -.02), (.60, .12), (.655, .46), (.68, .88), (.60, 1.35)]
    top = h2 + [(-x, y) for x, y in h2[::-1]]
    h3 = [(.38, -.10), (.58, .12), (.68, .48), (.70, .86), (.56, 1.27)]
    low = h3 + [(-x, y) for x, y in h3[::-1]]
    at = lambda P, z, k=1.0: [(p.x * k, (p.y - .6) * k + .6, z) for p in outline(P)]
    mixed = lambda A, B, t: [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(A, B)]
    K.loft([at(low, 1.955, .97), at(low, 1.98), at(mixed(low, belt, .80), 2.125), at(belt, 2.165, .985), at(belt, 2.180, 1.008), at(belt, 2.225, 1.008), at(belt, 2.240, .985),
            at(mixed(belt, top, .5), 2.375), at(top, 2.480), at(top, 2.505, .970), at(top, 2.505, .935)],
           ["panel", "panel", "armour", "trim", "trim", "trim", "armour", "armour", "armour", "armour"])
    for s in (-1, 1):                                           # rivets round the belt
        for (x0, y0), (x1, y1) in zip(half, half[1:]):
            for t in (.25, .75):
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                nn = Vector((y1 - y0, x0 - x1, 0)).normalized()
                bolts(K, [(s * (x * 1.008 + nn.x * .002), (y - .6) * 1.008 + .6 + nn.y * .002, 2.202)], .015, "emblem", (s * nn.x, nn.y, 0))
    for s in (-1, 1):                                           # ribs on the cheeks
        for y, xb, xt in ((.16, .815, .605), (.50, .880, .655), (.90, .905, .675), (1.20, .805, .625)):
            a, b = Vector((s * (xb - .005), y, 2.245)), Vector((s * (xt + .005), y + .01, 2.490))
            with K.at(aim(a, b, (s, 0, .5))):
                K.box((0, .012, (b - a).length * .52), (.050, .055, (b - a).length * .82), "trim", 0)
    # roof
    K.prism([(-.57, .62), (-.17, .62), (-.17, 1.32), (-.55, 1.32)], 2.49, 2.520, "armour", .010)
    with K.at(T(-.40, 1.11, 2.520)):
        framed(K, rect(.28, .25), rect(.22, .19), .024, .004, "trim", "dark", .010)
        for i in range(4):
            K.box((0, (i - 1.5) * .046, .016), (.215, .024, .010), "metal", 0, rot=rx(30))
    K.box((-.24, .87, 2.525), (.10, .17, .030), "dark", 0)
    bolts(K, [(-.52, .67, 2.521), (-.22, .67, 2.521), (-.52, .93, 2.521), (-.22, 1.27, 2.521)], .017)
    with K.at(T(-.33, .33, 2.500)):
        K.revolve([(.205, -.02), (.205, .022), (.185, .036), (.160, .036), (.150, .022, "dark"), (.01, .022, "dark")], "trim", 20)
        periscope(K, (0, 0, .025), .225, .24, .175)
    K.prism([(-.10, .0), (.40, .0), (.55, .16), (.56, .30), (-.10, .30)], 2.49, 2.515, "armour", .008)
    bolts(K, [(-.05, .05, 2.516), (.38, .05, 2.516), (.51, .25, 2.516), (-.05, .25, 2.516)], .017)
    with K.at(T(.39, .88, 0)):                                  # cupola ring
        K.revolve([(.53, 2.40), (.53, 2.555), (.505, 2.600), (.455, 2.640), (.410, 2.640), (.398, 2.600), (.30, 2.600)], "worn", 8)
        for M in radial(8, 22.5):
            with K.at(M):
                K.box((.478, 0, 2.520), (.040, .19, .070), "panel", 0)
    K.box((.10, 1.33, 2.545), (.17, .13, .13), "metal", .014, taper=.8)
    for x, y, z in ((.065, 1.34, 2.89), (.135, 1.32, 2.81)):
        K.cyl((x, y, 2.59), (x, y, 2.665), .020, "metal", n=8, bevel=.004)
        K.cyl((x, y, 2.66), (x, y, z), .011, "barrel", n=6, bevel=.002)
    for s in (-1, 1):                                           # brackets that carry the bustle box
        K.box((s * .38, 1.42, 2.36), (.17, .14, .16), "metal", .012)


def bustle(K):
    body = [(-.70, 1.435), (.70, 1.435), (.70, 1.655), (.555, 1.82), (-.555, 1.82), (-.70, 1.655)]
    K.prism(inset(body, .018), 2.155, 2.43, "panel", .016)
    K.prism(body, 2.150, 2.195, "armour", .010)
    K.prism([(x * 1.015, y + (.012 if y > 1.5 else -.008)) for x, y in body], 2.425, 2.540, "armour", .022)
    K.prism([(-.57, 1.475), (.57, 1.475), (.57, 1.63), (.49, 1.72), (-.49, 1.72), (-.57, 1.63)], 2.53, 2.556, "armour", .010)
    for s in (-1, 1):
        K.box((s * .36, 1.835, 2.415), (.095, .045, .16), "armour", .010)
        K.box((s * .625, 1.752, 2.30), (.050, .030, .20), "armour", 0, rot=rz(-s * 48))
        K.cyl((s * .30, 1.755, 2.550), (s * .30, 1.755, 2.585), .018, "metal", n=6, bevel=0)
        K.cyl((s * .38 - .085, 1.428, 2.548), (s * .38 + .085, 1.428, 2.548), .030, "metal", n=8, bevel=.006)
    K.cyl((-.34, 1.755, 2.590), (.34, 1.755, 2.590), .018, "barrel", n=8, bevel=.004)
    for x in (-.28, 0, .28):
        K.box((x, 1.812, 2.30), (.20, .020, .16), "metal", 0)
    skull_badge(K, (0, 1.575, 2.556), .150)


def shield(K):
    """Wedge in front of the turret: sunk upper face with the star, undercut lower face, closed cheeks."""
    M, _a, _b, L = quad((-.455, -.675, 2.205), (.455, -.675, 2.205), (-.455, -.055, 2.625), (.455, -.055, 2.625))
    with K.at(M):
        framed(K, rect(.91, L, 0, L / 2), rect(.80, L - .11, 0, L / 2), .022, .002, "trim", "armour", .012, under=.055)
        K.box((0, L / 2, -.045), (.86, L - .04, .03), "panel", 0)
        with K.at(T(0, L * .60, .003)):
            arrow_star(K)
        bolts(K, [(x, y, .004) for x in (-.36, .36) for y in (L * .88,)] + [(.36, L * .2, .004)], .018)
    slab(K, [(-.655, 2.215), (-.690, 2.200), (-.655, 2.165), (-.275, 1.985), (-.255, 2.020), (-.60, 2.19)], -.455, .455, "armour", .010)
    for s in (-1, 1):
        with side(K, s):
            slab(K, [(-.63, 2.20), (-.10, 2.56), (-.10, 2.20), (-.29, 2.03)], .385, .430, "panel", .008)
    K.box((0, -.20, 2.24), (.78, .20, .28), "dark", 0)
    # sight and coaxial housing to the right of the gun
    slab(K, [(-.865, 2.10), (-.865, 2.41), (-.815, 2.465), (-.43, 2.475), (-.35, 2.42), (-.35, 2.16), (-.66, 2.075)], .005, .385, "armour", .024)
    slab(K, [(-.885, 2.395), (-.885, 2.43), (-.82, 2.495), (-.44, 2.500), (-.44, 2.46), (-.80, 2.455)], .03, .36, "armour", .008)
    skull_badge(K, (.195, -.655, 2.500), .150)
    with K.at(T(0, -.866, 0), rx(90)):
        K.box((.195, 2.255, 0), (.345, .27, .03), "dark", 0)
        with K.at(T(.115, 2.255, .012)):
            framed(K, rect(.155, .215), rect(.105, .165), .035, .010, "metal", "lens", .010)
        with K.at(T(.288, 2.275, .010)):
            K.revolve([(.066, 0), (.066, .045), (.050, .052), (.046, .020, "dark")], "metal", 12)
            K.ball((0, 0, .016), (.046, .046, .024), "lens", 10, 4, half=True)
        K.box((.288, 2.155, .016), (.10, .045, .04), "metal", 0)


GUN = T(-.217, 0, 2.199) @ rx(90)                               # local z = -y: z 2.891 is the muzzle


def gun_sleeve(K):
    with K.at(GUN):
        K.revolve([(.06, .36), (.120, .40), (.150, .47), (.150, .545), (.138, .560), (.138, .600), (.150, .615), (.150, .655), (.122, .675)], "optic", 14)
        K.revolve([(.098, .62), (.098, .715), (.116, .725), (.116, .765), (.100, .775), (.100, .985), (.110, .995), (.110, 1.030), (.100, 1.040), (.100, 1.225), (.122, 1.240),
                   (.122, 1.345), (.106, 1.365), (.060, 1.365)], "metal", 14)
        for M in radial(4, 45):
            with K.at(M):
                K.box((.101, 0, .880), (.018, .030, .175), "metal", 0)
                K.box((.101, 0, 1.132), (.018, .030, .155), "metal", 0)
        bolts(K, [(.12 * cos(radians(a)), .12 * sin(radians(a)), 1.292) for a in (90, 30, 150)], .014, "trim", (0, 1, 0))


def gun_barrel(K):
    with K.at(GUN):
        K.revolve([(.072, 1.30), (.072, 1.56), (.080, 1.57), (.080, 1.61), (.072, 1.62), (.068, 2.29), (.088, 2.300, "metal"), (.110, 2.325, "metal"), (.112, 2.395, "metal")]
                  + [q for i in range(3) for q in ((.084, 2.397 + i * .082, "dark"), (.084, 2.435 + i * .082, "dark"), (.112, 2.437 + i * .082, "metal"), (.112, 2.477 + i * .082, "metal"))]
                  + [(.106, 2.650, "metal"), (.106, 2.770, "metal"), (.120, 2.785, "metal"), (.120, 2.880, "metal"), (.112, 2.891, "metal"), (.078, 2.891, "metal"), (.070, 2.70, "dark")], "barrel", 15)
        for M in radial(4, 0):
            with K.at(M):
                K.box((.103, 0, 2.52), (.022, .045, .235), "metal", 0)


with K.on("predator_chassis"):
    rhino_hull(K)
    roof(K)
    for s in (-1, 1):
        with side(K, s):
            sponson_arm(K)
with K.on("aim_horizontal_main"):                                # upper race: turns with the gun, stays on the hull when the turret is blown off
    with K.at(T(0, .713, 0)):
        K.revolve([(.74, 1.935), (.74, 1.965), (.70, 1.975)], "metal", 18)
with K.on("aim_vertical_main"):                                  # trunnion behind the shield
    K.box((0, -.10, 2.215), (.74, .22, .22), "dark", 0)
for s, k, tread in ((1, "l", "left_tread"), (-1, "r", "right_tread")):
    with side(K, s):
        with K.on(tread):
            running_gear(K)
        with K.on(f"predator_{k}sidegunmount"):
            sponson_shelf(K)
        with K.on(f"aim_horizontal_{'left' if s > 0 else 'right'}"):
            sponson_ring(K)
        with K.on(f"aim_vertical_{'left' if s > 0 else 'right'}"):
            sponson_post(K)
        with K.on(f"predator_heavybolter_{k}side"):
            heavy_bolter(K)
        with K.on(f"hb_barrel_{k}_1"):
            heavy_bolter_barrel(K)
with K.on("predator_turretbase"):
    turret_body(K)
with K.on("aim_horizontal_hull"):                                # closed hatch, rides on the turret
    with K.at(T(.39, .88, 2.650)):
        hatch_lid(K)
with K.on("autocannon_ammo_box"):
    bustle(K)
with K.on("predator_autocannon_shield_1"):
    shield(K)
with K.on("predator_autocannon"):
    gun_sleeve(K)
with K.on("autocannon_barel_1"):
    gun_barrel(K)
C.show_tally(K, count)
K.finish(tris=(8000, 34000))
