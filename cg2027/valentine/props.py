"""Table for one: cloth (simulated), rose, taper candle, silver, bentwood chair, lanterns, petals. Everything is modelled in code."""
def mesh(name,V,F,mt=None,smooth=True,parent=None,loc=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]); 
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    if mt: me.materials.append(mt)
    o=link(bpy.data.objects.new(name,me)); o.parent=parent
    if loc: o.location=loc
    return o
def lathe(name,prof,mt,n=64,**k):
    """prof: [(r,z)] turned round Z"""
    a=np.linspace(0,2*math.pi,n,endpoint=False); V=[(r*math.cos(t),r*math.sin(t),z) for r,z in prof for t in a]; m=len(prof)
    return mesh(name,V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n)],mt,**k)
def rod(name,pts,r,mt,closed=False,parent=None,res=6):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; s=c.splines.new('NURBS'); s.points.add(len(pts)-1); s.order_u=4; s.use_endpoint_u=not closed; s.use_cyclic_u=closed; s.resolution_u=8
    for i,p in enumerate(pts): s.points[i].co=(*p[:3],1); s.points[i].radius=p[3] if len(p)>3 else 1
    c.bevel_depth=r; c.bevel_resolution=res; c.use_fill_caps=True; c.materials.append(mt); o=link(bpy.data.objects.new(name,c)); o.parent=parent; return o
