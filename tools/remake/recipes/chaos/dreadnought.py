"""Chaos dreadnought: armoured sarcophagus on two heavy legs, chain claw on its left (+x), twin autocannon on its right, star wheel and four stacks.
Same place, size and bones as the old model. Every part is rigid on ONE bone, so each joint is a real one: ball in a collar at waist, hips, shoulder
and ankles, drum between fork cheeks at knees and elbow, a ram in a sleeve at the claw, half-round knuckles on the floor line at the toes.
Axes: z up, he looks along -y, +x is his left. Legs are written for the left one and carried over to the right through the bones."""
import os
from dreadnought_parts import *

PLASMA = os.environ.get("DREADNOUGHT") == "plasma"               # dreadnought_plasma.py: the same walker with the plasma cannon it bought
K = Kit("chaos", "dreadnought_plasma" if PLASMA else "dreadnought")
materials(K)
K.mat("paint", (150, 30, 30))
K.mat("ivory", (158, 150, 134), rough=.6)                       # old bone of the helm, greyer than the small skulls
count = watch(K, globals())
from dreadnought_parts import bolts                             # the lean ones, not the shared ones watch() put in

SPINE, PELVIS = "bip01 spine", "chaos_dreadnought_pelvis"
ARM = "dreadnaught_melee_"
WB = lambda b: K.pose[b] @ K.arm.matrix_world @ K.arm.data.bones[b].matrix_local      # a bone's frame in the idle pose
FLIP = Matrix.Diagonal((1, 1, -1, 1))
HIP, KNEE, ANK = (K.pivot["bip01 l " + b].copy() for b in ("thigh", "calf", "foot"))
TOE, HEEL = K.pivot["bip01 l toe2"].copy(), K.pivot["bip01 l toe0"].copy()
SHO, BIC, ELB, WRI, FLAP = (K.pivot[ARM + b].copy() for b in ("shoulder_l", "bicep_l", "forearm_l", "wrist_l", "l_panel"))
WAIST = K.pivot[SPINE].copy()
FZ = rx(90)                                                     # local x, y -> world x, z; local z -> towards the front (-y)


def legs(left, right):
    """Left bone and its counterpart, each with the matrix that carries parts written for the left leg in the idle pose."""
    return ((left, Matrix()), (right, WB(right) @ FLIP @ WB(left).inverted()))


# ---- body -------------------------------------------------------------------------------------------------------------
def hull(K):
    """The sarcophagus between the two shoulder plates, its roof, floor and the collar over the waist ball."""
    side_ = [(-.44, 1.47), (-.47, 1.70), (-.42, 2.28), (-.27, 2.505), (.78, 2.525), (.78, 1.94), (.70, 1.60), (.58, 1.47)]
    slab(K, side_, -.62, .62, "armour", .022)
    for s in (-1, 1):                                           # recessed flank field and the shoulder turntable
        with side(K, s):
            slab(K, [(-.38, 1.56), (-.36, 2.20), (-.20, 2.40), (.70, 2.42), (.70, 1.98), (.60, 1.60)], .60, .655, "panel", 0)
            bolts(K, [(.657, y, z) for y, z in ((-.30, 1.62), (-.29, 2.18), (.62, 2.36), (.64, 2.02), (.54, 1.66))], .020, "trim", (1, 0, 0))
            with K.at(T(0, SHO.y, SHO.z), ry(90)):
                K.revolve([(.36, .62), (.36, .70), (.335, .725), (.270, .725), (.255, .76), (.255, .895)], "metal", 16)
    # floor and waist collar
    K.prism([(-.50, -.38), (.50, -.38), (.58, -.28), (.58, .52), (.46, .66), (-.46, .66), (-.58, .52), (-.58, -.28)], 1.425, 1.49, "belly", .016)
    with K.at(T(WAIST.x, WAIST.y, 0)):
        K.revolve([(.385, 1.50), (.385, 1.390), (.405, 1.370), (.445, 1.370), (.465, 1.390), (.465, 1.50)], "metal", 20, caps=False)
        for M in radial(10, 18):
            with K.at(M):
                K.box((.462, 0, 1.405), (.035, .06, .045), "metal", 0)
    # roof between the plates
    K.prism([(-.33, -.24), (.33, -.24), (.33, .30), (-.33, .30)], 2.50, 2.545, "armour", .014)
    face_bolts(K, [(s * .29, y) for s in (-1, 1) for y in (-.19, .03, .25)], .017, "trim", 2.546)
    with K.at(T(0, .07, 2.543)):                                # the hatch over the occupant
        K.revolve([(.19, -.01), (.19, .018), (.172, .034), (.145, .034), (.135, .020), (.02, .026)], "armour", 8, start=22.5)
    with K.at(T(0, .655, 2.535)):
        slats(K, .62, .11, 4)
    # sight block over the window
    slab(K, [(-.50, 2.455), (-.50, 2.525), (-.46, 2.560), (-.24, 2.575), (-.22, 2.50)], -.13, .13, "metal", .012)
    for x in (-.062, .062):
        with K.at(T(x, -.498, 2.492), FZ):
            K.revolve([(.034, -.01), (.034, .020), (.026, .024), (.024, .008, "dark")], "metal", 10)
            K.ball((0, 0, .008), (.024, .024, .014), "redeye", 8, 3, half=True)


def pauldrons(K):
    """The two big bent plates with gold rims, star in relief and the barbed fang below."""
    for s in (-1, 1):
        with side(K, s):
            M, _a, _b, L = quad((.355, -.215, 2.600), (.865, -.215, 2.535), (.355, .80, 2.600), (.865, .80, 2.530))
            w = .257
            with K.at(M):
                P = [(-w, 0), (w, 0), (w, L), (-w, L)]
                K.prism(P, -.075, 0, "armour", .012)
                edge_trim(K, P, 0, .030, .026, .020)
                K.box((0, L * .5, .004), (.36, .030, .022), "trim", 0)
                face_bolts(K, [(x, y) for x in (-w + .030, w - .030) for y in (.03, L * .25, L * .5, L * .75, L - .03)], .013, "emblem", .018)
            # front plate in its own leaning plane: x outwards from the middle line, y up
            lo, hi = V3(0, -.715, 1.66), V3(0, -.235, 2.600)
            up = (hi - lo).normalized(); out = V3(1, 0, 0).cross(up)
            F = Matrix((V3(1, 0, 0), up, out)).transposed().to_4x4(); F.translation = lo
            H = (hi - lo).length
            P = [(.355, -.02), (.620, -.02), (.632, .07), (.668, .135), (.730, .175), (.850, .195), (.865, .23), (.865, H - .072), (.355, H)]
            with K.at(F):
                K.prism(P, -.080, 0, "armour", .012)
                edge_trim(K, P, 0, .030, .026, .020)
                with K.at(T(.612, H * .585, 0)):
                    K.prism([(-.19, -.31), (.19, -.31), (.19, .30), (-.19, .30)], -.01, .007, "panel", 0)
                    with K.at(T(0, 0, .007)):
                        star_relief(K, .225, "panel", .018, .36)
                        K.revolve([(.118, -.004), (.118, .014), (.096, .014), (.096, -.004)], "panel", 16, caps=False)
                face_bolts(K, [(.385, .05), (.385, H * .5), (.385, H - .06), (.835, .25), (.835, H * .55), (.835, H - .13), (.60, .015)], .013, "emblem", .018)
                seal(K, (.735 if s > 0 else .470, .440 if s > 0 else .400, .006), .330, .098, (0, 0, 1), (0, 1, 0))
            # ridge over the bend
            K.sweep([(.345, -.228, 2.600), (.872, -.228, 2.533)], [(-.030, -.045), (.030, -.045), (.030, .012), (.014, .026), (-.014, .026), (-.030, .012)], "trim")
            # fang
            with K.at(T(0, -.690, 0), FZ):
                Q = [(.355, 1.70), (.355, 1.05), (.545, 1.255), (.725, 1.455), (.625, 1.445), (.560, 1.530), (.505, 1.465), (.475, 1.50), (.475, 1.70)]
                K.prism(Q, -.030, .026, "trim", .012)
                K.prism([(.395, 1.43), (.395, 1.16), (.60, 1.41), (.49, 1.415)], .02, .036, "panel", 0)
                bolts(K, [(.415, 1.58, .026), (.415, 1.12, .026)], .014, "emblem")


