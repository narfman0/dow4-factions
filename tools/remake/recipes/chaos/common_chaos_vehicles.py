"""Shared parts of the Chaos vehicles on the Rhino hull (Predator first; Vindicator, Rhino and Land Raider can take them from here).

EVERY colour is in COLOURS below, one line per named material, sRGB 0-255. Another warband changes only the lines marked
"army" (armour, panel, worn, trim, emblem, daemon star); "neutral" lines (metal, tracks, rubber, glass, lamps) stay.
Stains and rubbed patches are worked out from `base` and `edge`, so they follow a new colour by themselves.

Axes: z up, the tank looks along -y, +x is the bone side called "left". Parts are written for +x and mirrored with side()."""
from kit import *
import common_chaos as C
from common_chaos import SIDE, nodes_mix, quad

#            kind       base             recess           edge (wear)      rough metal  clouding, mud near the ground, glow
COLOURS = {
    "armour": ("army",    (80, 79, 79),    (64, 63, 63),    (192, 189, 184), .46, .20, "worn", .75, 0),
    "panel":  ("army",    (62, 60, 59),    (50, 48, 48),    (148, 145, 141), .52, .20, "worn", .75, 0),
    "worn":   ("army",    (106, 105, 103), (82, 81, 80),    (214, 210, 204), .42, .25, "worn", .80, 0),
    "trim":   ("army",    (134, 131, 127), (102, 99, 96),   (228, 224, 218), .38, .30, "worn", .60, 0),
    "emblem": ("army",    (206, 154, 66),  (158, 108, 44),  (252, 216, 138), .34, .35, "tarnish", 0, 0),
    "star":   ("army",    (214, 208, 36),  (176, 160, 22),  (240, 236, 110), .42, .00, None, 0, .30),
    "belly":  ("neutral", (86, 84, 82),    (64, 62, 61),    (180, 176, 170), .50, .25, "worn", 0, 0),
    "metal":  ("neutral", (84, 81, 79),    (64, 61, 59),    (184, 179, 172), .42, .40, "worn", .25, 0),
    "barrel": ("neutral", (172, 168, 166), (134, 128, 124), (226, 222, 218), .34, .35, "worn", 0, 0),
    "optic":  ("neutral", (88, 70, 64),    (62, 48, 44),    (168, 146, 136), .48, .20, None, 0, 0),
    "dark":   ("neutral", (50, 48, 48),    (42, 40, 40),    (108, 104, 100), .60, .15, None, 0, 0),
    "track":  ("neutral", (150, 147, 150), (100, 97, 99),    (222, 220, 220), .44, .40, "worn", .12, 0),
    "rubber": ("neutral", (54, 53, 53),    (44, 43, 43),    (100, 98, 96),   .75, .00, None, 0, 0),
    "glass":  ("neutral", (216, 217, 218), (70, 72, 75),    (245, 248, 250), .12, .00, "streak", 0, .12),
    "lens":   ("neutral", (54, 58, 62),    (40, 42, 46),    (170, 178, 184), .12, .10, None, 0, 0),
    "redeye": ("neutral", (226, 70, 68),   (150, 22, 28),   (255, 180, 170), .25, .00, None, 0, .45),
    "redlens": ("neutral", (122, 36, 40),  (84, 18, 22),    (196, 96, 92),   .22, .00, None, 0, .06),
}
MUD = (132, 112, 84)


def materials(K, colours=None, s=2.6):
    """All named materials; `colours` = {name: tuple like above} replaces lines of the table (another warband)."""
    table = dict(COLOURS, **(colours or {}))

    def mix(a, b, t):
        return tuple(x + (y - x) * t for x, y in zip(a, b))

    def streaks(n, l, col, colour, size, lo, hi, share):
        co, mp, t, r, x = (n.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeMapRange", "ShaderNodeMix"))
        mp.inputs["Scale"].default_value = (1, .26, .36)
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value, t.inputs["Roughness"].default_value, t.inputs["Distortion"].default_value = size, 9, .66, .5
        l.new(co.outputs["Object"], mp.inputs["Vector"]); l.new(mp.outputs[0], t.inputs["Vector"])
        for i, v in enumerate((lo, hi, 0, share)):
            r.inputs[i + 1].default_value = v
        x.data_type = "RGBA"
        l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], x.inputs[0]); l.new(col, x.inputs[6])
        x.inputs[7].default_value = srgb(colour)
        return x.outputs[2]

    def pattern(base, low, edge, kind, mud):
        def f(n, l, c):
            if kind == "worn":
                c = nodes_mix(n, l, c, mix(base, low, 1.5), 1.0 * s, .50, .66, .55, 8, .6, .7)       # broad grime
                c = streaks(n, l, c, mix(base, edge, .55), 2.6 * s, .55, .72, .56)                    # rubbed bare, drawn out fore-and-aft and downwards
            elif kind == "tarnish":
                c = nodes_mix(n, l, c, low, 3.5 * s, .50, .62, .6, 10, .5, .75)
            elif kind == "streak":
                c = nodes_mix(n, l, c, low, 1.8 * s, .55, .62, .85, 3, 2.5, .5)
            if mud:
                co, sep, r, t, r2, m, x = (n.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeTexNoise",
                                                            "ShaderNodeMapRange", "ShaderNodeMath", "ShaderNodeMix"))
                l.new(co.outputs["Object"], sep.inputs[0]); l.new(co.outputs["Object"], t.inputs["Vector"])
                t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = 2.0 * s, 9
                for i, v in enumerate((.95, .25, 0, 1)):
                    r.inputs[i + 1].default_value = v
                for i, v in enumerate((.36, .60, .15, 1)):
                    r2.inputs[i + 1].default_value = v
                l.new(sep.outputs[2], r.inputs[0]); l.new(t.outputs[0], r2.inputs[0])
                m.operation, x.data_type = "MULTIPLY", "RGBA"
                l.new(r.outputs[0], m.inputs[0]); l.new(r2.outputs[0], m.inputs[1])
                k = n.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = mud
                l.new(m.outputs[0], k.inputs[0]); l.new(k.outputs[0], x.inputs[0]); l.new(c, x.inputs[6])
                x.inputs[7].default_value = srgb(MUD)
                c = x.outputs[2]
            return c
        return f
    for name, (_kind, base, low, edge, rough, metal, kind, mud, glow) in table.items():
        K.mat(name, base, low=low, high=edge, rough=rough, metal=metal, scale=.8 * s, glow=glow, dirt=0 if glow else .40, wear=1.0,
              extra=pattern(base, low, edge, kind, mud))


