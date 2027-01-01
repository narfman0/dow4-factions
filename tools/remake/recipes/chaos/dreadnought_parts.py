"""Shapes the Chaos dreadnought needs beyond the shared vehicle parts: trims on curved plates, 3D barbs, half drums, frames for the legs."""
from common_chaos_vehicles import *
import common_chaos_vehicles as V


def V3(*a): return Vector(a)


def bolts(K, pts, r=.022, mat="trim", normal=(0, 0, 1)):
    """Bolt heads without the hidden base: 10 triangles each."""
    for q in pts:
        with K.at(aim(q, Vector(q) + Vector(normal)), rz(45)):
            K.loft([[(c * k, s * k, z) for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1))] for k, z in ((r * 1.05, -r * .2), (r * .66, r * .65))], mat, caps=(False, True))


def sweep_n(K, P, N, w, h, mat, closed=True, under=.012):
    """Chamfered strip along a path on a curved surface: P points, N outward normals there, w half width, h height."""
    P, N, n = [Vector(p) for p in P], [Vector(q).normalized() for q in N], len(P)
    L = []
    for i, c in enumerate(P):
        a = (c - P[i - 1]).normalized() if closed or i else None
        b = (P[(i + 1) % n] - c).normalized() if closed or i < n - 1 else None
        a, b = a or b, b or a
        d = (a + b).normalized()
        k = 1 / max(sqrt((1 + a.dot(b)) / 2), .55)
        s = d.cross(N[i]).normalized()
        L.append([c + s * x * k + N[i] * y for x, y in ((-w, -under), (w, -under), (w, h * .5), (w * .5, h), (-w * .5, h), (-w, h * .5))])
    if closed:
        L.append(L[0])
    K.loft(L, mat, caps=(not closed, not closed))


def curved(K, f, us, lo, hi, thick, mat, rows=4, rim=None, rw=.022, rh=.018, back="dark"):
    """Curved armour plate with thickness. f(u, v) -> point, lo(u) / hi(u) = lower and upper edge; outward = away from f's inside.
    rim = material of a raised border round its whole edge."""
    def nrm(u, v, e=1e-3):
        a = Vector(f(u + e, v)) - Vector(f(u - e, v)); b = Vector(f(u, v + e)) - Vector(f(u, v - e))
        return a.cross(b).normalized()
    n, m = len(us), rows + 1
    at = [[(u, lo(u) + (hi(u) - lo(u)) * j / rows) for j in range(m)] for u in us]
    O = [[Vector(f(*q)) for q in c] for c in at]
    NN = [[nrm(*q) for q in c] for c in at]
    Vs = [p for c in O for p in c] + [p - q * thick for c, d in zip(O, NN) for p, q in zip(c, d)]
    F, M, k = [], [], n * m
    for i in range(n - 1):
        for j in range(rows):
            q = (i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1)
            F += [q, tuple(x + k for x in q[::-1])]; M += [mat, back]
    edge = [i * m for i in range(n)] + [(n - 1) * m + j for j in range(1, m)] + [i * m + rows for i in range(n - 2, -1, -1)] + [j for j in range(rows - 1, 0, -1)]
    for a, b in zip(edge, edge[1:] + edge[:1]):
        F.append((b, a, a + k, b + k)); M.append(mat)
    K.emit(Vs, F, M)
    if rim:
        cu = sum(us) / n
        P, N = [], []
        for e in edge:
            u, v = at[e // m][e % m]
            du, dv = rw * 1.1, rw * 1.1                         # pulled in from the edge by its own half width
            r = (Vector(f(us[-1], v)) - Vector(f(us[0], v))).length / max(abs(us[-1] - us[0]), 1e-6)
            u2 = u + (du / max(r, .1)) * (1 if u < us[0] + 1e-6 else -1 if u > us[-1] - 1e-6 else 0)
            v2 = v + (dv if abs(v - lo(u)) < 1e-6 else -dv if abs(v - hi(u)) < 1e-6 else 0)
            P.append(Vector(f(u2, v2))); N.append(nrm(u2, v2))
        sweep_n(K, P, N, rw, rh, rim)
    return nrm


def on_surface(f, u, v, up=(0, 0, 1), e=1e-3):
    """Matrix on a curved plate: z outwards, y towards up."""
    a = Vector(f(u + e, v)) - Vector(f(u - e, v)); b = Vector(f(u, v + e)) - Vector(f(u, v - e))
    p = Vector(f(u, v))
    return aim(p, p + a.cross(b), up)


def edge_trim(K, poly, z=0.0, d=.026, w=.020, h=.016, mat="trim"):
    """Raised strip just inside a flat outline in the local xy plane."""
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, list(poly[1:]) + [poly[0]]))
    K.sweep([(p[0], p[1], z) for p in inset(poly if a > 0 else poly[::-1], d)], [(-w, -.012), (w, -.012), (w, h * .5), (w * .5, h), (-w * .5, h), (-w, h * .5)], mat, closed=True)


