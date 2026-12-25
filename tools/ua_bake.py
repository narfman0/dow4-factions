"""The parts of the bake in tools/ua_convert.py that do not need a DoW model, so they can be tried on a made-up
scene (tools/bake_selftest.py runs them in Blender; nothing here reads a game file).

Why they exist (measured on the first full art build with tools/glb_black.py, see docs/requests.md, batch 4):

  outside the picture   Blender bakes a mesh into the 0..1 square of its UV map and nowhere else. DoW models keep
                        parts of a texture's faces in other tiles (tiled bricks, a hull laid out at u -1..0, a
                        mirrored half): those faces are never written, and the exported material then shows
                        them the cleared, black picture through the repeat wrap. For a material that has such
                        faces the colour is baked through a flat square that covers exactly the 0..1 tile
                        instead (bake_flat): a DoW material's colour depends on the texture coordinate alone
                        (diffuse, team-colour layers, badge), so that picture is right for every face of the
                        material wherever its coordinates lie, whole tiles away or across a tile border.
  faded meshes          blender_dow keys a mesh's visibility on the object colour's alpha, leaves the last
                        animation that lists the mesh assigned to it, and wires that alpha into the material.
                        A mesh whose last animation hides it at the scene's frame bakes black, and it writes
                        that black over the texels the visible meshes of the same material use (one staff
                        hidden, the other shown, both on the same patch of the texture). Such meshes are
                        given alpha 1 for the bake (unfade).
  meshes without faces  one of them in the selection makes the whole bake fail ("No faces found in the
                        object"): they are left out (with_faces).
"""
import numpy as np

UV_EDGE = 0.01  # the same margin tools/glb_black.py calls "outside the picture"


def with_faces(objs):
    return [o for o in objs if len(o.data.polygons) > 0]


def faded(objs, depsgraph):
    """[(object, alpha)] for the meshes whose evaluated object colour alpha is below 1 right now."""
    out = []
    for o in objs:
        try:
            alpha = float(o.evaluated_get(depsgraph).color[3])
        except (ReferenceError, RuntimeError):
            alpha = float(o.color[3])
        if alpha < 0.999:
            out.append((o, alpha))
    return out


def unfade(objs):
    """Alpha 1 and no animation on these mesh objects (the export takes every mesh's animation off anyway; a
    mesh action only carries the visibility keys)."""
    for o in objs:
        if o.animation_data is not None:
            o.animation_data.action = None
        o.color[3] = 1.0


def uv_triangles(obj):
    """(uv (n, 3, 2) as Blender holds them (v up), area (n,), material slot index (n,)) of a mesh object's
    triangles, None when it has no faces or no UV map."""
    me = obj.data
    if not len(me.polygons) or me.uv_layers.active is None:
        return None
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    if not n:
        return None
    loops = np.empty(n * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("loops", loops)
    area = np.empty(n, dtype=np.float32)
    me.loop_triangles.foreach_get("area", area)
    slot = np.empty(n, dtype=np.int32)
    me.loop_triangles.foreach_get("material_index", slot)
    uv = np.empty(len(me.loops) * 2, dtype=np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    return uv.reshape(-1, 2)[loops].reshape(n, 3, 2).astype(np.float64), area.astype(np.float64), slot


def _of_material(obj, mat_name):
    got = uv_triangles(obj)
    if got is None:
        return None
    uv, area, slot = got
    names = [s.material.name if s.material else None for s in obj.material_slots]
    keep = np.array([i < len(names) and names[i] == mat_name for i in slot], dtype=bool)
    return uv[keep], area[keep]


def outside_share(users, mat_name):
    """Share of a material's surface (over these mesh objects) in triangles with a corner outside 0..1."""
    out = total = 0.0
    for o in users:
        got = _of_material(o, mat_name)
        if got is None:
            continue
        uv, area = got
        off = ((uv < -UV_EDGE) | (uv > 1.0 + UV_EDGE)).any(axis=(1, 2))
        out += float(area[off].sum())
        total += float(area.sum())
    return out / total if total > 0 else 0.0


def bake_flat(bpy, material):
    """Bake the material's colour into its active image node through a square that covers the 0..1 tile, in
    place of what the meshes wrote there. Raises RuntimeError like any bake."""
    me = bpy.data.meshes.new("ua_bake_tile")
    me.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)])
    layer = me.uv_layers.new(name="UVMap")
    for loop in me.loops:
        co = me.vertices[loop.vertex_index].co
        layer.data[loop.index].uv = (co.x, co.y)
    me.materials.append(material)
    ob = bpy.data.objects.new("ua_bake_tile", me)
    bpy.context.scene.collection.objects.link(ob)
    try:
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, use_clear=True, margin=0)
    finally:
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(me)


