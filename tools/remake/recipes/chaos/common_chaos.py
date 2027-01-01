"""Shared parts of the Chaos Space Marine buildings: colours, trimmed plate, eight-pointed star, spikes, racks, spire.

Local frames: panels, stars, teeth lie in the local xy plane and grow along +z. SIDE turns such a plane upright on a wall
that looks along +x (local x = world y), FRONT on one that looks along -y, BACK along +y. Mirror with MIRROR_X."""
from kit import *

LOW = False      # True (set by a recipe: C.LOW = True) = fewer sides on skulls, bolts and thorns, for models near their limit
SIDE = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
FRONT = rx(90)
BACK = rz(180) @ rx(90)


def nodes_mix(n, l, col, colour, scale, lo, hi, share=1.0, detail=6, distort=0.0, rough=.5):
    """Blotches of another colour over a material (for K.mat extra)."""
    co, t, r, x = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeMix")
    t.inputs["Roughness"].default_value = rough
    t.inputs["Scale"].default_value, t.inputs["Detail"].default_value, t.inputs["Distortion"].default_value = scale, detail, distort
    l.new(co.outputs["Object"], t.inputs["Vector"])
    for i, v in enumerate((lo, hi, 0, share)):
        r.inputs[i + 1].default_value = v
    l.new(t.outputs[0], r.inputs[0])
    x.data_type = "RGBA"
    l.new(r.outputs[0], x.inputs[0]); l.new(col, x.inputs[6])
    x.inputs[7].default_value = srgb(colour)
    return x.outputs[2]


def lean(K):
    """Chamfers under 3 cm are left to the bevel shader: 12 triangles a box in place of 44."""
    box = K.box
    K.box = lambda c, size, mat, bevel=.03, rot=None, seg=1, taper=1.0: box(c, size, mat, 0 if bevel <= .03 else bevel, rot, seg, taper)


def flipped(K):
    """Closed parts that recalc_face_normals (in K.finish) will turn inside out: thin tips on an organic skin mislead it.
    Prints them; change the seed or the tips of the part until none is left."""
    b = K.bm.copy()
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    bmesh.ops.dissolve_degenerate(b, dist=1e-5, edges=b.edges)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    seen, out = set(), []
    for f in b.faces:
        if f in seen:
            continue
        stack, part, vol = [f], [], 0.0
        seen.add(f)
        while stack:
            g = stack.pop()
            part.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen:
                        seen.add(h); stack.append(h)
        o = part[0].verts[0].co.copy()
        if any(len(e.link_faces) != 2 for g in part for e in g.edges):
            continue
        for g in part:
            v = [w.co - o for w in g.verts]
            vol += sum(v[0].dot(v[i].cross(v[i + 1])) for i in range(1, len(v) - 1)) / 6
        if vol < -1e-7:
            c = sum((g.calc_center_median() for g in part), Vector()) / len(part)
            out.append((len(part), tuple(round(x, 2) for x in c), list(K.mat_index)[part[0].material_index]))
    b.free()
    print("NEW inside-out parts:", len(out), sorted(out, reverse=True)[:12])


def show_tally(K, count):
    flipped(K)
    print("NEW parts:", ", ".join(f"{k} {c}x {t}" for k, (c, t) in sorted(count.items(), key=lambda q: -q[1][1])[:24]))


