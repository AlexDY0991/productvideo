"""The world the light wakes: black water, snow, a jetty, lotus lamps, carp, blue-green mountains of silk, the sun."""
exec(open('/home/user/productvideo/cg2027/dawn/silk.py').read(),globals())
S={}
def shot(n,frames):
    def d(f): S[n]=(f,frames); return f
    return d
def grid(name,F,nu,nv,m,wrap=False,smooth=True,attrs=None):
    """F: (nu*nv,3) row-major v,u -> quad mesh"""
    me=bpy.data.meshes.new(name); u=np.arange(nu if wrap else nu-1); v=np.arange(nv-1); U_,V_=np.meshgrid(u,v); a=(V_*nu+U_).ravel(); b=(V_*nu+(U_+1)%nu).ravel(); q=np.stack([a,b,b+nu,a+nu],1); F=np.asarray(F,'f8')
    me.vertices.add(len(F)); me.vertices.foreach_set('co',F.astype('f4').ravel()); me.loops.add(len(q)*4); me.loops.foreach_set('vertex_index',q.astype('i4').ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start',np.arange(0,len(q)*4,4,dtype='i4')); me.polygons.foreach_set('use_smooth',np.full(len(q),smooth)); me.update(calc_edges=True); me.validate(); me.materials.append(m)
    for n,x in (attrs or {}).items(): me.attributes.new(n,'FLOAT','POINT').data.foreach_set('value',np.asarray(x,'f4'))
    return link(bpy.data.objects.new(name,me))
def join_arrays(L):
    V_=[];F=[]
    for v,f in L: o=len(V_); V_.extend(v); F.extend([tuple(i+o for i in t) for t in f])
    return V_,F
def raw(name,V_,F,m,smooth=True,par=None): me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V_],[],F); me.materials.append(m); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); me.update(); o=link(bpy.data.objects.new(name,me)); o.parent=par; return o
def night(amb=.10,col=(.045,.12,.30),hor=None):
    """a sky that is darkest overhead; hor = colour near the horizon"""
    nt=bpy.context.scene.world.node_tree; b=nt.nodes['Background']; g=G.__new__(G); g.nt=nt; g.N=nt.nodes; P=Vx(g,g.node('ShaderNodeTexCoord').outputs['Generated']).norm(); z=P.xyz()[2]; h=hor or tuple(q*2.1+.01 for q in col); c=g.ramp(g.clamp(z*1.4+.12),[(0,h),(.25,tuple(a*.55+b_*.45 for a,b_ in zip(h,col))),(1,tuple(q*.30 for q in col))]); nt.links.new(c.k,b.inputs[0]); b.inputs[1].default_value=amb
    return b
def water(z=-.5,size=400,rip=1.0,y=0,rough=.045,col=(.0015,.004,.009)):
    g=G('water'); P=g.P(); g.set(Base_Color=col,Roughness=rough,Specular_IOR_Level=.7); t=g.val('t',0.); a=g.noise(P*g.vec(1.1,.42,1.)+g.vec(t*.10,t*.35,t*.5),1.6,4,.55); b=g.noise(P*g.vec(4.,1.8,1.)+g.vec(t*-.3,t*.9,t*.9),1.3,3,.5); g.bump(a*.75+b*.25,.10*rip,.12); m=g.done(); q=g.nt.nodes['t'].outputs[0]
    for f in(0,400): q.default_value=f/24; q.keyframe_insert('default_value',frame=f)
    for fc in g.nt.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(g.nt.animation_data.action,'layers') else g.nt.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation='LINEAR'
    return raw('water',[(-size,-size+y,z),(size,-size+y,z),(size,size+y,z),(-size,size+y,z)],[(0,1,2,3)],m,False)
def snowmat():
    if 'snow' in bpy.data.materials: return bpy.data.materials['snow']
    g=G('snow'); P=g.P(); n=g.noise(P,7,5,.6); f=g.noise(P,160,2,.5); g.set(Base_Color=(.60,.66,.78),Roughness=.75,Specular_IOR_Level=.25,Sheen_Weight=.3); g.bump(n*.8+f*.2,.55,.02); return g.done()
def flakes_(n,N,bx,seed=0,size=(.004,.011),fall=.55,wind=.18,m=None):
    """falling snow: a few drifting meshes, every flake a tiny octahedron"""
    m=m or bpy.data.materials.get('flake') or mat('flake',(.85,.90,1),0,.7,emit=(.35,.55,1),e=.10); r=np.random.default_rng(seed); x0,x1,y0,y1,z0,z1=bx; O=[]
    for L in range(4):
        k=n//4; T=(N+2)/24; vz=fall*(.7+.25*L); C=np.stack([r.uniform(x0,x1,k),r.uniform(y0,y1,k),r.uniform(z0,z1+vz*T,k)],1); s=r.uniform(*size,k)[:,None]; D=A([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],'f8')*(.75+.5*r.random((6,1))); W=(C[:,None]+D[None]*s[:,None]).reshape(-1,3); T_=A([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]); F=(np.arange(k)[:,None,None]*6+T_[None]).reshape(-1,3); o=raw('flk',W,[tuple(map(int,t)) for t in F],m); O.append(o)
        for f in(0,N+1): o.location=(wind*(1+.5*L)*f/24*(1 if L%2 else .6),0,-vz*f/24); o.keyframe_insert('location',frame=f)
        linear(o)
    return O
def snowify(objs,amount=1.0,seed=0):
    """fresh snow on every surface that looks up. returns the value sockets, so it can be blown away"""
    seen={}
    for o in objs:
        for sl in getattr(o,'material_slots',()):
            m=sl.material
            if not m or m.name in seen or not m.node_tree: continue
            P_=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
            if not P_: continue
            g=G.__new__(G); g.mt=m; g.nt=m.node_tree; g.N=m.node_tree.nodes; g.b=P_[0]; ge=g.node('ShaderNodeNewGeometry'); nz=Vx(g,ge.outputs['Normal']).xyz()[2]; p=Vx(g,ge.outputs['Position']); n=g.noise(p,5.5,5,.62); n2=g.noise(p,38,3,.6); v=g.val('snow',amount); k=g.step(nz+(n-.5)*.75+(n2-.5)*.35+(v-1.)*1.9,.42,.66)*g.step(v,.0,.08); seen[m.name]=g.nt.nodes['snow'].outputs[0]
            for nm,val in(('Base Color',(.62,.68,.80,1)),('Metallic',0.),('Roughness',.8),('Coat Weight',0.)):
                i=g.b.inputs[nm]; c=nm=='Base Color'; q=g.node('ShaderNodeMix',data_type='RGBA' if c else 'FLOAT'); a,b,out=(q.inputs[6],q.inputs[7],q.outputs[2]) if c else (q.inputs[2],q.inputs[3],q.outputs[0]); g.put(k,q.inputs[0])
                if i.links: g.nt.links.new(i.links[0].from_socket,a)
                else: a.default_value=i.default_value
                b.default_value=val; g.nt.links.new(out,i)
    return list(seen.values())