def diffuse_node(nt):
    return next((n for n in nt.nodes if n.bl_idname == 'ShaderNodeTexImage' and n.label == 'diffuse' and n.image), None)


def bake_size(diffuse, max_bake):
    w, h = (diffuse.image.size if diffuse else (256, 256))
    if not w or not h:
        w, h = 256, 256
    scale = min(1.0, max_bake / max(w, h))
    return max(8, int(w * scale)), max(8, int(h * scale))


def bake_target(bpy, nt, mname, w, h):
    img = bpy.data.images.new(f'bake_{mname}', w, h, alpha=True)
    node = nt.nodes.new('ShaderNodeTexImage')
    node.image = img
    for n in nt.nodes:
        n.select = False
    node.select = True
    nt.nodes.active = node
    return img, node


def select_only(bpy, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.hide_set(False)
        o.hide_render = False
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


def bake_materials(bpy, meshes, shown, bake_mode='all', alpha_mode='auto', max_bake=1024, flat_colour=(0.5, 0.5, 0.5),
                   warn=print, note=print, repair=True):
    """Bake every material's final colour into one image each (the glTF base colour).

    meshes: every mesh object of the model; shown: the ones the model shows (the black check looks at those).
    bake_mode: 'each' = one bake per material (the Tyranid set was made that way), 'all' = one bake for all.
    flat_colour: linear RGB for a material that has no picture of its own and bakes black.
    repair=False is the bake as it was before the three repairs above (the self-test compares the two).
    -> {"baked": {material: (image, has alpha)}, "flat": {material: colour}, "tiles": {material: share outside},
        "unfaded": [(mesh, alpha it had)], "faceless": [mesh], "findings": [black surfaces, tools/glb_black.py]}
    """
    import glb_black
    import ua_select
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 1
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True
    scene.render.bake.margin = 4

    faceless = [o for o in meshes if len(o.data.polygons) == 0] if repair else []
    mat_users = {}
    for o in meshes:
        for s in o.material_slots:
            if s.material:
                users = mat_users.setdefault(s.material.name, [])
                if o not in faceless:
                    users.append(o)
    if faceless:
        note(f'NOTE: {len(faceless)} meshes without faces left out of the bake: ' + ', '.join(o.name for o in faceless[:8])
             + (f' and {len(faceless) - 8} more' if len(faceless) > 8 else ''))
        mat_users = {m: u for m, u in mat_users.items() if u}  # nothing to bake for a material no face uses

    unfaded = []
    if repair:
        was = faded(with_faces(meshes), bpy.context.evaluated_depsgraph_get())
        if was:
            unfade([o for o, _a in was])
            unfaded = [(o.name, round(a, 3)) for o, a in was]
            note(f'NOTE: {len(was)} meshes the last animation fades at the bake frame are baked at full alpha: '
                 + ', '.join(n for n, _a in unfaded[:8]) + (f' and {len(unfaded) - 8} more' if len(unfaded) > 8 else ''))
    tiles = {}
    if repair:
        for mname, users in mat_users.items():
            share = outside_share(users, mname)
            if share > 0:
                tiles[mname] = round(share, 4)
        if tiles:
            note('NOTE: materials with faces outside the 0..1 square of their picture, baked through the whole tile: '
                 + ', '.join(f'{m} ({s * 100:.0f} %)' for m, s in tiles.items()))

    def flat(mname):
        try:
            bake_flat(bpy, bpy.data.materials[mname])
        except RuntimeError as e:
            warn(f'bake through the whole tile failed for {mname}: {e}')

    for mname in mat_users:
        nt = bpy.data.materials[mname].node_tree
        if nt is not None and alpha_mode == 'ignore':
            # blender_dow wires diffuse alpha into Principled Alpha; where it is 0 the colour pass bakes black
            for n in nt.nodes:
                if n.bl_idname == 'ShaderNodeBsdfPrincipled':
                    for l in list(n.inputs['Alpha'].links):
                        nt.links.remove(l)
                    n.inputs['Alpha'].default_value = 1.0

    # --bake all: give EVERY material its bake image first, then bake all meshes in one call. Baking one
    # material at a time (the default, kept because the Tyranid set was made with it) also bakes the other
    # materials of any shared mesh into whatever image node is active in them, which can be their own
    # diffuse texture: that texture is cleared and the material later bakes black (wraithlord body,
    # Grey Knight dreadnought torso, ...).
    prepared = {}
    if bake_mode == 'all':
        for mname in mat_users:
            nt = bpy.data.materials[mname].node_tree
            if nt is None:
                continue
            diffuse = diffuse_node(nt)
            w, h = bake_size(diffuse, max_bake)
            alpha = None
            if diffuse is not None and tuple(diffuse.image.size) == (w, h):
                dpx = np.empty(w * h * 4, dtype=np.float32)
                diffuse.image.pixels.foreach_get(dpx)
                alpha = dpx.reshape(h, w, 4)[:, :, 3].copy()
            prepared[mname] = bake_target(bpy, nt, mname, w, h) + (w, h, alpha)
        if prepared:
            select_only(bpy, sorted({o for m in prepared for o in mat_users[m]}, key=lambda o: o.name))
            try:
                bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=True, margin=4)
            except RuntimeError as e:
                note(f'BAKE ERROR (all materials): {e}')
                warn(f'bake failed for all materials: {e}')
                for mname, (img, node, *_rest) in prepared.items():
                    bpy.data.materials[mname].node_tree.nodes.remove(node)
                prepared = {}
            for mname in tiles:
                if mname in prepared:
                    flat(mname)

    baked, flats, pictures = {}, {}, {}
    for mname, users in mat_users.items():
        mat = bpy.data.materials[mname]
        nt = mat.node_tree
        if nt is None:
            continue
        diffuse = diffuse_node(nt)
        alpha = None
        if bake_mode == 'all':
            if mname not in prepared:
                continue
            img, node, w, h, alpha = prepared[mname]
        else:
            w, h = bake_size(diffuse, max_bake)
            img, node = bake_target(bpy, nt, mname, w, h)
            # Bake needs a principled colour without alpha cut; DIFFUSE colour pass reads Base Color.
            select_only(bpy, users)
            try:
                bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=True, margin=4)
            except RuntimeError as e:
                note(f'BAKE ERROR {mname}: {e}')
                warn(f'bake failed {mname}: {e}')
                nt.nodes.remove(node)
                continue
            if mname in tiles:
                flat(mname)
            if diffuse is not None and diffuse.image.size[0] == w and diffuse.image.size[1] == h:
                dpx = np.empty(w * h * 4, dtype=np.float32)
                diffuse.image.pixels.foreach_get(dpx)
                alpha = dpx.reshape(h, w, 4)[:, :, 3]
        px = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        px = px.reshape(h, w, 4)
        _black = ua_select.black_share(px)
        if not repair:
            # the check as it was: a bake that came out black still "succeeds"
            if _black > 0.98:
                warn(f'black bake {mname} ({_black * 100:.1f} % of its baked pixels are black)')
        elif diffuse is None and _black > 0.999:
            # no picture to bake from (the material names none, or the file is missing) and nothing but black
            # came out: a flat colour instead of a black picture
            warn(f'no source picture for {mname} and its bake is black: drawn in the flat team colour instead')
            nt.nodes.remove(node)
            bpy.data.images.remove(img)
            flats[mname] = tuple(flat_colour)
            srgb = [255.0 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055) for c in flat_colour]
            pictures[mname] = {"picture": None, "colour": tuple(srgb)}
            continue
        has_alpha = False
        # DoW uses diffuse alpha as opacity only when the alpha link is live
        if alpha_mode != 'ignore' and alpha is not None and alpha.min() < 0.5:
            px[:, :, 3] = alpha
            has_alpha = True
        elif alpha is None or alpha_mode == 'ignore' or bake_mode == 'all':
            px[:, :, 3] = 1.0
        img.pixels.foreach_set(px.ravel())
        img.pack()
        nt.nodes.remove(node)
        baked[mname] = (img, has_alpha)
        pictures[mname] = {"picture": picture(px), "cutoff": 128 if has_alpha else None}

    findings = []
    if repair:
        # what the eye will see: the surface of the shown meshes, sampled through the baked pictures
        findings = glb_black.judge(parts([o for o in shown if o not in faceless]), pictures)["findings"]
        seen = set()
        for f in findings:
            if f["material"] not in seen:  # one line per material, its largest finding
                seen.add(f["material"])
                warn(f'black bake {f["material"]} ({glb_black.describe(f)})')
    return {"baked": baked, "flat": flats, "tiles": tiles, "unfaded": unfaded,
            "faceless": [o.name for o in faceless], "findings": findings}


