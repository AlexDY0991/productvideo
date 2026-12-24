"""Build the Dream ST library .blend from the official GLB.
usage: python build_st.py <raw.glb> <tex_dir> <out.blend> [lite]
Scale 1 unit = 1 m, nose = -Y, ground contact z = 0. Objects: st_<part>, prop_<corner>_<u|l>"""
import bpy,sys,math,re
from mathutils import Vector,Matrix
src,tex,out=sys.argv[1:4]; lite=len(sys.argv)>4
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
S=0.057
for o in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
ms=[o for o in bpy.data.objects if o.type=='MESH']
# ---------- materials
def img(name,cs='sRGB'):
    im=bpy.data.images.load(f'{tex}/{name}',check_existing=True); im.colorspace_settings.name=cs; im.pack(); return im
def principled(name,col=(.8,.8,.8),m=0,r=.5,coat=0,cr=.03,bump=None,spec=.5,aniso=0,emit=None,estr=0):
    mt=bpy.data.materials.new(name); mt.use_nodes=True; nt=mt.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=m; b.inputs['Roughness'].default_value=r
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=cr; b.inputs['Specular IOR Level'].default_value=spec
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=estr
    if bump:
        sc,st,dist=bump; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=2
        t=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(t.outputs['Object'],n.inputs['Vector'])
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=st; bp.inputs['Distance'].default_value=dist
        nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    return mt
def livery(name,file):
    """flat livery art -> automotive paint: orange/white under clearcoat, charcoal zones satin"""
    mt=principled(name,r=.34,coat=1,cr=.025); nt=mt.node_tree; b=nt.nodes['Principled BSDF']
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=img(file); t.interpolation='Cubic'
    sep=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0],sep.inputs[0])
    mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.1; mr.inputs['From Max'].default_value=.6   # red channel = painted
    nt.links.new(sep.outputs[0],mr.inputs[0])
    def m(lo,hi):
        k=nt.nodes.new('ShaderNodeMapRange'); k.inputs['To Min'].default_value=lo; k.inputs['To Max'].default_value=hi; nt.links.new(mr.outputs[0],k.inputs[0]); return k.outputs[0]
    nt.links.new(m(.42,.30),b.inputs['Roughness']); nt.links.new(m(.25,1.0),b.inputs['Coat Weight']); nt.links.new(m(.2,.02),b.inputs['Coat Roughness'])
    hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value=.92; hs.inputs['Saturation'].default_value=1.05
    nt.links.new(t.outputs[0],hs.inputs['Color']); nt.links.new(hs.outputs[0],b.inputs['Base Color'])
    # faint orange-peel in the coat only
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=55; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],n.inputs['Vector'])
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.035; bp.inputs['Distance'].default_value=.004; nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Coat Normal'])
    return mt
def carbon(name,uvscale=1.0):
    mt=principled(name,r=.4,coat=.7,cr=.1,m=.0,spec=.35); nt=mt.node_tree; b=nt.nodes['Principled BSDF']
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=img('7.png'); t.interpolation='Cubic'
    uv=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(uvscale,)*3
    nt.links.new(uv.outputs['UV'],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs[0])
    g=nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value=1.3; nt.links.new(t.outputs[0],g.inputs[0])
    dk=nt.nodes.new('ShaderNodeVectorMath'); dk.operation='SCALE'; dk.inputs['Scale'].default_value=.42; nt.links.new(g.outputs[0],dk.inputs[0]); nt.links.new(dk.outputs[0],b.inputs['Base Color'])
    s=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0],s.inputs[0]); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value=.12; mr.inputs['To Min'].default_value=.55; mr.inputs['To Max'].default_value=.28; nt.links.new(s.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],b.inputs['Roughness'])
    return mt
black=principled('st_powder',(.018,.018,.02),0,.36,.35,.18,(420,.12,.0006))
anod=principled('st_anod',(.025,.026,.03),.85,.33)
steel=principled('st_steel',(.55,.56,.58),1,.24)
alu=principled('st_alu',(.62,.63,.65),1,.34)
satin=principled('st_satin',(.05,.05,.055),0,.5)
rubber=principled('st_rubber',(.02,.02,.02),0,.7)
pad=principled('st_seatcloth',(.36,.36,.37),0,.72,0,.03,(900,.35,.0012))
white=principled('st_white',(.72,.73,.74),0,.32,.8,.05)
red=principled('st_red',(.55,.03,.01),0,.4)
led=principled('st_led',(0,0,0),0,.3,0,.03,None,.5,0,(.16,1,.05),9)
batt=principled('st_batt',(.03,.03,.034),.2,.42)
MAP={'Material #847':black,'Material #850':steel,'Material #302':alu,'Material #306':alu,'Material #320':alu,'Material #303':steel,'Material #38':black,'Material #849':led,'Material #2821':carbon('st_carbon'),
 'Material #145':satin,'Material #144':rubber,'Material #100':satin,'Material #229':batt,'Material #2825274':white,'Material #278':white,'Material #146':red,'Material #159':red,
 'Material #279111':livery('st_livA','hi_3.png'),'Material #279111|丝印2st-2':livery('st_livB','hi_0.png'),'Material #2791111':livery('st_livC','hi_4.png'),'Material #27911122':livery('st_livN','hi_1.png'),'Material #279111112':livery('st_livM','hi_2.png'),
 'Material #2825331':livery('st_livF','hi_6.png'),'Material #282532911':livery('st_panel','hi_5.png'),'Material #2825329111':livery('st_panel2','hi_5.png')}
