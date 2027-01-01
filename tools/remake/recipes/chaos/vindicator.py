"""Chaos Vindicator: Rhino hull, siege cannon in an eight-sided housing with gold flames, siege shield on two arms, closed hatch.
Same place, size and bones as the old model. The old one is not symmetric and neither is this: gold stack caps, grated door,
gold skirt edge and the yellow star are on the +x side only."""
from common_chaos_vehicles import *
import common_chaos_vehicles as V

# two more lines for the colour table of the shared file, in the same form
COLOURS.update({
    "blade": ("army", (98, 94, 81), (60, 57, 46), (206, 201, 190), .48, .22, "worn", .52, 0),
    "gilt":  ("army", (198, 157, 88), (128, 94, 50), (250, 226, 168), .38, .32, "tarnish", 0, 0),
    "paint": ("army", (196, 36, 56), (132, 26, 36), (226, 110, 104), .50, .00, "tarnish", 0, 0),
})

K = Kit("chaos", "vindicator")
materials(K)
count = watch(K, globals())


def tally_all(K, count, names):
    """Triangles of this file's own functions too."""
    def wrap(name, f):
        def g(*a, **k):
            n0 = len(K.bm.faces)
            out = f(*a, **k)
            K.bm.faces.ensure_lookup_table()
            c = count.setdefault("*" + name, [0, 0]); c[0] += 1
            c[1] += sum(len(K.bm.faces[i].verts) - 2 for i in range(n0, len(K.bm.faces)))
            return out
        return g
    for q in names:
        globals()[q] = wrap(q, globals()[q])


def stain(name, colour, c, r, size, lo, hi, share):
    """A spill on one material: noise streaks inside an ellipsoid (centre c, radii r), laid over whatever colour the material has."""
    m = K.mats[K.mat_index[name]]
    n, l = m.node_tree.nodes, m.node_tree.links
    sock = n["Principled BSDF"].inputs["Base Color"]
    col = sock.links[0].from_socket
    co, mp, ln, fall, st, t, ns, mu, x = (n.new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "VectorMath", "MapRange", "Mapping", "TexNoise", "MapRange", "Math", "Mix"))
    mp.vector_type = "TEXTURE"
    mp.inputs["Location"].default_value, mp.inputs["Scale"].default_value = c, r
    ln.operation, mu.operation, x.data_type = "LENGTH", "MULTIPLY", "RGBA"
    l.new(co.outputs["Object"], mp.inputs["Vector"]); l.new(mp.outputs[0], ln.inputs[0]); l.new(ln.outputs["Value"], fall.inputs[0])
    for i, v in enumerate((.25, 1.0, 1.0, 0.0)):
        fall.inputs[i + 1].default_value = v
    st.inputs["Scale"].default_value = (1, .5, .30)
    l.new(co.outputs["Object"], st.inputs["Vector"]); l.new(st.outputs[0], t.inputs["Vector"])
    t.inputs["Scale"].default_value, t.inputs["Detail"].default_value, t.inputs["Roughness"].default_value = size, 8, .65
    l.new(t.outputs[0], ns.inputs[0])
    for i, v in enumerate((lo, hi, 0, share)):
        ns.inputs[i + 1].default_value = v
    l.new(fall.outputs[0], mu.inputs[0]); l.new(ns.outputs[0], mu.inputs[1]); l.new(mu.outputs[0], x.inputs[0])
    l.new(col, x.inputs[6]); x.inputs[7].default_value = srgb(colour)
    l.new(x.outputs[2], sock)


# (the soot and blood spills of the grimy version are left out: on the clean miniature coat they read as smudges)


# ---- hull: the shared parts without the predator's glacis and doors -------------------------------------------------------
def vind_hull(K):
    slab(K, [(-1.46, 1.87), (-2.20, 1.15), (-2.20, .45), (-1.95, .30), (1.98, .30), (2.12, .62), (2.22, 1.31), (2.31, 1.74), (2.31, 1.87)], -.97, .97, "armour", .018)
    K.box((0, .02, .305), (1.93, 3.88, .05), "belly", .02)
    for y, h in ((-1.15, 1.1), (.15, 1.3), (1.38, .95)):
        K.box((0, y, .275), (1.45, h, .025), "belly", 0)
        bolts(K, [(a, y + b * (h / 2 - .08), .262) for a in (-.64, .64) for b in (-1, 1)], .030, "trim", (0, 0, -1))
    for s in (-1, 1):
        with side(K, s):
            V.flank(K, False)
            with K.at(T(-.05, 0, 0)):
                side_door(K, grated=s > 0)
            lamp_eye(K)
    bumper(K)
    rear_ramp(K)
    visor(K)


def visor(K):
    """Left half of the glacis: one deep vision slit, a plate with a notched upper edge below it."""
    M, _a, _b, _L = quad((-.85, -2.20, 1.15), (.85, -2.20, 1.15), (-.85, -1.46, 1.87), (.85, -1.46, 1.87))
    with K.at(M):
        framed(K, rect(.84, .47, -.435, .735), rect(.64, .27, -.435, .745), .115, .060, "worn", "armour", .024)
        with K.at(T(-.435, .745, .058)):                        # gold window in the sunk field, dark glass as on the predator, two bars
            framed(K, rect(.60, .235), rect(.515, .150), .046, .008, "trim", "glass", .010, under=.01)
            for x in (-.086, .086):
                K.box((x, 0, .018), (.022, .156, .030), "metal", 0)
            bolts(K, [(x, y, .046) for x in (-.279, .279) for y in (-.096, .096)], .012, "emblem")
        K.prism([(-.90, .05), (-.04, .05), (-.04, .44), (-.20, .44), (-.26, .38), (-.66, .38), (-.72, .44), (-.90, .44)], -.02, .035, "armour", .012)
        bolts(K, [(x, y, .035) for x, y in ((-.84, .11), (-.10, .11), (-.84, .38), (-.10, .38))], .020)