def keysock(q,pts):
    for f,v in pts: q.default_value=v; q.keyframe_insert('default_value',frame=f)
def jetty(x0,x1,y0,y1,z=0,posts=(),seed=1,plank=.24):
    """snowed-in timber platform"""
    wd=bpy.data.materials.get('wood')
    if not wd: g=G('wood'); P=g.P(); n=g.noise(P*g.vec(1.2,14.,14.),2.2,5,.6,.6); g.set(Base_Color=g.ramp(n,[(.3,(.030,.016,.010)),(.7,(.115,.058,.032))]),Roughness=.62); g.bump(n,.5,.006); wd=g.done()
    r=random.Random(seed); n=int((y1-y0)/plank)
    for i in range(n): y=y0+(i+.5)*plank; o=rbox('plank',((x0+x1)/2+r.uniform(-.03,.03),y,z-.035+r.uniform(-.004,.004)),(x1-x0+r.uniform(-.05,.05),plank*.93,.06),wd,None,.008)
    nx,ny=150,int(150*(y1-y0)/(x1-x0)); X_,Y_=np.meshgrid(np.linspace(x0-.02,x1+.02,nx),np.linspace(y0-.02,y1+.02,ny)); e=np.minimum(np.minimum(X_-x0,x1-X_),np.minimum(Y_-y0,y1-Y_)); h=.075*np.clip((e+.02)/.09,0,1)**.5; from math import pi
    h=h*(.8+.45*fbm(X_*1.3+seed,Y_*1.3,seed,4))+.012*fbm(X_*7,Y_*7,seed+3,3); h=np.where(e<=-.015,-.01,h); s=grid('snowbed',np.stack([X_,Y_,z+h-.004],-1).reshape(-1,3),nx,ny,snowmat())
    for x,y,H in posts:
        o=rbox('post',(x,y,z+H/2-.5),(.13,.13,H+1.0),wd,None,.012); V_,F=ball((0,0,0),(.10,.10,.075),28,14); c=raw('cap',V_,F,snowmat()); c.location=(x,y,z+H+.02)
    return s
def oval(name,R=.26,H=.92,tint=(1,.09,.03),ribs=16,m=None,g_=None):
    """round palace lantern with gilt caps and a tassel; origin at the bulb"""
    m=m or bpy.data.materials.get('oval_'+name) or silk('oval_'+name,tint,(0,0,0),R*.62,R*1.5,2.6,base=tuple(q*.35 for q in tint),fib=1.4); gm=g_ or bpy.data.materials.get('lamp_wire') or mat('lamp_wire',(.95,.52,.17),1,.32); nu,nv=ribs*6,26; P=[]
    for j in range(nv):
        t=-1.18+2.36*j/(nv-1); 
        for i in range(nu): a=2*math.pi*i/nu; q=R*math.cos(t)**.9*(1-.045*abs(math.sin(a*ribs/2))**.8*1); P.append((q*math.cos(a),q*math.sin(a),R*H*math.sin(t)))
    o=grid('lamp_o',P,nu,nv,m,True); o.visible_shadow=False; L=[]
    for i in range(ribs):
        a=2*math.pi*i/ribs; t=np.linspace(-1.18,1.18,22); L.append(tube(np.stack([R*1.003*np.cos(t)**.9*math.cos(a),R*1.003*np.cos(t)**.9*math.sin(a),R*H*np.sin(t)],1),np.full(22,R*.007),5))
    zc=R*H*math.sin(1.18); rc=R*math.cos(1.18)**.9
    for sg in(1,-1): L.append(tube([(0,0,sg*(zc-R*.03)),(0,0,sg*(zc+R*.13))],[rc*1.12,rc*.98],24))
    for i in range(18): a=2*math.pi*i/18; q=rc*.55*(1 if i%2 else .5); L.append(tube([(q*.5*math.cos(a),q*.5*math.sin(a),-zc-R*.12),(q*math.cos(a),q*math.sin(a),-zc-R*.45),(q*1.1*math.cos(a),q*1.1*math.sin(a),-zc-R*1.0)],[R*.016,R*.014,R*.009],4))
    L.append(tube([(0,0,zc),(0,0,zc+R*.7)],[R*.018]*2,6)); w=raw('lamp_w',*join_arrays(L),gm); w.parent=o; return o