def window(K):
    """Arched window with the helm of the entombed, the beaded belt under it and the ribbed trunk below."""
    n = 12
    w, spring, top = .175, 2.265, 2.445

    def arch(r, z0):                                            # outline from the left foot over the top to the right foot
        q = [(-r, z0)]
        for i in range(n + 1):
            a = pi - pi * i / n
            q.append((r * cos(a), spring + (top - spring) / w * r * sin(a) * .98))
        return q + [(r, z0)]
    face = lambda z: -.615 + (z - 2.0) * .36
    lay = lambda P, d: [(x, face(z) + d, z) for x, z in P]
    back = lambda P: [(x, -.30, z) for x, z in P]
    A, B, Cc = arch(w + .075, 1.98), arch(w + .012, 1.98), arch(w, 1.98)
    K.loft([back(A), lay(A, .030)], "armour", closed=False)
    K.loft([lay(arch(w + .060, 1.98), .035), lay(arch(w + .060, 1.98), 0), lay(arch(w + .046, 1.98), -.020), lay(arch(w + .018, 1.98), -.020), lay(Cc, .004), lay(Cc, .05)], "trim", closed=False)
    K.loft([lay(Cc, .04), [(x * .96, -.30, z) for x, z in Cc]], "dark", closed=False)
    K.loft([lay(A, .030), lay(arch(w + .058, 1.98), .030)], "armour", closed=False)
    K.box((0, -.325, 2.22), (.42, .03, .52), "dark", 0)
    bolts(K, [(s * (w + .032), face(z) - .020, z) for s in (-1, 1) for z in (2.05, 2.20)], .012, "emblem", (0, -1, .36))
    helm(K, (0, -.462, 2.203))
    # cheeks either side of the window
    for s in (-1, 1):
        with side(K, s):
            slab(K, [(-.56, 1.96), (-.43, 2.43), (-.30, 2.47), (-.30, 1.70), (-.52, 1.70)], .245, .345, "panel", 0)
            bolts(K, [(.298, -.545, 2.02), (.298, -.455, 2.34)], .016, "trim", (0, -1, .3))
    # belt
    c = (0, -.40)
    half_drum(K, c, [(.280, 1.690), (.300, 1.705, "trim"), (.300, 1.740, "trim"), (.285, 1.755, "trim"), (.262, 1.757, "panel"), (.262, 1.958, "panel"), (.312, 1.975, "trim"),
                     (.312, 2.010, "trim"), (.296, 2.028, "trim"), (.235, 2.030, "trim")], "trim", 12)
    for z in (1.797, 1.857, 1.917):
        for k in range(-4, 5):
            if abs(k) > 1:
                a = radians(270 + k * 17)
                bolts(K, [(.263 * cos(a), c[1] + .263 * sin(a), z)], .020, "emblem", (cos(a), sin(a), 0))
    with K.at(T(0, c[1] - .262, 1.857), FZ):
        K.prism([(0, -.100), (.058, -.045), (.046, .0), (.058, .050), (0, .098), (-.058, .050), (-.046, 0), (-.058, -.045)], -.01, .018, "emblem", 0)
    mini_skull(K, (0, c[1] - .276, 1.857), .098, (0, -1, 0), (0, 0, 1))
    # trunk below the belt
    half_drum(K, (0, -.40), [(.20, 1.31), (.225, 1.33), (.225, 1.40), (.20, 1.42), (.20, 1.70)], "panel", 10)
    with K.at(T(0, -.545, 0)):
        prof = [(.070, 1.345), (.098, 1.355)]
        for i in range(4):
            z = 1.365 + i * .082
            prof += [(.118, z), (.118, z + .046), (.096, z + .050), (.096, z + .078)]
        K.revolve(prof, "metal", 9, sx=1.15)
    for s in (-1, 1):
        C.hose(K, [(s * .165, -.60, 1.70), (s * .185, -.625, 1.57), (s * .175, -.60, 1.45), (s * .15, -.55, 1.37)], .026, "metal", 1.25, 3.0, 5)


def helm(K, c):
    """Bone crowned helm with red eyes over a barred respirator."""
    with K.at(aim(Vector(c), Vector(c) + V3(0, -1, -.06)), scale(1.14)):
        K.ball((0, .060, -.045), (.138, .135, .150), "ivory", 12, 7)
        K.loft([[(x, y, z) for x, y, z in ((-.118, .020, .03), (.118, .020, .03), (.122, .062, .03), (-.122, .062, .03))],
                [(x, y, z) for x, y, z in ((-.100, .016, .106), (.100, .016, .106), (.090, .058, .110), (-.090, .058, .110))]], "ivory")
        K.sweep([(0, .060 + .139 * sin(radians(a)), -.045 + .156 * cos(radians(a))) for a in (8, 40, 72, 104)], [(-.010, -.01), (.010, -.01), (.005, .008), (-.005, .008)], "ivory", up=(0, 1, .3))
        bolts(K, [(x, .040, .108) for x in (-.070, .070)], .011, "trim")
        for s in (-1, 1):
            K.box((s * .052, .000, .088), (.062, .026, .030), "dark", 0, rot=rz(s * 14))
            K.box((s * .052, .000, .100), (.046, .014, .020), "redeye", 0, rot=rz(s * 14))
            K.box((s * .110, -.070, .020), (.040, .135, .110), "metal", 0)
            K.cyl((s * .085, -.120, .050), (s * .085, -.120, .100), .030, "metal", n=6, bevel=0)
        K.box((0, .008, .100), (.022, .060, .040), "metal", 0)
        K.loft([[(x * k, y, z) for x, y in ((-.088, -.022), (.088, -.022), (.066, -.185), (-.066, -.185))] for k, z in ((1.1, .0), (1.0, .085), (.72, .118))], "metal")
        for i in range(5):
            K.box(((i - 2) * .025, -.100 - .004 * abs(i - 2), .118), (.011, .125, .018), "dark" if i % 2 else "metal", 0)


def engine(K):
    """Rear housing: two gold framed blocks with rounded corners, louvred spine, drain pipes."""
    K.box((0, .87, 2.20), (.50, .44, .52), "panel", .015)
    for s in (-1, 1):
        with side(K, s):
            out = rounded([(.150, .74), (.675, .74), (.675, 1.135), (.150, 1.135)], .13, 4)
            K.prism([tuple(p) for p in out], 1.935, 2.505, "armour", .014)
            # gold frame: along top and bottom round the corner, upright at both ends
            arc = [(.545 + .13 * sin(radians(a)), 1.005 + .13 * cos(radians(a))) for a in range(0, 91, 22)]
            line = [(.176, 1.135)] + arc + [(.675, .80)]
            N = [(0, 1, 0)] + [(sin(radians(a)), cos(radians(a)), 0) for a in range(0, 91, 22)] + [(1, 0, 0)]
            P = [(x, y, 1.965) for x, y in line] + [(x, y, 2.475) for x, y in line[::-1]]
            sweep_n(K, P, N + N[::-1], .024, .020, "trim")
            for z in (2.12, 2.22, 2.32):                  # vents round the corner
                sweep_n(K, [(x, y, z) for x, y in arc[1:]] + [(.675, .90, z)], N[2:] , .024, .012, "metal", closed=False)
            with K.at(aim((.330, 1.135, 2.22), (.330, 2, 2.22))):       # local x runs towards -x here
                up_arrow(K, .135, 0, .25, .13, 0, 180, "trim", .016)
                for a, b, q in ((.118, .215, 225), (.118, -.215, 135)):
                    up_arrow(K, a + .01, b, .12, .075, 0, q, "trim", .012)
            for x in (.215, .470):                              # drain pipes
                K.tube([(x, .66, 1.655), (x, .78, 1.655)], .088, "metal", 8, 1)
                K.tube([(x, .74, 1.655), (x, .87, 1.668), (x, .945, 1.745), (x, .955, 1.88)], .063, "barrel", 7, 5)
                with K.at(T(x, .955, 0)):
                    K.revolve([(.070, 1.835), (.092, 1.845), (.092, 1.95)], "metal", 8)
    slab(K, [(.56, 1.50), (.56, 1.94), (.83, 1.94), (.83, 1.86), (.73, 1.60)], -.60, .60, "panel", 0)
    # spine plate
    K.box((0, 1.085, 2.245), (.215, .10, .47), "metal", .014)
    with K.at(aim((0, 1.137, 2.335), (0, 2, 2.335))):
        slats(K, .115, .20, 5)
    mini_skull(K, (0, 1.140, 2.100), .105, (0, 1, 0), (0, 0, 1))
    K.box((0, 1.045, 2.495), (.145, .13, .060), "metal", 0)
    bolts(K, [(s * .085, 1.136, z) for s in (-1, 1) for z in (2.05, 2.44)], .013, "trim", (0, 1, 0))


