"""Construction, work and a door for a building that is already made, without touching its recipe (docs/building-doors.md).

    blender -b --python tools/remake/addstages.py -- <recipe.py> <stages.py>          (tools/remake/addstages.sh does it)

The recipe runs as always; where it calls K.finish(), the function stages.py names for that model in MODELS gets a Stager S first. That one cuts a hall into the
finished body (S.hall), takes the gate the building has, or a piece of its wall, as the leaves (S.leaves), adds what shines at work (S.panes, S.lampbar, S.beacon ...)
and S.done() splits everything else into pieces that are set down one after the other. All of it on the geometry as it is, so the finished, idle building looks as before.

Q=draft: no bake, plain colours, for a look at the shapes within a minute. Measures: the model's own units; S.m(metres in the game) converts. The front, where units
walk out, is -y."""
import json
import os
import sys

from kit import *
import kit as _kit

BT, NO, WT = 12.0, .001, 4.0                                   # seconds of "build"; the size of what is not there; seconds of the loops "work" and "study"
UP = rx(90)                                                    # outline (x, z) of a wall frame, pulled out of the wall
SIDE = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # outline (outwards, z), pulled across
DRAFT = os.environ.get("Q") == "draft"
COLOUR = {}                                                    # material -> (base, glow), for the draft


def _mat(self, name, base, *a, **k):
    COLOUR[name] = (base, k.get("glow", 0.0))
    return _old_mat(self, name, base, *a, **k)


_old_mat, Kit.mat = Kit.mat, _mat


def port(w, h, c, foot=0.0):
    """Door outline from the floor up, counter-clockwise: straight jambs, 45-degree shoulders."""
    if c <= 0:                                                  # (no side without length: cut() takes its planes from the sides)
        return [(-w / 2, foot), (w / 2, foot), (w / 2, h), (-w / 2, h)]
    return [(-w / 2, foot), (w / 2, foot), (w / 2, h - c), (w / 2 - c, h), (-w / 2 + c, h), (-w / 2, h - c)]


def pointed(w, h, spring, foot=0.0, n=4):
    """The same with a pointed arch."""
    a, r = w / 2, h - spring
    R = (a * a + r * r) / (2 * a)
    end = math.acos(max(-1, min(1, (a - R) / R)))
    L = [(-a + R + R * cos(pi + (end - pi) * i / n), spring + R * sin(pi + (end - pi) * i / n)) for i in range(n + 1)]
    return [(-a, foot), (a, foot)] + [(-x, z) for x, z in L] + [(x, z) for x, z in L[-2::-1]]