def plain_materials(bpy, baked, flats=None):
    """Replace each baked material's node tree with a plain Principled shader reading the baked picture (or, for
    a material without a picture, a flat colour): what the glTF exporter can write."""
    for mname, (img, has_alpha) in baked.items():
        mat = bpy.data.materials[mname]
        nt = mat.node_tree
        for n in list(nt.nodes):
            if n.bl_idname == 'ShaderNodeGroup' or n.bl_idname != 'ShaderNodeOutputMaterial':
                nt.nodes.remove(n)
        out = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeOutputMaterial')
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = img
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        if has_alpha:
            nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
            mat.blend_method = 'CLIP' if hasattr(mat, 'blend_method') else None
        bsdf.inputs['Roughness'].default_value = 0.8
        bsdf.inputs['Metallic'].default_value = 0.0
        nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    for mname, colour in (flats or {}).items():
        nt = bpy.data.materials[mname].node_tree
        for n in list(nt.nodes):
            if n.bl_idname != 'ShaderNodeOutputMaterial':
                nt.nodes.remove(n)
        out = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeOutputMaterial')
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
        bsdf.inputs['Base Color'].default_value = (colour[0], colour[1], colour[2], 1.0)
        bsdf.inputs['Roughness'].default_value = 0.8
        bsdf.inputs['Metallic'].default_value = 0.0
        nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])


def parts(objs):
    """The meshes as tools/glb_black.py's judge() wants them: one part per mesh and material, v counted from the
    picture's first row (as in the exported file)."""
    out = []
    for o in objs:
        got = uv_triangles(o)
        if got is None:
            continue
        uv, area, slot = got
        uv = uv.copy()
        uv[:, :, 1] = 1.0 - uv[:, :, 1]
        scale = abs(o.matrix_world.to_3x3().determinant()) ** (2.0 / 3.0)
        for i, s in enumerate(o.material_slots):
            keep = slot == i
            if s.material is None or not keep.any():
                continue
            out.append({"mesh": o.name, "material": s.material.name, "uv": uv[keep], "area": area[keep] * scale})
    return out


def picture(px):
    """A baked image's pixels (height, width, 4 floats, Blender's bottom row first) as judge() wants a picture."""
    return (np.clip(px[::-1], 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
