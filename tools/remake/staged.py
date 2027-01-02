"""Buildings that go up in pieces, show their work and open for their units: the building kit with stage clips, for any race.

    from staged import *                         # instead of: from kit import *   (a common_<race>.py that imports kit may stay as it is, import this after it)
    K = SKit("chaos", "bld_circle")              # as Kit(...); works for models with aim bones and fire clips too
    LIGHTS(K, "lamp", .94)                       # lamps come on last
    with lamps(K, "lamp"), pieces(K, "mound", 0, .30, sectors(8), sink=5):
        mound()                                  # the recipe's own functions, unchanged
    with pieces(K, "wall", .30, .60, sectors(8, (2.0,)), out=1.5, up=1.5):
        palisade()
    finish(K)                                    # instead of K.finish(...): panes, length of the clip, then K.finish

All times of "build" are shares of the construction, 0 to 1. Clips of other names count in seconds. What the model shows at rest is the finished, idle building: a pane that
only shines at times lies under dark glass or inside a solid and is lifted out by its clip (pane(), rift()). mapping.json then names the clips:
"stages": {"build": "build", "make": "make", "work": "work", "study": "study", "door": "door", "pace": [3, .5]} (docs/building-doors.md).
Look at it with tools/remake/stages.py; the model's ordinary checks stay (build.sh, audit.py)."""
import json as _json, struct as _struct
from kit import *

BT = 12.0                                                     # seconds of the clip "build"
NO = .001
LIT = {"glow", "forge", "rift", "warp", "ember", "portal"}            # materials that belong to the lamps (a recipe may add its own)


def fires(K, forge=(255, 76, 10), glow=(255, 170, 84), k=1.0):
    """The two colours of everything that shines only at times. Keep these for buildings that several packs share: tools/remake_colours.py finds them by their hue and gives
    each pack its own (pack/paint.json "fire": [[forge], [glow]])."""
    K.mat("forge", forge, low=tuple(x * .8 for x in forge), high=tuple(min(255, x * 1.2 + 8) for x in forge), rough=.4, bump=0, scale=k, glow=1.0, dirt=0, wear=0)
    K.mat("glow", glow, low=tuple(x * .85 for x in glow), high=tuple(min(255, x * 1.15 + 8) for x in glow), rough=.4, bump=0, scale=k, glow=1.0, dirt=0, wear=0)

    def churn(n, l, c):                                       # the surface of a rift(): arms of fire over dark embers
        def mix(c, colour, scale, lo, hi, share, distort):
            t, r, x = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMapRange"), n.new("ShaderNodeMix")
            co = n.new("ShaderNodeTexCoord")
            l.new(co.outputs["Object"], t.inputs["Vector"])
            t.inputs["Scale"].default_value, t.inputs["Detail"].default_value, t.inputs["Distortion"].default_value = scale, 6, distort
            for i, v in enumerate((lo, hi, 0, share)):
                r.inputs[i + 1].default_value = v
            x.data_type = "RGBA"
            l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], x.inputs[0]); l.new(c, x.inputs[6]); x.inputs[7].default_value = srgb(colour)
            return x.outputs[2]
        c = mix(c, tuple(x * .34 for x in forge), .9 * k, .46, .60, .95, 2.5)
        return mix(c, glow, 1.3 * k, .58, .68, .9, 2.5)
    K.mat("rift", forge, low=tuple(x * .8 for x in forge), rough=.4, bump=0, scale=k, glow=1.0, dirt=0, wear=0, extra=churn)


