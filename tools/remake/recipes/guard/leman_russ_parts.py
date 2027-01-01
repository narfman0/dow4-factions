"""Imperial ornament and colours of the Leman Russ family in the miniature look: eagle with single feathers, engraved plate, skull, seal, tarpaulin,
spare links, tow cable. Everything relief-like lies on the local xy plane and grows along +z."""
from common_guard_vehicles import *
from common_guard_vehicles import shade, blotches

GREEN, TAN = (49, 56, 29), (116, 103, 73)


def materials(K, green_on_tan=(), tan_on_green=()):
    """Own copy of the shared table: deeper olive, duller tan, real red and off-white, brass, bone, parchment, wax."""
    g = dict(rough=.60, bump=.30, scale=.9, wear=1.7, dirt=.9)
    t = dict(rough=.66, bump=.30, scale=.9, wear=1.5, dirt=.9)
    K.mat("green", GREEN, **g, extra=shade())
    K.mat("camo", GREEN, **g, extra=blotches(tan_on_green, TAN) if tan_on_green else shade())
    K.mat("tan", TAN, **t, extra=shade())
    K.mat("sand", TAN, **t, extra=blotches(green_on_tan, GREEN) if green_on_tan else shade())
    K.mat("olive", (43, 50, 27), rough=.58, bump=.30, scale=.9, wear=1.7, dirt=.9, extra=shade())
    K.mat("deep", (37, 43, 23), rough=.7, scale=1.2, wear=1.2)
    K.mat("gun", (74, 73, 76), rough=.42, metal=.3, scale=3, wear=1.4)
    K.mat("steel", (116, 116, 118), rough=.40, metal=.25, scale=3, wear=1.2)
    K.mat("track", (88, 80, 72), rough=.65, metal=.2, scale=4, dirt=.8, wear=1.3)
    K.mat("pad", (108, 99, 88), rough=.6, metal=.2, scale=5)
    K.mat("black", (22, 21, 19), rough=.85, scale=3, wear=.3)
    K.mat("red", (124, 34, 27), rough=.65, scale=2, wear=1, extra=shade())
    K.mat("white", (146, 145, 128), rough=.65, scale=2, wear=.9, extra=shade())
    K.mat("relief", (56, 64, 34), rough=.6, scale=3, wear=1.6)
    K.mat("lens", (16, 92, 46), rough=.15, glow=.3, dirt=.3, wear=.4)
    K.mat("redlens", (150, 26, 24), rough=.15, glow=.35, dirt=.3, wear=.3)
    K.mat("canvas", (92, 74, 50), rough=.95, scale=3, bump=.6, wear=.3)
    K.mat("soot", (44, 39, 35), rough=.85, scale=3)
    K.mat("brass", (136, 98, 48), rough=.36, metal=.3)
    K.mat("brassdark", (74, 50, 24), rough=.5, metal=.3)
    K.mat("bone", (164, 136, 90), rough=.45)
    K.mat("parch", (160, 142, 108), rough=.75)
    K.mat("wax", (128, 24, 24), rough=.35)
    K.mat("leather", (62, 40, 24), rough=.6)


def feather(K, root, ang, L, w, z, h, mat):
    """One feather: ridged blade from its root, L long, closed, 10 triangles."""
    with K.at(T(root[0], root[1], z), rz(ang)):
        v = [(0, -w * .36, -.012), (L * .72, -w * .5, -.012), (L, 0, -.012), (L * .72, w * .5, -.012), (0, w * .36, -.012), (0, 0, h), (L * .74, 0, h * .9)]
        K.emit(v, [(0, 1, 6, 5), (1, 2, 6), (2, 3, 6), (3, 4, 5, 6), (4, 0, 5), (4, 3, 2, 1, 0)], mat)