def lamp_eye(K, x=1.20, y=-1.655, z=1.740):
    """Gold ring and red lens in front of the shared lamp, 5 cm inside the mouth of its housing."""
    with K.at(T(x, y, z), rx(90)):
        K.revolve([(.113, .060), (.113, .122), (.101, .134), (.084, .134), (.078, .112, "dark"), (.010, .112, "dark")], "trim", 14)
        K.ball((0, 0, .108), (.076, .076, .042), "redeye", 12, 4, half=True)


def lattice(K, w, h, pitch, bar, mat, z=0.0, ang=45):
    """Crossed bars clipped to a w x h field, local xy plane."""
    for s in (-1, 1):
        d = Vector((cos(radians(ang)), s * sin(radians(ang))))
        n = Vector((-d.y, d.x))
        m = int((w * abs(n.x) + h * abs(n.y)) / 2 / pitch)
        for i in range(-m, m + 1):
            o = n * (i * pitch)
            t0, t1 = -9.0, 9.0
            for a, lim in ((0, w / 2), (1, h / 2)):
                p, q = sorted(((-lim - o[a]) / d[a], (lim - o[a]) / d[a]))
                t0, t1 = max(t0, p), min(t1, q)
            if t1 - t0 > bar * 2:
                c = o + d * (t0 + t1) / 2
                h2, q, e = (t1 - t0) / 2, bar * .62, z + s * bar * .25      # three-sided bar, edge up
                with K.at(T(c.x, c.y, e), rz(degrees(atan2(d.y, d.x)))):
                    K.emit([(-h2, -q, 0), (-h2, q, 0), (-h2, 0, bar * .5), (h2, -q, 0), (h2, q, 0), (h2, 0, bar * .5)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], mat, False)


def side_door(K, grated):
    """Sunk door between the stacks: header, frame with cut corners, three hinge lugs, two handles; +x has two gratings."""
    slab(K, [(-.63, .45), (.57, .45), (.57, 1.87), (-.63, 1.87)], 1.43, 1.528, "panel", 0)
    slab(K, [(-.625, 1.64), (.565, 1.64), (.565, 1.865), (-.625, 1.865)], 1.44, 1.625, "armour", .010)
    a, b = [(-.53, .58), (.47, .58), (.55, .68), (.55, 1.52), (.45, 1.62), (-.51, 1.62), (-.61, 1.52), (-.61, .68)], None
    with K.at(SIDE, T(0, 0, 1.532)):
        framed(K, a, inset(a if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(a, a[1:] + a[:1])) > 0 else a[::-1], .055), .050, .012, "metal", "panel", .012)
        if grated:
            for x in (-.245, .095):
                K.box((x, 1.07, .010), (.29, .90, .016), "dark", 0)
                with K.at(T(x, 1.07, .030)):
                    lattice(K, .26, .87, .078, .017, "track")
                for q in (-.145, .145):
                    K.box((x + q, 1.07, .030), (.026, .92, .050), "metal", 0)
        else:
            K.prism([(-.47, .70), (.33, .70), (.41, .78), (.41, 1.50), (-.47, 1.50)], .0, .034, "armour", .010)
            for i in range(3):                                  # step with slots in the lower corner
                K.box((-.42, .735 + i * .055, .042), (.20, .026, .03), "metal", 0)
        for x in (-.47, .415):                                  # handle plates
            K.box((x, 1.41, .040), (.105, .255, .040), "trim", 0)
            K.box((x + .012, 1.45, .064), (.03, .10, .022), "dark", 0)
    for y in (-.35, 0, .33):
        K.box((1.675, y, 1.735), (.15, .135, .095), "trim", 0, taper=.80)


# ---- deck -----------------------------------------------------------------------------------------------------------------
ROOF = [(-1.21, .51), (-1.21, -.47), (-.91, -.73), (-.035, -.73), (-.035, -1.26), (.985, -1.26), (.985, -.68), (1.13, -.48), (1.13, -.05), (.985, .14), (.31, .14), (.31, .04),
        (.20, .04), (.20, .42), (.01, .59), (-.56, .59), (-.56, .73), (-1.08, .73)]