def stack(K, x, y=.95):
    """Exhaust: pierced jacket, neck, torn crown."""
    with K.at(T(x, y, 0)):
        K.revolve([(.138, 2.49), (.138, 2.530), (.122, 2.540), (.122, 2.735), (.134, 2.752), (.084, 2.845), (.084, 2.885), (.098, 2.895), (.098, 2.925), (.086, 3.030),
                   (.066, 3.030), (.060, 2.90, "dark")], "metal", 10)
        for j, z in enumerate((2.590, 2.680)):
            for M in radial(5, 90 + j * 36):
                with K.at(M, T(.1165, 0, z), ry(90)):
                    K.loft([[(a, b, q) for a, b in ngon(6, .036, 30)] for q in (-.01, .0045)], "dark", caps=(False, True))
        for M in radial(5, 18):
            with K.at(M):
                K.loft([[(.066, -.036, 3.02), (.088, -.040, 3.02), (.088, .040, 3.02), (.066, .036, 3.02)], [(.070, -.008, 3.090), (.084, -.010, 3.092), (.084, .004, 3.085), (.070, .004, 3.085)]], "metal")


def wheel(K):
    """Star of Chaos as a spoked wheel on the roof."""
    c, R = V3(0, .50, 2.872), .405
    with K.at(Matrix.Translation(c), FZ):                       # local x, y = world x, z; local z = front
        for d in (1,):
            K.revolve([(R - .036, -.030), (R + .036, -.022), (R + .036, .022), (R - .036, .030), (R - .036, -.030)], "metal", 20, caps=False)
            for z in (-.030, .030):
                K.revolve([(R - .012, z * 1.0 - .010), (R + .014, z - .010), (R + .014, z + .010), (R - .012, z + .010), (R - .012, z - .010)], "trim", 20, caps=False)
        for k in range(8):
            a = 45 * k
            with K.at(rz(a)):
                K.box((.245, 0, 0), (.30, .050, .044), "metal", 0)
                for z in (-.034, .034):
                    bolts(K, [(R - .001, 0, z * 1.15)], .020, "emblem", (0, 0, 1 if z > 0 else -1))
        for a in (0, 45, 90, 135, 180):
            d = V3(cos(radians(a)), sin(radians(a)), 0)
            barb(K, d * (R + .02), d * .868, .165, .085, "metal", stem=.36, neck=.34, up=(0, 0, 1))
            with K.at(rz(a), T(R + .065, 0, 0), ry(90)):
                K.revolve([(.046, -.020), (.046, .020)], "trim", 7)
        for z in (1, -1):
            with K.at(rx(0 if z > 0 else 180)):
                K.revolve([(.150, -.01), (.150, .034), (.138, .046), (.110, .046), (.100, .034, "panel"), (.01, .036, "panel")], "trim", 12)
                for M in radial(8, 22.5):
                    with K.at(M):
                        K.box((.124, 0, .048), (.022, .022, .014), "emblem", 0)
        mini_skull(K, (0, .002, .030), .165, (0, 0, 1))
    for s in (-1, 1):                                           # feet on the roof
        with K.at(rz(0)):
            slab(K, [(.40, 2.50), (.60, 2.50), (.545, 2.640), (.455, 2.640)], s * .285 - .032, s * .285 + .032, "metal", .010)
            bolts(K, [(s * .319, .50, 2.585)], .020, "trim", (s, 0, 0))
    slab(K, [(.41, 2.50), (.59, 2.50), (.54, 2.585), (.46, 2.585)], -.075, .075, "metal", .010)


# ---- pelvis and legs --------------------------------------------------------------------------------------------------
def pelvis(K):
    """Written in the frame of the two hips: origin between them, x to his left hip."""
    a, b = K.pivot["bip01 r thigh"], K.pivot["bip01 l thigh"]
    x = (b - a).normalized(); y = V3(0, 0, 1).cross(x).normalized(); z = x.cross(y)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = (a + b) / 2
    h = (b - a).length / 2
    with K.at(M):
        slab(K, [(-.235, .115), (-.275, .05), (-.265, -.09), (-.17, -.31), (.02, -.36), (.22, -.28), (.37, -.14), (.40, .02), (.34, .115)], -.285, .285, "metal", .022)
        slab(K, [(-.245, .125), (-.292, .055), (-.285, .005), (-.10, -.02), (.25, -.02), (.415, .0), (.418, .045), (.35, .135)], -.315, .315, "panel", .014)
        for s in (-1, 1):
            with side(K, s):
                with K.at(T(h, 0, 0), ry(-90)):                 # local z runs inwards from the hip: ball, neck, flange on the block
                    K.ball((0, 0, 0), .148, "metal", 12, 6)
                    K.revolve([(.100, .09), (.100, .20), (.150, .208), (.150, .245), (.118, .25), (.118, .36)], "metal", 11)
                    for q in radial(6, 30):
                        with K.at(q):
                            K.tube([(.118, 0, .24), (.145, 0, .345)], .020, "barrel", 5, 1)
                slab(K, [(-.16, -.20), (-.20, .03), (.24, .03), (.20, -.20)], .27, .315, "panel", 0)
        with K.at(aim((0, .395, -.085), (0, .395 + .40, -.085 - .22))):     # rear plate with its lattice
            K.prism([(-.215, .085), (.215, .085), (.130, -.155), (-.130, -.155)], -.05, .030, "metal", .012)
            with K.at(T(0, -.030, .030)):
                slats(K, .15, .125, 3)
            bolts(K, [(s * .165, .045, .030) for s in (-1, 1)] + [(s * .115, -.11, .030) for s in (-1, 1)], .018, "trim")
    # waist ball, centred where the body turns
    with K.at(Matrix.Translation(WAIST)):
        r, rows = .372, []
        for e in range(-64, 1, 13):                             # ribbed skin
            rows += [(r * cos(radians(e)), r * sin(radians(e))), (r * cos(radians(e + 6)) * .965, r * sin(radians(e + 7)) * .965)]
        K.revolve(rows, "rubber", 16)
        K.revolve([(.27, -.44), (.27, -.385), (.235, -.355), (.215, -.325), (.18, -.30)], "metal", 16)
        for M in radial(8):
            with K.at(M):
                K.box((.245, 0, -.365), (.04, .035, .04), "metal", 0)