# ---- placing ----------------------------------------------------------------------------------------------------------
def side(K, s):
    """Parts written for +x; s = -1 puts them on the other side."""
    return K.at(scale(s, 1, 1))


def slab(K, poly, x0, x1, mat, bevel=.014):
    """Plate standing in the y-z plane, poly = (y, z) points, from x0 out to x1."""
    with K.at(SIDE):
        K.prism(poly, x0, x1, mat, bevel)


def bolts(K, pts, r=.022, mat="trim", normal=(0, 0, 1)):
    """Round-headed bolts, 16 triangles each."""
    C.studs(K, pts, r, mat, normal)


def rivet_strip(K, a, b, n, r=.022, mat="trim", normal=(0, 0, 1)):
    a, b = Vector(a), Vector(b)
    bolts(K, [a.lerp(b, i / max(n - 1, 1)) for i in range(n)], r, mat, normal)


def trim_edge(K, path, w=.035, mat="trim", up=(0, 0, 1)):
    """Raised chamfered strip along an edge: catches the light where the plate turns."""
    K.sweep(path, [(-w, -w * .6), (w, -w * .6), (w, w * .35), (w * .5, w * .85), (-w * .5, w * .85), (-w, w * .35)], mat, up=up)


def framed(K, outer, inner, h, sink, rim, field, cham=.02, under=.03):
    """Plate with a sunk field in the local xy plane, growing along +z; outer and inner have equally many points."""
    c = sum((Vector(p) for p in outer), Vector((0, 0))) / len(outer)
    grow = lambda P, d: [Vector(p) + (c - Vector(p)).normalized() * d for p in P]
    lay = lambda P, z: [(p[0], p[1], z) for p in P]
    m = sum((Vector(p) for p in inner), Vector((0, 0))) / len(inner)
    low = [Vector(p) + (m - Vector(p)).normalized() * cham * .7 for p in inner]
    K.loft([lay(outer, -under), lay(outer, h - cham), lay(grow(outer, cham * 1.4), h), lay(inner, h), lay(low, sink)], [rim] * 4, caps=(False, False))
    K.loft([lay(low, sink - .012), lay(low, sink + .001)], field)


def louvres(K, w, h, n, mat="panel", back="dark", depth=.03, tilt=35):
    """n slats over a dark field, local xy plane, +z out, slats along x."""
    K.box((0, 0, -.005), (w, h, .02), back, 0)
    for i in range(n):
        K.box((0, (i + .5) * h / n - h / 2, depth * .5), (w * .96, h / n * .62, .014), mat, 0, rot=rx(tilt))


# ---- ornament after the approved picture ------------------------------------------------------------------------------
def border(K, poly, x, d=.032, w=.024, mat="trim"):
    """Gold strip just inside the outline of an upright plate (poly = (y, z), its face at x)."""
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))
    P = inset(poly if a > 0 else poly[::-1], d)
    h = .016
    K.sweep([(x, p[0], p[1]) for p in P], [(-w, -.012), (w, -.012), (w, h * .5), (w * .5, h), (-w * .5, h), (-w, h * .5)], mat, closed=True, up=(1, 0, 0))


def mini_skull(K, c, s, face=(0, 0, 1), up=(0, 1, 0)):
    with K.at(aim(Vector(c), Vector(c) + Vector(face), up), scale(s)):
        half = [(0, .50), (.20, .47), (.35, .33), (.41, .12), (.38, -.08), (.27, -.17), (.25, -.36), (.17, -.48)]
        P = half + [(-x, y) for x, y in half[:0:-1]]
        ring_ = lambda k, z, j=1.0: [(x * k, .06 + (y - .06) * (k if y > -.1 else k * j), z) for x, y in P]
        K.loft([ring_(1, -.12), ring_(1.0, .14), ring_(.90, .30), ring_(.64, .42, 1.25), ring_(.28, .47, 1.9)], "bone")
        for x in (-1, 1):
            with K.at(T(x * .165, .02, 0), rz(-x * 12)):
                K.prism(ngon(6, .125, 30, 1.0, .88), .28, .452, "dark", 0)
            K.box((x * .27, -.105, .30), (.15, .055, .12), "bone", 0, rot=rz(x * 14))      # cheekbone
        K.prism([(-.055, -.205), (.055, -.205), (0, -.075)], .30, .490, "dark", 0)
        for x in (-.105, -.035, .035, .105):                     # gaps between the teeth
            K.box((x, -.375, .405), (.018, .13, .10), "dark", 0)


def seal(K, c, L=.34, w=.085, face=(1, 0, 0), up=(0, 0, 1)):
    """Wax seal with two strips of parchment."""
    with K.at(aim(Vector(c), Vector(c) + Vector(face), up)):
        for dx, a, q in ((-.018, 5, L), (.022, -7, L * .80)):
            with K.at(rz(a), T(dx, 0, 0)):
                K.loft([[(x * w * .5, -q * t, .012 + .014 * sin(t * 7 + dx * 40) + z) for x, z in ((-1, 0), (1, 0), (1, .012), (-1, .012))] for t in (0, .35, .7, 1)], "parch")
        K.revolve([(w * .58, 0), (w * .60, .030), (w * .40, .046), (w * .36, .038), (.004, .040)], "wax", 9)


