"""Chaos Rhino: the Rhino hull with gold edging, star doors, roof hatch, trophy racks, spiked ram bar and the horned gunner.
Same place, size and bones as the old model. Running gear, track links, arrows, star and small fittings come from common_chaos_vehicles.py;
flank, glacis, rear, stacks and lamps are this recipe's own versions (the old Rhino differs there from the Predator)."""
import common_chaos_vehicles as V
from common_chaos_vehicles import *

#                kind       base             recess           edge             rough metal clouding, mud, glow
for _n in ("armour", "panel", "worn", "trim"):                   # the old Rhino is clean: a third of the Predator's mud
    COLOURS[_n] = COLOURS[_n][:7] + (.25,) + COLOURS[_n][8:]
COLOURS.update({
    "gold":    ("army",    (194, 150, 78),  (138, 98, 50),   (252, 222, 156), .33, .40, "tarnish", 0, 0),
    "relief":  ("army",    (84, 82, 81),    (56, 54, 54),    (172, 168, 162), .44, .25, "worn", .20, 0),
    "black":   ("army",    (52, 50, 51),    (38, 36, 37),    (138, 134, 130), .36, .20, None, 0, 0),
    "steel":   ("neutral", (158, 156, 153), (104, 101, 98),  (232, 230, 226), .36, .45, "worn", 0, 0),
    "blood":   ("neutral", (120, 72, 61),   (84, 46, 39),    (196, 140, 124), .36, .20, "tarnish", 0, 0),
    "gore":    ("neutral", (132, 66, 57),   (190, 174, 167),   (230, 222, 218), .34, .40, "tarnish", 0, 0),
    "skull":   ("neutral", (172, 162, 153), (112, 98, 91),   (226, 218, 208), .60, .00, "tarnish", 0, 0),
    "horn":    ("neutral", (202, 180, 144), (140, 104, 72),  (240, 228, 204), .50, .00, None, 0, 0),
    "horntip": ("neutral", (104, 58, 43),   (66, 36, 28),    (158, 104, 82),  .45, .00, None, 0, 0),
    "wood":    ("neutral", (116, 88, 68),   (72, 52, 41),    (170, 138, 110), .75, .00, None, 0, 0),
    "pole":    ("neutral", (74, 60, 53),    (48, 39, 35),    (128, 108, 96),  .65, .00, None, 0, 0),
    "hornrib": ("neutral", (146, 106, 74),  (100, 66, 46),   (206, 170, 130), .55, .00, None, 0, 0),
    "copper":  ("neutral", (132, 88, 55),   (82, 50, 31),    (214, 162, 112), .38, .40, None, 0, 0),
})

K = Kit("chaos", "rhino")
materials(K)
import os, minipaint as MP
if os.environ.get("LOOK", "mini") != "grime":                    # miniature look: names of this recipe only
    for _n, _c, _m, _r in (("spike", (62, 62, 67), .6, .36), ("stain", (74, 14, 14), .25, .30), ("trophy", (186, 164, 124), 0., .6)):
        MP.paint(K, _n, MP.derive(_c), _m, _r)
else:
    for _n, _c in (("spike", (84, 84, 90)), ("stain", (110, 40, 36)), ("trophy", (172, 162, 153))):
        K.mat(_n, _c)
count = watch(K, globals())
MINE = {}