def cloth(K):
    """Banner hanging from a gold bar: black cloth, torn hide, red star."""
    c = V3(.005, -.300, 1.10)
    with K.at(Matrix.Translation(c)):
        K.sweep([(-.300, -.005, -.005), (.300, -.005, -.005)], [(-.030, -.030), (.030, -.030), (.030, .030), (-.030, .030)], "trim")
        for s in (-1, 1):
            K.box((s * .305, -.005, -.005), (.030, .085, .085), "trim", 0, rot=rx(45))
        K.loft([[(x, y + .010 * sin(x * 16 + z * 5) * min(1, -z * 3), z) for x, y in [(-.275 + .55 * i / 6, -.012) for i in range(7)] + [(.275 - .55 * i / 6, .012) for i in range(7)]]
                for z in (0, -.25, -.53, -.80, -.865)], ["panel", "panel", "panel", "trim"])
        torn = [(-.245, -.045), (-.17, -.030), (0, -.050), (.17, -.030), (.245, -.045), (.205, -.15), (.235, -.27), (.165, -.36), (.185, -.52), (.120, -.47), (.085, -.66), (.045, -.55), (-.005, -.72), (-.045, -.57), (-.085, -.62),
                (-.115, -.46), (-.180, -.55), (-.165, -.37), (-.240, -.29), (-.205, -.16)]
        with K.at(T(0, -.026, 0), FZ):
            K.prism(torn, -.004, .010, "parch", 0)
            with K.at(T(0, -.285, .008)):
                for k in range(8):
                    with K.at(rz(45 * k + 90), T(.030, 0, k * .0005)):
                        C.arrow3(K, .165 if k % 2 == 0 else .135, .075, h=.012, ridge=.008, neck=.62, stem=.34, mat="paint")
                K.revolve([(.062, 0), (.062, .014), (.046, .014), (.046, 0)], "paint", 12, caps=False)
            bolts(K, [(-.17, -.055, .010), (.17, -.055, .010)], .018, "emblem")


DRUM = V3(.935, .035, .345).normalized()                        # axis of the hip drum, outwards and up
HINGE = V3(.95, .01, .31).normalized()                          # axis of the knee


def thigh(K):
    with K.at(aim(HIP, HIP + DRUM)):                            # local z = outwards, y = up
        K.revolve([(.160, .00, "dark"), (.172, -.090, "dark"), (.215, -.140), (.246, -.125), (.246, -.060), (.226, -.045), (.226, .135), (.250, .152), (.250, .215)], "metal", 16)
        for M in radial(8, 22.5):
            with K.at(M):
                K.box((.247, 0, .178), (.026, .045, .038), "metal", 0)
        # star plate
        K.revolve([(.195, .21), (.208, .225), (.208, .252), (.190, .268), (.150, .268), (.140, .254, "panel"), (.085, .254, "panel"), (.070, .295), (.003, .375)], "metal", 10)
        for a in (-8, 41, 90, 139, 188):
            d = V3(cos(radians(a)), sin(radians(a)), 0)
            barb(K, d * .175 + V3(0, 0, .240), d * .425 + V3(0, 0, .262), .105, .060, "metal", stem=.42, neck=.46, up=(0, 0, 1))
        bolts(K, [(.170 * cos(radians(a)), .170 * sin(radians(a)), .268) for a in range(16, 360, 49)], .015, "trim")
        for a in (62, 118, 200):                                # studs on the drum
            with K.at(rz(a), T(.222, 0, .058), ry(90)):
                K.prism(rect(.115, .115), -.02, .022, "metal", 0)
                K.revolve([(.036, .020), (.003, .085)], "metal", 7)
    # strut down to the knee
    d = (KNEE - HIP)
    L = d.length
    X = HINGE
    Z = d.normalized(); Yy = Z.cross(X).normalized(); Xx = Yy.cross(Z)
    M = Matrix((Xx, Yy, Z)).transposed().to_4x4(); M.translation = HIP      # local x = along the knee axis, z = down the strut, y = forwards
    with K.at(M):
        K.loft([[(x * .118, y * .125, .13) for x, y in OCT], [(x * .116, y * .120, .24) for x, y in OCT], [(x * .100, y * .105, L - .07) for x, y in OCT], [(x * .085, y * .09, L + .06) for x, y in OCT]], "metal")
        for s in (-1, 1):
            K.box((s * .108, 0, .285), (.030, .105, .16), "metal", 0)
        for e in (1, -1):
            with K.at(T(0, e * .112, .285), rx(-90 * e), rz(0)):
                slats(K, .105, .115, 3)
    with K.at(aim(KNEE, KNEE + HINGE)):                         # knee drum
        K.revolve([(.095, -.112), (.128, -.108), (.128, -.045), (.116, -.040), (.116, .040), (.128, .045), (.128, .108), (.095, .112)], "metal", 12)


OCT = [(1, .62), (.62, 1), (-.62, 1), (-1, .62), (-1, -.62), (-.62, -1), (.62, -1), (1, -.62)]
SHIN = (ANK - KNEE).normalized()


def leg_frame(o):
    """Shin frame at o: z up the shin, x outwards, y backwards."""
    z = -SHIN
    x = (HINGE - z * HINGE.dot(z)).normalized()
    M = Matrix((x, z.cross(x), z)).transposed().to_4x4(); M.translation = o
    return M


def calf(K):
    L = (KNEE - ANK).length
    with K.at(leg_frame(ANK)):
        # fork round the knee drum
        with K.at(T(0, 0, L), ry(90)):                          # local z along the hinge (shin frame x)
            for s in (-1, 1):
                with K.at(scale(1, 1, s * (1 if s > 0 else .88))):
                    K.revolve([(.150, .124), (.150, .168), (.130, .184), (.088, .184), (.078, .172, "dark"), (.045, .174, "dark"), (.040, .200)], "metal", 12)
                    bolts(K, [(.109 * cos(radians(a)), .109 * sin(radians(a)), .184) for a in range(0, 360, 72)], .014, "trim")
        for s in (-1, 1):
            K.loft([[(s * .146 + x * .024, y * .125, L - .02) for x, y in OCT], [(s * .140 + x * .026, y * .115, L - .15) for x, y in OCT], [(s * .085 + x * .050, y * .095, L - .30) for x, y in OCT]], "metal")
        K.loft([[(x * .135, y * .095, L - .150) for x, y in OCT], [(x * .145, y * .110, L - .22) for x, y in OCT], [(x * .115, y * .105, .20) for x, y in OCT], [(x * .125, y * .125, .12) for x, y in OCT]], "metal")
        # collar and the cup over the ankle ball
        K.revolve([(.104, .045, "dark"), (.118, .035), (.142, .050), (.168, .105), (.172, .124), (.205, .136), (.205, .204), (.180, .222)], "metal", 14)
        for M in radial(8, 22.5):
            with K.at(M):
                K.box((.204, 0, .171), (.026, .062, .046), "metal", 0)
        for a, up_ in ((28, .47), (90, .50), (152, .47)):       # rams behind the shin
            c, s_ = cos(radians(a)), sin(radians(a))
            piston(K, (c * .165, s_ * .165, .225), (c * .125, s_ * .135, up_), .046, .48, n=7)
            K.box((c * .120, s_ * .130, up_ + .005), (.085, .085, .06), "metal", 0)
    greave(K)


def greave_frame():
    """Axis of the greave: a little more upright than the shin. z up, -y forwards, x outwards."""
    b, t = V3(.918, .020, .20), V3(.832, -.125, .74)
    z = (t - b).normalized()
    x = (V3(1, 0, 0) - z * z.x).normalized()
    M = Matrix((x, z.cross(x), z)).transposed().to_4x4(); M.translation = b
    return M


def greave(K):
    H = .56

    def f(u, v):                                                # u = angle from the front (degrees, + outwards), v = height
        t = v / H
        r = .302 - .052 * t + .016 * sin(pi * min(max(t, 0), 1))
        a = radians(u)
        k = 1 - .040 * (1 - abs(cos(radians(u * 2.0))))         # slightly faceted front
        return V3(r * sin(a) * (.90 if u > 0 else .99), -r * cos(a) * k, v)   # a little flatter outside: the claw hangs there

    def hi(u):
        q = abs(u)
        return H + (.030 * max(0, 1 - q / 26) if q < 26 else -.090 * max(0, 1 - abs(q - 47) / 21) if q < 68 else .015)

    def lo(u):
        q = abs(u)
        return .030 + .035 * max(0, (q - 40) / 65)
    us = [-106, -87, -68, -47, -26, -13, 0, 13, 26, 47, 68, 87, 106]
    with K.at(greave_frame()):
        curved(K, f, us, lo, hi, .038, "armour", 2, "trim", .026, .022)
        for u, top, L in ((0, H - .005, .265), (-76, H - .03, .225), (76, H - .03, .225)):     # hanging arrows
            with K.at(on_surface(f, u, top - .02), rz(-90)):
                C.arrow3(K, L, .125, h=.020, ridge=.018, neck=.56, stem=.40, mat="trim")
        for u in (-98, 98, -13, 13):
            q = on_surface(f, u, lo(u) + .030)
            with K.at(q):
                bolts(K, [(0, 0, .020)], .015, "emblem")
        for s in (-1, 1):                                       # brackets to the shin
            K.box((s * .175, -.085, .30), (.13, .07, .10), "metal", 0)
            K.box((s * .205, .020, .13), (.10, .07, .07), "metal", 0)
        K.box((0, -.165, .33), (.10, .13, .12), "metal", 0)