def nodes(m): nt=m.node_tree; return nt,nt.nodes,nt.links,nt.nodes.get('Principled BSDF')
# ------------------------------------------------------------------ materials
def linen():
    m=mat('linen',(.86,.82,.76),0,.82,Sheen_Weight=.25); nt,N,L,b=nodes(m); t=N.new('ShaderNodeTexCoord'); h=[]
    for ax in(0,1):
        w=N.new('ShaderNodeTexWave'); w.bands_direction='XY'[ax]; w.inputs['Scale'].default_value=210; w.inputs['Distortion'].default_value=1.2; w.inputs['Detail'].default_value=1; L.new(t.outputs['UV'],w.inputs[0]); h.append(w)
    a=N.new('ShaderNodeMath'); a.operation='ADD'; L.new(h[0].outputs[1],a.inputs[0]); L.new(h[1].outputs[1],a.inputs[1]); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.22; bp.inputs['Distance'].default_value=.0012; L.new(a.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def silver(): return mat('silver',(.93,.92,.90),1,.09)
def brass(): return mat('brass',(.86,.56,.22),1,.20)
def velvet(name='velvet',a=(.36,.002,.026),b_=(.085,.0,.008)):
    """rose petal: dark at the base, sheen on the rim, light passes through"""
    m=mat(name,a,0,.48,Sheen_Weight=.45,Subsurface_Weight=.12,Subsurface_Scale=.01); nt,N,L,b=nodes(m); b.inputs['Sheen Tint'].default_value=(1,.32,.42,1); at=N.new('ShaderNodeAttribute'); at.attribute_name='rim'; r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*b_,1); r.color_ramp.elements[1].color=(*a,1); r.color_ramp.elements[1].position=.85; L.new(at.outputs['Fac'],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=260; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.0006; L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def thin_glass(name='glass',col=(1,1,1),r=.02):
    """transparent + fresnel gloss: no refraction noise"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N,L=nt.nodes,nt.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); x=N.new('ShaderNodeMixShader'); t=N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*col,1); g=N.new('ShaderNodeBsdfAnisotropic') if False else N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=r; f=N.new('ShaderNodeLayerWeight'); f.inputs[0].default_value=.28; mr=N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.05; mr.inputs['To Max'].default_value=.85; L.new(f.outputs['Facing'],mr.inputs[0]); L.new(mr.outputs[0],x.inputs[0]); L.new(t.outputs[0],x.inputs[1]); L.new(g.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0]); return m
def fire(name='fire',e=1.0):
    """flame: blue foot, clear heart, gold tip. seen by camera and mirrors only; real light comes from a lamp"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N,L=nt.nodes,nt.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); x=N.new('ShaderNodeMixShader'); t=N.new('ShaderNodeBsdfTransparent'); em=N.new('ShaderNodeEmission'); at=N.new('ShaderNodeAttribute'); at.attribute_name='h'
    r=N.new('ShaderNodeValToRGB'); E=r.color_ramp.elements; E[0].color=(.10,.16,1,1); E[1].color=(1,.42,.07,1); q=E.new(.16); q.color=(.9,.32,.10,1); q=E.new(.42); q.color=(1,.62,.22,1); L.new(at.outputs['Fac'],r.inputs[0]); L.new(r.outputs[0],em.inputs[0])
    s=N.new('ShaderNodeValToRGB'); E=s.color_ramp.elements; E[0].color=(.10,)*3+(1,); E[1].color=(.55,)*3+(1,); q=E.new(.30); q.color=(.45,)*3+(1,); q=E.new(.55); q.color=(1,)*3+(1,); L.new(at.outputs['Fac'],s.inputs[0]); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=14*e; mu.name='gain'; L.new(s.outputs[0],mu.inputs[0]); L.new(mu.outputs[0],em.inputs[1])
    lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.45; mr.inputs['From Max'].default_value=1; mr.inputs['To Min'].default_value=1; mr.inputs['To Max'].default_value=0; L.new(lw.outputs['Facing'],mr.inputs[0]); L.new(mr.outputs[0],x.inputs[0]); L.new(t.outputs[0],x.inputs[1]); L.new(em.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; return m
# ------------------------------------------------------------------ cloth: one real simulation, cached
def drape(half=.72,R=.375,top=.745,n=150):
    p=f'{SP}/lib/drape.npz'
    if not os.path.exists(p):
        sc=bpy.context.scene; bpy.ops.mesh.primitive_cylinder_add(radius=R,depth=.03,vertices=96,location=(0,0,top-.015)); cy=bpy.context.object; cy.modifiers.new('c','COLLISION'); cy.collision.thickness_outer=.004; cy.collision.cloth_friction=30
        g=np.linspace(-half,half,n); V=[(x,y,top+.02) for y in g for x in g]; o=mesh('cl',V,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)]); o.rotation_euler.z=math.radians(11); md=o.modifiers.new('cl','CLOTH'); s=md.settings; s.quality=7; s.mass=.35; s.tension_stiffness=18; s.compression_stiffness=18; s.shear_stiffness=6; s.bending_stiffness=.45; s.air_damping=2; md.collision_settings.distance_min=.004; md.point_cache.frame_end=70
        for f in range(1,71): sc.frame_set(f)
        d=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(d).data; M=np.array(o.matrix_world); W=np.array([v.co for v in e.vertices])@M[:3,:3].T+M[:3,3]; np.savez(p,V=W); bpy.data.objects.remove(o); bpy.data.objects.remove(cy); sc.frame_set(1)
    return np.load(p)['V'],n