# ---- running gear -----------------------------------------------------------------------------------------------------
TRACK = [(-2.44, 1.05), (-2.59, .93), (-2.655, .74), (-2.60, .54), (-2.40, .32), (-2.02, .0), (1.82, .0), (2.24, .28), (2.46, .50), (2.545, .72), (2.49, .92), (2.34, 1.06)]


def track_run(K, path=TRACK, x0=1.02, x1=1.485, pitch=.172):
    """Links along the outer line `path` (y, z), front top -> ground -> rear top. Links that face the viewer carry a chevron tread."""
    P = [Vector(p) for p in path]
    cx, w = (x0 + x1) / 2, x1 - x0
    inner = []
    for i, p in enumerate(P):                                   # belt, 7 cm inside the line
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        q = p - Vector((d.y, -d.x)) * .062
        inner.append((cx, q.x, q.y))
    K.sweep(inner, [(-.018, -w * .44), (.018, -w * .44), (.018, w * .44), (-.018, w * .44)], "rubber", up=(1, 0, 0))
    seg = [(b - a).length for a, b in zip(P, P[1:])]
    n = round(sum(seg) / pitch)
    for i in range(n):
        t = (i + .5) * sum(seg) / n
        k = 0
        while t > seg[k]:
            t -= seg[k]; k += 1
        c = P[k].lerp(P[k + 1], t / seg[k])
        d = (P[k + 1] - P[k]).normalized()
        o = Vector((0, d.y, -d.x))                                # outwards
        M = Matrix((Vector((-1, 0, 0)), Vector((0, d.x, d.y)), o)).transposed().to_4x4()
        shown = abs(c.y) > .10 or abs(c.x) > 2.2
        with K.at(Matrix.Translation((cx, c.x, c.y)) @ M):
            K.box((0, 0, -.040), (w, pitch * .84, .046), "track", 0)
            a, q = w * .36, pitch                                # V-shaped tread, end blocks (the inner ones only where they show)
            K.prism([(-a, -q * .30), (0, q * .02), (a, -q * .30), (a, -q * .06), (0, q * .27), (-a, -q * .06)], -.02, .008, "track", 0)
            for e in (-1, 1) if shown else (-1,):
                K.box((e * w * .455, q * .10, -.052), (w * .11, q * .62, .115), "metal", 0)


def road_wheel(K, y, z, r, x0=1.07, x1=1.43, n=12, mat="metal"):
    with K.at(T(x0, y, z), ry(90)):
        w = x1 - x0
        K.revolve([(r, 0, "rubber"), (r, w, "rubber"), (r * .78, w, "rubber"), (r * .74, w - .05), (r * .32, w - .05), (r * .26, w + .012)], mat, n)


def running_gear(K):
    """Track, six road wheels, idler and sprocket of the +x side."""
    track_run(K)
    for i in range(6):
        road_wheel(K, -1.72 + i * .66, .315, .245, n=9)
    road_wheel(K, -2.20, .66, .36, n=11)
    road_wheel(K, 2.08, .68, .36, n=11)


# ---- fittings ---------------------------------------------------------------------------------------------------------
def periscope(K, c, w=.23, d=.24, h=.18, mat="optic", lens="redlens"):
    """Sight block looking along -y: sloped back, hooded lens."""
    with K.at(T(*c)):
        slab(K, [(-d / 2, -.02), (-d / 2, h), (-d * .05, h), (d / 2, h * .30), (d / 2, -.02)], -w / 2, w / 2, mat, .012)
        K.box((0, -d / 2 - .012, h - .014), (w * 1.02, .06, .028), mat, 0)
        K.box((0, -d / 2 - .002, h * .50), (w * .74, .022, h * .56), lens, 0)
        for s in (-1, 1):
            K.box((s * w * .46, -d / 2 - .010, h * .48), (w * .09, .05, h * .86), mat, 0)


def disc_star(K, r=.40, z=0.0, points=8):
    """Round plate with a raised rim and the eight arrows (the deck emblem)."""
    with K.at(T(0, 0, z)):
        K.revolve([(r, -.03), (r, .034), (r * .95, .052), (r * .83, .052), (r * .79, .020), (r * .79, .016, "panel"), (.01, .016, "panel")], "emblem", 32)
        for q, M in enumerate(radial(points, 90)):
            with K.at(M, T(r * .10, 0, .012 + q * .0006)):
                C.arrow3(K, r * .665, r * .385, h=.026, ridge=.022, neck=.60, stem=.30, mat="emblem")
        K.revolve([(r * .19, .01), (r * .19, .046), (r * .11, .064), (.005, .066)], "emblem", 10)


def daemon_star(K, r=.265, h=.022):
    """Painted-on look of the old deck star: nine yellow points round a black eye with a slit."""
    K.prism([(q * cos(radians(20 * k + 90)), q * sin(radians(20 * k + 90))) for k in range(18) for q in [r if k % 2 == 0 else r * .56]], -.012, h, "star", 0)
    K.revolve([(r * .50, h - .01), (r * .50, h + .010), (r * .44, h + .016)], "dark", 16, sy=.50)
    K.revolve([(r * .30, h + .01), (r * .30, h + .022), (r * .24, h + .028)], "star", 12, sy=.58)
    K.ball((0, 0, h + .026), (r * .065, r * .16, .012), "dark", 8, 4)