class SKit(Kit):
    def __init__(self, race, model, seed=1, box=None):
        """box = ((low), (high)) when the building is larger than its old model on purpose; its scale in the game stays the old model's."""
        super().__init__(race, model, seed)
        if box:
            self.lo, self.hi = Vector(box[0]), Vector(box[1])
            self.size, self.mid = self.hi - self.lo, (self.lo + self.hi) / 2
        self.childs, self.aside = {}, set()
        self._split, self._cell, self._lamp = None, None, None

    def mover(self, name, pivot, *a, **k):
        aim, self.aim = self.aim, []                          # (own movement beside aim bones: _rig below)
        try:
            return super().mover(name, pivot, *a, **k)
        finally:
            self.aim = aim

    def door(self, name, pivot=(0, 0, 0), move=(0, 0, 0), turn=0.0, axis=(0, 0, 1), at=(0.0, 1.0), seconds=.9):
        """A leaf or hatch, built SHUT inside `with K.on(name):`; the clip "door" opens it."""
        if name not in self.movers:
            self.part(name, pivot)
        keys = [(0, {})] + ([(at[0] * seconds, {})] if at[0] else []) + [(at[1] * seconds, dict(move=move, turn=turn, axis=axis))] + ([(seconds, dict(move=move, turn=turn, axis=axis))] if at[1] < 1 else [])
        self.key("door", name, *keys)
        return name

    def key(self, clip, name, *keys, ease=True):
        if clip == "door":                                    # the plugin takes a joint for moved by its place and turn only, not by its size
            keys = [(s, {**k, "move": tuple(Vector(k.get("move", (0, 0, 0))) + Vector((0, 0, .002 * bool(i))))}) for i, (s, k) in enumerate(keys)]
        super().key(clip, name, *keys, ease=ease)

    def under(self, child, parent):
        """child (mover or part) goes along with parent: a wheel that spins on a deck that sinks."""
        self.childs[child] = parent

    def emit(self, verts, faces, mat, smooth=True):
        """Fixed parts go to the piece they belong to (pieces()), what shines among them to the lamps of the moment (lamps())."""
        name = self.bones[self._bone]
        if name != STATIC and not name.startswith("piece_"):
            return super().emit(verts, faces, mat, smooth)
        kinds = {mat} if isinstance(mat, str) else set(mat)
        if self._lamp and kinds & LIT:
            if kinds <= LIT:
                with self.on(self._lamp):
                    return super().emit(verts, faces, mat, smooth)
            m = sum((Vector(v) for v in verts), Vector()) / len(verts)         # part of a solid shines: those faces by themselves, a hair smaller, so that no corner is shared
            a = [i for i in range(len(faces)) if mat[i] in LIT]
            with self.on(self._lamp):
                super().emit([m + (Vector(v) - m) * .9995 for v in verts], [faces[i] for i in a], [mat[i] for i in a], smooth)
            b = [i for i in range(len(faces)) if mat[i] not in LIT]
            faces, mat = [faces[i] for i in b], [mat[i] for i in b]
        if self._split is None:
            return super().emit(verts, faces, mat, smooth)
        cell = self._cell[0] if self._cell else None
        if cell is None:
            c = sum((self._m @ Vector(v) for v in verts), Vector()) / len(verts)
            cell = self._split["cell"](c)
            if self._cell:
                self._cell[0] = cell
            if cell not in self._split["had"]:
                self._split["had"][cell] = c
                self.movers[f"{self._split['name']}{len(self._split['had']) - 1}"] = dict(pivot=c, axis=Vector((0, 0, 1)), turns=0, bob=0.0, sway=0.0, seconds=0.0)
        with self.on(f"{self._split['name']}{list(self._split['had']).index(cell)}"):
            super().emit(verts, faces, mat, smooth)

    def finish(self, *a, **k):
        bmesh.ops.delete(self.bm, geom=[v for v in self.bm.verts if not v.link_faces], context="VERTS")     # (loose points would set the size)
        for v in self.bm.verts:                               # the lowest point sets the ground in the game
            v.co.z = max(v.co.z, self.lo.z)
        super().finish(*a, **k)
        self._only_own(f"{self.out}/{self.model}.glb")

    def _only_own(self, path):
        """Blender writes every joint into every clip; a stage clip must hold only its own, or it freezes whatever else the building does."""
        b = open(path, "rb").read()
        n, = _struct.unpack_from("<I", b, 12)
        g, rest, out = _json.loads(b[20:20 + n]), b[20 + n:], {}
        for a in g.get("animations", []):
            clip = a["name"].split("_rig")[0]
            own = self.stages.get(clip)
            if own is not None:
                a["channels"] = [c for c in a["channels"] if g["nodes"][c["target"]["node"]]["name"] in own]
                out[clip] = len({c["target"]["node"] for c in a["channels"]})
        j = _json.dumps(g, separators=(",", ":")).encode()
        j += b" " * (-len(j) % 4)
        with open(path, "wb") as f:
            f.write(b[:8] + _struct.pack("<II", 20 + len(j) + len(rest), len(j)) + b"JSON" + j + rest)
        print("RIG joints in the stage clips", out)

    def _bake(self, ob):
        """With what lies hidden at rest out of the way: its shadow would stay on the walls as a black stain."""
        away = [self.bones.index(n) for n in self.aside if n in self.bones]
        me = ob.data
        bone = np.empty(len(me.vertices), np.int32)
        me.attributes["bone"].data.foreach_get("value", bone)
        P = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", P)
        Q = P.reshape(-1, 3).copy()
        Q[np.isin(bone, away), 1] += 150.0
        me.vertices.foreach_set("co", Q.ravel()); me.update()
        super()._bake(ob)
        ob.data.vertices.foreach_set("co", P); ob.data.update()

    def _own_clip(self, arm):
        if self.childs:
            bpy.ops.object.mode_set(mode="EDIT")
            for a, b in self.childs.items():
                arm.data.edit_bones[a].parent = arm.data.edit_bones[b]
            bpy.ops.object.mode_set(mode="OBJECT")
        super()._own_clip(arm)

    def _rig(self, ob, bone):
        """A model that aims keeps its old skeleton, the pose it stands in and its fire clips; its pieces get joints beside it, or (under()) below one of its bones."""
        if not (self.aim and self.movers):
            return super()._rig(ob, bone)
        from mathutils import Quaternion
        arm, me, S, old = self.arm, ob.data, self.S, set(self.old_bones)
        bpy.context.view_layer.objects.active = arm
        arm.hide_set(False)
        arm.animation_data.action = None
        W, inv = arm.matrix_world.copy(), arm.matrix_world.inverted()
        bpy.context.view_layer.update()
        basis = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}          # the pose the model is shown in: not always the rest pose, and the file's nodes carry it
        shown = {pb.name: pb.matrix.copy() for pb in arm.pose.bones}

        def back(b):                                           # out of the shown pose into the rest pose: an old bone, or a joint that hangs below one
            while b not in old and b in self.childs:
                b = self.childs[b]
            return self.pose[b].inverted() if b in old else Matrix()
        bpy.ops.object.mode_set(mode="EDIT")
        for k, p in [(STATIC, Vector())] + [(k, v["pivot"]) for k, v in self.movers.items()]:
            p = back(k) @ p
            e = arm.data.edit_bones.new(k)
            e.head, e.tail = inv @ p, inv @ (p + (Vector((0, 0, .5)) if k == STATIC else Vector((0, .5, 0))))
        for a, b in self.childs.items():
            arm.data.edit_bones[a].parent = arm.data.edit_bones[b]
        bpy.ops.object.mode_set(mode="OBJECT")
        for i, b in enumerate(self.bones):
            M = back(b)
            if M != Matrix():
                for k in np.nonzero(bone == i)[0]:
                    me.vertices[int(k)].co = M @ me.vertices[int(k)].co
        I, fps = inv.to_3x3(), S.render.fps / S.render.fps_base          # (the fire clips were read at the scene's rate and are written at it)
        clips = list(self.clips)
        for name, parts in self.stages.items():
            turned = {}
            for b, (keys, ease) in parts.items():
                R = I if b in old else I @ back(b).to_3x3()
                turned[b] = ([(s, R @ m, t, (R @ a).normalized(), z) for s, m, t, a, z in keys], ease)
            self._stage_clip(arm, name, turned, fps)
            act = bpy.data.actions[name]
            for b in [b for b in parts if b in old]:           # an old bone moves from the place it is shown in, not from its rest place
                pb = arm.pose.bones[b]
                F = {(c.data_path.rsplit(".", 1)[1], c.array_index): c for c in act.layers[0].strips[0].channelbag(act.slots[0]).fcurves if f'"{b}"' in c.data_path}
                G = lambda path, n, f: [F[path, i].evaluate(f) for i in range(n)]
                rest, P = pb.bone.matrix_local, shown[b]
                D, last, rows = Matrix.Translation(P.translation - rest.translation), None, []
                for f in range(int(act.frame_range[0]), int(act.frame_range[1]) + 1):
                    K_ = Matrix.LocRotScale(Vector(G("location", 3, f)), Quaternion(G("rotation_quaternion", 4, f)), Vector(G("scale", 3, f)))
                    rows.append((f, basis[b] @ P.inverted() @ D @ rest @ K_ @ rest.inverted() @ D.inverted() @ P))
                for f, M in rows:
                    l, q, z = M.decompose()
                    if last is not None and q.dot(last) < 0:
                        q.negate()
                    last = q.copy()
                    pb.location, pb.rotation_quaternion, pb.scale = l, q, z
                    for path in ("rotation_quaternion", "location", "scale"):
                        pb.keyframe_insert(path, frame=f)
        for i, b in enumerate(self.bones):
            g = ob.vertex_groups.new(name=b)
            g.add([int(k) for k in np.nonzero(bone == i)[0]], 1.0, "REPLACE")
        ob.parent = arm
        ob.matrix_parent_inverse = arm.matrix_world.inverted()
        ob.modifiers.new("a", "ARMATURE").object = arm
        arm.animation_data.action = None
        for a in list(bpy.data.actions):
            hit = next((c for c in clips if a.name.lower() == c.lower() or a.name.lower().startswith(c.lower() + "_" + arm.name.lower())), None)
            if hit:
                a.name = hit
            elif a.name not in self.stages:
                bpy.data.actions.remove(a)
        for pb in arm.pose.bones:
            pb.matrix_basis = basis.get(pb.name, Matrix())
        bpy.context.view_layer.update()
        self.clips = clips + list(self.stages)
        self.stages = {**self.stages, **{c: old | {STATIC} for c in clips}}        # (_only_own: a fire clip holds the old skeleton and nothing of the new joints, or a shot would stop what they do)
        print("RIG", len(arm.data.bones), "bones, clips", [a.name for a in bpy.data.actions])


