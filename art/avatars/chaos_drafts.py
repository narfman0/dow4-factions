"""Three rough shapes each of avatar and building for the other four Chaos packs, for the owner to choose from.

    blender -b --factory-startup -P chaos_drafts.py -- <pack> close <name>...      one picture each; VIEW=q,game,behind,front,left,back (default q)
    blender -b --factory-startup -P chaos_drafts.py -- <pack> line avatars|towers  all three beside the pack's own models, from the game's camera

<pack> is we, ts, ec or bl; names a b c (avatars), t1 t2 t3 (buildings). env as in drafts.py; pictures go to $AVATARS_OUT/<pack>/.

The game's camera, measured in out/runs/av7-both2 (order_04_stands.png, 1920 x 1080): 105 m away [log], the belfry's pit, 13 m across, is 324 pixels
wide, so 78 m fit across the picture at that distance (a 48.5 mm lens on 36 mm film); it looks down 45 degrees (the pit's ellipse, 50 degrees at its place
below the middle). The line pictures use exactly that, on ground as dark as that map's."""
import importlib, os, sys, math, time
os.environ.setdefault("AVATARS_OUT", os.path.expanduser("~/.cache/dow4-build/avatars"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drafts as D
from drafts import bpy, np, Vector, PX, stage, shoot, reference
import chaos_parts as C
DIST, LENS, PITCH = 105.0, 48.5, 45.0
WS = os.path.expanduser("~/workspace/")
# pack: module, repository, primarch (file, height, clip), troops (file, height, clip); heights from each pack's mapping.json
PACKS = dict(we=("world_eaters", "dow4-world-eaters", ("out/glb/angron.glb", 10.5, "id"), ("out/surface/berzerker.glb", 3.05, "idle_1")),
             ts=("thousand_sons", "dow4-thousand-sons", ("out/glb/stl_magnus.glb", 8.0, "idle_1"), ("out/surface/rubric.glb", 2.8, "idle_1")),
             ec=("emperors_children", "dow4-emperors-children", ("out/glb/stl_fulgrim.glb", 10.8, "idle_1"), ("out/surface/noise_marine.glb", 3.0, "sb_idle_1")),
             bl=("black_legion", "dow4-chaos", ("out/glb/stl_abaddon.glb", 5.6, "idle_1"), ("out/surface/chaos_marine.glb", 3.15, "idle_1")))
LIGHT = dict(red=(1.0, 0.32, 0.06), green=(0.32, 1.0, 0.10), blue=(0.15, 0.55, 1.0), pink=(1.0, 0.22, 0.58), white=(1.0, 0.9, 0.8))
AVATAR = 12.0                                                    # metres, decided; buildings keep the size they are drawn in (1 unit = 6 m)


def place(mod, name, m, x=0.0, y=0.0, turn=0.0):
    t0 = time.time(); L = []; D.RNG.bit_generator.state = D.START; ob = mod.THINGS[name](m, L).object(sharp=38); V = np.empty(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
    s = D.S if name[0] == "t" else AVATAR / V[:, 2].max(); ob.scale = (s,) * 3; ob.location = (x, y, 0); ob.rotation_euler[2] = math.radians(turn); bpy.context.view_layer.update()
    for p, e, col in L:
        l = bpy.data.objects.new("glow", bpy.data.lights.new("glow", "POINT")); l.data.energy = e * 1.3; l.data.color = LIGHT[col]; l.data.shadow_soft_size = 0.5; l.location = ob.matrix_world @ Vector(p); l.visible_camera = l.visible_glossy = False; bpy.context.scene.collection.objects.link(l)
    lo, hi = V.min(0) * s, V.max(0) * s; print(f"BUILT {name} tris {sum(len(p.vertices) - 2 for p in ob.data.polygons)} height {hi[2]:.1f} m low {lo[2]:.2f} width {hi[0] - lo[0]:.1f} depth {hi[1] - lo[1]:.1f} {time.time() - t0:.0f}s", flush=True); return ob, hi[2]


def look():
    """AgX turns glowing red into salmon; this keeps the colours of fire and paint."""
    v = bpy.context.scene.view_settings; v.view_transform = "Khronos PBR Neutral"; v.look = "None"; v.exposure = -0.15


def dark_ground(k=0.40):
    for n in bpy.data.materials["ground"].node_tree.nodes:
        if n.bl_idname == "ShaderNodeMix":
            for i in n.inputs:
                if i.type == "RGBA" and not i.is_linked: i.default_value = tuple(v * k for v in i.default_value[:3]) + (1,)


if __name__ == "__main__":
    pack, what, *names = sys.argv[sys.argv.index("--") + 1:]; module, repo, primarch, troops = PACKS[pack]; bpy.ops.wm.read_factory_settings(use_empty=True); out = f"{D.OUT}/{pack}"; os.makedirs(out, exist_ok=True); bpy.context.scene.render.threads_mode = "AUTO"
    mod = importlib.import_module(module); c = stage(); m = C.mats(); look(); D.REFS = WS + repo
    if what == "close":
        for n in names:
            ob, h = place(mod, n, m); w = max(h, max(ob.dimensions[:2]) * 0.86)
            for v in (os.environ.get("VIEW") or "q").split(","): yaw, pitch = dict(q=(-32, 16), front=(0, 8), left=(90, 8), back=(150, 16), game=(-20, 45), behind=(160, 45))[v]; shoot(c, (yaw, pitch), (0, 0, h * 0.46), w * 3.05, 70, (PX, int(PX * 1.0)), f"{out}/{n}_{v}.png")
            for o in list(bpy.data.objects):
                if o is ob or o.name.startswith("glow"): bpy.data.objects.remove(o)
    else:
        dark_ground(); towers = names[0] == "towers"; X = (-29, -10, 9) if towers else (-29.6, -13.8, 1.8)
        for n, x in zip(("t1", "t2", "t3") if towers else ("a", "b", "c"), X): place(mod, n, m, x, 1 if towers else 0, 20)
        px, py = (0.5, -16.5) if towers else (14.8, 1); reference(primarch[0], primarch[1], px, py, 10, primarch[2])
        for i, (x, y) in enumerate(((0, 0), (2.4, 0.9), (-2.3, 1.1), (1.3, -2.1), (-1.3, -1.9))): reference(troops[0], troops[1], (px + (9.5 if towers else 0)) + x, py - (0 if towers else 10) + y, 8 * i - 14, troops[2])
        reference("out/remake/bld_daemon_pit/bld_daemon_pit.glb", 12, 29.3, 2)
        shoot(c, (0, PITCH), (0, -1.5 if towers else 0.5, 3), DIST, LENS, (PX * 3, int(PX * (1.30 if towers else 0.98))), f"{out}/line_{names[0]}.png")
