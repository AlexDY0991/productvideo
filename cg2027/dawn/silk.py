"""Lantern world: silk and paper with a light inside. Everything glows by a shader that knows where the bulb is, so it stays noise-free at a handful of samples."""
import sys; sys.path[:0]=['/home/user/productvideo/cg2027/spring']
import json,time,argparse
from world import *
V=Vector; GREEN=GREEN2=((.03,.3,.27),(.01,.07,.16))
for _f in('goat3d','toy','urban'): exec(open(f'/home/user/productvideo/cg2027/spring/{_f}.py').read(),globals())
V=Vector; GREEN=GREEN2=((.03,.3,.27),(.01,.07,.16))
# ------------------------------------------------------------------ a small language for shader maths
class Sx:
    """socket with operators"""
    def __init__(s,g,k): s.g=g; s.k=k
    def _m(s,op,*a): return s.g.m(op,s,*a)
    def __add__(s,o): return s._m('ADD',o)
    __radd__=__add__
    def __sub__(s,o): return s._m('SUBTRACT',o)
    def __rsub__(s,o): return s.g.m('SUBTRACT',o,s)
    def __mul__(s,o): return s._m('MULTIPLY',o)
    __rmul__=__mul__
    def __truediv__(s,o): return s._m('DIVIDE',o)
    def __rtruediv__(s,o): return s.g.m('DIVIDE',o,s)
    def __pow__(s,o): return s._m('POWER',o)
    def __neg__(s): return s._m('MULTIPLY',-1)
class Vx(Sx):
    def __add__(s,o): return s.g.vm('ADD',s,o)
    def __sub__(s,o): return s.g.vm('SUBTRACT',s,o)
    def __mul__(s,o): return s.g.vm('SCALE',s,o) if isinstance(o,(Sx,float,int)) and not isinstance(o,Vx) else s.g.vm('MULTIPLY',s,o)
    def dot(s,o): return s.g.vm('DOT_PRODUCT',s,o)
    def len(s): return s.g.vm('LENGTH',s)
    def norm(s): return s.g.vm('NORMALIZE',s)
    def xyz(s): n=s.g.node('ShaderNodeSeparateXYZ'); s.g.put(s,n.inputs[0]); return [Sx(s.g,o) for o in n.outputs]