def foot(K):
    c = V3(.900, .085, 0)
    with K.at(Matrix.Translation(ANK)):
        K.ball((0, 0, 0), .100, "metal", 10, 6)
    with K.at(Matrix.Translation(c)):
        K.revolve([(.235, .022), (.262, .030), (.262, .072), (.245, .088), (.165, .098), (.150, .112), (.126, .112), (.110, .098, "dark")], "metal", 14)
        for a in (0, 45, 135, 180):
            with K.at(rz(a), T(.262, 0, .050)):
                K.box((0, 0, 0), (.035, .105, .060), "metal", 0)
                bolts(K, [(.018, s * .030, .0) for s in (-1, 1)], .013, "trim", (1, 0, 0))
        for a in (22, 68, 112, 158):
            with K.at(rz(a), T(.205, 0, .092)):
                K.box((0, 0, 0), (.070, .045, .020), "metal", 0)


def toe(K, w0, w1, L, h=.165):
    """One armoured toe in its own frame: root at y 0, tip along +y, floor at z 0."""
    sec = lambda y, w, z, k=.72: [(x, y, q) for x, q in ((-w / 2, .0), (w / 2, .0), (w / 2, z * .32), (w / 2 * k, z * .90), (0, z), (-w / 2 * k, z * .90), (-w / 2, z * .32))]
    K.loft([sec(0, w0, h * .96), sec(.05, w0 * 1.04, h), sec(L * .45, w1, h * .93), sec(L * .78, w1 * .90, h * .62), sec(L * .93, w1 * .74, h * .36)], "armour")
    K.loft([sec(-.004, w0 + .030, h + .010), sec(.050, w0 * 1.04 + .030, h + .016), sec(.056, w0 * 1.04 + .012, h + .006)], "trim")
    for s in (-1, 1):                                           # gold sole line
        K.sweep([(s * (w0 * .52 + .004), .05, .026), (s * (w1 * .5 + .004), L * .45, .026), (s * (w1 * .45 + .004), L * .78, .024)], [(-.012, -.022), (.012, -.022), (.012, .018), (-.012, .018)], "trim")
    K.prism([(-.040, .05), (.040, .05), (0, .150)], h * .9, h + .012, "trim", 0)
    K.loft([[(x, y, z) for x, y, z in ((-w1 * .30, L * .86, .0), (w1 * .30, L * .86, .0), (w1 * .26, L * .84, h * .50), (-w1 * .26, L * .84, h * .50))],
            [(x, y, z) for x, y, z in ((-w1 * .12, L, .0), (w1 * .12, L, .0), (w1 * .08, L, .022), (-w1 * .08, L, .022))]], "metal")


def knuckle(K, c, w, r):
    """Half-round hinge on the floor line, about the toe bone's own axis: stays closed however far the foot lifts."""
    with K.at(T(c.x, c.y, 0), ry(90)):                          # local z = x, local -x = up
        P = [(-r * sin(radians(a)), r * cos(radians(a))) for a in range(0, 181, 20)]
        K.prism(P, -w / 2, w / 2, "metal", 0)
        for e in (-1, 1):
            K.prism([(x * 1.07 - .0, y * 1.07) for x, y in P], e * w * .30 - .022, e * w * .30 + .022, "metal", 0)


def toes_front(K):
    knuckle(K, TOE, .44, .128)
    c = V3(.905, .075, 0)
    for a, r, w0, w1, L in ((180, .245, .24, .29, .365), (180 - 54, .255, .235, .29, .345), (180 + 54, .255, .235, .29, .345)):
        with K.at(Matrix.Translation(c), rz(a), T(0, r, 0)):
            toe(K, w0, w1, L)


def toe_rear(K):
    knuckle(K, HEEL, .20, .112)
    with K.at(T(.905, .075 + .245, 0)):
        toe(K, .22, .245, .345)


# ---- left arm ---------------------------------------------------------------------------------------------------------
def shoulder(K):
    """Armoured hood that turns on the hull's turntable: hipped roof, gold band with arrows, motor behind, open below for the arm."""
    def lvl(x0, x1, y0, y1, z, c=.022):
        return [(x0, y0, z), (x1 - c, y0, z), (x1, y0 + c, z), (x1, y1 - c, z), (x1 - c, y1, z), (x0, y1, z)]
    K.loft([lvl(.895, 1.300, -.215, .690, 2.040), lvl(.895, 1.322, -.235, .705, 2.050), lvl(.895, 1.322, -.235, .705, 2.140), lvl(.895, 1.305, -.220, .700, 2.150),
            lvl(.895, 1.135, .115, .700, 2.480), lvl(.895, 1.110, .135, .690, 2.500)], "armour")
    K.loft([lvl(.890, 1.340, -.252, .716, 2.040), lvl(.890, 1.352, -.262, .722, 2.052), lvl(.890, 1.352, -.262, .722, 2.140), lvl(.890, 1.338, -.250, .716, 2.156)], "trim")
    bolts(K, [(1.353, y, 2.096) for y in (-.20, .0, .20, .40, .62)], .016, "emblem", (1, 0, 0))
    M, a, b, L = quad((1.305, -.215, 2.150), (1.305, .700, 2.150), (1.130, .115, 2.480), (1.130, .700, 2.480))
    with K.at(M):
        for y in (-.080, .060, .200, .340, .480, .620):
            up_arrow(K, y - .2425, -.008, .215, .105, 0, 90, "trim", .014)
    M, a, b, L = quad((.895, -.222, 2.150), (1.300, -.222, 2.150), (.895, .118, 2.480), (1.130, .118, 2.480))
    with K.at(M):
        for x in (-.110, .035):
            up_arrow(K, x, -.008, .205, .105, 0, 90, "trim", .014)
    K.sweep([(.905, .135, 2.500), (1.112, .135, 2.500), (1.112, .695, 2.500)], [(-.016, -.014), (.016, -.014), (.016, .008), (.006, .016), (-.006, .016), (-.016, .008)], "trim")
    # chin of the hood
    slab(K, [(-.255, 2.055), (-.255, 1.880), (-.225, 1.850), (-.030, 1.850), (-.010, 1.875), (-.010, 2.055)], .892, 1.345, "trim", .012)
    with K.at(T(1.118, -.255, 1.955), FZ):
        K.prism(rect(.36, .125), -.01, .008, "panel", 0)
        bolts(K, [(x, y, .008) for x in (-.155, .155) for y in (-.040, .040)], .012, "emblem")
    mini_skull(K, (1.118, -.262, 1.955), .115, (0, -1, 0), (0, 0, 1))
    # inner wall with the socket of the arm
    slab(K, [(-.02, 2.05), (-.02, 1.70), (.05, 1.63), (.66, 1.63), (.70, 1.70), (.70, 2.05)], .893, 1.040, "panel", .014)
    with K.at(T(0, BIC.y, BIC.z), ry(90)):
        K.revolve([(.205, 1.02), (.205, 1.075), (.190, 1.090), (.190, 1.125), (.160, 1.180), (.150, 1.165, "dark"), (.10, 1.10, "dark")], "metal", 14)
        bolts(K, [(.197 * cos(radians(a)), .197 * sin(radians(a)), 1.080) for a in range(20, 380, 45)], .012, "trim", (0, 0, 1))
    # motor behind the arm
    K.box((1.115, .600, 1.875), (.31, .215, .36), "metal", .016)
    with K.at(T(1.270, .600, 1.900), ry(90), rz(90)):
        slats(K, .120, .190, 4)
    slab(K, [(.66, 2.08), (.66, 1.56), (.80, 1.54), (.905, 1.60), (.905, 2.04), (.86, 2.08)], .965, 1.255, "metal", .016)
    with K.at(T(1.255, .785, 1.82), ry(90)):
        K.revolve([(.092, -.01), (.092, .022), (.074, .030), (.060, .014, "dark"), (.004, .018, "dark")], "metal", 10)
    K.box((1.110, .925, 1.975), (.185, .06, .165), "metal", 0)
    for z in (1.655, 1.715, 1.775):
        K.box((1.110, .912, z), (.20, .030, .030), "metal", 0)
    K.box((1.005, .760, 2.240), (.11, .13, .165), "metal", 0)
    K.cyl((1.005, .825, 2.24), (1.005, .848, 2.24), .040, "dark", n=8, bevel=.004)