def arrow_star(K, long=.315, short=.165, h=.030):
    """The free-standing star of the gun shield: two long arrows across, six short ones; local xy plane, +z out."""
    for k in range(8):
        L, w = (long, .118) if k % 4 == 0 else (short * (1.08 if k % 2 == 0 else 1.0), .080)
        with K.at(rz(45 * k), T(.018, 0, k * .0005)):
            C.arrow3(K, L - .018, w, h=h, ridge=.016, neck=.74 if k % 4 == 0 else .62, stem=.30, mat="emblem")
    K.ball((0, 0, h), (.044, .044, .040), "emblem", 10, 5)


def skull_badge(K, c, s, face=(0, 0, 1), up=(0, 1, 0)):
    """Small gold skull on a rayed plate."""
    c, f = Vector(c), Vector(face).normalized()
    with K.at(aim(c, c + f, up)):
        K.prism([(q * cos(radians(30 * k + 15)), q * sin(radians(30 * k + 15))) for k in range(12) for q in [s * (.66 if k % 2 == 0 else .50)]], -.01, .016, "emblem", 0)
    C.skull(K, c + f * .020, s * 1.05, face, "emblem", up)


def hub_rosette(K, y, z, x, r=.13):
    """Gold cap over a track axle."""
    with K.at(T(x, y, z), ry(90)):
        K.revolve([(r, -.03), (r, .018), (r * .86, .030), (r * .66, .016), (r * .44, .020), (r * .36, .048), (.005, .056)], "emblem", 14)
        for M in radial(6):
            with K.at(M):
                K.box((r * .74, 0, .022), (r * .22, r * .26, .03), "emblem", 0)


def head_lamp(K, x=1.20, y0=-1.36, y1=-1.84, z0=1.585, z1=1.885, w=.46):
    """Square lamp housing on the track guard, open to the front."""
    t, m = .045, (y0 + y1) / 2
    slab(K, [(y0, z1), (y1, z1), (y1, z1 - t), (y0, z1 - t)], x - w / 2, x + w / 2, "armour", .010)
    for s in (-1, 1):
        a, b = sorted((x + s * w / 2, x + s * (w / 2 - t)))
        slab(K, [(y0, z1 - .012), (y1 + .012, z1 - .012), (y1 + .012, z0), (y1 + .10, z0 - .05), (y0, z1 - .10)], a, b, "armour", 0)
    K.box((x, y1 + .045, z0 + .008), (w - .02, .085, .04), "armour", 0)
    K.box((x, y1 + .21, (z0 + z1) / 2), (w - t * 1.6, .05, z1 - z0 - .02), "dark", 0)
    with K.at(T(x, y1 + .185, (z0 + z1) / 2 + .005), rx(90)):
        K.revolve([(.112, 0), (.112, .075), (.092, .085), (.080, .045, "dark")], "metal", 12)
        K.ball((0, 0, .035), (.080, .080, .055), "glass", 10, 4, half=True)
        for q in (-.05, 0, .05):
            K.box((q, 0, .098), (.011, .20, .012), "metal", 0)
    for s in (-1, 1):                                           # ribbed leads either side of the lamp
        for i in range(3):
            K.box((x + s * (.135 + i * .022), y1 + .16, (z0 + z1) / 2 - .01), (.011, .05, .15), "metal", 0)


def exhaust(K, y, hw=.235, x0=1.52, x1=1.770, z0=.56, z1=1.90):
    """Armoured stack on the hull side: closed shaft, three slots round the head, capped pipe with a domed cowl on top."""
    def col(a, b, d, mat, bevel=.012):
        q = hw - d
        P = [(x0, y - q), (x1 - .09, y - q), (x1 - d, y - q + .10), (x1 - d, y + q - .10), (x1 - .09, y + q), (x0, y + q)]
        K.prism(P, a, b, mat, bevel)
    col(z0, 1.36, 0, "armour", .016)
    col(1.35, 1.75, .045, "dark", 0)
    for i in range(3):
        col(1.425 + i * .105, 1.480 + i * .105, .004, "armour", 0)
    col(1.735, z1, 0, "armour", .016)
    K.box((x1 - .010, y, 1.555), (.035, .085, .40), "armour", 0)     # post over the slots
    with K.at(aim((x1, y, .93), (x1 + 1, y, .93))):
        framed(K, rect(.27, .62), rect(.20, .55), .020, .004, "trim", "panel", .008)
    bolts(K, [(x1 + .020, y + a, b) for a in (-.117, .117) for b in (.64, 1.22)], .012, "emblem", (1, 0, 0))
    if y < 0:
        seal(K, (x1 + .006, y, 1.045), .33, .088)
        mini_skull(K, (x1 + .006, y, 1.145), .115, (1, 0, 0), (0, 0, 1))
    with K.at(T(1.585, y, z1)):
        K.revolve([(.122, -.02), (.122, .018), (.098, .030), (.098, .058), (.076, .062, "dark"), (.076, .086, "dark"), (.100, .090), (.100, .132), (.074, .172), (.005, .192)], "metal", 10)


def hinge_block(K, x, y, z):
    K.box((x, y, z + .03), (.075, .15, .075), "metal", .012)
    K.box((x, y, z + .008), (.13, .09, .03), "metal", 0)


def hatch_lid(K, r=.385, z=0.0, n=8, mat="worn"):
    """Closed eight-sided lid: stepped rim, slightly domed in flat fields, two strap hinges."""
    with K.at(T(0, 0, z)):
        K.revolve([(r, -.05), (r, .030), (r * .93, .050), (r * .80, .050), (r * .77, .038), (r * .36, .072), (r * .32, .088), (.01, .094)], mat, n)
        for s in (-1, 1):
            K.box((s * r * .98, 0, .050), (.17, .155, .034), "armour", .008)
            bolts(K, [(s * r * .98 + a, b, .066) for a, b in ((-.045, .045), (.045, .045), (0, -.045))], .014, "metal")


