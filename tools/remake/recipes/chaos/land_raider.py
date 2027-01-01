"""Chaos Land Raider: slab-sided hull, tracks round the whole height, assault ramp in front, twin lascannon sponsons, twin heavy bolters in the
deck pit, hatch platform, four exhaust stacks. Same place, size and bones as the old model (measured in lr/, all numbers in metres).
Tracks, trim, skulls, seals and stars follow common_chaos_vehicles.py; the hull is this recipe's own. Not symmetric, like the old one:
+x has the ladder door with the star grating and the yellow eye star on the nose, -x the gold-bound door with the eye star and the arrow ring."""
from common_chaos_vehicles import *
import common_chaos_vehicles as V

COLOURS.update({
    "paint": ("army",    (176, 34, 44),  (110, 22, 28), (226, 110, 104), .50, .00, "tarnish", 0, 0),
    "stack": ("neutral", (112, 74, 46),  (58, 36, 24),  (196, 146, 100), .46, .40, "tarnish", 0, 0),
})
K = Kit("chaos", "land_raider")
_size = K.size.copy()
K.size = _size * (8.3 / _size.length)                           # the paint takes the width of its edge lines from the model's size: same lines in metres as on the Predator
materials(K)
K.size = _size
count = watch(K, globals())
MINE = {}
CX = -.04                                                       # the old hull stands 4 cm beside the axis


def part(f):
    """Triangles per function of this recipe."""
    def g(*a, **k):
        n0 = len(K.bm.faces)
        f(*a, **k)
        K.bm.faces.ensure_lookup_table()
        c = MINE.setdefault(f.__name__, [0, 0]); c[0] += 1; c[1] += sum(len(K.bm.faces[i].verts) - 2 for i in range(n0, len(K.bm.faces)))
    return g


# ---- lean shapes: chamfer on the outer side only, the side that lies on the hull left open ------------------------------------------
def prism(K, P, z0, z1, mat, bevel=0, shut=False):
    P = [Vector(p[:2]) for p in P]
    if sum(a.x * c.y - c.x * a.y for a, c in zip(P, P[1:] + P[:1])) < 0:
        P = P[::-1]
    L = [[(p.x, p.y, z0) for p in P], [(p.x, p.y, z1 - bevel) for p in P]]
    if bevel:
        L.append([(p.x, p.y, z1) for p in inset(P, bevel)])
    K.loft(L, mat, caps=(shut, True))