# ---- going up ------------------------------------------------------------------------------------------------------------------
def whole(fn):
    """What this function makes belongs to ONE piece of the building, the one its first solid falls to: for skulls, spears, chains, whole statues (fn = whole(fn))."""
    def f(K, *a, **k):
        if getattr(K, "_split", None) is None or K._cell:
            return fn(K, *a, **k)
        K._cell = [None]
        try:
            return fn(K, *a, **k)
        finally:
            K._cell = None
    return f


def wholes(names, *scopes):
    """whole() for many functions at once: wholes("skull chain torso", globals(), vars(common_module))."""
    for d in scopes:
        for n in names.split():
            if callable(d.get(n)) and not getattr(d[n], "_whole", False):
                d[n] = whole(d[n])
                d[n]._whole = True


@contextmanager
def one(K):
    """The fixed parts built inside belong to one piece."""
    old, K._cell = K._cell, K._cell or [None]
    yield
    K._cell = old


def sectors(n=8, zs=(), start=0.0, mid=(0, 0), rs=()):
    """Pieces by direction from the middle (n of them, the first round -y), by height (cuts zs) and by distance from the middle (cuts rs)."""
    def cell(c):
        x, y = c.x - mid[0], c.y - mid[1]
        r = sum(sqrt(x * x + y * y) > q for q in rs)
        a = degrees(atan2(x, -y)) - start
        return sum(c.z > z for z in zs), r, int(round(a / (360 / n))) % n
    return cell


