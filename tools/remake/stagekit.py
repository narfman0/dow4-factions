"""Construction, work and doors for a finished building recipe, without taking the recipe apart (docs/building-doors.md, "A whole pack at a time").

A pack's common file puts a subclass of StageKit in the place of Kit; the recipes stay as they are. K.finish() then
  1. calls what the pack has to add to this building (prepare(): apparatus that is only there while it works, lamps of the progress, a door),
  2. sorts everything that stands still into pieces (every shape a recipe makes is a solid; small ones belong to the large one they sit on) and lets
     the pieces come one after the other, from the ground up, in the pack's own way (STYLE: "grow", "blades", "panels"),
  3. lets what shines come on last,
  4. writes the clips "build", "door", "make", "work", "study" beside the building's old ones. A building that aims or moves on its old joints keeps them.

For the pack:
    with K.stowed("runes", home):  parts built in full size in the current frame; they lie shrunk at `home` (world, inside the building) until a clip shows them
    K.show("work", "runes", (0, {...}), (4, {...}))       keys like K.key(), plus "at" = place in the frame it was built in, "size" 1 = as built; 0 = away
    K.spin("runes", "ring", pivot, axis, turns, seconds)  a part of a stowed part that always turns (in the idle clip, seen only when the whole is shown)
    K.progress(points, normal, fn)                        lamps that come one by one with the progress of what is made
    K.tunnel((x0, x1), (y0, y1), (z0, z1))                 cuts a hall into what stands there; line it with K.hall()
    with K.group("horn0", at=(.3, .5), way="grow"):        everything built inside is one piece (at, way, foot, move, turn: only what should be otherwise)
    with K.door(...), K.part(...), K.key(...)               as in the kit
Look at it with tools/remake/stages.py, without the game.
"""
import struct
from mathutils.bvhtree import BVHTree
from kit import *

BT, MAKE, NO = 12.0, 12.0, .001                                           # seconds of the clips "build" and "make" (shown by progress); the size of what is not there
LAYS = ("make", "work", "study", "door")                      # clips laid over the idle one: only the joints they move may be in them