def grille(K, w, d, z, nx=3, bars=5):
    """Engine cover: nx framed fields, each with crossed bars over a dark well."""
    for i in range(nx):
        x = (i - (nx - 1) / 2) * w / nx
        a, b = w / nx * .5 - .012, d / 2
        with K.at(T(x, 0, z)):
            framed(K, [(-a, -b), (a, -b), (a, b), (-a, b)], [(-a + .035, -b + .035), (a - .035, -b + .035), (a - .035, b - .035), (-a + .035, b - .035)], .035, .006, "metal", "dark", .010)
            for s in (-1, 1):
                for k in range(bars):
                    y = (k + .5) / bars * (2 * b - .07) - b + .035
                    K.box((0, y, .020 + s * .004), (2 * a - .062, .018, .012), "metal", 0, rot=rz(s * 16))


# ---- hull -------------------------------------------------------------------------------------------------------------
def rhino_hull(K, door=True):
    """Body of the Rhino family without deck fittings: tub, track guards, glacis with vision slits, bumper, flanks, rear ramp."""
    slab(K, [(-1.46, 1.87), (-2.20, 1.15), (-2.20, .45), (-1.95, .30), (1.98, .30), (2.12, .62), (2.22, 1.31), (2.31, 1.74), (2.31, 1.87)], -.97, .97, "armour", .018)
    K.box((0, .02, .305), (1.93, 3.88, .05), "belly", .02)        # underside: what the player sees of the overturned wreck (death_2)
    for y, h in ((-1.15, 1.1), (.15, 1.3), (1.38, .95)):
        K.box((0, y, .275), (1.45, h, .025), "belly", 0)
        bolts(K, [(a, y + b * (h / 2 - .08), .262) for a in (-.64, .64) for b in (-1, 1)], .030, "trim", (0, 0, -1))
    for s in (-1, 1):
        with side(K, s):
            flank(K, door)
    glacis(K)
    bumper(K)
    rear_ramp(K)


def glacis(K):
    M, _a, _b, _L = quad((-.85, -2.20, 1.15), (.85, -2.20, 1.15), (-.85, -1.46, 1.87), (.85, -1.46, 1.87))
    with K.at(M):
        for s in (-1, 1):                                       # two vision slits in one heavy frame
            x0, x1 = sorted((s * .004, s * .81))
            i0, i1 = sorted((s * .135, s * .665))
            out, mid = [(x0, .53), (x1, .53), (x1, .975), (x0, .975)], [(x0 + .045, .575), (x1 - .045, .575), (x1 - .045, .930), (x0 + .045, .930)]
            framed(K, out, mid, .115, .088, "trim", "armour", .014)
            with K.at(T(0, 0, .086)):
                framed(K, [(i0 - .045, .612), (i1 + .045, .612), (i1 + .045, .880), (i0 - .045, .880)], [(i0, .655), (i1, .655), (i1, .835), (i0, .835)], .032, .008, "trim", "glass", .010, under=.01)
            bolts(K, [(x, y, .116) for x in (x0 + .022, x1 - .022) for y in (.555, .95)], .013, "emblem")
            K.box((s * .88, .90, .05), (.10, .12, .12), "metal", 0)
            rivet_strip(K, (s * .93, .10, .004), (s * .93, .78, .004), 4)
        K.box((0, .275, .008), (1.70, .40, .050), "armour", .014)
        with K.at(T(0, .275, .030)):                            # the star on the nose
            for k in range(8):
                with K.at(rz(45 * k + 90), T(.012, 0, k * .0005)):
                    C.arrow3(K, .165, .070, h=.022, ridge=.012, neck=.66, stem=.32, mat="emblem")
            K.ball((0, 0, .020), (.032, .032, .026), "emblem", 8, 4)


def bumper(K):
    nose = [(-2.20, 1.12), (-2.325, 1.05), (-2.395, .93), (-2.42, .80), (-2.415, .66), (-2.37, .52), (-2.27, .41), (-2.13, .33), (-1.95, .30)]
    slab(K, nose + [(-1.90, .45), (-2.05, 1.10)], -.965, .965, "worn", .012)
    lip = [(-2.17, 1.10), (-2.335, 1.035), (-2.355, 1.075), (-2.305, 1.155), (-2.20, 1.205)]
    for a, b in ((-.965, -.80),):                  # upper edge, cut away for the tow point
        slab(K, lip, a, b, "trim", .010)
    slab(K, [(-2.17, 1.10), (-2.34, 1.03), (-2.365, 1.045), (-2.235, 1.205), (-2.20, 1.205)], -.15, .935, "armour", 0)
    Q, _a, _b, L = quad((-.15, -2.400, 1.030), (.935, -2.400, 1.030), (-.15, -2.262, 1.214), (.935, -2.262, 1.214))
    with K.at(Q):                                               # engraved plaque with a skull
        h, o = .5425, .075
        out = [(-h + .05, 0), (h - .05, 0), (h, .05), (h, L - .05), (h - .05, L), (-h + .05, L), (-h, L - .05), (-h, .05)]
        framed(K, out, [(x * (h - .040) / h, L / 2 + (y - L / 2) * (L / 2 - .038) / (L / 2)) for x, y in out], .030, .004, "trim", "dark", .008, under=.05)
        for e in (-1, 1):
            K.sweep([(e * .10, L * .5, .008), (e * .27, L * .58, .008), (e * .45, L * .46, .008)], [(-.010, -.01), (.010, -.01), (0, .012)], "metal")
            for i in range(5):
                for v in (-1, 1):
                    with K.at(T(e * (.13 + i * .068), L * .53, .006), rz(v * 38 if e > 0 else 180 - v * 38)):
                        K.prism([(0, -.010), (.050, -.018), (.088, 0), (.050, .018), (0, .010)], -.01, .010, "metal", 0)
        bolts(K, [(x, L / 2, .030) for x in (-h + .022, h - .022)], .012, "emblem")
        mini_skull(K, (0, L * .50, .016), .125)
    for s in (-1, 1):
        bolts(K, [(s * .90, -2.405, .88), (s * .90, -2.405, .62)], .024, "trim", (0, -1, 0))
        bolts(K, [(s * .24, -2.41, .88), (s * .24, -2.405, .62)], .020, "trim", (0, -1, 0))