def roof(K):
    K.prism([(-.955, -1.46), (.955, -1.46), (.955, -.60), (-.955, -.60)], 1.85, 1.900, "panel", .012)
    lay = lambda d, z: [(p[0], p[1], z) for p in inset(ROOF, d)]
    K.loft([lay(0, 1.84), lay(0, 1.938), lay(.016, 1.962), lay(.034, 1.962), lay(.042, 1.954)], ["armour", "trim", "trim", "armour"], caps=(False, False))
    K.loft([lay(.042, 1.93), lay(.042, 1.9545)], "armour")
    bolts(K, [(x, y, 1.958) for x, y in ((-1.11, .50), (-1.02, .63), (-.65, .63), (-.03, .48), (.11, .35), (.40, .045), (.93, .045), (1.05, -.09), (1.05, -.45), (.90, -.62), (.06, -.66),
                                         (-.86, -.64), (-1.11, -.40), (.06, -1.14), (.89, -1.14))], .026, "trim")
    roof_ornament(K)
    for y in (-.19, .13):                                       # low lugs on the edges
        K.box((-1.205, y, 1.915), (.055, .17, .060), "metal", 0)
        K.box((1.125, y - .30, 1.915), (.055, .17, .060), "metal", 0)
    K.box((-.57, -.655, 1.972), (.34, .055, .030), "metal", 0)
    # engine cover with the three gratings in gold frames
    K.prism(rect(1.40, 1.84, .01, 1.00), 1.85, 1.908, "panel", .016)
    for x in (-.755, .775):
        K.box((x, 1.14, 1.880), (.045, 1.90, .040), "metal", 0)
    x0, x1, y0, y1, g = -.585, .625, .715, 1.885, .038
    for x in (x0, x0 + .4033, x0 + .8067, x1):
        K.box((x, (y0 + y1) / 2, 1.925), (g, y1 - y0 + g, .050), "gilt", 0)
    for y in (y0, y1):
        K.box(((x0 + x1) / 2, y, 1.922), (x1 - x0 - g, g, .046), "gilt", 0)
    for i in range(3):
        cx = x0 + .4033 * (i + .5)
        K.box((cx, 1.30, 1.911), (.36, .76, .012), "dark", 0)
        with K.at(T(cx, 1.30, 1.926)):
            lattice(K, .365, .715, .076, .022, "barrel")
        for y in (.825, 1.775):
            K.box((cx, y, 1.918), (.362, .180, .032), "armour", 0)
            K.box((cx, y, 1.938), (.165, .100, .014), "dark", 0)
            K.box((cx, y, 1.948), (.115, .030, .022), "trim", 0)
    # rear deck
    K.box((-.52, 2.10, 1.880), (.42, .32, .030), "dark", 0)
    for x in (-.61, -.43):
        for y in (2.03, 2.17):
            with K.at(T(x, y, 1.885)):
                K.revolve([(.078, 0), (.076, .050), (.048, .090), (.006, .165)], "optic", 7)
    K.box((.44, 2.10, 1.880), (.44, .32, .030), "dark", 0)
    with K.at(T(.54, 2.10, 1.89)):
        K.revolve([(.145, 0), (.145, .050), (.120, .062), (.104, .030), (.104, .02, "dark"), (.01, .02, "dark")], "trim", 14)
        for i in range(4):
            K.box((0, (i - 1.5) * .048, .032), (.19 - .03 * abs(i - 1.5), .020, .012), "metal", 0)
    K.box((.315, 2.09, 1.950), (.115, .15, .15), "optic", .014)
    K.box((.315, 2.09, 2.028), (.060, .090, .012), "dark", 0)
    # toothed gold edge of the deck, both sides
    for s in (-1, 1):
        with side(K, s):
            P = [(1.587, -1.26), (1.587, 1.33), (1.478, 1.33), (1.478, 1.20)]
            for y in (.52, .285, .05, -.185, -.42):
                P += [(1.520, y + .075), (1.440, y), (1.520, y - .075)]
            P = P[:4] + [(1.520, 1.15)] + P[4:] + [(1.520, -1.10), (1.478, -1.15), (1.478, -1.26)]
            K.prism(P, 1.870, 1.913, "gilt", 0)


def roof_ornament(K):
    """Second plate on the bare right half of the roof: star medallion, vent strip in front of it."""
    K.prism([(.14, -.925), (.84, -.925), (.84, -.675), (.975, -.475), (.975, -.13), (.895, -.025), (.14, -.025)], 1.945, 1.972, "armour", .010)
    bolts(K, [(x, y, 1.971) for x, y in ((.195, -.870), (.785, -.870), (.195, -.080), (.875, -.085))], .017, "emblem")
    with K.at(T(.525, -.475, 1.968)):
        disc_star(K, .315)
    K.prism(rect(.70, .165, .49, -1.030), 1.945, 1.972, "armour", .010)
    for x in (.31, .49, .67):
        with K.at(T(x, -1.030, 1.970)):
            framed(K, rect(.155, .100), rect(.115, .060), .018, .002, "trim", "dark", .006, under=.01)
            for y in (-.015, .015):
                K.box((0, y, .008), (.112, .012, .012), "metal", 0)


def hoods(K):
    """Two bolted rain hoods: a plain one over the slit, a higher one with a notched rear edge over the gun housing."""
    slab(K, [(-1.28, 1.885), (-1.28, 1.975), (-1.485, 1.975), (-1.655, 1.835), (-1.630, 1.765), (-1.46, 1.885)], -.965, -.065, "armour", .016)
    bolts(K, [(x, y, 1.975) for x in (-.91, -.12) for y in (-1.34, -1.45)], .022)
    n = Vector((0, -.636, .772))
    bolts(K, [(x, -1.60, 1.882) for x in (-.91, -.515, -.12)], .022, "trim", n)
    K.prism([(-.06, -1.23), (.16, -1.23), (.26, -1.34), (.64, -1.34), (.74, -1.23), (1.0, -1.23), (1.0, -1.555), (-.06, -1.555)][::-1], 1.94, 2.050, "armour", .016)
    slab(K, [(-1.48, 1.95), (-1.48, 2.044), (-1.552, 2.044), (-1.722, 1.850), (-1.690, 1.775), (-1.53, 1.95)], -.055, .995, "armour", .014)
    for x in (-.061, 1.001):                                    # cheeks close the gap to the housing
        slab(K, [(-1.30, 1.86), (-1.30, 2.00), (-1.53, 2.00), (-1.67, 1.83), (-1.62, 1.72)], x - .02, x + .02, "metal", 0)
    bolts(K, [(x, -1.29, 2.050) for x in (.02, .92)] + [(.45, -1.40, 2.050)], .022)
    n = Vector((0, -.752, .659))
    bolts(K, [(x, -1.665, 1.915) for x in (.02, .32, .62, .92)], .022, "trim", n)


