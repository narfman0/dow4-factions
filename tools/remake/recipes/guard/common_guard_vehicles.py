"""Shared parts of the Imperial Guard vehicles (Leman Russ now; Chimera, Baneblade, Basilisk, Hydra can use them).

Axes: metres, z up, front = -y, in the ASSEMBLED pose (first frame of the clips, what the viewer shows), not the kit's
pose. The kit reads a tank without an idle clip in a leftover pose (hull 0.51 m up, tracks 0.10 m up, one of them 0.07 m
back), so its K.lo/K.pivot do not fit together. part() puts each bone's parts where the kit wants them:

    with part(K, "leman_body"): ...      # numbers in here are the assembled tank's

Track units are written once for the +x side; use `with part(K, bone), K.at(MIRROR_X)` for the other.
"""
from kit import *


@contextmanager
def part(K, bone):
    with K.on(bone), K.at(K.pose[bone]):
        yield


def ntris(K):
    return sum(len(f.verts) - 2 for f in K.bm.faces)


@contextmanager
def tally(K, what):
    a = ntris(K)
    yield
    print(f"NEW TRI {what}: {ntris(K) - a}")


def frame(o, x, y):
    """Matrix at o whose x axis runs along x, whose xy plane holds y; z = the way out (x cross y)."""
    x = Vector(x).normalized()
    z = x.cross(Vector(y)).normalized()
    return Matrix.Translation(o) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()


SIDE = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # local (u, v, w) -> x = w, y = u, z = v: plates on a +x flank


def clip(poly, a, b):
    """The part of a convex polygon left of the line a -> b."""
    out, (ax, ay), (bx, by) = [], a, b
    side = lambda p: (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)
    for i, q in enumerate(poly):
        p = poly[i - 1]
        s, t = side(p), side(q)
        if (s >= 0) != (t >= 0):
            k = s / (s - t)
            out.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
        if t >= 0:
            out.append((q[0], q[1]))
    return out


# ---- materials --------------------------------------------------------------------------------------------------------
def weather(n, l, col, chip=(138, 142, 104), mud=(74, 64, 48), top=.95):
    """Stains, paint chips and mud: mud climbs to about z = top of the kit's pose, so only the running gear gets it."""
    def mix(fac, a, c):
        x = n.new("ShaderNodeMix"); x.data_type = "RGBA"
        l.new(fac, x.inputs[0]); l.new(a, x.inputs[6]); x.inputs[7].default_value = srgb(c)
        return x.outputs[2]

    def ramp(src, *v):
        r = n.new("ShaderNodeMapRange")
        for i, q in enumerate(v):
            r.inputs[i + 1].default_value = q
        l.new(src, r.inputs[0])
        return r.outputs[0]

    def nz(scale, detail, stretch=(1, 1, 1)):
        m, t = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise")
        m.inputs["Scale"].default_value = stretch
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = scale, detail
        l.new(co.outputs["Object"], m.inputs["Vector"]); l.new(m.outputs[0], t.inputs["Vector"])
        return t.outputs[0]
    co, sep = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ")
    l.new(co.outputs["Object"], sep.inputs[0])
    col = mix(ramp(nz(2.4, 6, (1, 1, .35)), .52, .74, 0, .62), col, (40, 44, 26))   # dark stains, drawn out downwards
    col = mix(ramp(nz(11, 8), .655, .70, 0, .45), col, chip)                         # chips
    h, a = n.new("ShaderNodeMath"), n.new("ShaderNodeMath")
    h.operation, a.operation = "MULTIPLY_ADD", "ADD"
    l.new(nz(3.5, 5), h.inputs[0]); h.inputs[1].default_value, h.inputs[2].default_value = -1.1, .55
    l.new(h.outputs[0], a.inputs[0]); l.new(sep.outputs["Z"], a.inputs[1])
    return mix(ramp(a.outputs[0], top - .45, top - .15, .8, 0), col, mud)


