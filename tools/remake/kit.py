"""Building kit for remakes: own geometry and own baked maps, on the old model's footprint, height, facing and bones.

A recipe is a Python file run by tools/remake/build.sh:

    from kit import *
    K = Kit("tau", "bld_turret")                  # reads the old model: K.lo, K.hi, K.size, K.old_bones, K.idle
    K.mat("hull", (180, 150, 100), rough=.5)      # sRGB 0-255
    K.box((0, 0, .2), (3, 3, .4), "hull", bevel=.05)
    with K.on("aim_horizontal_main"):             # these parts follow that bone of the old skeleton
        K.tube([(0, 0, 1), (0, -2, 1)], .1, "hull")
    K.finish()

Axes are Blender's: z up, metres of the old GLB; model in the pose the old one shows in the viewer (first frame of its
idle clip). Q=fast (default) or Q=final in the environment sets picture size and quality.
"""
import bpy, bmesh, json, math, os, random, re, sys, time
import numpy as np
from contextlib import contextmanager
from math import sin, cos, pi, radians, degrees, atan2, sqrt
from mathutils import Matrix, Vector, noise

WS = os.environ.get("DOW4_WS") or os.path.expanduser("~/workspace")
FINAL = os.environ.get("Q", "fast") == "final"
STATIC = "remake_static"


def rx(d): return Matrix.Rotation(radians(d), 4, "X")
def ry(d): return Matrix.Rotation(radians(d), 4, "Y")
def rz(d): return Matrix.Rotation(radians(d), 4, "Z")
def T(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
def scale(x, y=None, z=None): return Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))
MIRROR_X, MIRROR_Y = scale(-1, 1, 1), scale(1, -1, 1)


def radial(n, start=0.0):
    """n matrices round the z axis: for M in radial(6): with K.at(M): ..."""
    return [rz(start + 360.0 * k / n) for k in range(n)]


def aim(a, b, up=(0, 0, 1)):
    """Matrix at a whose z axis points to b (y towards up)."""
    a, d = Vector(a), (Vector(b) - Vector(a)).normalized()
    u = Vector(up)
    if abs(d.dot(u)) > .99:
        u = Vector((0, 1, 0))
    x = u.cross(d).normalized()
    y = d.cross(x)
    return Matrix.Translation(a) @ Matrix((x, y, d)).transposed().to_4x4()


def spline(P, t):
    """Catmull-Rom through the points (any dimension), t 0..1."""
    n = len(P) - 1
    x = min(max(t, 0), 1) * n
    i = min(int(x), n - 1)
    u = x - i
    p = [Vector(P[min(max(k, 0), n)]) for k in (i - 1, i, i + 1, i + 2)]
    if i == 0:
        p[0] = p[1] * 2 - p[2]
    if i == n - 1:
        p[3] = p[2] * 2 - p[1]
    return .5 * (2 * p[1] + (p[2] - p[0]) * u + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * u * u
                 + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * u ** 3)


def spow(x, p): return math.copysign(abs(x) ** p, x)


def ngon(n, r, start=0.0, sx=1.0, sy=1.0):
    return [(r * sx * cos(radians(start) + 2 * pi * k / n), r * sy * sin(radians(start) + 2 * pi * k / n)) for k in range(n)]


def rect(w, d, cx=0.0, cy=0.0):
    return [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)]


def inset(poly, d):
    """Convex, counter-clockwise polygon moved in by d (d less than its shortest edge allows, or it crosses itself)."""
    n, out = len(poly), []
    for i in range(n):
        a, b, c = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        u, v = (b - a).normalized(), (c - b).normalized()
        nu, nv = Vector((-u.y, u.x)), Vector((-v.y, v.x))
        out.append(b + (nu + nv) / max(1 + nu.dot(nv), .2) * d)
    return out


def rounded(poly, r, seg=4):
    """Corners of a convex polygon rounded with radius r."""
    n, out = len(poly), []
    for i in range(n):
        a, b, c = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        u, v = (a - b).normalized(), (c - b).normalized()
        half = math.acos(max(-1, min(1, u.dot(v)))) / 2
        d = min(r / max(math.tan(half), 1e-3), (a - b).length * .45, (c - b).length * .45)
        p, q = b + u * d, b + v * d
        for k in range(seg + 1):
            t = k / seg
            out.append(p * (1 - t) ** 2 + b * 2 * t * (1 - t) + q * t * t)
    return out


def srgb(c):
    return [(x / 255 / 12.92 if x <= 10 else ((x / 255 + .055) / 1.055) ** 2.4) for x in c[:3]] + [1.0]