def lotus(name='lotus',pal=((1,.78,.34),(1,.36,.20),(1,.075,.15))):
    """a lotus lamp on the water; origin at the flame. one shared mesh, three rings of petals, a pool of light around it"""
    if name in bpy.data.meshes: return bpy.data.meshes[name]
    g=G(name); P=g.P(); I=g.I(); h,w=bulb(g,P,I,g.vec(0.,0.,.045),.060,.125); t=g.attr('t'); L=g.attr('lit','OBJECT'); x=(h*.55+w*.95)*(g.noise(P,45,3)*.4+.8)*(1-g.attr('rib')*.55)*(1-g.attr('edge')*.55)*(L+.02); T=g.ramp(t,[(0,pal[0]),(.42,pal[1]),(.95,pal[2])]); g.set(Base_Color=T*.30,Roughness=.6,Emission_Color=g.ramp(g.clamp(x*.75),CANDLE)*T,Emission_Strength=x*2.9); m=g.done(); P_=[];F=[];T_=[];Rb=[];Ed=[]; nu,nv=11,11
    for k,(n,R0,Ln,tl,w_) in enumerate(((8,.040,.250,12,.078),(8,.040,.205,38,.074),(6,.026,.130,68,.050))):
        for i_ in range(n):
            a=2*math.pi*(i_+(k%2)*.5)/n; o=len(P_); tilt=math.radians(tl)
            for j_ in range(nv):
                t_=j_/(nv-1); wd=w_*math.sin(math.pi*(.10+.90*t_**.85))**.75*(1 if t_<1 else .02); curl=.55*t_*t_
                for q in range(nu): sg=-1+2*q/(nu-1); r=R0+Ln*t_*math.cos(tilt+curl*.6); z=Ln*t_*math.sin(tilt+curl)+.030*sg*sg*math.sin(math.pi*t_); y=sg*wd; P_.append((r*math.cos(a)-y*math.sin(a),r*math.sin(a)+y*math.cos(a),z-.02+.004*k)); T_.append(t_); Rb.append(math.exp(-(sg/.12)**2)*.8+.5*math.exp(-((abs(sg)-.5)/.10)**2)); Ed.append(max(0,(abs(sg)-.80)/.2))
            F+=[(o+j_*nu+q,o+j_*nu+q+1,o+(j_+1)*nu+q+1,o+(j_+1)*nu+q) for j_ in range(nv-1) for q in range(nu-1)]
    nf=len(F); o=len(P_); H_=g_halo(); K=28
    P_+=[(0,0,-.028)]+[(rr*math.cos(2*math.pi*i_/K),rr*math.sin(2*math.pi*i_/K),-.028) for rr in(.22,.42,.68,1.0) for i_ in range(K)]; T_+=[1.]+[v for v in(.62,.24,.07,0) for _ in range(K)]; Rb+=[0]*(4*K+1); Ed+=[0]*(4*K+1); F+=[(o,o+1+i_,o+1+(i_+1)%K) for i_ in range(K)]+[(o+1+q*K+i_,o+1+(q+1)*K+i_,o+1+(q+1)*K+(i_+1)%K,o+1+q*K+(i_+1)%K) for q in range(3) for i_ in range(K)]
    me=bpy.data.meshes.new(name); me.from_pydata(P_,[],F); me.materials.append(m); me.materials.append(H_); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.polygons.foreach_set('material_index',[0]*nf+[1]*(len(F)-nf))
    for n,x_ in(('t',T_),('rib',Rb),('edge',Ed)): me.attributes.new(n,'FLOAT','POINT').data.foreach_set('value',x_)
    return me
def g_halo(name='halo',col=(1,.20,.055),k=.16):
    """additive pool of light: emission over a clear sheet"""
    if name in bpy.data.materials: return bpy.data.materials[name]
    g=G(name); e=g.node('ShaderNodeEmission'); t=g.node('ShaderNodeBsdfTransparent'); a=g.node('ShaderNodeAddShader'); g.put(g.vec(*col),e.inputs[0]); g.put(g.attr('t')*g.attr('lit','OBJECT')*k,e.inputs[1]); g.nt.links.new(e.outputs[0],a.inputs[0]); g.nt.links.new(t.outputs[0],a.inputs[1]); g.nt.links.new(a.outputs[0],g.out.inputs[0]); return g.done()
def float_lotus(P,z,litfn=None,size=(.8,1.3),seed=0):
    r=random.Random(seed); me=lotus(); O=[]
    for i,p in enumerate(P):
        o=link(bpy.data.objects.new('lts',me)); s=r.uniform(*size); o.scale=(s,)*3; o.location=(p[0],p[1],z+.065*s); o.rotation_euler=(r.uniform(-.025,.025),r.uniform(-.025,.025),r.uniform(0,6.28)); o['lit']=1.0; o.visible_shadow=False
        if litfn: lit(o,litfn(p,i))
        O.append(o)
    return O
# ------------------------------------------------------------------ mountains: silk stretched over ridges, painted in mineral blue and green, gilt along every ridge
MT={'jade':((.012,.40,.24),(.010,.30,.26),(.62,.22,.050)),'azure':((.012,.105,.60),(.008,.30,.36),(.60,.20,.060)),'teal':((.010,.27,.42),(.010,.36,.24),(.62,.20,.050)),'plum':((.50,.045,.16),(.22,.05,.25),(.80,.24,.07)),'gold':((.95,.42,.07),(.85,.17,.03),(.75,.09,.03))}
FOG=dict(col=(.020,.075,.120),z=(-.5,3.2),d=(26,130),k=.85)
def fogged(g,C,e,col=None,z=None,d=None,k=None):
    """mist by height above the water and by distance: returns colour*strength ready for the emission socket"""
    F_={**FOG,**{q:v for q,v in dict(col=col,z=z,d=d,k=k).items() if v is not None}}; Wz=g.world().xyz()[2]; D=Sx(g,g.node('ShaderNodeCameraData').outputs['View Distance']); n=g.noise(g.world()*g.vec(1.,1.,2.4),.11,3,.55); lo=1-g.step(Wz+(n-.5)*F_['z'][1]*1.6,F_['z'][0],F_['z'][1]); far=g.step(D,F_['d'][0],F_['d'][1],False); m=g.clamp(lo*.80+far*.62)*F_['k']; fc=g.vec(*F_['col'])*g.val('fog',1.); return (C*e)*(1-m)+fc*m,m
def peakmat(k):
    n=f'peak_{k}'
    if n in bpy.data.materials: return bpy.data.materials[n]
    a,b,c=MT[k]; g=G(n); P=g.P(); I=g.I(); h=g.attr('h'); L=g.attr('lit','OBJECT'); fold=g.attr('fold'); line=g.attr('line'); n1=g.noise(P,1.6,6,.65); n2=g.noise(P*g.vec(1.,1.,.22),26,3,.6); q,w=bulb(g,P,I,g.vec(0.,0.,.30),.34,.60)
    x=(q*.55+w*.85+.16)*(n1*.6+.68)*(n2*.35+.80)*(fold**1.35*.88+.14)*(g.facing()*.45+.62); T=g.ramp(h+(n1-.5)*.30+(fold-.5)*.10,[(.03,c),(.20,tuple((p_*.5+r*.5) for p_,r in zip(b,c))),(.40,b),(.82,a)]); hotc=g.mix(g.clamp(x*.8-.45),T,T*1.6+g.vec(.05,.05,.02)); C=g.mix(line,hotc,(1,.40,.075)); foot=g.step(h+(n1-.5)*.25,.02,.42); e=(x*(.30+.70*foot)+line*(.20+.26*foot))*(L+.022)*2.35; C2,m=fogged(g,C,e)
    g.set(Base_Color=T*.25,Roughness=.7,Specular_IOR_Level=.2,Emission_Color=C2,Emission_Strength=1.); return g.done()