def rear_ramp(K):
    M, _a, _b, L = quad((.90, 2.12, .62), (-.90, 2.12, .62), (.90, 2.235, 1.42), (-.90, 2.235, 1.42))
    with K.at(M):
        for i in range(3):
            K.box((0, .14 + i * .262, .008), (1.66, .235, .07), "armour" if i != 1 else "panel", .018)
        for s in (-1, 1):
            K.box((s * .86, L / 2, .02), (.085, L, .09), "armour", 0)
            rivet_strip(K, (s * .86, .08, .066), (s * .86, L - .08, .066), 4)
    K.box((0, 2.30, 1.815), (1.96, .07, .13), "trim", .018)
    for i in range(7):                                          # row of blunt lugs under the rim
        K.box(((i - 3) * .252, 2.345, 1.575), (.145, .17, .135), "worn", .024, rot=rx(-8), taper=.86)


def side_armour(K, door=True):
    """Fields, riveted plates, skirt, stacks and door of the +x side."""
    # sunk fields of the side
    slab(K, [(-2.40, .98), (-2.17, 1.24), (-1.80, 1.50), (-1.25, 1.50), (-1.25, .45), (-2.25, .45)], 1.48, 1.560, "panel", 0)
    slab(K, [(-2.02, 1.10), (-1.80, 1.27), (-1.55, 1.05), (-1.53, .68), (-1.93, .68), (-2.02, .84)], 1.55, 1.580, "panel", .010)
    bolts(K, [(1.580, y, z) for y, z in ((-1.96, 1.07), (-1.62, 1.03), (-1.60, .75), (-1.90, .75))], .017, "trim", (1, 0, 0))
    slab(K, [(1.25, 1.50), (1.84, 1.50), (2.22, 1.15), (2.22, .45), (1.25, .45)], 1.48, 1.560, "panel", 0)
    with K.at(SIDE, T(1.70, .82, 1.562)):
        louvres(K, .26, .30, 4, "armour", "dark", .03, -35)
    # side armour, three centimetres to ten proud of the fields
    slab(K, [(-1.27, 1.87), (-1.345, 1.87), (-1.83, 1.515), (-1.83, 1.455), (-1.45, 1.135), (-1.45, .55), (-1.27, .55)], 1.50, 1.645, "armour", .014)
    slab(K, [(1.31, 1.87), (1.545, 1.87), (1.905, 1.555), (1.905, 1.48), (1.50, 1.14), (1.50, .55), (1.31, .55)], 1.50, 1.645, "armour", .014)
    border(K, [(-1.27, 1.87), (-1.345, 1.87), (-1.83, 1.515), (-1.83, 1.455), (-1.45, 1.135), (-1.45, .55), (-1.27, .55)], 1.645)
    border(K, [(1.31, 1.87), (1.545, 1.87), (1.905, 1.555), (1.905, 1.48), (1.50, 1.14), (1.50, .55), (1.31, .55)], 1.645)
    seal(K, (1.652, -1.475, 1.575), .30, .080)
    for y in (-.82, .55):
        slab(K, [(y, .55), (y + .27 - .06 * (y < 0), .55), (y + .27 - .06 * (y < 0), 1.87), (y, 1.87)], 1.46, 1.640, "armour", .014)
    bolts(K, [(1.648, y, z) for y, z in ((-1.37, 1.79), (-1.74, 1.50), (-1.36, 1.10), (-1.36, .64), (1.43, 1.79), (1.82, 1.50), (1.41, 1.12), (1.41, .64),
                                         (-.72, 1.79), (-.72, .64), (.68, 1.79), (.68, .64))], .023, "trim", (1, 0, 0))
    slab(K, [(-2.18, 1.262), (-2.50, 1.045), (-2.50, .64), (-2.19, .36), (-1.97, .57), (-1.98, .76), (-2.11, .90), (-2.11, 1.20)], 1.55, 1.660, "worn", .014)
    slab(K, [(2.16, 1.305), (1.89, 1.11), (1.89, .36), (2.05, .36), (2.30, .60), (2.30, 1.15)], 1.55, 1.650, "worn", .014)
    bolts(K, [(1.662, y, z) for y, z in ((-2.20, 1.18), (-2.42, 1.00), (-2.19, .88), (-2.06, .66), (-2.19, .46))], .022, "trim", (1, 0, 0))
    bolts(K, [(1.652, y, z) for y, z in ((2.14, 1.20), (1.96, 1.05), (1.96, .46), (2.23, 1.08))], .022, "trim", (1, 0, 0))
    border(K, [(-2.18, 1.262), (-2.50, 1.045), (-2.50, .64), (-2.19, .36), (-1.97, .57), (-1.98, .76), (-2.11, .90), (-2.11, 1.20)], 1.660, .028, .020)
    border(K, [(2.16, 1.305), (1.89, 1.11), (1.89, .36), (2.05, .36), (2.30, .60), (2.30, 1.15)], 1.650, .028, .020)
    hub_rosette(K, -2.33, .67, 1.665, .135)
    hub_rosette(K, 2.13, .68, 1.655, .12)
    # skirt
    for a, b in ((-2.06, -1.285), (-1.27, -.625), (-.61, .555), (.57, 1.285), (1.30, 1.955)):
        P = [(a, .31), (b, .31), (b, .54), (a, .54)]
        if a < -2: P = [(a + .12, .31), (b, .31), (b, .54), (a + .05, .54), (a - .06, .45)]
        if b > 1.9: P = [(a, .31), (b - .12, .31), (b + .02, .42), (b - .05, .54), (a, .54)]
        slab(K, P, 1.50, 1.665, "worn", 0)
        rivet_strip(K, (1.667, a + .09 + .08 * (a < -2), .365), (1.667, b - .09 - .08 * (b > 1.9), .365), 3, .020, "trim", (1, 0, 0))
    slab(K, [(-.33, .36), (.27, .36), (.27, .56), (.19, .63), (-.25, .63), (-.33, .56)], 1.62, 1.700, "armour", 0)
    border(K, [(-.33, .36), (.27, .36), (.27, .56), (.19, .63), (-.25, .63), (-.33, .56)], 1.700, .022, .016)
    bolts(K, [(1.702, y, z) for y in (-.26, .20) for z in (.42, .55)], .020, "metal", (1, 0, 0))
    for y in (-1.06, 1.085):
        exhaust(K, y)
    if door:                                                    # planked door, 14 cm inside the frame
        slab(K, [(-.63, .45), (.57, .45), (.57, 1.87), (-.63, 1.87)], 1.43, 1.485, "panel", 0)
        for i in range(6):
            slab(K, [(-.58, .58 + i * .175), (.52, .58 + i * .175), (.52, .735 + i * .175), (-.58, .735 + i * .175)], 1.47, 1.515, "panel", 0)
        for y in (-.53, .47):
            slab(K, [(y - .04, .56), (y + .04, .56), (y + .04, 1.60), (y - .04, 1.60)], 1.47, 1.545, "metal", 0)
        slab(K, [(-.625, 1.64), (.565, 1.64), (.565, 1.865), (-.625, 1.865)], 1.44, 1.60, "armour", .010)