def flap(K):
    """Hinged plate over the shoulder ball; lifts when the arm goes out."""
    a, b = V3(1.328, FLAP.y + .018, 2.012), V3(1.462, FLAP.y + .018, 1.722)
    K.cyl((FLAP.x, .065, 2.014), (FLAP.x, .515, 2.014), .024, "metal", n=10, bevel=.004)
    with K.at(quad((b.x, b.y - .215, b.z), (b.x, b.y + .215, b.z), (a.x, a.y - .215, a.z), (a.x, a.y + .215, a.z))[0]):
        P = [(-.215, .03), (-.185, 0), (.185, 0), (.215, .03), (.215, .320), (-.215, .320)]
        K.prism(P, -.026, 0, "armour", .006)
        edge_trim(K, P, 0, .022, .016, .012, "trim")
        face_bolts(K, [(x, y) for x in (-.16, .16) for y in (.055, .270)], .014, "metal", 0)
        for x in (-.12, .12):
            K.box((x, .312, .006), (.055, .075, .020), "metal", 0)
        with K.at(T(0, .160, 0)):
            star_relief(K, .105, "metal", .010, .36)


def bicep(K):
    K.ball(BIC, .134, "metal", 12, 7)
    x = ELB.x
    K.loft([[(BIC.x + a * .075, BIC.y + b * .085, BIC.z - .10) for a, b in OCT], [(x + a * .085, ELB.y + b * .085, ELB.z + .215) for a, b in OCT], [(x + a * .128, ELB.y + b * .085, ELB.z + .195) for a, b in OCT],
            [(x + a * .128, ELB.y + b * .085, ELB.z + .168) for a, b in OCT]], "metal")
    for s in (-1, 1):                                           # fork round the elbow drum
        with K.at(T(x, ELB.y, ELB.z), ry(90)):
            a, b = sorted((s * .088, s * .126))
            K.prism([(-.19, -.078), (-.19, .078)] + [(.118 * cos(radians(q)), .118 * sin(radians(q))) for q in range(120, -121, -30)], a, b, "metal", 0)
        if s < 0:
            continue
        with K.at(T(x + s * .126, ELB.y, ELB.z), ry(90 * s)):
            K.revolve([(.088, -.01), (.088, .006), (.074, .018), (.050, .018), (.040, .034), (.004, .044)], "metal", 10)
            bolts(K, [(.076 * cos(radians(q)), .076 * sin(radians(q)), .012) for q in range(0, 360, 60)], .010, "trim")


U = (WRI - ELB).normalized()                                    # the way the ram slides
REACH = (WRI - ELB).length


def arm_frame(o=None):
    """z along the arm towards the claw, x outwards, y = across (up and forwards)."""
    x = V3(1, 0, 0)
    M = Matrix((x, U.cross(x), U)).transposed().to_4x4(); M.translation = o or ELB
    return M


def forearm(K):
    """Elbow drum and the ram: the sleeve of the claw runs out 40 cm on it."""
    with K.at(T(ELB.x, ELB.y, ELB.z), ry(90)):
        K.revolve([(.110, -.082), (.148, -.076), (.148, -.030), (.134, -.024), (.134, .024), (.148, .030), (.148, .076), (.110, .082)], "metal", 16)
    with K.at(arm_frame()):
        K.revolve([(.110, .07), (.110, .135), (.098, .150), (.098, .168), (.062, .170), (.062, .720, "barrel"), (.050, .735, "barrel")], "metal", 12)
        for y in (-1, 1):
            K.cyl((0, y * .083, .10), (0, y * .083, .700), .018, "barrel", n=6, bevel=0)


def wrist(K):
    """Sleeve on the ram, clamp, and the chain claw: a broad armoured paddle with fangs running round its edge."""
    with K.at(arm_frame()):
        K.revolve([(.108, .185, "dark"), (.122, .180), (.134, .190), (.134, .235), (.122, .245), (.122, .300), (.131, .306), (.131, .336), (.122, .342), (.122, .44), (.132, .45), (.132, .66), (.115, .69)], "metal", 12)
        K.box((0, .010, .535), (.215, .285, .200), "metal", .018)                   # clamp that holds the paddle
        for s in (-1, 1):
            for z in (.490, .535, .580):
                K.box((s * .110, .010, z), (.012, .20, .022), "dark", 0)
            bolts(K, [(s * .109, y, z) for y in (-.105, .125) for z in (.460, .610)], .014, "trim", (s, 0, 0))
    claw(K)


CLAW = [(-1.030, .875), (-.960, .930), (-.905, .900), (-.370, 1.215), (-.010, 1.150), (.100, .905), (-.110, .635), (-.170, .735), (-.415, .610), (-.905, .685)]
TRACK_LINE = [(-.120, 1.290), (-.420, 1.235), (-.985, .935), (-1.070, .845), (-1.062, .720), (-.960, .630), (-.430, .545), (-.290, .575), (-.090, .655)]


def claw(K):
    x = 1.318
    slab(K, CLAW, x - .060, x + .060, "armour", .010)
    for s in (-1, 1):
        with K.at(T(x, 0, 0), scale(s, 1, 1)):
            border(K, CLAW, .060, .026, .020)
            bolts(K, [(.062, y, z) for y, z in ((-.935, .745), (-.415, .680), (.035, .890), (-.885, .860))], .024, "emblem", (1, 0, 0))
            with K.at(T(.060, -.010, 1.050), SIDE, rz(206)):     # the long arrow along the blade
                C.arrow3(K, .550, .175, h=.020, ridge=.020, neck=.56, stem=.42, mat="trim")
            for y, z in ((-.560, 1.085), (-.765, .965)):        # wedges under the upper edge
                slab(K, [(y - .050, z - .045), (y + .050, z + .015), (y + .012, z - .078)], .054, .074, "trim", 0)
            slab(K, [(-.285, .745), (-.250, .690), (-.700, .742), (-.700, .775)], .054, .070, "panel", 0)
    # guide bar and chain
    P = [Vector(p) for p in TRACK_LINE]
    ins = [Vector((y + (-.35 - y) * .07, z + (.90 - z) * .10)) for y, z in P]
    slab(K, [(p.x, p.y) for p in ins] + [(-.02, .90)], x - .030, x + .030, "dark", 0)                          # web between paddle and chain
    K.sweep([(x, p.x, p.y) for p in ins], [(-.040, -.030), (.040, -.030), (.040, .030), (-.040, .030)], "dark", up=(1, 0, 0))
    seg = [(b - a).length for a, b in zip(ins, ins[1:])]
    n = round(sum(seg) / .083)
    for i in range(n):
        t, k = (i + .5) * sum(seg) / n, 0
        while t > seg[k]:
            t -= seg[k]; k += 1
        c, d = ins[k].lerp(ins[k + 1], t / seg[k]), (ins[k + 1] - ins[k]).normalized()
        o = V3(0, -d.y, d.x) * -1                               # outwards (the line runs round the front, top to bottom)
        M = Matrix((V3(1, 0, 0), V3(0, d.x, d.y), o)).transposed().to_4x4(); M.translation = (x, c.x, c.y)
        with K.at(M):
            K.box((0, 0, .034), (.074, .070, .026), "metal", 0)
            K.loft([[(-.026, -.034, .040), (.026, -.034, .040), (.026, .032, .040), (-.026, .032, .040)], [(-.016, .004, .068), (.016, .004, .068), (.016, .038, .066), (-.016, .038, .066)],
                    [(-.003, .046, .090), (.003, .046, .090), (.003, .052, .088), (-.003, .052, .088)]], "barrel", caps=(False, True))
    K.cyl((x - .060, -.975, .800), (x + .060, -.975, .800), .075, "metal", n=10, bevel=0)                  # sprocket at the nose