def mist(x0,x1,y,z,H,col=(.05,.16,.22),k=.5,seed=0,drift=.0,N=0):
    """a hanging veil of mist between two rows of mountains: additive, soft on every edge"""
    n=f'mist{seed}'; g=G(n); u=g.attr('u'); v=g.attr('v'); t=g.val('t',0.); w=g.world(); q=g.noise(w*g.vec(1.,1.,2.6)+g.vec(1.,0.,0.)*t,.075,5,.6); q2=g.noise(w*g.vec(1.,1.,2.)+g.vec(1.6,0.,.2)*t,.24,4,.6); a=g.step(q*.75+q2*.35-g.abs(v-.30)*.90,.08,.52)*g.step(u,0.,.12)*(1-g.step(u,.88,1.))*g.step(v,0.,.10)*(1-g.step(v,.70,1.)); e=g.node('ShaderNodeEmission'); tr=g.node('ShaderNodeBsdfTransparent'); ad=g.node('ShaderNodeAddShader'); mx=g.node('ShaderNodeMixShader'); g.put(g.vec(*col),e.inputs[0]); e.inputs[1].default_value=1.; g.put(a*k,mx.inputs[0]); g.nt.links.new(tr.outputs[0],mx.inputs[1]); g.nt.links.new(e.outputs[0],mx.inputs[2]); g.nt.links.new(mx.outputs[0],g.out.inputs[0]); m=g.done()
    U_=np.linspace(0,1,2); P_=[(lerp(x0,x1,a_),y,z+H*b_) for b_ in U_ for a_ in U_]; o=grid(n,P_,2,2,m,attrs=dict(u=[0,1,0,1],v=[0,0,1,1])); o.visible_shadow=False; q=g.nt.nodes['t'].outputs[0]
    if N: q.default_value=0; q.keyframe_insert('default_value',frame=0); q.default_value=drift*N/24; q.keyframe_insert('default_value',frame=N)
    return o
def pinn(H,R,seed,kind,par,loc,lit_=1.0,nu=264,nv=84,squash=.8):
    """one fluted summit in unit space: ridges start at the crown, fork on the way down, and flare at the foot"""
    r=np.random.default_rng(seed); n=int(r.integers(6,9)); a=np.linspace(0,2*np.pi,nu,endpoint=False); t=np.linspace(0,1,nv); T_,A_=np.meshgrid(t,a,indexing='ij'); W_=.50*(fbm(np.cos(A_)*1.4+seed,np.sin(A_)*1.4+T_*2.2,seed,4)-.5)+.10*np.sin(T_*7+seed); tri=lambda x:1-np.abs(((x/(2*np.pi))%1)*2-1); B=A_+W_*(1.2-T_*.6); f1=tri(B*n); f2=tri(B*n*2+.9+1.5*W_); f3=tri(B*n*4+2.1+3*W_); lo=np.clip((.74-T_)/.25,0,1); lo2=np.clip((.42-T_)/.25,0,1)
    fold=np.maximum(f1**1.15,np.maximum(f2**1.3*.86*lo,f3**1.4*.62*lo2)); prof=np.interp(T_,[0,.10,.28,.52,.74,.89,.965,1],[1.12,.90,.66,.485,.345,.225,.115,.0]); step=1+.10*np.sin(T_*15+2.6*np.sin(A_*2+seed)+seed)*np.sin(np.pi*T_); q=prof*step*(.66+.40*fold*(1-.35*T_)+.14*(fbm(np.cos(A_)*3+seed,np.sin(A_)*3+T_*6,seed+5,4)-.5)); ro=R/H; lean=r.uniform(-.12,.12,2); X_=q*np.cos(A_)*ro+lean[0]*T_**1.5; Y_=q*np.sin(A_)*ro*squash+lean[1]*T_**1.5; Z_=T_*(1+.0*A_)
    line=np.clip((np.maximum(f1,np.where(lo>.5,f2*.985,0))-.915)/.06,0,1)*np.clip((T_-.015)/.05,0,1)*np.clip((1-T_)/.03,0,1)*(.55+.45*T_); o=grid('peak',np.stack([X_,Y_,Z_],-1).reshape(-1,3),nu,nv,peakmat(kind),True,attrs=dict(h=T_.ravel(),fold=fold.ravel(),line=line.ravel())); o.location=loc; o.scale=(H,)*3; o['lit']=float(lit_); o.visible_shadow=False; return o
def peak(x,y,z,H,R,seed=0,kind='jade',lit_=1.0,sat=5,spread=1.0,alt=None):
    """a main summit with a court of lower ones around its feet. returns all of them"""
    r=random.Random(seed*17+1); O=[pinn(H,R,seed,kind,None,(x,y,z),lit_)]; K=[kind,alt or {'jade':'teal','teal':'azure','azure':'jade','plum':'gold','gold':'plum'}[kind]]
    for i in range(sat): a=math.radians(r.uniform(195,345)) if i<sat*.7 else math.radians(r.uniform(0,180)); d=R*r.uniform(.55,1.05)*spread; k=r.uniform(.30,.66); O.append(pinn(H*k,R*r.uniform(.42,.66),seed*31+i,K[(i+1)%2],None,(x+math.cos(a)*d*1.25,y+math.sin(a)*d*.8,z),lit_,200,64))
    return O