class G:
    def __init__(s,name):
        s.mt=bpy.data.materials.new(name); s.mt.use_nodes=True; s.nt=s.mt.node_tree; s.N=s.nt.nodes; s.b=s.N['Principled BSDF']; s.out=[n for n in s.N if n.type=='OUTPUT_MATERIAL'][0]
    def node(s,t,**k):
        n=s.N.new(t)
        for a,v in k.items(): setattr(n,a,v)
        return n
    def put(s,v,i):
        if isinstance(v,Sx): s.nt.links.new(v.k,i)
        elif isinstance(v,bpy.types.NodeSocket): s.nt.links.new(v,i)
        elif hasattr(v,'__len__') and len(v)==3 and i.type=='RGBA': i.default_value=(*v,1)
        else: i.default_value=v
    def m(s,op,*a):
        n=s.node('ShaderNodeMath',operation=op)
        for v,i in zip(a,n.inputs): s.put(v,i)
        return Sx(s,n.outputs[0])
    def vm(s,op,*a):
        n=s.node('ShaderNodeVectorMath',operation=op)
        if op=='SCALE': s.put(a[0],n.inputs[0]); s.put(a[1],n.inputs[3]); return Vx(s,n.outputs[0])
        for v,i in zip(a,n.inputs): s.put(v,i)
        return Sx(s,n.outputs[1]) if op in('DOT_PRODUCT','LENGTH','DISTANCE') else Vx(s,n.outputs[0])
    def exp(s,x): return s.m('EXPONENT',x)
    def clamp(s,x): return s.m('MINIMUM',s.m('MAXIMUM',x,0.),1.)
    def abs(s,x): return s.m('ABSOLUTE',x)
    def sin(s,x): return s.m('SINE',x)
    def step(s,x,a,b,smooth=True): n=s.node('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR'); s.put(x,n.inputs[0]); s.put(a,n.inputs[1]); s.put(b,n.inputs[2]); return Sx(s,n.outputs[0])
    def P(s,kind='Object'): return Vx(s,s.node('ShaderNodeTexCoord').outputs[kind])
    def world(s): return Vx(s,s.node('ShaderNodeNewGeometry').outputs['Position'])
    def I(s): n=s.node('ShaderNodeVectorTransform',vector_type='VECTOR',convert_from='WORLD',convert_to='OBJECT'); s.nt.links.new(s.node('ShaderNodeNewGeometry').outputs['Incoming'],n.inputs[0]); return Vx(s,n.outputs[0]).norm()
    def facing(s): g=s.node('ShaderNodeNewGeometry'); return s.m('ABSOLUTE',Vx(s,g.outputs['Normal']).dot(Vx(s,g.outputs['Incoming'])))
    def attr(s,name,kind='GEOMETRY',out='Fac'): n=s.node('ShaderNodeAttribute',attribute_name=name,attribute_type=kind); o=n.outputs[out]; return Vx(s,o) if out in('Vector','Color') else Sx(s,o)
    def val(s,name,v): n=s.node('ShaderNodeValue'); n.name=name; n.outputs[0].default_value=v; return Sx(s,n.outputs[0])
    def vec(s,x,y,z): n=s.node('ShaderNodeCombineXYZ'); [s.put(v,i) for v,i in zip((x,y,z),n.inputs)]; return Vx(s,n.outputs[0])
    def noise(s,p,scale=1,detail=3,rough=.5,dist=0): n=s.node('ShaderNodeTexNoise'); s.put(p,n.inputs['Vector']); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough; n.inputs['Distortion'].default_value=dist; return Sx(s,n.outputs[0])
    def voro(s,p,scale=1,feature='F1',out='Distance'): n=s.node('ShaderNodeTexVoronoi',feature=feature); s.put(p,n.inputs['Vector']); n.inputs['Scale'].default_value=scale; return Sx(s,n.outputs[out])
    def mix(s,t,a,b): n=s.node('ShaderNodeMix',data_type='RGBA'); s.put(t,n.inputs[0]); s.put(a,n.inputs[6]); s.put(b,n.inputs[7]); return Vx(s,n.outputs[2])
    def ramp(s,x,stops):
        n=s.node('ShaderNodeValToRGB'); s.put(x,n.inputs[0]); e=n.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p; q.color=(*c,1)
        return Vx(s,n.outputs[0])
    def img(s,path,u,v): n=s.node('ShaderNodeTexImage',extension='CLIP'); n.image=bpy.data.images.load(path,check_existing=True); n.image.colorspace_settings.name='Non-Color'; s.put(s.vec(u,v,0.),n.inputs[0]); return Vx(s,n.outputs[0])
    def set(s,**k):
        for a,v in k.items(): s.put(v,s.b.inputs[a.replace('_',' ')])
    def bump(s,h,st=.3,d=.004): n=s.node('ShaderNodeBump'); n.inputs['Strength'].default_value=st; n.inputs['Distance'].default_value=d; s.put(h,n.inputs['Height']); s.nt.links.new(n.outputs[0],s.b.inputs['Normal'])
    def done(s,sample='NONE'): s.mt.cycles.emission_sampling=sample; return s.mt
WARM=[(0,(.16,.018,.004)),(.22,(.62,.115,.020)),(.55,(1,.40,.105)),(1,(1,.74,.36))]          # light through paper: thin edges are ember red, the bulb is candle white
def bulb(g,P,I,core,r,R):
    """how much of the bulb shines through here: a hot spot on the line of sight and a wide falloff"""
    q=core-P if isinstance(core,Vx) else g.vm('SUBTRACT',core,P); d=(q-I*(q.dot(I))).len(); D=q.len(); return g.exp(-((d/r)**2.)),1/(1+(D/R)**2.)
