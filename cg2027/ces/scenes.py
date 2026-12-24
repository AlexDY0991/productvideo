import sys; sys.path.insert(0,'/home/user/productvideo/cg2027/lib')
from kit import *
import numpy as np, random
SP='/tmp/claude-0/s/348198099212/scratchpad'
HDR=f'{SP}/hdri'; FONT=f'{SP}/fonts'
OR=(1,.102,.0)
# ------------------------------------------------------------------ craft
class Craft:
    def __init__(s,lite=False,pilot=True,smear=False):
        s.d=load_st(lite); s.root=s.d['ST']; s.root.rotation_mode='XYZ'; s.props=[o for n,o in s.d.items() if n.startswith('prop_')]
        s.home={o.name:o.location.copy() for o in s.d.values()}; s.pilot=None; s.smear=[]
        if pilot:
            with bpy.data.libraries.load(f'{LIB}/pilot.blend') as (a,b): b.collections=['PILOT']
            link_col(b.collections[0]); p={o.name:o for o in b.collections[0].objects}; s.pilot=p['PILOT']; s.pilot.parent=s.root; s.helmet=p['p_helmet']; s.hrot=s.helmet.rotation_euler.copy()
        if smear:
            for o in s.props: o.hide_render=True; s.smear.append(s._smear(o))
    def _smear(s,p):
        """blade smear: annulus whose alpha follows two blurred blades (physically ~50 deg of shutter travel)"""
        nr,na=14,180; R=.76; me=bpy.data.meshes.new('smear'); V=[];F=[];A=[]
        for j in range(nr+1):
            r=lerp(.07,R,j/nr)
            for i in range(na):
                a=2*math.pi*i/na; V.append((r*math.cos(a),r*math.sin(a),(.075*(r/R)**2))); w=0
                for k in(0,1):
                    d=(a-k*math.pi)%(2*math.pi); wd=.62; ch=.055/r
                    e=clamp((d)/max(ch,.05))*clamp((wd+ch-d)/max(ch,.12)) if d<wd+ch else 0
                    w=max(w,e*(.45+.55*d/(wd+ch)))
                A.append(clamp(w*(.62 if r>.12 else .9)*min(1,(R-r)/.02+.35)+.035))
        for j in range(nr):
            for i in range(na): F.append((j*na+i,j*na+(i+1)%na,(j+1)*na+(i+1)%na,(j+1)*na+i))
        me.from_pydata(V,[],F); at=me.attributes.new('al','FLOAT','POINT'); at.data.foreach_set('value',A)
        if 'smear' not in bpy.data.materials:
            m=bpy.data.materials.new('smear'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); mx=nt.nodes.new('ShaderNodeMixShader'); t=nt.nodes.new('ShaderNodeBsdfTransparent'); b=nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(.02,.02,.022,1); b.inputs['Roughness'].default_value=.42; a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='al'
            nt.links.new(a.outputs['Fac'],mx.inputs[0]); nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(b.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
        me.materials.append(bpy.data.materials['smear']); o=link(bpy.data.objects.new('smear',me)); o.parent=s.root; o.location=p.location; o['dir']=1 if ('FL' in p.name)^('RR' in p.name)^('_l' in p.name) else -1
        if o['dir']<0: o.scale=(1,-1,1)
        return o
    def spin(s,f0,f1,rate=97):
        """constant-interpolated smear phase, keyed half a frame early so motion blur never sees the jump"""
        for i,o in enumerate(s.smear):
            for f in range(f0-1,f1+2):
                o.rotation_euler.z=math.radians((f*rate*o['dir']+i*41)%360); o.keyframe_insert('rotation_euler',index=2,frame=f-.5)
            const(o)
def nofloor(*ls):
    """light linking: these lamps never touch the gloss floor, so it only mirrors the set"""
    c=bpy.data.collections.get('nofloor')
    if not c:
        c=bpy.data.collections.new('nofloor'); c.objects.link(bpy.data.objects['floor'])
        for x in c.collection_objects: x.light_linking.link_state='EXCLUDE'
    for l in ls: l.light_linking.receiver_collection=c
def fill(c,loc=(-2.4,-3.6,2.6),p=130,col=(1,.80,.62),size=1.8,tgt=(0,-.3,.7)):
    """bounce board that travels with the craft"""
    a=area('fill',loc,tgt,size,p,col); a.parent=c.root; a.visible_glossy=False; return a
def fcs(o):
    a=o.animation_data.action if o.animation_data else None
    if not a: return []
    try: return list(a.fcurves)
    except AttributeError: return [fc for l in a.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
def interp(o,kind):
    for fc in fcs(o):
        for k in fc.keyframe_points: k.interpolation=kind
def const(o): interp(o,'CONSTANT')
def linear(*os):
    for o in os: interp(o,'LINEAR')
def keyval(idb,path,pts,index=-1):
    for f,v in pts:
        exec('idb.%s=v'%path if not path.startswith('inputs') else 'idb.%s.default_value=v'%path,{'idb':idb,'v':v})
        if path.startswith('inputs'): eval('idb.%s'%path,{'idb':idb}).keyframe_insert('default_value',frame=f)
        else: idb.keyframe_insert(path,frame=f)
def animate(f0,f1,fn,objs):
    bake(bpy.context.scene,fn,f0,f1,objs); linear(*objs)
# ------------------------------------------------------------------ studio
def gloss_floor(size=60,col=(.010,.010,.012),r=.16):
    m=mat('floor',col,0,r); nt=m.node_tree; b=nt.nodes['Principled BSDF']; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.7; n.inputs['Detail'].default_value=6; t=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(t.outputs['Object'],n.inputs['Vector']); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=r*.6; mr.inputs['To Max'].default_value=r*1.6; nt.links.new(n.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],b.inputs['Roughness'])
    bpy.ops.mesh.primitive_plane_add(size=size); o=bpy.context.object; o.name='floor'; o.data.materials.append(m); return o
def text(body,size,font='NS-CondBold',mt=None,ext=0,bevel=0,align='CENTER',track=1.0):
    c=bpy.data.curves.new('txt','FONT'); c.body=body; c.size=size; c.font=bpy.data.fonts.load(f'{FONT}/{font}.ttf',check_existing=True); c.align_x=align; c.align_y='CENTER'; c.extrude=ext; c.bevel_depth=bevel; c.space_character=track
    o=link(bpy.data.objects.new('txt',c)); 
    if mt: c.materials.append(mt)
    return o
def ring(R,w,mt,name='ring',z=.004):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; s=c.splines.new('POLY'); N=240; s.points.add(N)
    for i in range(N+1): a=-math.pi/2+2*math.pi*i/N; s.points[i].co=(R*math.cos(a),R*math.sin(a),0,1)
    c.extrude=0; c.bevel_mode='ROUND'; c.bevel_depth=w/2; c.bevel_resolution=2
    o=link(bpy.data.objects.new(name,c)); c.materials.append(mt); o.location.z=z; o.scale.z=.25; return o
def pad(e=14,num='15927',R=2.75):
    """booth pad: light ring + ticks + the booth number set into the floor ahead of the nose"""
    m=emission('ringM',OR,e); d={'ring':ring(R,.045,m),'m':m}
    # seen directly or in the floor the ring is dim enough to stay brand orange after tone mapping; as a light source it keeps its full power
    nt=m.node_tree; lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMath'); mx.operation='MAXIMUM'; nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); nt.links.new(lp.outputs['Is Glossy Ray'],mx.inputs[1]); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=e; mr.inputs['To Max'].default_value=5; nt.links.new(mx.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],nt.nodes['Emission'].inputs['Strength'])
    m2=emission('tickM',(1,.62,.36),e*.35); d['ticks']=[]; d['m2']=m2
    for i in range(72):
        a=2*math.pi*i/72; L=.22 if i%6==0 else .09; bpy.ops.mesh.primitive_cube_add(size=1,location=((R+.22+L/2)*math.cos(a),(R+.22+L/2)*math.sin(a),.002)); o=bpy.context.object; o.scale=(L,.012,.002); o.rotation_euler.z=a; o.data.materials.append(m2); d['ticks'].append(o)
    m3=emission('numM',(1,.86,.74),e*.42); d['m3']=m3; d['num']=text(num,1.02,mt=m3,track=1.06); d['num'].location=(0,-R-1.05,.004); return d
# ------------------------------------------------------------------ desert
def world_hdr(name,rot=0,strength=1.0,tint=(1,1,1),mirror=True):
    sc=bpy.context.scene; nt=sc.world.node_tree; bg=nt.nodes['Background']; e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{HDR}/{name}.hdr'); m=nt.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2]=math.radians(rot); t=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(t.outputs['Generated'],m.inputs[0]); nt.links.new(m.outputs[0],e.inputs[0])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=(*tint,1); nt.links.new(e.outputs[0],mx.inputs[6]); nt.links.new(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=strength
def fbm(x,y,seed=0,oct=6,lac=2.03,gain=.5,ridged=False):
    rs=np.random.default_rng(seed); T=rs.random((256,256)).astype('f4'); out=0;amp=1;tot=0
    for k in range(oct):
        xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);fx=x-xi;fy=y-yi;fx=fx*fx*fx*(fx*(6*fx-15)+10);fy=fy*fy*fy*(fy*(6*fy-15)+10)
        g=lambda i,j:T[(i+k*37)&255,(j+k*91)&255]
        v=(g(xi,yi)*(1-fx)+g(xi+1,yi)*fx)*(1-fy)+(g(xi,yi+1)*(1-fx)+g(xi+1,yi+1)*fx)*fy
        if ridged: v=(1-np.abs(2*v-1))**2
        out=out+amp*v;tot+=amp;amp*=gain;x=x*lac+17.3;y=y*lac+9.1
    return out/tot