def barb(K, p, q, w, t, mat="metal", stem=.34, neck=.52, up=(0, 0, 1), foot=None):
    """Solid four-edged arrow from p to its point q; w across, t thick, flared head."""
    p, q = Vector(p), Vector(q)
    L, s = (q - p).length, w * stem * .5
    with K.at(aim(p, q, up)):
        sq = lambda a, b, z: [(a, 0, z), (0, b, z), (-a, 0, z), (0, -b, z)]
        bx = lambda a, b, z: [(a, b, z), (-a, b, z), (-a, -b, z), (a, -b, z)]
        K.loft([bx(s, t * .32, 0), bx(s * .8, t * .28, L * (neck + .05))], foot or mat)
        K.loft([sq(s * .6, t * .2, L * (neck + .06)), sq(w * .5, t * .5, L * neck), sq(w * .30, t * .46, L * (neck + (1 - neck) * .45)), sq(.003, .003, L)], mat)


def half_drum(K, c, prof, mat, n=12, sy=1.0, a0=180.0, a1=360.0):
    """Solid bulge to the front (-y): arcs of the given (radius, z, material) closed by a flat back."""
    loops = [[(c[0] + r * cos(radians(a0 + (a1 - a0) * i / n)), c[1] + r * sy * sin(radians(a0 + (a1 - a0) * i / n)), z) for i in range(n + 1)] for r, z, *_ in prof]
    K.loft(loops, [(p[2] if len(p) > 2 and p[2] else mat) for p in prof[1:]])


def star_relief(K, r, mat="panel", h=.016, w=.30, z=0.0, hub=True):
    """Eight arrows in the local xy plane, raised."""
    for k in range(8):
        with K.at(rz(45 * k + 90), T(r * .10, 0, z + k * .0004)):
            C.arrow3(K, r * (.90 if k % 2 == 0 else .74), r * w, h=h, ridge=h * .7, neck=.64, stem=.34, mat=mat)
    if hub:
        K.revolve([(r * .17, z), (r * .13, z + h * 1.5), (r * .05, z + h * 2)], mat, 8, caps=(False))


def up_arrow(K, x, y, L, w, z=0.0, turn=90, mat="emblem", h=.014):
    with K.at(T(x, y, z), rz(turn)):
        C.arrow3(K, L, w, h=h, ridge=h * .9, neck=.50, stem=.36, mat=mat)


def slats(K, w, h, n, mat="metal", back="dark", d=.022):
    """Framed vent in the local xy plane, slats along x."""
    K.box((0, 0, .002), (w, h, .012), back, 0)
    for s in (-1, 1):
        K.box((s * (w / 2 + .008), 0, .010), (.020, h + .034, .036), mat, 0)
        K.box((0, s * (h / 2 + .008), .010), (w, .020, .036), mat, 0)
    for i in range(n):
        K.box((0, (i + .5) * h / n - h / 2, .012), (w, h / n * .48, .012), mat, 0, rot=rx(30))


def piston(K, a, b, r, cut=.5, rod="barrel", mat="metal", n=10):
    """Hydraulic ram: thick cylinder from a, bright rod on to b, eyes at both ends."""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    with K.at(aim(a, b)):
        K.revolve([(r * .7, 0), (r, r * .3), (r, L * cut - r * .5), (r * 1.18, L * cut - r * .45), (r * 1.18, L * cut), (r * .55, L * cut + .002), (r * .55, L, rod)], mat, n)


def face_bolts(K, pts, r=.016, mat="trim", z=0.0):
    bolts(K, [(x, y, z) for x, y in pts], r, mat)
