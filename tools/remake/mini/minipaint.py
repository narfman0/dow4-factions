"""Display-miniature paint for remakes, one rule set for a whole army: flat coat, dark panel lines, thin edge highlights in two steps, gold raised borders.
mini_materials(K, "black") instead of the recipe's own materials(); the kit bakes it like any other material. Another warband = another line in SCHEMES."""
import bpy
from kit import srgb, FINAL
GOLD = ((150, 100, 42), (46, 25, 12), (212, 160, 78), (255, 228, 160))
STEEL = ((84, 84, 90), (18, 18, 21), (138, 140, 148), (196, 200, 208))
DARK = ((40, 39, 42), (12, 12, 14), (74, 76, 82), (118, 124, 132))
SCHEMES = {  # coat, second coat, broad highlight, fine highlight
    "black": ((42, 41, 44), (34, 33, 36), (92, 110, 128), (168, 200, 224)),
    "red": ((120, 20, 20), (50, 48, 52), (186, 50, 36), (238, 138, 100)),
}
MUD = (112, 88, 64)



BONE = ((196, 158, 96), (66, 38, 18), (232, 204, 146), (255, 242, 206))
RED = ((126, 22, 22), (38, 6, 8), (190, 54, 42), (246, 150, 120))


def derive(c):
    """Shade, highlight and fine edge of any base colour."""
    return c, tuple(q * .20 for q in c), tuple(min(255, q * 1.45 + 22) for q in c), tuple(min(255, q * 1.25 + 105) for q in c)


def chaos(scheme):
    coat, coat2, hi, top = SCHEMES[scheme]
    a, b = (coat, (9, 9, 12), hi, top), (coat2, (8, 8, 11), hi, top)
    return {  # palette, metal, rough, mud
        "armour": (a, 0, .48, .55), "panel": (b, 0, .5, .55), "worn": (a, 0, .48, 1), "belly": (DARK, .1, .7, .6), "trim": (GOLD, .55, .36, .3), "emblem": (GOLD, .55, .34, 0), "star": (GOLD, .55, .34, 0),
        "metal": (STEEL, .55, .42, .3), "barrel": (((94, 94, 100),) + STEEL[1:], .65, .34, 0), "optic": (((66, 54, 54), (16, 12, 12), (110, 92, 90), (168, 148, 142)), .2, .5, 0),
        "dark": (((24, 24, 27), (6, 6, 8), (48, 50, 56), (84, 88, 96)), .1, .7, 0), "track": (((96, 94, 100), (20, 18, 19), (146, 146, 154), (202, 204, 210)), .5, .46, .8), "rubber": (DARK, 0, .8, .8),
        "glass": (((44, 56, 70), (10, 12, 17), (104, 126, 148), (190, 206, 218)), 0, .16, 0), "bone": (BONE, .2, .42, 0), "parch": (((196, 176, 140), (88, 62, 38), (226, 212, 182), (246, 238, 216)), 0, .75, 0),
        "wax": (((150, 30, 28), (50, 8, 10), (206, 70, 58), (246, 150, 130)), 0, .35, 0), "gold": (GOLD, .55, .34, 0), "gilt": (GOLD, .55, .34, 0), "relief": (b, 0, .5, .3), "black": (b, 0, .5, .3),
        "steel": (STEEL, .6, .38, 0), "blade": (STEEL, .55, .42, .5), "paint": (RED, 0, .5, 0), "blood": (RED, 0, .4, 0), "gore": (RED, 0, .4, 0), "skull": (BONE, 0, .6, 0), "horn": (BONE, 0, .5, 0)}


LAMPS = {"lens": ((30, 34, 40), 0), "redeye": ((226, 30, 34), .5), "redlens": ((150, 18, 26), .18)}