def tablecloth(mt,parent):
    V,n=drape(); o=mesh('cloth',V,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)],mt,parent=parent); uv=o.data.uv_layers.new(name='UV'); g=np.linspace(0,1,n); I=np.empty(len(o.data.loops),'i4'); o.data.loops.foreach_get('vertex_index',I); uv.data.foreach_set('uv',np.stack([g[I%n],g[I//n]],1).ravel().astype('f4')); sd=o.modifiers.new('s','SUBSURF'); sd.levels=sd.render_levels=1; so=o.modifiers.new('t','SOLIDIFY'); so.thickness=.0015; return o
# ------------------------------------------------------------------ rose
def rose_head(mt,size=.045,parent=None,loc=(0,0,0),rot=(0,0,0)):
    """spiral rose surface (P. Nylander's parametric form), dense mesh, rim attribute for shading"""
    nx,nt_=26,1500; x=np.linspace(0,1,nx)[:,None]; t=np.linspace(3.1*math.pi,15*math.pi,nt_)[None]; phi=math.pi/2*np.exp(-t/(8*math.pi)); X=1-.5*(1.25*(1-np.mod(3.6*t,2*math.pi)/math.pi)**2-.25)**2; y=1.95653*x**2*(1.27689*x-1)**2*np.sin(phi); r=X*(x*np.sin(phi)+y*np.cos(phi)); z=X*(x*np.cos(phi)-y*np.sin(phi)); P=np.stack([r*np.sin(t),r*np.cos(t),z],-1).reshape(-1,3)*size; rim=np.repeat(x,nt_,1).reshape(-1)
    r_=r.reshape(-1); ok=lambda a:True; F=[(j*nt_+i,j*nt_+i+1,(j+1)*nt_+i+1,(j+1)*nt_+i) for j in range(nx-1) for i in range(nt_-1) if abs(X[0,i]-X[0,i+1])<.12]
    o=mesh('rose',P,F,mt,parent=parent,loc=loc); o.rotation_euler=rot; a=o.data.attributes.new('rim','FLOAT','POINT'); a.data.foreach_set('value',rim.astype('f4')); so=o.modifiers.new('t','SOLIDIFY'); so.thickness=size*.018; return o
def petal_mesh(mt,w=.024,seed=0):
    rn=random.Random(seed); n=14; V=[];F=[];rim=[]; cu,cv=rn.uniform(.25,.55),rn.uniform(.15,.5)
    for j in range(n+1):
        v=j/n; hw=w*(math.sin(math.pi*min(1,v*.93+.05))**.62)*(1-.10*(v>.9)*(v-.9)*10)
        for i in range(n+1): u=2*i/n-1; dent=.10*math.exp(-(u/.18)**2)*max(0,(v-.8)/.2); V.append((u*hw,w*2.05*(v-.5-dent*.4),w*(cu*u*u*(.5+v)+cv*(v-.45)**2*2.2+.05*math.sin(5*u+seed)*v))); rim.append(.25+.75*v)
    F=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]; me=bpy.data.meshes.new(f'petal{seed}'); me.from_pydata(V,[],F); me.materials.append(mt); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); a=me.attributes.new('rim','FLOAT','POINT'); a.data.foreach_set('value',rim); return me
def petals(n,place,mt,seed=1,scale=(.8,1.25)):
    rn=random.Random(seed); M=[petal_mesh(mt,seed=k) for k in range(5)]; O=[]
    for i in range(n): x,y,z=place(rn); o=link(bpy.data.objects.new('pt',M[i%5])); o.location=(x,y,z); o.rotation_euler=(rn.uniform(-.2,.2),rn.uniform(-.2,.2),rn.uniform(0,6.28)); s=rn.uniform(*scale); o.scale=(s,s,s); O.append(o)
    return O
# ------------------------------------------------------------------ flame, candle, lantern
def flame_mesh(h=.034,r=.0062,n=20,m=18):
    V=[];F=[];H=[]
    for j in range(m+1):
        v=j/m; rr=r*(math.sin(math.pi*v**.62)**.85)*(1-.25*v) if 0<v<1 else .0001
        for i in range(n): a=2*math.pi*i/n; V.append((rr*math.cos(a),rr*math.sin(a),h*v)); H.append(v)
    F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m) for i in range(n)]; me=bpy.data.meshes.new('flame'); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); a=me.attributes.new('h','FLOAT','POINT'); a.data.foreach_set('value',H); return me