def seed_():pass
# ------------------------------------------------------------------ carp
def carp(name='carp',tint=(1,.16,.04),tail=(1,.42,.10),L_=1.5,bend=0.):
    """silk carp, about L_ long, head towards -Y, bulb in the belly. bend: radians of body curl (animated with a deform modifier)"""
    e=link(bpy.data.objects.new(name,None)); g=G('m_'+name); P=g.P(); I=g.I(); L=g.attr('lit','OBJECT'); u=g.attr('u'); v=g.attr('v'); h,w=bulb(g,P,I,g.vec(0.,-.10,0.),.17,.36)
    row=g.m('FLOOR',u*17.); fu=u*17.-row; vv=v*16.+g.m('MODULO',row,2.)*.5; fv=vv-g.m('FLOOR',vv)-.5; d=(fv*fv*1.25+(fu-.15)*(fu-.15)).__pow__(.5); sc_=g.step(g.abs(d-.60),.10,.02)*g.step(u,.27,.32); fan=g.step(d,.65,.0)
    x=(h*.95+w*.62)*(g.facing()*.55+.55)*(1-sc_*.0)*(1-g.attr('rib')*.35)*(fan*.45+.72); T=g.mix(g.step(v+g.noise(P,3.,3)*.6-.3,.15,.75),(1,.80,.50),tint); T=g.mix(sc_,T,(1,.72,.26)); face=1-g.step(u,.20,.33); T=g.mix(face*.8,T,tint); e_=x*L*(1-face*.45); g.set(Base_Color=T*.3,Roughness=.45,Emission_Color=g.ramp(g.clamp(e_*.8),CANDLE)*T,Emission_Strength=e_*3.0); m=g.done(); nu,nv=64,84; P_=[];Ua=[];Va=[];Rb=[]
    for j in range(nv):
        t=j/(nv-1); y=-.5+t*.86; rz=np.interp(t,[0,.04,.14,.30,.48,.70,.88,1],[.012,.070,.135,.178,.175,.115,.058,.050]); rx_=np.interp(t,[0,.04,.14,.30,.48,.70,.88,1],[.012,.062,.108,.128,.120,.072,.030,.016])
        for i in range(nu): a=2*math.pi*i/nu; P_.append((rx_*math.sin(a),y,rz*math.cos(a)*(1 if math.cos(a)>0 else .86))); Ua.append(t); Va.append(abs((a/math.pi+1)%2-1)); Rb.append(math.exp(-((((t*11)%1)-.5)/.07)**2))
    b=grid(name+'_b',P_,nu,nv,m,True,attrs=dict(u=Ua,v=Va,rib=Rb)); b.parent=e; parts=[b]
    gf=G('f_'+name); P=gf.P(); t=gf.attr('t'); s_=gf.attr('s'); ray=gf.sin(s_*62.)*.5+.5; x=(1-t*.78)*(ray*.45+.6)*gf.attr('lit','OBJECT')*.62; gf.set(Base_Color=tuple(q*.3 for q in tail),Roughness=.5,Emission_Color=gf.ramp(gf.clamp(x*1.1),CANDLE)*gf.vec(*tail),Emission_Strength=x*2.4,Alpha=.94-t*.30); fm=gf.done(); gm=bpy.data.materials.get('lamp_wire') or mat('lamp_wire',(.95,.52,.17),1,.32); W=[]
    def fin(root,tip,nm='fin',n=26,k=12):
        """root, tip: functions s(0..1) -> point"""
        Q=[];T_=[];Ss=[]
        for j in range(k):
            t=j/(k-1)
            for i in range(n): s=i/(n-1); p,q=V(root(s)),V(tip(s)); c=p.lerp(q,t); c.x+=.018*math.sin(s*math.pi*7)*t; Q.append(tuple(c)); T_.append(t); Ss.append(s)
        o=grid(nm,Q,n,k,fm,attrs=dict(t=T_,s=Ss)); o.parent=e; parts.append(o); W.append(tube([Q[(k-1)*n+i] for i in range(n)],np.full(n,.0028),5)); [W.append(tube([Q[j*n+i] for j in range(k)],np.linspace(.003,.0015,k),4)) for i in range(0,n,5)]
    ri=lambda t:np.interp(t,[0,.04,.14,.30,.48,.70,.88,1],[.012,.070,.135,.178,.175,.115,.058,.050])
    fin(lambda s:(0,-.5+(.30+.44*s)*.86,ri(.30+.44*s)*.98),lambda s:(0,-.5+(.40+.52*s)*.86,ri(.30+.44*s)+.17*math.sin(math.pi*(.18+.80*s))**.7*(1-.35*s)))
    fin(lambda s:(0,.355,.050-.095*s),lambda s:(.05*math.sin(s*9),.355+.36-.17*math.sin(math.pi*s)**1.4,.27-.52*s))
    for q in(1,-1):
        fin(lambda s,q=q:(q*.105,-.5+(.24+.07*s)*.86,-.060),lambda s,q=q:(q*(.30-.05*s),-.5+(.36+.22*s)*.86,-.19-.05*s),n=16); fin(lambda s,q=q:(q*.055,-.5+(.55+.07*s)*.86,-.115),lambda s,q=q:(q*(.13-.02*s),-.5+(.66+.12*s)*.86,-.225),n=12)
        o=raw('eye',*ball((q*.098,-.425,.030),(.018,.030,.030),24,14),mat('ce_w',(.9,.80,.6),0,.2,emit=(1,.62,.25),e=.35)); o.parent=e; parts.append(o); o=raw('eye',*ball((q*.112,-.428,.030),(.009,.018,.018),20,12),mat('ce_k',(.004,.003,.003),0,.05)); o.parent=e; parts.append(o)
        W.append(tube(cr3([(q*.045,-.482,-.030),(q*.085,-.53,-.075),(q*.12,-.50,-.13)],14),np.linspace(.004,.0015,14),6))
    o=raw('wires',*join_arrays(W),gm); o.parent=e; parts.append(o)
    if bend:
        for o in parts: md=o.modifiers.new('b','SIMPLE_DEFORM'); md.deform_method='BEND'; md.deform_axis='X'; md.angle=bend
    for o in parts: o['lit']=1.0; o.visible_shadow=False
    e.scale=(L_,)*3; e.rotation_mode='XYZ'; return e,parts