# ---- right arm --------------------------------------------------------------------------------------------------------
GX = -1.118                                                     # the barrels' plane


def gun(K):
    f = [(-.895, 1.545), (-1.345, 1.545), (-1.345, 2.25), (-1.130, 2.575), (-.895, 2.575)]
    g = [(-.895, 1.545), (-1.345, 1.545), (-1.345, 2.21), (-1.300, 2.285), (-.895, 2.285)]
    sh = lambda P, k: [(-1.12 + (x + 1.12) * k, 2.0 + (z - 2.0) * k) for x, z in P]
    at = lambda P, y: [(x, y, z) for x, z in P]
    K.loft([at(sh(g, .965), -.372), at(g, -.355), at([(x, z) for x, z in f], -.065), at(f, .695), at(sh(f, .97), .712)], "armour")
    # front frame of the receiver
    with K.at(T(0, -.368, 0), FZ):
        P = [(-1.325, 1.56), (-.915, 1.56), (-.915, 2.245), (-1.325, 2.245)]
        edge_trim(K, P, 0, .014, .020, .018)
    # outer face
    with K.at(scale(-1, 1, 1)):
        edge = [(-.345, 1.56), (-.345, 2.205), (-.09, 2.235), (.68, 2.235), (.68, 1.56)]
        border(K, edge, 1.345, .030, .024)
        for y, z, q in ((-.315, 2.02, 0), (-.315, 1.80, 0)):    # teeth on the front border
            slab(K, [(y, z - .062), (y, z + .062), (y + .105, z)], 1.338, 1.362, "trim", 0)
        slab(K, [(-.17, 1.70), (-.19, 2.06), (-.02, 2.06), (.02, 1.70)], 1.338, 1.368, "trim", 0)
        mini_skull(K, (1.366, -.090, 1.885), .145, (1, 0, 0), (0, 0, 1))
        M, a, b, L = quad((1.345, -.065, 2.250), (1.345, .695, 2.250), (1.130, -.065, 2.575), (1.130, .695, 2.575))
        with K.at(M):
            Q = [(-.375, .01), (.375, .01), (.375, L - .01), (-.375, L - .01)]
            edge_trim(K, Q, 0, .022, .018, .014)
            for x in (-.29, -.175):
                up_arrow(K, x, .03, .215, .105, 0, 90, "trim", .012)
        with K.at(T(1.015, .315, 2.575)):                       # lid on top
            K.prism(rect(.19, .70), -.01, .016, "panel", .008)
            edge_trim(K, rect(.19, .70), .016, .018, .014, .010)
            for y in (-.24, -.08, .08, .24):
                up_arrow(K, -.065, y, .125, .080, .016, 0, "trim", .010)
    # lens on the slope
    with K.at(aim((-1.072, -.215, 2.395), (-1.072, -1.0, 2.43))):
        K.revolve([(.080, -.09), (.080, .100), (.068, .114), (.054, .114), (.050, .085, "dark")], "metal", 12)
        K.ball((0, 0, .086), (.050, .050, .026), "redeye", 10, 4, half=True)
    # lower works
    K.box((-1.115, .345, 1.440), (.265, .36, .30), "metal", .016)
    K.box((-1.115, .345, 1.290), (.225, .28, .035), "metal", 0)
    K.box((-1.115, .020, 1.510), (.245, .32, .14), "metal", .014)
    with K.at(T(-1.250, .345, 1.440), ry(-90), rz(-90)):
        slats(K, .22, .15, 4)


def ammo(K):
    """Two drums with a band of shells between steel rims, strapped to the outside."""
    for z in (1.735, 2.360):
        with K.at(T(-1.385, .145, z), rx(-90)):                 # local z runs backwards, local y = down
            K.revolve([(.170, .010, "panel"), (.235, .0, "panel"), (.268, .004, "trim"), (.268, .030, "trim"), (.256, .034), (.256, .128), (.212, .130), (.212, .380, "dark"), (.256, .382), (.256, .476), (.268, .480, "trim"), (.268, .506, "trim"), (.235, .510, "trim"), (.170, .500, "panel")], "worn", 14)
            for a in range(84, 290, 21):
                with K.at(rz(a), T(.218, 0, 0)):
                    K.revolve([(.028, .125), (.028, .285), (.010, .385)], "emblem", 5, caps=False)
            for k, e in enumerate((-.004, .514)):               # hub and strap
                with K.at(T(0, 0, e), rx(180 if k == 0 else 0)):
                    K.revolve([(.095, -.02), (.095, .014), (.060, .022), (.045, .008)], "trim", 10)
                    if k == 0:
                        bolts(K, [(.155 * cos(radians(a)), .155 * sin(radians(a)), -.004) for a in range(0, 360, 72)], .014, "trim")
        up_ = 1 if z > 2 else -1
        for y in (.128, .662):                                  # arms to the receiver
            K.box((-1.285, y, z - .075), (.24, .030, .085), "trim", 0, rot=ry(38))


def barrels(K):
    for z in (1.715, 2.065):
        with K.at(T(GX, 0, z), rx(90)):                         # local z = forwards
            K.revolve([(.150, .34), (.155, .440), (.108, .460), (.100, .645, "barrel"), (.100, 1.60, "barrel"), (.120, 1.610), (.120, 1.66)], "metal", 14)
            for M in radial(6, 30):
                with K.at(M):
                    K.box((.101, 0, .945), (.012, .026, .40), "metal", 0)
            maw(K)
    for y0, y1 in ((-.605, -.525), (-1.325, -1.235)):           # clamps round both
        with K.at(rx(90)):
            P = rounded([(GX - .165, 1.555), (GX + .165, 1.555), (GX + .165, 2.225), (GX - .165, 2.225)], .11, 2)
            K.prism([tuple(p) for p in P], -y1, -y0, "panel", .012)
        bolts(K, [(GX - .168, (y0 + y1) / 2, z) for z in (1.72, 1.89, 2.06)], .017, "trim", (-1, 0, 0))
    # bayonet rail below
    with K.at(SIDE):
        K.prism([(-.08, 1.555), (-.35, 1.450), (-1.245, 1.450), (-1.335, 1.500), (-1.335, 1.555)], GX - .085, GX + .085, "armour", .012)
    for s in (-1, 1):
        with K.at(T(GX, 0, 0), scale(s, 1, 1)):
            K.sweep([(.086, -.36, 1.463), (.086, -1.24, 1.463), (.086, -1.325, 1.508)], [(-.014, -.010), (.014, -.010), (.014, .012), (-.014, .012)], "trim", up=(1, 0, 0))
            for i in range(7):
                y = -.42 - i * .125
                slab(K, [(y - .034, 1.47), (y + .034, 1.47), (y, 1.535)], .080, .098, "trim", 0)


