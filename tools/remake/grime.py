"""grime(K, k): painted-in age over every finished material of a remake, k = strength (0 = none, 1 = like the old pictures, 1.5 = heavy).
Soot in corners and under overhangs, light from above, dark runs down the sides, rust in the seams, dirt low down. Goes into the colour
and roughness pictures, so the game's own light and shadow still work on top. Lamps and glass are left alone.
lift = open plates lighter, so the dark seams stand out; patch = broad dirty clouds: low on camouflage, where they read as more camouflage."""
from kit import srgb


def grime(K, k=1.0, lift=1.0, rusty=1.0, patch=1.0, skip=("glass", "lens", "redeye", "redlens"), soot=(17, 15, 14), run=(24, 20, 17), rust=(112, 58, 28), low=(104, 86, 62)):
    for m in K.mats:
        if m.name.split(".")[0] in skip:
            continue
        n, l = m.node_tree.nodes, m.node_tree.links
        b = n["Principled BSDF"]

        def math(op, a, c=None):
            x = n.new("ShaderNodeMath")
            x.operation = op
            for s, v in zip(x.inputs, (a, c)):
                if v is None:
                    continue
                if hasattr(v, "is_output"):
                    l.new(v, s)
                else:
                    s.default_value = v
            return x.outputs[0]

        def ramp(v, lo, hi, a=0., c=1.):
            r = n.new("ShaderNodeMapRange")
            l.new(v, r.inputs[0])
            for i, q in enumerate((lo, hi, a, c)):
                r.inputs[i + 1].default_value = q
            return r.outputs[0]

        def mix(kind, f, a, c):
            x = n.new("ShaderNodeMix")
            x.data_type, x.blend_type = "RGBA", kind
            if hasattr(f, "is_output"):
                l.new(f, x.inputs[0])
            else:
                x.inputs[0].default_value = f
            l.new(a, x.inputs[6])
            if hasattr(c, "is_output"):
                l.new(c, x.inputs[7])
            else:
                x.inputs[7].default_value = srgb(c)
            return x.outputs[2]
        co = n.new("ShaderNodeTexCoord").outputs["Object"]

        def noise(size, stretch=(1, 1, 1), detail=6, rough=.6):
            p, t = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise")
            p.inputs["Scale"].default_value = stretch
            l.new(co, p.inputs[0])
            l.new(p.outputs[0], t.inputs["Vector"])
            t.inputs["Scale"].default_value, t.inputs["Detail"].default_value, t.inputs["Roughness"].default_value = size, detail, rough
            return t.outputs[0]
        ao = n.new("ShaderNodeAmbientOcclusion")
        ao.inputs["Distance"].default_value, ao.samples = .45, 6
        ge, sp, sz = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeSeparateXYZ")
        l.new(ge.outputs["Normal"], sp.inputs[0])
        l.new(co, sz.inputs[0])
        nz, z = sp.outputs[2], sz.outputs[2]
        shut = ramp(ao.outputs["AO"], .30, .92, 1, 0)
        side = ramp(math("ABSOLUTE", nz), .35, .8, 1, 0)
        f_soot = math("MULTIPLY", math("MULTIPLY", shut, ramp(noise(2.6), .36, .62, .35, 1)), min(.92 * k, .95))
        f_run = math("MULTIPLY", math("MULTIPLY", ramp(noise(3.2, (3.2, 3.2, .28), 5), .50, .66), side), min(.55 * k, .85))
        f_rust = math("MULTIPLY", math("MULTIPLY", ramp(noise(5, detail=8, rough=.72), .47, .60), ramp(shut, .06, .36)), min(.60 * k * rusty, .9))
        f_low = math("MULTIPLY", math("MULTIPLY", ramp(z, 1.25, .2), ramp(noise(5, detail=8), .38, .60, .15, 1)), min(.70 * k, .9))
        f_patch = math("MULTIPLY", ramp(noise(1.5, detail=8, rough=.68), .50, .66), min(.42 * k * patch, .7))
        c = b.inputs["Base Color"].links[0].from_socket
        up = n.new("ShaderNodeCombineColor")                 # open plates lighter, so the dark seams have something to stand against
        glows = b.inputs["Emission Strength"].default_value > 0
        gain = ramp(ao.outputs["AO"], .55, 1., 1., .62 if glows else lift)   # a sign that glows is bright enough already
        for i in range(3):
            l.new(gain, up.inputs[i])
        c = mix("MULTIPLY", 1., c, up.outputs[0])
        for f, colour in ((f_low, low), (f_patch, run), (f_run, run), (f_soot, soot), (f_rust, rust)):
            c = mix("MIX", f, c, colour)
        g = n.new("ShaderNodeCombineColor")
        lit = ramp(nz, -.6, 1, 1 - .42 * min(k, 1.3), 1 + .14 * k)
        for i in range(3):
            l.new(lit, g.inputs[i])
        l.new(mix("MULTIPLY", 1., c, g.outputs[0]), b.inputs["Base Color"])
        if b.inputs["Emission Strength"].default_value:          # a painted sign that glows a little: dirty too, and hardly glowing
            l.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value *= .12
        r = b.inputs["Roughness"].links[0].from_socket
        l.new(math("MINIMUM", math("ADD", r, math("MULTIPLY", math("MAXIMUM", f_soot, f_run), .28)), .95), b.inputs["Roughness"])