def hatch(K):
    """Cupola ring with closed lid and the two aerials: turns on the hatch bone."""
    with K.at(T(-.562, -.04, 0)):
        K.revolve([(.50, 1.94), (.50, 1.985), (.475, 2.035), (.425, 2.095), (.395, 2.100), (.385, 2.070), (.30, 2.070)], "worn", 8)
        for M in radial(8, 22.5):
            with K.at(M):
                K.box((.462, 0, 1.985), (.030, .20, .045), "panel", 0)
        with K.at(T(0, 0, 2.105)):
            hatch_lid(K, .382)
    K.box((-.835, .375, 2.03), (.19, .13, .16), "metal", 0, rot=rz(28), taper=.82)
    for x, y, z in ((-.79, .385, 2.388), (-.865, .355, 2.345)):
        K.cyl((x, y, 2.10), (x, y, 2.20), .024, "metal", n=6, bevel=0)
        K.cyl((x, y, 2.19), (x, y, z), .015, "barrel", n=6, bevel=.003)


def plus_side(K):
    """Gold and the yellow star of the +x side; rear star and the gold rims at the rear guards."""
    with K.at(T(-.05, 0, 0)):
        for y in (-1.06, 1.085):                                # caps over the stacks with a dripping edge
            q, x0, x1 = .248, 1.55, 1.784
            P = [(x0, y - q), (x1 - .09, y - q), (x1, y - q + .10), (x1, y + q - .10), (x1 - .09, y + q), (x0, y + q)]
            K.prism(P, 1.835, 1.912, "gilt", .012)
            slab(K, [(y - .145, 1.845), (y + .145, 1.845), (y + .11, 1.765), (y + .075, 1.83), (y, 1.735), (y - .07, 1.83), (y - .11, 1.77)], 1.765, 1.783, "gilt", 0)
        slab(K, [(-2.00, .298), (1.88, .298), (1.97, .37), (1.97, .415), (1.90, .345), (-2.00, .345)], 1.64, 1.682, "gilt", 0)
        for y in (-1.60, -.95, -.30, .25, .90, 1.60):
            slab(K, [(y - .05, .340), (y + .05, .340), (y, .410)], 1.65, 1.680, "gilt", 0)
        rim = [(1.97, .37), (2.06, .355), (2.31, .60), (2.31, 1.155), (2.165, 1.318), (2.125, 1.285), (2.262, 1.135), (2.262, .62), (2.04, .405), (1.97, .42)]
        slab(K, rim, 1.64, 1.668, "gilt", 0)
    with K.at(SIDE, T(-1.76, .90, 1.535)):
        daemon_star(K, .215)
    for s in (-1, 1):
        with side(K, s):
            slab(K, [(2.268, 1.246), (2.318, 1.192), (2.352, 1.145), (2.352, 1.035), (2.318, 1.035), (2.318, 1.13), (2.250, 1.215)], .972, 1.584, "gilt", 0)
    M, _a, _b, L = quad((.90, 2.12, .62), (-.90, 2.12, .62), (.90, 2.235, 1.42), (-.90, 2.235, 1.42))
    with K.at(M, T(0, .525, .040)):
        for k in range(8):
            K.prism(dart(0, 0, .285, .135, 45 * k, .32, .66, .05, .07), -.01, .030 + k * .0006, "gilt", 0)
        with K.at(T(0, 0, .010)):
            relief_skull(K, .270)


def relief_skull(K, s, mat="gilt"):
    """Flat skull in the local xy plane, brow towards +y, +z out, about s high."""
    with K.at(scale(s)):
        K.ball((0, .12, .0), (.37, .37, .27), mat, 10, 3, half=True)
        K.box((0, -.13, .08), (.50, .24, .26), mat, 0)
        K.box((0, -.33, .06), (.32, .22, .22), mat, 0)
        for x in (-1, 1):
            with K.at(T(x * .155, .0, 0)):
                K.prism(ngon(5, .118, 90), .10, .262, "dark", 0)
        K.prism([(-.055, -.19), (.055, -.19), (0, -.07)], .12, .235, "dark", 0)
        for x in (-.08, 0, .08):
            K.box((x, -.36, .165), (.022, .14, .03), "dark", 0)


# ---- gun ------------------------------------------------------------------------------------------------------------------
MUZ = Vector((.4675, -3.04, 1.491))
P0 = MUZ - Vector((0, -.988, .154)).normalized() * 1.4575
AX = aim(P0, MUZ)                                               # local z = along the gun, y up; z 1.4575 is the muzzle
OCT = [(.19, -.47), (.415, -.05), (.415, .18), (.185, .575), (-.185, .575), (-.415, .18), (-.415, -.05), (-.19, -.47)]


def tongue(K, x, L, w, lean, h):
    """One flame: swells in the lower third, sways over and back and ends in a hooked point; local xy plane from y = 0 up."""
    A, B = [], []
    c = lambda t: x + lean * (sin(t * 5.2) * (.45 + .75 * t))
    for i in range(6):
        t = i / 6
        q = w * .5 * ((1 - t) ** .62) * (1 + .50 * sin(t * 5.4 + .3))
        A.append((c(t) + q, L * t)); B.append((c(t) - q, L * t))
    K.prism(A + [(c(1.0), L)] + B[::-1], -.02, h, "gilt", 0)