# ------------------------------------------------------------------ the great dragon: papier-mache head and pleated hoops, relit from inside
_S=S; exec(open('/home/user/productvideo/cg2027/spring/fest.py').read(),globals()); S=_S
class LampDragon(Dragon):
    def __init__(s,n=46,R=.34,gap=.235,power=0):
        mm={k:mat('dg_'+k,(.95,.50,.14),1,.30,emit=(1,.40,.08),e=.42) for k in('gold',)}; mm['leaf']=mm['gold']; mm['fu']=mat('dg_fu',(.95,.50,.15),1,.30,emit=(1,.42,.10),e=.12); mm['cream']=mat('dg_cream',(.9,.7,.4),0,.5); Dragon.__init__(s,mm,n,R,gap)
        def scales(g,P,e,T):
            x,y,z=P.xyz(); a=g.m('ARCTAN2',x,z)*(18/6.28318); row=g.m('FLOOR',y*2.+1.); fy=y*2.+1.-row; seam=g.step(g.abs(y),.36,.50); a2=a+g.m('MODULO',row,2.)*.5; fa=a2-g.m('FLOOR',a2)-.5; d=(fa*fa*1.2+(fy-.1)*(fy-.1))**.5; edge=g.step(g.abs(d-.62),.11,.02); return e*(g.step(d,.72,.10)*.75+.38)*(1-seam*.62),g.mix(edge,(1,.27,.03),(1,.70,.22))
        def face(g,P,e,T):      # hoops, brow and cheek painted on silk
            x,y,z=P.xyz(); hy=y*7.; r_=g.abs(hy-g.m('FLOOR',hy)-.5); rib=g.step(r_,.455,.49); n=g.noise(P,4.5,3,.5); ax=g.abs(x); sw=g.sin((y*1.6+z*2.6+ax*1.2+n*.5)*13.)*.5+.5; line=g.step(g.abs(sw-.5),.13,.03)*g.step(ax,.06,.11)*g.step(z,-.02,.04); T2=g.mix(g.step(z+n*.12,.16,.0),(1,.30,.035),(1,.66,.24)); T2=g.mix(line*.85,T2,(1,.055,.012)); T2=g.mix(g.step(y+n*.35,-.62,-.98)*.8,T2,(1,.13,.02)); return e*(1-rib*.62),T2
        body=silk('dg_body',(1,.4,.06),(0,0,0),.75,1.0,3.0,ramp=CANDLE,fib=.12,extra=scales,hot=.35,wide=.95,fc=(1.0,.16)); belly=silk('dg_belly',(1,.72,.36),(0,0,0),.75,1.0,2.2,ramp=CANDLE,fib=.12,hot=.3,wide=.9,fc=(.9,.2)); head=silk('dg_head',(1,.36,.05),(0,-.30,.08),.30,.50,2.5,ramp=CANDLE,fib=.5,hot=.30,wide=.80,extra=face,fc=(.95,.16)); fin=silk('dg_fin',(.06,.85,.62),(0,0,-.2),.5,.9,1.7,ramp=CANDLE,fib=.4,hot=.3,wide=.9); red=silk('dg_red',(1,.09,.03),(0,0,0),.45,.75,2.8,ramp=CANDLE,fib=.4,hot=.3,wide=.9); cream=silk('dg_cr',(1,.72,.40),(0,0,0),.45,.75,2.6,ramp=CANDLE,fib=.4,hot=.3,wide=.85)
        SW={'d_red':head,'d_jade':fin,'d_fur':cream,'d_hot':red,'dg_cream':belly}; me=bpy.data.meshes['d_hoop']; me.materials[0]=body; me.materials[2]=belly; seen=set()
        s.groups=[s.head]+[e for e,_ in s.seg]+[s.tail]; s.kids=[]
        for g_ in s.groups:
            k=[o for o in g_.children_recursive if o.type=='MESH']; s.kids.append(k)
            for o in k:
                if o.data.name in seen: continue
                seen.add(o.data.name)
                for i,m in enumerate(o.data.materials):
                    if m and m.name in SW: o.data.materials[i]=SW[m.name]
        for o in s.tail.children: o.data.materials[0]=red
        
        em_=bpy.data.meshes['d_eye']; w=A([v.co[:] for v in em_.vertices]); an=np.degrees(np.arccos(np.clip(-w[:,1],-1,1))); slit=np.hypot(w[:,0]*2.6,w[:,2]); C_=np.where((slit<.62)[:,None]&(w[:,1]<0)[:,None],A([.006,.002,.001]),np.where((an<54)[:,None],A([1.,.40,.02]),np.where((an<60)[:,None],A([.05,.012,.004]),A([1.,.78,.42])))); t_=bpy.data.objects.new('t_',em_); setcol(t_,C_)
        nt=em_.materials[0].node_tree; bs=nt.nodes['Principled BSDF']; ats=[n for n in nt.nodes if n.type in('ATTRIBUTE','VERTEX_COLOR')]
        if ats and not bs.inputs['Emission Color'].is_linked: nt.links.new(ats[0].outputs['Color'],bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=1.6
        tb=bpy.data.materials['d_wht'].node_tree.nodes['Principled BSDF']; tb.inputs['Emission Color'].default_value=(1,.80,.52,1); tb.inputs['Emission Strength'].default_value=.55
        for o in s.head.children:
            n_=o.data.name.split('.')[0] if o.type=='MESH' else ''
            if n_ in('d_horn','d_horn2'): o.scale=V(o.scale)*1.55
            elif n_=='d_brow': o.scale=V((o.scale[0]*1.35,1.35,1.5)); o.location.z-=.018
            elif n_=='d_whis': o.scale=V(o.scale)*1.45
        for k,o in enumerate(s.mane): o.scale=V(o.scale)*(1.75 if k%2 else 1.55)
        s.head.scale=(R/.34*1.12,)*3; s.tail.scale=(R/.34*.8,)*3
    def light(s,fn,N):
        """fn(i,n) -> [(frame,value)] : brightness of part i (0 = head)"""
        for i,k in enumerate(s.kids):
            for o in k: lit(o,fn(i,len(s.kids)))
# ------------------------------------------------------------------ sea of clouds, the last lantern, molten-iron sparks
SUNV=[]
def lum(name,g,v): n=g.val(name,v); SUNV.append((name,g.nt.nodes[name].outputs[0])); return n
def cloudsea(x0,x1,y0,y1,z,sun=(0,1,.12),seed=0,nx=560,ny=360,amp=2.4,scale=1.0,night_=(.018,.042,.085),day=(1,.36,.085)):
    from scipy.spatial import cKDTree; r=np.random.default_rng(seed); U_,T_=np.meshgrid(np.linspace(-1,1,nx),np.linspace(0,1,ny)); T_=T_**2.1; Y_=T_*(y1-y0)+y0; HW=max((x1-x0)/2,.78*(y1-y0)); X_=(x0+x1)/2+U_*(16+(HW-16)*T_); x0,x1=(x0+x1)/2-HW,(x0+x1)/2+HW; H=np.zeros_like(X_); W_=np.stack([X_.ravel(),Y_.ravel()],1); W_=W_+1.6*np.stack([fbm(X_*.10,Y_*.10,seed+1,3).ravel()-.5,fbm(X_*.10+9,Y_*.10,seed+2,3).ravel()-.5],1)*6
    for cell,a in((15,.85),(7.0,.80),(3.4,.62),(1.7,.34),(.85,.15)):
        c=cell*scale; n=int((x1-x0+20)*(y1-y0+20)/c**2); C=np.stack([r.uniform(x0-10,x1+10,n),r.uniform(y0-10,y1+10,n)],1); d,ix=cKDTree(C).query(W_,k=5); h=r.uniform(.55,1.1,n)[ix]; dome=h*np.sqrt(np.clip(1-(d/(c*1.05))**2,0,1)); H+=a*(np.log(np.exp(dome*22).sum(1))/22-.073).reshape(X_.shape)
    g=G('cloudsea'); ge=g.node('ShaderNodeNewGeometry'); Nn=Vx(g,ge.outputs['Normal']); P=g.world(); sd=V(sun).normalized(); dl=Nn.dot(g.vec(*sd)); up=Nn.xyz()[2]; hh=g.attr('h'); D=Sx(g,g.node('ShaderNodeCameraData').outputs['View Distance']); far=g.step(D,30.,150.,False); s_=lum('sun',g,0.); ngt=g.vec(*night_)*(up*.35+.12+hh**2.*.95); dy=g.vec(*day)*(g.clamp(dl*.80+.34)**1.5*(g.clamp(hh)**1.6*1.55+.14)*1.7)+g.vec(.17,.024,.030)*(up*.4+.15+hh*.5)+g.vec(1.,.60,.30)*(g.clamp(dl)**4.)*(hh*1.6)
    c=ngt*(1-far*.55)+(dy*(1+far*.6))*s_; g.set(Base_Color=(.16,.18,.22),Roughness=.95,Specular_IOR_Level=.0,Emission_Color=c,Emission_Strength=1.); m=g.done(); return grid('sea',np.stack([X_,Y_,z+amp*H],-1).reshape(-1,3),nx,ny,m,attrs=dict(h=(H/1.9).ravel()))
def sunlamp(x,y,z,R,gores=22):
    """the biggest lantern of all: orange silk on a cage as tall as a mountain. value nodes: wave (0..1.3) spreads the fire from the heart"""
    g=G('sunlamp'); P=g.P(); X,Y,Z=P.xyz(); d=(X*X+Z*Z)**.5; wv=g.val('wave',0.); L=g.step(wv*1.25-d,-.02,.16); front=g.exp(-(((wv*1.25-d-.04)/.055)**2.))*g.step(wv,.02,.1); a=g.m('ARCTAN2',X,g.m('MAXIMUM',-Y,.0001)); ga=g.abs(g.sin(a*(gores/2))); seam=g.step(ga,.16,.03); n=g.noise(P,3.2,5,.6); br=(ga**.4*.10+.92)*(n*.16+.92)*(1-seam*.16); core=g.mix(g.step(d,.52,1.),(1,.112,.002),(1,.060,.004)); C=core*(L*br*1.10)+g.vec(1.,.62,.20)*(front*3.5)+(g.vec(.074,.0125,.0085)*(ga*.75+.25)+g.vec(.16,.070,.016)*seam*.8)*(1-L)+g.vec(.05,.075,.13)*(g.facing().__rsub__(1.)**3.)*(1-L)
    g.set(Base_Color=(.05,.012,.008),Roughness=.7,Emission_Color=C,Emission_Strength=1.); m=g.done(); V_,F=ball((0,0,0),1.0,132,64); o=raw('sunlamp',V_,F,m); o.rotation_euler=(math.radians(90),0,0); 
    me=o.data; co=A([v.co[:] for v in me.vertices]); me.vertices.foreach_set('co',np.stack([co[:,0],co[:,2]*-1 if False else co[:,2],co[:,1]],1).astype('f4').ravel()); o.rotation_euler=(0,0,0); me.update(); o.location=(x,y,z); o.scale=(R,R*.35,R); return o,g.nt.nodes['wave'].outputs[0]
def sky2(dawn=0.):
    """night that can turn into morning. returns the value socket"""
    nt=bpy.context.scene.world.node_tree; b=nt.nodes['Background']; g=G.__new__(G); g.nt=nt; g.N=nt.nodes; P=Vx(g,g.node('ShaderNodeTexCoord').outputs['Generated']).norm(); x,y,z=P.xyz(); v=g.val('dawn',dawn); h=g.clamp(z*1.25+.10); st=g.voro(P*150.,1.); star=g.step(st,.055,.02)*g.step(g.noise(P,9.,2),.50,.62)*g.step(z,.02,.25)*(1-v)
    n=g.ramp(h,[(0,(.040,.075,.130)),(.16,(.020,.045,.100)),(.5,(.007,.016,.045)),(1,(.002,.005,.018))]); warm=g.clamp((y*.8+.35)); d=g.ramp(h+(g.noise(P*g.vec(1.,1.,5.),2.4,5,.6)-.5)*.16,[(0,(1.0,.56,.17)),(.12,(1.0,.34,.070)),(.30,(.80,.145,.040)),(.55,(.40,.045,.045)),(1,(.10,.020,.050))])*(warm*.8+.35); c=n*(1-v)+d*v+g.vec(.65,.8,1.)*star*.9; nt.links.new(c.k,b.inputs[0]); b.inputs[1].default_value=1.0; return nt.nodes['dawn'].outputs[0]
def sparks(P0,V0,T0,life,N,size=.012,stretch=.035,g_=4.2,drag=.55,name='sparks',hue=((1,.86,.52),(1,.36,.06),(.65,.045,.01)),gain=16):
    """ballistic embers computed in geometry nodes; every one is a thin streak along its flight"""
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in P0],[],[]); n=len(P0)
    for k,v in(('t0',T0),('life',life)): me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.broadcast_to(np.asarray(v,'f4'),(n,)).copy())
    me.attributes.new('vel','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.asarray(V0,'f4').ravel()); o=link(bpy.data.objects.new(name,me)); st=raw(name+'_i',[(.5,0,0),(-.5,0,0),(0,.5,0),(0,-.5,0),(0,0,.5),(0,0,-.5)],[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)],None or emission_age(name,hue,gain),False); st.location=(0,0,-9999); st.hide_render=True
    t=bpy.data.node_groups.new(name,'GeometryNodeTree'); t.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); t.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry'); Nn=t.nodes; L=t.links; gi=Nn.new('NodeGroupInput'); go=Nn.new('NodeGroupOutput')
    def at(nm,ty): q=Nn.new('GeometryNodeInputNamedAttribute'); q.data_type=ty; q.inputs[0].default_value=nm; return [s_ for s_ in q.outputs if s_.enabled][0]
    def M(op,a,b=None,c=None):
        q=Nn.new('ShaderNodeMath'); q.operation=op
        for v,i in zip((a,b,c),q.inputs):
            if v is None: continue
            if isinstance(v,(int,float)): i.default_value=v
            else: L.new(v,i)
        return q.outputs[0]
    def VM(op,a,b): q=Nn.new('ShaderNodeVectorMath'); q.operation=op; L.new(a,q.inputs[0]); (L.new(b,q.inputs[3] if op=='SCALE' else q.inputs[1]) if not isinstance(b,(tuple,float,int)) else setattr(q.inputs[3] if op=='SCALE' else q.inputs[1],'default_value',b)); return q.outputs[0]
    tm=Nn.new('GeometryNodeInputSceneTime').outputs['Frame']; age=M('DIVIDE',M('SUBTRACT',tm,at('t0','FLOAT')),24.); lf=at('life','FLOAT'); vel=at('vel','FLOAT_VECTOR'); e=M('EXPONENT',M('MULTIPLY',age,-drag)); k=M('DIVIDE',M('SUBTRACT',1.,e),drag); fall=M('MULTIPLY',M('SUBTRACT',age,k),-g_/drag); cz=Nn.new('ShaderNodeCombineXYZ'); L.new(fall,cz.inputs[2]); off=VM('ADD',VM('SCALE',vel,k),cz.outputs[0]); vz=Nn.new('ShaderNodeCombineXYZ'); L.new(M('MULTIPLY',M('SUBTRACT',1.,e),-g_/drag),vz.inputs[2]); vn=VM('ADD',VM('SCALE',vel,e),vz.outputs[0])
    sp=Nn.new('GeometryNodeSetPosition'); L.new(gi.outputs[0],sp.inputs['Geometry']); L.new(off,sp.inputs['Offset']); ip=Nn.new('GeometryNodeInstanceOnPoints'); L.new(sp.outputs[0],ip.inputs['Points']); oi=Nn.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value=st; L.new(oi.outputs['Geometry'],ip.inputs['Instance']); al=Nn.new('FunctionNodeAlignRotationToVector'); al.axis='Z'; L.new(vn,al.inputs['Vector']); L.new(al.outputs[0],ip.inputs['Rotation'])
    ln=Nn.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; L.new(vn,ln.inputs[0]); u=M('DIVIDE',age,lf); ok=M('MULTIPLY',M('GREATER_THAN',age,0.),M('LESS_THAN',u,1.)); sh=M('MULTIPLY',ok,M('SUBTRACT',1.,M('MULTIPLY',u,.55))); sc=Nn.new('ShaderNodeCombineXYZ'); w=M('MULTIPLY',sh,size); L.new(w,sc.inputs[0]); L.new(w,sc.inputs[1]); L.new(M('MULTIPLY',sh,M('ADD',M('MULTIPLY',ln.outputs[1],stretch),size)),sc.inputs[2]); L.new(sc.outputs[0],ip.inputs['Scale'])
    sa=Nn.new('GeometryNodeStoreNamedAttribute'); sa.data_type='FLOAT'; sa.domain='INSTANCE'; sa.inputs['Name'].default_value='age'; L.new(ip.outputs[0],sa.inputs[0]); L.new(u,[i for i in sa.inputs if i.name=='Value' and i.enabled][0]); L.new(sa.outputs[0],go.inputs[0]); md=o.modifiers.new('n','NODES'); md.node_group=t; o.visible_shadow=False; return o