def candle(parent,loc,H_=.21):
    """taper in a brass stick. returns dict(flame,lamp,wick tip)"""
    e=link(bpy.data.objects.new('candle',None)); e.parent=parent; e.location=loc; br=bpy.data.materials.get('brass') or brass()
    lathe('stick',[(.0,0),(.046,0),(.048,.003),(.045,.007),(.030,.010),(.012,.016),(.008,.024),(.0075,.045),(.012,.050),(.012,.054),(.0075,.058),(.0075,.074),(.016,.080),(.024,.083),(.024,.085),(.0125,.086),(.0125,.100),(.0112,.100),(.0112,.088),(0,.088)],br,parent=e)
    wx=mat('wax',(.93,.86,.72),0,.42,Subsurface_Weight=.0); nt,N,L,b=nodes(wx); g=N.new('ShaderNodeNewGeometry'); tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sp.inputs[0]); mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.090+H_-.085; mr.inputs['From Max'].default_value=.090+H_; mr.interpolation_type='SMOOTHSTEP'; L.new(sp.outputs[2],mr.inputs[0]); p=N.new('ShaderNodeMath'); p.operation='MULTIPLY'; p.name='glow'; p.inputs[1].default_value=1.6; L.new(mr.outputs[0],p.inputs[0]); b.inputs['Emission Color'].default_value=(1,.34,.09,1); L.new(p.outputs[0],b.inputs['Emission Strength'])
    lathe('taper',[(.0108,.090),(.0104,.15),(.0098,.090+H_*.8),(.0092,.090+H_-.004),(.0084,.090+H_),(.0066,.090+H_-.0015),(.003,.090+H_-.004),(0,.090+H_-.0045)],wx,parent=e); z=.090+H_
    rod('wick',[(0,0,z-.004),(0,0,z+.004),(.0008,0,z+.008),(.0022,0,z+.011)],.0008,mat('wick',(.012,.008,.006),0,.9),parent=e)
    fl=link(bpy.data.objects.new('flame',flame_mesh())); fm=fire(); fl.data.materials.append(fm); fl.parent=e; fl.location=(.001,0,z+.003); l=bpy.data.lights.new('flame','POINT'); l.energy=5; l.color=(1,.50,.17); l.shadow_soft_size=.010; lo=link(bpy.data.objects.new('flamelamp',l)); lo.parent=e; lo.location=(0,0,z+.026); lo.visible_camera=False
    return dict(e=e,flame=fl,lamp=lo,gain=fm.node_tree.nodes['gain'],glow=p,z=z)
def lantern_parts():
    if 'jar' in bpy.data.meshes: return [bpy.data.meshes[n] for n in('jar','tea','jarflame')]
    g=thin_glass('jarglass',(.97,.98,1)); j=lathe('jar',[(0,.004),(.040,.004),(.045,.010),(.046,.085),(.043,.098),(.043,.112),(.0415,.112),(.0415,.098),(.0445,.085),(.0435,.012),(0,.008)],g,n=32); t=mat('tea',(.95,.88,.76),0,.5,emit=(1,.36,.09),e=1.1); q=lathe('tea',[(0,.010),(.022,.010),(.0225,.030),(.021,.032),(0,.031)],t,n=20); f=link(bpy.data.objects.new('jarflame',flame_mesh(.030,.0062,10,9))); f.data.name='jarflame'; f.data.materials.append(bpy.data.materials.get('fire2') or fire('fire2',1.3)); f.data.transform(Matrix.Translation((0,0,.036))); M=[j.data,q.data,f.data]; M[0].name='jar'; M[1].name='tea'
    for o in(j,q,f): bpy.data.objects.remove(o)
    return M
def heart(n,W=27,cx=0,cy=0,jit=0,seed=3):
    """n points at even spacing on a heart, tip towards -Y"""
    t=np.linspace(0,2*math.pi,4001); x=16*np.sin(t)**3; y=13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t); k=W/32; x,y=x*k+cx,(y+2.4)*k+cy; s=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]; u=np.linspace(0,s[-1],n,endpoint=False); r=np.random.RandomState(seed); return [(np.interp(q,s,x)+r.uniform(-jit,jit),np.interp(q,s,y)+r.uniform(-jit,jit)) for q in u]
def lanterns(P,seed=5):
    rn=random.Random(seed); M=lantern_parts(); O=[]
    for x,y in P:
        s=rn.uniform(.9,1.35); a=rn.uniform(0,6.28)
        for i,me in enumerate(M): o=link(bpy.data.objects.new('ln',me)); o.location=(x,y,0); o.scale=(s,s,s*(rn.uniform(.85,1.25) if i==2 else 1)); o.rotation_euler.z=a; O.append(o)
    return O
