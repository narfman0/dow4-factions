"""A finished pack model with far fewer triangles and the same look: the mesh is thinned, laid out anew, and every picture (colour, normal, mask, shares of the army
colours) is baked from the full model on to it (docs/building-performance.md). Needs no recipe. For static models (one joint).

  blender -b --python-exit-code 3 --python tools/thin_rebake.py -- <model.tyrm> <out folder> <triangles> [width height]
Writes <out>/<name>.glb and <name>.share.png; then  /usr/bin/python3 tools/thin_rebake.py --finish <model.tyrm> <out folder>  makes <name>.tyrm and .paint of them."""
import json, os, struct, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import thin_tyrm

if '--finish' in sys.argv:
    from PIL import Image
    import pack_paint
    src, out = sys.argv[2:4]
    n = os.path.basename(src)[:-5]
    m = thin_tyrm.read(src); b = struct.unpack('<6f', m['rest'][:24])
    subprocess.run(['/usr/bin/python3', HERE + '/glb2tyrm.py', f'{out}/{n}.glb', f'{out}/{n}.tyrm', '--no-clips', '--height', str(b[4] - b[1])], check=True)
    if os.path.exists(f'{out}/{n}.share.png'):
        pack_paint.write(f'{out}/{n}.paint', np.asarray(Image.open(f'{out}/{n}.share.png').convert('RGB'), np.float32) / 255)
    x = thin_tyrm.read(f'{out}/{n}.tyrm'); print(thin_tyrm.tris(m), '->', thin_tyrm.tris(x), 'triangles', len(m['pos']), '->', len(x['pos']), 'points', struct.unpack('<6f', x['rest'][:24]), b)
    sys.exit()

import bpy, gzip, math, tempfile
a = sys.argv[sys.argv.index('--') + 1:]
src, out, want = a[0], os.path.abspath(a[1]), int(a[2]); W, H = (int(a[3]), int(a[4])) if len(a) > 4 else (2048, 2048)
name = os.path.basename(src)[:-5]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
m = thin_tyrm.read(src); assert len(m['joints']) == 1 and len(m['subs']) == 1, 'static models with one part only'


def turn(v): v = v * (-1, 1, 1); return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)


def image(data, label, linear):
    f = tempfile.NamedTemporaryFile(suffix='.dds' if data[:4] == b'DDS ' else '.png', delete=False); f.write(data); f.close()
    im = bpy.data.images.load(f.name); im.name = label; im.colorspace_settings.name = 'Non-Color' if linear else 'sRGB'; im.alpha_mode = 'CHANNEL_PACKED'; im.pack(); os.unlink(f.name); return im


idx = m['subs'][0][1].reshape(-1, 3)[:, ::-1]; P = turn(m['pos'])
me = bpy.data.meshes.new('high'); me.from_pydata(P.tolist(), [], idx.tolist()); U = m['uv'][idx.reshape(-1)].copy()
flip = m['tex'][0][1][:4] == b'DDS '
if flip: U[:, 1] = 1 - U[:, 1]
me.uv_layers.new(name='uv').data.foreach_set('uv', U.reshape(-1).astype(np.float32)); me.normals_split_custom_set(turn(m['nrm'])[idx.reshape(-1)].tolist())
high = bpy.data.objects.new('high', me); S.collection.objects.link(high)
base, nor, mask = (image(m['tex'][k][1], n, k > 0) for k, n in enumerate(('base', 'normal', 'mask')))
p = src[:-5] + '.paint'; share = image(gzip.open(p).read()[8:], 'share', True) if os.path.exists(p) else None
mat = bpy.data.materials.new('high'); mat.use_nodes = True; N, L = mat.node_tree.nodes, mat.node_tree.links; me.materials.append(mat)
out_ = N['Material Output']; bsdf = N['Principled BSDF']
def tex(im): t = N.new('ShaderNodeTexImage'); t.image = im; return t
def math_(x): n = N.new('ShaderNodeMath'); n.operation = 'SUBTRACT'; n.inputs[0].default_value = 1; L.new(x, n.inputs[1]); return n.outputs[0]
t = tex(nor); s = N.new('ShaderNodeSeparateColor'); L.new(t.outputs[0], s.inputs[0]); c = N.new('ShaderNodeCombineColor'); c.inputs[2].default_value = 1
L.new(t.outputs[1], c.inputs[0]); L.new(math_(s.outputs[1]) if flip else s.outputs[1], c.inputs[1]); nm = N.new('ShaderNodeNormalMap'); L.new(c.outputs[0], nm.inputs['Color']); L.new(nm.outputs[0], bsdf.inputs['Normal'])
em = N.new('ShaderNodeEmission')