def shade(dist=.75, depth=.72, dirty=True):
    """extra= for K.mat: weather() and a broad soft shadow under overhangs and between big parts, as painted on the old tank."""
    def f(n, l, col):
        if dirty:
            col = weather(n, l, col)
        ao, r, x = n.new("ShaderNodeAmbientOcclusion"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeMix")
        ao.inputs["Distance"].default_value, ao.samples = dist, 8 if FINAL else 3
        for i, v in enumerate((.25, .95, depth, 0)):
            r.inputs[i + 1].default_value = v
        l.new(ao.outputs["AO"], r.inputs[0])
        x.data_type, x.blend_type = "RGBA", "MULTIPLY"
        l.new(r.outputs[0], x.inputs[0]); l.new(col, x.inputs[6]); x.inputs[7].default_value = (.16, .15, .11, 1)
        return x.outputs[2]
    return f


def blotches(blobs, colour, warp=.30, edge=.22):
    """extra= for K.mat: camouflage patches at given places, blobs = [(x, y, z, radius)] in the kit's pose; shade() on top."""
    def f(n, l, col):
        co, no = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 2.2, 3
        l.new(co.outputs["Object"], no.inputs["Vector"])
        sub, mul, add = (n.new("ShaderNodeVectorMath") for _ in range(3))
        sub.operation, mul.operation, add.operation = "SUBTRACT", "SCALE", "ADD"
        l.new(no.outputs["Color"], sub.inputs[0]); sub.inputs[1].default_value = (.5, .5, .5)
        l.new(sub.outputs[0], mul.inputs[0]); mul.inputs["Scale"].default_value = warp * 2
        l.new(co.outputs["Object"], add.inputs[0]); l.new(mul.outputs[0], add.inputs[1])
        last = None
        for x, y, z, r in blobs:
            d, m = n.new("ShaderNodeVectorMath"), n.new("ShaderNodeMath")
            d.operation, m.operation = "DISTANCE", "DIVIDE"
            l.new(add.outputs[0], d.inputs[0]); d.inputs[1].default_value = (x, y, z)
            l.new(d.outputs["Value"], m.inputs[0]); m.inputs[1].default_value = r
            if last is None:
                last = m.outputs[0]
            else:
                k = n.new("ShaderNodeMath"); k.operation = "MINIMUM"
                l.new(last, k.inputs[0]); l.new(m.outputs[0], k.inputs[1])
                last = k.outputs[0]
        r = n.new("ShaderNodeMapRange")
        for i, v in enumerate((1 - edge, 1 + edge, 1, 0)):
            r.inputs[i + 1].default_value = v
        l.new(last, r.inputs[0])
        x = n.new("ShaderNodeMix"); x.data_type = "RGBA"
        l.new(r.outputs[0], x.inputs[0]); l.new(col, x.inputs[6]); x.inputs[7].default_value = srgb(colour)
        return shade()(n, l, x.outputs[2])
    return f


GREEN, TAN = (66, 81, 40), (136, 126, 97)


def materials(K, green_on_tan=(), tan_on_green=()):
    """green, tan, and both with patches of the other: camo (green ground), sand (tan ground)."""
    g = dict(low=(60, 74, 38), high=(156, 174, 112), rough=.60, bump=.30, scale=.9, wear=1.7, dirt=.9)
    t = dict(low=(116, 106, 80), high=(202, 194, 164), rough=.66, bump=.30, scale=.9, wear=1.5, dirt=.9)
    K.mat("green", GREEN, **g, extra=shade())
    K.mat("camo", GREEN, **g, extra=blotches(tan_on_green, tuple(.86 * c for c in TAN)) if tan_on_green else shade())
    K.mat("tan", TAN, **t, extra=shade())
    K.mat("sand", TAN, **t, extra=blotches(green_on_tan, GREEN) if green_on_tan else shade())
    K.mat("olive", (56, 70, 36), low=(46, 58, 29), high=(160, 178, 116), rough=.58, bump=.30, scale=.9, wear=1.7, dirt=.9, extra=shade())
    K.mat("deep", (50, 62, 32), low=(34, 42, 22), high=(104, 120, 70), rough=.7, scale=1.2, wear=1.2)
    K.mat("gun", (92, 88, 88), low=(56, 53, 53), high=(172, 168, 164), rough=.42, metal=.3, scale=3, wear=1.4)
    K.mat("steel", (158, 158, 156), low=(112, 110, 106), high=(216, 216, 212), rough=.40, metal=.25, scale=3, wear=1.2)
    K.mat("track", (100, 91, 80), low=(64, 56, 47), high=(160, 150, 134), rough=.65, metal=.2, scale=4, dirt=.8, wear=1.3)
    K.mat("pad", (134, 122, 107), low=(92, 82, 68), high=(190, 178, 160), rough=.6, metal=.2, scale=5)
    K.mat("black", (22, 21, 19), low=(12, 11, 10), high=(44, 42, 38), rough=.85, scale=3, wear=.3)
    K.mat("red", (166, 84, 58), low=(122, 64, 42), high=(206, 160, 132), rough=.65, scale=2, wear=1, extra=shade())
    K.mat("white", (164, 170, 148), low=(112, 122, 96), high=(212, 214, 200), rough=.65, scale=2, wear=.9, extra=shade())
    K.mat("relief", (118, 138, 78), low=(84, 102, 50), high=(184, 200, 140), rough=.6, scale=3, wear=1.6)
    K.mat("lens", (24, 150, 62), low=(12, 92, 36), high=(120, 230, 150), rough=.15, glow=.35, dirt=.3, wear=.4)
    K.mat("redlens", (190, 40, 34), rough=.15, glow=.35, dirt=.3, wear=.3)
    K.mat("canvas", (118, 108, 78), low=(78, 70, 48), high=(150, 140, 108), rough=.95, scale=3, bump=.6, wear=.3)
    K.mat("soot", (44, 39, 35), low=(22, 20, 18), high=(84, 74, 64), rough=.85, scale=3)


# ---- small parts ------------------------------------------------------------------------------------------------------
def rivet(K, p, r, mat, normal=(0, 0, 1), n=5):
    """13 triangles, open below; stands .62 r proud, sunk a little."""
    with K.at(aim(p, Vector(p) + Vector(normal))):
        a, b = ([(q * cos(2 * pi * k / n), q * sin(2 * pi * k / n), z) for k in range(n)] for q, z in ((r, -r * .5), (r * .62, r * .62)))
        K.loft([a, b], mat, caps=(False, True))


def rivets(K, a, b, n, r, mat, normal=(0, 0, 1)):
    a, b = Vector(a), Vector(b)
    for i in range(n):
        rivet(K, a.lerp(b, i / max(n - 1, 1)), r, mat, normal)


def strip(K, a, b, w, h, mat, rmat=None, n=0, normal=(0, 0, 1), r=.018):
    """Flat bar from a to b with a row of rivets."""
    a, b = Vector(a), Vector(b)
    with K.at(frame((a + b) / 2, b - a, Vector(normal).cross(b - a))):
        L = (b - a).length
        K.box((0, 0, 0), (L, w, h * 2), mat, 0)
        for i in range(n):
            rivet(K, (L * ((i + .5) / n - .5), 0, h), r, rmat or mat)


def hub(K, p, r, mat, normal=(1, 0, 0), lobes=True, n=10):
    """Wheel boss: ring, hollow, four-armed nut."""
    with K.at(aim(p, Vector(p) + Vector(normal))):
        K.revolve([(r, -.02), (r, r * .18), (r * .82, r * .34), (r * .66, r * .12)], mat, n)
        if lobes:
            K.box((0, 0, r * .2), (r * .8, r * .3, r * .5), mat, 0)
            K.box((0, 0, r * .2), (r * .3, r * .8, r * .5), mat, 0)


def road_wheel(K, c, r, w, mat, tyre, n=18):
    """Dished wheel on the x axis, both faces; c = its middle."""
    with K.at(aim(c, Vector(c) + Vector((1, 0, 0)))):
        h = w / 2
        K.revolve([(r * .18, -h * .9, mat), (r * .25, -h * .6, mat), (r * .7, -h * .5, mat), (r * .8, -h, tyre), (r, -h * .85, tyre), (r, h * .85, tyre),
                   (r * .8, h, tyre), (r * .7, h * .5, mat), (r * .25, h * .6, mat), (r * .18, h * .9, mat)], mat, n)


def skull(K, c, s, mat, dark, face=(0, -1, 0), up=(0, 0, 1)):
    """Skull relief about s high, 150 triangles: cranium, cheeks, teeth, eye holes."""
    f = Vector(face).normalized()
    with K.at(frame(c, Vector(up).cross(f), up), scale(s)):
        K.ball((0, .14, 0), (.42, .36, .24), mat, 12, 5)
        K.box((0, -.14, .07), (.60, .22, .30), mat, 0, taper=.85)
        K.box((0, -.37, .06), (.38, .26, .28), mat, 0, taper=.9)
        for x in (-1, 1):
            K.box((x * .17, .0, .17), (.20, .17, .14), dark, 0, rz(x * 14))
        K.prism([(-.05, -.22), (.05, -.22), (0, -.11)], .1, .235, dark, 0)
        for x in (-.10, 0, .10):
            K.box((x, -.41, .185), (.03, .15, .04), dark, 0)


def eagle(K, w, mat):
    """Two-headed eagle relief on the local xy plane, w wide, wings out along x, heads to +y, grows along +z."""
    with K.at(scale(w)):
        K.prism([(-.07, -.10), (0, -.22), (.07, -.10), (.08, .06), (-.08, .06)], -.011, .046, mat, 0, top=.8)
        for s in (-1, 1):
            K.prism([(s * .004, .041), (s * .07, .04), (s * .10, .12), (s * .05, .15)], -.01, .04, mat, 0)
            K.prism([(s * x, y) for x, y in ((.05, .09), (.30, .135), (.50, .12), (.475, .07), (.405, .065), (.39, .02), (.315, .015), (.295, -.035), (.215, -.04), (.19, -.09), (.05, -.09))], -.012, .022, mat, 0)
            K.prism([(s * x, y) for x, y in ((.05, .085), (.30, .125), (.43, .112), (.30, .05), (.16, .0), (.052, -.02))], .0, .038, mat, 0)


def grille(K, w, d, n, frame_mat, slat_mat, dark, rim=.06, h=.05, tilt=35):
    """Louvred deck grille on the local xy plane, n slats across."""
    K.box((0, 0, .004), (w - rim, d - rim, .02), dark, 0)
    for s in (-1, 1):
        K.box((s * (w - rim) / 2, 0, h / 2), (rim, d, h + .02), frame_mat, .012)
        K.box((0, s * (d - rim) / 2, h / 2), (w - 2 * rim, rim, h + .01), frame_mat, 0)
    for i in range(n):
        y = ((i + .5) / n - .5) * (d - 2 * rim)
        K.box((0, y, h * .5), (w - 2 * rim + .01, (d - 2 * rim) / n * .44, .016), slat_mat, 0, rx(tilt))


def lamps(K, w, body, lens, n=3, d=.16, h=.13):
    """Hooded block with n round lenses looking to local -y, standing on the local xy plane."""
    with K.at(SIDE):
        K.prism([(-d * .45, -.02), (d * .5, -.02), (d * .5, h * .75), (-d * .95, h), (-d * .95, h * .84), (-d * .45, h * .7)], -w / 2, w / 2, body, 0)
    r = min(w / n * .42, h * .32)
    for i in range(n):
        x = ((i + .5) / n - .5) * w * .94
        with K.at(aim((x, -d * .42, h * .36), (x, -d, h * .36))):
            K.revolve([(r, 0), (r * .85, d * .2), (r * .3, d * .27)], lens, 8)


def hoop(K, a, b, h, r, mat, normal=(0, 0, 1)):
    """Lifting eye or grab handle: a bent rod from a to b standing h proud."""
    a, b, n = Vector(a), Vector(b), Vector(normal).normalized()
    K.tube([a - n * r, a + n * h * .8, a.lerp(b, .25) + n * h, a.lerp(b, .75) + n * h, b + n * h * .8, b - n * r], r, mat, 4, 5)


# ---- running gear -----------------------------------------------------------------------------------------------------
def path_points(poly, r, seg, pitch):
    """Closed outline (y, z) with rounded corners cut into equal steps: [(point, tangent)] and the rounded outline."""
    P = [Vector(p) for p in rounded(poly, r, seg)]
    L = [(P[(i + 1) % len(P)] - P[i]).length for i in range(len(P))]
    n = round(sum(L) / pitch)
    step, out = sum(L) / n, []
    for k in range(n):
        d, i = k * step, 0
        while d > L[i]:
            d -= L[i]; i += 1
        t = (P[(i + 1) % len(P)] - P[i]).normalized()
        out.append((P[i] + t * d, t))
    smooth = []
    for k in range(n):                                          # chord directions, so that links lie on the bends
        a, b = out[k - 1][0], out[(k + 1) % n][0]
        smooth.append((out[k][0], (b - a).normalized()))
    return smooth, P, step


def track(K, poly, x0, x1, pitch=.18, r=.3, seg=4, state=lambda p: 2, thick=.06):
    """Track run round a counter-clockwise outline (y, z) = the middle line of the links.
    state(point): 0 = hidden, no link; 1 = plain link (under the hull); 2 = full link with pad, cleats and pin."""
    pts, P, step = path_points(poly, r, seg, pitch)
    c, w = (x0 + x1) / 2, x1 - x0
    inner = [Vector(p) for p in inset(P, thick * .9)]
    a = [(c - w * .44, p.x, p.y) for p in P]; b = [(c + w * .44, p.x, p.y) for p in P]
    ai = [(c - w * .44, p.x, p.y) for p in inner]; bi = [(c + w * .44, p.x, p.y) for p in inner]
    K.loft([a, b, bi, ai, a], "black", caps=(False, False))
    for p, t in pts:
        s = state(p)
        if not s:
            continue
        with K.at(frame((c, p.x, p.y), (1, 0, 0), (0, t.x, t.y))):
            with K.at(scale(1, 1, -1)):                         # local x across, y along the run, z = away from the wheels
                K.box((0, 0, 0), (w, step * .80, thick), "track", 0)
                if s > 1:
                    K.box((0, 0, thick * .75), (w * .34, step * .62, thick * .7), "pad", 0, taper=.86)
                    for q in (-1, 1):
                        K.box((q * w * .345, step * .14 * q, thick * .7), (w * .25, step * .40, thick * .6), "track", 0, taper=.85)
                    K.box((0, step * .5, -.002), (w * 1.04, step * .16, thick * .55), "track", 0)


# ---- weapons ----------------------------------------------------------------------------------------------------------
def heavy_bolter(K, L=.72, side=1):
    """Heavy bolter with its muzzle at the local origin, looking to -y. L = length shown. side = where the feed sits."""
    h0, h1 = -.085, .215                                        # receiver, below and above the bore
    y0 = .17                                                    # its front face
    with K.at(SIDE):
        K.prism([(y0, h0 + .05), (y0 + .05, h0), (L, h0), (L, h1 - .03), (y0 + .22, h1 - .03), (y0 + .17, h1 + .055), (y0 + .06, h1 + .055), (y0, h1 - .05)],
                -.072, .072, "gun", .014)
    K.box((0, (L + y0) / 2 + .10, h1 - .015), (.05, L - y0 - .26, .04), "steel", 0)         # top rail
    for s in (-1, 1):                                           # cooling slots and side plates
        K.box((s * .075, y0 + .16, .03), (.02, .24, .035), "black", 0)
        K.box((s * .078, y0 + .36, .10), (.03, .16, .11), "gun", 0)
        for k in range(3):
            K.box((s * .075, y0 + .05 + k * .055, .125), (.014, .026, .07), "black", 0)
    K.box((side * .105, y0 + .20, .0), (.06, .09, .13), "steel", .012)                     # feed / grip block
    K.box((side * .105, y0 + .20, -.085), (.035, .06, .08), "gun", 0)
    K.box((0, y0 + .005, .125), (.075, .05, .075), "black", 0)
    with K.at(aim((0, y0 - .005, .125), (0, 0, .125))):
        K.revolve([(.021, 0), (.017, .02), (.006, .024)], "redlens", 7)
    with K.at(aim((0, y0 + .04, 0), (0, 0, 0))):                 # barrel: jacket, collar, bell, bore
        M = y0 + .04
        K.revolve([(.058, 0, "tan"), (.058, M - .16, "tan"), (.050, M - .15, "steel"), (.076, M - .135, "steel"), (.076, M - .09, "steel"), (.070, M - .08, "tan"), (.070, M - .04, "tan"), (.078, M - .03, "steel"), (.072, M, "steel"),
                   (.040, M, "steel"), (.036, M - .09, "black")], "steel", 12)


def exhaust(K, x, y, z0, z1, r, top, lean=(0, .05)):
    """Upright silencer can with bands and a cut-off pipe on top."""
    with K.at(T(x, y, 0)):
        m = (z0 + z1) / 2
        K.revolve([(r * .82, z0), (r, z0 + .05), (r, z0 + .10), (r * .92, z0 + .12), (r * .92, m - .03), (r * .99, m - .01), (r * .99, m + .04), (r * .92, m + .06), (r * .92, z1 - .14),
                   (r * 1.06, z1 - .11), (r * 1.06, z1 - .02), (r * .9, z1, "green"), (r * .58, z1 + .005, "green"), (r * .55, z1 + .08, "green")], "tan", 12)
        a = r * .35
        p = [(0, 0, z1 + .05), (0, 0, z1 + (top - z1) * .55), (lean[0], lean[1], top)]
        K.tube(p, [a, a, a * 1.1], "soot", 9, 4)
        d = (Vector(p[2]) - Vector(p[1])).normalized()
        with K.at(aim(Vector(p[2]) - d * .01, Vector(p[2]) + d)):
            K.revolve([(a * 1.18, -.03), (a * 1.18, .02), (a * .8, .022), (a * .7, .012, "black")], "soot", 10)


def bedroll(K, a, b, r, mat="canvas", strap="soot"):
    a, b = Vector(a), Vector(b)
    K.cyl(a, b, r, mat, n=9, bevel=r * .3)
    for t in (.25, .75):
        c, d = a.lerp(b, t), (b - a).normalized() * .018
        K.cyl(c - d, c + d, r * 1.07, strap, n=9, bevel=0)