# ------------------------------------------------------------------ the table and its one chair
def bentwood(parent,loc,yaw=0):
    """café chair, facing +Y at yaw 0"""
    e=link(bpy.data.objects.new('chair',None)); e.parent=parent; e.location=loc; e.rotation_euler.z=yaw; w=mat('beech',(.055,.022,.010),0,.34,coat=.5,cr=.12); Z=.46
    lathe('seat',[(0,Z+.006),(.165,Z+.004),(.196,Z+.010),(.206,Z),(.200,Z-.016),(.178,Z-.018),(0,Z-.010)],w,parent=e); c=lambda r,z,n=24:[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for i in range(n)]
    rod('ring',c(.150,.20),.008,w,True,e)
    for x in(-1,1): rod('fl',[(x*.130,.130,Z-.01),(x*.138,.138,.30),(x*.165,.165,.10),(x*.180,.180,0)],.0135,w,parent=e)
    rod('back',[(-.200,-.215,0),(-.180,-.190,.20),(-.165,-.165,Z),(-.180,-.200,.66),(-.185,-.245,.82),(-.120,-.272,.915),(0,-.280,.935),(.120,-.272,.915),(.185,-.245,.82),(.180,-.200,.66),(.165,-.165,Z),(.180,-.190,.20),(.200,-.215,0)],.0135,w,parent=e)
    rod('back2',[(-.105,-.172,Z),(-.110,-.205,.62),(-.105,-.235,.74),(0,-.258,.815),(.105,-.235,.74),(.110,-.205,.62),(.105,-.172,Z)],.0095,w,parent=e); return e
def fork(mt,parent,loc,rz_):
    e=link(bpy.data.objects.new('fork',None)); e.parent=parent; e.location=loc; e.rotation_euler.z=rz_; rod('fh',[(0,-.095,.003,1.5),(0,-.06,.004,1.2),(0,-.01,.007,.8),(0,.035,.009,.8),(0,.050,.006,1.6)],.0030,mt,parent=e)
    for x in(-.0085,-.0028,.0028,.0085): rod('ft',[(x*.5,.045,.006),(x,.056,.004),(x,.080,.006),(x*.95,.098,.011,.6)],.0014,mt,parent=e)
def knife(mt,parent,loc,rz_):
    e=link(bpy.data.objects.new('knife',None)); e.parent=parent; e.location=loc; e.rotation_euler.z=rz_; rod('kh',[(0,-.10,.004,1.4),(0,-.06,.005,1.25),(0,0,.006,1.0),(0,.012,.006,.8)],.0036,mt,parent=e); V=[(-.0075,.010,.004),(.0075,.010,.004),(-.0085,.090,.004),(.0060,.105,.004),(-.002,.120,.004)]; o=mesh('kb',V,[(0,1,3,2),(2,3,4)],mt,False,e); so=o.modifiers.new('t','SOLIDIFY'); so.thickness=.0016
def table(loc=(0,-3.35,0),cloche=True):
    e=link(bpy.data.objects.new('table',None)); e.location=loc; T=.748; sv=silver(); ch=mat('china',(.90,.88,.84),0,.12,coat=.6)
    tablecloth(linen(),e); lathe('foot',[(0,.03),(.20,.028),(.215,.014),(.215,0),(0,0)],mat('iron',(.02,.018,.017),.6,.45),parent=e); lathe('post',[(.028,.02),(.024,.2),(.024,.72)],bpy.data.materials['iron'],parent=e)
    s=link(bpy.data.objects.new('setting',None)); s.parent=e; s.location=(0,-.17,T)
    lathe('plate',[(0,.006),(.080,.006),(.094,.010),(.132,.017),(.134,.019),(.130,.021),(.093,.014),(.080,.0105),(0,.0105)],ch,n=96,parent=s); lathe('rim',[(.1315,.0205),(.1345,.0195),(.1335,.0180)],bpy.data.materials.get('brass') or brass(),n=96,parent=s)
    if cloche: lathe('cloche',[(.112,.018),(.114,.021),(.110,.024)]+[(.108*math.cos(a),.024+.098*math.sin(a)) for a in np.linspace(0,1.50,22)]+[(.006,.123),(.005,.129),(.010,.133),(.0125,.140),(.010,.147),(.004,.150),(0,.1505)],sv,n=96,parent=s)
    fork(sv,s,(-.172,0,.001),0); knife(sv,s,(.172,0,.001),0); cd=candle(e,(.0,.115,T)); return e,cd,T