low_me = bpy.data.meshes.new(name); low_me.from_pydata(P.tolist(), [], idx.tolist()); low = bpy.data.objects.new(name, low_me); S.collection.objects.link(low)
bpy.context.view_layer.objects.active = low; low.select_set(True); size = float(np.linalg.norm(P.max(0) - P.min(0)))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=size * 1e-5); bpy.ops.object.mode_set(mode='OBJECT')
d = low.modifiers.new('d', 'DECIMATE'); d.ratio = want / len(idx); bpy.ops.object.modifier_apply(modifier='d')
low_me.polygons.foreach_set('use_smooth', [True] * len(low_me.polygons)); low_me.set_sharp_from_angle(angle=math.radians(40))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0004, area_weight=.3)
bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0008, rotate=True, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
print('THIN', len(idx), '->', len(low_me.polygons), 'triangles')
lm = bpy.data.materials.new(name); lm.use_nodes = True; low_me.materials.append(lm); ln, ll = lm.node_tree.nodes, lm.node_tree.links
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 4; S.cycles.use_denoising = False
b = S.render.bake; b.use_selected_to_active = True; b.cage_extrusion = size * .006; b.max_ray_distance = size * .015; b.margin = 6; b.use_pass_direct = b.use_pass_indirect = False
high.select_set(True); bpy.context.view_layer.objects.active = low


def bake(kind, label, linear, socket=None):
    im = bpy.data.images.new(label, W, H, alpha=False); im.colorspace_settings.name = 'Non-Color' if linear else 'sRGB'
    t = ln.new('ShaderNodeTexImage'); t.image = im; ln.active = t
    if socket: L.new(socket, em.inputs[0]); L.new(em.outputs[0], out_.inputs['Surface'])
    else: L.new(bsdf.outputs[0], out_.inputs['Surface'])
    bpy.ops.object.bake(type=kind); im.pack(); print('BAKED', label, flush=True); return im, t


n_, nt = bake('NORMAL', 'normal_low', True); tb, tm = tex(base), tex(mask)
b_, bt = bake('EMIT', 'base_low', False, tb.outputs[0]); r_, rt = bake('EMIT', 'mask_low', True, tm.outputs[0]); s_, st = bake('EMIT', 'smooth_low', True, tm.outputs[1])
if share:
    q, _ = bake('EMIT', 'share_low', True, tex(share).outputs[0]); q.filepath_raw = f'{out}/{name}.share.png'; q.file_format = 'PNG'; q.save()
def px(im): v = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(v); return v.reshape(-1, 4)
k, sm = px(r_), px(s_); orm = np.stack([k[:, 1], 1 - sm[:, 0], k[:, 0], np.ones(len(k))], 1).astype(np.float32)
o = bpy.data.images.new('orm_low', W, H, alpha=False); o.colorspace_settings.name = 'Non-Color'; o.pixels.foreach_set(orm.ravel()); o.pack()
glow = k[:, 2].max() > .05
B = ln['Principled BSDF']; ll.new(bt.outputs[0], B.inputs['Base Color'])
ot = ln.new('ShaderNodeTexImage'); ot.image = o; sep = ln.new('ShaderNodeSeparateColor'); ll.new(ot.outputs[0], sep.inputs[0]); ll.new(sep.outputs[1], B.inputs['Roughness']); ll.new(sep.outputs[2], B.inputs['Metallic'])
nn = ln.new('ShaderNodeNormalMap'); ll.new(nt.outputs[0], nn.inputs['Color']); ll.new(nn.outputs[0], B.inputs['Normal'])
g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat'); gn = ln.new('ShaderNodeGroup'); gn.node_tree = g; ll.new(sep.outputs[0], gn.inputs[0])
if glow:
    e = bpy.data.images.new('glow_low', W, H, alpha=False); v = px(b_).copy(); v[:, :3] *= k[:, 2:3]; e.pixels.foreach_set(v.ravel()); e.pack(); et = ln.new('ShaderNodeTexImage'); et.image = e; ll.new(et.outputs[0], B.inputs['Emission Color']); B.inputs['Emission Strength'].default_value = 1
bpy.data.objects.remove(high); low.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{out}/{name}.glb', export_format='GLB', use_selection=True, export_tangents=False, export_animations=False)
print('WROTE', f'{out}/{name}.glb', 'glow' if glow else 'no glow')