def housing(K):
    """Eight-sided gun housing: plain sides, gold mouth, flames licking back over the five upper faces."""
    lay = lambda d, z: [(p.x, p.y, z) for p in rounded(inset(OCT, d), .035, 1)]
    with K.at(AX):
        K.loft([lay(.012, -.10), lay(.012, .955)], "armour", caps=(True, False))
        K.loft([lay(.012, .94), lay(-.016, .945), lay(-.022, .965), lay(-.022, 1.015), lay(-.004, 1.035), lay(.060, 1.035), lay(.078, 1.018), lay(.082, .90), lay(.095, .899), lay(.095, .48)],
               ["gilt"] * 7 + ["dark", "dark"], caps=(False, True))
        sets = {(3, 4): ((-.125, .46, .088, .045), (-.045, .76, .092, -.055), (.045, .52, .084, .05), (.125, .80, .090, -.050)),
                (2, 3): ((-.180, .76, .095, .050), (-.065, .48, .100, -.05), (.060, .72, .100, .06), (.175, .46, .090, -.04)),
                (4, 5): ((-.175, .48, .090, .040), (-.060, .74, .100, -.06), (.065, .48, .100, .05), (.180, .78, .095, -.05)),
                (1, 2): ((-.060, .54, .088, .040), (.055, .38, .084, -.03)), (5, 6): ((-.055, .38, .084, .030), (.060, .56, .088, -.04)),
                (0, 1): ((-.135, .28, .11, .03), (.015, .40, .11, -.04), (.150, .32, .10, .03)), (6, 7): ((-.150, .32, .10, .03), (-.015, .42, .11, -.04), (.135, .28, .11, .03))}
        for (i, j), rows in sets.items():
            a, b = Vector(OCT[i]), Vector(OCT[j])
            X = (a - b).normalized(); N = Vector((-X.y, X.x))
            N = N if N.dot((a + b) / 2) > 0 else -N
            o = (a + b) / 2 - N * .012
            M = Matrix((Vector((X.x, X.y, 0)), Vector((0, 0, -1)), Vector((N.x, N.y, 0)))).transposed().to_4x4()
            with K.at(Matrix.Translation((o.x, o.y, .955)) @ M):
                w = (a - b).length - .035
                K.box((0, .030, .006), (w, .085, .032), "gilt", 0)         # root of the fire
                for k, r in enumerate(rows):
                    tongue(K, *r, .0165 + k * .0012)
        for x in (-.415, .415):
            bolts(K, [(x * .975, .06, z) for z in (.06, .30)], .020, "trim", (x, 0, 0))
    with K.at(AX, Matrix.Translation((0, .566, .865)), rx(-90)):
        K.prism(ngon(6, .135, 30), -.01, .022, "gilt", 0)
        with K.at(T(0, 0, .018)):
            relief_skull(K, .225)


def cannon(K):
    """Short siege barrel: slotted collar, stepped muzzle with a deep bore."""
    with K.at(AX):
        K.revolve([(.15, .50), (.235, .52), (.235, .93), (.262, .95), (.262, 1.165), (.235, 1.185), (.235, 1.225), (.262, 1.245), (.268, 1.415, "barrel"), (.250, 1.4575, "barrel"),
                   (.196, 1.4575, "barrel"), (.184, 1.435, "barrel"), (.180, 1.02, "dark")], "metal", 18)
        for M in radial(11, 90):
            with K.at(M):
                K.box((.272, 0, 1.055), (.052, .098, .200), "trim", 0)


# ---- siege shield ---------------------------------------------------------------------------------------------------------
FRONT = [(2.06, -2.890), (1.50, -2.925), (1.00, -2.965), (.75, -3.010), (.55, -3.090), (.40, -3.210), (.30, -3.340), (.25, -3.430), (.225, -3.485), (.04, -3.500)]


def Yf(z):
    """Front face of the blade at height z: upright above, rolling forward to the cutting edge below."""
    for (a, p), (b, q) in zip(FRONT, FRONT[1:]):
        if z >= b:
            return p + (q - p) * (a - z) / (a - b)
    return FRONT[-1][1]


def bent(K, poly, t0, t1, mat, ch=.006):
    """Plate with the outline poly = (x, z), lying on the blade's curved front from t0 to t1 in front of it; ch = chamfer."""
    P = [Vector(p) for p in poly]
    if sum(p.x * q.y - q.x * p.y for p, q in zip(P, P[1:] + P[:1])) < 0:
        P = P[::-1]
    L = [(P, t0), (P, t1 - ch), (inset(P, ch), t1)] if ch else [(P, t0), (P, t1)]
    b = bmesh.new()
    R = [[b.verts.new((p[0], t, p[1])) for p in Q] for Q, t in L]
    for A, B in zip(R, R[1:]):
        for i in range(len(P)):
            k = (i + 1) % len(P)
            b.faces.new((A[i], A[k], B[k], B[i]))
    b.faces.new(R[0][::-1]); b.faces.new(R[-1])
    lo, hi = min(p.y for p in P), max(p.y for p in P)
    for z, _y in FRONT:
        if lo + .004 < z < hi - .004:
            bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
    for v in b.verts:
        v.co.y = Yf(v.co.z) - v.co.y
    K.emit_bm(b, mat)


def strip(P, w, closed=False):
    """Outline of a band w wide along the polyline P (x, z)."""
    P, A, B = [Vector(p) for p in P], [], []
    for i, p in enumerate(P):
        a = (p - P[i - 1]).normalized() if i else (P[1] - p).normalized()
        b = (P[i + 1] - p).normalized() if i < len(P) - 1 else a
        n, m = Vector((-a.y, a.x)), Vector((-b.y, b.x))
        o = (n + m) / max(1 + n.dot(m), .3) * w / 2
        A.append(p + o); B.append(p - o)
    return A + B[::-1]