class StageKit(Kit):
    LIT = frozenset()                                         # materials that shine
    STYLE, MOST = "panels", 44
    MORE = 5000                                               # triangles allowed on top of the recipe's own limit

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.bm.verts.layers.int.new("solid")
        self.bm.faces.layers.int.new("sealed")
        self.bm.faces.layers.int.new("whose")
        self.lay, self.sol = (self.bm.verts.layers.int[n] for n in ("bone", "solid"))
        self._solid, self._label, self._one = 0, None, False
        self.labels, self.of, self.lit = {}, {}, set()        # label -> how it comes; solid -> label; solids that shine
        self.stow, self.parents, self.arrive = {}, {}, {}        # arrive: mover -> (from where, from, to): flies in while it is built
        self.pose0 = {b.name: b.matrix_basis.copy() for b in self.arm.pose.bones} if self.arm else {}
        self.k = self.size.length / 12                        # measures below are for a building about 12 across

    # ---- what is built where ------------------------------------------------------------------------------------------------
    def emit(self, verts, faces, mat, smooth=True):
        lit = [(m in self.LIT) for m in ([mat] * len(faces) if isinstance(mat, str) else mat)]
        if self._bone == 0 and any(lit) and not all(lit):     # part of a solid shines: those faces by themselves, a hair smaller, so that no corner is shared
            c = sum((Vector(v) for v in verts), Vector()) / len(verts)
            A, B = ([i for i, x in enumerate(lit) if x is w] for w in (True, False))
            self._emit([c + (Vector(v) - c) * .9993 for v in verts], [faces[i] for i in A], [mat[i] for i in A], smooth, True)
            return self._emit(verts, [faces[i] for i in B], [mat[i] for i in B], smooth, False)
        self._emit(verts, faces, mat, smooth, self._bone == 0 and bool(lit) and all(lit))

    def _emit(self, verts, faces, mat, smooth, lit):
        if not self._one or lit:
            self._solid += 1
        s, n = self._solid, len(self.bm.verts)
        if self._label:
            self.of[s] = self._label
        if lit:
            self.lit.add(s)
        super().emit(verts, faces, mat, smooth)
        self.bm.verts.ensure_lookup_table()
        for i in range(n, len(self.bm.verts)):
            self.bm.verts[i][self.sol] = s

    @contextmanager
    def group(self, label, **how):
        """Everything fixed built inside is one piece of the construction. at = (from, to) share of it; way = "grow", "rise", "put", "fold", "slide"; foot = its fixed point (current frame);
        move = where it comes from; turn, axis."""
        for k in ("foot", "move", "axis"):
            if k in how:
                how[k] = self._m @ Vector(how[k]) if k == "foot" else self._m.to_3x3() @ Vector(how[k])
        old, self._label = self._label, label
        self.labels[label] = how
        yield
        self._label = old

    def take(self, name, verts):
        """Gives solids that stand already to a door leaf or mover: a roof of the recipe that has to lift. verts = their corners. Before the first tunnel()."""
        with self.on(name):
            for v in verts:
                v[self.lay] = self._bone

    # ---- what is only there at times ------------------------------------------------------------------------------------------
    @contextmanager
    def stowed(self, name, home, f=.02):
        """Parts that lie shrunk to the share f at `home` (world) until a clip shows them (show())."""
        home = Vector(home)
        self.movers[name] = dict(pivot=home, axis=Vector((0, 0, 1)), turns=0, bob=0.0, sway=0.0, seconds=0.0)
        self.stow[name] = (f, home, self._m.copy())
        with self.on(name):
            yield

    def spin(self, whole, name, pivot=(0, 0, 0), axis=(0, 0, 1), turns=1, seconds=8.0, bob=0.0, sway=0.0):
        """Part of a stowed part, turning all the time: with K.stowed("a", home): ... with K.on(K.spin("a", "b")): ..."""
        f, home, M = self.stow[whole]
        p, c = self._m @ Vector(pivot), M @ Vector((0, 0, 0))
        self.movers[name] = dict(pivot=home + (p - c) * f, axis=(self._m.to_3x3() @ Vector(axis)).normalized(), turns=turns, bob=bob * f, sway=sway, seconds=seconds)
        self.stow[name] = (f, home, M)
        self.parents[name] = whole
        return name

    def show(self, clip, name, *keys, ease=True):
        f, home, M = self.stow[name]
        out = []
        for s, k in keys:
            z = k.get("size", 1)
            z = Vector((z,) * 3) if isinstance(z, (int, float)) else Vector(z)
            z = Vector([max(x / f, .05) for x in z])
            out.append((s, M @ Vector(k.get("at", (0, 0, 0))) - home, k.get("turn", 0.0), (M.to_3x3() @ Vector(k.get("axis", (0, 0, 1)))).normalized(), z))
        if clip == "door" and all((o[1] - out[0][1]).length < 1e-4 and abs(o[2] - out[0][2]) < 1e-3 for o in out):
            s0, d, t, ax, z = out[0]                                # plugin/Doors.cs (0.9.0) lays only joints that move or turn: one that just grows stays unseen
            out[0] = (s0, d - Vector((0, 0, .004)), t, ax, z)
        self.stages.setdefault(clip, {})[name] = (out, ease)

    def progress(self, points, normal, build, name="lamp", deep=.3):
        """Lamps at `points` (current frame) that come one after the other with the progress: build(K) makes one at the origin, looking along +z."""
        n = len(points)
        for i, p in enumerate(points):
            nn = Vector(normal(p) if callable(normal) else normal).normalized()
            with self.at(aim(p, Vector(p) + nn, (0, 1, 0) if abs(nn.z) > .9 else (0, 0, 1))):
                with self.stowed(f"{name}{i}", self._m @ Vector((0, 0, -deep * self.k))):
                    build(self)
                q, off = MAKE / n, dict(size=0, at=(0, 0, -deep * self.k))
                self.show("make", f"{name}{i}", (0, off), (max(i * q, .01), off), ((i + .55) * q, dict(size=1.25)), ((i + 1) * q, {}), (MAKE, {}))

    def place(self, M, points=None):
        """Turns or moves everything built so far, the box it is measured by included: a front that faced the wrong way, a gate that has to stand where the units come out. Call it first in prepare().

        points: what the new box is measured by, in place of the corners of the old one (a building turned by less than a quarter would get a box too large)."""
        for v in self.bm.verts:
            v.co = M @ v.co
        for m in self.movers.values():
            m["pivot"], m["axis"] = M @ Vector(m["pivot"]), (M.to_3x3() @ Vector(m["axis"])).normalized()
            if m.get("door"):
                m["door"]["move"] = M.to_3x3() @ Vector(m["door"]["move"])
        for n, (f, home, m) in self.stow.items():
            self.stow[n] = (f, M @ home, M @ m)
        for parts in self.stages.values():
            for n, (keys, ease) in parts.items():
                parts[n] = ([(s, M.to_3x3() @ d, t, (M.to_3x3() @ ax).normalized(), z) for s, d, t, ax, z in keys], ease)
        for h in self.labels.values():
            for k in ("foot", "move", "axis"):
                if k in h:
                    h[k] = M @ h[k] if k == "foot" else M.to_3x3() @ h[k]
        C = points or [(x, y, z) for x in (self.lo.x, self.hi.x) for y in (self.lo.y, self.hi.y) for z in (self.lo.z, self.hi.z)]
        P = np.array([(M @ Vector(c))[:] for c in C])
        self.lo, self.hi = Vector(P.min(0)), Vector(P.max(0))
        self.size = self.hi - self.lo

    def along(self, a, b, scale, x=0.0):
        """For place(): puts the line x = `x` of this building, its way out, onto the donor's route from a to b (metres of the game, "TransitPath" of the structure; x as in Blender,
        so with the sign turned round). scale = metres of the game per metre here."""
        d = (Vector((b[0], b[1], 0)) - Vector((a[0], a[1], 0))).normalized()
        n = Vector((-d.y, d.x, 0))
        return T(*(n * (Vector((a[0], a[1], 0)).dot(n) / scale - x))) @ rz(degrees(atan2(d.x, -d.y)))

    # ---- a hall -------------------------------------------------------------------------------------------------------------------
    def tunnel(self, x, y, z, keep=()):
        """Cuts the box out of everything fixed that was built so far, but for the pieces named in `keep` (current frame). What is cut stays as it is turned now."""
        bm, seal, whose = self.bm, self.bm.faces.layers.int["sealed"], self.bm.faces.layers.int["whose"]
        bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if not f[seal]])
        self._turn_out(bm, [f for f in bm.faces if not f[seal]])
        inv = self._m.inverted()
        R, lo, hi = inv.to_3x3(), Vector((x[0], y[0], z[0])), Vector((x[1], y[1], z[1]))
        hit = []
        for f in bm.faces:
            v = f.verts[0]
            if v[self.lay] or self.of.get(v[self.sol]) in keep:
                continue
            P = [inv @ q.co for q in f.verts]
            if all(max(p[i] for p in P) > lo[i] + 1e-4 and min(p[i] for p in P) < hi[i] - 1e-4 for i in range(3)):
                hit.append(f)
        solids = {f.verts[0][self.sol] for f in hit}
        for f in bm.faces:
            f[whose] = f.verts[0][self.sol] if f.verts[0][self.sol] in solids else 0
        faces = {f for f in hit}
        for i in range(3):
            for s, c in ((-1, lo), (1, hi)):
                no = Vector((0, 0, 0)); no[i] = s
                no = self._m.to_3x3() @ no
                geom = {e for f in faces for e in (f, *f.edges, *f.verts)}
                out = bmesh.ops.bisect_plane(bm, geom=list(geom), dist=1e-5, plane_co=self._m @ c, plane_no=no)
                faces = {f for f in faces if f.is_valid} | {g for g in out["geom"] if isinstance(g, bmesh.types.BMFace)}
                faces = {f for f in faces if all(lo[j] - 1e-4 < (inv @ f.calc_center_median())[j] < hi[j] + 1e-4 for j in range(i))}
        for f in bm.faces:
            if f[whose]:                                       # new corners do not know which solid they belong to
                f[seal] = 1
                for v in f.verts:
                    v[self.sol], v[self.lay] = f[whose], 0
        gone = [f for f in faces if all(lo[j] < (inv @ f.calc_center_median())[j] < hi[j] for j in range(3))]
        print("NEW tunnel: cut out", len(gone), "faces of", len(solids), "solids")
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        me = bpy.data.meshes.new("cut")                         # packed anew: else new corners take the places of the deleted ones, and emit() finds its own by their place at the end
        bm.to_mesh(me)
        bm.clear()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        self.lay, self.sol = (bm.verts.layers.int[n] for n in ("bone", "solid"))

    def hall(self, x, y, z, wall, floor, lamp=None, t=.06, back=True, roof=True, n=3, slope=0.0):
        """The inside of a tunnel that is open to the front (-y): walls, roof, back wall and floor as plates standing round it, ribs, strips of light."""
        (x0, x1), (y0, y1), (z0, z1) = x, y, z
        w, d, h = x1 - x0, y1 - y0, z1 - z0
        for s, c in ((-1, x0), (1, x1)):
            self.box((c + s * t / 2, (y0 + y1) / 2, (z0 + z1) / 2), (t, d, h), wall, 0)
            for i in range(n):
                q = y0 + d * (i + .6) / n
                self.box((c - s * t * .6, q, (z0 + z1) / 2), (t * 1.2, d * .05, h * .98), floor, 0)
                if lamp and i < n - 1:
                    self.box((c - s * t * .2, q + d * .5 / n, z0 + h * .5), (t * .5, d * .28 / n, h * .55), lamp, 0)
        self.box(((x0 + x1) / 2, (y0 + y1) / 2, z0 - t / 2), (w, d, t), floor, 0)
        if roof:
            self.box(((x0 + x1) / 2, (y0 + y1) / 2, z1 + t / 2), (w + 2 * t, d, t), wall, 0)
        if back:
            self.box(((x0 + x1) / 2, y1 + t / 2, (z0 + z1) / 2), (w + 2 * t, t, h), wall, 0)
            if lamp:
                self.box(((x0 + x1) / 2, y1 - t * .3, z0 + h * .5), (w * .7, t * .5, h * .7), lamp, 0)

    # ---- sorting into pieces ------------------------------------------------------------------------------------------------------
    def _sort(self, lay=0, most=None):
        """The solids on joint number `lay` (0 = what stands still) as at most `most` pieces."""
        bm, most = self.bm, most or self.MOST
        bm.verts.ensure_lookup_table()
        solid = {}
        for f in bm.faces:
            v = f.verts[0]
            if v[self.lay] == lay:
                solid.setdefault(v[self.sol], []).append(f)
        loose = [v for v in bm.verts if not v.link_faces]
        info = {}
        for s, fs in solid.items():
            P = np.array([v.co[:] for v in {v for f in fs for v in f.verts}])
            info[s] = dict(P=P, lo=P.min(0), hi=P.max(0), area=sum(f.calc_area() for f in fs), faces=fs)
        total = sum(i["area"] for i in info.values())
        pieces = {}
        for s in info:
            if s in self.of and s not in self.lit:
                pieces.setdefault(self.of[s], []).append(s)
        free = sorted((s for s in info if s not in self.lit and s not in self.of), key=lambda s: -info[s]["area"])
        hosts = [s for i, s in enumerate(free) if i < 90 and (info[s]["area"] > total * .003 or i < 6)]
        for s in hosts:
            pieces[("p", s)] = [s]
        # small ones sit on the large one nearest to them
        small = [s for s in free if s not in set(hosts)]
        trees = []
        for name, ss in pieces.items():
            V, F = [], []
            for s in ss:
                for f in info[s]["faces"]:
                    F.append(list(range(len(V), len(V) + len(f.verts))))
                    V += [v.co.copy() for v in f.verts]
            trees.append((name, BVHTree.FromPolygons(V, F), np.min([info[s]["lo"] for s in ss], 0), np.max([info[s]["hi"] for s in ss], 0), sum(info[s]["area"] for s in ss)))
        for s in small:
            P = info[s]["P"]
            Q = [Vector(p) for p in P[:: max(1, len(P) // 6)][:7]] + [Vector(P.mean(0))]
            best = None
            for name, tree, lo, hi, area in trees:
                far = float(np.linalg.norm(np.maximum(0, np.maximum(lo - info[s]["hi"], info[s]["lo"] - hi))))
                if best and far > best[0]:
                    continue
                d = [tree.find_nearest(q)[3] for q in Q]
                d = float(np.mean([x if x is not None else 99 for x in d])) + area * 1e-5
                if best is None or d < best[0]:
                    best = (d, name)
            pieces[best[1]].append(s)

        def sums(ss):
            a = np.array([info[s]["area"] for s in ss])
            return float(a.sum()), (np.array([info[s]["P"].mean(0) for s in ss]) * a[:, None]).sum(0) / max(a.sum(), 1e-9)
        have = {n: sums(ss) for n, ss in pieces.items()}
        while len(have) > most:                          # the smallest joins its nearest neighbour
            auto = [n for n in have if isinstance(n, tuple)]
            if len(auto) < 2:
                break
            a = min(auto, key=lambda n: have[n][0])
            b = min((n for n in auto if n != a), key=lambda n: np.linalg.norm((have[n][1] - have[a][1]) * (1, 1, 1.6)))
            pieces[b] += pieces.pop(a)
            have.pop(a)
            have[b] = sums(pieces[b])
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
        return pieces, info

    def _way(self, name, P, how, a, b):
        """Keys of one piece's way to its place."""
        lo, hi, mid, k = P.min(0), P.max(0), (self.lo + self.hi) / 2, self.k
        h = hi[2] - lo[2]
        way = how.get("way") or ("rise" if lo[2] < self.lo.z + .04 * self.size.z and (hi - lo)[:2].max() > .55 * max(self.size.x, self.size.y) and h < .5 * self.size.z
                                 else {"grow": "grow", "blades": "fold", "panels": "slide"}[self.STYLE])
        low = P[P[:, 2] <= lo[2] + .12 * max(h, 1e-3)]
        foot = Vector(how["foot"]) if "foot" in how else Vector((*((low.min(0) + low.max(0)) / 2)[:2], lo[2]))
        c = Vector(P.mean(0))
        out = Vector((c.x - mid.x, c.y - mid.y, 0))
        far = out.length
        out = out.normalized() if far > .05 * max(self.size.x, self.size.y) else Vector()
        z, one, o = Vector((0, 0, 1)), Vector((1, 1, 1)), Vector()
        no = one * NO
        if way == "rise":
            m = -z * (h + .1 * k)
            return foot, [(0, m, 0, z, one), (a, m, 0, z, one), (b, o, 0, z, one)], way
        if way == "grow":
            d = b - a
            return foot, [(0, o, 0, z, no), (a, o, 0, z, no), (a + d * .45, o, 0, z, Vector((.55, .55, .5))), (a + d * .85, o, 0, z, Vector((.97, .97, 1.03))), (b, o, 0, z, one)], way
        if way == "fold":
            ax, t = (out.cross(z), -78 if h > .45 * (hi - lo)[:2].max() else -40) if out.length else (z, 120)
            ax, t = Vector(how.get("axis", ax)), how.get("turn", t)
            m = Vector(how.get("move", z * (.25 * k)))
            return foot, [(0, m, t, ax, no), (a, m, t, ax, no), (a + .16, m, t, ax, one * .96), (b, o, 0, ax, one)], way
        if way == "slide":
            high = (c.z - self.lo.z) / max(self.size.z, 1e-3)
            m = Vector(how.get("move", out * (1.9 * k) + z * ((.15 if out.length and high < .6 else 1.6) * k)))
            return foot, [(0, m, 0, z, no), (a, m, 0, z, no), (a + .14, m, 0, z, one), (a + (b - a) * .35, m, 0, z, one), (b, o, 0, z, one)], way
        m = Vector(how.get("move", z * 2 * k))                 # put
        t, ax = how.get("turn", 0), Vector(how.get("axis", (0, 0, 1)))
        return foot, [(0, m, t, ax, no), (a, m, t, ax, no), (a + .14, m, t, ax, one), (b, o, 0, ax, one)], "put"

    def _on_joints(self):
        """A skimmer or gun platform that is all on its old joints: each joint's solids as pieces that hang on that joint, so that it goes up in pieces too and still aims as one."""
        pieces, info, whose = {}, {}, {}
        area = {b: 0.0 for b in self.on_old}
        for f in self.bm.faces:
            b = self.bones[f.verts[0][self.lay]]
            if b in area:
                area[b] += f.calc_area()
        for b in self.on_old:
            p, i = self._sort(self.bones.index(b), max(2, round(self.MOST * area[b] / sum(area.values()))))
            info.update(i)
            for n, ss in p.items():
                if n in pieces:
                    raise ValueError(f"piece {n} lies on two joints")
                pieces[n], whose[n] = ss, b
        return pieces, info, whose

    def _construct(self):
        pieces, info = self._sort()
        whose = {}
        self.hang = not info and bool(self.on_old)
        if self.hang:
            pieces, info, whose = self._on_joints()
        B = self.stages.setdefault("build", {})
        P = {n: np.concatenate([info[s]["P"] for s in ss]) for n, ss in pieces.items()}
        auto = [n for n in pieces if "at" not in self.labels.get(n, {})]
        auto.sort(key=lambda n: (round((P[n][:, 2].min() - self.lo.z) / self.size.z * 5) * 2 + (P[n][:, 2].mean() - self.lo.z) / self.size.z * 2, -P[n][:, 1].mean()))
        sid, dur, ways = {}, .085, {}
        area = {n: sum(info[s]["area"] for s in ss) for n, ss in pieces.items()}
        total = sum(area.values())
        end = .84
        for n, ss in pieces.items():
            how = self.labels.get(n, {})
            if "at" in how:
                a, b = how["at"]
            else:
                i = auto.index(n)
                a = .01 + (end - dur - .01) * i / max(1, len(auto) - 1)
                b = a + dur * min(1.9, .75 + 9 * area[n] / total)
            foot, keys, way = self._way(n, P[n], how, a * BT, b * BT)
            name = n if isinstance(n, str) else f"piece{len(sid)}"
            ways.setdefault(way, 0); ways[way] += 1
            if name in self.movers:
                raise ValueError(f"{name} is a piece and a part")
            self.movers[name] = dict(pivot=foot, axis=Vector((0, 0, 1)), turns=0, bob=0.0, sway=0.0, seconds=0.0)
            self.bones.append(name)
            B[name] = (keys, True)
            if n in whose:
                self.parents[name] = whose[n]
            for s in ss:
                sid[s] = self.bones.index(name)
            ways[way + "_"] = name
        lit = sorted((s for s in info if s in self.lit), key=lambda s: info[s]["P"][:, 2].mean())
        n = min(4, len(lit))
        for i in range(n):                                     # what shines comes on last, from the ground up
            part = lit[len(lit) * i // n:len(lit) * (i + 1) // n]
            name, t = f"lights{i}", (.87 + .03 * i) * BT
            self.movers[name] = dict(pivot=Vector(np.concatenate([info[s]["P"] for s in part]).mean(0)), axis=Vector((0, 0, 1)), turns=0, bob=0.0, sway=0.0, seconds=0.0)
            self.bones.append(name)
            z = Vector((0, 0, 1))
            B[name] = ([(0, Vector(), 0, z, Vector((NO,) * 3)), (t, Vector(), 0, z, Vector((NO,) * 3)), (t + .05, Vector(), 0, z, Vector((1, 1, 1)))], True)
            for s in part:
                sid[s] = self.bones.index(name)
        for v in self.bm.verts:
            if v[self.lay] == 0 or self.hang and v[self.sol] in sid and self.bones[v[self.lay]] in self.on_old:
                v[self.lay] = sid[v[self.sol]]
        # what moves by itself, doors and what is stowed: there once the walls are
        for name, v in list(self.movers.items()):
            if name in B or name in self.parents:
                continue
            z, one = Vector((0, 0, 1)), Vector((1, 1, 1))
            at = (.90 if name in self.stow else .80) * BT
            lift = Vector() if name in self.stow or v.get("door") else z * (.9 * self.k)
            if name in self.arrive:
                d, a, b = self.arrive[name]
                B[name] = ([(0, Vector(d), 0, z, one * NO), (a * BT, Vector(d), 0, z, one * NO), (a * BT + .4, Vector(d) * .9, 0, z, one), (b * BT, Vector(), 0, z, one)], True)
                continue
            B[name] = ([(0, lift, 0, z, one * NO), (at, lift, 0, z, one * NO), (at + .14, lift, 0, z, one * (.99 if name in self.stow else 1)), (at + .9, Vector(), 0, z, one)], True)
        name = next(iter(B))
        B[name][0].append((BT, Vector(), 0.0, Vector((0, 0, 1)), Vector((1, 1, 1))))
        print("NEW pieces", len(pieces), {k: v for k, v in ways.items() if not k.endswith("_")}, "lights", n, "joints", len(self.movers))

    def prepare(self):
        """The pack's own additions."""

    # ---- the end --------------------------------------------------------------------------------------------------------------------
    def finish(self, tris=(2000, 45000), **k):
        self.prepare()
        old = {self.bones[v[self.lay]] for v in self.bm.verts} & set(self.old_bones)
        self.on_old = sorted(old)
        self._construct()
        for v in self.bm.verts:
            b = self.bones[v[self.lay]]
            if b in self.stow:                                  # built in full size, lies shrunk
                f, home, M = self.stow[b]
                c = M @ Vector((0, 0, 0))
                v.co = home + (v.co - c) * f
            v.co.x += v[self.lay] * 2.3e-5                      # the kit joins points in the same place, also of two pieces: one would pull the other's faces along
        if os.environ.get("Q") == "draft":
            self._bake = self._plain
        super().finish((tris[0], tris[1] + self.MORE), **k)
        self._own()

    def _plain(self, ob):
        """Q=draft: no pictures, every material in its flat colour, for a look at the movement."""
        for m in ob.data.materials:
            b = m.node_tree.nodes["Principled BSDF"]
            glow = b.inputs["Emission Strength"].default_value
            for l in list(m.node_tree.links):
                m.node_tree.links.remove(l)
            l = m.node_tree.links.new(b.outputs[0], m.node_tree.nodes["Material Output"].inputs[0])
            b.inputs["Base Color"].default_value = self.flat[m.name]
            b.inputs["Emission Color"].default_value = self.flat[m.name]
            b.inputs["Emission Strength"].default_value = glow

    def mat(self, name, base, *a, **k):
        super().mat(name, base, *a, **k)
        self.flat = getattr(self, "flat", {})
        self.flat[self.mats[-1].name] = srgb(base)

    def _bake(self, ob):
        """What is stowed is baked in full size and out of the way: shrunk it would get no picture of its own, in place its shadow would stay on the floor."""
        me = ob.data
        bone = np.empty(len(me.vertices), np.int32); me.attributes["bone"].data.foreach_get("value", bone)
        P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", P)
        Q = P.reshape(-1, 3).copy()
        for i, name in enumerate(self.stow):
            f, home, M = self.stow[name]
            if name in self.bones:
                sel = bone == self.bones.index(name)
                Q[sel] = (Q[sel] - np.array(home)) / f + np.array((60.0 + 25 * i, 400, 0))
        me.vertices.foreach_set("co", Q.ravel()); me.update()
        Kit._bake(self, ob)
        me.vertices.foreach_set("co", P); me.update()

    def _rig(self, ob, bone):
        if not self.on_old:
            return super()._rig(ob, bone)
        # the building's old skeleton with its clips, and the joints of the pieces beside it
        me, arm = ob.data, self.arm
        W = arm.matrix_world.copy()
        bpy.context.view_layer.objects.active = arm
        arm.hide_set(False)
        if arm.animation_data:
            arm.animation_data.action = None
        bpy.ops.object.mode_set(mode="EDIT")
        inv = W.inverted()
        for k, v in {STATIC: dict(pivot=Vector()), **self.movers}.items():
            e = arm.data.edit_bones.new(k)
            M = inv @ self.pose[self.parents[k]].inverted() if self.parents.get(k) in self.on_old else inv        # a piece that hangs on an old joint: in that one's rest pose
            e.head, e.tail = M @ v["pivot"], M @ (v["pivot"] + Vector((0, .5, 0)))
        for a, b in self.parents.items():
            arm.data.edit_bones[a].parent = arm.data.edit_bones[b]
        bpy.ops.object.mode_set(mode="OBJECT")
        for i, b in enumerate(self.bones):                      # out of the shown pose into the rest pose
            b = self.parents[b] if self.parents.get(b) in self.on_old else b
            if b in self.on_old:
                M = self.pose[b].inverted()
                for k in np.nonzero(bone == i)[0]:
                    me.vertices[int(k)].co = M @ me.vertices[int(k)].co
        acts = {c: a for c in self.clips for a in [next((a for a in bpy.data.actions if a.name.lower() == c.lower() or a.name.lower().startswith(c.lower() + "_" + arm.name.lower())), None)] if a}
        for a in list(bpy.data.actions):
            if a not in acts.values():
                bpy.data.actions.remove(a)
        for c, a in acts.items():
            a.name = c
        for t in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(t)
        fps = 30
        for name, parts in self.stages.items():
            self._stage_clip(arm, name, parts, fps, W)
            if name == "build":
                self._old_joints(arm, W, fps)
        doors = {k: v for k, v in self.movers.items() if v.get("door")}
        if doors:
            self._door_clip(arm, doors, fps)
        self.spins(arm, acts.get(self.idle) if self.idle else None, W)
        for i, b in enumerate(self.bones):
            g = ob.vertex_groups.new(name=b)
            g.add([int(k) for k in np.nonzero(bone == i)[0]], 1.0, "REPLACE")
        ob.parent = arm
        ob.matrix_parent_inverse = W.inverted()
        ob.modifiers.new("a", "ARMATURE").object = arm
        arm.animation_data.action = None
        for b in arm.pose.bones:
            b.matrix_basis = self.pose0.get(b.name, Matrix())
        print("RIG old", self.on_old, len(arm.data.bones), "bones, clips", [a.name for a in bpy.data.actions])

    def _old_joints(self, arm, W, fps):
        """While it goes up, everything on the old joints is one piece that is set down near the end, in the first pose of the idle clip."""
        act, N = arm.animation_data.action, round(BT * fps)
        tops = set()
        for b in self.on_old:
            pb = arm.pose.bones[b]
            while pb.parent:
                pb = pb.parent
            tops.add(pb.name)
        for n, m in self.pose0.items():
            arm.pose.bones[n].matrix_basis = m
        bpy.context.view_layer.update()
        at = {n: arm.pose.bones[n].matrix.copy() for n in tops}
        c = sum((self.pivot[b] for b in self.on_old), Vector()) / len(self.on_old)
        for n, m in self.pose0.items():
            pb = arm.pose.bones[n]
            loc, q, z = m.decompose()
            pb.rotation_mode = "QUATERNION"
            still = self.hang or n not in tops                       # the pieces hang on them: they wait in their place
            for f in ((0, N) if still else range(0, N + 1)):
                if not still:
                    t = f / N
                    u = min(1, max(0, (t - .70) / .09))
                    u = u * u * (3 - 2 * u)
                    size = NO if t < .69 else 1
                    M = T(0, 0, 2.2 * self.k * (1 - u)) @ Matrix.Translation(c) @ scale(size) @ Matrix.Translation(-c)
                    loc, q, z = (pb.bone.matrix_local.inverted() @ W.inverted() @ M @ W @ at[n]).decompose()
                pb.location, pb.rotation_quaternion, pb.scale = loc, q, z
                for path in ("location", "rotation_quaternion", "scale"):
                    pb.keyframe_insert(path, frame=f)
        for pb in arm.pose.bones:
            pb.matrix_basis = Matrix()

    def _stage_clip(self, arm, name, parts, fps, W=None):
        """As in the kit, but an armature may stand turned or scaled in the world, and a part may hang on another one."""
        act = bpy.data.actions.new(name)
        arm.animation_data.action = act
        N = max(2, round(max(k[-1][0] for k, _ in parts.values()) * fps))
        W3 = (W or arm.matrix_world).to_3x3()
        for b, (keys, ease) in parts.items():
            pb = arm.pose.bones[b]
            pb.rotation_mode = "QUATERNION"
            M = W3 @ pb.bone.matrix_local.to_3x3()
            if self.parents.get(b) in self.on_old:
                M = self.pose[self.parents[b]].to_3x3() @ M
            R = M.inverted()
            Mn = Matrix([c.normalized() for c in M.transposed()]).transposed()      # directions only
            last = None
            for f in range(N + 1):
                s = f / fps
                i = next((i for i, k in enumerate(keys) if k[0] >= s - 1e-6), len(keys) - 1)
                a, c = keys[max(0, i - 1)], keys[i]
                u = 1.0 if c[0] <= a[0] else min(1.0, max(0.0, (s - a[0]) / (c[0] - a[0])))
                if ease:
                    u = u * u * (3 - 2 * u)
                q = Matrix.Rotation(radians(a[2] + (c[2] - a[2]) * u), 3, (Mn.transposed() @ Vector(c[3] if c[2] else a[3])).normalized()).to_quaternion()
                if last is not None and q.dot(last) < 0:
                    q.negate()
                last = q.copy()
                z = a[4].lerp(c[4], u)
                pb.rotation_quaternion, pb.location = q, R @ a[1].lerp(c[1], u)
                pb.scale = [max(1e-3, abs(sum(Mn[r][j] * z[r] * Mn[r][j] for r in range(3)))) for j in range(3)]
                for path in ("rotation_quaternion", "location", "scale"):
                    pb.keyframe_insert(path, frame=f)
            pb.rotation_quaternion, pb.location, pb.scale = (1, 0, 0, 0), (0, 0, 0), (1, 1, 1)
        if name not in self.clips:
            self.clips.append(name)

    def spins(self, arm, act, W):
        """Own turning parts in the idle clip of a building that keeps its old joints."""
        todo = {k: v for k, v in self.movers.items() if v["turns"] or v["bob"] or v["sway"]}
        if not todo:
            return
        if act is None:
            act = bpy.data.actions.new("idle_own")
            self.clips.append("idle_own")
            N = int(max(v["seconds"] for v in todo.values()) * 30)
        else:
            N = int(act.frame_range[1])
        arm.animation_data.action = act
        slots = [s for s in act.slots if s.name_display == arm.name] or list(act.slots)
        if slots:
            arm.animation_data.action_slot = slots[0]
        for k, v in todo.items():
            pb = arm.pose.bones[k]
            pb.rotation_mode = "QUATERNION"
            R = (W.to_3x3() @ pb.bone.matrix_local.to_3x3()).inverted()
            ax = (R @ v["axis"]).normalized()
            n = max(1, round(v["turns"] * N / 30 / max(v["seconds"], .1))) if v["turns"] else 0
            for f in sorted(set(range(0, N, max(1, N // (12 * max(n, 1))))) | {N}):
                t = f / N
                pb.rotation_quaternion = Matrix.Rotation(2 * pi * n * t + radians(v["sway"]) * sin(2 * pi * t), 3, ax).to_quaternion()
                pb.location = R @ Vector((0, 0, v["bob"] * .5 * sin(2 * pi * t)))
                pb.keyframe_insert("rotation_quaternion", frame=f)
                pb.keyframe_insert("location", frame=f)
            pb.rotation_quaternion, pb.location = (1, 0, 0, 0), (0, 0, 0)

    def _own_clip(self, arm):
        if self.parents:
            bpy.ops.object.mode_set(mode="EDIT")
            for a, b in self.parents.items():
                arm.data.edit_bones[a].parent = arm.data.edit_bones[b]
            bpy.ops.object.mode_set(mode="OBJECT")
        super()._own_clip(arm)
        if any(v["turns"] or v["bob"] or v["sway"] for v in self.movers.values()):
            return
        for a in [a for a in bpy.data.actions if a.name not in self.stages and a.name != "door"]:      # an idle clip in which nothing moves
            self.clips = [c for c in self.clips if c != a.name]
            bpy.data.actions.remove(a)

    def _own(self):
        """Blender writes every joint into every clip. The plugin lays all that are not at rest over the idle pose, so a clip may hold only what it moves."""
        glb = f"{self.out}/{self.model}.glb"
        b = open(glb, "rb").read()
        n, = struct.unpack_from("<I", b, 12)
        g, rest = json.loads(b[20:20 + n]), b[20 + n:]

        def changes(a, c):
            x = g["accessors"][a["samplers"][c["sampler"]]["output"]]
            v, w = g["bufferViews"][x["bufferView"]], {"VEC3": 3, "VEC4": 4}[x["type"]]
            q = np.frombuffer(rest, "<f4", x["count"] * w, 8 + v.get("byteOffset", 0) + x.get("byteOffset", 0)).reshape(-1, w)
            return q
        own = {}
        names = [x.get("name") for x in g["nodes"]]
        for a in list(g.get("animations", [])):
            if a["name"] not in LAYS:
                continue
            keep = {names.index(k) for k in (self.stages.get(a["name"]) or {k: 0 for k, v in self.movers.items() if v.get("door")}) if k in names}
            if a["name"] == "door":
                keep |= {names.index(k) for k, v in self.movers.items() if v.get("door") and k in names}
            a["channels"] = [c for c in a["channels"] if c["target"]["node"] in keep]
            own[a["name"]] = len(keep)
            if not a["channels"]:
                g["animations"].remove(a)
        j = json.dumps(g, separators=(",", ":")).encode()
        j += b" " * (-len(j) % 4)
        with open(glb, "wb") as f:
            f.write(b[:8] + struct.pack("<II", 20 + len(j) + len(rest), len(j)) + b"JSON" + j + rest)
        print("NEW clips", [a["name"] for a in g.get("animations", [])], "joints moved", own)