def silk(name,tint=(1,1,1),core=(0,0,0),r=.3,R=.6,gain=2.4,base=(.30,.22,.16),ramp=WARM,fib=1.,lit='lit',extra=None,rough=.55,lift=.0,hot=.7,wide=.6,space='Object',thin=0,fc=None):
    """a rigid lantern part: the bulb sits at `core` in object space, brightness is the custom property obj['lit'] (0..1+)"""
    g=G(name); P=g.P(); I=g.I(); h,w=bulb(g,P,I,core,r,R); L=g.attr(lit,'OBJECT') if isinstance(lit,str) else lit; f=g.noise(P,26*fib,4,.6)*.55+.72; e=(h*hot+w*wide+lift)*f*(g.facing()*.45+.62 if fc is None else g.facing()**1.6*fc[0]+fc[1]); T=tint
    if extra: e,T=extra(g,P,e,T)
    x=e*L; c=g.ramp(g.clamp(x*.8),ramp); c=c*T if isinstance(T,Vx) else (c*g.vec(*T) if tuple(T)!=(1,1,1) else c)
    g.set(Base_Color=base if not isinstance(T,Vx) else T*.35,Roughness=rough,Specular_IOR_Level=.3,Sheen_Weight=.2,Emission_Color=c,Emission_Strength=x*gain); g.bump(f,.25,.004/fib)
    if thin: g.set(Alpha=thin)
    return g.done()
def lit(o,pts):
    """key the brightness of a lantern: [(frame, value)]"""
    for f,v in (pts if hasattr(pts,'__len__') else [(0,pts)]): o['lit']=float(v); o.keyframe_insert('["lit"]',frame=f)
    return o
CANDLE=[(0,(.20,.028,.006)),(.18,(.66,.170,.045)),(.42,(1,.50,.20)),(.72,(1,.76,.46)),(1,(1,.90,.70))]
# ------------------------------------------------------------------ the lantern goat
RIBY=[-.572,-.505,-.445,-.385,-.320,-.250,-.180,-.108,-.034,.040,.114,.188,.262,.332,.396,.448]; RIBZ=[.105,.165,.225,.285,.345,.405]
SKIN={'ivory':dict(t=(1,.97,.90),p=(.80,.030,.012),s=(.70,.012,.008)),'rose':dict(t=(1,.47,.40),p=(.92,.035,.05),s=(.98,.60,.12)),'jade':dict(t=(.42,1,.66),p=(.02,.40,.26),s=(.80,.030,.012))}
def flank_tex():
    """paper-cut ornament for both flanks and the legs, side view: u = y (-.75 .. .60), v = z (0 .. 1.1)"""
    p=f'{SP}/tex/flank.png'
    if os.path.exists(p): return p
    from PIL import Image,ImageDraw; S_=1500; W,H_=int(1.35*S_),int(1.1*S_); im=Image.new('L',(W*2,H_*2),0); d=ImageDraw.Draw(im); T=lambda P:[((x+.75)*S_*2,(1.1-z)*S_*2) for x,z in P]; G_=[]
    def sp(x,z,r,sg,a0,w=.020,n=430): G_.append(stroke(spiral((x,z),r,r*.10,a0,a0+sg*n,80),taper(w,.35)))
    def flower(x,z,r,rot=0):
        for k in range(5): a=math.radians(rot+72*k); G_.append(drop((x+r*.62*math.cos(a),z+r*.62*math.sin(a)),math.degrees(a)-90,r*.86,r*.62,.0))
        G_.append(Point(x,z).buffer(r*.17))
    sp(.265,.605,.115,1,200,.024); sp(.120,.575,.070,-1,20,.016); sp(-.165,.610,.095,-1,-20,.022); sp(-.050,.655,.052,1,170,.013); flower(.045,.520,.040,18)
    for i in range(6): G_.append(drop((-.02+.052*i,.735+.012*math.sin(i)),90,.036,.016,.2))
    for i in range(5): G_.append(drop((.30+.012*i,.470-.040*i),-80,.034,.018,-.2)); G_.append(drop((-.205-.003*i,.480-.040*i),-90,.034,.016,.2))
    for g in G_:
        g=g if hasattr(g,'geom_type') else poly(g)
        for a in getattr(g,'geoms',[g]):
            if a.geom_type=='Polygon': d.polygon(T(a.exterior.coords),fill=255); [d.polygon(T(h.coords),fill=0) for h in a.interiors]
    im.resize((W,H_),3).save(p); return p