def dart(x, z, L, w, ang, stem=.34, neck=.58, barb=.12, off=0.0):
    """Outline of a barbed arrow standing at (x, z), turned by ang from upright."""
    a, c, s = w * stem / 2, cos(radians(ang)), sin(radians(ang))
    Q = [(-a, 0), (a, 0), (a, L * neck), (w / 2, L * (neck - barb)), (0, L), (-w / 2, L * (neck - barb)), (-a, L * neck)]
    return [(x + p * c - (q + off) * s, z + p * s + (q + off) * c) for p, q in Q]


def on_blade(K, pts, t, r, mat="trim"):
    """Bolts on the front, t in front of the face."""
    for x, z in pts:
        g = (Yf(z + .02) - Yf(z - .02)) / .04
        bolts(K, [(x, Yf(z) - t, z)], r, mat, Vector((0, -1, g)))


def blade_body(K):
    """The blade itself in one skin: front, back and the walls of the sight window and of the gun cut."""
    zs = [2.06, 1.90, 1.53, 1.41, 1.14, 1.00, .75, .55, .40, .30, .25, .225, .04]
    gl = lambda z: .07 if z >= 1.41 else .07 + (1.41 - z) / .27 * .12 if z > 1.14 else .19
    gr = lambda z: .91 if z >= 1.41 else .91 - (1.41 - z) / .27 * .12 if z > 1.14 else .79
    xo = lambda z: 1.700 if z > 2 else 1.745 if z > 1.8 else 1.795
    X = [[-xo(z), -.745, -.115, gl(z), gr(z), xo(z)] for z in zs]
    n, m = len(zs), 6
    V_ = [(x, Yf(z), z) for z, R in zip(zs, X) for x in R] + [(x, -2.725 - .02 * (2.06 - z), z) for z, R in zip(zs, X) for x in R]
    hole = {(r, 3) for r in range(4)} | {(1, 1)}
    cells = {(r, c) for r in range(n - 1) for c in range(m - 1)} - hole
    F, mats = [], []
    for r, c in cells:
        q = (r * m + c, (r + 1) * m + c, (r + 1) * m + c + 1, r * m + c + 1)
        F += [q, tuple(k + n * m for k in q[::-1])]; mats += ["armour", "metal"]
        for (dr, dc), (a, b) in {(-1, 0): (q[3], q[0]), (1, 0): (q[1], q[2]), (0, -1): (q[0], q[1]), (0, 1): (q[2], q[3])}.items():
            if (r + dr, c + dc) not in cells:
                F.append((b, a, a + n * m, b + n * m)); mats.append("armour")
    K.emit(V_, F, mats)


def sight_frame(K):
    o, i = (-.850, 1.395, -.035, 2.010), (-.725, 1.550, -.135, 1.880)
    w = (-.738, 1.537, -.122, 1.893)
    box = lambda r, t: [(x, Yf(z) - t, z) for x, z in ((r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3]))]
    back = lambda r, t: [(x, -2.735 + t, z) for x, z in ((r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3]))]
    L = [box(o, -.01), box(o, .030), box([o[0] + .012, o[1] + .012, o[2] - .012, o[3] - .012], .040), box(w, .040), box(i, .026), back(i, .020), back(w, .035),
         back([o[0] + .03, o[1] + .03, o[2] - .03, o[3] - .03], .035), back([o[0] + .03, o[1] + .03, o[2] - .03, o[3] - .03], -.02)]
    K.loft(L, "gilt", caps=(False, False))
    on_blade(K, [(x, z) for x in (-.792, -.62, -.43, -.24, -.080) for z in (1.468, 1.953)] + [(x, z) for x in (-.792, -.080) for z in (1.63, 1.79)], .040, .021, "gilt")


def on_face(z, t=0.0, z2=None, t2=0.0):
    """Point (y, z) and normal on the blade's front; with z2 the chord down to there."""
    a, b = (z, z2) if z2 is not None else (z + .05, z - .05)
    ya, yb = Yf(a) - (t if z2 is not None else 0), Yf(b) - t2
    return Yf(z) - t, Vector((0, -1, (ya - yb) / (a - b))).normalized()


def plaque(K, x, z, w, h, skull, leaves):
    """Gold cartouche on the blade: dark sunk field, laurel either side of a skull, a bolt in each corner."""
    y, n = on_face(z)
    with K.at(aim((x, y, z), Vector((x, y, z)) + n)):
        a, b, c, f = w / 2, h / 2, .060, .036
        oct_ = lambda a, b, c: [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)]
        framed(K, oct_(a, b, c), oct_(a - f, b - f, c * .75), .034, .006, "gilt", "panel", .009, under=.045)
        for e in (-1, 1):
            x0, x1 = skull * .62, a - f - .025
            K.sweep([(e * x0, -.030, .010), (e * (x0 + x1) / 2, .018, .010), (e * x1, -.004, .010)], [(-.010, -.01), (.010, -.01), (0, .014)], "metal")
            for i in range(leaves):
                q = (i + .25) / leaves
                for v in (-1, 1):
                    with K.at(T(e * (x0 + (x1 - x0) * q), -.030 + .048 * sin(q * pi * .75), .008), rz(v * 40 if e > 0 else 180 - v * 40)):
                        K.prism([(0, -.014), (.060, -.024), (.108, 0), (.060, .024), (0, .014)], -.01, .014, "metal", 0)
        bolts(K, [(e * (a - .018), v * (b - c - .012), .034) for e in (-1, 1) for v in (-1, 1)], .014, "emblem")
        mini_skull(K, (0, .004, .020), skull)