def aquila(K, w, sy=1.0, mat="brass"):
    """Two-headed eagle, w wide, wings along x, heads to +y: long feathers, a second row over them, wing arm, scaled breast, tail."""
    with K.at(scale(w, w * sy, w)):
        for M in (Matrix(), MIRROR_X):
            with K.at(M):
                for i in range(8):                              # long feathers, the outermost nearly level
                    t = i / 7
                    feather(K, (.300 - .215 * t, .150 - .085 * t), 6 - 82 * t ** .85, .205 - .035 * t, .046, .001 * (i % 2), .020, mat)
                for i in range(6):                              # second row
                    t = i / 5
                    feather(K, (.285 - .195 * t, .152 - .080 * t), 2 - 74 * t ** .85, .105 - .012 * t, .046, .014, .020, mat)
                K.tube([(.045, .050, .018), (.15, .105, .030), (.255, .158, .028), (.335, .172, .016)], [.030, .030, .025, .010], mat, 6, 5)
                K.tube([(.018, .075, .02), (.045, .135, .034), (.080, .168, .036)], [.036, .027, .024], mat, 6, 4)
                K.ball((.090, .172, .036), (.034, .030, .028), mat, 8, 4)
                K.spike((.108, .174, .036), (.168, .146, .026), .020, mat, (.008, .012, 0), 5, 3)
                feather(K, (.034, -.085), -62, .105, .040, .012, .028, mat)                 # leg
                for a in (-100, -64, -28):
                    feather(K, (.080, -.168), a, .045, .018, .008, .016, mat)
        K.ball((0, -.005, -.006), (.062, .125, .056), mat, 10, 3, half=True)
        for y, n in ((.050, 2), (.005, 3), (-.045, 2)):         # breast scales
            for k in range(n):
                feather(K, ((k - (n - 1) / 2) * .036, y + .03), -90, .058, .040, .038, .016, mat)
        for k in range(-2, 3):
            feather(K, (k * .011, -.095), -90 + k * 17, .135 - abs(k) * .014, .042, .004 - .001 * abs(k), .022, mat)


def plaque(K, w, h, rows, seed=3, mat="brass", bolts=True, crest=0):
    """Engraved plate: raised rim, dark field, lines of raised lettering, a small eagle over them if crest = its width. w along x, h along y."""
    rim = .018
    K.box((0, 0, 0), (w, h, .016), mat, 0)
    K.box((0, 0, .004), (w - 2 * rim, h - 2 * rim, .012), "brassdark", 0)
    for s in (-1, 1):
        K.box((s * (w - rim) / 2, 0, .008), (rim, h, .028), mat, 0)
        K.box((0, s * (h - rim) / 2, .007), (w - 1.6 * rim, rim * .98, .026), mat, 0)
    import random
    R = random.Random(seed)
    top = (h - 3.4 * rim) / 2
    if crest:
        with K.at(T(0, top - crest * .22, .010)):
            aquila(K, crest, 1.0, mat)
        top -= crest * .47
    W, step = w - 5 * rim, (top + (h - 3.4 * rim) / 2) / rows
    for r in range(rows):
        y = top - (r + .5) * step
        full = W * (1 if r % 3 != 2 else .72)
        x = -full / 2
        while x < full / 2 - .02:
            q = min(R.uniform(.022, .060), full / 2 - x)
            K.box((x + q / 2, y, .012), (q, step * .40, .010), mat, 0)
            x += q + .016
    if bolts:
        for a in (-1, 1):
            for b in (-1, 1):
                rivet(K, (a * (w / 2 - rim * .6), b * (h / 2 - rim * .6), .020), .013, mat)


def mini_skull(K, c, s, face=(0, 0, 1), up=(0, 1, 0), mat="bone"):
    with K.at(aim(Vector(c), Vector(c) + Vector(face), up), scale(s)):
        half = [(0, .50), (.20, .47), (.35, .33), (.41, .12), (.38, -.08), (.27, -.17), (.25, -.36), (.17, -.48)]
        P = half + [(-x, y) for x, y in half[:0:-1]]
        loop = lambda k, z, j=1.0: [(x * k, .06 + (y - .06) * (k if y > -.1 else k * j), z) for x, y in P]
        K.loft([loop(1, -.12), loop(1.0, .14), loop(.90, .30), loop(.64, .42, 1.25), loop(.28, .47, 1.9)], mat)
        for x in (-1, 1):
            with K.at(T(x * .165, .02, 0), rz(-x * 12)):
                K.prism(ngon(6, .125, 30, 1.0, .88), .28, .452, "black", 0)
            K.box((x * .27, -.105, .30), (.15, .055, .12), mat, 0, rot=rz(x * 14))
        K.prism([(-.055, -.205), (.055, -.205), (0, -.075)], .30, .490, "black", 0)
        for x in (-.105, -.035, .035, .105):
            K.box((x, -.375, .405), (.018, .13, .10), "black", 0)