def materials(K, s=1.0, dim=1.0, star=.35):
    """s = 1 for a building of 10-16 m; larger for small models (finer clouding). dim < 1 darkens the plain iron."""
    def stained(n, l, c):
        c = nodes_mix(n, l, c, (66, 60, 57), 3.6 * s, .49, .62, .7, 12, .3, .8)          # grit
        c = nodes_mix(n, l, c, (150, 145, 141), 3.1 * s, .57, .70, .6, 12, .8, .8)           # rubbed metal
        return nodes_mix(n, l, c, (98, 60, 46), 1.1 * s, .60, .68, .6, 10, .6, .7)

    def gore(n, l, c):
        c = nodes_mix(n, l, c, (68, 60, 56), 3.4 * s, .49, .62, .65, 12, .3, .8)
        c = nodes_mix(n, l, c, (152, 130, 110), 1.5 * s, .56, .62, .7, 12, 1.4, .72)
        return nodes_mix(n, l, c, (108, 40, 32), 1.7 * s, .57, .62, .8, 10, 1.6, .65)

    def tarnish(n, l, c):
        c = nodes_mix(n, l, c, (116, 78, 38), 2.6 * s, .50, .62, .8, 12, .5, .75)
        return nodes_mix(n, l, c, (232, 192, 116), 3.3 * s, .58, .70, .6, 12, .5, .75)

    def cells(n, l, c):
        co, v, r, x = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexVoronoi"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeMix")
        v.feature = "DISTANCE_TO_EDGE"
        v.inputs["Scale"].default_value = 6 * s
        l.new(co.outputs["Object"], v.inputs["Vector"])
        for i, q in enumerate((.02, .10, .6, 0)):
            r.inputs[i + 1].default_value = q
        l.new(v.outputs[0], r.inputs[0])
        x.data_type = "RGBA"
        l.new(r.outputs[0], x.inputs[0]); l.new(c, x.inputs[6])
        x.inputs[7].default_value = srgb((74, 68, 64))
        return x.outputs[2]

    def veins(n, l, c):
        return nodes_mix(n, l, c, (112, 30, 28), 2.8 * s, .55, .63, .75, 10, 2.5, .6)

    def swirl(n, l, c):
        c = nodes_mix(n, l, c, (250, 130, 96), 1.3 * s, .54, .68, .9, distort=3)
        return nodes_mix(n, l, c, (120, 4, 50), 1.0 * s, .54, .68, .9, distort=3)
    q = lambda *c: tuple(x * dim for x in c)
    K.mat("iron", q(108, 103, 101), low=q(94, 89, 86), high=(186, 182, 178), rough=.48, metal=.2, scale=1.5 * s, grain=(1, 1, .25), extra=stained)
    K.mat("gore", q(112, 107, 105), low=q(98, 92, 88), high=(180, 172, 164), rough=.5, metal=.1, scale=1.5 * s, extra=gore)
    K.mat("dark", (56, 51, 49), low=(36, 32, 31), high=(126, 120, 116), rough=.55, metal=.2, scale=1.4 * s, dirt=.5)
    K.mat("slate", q(86, 82, 80), low=q(70, 66, 64), high=(168, 163, 158), rough=.5, metal=.2, scale=1.4 * s, extra=stained)
    K.mat("hide", (46, 42, 41), low=(32, 29, 28), high=(110, 102, 96), rough=.6, scale=1.4 * s, dirt=.4, extra=cells)
    K.mat("gold", (198, 152, 80), low=(172, 128, 66), high=(246, 210, 134), rough=.36, metal=.35, scale=1.3 * s, extra=tarnish)
    K.mat("steel", (178, 175, 172), low=(128, 122, 118), high=(232, 230, 226), rough=.32, metal=.35, scale=1.4 * s, dirt=.8)
    K.mat("ash", (140, 135, 132), low=(114, 108, 104), high=(214, 210, 206), rough=.42, metal=.25, scale=1.5 * s, grain=(1, 1, .3), extra=lambda n, l, c: nodes_mix(n, l, c, (92, 84, 80), 3.4 * s, .52, .64, .6, 12, .3, .8))
    K.mat("smeared", (176, 172, 168), low=(128, 122, 118), high=(226, 222, 218), rough=.4, metal=.25, scale=1.4 * s, extra=lambda n, l, c: nodes_mix(n, l, c, (122, 44, 36), 1.9 * s, .54, .62, .8, 10, 1.5, .65))
    K.mat("gored", (104, 72, 68), low=(70, 40, 40), high=(170, 140, 132), rough=.5, metal=.15, scale=1.6 * s, extra=stained)
    K.mat("flayed", (150, 116, 92), low=(86, 56, 46), high=(206, 168, 130), rough=.55, scale=2.2 * s, extra=lambda n, l, c: nodes_mix(n, l, nodes_mix(n, l, c, (192, 158, 122), 3.0 * s, .54, .64, .6, 10, 1.2, .7), (98, 34, 28), 2.6 * s, .55, .63, .65, 10, 2.5, .6))
    K.mat("bone", (192, 152, 108), low=(138, 86, 58), high=(232, 206, 168), rough=.55, scale=2.4 * s)
    K.mat("rust", (104, 74, 62), low=(66, 42, 34), high=(158, 128, 110), rough=.65, scale=2 * s)
    K.mat("skin", (180, 138, 106), low=(134, 86, 66), high=(214, 172, 136), rough=.6, scale=1.6 * s, extra=veins)
    K.mat("corpse", (170, 146, 124), low=(116, 84, 70), high=(222, 200, 174), rough=.6, scale=1.6 * s, extra=veins)
    K.mat("flesh", (126, 72, 60), low=(82, 38, 34), high=(184, 132, 112), rough=.38, scale=1.6 * s, extra=veins)
    K.mat("red", (190, 24, 34), low=(110, 8, 14), high=(236, 90, 80), rough=.3, glow=.25, dirt=.4)
    K.mat("star", (214, 208, 36), low=(176, 160, 22), high=(240, 236, 110), rough=.4, glow=star, dirt=.3 if star < .5 else 0)
    K.mat("warp", (222, 36, 84), low=(176, 10, 60), high=(252, 170, 150), rough=.3, glow=.55, scale=1.2 * s, dirt=0, wear=0, extra=swirl)


