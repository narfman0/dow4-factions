"""The same recipe with fewer triangles (docs/building-performance.md): runs a recipe of out/remake with coarser round parts and without its small chamfers.

  LEAN=0.6 CHAMFER=0.05 LEAN_OUT=<folder> blender -b --python-use-system-env --python-exit-code 3 --python tools/remake/lean.py -- <recipe.py>
LEAN: share of the sides of round parts and of the steps along pipes and horns (parts with 8 sides or fewer keep theirs). CHAMFER: chamfers narrower than this
(model units) are left out. BAKE=0.25: the mesh itself is thinned to this share of its triangles and laid out anew, and all pictures are baked from the full one, so that what
the thin mesh has lost is still in the normal map. The result goes to <LEAN_OUT>/<model>/, the recipe and its model stay as they are. PYTHONPATH as in build.sh (kit and recipe folder)."""
import os, runpy, sys
import kit

F, CH, OUT = float(os.environ.get("LEAN", .6)), float(os.environ.get("CHAMFER", .05)), os.environ["LEAN_OUT"]
K = kit.Kit


def less(n, low=8):
    return n if n <= low else max(low, int(round(n * F / 2)) * 2)


def patch(name, **how):
    """how: argument name -> what it becomes."""
    import inspect
    old = getattr(K, name)
    sig = inspect.signature(old)

    def new(self, *a, **k):
        b = sig.bind(self, *a, **k)
        b.apply_defaults()
        for arg, f in how.items():
            if b.arguments.get(arg) is not None:
                b.arguments[arg] = f(b.arguments[arg])
        return old(*b.args, **b.kwargs)
    setattr(K, name, new)


chamfer = lambda w: w if w >= CH else 0.0
patch("box", bevel=chamfer, seg=lambda s: 1)
patch("prism", bevel=chamfer, seg=lambda s: 1)
patch("revolve", n=less)
patch("cyl", bevel=lambda w: w if w >= CH else 1e-4)
patch("tube", n=lambda n: less(n, 6), steps=lambda s: max(2, int(round(s * F))))
patch("ring", n=lambda n: less(n, 12), ns=lambda n: less(n, 6))
patch("ball", nu=less, nv=lambda n: less(n, 5))
patch("plate", seg=lambda s: max(1, int(round(s * F))))
patch("panels", bevel=chamfer)
patch("banner", nx=lambda n: less(n, 5), nz=lambda n: less(n, 6))
patch("cable", n=lambda n: less(n, 5), steps=lambda n: less(n, 6))
patch("organic", tris=lambda t: int(t * F))
init = K.__init__


def begin(self, race, model, seed=1):
    init(self, race, model, seed)
    self.out = f"{OUT}/{model}"
    os.makedirs(self.out, exist_ok=True)


K.__init__ = begin

if os.environ.get("BAKE"):
    import inspect, textwrap
    import bpy, numpy as np
    SHARE = float(os.environ["BAKE"])

    def thin(ob):
        """ob becomes thin; returns the full one."""
        high = ob.copy()
        high.data = ob.data.copy()
        bpy.context.scene.collection.objects.link(high)
        high.hide_set(True)
        d = ob.modifiers.new("thin", "DECIMATE")
        d.ratio = SHARE
        bpy.ops.object.modifier_apply(modifier="thin")
        ob.data.set_sharp_from_angle(angle=kit.radians(40))
        print(f"NEW thin {sum(len(p.vertices) - 2 for p in ob.data.polygons)} triangles")
        return high

    def source(high, ob, size):
        high.hide_set(False)
        high.select_set(True)
        bpy.context.view_layer.objects.active = ob
        b = bpy.context.scene.render.bake
        b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance = True, size * .012, size * .03

    src = textwrap.dedent(inspect.getsource(K._bake))
    src = src.replace("me, S = ob.data, self.S\n", "self._high = thin(ob)\n    me, S = ob.data, self.S\n").replace('S.render.engine = "CYCLES"\n', 'S.render.engine = "CYCLES"\n    source(self._high, ob, float(self.size.length))\n')
    assert src.count("self._high") == 2
    vars(kit).update(thin=thin, source=source)
    exec(src, vars(kit))
    K._bake = vars(kit)["_bake"]
    rig = K._rig

    def rigged(self, ob, bone):
        bpy.data.objects.remove(self._high)
        bone = np.empty(len(ob.data.vertices), np.int32)
        ob.data.attributes["bone"].data.foreach_get("value", bone)
        return rig(self, ob, bone)
    K._rig = rigged
runpy.run_path(sys.argv[sys.argv.index("--") + 1], run_name="__main__")