def seal(K, c, L=.34, w=.085, face=(1, 0, 0), up=(0, 0, 1)):
    """Wax seal with two strips of parchment and a few lines of writing."""
    with K.at(aim(Vector(c), Vector(c) + Vector(face), up)):
        for dx, a, q in ((-.018, 5, L), (.022, -7, L * .80)):
            with K.at(rz(a), T(dx, 0, 0)):
                wave = lambda t: .014 + .014 * sin(t * 7 + dx * 40)
                K.loft([[(x * w * .5, -q * t, wave(t) + z) for x, z in ((-1, 0), (1, 0), (1, .012), (-1, .012))] for t in (0, .35, .7, 1)], "parch")
        K.revolve([(w * .58, 0), (w * .62, .030), (w * .42, .048), (w * .36, .038), (.004, .040)], "wax", 10)


def tarp(K, a, b, r, mat="canvas", strap="leather", seed=1):
    """Rolled tarpaulin: uneven roll, folded ends, two belts with buckles."""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    with K.at(aim(a, b)):
        prof = [(.02, .030), (.36, .034), (.42, .004), (.62, .004), (.68, .034), (.94, .0), (1.04, .03), (1.06, .15), (.88, .235), (.88, .275), (1.08, .38), (1.03, .50), (1.07, .62), (.88, .725), (.88, .765), (1.06, .85), (1.04, .97), (.94, 1.0), (.68, .966), (.62, .996), (.42, .996), (.36, .966), (.02, .97)]
        loops = []
        for i, (k, t) in enumerate(prof):
            loops.append([((k + .05 * sin(3 * q + i * 1.3) * (k > .8)) * r * cos(2 * pi * q / 11), (k + .05 * sin(2 * q + i) * (k > .8)) * r * .94 * sin(2 * pi * q / 11), t * L) for q in range(11)])
        K.loft(loops, mat)
        for t in (.255, .745):
            K.revolve([(r * .84, t * L - .018), (r * .97, t * L - .016), (r * .97, t * L + .016), (r * .84, t * L + .018)], strap, 11, caps=False)
            K.box((0, r * .96, t * L), (.045, .022, .042), "gun", 0)


def spare_links(K, n, w, pitch=.165):
    """n spare track links side by side along local y, held by a bar with two bolts."""
    for i in range(n):
        y = (i - (n - 1) / 2) * pitch
        K.box((0, y, .025), (w, pitch * .80, .055), "track", 0)
        K.box((0, y, .065), (w * .34, pitch * .58, .045), "pad", 0, taper=.86)
        for q in (-1, 1):
            K.box((q * w * .335, y + pitch * .12 * q, .060), (w * .24, pitch * .38, .035), "track", 0, taper=.85)
    for q in (-1, 1):
        K.box((q * w * .47, 0, .045), (.035, pitch * n + .05, .05), "gun", 0)
        for s in (-1, 1):
            rivet(K, (q * w * .47, s * (pitch * n / 2 - .01), .070), .016, "brass")


def tow_cable(K, pts, r, clamps=(), mat="gun"):
    """Steel rope with an eye at both ends (they lie flat); clamps = shares of the way where a clip holds it down."""
    K.tube(pts, r, mat, 6, (len(pts) - 1) * 3)
    for a, b in ((pts[0], pts[1]), (pts[-1], pts[-2])):
        a, d = Vector(a), (Vector(a) - Vector(b)).normalized()
        K.cyl(a - d * .09, a + d * .005, r * 1.45, "steel", n=6, bevel=0)
        K.ring(a + d * .05, .045, r * .85, "steel", (0, -d.z, abs(d.y)) if abs(d.y) > .1 else (0, 0, 1), 10, 5)
    for t in clamps:
        c = spline(pts, t)
        K.box(c, (r * 5, .035, r * 2.3), "gun", 0)