def maw(K):
    """Daemon mouth on a muzzle, local z = forwards, y = up."""
    K.revolve([(.118, 1.630), (.146, 1.650), (.138, 1.720), (.132, 1.810), (.118, 1.862), (.078, 1.865), (.070, 1.70, "dark")], "trim", 12)
    for s in (1, -1):                                           # upper and lower jaw
        q = 1 if s > 0 else .82
        K.loft([[(x * .105, s * (.060 + y * .055), 1.78) for x, y in OCT], [(x * .098, s * (.085 + y * .048), 1.88) for x, y in OCT], [(x * .070 * q, s * (.108 + y * .036), 1.99) for x, y in OCT],
                [(x * .046 * q, s * (.112 + y * .028), 2.09) for x, y in OCT], [(x * .026 * q, s * (.088 + y * .020), 2.165) for x, y in OCT], [(x * .006, s * (.050 + y * .006), 2.225) for x, y in OCT]], "trim")
        for x in (-1, 1):
            K.spike((x * .066, s * .070, 1.93), (x * .050, s * .010, 2.000), .017, "bone", n=4, steps=1)
            K.spike((x * .046, s * .085, 2.03), (x * .034, s * .030, 2.085), .014, "bone", n=4, steps=1)
    for x in (-1, 1):
        K.ball((x * .083, .098, 1.865), (.026, .022, .030), "redeye", 6, 3)
        K.spike((x * .095, .115, 1.82), (x * .135, .185, 1.68), .030, "trim", (x * .02, .01, 0), n=6, steps=3)
        K.loft([[(x * (.128 + a * .016), b * .040, 1.74) for a, b in OCT], [(x * (.112 + a * .012), b * .024, 1.90) for a, b in OCT], [(x * (.085 + a * .004), b * .006, 1.985) for a, b in OCT]], "trim")


def plasma(K):
    """Plasma cannon in front of the same receiver: closed housing, glowing coil on top, ribbed cowl with two mouths, hoses back to the hull."""
    cx, oct_ = -1.155, lambda hx, z0, z1, c: [(cx + x, z) for x, z in ((-hx + c, z0), (hx - c, z0), (hx, z0 + c), (hx, z1 - c), (hx - c, z1), (-hx + c, z1), (-hx, z1 - c), (-hx, z0 + c))]
    with K.at(FZ):                                              # local x, y = world x, z; local z = forwards
        K.prism(oct_(.192, 1.50, 2.03, .035), .33, 1.03, "armour", .014)
        K.prism(oct_(.150, 1.455, 1.53, .020), .36, .98, "metal", .010)
        lay = lambda hx, z0, z1, c, y: [(x, z, y) for x, z in oct_(hx, z0, z1, c)]
        K.loft([lay(.205, 1.53, 2.24, .070, .955), lay(.222, 1.505, 2.265, .080, .975), lay(.222, 1.505, 2.265, .080, 1.045), lay(.208, 1.525, 2.245, .075, 1.060),
                lay(.212, 1.520, 2.235, .078, 1.30), lay(.205, 1.530, 2.215, .080, 1.395), lay(.168, 1.580, 2.140, .070, 1.515), lay(.155, 1.595, 2.120, .065, 1.515)],
               ["trim", "trim", "trim", "metal", "metal", "metal", "metal"])
        for z, r in ((1.960, .118), (1.690, .080)):             # mouths
            with K.at(T(cx, z, 1.50)):
                K.revolve([(r * 1.16, -.05), (r * 1.20, .030), (r * 1.02, .052), (r * .80, .052), (r * .70, .018, "dark"), (r * .62, -.03, "dark")], "trim" if r > .1 else "metal", 12 if r > .1 else 8)
                K.ball((0, 0, .004), (r * .66, r * .66, .030), "redeye", 8, 3, half=True)
    for i in range(6):                                          # slits round the cowl
        y = -1.115 - i * .046
        K.box((cx - .206, y, 1.885), (.018, .020, .44 - i * .020), "dark", 0)
        K.box((cx, y, 2.236), (.250, .020, .018), "dark", 0)
        K.box((cx + .206, y, 1.885), (.018, .020, .44 - i * .020), "dark", 0)
    with K.at(T(cx, 0, 2.035), rx(90)):                         # coil
        K.revolve([(.150, .375)] + [q for i in range(8) for q in ((.158, .385 + i * .070), (.196, .398 + i * .070), (.196, .430 + i * .070), (.158, .443 + i * .070))] + [(.150, .950)], "redlens", 14, caps=False)
        K.revolve([(.215, .330), (.215, .372), (.200, .384), (.150, .384)], "metal", 14)
        for a in (40, 140):                                     # straps over the coil
            with K.at(rz(a), T(.205, 0, 0)):
                K.box((0, 0, .665), (.020, .040, .600), "metal", 0)
    with K.at(scale(-1, 1, 1)):                                 # outer side of the housing
        x = -cx + .192
        border(K, [(-1.000, 1.545), (-1.000, 1.985), (-.375, 1.985), (-.375, 1.545)], x, .016, .016)
        bolts(K, [(x + .004, -.50 - i * .125, 1.765) for i in range(4)], .030, "metal", (1, 0, 0))
        for i in range(3):
            slab(K, [(-.50 - i * .125 - .035, 1.60), (-.50 - i * .125 + .035, 1.60), (-.50 - i * .125, 1.69)], x - .006, x + .014, "trim", 0)
        with K.at(T(1.348, .330, 1.900), rz(90), rx(90)):       # the star of the old gun on the receiver
            star_relief(K, .300, "trim", .018, .34)
    for dx, z in ((-.060, 1.47), (.070, 1.50)):                 # hoses back to the receiver
        C.hose(K, [(cx + dx, -.62, z), (cx + dx, -.52, 1.330 + .06 * (dx > 0)), (cx + dx, -.20, 1.235), (cx + dx, .12, 1.225), (cx + dx, .30, 1.34)], .046, "metal", 1.22, 2.7, 6)


def rear_pack(K):
    """What shows of the right shoulder behind the gun: turns about the same axle as the left hood."""
    slab(K, [(.50, 2.05), (.50, 1.60), (.80, 1.545), (.945, 1.60), (.945, 2.04), (.90, 2.085), (.60, 2.085)], -1.255, -.965, "metal", .016)
    K.box((-1.11, .962, 1.975), (.185, .06, .165), "metal", 0)
    for z in (1.655, 1.715, 1.775):
        K.box((-1.11, .950, z), (.20, .030, .030), "metal", 0)
    K.box((-.995, .805, 2.240), (.11, .14, .165), "metal", 0)
    K.cyl((-.995, .872, 2.24), (-.995, .895, 2.24), .040, "dark", n=8, bevel=.004)
    for s in (-1,):
        with K.at(T(-1.11 + s * .145, .80, 1.80), ry(90 * s)):
            K.revolve([(.092, -.01), (.092, .022), (.074, .030), (.060, .014, "dark"), (.004, .016, "dark")], "metal", 12)


with K.on(SPINE):
    hull(K); pauldrons(K); window(K); engine(K); wheel(K)
    for x in (-.465, -.205, .205, .465):
        stack(K, x)
with K.on(PELVIS):
    pelvis(K)
with K.on("bip01 pelvis"):
    cloth(K)
for l, r, part in (("bip01 l thigh", "bip01 r thigh", thigh), ("bip01 l calf", "bip01 r calf", calf), ("bip01 l foot", "bip01 r foot", foot), ("bip01 l toe2", "bip01 r toe1", toes_front), ("bip01 l toe0", "bip01 r toe3", toe_rear)):
    for bone, M in legs(l, r):
        with K.on(bone), K.at(M):
            part(K)
for b, part in (("shoulder_l", shoulder), ("l_panel", flap), ("bicep_l", bicep), ("forearm_l", forearm), ("wrist_l", wrist), ("shoulder_r", rear_pack)):
    with K.on(ARM + b):
        part(K)
if PLASMA:
    with K.on("weapon_plasma_cannon"):
        gun(K); plasma(K)
else:
    with K.on("weapon_autocannon"):
        gun(K); ammo(K); barrels(K)
K.bm.faces.ensure_lookup_table()
tally_ = {}
for f in K.bm.faces:
    b = K.bones[f.verts[0][K.lay]]
    tally_[b] = tally_.get(b, 0) + len(f.verts) - 2
print("NEW per bone:", tally_)
C.show_tally(K, count)
K.finish(tris=(8000, 34000))
