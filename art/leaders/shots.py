"""Close pictures of moments in clips:  shots.py -- <blend with the clips> <out prefix> <px> clip:frame[:yaw[:pitch[:width m[:x,y,z]]]]...     (anim.py --keep saves such a blend as clips_test.blend)
yaw 0 = from the front (-Y), 90 = from his left; width = how much the picture shows, in metres of the game; x,y,z = where it looks, in units."""
import sys, os
a = sys.argv[sys.argv.index("--") + 1:]; D, BODY = os.path.split(os.path.abspath(a[0])); D += "/"; pre, px = a[1], int(a[2])
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stage.py")).read())
arm = next(o for o in sc.objects if o.type == "ARMATURE"); c = stage(px, 60); c.data.type = "ORTHO"; arm.animation_data_create()
for t in arm.animation_data.nla_tracks: t.mute = True
for v in a[3:]:
    k = v.split(":"); q = bpy.data.actions[k[0]]; arm.animation_data.action = q; arm.animation_data.action_slot = q.slots[0]; sc.frame_set(int(k[1])); n = lambda i, d: float(k[i]) if len(k) > i and k[i] else d
    y, p = math.radians(n(2, -25)), math.radians(n(3, 12)); at = V([float(x) for x in k[5 + 0].split(",")]) if len(k) > 5 and "," in k[5] else V([float(x) for x in k[6].split(",")]) if len(k) > 6 else V((0, 0, .95)); c.data.ortho_scale = (n(4, 14)) / 6
    aim(c, at + V((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * 9, at); sc.render.filepath = f"{pre}_{v.replace(':', '-')}.png"; bpy.ops.render.render(write_still=True)
