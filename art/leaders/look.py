"""Pictures of a leader at rest:  look.py -- <leader> <blend name without .blend> <out prefix> [px] view...

view = front q left right back qb top game, or bone:<bone>[:<distance m>[:<yaw deg>[:<pitch deg>]]] for a close-up.
yaw 0 = from the front (-Y), 90 = from his left; "game" is the angle and size at which a player sees him."""
import sys, os
a = sys.argv[sys.argv.index("--") + 1:]; name, blend, pre = a[:3]; px = int(a[3]) if len(a) > 3 and a[3].isdigit() else 700
views = [v for v in a[3:] if not v.isdigit()] or ["front", "q", "left", "back"]; D = os.environ["LEADER_OUT"] + "/"; BODY = blend + ".blend"
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stage.py")).read())
import numpy as np
arm = next(o for o in sc.objects if o.type == "ARMATURE"); P = []
for o in sc.objects:
    if o.type == "MESH" and not o.hide_render: v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); P.append(v.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3])
P = np.concatenate(P); lo, hi = P.min(0), P.max(0); mid = V((lo + hi) / 2); S = float(np.linalg.norm(hi - lo)); c = stage(px, 40); sc.eevee.taa_render_samples = 32
def d(yaw, pitch): y, p = math.radians(yaw), math.radians(pitch); return V((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)))
ANG = {"front": (0, 5), "q": (-35, 14), "left": (90, 5), "right": (-90, 5), "back": (180, 8), "qb": (145, 16), "top": (0, 75), "game": (-30, 48)}
for v in views:
    if v.startswith("bone:"):
        k = v.split(":"); b = arm.data.bones[k[1]]; at = (b.head_local + b.tail_local) / 2; di = float(k[2]) if len(k) > 2 else 1.4; aim(c, at + d(float(k[3]) if len(k) > 3 else -25, float(k[4]) if len(k) > 4 else 8) * di, at); c.data.lens = 50
    else:
        c.data.lens = 70; di = S * (4.2 if v == "game" else 1.75); aim(c, mid + d(*ANG[v]) * di, mid)
    sc.render.filepath = f"{pre}_{v.replace(':', '-')}.png"; bpy.ops.render.render(write_still=True)