def flank(K, door=True):
    """One side: track guard with lamps' slope, riveted side armour round a sunk field, two exhaust stacks, sunk door, skirt."""
    slab(K, [(-1.34, 1.862), (-1.80, 1.50), (-2.12, 1.25), (-2.12, 1.10), (2.12, 1.10), (2.14, 1.27), (1.88, 1.54), (1.54, 1.862)], .95, 1.47, "armour", .012)
    for a, b in ((-1.335, -1.215), (-1.185, .095), (.125, 1.445), (1.475, 1.545)):       # deck plates
        K.box((1.245, (a + b) / 2, 1.868), (.50, b - a, .042), "armour", .012 if b - a > .5 else 0)
    trim_edge(K, [(1.530, -1.35, 1.862), (1.530, 1.55, 1.862)], .042, "trim")
    hinge_block(K, 1.39, -1.20, 1.885); hinge_block(K, 1.39, 1.46, 1.885)
    bolts(K, [(x, y, 1.889) for x in (1.05, 1.40) for y in (.045, .175)] + [(1.05, y, 1.889) for y in (-1.13, 1.39)], .020)
    # sloping guards: front with two steps, rear
    M, _a, _b, L = quad((1.0, -2.12, 1.25), (1.52, -2.12, 1.25), (1.0, -1.36, 1.845), (1.52, -1.36, 1.845))
    with K.at(M):
        K.box((.0, .18, .010), (.50, .32, .04), "armour", .012)
        bolts(K, [(a, b, .030) for a in (-.20, .20) for b in (.065, .295)], .016)
        mini_skull(K, (0, .185, .030), .150)
    M, _a, _b, L = quad((1.52, 2.14, 1.27), (1.0, 2.14, 1.27), (1.52, 1.56, 1.845), (1.0, 1.56, 1.845))
    with K.at(M):
        K.box((0, .18, .010), (.50, .30, .04), "armour", .012)
        K.box((0, .55, .010), (.50, .38, .04), "panel", .012)
    cap = [(-2.04, 1.12), (-2.05, 1.19), (-2.19, 1.250), (-2.48, 1.07), (-2.515, 1.03), (-2.515, .955), (-2.465, .955), (-2.46, 1.01), (-2.18, 1.165)]
    slab(K, cap, .985, 1.575, "worn", .012)
    slab(K, [(-2.11, 1.22), (-2.195, 1.275), (-2.255, 1.235), (-2.17, 1.18)], .978, 1.585, "trim", 0)
    K.sweep([(1.560, -2.14, 1.205), (1.560, -2.19, 1.225), (1.560, -2.475, 1.045), (1.560, -2.49, .965)], [(-.020, -.03), (.024, -.03), (.024, .020), (-.020, .020)], "trim", up=(1, 0, 0))
    slab(K, [(2.02, 1.20), (2.04, 1.28), (2.17, 1.335), (2.30, 1.19), (2.335, 1.14), (2.335, .99), (2.285, .99), (2.28, 1.12), (2.15, 1.26)], .985, 1.570, "worn", .012)
    slab(K, [(-2.50, 1.02), (-2.19, 1.22), (-2.02, 1.16), (-2.02, .95), (-2.30, .78), (-2.48, .88)], .955, .990, "panel", 0)
    slab(K, [(2.33, 1.14), (2.17, 1.31), (2.02, 1.22), (2.02, .95), (2.2, .8), (2.31, .95)], .955, .990, "panel", 0)
    with K.at(T(-.05, 0, 0)):
        side_armour(K, door)
    head_lamp(K)


# ---- sponson ----------------------------------------------------------------------------------------------------------
def sponson_arm(K, x=1.984, y=-.018):
    """Fixed bracket and turntable under the shelf, so nothing hangs in the air when the sponson turns."""
    K.box(((1.47 + x) / 2, y, 1.645), (x - 1.47, .36, .075), "metal", .014)
    with K.at(T(x, y, 0)):
        K.revolve([(.16, 1.60), (.23, 1.625), (.23, 1.660), (.19, 1.668)], "metal", 12)