ONE = lambda c: 0


@contextmanager
def pieces(K, name, a, b, cell=ONE, out=1.5, up=1.5, dur=.05, order=None, mid=(0, 0), sink=None, tilt=0):
    """The fixed parts built inside go up in pieces: cell(centre in the world) names the piece a solid belongs to. They are set down one after the other from a to b (shares of
    the construction), each in dur, from the back to the front and from the bottom up (or by order(cell, centre)), coming from outside (out) and above (up); tilt = leaning
    outwards by so many degrees at first; sink = they rise that far out of the ground instead."""
    old, K._split = K._split, dict(name=f"piece_{name}", cell=cell, had={})
    yield
    had, K._split = K._split["had"], old
    order = order or (lambda c, p: (c[0] if isinstance(c, tuple) else 0, p.y * -1))
    for i, c in enumerate(sorted(had, key=lambda c: order(c, had[c]))):
        t = a + (b - a - dur) * (i / max(1, len(had) - 1))
        part = f"piece_{name}{list(had).index(c)}"
        n = Vector((had[c].x - mid[0], had[c].y - mid[1], 0))
        ax = (-n.y, n.x, 0) if n.length > .3 else (1, 0, 0)
        n = n.normalized() * out if n.length > .3 else Vector()
        M, K._m = K._m, Matrix()
        if sink:
            K.key("build", part, (0, dict(move=(0, 0, -sink), turn=tilt, axis=ax)), (t * BT, dict(move=(0, 0, -sink), turn=tilt, axis=ax)), ((t + dur) * BT, dict(axis=ax)))
        else:
            m = dict(move=(n.x, n.y, up), turn=tilt, axis=ax)
            K.key("build", part, (0, dict(m, size=NO)), (t * BT, dict(m, size=NO)), (t * BT + .14, m), ((t + dur) * BT, dict(axis=ax)))
        K._m = M
    print("NEW pieces", name, len(had))