def paint(K, name, pal, metal=0., rough=.5, mud=0., extra=None):
    """One material of the display-miniature look, baked by the kit like any other."""
    base, low, high, tip = pal
    size = K.size.length
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    def put(v, s):
        if hasattr(v, "is_output"): l.new(v, s)
        else: s.default_value = v

    def M(op, a, c):
        x = n.new("ShaderNodeMath"); x.operation = op; put(a, x.inputs[0]); put(c, x.inputs[1]); return x.outputs[0]

    def R(v, lo, hi_, a=0., c=1.):
        r = n.new("ShaderNodeMapRange"); l.new(v, r.inputs[0])
        for i, q in enumerate((lo, hi_, a, c)): r.inputs[i + 1].default_value = q
        return r.outputs[0]

    def X(f, a, c):
        x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; put(f, x.inputs[0])
        for i, v in ((6, a), (7, c)): put(v if hasattr(v, "is_output") else srgb(v), x.inputs[i])
        return x.outputs[2]
    ge, sx, co = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeTexCoord")
    l.new(ge.outputs["Normal"], sx.inputs[0]); nz = sx.outputs[2]
    pos = n.new("ShaderNodeSeparateXYZ"); l.new(co.outputs["Object"], pos.inputs[0])

    def noise(s, detail=5, rough_=.6):
        t = n.new("ShaderNodeTexNoise"); l.new(co.outputs["Object"], t.inputs["Vector"])
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value, t.inputs["Roughness"].default_value = s, detail, rough_; return t.outputs[0]

    def edge(w, lo, hi_):
        v, d = n.new("ShaderNodeBevel"), n.new("ShaderNodeVectorMath"); v.samples = 8 if FINAL else 4; v.inputs[0].default_value = w; d.operation = "DOT_PRODUCT"
        l.new(v.outputs[0], d.inputs[0]); l.new(ge.outputs["Normal"], d.inputs[1]); return R(d.outputs["Value"], hi_, lo), v.outputs[0]

    def ao(dist):
        a = n.new("ShaderNodeAmbientOcclusion"); a.samples = 10 if FINAL else 4; a.inputs["Distance"].default_value = dist; return a.outputs["AO"]
    k = size / 7.7                                              # the rules were set on a 5.5 m tank
    near, wide, blot = ao(.085 * k), ao(.5 * k), noise(1.6 / k, 4)
    glaze = tuple(q * 1.55 + 10 for q in base)
    ground = base
    if extra:                                                   # the recipe's own pattern (camouflage), on the flat coat
        g = n.new("ShaderNodeRGB"); g.outputs[0].default_value = srgb(base); ground = extra(n, l, g.outputs[0]) or g.outputs[0]
    c = X(M("MULTIPLY", R(nz, -.2, 1), R(blot, .35, .7, .05, .50)), ground, glaze)           # soft glaze of the highlight on faces turned up
    c = X(R(wide, .25, .85, .60, 0), c, low)
    c = X(R(near, .45, .86, .95, 0), c, low)                                              # panel lines
    if mud:
        z, speck = pos.outputs[2], noise(16 / k, 9, .75)
        f = M("MULTIPLY", R(z, 1.25 * k, .45 * k), R(speck, .47, .58))
        c = X(M("MULTIPLY", f, .80 * mud), c, MUD)
    clear, up = R(near, .62, .88), R(nz, -.5, .6, .4, 1)
    e1, _v = edge(.042 * k, .90, .985); e2, vn = edge(.022 * k, .88, .975)
    c = X(M("MULTIPLY", M("MULTIPLY", e1, clear), M("MULTIPLY", up, .50)), c, high)
    c = X(M("MULTIPLY", M("MULTIPLY", e2, clear), M("MULTIPLY", up, R(noise(5 / k, 3), .30, .42, .80, 1))), c, tip)
    l.new(c, b.inputs["Base Color"]); l.new(R(blot, .3, .7, rough - .05, rough + .07), b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = metal; b.inputs["Emission Strength"].default_value = 0
    bu = n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = .12, .006 * k
    l.new(noise(40 / k, 3), bu.inputs["Height"]); l.new(vn, bu.inputs["Normal"]); l.new(bu.outputs[0], b.inputs["Normal"])
    K.mat_index[name] = len(K.mats); K.mats.append(m)


def lamp(K, name, c, g):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    ge, sx, r, x = (n.new("ShaderNode" + t) for t in ("NewGeometry", "SeparateXYZ", "MapRange", "Mix"))
    x.data_type = "RGBA"; l.new(ge.outputs["Normal"], sx.inputs[0]); l.new(sx.outputs[2], r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value = .1, .9
    l.new(r.outputs[0], x.inputs[0]); x.inputs[6].default_value, x.inputs[7].default_value = srgb(c), srgb(tuple(min(255, q + 95) for q in c)); l.new(x.outputs[2], b.inputs["Base Color"])
    rr = n.new("ShaderNodeValue"); rr.outputs[0].default_value = .15; l.new(rr.outputs[0], b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = 0; l.new(x.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = g
    K.mat_index[name] = len(K.mats); K.mats.append(m)


def put_on(Kit, scheme="black", roles=None):
    """From now on every K.mat() of a recipe gives this look. Chaos names go by the army's table, all other colours are shaded from the recipe's own base.
    `roles` = {name: (palette or sRGB base, metal, rough, mud)} overrides single names."""
    def mat(self, name, base, low=None, high=None, rough=.5, metal=0.0, glow=0.0, extra=None, **_):
        t = dict(chaos(scheme) if self.race == "chaos" else {}, **(roles or {}))
        if name in LAMPS:
            return lamp(self, name, *(LAMPS[name] if self.race == "chaos" or name != "lens" else (tuple(base), .3)))
        if name in t:
            pal, me, ro, mu = t[name]
            return paint(self, name, pal if hasattr(pal[0], "__len__") else derive(pal), me, ro, mu, None)
        paint(self, name, derive(tuple(base)), .5 if metal >= .2 else 0., rough, .6, extra if self.race != "chaos" else None)
    Kit.mat = mat
    made = Kit.__init__

    def init(self, *a, **k):
        made(self, *a, **k)
        if self.race == "chaos":                                # ornament materials the shared parts may ask for
            for q in ("bone", "parch", "wax"): self.mat(q, (128, 128, 128))
    Kit.__init__ = init