def engrave(name, size=3.7, rings=2.0, depth=.012, dark=.62):
    """Chased scrollwork: spirals packed side by side, in the relief map and as darker ground between the raised lines."""
    m = bpy.data.materials[name]
    n, l = m.node_tree.nodes, m.node_tree.links
    b, bu = n["Principled BSDF"], next(x for x in n if x.type == "BUMP")

    def math_(op, a, c=None, e=None):
        x = n.new("ShaderNodeMath"); x.operation = op
        for i, v in enumerate((a, c, e)):
            if v is None: continue
            if hasattr(v, "is_output"): l.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[0]
    co, no, sep, com, vo, sub, s2 = (n.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeSeparateXYZ", "ShaderNodeCombineXYZ", "ShaderNodeTexVoronoi", "ShaderNodeVectorMath", "ShaderNodeSeparateXYZ"))
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 5, 1
    l.new(co.outputs["Object"], sep.inputs[0]); l.new(co.outputs["Object"], no.inputs["Vector"])
    x, y, z = sep.outputs
    wob = math_("MULTIPLY", no.outputs[0], .10)
    l.new(math_("ADD", math_("ADD", x, z), wob), com.inputs[0])              # flat pattern that lies well on deck, sides and glacis alike
    l.new(math_("ADD", math_("MULTIPLY_ADD", z, .8, y), wob), com.inputs[1])
    vo.voronoi_dimensions, vo.inputs["Scale"].default_value = "2D", size
    l.new(com.outputs[0], vo.inputs["Vector"])
    sub.operation = "SUBTRACT"
    l.new(com.outputs[0], sub.inputs[0]); l.new(vo.outputs["Position"], sub.inputs[1]); l.new(sub.outputs[0], s2.inputs[0])
    turn = math_("ARCTAN2", s2.outputs[1], s2.outputs[0])
    ph = math_("ADD", math_("MULTIPLY", vo.outputs["Distance"], rings * 2 * pi / .55), turn)
    r = n.new("ShaderNodeMapRange")
    for i, v in enumerate((-.30, .55, 0, 1)):
        r.inputs[i + 1].default_value = v
    l.new(math_("SINE", ph), r.inputs[0])
    l.new(math_("MULTIPLY_ADD", bu.inputs["Height"].links[0].from_socket, .15, r.outputs[0]), bu.inputs["Height"])
    bu.inputs["Distance"].default_value, bu.inputs["Strength"].default_value = depth, .9
    mx, k = n.new("ShaderNodeMix"), n.new("ShaderNodeMapRange")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    k.inputs[3].default_value, k.inputs[4].default_value = dark, 0
    l.new(r.outputs[0], k.inputs[0]); l.new(k.outputs[0], mx.inputs[0]); l.new(b.inputs["Base Color"].links[0].from_socket, mx.inputs[6])
    mx.inputs[7].default_value = (.25, .24, .24, 1)
    l.new(mx.outputs[2], b.inputs["Base Color"])


engrave("relief")


def part(f, shut=False):
    """Triangles per function of this recipe, printed at the end; shut = closed undersides (parts that stand free)."""
    def g(*a, **k):
        global OPEN
        n0, OPEN = len(K.bm.faces), not shut
        f(*a, **k)
        K.bm.faces.ensure_lookup_table()
        c = MINE.setdefault(f.__name__, [0, 0]); c[0] += 1; c[1] += sum(len(K.bm.faces[i].verts) - 2 for i in range(n0, len(K.bm.faces)))
    return g


def free(f):
    return part(f, True)


# ---- lean shapes: chamfer only on the far side (+z of the local frame, outwards on slabs), half the triangles of the kit's ------------
OPEN = True                                                     # undersides left out: for plates that lie on the hull; part(..., shut=True) keeps them


def prism(K, P, z0, z1, mat, bevel=0):
    if bevel <= 0:
        return K.prism(P, z0, z1, mat, 0)
    P = [Vector(p[:2]) for p in P]
    if sum(a.x * c.y - c.x * a.y for a, c in zip(P, P[1:] + P[:1])) < 0:
        P = P[::-1]
    Q = inset(P, bevel)
    K.loft([[(p.x, p.y, z0) for p in P], [(p.x, p.y, z1 - bevel) for p in P], [(p.x, p.y, z1) for p in Q]], mat, caps=(not OPEN, True))


def box(K, c, size, mat, bevel=0, rot=None, taper=1.0):
    if bevel <= 0:
        return K.box(c, size, mat, 0, rot=rot, taper=taper)
    w, d, h = (q / 2 for q in size)
    with K.at(Matrix.Translation(c) @ (rot or Matrix())):
        lay = lambda q, z, b=0: [(x * (w * q - b), y * (d * q - b), z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        K.loft([lay(1, -h), lay(taper, h - bevel), lay(taper, h, bevel)], mat, caps=(not OPEN, True))


def slab(K, poly, x0, x1, mat, bevel=0):
    """Plate in the y-z plane from x0 out to x1, chamfered outside."""
    with K.at(SIDE):
        prism(K, poly, x0, x1, mat, bevel)


def nails(K, pts, r=.022, mat="trim", normal=(0, 0, 1)):
    """Four-sided nail heads, 4 triangles each."""
    for q in pts:
        with K.at(aim(q, Vector(q) + Vector(normal))):
            K.emit([(r, 0, -.006), (0, r, -.006), (-r, 0, -.006), (0, -r, -.006), (0, 0, r * .75)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], mat)


def nail_strip(K, a, b, n, r=.022, mat="trim", normal=(0, 0, 1)):
    a, b = Vector(a), Vector(b)
    nails(K, [a.lerp(b, i / max(n - 1, 1)) for i in range(n)], r, mat, normal)


# ---- ornament of the miniature look --------------------------------------------------------------------------------------
def rim(K, P, w=.022, h=.018, mat="gold", d=None):
    """Raised gold strip just inside a closed outline of the local xy plane."""
    Q = inset(P, w / 2 if d is None else d)
    K.sweep([(q[0], q[1], 0) for q in Q], [(-w / 2, -.012), (w / 2, -.012), (w / 2, h * .5), (w * .2, h), (-w * .2, h), (-w / 2, h * .5)], mat, closed=True)


def chased(K, w, h, n, r=.022, t=.011, mat="gold"):
    """Engraved gold band, w long along x: rim, dark ground, a running tendril with a bud in every bend."""
    rim(K, rect(w, h), r, .020, mat)
    K.box((0, 0, -.004), (w - r, h - r, .014), "dark", 0)
    a, b = w / 2 - r - .006, (h / 2 - r) * .62
    N = n * 5
    K.sweep([(-a + 2 * a * i / N, b * sin(pi * n * i / N), .002) for i in range(N + 1)], [(-t, 0), (t, 0), (0, .015)], mat)
    for k in range(n):
        x, y = -a + 2 * a * (k + .5) / n, -b * .72 * (1 if k % 2 == 0 else -1)
        q, v = a / n * .62, b * .62
        K.emit([(x - q, y, 0), (x, y - v, 0), (x + q, y, 0), (x, y + v, 0), (x, y, .014)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], mat)


def corners(K, P, d, r=.014, mat="gold", z=.016):
    """Rivets on the corners of an outline (local xy plane)."""
    nails(K, [(q[0], q[1], z) for q in inset(P, d)], r, mat)


def trophy(K, c, s, face, up=(0, 0, 1)):
    """Skull seen from all sides: round cranium behind the carved face of the small ornament skulls."""
    with K.at(aim(Vector(c), Vector(c) + Vector(face), up), scale(s)):
        K.ball((0, .15, -.06), (.405, .37, .44), "trophy", 9, 5)
        half = [(0, .44), (.20, .41), (.345, .28), (.40, .10), (.37, -.08), (.27, -.18), (.24, -.36), (.16, -.49)]
        P = half + [(-x, y) for x, y in half[:0:-1]]
        ring_ = lambda k, z, j=1.0: [(x * k, .06 + (y - .06) * (k if y > -.1 else k * j), z) for x, y in P]
        K.loft([ring_(.86, -.10), ring_(1.0, .12), ring_(.90, .29), ring_(.62, .41, 1.28)], "trophy")
        for x in (-1, 1):
            with K.at(T(x * .165, .01, 0), rz(-x * 12)):
                K.prism(ngon(6, .128, 30, 1.0, .88), .26, .445, "dark", 0)
            K.box((x * .27, -.115, .29), (.15, .055, .12), "trophy", 0, rot=rz(x * 14))
        K.prism([(-.055, -.215), (.055, -.215), (0, -.085)], .30, .450, "dark", 0)
        for x in (-.07, 0, .07):
            K.box((x, -.385, .385), (.022, .14, .10), "dark", 0)


# ---- small shapes -----------------------------------------------------------------------------------------------------
def fang(K, L, w, h=.022, mat="gold", bolt=False):
    """Flat ridged thorn from the origin along +x in the local xy plane, 10 triangles."""
    a, e = w / 2, h * .45
    K.emit([(0, -a, -.02), (0, a, -.02), (L, 0, -.02), (0, -a, e), (0, a, e), (L, 0, e * .6), (0, 0, h)],
           [(0, 1, 2), (0, 2, 5, 3), (2, 1, 4, 5), (1, 0, 3, 6, 4), (3, 5, 6), (5, 4, 6)], mat)
    if bolt:
        nails(K, [(L * .16, 0, h * .8)], w * .13, mat)


def wall(K, x=1.578):
    """Local frame on the +x side wall: local x = y, local y = z, local z = outwards."""
    return K.at(SIDE, T(0, 0, x))


def arrow(K, L, w, h=.022, ridge=.018, neck=.6, stem=.34, mat="gold"):
    """C.arrow3() without underside and top bevel: 23 triangles."""
    a, n0, b = w * stem * .5, L * neck, L * (neck - .13)
    P = [(0, -a), (n0, -a), (b, -w * .5), (L, 0), (b, w * .5), (n0, a), (0, a)]
    V = [(x, y, -.03) for x, y in P] + [(x, y, h * .55) for x, y in P] + [(0, 0, h + ridge * .6), (n0, 0, h + ridge)]
    K.emit(V, [(i, (i + 1) % 7, (i + 1) % 7 + 7, i + 7) for i in range(7)] + [(7, 8, 15, 14), (8, 9, 15), (9, 10, 15), (10, 11, 15), (11, 12, 15), (12, 13, 14, 15), (13, 7, 14)], mat)


def face_skull(K, s, mat="gold", dark="dark"):
    """Skull plaque for the doors, s high, looking along +z, up = +y: one skin from the jaw over the cheekbones to the brow, sunk eyes, nose, teeth."""
    half = [(.17, -.50), (.21, -.28), (.37, -.18), (.42, .06), (.37, .32), (.21, .47)]
    P = half + [(0, .51)] + [(-x, y) for x, y in half[::-1]]
    lay = lambda k, z, c=.04: [(x * k, c + (y - c) * (k * .35 + .65 if y < 0 else k), z * (.80 if y < -.25 else 1)) for x, y in P]
    with K.at(scale(s)):
        K.loft([lay(1, -.10), lay(1, .10), lay(.88, .24), lay(.60, .33)], mat)
        K.ball((0, .215, .215), (.335, .25, .20), mat, 9, 3, half=True)         # forehead
        for q in (-1, 1):
            with K.at(T(q * .175, -.035, .262), ry(q * 22), rz(q * 14)):
                K.prism([(-.115, .065), (-.095, -.085), (.060, -.105), (.120, -.015), (.110, .060)] if q > 0 else [(.115, .065), (.110, .060), (.095, -.085), (-.060, -.105), (-.120, -.015), (-.110, .060)][:1] + [(.095, -.085), (-.060, -.105), (-.120, -.015), (-.110, .060)], -.05, .035, dark, 0)
            K.box((q * .165, .062, .315), (.25, .060, .09), mat, 0, rot=rz(q * 13))          # brow
        K.prism([(-.050, -.235), (.050, -.235), (0, -.10)], .24, .345, dark, 0)
        for x in (-.095, 0, .095):
            K.box((x, -.405, .245), (.026, .135, .06), dark, 0)


def skull_star(K, arrows, s, lift=.0):
    """Eight arrows (angle, length) round a skull s high, local xy plane."""
    for q, (a, L) in enumerate(arrows):
        with K.at(rz(a), T(s * .26, 0, q * .0006)):
            arrow(K, L - s * .26, .115, h=.022, ridge=.018, neck=.52, stem=.36, mat="gold")
            nails(K, [((L - s * .26) * .56, 0, .038)], .013, "gold")
    with K.at(T(0, s * .02, lift)):
        face_skull(K, s)


def pole(K, a, b, head=.15, r=.020, hr=.040):
    """Trophy spear from a to its tip b: dark shaft, four-sided gold head."""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    with K.at(aim(a, b, (1, 0, 0)), rz(45)):
        K.revolve([(r, 0), (r, L - head)], "pole", 4)
        K.revolve([(hr, L - head), (.002, L)], "gold", 4)


# ---- hull -------------------------------------------------------------------------------------------------------------
@free
def tub(K):
    slab(K, [(-1.456, 1.87), (-2.43, .82), (-2.43, .75), (-2.19, .32), (1.99, .32), (2.10, .42), (2.21, 1.31), (2.30, 1.74), (2.30, 1.87)], -.957, .957, "armour", .016)
    box(K, (0, -.05, .318), (1.89, 3.90, .04), "belly", .016)     # underside: what the player sees of the overturned wreck (death_2)
    for y, h in ((-1.25, 1.1), (.05, 1.3), (1.28, .95)):
        box(K, (0, y, .292), (1.45, h, .025), "belly", 0)
        nails(K, [(a, y + b * (h / 2 - .08), .279) for a in (-.64, .64) for b in (-1, 1)], .030, "trim", (0, 0, -1))


@part
def front(K):
    M, _a, _b, L = quad((-.85, -2.43, .82), (.85, -2.43, .82), (-.85, -1.456, 1.87), (.85, -1.456, 1.87))
    with K.at(M):
        box(K, (0, .67, .004), (1.86, .56, .030), "panel", .008)
        P = [(-.94, -.005), (.94, -.005), (.94, .475), (-.185, .475), (-.255, .355), (-.765, .355), (-.835, .475), (-.94, .475)]
        prism(K, P, -.02, .050, "armour", .014)
        nails(K, [(x, y, .051) for x in (-.90, .90) for y in (.42, .055)] + [(-.14, .42, .051), (.38, .42, .051)], .020, "gold")
        prism(K, rect(1.704, .42, 0, 1.135), -.02, .060, "armour", .014)
        for s in (-1, 1):                                       # vision slits: outer gold frame, sunk field, inner gold frame round dark glass
            x0, x1 = sorted((s * .030, s * .800))
            i0, i1 = sorted((s * .150, s * .680))
            at4 = lambda d: [(x0 + d, .948 + d), (x1 - d, .948 + d), (x1 - d, 1.326 - d), (x0 + d, 1.326 - d)]
            framed(K, at4(0), at4(.042), .122, .092, "gold", "armour", .012)
            with K.at(T(0, 0, .090)):
                framed(K, [(i0 - .034, 1.018), (i1 + .034, 1.018), (i1 + .034, 1.256), (i0 - .034, 1.256)], [(i0, 1.052), (i1, 1.052), (i1, 1.222), (i0, 1.222)], .034, .008, "gold", "glass", .010, under=.01)
            nails(K, [(a, y, .123) for a in (x0 + .021, (x0 + x1) / 2, x1 - .021) for y in (.969, 1.305)], .012, "gold")
            box(K, (s * .895, 1.345, .045), (.075, .13, .12), "metal", .012)
            box(K, (s * .895, 1.215, .020), (.055, .16, .05), "dark", 0)
        with K.at(T(-.510, .590, .020)):
            arrow_star_gold(K)
        with K.at(T(0, .186, .050)):
            plaque(K)
    # lower face
    M, _a, _b, L = quad((-.94, -2.19, .32), (.94, -2.19, .32), (-.94, -2.43, .75), (.94, -2.43, .75))
    with K.at(M):
        box(K, (0, L / 2, .012), (.62, .19, .04), "metal", .012)
        box(K, (0, L / 2, .020), (.50, .10, .035), "dark", 0)
        for s in (-1, 1):
            box(K, (s * .66, L / 2, .010), (.50, .34, .04), "panel", .012)


def plaque(K, w=1.10, h=.245):
    """Engraved name plate of the nose: gold rim, laurel either side of a skull."""
    a, b, c = w / 2, h / 2, .045
    P = [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)]
    prism(K, inset(P, .012), -.02, .006, "dark", 0)
    rim(K, P, .036, .034)
    for e in (-1, 1):
        K.sweep([(e * .11, 0, .008), (e * .29, .014, .008), (e * .485, -.008, .008)], [(-.010, -.01), (.010, -.01), (0, .014)], "gold")
        for i in range(5):
            for v in (-1, 1):
                with K.at(T(e * (.135 + i * .070), .006, .006), rz(v * 38 if e > 0 else 180 - v * 38)):
                    K.emit([(0, 0, 0), (.046, -.021, 0), (.098, 0, 0), (.046, .021, 0), (.046, 0, .018)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], "metal")
    nails(K, [(x, 0, .034) for x in (-a + .018, a - .018)] + [(x, y, .034) for x in (-.33, .33) for y in (-b + .018, b - .018)], .012, "gold")
    V.mini_skull(K, (0, -.002, .018), .165)


def arrow_star_gold(K):
    for k in range(8):
        L = (.265, .235, .205, .235)[k % 4]
        with K.at(rz((0, 40, 90, 140)[k % 4] + 180 * (k // 4)), T(.010, 0, k * .0005)):
            arrow(K, L - .01, .088, h=.022, ridge=.014, neck=.68, stem=.34, mat="gold")
    K.ball((0, 0, .020), (.036, .036, .030), "gold", 8, 3, half=True)


@free
def ram(K):
    """Spiked bar in front of the nose."""
    for s in (-1, 1):
        box(K, (s * .540, -2.595, .697), (.072, .40, .165), "metal", .010)
        box(K, (s * .540, -2.43, .697), (.16, .05, .24), "metal", .012)
    box(K, (0, -2.805, .697), (2.19, .072, .185), "steel", .012)
    for x, tip in ((-1.065, -3.47), (-.540, -3.515), (0, -3.56), (.540, -3.515), (1.065, -3.47)):
        box(K, (x, -2.812, .697), (.105, .100, .215), "metal", .010)
        nails(K, [(x + q, -2.843, .697) for q in (-.095, .095) if abs(x + q) < 1.08], .022, "metal", (0, -1, 0))
        box(K, (x, -2.92, .697), (.050, .17, .165), "steel", 0)
        sec = lambda y, t, b, w: [(x, y, t), (x + w, y, t - (t - b) * .32), (x + w, y, b + (t - b) * .32), (x, y, b), (x - w, y, b + (t - b) * .32), (x - w, y, t - (t - b) * .32)]
        m, f = -3.0 + (tip + 3.0) * .36, .46
        c = m + (tip - m) * f                                   # only the point is stained
        K.loft([sec(-2.975, .79, .605, .020), sec(-2.995, .847, .549, .034), sec(m, .795, .600, .029), sec(c, .795 + (.700 - .795) * f, .600 + (.694 - .600) * f, .029 - .027 * f), sec(tip, .700, .694, .002)], ["spike", "spike", "spike", "stain"])


@part
def rear(K):
    M, _a, _b, L = quad((.90, 2.10, .42), (-.90, 2.10, .42), (.90, 2.285, 1.75), (-.90, 2.285, 1.75))
    with K.at(M):
        box(K, (0, .285, .008), (1.66, .56, .060), "armour", .016)
        box(K, (0, .735, .002), (1.66, .310, .040), "panel", 0)
        box(K, (0, 1.115, .008), (1.66, .42, .060), "armour", .016)
        for s in (-1, 1):
            box(K, (s * .893, L / 2, .018), (.100, L - .03, .085), "panel", .014)
            box(K, (s * .893, .10, .055), (.085, .07, .05), "metal", .010)
            nail_strip(K, (s * .893, .24, .061), (s * .893, 1.27, .061), 4, .020, "gold")
        nails(K, [(a, y, .039) for a in (-.76, -.40, .40, .76) for y in (.075, .495, .965, 1.265)], .018, "gold")
        V.seal(K, (-.58, 1.235, .038), .30, .090, (0, 0, 1), (0, 1, 0))
        prism(K, [(-.13, 1.135), (.13, 1.135), (.07, 1.01), (-.07, 1.01)], .02, .055, "dark", .008)
        box(K, (0, 1.080, .055), (.060, .10, .03), "metal", 0)
        with K.at(T(0, .733, .040)):
            skull_star(K, [(0, .440), (35, .385), (90, .330), (145, .385), (180, .440), (-145, .370), (-90, .330), (-35, .370)], .30)
    box(K, (0, 2.288, 1.825), (1.914, .050, .100), "trim", .014)
    nail_strip(K, (-.86, 2.288, 1.875), (.86, 2.288, 1.875), 8, .015, "gold")
    for i in range(7):                                          # blunt lugs under the rim, the outer two larger
        w, h = (.150, .150) if i in (0, 6) else (.132, .118)
        box(K, ((i - 3) * .255, 2.355, 1.685 - h * .1), (w, .13, h), "worn", .018, rot=rx(-90), taper=.72)


# ---- flanks, written for +x -------------------------------------------------------------------------------------------
def oct_(y0, y1, z0, z1, c):
    return [(y0 + c, z0), (y1 - c, z0), (y1, z0 + c), (y1, z1 - c), (y1 - c, z1), (y0 + c, z1), (y0, z1 - c), (y0, z0 + c)]


@part
def door(K):
    """Star door in its gold frame."""
    slab(K, [(-.665, .46), (.625, .46), (.625, 1.80), (-.665, 1.80)], 1.47, 1.545, "panel", 0)
    with wall(K, 1.545):                                         # stepped steel surround with bolt blocks
        framed(K, oct_(-.640, .612, .470, 1.775, .115), oct_(-.583, .555, .523, 1.725, .100), .030, .002, "worn", "dark", .010)
        for y in (-.632, .604):
            for z in (1.53, .66):
                box(K, (y, z, .020), (.055, .17, .05), "metal", .008)
                box(K, (y, z, .040), (.030, .07, .03), "dark", 0)
        framed(K, oct_(-.588, .560, .518, 1.730, .102), oct_(-.546, .518, .560, 1.688, .088), .062, .016, "gold", "panel", .010)
        for z in (1.262, 1.030):                                  # thorns on the frame
            for y, d in ((-.550, 0), (.522, 180)):
                with K.at(T(y, z, .030), rz(d)):
                    fang(K, .165, .072, .026, bolt=True)
        for y in (-.232, -.014, .204):
            with K.at(T(y, .560, .030), rz(90)):
                fang(K, .165, .066, .026, bolt=True)
        for y in (-.345, -.006, .322):                            # three gold lugs, they stick out over the deck edge
            box(K, (y, 1.680, .060), (.135, .085, .09), "gold", .014, taper=.84)
        for y in (-.475, -.365, .338, .448):                      # prongs at the foot
            box(K, (y, .480, .040), (.036, .100, .05), "gold", .008)
        for y in (-.455, .445):                                   # lock boxes
            box(K, (y, 1.435, .022), (.115, .235, .045), "panel", .010)
            box(K, (y, 1.480, .046), (.060, .060, .02), "dark", 0)
        with K.at(T(-.405, .700, .020)):
            louvres(K, .235, .185, 3, "panel", "dark", .022, -35)
        with K.at(T(-.014, 1.130, .020)):
            skull_star(K, [(0, .445), (37, .400), (90, .345), (143, .400), (180, .445), (-143, .385), (-90, .330), (-37, .385)], .295, .010)


@part
def stack(K, y):
    """Armoured exhaust on the side: tapered foot, slotted head under a gold cap, drum with a meat hook, capped pipe on top."""
    hw, x0, x1 = .239, 1.47, 1.718

    def col(z, d=0.0, x=x1, c=.085):
        q = hw - d
        return [(x0, y - q, z), (x - d - c, y - q, z), (x - d, y - q + c, z), (x - d, y + q - c, z), (x - d - c, y + q, z), (x0, y + q, z)]
    K.loft([col(.545, .01, 1.622, .05), col(.60, 0, 1.630, .05), col(.915), col(1.350), col(1.372, .012)], "armour")
    K.loft([col(1.36, .050), col(1.74, .050)], "dark")
    for z in (1.445, 1.530, 1.615):
        K.loft([col(z, .003), col(z + .045, .003)], "armour")
    K.loft([col(1.700), col(1.795)], "armour")
    K.loft([col(1.785, -.016), col(1.872, -.016), col(1.892, .004)], "gold")
    K.loft([col(1.880, .036), col(1.905, .042)], "armour")
    box(K, (x1 - .012, y, 1.54), (.045, .135, .36), "armour", 0)
    for q in (-.155, 0, .155):                                   # thorns under the cap
        with K.at(T(x1 - .030 if q else x1 + .002, y + q * 1.28, 1.792), rz(q * 290), ry(90)):
            fang(K, .095 if q else .110, .080, .024)
    with K.at(T(1.495, y, 0)):                                    # pipe
        K.revolve([(.106, 1.89), (.106, 1.926), (.082, 1.930, "dark"), (.082, 1.950, "dark"), (.106, 1.954), (.106, 2.014), (.070, 2.062)], "metal", 8, start=22.5)
        box(K, (.0, 0, 1.94), (.222, .050, .06), "metal", 0)
    # drum and hook
    with K.at(T(1.760, y - .184, 1.255), rx(-90)):
        K.revolve([(.094, 0), (.118, .020), (.118, .070), (.104, .078), (.104, .290), (.118, .298), (.118, .348), (.094, .368)], "metal", 8)
    H = [(1.728, 1.20), (1.728, .715), (1.845, .612), (1.968, .700), (1.956, .930), (1.915, .752), (1.846, .712), (1.806, .760), (1.806, 1.20)]
    with K.at(T(0, y, 0), rx(90)):
        prism(K, H, -.042, .042, "steel", 0)


def guard_plate(K, x, y, w, h, z):
    """Sloping plate of a track guard with its gold border."""
    with K.at(T(x, y, 0)):
        box(K, (0, 0, z - .025), (w, h, .050), "armour", .008)
        with K.at(T(0, 0, z)):
            rim(K, rect(w, h), .026, .018, d=.030)
            corners(K, rect(w, h), .030, .012)


@part
def flank(K):
    """One side without door and stacks: guards, gold-edged plates round chased fields, skirt, deck edge."""
    slab(K, [(-1.36, 1.862), (-1.795, 1.530), (-1.835, 1.455), (-2.25, 1.165), (-2.25, 1.02), (2.12, 1.02), (2.15, 1.27), (1.90, 1.46), (1.88, 1.58), (1.58, 1.862)], .95, 1.505, "armour", .010)
    # chased fields of the side
    slab(K, [(-2.27, 1.175), (-1.80, 1.475), (-1.43, 1.15), (-1.43, .53), (-2.0, .53), (-2.13, .80)], 1.47, 1.540, "panel", 0)
    slab(K, [(1.86, 1.50), (2.21, 1.315), (1.93, 1.03), (1.93, .52), (1.49, .52), (1.49, 1.13)], 1.47, 1.540, "panel", 0)
    slab(K, [(-2.04, 1.10), (-1.80, 1.275), (-1.56, 1.065), (-1.53, .66), (-1.90, .66), (-2.04, .85)], 1.53, 1.562, "panel", .010)
    nails(K, [(1.562, y, z) for y, z in ((-1.975, 1.075), (-1.62, 1.030), (-1.59, .72), (-1.885, .72))], .016, "gold", (1, 0, 0))
    with wall(K, 1.540):
        with K.at(T(1.705, .870, .006)):
            louvres(K, .300, .245, 3, "panel", "dark", .030, -35)
    # plates, four centimetres proud
    fr = [(-1.285, 1.862), (-1.366, 1.862), (-1.824, 1.525), (-1.824, 1.448), (-1.452, 1.124), (-1.452, .545), (-1.285, .545)]
    bk = [(1.340, 1.862), (1.586, 1.862), (1.90, 1.60), (1.90, 1.473), (1.51, 1.100), (1.51, .530), (1.340, .530)]
    for P in (fr, bk):
        slab(K, P, 1.49, 1.585, "armour", .014)
        V.border(K, P, 1.585, .030, .020, "gold")
        ccw = P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]
        with wall(K, 1.601):
            corners(K, ccw, .030, .012, z=0)
    for a, b in ((-.818, -.655), (.615, .872)):
        slab(K, [(a, .53), (b, .53), (b, 1.81), (a, 1.81)], 1.47, 1.575, "panel", .010)
    nails(K, [(1.578, y, z) for y, z in ((-.735, .60), (.745, .60), (-.735, 1.20), (.745, 1.20), (.745, 1.74), (-.735, 1.74))], .020, "gold", (1, 0, 0))
    slab(K, [(-2.255, 1.205), (-2.50, 1.040), (-2.50, .60), (-2.072, .31), (-1.965, .31), (-1.965, .715), (-2.105, .835), (-2.105, 1.03)], 1.48, 1.590, "armour", .012)
    slab(K, [(2.190, 1.325), (2.308, 1.185), (2.308, .600), (1.945, .31), (1.905, .31), (1.905, 1.058)], 1.48, 1.590, "armour", .012)
    nails(K, [(1.592, y, z) for y, z in ((-2.14, 1.01), (-2.14, .83), (1.955, 1.02))], .020, "gold", (1, 0, 0))
    for y, z in ((-2.285, .675), (2.115, .655)):                  # axle caps
        with K.at(T(1.588, y, z), ry(90)):
            K.revolve([(.135, -.02), (.135, .016), (.105, .030), (.092, .018), (.060, .056)], "metal", 9)
    # skirt with its gold edge, gaps where the links show
    slab(K, [(-2.03, .345), (1.95, .345), (1.95, .535), (-2.03, .535)], 1.47, 1.595, "panel", .010)
    for a, b in ((-2.075, -1.545), (-1.415, -.600), (-.460, .255), (.390, 1.150), (1.285, 1.950)):
        slab(K, [(a, .272), (b, .272), (b, .362), (a, .362)], 1.48, 1.618, "gold", .010)
        m = 2
        nail_strip(K, (1.619, a + .10, .318), (1.619, b - .10, .318), m, .015, "gold", (1, 0, 0))
    with wall(K, 1.600):
        for y, d in ((-1.86, .095), (-1.02, .075), (.78, .075), (1.62, .085)):
            with K.at(T(y, .355, 0), rz(90)):
                fang(K, d, .080, .024)
    with wall(K, 1.596):                                         # vent in the skirt under the door
        box(K, (-.018, .450, .0), (.185, .115, .03), "metal", .008)
        for i in range(3):
            box(K, ((i - 1) * .046 - .018, .450, .015), (.022, .085, .02), "dark", 0)
    # gold on the corners
    fs = [(-2.385, 1.120), (-2.520, 1.046), (-2.520, .585), (-2.060, .272), (-2.030, .362), (-2.420, .630), (-2.420, 1.060)]
    rs = [(2.235, 1.270), (2.326, 1.185), (2.326, .585), (1.945, .272), (1.925, .362), (2.228, .632), (2.228, 1.170)]
    for P in (fs, rs):
        slab(K, P, 1.475, 1.618, "gold", .010)
    nails(K, [(1.620, y, z) for y, z in ((-2.470, .98), (-2.470, .66), (-2.25, .455), (2.277, 1.12), (2.277, .68), (2.10, .445))], .015, "gold", (1, 0, 0))
    with wall(K, 1.598):
        for y, z, a, L in ((-2.420, .850, 0, .120), (-2.17, .455, 56, .110), (2.230, .865, 180, .120), (2.03, .440, 130, .105)):
            with K.at(T(y, z, 0), rz(a)):
                fang(K, L, .090, .026)
    # frame round the track, front and rear
    K.box((1.285, -2.480, 1.045), (.680, .100, .088), "gold", 0)
    for P in (fs, rs):                                           # the same edge on the inside of the track
        slab(K, P, .957, 1.018, "gold", 0)
    K.box((1.285, 2.285, 1.172), (.680, .100, .120), "gold", 0)
    nail_strip(K, (1.06, 2.336, 1.185), (1.52, 2.336, 1.185), 4, .016, "gold", (0, 1, 0))
    box(K, (1.25, -2.30, .93), (.44, .05, .22), "dark", 0)
    box(K, (1.25, 2.14, .93), (.44, .05, .30), "dark", 0)
    slab(K, [(-2.230, 1.240), (-2.480, 1.085), (-2.480, 1.050), (-2.20, 1.050)], .958, 1.560, "armour", .012)
    slab(K, [(2.135, 1.350), (2.300, 1.222), (2.300, 1.170), (2.08, 1.17)], .958, 1.560, "armour", .012)
    M, _a, _b, L = quad((.96, -2.480, 1.085), (1.59, -2.480, 1.085), (.96, -2.230, 1.240), (1.59, -2.230, 1.240))
    with K.at(M):
        for x in (-.205, .180):
            with K.at(T(x, -.01, .002), rz(90)):
                fang(K, .135, .110, .030, bolt=True)
    # sloping guards: chased plate, step under the lamp
    M, _a, _b, L = quad((1.0, -2.245, 1.185), (1.48, -2.245, 1.185), (1.0, -1.840, 1.465), (1.48, -1.840, 1.465))
    with K.at(M):
        guard_plate(K, -.01, L / 2, .50, L - .02, .021)
    box(K, (1.235, -1.800, 1.485), (.54, .080, .085), "worn", .012)
    M, _a, _b, L = quad((1.50, 1.895, 1.580), (1.0, 1.895, 1.580), (1.50, 1.585, 1.862), (1.0, 1.585, 1.862))
    with K.at(M):
        guard_plate(K, 0, L / 2, .50, L - .03, .028)
    M, _a, _b, L = quad((1.50, 2.13, 1.300), (1.0, 2.13, 1.300), (1.50, 1.905, 1.465), (1.0, 1.905, 1.465))
    with K.at(M):
        box(K, (0, L / 2, .004), (.49, L - .02, .030), "panel", 0)
        nails(K, [(x, y, .019) for x in (-.20, .20) for y in (.05, L - .05)], .016, "gold")
    # deck of the guard and its gold edge with inward thorns
    for a, b in ((-1.350, -1.290), (-1.262, .075), (.105, 1.425), (1.455, 1.570)):
        box(K, (1.255, (a + b) / 2, 1.866), (.590, b - a, .046), "armour", .010 if b - a > .5 else 0)
    slab(K, [(-.805, 1.790), (.862, 1.790), (.862, 1.892), (-.805, 1.892)], 1.545, 1.608, "gold", .012)
    nail_strip(K, (1.610, -.70, 1.842), (1.614, .76, 1.842), 6, .016, "gold", (1, 0, 0))
    with wall(K, 1.586):
        for y in (-.735, .790):
            with K.at(T(y, 1.796, 0), rz(-90)):
                fang(K, .095, .080, .024)
    with K.at(T(1.486, .028, 1.889), rz(90)):                     # engraved band along the deck edge, the thorns grow out of it
        chased(K, 1.640, .120, 15)
    for y in (-.56, -.28, .028, .33, .62):
        with K.at(T(1.432, y, 1.885), rz(180)):
            fang(K, .085, .085, .022)
    for y in (-1.205, 1.465):
        box(K, (1.385, y, 1.918), (.075, .150, .070), "metal", .014)
        box(K, (1.385, y, 1.896), (.135, .090, .022), "metal", 0)
    for y in (-1.145, -1.195):
        box(K, (1.158, y, 1.900), (.345, .026, .028), "metal", 0)
    box(K, (1.085, -1.17, 1.902), (.050, .120, .040), "metal", .008)
    nails(K, [(1.010, y, 1.889) for y in (.045, .175)] + [(x, 1.515, 1.889) for x in (1.02,)], .020, "gold")


@free
def lamp(K, x=1.226, y0=-1.415, y1=-1.805, z0=1.53, z1=1.838, w=.418):
    """Gold box on the track guard with a barred red lamp."""
    t = .042
    slab(K, [(y0, z1), (y1, z1), (y1, z1 - t), (y0, z1 - t)], x - w / 2, x + w / 2, "gold", .010)
    for s in (-1, 1):
        a, b = sorted((x + s * (w / 2 - .002), x + s * (w / 2 - t)))
        slab(K, [(y0, z1 - .012), (y1 + .004, z1 - .012), (y1 + .004, z0), (y1 + .06, z0 - .03), (y0, z1 - .10)], a, b, "gold", 0)
    nails(K, [(x + a, y, z1) for a in (-.182, .182) for y in (y0 - .030, y1 + .030)], .014, "gold")
    with K.at(T(x, (y0 + y1) / 2, z1), rz(90)):
        for q in (-.078, .078):
            with K.at(T(0, q, 0)):
                chased(K, .300, .135, 3, .018, .012)
    box(K, (x, y1 + .20, (z0 + z1) / 2), (w - t * 1.6, .05, z1 - z0 - .02), "dark", 0)
    with K.at(T(x + .055, y1 + .165, 1.675), rx(90)):             # round red lens in a steel bezel behind two bars
        K.revolve([(.122, -.02), (.122, .030), (.104, .038), (.096, .005)], "metal", 14, caps=False)
        K.ball((0, 0, .004), (.097, .097, .062), "redeye", 14, 4, half=True)
        for a in (0, 90):
            K.box((0, 0, .072), (.226, .012, .012), "metal", 0, rot=rz(a))
    for q in (-.145, -.095):
        box(K, (x + q, y1 + .160, 1.675), (.026, .05, .115), "metal", .008)


# ---- deck -------------------------------------------------------------------------------------------------------------
SEAM = [(.070, -.090), (.070, -.030), (-.025, .030), (-.025, .455), (.060, .515), (.060, .655), (-.020, .715), (-.020, 1.105), (.060, 1.155), (.060, 1.295), (-.020, 1.350), (-.020, 1.765), (.070, 1.825), (.070, 1.890)]


@part
def roof_hatch(K):
    """Two chased leaves with a zigzag seam in a gold frame, strap hinges ending in arrows, thorns along the sides."""
    cx, cy = .012, .902
    prism(K, rect(1.500, 2.090, cx, cy), 1.85, 1.908, "worn", .016)
    with K.at(T(cx, cy, 1.908)):
        framed(K, rect(1.372, 2.030), rect(1.268, 1.926), .052, .004, "gold", "dark", .012)
    g = .016
    z0, z1 = 1.900, 1.932
    prism(K, [(cx - .634, -.066)] + [(x - g, y) for x, y in [(SEAM[0][0], -.066)] + SEAM[1:-1] + [(SEAM[-1][0], 1.870)]] + [(cx - .634, 1.870)], z0, z1, "relief", 0)
    prism(K, [(cx + .634, -.066)] + [(x + g, y) for x, y in [(SEAM[0][0], -.066)] + SEAM[1:-1] + [(SEAM[-1][0], 1.870)]] + [(cx + .634, 1.870)], z0, z1, "relief", 0)
    for s in (-1, 1):
        K.sweep([(x + s * .034, min(max(y, -.060), 1.864), z1) for x, y in SEAM], [(-.014, -.006), (.014, -.006), (.010, .014), (-.010, .014)], "worn")
    for s in (-1, 1):
        for y in (.479, .700, .918, 1.140, 1.357):
            with K.at(T(cx + s * .634, y, z1 - .002), rz(180 if s > 0 else 0)):
                fang(K, .185, .092, .030, bolt=True)
        for y, e in ((.125, 1), (1.707, 1)):
            for d in (-.074, .074):                              # arrow straps
                with K.at(T(cx + s * .640, y + d, z1 + .002), rz(180 if s > 0 else 0)):
                    arrow(K, .452, .094, h=.022, ridge=.014, neck=.64, stem=.42, mat="gold")
            box(K, (cx + s * .702, y, 1.925), (.130, .185, .050), "gold", .010)
            with K.at(T(cx + s * .702, y - .086, 1.955), rx(-90)):
                K.revolve([(.038, 0), (.038, .046), (.026, .052), (.026, .060), (.038, .066), (.038, .106), (.026, .112), (.026, .120), (.038, .126), (.038, .172)], "gold", 6)


def eye_star(K, r, h=.020):
    """Yellow nine-pointed star with the slit eye, as daemon_star() of the common file."""
    K.prism([(q * cos(radians(20 * k + 90)), q * sin(radians(20 * k + 90))) for k in range(18) for q in [r if k % 2 == 0 else r * .56]], -.004, h, "star", 0)
    K.revolve([(r * .50, h - .004), (r * .46, h + .012)], "dark", 12, sy=.50)
    K.revolve([(r * .30, h + .008), (r * .26, h + .022)], "star", 10, sy=.60)
    K.revolve([(r * .17, h + .018), (r * .15, h + .030)], "dark", 6, sx=.42)


def deck_star(K, r):
    """Domed gold disc with the eight arrows; leaner than disc_star() of the common file."""
    K.revolve([(r, -.02), (r, .030), (r * .95, .050), (r * .84, .052), (r * .79, .022), (r * .78, .016, "panel"), (.01, .020, "panel")], "gold", 20)
    for q, M in enumerate(radial(8, 90)):
        with K.at(M, T(r * .06, 0, .014 + q * .0006)):
            arrow(K, r * .70, r * .37, h=.026, ridge=.022, neck=.60, stem=.30, mat="gold")
    K.revolve([(r * .17, .01), (r * .17, .048), (r * .08, .064)], "gold", 8)


@part
def deck(K):
    P = [(-.955, -1.462), (.955, -1.462), (.955, -.596), (.868, -.502), (.200, -.502), (.098, -.605), (.098, -.722), (-.022, -.722), (-.022, -.609), (-.826, -.609), (-.955, -.735)]
    prism(K, P, 1.85, 1.922, "armour", .016)
    box(K, (.038, -.680, 1.890), (.12, .10, .04), "dark", 0)
    nails(K, [(-.835, -.690, 1.923), (.895, -.630, 1.923), (.885, -1.395, 1.923), (-.885, -1.395, 1.923)], .024, "gold")
    box(K, (-.112, -1.420, 1.930), (.155, .070, .035), "metal", .010)
    box(K, (-.112, -1.420, 1.944), (.060, .078, .030), "dark", 0)
    box(K, (.700, -.525, 1.925), (.110, .060, .035), "metal", .010)
    box(K, (.915, -1.255, 1.925), (.080, .110, .035), "metal", .010)
    with K.at(T(-.525, -1.035, 1.922), scale(1, 1, 1.15)):
        deck_star(K, .385)
    with K.at(T(.542, -1.060, 0)):                                # gunner's hatch ring
        K.revolve([(.405, 1.905), (.405, 1.945), (.380, 1.968), (.345, 1.968), (.330, 1.935, "dark"), (.01, 1.935, "dark")], "metal", 14)
    # plate between the hatches
    prism(K, rect(1.530, .355, .005, -.318), 1.85, 1.900, "armour", .012)
    with K.at(T(-.300, -.300, 1.902)):
        framed(K, rect(.215, .255), rect(.160, .200), .022, .002, "metal", "dark", .008)
        for i in range(3):
            box(K, (0, (i - 1) * .064, .014), (.155, .026, .012), "metal", 0, rot=rx(28))
    with K.at(T(.015, -.305, 0)):
        K.revolve([(.074, 1.89), (.074, 1.912), (.058, 1.922), (.004, 1.925)], "panel", 10)
    nails(K, [(x, -.455, 1.901) for x in (-.70, .71)], .018, "gold")
    # rear deck
    prism(K, [(-.690, 1.965), (-.445, 1.965), (-.332, 2.095), (-.332, 2.250), (-.690, 2.250)], 1.86, 1.879, "dark", 0)
    for x, y, r in ((-.608, 2.168, .062), (-.430, 2.166, .050), (-.622, 2.030, .048), (-.514, 2.030, .048)):
        with K.at(T(x, y, 1.875)):
            K.revolve([(r * 1.35, 0), (r * 1.35, .030), (r * 1.05, .036), (.004, .040 + r * 1.7)], "metal", 4, start=45)
    prism(K, [(.206, 1.965), (.695, 1.965), (.695, 2.250), (.325, 2.250), (.206, 2.105)], 1.86, 1.879, "dark", 0)
    with K.at(T(.548, 2.106, 1.872)):
        K.revolve([(.132, 0), (.132, .050), (.112, .062), (.098, .034), (.098, .022, "dark"), (.01, .022, "dark")], "trim", 12)
        for i in range(5):
            box(K, (0, (i - 2) * .038, .036), (.185 - .034 * abs(i - 2), .016, .014), "metal", 0)
    box(K, (.318, 2.055, 1.930), (.120, .150, .120), "metal", .012, taper=.78)
    box(K, (.318, 2.055, 1.990), (.052, .072, .012), "dark", 0)
    K.sweep([(-.300, 2.165, 1.873), (-.045, 2.165, 1.873), (.045, 2.080, 1.873), (.195, 2.080, 1.873)], [(-.026, -.006), (.026, -.006), (.022, .024), (-.022, .024)], "trim")
    box(K, (0, 2.268, 1.882), (1.880, .050, .030), "trim", .008)
    for s in (-1, 1):
        box(K, (s * .850, 1.20, 1.878), (.150, 1.90, .024), "panel", .008)
    with K.at(T(1.098, -.170, 1.889), rz(78)):
        eye_star(K, .238)


@part
def racks(K):
    def sk(c, s, face, up=(0, 0, 1)):
        trophy(K, c, s, face, up)
    ys = (.236, .452, .662, .878, 1.088, 1.304)
    for s, skulls, tips in ((1, {1.088: 1, .236: 1}, (2.58, 2.46, 2.636, 2.55, 2.46, 2.57)), (-1, {1.304: 1, .878: 2, .236: 1}, (2.52, 2.46, 2.60, 2.63, 2.46, 2.57))):
        x = s * 1.104
        for y, z in zip(ys, tips):
            pole(K, (x, y, 1.87), (x, y, z), .165 if y not in skulls else .12)
            for i in range(skulls.get(y, 0)):
                sk((x + .018 * s, y - .010, 2.315 + i * .165), .215, (s * (.9 - 1.5 * i), -.55, -.05))
        K.box((x, .770, 2.168), (.084, 1.235, .022), "wood", 0)
    # leaning racks over the track guards
    for s in (-1, 1):
        x = s * 1.492
        bases = ((-1.843, 1.420), (-2.015, 1.295), (-2.187, 1.172))
        tips = ((-2.225, 1.887), (-2.378 - .05 * (s < 0), 1.744 + .05 * (s < 0)), (-2.555, 1.612))
        for i, (a, b) in enumerate(zip(bases, tips)):
            pole(K, (x, *a), (x, *b), .165 if i != (2 if s > 0 else 1) else .10)
        K.sweep([(x, -2.406, 1.343), (x, -1.980, 1.690)], [(-.042, -.011), (.042, -.011), (.042, .011), (-.042, .011)], "wood", up=(0, -.63, .77))
        sk((x, -2.450, 1.500) if s > 0 else (x, -2.300, 1.640), .225, (s * .8, -.75, .10), (0, -.5, .8))
        bases = ((1.890, 1.570), (2.000, 1.390), (2.190, 1.290))
        tips = ((2.265, 1.940), (2.437, 1.813), (2.677, 1.753))
        for i, (a, b) in enumerate(zip(bases, tips)):
            pole(K, (x, *a), (x, *b), .165 if s < 0 or i == 0 else .12)
        K.sweep([(x, 2.005, 1.775), (x, 2.386, 1.364)], [(-.042, -.011), (.042, -.011), (.042, .011), (-.042, .011)], "wood", up=(0, .7, .7))
        if s > 0:
            sk((x, 2.305, 1.680), .220, (.8, .75, .05), (0, .4, .9)); sk((x, 2.455, 1.555), .205, (.7, .75, 0), (0, .5, .8))


# ---- gunner -----------------------------------------------------------------------------------------------------------
GX = .542


def ell(z, rx_, ry_, y, n=10, x=GX):
    return [(x + rx_ * spow(cos(2 * pi * k / n), .85), y + ry_ * spow(sin(2 * pi * k / n), .85), z) for k in range(n)]


@free
def torso(K):
    K.loft([ell(1.925, .150, .125, -1.030), ell(1.985, .150, .125, -1.030), ell(1.990, .168, .142, -1.030), ell(2.040, .168, .142, -1.030), ell(2.045, .165, .135, -1.030),
            ell(2.110, .215, .175, -1.030), ell(2.205, .225, .180, -1.025), ell(2.275, .175, .140, -1.010), ell(2.282, .150, .130, -1.005), ell(2.312, .158, .138, -1.000), ell(2.312, .120, .100, -1.000)],
           ["black", "gold", "gold", "gold", "black", "black", "black", "black", "gold", "gold"])
    for s in (-1, 1):
        with K.at(T(GX + s * .060, -1.205, 2.165), rx(90), rz(90 - s * 72)):
            fang(K, .120, .060, .022)
    box(K, (GX, -.855, 2.140), (.200, .050, .130), "black", .016)
    box(K, (GX, -.845, 2.080), (.240, .050, .030), "gold", .008)


@free
def head(K):
    y, z = -1.005, 2.385
    K.ball((GX, y, z), (.096, .118, .108), "black", 11, 5)
    for a0, a1, w in ((25, 60, .020), (60, 95, .022), (95, 125, .024), (125, 158, .018)):     # crest strip over the helmet
        p, q = [Vector((GX, y + .120 * cos(radians(a)), z + .110 * sin(radians(a)))) for a in (a0, a1)]
        m = (p + q) / 2
        with K.at(aim(m, m + Vector((0, m.y - y, m.z - z)), q - p)):
            box(K, (0, 0, .002), (w * 2, (q - p).length * 1.08, .016), "gold", .004)
    box(K, (GX, y - .118, z - .050), (.084, .085, .090), "black", .018, taper=.72)               # muzzle
    for i in range(3):
        box(K, (GX + (i - 1) * .022, y - .163, z - .060), (.009, .012, .050), "dark", 0)
    for s in (-1, 1):
        box(K, (GX + s * .042, y - .107, z - .008), (.028, .020, .011), "redeye", 0, rot=rz(s * 22))
        box(K, (GX + s * .042, y - .106, z + .012), (.052, .030, .014), "black", 0, rot=rz(s * 22) @ ry(s * 14))
        K.cyl((GX + s * .060, y - .020, z - .075), (GX + s * .046, y - .135, z - .075), .018, "trim", n=5, bevel=.004)
        with K.at(T(GX + s * .086, y + .020, z + .008), ry(s * 90)):
            K.revolve([(.060, -.01), (.060, .016, "gold"), (.050, .026, "gold"), (.042, .020), (.01, .020)], "black", 8, start=22.5)
        horn(K, [(GX + s * a, yy, zz) for a, yy, zz in ((.095, -.985, 2.385), (.170, -.965, 2.440), (.182, -.960, 2.530), (.135, -.975, 2.640), (.088, -.995, 2.745), (.073, -1.005, 2.820), (.080, -1.013, 2.912))])


def horn(K, P, n=6, m=15):
    R = [.050, .053, .047, .038, .028, .018, .002]
    L, M = [], []
    u = Vector((0, 1, 0))
    for i in range(m + 1):
        t = i / m
        c, d = spline(P, t), (spline(P, min(t + .02, 1)) - spline(P, max(t - .02, 0))).normalized()
        k = t * 6
        r = R[min(int(k), 5)] * (1 - k + min(int(k), 5)) + R[min(int(k), 5) + 1] * (k - min(int(k), 5))
        r *= 1.10 if i % 2 and i < 13 else .94 if i < 13 else 1
        u = (u - d * u.dot(d)).normalized(); w = d.cross(u)
        L.append([c + (u * cos(2 * pi * q / n) + w * sin(2 * pi * q / n)) * r for q in range(n)])
        M.append("horntip" if i < 1 or i > 10 else "hornrib" if i % 2 else "horn")
    K.loft(L, M[:-1])


@free
def pad(K, s):
    """Shoulder guard: dome with a heavy gold rim, star on the left one (+x), arrows on the other."""
    with K.at(T(GX + s * .168, -.955, 2.095), scale(s, 1, 1), ry(90 + 8), rz(0)):               # local z = outwards, local x = down
        R = (.212, .222, .228)
        K.ball((0, 0, 0), R, "black", 13, 4, half=True)
        K.revolve([(.98, .032), (1.10, .034), (1.12, -.006), (1.10, -.040), (.97, -.036), (.98, .032)], "gold", 13, sx=R[0], sy=R[1], caps=False)
        on = lambda x, y, k: (x, y, R[2] * sqrt(max(1 - (x / R[0]) ** 2 - (y / R[1]) ** 2, .02)) * k)
        E = [on(.118, .168 * sin(radians(a)), 1.0) for a in (-90, -60, -30, 0, 30, 60, 90)]           # gold lower edge over the arm
        K.loft([[(x - .024, y, z * .96), (x - .020, y, z * 1.055), (x + .020, y, z * 1.03), (x + .024, y, z * .88)] for x, y, z in E], "gold")
        cx, cy = -.055, .0                                       # a little above the middle, where the player looks
        star, eye = ("star", "dark") if s > 0 else ("gold", None)
        r = .135 if s > 0 else .120
        N = 18 if s > 0 else 16
        ring_ = lambda q, k: [on(cx + r * (q if isinstance(q, float) else q[i % 2]) * cos(2 * pi * i / N), cy + r * (q if isinstance(q, float) else q[i % 2]) * sin(2 * pi * i / N), k) for i in range(N)]
        b = .56 if s > 0 else .42
        K.loft([ring_((1.0, b), .97), ring_((1.0, b), 1.030), ring_((.62, .46 if s > 0 else .34), 1.040), ring_(.16, 1.045)], star)
        if eye:
            K.loft([[on(cx + r * .40 * cos(2 * pi * i / 10), cy + r * .24 * sin(2 * pi * i / 10), k) for i in range(10)] for k in (1.02, 1.065)], eye)
            K.loft([[on(cx + r * .20 * cos(2 * pi * i / 8), cy + r * .15 * sin(2 * pi * i / 8), k) for i in range(8)] for k in (1.05, 1.080)], star)


@free
def arm(K, s, shoulder, elbow, wrist, bones):
    S, E, W = map(Vector, (shoulder, elbow, wrist))
    with K.on(bones[0]):
        K.tube([S, S.lerp(E, .5) + Vector((s * .012, 0, -.012)), E + (E - W).normalized() * -.02], [.070, .066, .060], "black", 7, 3)
    with K.on(bones[1]):
        with K.at(aim(E, W, (0, 0, 1))):
            L = (W - E).length
            K.revolve([(.055, L * .10), (.098, L * .16, "gold"), (.100, L * .28, "gold"), (.086, L * .30), (.050, L * 1.0)], "black", 7)
            fl = T(0, .083, L * .34) @ rx(-72)
            with K.at(fl, rz(90)):
                fang(K, .085, .055, .018)
    with K.on(bones[2]):
        H = W + (W - E).normalized() * .035
        box(K, H, (.070, .095, .085), "black", .018, rot=rz(s * 18))
        for i in range(3):
            box(K, (H.x - s * .034, H.y - .030 + i * .004, H.z + .028 - i * .030), (.050, .050, .026), "black", 0, rot=rz(s * 24))


def gun_body(K, x, out):
    """One of the two coupled bolters; out = side that faces away from the other."""
    slab(K, [(-2.167, 2.400), (-1.425, 2.400), (-1.363, 2.315), (-1.363, 2.196), (-1.655, 2.196), (-1.655, 2.100), (-1.845, 2.100), (-1.845, 2.140), (-2.167, 2.140)], x - .057, x + .057, "black", .009)
    box(K, (x, -1.805, 2.402), (.088, .690, .018), "gold", .005)
    box(K, (x, -1.395, 2.372), (.088, .060, .018), "gold", 0, rot=rx(-52))
    box(K, (x, -1.512, 2.418), (.066, .088, .034), "steel", .006, taper=.8)
    box(K, (x, -1.512, 2.436), (.030, .040, .008), "redeye", 0)
    for i in range(7):
        y = -2.040 + i * .066
        K.emit([(x - .019, y - .019, 2.408), (x + .019, y - .019, 2.408), (x + .019, y + .019, 2.408), (x - .019, y + .019, 2.408), (x, y - .006, 2.450)], [(3, 2, 1, 0), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], "gold")
    with K.at(T(x, -2.150, 2.257), rx(90)):                       # local z = forwards
        K.revolve([(.034, 0), (.034, .030), (.052, .036), (.054, .104, "stain"), (.050, .124, "steel"), (.030, .124, "steel"), (.028, .060, "dark")], "steel", 8, start=22.5)
    K.cyl((x, -2.150, 2.350), (x, -2.217, 2.350), .021, "steel", n=6, bevel=.004)
    box(K, (x, -2.185, 2.172), (.072, .065, .026), "steel", .005)
    with K.at(SIDE if out > 0 else MIRROR_X @ SIDE, T(0, 0, x * out + .057)):                       # gold on the outer side: local x = y, local y = z
        box(K, (-2.008, 2.198, .006), (.310, .112, .020), "gold", .005)
        for i in range(5):
            box(K, (-2.130 + i * .061, 2.192, .012), (.026, .084, .014), "dark", 0)
        with K.at(T(-1.870, 2.338, .002), rz(180)):
            arrow(K, .275, .090, h=.014, ridge=.010, neck=.74, stem=.56, mat="gold")
        framed(K, rect(.235, .088, -1.735, 2.338), rect(.185, .044, -1.735, 2.338), .018, .003, "gold", "dark", .006)
    box(K, (x, -1.755, 2.020), (.040, .160, .175), "dark", 0)      # magazine; its end stays clear of the roof star when the gun looks back
    for i in range(5):
        box(K, (x, -1.755, 1.944 + i * .036), (.052, .172, .022), "copper", 0)


@free
def bolters(K):
    gun_body(K, .430, -1)
    gun_body(K, .556, 1)
    box(K, (.493, -1.90, 2.300), (.030, .48, .15), "dark", 0)
    box(K, (.345, -1.820, 2.340), (.070, .050, .075), "trim", .010)
    box(K, (.493, -1.560, 2.140), (.070, .130, .110), "metal", .010)
    for x in (.380, .606):                                        # grips in the fists
        box(K, (x, -1.430, 2.145), (.036, .060, .130), "metal", .008, rot=rx(-10))
    # bayonet: back with a hooked step, belly curved to the tip, saw teeth at the root
    B = [(-2.776, 2.182), (-2.650, 2.212), (-2.585, 2.2153), (-2.454, 2.222), (-2.400, 2.180), (-2.170, 2.180), (-2.170, 2.095), (-2.215, 2.066), (-2.235, 2.092), (-2.262, 2.058), (-2.282, 2.084), (-2.310, 2.046), (-2.440, 2.046), (-2.590, 2.064), (-2.700, 2.110)]
    c = (-2.44, 2.128)
    loop = lambda x, k: [(x, c[0] + (y - c[0]) * k, c[1] + (z - c[1]) * (k if k < 1 else 1)) for y, z in B]
    L = [loop(.482, .62), loop(.493, 1.0), loop(.504, .62)]
    n = len(B)
    K.emit([q for l in L for q in l], [(b * n + i, b * n + (i + 1) % n, (b + 1) * n + (i + 1) % n, (b + 1) * n + i) for b in (0, 1) for i in range(n)], ["stain" if i in (0, 1, n - 2, n - 1) else "spike" for b in (0, 1) for i in range(n)])
    # the two flat sides, cut between corner 2 and corner n-2: only the point is stained
    for l in (L[0], L[2]):
        K.emit(l, [(0, 1, 2, n - 2, n - 1), tuple(range(2, n - 1))], ["stain", "spike"])
    box(K, (.493, -2.130, 2.138), (.034, .140, .070), "metal", .008)


@free
def mount(K):
    with K.on("aim_vertical_main"):
        box(K, (.493, -1.500, 1.985), (.088, .420, .078), "metal", .012)
        box(K, (.493, -1.640, 2.055), (.060, .100, .110), "metal", .010)
        K.cyl((.425, -1.330, 1.985), (.561, -1.330, 1.985), .046, "trim", n=10, bevel=.010)
    with K.on("aim_horizontal_main"):
        for x in (.432, .554):
            box(K, (x, -1.325, 1.965), (.026, .105, .110), "metal", .008)
        box(K, (.493, -1.320, 1.930), (.200, .130, .030), "metal", .008)


@part
def gear(K):
    """Track, road wheels, idler, sprocket of the +x side: track_run()/running_gear() of the common file with fewer, closer links and plainer wheels."""
    P, x0, x1 = [Vector(p) for p in V.TRACK], 1.02, 1.485
    cx, w = (x0 + x1) / 2, x1 - x0
    inner = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        q = p - Vector((d.y, -d.x)) * .062
        inner.append((cx, q.x, q.y))
    K.sweep(inner, [(-.018, -w * .44), (.018, -w * .44), (.018, w * .44), (-.018, w * .44)], "rubber", up=(1, 0, 0))
    seg = [(b - a).length for a, b in zip(P, P[1:])]
    n = round(sum(seg) / .238)
    pitch = sum(seg) / n
    for i in range(n):
        t, k = (i + .5) * pitch, 0
        while t > seg[k]:
            t -= seg[k]; k += 1
        c, d = P[k].lerp(P[k + 1], t / seg[k]), (P[k + 1] - P[k]).normalized()
        M = Matrix((Vector((-1, 0, 0)), Vector((0, d.x, d.y)), Vector((0, d.y, -d.x)))).transposed().to_4x4()
        with K.at(Matrix.Translation((cx, c.x, c.y)) @ M):
            K.box((0, 0, -.040), (w, pitch * .93, .046), "worn", 0)
            a, q = w * .37, pitch
            K.prism([(-a, -q * .34), (0, q * .0), (a, -q * .34), (a, -q * .06), (0, q * .30), (-a, -q * .06)], -.02, .008, "track", 0)
            for e in (-1,) if abs(c.y) > .10 or abs(c.x) > 2.2 else ():
                K.box((e * w * .455, q * .10, -.052), (w * .11, q * .62, .115), "metal", 0)
    for y, z, r in [(-1.72 + i * .66, .315, .245) for i in range(6)] + [(-2.20, .66, .36), (2.08, .68, .36)]:
        with K.at(T(1.07, y, z), ry(90)):
            K.revolve([(r, 0), (r, .36), (r * .76, .36), (r * .70, .31, "metal"), (r * .25, .33, "metal")], "rubber", 8)


with K.on("predator_chassis"):
    tub(K)
    front(K)
    ram(K)
    rear(K)
    deck(K)
    roof_hatch(K)
    racks(K)
    for s in (-1, 1):
        with side(K, s):
            flank(K)
            door(K)
            lamp(K)
            for y in (-1.051, 1.106):
                stack(K, y)
for s, tread in ((1, "left_tread"), (-1, "right_tread")):
    with side(K, s):
        with K.on(tread):
            gear(K)
with K.on("land_speeder_gunner_body_bone"):
    torso(K)
with K.on("land_speeder_gunner_head_bone"):
    head(K)
with K.on("space_marine_gunner_shoulder_pad_l"):
    pad(K, 1)
with K.on("space_marine_gunner_shoulder_pad_r"):
    pad(K, -1)
arm(K, 1, (.770, -.960, 2.120), (.772, -1.195, 2.085), (.655, -1.375, 2.130), (next(b for b in K.old_bones if b.strip() == "_l_bicep_bone"), "land_speeder_gunner_l_forearm_bone", "land_speeder_gunner_l_hand_bone"))
arm(K, -1, (.300, -.960, 2.120), (.262, -1.195, 2.085), (.340, -1.375, 2.130), ("land_speeder_gunner_r_bicep_bone", "land_speeder_gunner_r_fore_arm_bone", "land_speeder_gunner_r_hand_bone"))
mount(K)
with K.on("land_speeder_double_heavy_bolter"):
    bolters(K)
print("NEW mine:", ", ".join(f"{k} {c}x {t}" for k, (c, t) in sorted(MINE.items(), key=lambda q: -q[1][1])))
from grime import grime                                      # owner, 2026-12-31: grime A
for s in (-1, 1):                                               # parchment seals: one on each side plate, a pair on the right front guard
    with side(K, s), K.on("predator_chassis"):
        V.seal(K, (1.588, -1.475, 1.560), .32, .088)
M, _a, _b, _L = quad((-1.48, -2.245, 1.185), (-1.0, -2.245, 1.185), (-1.48, -1.840, 1.465), (-1.0, -1.840, 1.465))
with K.on("predator_chassis"), K.at(M):
    V.seal(K, (-.055, .385, .022), .29, .095, (0, 0, 1), (0, 1, 0))
    V.seal(K, (.050, .345, .022), .25, .095, (0, 0, 1), (0, 1, 0))
grime(K, 1.25, lift=1.25, rusty=.75)
K.finish(tris=(8000, 22000))