def shield_ornament(K):
    plaque(K, -1.130, 1.110, .84, .335, .215, 4)
    plaque(K, 1.290, 1.110, .52, .335, .165, 2)
    y, n = on_face(.965, .036, .640, .012)                      # seal hung from the lower rim of the right one
    V.seal(K, (1.405, y, .965), .33, .105, n)
    for x0, x1 in ((-1.560, -.870), (.975, 1.560)):             # gold frames on the upper plates
        a, b, c, d, w = x0 + .050, x1 - .050, 1.660, 1.968, .026
        bent(K, strip([(a, c), (b, c)], w), .01, .036, "gilt", .006)
        bent(K, strip([(a, d), (b, d)], w), .01, .036, "gilt", .006)
        for x in (a, b):
            bent(K, strip([(x, c + w / 2), (x, d - w / 2)], w), .01, .0355, "gilt", .006)
        on_blade(K, [(x, z) for x in (a + .045, b - .045) for z in (c + .045, d - .045)], .024, .015, "emblem")
    on_blade(K, [(x, .410) for x in (-.62, .62)] + [(x, .690) for x in (-1.42, 1.42)] + [(.74, .88), (-.62, 1.33)], .0, .022)


def shield(K):
    blade_body(K)
    shield_ornament(K)
    # upper edge: heavy rounded cap, lighter and worn
    for a, b in ((-1.575, -.855), (-.845, .075), (.905, 1.575)):
        K.box(((a + b) / 2, -2.808, 2.045), (b - a, .205, .050), "trim", .016)
    bent(K, [(-.028, 1.43), (.078, 1.43), (.078, 2.03), (-.028, 2.03)], -.01, .022, "trim", .010)
    bent(K, [(.902, 1.43), (.960, 1.43), (.960, 2.03), (.902, 2.03)], -.01, .022, "trim", .010)
    sight_frame(K)
    U = [(-.040, 1.400), (.082, 1.400), (.200, 1.152), (.780, 1.152), (.898, 1.400), (1.005, 1.400), (1.005, 1.33), (.810, .955), (.150, .955), (-.040, 1.33)]
    bent(K, U, -.160, .040, "gilt", .012)
    on_blade(K, [(.055, 1.32), (.165, 1.065), (.36, 1.045), (.62, 1.045), (.815, 1.065), (.935, 1.32)], .040, .023, "gilt")
    for s, x0, x1 in ((-1, -1.560, -.870), (1, .975, 1.560)):    # upper plates on their hinge roll
        bent(K, [(x0, 1.565), (x1, 1.565), (x1, 2.01), (x0, 2.01)], -.01, .024, "armour", .012)
        y = Yf(1.49) - .012
        K.cyl((x0 - .005, y, 1.49), (x1 + .005, y, 1.49), .050, "worn", n=8, bevel=0)
        for x in (x0 + .18, x1 - .18):
            K.cyl((x - .018, y, 1.49), (x + .018, y, 1.49), .059, "trim", n=8, bevel=0)
        for x in (x0 + .075, x1 - .075):
            bent(K, rect(.135, .085, x, 1.583), .01, .042, "trim", .006)
        c = (x0 + x1) / 2
        bent(K, rect(.340, .090, c, 1.372), -.01, .024, "gilt", .006)
        on_blade(K, [(c - .11, 1.372), (c + .11, 1.372)], .024, .016, "metal")
    for s in (-1, 1):
        with side(K, s):
            post = [(1.572, 2.052), (1.722, 2.052), (1.782, 1.830), (1.800, .60), (1.690, .60), (1.690, 1.215), (1.572, 1.345)]
            bent(K, post, -.03, .034, "trim", .012)
            slab(K, [(-2.69, 1.83), (-2.69, 2.065), (-2.905, 2.065), (-2.915, 1.83)], 1.60, 1.752, "trim", .014)          # head of the post
            on_blade(K, [(1.655, 1.96), (1.665, 1.73), (1.665, 1.46), (1.742, 1.18), (1.742, .94), (1.742, .71)], .034, .026)
            # outer cheek, as deep as the blade, sweeping forward with it
            P = [(-2.735, .0), (-2.715, 1.83), (-2.955, 1.83)] + [(Yf(z) - .045, z) for z in (1.50, 1.00, .75, .55, .40, .30)] + [(-3.50, .225), (-3.515, .0)]
            slab(K, P, 1.785, 1.848, "armour", .014)
            for z, y in ((1.31, -2.825), (1.07, -2.825), (.24, -2.90)):                                              # bolt roses
                K.cyl((1.84, y, z), (1.870, y, z), .046, "trim", n=8, bevel=.012)
                bolts(K, [(1.848, y + .075 * cos(a), z + .075 * sin(a)) for a in (0, pi / 2, pi, 3 * pi / 2)], .018, "trim", (1, 0, 0))
            # corner plate that flares to the cutting edge
            bent(K, [(1.800, .605), (1.165, .605), (.905, .335), (.905, .235), (1.800, .235)], -.02, .034, "worn", .012)
            on_blade(K, [(1.70, .52), (1.24, .52), (1.70, .31), (1.02, .33)], .034, .022)
    path = [(-1.715, 1.20), (-1.715, .625), (-1.170, .625), (-.900, .345), (.900, .345), (1.170, .625), (1.715, .625), (1.715, 1.20)]
    bent(K, strip([(-1.680, 1.20), (-1.680, .625)] + path[2:6] + [(1.680, .625), (1.680, 1.20)], .046), -.02, .052, "gilt", .008)
    for x, z, L, w, a in ((-1.645, .63, .255, .130, -14), (-1.165, .63, .245, .125, 0), (-.885, .345, .215, .125, -42), (-.175, .35, .185, .120, 0), (.050, .35, .245, .130, 0),
                          (.275, .35, .185, .120, 0), (.885, .345, .215, .125, 42), (1.165, .63, .245, .125, 0), (1.645, .63, .275, .130, 14)):
        bent(K, dart(x, z, L, w, a), -.01, .046, "gilt", 0)
    # the red star, struck on as raised iron
    for k, (a, L) in enumerate(((-90, .755), (0, .375), (90, .375), (180, .365), (45, .385), (-45, .385), (135, .400), (-135, .385))):
        bent(K, dart(-.245, .790, L - .03, .150, a, .42, .72, .04, .03), -.01, .026 + k * .0012, "paint", .007)
    on_blade(K, [(-.245, .79)], .032, .062, "paint")
    # cutting edge: lip with bolts, five teeth
    K.box((0, -3.478, .125), (3.56, .060, .175), "blade", .016)
    on_blade(K, [(x, .135) for x in (-1.70, -.985, -.28, .37, 1.015, 1.70)], .012, .026)
    for x in (-1.345, -.620, .050, .685, 1.350):
        R = [(-3.37, .345, .06, .43), (-3.575, .262, .025, .42), (-3.700, .100, .0, .265)]      # (y, top, bottom, width)
        sec = lambda y, a, b, w: [(x - w / 2, y, b), (x + w / 2, y, b), (x + w / 2, y, a - .045), (x + w / 2 - .045, y, a), (x - w / 2 + .045, y, a), (x - w / 2, y, a - .045)]
        P, m = [q for r in R for q in sec(*r)], 6
        K.emit(P, [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in (0, 1) for k in range(m)] + [tuple(range(m))[::-1], tuple(range(2 * m, 3 * m))], "blade", False)
        bolts(K, [(x + q, -3.475, .311) for q in (-.12, .12)], .024, "trim", (0, -.5, .85))
    # back: ribs, seen from behind and through the gap
    for z in (1.02, .42):
        K.box((0, -2.715, z), (3.44, .060, .10), "metal", 0)
    for x in (-1.38, -.90, .02, .95, 1.38):
        K.box((x, -2.712, .66 if abs(x) < 1 else .96), (.085, .075, 1.02 if abs(x) < 1 else 1.70), "metal", 0)


