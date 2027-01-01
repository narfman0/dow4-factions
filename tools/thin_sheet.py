"""Pictures of finished pack models and their thinner variants (tools/thin_tyrm.py), side by side, without the game:

  blender -b --python-exit-code 3 --python tools/thin_sheet.py -- <out dir> <file.tyrm[*pictures of another file.tyrm]> ...      <out dir>/<name>.png each
Env: PX=900, TURN=35 (degrees), UP=28. The processor draws it (Cycles), so it runs on any machine."""
import bpy, math, os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thin_tyrm
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
PX, TURN, UP = (float(os.environ.get(k, d)) for k, d in (('PX', 900), ('TURN', 35), ('UP', 28)))


def picture(name, data, linear):
    f = tempfile.NamedTemporaryFile(suffix='.dds' if data[:4] == b'DDS ' else '.png', delete=False)
    f.write(data); f.close()
    im = bpy.data.images.load(f.name); im.pack(); im.colorspace_settings.name = 'Non-Color' if linear else 'sRGB'
    os.unlink(f.name)
    return im


def show(path, of, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    m = thin_tyrm.read(path); tex = (thin_tyrm.read(of) if of else m)['tex']
    idx = np.concatenate([i for _, i in m['subs']]).reshape(-1, 3)[:, ::-1]
    P = m['pos'] * (-1, 1, 1)                          # Unity to right-handed
    P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
    me = bpy.data.meshes.new('m'); me.from_pydata(P.tolist(), [], idx.tolist())
    uv = me.uv_layers.new(name='uv').data
    flip = tex[0][1][:4] == b'DDS '
    U = m['uv'][idx.reshape(-1)].copy()
    if flip: U[:, 1] = 1 - U[:, 1]                     # the stored rows run bottom up
    uv.foreach_set('uv', U.reshape(-1).astype(np.float32))
    N = m['nrm'] * (-1, 1, 1); N = np.stack([N[:, 0], -N[:, 2], N[:, 1]], 1)
    me.normals_split_custom_set(N[idx.reshape(-1)].tolist())
    ob = bpy.data.objects.new('m', me); S.collection.objects.link(ob)
    mat = bpy.data.materials.new('m'); mat.use_nodes = True; n, l = mat.node_tree.nodes, mat.node_tree.links; b = n['Principled BSDF']
    def node(k): t = n.new('ShaderNodeTexImage'); t.image = picture(*tex[k], k > 0); return t
    l.new(node(0).outputs[0], b.inputs['Base Color'])
    if len(tex) > 2:
        nm, mk = node(1), node(2); s = n.new('ShaderNodeSeparateColor'); l.new(nm.outputs[0], s.inputs[0]); c = n.new('ShaderNodeCombineColor'); c.inputs[2].default_value = 1
        l.new(nm.outputs[1], c.inputs[0])              # stored as 1, y, y, x
        v = n.new('ShaderNodeMath'); v.operation = 'SUBTRACT'; v.inputs[0].default_value = 1; l.new(s.outputs[1], v.inputs[1]); l.new(v.outputs[0] if flip else s.outputs[1], c.inputs[1])
        q = n.new('ShaderNodeNormalMap'); l.new(c.outputs[0], q.inputs['Color']); l.new(q.outputs[0], b.inputs['Normal'])
        t = n.new('ShaderNodeSeparateColor'); l.new(mk.outputs[0], t.inputs[0]); l.new(t.outputs[0], b.inputs['Metallic'])
        r = n.new('ShaderNodeMath'); r.operation = 'SUBTRACT'; r.inputs[0].default_value = 1; l.new(mk.outputs[1], r.inputs[1]); l.new(r.outputs[0], b.inputs['Roughness'])
    me.materials.append(mat)
    lo, hi = P.min(0), P.max(0); mid, size = Vector((lo + hi) / 2), float(np.linalg.norm(hi - lo))
    d = Vector((math.sin(math.radians(TURN)) * math.cos(math.radians(UP)), -math.cos(math.radians(TURN)) * math.cos(math.radians(UP)), math.sin(math.radians(UP))))
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.lens_unit = 'FOV'; cam.data.angle = math.radians(25); S.collection.objects.link(cam); S.camera = cam
    cam.location = mid + d * size * 2.05; cam.data.clip_end = size * 10; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 4; sun.rotation_euler = (math.radians(50), 0, math.radians(TURN + 50)); S.collection.objects.link(sun)
    S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.35, .38, .42, 1); S.world.node_tree.nodes['Background'].inputs[1].default_value = .9
    S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 24; S.cycles.use_denoising = False
    S.render.resolution_x = S.render.resolution_y = int(PX); S.view_settings.view_transform = 'Standard'; S.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print('WROTE', out, thin_tyrm.tris(m), 'triangles')


os.makedirs(a[0], exist_ok=True)
for x in a[1:]:
    p, _, of = x.partition('*')
    show(p, of, os.path.join(os.path.abspath(a[0]), os.path.basename(p)[:-5].replace('~', '_') + '.png'))