def box(K, c, size, mat, bevel=0, rot=None, taper=1.0, shut=False):
    w, d, h = (q / 2 for q in size)
    with K.at(Matrix.Translation(c) @ (rot or Matrix())):
        lay = lambda q, z, b=0: [(x * (w * q - b), y * (d * q - b), z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        K.loft([lay(1, -h), lay(taper, h - bevel)] + ([lay(taper, h, bevel)] if bevel else []), mat, caps=(shut, True))


def plate(K, poly, x0, x1, mat, bevel=0, shut=False):
    """Upright plate in the y-z plane from x0 out to x1."""
    with K.at(SIDE):
        prism(K, poly, x0, x1, mat, bevel, shut)


def nails(K, pts, r=.026, mat="trim", normal=(0, 0, 1)):
    """Domed nail heads, 6 triangles each."""
    for q in pts:
        with K.at(aim(q, Vector(q) + Vector(normal))):
            K.emit([(r * cos(k * pi / 3), r * sin(k * pi / 3), -.006) for k in range(6)] + [(0, 0, r * .85)], [(k, (k + 1) % 6, 6) for k in range(6)], mat)


def row(K, a, b, n, r=.026, mat="trim", normal=(0, 0, 1)):
    a, b = Vector(a), Vector(b)
    nails(K, [a.lerp(b, i / max(n - 1, 1)) for i in range(n)], r, mat, normal)


def rim(K, P, w=.034, h=.022, mat="trim", d=.03, z=0.0):
    """Raised gold strip inside a closed outline of the local xy plane."""
    P = [Vector(p[:2]) for p in P]
    if sum(a.x * c.y - c.x * a.y for a, c in zip(P, P[1:] + P[:1])) < 0:
        P = P[::-1]
    K.sweep([(q[0], q[1], z) for q in inset(P, d)], [(-w / 2, -.012), (w / 2, -.012), (w / 2, h * .5), (w * .22, h), (-w * .22, h), (-w / 2, h * .5)], mat, closed=True)


def arrow(K, L, w, h=.026, ridge=.016, neck=.55, stem=.34, mat="emblem"):
    """Ridged arrow from the origin along +x, 21 triangles, open below."""
    a, n0, b = w * stem * .5, L * neck, L * (neck - .13)
    P = [(0, -a), (n0, -a), (b, -w * .5), (L, 0), (b, w * .5), (n0, a), (0, a)]
    V_ = [(x, y, -.012) for x, y in P] + [(x, y, h * .6) for x, y in P] + [(0, 0, h + ridge * .5), (n0, 0, h + ridge)]
    K.emit(V_, [(i, (i + 1) % 7, (i + 1) % 7 + 7, i + 7) for i in range(7)] + [(7, 8, 15, 14), (8, 9, 15), (9, 10, 15), (10, 11, 15), (11, 12, 15), (12, 13, 14, 15), (13, 7, 14)], mat)


def star(K, r, w, r0=.01, h=.022, neck=.62):
    """Eight arrows round a boss, local xy plane."""
    for k in range(8):
        with K.at(rz(45 * k + 90), T(r0, 0, k * .0005)):
            arrow(K, r - r0, w, h=h, ridge=h * .6, neck=neck)
    K.revolve([(r * .22, 0), (r * .20, h * 1.5), (r * .08, h * 2.1)], "emblem", 8)


def hub(K, y, z, x, r):
    """Gold cap over an axle: dished ring, boss, four studs."""
    with wall(K, x), K.at(T(y, z, 0)):
        K.revolve([(r, -.02), (r, .020), (r * .84, .034), (r * .62, .016), (r * .42, .020), (r * .30, .050)], "emblem", 10)
        nails(K, [(r * .73 * cos(a), r * .73 * sin(a), .026) for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)], r * .13, "emblem")


def chased(K, w, h, n, r=.030, t=.013, mat="trim"):
    """Engraved band, w long along x: gold rim, dark ground, a running tendril with a bud in every bend."""
    rim(K, rect(w, h), r, .024, mat, r * .5)
    box(K, (0, 0, -.004), (w - r, h - r, .014), "dark")
    a, b, N = w / 2 - r - .012, (h / 2 - r) * .60, n * 4
    K.sweep([(-a + 2 * a * i / N, b * sin(pi * n * i / N), .002) for i in range(N + 1)], [(-t, 0), (t, 0), (0, .020)], mat)
    for k in range(n):
        x, y = -a + 2 * a * (k + .5) / n, -b * .72 * (1 if k % 2 == 0 else -1)
        q, v = a / n * .60, b * .62
        K.emit([(x - q, y, 0), (x, y - v, 0), (x + q, y, 0), (x, y + v, 0), (x, y, .018)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], mat)


def rune(K, kind, s, mat="paint", h=.012, w=.16):
    """Jagged mark of war in the local xy plane, s high: thin raised strokes that taper to a point."""
    SETS = {
        "a": [((-.42, .5), (.40, .1)), ((.40, .22), (-.40, -.30)), ((-.10, .30), (-.28, -.5))],
        "b": [((-.35, .5), (.38, -.42)), ((.38, .46), (-.38, -.5)), ((-.42, .02), (.12, .02))],
        "c": [((-.30, .5), (-.20, -.5)), ((-.30, .40), (.42, .12)), ((.42, .20), (-.24, -.16))],
        "d": [((-.45, .42), (.45, .48)), ((.0, .46), (-.06, -.5)), ((.05, -.05), (.42, -.36))],
        "e": [((-.40, .46), (.05, -.06)), ((.42, .50), (-.06, -.5)), ((-.44, -.10), (.02, -.40))],
    }
    with K.at(scale(s, s, 1)):
        for k, (a, b) in enumerate(SETS[kind]):
            a, b = Vector(a), Vector(b)
            d = (b - a).normalized(); n = Vector((-d.y, d.x)) * w / 2
            m = a.lerp(b, .22)
            K.prism([a, m - n, b, m + n], -.01, h + k * .0015, mat, 0)


def lattice(K, w, h, pitch, bar, mat, z=0.0, ang=45):
    """Crossed three-sided bars clipped to a w x h field, local xy plane."""
    for s in (-1, 1):
        d = Vector((cos(radians(ang)), s * sin(radians(ang)))); n = Vector((-d.y, d.x))
        m = int((w * abs(n.x) + h * abs(n.y)) / 2 / pitch)
        for i in range(-m, m + 1):
            o, t0, t1 = n * (i * pitch), -9.0, 9.0
            for a, lim in ((0, w / 2), (1, h / 2)):
                p, q = sorted(((-lim - o[a]) / d[a], (lim - o[a]) / d[a]))
                t0, t1 = max(t0, p), min(t1, q)
            if t1 - t0 > bar * 2:
                c, h2, q = o + d * (t0 + t1) / 2, (t1 - t0) / 2, bar * .62
                with K.at(T(c.x, c.y, z + s * bar * .2), rz(degrees(atan2(d.y, d.x)))):
                    K.emit([(-h2, -q, 0), (-h2, q, 0), (-h2, 0, bar * .7), (h2, -q, 0), (h2, q, 0), (h2, 0, bar * .7)], [(0, 1, 2), (5, 4, 3), (1, 4, 5, 2), (2, 5, 3, 0)], mat, False)


# ---- running gear ---------------------------------------------------------------------------------------------------------------
TR = [(-2.02, 2.46), (-3.68, 1.28), (-3.82, 1.14), (-3.885, .97), (-3.865, .80), (-3.77, .67), (-2.87, .05), (-2.70, .0), (2.10, .0), (2.24, .06),
      (3.48, 1.48), (3.60, 1.66), (3.630, 1.84), (3.59, 2.01), (3.49, 2.16), (3.24, 2.40)]
X0, X1 = 1.365, 2.015
HOLES = [-2.345 + .8 * i for i in range(6)]


@part
def track(K, pitch=.226):
    """Links along TR, front top -> ground -> rear top: shoe, two nested chevrons, end blocks. What lies on the ground is plainer."""
    P = [Vector(p) for p in TR]
    cx, w = (X0 + X1) / 2, X1 - X0
    inner = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        q = p - Vector((d.y, -d.x)) * .085
        inner.append((cx, q.x, q.y))
    K.sweep(inner, [(-.022, -w * .44), (.022, -w * .44), (.022, w * .44), (-.022, w * .44)], "rubber", up=(1, 0, 0))
    seg = [(b - a).length for a, b in zip(P, P[1:])]
    n = round(sum(seg) / pitch); q = sum(seg) / n
    for i in range(n):
        t, k = (i + .5) * q, 0
        while t > seg[k]:
            t -= seg[k]; k += 1
        # the link lies on the chord, so the run stays closed in the bends
        def at(s):
            k = 0
            s = min(max(s, 0), sum(seg) - 1e-4)
            while s > seg[k]:
                s -= seg[k]; k += 1
            return P[k].lerp(P[k + 1], s / seg[k])
        a, b = at(i * q), at((i + 1) * q)
        c, d = (a + b) / 2, (b - a).normalized()
        o = Vector((0, d.y, -d.x))
        M = Matrix((Vector((-1, 0, 0)), Vector((0, d.x, d.y)), o)).transposed().to_4x4()
        ground = c.y < .03
        with K.at(Matrix.Translation((cx, c.x, c.y)) @ M):
            box(K, (0, 0, -.062), (w, q * .86, .062), "track")
            if not ground:
                e = w * .30
                prism(K, [(-e, -q * .40), (0, -q * .08), (e, -q * .40), (e, -q * .14), (0, q * .20), (-e, -q * .14)], -.036, .0, "track", 0)
                prism(K, [(-e * .62, q * .10), (0, q * .36), (e * .62, q * .10), (e * .62, q * .26), (0, q * .50), (-e * .62, q * .26)], -.036, -.006, "track", 0)
            for s in (-1, 1) if not ground else (-1,):
                box(K, (s * w * .425, q * .10, -.0425), (w * .15, q * .60, .095), "metal")


@part
def wheels(K):
    for y in HOLES:
        with K.at(T(1.93, y, .345), ry(90)):
            K.revolve([(.245, 0, "rubber"), (.245, .085, "rubber"), (.18, .085, "rubber"), (.16, .06)], "metal", 9, caps=True)


# ---- one side -------------------------------------------------------------------------------------------------------------------
def outline(z0=.095, z1=.25):
    """Side wall with the trapezoid holes over the road wheels."""
    P = [(-3.815, .98), (-3.725, 1.18), (-1.42, 2.825), (2.47, 2.825), (2.79, 2.71), (3.16, 2.575), (3.38, 2.38), (3.49, 2.10), (3.57, 1.83), (3.475, 1.57), (2.20, z0)]
    for y in HOLES[::-1]:
        P += [(y + .215, z0), (y + .145, z1), (y - .145, z1), (y - .215, z0)]
    return P + [(-2.83, z0), (-3.735, .76)]


NOSE = [(-3.27, 1.46), (-3.02, 1.20), (-3.02, .62), (-2.84, .50), (-1.60, .50), (-1.60, 1.60), (-2.01, 1.68), (-2.44, 2.05)]      # sunk field of the nose
TAIL = [(2.47, 1.51), (2.65, 1.31), (2.90, 1.60), (2.90, 2.26), (3.09, 2.50), (2.78, 2.62), (2.47, 2.74)]                          # sunk field of the tail
ARM = [(-2.34, 2.30), (-1.81, 1.73), (-1.81, .75), (-1.46, .405), (1.71, .405), (2.25, 1.01), (2.25, 2.80), (-1.62, 2.80)]          # the slab armour


@part
def side_wall(K):
    plate(K, outline(), 2.00, 2.105, "armour", .014)
    # raised plates round the sunk fields: nose cap, skirt, tail
    o = outline()
    nose = [(-3.815, .98), (-3.725, 1.18), (-3.28, 1.497), (-3.02, 1.22), (-3.02, .62), (-2.84, .48), (-2.77, .48), (-2.73, .58), (-2.47, .58), (-2.43, .48), (-1.40, .48), (-1.40, .262)] + \
           [(y + d, z) for y in HOLES[1::-1] for d, z in ((.165, .262), (-.165, .262))][:0]
    skirt = [(2.30, .48), (2.30, .80), (2.20, .95), (2.20, 2.81), (2.455, 2.81), (2.455, 1.51), (2.65, 1.285), (2.915, 1.59), (2.915, 2.255), (3.155, 2.555), (3.37, 2.37), (3.48, 2.095), (3.56, 1.83),
             (3.465, 1.575), (2.19, .105)]
    low = [p for p in o if p[1] < .26 and -2.9 < p[0] < 2.19]
    plate(K, nose[:11] + skirt + low + [(-2.825, .105), (-3.725, .765)], 2.09, 2.172, "worn", .016)
    plate(K, [(-3.60, .98), (-2.0, 2.10), (-1.25, 2.62), (2.5, 2.62), (3.1, 2.34), (3.36, 1.83), (2.02, .30), (-2.7, .30)], X0 - .03, X1 + .01, "dark")
    plate(K, [(-3.815, .98), (-3.725, 1.18), (-1.42, 2.80), (2.47, 2.80), (2.79, 2.70), (3.16, 2.575), (3.38, 2.38), (3.49, 2.10), (3.57, 1.83), (3.475, 1.57), (2.20, .095), (-2.83, .095), (-3.735, .76)],
          -1.335, -1.205, "armour", .014, True)


@part
def slab_armour(K):
    """The big side plate and the shoulder over it, one wedge-nosed block from the lamps to the engine."""
    plate(K, ARM, 2.05, 2.226, "armour", .030)
    top = lambda d, e: [(-2.27 + e * .3, 2.24), (-2.41 + e, 2.39 - d * .6), (-1.63 + e * .2, 2.90 - d), (2.25, 2.90 - d), (2.25, 2.20)]
    with K.at(SIDE):
        K.loft([[(y, z, x) for y, z in top(d, e)] for x, d, e in ((1.155, .02, .02), (1.175, 0, 0), (2.150, 0, 0), (2.205, .085, .055))], "armour")
    for a, b in ((-1.60, -.62), (-.58, .92), (.96, 2.23)):       # deck plates
        box(K, (1.655, (a + b) / 2, 2.902), (.90, b - a, .036), "armour", .012)
    K.sweep([(2.182, -2.33, 2.375), (2.182, -1.625, 2.858), (2.182, 2.24, 2.858)], [(-.034, -.03), (.026, -.03), (.030, .012), (.010, .030), (-.020, .030), (-.034, .012)], "trim")
    nails(K, [(x, y, 2.922) for x in (1.27, 2.05) for y in (-1.53, -.69, -.50, .84, 1.04, 2.15)], .024)
    nails(K, [(2.228, y, z) for y, z in ((-1.72, 1.66), (-1.72, .80), (-1.42, .49), (1.66, .49), (2.15, 1.04), (2.15, 2.68), (-1.60, 2.66), (-2.14, 2.28), (-.63, .52), (.15, .52), (-.63, 2.68), (.15, 2.68))], .028, "trim", (1, 0, 0))
    for y in (-.20, 1.72):                                       # stowage steps cut into the lower edge
        plate(K, [(y - .13, .46), (y + .13, .46), (y + .13, .62), (y - .13, .62)], 2.215, 2.246, "trim", .008)
        plate(K, [(y - .095, .495), (y + .095, .495), (y + .095, .585), (y - .095, .585)], 2.24, 2.250, "dark")


@part
def nose_and_tail(K):
    border(K, [(-3.27, 1.46), (-3.02, 1.20), (-3.02, .70), (-2.95, .62), (-1.86, .62), (-1.86, 1.60), (-2.44, 2.05)], 2.105, .050, .020)
    hub(K, -3.56, .985, 2.172, .135)
    for y in (-2.60, -1.96):
        hub(K, y, .40, 2.172, .090)
    hub(K, 2.10, .46, 2.226 if False else 2.172, .090)
    for i in range(3):
        plate(K, [(-3.27 + i * .075, .90), (-3.225 + i * .075, .90), (-3.225 + i * .075, 1.09), (-3.27 + i * .075, 1.09)], 2.16, 2.186, "dark")
    nails(K, [(2.174, y, z) for y, z in ((-3.66, .80), (-3.64, 1.17), (-3.30, 1.38), (-3.08, 1.12), (-3.08, .70), (-3.27, .52), (-2.92, .30), (2.33, 2.70), (2.33, 1.55), (2.36, 1.02), (2.62, 1.16), (2.98, 1.46),
                                         (3.10, 1.28), (3.00, 2.20), (3.14, 2.45), (2.30, .32))], .026, "trim", (1, 0, 0))
    border(K, TAIL, 2.105, .045, .018)
    for i in range(3):                                          # vent of the tail
        plate(K, [(2.58, 1.72 + i * .105), (2.80, 1.72 + i * .105), (2.80, 1.775 + i * .105), (2.58, 1.775 + i * .105)], 2.10, 2.135, "metal")
    with K.at(T(2.172, 3.19, 1.84), ry(90)):                    # skull medal on the rear axle
        K.revolve([(.205, -.03), (.205, .018), (.180, .034), (.150, .018), (.01, .018)], "emblem", 14)
    mini_skull(K, (2.192, 3.19, 1.835), .215, (1, 0, 0), (0, 0, 1))
    # hoods over the track at the rear, across the whole guard
    with K.at(SIDE):
        prism(K, [(2.24, 2.60), (2.24, 2.865), (2.485, 2.865), (2.485, 2.60)], 1.165, 2.195, "armour", 0, True)
        prism(K, [(2.47, 2.62), (2.47, 2.805), (2.80, 2.745), (3.10, 2.600), (3.02, 2.48)], 1.190, 2.120, "armour", .0, True)
        prism(K, [(3.02, 2.48), (3.155, 2.635), (3.43, 2.400), (3.435, 2.19), (3.37, 2.19), (3.345, 2.36), (3.15, 2.50)], 1.180, 2.185, "worn", .014, True)
    d = Vector((0, .235, .275)).normalized()
    row(K, (1.30, 3.29, 2.522), (2.07, 3.29, 2.522), 4, .026, "trim", d)


@part
def lamps(K):
    """Wedge housing on the shoulder's slope: two big lamps and a small one behind a gold-edged hood."""
    x0, x1 = 1.24, 2.07
    plate(K, [(-1.72, 2.80), (-1.72, 2.905), (-2.235, 2.905), (-2.235, 2.845), (-1.80, 2.80)], x0, x1, "armour", .012, True)
    for a, b in ((x0, x0 + .055), (x1 - .055, x1)):
        plate(K, [(-1.74, 2.88), (-2.215, 2.88), (-2.29, 2.50), (-2.20, 2.42)], a, b, "armour", .0, True)
    plate(K, [(-2.20, 2.44), (-2.325, 2.44), (-2.315, 2.525), (-2.15, 2.56)], x0 - .01, x1 + .01, "armour", .0, True)
    K.box(((x0 + x1) / 2, -2.10, 2.68), (x1 - x0 - .05, .05, .42), "dark", 0)
    K.sweep([(x0 - .004, -2.242, 2.875), (x1 + .004, -2.242, 2.875)], [(-.034, -.030), (.030, -.030), (.030, .034), (-.034, .034)], "trim")
    with K.at(T(0, -2.125, 2.685), rx(90)):
        for x in (1.44, 1.69):
            with K.at(T(x, 0, 0)):
                K.revolve([(.122, 0), (.122, .085), (.100, .098), (.088, .050, "dark")], "metal", 10)
                K.ball((0, 0, .035), (.088, .088, .060), "redeye", 9, 3, half=True)
                K.box((0, 0, .100), (.014, .20, .014), "metal", 0)
        with K.at(T(1.90, .0, 0)):
            K.revolve([(.070, 0), (.070, .060), (.052, .066), (.046, .035, "dark")], "metal", 8)
            K.ball((0, 0, .022), (.046, .046, .036), "redlens", 8, 3, half=True)


def wall(K, x):
    """Local frame on the +x side: local x = y, local y = z, out = z."""
    return K.at(SIDE, T(0, 0, x))


DOOR = [(-1.17, .80), (-.13, .80), (-.02, .91), (-.02, 2.24), (-.13, 2.35), (-1.17, 2.35), (-1.28, 2.24), (-1.28, .91)]


def door_frame(K):
    with wall(K, 2.226):
        framed(K, DOOR, inset(DOOR, .070), .050, .010, "trim", "panel", .016)
        nails(K, [(p[0], p[1], .050) for p in inset(DOOR, .034)], .017, "emblem")


@part
def ladder_door(K):
    """+x: six rungs over a dark shaft, star grating, three fangs hanging from the lintel."""
    door_frame(K)
    with wall(K, 2.236):
        K.box((-1.015, 1.575, .0), (.27, 1.36, .016), "dark", 0)
        for i in range(6):
            box(K, (-1.015, .985 + i * .236, .030), (.29, .085, .060), "metal", .012)
        K.box((-.855, 1.575, .012), (.030, 1.36, .040), "trim", 0)
        for y in (-.68, -.45, -.22):
            with K.at(T(y, 2.285, .0), rz(-90)):
                arrow(K, .24, .125, h=.030, ridge=.018, neck=.46, stem=.42, mat="emblem")
        with K.at(T(-.445, 1.30, 0)):                            # grating with four points
            for a, L in ((0, .34), (90, .46), (180, .34), (270, .46)):
                with K.at(rz(a), T(.10, 0, .0)):
                    arrow(K, L - .10, .20, h=.022, ridge=.014, neck=.45, stem=.50, mat="emblem")
            framed(K, rect(.46, .50), rect(.38, .42), .040, .006, "emblem", "dark", .010)
            for i in range(5):
                box(K, (0, (i - 2) * .083, .020), (.385, .040, .024), "emblem", 0, rot=rx(25))
            box(K, (0, 0, .030), (.045, .43, .030), "emblem", 0)


@part
def eye_door(K):
    """-x: bound door with the eye star in the middle and an arrow in every corner."""
    door_frame(K)
    with wall(K, 2.236):
        prism(K, inset(DOOR, .15), -.01, .016, "armour", .012)
        with K.at(T(-.65, 1.50, .016)):
            daemon_star(K, .40, .026)
        for y, z, a in ((-1.19, .89, 45), (-.11, .89, 135), (-.11, 2.26, 225), (-1.19, 2.26, 315)):
            with K.at(T(y, z, .0), rz(a)):
                arrow(K, .33, .150, h=.034, ridge=.018, neck=.52, stem=.34, mat="emblem")
    for y in (-.95, -.65, -.35):
        plate(K, [(y - .07, .69), (y + .07, .69), (y + .07, .86), (y - .07, .86)], 2.22, 2.300, "metal", .014)
        plate(K, [(y - .09, 2.32), (y + .09, 2.32), (y + .09, 2.47), (y - .09, 2.47)], 2.22, 2.295, "metal", .014)


@part
def side_ornament(K):
    """Chased band over the door, seals on the nose edge and on the frame of the sponson, gold lip under the rear hood."""
    with wall(K, 2.226), K.at(T(-.65, 2.620, 0)):
        chased(K, 1.16, .175, 6)
    seal(K, (2.226, -1.62, 2.18), .42, .110)
    seal(K, (2.326, 1.735, 1.72), .40, .105)
    K.sweep([(1.20, 3.438, 2.235), (2.185, 3.438, 2.235)], [(-.020, -.034), (.022, -.034), (.022, .034), (-.020, .034)], "trim")


@part
def nose_star(K):
    with wall(K, 2.105), K.at(T(-2.50, 1.15, .0)):
        daemon_star(K, .44, .026)


@part
def nose_ring(K):
    """Ring of arrows, open at the back like the painted one."""
    with wall(K, 2.105), K.at(T(-2.44, 1.13, .0)):
        N = 11
        K.sweep([(.27 * cos(radians(a)), .27 * sin(radians(a)), 0) for a in [25 + 310 * i / N for i in range(N + 1)]],
                [(-.022, -.01), (.022, -.01), (.022, .012), (.008, .024), (-.008, .024), (-.022, .012)], "emblem")
        for a, L in ((90, .24), (135, .30), (180, .30), (225, .30), (270, .24), (45, .16)):
            with K.at(rz(a), T(.255, 0, a * 1e-5)):
                arrow(K, L, .150, h=.026, ridge=.016, neck=.44, stem=.32, mat="emblem")
        K.prism([(-.16, .02), (-.02, .13), (-.01, .03), (.14, .05), (-.02, -.13), (-.03, -.02)], -.01, .024, "emblem", 0)


# ---- middle hull ----------------------------------------------------------------------------------------------------------------
W = 1.215
PIT = [(-.38, -1.75), (-.38, -1.16), (.04, -.73), (.64, -.73), (1.05, -1.16), (1.05, -1.75), (.64, -2.17), (.04, -2.17)]
G0 = .338                                                       # middle of the heavy bolters, seen from the hull's middle


def zs(y):
    """Height of the glacis over y."""
    return 2.10 + min(max(y + 2.17, 0), 1.01) * .703


@part
def tub(K):
    P = [(-2.88, .28), (-3.245, 1.39), (-2.17, 1.985), (-2.17, 2.07), (-.60, 2.07), (-.60, 2.785), (1.89, 2.785), (2.64, 2.15), (2.78, 2.15), (2.78, .61), (2.42, .61), (2.09, .21), (-2.82, .21)]
    plate(K, P, -W, W, "armour", 0, True)
    K.box((0, -.30, .205), (2.28, 4.70, .05), "belly", .02)      # underside: what the player sees of the overturned wreck (death_2)
    for y, h in ((-1.85, 1.3), (-.30, 1.5), (1.25, 1.3)):
        K.box((0, y, .175), (1.80, h, .03), "belly", 0)
        nails(K, [(a, y + b * (h / 2 - .10), .160) for a in (-.80, .80) for b in (-1, 0, 1)], .034, "trim", (0, 0, -1))
    for i in range(12):                                          # ribs across the floor plates
        box(K, (0, -2.40 + i * .385, .152), (1.46, .11, .032), "metal", 0, rot=rx(180))
    # glacis and front deck in one skin with the walls of the gun pit
    q = lambda P: [(x, y, zs(y)) for x, y in P]
    V_, F = [], []

    def face(P):
        F.append(tuple(range(len(V_), len(V_) + len(P)))); V_.extend(P)
    face(q([(-W, -2.17), (.04, -2.17), (-.38, -1.75), (-.38, -1.16), (-W, -1.16)]))
    face(q([(.64, -2.17), (W, -2.17), (W, -1.16), (1.05, -1.16), (1.05, -1.75)]))
    face(q([(-W, -1.16), (-.38, -1.16), (.04, -.73), (.64, -.73), (1.05, -1.16), (W, -1.16), (W, 1.90), (-W, 1.90)]))
    for a, b in zip(PIT, PIT[1:] + PIT[:1]):
        if a[1] > -2.1 or b[1] > -2.1:
            A, B = (a[0], a[1], zs(a[1])), (b[0], b[1], zs(b[1]))
            face([A, B, (b[0], b[1], 2.03), (a[0], a[1], 2.03)])
    for a, b in ((-W, .04), (.64, W)):
        face([(a, -2.17, 2.10), (b, -2.17, 2.10), (b, -2.17, 1.95), (a, -2.17, 1.95)])
    K.emit(V_, F, "armour", False)
    K.sweep([(x, y, zs(y) + .002) for x, y in [(.04, -2.15), (-.38, -1.75), (-.38, -1.16), (.04, -.73), (.64, -.73), (1.05, -1.16), (1.05, -1.75), (.64, -2.15)]],
            [(-.032, -.03), (.032, -.03), (.032, .012), (.014, .026), (-.014, .026), (-.032, .012)], "trim")


@part
def ramp(K):
    """Assault ramp: seven gold fangs on the face, crenels along the edge, tread plate and two hinge arms on top."""
    w = 1.07
    M, _a, _b, L = quad((-w, -2.88, .28), (w, -2.88, .28), (-w, -3.245, 1.39), (w, -3.245, 1.39))
    with K.at(M):
        prism(K, [(-w, .03), (w, .03), (w, L + .05), (-w, L + .05)], -.02, .060, "armour", .018)
        for i in range(7):
            x = (i - 3) * .282
            prism(K, [(x - .105, .11), (x + .105, .11), (x + .105, L - .17), (x - .105, L - .17)], .05, .068, "panel", 0)
            K.prism([(x, .12), (x + .042, .25), (x + .042, L - .20), (x - .042, L - .20), (x - .042, .25)], .05, .100, "trim", .012)
        for i in range(7):                                       # latches
            box(K, ((i - 3) * .282, L - .085, .075), (.150, .075, .060), "metal", .012)
        nails(K, [(s * (w - .045), y, .060) for s in (-1, 1) for y in (.10, .45, .80, L - .05)], .026, "trim")
    M, _a, _b, L2 = quad((-w, -3.245, 1.39), (w, -3.245, 1.39), (-w, -2.17, 1.985), (w, -2.17, 1.985))
    with K.at(M):
        prism(K, [(-w, -.06), (w, -.06), (w, L2 - .10), (-w, L2 - .10)], -.02, .055, "armour", .018)
        for i in range(8):                                       # crenels
            prism(K, [(-w + .025 + i * .2665, -.075), (-w + .175 + i * .2665, -.075), (-w + .150 + i * .2665, .075), (-w + .050 + i * .2665, .075)], .02, .125, "worn", .014, True)
        with K.at(T(0, .56, .055)):
            framed(K, rect(1.22, .70), rect(1.10, .58), .035, .004, "trim", "dark", .012)
            lattice(K, 1.11, .59, .112, .030, "metal", .010, 50)
            nails(K, [(s * .58, t * .32, .035) for s in (-1, 1) for t in (-1, 0, 1)], .020, "emblem")
        for s, k in ((-1, "c"), (1, "b")):
            with K.at(T(s * .835, .31, .055), rz(-s * 12)):
                rune(K, k, .27)
    for s in (-1, 1):                                           # hinge arms
        x = s * .765
        plate(K, [(-2.64, 1.70), (-2.66, 1.84), (-2.56, 1.93), (-2.40, 1.95), (-2.28, 2.20), (-2.06, 2.29), (-1.99, 2.27), (-1.99, 2.15), (-2.17, 2.06), (-2.30, 1.84), (-2.42, 1.76)], x - .085, x + .085, "metal", .016, True)
        K.cyl((x - .135, -2.235, 2.085), (x + .135, -2.235, 2.085), .085, "worn", n=10, bevel=.014)
        box(K, (x, -2.10, 2.155), (.30, .22, .10), "armour", .014, rot=rx(35))
        mini_skull(K, (x, -2.35, 2.085), .150, (0, -.84, .54), (0, .54, .84))
    K.sweep([(-W, -2.172, 2.096), (.03, -2.172, 2.096)], [(-.03, -.03), (.03, -.03), (.03, .02), (-.03, .02)], "trim")
    K.sweep([(.65, -2.172, 2.096), (W, -2.172, 2.096)], [(-.03, -.03), (.03, -.03), (.03, .02), (-.03, .02)], "trim")


@part
def front_deck(K):
    # viewer box of the driver on the glacis
    x = -.755
    plate(K, [(-1.46, 2.50), (-1.46, 2.60), (-1.92, 2.615), (-2.00, 2.56), (-2.03, 2.22), (-2.03, 2.14), (-1.6, 2.44)], x - .275, x + .275, "armour", .020, True)
    plate(K, [(-1.50, 2.59), (-1.50, 2.630), (-2.06, 2.645), (-2.085, 2.585), (-1.95, 2.59)], x - .295, x + .295, "armour", .010, True)
    K.sweep([(x - .298, -2.078, 2.615), (x + .298, -2.078, 2.615)], [(-.030, -.034), (.024, -.034), (.024, .036), (-.030, .036)], "trim")
    with K.at(T(x, -2.012, 2.41), rx(90 - 5)):
        framed(K, rect(.46, .26), rect(.37, .15), .040, .008, "metal", "glass", .012)
        K.box((-.10, 0, .012), (.10, .11, .016), "redlens", 0)
    for s in (-1, 1):
        nails(K, [(x + s * .276, y, 2.52) for y in (-1.90, -1.72)], .022, "trim", (s, 0, 0))
    # driver's hatch: stepped round dome in a gold collar
    with K.at(T(-.54, -.48, 0)):
        K.revolve([(.565, 2.79), (.565, 2.850), (.540, 2.872), (.500, 2.872)], "trim", 20, caps=False)
        K.revolve([(.510, 2.80), (.490, 2.925), (.455, 2.955), (.385, 2.955), (.365, 2.925), (.355, 2.925, "dark"), (.335, 2.935, "dark"), (.325, 2.965), (.200, 3.020), (.01, 3.028)], "worn", 20)
        for M_ in radial(8, 22.5):
            with K.at(M_):
                box(K, (.490, 0, 2.890), (.085, .13, .090), "metal", .012)
        box(K, (0, 0, 3.035), (.17, .30, .05), "metal", .012)
        nails(K, [(.265 * cos(radians(a)), .265 * sin(radians(a)), 2.992) for a in range(0, 360, 45)], .022, "trim")
    # two filler caps and a small vent between pit and platform
    for x in (.57, .87):
        with K.at(T(x, -.24, 0)):
            K.revolve([(.125, 2.80), (.125, 2.845), (.108, 2.858), (.090, 2.858), (.080, 2.832), (.01, 2.832)], "metal", 12)
            box(K, (0, 0, 2.842), (.13, .030, .022), "trim", 0)
    with K.at(T(.20, -.29, 2.812)):
        louvres(K, .22, .24, 4, "metal", "dark", .03, 35)
    nails(K, [(x, y, 2.812) for x, y in ((-1.13, -1.08), (-1.13, .05), (1.13, -1.08), (1.13, .05), (-.48, -1.10), (.0, .05))], .026)


PLATEAU = [(-1.19, .14), (-.01, .14), (.12, -.04), (.42, -.04), (.57, .14), (1.19, .14), (1.19, 1.22), (.14, 1.22), (.14, 2.11), (-.12, 2.11), (-.12, 1.65), (-.64, 1.65), (-.64, 1.93), (-1.19, 1.93)]
DECK = [(-1.38, .54), (-1.06, .26), (-.20, .26), (.10, .53), (.43, .53), (.57, .31), (1.12, .31), (1.27, .53), (1.27, .95), (1.10, 1.14), (.43, 1.14), (.43, 1.03), (.05, 1.03), (.05, 1.41), (-.16, 1.59),
        (-.72, 1.59), (-.72, 1.74), (-1.21, 1.74), (-1.38, 1.59)]


@part
def roof(K):
    """Raised cross-deck, hatch platform with a gold border, star plate, engine covers."""
    prism(K, PLATEAU, 2.70, 2.902, "panel", .016)
    nails(K, [(x, y, 2.904) for x, y in ((.27, .06), (.01, 1.12), (.01, 1.95), (-.55, 1.84))], .024)
    prism(K, DECK, 2.86, 2.972, "armour", .016)
    rim(K, DECK, .030, .020, "trim", .045, 2.972)
    with K.at(T(.85, .725, 2.972)):
        K.revolve([(.325, -.03), (.325, .030), (.305, .048), (.265, .048), (.250, .018)], "emblem", 20, caps=False)
        K.revolve([(.26, .0), (.255, .020)], "panel", 20)
        with K.at(T(0, 0, .018)):
            star(K, .262, .125, h=.026)
    with K.at(T(.235, .78, 2.972)):
        K.revolve([(.085, -.01), (.085, .022), (.070, .032), (.056, .012), (.01, .012)], "metal", 10)
    with K.at(T(-1.00, 1.64, 2.972)):
        for i in range(3):
            K.revolve([(.030, 0), (.024, .030)], "metal", 5) if i == 9 else box(K, (-.10 + i * .10, 0, .012), (.06, .10, .030), "metal", 0)
    with K.at(T(-.64, .93, 0)):                                  # race of the hatch
        K.revolve([(.585, 2.96), (.585, 2.988), (.555, 3.000), (.50, 3.000)], "metal", 16, caps=False)
    # engine covers: flat ones behind the platform, leaning ones on the slope
    M, _a, _b, L = quad((.5, 2.655, 2.155), (-.5, 2.655, 2.155), (.5, 1.905, 2.800), (-.5, 1.905, 2.800))

    def cover(w, h, n):
        prism(K, rect(w, h), -.03, .030, "metal", .010)
        K.box((0, 0, .026), (w - .09, h - .09, .014), "dark", 0)
        for i in range(n):
            box(K, (0, (i + .5) * (h - .10) / n - (h - .10) / 2, .040), (w - .10, (h - .10) / n * .55, .020), "metal", 0, rot=rx(28))
    for x in (.405, .925):
        with K.at(T(x, 1.555, 2.812)):
            cover(.49, .62, 7)
    with K.at(T(-.385, 1.78, 2.805)):
        cover(.45, .20, 2)
    with K.at(M):                                               # seen from behind: local x = -x
        for x in (.405, .925, -.385, -.905):
            with K.at(T(-x, L / 2 + .02, .010)):
                cover(.49, L - .14, 8)
        K.box((0, L / 2, .0), (.20, L, .06), "armour", 0)
    plate(K, [(2.06, 2.60), (2.06, 2.905), (2.12, 2.905), (2.70, 2.42), (2.70, 2.20)], -.125, .145, "armour", .016, True)
    n = Vector((0, .64, .77)).normalized()
    with K.at(aim((.01, 2.43, 2.645), Vector((.01, 2.43, 2.645)) + n, (0, -1, .5))):
        K.prism(ngon(8, .135, 22.5), -.03, .020, "emblem", .010)
    mini_skull(K, Vector((.01, 2.43, 2.645)) + n * .018, .215, n, (0, -.77, .64))


@part
def rear(K):
    """Armoured engine boxes with slots round the outer corner, ladder between them, vent box, drain spikes."""
    for s in (-1, 1):
        with side(K, s):
            P = [(.345, 2.74), (1.01, 2.74), (1.01, 3.01), (.92, 3.135), (.70, 3.205), (.345, 3.205)]
            U = [(.155, 2.74)] + P[1:-1] + [(.155, 3.205)]
            K.prism(P, .91, 1.66, "armour", .016)
            K.prism(U, 1.64, 2.345, "armour", .016)
            for i in range(5):                                  # slots round the corner
                z = 1.10 + i * .225
                K.prism([(.93, 2.90), (1.030, 2.90), (1.030, 3.018), (.935, 3.152), (.74, 3.216), (.74, 3.10)], z, z + .060, "dark", 0)
                K.prism([(.93, 2.90), (1.046, 2.90), (1.046, 3.022), (.943, 3.166), (.73, 3.235), (.73, 3.10)], z + .060, z + .105, "armour", 0)
            with K.at(aim((.43, 3.205, 1.99), (.43, 4, 1.99))):  # bound plate on the back: local x = -x
                framed(K, rect(.40, .52), rect(.31, .43), .026, .006, "trim", "panel", .010)
                nails(K, [(a * .178, b * .238, .026) for a in (-1, 1) for b in (-1, 1)], .017, "emblem")
            nails(K, [(x, 3.207, z) for x, z in ((.42, .99), (.66, .99), (.42, 1.55), (.66, 1.55))], .026, "trim", (0, 1, 0))
            for x in (.42, .80):                                # drains
                with K.at(T(x, 2.97, 0), rx(180)):
                    K.revolve([(.125, -.93), (.125, -.83), (.100, -.80), (.100, -.74), (.01, -.635)], "metal", 6, start=30)
    with K.at(aim((-.43, 3.215, 1.99), (-.43, 4, 1.99))):
        rune(K, "a", .33)
    with K.at(aim((.43, 3.215, 1.99), (.43, 4, 1.99))):
        star(K, .180, .082)
    K.box((0, 2.84, 1.62), (.32, .16, 1.42), "dark", 0)
    for s in (-1, 1):
        K.box((s * .135, 2.96, 1.92), (.050, .10, .86), "metal", 0)
    for i in range(6):
        K.cyl((-.13, 2.985, 1.58 + i * .135), (.13, 2.985, 1.58 + i * .135), .026, "barrel", n=6, bevel=0)
    plate(K, [(2.76, .91), (2.76, 1.56), (3.17, 1.56), (3.39, 1.30), (3.39, .91)], -.27, .27, "armour", .020, True)
    M, _a, _b, L = quad((.27, 3.39, 1.30), (-.27, 3.39, 1.30), (.27, 3.17, 1.56), (-.27, 3.17, 1.56))
    with K.at(M):
        rim(K, rect(.54, L, 0, L / 2), .034, .020, "trim", .035)
    with K.at(aim((0, 3.39, 1.10), (0, 4, 1.10))):
        louvres(K, .42, .30, 4, "metal", "dark", .03, -35)
    # lower edge and bolts
    K.box((0, 2.79, .76), (2.38, .07, .22), "worn", .020)
    row(K, (-1.10, 2.827, .76), (-1.10, 2.827, .76), 1, .030, "trim", (0, 1, 0)); row(K, (1.10, 2.827, .76), (1.10, 2.827, .76), 1, .030, "trim", (0, 1, 0))
    K.sweep([(-W, 2.775, 2.155), (W, 2.775, 2.155)], [(-.035, -.05), (.035, -.05), (.035, .025), (-.035, .025)], "trim")


@part
def stacks(K):
    """Four bored exhausts, two and two."""
    for x in (-.735, -.360, .360, .735):
        with K.at(T(x, 2.97, 0)):
            K.revolve([(.182, 2.33), (.182, 2.44), (.160, 2.455), (.160, 2.765), (.184, 2.785), (.184, 2.865), (.160, 2.890), (.125, 2.892), (.125, 2.965), (.085, 2.970), (.078, 2.86, "dark")], "stack", 8, start=22.5)
            for k, M in enumerate(radial(8, 0)):
                with K.at(M):
                    for j in range(2):
                        box(K, (.151, 0, 2.535 + j * .145 + (k % 2) * .045), (.062, .078, .012), "dark", rot=ry(90) @ rz(90))


# ---- heavy bolters --------------------------------------------------------------------------------------------------------------
PV = Vector((.297, -1.370, 2.362))                              # pivot of the twin heavy bolters, world


@part
def gun_ring(K):
    """Turntable and yoke: yaw."""
    with K.at(T(PV.x, PV.y, 0)):
        K.revolve([(.625, 2.05), (.625, 2.130), (.600, 2.155), (.545, 2.155), (.530, 2.135), (.01, 2.135)], "metal", 20)
        nails(K, [(.585 * cos(radians(a)), .585 * sin(radians(a)), 2.155) for a in range(15, 375, 30)], .020, "trim")
        for s in (-1, 1):
            plate(K, [(-.24, 2.12), (.24, 2.12), (.13, 2.48), (-.13, 2.48)], s * .435 - .035, s * .435 + .035, "armour", .012, True)
            K.box((s * .205, -.10, 2.140), (.16, .50, .02), "dark", 0)


@part
def gun_axle(K):
    K.cyl((PV.x - .50, PV.y, PV.z), (PV.x + .50, PV.y, PV.z), .085, "emblem", n=10, bevel=.014)


@part
def heavy_bolters(K):
    with K.at(T(PV.x, 0, 0)):
        sec = [(-.392, 2.56), (-.392, 2.83), (-.285, 2.955), (.285, 2.955), (.392, 2.83), (.392, 2.56)]
        big = [(-.402, 2.55), (-.402, 2.835), (-.290, 2.967), (.290, 2.967), (.402, 2.835), (.402, 2.55)]
        with K.at(rx(90)):
            K.prism(sec, 1.10, 2.02, "armour", .018)
            K.prism(big, 1.09, 1.155, "trim", .010)
            K.prism([(-.350, 2.58), (-.350, 2.815), (-.268, 2.908), (.268, 2.908), (.350, 2.815), (.350, 2.58)], 1.076, 1.12, "panel", .010)
            K.prism(big, 1.945, 2.030, "trim", .010)
            K.prism([(-.350, 2.57), (-.350, 2.815), (-.268, 2.908), (.268, 2.908), (.350, 2.815), (.350, 2.57)], 2.0, 2.046, "panel", .010)
        for s, L in ((-1, .30), (0, .42), (1, .30)):            # gold fangs running back from the front band
            with K.at(T(s * .185, -1.95, 2.955), rz(90)):
                arrow(K, L, .125, h=.020, ridge=.012, neck=.50, stem=.34, mat="emblem")
        K.box((0, -1.215, 2.965), (.15, .13, .05), "metal", .012)
        for s in (-1, 1):
            K.box((s * .398, -1.55, 2.70), (.020, .34, .11), "dark", 0)
            for i in range(3):
                K.box((s * .404, -1.66 + i * .11, 2.70), (.022, .045, .12), "metal", 0)
        mini_skull(K, (0, -2.046, 2.835), .165, (0, -1, .12), (0, .12, 1))
        for s in (-1, 1):
            with K.at(T(s * .205, 0, 0)):
                K.box((0, -1.52, 2.455), (.205, .98, .30), "metal", .016)            # receiver
                K.box((0, -2.10, 2.595), (.215, .24, .235), "metal", .024)           # front block
                K.box((0, -2.115, 2.755), (.150, .20, .10), "worn", .014)
                with K.at(T(0, -2.215, 2.775), rx(90)):
                    K.revolve([(.040, -.03), (.040, .062), (.028, .066), (.022, .03, "dark")], "barrel", 7)
                box(K, (0, -.985, 2.42), (.19, .16, .20), "metal", .014)             # spade grip
                for i in range(7):                                                   # belt into the floor
                    t = i / 6
                    box(K, (0, -1.93 + .10 * sin(t * 3), 2.385 - t * .25), (.17, .052, .030), "emblem" if i % 2 else "metal", 0, rot=rx(90))


@part
def bolter_muzzles(K):
    for s in (-1, 1):
        V.heavy_bolter_barrel(K, PV.x + s * .205, 2.593, -2.412)
        with K.at(T(PV.x + s * .205, -2.330, 2.593), rx(90)):    # black bottom of the bore
            box(K, (0, 0, 0), (.118, .118, .012), "dark")


# ---- sponsons, written for +x; the pivot lies at (PX, PY, PZ) from the hull's middle --------------------------------------------------
PX, PY, PZ = 2.855, 1.033, 1.806


@part
def sponson_mount(K):
    """Eight-sided recess in the hull side and the two shelves that hold the gun between them."""
    O = [(.47, .72), (1.63, .72), (1.83, .92), (1.83, 2.21), (1.63, 2.41), (.47, 2.41), (.27, 2.21), (.27, .92)]
    with wall(K, 2.226):
        framed(K, O, inset(O, .125), .100, .012, "armour", "dark", .022)
        rim(K, O, .032, .020, "trim", .062, .100)
        for z in (1.10, 1.60, 2.05):
            K.box((1.05, z, .02), (1.28, .045, .04), "metal", 0)
    shelf = [(2.26, .40), (2.74, .40), (3.045, .57), (3.045, 1.52), (2.74, 1.69), (2.26, 1.69)]
    for z0, z1, zi in ((2.235, 2.315, 1), (.80, .885, -1)):
        K.prism(shelf, z0, z1, "armour", .014)
        zz = z1 - .01 if zi > 0 else (z0 + z1) / 2
        K.sweep([(2.33, .395, zz), (2.742, .395, zz), (3.050, .567, zz), (3.050, 1.523, zz), (2.742, 1.695, zz), (2.33, 1.695, zz)], [(-.026, -.022), (.022, -.022), (.022, .018), (.006, .028), (-.026, .028)], "trim")
        for y in (.455, 1.635):                                 # cheeks
            with K.at(T(0, y, 0), rx(90)):
                q = [(2.28, 1.80), (2.38, 1.84), (2.74, 2.20), (2.74, 2.25), (2.28, 2.25)] if zi > 0 else [(2.28, 1.32), (2.38, 1.28), (2.74, .92), (2.74, .87), (2.28, .87)]
                K.prism(q, -.04, .04, "armour", .012)
    with K.at(T(PX, PY, 0)):
        K.revolve([(.22, .87), (.22, .905), (.17, .925), (.10, .925)], "metal", 12)
        K.revolve([(.10, 2.20), (.17, 2.20), (.22, 2.22), (.22, 2.24)], "metal", 12)
        nails(K, [(.27 * cos(radians(a)), .24 * sin(radians(a)), 2.316) for a in (45, 135, 225, 315)], .0, "trim") if False else None
    for y in (.70, 1.37):                                       # straps from the hull down to the shelf
        with K.at(T(0, y, 0), rx(90)):
            K.prism([(2.20, 2.34), (2.20, 2.50), (2.29, 2.50), (2.62, 2.375), (2.62, 2.30), (2.24, 2.30)], -.105, .105, "trim", .014)
        nails(K, [(2.45, y + d, 2.447) for d in (-.06, .06)], .020, "emblem", (.35, 0, .94))


@part
def sponson_sight(K):
    """Pintle between the shelves and the red-eyed sight on top: yaw."""
    K.cyl((PX, PY, .88), (PX, PY, 2.36), .066, "metal", n=8, bevel=0)
    with K.at(T(PX, PY, 0)):
        K.revolve([(.235, 2.318), (.235, 2.345), (.215, 2.358), (.01, 2.358)], "metal", 12)
    K.box((PX, PY, 2.455), (.38, .46, .215), "armour", .026)
    K.box((PX, PY + .02, 2.562), (.29, .33, .022), "panel", 0)
    K.box((PX, PY - .235, 2.45), (.31, .035, .165), "dark", 0)
    with K.at(T(PX + .05, PY - .245, 2.452), rx(90)):
        K.revolve([(.084, -.01), (.084, .034), (.066, .042), (.060, .014, "dark")], "metal", 12)
        K.ball((0, 0, .010), (.060, .060, .044), "redeye", 10, 3, half=True)
    K.box((PX - .10, PY - .258, 2.452), (.060, .02, .090), "redlens", 0)


@part
def sponson_axle(K):
    """Trunnion through the gun cover: pitch."""
    K.cyl((PX - .47, PY, PZ), (PX + .47, PY, PZ), .115, "emblem", n=12, bevel=.022)
    for s in (-1, 1):
        K.cyl((PX + s * .46, PY, PZ), (PX + s * .485, PY, PZ), .050, "metal", n=6, bevel=0)


@part
def lascannons(K):
    """Twin lascannon: cover with gold bands, two ribbed barrels with slant-cut muzzles, coil sleeves, power hoses looping underneath."""
    with K.at(T(PX, 0, 0)):
        with K.at(rx(90)):                                      # section (x, z), front towards +
            sec = [(-.425, 1.49), (-.408, 1.95), (-.290, 2.118), (.290, 2.118), (.408, 1.95), (.425, 1.49)]
            big = [(-.436, 1.475), (-.420, 1.955), (-.297, 2.130), (.297, 2.130), (.420, 1.955), (.436, 1.475)]
            K.prism(sec, -1.49, -.70, "armour", .022)
            K.prism(big, -.755, -.690, "trim", .012)
            K.prism(big, -1.500, -1.435, "trim", .012)
            K.prism([(-.380, 1.50), (-.366, 1.935), (-.270, 2.072), (.270, 2.072), (.366, 1.935), (.380, 1.50)], -1.516, -1.47, "panel", .010)
        mini_skull(K, (.433, .862, 1.655), .180, (1, 0, .03), (0, 0, 1))
        for i in range(4):
            K.box((.424, 1.335 - i * .055, 1.66), (.024, .028, .20), "dark", 0)
        K.box((0, .615, 2.065), (.40, .22, .10), "worn", .020)
        for s in (-1, 1):
            with K.at(T(s * .205, 0, 0)):
                K.box((0, .59, 1.795), (.285, .30, .44), "metal", .024)                 # breech in front of the cover
                box(K, (0, .55, 2.035), (.115, .20, .060), "worn", .012)
                with K.at(T(0, 0, PZ), rx(90)):                                        # local z = -y
                    K.revolve([(.120, -.46), (.120, -.36), (.148, -.35), (.148, -.275), (.104, -.265)]
                              + [q for i in range(3) for q in ((.104, -.205 + i * .110), (.128, -.190 + i * .110), (.128, -.140 + i * .110), (.104, -.125 + i * .110))]
                              + [(.104, .115), (.148, .125), (.148, .195), (.098, .205), (.098, .40)], "metal", 10, caps=False)
                    lay = lambda r, z, k=0.0: [(r * cos(radians(a)) * 1.02, r * sin(radians(a)), z + k * sin(radians(a))) for a in range(0, 360, 45)]
                    K.loft([lay(.098, .30), lay(.140, .335), lay(.146, .56, .02), lay(.146, .700, .085), lay(.138, .722, .085), lay(.096, .722, .085), lay(.084, .56, .0)],
                           ["barrel", "barrel", "barrel", "barrel", "barrel", "dark"], caps=(False, False))
                    K.ball((0, 0, .555), (.086, .086, .05), "redlens", 8, 3, half=True)
                    for a in (45, 135, 225, 315):
                        with K.at(rz(a)):
                            K.box((.143, 0, .470), (.022, .050, .200), "metal", 0)
                    for a in (0, 180):
                        with K.at(rz(a)):
                            K.box((.122, 0, .010), (.022, .056, .300), "metal", 0)
                K.cyl((0, .45, 1.560), (0, -.14, 1.600), .046, "barrel", n=8, bevel=.008)        # coolant pipe
                K.box((0, -.145, 1.655), (.085, .065, .150), "metal", 0)
                box(K, (0, 1.545, 1.77), (.150, .13, .40), "metal", .018, shut=True)
                C.hose(K, [(0, .50, 1.555), (0, .50, 1.26), (0, .76, 1.035), (0, 1.13, 1.005), (0, 1.44, 1.20), (0, 1.53, 1.60)], .068, "metal", 1.22, 2.7, 6)


# ---- hatch ------------------------------------------------------------------------------------------------------------------------
@part
def hatch(K):
    """Cupola with vision blocks, closed lid and two aerials: turns on the hatch bone."""
    with K.at(T(-.684, .932, 0)):
        K.revolve([(.520, 2.992), (.520, 3.020), (.470, 3.085), (.430, 3.098), (.405, 3.098), (.395, 3.075), (.30, 3.075)], "worn", 16)
        for M in radial(8, 22.5):
            with K.at(M):
                with K.at(T(.490, 0, 3.037), ry(90)):
                    box(K, (0, 0, 0), (.070, .190, .070), "panel", .012)
                    box(K, (0, 0, .040), (.034, .130, .012), "redlens" if abs(atan2(M[1][0], M[0][0]) + pi / 2) < .6 else "lens")
        with K.at(T(0, 0, 3.082)):
            hatch_lid(K, .392, n=12)
        with K.at(T(0, 0, 3.166)):
            star(K, .190, .085, h=.016)
    with K.at(T(-.935, 1.345, 0), rz(28)):
        K.box((0, 0, 3.045), (.23, .13, .13), "metal", .016)
        for x, z in ((-.045, 3.328), (.045, 3.377)):
            K.cyl((x, 0, 3.10), (x, 0, 3.175), .026, "metal", n=6, bevel=0)
            K.cyl((x, 0, 3.17), (x, 0, z), .0145, "barrel", n=6, bevel=.003)


@part
def runes(K):
    """Red marks down the shoulders and on the lamp hoods, as on the old hull, five a side."""
    for s, names in ((1, "cabea"), (-1, "ebacd")):
        for i, (k, y) in enumerate(zip(names, (-1.34, -.88, -.28, .20, .68))):
            with K.at(T(s * 1.655, y, 2.920), rz(180 + (-1) ** i * 9)):
                rune(K, k, .36)
        with K.at(T(s * 1.655, -2.0, 2.905), rz(180)):
            rune(K, "d" if s > 0 else "a", .30)


HULL = T(CX, 0, 0)
with K.at(HULL):
    with K.on("body"):
        for s in (-1, 1):
            with side(K, s):
                track(K)
    with K.on("predator_chassis"):
        tub(K)
        for s in (-1, 1):
            with side(K, s):
                wheels(K)
                side_wall(K)
                slab_armour(K)
                nose_and_tail(K)
                lamps(K)
                side_ornament(K)
                sponson_mount(K)
        with side(K, 1):
            ladder_door(K); nose_star(K)
        with side(K, -1):
            eye_door(K); nose_ring(K)
        ramp(K)
        front_deck(K)
        roof(K)
        rear(K)
        runes(K)
    with K.on("exaust"):
        stacks(K)
    for s, n, k in ((1, "left", "l"), (-1, "right", "r")):
        with side(K, s):
            with K.on(f"aim_horizontal_{n}"):
                sponson_sight(K)
            with K.on(f"aim_vertical_{n}"):
                sponson_axle(K)
            with K.on(f"land_raider_lascannons_{k}"):
                lascannons(K)
with K.on("aim_horizontal_main"):
    gun_ring(K)
with K.on("aim_vertical_main"):
    gun_axle(K)
with K.on("land_raider_heavybolters"):
    heavy_bolters(K)
with K.on("hb_barrels_1"):
    bolter_muzzles(K)
with K.on("aim_horizontal_hull"):
    hatch(K)
for n, (c, t) in sorted(MINE.items(), key=lambda a: -a[1][1]):
    print(f"NEW part {n:16s} {c:3d} x {t // c:5d} = {t}")
from grime import grime                                         # only the look "both" lets this through
grime(K, 1.25, lift=1.25, rusty=.75)
K.finish(tris=(8000, 34000))