def push_arm(K):
    """+x arm: bracket with pivot on the hull side, beam to the blade, hydraulic strut below."""
    K.box((1.635, -1.93, 1.25), (.10, .36, .24), "metal", 0)
    K.prism([(1.655, -2.19), (1.765, -2.19), (1.765, -1.735), (1.655, -1.735)], 1.095, 1.400, "blade", .018)
    K.box((1.712, -2.215, 1.245), (.090, .12, .245), "metal", 0)
    with K.at(T(1.755, -1.895, 1.245), ry(90)):
        K.revolve([(.125, -.02), (.125, .020), (.108, .032), (.084, .032), (.072, .014)], "trim", 12)
    bolts(K, [(1.766, y, z) for y, z in ((-2.13, 1.35), (-2.13, 1.145), (-2.04, 1.145))], .018, "trim", (1, 0, 0))
    K.box((1.725, -2.45, 1.245), (.085, .42, .165), "worn", 0)
    K.box((1.768, -2.45, 1.245), (.012, .34, .060), "dark", 0)
    K.box((1.745, -2.685, 1.25), (.165, .115, .270), "blade", .014)
    a, b = Vector((1.715, -2.02, 1.10)), Vector((1.715, -2.665, .375))
    d = (b - a).normalized()
    K.cyl(a - d * .02, a + d * .60, .062, "worn", n=9, bevel=0)
    K.cyl(a + d * .54, a + d * .62, .074, "metal", n=9, bevel=0)
    K.cyl(a + d * .60, b, .038, "barrel", n=8, bevel=0)
    slab(K, [(-2.555, .455), (-2.655, .535), (-2.755, .50), (-2.755, .19), (-2.700, .19)], 1.655, 1.775, "blade", 0)


tally_all(K, count, "vind_hull side_door visor lamp_eye roof roof_ornament plaque shield_ornament hoods hatch plus_side housing cannon bent blade_body sight_frame on_blade shield push_arm lattice tongue".split())
with K.on("predator_chassis"):
    vind_hull(K)
    roof(K)
    hoods(K)
    plus_side(K)
with K.on("vindicator_hull"):
    housing(K)
    shield(K)
    for s in (-1, 1):
        with side(K, s):
            push_arm(K)
with K.on("aim_vertical_main"):                                  # trunnion block deep in the housing
    K.cyl((.20, -2.13, 1.35), (.735, -2.13, 1.35), .17, "dark", n=8, bevel=0)
with K.on("vindicator_gun"):
    cannon(K)
with K.on("aim_horizontal_hull"):
    hatch(K)
for s, tread in ((1, "left_tread"), (-1, "right_tread")):
    with side(K, s):
        with K.on(tread):
            running_gear(K)
C.show_tally(K, count)
from grime import grime                                      # owner, 2026-12-31: grime A
grime(K, 1.25, lift=1.25, rusty=.75)
K.finish(tris=(8000, 25000))