def emission_age(name,hue,gain):
    g=G('em_'+name); u=g.attr('age','INSTANCER'); g.set(Base_Color=(0,0,0),Emission_Color=g.ramp(u,[(0,hue[0]),(.45,hue[1]),(1,hue[2])]),Emission_Strength=(1-g.clamp(u)*.8)*gain); return g.done()
def lampost(x,y,z,H=1.9,arm=.42,yaw=0,keys=1.0,R=.17,tint=(1,.085,.03)):
    e=grp((x,y,z),yaw); wd=bpy.data.materials['wood']; a=rbox('lp',(0,0,H/2-.4),(.09,.09,H+.8),wd,e,.01); b=rbox('la',(arm*.5,0,H-.10),(arm+.2,.055,.055),wd,e,.008); V_,F=ball((0,0,0),(.085,.085,.06),24,12); c=raw('cap',V_,F,snowmat()); c.parent=e; c.location=(0,0,H+.01); V_,F=ball((0,0,0),((arm+.2)*.5,.045,.03),24,12); c=raw('cap',V_,F,snowmat()); c.parent=e; c.location=(arm*.5,0,H-.065); o=oval('red',R,.92,tint); o.parent=e; o.location=(arm,0,H-.10-R*1.75); lit(o,keys); l=link(bpy.data.objects.new('ll',bpy.data.lights.new('ll','POINT'))); l.parent=o; l.data.color=(1,.24,.07); l.data.shadow_soft_size=.14
    for f,v in (keys if hasattr(keys,'__len__') else [(0,keys)]): l.data.energy=16*v; l.data.keyframe_insert('energy',frame=f)
    return o