def cool(K, s=1.0, dim=1.0):
    """Neutral grey iron instead of the brownish one: vertical rubs, few stains. Call after materials()."""
    def rubbed(n, l, c):
        c = nodes_mix(n, l, c, (58, 57, 57), 2.4 * s, .50, .64, .6, 12, .3, .8)
        co, mp, t, r, x = (n.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeMapRange", "ShaderNodeMix"))
        mp.inputs["Scale"].default_value = (1, 1, .16)
        l.new(co.outputs["Object"], mp.inputs["Vector"]); l.new(mp.outputs[0], t.inputs["Vector"])
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = 5.5 * s, 8
        for i, v in enumerate((.55, .68, 0, .6)):
            r.inputs[i + 1].default_value = v
        l.new(t.outputs[0], r.inputs[0]); x.data_type = "RGBA"
        l.new(r.outputs[0], x.inputs[0]); l.new(c, x.inputs[6]); x.inputs[7].default_value = srgb((158, 156, 155))
        return nodes_mix(n, l, x.outputs[2], (92, 66, 54), 1.2 * s, .63, .70, .5, 10, .6, .7)
    q = lambda *c: tuple(v * dim for v in c)
    K.mat("iron", q(104, 103, 102), low=q(84, 83, 82), high=(196, 194, 192), rough=.46, metal=.2, scale=1.5 * s, extra=rubbed)
    K.mat("slate", q(80, 79, 78), low=q(62, 61, 60), high=(170, 168, 166), rough=.5, metal=.2, scale=1.4 * s, extra=rubbed)
    K.mat("ash", (146, 144, 142), low=(116, 113, 111), high=(218, 216, 214), rough=.42, metal=.25, scale=1.5 * s, extra=lambda n, l, c: nodes_mix(n, l, c, (94, 91, 89), 3.0 * s, .54, .66, .5, 12, .3, .8))


# ---- plates and trims -------------------------------------------------------------------------------------------------
def tooth(K, p, d, s, mat="gold", z=0.0):
    """Triangular trim point of length s at p, pointing along d (2D)."""
    d = Vector(d).normalized()
    q = Vector((-d.y, d.x))
    p = Vector(p)
    with K.at(T(0, 0, z)):
        K.prism([p - q * s * .5, p + d * s * -.0 + q * s * .5, p + d * s], 0, s * .28, mat, 0)


def panel(K, poly, w=.09, h=.09, field="hide", rim="gold", teeth=(), r=.05, seg=1, sink=.02, under=.04):
    """Trimmed armour plate: raised gold rim round a recessed field. poly convex; teeth = edge numbers that carry a trim point."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, list(poly[1:]) + [poly[0]])) < 0:
        poly = list(poly)[::-1]
    K.plate(poly, [(0, -under, rim), (0, h * .72, rim), (w * .28, h, rim), (w * .72, h, rim), (w, h * .72, rim), (w * 1.04, sink, rim),
                   (w * 1.3, sink, field)], r, seg)
    q = inset(poly, w * .9)
    for e in teeth:
        a, b = q[e % len(q)], q[(e + 1) % len(q)]
        d = (b - a).normalized()
        tooth(K, (a + b) / 2, (-d.y, d.x), min(w * 1.7, .24), rim, sink)


def quad(bl, br, tl, tr):
    """Frame on a leaning wall seen from outside: origin at the middle of the lower edge, x along it, y up the wall, z out.
    -> matrix, half width below, half width above, height"""
    bl, br, tl, tr = map(Vector, (bl, br, tl, tr))
    o, t = (bl + br) / 2, (tl + tr) / 2
    x = (br - bl).normalized()
    y = (t - o); y = (y - x * y.dot(x)).normalized()
    z = x.cross(y)
    return Matrix.Translation(o) @ Matrix((x, y, z)).transposed().to_4x4(), (br - bl).length / 2, (tr - tl).length / 2, (t - o).length


def trim(K, pts, w=.09, h=.09, mat="gold", closed=True, z=0.0):
    """Raised gold strip along a path in the local xy plane (any outline, notches too); w across, h high."""
    K.sweep([(q[0], q[1], z) for q in pts], [(-w / 2, -.04), (w / 2, -.04), (w / 2, h * .6), (w * .25, h), (-w * .25, h), (-w / 2, h * .6)], mat, closed)


def arrow(K, L, w, mat="gold", h=.07, neck=.42, stud=True, stem=.36):
    """Broad arrow of the Chaos star, tail at the origin, pointing along +x."""
    K.prism([(0, -w * stem * .5), (L * neck, -w * stem * .5), (L * (neck - .12), -w * .5), (L, 0), (L * (neck - .12), w * .5), (L * neck, w * stem * .5), (0, w * stem * .5)], -.02, h, mat, .035)
    if stud:
        with K.at(T(L * .56, 0, 0)):
            K.revolve([(w * .17, h - .01), (w * .17, h + w * .05), (w * .11, h + w * .10), (.004, h + w * .10)], mat, 8)


def frame_arch(K, out, inn, d0, d1, mat="iron", bevel=.05):
    """Thick bent beam between two open outlines of (x, z) points, from y = d0 (outer face) to y = d1."""
    L, q = [], 1 if d1 > d0 else -1
    for (ox, oz), (ix, iz) in zip(out, inn):
        o, i = Vector((ox, oz)), Vector((ix, iz))
        d = (i - o).normalized() * bevel
        L.append([(p.x, y, p.y) for p, y in ((o, d1), (o, d0 + q * bevel), (o + d, d0), (i - d, d0), (i, d0 + q * bevel), (i, d1))])
    K.loft(L, mat)


def tentacle(K, pts, r, mat="flesh", tip="bone", ribs=9):
    """Daemon limb: ringed flesh that turns to horn towards the tip, with suckers on the inner side."""
    P = [Vector(q) for q in pts]
    n = ribs * 2
    C = [spline(P, i / n * .72) for i in range(n + 1)]
    R_ = [r * (1 - .55 * i / n) * (1.0 if i % 2 else 1.14) for i in range(n + 1)]
    K.tube(C, R_, mat, 9, n)
    H = [spline(P, .69 + .31 * i / 4) for i in range(5)]
    K.tube(H, [r * .50, r * .42, r * .30, r * .16, .004], tip, 8, 8)
    for i in range(2, n - 1, 3):
        d = (P[-1] - P[0]); d = Vector((d.x, d.y, 0)).normalized() if Vector((d.x, d.y, 0)).length > .05 else Vector((1, 0, 0))
        thorn(K, C[i] - d * R_[i] * .8, -d + Vector((0, 0, .5)), r * .75, r * .16, tip, mat, 5)


def arrow3(K, L, w, h=.14, ridge=.12, neck=.46, stem=.42, mat="gold", edge=.0):
    """Broad arrow with a ridge down its middle, so its two halves catch the light differently; tail at the origin, along +x."""
    a, n0, b = w * stem * .5, L * neck, L * (neck - .13)
    P = [(0, -a), (n0, -a), (b, -w * .5), (L, 0), (b, w * .5), (n0, a), (0, a)]
    c = lambda q, k: (n0 + (q[0] - n0) * k, q[1] * k)
    V = [(x, y, -.04) for x, y in P] + [(x, y, h * .55) for x, y in P] + [(*c((x, y), .93), h) for x, y in P] + [(0, 0, h + ridge * .8), (n0, 0, h + ridge)]
    V[14] = (0, V[14][1], h); V[20] = (0, V[20][1], h)
    F = [tuple(range(7))[::-1]] + [(i + 7 * k, (i + 1) % 7 + 7 * k, (i + 1) % 7 + 7 * (k + 1), i + 7 * (k + 1)) for k in (0, 1) for i in range(7)]
    F += [(14, 15, 22, 21), (15, 16, 22), (16, 17, 22), (17, 18, 22), (18, 19, 22), (19, 20, 21, 22), (20, 14, 21)]
    K.emit(V, F, mat)


def star8(K, r, mat="gold", h=.06, hub=None, ring=True, w=.10):
    """Eight arrows round a ring: the star of Chaos."""
    for M in radial(8):
        with K.at(M):
            K.prism([(r * .30, -r * w * .5), (r * .70, -r * w * .5), (r * .66, -r * w * 1.5), (r, 0), (r * .66, r * w * 1.5), (r * .70, r * w * .5), (r * .30, r * w * .5)],
                    0, h, mat, r * .02)
    if ring:
        K.ring((0, 0, h * .55), r * .46, r * .055, mat, n=24, ns=6)
    K.revolve([(r * .34, -.01), (r * .34, h * 1.1), (r * .28, h * 1.5), (r * .2, h * 1.5, hub or mat), (.01, h * 1.7, hub or mat)], mat, 16)


def eye_star(K, r, mat="star", h=.05):
    """The yellow star with a slit eye."""
    P = [(q * cos(radians(22.5 * k + 90)), q * sin(radians(22.5 * k + 90))) for k in range(16) for q in [r * (1 if k % 4 == 0 else .92) if k % 2 == 0 else r * .5]]
    K.prism(P, -.01, h, mat, .012)
    K.revolve([(r * .40, h - .01, "dark"), (r * .40, h + .02, "dark"), (r * .34, h + .03, "dark"), (.01, h + .03, "dark")], "dark", 16, sy=.55)
    K.ball((0, 0, h + .02), (r * .24, r * .17, .04), mat, 12, 6)
    K.ball((0, 0, h + .035), (r * .07, r * .16, .04), "dark", 8, 6)


def studs(K, pts, r, mat="steel", normal=(0, 0, 1)):
    """Round-headed bolts, 16 triangles each."""
    for q in pts:
        with K.at(aim(q, Vector(q) + Vector(normal))):
            K.revolve([(r, -r * .2), (r * .62, r * .65)], mat, 4 if LOW else 5)


# ---- spikes -----------------------------------------------------------------------------------------------------------
def thorn(K, p, d, L, r, mat="steel", collar="iron", n=6):
    """Steel spike of length L from p along d, in a socket."""
    with K.at(aim(p, Vector(p) + Vector(d))):
        K.revolve([(r * 1.6, -r * .6, collar), (r * 1.35, r * .8, collar), (r * .98, r * .8, mat), (r * .62, L * .45, mat), (.004, L, mat)], mat, min(n, 5) if LOW else n)


def hook(K, p, d, L, r, bend, mat="gold", flat=.55):
    """Curved fang (bend = vector the middle is pushed by)."""
    a, b = Vector(p), Vector(p) + Vector(d).normalized() * L
    K.tube([a, (a + b) / 2 + Vector(bend), b], [r, r * .66, .004], mat, 6, 3, flat=flat)


def spear(K, p, L, mat="gold", pole="iron", r=.03, head=None):
    """Upright spear with a leaf blade."""
    q = head or min(.42, L * .45)
    with K.at(T(*p)):
        K.revolve([(r * 2, -.02), (r * 2, .05), (r, .08), (r, L - q)], pole, 5)
        K.revolve([(r * 1.5, L - q - .03), (r * 1.7, L - q + .03), (q * .20, L - q * .72), (q * .13, L - q * .4), (.004, L)], mat, 5, sy=.6)


def cone(K, p, h, r, mat="dark"):
    """Black iron stub chimney."""
    with K.at(T(*p)):
        K.revolve([(r * 1.35, -.03, "iron"), (r * 1.35, h * .12, "iron"), (r, h * .16, "iron"), (r * .92, h * .4), (r * .98, h * .43), (r * .86, h * .5), (r * .55, h), (r * .38, h), (r * .34, h * .8)], mat, 8)


def spiked_rail(K, a, b, n, L=.3, r=.035, up=(0, 0, 1), mat="gold", rail="iron", size=.07):
    """Bar from a to b with n thorns along `up`."""
    a, b, u = Vector(a), Vector(b), Vector(up)
    K.sweep([a, b], [(size * x, size * y) for x, y in ((-1, -1), (1, -1), (1, .6), (.6, 1), (-.6, 1), (-1, .6))], rail, up=u)
    for i in range(n):
        p = a.lerp(b, (i + .5) / n) + u * size * .8
        thorn(K, p, u, L * (1 if i % 2 == 0 else .72), r, mat, rail, 6)


# ---- bone, chain, hide ------------------------------------------------------------------------------------------------
def skull(K, c, s, face=(0, -1, 0), mat="bone", up=(0, 0, 1), dark="dark"):
    """Skull about s high for places seen from a few metres (170 triangles; K.skull is the fine one)."""
    c = Vector(c)
    with K.at(aim(c, c + Vector(face), up), scale(s)):
        K.ball((0, .12, -.02), (.37, .38, .42), mat, *((6, 4) if LOW else (7, 5)))
        K.box((0, -.18, .17), (.48, .24, .34), mat, 0)
        K.box((0, -.38, .14), (.32, .2, .3), mat, 0, rot=rx(8))
        for x in (-1, 1):
            with K.at(T(x * .155, .02, .0)):
                K.prism(ngon(5, .125, 90), .25, .405, dark, 0)
        K.prism([(-.06, -.2), (.06, -.2), (0, -.05)], .28, .36, dark, 0)


def chain(K, pts, link=.16, mat="steel", thick=.13):
    """Light chain (24 triangles a link; every second link is seen edge-on and only a bar) along a curve."""
    P = [Vector(p) for p in pts]
    L = sum((q - p).length for p, q in zip(P, P[1:]))
    n = max(2, int(L / (link * .92)))
    for i in range(n):
        a, b = (spline(P, i / n), spline(P, (i + 1) / n)) if len(P) > 2 else (P[0].lerp(P[1], i / n), P[0].lerp(P[1], (i + 1) / n))
        with K.at(aim(a, b), rz(45 + 90 * (i % 2)), T(0, 0, (b - a).length / 2), rx(90), scale(.6, 1, 1)):
            if i % 2:
                K.box((0, 0, 0), (link * 1.9 * thick, link * 1.1, link * thick * 1.9), mat, 0)
            else:
                K.ring((0, 0, 0), link * .5, link * thick, mat, n=5, ns=3)


def festoon(K, a, b, sag, link=.16, skulls=0, size=.24, face=(0, -1, 0), down=(0, 0, -1), mat="steel"):
    """Hanging chain with skulls on it."""
    a, b, d = Vector(a), Vector(b), Vector(down)
    P = [a, a.lerp(b, .25) + d * sag * .75, a.lerp(b, .5) + d * sag, a.lerp(b, .75) + d * sag * .75, b]
    chain(K, P, link, mat)
    for i in range(skulls):
        skull(K, spline(P, (i + 1) / (skulls + 1)) + d * size * .2 + Vector(face) * size * .15, size, face, up=-d)


def skull_pole(K, p, h, s=.32, face=(0, -1, 0), two=False, r=.05):
    """Trophy pole: bloodied stake with a skull on top."""
    p = Vector(p)
    K.tube([p, p + Vector((r * .5, 0, h * .5)), p + Vector((0, 0, h))], [r * 1.5, r, r * .8], "rust", 7, 4)
    K.ring(p + Vector((0, 0, h * .12)), r * 1.7, r * .5, "gold", n=10, ns=4)
    thorn(K, p + Vector((0, 0, h)), (0, 0, 1), s * .9, r * .7, "rust", "rust", 6)
    skull(K, p + Vector((0, 0, h + s * .1)), s, face)
    if two:
        skull(K, p + Vector((0, 0, h * .55)) + Vector(face) * r * 1.5, s * .85, face)


def skull_rack(K, a, b, n, s=.24, face=(0, -1, 0), rows=1, drop=(0, 0, -1)):
    """Rows of skulls on iron rods between a and b."""
    a, b, f, d = Vector(a), Vector(b), Vector(face), Vector(drop)
    for j in range(rows):
        o = d * s * 1.02 * j
        K.tube([a + o - (b - a).normalized() * s * .3, b + o + (b - a).normalized() * s * .3], s * .09, "steel", 5)
        for i in range(n - (j % 2)):
            skull(K, a.lerp(b, (i + .5 * (j % 2)) / max(n - 1, 1)) + o + f * s * .12, s, f, up=-d)


def hose(K, pts, r, mat="rust", rib=1.28, pitch=2.1, n=6):
    """Ribbed duct along a curve."""
    P = [Vector(p) for p in pts]
    L = sum((q - p).length for p, q in zip(P, P[1:]))
    m = max(4, int(L / (r * pitch)))
    C = [spline(P, i / m) for i in range(m + 1)]
    out, rs = [], []
    for i, c in enumerate(C):
        d = (C[min(i + 1, m)] - C[max(i - 1, 0)]).normalized() * r * .22
        out += [c - d, c + d]
        q = r * (rib if i % 2 else 1)
        rs += [q, q]
    K.tube(out, rs, mat, n, len(out) - 1)


def flayed(K, w, h, maw=False, face=True, mat="skin", off=.07):
    """Flayed hide nailed to a wall, local xy plane, top edge at y=0, hanging to -h, z out. maw = red toothed mouth."""
    with K.at(T(0, 0, off), rx(-90) @ scale(1, -1, 1)):
        K.banner(w, h, mat, wave=.035, tatter=h * .5, thick=.035, nx=6, nz=5, taper=.35)
    for x in (-.46, -.16, .16, .46):
        studs(K, [(x * w, -.03 * h, off + .02)], .045)
    c = (0, -h * .42, off + .02)
    if maw:
        with K.at(T(*c), scale(1, 1.25, 1)):
            K.revolve([(w * .27, 0, "flesh"), (w * .25, .07, "flesh"), (w * .2, .06, "red"), (w * .11, -.0, "red"), (w * .1, .02, "dark"), (.01, .02, "dark")], "flesh", 14)
            for M in radial(9, 8):
                with K.at(M):
                    K.tube([(w * .25, 0, .05), (w * .11, 0, .075)], [w * .03, .004], "bone", 4, 1)
    elif face:
        skull(K, (0, c[1] + h * .08, off + .0), w * .62, (0, 0, 1), mat, up=(0, 1, 0))
        for s in (-1, 1):
            hook(K, (s * w * .2, c[1] + h * .22, off + .05), (s, .9, .3), w * .3, w * .055, (s * .03, -.02, 0), "bone", 1)


def _inverts(F):
    b, at = bmesh.new(), {}
    for f in F:
        b.faces.new([at.setdefault(v, None) or at.__setitem__(v, b.verts.new(v.co)) or at[v] for v in f.verts])
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    bmesh.ops.dissolve_degenerate(b, dist=1e-5, edges=b.edges)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    v = b.calc_volume(signed=True)
    b.free()
    return v < 0


def _face(K, w, mat, seed, tris):
    rng = random.Random(seed)
    P = [("ball", (0, w * .14, -w * .02), (w * .27, w * .30, w * .17)), ("ball", (0, -w * .16, -w * .03), (w * .19, w * .30, w * .14)),
         ("limb", [(-w * .22, w * .24, w * .08), (0, w * .16, w * .15), (w * .22, w * .24, w * .08)], [w * .06, w * .055, w * .06]),
         ("limb", [(0, w * .18, w * .13), (0, w * .03, w * .19)], [w * .035, w * .05]),
         ("limb", [(-w * .2, w * .05, w * .06), (-w * .15, -w * .2, w * .07), (-w * .09, -w * .4, w * .06)], [w * .07, w * .045, w * .05]),
         ("limb", [(w * .2, w * .05, w * .06), (w * .15, -w * .2, w * .07), (w * .09, -w * .4, w * .06)], [w * .07, w * .045, w * .05]),
         ("limb", [(-w * .1, -w * .41, w * .06), (w * .1, -w * .41, w * .06)], [w * .06, w * .06])]
    for k in range(11):                                      # skin drawn out in strands
        a = 2 * pi * (k + rng.uniform(-.3, .3)) / 11
        r, b = w * rng.uniform(.52, .92), a + rng.uniform(-.25, .25)
        P.append(("limb", [(cos(a) * w * .16, sin(a) * w * .25, 0), (cos(a) * r * .65, sin(a) * r * .75, w * .015), (cos(b) * r, sin(b) * r * 1.05, -w * .005)], [w * .085, w * .038, w * .02]))
    P += [("cut", (s * w * .115, w * .085, w * .15), (w * .075, w * .06, w * .09)) for s in (-1, 1)] + [("cut", (0, -w * .20, w * .12), (w * .085, w * .16, w * .11))]
    K.organic(P, mat, voxel=w * .024, tris=tris, bumps=w * .02, bump_size=w * .22, smooth=2)


def horror(K, w, mat="skin", seed=1, tris=1000):
    """Screaming face stretched over a wall (local xy plane), about w wide and 1.3 w high, melted into it."""
    for turn in range(12):                                   # another shape of strands when the skin would come out inside out
        n0 = len(K.bm.faces)
        _face(K, w, mat, seed + 100 * turn, tris)
        K.bm.faces.ensure_lookup_table()
        F = K.bm.faces[n0:]
        if not _inverts(F):
            break
        bmesh.ops.delete(K.bm, geom=F, context="FACES")
    for s in (-1, 1):
        K.ball((s * w * .115, w * .085, w * .075), (w * .06, w * .05, w * .035), "dark", 7, 4)
    K.ball((0, -w * .20, w * .035), (w * .085, w * .16, w * .03), "dark", 8, 4)
    for q in range(5):
        for y, d in ((-.075, -1), (-.335, 1)):
            x = (q - 2) * w * .03
            K.tube([(x, y * w - abs(q - 2) * w * .012 * -d, w * .085), (x, (y + d * .06) * w, w * .085)], [w * .017, .003], "bone", 4, 1)


def facehide(K, w, h, mat="skin", seed=1, tris=1300):
    """Flayed face stretched square over a frame and nailed at its corners; local xy plane, origin in the middle, z outwards."""
    rng = random.Random(seed)
    a, b, t = w / 2, h / 2, w * .035
    P = [("box", (0, 0, t * .7), (w * .74, h * .80, t * 1.5)), ("ball", (0, h * .10, t), (w * .30, h * .30, w * .10)), ("ball", (0, -h * .20, t), (w * .20, h * .20, w * .085)),
         ("limb", [(-w * .27, h * .20, w * .08), (0, h * .14, w * .13), (w * .27, h * .20, w * .08)], [w * .045, w * .05, w * .045]),
         ("limb", [(0, h * .14, w * .12), (0, -h * .02, w * .165)], [w * .03, w * .045])]
    for s in (-1, 1):
        P += [("limb", [(s * w * .30, h * .30, t), (s * a * .96, b * .98, t * .9)], [w * .11, w * .04]), ("limb", [(s * w * .26, -h * .30, t), (s * a * .90, -b * .98, t * .9)], [w * .10, w * .035]),
              ("limb", [(s * w * .24, h * .02, w * .075), (s * w * .15, -h * .16, w * .10), (s * w * .11, -h * .30, w * .07)], [w * .05, w * .04, w * .04]),
              ("limb", [(s * w * .30, -h * .04, t), (s * a * .88, -h * rng.uniform(-.02, .1), t * .8)], [w * .07, w * .03])]
        P += [("cut", (s * w * .125, h * .075, w * .125), (w * .085, h * .06, w * .085))]
    P += [("cut", (0, -h * .20, w * .12), (w * .11, h * .115, w * .10))]
    K.organic(P, mat, voxel=w * .021, tris=tris, bumps=w * .02, bump_size=w * .2, smooth=2)
    for s in (-1, 1):
        K.ball((s * w * .125, h * .072, w * .055), (w * .07, h * .048, w * .02), "dark", 7, 4)
        studs(K, [(s * a * .93, b * .94, t * 1.9), (s * a * .87, -b * .94, t * 1.8)], w * .045)
    K.ball((0, -h * .20, w * .045), (w * .10, h * .11, w * .02), "dark", 8, 4)
    for q in range(5):
        for y, d in ((-.105, -1), (-.295, 1)):
            x = (q - 2) * w * .034
            K.tube([(x, y * h, w * .085), (x, y * h + d * h * .045, w * .088)], [w * .018, .003], "bone", 4, 1)


def sinews(K, w, h, n, r, mat="corpse", seed=0):
    """Skin threads drawn taut over a field w x h (local xy plane)."""
    rng = random.Random(seed)
    for _ in range(n):
        a = Vector((rng.uniform(-w / 2, w / 2), rng.uniform(-h / 2, h / 2), 0))
        d = Vector((rng.uniform(-1, 1), rng.uniform(-.6, .6), 0)).normalized() * rng.uniform(.25, .45) * w
        k = Vector((-d.y, d.x, 0)) * rng.uniform(-.2, .2)
        K.tube([a - d * .5, a + k, a + d * .5], [r * .4, r, r * .3], mat, 5, 6, flat=1.5)
        for s in (-1, 1):
            e = a + d * .22 * s + k * .7
            K.tube([e, e + Vector((-d.y, d.x, 0)) * s * .32 + d * .18 * s], [r * .7, .006], mat, 4, 2, flat=1.4)


def tendrils(K, c, R, n, r, mat="flesh", seed=0, lift=.25, fork=True):
    """Flesh roots spreading over a floor from c (z = the floor)."""
    rng = random.Random(seed)
    x, y, z = c
    for k in range(n):
        a = 2 * pi * (k + rng.uniform(-.25, .25)) / n
        L = R * rng.uniform(.7, 1.05)
        b = a + rng.uniform(-.5, .5)
        P = [(x, y, z + r * lift), (x + cos(a) * L * .4, y + sin(a) * L * .4, z + r * .35), (x + cos(b) * L * .75, y + sin(b) * L * .75, z + r * .1), (x + cos(b + .3) * L, y + sin(b + .3) * L, z - r * .2)]
        K.tube(P, [r, r * .7, r * .42, .01], mat, 5, 6, flat=1.7)
        if fork:
            q, e = Vector(P[1]), b + rng.choice((-1, 1)) * .9
            K.tube([q, q + Vector((cos(e) * L * .25, sin(e) * L * .25, -r * .2)), q + Vector((cos(e + .3) * L * .48, sin(e + .3) * L * .48, -r * .5))], [r * .5, r * .32, .008], mat, 5, 4)


def rubble(K, w, h, n, mats=("rust", "dark", "bone"), s=.2, seed=3):
    """Scrap and bones heaped on the local xy plane."""
    rng = random.Random(seed)
    for _ in range(n):
        p = (rng.uniform(-w / 2, w / 2), rng.uniform(0, h), rng.uniform(0, s * .4))
        a = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-.2, .3))).normalized() * s * rng.uniform(.5, 1.1)
        K.tube([Vector(p) - a, Vector(p) + a], s * rng.uniform(.13, .24), rng.choice(mats), 5)


# ---- the blade spire (HQ and temple) ----------------------------------------------------------------------------------
def spire(K, top=7.73, mask=False, seed=2, foot=(-.32, 2.15)):
    """Broken blade tower standing on z=0, x = thickness, hooks towards -y, back spikes towards +y. Given for a top at 7.73."""
    k = top / 7.73
    with K.at(scale(.8, 1, k)):
        # foot
        K.box((0, foot[0], .14), (.92, foot[1], .36), "dark", .06)
        K.box((0, foot[0] * .9, .46), (.74, foot[1] - .35, .34), "iron", .06)
        for i in range(4):
            K.box((0, .74 - i * .02, .72 + i * .14), (.58 - i * .02, .34, .09), "rust", .02)
        K.box((0, -.25, .86), (.66, 1.3, .62), "iron", .08, taper=.9)
        for s in (1, -1):
            with K.at(T(s * .32, -.30, .84), ry(90 * s)):
                K.revolve([(.24, -.02, "dark"), (.24, .05, "dark"), (.2, .07, "gold"), (.17, .13, "gold"), (.09, .13, "gold"), (.07, .09, "dark"), (.01, .09, "dark")], "dark", 6)
        with K.at(SIDE):
            # rear column, fin, collar, neck
            K.prism([(.1, 1.0), (.62, 1.0), (.62, 5.0), (.14, 5.0)], -.19, .19, "iron", .045)
            K.prism([(.2, .9), (-.94, .9), (-.94, 1.3), (-.27, 5.0), (.2, 5.0)], -.12, .12, "dark", .02)
            for s in (-1, 1):                     # raised frame and vent slots on both cheeks
                with K.at(scale(1, 1, s)):
                    K.prism([(.0, 1.12), (-.55, 1.12), (-.3, 2.9), (.02, 2.6)], .10, .165, "iron", .02)
                    for i in range(5):
                        K.box((.36, 1.35 + i * .13, .19), (.32, .06, .05), "dark", .01)
                    K.prism([(.24, 2.25), (.5, 2.25), (.5, 4.7), (.24, 4.55)], .17, .225, "dark", .015)
                    for i in range(4):
                        K.box((-.12 - .02 * (3 - i), 3.1 + i * .42, .125), (.24, .07, .05), "iron", .012)
            K.prism([(.68, 4.92), (-.34, 4.92), (-.38, 5.02), (-.34, 5.16), (.68, 5.16)], -.25, .25, "iron", .04)
            K.prism([(.64, 5.14), (-.30, 5.14), (-.26, 5.34), (.18, 6.28), (.56, 6.28)], -.17, .17, "iron", .05)
            for s in (-1, 1):
                K.prism([(.52, 5.3), (-.08, 5.3), (.24, 6.05), (.5, 6.05)], *sorted((s * .15, s * .195)), "dark", .02)
            K.prism([(.5, 5.95), (.42, 5.78), (-.2, 5.98), (-.24, 6.1), (-.12, 7.55), (-.1, 7.73), (.32, 7.73), (.5, 6.1)], -.085, .085, "gold", .04)
            for s in (-1, 1):                     # ribs and rivets on the gold blade
                with K.at(scale(1, 1, s)):
                    K.prism([(.36, 6.1), (.24, 6.05), (.12, 7.6), (.22, 7.6)], .07, .115, "gold", .015)
                    for i in range(4):
                        K.prism([(.12 - i * .01, 6.32 + i * .36), (-.14 + i * .012, 6.25 + i * .36), (-.14 + i * .012, 6.31 + i * .36), (.12 - i * .01, 6.38 + i * .36)], .07, .105, "gold", 0)
                    studs(K, [(.3, 6.0, .08), (0, 6.06, .08), (.5, 5.05, .24), (.15, 5.05, .24), (-.2, 5.05, .24)], .035, "steel", (0, 0, 1))
        # gold cutting edge with hooked teeth
        a, b = Vector((0, -.96, 1.12)), Vector((0, -.30, 4.92))
        K.sweep([a, b], [(-.10, -.10), (.10, -.10), (.10, .03), (.03, .12), (-.03, .12), (-.10, .03)], "gold", up=(0, -1, 0))
        for i in range(8):
            p = a.lerp(b, (i + .55) / 8.2)
            hook(K, p, (0, -1, .28), .58 - .014 * i, .12, (0, 0, -.05))
        for z, y, L in ((7.6, .30, .42), (7.2, .34, .42), (6.8, .39, .42), (5.36, .56, .45)):
            hook(K, (0, y, z), (0, 1, .22), L, .085, (0, 0, -.04))
        if mask:                                  # flayed face stretched round the shaft
            K.organic([("ball", (0, -.02, 2.65), (.24, .72, .34)), ("ball", (0, -.55, 2.55), (.22, .24, .4)), ("limb", [(0, .5, 2.9), (0, .68, 3.1)], [.2, .06]),
                       ("limb", [(.12, -.3, 2.5), (.16, -.35, 1.95), (.13, -.2, 1.7)], [.09, .06, .03]), ("limb", [(-.12, -.3, 2.5), (-.16, -.4, 1.9), (-.13, -.3, 1.6)], [.09, .06, .03]),
                       ("limb", [(-.13, .3, 2.5), (-.2, .35, 2.1), (-.19, .3, 1.8)], [.08, .05, .03]), ("limb", [(.13, .3, 2.5), (.2, .35, 2.1), (.19, .3, 1.8)], [.08, .05, .03])],
                      "skin", voxel=.045, tris=850, bumps=.03, bump_size=.25)
            for s in (-1, 1):
                skull(K, (s * .19, -.12, 2.62), .52, (s, 0, 0), "skin")


# ---- where the triangles go -------------------------------------------------------------------------------------------
def tally(K, names):
    """Wraps the shape functions `names` (dict name -> function, usually globals()) and returns a dict that fills with triangles per function."""
    count, depth = {}, [0]

    def wrap(label, f):
        def g(*a, **k):
            n0 = len(K.bm.faces)
            depth[0] += 1
            try:
                return f(*a, **k)
            finally:
                depth[0] -= 1
                if depth[0] == 0 or label.startswith("*"):
                    K.bm.faces.ensure_lookup_table()
                    t = sum(len(K.bm.faces[i].verts) - 2 for i in range(n0, len(K.bm.faces)))
                    c = count.setdefault(label, [0, 0]); c[0] += 1; c[1] += t
        return g
    for m in ("box", "prism", "plate", "revolve", "cyl", "tube", "sweep", "ring", "ball", "loft", "rivets", "banner", "skull", "organic"):
        setattr(K, m, wrap("K." + m, getattr(K, m)))
    return count, wrap


def watch(K, scope):
    """lean(K) plus the triangle tally for the shapes of this file; scope = globals() of the recipe. Call show_tally(K, result) at the end."""
    import sys
    lean(K)
    count, wrap = tally(K, None)
    me = sys.modules[__name__]
    for f in ("thorn", "spear", "cone", "skull", "chain", "skull_pole", "hose", "flayed", "tendrils", "spire", "panel", "tooth", "eye_star", "star8", "hook", "studs", "horror", "arrow"):
        g = wrap(f, getattr(me, f))
        setattr(me, f, g)
        if f in scope:
            scope[f] = g
    return count


def frames(w, d, z0, w1, d1, z1, cx=0.0, cy=0.0, cy1=None):
    """The four leaning faces of a frustum (w x d at z0, w1 x d1 at z1) as quad() frames: front, right, back, left."""
    cy1 = cy if cy1 is None else cy1
    B = [(cx + x * w / 2, cy + y * d / 2, z0) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    U = [(cx + x * w1 / 2, cy1 + y * d1 / 2, z1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return [quad(B[i], B[(i + 1) % 4], U[i], U[(i + 1) % 4]) for i in range(4)]