class LampGoat(Goat3D):
    """the same bones and poses as the furry goat; the coat is rice paper on bamboo hoops, with a light in the belly and a smaller one in the head"""
    def __init__(s,skin='ivory',scale=1.0,power=26):
        Goat3D.__init__(s,'white',.05,scale); c=SKIN[skin]; k=skin+str(len([m for m in bpy.data.materials if m.name.startswith('lamp_')])); s.k=k; b=s.body
        for m in list(b.modifiers):
            if m.type=='PARTICLE_SYSTEM': b.modifiers.remove(m)
        g=G('lamp_'+k); g.set(Roughness=.6,Specular_IOR_Level=.25,Sheen_Weight=.2); P=g.P(); I=g.I(); s.cn=[]
        for nm,v0 in(('c0',(0,0,.62)),('c1',(0,-.45,.90))): n=g.node('ShaderNodeCombineXYZ'); n.name=nm; [setattr(n.inputs[i],'default_value',v0[i]) for i in range(3)]; s.cn.append(Vx(g,n.outputs[0]))
        h0,w0=bulb(g,P,I,s.cn[0],.150,.27); h1,w1=bulb(g,P,I,s.cn[1],.100,.17); L=g.val('lit',1.); rest=g.attr('rest',out='Vector'); f=g.noise(rest,11,3,.5)*.30+.85; veins=g.noise(rest*g.vec(1.,.25,1.),120,2,.5)*.16+.92
        rib=g.attr('rib'); e=((h0*1.0+w0*.62)*(g.facing()**1.5*.80+.26)+(h1*.62+w1*.92)*(g.facing()*.42+.60))**1.3*1.12*f*veins*(1-rib*.50)+f*.055; x=e*L; tint=g.attr('tint',out='Color'); u,v,w=rest.xyz(); pt=g.img(flank_tex(),(v+.75)/1.35,w/1.1).xyz()[0]*g.step(g.abs(u),.055,.085)*g.attr('fl')
        T=g.mix(pt,tint,c['p']); C=g.ramp(g.clamp(x*.80),CANDLE)*T; g.set(Base_Color=T*(.62-.40*g.clamp(L)),Emission_Color=C,Emission_Strength=x*g.val('gain',2.7)); g.bump(f,.22,.003); s.m=g.done(); s.nt=g.nt
        # paper drawn tight over the hoops: it sinks a little between them
        v_,f_,W=body_arrays(); n_=len(v_); no=np.empty(n_*3,'f4'); b.data.vertices.foreach_get('normal',no); no=no.reshape(-1,3); x,y,z=v_.T
        def near(q,R_): R_=A(R_); i=np.clip(np.searchsorted(R_,q),1,len(R_)-1); a,b_=R_[i-1],R_[i]; u=np.clip((q-a)/(b_-a),0,1); return np.sin(math.pi*u),np.minimum(np.abs(q-a),np.abs(q-b_))
        leg=sum(W.get(p+q,0) for p in('fu','fl','hu','hl') for q in'LR'); leg=leg*np.clip((.46-z)/.05,0,1); ear=sum(W.get('ear'+q,0) for q in'LR'); hd=W['head']*(1-ear); sy,dy=near(y,RIBY); sz,dz=near(z,RIBZ); pull=(1-leg)*(1-ear)*sy*(.011*(1-hd)+.0042*hd)+leg*sz*.0045
        eye=np.exp(-(((np.abs(x)-.074)/.05)**2+((y+.50)/.055)**2+((z-.938)/.05)**2)**2); pull*=1-eye; 
        # needle triangles of the iso-surface: relax the net first, along clean normals, so the paper has no nicks
        ed=np.empty(len(b.data.edges)*2,'i4'); b.data.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2); deg=np.maximum(np.bincount(ed.ravel(),minlength=n_),1)[:,None]
        def relax(X,k,l=.5):
            for _ in range(k): X=X*(1-l)+l*np.stack([np.bincount(ed[:,0],X[ed[:,1],c_],n_)+np.bincount(ed[:,1],X[ed[:,0],c_],n_) for c_ in range(3)],1)/deg
            return X
        no=relax(no,6); no/=np.maximum(np.linalg.norm(no,axis=1),1e-6)[:,None]; nv=relax(np.asarray(v_,'f8'),5)-no*pull[:,None]; nv=relax(nv,2); b.data.vertices.foreach_set('co',nv.astype('f4').ravel()); rib=np.where(leg>.5,np.exp(-(dz/.0065)**2),np.exp(-(dy/.0065)**2)*(1-ear))*(1-eye)
        mix_=lambda A_,B_,t:A_*(1-t[:,None])+B_*t[:,None]; cl=lambda a,b_,t:np.clip((t-a)/(b_-a),0,1); C_=np.tile(A(c['t'],'f8'),(n_,1)); C_=mix_(C_,A(c['t'])*A([1,.70,.52]),cl(.42,.10,z)*.8); inner=ear*cl(0,-.004,(y+.378)+.14*(np.abs(x)-.2)); C_=mix_(C_,A([1,.30,.20]),.75*inner); C_=mix_(C_,A([1,.40,.28]),.85*np.exp(-(((np.abs(x)-.098)/.026)**2+((y+.545)/.030)**2+((z-.862)/.024)**2)))
        s._at(b,rest=v_,tint=C_,rib=rib,fl=(1-hd)*(1-ear)); b.data.materials.clear(); b.data.materials.append(s.m)
        # hoops: contours of the solid itself
        from skimage import measure; from scipy.spatial import cKDTree; P_=prims(); kd=cKDTree(v_); VV=[];FF=[]; names=list(W)
        def curves(ax_,q):
            h=.006; a0,a1=(-.33,.33),((0.03,1.09) if ax_=='y' else (-.74,.62)); X_,Y_=np.meshgrid(np.arange(*a0,h),np.arange(*a1,h),indexing='ij'); p=np.stack([X_,np.full_like(X_,q),Y_] if ax_=='y' else [X_,Y_,np.full_like(X_,q)],-1); d=field(p,P_)
            for c_ in measure.find_contours(d,0): u=A([a0[0]+c_[:,0]*h,a1[0]+c_[:,1]*h]).T; yield np.stack([u[:,0],np.full(len(u),q),u[:,1]] if ax_=='y' else [u[:,0],u[:,1],np.full(len(u),q)],1)
        def add_curve(p,ok,r=.0026):
            _,ix=kd.query(p); ok=ok&(eye[ix]<.35)&(ear[ix]<.55); p=p+no[ix]*.0008; 
            for seg in np.split(np.arange(len(p)),np.nonzero(np.diff(ok.astype(int)))[0]+1):
                if ok[seg[0]] and len(seg)>7: q=p[seg][::2]; q=np.stack([np.convolve(np.pad(q[:,i],2,'edge'),[.1,.2,.4,.2,.1],'valid') for i in range(3)],1); a,f=tube(q,np.full(len(q),r),6); o_=len(VV); VV.extend(a); FF.extend([tuple(i+o_ for i in t) for t in f])
        for q in RIBY:
            for p in curves('y',q): _,ix=kd.query(p); add_curve(p,leg[ix]<.5)
        for q in RIBZ:
            for p in curves('z',q): _,ix=kd.query(p); add_curve(p,leg[ix]>=.5)
        a=A(VV); _,ix=kd.query(a); gm=bpy.data.materials.get('lamp_wire') or mat('lamp_wire',(.95,.52,.17),1,.32); s.wire=s._add(VV,FF,{b_:W[b_][ix] for b_ in names},gm)
        # a ram's curl of ringed amber paper, eyes with a spark, a tassel under the bell
        for o in list(s.parts):
            n=o.data.materials[0].name.split('.')[0] if o.data.materials else ''
            if n=='g_horn' or n=='g_slot': s.parts.remove(o); bpy.data.objects.remove(o)
        hm=bpy.data.materials['g_horn']; gs=G('lamp_spark_'+k); on=gs.val('on',1.); gs.set(Base_Color=(0,0,0),Emission_Color=(1,.95,.86),Emission_Strength=on*5.5,Alpha=on); em=gs.done(); s.spark=gs.nt; red=bpy.data.materials.get('lamp_tassel') or mat('lamp_tassel',(.75,.018,.010),0,.5,emit=(1,.05,.015),e=.05)
        for q in(1,-1):
            u=np.linspace(0,1,150); a=np.radians(196-430*u); r=.104*(1-u)**.80+.020; ph_=math.radians(52); e1_=A([q*math.sin(ph_),-math.cos(ph_),0]); ax_=A([q*math.cos(ph_),math.sin(ph_),0]); C_=A([q*.140,-.352,1.012])+r[:,None]*(np.cos(a)[:,None]*e1_+np.sin(a)[:,None]*A([0,.18,1.]))+ax_*(.075*u**1.1-.012)[:,None]; rr=(.047*(1-u)**.60+.006)*(1+.13*np.abs(np.sin(u*math.pi*13))**.6); s._add(*tube(C_,rr,24),{'head':1},hm)
            for i_ in range(1,13): i=int(i_/13*149); t_=np.gradient(C_,axis=0)[i]; t_/=np.linalg.norm(t_); e1=np.cross(t_,[1.,0,0]); e1/=np.linalg.norm(e1); e2=np.cross(t_,e1); an=np.linspace(0,2*math.pi,25); s._add(*tube([C_[i]+rr[i]*1.03*(math.cos(w)*e1+math.sin(w)*e2) for w in an],np.full(25,.0024),6),{'head':1},gm)
            ex=GB['eye'+('L' if q>0 else 'R')][1]; 
            for dx,dz,rr_ in((.014,.015,.0085),(-.012,-.013,.0040)): d_=V((q*.006+dx,-1.,dz)); d_=V((d_.x/.040,-math.sqrt(max(.1,1-(d_.x/.040)**2-(dz/.040)**2)),dz/.040)); s._add(*ball(tuple(ex+d_*.0417),(rr_,.0020,rr_),14,10),{'eye'+('L' if q>0 else 'R'):1},em)
        for i in range(22): a=2*math.pi*i/22; R_=.013*(1 if i%2 else .55); s._add(*tube([(R_*.35*math.cos(a),-.475+R_*.35*math.sin(a),.655),(R_*math.cos(a),-.478+R_*math.sin(a),.600),(R_*1.25*math.cos(a),-.480+R_*1.25*math.sin(a),.520)],[.0028,.0026,.0018],5),{'neck':.4,'chest':.6},red)
        for i in range(26):
            a=2*math.pi*i/26; R_=.020*(1 if i%2 else .55); bx,by=R_*math.cos(a),R_*.8*math.sin(a); s._add(*tube([(bx*.9,-.600+by,.785),(bx*1.15,-.612+by*1.1,.752+.006*(i%3)),(bx*.9,-.602+by*.9,.716+.012*(i%4)),(bx*.55,-.584+by*.5,.690+.016*(i%3))],[.0050,.0056,.0040,.0008],6),{'head':1},'beard')
        me_=bpy.data.materials['g_eye'].copy(); me_.name='lamp_eye_'+k; eb=me_.node_tree; bs=eb.nodes['Principled BSDF']; s.eyeb=bs.inputs['Emission Strength']; bs.inputs['Emission Strength'].default_value=4.5
        if not bs.inputs['Emission Color'].is_linked: eb.links.new([n for n in eb.nodes if n.type=='ATTRIBUTE'][0].outputs['Color'],bs.inputs['Emission Color'])
        for o in s.parts:
            if o.data.materials and o.data.materials[0].name.split('.')[0]=='g_eye': o.data.materials[0]=me_
        # the other parts
        horn=s._part('horn',(1,.62,.20),.75); paper_=s._part('face',c['t'],.66); pink=s._part('pink',(1,.34,.24),.9); sc=s._part('scarf',c['s'],.55); hoof=mat('lamp_hoof'+k,(.30,.012,.008),0,.22,.6,.05)
        for o in s.parts:
            if o in(b,s.wire): continue
            n=o.data.materials[0].name.split('.')[0]; q=horn if n=='g_horn' else paper_ if n.startswith('g_lid') else pink if n.startswith(('g_jaw','g_nose')) else sc if n.startswith('g_scarf') else hoof if n.startswith('g_hoof') else None
            if q: o.data.materials.clear(); o.data.materials.append(q)
        for o in s.parts:      # a finer muzzle: everything in front of the eyes narrows and shortens together
            n_=len(o.data.vertices); c_=np.empty(n_*3,'f4'); o.data.vertices.foreach_get('co',c_); c_=c_.reshape(-1,3); t_=np.clip((-.50-c_[:,1])/.15,0,1); t_=t_*t_*(3-2*t_)*(c_[:,2]>.66); k_=1-.30*t_; c_[:,0]*=k_; c_[:,2]=.842+(c_[:,2]-.842)*np.where(c_[:,2]>.70,k_,1); c_[:,1]=np.where((c_[:,1]<-.50)&(c_[:,2]>.66),-.50+(c_[:,1]+.50)*.86,c_[:,1]); o.data.vertices.foreach_set('co',c_.ravel()); o.data.update()
        for o in s.parts: o.visible_shadow=False
        s.lamp=link(bpy.data.objects.new('lamp',bpy.data.lights.new('lamp','POINT'))); s.lamp.data.color=(1,.52,.20); s.lamp.data.energy=power; s.lamp.data.shadow_soft_size=.16*scale; s.lamp.parent=s.o; s.power=power; s.L=None
    def _add(s,V_,F,W,m):
        if m=='beard': m=s._part('beard',(1,.95,.86),1.25) if not getattr(s,'bm',None) else s.bm; s.bm=m
        o=skin_mesh('g_part',V_,F,W,m); o.parent=s.o; md=o.modifiers.new('a','ARMATURE'); md.object=s.o; s.parts.append(o); return o
    def _at(s,o,**k):
        for n,a in k.items():
            a=np.asarray(a,'f4')
            if a.ndim==1: o.data.attributes.new(n,'FLOAT','POINT').data.foreach_set('value',a)
            elif n=='tint': o.data.attributes.new(n,'FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[a,np.ones(len(a),'f4')].ravel())
            else: o.data.attributes.new(n,'FLOAT_VECTOR','POINT').data.foreach_set('vector',a.ravel())
    def _part(s,n,tint,gain):
        g=G(f'lamp_{n}_{s.k}'); P=g.P(); I=g.I(); C=[]
        for nm in('c0','c1'): q=g.node('ShaderNodeCombineXYZ'); q.name=nm; C.append(Vx(g,q.outputs[0]))
        h0,w0=bulb(g,P,I,C[0],.17,.33); h1,w1=bulb(g,P,I,C[1],.11,.20); x=(h0*.45+w0*.45+h1*.55+w1*.60)*(g.noise(P,40,3)*.4+.8)*(g.facing()*.45+.62)*g.val('lit',1.); g.set(Base_Color=tuple(q*.42 for q in tint),Roughness=.5,Emission_Color=g.ramp(g.clamp(x*.82),CANDLE)*g.vec(*tint),Emission_Strength=x*2.6*gain); s.__dict__.setdefault('extra',[]).append(g.nt); return g.done()
    def key(s,f,P):
        Goat3D.key(s,f,P); _,H=s.solve(P); c0=(H['hips']*.45+H['chest']*.55); hd=[b for b in s.o.pose.bones if b.name=='head'][0]; R,_=s.solve(P); c1=H['head']+R['head']@V((0,-.085,.060)); L=P.get('lit',1.)
        for nt in [s.nt]+s.extra:
            for n,c in(('c0',c0),('c1',c1)):
                for i in range(3): q=nt.nodes[n].inputs[i]; q.default_value=c[i]; q.keyframe_insert('default_value',frame=f)
            q=nt.nodes['lit'].outputs[0]; q.default_value=L; q.keyframe_insert('default_value',frame=f)
        op=smooth(clamp((.80-P.get('lid',0.))/.45,0,1)); q=s.spark.nodes['on'].outputs[0]; q.default_value=op*clamp(.25+L,0,1); q.keyframe_insert('default_value',frame=f); s.eyeb.default_value=(2.6-1.3*P.get('laugh',0.))*L+.05; s.eyeb.keyframe_insert('default_value',frame=f)
        s.lamp.location=c0; s.lamp.keyframe_insert('location',frame=f); s.lamp.data.energy=s.power*L; s.lamp.data.keyframe_insert('energy',frame=f)