def grid(name,x0,x1,y0,y1,nx,ny,h,mt,smooth=True):
    X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny)); Z=h(X,Y); co=np.stack([X,Y,Z],-1).reshape(-1,3).astype('f4')
    i=np.arange(nx*ny).reshape(ny,nx); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    me=bpy.data.meshes.new(name); me.vertices.add(len(co)); me.vertices.foreach_set('co',co.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index',q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start',np.arange(0,q.size,4)); me.polygons.foreach_set('use_smooth',np.full(len(q),smooth)); me.update(); me.materials.append(mt); return link(bpy.data.objects.new(name,me))
def sand_mat(ripple=1.0,c1=(.50,.285,.150),c2=(.36,.185,.090),scale=1.0):
    m=mat('sand',c1,0,.92); nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']; b.inputs['Sheen Weight'].default_value=.12; tc=N.new('ShaderNodeTexCoord')
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.22*scale; n.inputs['Detail'].default_value=7; L.new(tc.outputs['Object'],n.inputs['Vector']); r=N.new('ShaderNodeMix'); r.data_type='RGBA'; r.inputs[6].default_value=(*c2,1); r.inputs[7].default_value=(*c1,1); mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.35; mr.inputs['From Max'].default_value=.62; L.new(n.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],r.inputs[0]); L.new(r.outputs[2],b.inputs['Base Color'])
    w=N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=2.6*scale; w.inputs['Distortion'].default_value=5.5; w.inputs['Detail'].default_value=3; w.inputs['Detail Scale'].default_value=.55; w.wave_profile='SIN'; wp=N.new('ShaderNodeTexNoise'); wp.inputs['Scale'].default_value=.10*scale; wp.inputs['Detail'].default_value=3; L.new(tc.outputs['Object'],wp.inputs['Vector']); wa=N.new('ShaderNodeVectorMath'); wa.operation='MULTIPLY_ADD'; wa.inputs[1].default_value=(9,9,0); L.new(wp.outputs[1],wa.inputs[0]); L.new(tc.outputs['Object'],wa.inputs[2]); L.new(wa.outputs[0],w.inputs['Vector'])
    f=N.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=38*scale; f.inputs['Detail'].default_value=4; L.new(tc.outputs['Object'],f.inputs['Vector'])
    b1=N.new('ShaderNodeBump'); b1.inputs['Strength'].default_value=.55*ripple; b1.inputs['Distance'].default_value=.040; pa=N.new('ShaderNodeTexNoise'); pa.inputs['Scale'].default_value=.33*scale; pa.inputs['Detail'].default_value=2; L.new(tc.outputs['Object'],pa.inputs['Vector']); pm=N.new('ShaderNodeMapRange'); pm.inputs['From Min'].default_value=.40; pm.inputs['From Max'].default_value=.62; pm.inputs['To Min'].default_value=.22*ripple; pm.inputs['To Max'].default_value=.62*ripple; L.new(pa.outputs[0],pm.inputs[0]); L.new(pm.outputs[0],b1.inputs['Strength']); L.new(w.outputs[1],b1.inputs['Height']); b2=N.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.5; b2.inputs['Distance'].default_value=.012; L.new(f.outputs[0],b2.inputs['Height']); L.new(b1.outputs[0],b2.inputs['Normal']); L.new(b2.outputs[0],b.inputs['Normal']); return m