def put(K, name, a, b, pivot=(0, 0, 0), move=(0, 0, 2.0), turn=0, axis=(0, 1, 0), new=True):
    """One part appears beside its place and is set down. new=False: a mover, door leaf or old aim bone that is there already (name alone; build it with K.on(name))."""
    if new:
        K.part(name, pivot)
    K.key("build", name, (0, dict(move=move, size=NO)), (a * BT, dict(move=move, size=NO)), (a * BT + .14, dict(move=move, turn=turn, axis=axis)), (b * BT, dict(axis=axis)))
    return K.on(name)


def rise(K, name, a, b, depth, pivot=(0, 0, 0), new=True):
    """One part comes up out of the ground."""
    if new:
        K.part(name, pivot)
    K.key("build", name, (0, dict(move=(0, 0, -depth))), (a * BT, dict(move=(0, 0, -depth))), (b * BT, {}))
    return K.on(name)


def grow(K, name, a, b, pivot=None, new=True):
    """One part grows from nothing at its pivot (flesh, claws, horns)."""
    if new:
        K.part(name, pivot)
    K.key("build", name, (0, dict(size=NO)), (a * BT, dict(size=NO)), ((a * .4 + b * .6) * BT, dict(size=(.8, .8, .7))), ((a * .15 + b * .85) * BT, dict(size=(1.05, 1.05, 1.06))), (b * BT, {}))
    return K.on(name)


def LIGHTS(K, name, a, pivot=(0, 0, 0)):
    """A group of lamps, there from one moment to the next."""
    K.part(name, pivot)
    K.key("build", name, (0, dict(size=NO)), (a * BT, dict(size=NO)), (a * BT + .05, {}))


@contextmanager
def lamps(K, name):
    """What shines (LIT) on the fixed parts built inside hangs on this group of lamps, which comes on last."""
    K._lamp, old = name, K._lamp
    yield
    K._lamp = old


def finish(K, at=.94, **k):
    """In place of K.finish(...): hidden panes stay away until the shell is there, and the clip ends at its full length."""
    b = K.stages.setdefault("build", {})
    for name in K.movers:
        if name not in b and name not in K.childs:
            K.key("build", name, (0, dict(size=NO)), (at * BT, dict(size=NO)), (at * BT + .05, {}))
    name = next(n for n, (keys, _) in b.items() if n in K.bones)
    b[name][0].append((BT, Vector(), 0.0, Vector((0, 0, 1)), Vector((1, 1, 1))))
    K.finish(**k)