class Stager:
    def __init__(self, K, height):
        self.K, self.bm, self.M = K, K.bm, height / K.size.z
        self.g = 0.0                                            # the ground: the game puts z = 0 of a model there, and several foundations reach metres below it
        K.clean, K.childs, self.paths, self.ghosts, self.dark, self.rules = True, {}, {}, set(), set(), []
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        K._turn_out(bm)
        self.seen = bm.faces.layers.int.new("seen")             # 1 = its normal is right
        self.fix()
        self._own_aim()
        K._own_clip = self._own_clip
        for n, base, glow in (("st_warm", (255, 176, 84), 1.0), ("st_heart", (255, 226, 160), 1.0), ("st_cold", (104, 214, 232), 1.0), ("st_red", (255, 40, 16), 1.0),
                              ("st_flood", (255, 246, 226), 1.0)):
            K.mat(n, base, low=tuple(.86 * c for c in base), rough=.4, bump=0, glow=glow, dirt=0, wear=0)
        K.mat("st_dark", (44, 42, 42), high=(80, 78, 76), rough=.6, bump=.1)
        K.mat("st_steel", (122, 124, 126), high=(190, 192, 194), rough=.4, metal=.4, bump=.1)
        K.mat("st_wood", (112, 84, 54), low=(80, 58, 36), high=(150, 120, 84), rough=.8, scale=3)

    def m(self, v):
        return v / self.M

    def fix(self, faces=None):
        for f in faces if faces is not None else self.bm.faces:
            f[self.seen] = 1

    def inside(self, name, base, high=None):
        """Colour of a hall's inner walls: a little light of its own, since no lamp of ours reaches in there."""
        self.K.mat(name, base, high=high or tuple(min(255, 1.3 * c) for c in base), rough=.7, bump=.2, glow=.06, dirt=.5, wear=.6)

    # ---- the old skeleton of a gun ---------------------------------------------------------------------------------------------------
    def _own_aim(self):
        """Joints of the old model that carry parts become joints of our own with the same names, places and idle movement, so that pieces can be added."""
        K = self.K
        used = [b for b in K.bones[1:] if b in K.old_bones and b not in K.movers]
        if not used:
            return
        arm, act = K.arm, K.arm.animation_data.action if K.arm.animation_data else None
        a, b = (int(x) for x in act.frame_range) if act else (0, 1)
        fps = K.S.render.fps
        up = lambda n: next((p.name for p in arm.data.bones[n].parent_recursive if p.name in used), None)
        W, F = arm.matrix_world, {n: [] for n in used}
        for f in range(a, b + 1):
            K.S.frame_set(f)
            for n in used:
                F[n].append(W @ arm.pose.bones[n].matrix)
        for n in used:
            K.movers[n] = dict(pivot=K.pivot[n].copy(), axis=Vector((0, 0, 1)), turns=0, bob=0.0, sway=0.0, seconds=max(1.0, (b - a) / fps))
            if up(n):
                K.childs[n] = up(n)
        D = {n: [x @ F[n][0].inverted() for x in F[n]] for n in used}
        for n in used:
            p = K.childs.get(n)
            self.paths[n] = [(D[p][i].inverted() if p else Matrix()) @ D[n][i] for i in range(b - a + 1)]
        K.aim = []
        print("NEW joints of the old skeleton kept:", used, K.childs, f"{(b - a) / fps:.1f} s")

    def _own_clip(self, arm):
        K = self.K
        if K.childs:
            bpy.ops.object.mode_set(mode="EDIT")
            for a, b in K.childs.items():
                arm.data.edit_bones[a].parent = arm.data.edit_bones[b]
            bpy.ops.object.mode_set(mode="OBJECT")
        type(K)._own_clip(K, arm)                               # the idle clip is made last and still on
        N = int(max([v["seconds"] for v in K.movers.values() if not v.get("door")] + [1.0]) * 30)
        for n, P in self.paths.items():
            pb, last = arm.pose.bones[n], None
            pb.rotation_mode = "QUATERNION"
            rest = pb.bone.matrix_local
            for f in sorted(set(list(range(0, N, max(1, N // 48))) + [N])):
                loc, q, _ = (rest.inverted() @ P[min(len(P) - 1, round(f / N * (len(P) - 1)))] @ rest).decompose()
                if last is not None and q.dot(last) < 0:
                    q.negate()
                last = q.copy()
                pb.location, pb.rotation_quaternion = loc, q
                pb.keyframe_insert("rotation_quaternion", frame=f)
                pb.keyframe_insert("location", frame=f)
        pb = arm.pose.bones[next(n for n in K.movers if n.startswith("st_"))]
        for f in (0, N):                                        # (an idle clip without a key is not written at all)
            pb.keyframe_insert("location", frame=f)
        for n in self.ghosts | self.dark:                       # only there while it goes up, or while it works
            pb = arm.pose.bones[n]
            pb.scale = (NO,) * 3
            for f in (0, N):
                pb.keyframe_insert("scale", frame=f)

    # ---- the body ---------------------------------------------------------------------------------------------------------------------
    def move(self, M):
        """Everything made so far, turned, shifted or stretched."""
        bmesh.ops.transform(self.bm, matrix=M, verts=self.bm.verts)
        R = M.to_3x3()
        for v in self.K.movers.values():
            v["pivot"], v["axis"] = M @ v["pivot"], (R @ v["axis"]).normalized()

    def name(self, v):
        return self.K.bones[v[self.K.lay]]

    def joint(self, name):
        if name not in self.K.bones:
            self.K.bones.append(name)
        return self.K.bones.index(name)

    def part(self, name, pivot=(0, 0, 0)):
        """A piece that only stage clips move; pivot in the world."""
        self.K.movers[name] = dict(pivot=Vector(pivot), axis=Vector((0, 0, 1)), turns=0, bob=0.0, sway=0.0, seconds=0.0)
        return name

    def key(self, clip, name, *keys, ease=True):
        """keys = (second, dict(move, turn, axis, size)) in the world's axes."""
        with self.K.at(self.K._m.inverted()):
            self.K.key(clip, name, *keys, ease=ease)

    def cut(self, poly, y0, y1, only=None):
        """Cuts all faces along the sides of a prism (convex outline (x, z), from y0 in front to y1 behind) and returns those inside."""
        xs, zs = [p[0] for p in poly], [p[1] for p in poly]
        lo, hi = Vector((min(xs), y0, min(zs))), Vector((max(xs), y1, max(zs)))
        F = []
        for f in self.bm.faces:
            P = [v.co for v in f.verts]
            if all(max(p[i] for p in P) > lo[i] and min(p[i] for p in P) < hi[i] for i in range(3)) and self.K.bones[f.verts[0][self.K.lay]] == STATIC and (only is None or only(f)):
                F.append(f)
        c = Vector((sum(xs) / len(xs), sum(zs) / len(zs)))
        planes = [(Vector((0, y0, 0)), Vector((0, -1, 0))), (Vector((0, y1, 0)), Vector((0, 1, 0)))]
        for i in range(len(poly)):
            a, b = Vector(poly[i]), Vector(poly[(i + 1) % len(poly)])
            n = Vector((b.y - a.y, a.x - b.x)).normalized()
            if n.dot(a - c) < 0:
                n = -n
            planes.append((Vector((a.x, 0, a.y)), Vector((n.x, 0, n.y))))
        for co, no in planes:
            g = set(F)
            for f in F:
                g.update(f.edges); g.update(f.verts)
            r = bmesh.ops.bisect_plane(self.bm, geom=list(g), dist=1e-5, plane_co=co, plane_no=no)
            F = list({x for x in r["geom"] if isinstance(x, bmesh.types.BMFace)})
        return [f for f in F if all((f.calc_center_median() - co).dot(no) < 1e-6 for co, no in planes)]

    def clear(self, poly, y0, y1, only=None):
        """What stands in there is gone."""
        bmesh.ops.delete(self.bm, geom=self.cut(poly, y0, y1, only), context="FACES")
        bmesh.ops.delete(self.bm, geom=[v for v in self.bm.verts if not v.link_faces], context="VERTS")

    def take(self, faces, bone):
        """These faces follow a joint from now on, loose from the rest."""
        if not faces:
            return
        faces = [x for x in bmesh.ops.split(self.bm, geom=list(faces))["geom"] if isinstance(x, bmesh.types.BMFace)]
        b = self.joint(bone)
        for f in faces:
            for v in f.verts:
                v[self.K.lay] = b

    def leaves(self, poly, y0, y1, how="swing", seconds=.7, back="st_dark", away=None, name="leaf", thick=None, at=(0.0, 1.0), drop=None):
        """What stands in the front of an opening (y0 to y1) becomes its leaves, each with a back of its own:
        swing = two, inwards on their outer front edges, so that what sticks out of them goes into the wall; sink = one, into the ground; slide = two, to the sides by `away`; lift = one, up by `away`; fall = one, outwards about its lower edge."""
        K, xs, zs = self.K, [p[0] for p in poly], [p[1] for p in poly]
        t = thick or self.m(.25)
        two = how in ("swing", "slide", "swingout")
        F = self.cut(poly, y0, y1)
        if two:
            g = set(F)
            for f in F:
                g.update(f.edges); g.update(f.verts)
            r = bmesh.ops.bisect_plane(self.bm, geom=list(g), dist=1e-5, plane_co=(0, 0, 0), plane_no=(1, 0, 0))
            F = [x for x in r["geom"] if isinstance(x, bmesh.types.BMFace)]
        for s in (-1, 1) if two else (0,):
            n = f"{name}{'lr'[s > 0]}" if two else name
            h, z0 = max(zs) - min(zs), min(zs)
            mid = (y0 + y1) / 2
            if how == "swing":
                K.door(n, (s * max(xs), y0, z0), turn=s * -90, at=at, seconds=seconds)
            elif how == "swingout":
                K.door(n, (s * max(xs), y0, z0), turn=s * 100, at=at, seconds=seconds)
            elif how == "slide":
                K.door(n, (0, mid, z0), move=(s * (away or max(xs)), 0, 0), at=at, seconds=seconds)
            elif how == "lift":
                K.door(n, (0, mid, z0), move=(0, 0, away or h), at=at, seconds=seconds)
            elif how == "fall":
                K.door(n, (0, y1, z0), turn=90 - (drop or 0), axis=(1, 0, 0), at=at, seconds=seconds)
            else:
                K.door(n, (0, mid, z0), move=(0, 0, -(away or h + self.m(.7))), at=at, seconds=seconds)
            print("GATE", n, len(F), "faces")
            if len(F) < 20:
                raise RuntimeError(f"{n}: next to nothing stands there, is the gate elsewhere?")
            self.take([f for f in F if f.is_valid and (not two or (f.calc_center_median().x > 0) == (s > 0))], n)
            e = self.m(.03)
            P = [(x, z) for x, z in poly]
            if two:                                             # the half of the outline
                P = clip(P, (-s, 0), -e / 2)
            with K.on(n), K.at(T(0, y1, 0), UP):
                K.prism(P, 0, t, back, 0)
            self.key("build", n, (0, dict(move=(0, -self.m(2.5), 0), size=NO)), (.89 * BT, dict(move=(0, -self.m(2.5), 0), size=NO)), (.89 * BT + .14, dict(move=(0, -self.m(2.5), 0))), (.925 * BT, {}))

    def hall(self, poly, y0, y1, wall="st_wall", floor="st_floor", lamp="st_warm", ribs=3, t=None, top=True, lit=True):
        """Lining of an opening cut before: walls and roof from y0 to y1, a back wall, ribs, a row of lamps on each side."""
        K, t = self.K, t or self.m(.22)
        zf, c = poly[0][1], Vector((0, sum(p[1] for p in poly) / len(poly)))
        out = list(poly[1:]) + [poly[0]]                         # right foot, up and over, left foot
        if not top:
            zt = max(p[1] for p in poly)
        inn = inset(poly, t)
        inn = [Vector((p.x, p.y)) for p in inn]
        inn[0].y = inn[1].y = zf
        inn = inn[1:] + [inn[0]]
        n = len(out)
        for i in range(n - 1):                                   # one slab for every side
            a, b, c_, d = out[i], out[i + 1], inn[i + 1], inn[i]
            if not top and abs(a[1] - zt) < 1e-6 and abs(b[1] - zt) < 1e-6:
                continue
            K.loft([[(p[0], y, p[1]) for p in (a, b, c_, d)] for y in (y0, y1)], wall)
        w = max(p[0] for p in poly)
        K.box((0, y1, (zf + max(p[1] for p in poly)) / 2), (2 * w, t, max(p[1] for p in poly) - zf), "st_dark", 0)
        for k in range(ribs):
            y = y0 + (y1 - y0) * (k + .5) / ribs
            for i in range(n - 1):
                a, b = Vector(inn[i]), Vector(inn[i + 1])
                if not top and abs(a[1] - b[1]) < 1e-6:
                    continue
                q = (a + b) / 2
                u = (c - q).normalized() * t * .55
                K.loft([[(p.x, yy, p.y) for p in (a, b, b + u, a + u)] for yy in (y - t * .6, y + t * .6)], floor)
        if lit:
            side = [p for p in inn if p.x > 0]
            zs = zf + (max(p.y for p in side) - zf) * .55
            for s in (-1, 1):
                for k in range(ribs + 1):
                    y = y0 + (y1 - y0) * (k + .0 + .02) / ribs if k == 0 else y0 + (y1 - y0) * k / ribs - .02
                    if 0 < k < ribs:
                        K.box((s * (w - t * 1.15), y, zs), (t * .3, (y1 - y0) / ribs * .45, self.m(.35)), lamp, 0)

    def ground(self, w, z, y0, y1, ramp=None, mat="st_floor", below=None, tread="st_steel", n=8):
        """Floor of the hall at height z from y1 (behind) to y0 (front), then a ramp down to the ground at y = ramp."""
        K, lo = self.K, self.K.lo.z if below is None else below
        P = [(-y1, lo), (-y1, z), (-y0, z)] + ([(-ramp, self.g + self.m(.03)), (-ramp, lo)] if ramp is not None else [(-y0, lo)])
        K.loft([[(x, -a, b) for a, b in P] for x in (-w / 2, w / 2)], mat)
        if ramp is not None:
            g = self.g
            sl = degrees(atan2(z - g, y0 - ramp))
            for i in range(n):
                u = (i + .5) / n
                K.box((0, y0 + (ramp - y0) * u, z + (g - z) * u + self.m(.03)), (w * .94, self.m(.14), self.m(.07)), tread, 0, rot=rx(sl))

    def rect(self, poly):
        """Outline in metres above the ground -> the model's units."""
        return [(self.m(x), self.g + self.m(z)) for x, z in poly]

    def gate(self, poly, front, face, back, hall, floor=.35, step=None, how="sink", seconds=.7, roof=True, wall="st_wall", fl="st_floor", ramp=None, ribs=3, leaf=None, ground=True, lamp="st_warm", jamb=None, top=None):
        """A gate through what is there, in metres of the game above the ground: poly = opening (x, z); front = where the steps before it begin, face = the front of the
        leaves, back = their back, hall = back wall of the hall (all y). step = height up to which steps and plinth before the gate are a block of their own that sinks.
        top = height of the hall's walls, where the opening goes through the roof."""
        m, P = self.m, self.rect(poly)
        xs, zs = [p[0] for p in poly], [p[1] for p in poly]
        if step:
            low = self.rect([(min(xs), min(zs)), (max(xs), min(zs)), (max(xs), step), (min(xs), step)])
            self.leaves(low, m(front), m(back), "sink", seconds, name="step", thick=m(.2), away=m(step + .6))
            P = self.cut_below(P, self.g + m(step))
        print("GATE leaf and steps")
        self.leaves(P, m(front if not step else face), m(back), how, seconds, name="leaf", thick=leaf and m(leaf))
        self.clear(self.rect(poly), m(back), m(hall))
        Q = self.rect(poly)
        if top:
            Q = [(x, min(z, self.g + m(top))) for x, z in Q]
            zs = [q[1] for q in Q]
        if jamb is not None:                                    # what was cut open beside the leaves is closed by a frame outside the opening
            a = [Vector(p) for p in Q[1:] + Q[:1]]
            b = [Vector((p.x, p.y)) for p in inset(Q, -m(.2))]
            b = b[1:] + b[:1]
            b[0].y = b[-1].y = a[0].y
            zt = max(zs)
            for i in range(len(a) - 1):
                if roof or not (abs(a[i].y - zt) < 1e-6 and abs(a[i + 1].y - zt) < 1e-6):
                    self.K.loft([[(p.x, y, p.y) for p in (a[i + 1], a[i], b[i], b[i + 1])] for y in (m(jamb), m(back))], wall)
        self.hall(Q, m(back), m(hall), wall, fl, lamp, ribs, top=roof)
        if ground:
            g = self.g + m(floor)
            self.ground(2 * m(max(xs)) * .995, g, m(front if ramp is None else ramp[0]), m(hall), None if ramp is None else m(ramp[1]), fl)

    @staticmethod
    def cut_below(P, z):
        return clip(P, (0, -1), -z)

    def hatches(self, w, y0, y1, z0, z1, turn=97, at=(0.0, 1.0), seconds=.8, back="st_dark", name="hatch"):
        """The roof over a hall, from y0 to y1 and w wide (model units), opens upwards in two halves hinged at its sides."""
        K, t = self.K, self.m(.2)
        for s in (-1, 1):
            n = f"{name}{'lr'[s > 0]}"
            P = [(min(0, s * w / 2), z0), (max(0, s * w / 2), z0), (max(0, s * w / 2), z1), (min(0, s * w / 2), z1)]
            F = self.cut(P, y0, y1)
            zt = max([v.co.z for f in F for v in f.verts] + [z0])
            K.door(n, (s * w / 2, (y0 + y1) / 2, z0), turn=s * turn, axis=(0, 1, 0), at=at, seconds=seconds)
            self.take(F, n)
            e = self.m(.04)
            with K.on(n):
                K.box((s * w / 4, (y0 + y1) / 2, z0 + t / 2), (w / 2 - e, y1 - y0 - e, t), back, 0)
                for k in range(5):
                    K.box((s * w / 4, y0 + (y1 - y0) * (k + .5) / 5, z0 - t * .3), (w / 2 - 4 * e, t * 1.5, t), "st_steel", 0)
            up = dict(move=(0, 0, self.m(3)), size=NO)
            self.key("build", n, (0, up), (.84 * BT, up), (.84 * BT + .14, dict(move=(0, 0, self.m(3)))), (.90 * BT, {}))
            print("GATE roof", n, len(F), "faces, top", round((zt - self.g) * self.M, 2))

    # ---- light and movement at work ---------------------------------------------------------------------------------------------------------
    def panes(self, mats, name="pane", d=.12, out=.10, work="st_warm", heart="st_heart", study="st_cold", dirs=8, only=None, flicker=True, biggest=40):
        """Light behind glass: copies of the glass faces lie d metres behind them and come out through the glass while something is made (all of them, with a flickering
        heart) or studied (every second side by turns)."""
        K, bm = self.K, self.bm
        d, out = self.m(d), self.m(out)
        glass = {K.mi(x) for x in mats if x in K.mat_index}
        F = {f for f in bm.faces if f.material_index in glass and K.bones[f.verts[0][K.lay]] == STATIC and (only is None or only(f.calc_center_median(), f.normal))}
        G = {}
        todo = set(F)
        while todo:
            q, patch = [todo.pop()], []
            while q:
                f = q.pop(); patch.append(f)
                for e in f.edges:
                    for g in e.link_faces:
                        if g in todo and g.normal.dot(f.normal) > .7:
                            todo.discard(g); q.append(g)
            n = sum((f.normal * f.calc_area() for f in patch), Vector())
            if n.length < self.m(.25) * self.m(.25):
                continue
            n.normalize()
            a = "up" if n.z > .8 else int(round(degrees(atan2(n.y, n.x)) / (360 / dirs))) % dirs
            G.setdefault(a, []).append((patch, n))
        rng = random.Random(4)
        count = 0
        for g, (a, L) in enumerate(sorted(G.items(), key=str)):
            n = sum((x for _, x in L), Vector()).normalized()
            for kind, mat, k, back in (("w", work, 1.0, 1.0), ("h", heart, .62, 1.04), ("s", study, .94, 1.08)):
                if not mat:
                    continue
                p = self.part(f"{name}_{kind}{g}", sum((f.calc_center_median() for q, _ in L for f in q), Vector()) / sum(len(q) for q, _ in L))
                self.dark.add(p)
                up = n * d * back
                V = []
                for patch, _ in L:
                    vs = list({v for f in patch for v in f.verts})
                    c = sum((v.co for v in vs), Vector()) / len(vs)
                    at = {v: i for i, v in enumerate(vs)}
                    n0 = len(bm.faces)
                    with K.at(K._m.inverted()), K.on(p):
                        K.emit([c + (v.co - c) * k - up for v in vs], [[at[v] for v in f.verts] for f in patch], mat, False)
                    bm.faces.ensure_lookup_table()
                    self.fix(bm.faces[n0:]); count += len(patch)
                if kind == "w":
                    self.key("work", p, (0, dict(move=up + n * out)), (WT, dict(move=up + n * out)))
                elif kind == "h":
                    on, off = dict(move=up + n * out * 1.8), dict(size=NO)
                    s, keys, t = True, [(0, on)], 0
                    while flicker:
                        t += rng.uniform(.25, .7)
                        if t > WT - .4:
                            break
                        keys += [(t, on if s else off), (t + .07, off if s else on)]; s = not s
                    self.key("work", p, *keys, (WT - .1, on if s else off), (WT, on))
                else:
                    on, off, h = dict(move=up + n * out), dict(size=NO), WT / 2
                    self.key("study", p, *([(0, on), (h - .1, on), (h, off), (WT - .1, off), (WT, on)] if g % 2 else [(0, off), (h - .1, off), (h, on), (WT - .1, on), (WT, off)]))
        print("NEW panes", name, {str(a): len(L) for a, L in G.items()}, count, "faces")
        return len(G)

    def lampbar(self, M, w=1.0, h=2.1, n=5, body="st_dark", rim="st_steel", lamp="st_red", name="bar", d=.9):
        """Console on the ground (wall frame M, its back at y = 0, metres), tilted to who looks down on it; its lamps fill with the progress of what is made."""
        K, s = self.K, 1 / self.M
        with K.at(M, scale(s)):
            P = [(0, 0), (d, 0), (d, h * .42), (d * .2, h), (0, h)]
            with K.at(SIDE):
                K.loft([[(y, z, x) for y, z in P] for x in (-w / 2, w / 2)], body)
            a, b = Vector((0, -d, h * .42)), Vector((0, -d * .2, h))
            H = (b - a).length * .94
            with K.at(Matrix.Translation((a + b) / 2), rx(degrees(atan2(b.z - a.z, b.y - a.y)))):
                K.box((0, 0, .03), (w * .92, H, .08), rim, 0)
                p = H * .94 / n
                for k in range(n):
                    K.box((0, -H * .47 + (k + .5) * p, .06), (w * .78, p * .74, .06), "st_dark", 0)
                    c = (0, -H * .47 + (k + .5) * p, -.08)
                    q = K.part(f"{name}{k}", c)
                    on = dict(move=(0, 0, .19))
                    K.key("make", q, (0, {}), (k + .9, {}), (k + 1, on), (n, on), ease=False)
                    with K.on(q):
                        K.box(c, (w * .74, p * .70, .05), lamp, 0)

    def candles(self, M, n=5, name="cand", tray="gold", wax=(216, 204, 176), size=1.0, study=False):
        """Candle bank on the ground (wall frame, metres): one flame after the other with the progress of what is made; study = all of them while something is studied."""
        K, s = self.K, size / self.M
        if "st_wax" not in K.mat_index:
            K.mat("st_wax", wax, high=(240, 232, 210), rough=.6, bump=.1, dirt=.5)
        with K.at(M, scale(s)):
            K.box((0, -.55, .35), (2.7, 1.5, .7), tray, .06)
            K.box((0, -.22, .75), (2.5, .72, .5), tray, .05)
            H = [1.15, 1.5, 1.85, 1.45, 1.2]
            for k in range(n):
                x, back = (k - (n - 1) / 2) * .52, k % 2
                y, z0 = (-.3, 1.0) if back else (-.92, .68)
                z = z0 + H[k % 5] * (.85 if back else .7)
                K.cyl((x, y, z0 - .05), (x, y, z), .18, "st_wax", r2=.16, n=7, bevel=0)
                q = K.part(f"{name}{k}", (x, y, z))
                up = dict(move=(0, 0, 1.0))
                K.key("make", q, (0, {}), (k + .7, {}), (k + 1, up), (n, up), ease=False)
                if study:
                    K.key("study", q, *[(WT * i / 8, dict(move=(0, 0, 1.0 + .06 * ((i * (k + 2)) % 3 - 1)))) for i in range(9)])
                with K.on(q), K.at(T(x, y, z - 1.0)):
                    K.revolve([(.003, 0), (.13, .16), (.15, .30), (.09, .55), (.003, .86)], "st_heart", 6)

    def beacon(self, p, r=.5, name="beacon", lamp="st_red", turns=2, foot="st_steel"):
        """Warning lamp on a roof (place in metres of the model's axes / world units given in model units): a light that runs round under a cap while something is made."""
        K, s = self.K, 1 / self.M
        with K.at(T(*p), scale(s)):
            K.revolve([(r * 1.1, -.5), (r * 1.1, .42), (r * .9, .5), (r * .3, .5)], foot, 8)
            K.revolve([(r * .16, .45), (r * .16, 1.28)], foot, 5)
            K.revolve([(r * .95, 1.22), (r * .95, 1.32), (r * .4, 1.55), (.01, 1.6)], foot, 8)
            q = K.part(name, (0, 0, 0))
            up = (0, 0, .78)
            K.key("work", q, (0, dict(move=up)), *[(WT * i / 8, dict(move=up, turn=360 * turns * i / 8)) for i in range(1, 9)], ease=False)
            K.key("study", q, (0, dict(move=up)), *[(WT * i / 8, dict(move=up, turn=360 * i / 8)) for i in range(1, 9)], ease=False)
            with K.on(q):                                       # two thirds of a drum
                K.revolve([(r * .2, -.30), (r * .84, -.28), (r * .84, .38), (r * .2, .40), (r * .2, -.30)], lamp, 8, arc=220, caps=False)

    def flood(self, p, to, size=1.1, name="flood", post=None):
        """Flood light: a dark lens that shines while something is made. p, to = places in model units."""
        K, s = self.K, 1 / self.M
        with K.at(aim(p, to), scale(s)):
            K.box((0, 0, -.15), (size, size * .7, .5), "st_steel", .05)
            K.box((0, 0, .12), (size * .86, size * .56, .06), "st_dark", 0)
            q = K.part(name, (0, 0, 0))
            K.key("work", q, (0, dict(move=(0, 0, .2))), (WT, dict(move=(0, 0, .2))))
            with K.on(q):
                K.box((0, 0, -.01), (size * .8, size * .5, .05), "st_flood", 0)
        if post:
            K.cyl((p[0], p[1], post), p, self.m(.1), "st_steel", n=6, bevel=0)

    def censer(self, p, L=2.2, r=.42, name="censer", mat="gold", swing=24, arm=None):
        """Censer on a chain from p (model units; L, r in metres): hangs still, swings while something is made."""
        K, s = self.K, 1 / self.M
        with K.at(T(*p), scale(s)):
            q = K.part(name, (0, 0, 0))
            ax = (1, 0, 0) if arm is None else arm
            K.key("work", q, *[(WT * i / 16, dict(turn=swing * sin(4 * pi * i / 16), axis=ax)) for i in range(17)], ease=False)
            with K.on(q):
                for a in range(3):
                    x, y = .26 * cos(a * 2.094), .26 * sin(a * 2.094)
                    K.cyl((0, 0, 0), (x * r / .42, y * r / .42, -L), .035, mat, n=4, bevel=0)
                with K.at(T(0, 0, -L - r * .7)):
                    K.revolve([(r * .25, -r * 1.25), (r * .5, -r * 1.0), (r * .95, -r * .35), (r, 0), (r * .86, r * .2), (r * .9, r * .3), (r * .55, r * .95), (r * .12, r * 1.3), (.004, r * 1.5)], mat, 8)
                    K.revolve([(r * .93, r * .05), (r * .93, r * .18)], "st_dark", 8, caps=False)

    def guest(self, name, p, a, b):
        """A joint for something another pack puts in afterwards (the statues on the headquarters of the Custodes), set down between the shares a and b of the construction."""
        self.part(name, p)
        up = dict(move=(0, 0, self.m(4)), size=NO)
        self.key("build", name, (0, up), (a * BT, up), (a * BT + .14, dict(move=(0, 0, self.m(4)))), (b * BT, {}))
        with self.K.on(name):
            self.K.box(p, (self.m(.03),) * 3, "st_dark", 0)

    # ---- only there while it goes up ------------------------------------------------------------------------------------------------------------
    def ghost(self, name, a=0.0, b=.94, depth=None, pivot=(0, 0, 0)):
        """with S.ghost(...): what is built inside comes out of the ground at a and sinks back at b; it is not there in the finished building."""
        self.part(name, pivot); self.ghosts.add(name)
        z = (depth or self.K.size.z) + self.m(1)
        dn = dict(move=(0, 0, -z))
        self.key("build", name, (0, dict(move=(0, 0, -z), size=NO)), (a * BT, dn), ((a + .07) * BT, {}), ((b - .05) * BT, {}), (b * BT, dn), (b * BT + .05, dict(move=(0, 0, -z), size=NO)))
        return self.K.on(name)

    def scaffold(self, x, y, h, gap=3.2, mat="st_wood", out=.8, lift=2.6, back=True, front=True, c=(0, 0)):
        """Wooden scaffold round a box of x by y (half sizes) and h high, all in metres; c = its middle."""
        K, s, n = self.K, 1 / self.M, 0
        X, Y = x + out, y + out
        sides = [((-X, -Y), (X, -Y))] * front + [((X, -Y), (X, Y)), ((X, Y), (-X, Y))][:1 + back] + [((-X, Y), (-X, -Y))]
        for i, (p, q) in enumerate(sides):
            p, q = Vector((*p, 0)), Vector((*q, 0))
            L = (q - p).length
            k = max(2, round(L / gap))
            o = Vector(((q - p).y, -(q - p).x, 0)).normalized() * 1.1
            with self.ghost(f"scaf{i}", .01 + .012 * i, .93 + .008 * i, self.m(h)), K.at(T(c[0], c[1], self.g), scale(s)):
                for j in range(k + 1):
                    a = p.lerp(q, j / k)
                    for w in (Vector(), o):
                        K.box(a + w + Vector((0, 0, h / 2 - .2)), (.16, .16, h + .4), mat, 0)
                for z in range(1, int(h / lift) + 1):
                    m_, d = (p + q) / 2 + o / 2, (q - p).normalized()
                    K.box(m_ + Vector((0, 0, z * lift)), (L if abs(d.x) > .5 else 1.1, 1.1 if abs(d.x) > .5 else L, .12), mat, 0)
                    for w in (Vector(), o):
                        K.box((p + q) / 2 + w + Vector((0, 0, z * lift + .9)), (L if abs(d.x) > .5 else .09, .09 if abs(d.x) > .5 else L, .09), mat, 0)
                for j in range(0, k, 2):                        # braces
                    a, b = p.lerp(q, j / k) + o, p.lerp(q, (j + 1) / k) + o
                    K.cyl(a, b + Vector((0, 0, lift * max(1, int(h / lift)))), .07, mat, n=4, bevel=0)

    def masts(self, pts, h, to=(0, 0), size=1.5):
        """Floodlight masts round a building site, metres; they go down again when it is finished."""
        K, s = self.K, 1 / self.M
        for i, (x, y) in enumerate(pts):
            with self.ghost(f"mast{i}", .0 + .01 * i, .955, self.m(h + 2)), K.at(T(0, 0, self.g), scale(s)):
                K.cyl((x, y, 0), (x, y, h), .16, "st_steel", r2=.10, n=6, bevel=0)
                K.box((x, y, .2), (1.1, 1.1, .5), "st_dark", 0)
                with K.at(aim((x, y, h), (to[0], to[1], h * .25))):
                    for q in (-.5, .5):
                        K.box((q * size, 0, 0), (size * .9, size * .75, .5), "st_steel", 0)
                        K.box((q * size, 0, .27), (size * .78, size * .62, .06), "st_flood", 0)

    # ---- pieces ------------------------------------------------------------------------------------------------------------------------------------
    def rule(self, test, a, b, how="put", cell=None, dur=.05, out=1.6, up=1.6, order=None):
        """Solids for which test(lo, hi) is true are pieces of their own batch, set down between the shares a and b of the construction: cell(lo, hi) names the piece one
        belongs to (None = each its own). how: put, rise, lamp."""
        self.rules.append((test, a, b, how, cell, dur, out, up, order))

    def solids(self):
        """The fixed solids: (faces, low corner, high corner)."""
        K, out = self.K, []
        todo = {f for f in self.bm.faces if K.bones[f.verts[0][K.lay]] == STATIC}
        while todo:
            q, S = [todo.pop()], []
            while q:
                f = q.pop(); S.append(f)
                for v in f.verts:
                    for g in v.link_faces:
                        if g in todo:
                            todo.discard(g); q.append(g)
            P = [v.co for f in S for v in f.verts]
            out.append((S, Vector(min(p[i] for p in P) for i in range(3)), Vector(max(p[i] for p in P) for i in range(3))))
        return out

    def done(self, n=8, bands=4, core=(.02, .32), rest=(.28, .90), lamps=.955, big=.12):
        K, bm = self.K, self.bm
        new = [f for f in bm.faces if not f[self.seen]]
        W = {}                                                  # (never across joints: a leaf and the wall behind it share corners)
        for v in {v for f in new for v in f.verts}:
            W.setdefault(v[K.lay], []).append(v)
        for vs in W.values():
            bmesh.ops.remove_doubles(bm, verts=vs, dist=1e-6)
        new = [f for f in bm.faces if not f[self.seen]]
        bmesh.ops.recalc_face_normals(bm, faces=new)
        K._turn_out(bm)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        L = self.solids()
        st = [v for v in bm.verts if K.bones[v[K.lay]] == STATIC]
        lo, hi = (Vector(f(v.co[i] for v in st) for i in range(3)) for f in (min, max))
        D, mid = hi - lo, (lo + hi) / 2
        lit = {i for i, m in enumerate(K.mat_index) if COLOUR.get(m, (0, 0))[1] > .7}
        B = {}                                                  # batch -> piece -> [faces, points]
        rules = self.rules + [
            (lambda a, b: a.z < lo.z + .28 * D.z and ((b.x - a.x) * (b.y - a.y) > big * D.x * D.y or b.z - a.z > .5 * D.z), *core, "rise", lambda a, b: round((b.z - lo.z) / D.z * 7), .10, 0, 0, None),
            (lambda a, b: True, *rest, "put", None, .05, 1.6, 1.8, None)]
        auto = len(rules) - 1

        def sector(a, b):
            c = (a + b) / 2
            r = Vector((c.x - mid.x, c.y - mid.y))
            z = min(bands - 1, int((c.z - lo.z) / D.z * bands))
            wide = (b.x - a.x) > .5 * D.x and (b.y - a.y) > .5 * D.y
            return z, ("all" if wide or r.length < .10 * max(D.x, D.y) else int(round(degrees(atan2(r.x, -r.y)) / (360 / n))) % n)
        for S, a, b in L:
            if all(f.material_index in lit for f in S):
                B.setdefault(-1, {}).setdefault(0, [[], []])[0].extend(S); B[-1][0][1].append((a + b) / 2)
                continue
            i = next(i for i, r in enumerate(rules) if r[0](a, b))
            cell = rules[i][4] or (sector if i == auto else (lambda a, b, k=len(B.get(i, {})): k))
            e = B.setdefault(i, {}).setdefault(cell(a, b), [[], []])
            e[0].extend(S); e[1].append((a + b) / 2)
            e.append(b.z)
        for i, P in sorted(B.items()):
            if i == -1:
                p = self.part("st_lamps")
                self.take(P[0][0], p)
                self.key("build", p, (0, dict(size=NO)), (lamps * BT, dict(size=NO)), (lamps * BT + .05, {}))
                continue
            _, t0, t1, how, _, dur, out, up, order = rules[i]
            C = {c: sum(e[1], Vector()) / len(e[1]) for c, e in P.items()}
            at = sorted(P, key=(lambda c: order(c, C[c])) if order else (lambda c: (c[0] if isinstance(c, tuple) else C[c].z if how == "put" else C[c].z, -C[c].y)))
            for k, c in enumerate(at):
                t = t0 + (t1 - t0 - dur) * (k / max(1, len(at) - 1))
                p = self.part(f"st_{i}_{k}", C[c])
                self.take(P[c][0], p)
                if how == "rise":
                    z = max(P[c][2:]) - lo.z + self.m(.5)
                    self.key("build", p, (0, dict(move=(0, 0, -z))), (t * BT, dict(move=(0, 0, -z))), ((t + dur) * BT, {}))
                else:
                    r = Vector((C[c].x - mid.x, C[c].y - mid.y, 0))
                    r = r.normalized() * self.m(out) if r.length > .12 * max(D.x, D.y) else Vector()
                    mv = (r.x, r.y, self.m(up))
                    self.key("build", p, (0, dict(move=mv, size=NO)), (t * BT, dict(move=mv, size=NO)), (t * BT + .14, dict(move=mv)), ((t + dur) * BT, {}))
            print("NEW pieces", {len(rules) - 2: "core", auto: "rest"}.get(i, i), how, len(P))
        b = K.stages["build"]
        for name in K.movers:
            if name in b or name in K.childs:
                continue
            if name in self.dark:
                self.key("build", name, (0, dict(size=NO)), (BT, dict(size=NO)))
                continue
            if name.startswith(("cage", "chain")) or name in self.paths:      # what moves by itself is hung up near the end
                mv = (0, 0, self.m(2))
                self.key("build", name, (0, dict(move=mv, size=NO)), (.90 * BT, dict(move=mv, size=NO)), (.90 * BT + .14, dict(move=mv)), (.94 * BT, {}))
            else:
                self.key("build", name, (0, dict(size=NO)), (.94 * BT, dict(size=NO)), (.94 * BT + .05, {}))
        first = next(n for n in b if n.startswith("st_"))
        b[first][0].append((BT, Vector(), 0.0, Vector((0, 0, 1)), Vector((1, 1, 1))))
        vs = [v.co for v in bm.verts if K.bones[v[K.lay]] not in self.ghosts]
        K.lo, K.hi = (Vector(f(v[i] for v in vs) for i in range(3)) for f in (min, max))
        K.size, K.mid = K.hi - K.lo, (K.lo + K.hi) / 2
        print("NEW size in the game", [round(x * self.M, 1) for x in K.size], "height", round(K.size.z * self.M, 2), "joints", len(K.movers), "box",
              [round(x * self.M, 2) for x in K.lo], [round(x * self.M, 2) for x in K.hi])


def clip(P, n, d):
    """Convex outline cut by the half plane n . p <= d."""
    n, out = Vector(n), []
    for i in range(len(P)):
        a, b = Vector(P[i]), Vector(P[(i + 1) % len(P)])
        x, y = n.dot(a) - d, n.dot(b) - d
        if x <= 0:
            out.append(a)
        if x * y < 0:
            out.append(a.lerp(b, x / (x - y)))
    return [(p.x, p.y) for p in out]


def _draft(self, ob):
    me = ob.data
    for i, n in enumerate(self.mat_index):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        c, g = COLOUR.get(n, ((120, 120, 120), 0))
        b.inputs["Base Color"].default_value = srgb(c)
        b.inputs["Roughness"].default_value = .7
        if g:
            b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = srgb(c), g
        me.materials[i] = m


if __name__ == "__main__":
    rec, cfg = (os.path.realpath(a) for a in sys.argv[sys.argv.index("--") + 1:][:2])
    sys.path[:0] = [os.path.dirname(rec), os.path.dirname(cfg)]
    sys.modules["addstages"] = sys.modules["__main__"]
    table = {}
    exec(compile(open(cfg).read(), cfg, "exec"), table)
    _finish = Kit.finish

    def finish(self, tris=(0, 45000), box_tol=.06):
        height, fn = table["MODELS"][self.model]
        S = Stager(self, height)
        fn(S)
        if DRAFT:
            type(self)._bake = _draft
        _finish(self, tris=(2000, max(tris[1], 45000) + 12000), box_tol=.5)        # (scaffolds and masts stand in the box too)
        json.dump({"scale": S.M, "final": not DRAFT}, open(f"{self.out}/staged.json", "w"))     # metres of the game for one unit, for addstages_install.py
    Kit.finish = finish
    exec(compile(open(rec).read(), rec, "exec"), {"__name__": "__main__", "__file__": rec})