class Kit:
    def __init__(self, race, model, seed=1):
        self.race, self.model = race, model
        self.repo = f"{WS}/dow4-{race}"
        self.out = f"{self.repo}/out/remake/{model}"
        os.makedirs(self.out, exist_ok=True)
        self.rng = random.Random(seed)
        self.t0 = time.time()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.S = bpy.context.scene
        txt = re.sub(r"^\s*//.*$", "", open(f"{self.repo}/pack/mapping.json", encoding="utf-8").read(), flags=re.M)
        self.map = json.loads(txt)["models"][model]
        self.clips = [c for k in ("idle", "fire", "move", "melee", "die") for c in self.map.get(k, [])]
        self.aim = [b for a in self.map.get("aim", []) for b in [a["yaw"]] + list(a.get("pitch", []))]
        self._read_old()
        self.mats, self.mat_index = [], {}
        self.bm = bmesh.new()
        self.lay = self.bm.verts.layers.int.new("bone")
        self.bones = [STATIC]
        self._bone, self._m = 0, Matrix()
        self.movers = {}
        self.stages = {}

    # ---- the old model ------------------------------------------------------------------------------------------------
    def _read_old(self):
        self.old_glb = f"{self.repo}/out/surface/{self.model}.glb"
        bpy.ops.import_scene.gltf(filepath=self.old_glb)
        obs = list(bpy.context.scene.objects)
        arms = [o for o in obs if o.type == "ARMATURE"]
        self.arm = None
        if arms:
            self.arm = max(arms, key=lambda o: (sum(b in o.data.bones for b in self.aim), len(o.data.bones)))
        self.old_bones = [b.name for b in self.arm.data.bones] if self.arm else []
        self.idle = (self.map.get("idle") or [None])[0]
        act = None
        if self.arm and self.arm.animation_data is None:
            self.arm.animation_data_create()
        if self.arm:
            for t in self.arm.animation_data.nla_tracks:
                t.mute = True
            self.arm.animation_data.action = None
            if self.idle:
                act = next((a for a in bpy.data.actions if a.name.lower().startswith(self.idle.lower())), None)
            if act:
                self.arm.animation_data.action = act
                slots = [s for s in act.slots if s.name_display == self.arm.name] or list(act.slots)
                self.arm.animation_data.action_slot = slots[0]
                self.S.frame_set(int(act.frame_range[0]))
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        P = []
        for o in obs:
            if o.type == "MESH" and not o.name.startswith("Icosphere"):
                e = o.evaluated_get(dg)
                P += [e.matrix_world @ v.co for v in e.data.vertices]
        P = np.array(P)
        self.lo, self.hi = Vector(P.min(0)), Vector(P.max(0))
        self.size, self.mid = self.hi - self.lo, (self.lo + self.hi) / 2
        self.pose, self.pivot = {}, {}
        if self.arm:
            W = self.arm.matrix_world
            for pb in self.arm.pose.bones:
                self.pose[pb.name] = W @ pb.matrix @ pb.bone.matrix_local.inverted() @ W.inverted()
                self.pivot[pb.name] = (W @ pb.matrix).translation.copy()
        for o in obs:
            if o is not self.arm:
                bpy.data.objects.remove(o)
        print("OLD box", [round(x, 2) for x in self.lo], [round(x, 2) for x in self.hi], "clips", self.clips, "aim", self.aim,
              "pivots", {b: [round(x, 2) for x in self.pivot[b]] for b in self.aim if b in self.pivot})

    # ---- where parts go -----------------------------------------------------------------------------------------------
    @contextmanager
    def at(self, *ms):
        """Parts inside are placed by these matrices (nesting multiplies)."""
        old = self._m
        for m in ms:
            self._m = self._m @ m
        yield
        self._m = old

    @contextmanager
    def on(self, bone):
        """Parts inside follow this bone: one of the old skeleton, or a mover made with spin()/bob()."""
        if bone not in self.old_bones and bone not in self.movers:
            raise KeyError(f"no bone '{bone}'; the old skeleton has {self.old_bones}")
        if bone not in self.bones:
            self.bones.append(bone)
        old, self._bone = self._bone, self.bones.index(bone)
        yield
        self._bone = old

    def mover(self, name, pivot, axis=(0, 0, 1), turns=0, bob=0.0, sway=0.0, seconds=8.0):
        """An own moving part for the idle clip: whole turns per loop, up-down travel in metres, sway in degrees.
        All movers of one building loop together over the longest `seconds`. Own motion replaces the old skeleton, so
        not for buildings with aim or fire clips."""
        if self.aim:
            raise ValueError("this building aims: use on(<old bone>)")
        self.movers[name] = dict(pivot=Vector(pivot), axis=Vector(axis).normalized(), turns=turns, bob=bob, sway=sway, seconds=seconds)
        return name

    def door(self, name, pivot=(0, 0, 0), move=(0, 0, 0), turn=0.0, axis=(0, 0, 1), at=(0.0, 1.0), seconds=.9):
        """A leaf, hatch or ramp of a building that lets its units out: `with K.on(name):` builds it SHUT. The clip "door" takes all of them
        from shut to open (shifted by `move`, turned by `turn` degrees about `axis` through `pivot`), each in its share `at` of the clip; the plugin
        plays it forwards and backwards (plugin/Doors.cs, mapping.json "stages": {"door": "door"}). Everything in the current frame."""
        R = self._m.to_3x3()
        self.movers[name] = dict(pivot=self._m @ Vector(pivot), axis=(R @ Vector(axis)).normalized(), turns=0, bob=0.0, sway=0.0, seconds=seconds,
                                 door=dict(move=R @ Vector(move), turn=turn, at=at))
        return name

    def part(self, name, pivot=(0, 0, 0)):
        """A piece of a building that only stage clips move (`key`): `with K.on(name):` builds it where it stands in the finished, idle building."""
        self.movers[name] = dict(pivot=self._m @ Vector(pivot), axis=Vector((0, 0, 1)), turns=0, bob=0.0, sway=0.0, seconds=0.0)
        return name

    def key(self, clip, name, *keys, ease=True):
        """Movement of a part, mover or door leaf in a clip of its own, which mapping.json names under "stages" (plugin/Stages.cs, Work.cs): "build" (shown by how far the
        construction is), "make" (by the progress of what is made), "work" and "study" (loops). keys = (second, {"move": (x, y, z), "turn": degrees, "axis": (x, y, z), "size": n or
        (x, y, z)}), all in the current frame and measured from where the part was built; what is left out is as built. Hold before the first and after the last key.
        ease=False: straight lines in between."""
        R = self._m.to_3x3()
        out = []
        for s, k in keys:
            size = k.get("size", 1)
            out.append((s, R @ Vector(k.get("move", (0, 0, 0))), k.get("turn", 0.0), (R @ Vector(k.get("axis", (0, 0, 1)))).normalized(),
                        Vector((size,) * 3) if isinstance(size, (int, float)) else Vector(size)))
        self.stages.setdefault(clip, {})[name] = (out, ease)

    # ---- raw faces ----------------------------------------------------------------------------------------------------
    def emit(self, verts, faces, mat, smooth=True):
        """verts in local space; mat = one name or one per face."""
        vs = []
        for p in verts:
            v = self.bm.verts.new(self._m @ Vector(p))
            v[self.lay] = self._bone
            vs.append(v)
        for i, f in enumerate(faces):
            try:
                g = self.bm.faces.new([vs[k] for k in f])
            except ValueError:
                continue
            g.material_index = self.mi(mat if isinstance(mat, str) else mat[i])
            g.smooth = smooth

    def emit_bm(self, b, mat):
        b.verts.index_update()
        self.emit([v.co.copy() for v in b.verts], [[v.index for v in f.verts] for f in b.faces], mat)
        b.free()

    def mi(self, name):
        if name not in self.mat_index:
            raise KeyError(f"no material '{name}': K.mat() it first; have {list(self.mat_index)}")
        return self.mat_index[name]

    def loft(self, loops, mat, caps=(True, True), closed=True):
        """Skin between loops of equally many 3D points. mat = a name, or one per band."""
        n, V, F, M = len(loops[0]), [p for L in loops for p in L], [], []
        for i in range(len(loops) - 1):
            for k in range(n if closed else n - 1):
                j = (k + 1) % n
                F.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
                M.append(mat if isinstance(mat, str) else mat[i])
        if caps[0] and closed:
            F.append(tuple(range(n))[::-1]); M.append(mat if isinstance(mat, str) else mat[0])
        if caps[1] and closed:
            F.append(tuple(range((len(loops) - 1) * n, len(loops) * n))); M.append(mat if isinstance(mat, str) else mat[-1])
        self.emit(V, F, M)

    # ---- hard shapes --------------------------------------------------------------------------------------------------
    def box(self, c, size, mat, bevel=.03, rot=None, seg=1, taper=1.0):
        """Block centred on c with chamfered edges; taper = share of the width and depth left at the top."""
        b = bmesh.new()
        bmesh.ops.create_cube(b, size=1)
        for v in b.verts:
            k = taper if v.co.z > 0 else 1
            v.co = Vector((v.co.x * size[0] * k, v.co.y * size[1] * k, v.co.z * size[2]))
        self._bevel(b, bevel, seg, min(size) * .45)
        m = Matrix.Translation(c) @ (rot or Matrix())
        for v in b.verts:
            v.co = m @ v.co
        self.emit_bm(b, mat)

    @staticmethod
    def _bevel(b, w, seg, most):
        w = min(w, most)
        if w > 1e-4:
            es = [e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > radians(25)]
            bmesh.ops.bevel(b, geom=es, offset=w, offset_type="OFFSET", segments=seg, profile=.5, affect="EDGES", clamp_overlap=True)

    def prism(self, poly, z0, z1, mat, bevel=.03, seg=1, top=1.0):
        """Any simple 2D outline (concave too), pulled from z0 to z1. Turn it with at(rx(90)) for upright plates."""
        b = bmesh.new()
        if sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(poly, list(poly[1:]) + [poly[0]])) < 0:
            poly = list(poly)[::-1]
        cx, cy = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
        lo = [b.verts.new((p[0], p[1], z0)) for p in poly]
        hi = [b.verts.new((cx + (p[0] - cx) * top, cy + (p[1] - cy) * top, z1)) for p in poly]
        b.faces.new(lo[::-1]); b.faces.new(hi)
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            b.faces.new((lo[i], lo[j], hi[j], hi[i]))
        short = min((Vector(poly[i][:2]) - Vector(poly[i - 1][:2])).length for i in range(len(poly)))
        self._bevel(b, bevel, seg, min(short, abs(z1 - z0)) * .45)
        self.emit_bm(b, mat)

    def plate(self, poly, steps, r=.1, seg=4, cap=True):
        """Convex outline stepped inwards: steps = [(inset, z, material of the band leading here), ...]. The way to make
        floors and decks with rims, grooves and raised fields in one piece."""
        loops = [[(p.x, p.y, z) for p in rounded(inset(poly, d), max(r - d * .3, .02), seg)] for d, z, _m in steps]
        self.loft(loops, [m for _d, _z, m in steps[1:]], caps=(False, cap))

    def revolve(self, prof, mat=None, n=32, sx=1.0, sy=1.0, arc=360.0, start=0.0, caps=True):
        """Lathe round z: prof = [(radius, z, material of the band leading here or None), ...]. n=6/8 gives hexagons.
        caps=False for a ring (a profile that returns to its first point), or two discs close its hole."""
        full = arc >= 359.9
        k = n if full else n + 1
        loops = [[(r * sx * cos(radians(start + arc * i / n)), r * sy * sin(radians(start + arc * i / n)), z) for i in range(k)] for r, z, *_ in prof]
        ms = [(p[2] if len(p) > 2 and p[2] else mat) for p in prof[1:]]
        self.loft(loops, ms, caps=(caps and prof[0][0] > 1e-3, caps and prof[-1][0] > 1e-3), closed=full)

    def cyl(self, a, b, r, mat, r2=None, n=20, bevel=.02):
        """Cylinder or cone from a to b with chamfered ends."""
        h = (Vector(b) - Vector(a)).length
        r2 = r if r2 is None else r2
        e = min(bevel, h * .3, max(r, .001) * .5)
        with self.at(aim(a, b)):
            self.revolve([(max(r - e, .002), 0), (r, e), (r2, h - e), (max(r2 - e, .002), h)], mat, n)

    def tube(self, pts, r, mat, n=10, steps=None, flat=1.0, cap=True):
        """Pipe, cable, horn or tentacle along a smooth curve. r = number, or one radius per point (0.01 = a tip).
        flat = width of the section against its height."""
        rs = [(x, 0) for x in (r if isinstance(r, (list, tuple)) else [r] * len(pts))]
        steps = steps or max(2, (len(pts) - 1) * 6 if len(pts) > 2 else 1)
        C = [spline(pts, i / steps) if len(pts) > 2 else Vector(pts[0]).lerp(Vector(pts[1]), i / steps) for i in range(steps + 1)]
        R = [max(spline(rs, i / steps)[0] if len(rs) > 2 else rs[0][0] + (rs[-1][0] - rs[0][0]) * i / steps, .003) for i in range(steps + 1)]
        d = (C[1] - C[0]).normalized()
        u = d.orthogonal().normalized() if abs(d.z) > .95 else Vector((0, 0, 1)).cross(d).normalized()
        L = []
        for i, c in enumerate(C):
            d = (C[min(i + 1, steps)] - C[max(i - 1, 0)]).normalized()
            u = (u - d * u.dot(d)).normalized()
            w = d.cross(u)
            L.append([c + (u * cos(2 * pi * k / n) * flat + w * sin(2 * pi * k / n)) * R[i] for k in range(n)])
        self.loft(L, mat, caps=(cap, cap))

    def spike(self, a, b, r, mat, bend=(0, 0, 0), n=8, steps=6):
        """Horn or thorn from a to a point at b, bowed by the vector bend."""
        a, b = Vector(a), Vector(b)
        self.tube([a, (a + b) / 2 + Vector(bend), b], [r, r * .62, .004], mat, n, steps)

    def sweep(self, path, prof, mat, closed=False, up=(0, 0, 1)):
        """A 2D section (x = to the right of the path, y = up) moved along a 3D polyline, mitred: rims, rails, walls."""
        P, n = [Vector(p) for p in path], len(path)
        U, L = Vector(up), []
        for i, c in enumerate(P):
            a = (c - P[i - 1]).normalized() if (closed or i) else None
            b = (P[(i + 1) % n] - c).normalized() if (closed or i < n - 1) else None
            a, b = a or b, b or a
            d = (a + b).normalized()
            s = d.cross(U).normalized()
            k = 1 / max(sqrt((1 + a.dot(b)) / 2), .35)
            L.append([c + s * x * k + U * y for x, y in prof])
        if closed:
            L.append(L[0])
        self.loft(L, mat, caps=(not closed, not closed))

    def ring(self, c, R, r, mat, axis=(0, 0, 1), n=32, ns=8, flat=1.0):
        """Torus; flat = thickness along the axis against thickness outwards."""
        with self.at(aim(c, Vector(c) + Vector(axis))):
            V = [((R + r * cos(2 * pi * j / ns)) * cos(2 * pi * i / n), (R + r * cos(2 * pi * j / ns)) * sin(2 * pi * i / n), r * flat * sin(2 * pi * j / ns)) for i in range(n) for j in range(ns)]
            F = [(i * ns + j, ((i + 1) % n) * ns + j, ((i + 1) % n) * ns + (j + 1) % ns, i * ns + (j + 1) % ns) for i in range(n) for j in range(ns)]
            self.emit(V, F, mat)

    def ball(self, c, r, mat, nu=16, nv=10, rot=None, half=False):
        """Ellipsoid; r = number or (rx, ry, rz); half = dome only."""
        r = (r, r, r) if isinstance(r, (int, float)) else r
        with self.at(Matrix.Translation(c), rot or Matrix()):
            L = []
            for i in range(nv + 1):
                v = (0 if half else -pi / 2) + (pi / 2 if half else pi) * i / nv
                e = max(cos(v), .02)
                L.append([(r[0] * e * cos(2 * pi * k / nu), r[1] * e * sin(2 * pi * k / nu), r[2] * sin(v)) for k in range(nu)])
            self.loft(L, mat)

    # ---- small parts --------------------------------------------------------------------------------------------------
    def rivets(self, pts, r, mat, normal=(0, 0, 1)):
        for p in pts:
            with self.at(aim(p, Vector(p) + Vector(normal))):
                self.revolve([(r, -r * .2), (r, r * .25), (r * .6, r * .6)], mat, 6)

    def panels(self, w, h, nx, ny, mat, depth=.05, gap=.03, bevel=.015, skip=0.0, mats=None):
        """A field of raised plates in the local xy plane, centred, growing along +z. skip = share left out at random."""
        for i in range(nx):
            for j in range(ny):
                if self.rng.random() < skip:
                    continue
                m = self.rng.choice(mats) if mats else mat
                self.box(((i + .5) * w / nx - w / 2, (j + .5) * h / ny - h / 2, depth * .4), (w / nx - gap, h / ny - gap, depth * 1.2), m, bevel)

    def greebles(self, w, h, n, mats, size=(.06, .3), depth=(.03, .12)):
        """n random machine blocks and pipes on the local xy plane, growing along +z."""
        for _ in range(n):
            a, b, d = self.rng.uniform(*size), self.rng.uniform(*size), self.rng.uniform(*depth)
            x, y = self.rng.uniform(-w / 2 + a / 2, w / 2 - a / 2), self.rng.uniform(-h / 2 + b / 2, h / 2 - b / 2)
            m = self.rng.choice(mats)
            if self.rng.random() < .3:
                self.cyl((x, y, -.01), (x, y, d), min(a, b) / 2, m, n=10)
            else:
                self.box((x, y, d / 2 - .01), (a, b, d + .02), m, .012)

    def arch(self, w, h, r, mat, pointed=True, n=8, prof=None):
        """Gothic (or round) arch in the local xz plane, open below, feet at z=0, swept with a section of radius r."""
        P = [(-w / 2, 0, 0)]
        spring = h - (w * .866 if pointed else w / 2)
        if pointed:
            for i in range(n + 1):
                a = radians(180 - 60 * i / n)
                P.append((w / 2 + w * cos(a), 0, max(spring, 0) + (h - max(spring, 0)) / .866 / w * w * sin(a)))
            P += [(-x, 0, z) for x, _y, z in P[-2::-1]]
        else:
            for i in range(2 * n + 1):
                a = pi - pi * i / (2 * n)
                P.append((w / 2 * cos(a), 0, max(spring, 0) + (h - max(spring, 0)) * sin(a)))
            P.append((w / 2, 0, 0))
        self.sweep(P, prof or [(r * x, r * y) for x, y in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6))], mat, up=(0, -1, 0))
        return P

    def cable(self, a, b, sag, r, mat, n=8, steps=12):
        a, b = Vector(a), Vector(b)
        self.tube([a, a.lerp(b, .25) - Vector((0, 0, sag * .75)), a.lerp(b, .5) - Vector((0, 0, sag)), a.lerp(b, .75) - Vector((0, 0, sag * .75)), b], r, mat, n, steps)

    def chain(self, pts, link, mat):
        """Links of length `link` along a curve."""
        L = sum((Vector(q) - Vector(p)).length for p, q in zip(pts, pts[1:]))
        n = max(2, int(L / (link * .75)))
        for i in range(n):
            a, b = spline(pts, i / n), spline(pts, (i + 1) / n)
            with self.at(aim(a, b), rz(90 * (i % 2)), T(0, 0, (b - a).length / 2), rx(90), scale(.55, 1, 1)):
                self.ring((0, 0, 0), link * .5, link * .11, mat, n=10, ns=5)

    def banner(self, w, h, mat, wave=.06, tatter=0.0, thick=.02, nx=8, nz=14, taper=0.0):
        """Hanging cloth in the local xz plane: top edge at z=0, down to -h; tatter = depth of the torn lower edge."""
        ph = self.rng.uniform(0, 6)
        front = []
        for j in range(nz + 1):
            row, t = [], j / nz
            for i in range(nx + 1):
                x = (i / nx - .5) * w * (1 - taper * t)
                z = -h * t + (tatter * t * noise.noise((i * 1.7 + ph, ph, 0)) if tatter else 0)
                row.append((x, wave * t ** .5 * sin(i / nx * 2 * pi * 1.3 + ph + t * 2), z))
            front.append(row)
        m, V, F = nx + 1, [], []
        for s in (-1, 1):
            V += [(x, y + s * thick / 2, z) for row in front for x, y, z in row]
        N = len(V) // 2
        for j in range(nz):
            for i in range(nx):
                q = (j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i)
                F += [q, tuple(k + N for k in q[::-1])]
        edge = [i for i in range(m)] + [j * m + nx for j in range(1, nz + 1)] + [nz * m + i for i in range(nx - 1, -1, -1)] + [j * m for j in range(nz - 1, 0, -1)]
        F += [(a, edge[(k + 1) % len(edge)], edge[(k + 1) % len(edge)] + N, a + N) for k, a in enumerate(edge)]
        self.emit(V, F, mat)

    def skull(self, c, s, mat, dark, face=(0, -1, 0)):
        """Skull about s high, looking along `face`."""
        with self.at(aim(c, Vector(c) + Vector(face)), scale(s)):
            self.ball((0, .12, -.05), (.36, .38, .42), mat, 14, 9)
            self.box((0, -.2, .16), (.42, .26, .3), mat, .08)
            self.box((0, -.4, .14), (.34, .16, .28), mat, .05)
            for x in (-1, 1):
                self.ball((x * .15, .02, .3), (.105, .1, .09), dark, 10, 6)
                self.box((x * .27, -.1, .22), (.1, .07, .2), mat, .03)
            self.prism([(-.05, -.19), (.05, -.19), (0, -.05)], .29, .325, dark, 0)
            for i in range(5):
                self.box(((i - 2) * .058, -.31, .285), (.045, .09, .04), mat, .01)

    # ---- grown shapes -------------------------------------------------------------------------------------------------
    def organic(self, parts, mat, voxel=.08, tris=6000, bumps=0.0, bump_size=.4, smooth=4, spine=None):
        """Flesh, bone, rock: the parts melt into one skin.
        parts: ("ball", centre, radius or (rx, ry, rz)), ("limb", [points], [radii]), ("box", centre, size),
        ("cut", centre, radius) takes a bite out (applied last). bumps = height in metres of noise relief."""
        tmp = Kit.__new__(Kit)
        tmp.bm, tmp._m, tmp._bone = bmesh.new(), Matrix(), 0
        tmp.lay, tmp.mat_index, tmp.rng = tmp.bm.verts.layers.int.new("bone"), {"x": 0}, self.rng
        cuts = []
        for kind, *a in parts:
            if kind == "ball":
                tmp.ball(a[0], a[1], "x", 20, 12)
            elif kind == "limb":
                tmp.tube(a[0], a[1], "x", 12, max(8, (len(a[0]) - 1) * 8))
                for p, r in ((a[0][0], a[1][0]), (a[0][-1], a[1][-1])):
                    if r > voxel:
                        tmp.ball(p, r, "x", 12, 8)
            elif kind == "box":
                tmp.box(a[0], a[1], "x", min(a[1]) * .2)
            elif kind == "cut":
                cuts.append(a)
            else:
                raise ValueError(kind)
        bmesh.ops.recalc_face_normals(tmp.bm, faces=tmp.bm.faces)

        def obj(b, name):
            me = bpy.data.meshes.new(name)
            b.to_mesh(me); b.free()
            o = bpy.data.objects.new(name, me)
            self.S.collection.objects.link(o)
            return o
        o = obj(tmp.bm, "org")
        m = o.modifiers.new("r", "REMESH")
        m.mode, m.voxel_size, m.adaptivity = "VOXEL", voxel, 0
        co = None
        if cuts:
            tmp.bm = bmesh.new(); tmp.lay = tmp.bm.verts.layers.int.new("bone")
            for a in cuts:
                tmp.ball(a[0], a[1], "x", 20, 12)
            bmesh.ops.recalc_face_normals(tmp.bm, faces=tmp.bm.faces)
            co = obj(tmp.bm, "cut")
            r = co.modifiers.new("r", "REMESH")
            r.mode, r.voxel_size = "VOXEL", voxel
            b = o.modifiers.new("b", "BOOLEAN")
            b.operation, b.object, b.solver = "DIFFERENCE", co, "EXACT"
            m = o.modifiers.new("r2", "REMESH")
            m.mode, m.voxel_size = "VOXEL", voxel
        if smooth:
            s = o.modifiers.new("s", "SMOOTH")
            s.factor, s.iterations = .5, smooth
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        for x in (o, co):
            if x:
                bpy.data.objects.remove(x)
        if bumps:
            N = np.empty(len(me.vertices) * 3, np.float32)
            me.vertex_normals.foreach_get("vector", N)
            for v, n in zip(me.vertices, N.reshape(-1, 3)):
                q = v.co / bump_size
                v.co += Vector(n) * bumps * (noise.fractal(q, 1.0, 2.0, 3) if spine is None else spine(v.co))
        o = bpy.data.objects.new("dec", me)
        self.S.collection.objects.link(o)
        have = sum(len(p.vertices) - 2 for p in me.polygons)
        if have > tris:
            d = o.modifiers.new("d", "DECIMATE")
            d.ratio = tris / have
        b = bmesh.new()
        b.from_object(o, bpy.context.evaluated_depsgraph_get())
        bpy.data.objects.remove(o)
        self.emit_bm(b, mat)

    # ---- materials ----------------------------------------------------------------------------------------------------
    def mat(self, name, base, low=None, high=None, rough=.5, metal=0.0, bump=.25, scale=1.0, glow=0.0, dirt=.7, wear=.7, grain=(1, 1, 1), extra=None):
        """sRGB 0-255. low = colour of stains and recesses (default darker), high = colour of worn edges (default
        lighter), scale = how fine the clouding is, grain = stretch of the fine noise, glow 0..1 = shines by itself.
        extra(nodes, links, colour_socket) -> colour socket, for stripes, veins, scales, runes..."""
        low = low or tuple(c * .68 for c in base)
        high = high or tuple(min(255, c * 1.22 + 14) for c in base)
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        n, l = m.node_tree.nodes, m.node_tree.links
        b = n["Principled BSDF"]
        co = n.new("ShaderNodeTexCoord")
        big, fine, st = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMapping")
        big.inputs["Scale"].default_value, big.inputs["Detail"].default_value = scale, 5
        fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = scale * 7, 4
        st.inputs["Scale"].default_value = grain
        l.new(co.outputs["Object"], big.inputs["Vector"])
        l.new(co.outputs["Object"], st.inputs["Vector"])
        l.new(st.outputs["Vector"], fine.inputs["Vector"])

        def mix(kind, fac, a, c):
            x = n.new("ShaderNodeMix")
            x.data_type, x.blend_type = "RGBA", kind
            for sock, v in ((x.inputs[0], fac), (x.inputs[6], a), (x.inputs[7], c)):
                if hasattr(v, "is_output"):
                    l.new(v, sock)
                else:
                    sock.default_value = v
            return x.outputs[2]

        def ramp(src, lo, hi, a=0.0, c=1.0):
            r = n.new("ShaderNodeMapRange")
            for i, v in enumerate((lo, hi, a, c)):
                r.inputs[i + 1].default_value = v
            l.new(src, r.inputs[0])
            return r.outputs[0]

        def mul(a, c):
            x = n.new("ShaderNodeMath")
            x.operation = "MULTIPLY"
            l.new(a, x.inputs[0])
            if hasattr(c, "is_output"):
                l.new(c, x.inputs[1])
            else:
                x.inputs[1].default_value = c
            return x.outputs[0]
        lb, ll, lh = srgb(base), srgb(low), srgb(high)
        col = mix("MIX", ramp(big.outputs[0], .35, .68), lb, ll)
        col = mix("MIX", ramp(fine.outputs[0], .56, .72, 0, .45), col, ll)
        if extra:
            col = extra(n, l, col) or col
        ao = n.new("ShaderNodeAmbientOcclusion")
        d = self.size.length
        ao.inputs["Distance"].default_value, ao.samples = max(.12, d * .025), 6 if FINAL else 2
        if dirt:
            col = mix("MULTIPLY", ramp(ao.outputs["AO"], .35, .95, dirt, 0), col, [x * .55 + .08 for x in ll[:3]] + [1])
        be = n.new("ShaderNodeBevel")
        be.inputs["Radius"].default_value, be.samples = max(.012, d * .0022), 4 if FINAL else 2
        if wear:
            ge, dot = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeVectorMath")
            dot.operation = "DOT_PRODUCT"
            l.new(be.outputs[0], dot.inputs[0])
            l.new(ge.outputs["Normal"], dot.inputs[1])
            e = mul(ramp(dot.outputs["Value"], .985, .88), ramp(ao.outputs["AO"], .55, .8))
            col = mix("MIX", mul(e, ramp(big.outputs[0], .3, .6, .3 * wear, wear)), col, lh)
        l.new(col, b.inputs["Base Color"])
        l.new(ramp(fine.outputs[0], .3, .7, max(rough - .08, .05), min(rough + .12, 1)), b.inputs["Roughness"])
        b.inputs["Metallic"].default_value = metal
        bu = n.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = bump, max(.01, d * .0012)
        l.new(fine.outputs[0], bu.inputs["Height"])
        l.new(be.outputs[0], bu.inputs["Normal"])
        l.new(bu.outputs[0], b.inputs["Normal"])
        if glow:
            l.new(col, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = glow
        self.mat_index[name] = len(self.mats)
        self.mats.append(m)

    # ---- the end ------------------------------------------------------------------------------------------------------
    def finish(self, tris=(3000, 45000), box_tol=.06):
        S, bm = self.S, self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
        seal = bm.faces.layers.int.get("sealed")                # cut open by a tunnel (stagekit.py): turned the right way before that, and no longer to be told from outside
        free = [f for f in bm.faces if not (seal and f[seal])]
        bmesh.ops.recalc_face_normals(bm, faces=free)
        self._turn_out(bm, free)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        me = bpy.data.meshes.new(self.model)
        bm.to_mesh(me)
        ob = bpy.data.objects.new(self.model, me)
        S.collection.objects.link(ob)
        for m in self.mats:
            me.materials.append(m)
        me.set_sharp_from_angle(angle=radians(40))
        n = sum(len(p.vertices) - 2 for p in me.polygons)
        P = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", P)
        P = P.reshape(-1, 3)
        lo, hi = P.min(0), P.max(0)
        bad = []
        ref = float(max(self.size))
        for i, ax in enumerate("xyz"):
            tol = box_tol * (self.size[2] if i == 2 else ref)
            for side, a, b in (("low", lo[i], self.lo[i]), ("high", hi[i], self.hi[i])):
                if abs(a - b) > tol:
                    bad.append(f"box {ax} {side}: {a:.2f}, old {b:.2f}")
        if not tris[0] <= n <= tris[1]:
            bad.append(f"{n} triangles, wanted {tris[0]}-{tris[1]}")
        bone = np.empty(len(me.vertices), np.int32)
        me.attributes["bone"].data.foreach_get("value", bone)
        used = [b for i, b in enumerate(self.bones) if (bone == i).any()]
        used += [getattr(self, "parents", {}).get(b) for b in used]                 # pieces that hang on a joint of the old skeleton
        for b in self.aim:
            if b not in used and b != self.aim[0]:
                bad.append(f"nothing follows the aim bone '{b}'")
        if self.aim and not any(b in used for b in self.aim):
            bad.append("nothing follows any aim bone")
        print(f"NEW {n} triangles, box {np.round(lo, 2).tolist()} {np.round(hi, 2).tolist()}, bones {used}, {time.time() - self.t0:.0f} s")
        for b in bad:
            print("GATE FAILED:", b)
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        self._bake(ob)
        self._rig(ob, bone)
        glb = f"{self.out}/{self.model}.glb"
        for o in S.objects:
            o.select_set(o is ob or o is self.arm)
        bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_tangents=False,
                                  export_animations=bool(self.arm), export_animation_mode="ACTIONS", export_force_sampling=True,
                                  export_optimize_animation_size=False, export_def_bones=False, export_rest_position_armature=False)
        json.dump({"triangles": n, "box": [lo.tolist(), hi.tolist()], "old_box": [list(self.lo), list(self.hi)], "bones": used, "failed": bad,
                   "final": FINAL, "seconds": round(time.time() - self.t0)}, open(f"{self.out}/report.json", "w"), indent=1)
        print(f"WROTE {glb} ({os.path.getsize(glb) / 1e6:.1f} MB, {'final' if FINAL else 'fast'}), {time.time() - self.t0:.0f} s", "GATES FAILED" if bad else "gates ok")

    @staticmethod
    def _turn_out(bm, faces=None):
        """recalc_face_normals guesses wrong on folded or thin-tipped closed parts; they bake black. The volume tells."""
        seen, n = set(), 0
        bm.faces.ensure_lookup_table()
        for f0 in (bm.faces if faces is None else faces):
            if f0 in seen:
                continue
            part, todo = [], [f0]
            seen.add(f0)
            while todo:
                f = todo.pop()
                part.append(f)
                for e in f.edges:
                    for g in e.link_faces:
                        if g not in seen:
                            seen.add(g)
                            todo.append(g)
            if any(len(e.link_faces) != 2 for f in part for e in f.edges):
                if any(len(e.link_faces) > 2 for f in part for e in f.edges):
                    c = sum((f.calc_center_median() for f in part), Vector()) / len(part)
                    print(f"NEW WARNING part of {len(part)} faces near {[round(x, 1) for x in c]} has edges shared by more than two faces: not checked for inside out")
                continue                                        # open part: no inside
            o, vol = part[0].verts[0].co, 0.0
            for f in part:
                v = [x.co - o for x in f.verts]
                vol += sum(v[0].dot(v[i].cross(v[i + 1])) for i in range(1, len(v) - 1))
            if vol < -1e-6:
                bmesh.ops.reverse_faces(bm, faces=part)
                n += 1
        if n:
            print("NEW turned", n, "inside-out parts")

    def _rig(self, ob, bone):
        me, S = ob.data, self.S
        moving = any(b != STATIC for i, b in enumerate(self.bones) if (bone == i).any())
        if self.movers:
            if self.arm:
                bpy.data.objects.remove(self.arm)
            for a in list(bpy.data.actions):
                bpy.data.actions.remove(a)
            ad = bpy.data.armatures.new("rig")
            self.arm = bpy.data.objects.new("rig", ad)
            S.collection.objects.link(self.arm)
        elif not moving or not self.arm:
            if self.arm:
                bpy.data.objects.remove(self.arm)
            self.arm = None
            print("RIG static, no clips")
            return
        arm = self.arm
        bpy.context.view_layer.objects.active = arm
        arm.hide_set(False)
        if arm.animation_data:
            arm.animation_data.action = None
        bpy.ops.object.mode_set(mode="EDIT")
        inv = arm.matrix_world.inverted()
        e = arm.data.edit_bones.new(STATIC)
        e.head, e.tail = inv @ Vector((0, 0, 0)), inv @ Vector((0, 0, .5))
        for k, v in self.movers.items():
            e = arm.data.edit_bones.new(k)
            e.head, e.tail = v["pivot"], v["pivot"] + Vector((0, .5, 0))
        bpy.ops.object.mode_set(mode="OBJECT")
        if self.movers:
            self._own_clip(arm)
        else:                                                   # out of the shown pose into the rest pose
            for i, b in enumerate(self.bones):
                if b == STATIC:
                    continue
                M = self.pose[b].inverted()
                for k in np.nonzero(bone == i)[0]:
                    me.vertices[int(k)].co = M @ me.vertices[int(k)].co
        for i, b in enumerate(self.bones):
            g = ob.vertex_groups.new(name=b)
            g.add([int(k) for k in np.nonzero(bone == i)[0]], 1.0, "REPLACE")
        ob.parent = arm
        ob.matrix_parent_inverse = arm.matrix_world.inverted()
        ob.modifiers.new("a", "ARMATURE").object = arm
        keep = {c.lower() for c in self.clips}
        for a in list(bpy.data.actions):                        # only the clips the mapping names
            hit = next((c for c in self.clips if a.name.lower() == c.lower() or a.name.lower().startswith(c.lower() + "_" + arm.name.lower())), None)
            if hit:
                a.name = hit
            elif a.name.lower() not in keep:
                bpy.data.actions.remove(a)
        print("RIG", len(arm.data.bones), "bones, clips", [a.name for a in bpy.data.actions])

    def _own_clip(self, arm):
        fps = 30
        self.S.render.fps = fps
        arm.animation_data_create()
        doors = {k: v for k, v in self.movers.items() if v.get("door")}
        self.clips = []
        for name, parts in self.stages.items():
            self._stage_clip(arm, name, parts, fps)
        if doors:
            self._door_clip(arm, doors, fps)
            if len(doors) == len(self.movers):
                return
        sec = max([v["seconds"] for v in self.movers.values() if not v.get("door")] + [1.0])
        N = int(sec * fps)
        act = bpy.data.actions.new(self.idle or "idle_1")
        arm.animation_data.action = act
        for k, v in self.movers.items():
            pb = arm.pose.bones[k]
            pb.rotation_mode = "QUATERNION"
            if not (v["turns"] or v["bob"] or v["sway"]):
                continue                                        # stands still in the idle clip
            R = pb.bone.matrix_local.to_3x3()
            ax = R.inverted() @ v["axis"]
            step = max(1, N // max(12, int(abs(v["turns"])) * 12))
            last = None
            for f in sorted(set(list(range(0, N, step)) + [N])):
                t = f / N
                a = 2 * pi * v["turns"] * t + radians(v["sway"]) * sin(2 * pi * t)
                q = Matrix.Rotation(a, 3, ax).to_quaternion()
                if last is not None and q.dot(last) < 0:        # same turn, other sign: between the two it would whip back
                    q.negate()
                last = q.copy()
                pb.rotation_quaternion = q
                pb.location = R.inverted() @ Vector((0, 0, v["bob"] * .5 * sin(2 * pi * t)))
                pb.keyframe_insert("rotation_quaternion", frame=f)
                pb.keyframe_insert("location", frame=f)
        self.clips.append(act.name)

    def _stage_clip(self, arm, name, parts, fps):
        act = bpy.data.actions.new(name)
        arm.animation_data.action = act
        N = max(2, round(max(k[-1][0] for k, _ in parts.values()) * fps))
        for b, (keys, ease) in parts.items():
            pb = arm.pose.bones[b]
            pb.rotation_mode = "QUATERNION"
            M = pb.bone.matrix_local.to_3x3()
            R = M.inverted()
            last = None
            for f in range(N + 1):
                s = f / fps
                i = next((i for i, k in enumerate(keys) if k[0] >= s - 1e-6), len(keys) - 1)
                a, c = keys[max(0, i - 1)], keys[i]
                u = 1.0 if c[0] <= a[0] else min(1.0, max(0.0, (s - a[0]) / (c[0] - a[0])))
                if ease:
                    u = u * u * (3 - 2 * u)
                q = Matrix.Rotation(radians(a[2] + (c[2] - a[2]) * u), 3, R @ (c[3] if c[2] else a[3])).to_quaternion()
                if last is not None and q.dot(last) < 0:
                    q.negate()
                last = q.copy()
                z = a[4].lerp(c[4], u)
                pb.rotation_quaternion, pb.location = q, R @ a[1].lerp(c[1], u)
                pb.scale = [max(1e-3, abs(sum(M[r][j] * z[r] * M[r][j] for r in range(3)))) for j in range(3)]     # sizes are along the world's axes
                for path in ("rotation_quaternion", "location", "scale"):
                    pb.keyframe_insert(path, frame=f)
            pb.rotation_quaternion, pb.location, pb.scale = (1, 0, 0, 0), (0, 0, 0), (1, 1, 1)
        self.clips.append(name)

    def _door_clip(self, arm, doors, fps):
        act = bpy.data.actions.new("door")
        arm.animation_data.action = act
        N = max(2, round(max(v["seconds"] for v in doors.values()) * fps))
        for k, v in doors.items():
            d, pb = v["door"], arm.pose.bones[k]
            pb.rotation_mode = "QUATERNION"
            R = pb.bone.matrix_local.to_3x3().inverted()
            for f in range(N + 1):
                t = min(1.0, max(0.0, (f / N - d["at"][0]) / (d["at"][1] - d["at"][0])))
                t = t * t * (3 - 2 * t)
                pb.rotation_quaternion = Matrix.Rotation(radians(d["turn"]) * t, 3, R @ v["axis"]).to_quaternion()
                pb.location = R @ (d["move"] * t)
                pb.keyframe_insert("rotation_quaternion", frame=f)
                pb.keyframe_insert("location", frame=f)
            pb.rotation_quaternion, pb.location = (1, 0, 0, 0), (0, 0, 0)
        self.clips.append("door")

    def _bake(self, ob):
        me, S = ob.data, self.S
        PX = int(os.environ.get("PX", 2048 if FINAL else 768))
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=radians(62), island_margin=.0006, area_weight=.3)
        bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(margin=.0012, rotate=True, shape_method="AABB")
        bpy.ops.object.mode_set(mode="OBJECT")
        bpy.ops.wm.save_as_mainfile(filepath=f"{self.out}/{self.model}.blend")
        S.render.engine = "CYCLES"
        S.cycles.device, S.cycles.samples, S.cycles.use_denoising = "CPU", 10 if FINAL else 3, False
        S.render.threads_mode, S.render.threads = "FIXED", int(os.environ.get("THREADS", 5))
        S.render.bake.margin = 6 if FINAL else 3
        S.render.bake.use_pass_direct = S.render.bake.use_pass_indirect = False
        S.world = bpy.data.worlds.new("w")
        S.world.light_settings.distance = float(self.size.length) * .1
        mats = list(me.materials)

        def bake(kind, name, linear):
            im = bpy.data.images.new(name, PX, PX, alpha=False)
            im.colorspace_settings.name = "Non-Color" if linear else "sRGB"
            for m in mats:
                t = m.node_tree.nodes.get("target") or m.node_tree.nodes.new("ShaderNodeTexImage")
                t.name, t.image = "target", im
                m.node_tree.nodes.active = t
            bpy.ops.object.bake(type=kind)
            return im

        def px(im):
            a = np.empty(PX * PX * 4, np.float32)
            im.pixels.foreach_get(a)
            return a.reshape(PX, PX, 4)
        P = [m.node_tree.nodes["Principled BSDF"] for m in mats]
        metal = [p.inputs["Metallic"].default_value for p in P]
        glow = [p.inputs["Emission Strength"].default_value for p in P]
        nor, rough, occ = bake("NORMAL", "normal", True), bake("ROUGHNESS", "rough", True), bake("AO", "occ", True)
        for p in P:                                             # a metal has no diffuse colour to bake
            p.inputs["Metallic"].default_value = 0
            p.inputs["Emission Strength"].default_value = 0
        base = bake("DIFFUSE", "base", False)
        for p, g in zip(P, glow):
            p.inputs["Emission Strength"].default_value = g
        emit = bake("EMIT", "emit", False) if any(glow) else None
        for m, v in zip(mats, metal):
            n, l = m.node_tree.nodes, m.node_tree.links
            e = n.new("ShaderNodeEmission")
            e.inputs[0].default_value = [v] * 3 + [1]
            l.new(e.outputs[0], n["Material Output"].inputs["Surface"])
        S.cycles.samples = 1
        met = bake("EMIT", "metal", True)
        orm = px(occ).copy()
        orm[..., 0] = np.clip(orm[..., 0], 0, 1)
        orm[..., 1], orm[..., 2], orm[..., 3] = px(rough)[..., 0], px(met)[..., 0], 1
        im = bpy.data.images.new("orm", PX, PX, alpha=False)
        im.colorspace_settings.name = "Non-Color"
        im.pixels.foreach_set(orm.ravel())
        for i in (nor, base, im, emit):
            if i:
                i.filepath_raw, i.file_format = f"{self.out}/{i.name}.png", "PNG"
                i.save()
        lum = px(base)[..., :3] @ np.array([.2126, .7152, .0722], np.float32)
        hit = lum[lum > .004]
        print("COLOUR brightness 5/50/95 %:", (np.percentile(hit, [5, 50, 95]) * 255).round().tolist() if hit.size else "all black",
              f"{PX} px, {time.time() - self.t0:.0f} s")
        fin = bpy.data.materials.new("surface")
        fin.use_nodes = True
        n, l = fin.node_tree.nodes, fin.node_tree.links
        b = n["Principled BSDF"]

        def tex(i):
            t = n.new("ShaderNodeTexImage")
            t.image = i
            return t.outputs[0]
        l.new(tex(base), b.inputs["Base Color"])
        sep, nm = n.new("ShaderNodeSeparateColor"), n.new("ShaderNodeNormalMap")
        l.new(tex(im), sep.inputs[0])
        l.new(sep.outputs[1], b.inputs["Roughness"])
        l.new(sep.outputs[2], b.inputs["Metallic"])
        l.new(tex(nor), nm.inputs["Color"])
        l.new(nm.outputs[0], b.inputs["Normal"])
        if emit:
            l.new(tex(emit), b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = 1
        g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        gn = n.new("ShaderNodeGroup")
        gn.node_tree = g
        l.new(sep.outputs[0], gn.inputs[0])
        me.materials.clear()
        me.materials.append(fin)
        me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32))