def playa_mat():
    """dry lake: cracked clay plates"""
    m=mat('playa',(.42,.29,.19),0,.86); nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord')
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.1; nz.inputs['Detail'].default_value=3; L.new(tc.outputs['Object'],nz.inputs['Vector']); ad=N.new('ShaderNodeVectorMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=(.45,.45,0); L.new(nz.outputs[1],ad.inputs[0]); L.new(tc.outputs['Object'],ad.inputs[2])
    v=N.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=2.4; L.new(ad.outputs[0],v.inputs['Vector']); mr=N.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value=.05; mr.interpolation_type='SMOOTHSTEP'; L.new(v.outputs[0],mr.inputs[0])
    big=N.new('ShaderNodeTexNoise'); big.inputs['Scale'].default_value=.12; big.inputs['Detail'].default_value=6; L.new(tc.outputs['Object'],big.inputs['Vector']); c=N.new('ShaderNodeMix'); c.data_type='RGBA'; c.inputs[6].default_value=(.30,.185,.11,1); c.inputs[7].default_value=(.52,.37,.25,1); L.new(big.outputs[0],c.inputs[0]); d=N.new('ShaderNodeMix'); d.data_type='RGBA'; d.inputs[6].default_value=(.13,.08,.05,1); L.new(c.outputs[2],d.inputs[7]); L.new(mr.outputs[0],d.inputs[0]); L.new(d.outputs[2],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.7; bp.inputs['Distance'].default_value=.03; L.new(mr.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def rock_mat():
    """banded red sandstone"""
    m=mat('rock',(.4,.17,.08),0,.9); nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']; g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.05; n.inputs['Detail'].default_value=8; L.new(g.outputs['Position'],n.inputs['Vector'])
    a=N.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=9; L.new(n.outputs[0],a.inputs[0]); L.new(s.outputs[2],a.inputs[2]); w=N.new('ShaderNodeTexNoise'); w.noise_dimensions='1D'; w.inputs['Scale'].default_value=.55; w.inputs['Detail'].default_value=5; L.new(a.outputs[0],w.inputs['W']); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.32; e[0].color=(.17,.055,.028,1); e[1].position=.7; e[1].color=(.52,.26,.13,1); x=e.new(.5); x.color=(.36,.13,.058,1); L.new(w.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    f=N.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=.9; f.inputs['Detail'].default_value=9; f.inputs['Roughness'].default_value=.65; L.new(g.outputs['Position'],f.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=.5; L.new(f.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def haze(mt,col,dist,maxf=.9):
    """aerial perspective baked into the shader: mix towards horizon colour by camera distance"""
    nt=mt.node_tree; N=nt.nodes; L=nt.links; out=[n for n in N if n.type=='OUTPUT_MATERIAL'][0]; src=out.inputs[0].links[0].from_socket; c=N.new('ShaderNodeCameraData'); m=N.new('ShaderNodeMath'); m.operation='DIVIDE'; m.inputs[1].default_value=-dist; L.new(c.outputs['View Distance'],m.inputs[0]); e=N.new('ShaderNodeMath'); e.operation='EXPONENT'; L.new(m.outputs[0],e.inputs[0]); s=N.new('ShaderNodeMapRange'); s.inputs['From Min'].default_value=1; s.inputs['From Max'].default_value=0; s.inputs['To Max'].default_value=maxf; L.new(e.outputs[0],s.inputs[0]); em=N.new('ShaderNodeEmission'); em.inputs[0].default_value=(*col,1); mx=N.new('ShaderNodeMixShader'); L.new(s.outputs[0],mx.inputs[0]); L.new(src,mx.inputs[1]); L.new(em.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0]); return em
def mountains(dist=900,h=120,seed=3,arc=(-180,180),mt=None,n=900):
    a0,a1=[math.radians(a) for a in arc]; A=np.linspace(a0,a1,n); rows=26; V=[]
    prof=fbm(A*7+3,A*0+seed*1.7,seed,7,ridged=True)*fbm(A*2.1+1,A*0+4,seed+5,3)*2.1
    for j in range(rows):
        t=j/(rows-1); R=dist*(1+.42*t); rid=fbm(A*42,A*0+t*5,seed+9,5,ridged=True); z=h*prof*np.sin(min(t*1.25,1)*math.pi/2)**1.3*(1-.36*rid*(1-t)); V.append(np.stack([R*np.sin(A),-R*np.cos(A),z-3],-1))
    V=np.concatenate(V).reshape(-1,3); F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(rows-1) for i in range(n-1)]; me=bpy.data.meshes.new('mtn'); me.from_pydata(V.tolist(),[],F); me.materials.append(mt); 
    for p in me.polygons: p.use_smooth=True
    return link(bpy.data.objects.new('mtn',me))
# ------------------------------------------------------------------ dust: soft lit cards (no volumes)
def puffs(n=6,sz=384):
    """bake soft billow sprites once: R = sun-side shading, G = density"""
    d=f'{SP}/tex/puffs'; os.makedirs(d,exist_ok=True); out=[]
    from PIL import Image
    for k in range(n):
        p=f'{d}/{k}.png'; out.append(p)
        if os.path.exists(p): continue
        g=np.linspace(0,1,sz); X,Y=np.meshgrid(g,g[::-1]); wx=fbm(X*3+k*5,Y*3+2,k+50,4)-.5; wy=fbm(X*3+9,Y*3+k*7,k+80,4)-.5; f=lambda dx,dy:fbm((X+dx+wx*.35)*4.2+k*11,(Y+dy+wy*.35)*4.2+k*3,k+20,6,gain=.52)
        a=f(0,0); sh=np.clip((a-f(.03,.055))/.16+.5,0,1); r=np.hypot(X-.5,Y-.5)+ .10*(wx+wy); fall=np.clip((.47-r)/.40,0,1); fall=fall*fall*(3-2*fall); al=np.clip((a-.30)/.36,0,1)*fall
        Image.fromarray((np.stack([sh,al,al],-1)*255).astype('uint8')).save(p)
    return out
def dust_mat(name='dust',warm=(1.0,.50,.22),cool=(.20,.13,.12),e=1.0,sun=None):
    ms=[]
    for p in puffs():
        m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); mx=N.new('ShaderNodeMixShader'); t=N.new('ShaderNodeBsdfTransparent'); em=N.new('ShaderNodeEmission'); uv=N.new('ShaderNodeTexCoord'); inf=N.new('ShaderNodeObjectInfo'); im=N.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(p,check_existing=True); im.image.colorspace_settings.name='Non-Color'; im.extension='CLIP'; L.new(uv.outputs['UV'],im.inputs[0]); sp=N.new('ShaderNodeSeparateColor'); L.new(im.outputs[0],sp.inputs[0])
        a=N.new('ShaderNodeMath'); a.operation='MULTIPLY'; L.new(sp.outputs[1],a.inputs[0]); L.new(inf.outputs['Alpha'],a.inputs[1]); L.new(a.outputs[0],mx.inputs[0]); mc=N.new('ShaderNodeMix'); mc.data_type='RGBA'; mc.inputs[6].default_value=(*cool,1); mc.inputs[7].default_value=(*warm,1); L.new(sp.outputs[0],mc.inputs[0]); L.new(mc.outputs[2],em.inputs[0]); em.inputs[1].default_value=e
        L.new(t.outputs[0],mx.inputs[1]); L.new(em.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; ms.append(m)
    return ms
def cards(n,mt):
    ms=[]; 
    for m in mt:
        me=bpy.data.meshes.new('card'); me.from_pydata([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new()
        for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=c
        me.materials.append(m); ms.append(me)
    L=[]
    for i in range(n): o=link(bpy.data.objects.new(f'card{i}',ms[i%len(ms)])); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; o.rotation_mode='QUATERNION'; L.append(o)
    return L
