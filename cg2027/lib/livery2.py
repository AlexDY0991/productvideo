"""livery2.py <in.blend> <out.blend>: repaint the cowls to the 1:1 surface process file of 2026-10-19.
Paint is placed by position on the airframe (metres, nose -Y), not by the old UV art, so it cannot slide over the parting line.
Orange above the parting line, white line in the groove, charcoal below, twin stripes over nose and tail, two white bands on the side bodies, no race numbers."""
import bpy,sys
src,out=sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=src)
lin=lambda *c:tuple(((v/255)/12.92 if v<=10 else (((v/255)+.055)/1.055)**2.4) for v in c)+(1,)
ORANGE,WHITE,CHAR=lin(255,90,0),lin(255,255,255),lin(61,61,61)
X0=-.0035; GAP,EDGE=.0117,.0767      # stripe centre line, inner and outer half widths
class G:
    def __init__(s,nt): s.n=nt.nodes; s.l=nt.links; tc=s.n.new('ShaderNodeTexCoord'); sp=s.n.new('ShaderNodeSeparateXYZ'); s.l.new(tc.outputs['Object'],sp.inputs[0]); s.x,s.y,s.z=sp.outputs
    def m(s,op,a,b=0,c=None):
        k=s.n.new('ShaderNodeMath'); k.operation=op
        for i,v in enumerate((a,b) if c is None else (a,b,c)):
            if hasattr(v,'node'): s.l.new(v,k.inputs[i])
            else: k.inputs[i].default_value=v
        return k.outputs[0]
    def ramp(s,v,a,b,p,q,smooth=False):
        k=s.n.new('ShaderNodeMapRange'); k.interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR'; s.l.new(v,k.inputs[0])
        for i,t in zip((1,2,3,4),(a,b,p,q)): k.inputs[i].default_value=t
        return k.outputs[0]
    def gt(s,a,b): return s.m('GREATER_THAN',a,b)
    def lt(s,a,b): return s.m('LESS_THAN',a,b)
    def AND(s,*a):
        r=a[0]
        for q in a[1:]: r=s.m('MULTIPLY',r,q)
        return r
    def mix(s,f,a,b):
        k=s.n.new('ShaderNodeMix'); k.data_type='RGBA'; s.l.new(f,k.inputs[0])
        for i,v in((6,a),(7,b)):
            if hasattr(v,'node'): s.l.new(v,k.inputs[i])
            else: k.inputs[i].default_value=v
        return k.outputs[2]
def repaint(name,kind):
    mt=bpy.data.materials.get(name)
    if not mt: print('no',name); return
    nt=mt.node_tree; g=G(nt); tex=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0]; users=[l.to_socket for l in tex.outputs[0].links]
    ax=g.m('ABSOLUTE',g.m('SUBTRACT',g.x,X0)); stripe=g.AND(g.gt(ax,GAP),g.lt(ax,EDGE))
    if kind=='N':
        zb=g.ramp(g.y,-1.56,-1.214,.620,.615); d=g.m('SUBTRACT',g.z,zb); c=g.mix(g.gt(d,0),CHAR,ORANGE); line=g.AND(g.gt(d,0),g.lt(d,.013),g.lt(g.y,-1.388)); c=g.mix(line,c,WHITE); c=g.mix(stripe,c,WHITE)
    elif kind=='S':
        zb=g.ramp(g.y,-1.108,-.465,.608,.598); d=g.m('SUBTRACT',g.z,zb); c=g.mix(g.gt(d,-.0675),CHAR,CHAR)
        for a,b in((-.047,0),(-.111,-.0675)): c=g.mix(g.AND(g.gt(d,a),g.lt(d,b)),c,WHITE)
        c=g.mix(g.gt(d,0),c,ORANGE); c=g.mix(g.gt(d,.030),c,tex.outputs[0])      # the fine pinline of the art stays
    else:
        zb=g.ramp(g.y,1.075,1.20,.709,.656,True); d=g.m('SUBTRACT',g.z,zb); c=g.mix(g.gt(d,0),CHAR,ORANGE); line=g.AND(g.gt(d,0),g.lt(d,.016),g.gt(g.y,1.382)); c=g.mix(line,c,WHITE); c=g.mix(g.AND(stripe,g.gt(g.y,1.15)),c,WHITE)
    for u in users: nt.links.new(c,u)
    print('repainted',name,kind,len(users))
for n,k in(('st_livN','N'),('st_livA','S'),('st_livB','S'),('st_livC','R')): repaint(n,k)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True); print('saved',out)
