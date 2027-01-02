"""repaint.py -- <glb> x <out prefix> <yaw> w<metres>: the pictures of views.py with the draft's paint put right by rule: what burns (strong red and orange) glows, all else
becomes neutral black iron. Shows where the paint shall go, is not the finished paint. Draws on the processor (Cycles), so tools/blender_away.py can send it to srv."""
import os
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'views.py')).read()
a=s.index("sc.render.engine="); b=s.index(";",a)
def repaint():
    for m in bpy.data.materials:
        if not m.node_tree: continue
        t=m.node_tree; N=t.nodes; L=t.links; p=next((n for n in N if n.type=='BSDF_PRINCIPLED'),None)
        if not p or not p.inputs['Base Color'].is_linked: continue
        src=p.inputs['Base Color'].links[0].from_socket
        def math_(op,x,y):
            n=N.new('ShaderNodeMath'); n.operation=op
            for i,v in enumerate((x,y)):
                if isinstance(v,(int,float)): n.inputs[i].default_value=v
                else: L.new(v,n.inputs[i])
            return n.outputs[0]
        c=N.new('ShaderNodeSeparateColor'); L.new(src,c.inputs[0]); r,g,bl=c.outputs
        f=N.new('ShaderNodeMapRange'); f.interpolation_type='SMOOTHSTEP'; f.inputs['From Min'].default_value=.16; f.inputs['From Max'].default_value=.34; L.new(math_('SUBTRACT',r,bl),f.inputs['Value']); fire=f.outputs[0]
        h=N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=.45; h.inputs['Value'].default_value=.42; L.new(src,h.inputs['Color'])
        w=N.new('ShaderNodeMix'); w.data_type='RGBA'; w.blend_type='MULTIPLY'; w.inputs['Factor'].default_value=1; L.new(h.outputs[0],w.inputs['A']); w.inputs['B'].default_value=(1.12,1.0,.84,1)
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(fire,x.inputs['Factor']); L.new(w.outputs['Result'],x.inputs['A']); L.new(src,x.inputs['B']); L.new(x.outputs['Result'],p.inputs['Base Color'])
        L.new(src,p.inputs['Emission Color']); L.new(math_('MULTIPLY',fire,1.6),p.inputs['Emission Strength'])
        for l in list(p.inputs['Roughness'].links): L.remove(l)
        p.inputs['Roughness'].default_value=.62
exec(compile(s[:a]+"sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.use_denoising=False; repaint()"+s[b:],'views.py','exec'))