for o in ms:
    for sl in o.material_slots:
        n=sl.material.name if sl.material else ''
        if n.startswith('st_'): continue
        n=re.sub(r'\.\d{3}$','',n)
        sl.material=MAP.get(n,satin if n=='' else MAP.get(n) or (red if n in('Material #33','Material #75') else satin))
# ---------- parts
def bb(o):
    ps=[o.matrix_world@Vector(c) for c in o.bound_box]; return Vector([min(p[i] for p in ps) for i in range(3)]),Vector([max(p[i] for p in ps) for i in range(3)])
parts={}
for o in ms:
    a,b=bb(o); c=(a+b)/2; n=o.name; mat=[s.material.name for s in o.material_slots]
    if n.startswith('输入') and (b-a).length>25: k='prop'
    elif abs(c.x)>7.75 and abs(c.y)>17: k='arm_'+('F' if c.y<0 else 'R')+('R' if c.x<0 else 'L')
    elif n.startswith('切除-拉伸2'): k='cowlF'
    elif n.startswith('切除-拉伸1['): k='cowlR'
    elif n.startswith(('BREP_10','BREP_07','BREP_08')) : k='seat'
    elif n.startswith('Plane'): k='panel'+('R' if c.x<0 else 'L')
    elif any('batt' in m for m in mat): k='battery'
    elif c.y>0 and -9.5<c.z<6 and abs(c.x)<4.5 and any(m in('st_rubber',) for m in mat): k='seat'
    elif (n.startswith('1AE78') and any(m=='st_steel' for m in mat)): k='seatpan'
    else: k='frame'
    parts.setdefault(k,[]).append(o)
print({k:len(v) for k,v in parts.items()})
root=bpy.data.objects.new('ST',None); bpy.context.scene.collection.objects.link(root)
G=Matrix.Translation((0,0,12.32*S))@Matrix.Scale(S,4)
for o in ms:
    mw=o.matrix_world.copy(); o.parent=None; o.data=o.data.copy() if o.data.users>1 else o.data; o.data.transform(G@mw); o.matrix_world=Matrix.Identity(4)
# mirrored brand on one side: flip U on the panel whose text reads backwards
def flipU(o):
    for uv in o.data.uv_layers:
        us=[d.uv.x for d in uv.data]; lo,hi=min(us),max(us)
        for d in uv.data: d.uv.x=lo+hi-d.uv.x
for o in parts['panelR']: flipU(o)
bpy.ops.object.select_all(action='DESELECT')
for k,l in parts.items():
    if k=='prop': continue
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in l: o.select_set(True)
    bpy.context.view_layer.objects.active=l[0]
    if len(l)>1: bpy.ops.object.join()
    j=bpy.context.view_layer.objects.active; j.name='st_'+k; j.parent=root
for o in parts['prop']:
    a,b=bb(o) if False else (None,None); vs=[v.co for v in o.data.vertices]
    mn=Vector([min(v[i] for v in vs) for i in range(3)]);mx=Vector([max(v[i] for v in vs) for i in range(3)])
    cx=20.483*S*(1 if (mn.x+mx.x)>0 else -1); cy=(mn.y+mx.y)/2; c=Vector(((mn.x+mx.x)/2,cy,(mn.z+mx.z)/2))
    o.data.transform(Matrix.Translation(-c)); o.location=c; o.parent=root
    o.name='prop_'+('F' if c.y<0 else 'R')+('R' if c.x<0 else 'L')+('_u' if c.z>12.32*S-2*S else '_l')
    print(o.name,[round(x,3) for x in c],[round(x,3) for x in (mx-mn)])
for o in list(bpy.data.objects):
    if o.type=='EMPTY' and o is not root: bpy.data.objects.remove(o)
col=bpy.data.collections.new('ST'); 
for o in [root]+list(root.children): 
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o)
bpy.context.scene.collection.children.link(col)
for o in col.objects:
    if o.type=='MESH':
        for p in o.data.polygons: pass
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
print('saved',out,len(col.objects),sum(len(o.data.polygons) for o in col.objects if o.type=='MESH'))