def bud(parent,loc,lean=(0,0),size=.046,stem=.26):
    """one rose in a slim glass"""
    e=link(bpy.data.objects.new('bud',None)); e.parent=parent; e.location=loc; g=thin_glass('vase',(.96,.98,.98)); lathe('vase',[(0,.003),(.026,.003),(.028,.007),(.024,.05),(.014,.10),(.012,.13),(.0145,.142),(.0135,.142),(.011,.13),(.0125,.10),(.022,.05),(.0255,.010),(0,.008)],g,n=48,parent=e); st=mat('stem',(.035,.095,.022),0,.5)
    lx,ly=lean; tip=(lx,ly,stem); rod('stem',[(-.008,.004,.012),(-.004,.002,.10),(lx*.35,ly*.35,.18),(lx*.8,ly*.8,stem-.03),tip],.0026,st,parent=e); rose_head(velvet(),size*1.12,e,(lx,ly,stem-.002),(ly*-2.2,lx*2.2,.4))
    calyx(st,e,(lx,ly,stem-.004),(ly*-2.2,lx*2.2,0),size)
    for k in range(5): a=k*1.257; o=mesh('sepal',[(-.006,0,0),(.006,0,0),(.0045,.020,-.003),(-.0045,.020,-.003),(0,.040,-.012)],[(0,1,2,3),(3,2,4)],st,True,e,(lx,ly,stem+.004)); o.rotation_euler=(.35,0,a)
    for z,a,s_ in((.17,.4,1),(.205,2.9,.8)): leaf(st,e,(lx*.4,ly*.4,z),a,s_)
    return e
def calyx(mt,parent,loc,rot,size): o=lathe('calyx',[(.0026,-.014),(.006,-.009),(.010,-.001),(.0125,.007),(.013,.013),(.0,.012)],mt,n=24,parent=parent,loc=loc); o.rotation_euler=rot; o.scale=(size/.046,)*3; return o
def leaf(mt,parent,loc,a,s=1):
    n=8; V=[];F=[]
    for j in range(n+1): v=j/n; w=.016*math.sin(math.pi*v**.8)**.8*s; V+=[(-w,.052*v*s,.006*math.sin(v*3)-.10*w),(0,.052*v*s,.006*math.sin(v*3)-.004),(w,.052*v*s,.006*math.sin(v*3)-.10*w)]
    F=[(3*j+i,3*j+i+1,3*j+i+4,3*j+i+3) for j in range(n) for i in(0,1)]; o=mesh('leaf',V,F,mt,parent=parent,loc=loc); o.rotation_euler=(.5,0,a); return o
def tent(parent,loc,rot,words='Reserved',w=.150,h=.088):
    """folded place card"""
    e=link(bpy.data.objects.new('tent',None)); e.parent=parent; e.location=loc; e.rotation_euler=rot; p=mat('card',(.90,.86,.78),0,.75); a=.30
    for q in(1,-1): o=mesh('cd',[(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)],[(0,1,2,3)],p,False,e,(0,-q*h*math.sin(a),0)); o.rotation_euler.x=-q*a; so=o.modifiers.new('t','SOLIDIFY'); so.thickness=.0006
    t=text(words,.036,'NS-Bold',mat('cardink',(.02,.006,.008),0,.6)); t.parent=e; t.rotation_euler=(math.pi/2-a,0,0); t.location=(0,-h*math.sin(a)*.5-.0012,h*.5*math.cos(a)); return e