def sponson_ring(K, x=1.984, y=-.018):
    """Upper half of the turntable: turns with the shelf (yaw bone)."""
    with K.at(T(x, y, 0)):
        K.revolve([(.20, 1.664), (.215, 1.672), (.215, 1.700)], "metal", 12)


def sponson_post(K, x=1.984, y=-.018):
    """Pintle the gun hangs on (pitch bone)."""
    K.cyl((x, y, 1.50), (x, y, 1.69), .085, "optic", n=8, bevel=0)
    K.cyl((x, y, 1.555), (x, y, 1.585), .125, "metal", n=10, bevel=.01)


def sponson_shelf(K):
    """Armoured shelf over the gun with two braces and the red-eyed sight box."""
    P = [(1.53, -.57), (1.935, -.57), (2.12, -.39), (2.12, .39), (1.935, .57), (1.53, .57)]
    K.prism(P, 1.690, 1.775, "worn", .016)
    K.prism([(1.60, -.54), (1.92, -.54), (2.09, -.375), (2.09, .375), (1.92, .54), (1.60, .54)], 1.765, 1.80, "armour", .010)
    trim_edge(K, [(1.62, -.555, 1.80), (1.928, -.555, 1.80), (2.105, -.383, 1.80), (2.105, .383, 1.80), (1.928, .555, 1.80), (1.62, .555, 1.80)], .022, "trim")
    for y in (-.40, .40):                                       # braces up to the deck edge
        with K.at(T(0, y, 0), rx(90)):
            K.prism([(1.52, 1.78), (1.96, 1.78), (1.93, 1.825), (1.62, 1.925), (1.52, 1.925)], -.075, .075, "trim", .012)
    K.box((2.045, .005, 1.915), (.285, .40, .245), "armour", .020)
    K.box((2.045, .005, 2.040), (.235, .34, .018), "panel", 0)
    K.box((2.045, -.205, 1.915), (.235, .030, .195), "dark", 0)
    with K.at(T(2.045, -.215, 1.915), rx(90)):
        K.revolve([(.088, -.01), (.088, .030), (.070, .036), (.066, .012, "dark")], "metal", 14)
        K.ball((0, 0, .008), (.066, .066, .040), "redeye", 10, 4, half=True)


def heavy_bolter(K):
    """Gun hanging on sponson_post(): ribbed cover, receiver, magazine, belt. Barrel: heavy_bolter_barrel()."""
    with K.at(rx(90)):                                          # local (x, z), extruded from rear (-) to front (+)
        sec = [(1.83, 1.13), (1.83, 1.49), (1.89, 1.55), (2.09, 1.55), (2.20, 1.49), (2.245, 1.40), (2.245, 1.13)]
        K.prism(sec, -.28, .44, "armour", .016)
        big = [(1.822, 1.16), (1.822, 1.495), (1.885, 1.562), (2.095, 1.562), (2.210, 1.50), (2.258, 1.405), (2.258, 1.16)]
        K.prism(big, .36, .405, "trim", .008)
        K.prism(big, -.245, -.20, "trim", .008)
        pass
    mini_skull(K, (2.252, -.383, 1.255), .125, (1, 0, 0), (0, 0, 1))
    with K.at(rx(90)):
        K.prism([(1.87, .95), (1.87, 1.15), (2.225, 1.15), (2.225, .95)], -.36, .18, "metal", 0)             # lower receiver
        K.prism([(1.90, 1.05), (1.90, 1.40), (2.215, 1.40), (2.215, 1.05)], -.385, -.25, "worn", .016)           # breech
        K.prism([(1.95, 1.04), (1.95, 1.34), (2.215, 1.34), (2.215, 1.04)], .16, .60, "metal", .014)            # front receiver
        K.prism([(1.99, 1.33), (1.99, 1.385), (2.17, 1.385), (2.17, 1.33)], .42, .59, "worn", .008)
    for i in range(4):
        K.box((2.224, .10 - i * .055, 1.04), (.022, .028, .15), "metal", 0)
        K.box((2.222, -.28 - i * .060, 1.19), (.024, .030, .16), "metal", 0)
    for i in range(3):
        K.box((2.250, .17 - i * .05, 1.33), (.016, .024, .13), "dark", 0)
    K.cyl((2.13, -.46, 1.42), (2.13, -.60, 1.42), .032, "barrel", n=8, bevel=.006)
    K.box((2.125, -.33, .965), (.15, .24, .14), "metal", .012)                                                  # feed block
    C.hose(K, [(2.125, -.33, .93), (2.11, -.335, .775), (1.985, -.34, .712), (1.87, -.335, .80), (1.855, -.30, .97)], .050, "metal", 1.25, 1.7, 7)


def heavy_bolter_barrel(K, x=2.103, z=1.196, y1=-.792):
    with K.at(T(x, y1, z), rx(-90)):                              # local z runs back into the gun
        K.revolve([(.068, .10, "dark"), (.076, .004, "barrel"), (.092, -.002, "barrel"), (.118, .012, "barrel"), (.122, .09), (.100, .115), (.070, .125), (.070, .30)], "metal", 6, start=30)
        for M in radial(6, 30):
            with K.at(M):
                K.box((.105, 0, .165), (.022, .030, .10), "metal", 0)


def watch(K, scope):
    """Triangle tally per part function of this file; print it with C.show_tally(K, result)."""
    import sys
    C.LOW = True                                                # four-sided bolts
    count, wrap = C.tally(K, None)
    me = sys.modules[__name__]
    for f in ("running_gear", "glacis", "bumper", "rear_ramp", "side_armour", "head_lamp", "sponson_shelf", "heavy_bolter", "heavy_bolter_barrel", "disc_star", "daemon_star", "arrow_star",
              "skull_badge", "periscope", "hatch_lid", "grille", "bolts"):
        g = wrap(f, getattr(me, f))
        setattr(me, f, g)
        if f in scope:
            scope[f] = g
    return count