def ironflower(cx,cy,cz,n,t0,N,seed=0,speed=9,spread=.55,dir_=(0,0,1),life=(1.0,2.4),size=.014,**k):
    """da tie hua: molten iron struck into the air"""
    r=np.random.default_rng(seed); d=r.normal(0,1,(n,3))*spread; d=d+A(dir_); d/=np.linalg.norm(d,axis=1,keepdims=True); sp=speed*r.beta(2.2,2.0,n)*1.5; return sparks(np.tile([cx,cy,cz],(n,1))+r.normal(0,.05,(n,3)),d*sp[:,None],t0+r.exponential(2.2,n) if np.isscalar(t0) else t0,r.uniform(*life,n),N,size,name=f'iron{seed}',**k)

import ast as _ast
_src=open('/home/user/productvideo/cg2027/spring/scenes_b.py').read()
for _n in _ast.parse(_src).body:
    if getattr(_n,'name','') in('glyphs','logo_geo'): exec(_ast.get_source_segment(_src,_n),globals())
def title3(lang,x,y,C,s=4.0,t=(8,18,28,40),N=0):
    """the greeting, cut out of light, on the face of the sun; CoolFly in black below it"""
    iv=emission('t_iv',(1,.90,.70),1.15); ink=emission('t_ink',(.0015,.0012,.0012),1.0); T=[]
    def pt(g,z,m,t0,dy=0.): o=sheet(shapely.affinity.scale(g,s,s,origin=(0,0)),m,m,.02,'ty',.002); o.location=(x,y-dy,C+z*s); o.visible_shadow=False; T.append((o,t0)); return o
    if lang=='zh': pt(glyphs('新春快乐','SerifSC-Black',1.34,1.04),.92,iv,t[0]); pt(glyphs('丁未羊年  二〇二七','SansSC-Bold',.36,1.18),-.13,ink,t[1]); 
    else: pt(glyphs('Happy','SerifSC-Black',1.06),1.52,iv,t[0]); pt(glyphs('Chinese New Year','SerifSC-Black',.61),.62,iv,t[0]+5); pt(glyphs('Year of the Goat 2027','NS-Bold',.38,1.02),-.18,ink,t[1])
    pt(logo_geo(2.3),-.90,ink,t[2])
    def fn(f):
        for o,t0 in T: u=back(prog(f,t0,t0+10),1.4); q=max(u,.0005); o.scale=(q,1,q)
    animate(1,max(q for _,q in T)+12,fn,[o for o,_ in T])