# ---- at work --------------------------------------------------------------------------------------------------------------------
def pane(K, name, c, size, up, clip="work", mat="forge", heart="glow", beat=0, secs=4):
    """A glowing pane that lies under a dark surface at c and is lifted through it by `up` while the clip runs; its bright heart swells and shrinks. clip "study": slower."""
    u = Vector(up)
    ax = max(range(3), key=lambda i: size[i])
    K.part(f"{name}f", c)
    K.key(clip, f"{name}f", (0, dict(move=u)), (secs, dict(move=u)))
    with K.on(f"{name}f"):
        K.box(c, size, mat, 0)
    K.aside.add(f"{name}f")
    if not heart:
        return
    K.part(f"{name}h", c)
    z = [[1.0, 1.0, 1.0] for _ in range(2)]
    z[0][ax], z[1][ax] = .55, .95
    n = 4
    K.key(clip, f"{name}h", *[(k * secs / n, dict(move=u * 1.10, size=tuple(z[(k + beat) % 2]))) for k in range(n + 1)])
    with K.on(f"{name}h"):
        K.box(c, tuple(x * (.62 if i != ax else .96) if x > .08 else x for i, x in enumerate(size)), heart, 0)
    K.aside.add(f"{name}h")


def rift(K, name, c, r, up=.12, clip="door", mat="rift", hot="rift", secs=.9, n=20, sy=1.0, turns=0.0, axis=(0, 0, 1)):
    """A tear of warp light: a ragged disc round the local z axis at c that lies hidden under the surface and opens from a slit to radius r. clip "door": opens with it; "work" or
    "study": there while the clip runs, and breathing. turns = how far it turns meanwhile (whole turns for a loop)."""
    K.part(name, c)
    u = (0, 0, up)
    if clip == "door":
        K.key(clip, name, (0, dict(size=(.04, .04, 1))), (secs * .7, dict(move=u, size=(.9, .9, 1), turn=turns * 300, axis=axis)), (secs, dict(move=u, turn=turns * 360, axis=axis)))
    else:
        K.key(clip, name, *[(secs * i / 8, dict(move=u, size=(1 - .08 * (i % 2),) * 2 + (1,), turn=360 * turns * i / 8, axis=axis)) for i in range(9)])
    rnd = random.Random(len(name) * 7 + int(r * 10))
    R = [r * (1 + (.13 if i % 2 else -.10) + rnd.uniform(-.06, .06)) for i in range(n)]
    P = lambda k, z: [(c[0] + R[i] * k * cos(2 * pi * i / n), c[1] + R[i] * k * sy * sin(2 * pi * i / n), c[2] + z) for i in range(n)]
    with K.on(name):
        K.loft([P(1, 0), P(.72, .03), P(.60, .035), P(.18, .05)], [mat, hot, mat], caps=(True, True))
    K.aside.add(name)
    return name


def bar(K, name, w, h, n=5, mat="glow", plate="steel", dark="dark"):
    """Lamps in a plate (local frame: x across, y up, z out of it) that fill from the bottom with the progress of what is made (clip "make")."""
    K.box((0, 0, .01), (w, h, .05), plate, 0)
    K.box((0, 0, .03), (w * .88, h * .94, .03), dark, 0)
    p = h * .94 / n
    for k in range(n):
        c = (0, -h * .47 + (k + .5) * p, -.06)
        K.part(f"{name}{k}", (-w * .40, c[1], c[2]))
        off, on = dict(move=(0, 0, .115), size=(NO, 1, 1)), dict(move=(0, 0, .115))
        K.key("make", f"{name}{k}", (0, off), (k, off), (k + 1, on), (n, on), ease=False)
        with K.on(f"{name}{k}"):
            K.box(c, (w * .80, p * .76, .04), mat, 0)
        K.aside.add(f"{name}{k}")
    for k in range(n - 1):
        K.box((0, -h * .47 + (k + 1) * p, .04), (w * .88, p * .2, .06), plate, 0)
