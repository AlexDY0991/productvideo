_SUNC={}
def sun_u(name):
    """azimuth (deg, world) the unrotated HDRI puts the sun at"""
    if name not in _SUNC:
        import cv2; im=cv2.imread(f'{HDR}/{name}.hdr',cv2.IMREAD_UNCHANGED); im=cv2.resize(im,(1024,512),interpolation=cv2.INTER_AREA).max(-1); j,i=np.unravel_index(im.argmax(),im.shape); ph=2*math.pi*((i+.5)/1024-.5); _SUNC[name]=(-math.degrees(ph),90-180*(j+.5)/512)
    return _SUNC[name]
def sky(name,az,strength=1.0,sun=4.0,col=(1,.52,.22),el=None,cap=6.0,amb=1.0,tint=(1,1,1),angle=.9):
    """HDRI for camera rays, sun-clamped HDRI for lighting, crisp sun lamp at the same azimuth. az: 0=+X, 90=+Y"""
    a0,e0=sun_u(name); sc=bpy.context.scene; nt=sc.world.node_tree; N=nt.nodes; L=nt.links; bg=N['Background']; e=N.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{HDR}/{name}.hdr'); m=N.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2]=math.radians(a0-az); t=N.new('ShaderNodeTexCoord'); L.new(t.outputs['Generated'],m.inputs[0]); L.new(m.outputs[0],e.inputs[0])
    tn=N.new('ShaderNodeMix'); tn.data_type='RGBA'; tn.blend_type='MULTIPLY'; tn.inputs[0].default_value=1; tn.inputs[7].default_value=(*[c*strength for c in tint],1); L.new(e.outputs[0],tn.inputs[6])
    dk=N.new('ShaderNodeMix'); dk.data_type='RGBA'; dk.blend_type='DARKEN'; dk.inputs[0].default_value=1; dk.inputs[7].default_value=(cap,cap,cap,1); L.new(tn.outputs[2],dk.inputs[6])
    am=N.new('ShaderNodeMix'); am.data_type='RGBA'; am.blend_type='MULTIPLY'; am.inputs[0].default_value=1; am.inputs[7].default_value=(amb,amb,amb,1); L.new(dk.outputs[2],am.inputs[6])
    lp=N.new('ShaderNodeLightPath'); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); L.new(am.outputs[2],mx.inputs[6]); L.new(tn.outputs[2],mx.inputs[7]); L.new(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=1
    sc.world.cycles.sampling_method='MANUAL'; sc.world.cycles.sample_map_resolution=512
    el=e0 if el is None else el; l=bpy.data.lights.new('sun','SUN'); l.energy=sun; l.color=col; l.angle=math.radians(angle); o=link(bpy.data.objects.new('sun',l)); d=V((math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el)))); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); return o,d
def dunes(A=5,wl=46,ang=20,seed=1,rough=.5):
    """transverse dunes: long windward ramp, short slip face, warped crest lines"""
    ca,sa=math.cos(math.radians(ang)),math.sin(math.radians(ang))
    def h(X,Y):
        x=X*ca+Y*sa; y=-X*sa+Y*ca; w=fbm(x/60+5,y/90+3,seed,4)*2.2+fbm(x/210+1,y/260+8,seed+3,3)*3.0; p=(x/wl+w); f=p-np.floor(p); k=.74; r=np.where(f<k,np.sin(np.clip(f/k,0,1)*math.pi/2)**1.6,np.clip(1-(f-k)/(1-k),0,1)**1.12)
        amp=.45+1.1*fbm(x/130+9,y/110+2,seed+7,3); return A*r*amp+rough*fbm(x/9,y/9,seed+11,4)-A*.4
    return h
def terrain(h,mt,near=(-40,40,-40,40),nn=(900,900),far=1500,nf=700,drop=.30):
    a=grid('near',*near,*nn,h,mt)
    def hf(X,Y):
        # non-uniform far grid: pack samples toward the centre
        return h(X,Y)-np.where((X>near[0]+1)&(X<near[1]-1)&(Y>near[2]+1)&(Y<near[3]-1),drop,0)
    t=np.linspace(-1,1,nf); g=np.sign(t)*np.abs(t)**2.4*far; cx,cy=(near[0]+near[1])/2,(near[2]+near[3])/2; X,Y=np.meshgrid(g+cx,g+cy); Z=hf(X,Y); co=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(nf*nf).reshape(nf,nf); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); me=bpy.data.meshes.new('far'); me.from_pydata(co.tolist(),[],q.tolist()); me.materials.append(mt); me.polygons.foreach_set('use_smooth',np.ones(len(q),bool)); link(bpy.data.objects.new('far',me)); return a
def H(h,x,y): return float(h(np.array([[x]],'f8'),np.array([[y]],'f8'))[0,0])
def dust(cam,N,parts,mt):
    """parts: dict(b=birth,life,p=pos,v=vel,s0,s1,a=alpha,rot). soft sun-lit cards that always face the camera"""
    os_=cards(len(parts),mt); sc=bpy.context.scene
    for f in range(0,N+2):
        sc.frame_set(f); q=cam.matrix_world.to_quaternion()
        for o,p in zip(os_,parts):
            u=(f-p['b'])/p['life']; vis=0<=u<=1; u_=clamp(u); t=(f-p['b'])/24; drag=(1-math.exp(-1.6*max(t,0)))/1.6
            o.location=V(p['p'])+V(p['v'])*drag; s=lerp(p['s0'],p['s1'],outq(u_,2)) if vis else .001; o.scale=(s,s,s); o.rotation_quaternion=q@Quaternion((0,0,1),p['rot']+p.get('w',.1)*t); al=p['a']*min(1,.25+u_/.06)*(1-u_)**1.3 if vis else 0; o.color=(1,1,1,al)
            for k in('location','scale','rotation_quaternion','color'): o.keyframe_insert(k,frame=f)
    linear(*os_); return os_
def rnd(seed): return random.Random(seed)
def note(): pass
# ---------------------------------------------------------------- s08 : over the crest, into the lens
@shot('s08',48)
def s08(sc,N):
    c=Craft(smear=True); c.spin(1,N); _,d=sky('belfast_sunset_puresky',66,1.0,9,(1,.46,.17),el=6,amb=.9,cap=8)
    base=dunes(3.2,60,90,4,.35)
    def h(X,Y):
        crest=4.3*np.exp(-((Y-17-2*np.sin(X/13))/np.where(Y>17+2*np.sin(X/13),9,4.6))**2); side=np.exp(-(X/60)**2); return base(X,Y)*.35+crest*(.55+.45*side)-.6
    sm=sand_mat(1.0); haze(sm,(.62,.30,.19),700,.85); terrain(h,sm,(-34,34,-6,62),(760,760)); rk=rock_mat(); haze(rk,(.60,.30,.22),1500,.92); mountains(1100,150,3,(100,260),rk)
    z0=H(h,0,17)
    P=lambda f:V(cat([(-3,(2.6,23,z0-.7)),(5,(1.9,18.6,z0+.7)),(16,(1.2,14.6,z0+1.5)),(28,(.2,10.0,z0+.9)),(38,(-1.0,4.6,z0-.5)),(49,(-2.8,-4.2,z0-1.5))],f))
    def fn(f): p=P(f); v=P(f+.5)-P(f-.5); c.root.location=p; c.root.rotation_euler=(math.radians(cat([(0,-14),(10,-2),(24,9),(40,15),(48,10)],f)),math.radians(cat([(0,8),(16,-6),(34,-13),(48,-20)],f)),math.radians(cat([(0,6),(20,2),(48,-10)],f)))
    animate(1,N,fn,[c.root]); g=H(h,.8,-1)
    fill(c,(-2.0,-4.5,.2),240,(1,.74,.52),2.2); cam=camera(50,4); cz=g+1.0
    def cf(f): cam.location=(.9+.012*math.sin(f*1.1),-1+f*.018,cz+.01*math.sin(f*1.7)); aim(cam,P(f).lerp(V((0,17,z0)),lerp(.5,.0,smooth(prog(f,0,40))))+V((0,0,.55)),math.radians(-2))
    animate(1,N,cf,[cam])
    for f in range(0,N+2): cam.data.dof.focus_distance=max(1.5,(P(f)-V((.9,-1,cz))).length-1); cam.data.dof.keyframe_insert('focus_distance',frame=f)
    r=rnd(5); parts=[]
    for i in range(84):
        x=r.gauss(1.4,4.6); b=r.uniform(-22,10); yy=17.6+2*math.sin(x/13)+r.uniform(-.8,2.6); parts.append(dict(b=b,life=r.uniform(44,72),p=(x,yy,H(h,x,yy)+r.uniform(-.5,.3)),v=((x-1.4)*.42+r.uniform(-.8,.8),r.uniform(-.5,1.2),r.uniform(.2,1.5)),s0=r.uniform(2.0,3.4),s1=r.uniform(5.5,10),a=r.uniform(.20,.46),rot=r.uniform(0,6),w=r.uniform(-.22,.22)))
    for i in range(26):
        b=r.uniform(14,42); p=P(b); x=p.x+r.uniform(-2.5,2.5); y=p.y+r.uniform(0,3); parts.append(dict(b=b,life=r.uniform(20,36),p=(x,y,H(h,x,y)+.2),v=(r.uniform(-4,4),r.uniform(-1,3),r.uniform(.4,1.6)),s0=1.6,s1=r.uniform(4,8),a=r.uniform(.12,.28),rot=r.uniform(0,6),w=.2))
    dust(cam,N,parts,dust_mat(warm=(1.22,.74,.47),cool=(.80,.46,.31),sun=(.3,0,.8)))
# ---------------------------------------------------------------- s09 : flat-out over the dry lake
@shot('s09',48)
def s09(sc,N):
    c=Craft(smear=True); c.spin(1,N,101); sky('industrial_sunset_02_puresky',34,.8,9,(1,.52,.22),el=8,amb=.9,cap=8)
    pm=playa_mat(); haze(pm,(.75,.42,.24),650,.9); h=lambda X,Y:.05*fbm(X/6,Y/6,3,4)+.35*fbm(X/70,Y/70,9,3)-.2
    terrain(h,pm,(-30,30,-60,40),(300,500),drop=.04); rk=rock_mat(); haze(rk,(.72,.42,.28),1300,.9); mountains(800,120,11,(60,300),rk)
    Y=lambda f:18-f*1.16
    def fn(f): c.root.location=(0,Y(f),1.55+.10*math.sin(f*.17)); c.root.rotation_euler=(math.radians(13+1.2*math.sin(f*.23)),math.radians(2.0*math.sin(f*.19)),math.radians(1.2*math.sin(f*.11)))
    fill(c,(-4.2,-1.6,1.2),190,(1,.80,.60),2.4); cam=camera(44,4)
    def cf(f): u=prog(f,1,N); cam.location=(-6.6+.02*math.sin(f*1.9),Y(f)+lerp(-3.2,1.0,u),1.75+.012*math.sin(f*2.3)); aim(cam,(0,Y(f)+lerp(-.35,.35,u),1.62),math.radians(lerp(-2,1,u)))
    animate(1,N,fn,[c.root]); animate(1,N,cf,[cam])
    for f in range(0,N+2): cam.data.dof.focus_distance=5.9; cam.data.dof.keyframe_insert('focus_distance',frame=f)
    r=rnd(8); parts=[]
    for i in range(170):
        b=r.uniform(-26,46); y=Y(b)+r.uniform(-1.6,2.0); parts.append(dict(b=b,life=r.uniform(26,50),p=(r.uniform(-1.8,2.2),y,r.uniform(.0,.25)),v=(r.uniform(-2.4,2.4),r.uniform(-9,-2),r.uniform(.3,1.3)),s0=r.uniform(.7,1.6),s1=r.uniform(3,6),a=r.uniform(.45,.9),rot=r.uniform(0,6),w=r.uniform(-.5,.5)))
    dust(cam,N,parts,dust_mat(warm=(1.3,.68,.34),cool=(.45,.24,.16),sun=(.3,0,.8)))
# ---------------------------------------------------------------- s10 : straight down, long shadow
@shot('s10',48)
def s10(sc,N):
    c=Craft(smear=True); c.spin(1,N,89); sky('qwantani_sunset_puresky',28,.7,11,(1,.56,.27),el=28,amb=1.25,cap=6)
    base=dunes(4.6,30,28,21,.2); h=lambda X,Y:base(X,Y); sm=sand_mat(1.25,(.52,.32,.18),(.42,.245,.13)); a=terrain(h,sm,(-34,34,-52,26),(1000,1150),200,200)
    Y=lambda f:6-f*.62; sway=lambda f:1.6*math.sin(f*.055+.3)
    def fn(f): y=Y(f); x=sway(f); c.root.location=(x,y,max(H(h,x,y),H(h,x,y-2),H(h,x,y+2))*.3+4.3); c.root.rotation_euler=(math.radians(8),math.radians(-9*math.cos(f*.055+.3)),math.radians(9*math.cos(f*.055+.3)))
    animate(1,N,fn,[c.root]); cam=camera(50)
    def cf(f): cam.location=(sway(f)*.4-3.4,Y(f)-1.6,lerp(30,36,prog(f,1,N))); cam.rotation_mode='XYZ'; cam.rotation_euler=(0,0,math.radians(lerp(62,48,prog(f,1,N))))
    animate(1,N,cf,[cam])
# ---------------------------------------------------------------- s11 : chase into the sun
@shot('s11',48)
def s11(sc,N):
    c=Craft(smear=True,lite=False); c.spin(1,N,97); sky('belfast_sunset_puresky',-86,1.0,9,(1,.46,.17),el=6,amb=.9,cap=8)
    base=dunes(1.6,40,75,31,.3); h=lambda X,Y:base(X,Y)*np.clip(1.3-np.abs(X)*0/60,.4,1.3); sm=sand_mat(1.0,(.48,.25,.13),(.33,.155,.078)); haze(sm,(.80,.40,.22),420,.93); terrain(h,sm,(-26,26,-62,18),(600,900)); rk=rock_mat(); haze(rk,(.74,.38,.24),620,.92)
    r=rnd(3)
    for i,(x,y,R,z) in enumerate([(-120,-260,30,52),(150,-330,44,70),(-250,-520,60,80),(300,-640,80,96),(-150,-820,60,64),(-420,-900,110,90)]): butte(x,y,R,z,rk,i)
    mountains(1300,120,5,(-70,70),rk)
    Y=lambda f:2-f*.95; X=lambda f:cat([(0,1.4),(16,.4),(34,-1.0),(49,-.3)],f)
    def fn(f): c.root.location=(X(f),Y(f),cat([(0,2.6),(20,3.3),(49,4.6)],f)); c.root.rotation_euler=(math.radians(10),math.radians(cat([(0,10),(14,14),(32,-4),(49,-12)],f)),math.radians(cat([(0,-3),(20,-5),(49,3)],f)))
    animate(1,N,fn,[c.root]); fill(c,(1.5,4.5,2.4),150,(1,.78,.60),2.2,(0,.6,.8)); cam=camera(38,4)
    def cf(f): u=prog(f,1,N); cam.location=(X(f-5)*.7+lerp(1.3,-.6,u),Y(f)+lerp(6.0,7.4,u),lerp(4.6,6.6,u)+.012*math.sin(f*1.9)); aim(cam,(X(f)*.6,Y(f)-9,cat([(0,3.0),(49,4.6)],f)),math.radians(lerp(3,-3,u)))
    animate(1,N,cf,[cam])
    for f in range(0,N+2): cam.data.dof.focus_distance=6.8; cam.data.dof.keyframe_insert('focus_distance',frame=f)
    parts=[]
    for i in range(70):
        b=r.uniform(-20,46); y=Y(b)-r.uniform(-1.5,2.5); x=X(b)+r.uniform(-2.5,2.5); parts.append(dict(b=b,life=r.uniform(20,40),p=(x,y,H(h,x,y)+.3),v=(r.uniform(-3,3),r.uniform(-7,-3),r.uniform(.3,1.4)),s0=.8,s1=r.uniform(3,6),a=r.uniform(.35,.75),rot=r.uniform(0,6),w=.3))
    dust(cam,N,parts,dust_mat(warm=(1.5,.72,.32),cool=(.50,.24,.15),sun=(0,0,1)))
def butte(x,y,R,z,mt,seed):
    """mesa: vertical fluted cliff above a talus skirt"""
    n,rows=420,46; A=np.linspace(0,2*math.pi,n,endpoint=False); ca,sa=np.cos(A),np.sin(A); out=1+.35*(fbm(ca*1.3+5,sa*1.3+5+seed,seed,4)-.5)*2; fl=fbm(ca*9+7,sa*9+seed*3,seed+20,5,ridged=True); L=[]
    for j in range(rows):
        t=j/(rows-1)
        if t<.42: u=t/.42; r=2.1-1.02*u**.7; zz=z*.40*u; k=.05
        elif t<.9: u=(t-.42)/.48; led=.05*math.floor(u*5)/5; r=1.08-.08*u-led; zz=z*(.40+.60*u); k=.13
        else: u=(t-.9)/.1; r=.95*(1-u); zz=z*(1+.012*math.sin(u*3)); k=.05
        rr=R*r*(out-(fl-.4)*k*2); L.append(np.stack([x+rr*ca,y+rr*sa,np.full(n,zz-2.)+fbm(ca*4+3,sa*4+t*6,seed+4,4)*z*.03],-1))
    co=np.concatenate(L); F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(rows-1) for i in range(n)]; me=bpy.data.meshes.new('butte'); me.from_pydata(co.tolist(),[],F); me.materials.append(mt); return link(bpy.data.objects.new('butte',me))
# ---------------------------------------------------------------- s12 : the pilot, held
@shot('s12',60)
def s12(sc,N):
    c=Craft(smear=True); c.spin(1,N,97); sky('industrial_sunset_02_puresky',40,.8,9,(1,.52,.22),el=9,amb=1.0,cap=8)
    sm=sand_mat(.8); haze(sm,(.78,.44,.26),380,.93); base=dunes(4,60,60,41,.3); h=lambda X,Y:base(X,Y)-6; terrain(h,sm,(-40,60,-110,60),(420,640)); rk=rock_mat(); haze(rk,(.74,.42,.28),620,.9)
    for i,(x,y,R,z) in enumerate([(300,150,46,60),(520,40,70,96),(220,420,60,72),(60,560,90,84),(620,420,110,120),(160,250,20,34)]): butte(x,y-30,R,z,rk,i+3)
    mountains(1200,120,8,(20,250),rk)
    Y=lambda f:12-f*.62
    def fn(f):
        c.root.location=(0,Y(f),1.2+.08*math.sin(f*.13)); c.root.rotation_euler=(math.radians(7+1.0*math.sin(f*.15)),math.radians(3*math.sin(f*.09)),math.radians(1.5*math.sin(f*.07))); u=smooth(prog(f,16,44)); c.helmet.rotation_euler=(c.hrot.x+math.radians(-2),0,math.radians(lerp(3,-30,u)))
    animate(1,N,fn,[c.root,c.helmet]); fill(c,(-3.0,-2.6,2.2),120,(1,.82,.64),1.6,(0,.2,1.0)); cam=camera(52,2.8)
    def cf(f): u=smooth(prog(f,-6,N+6)); a=math.radians(lerp(-22,-64,u)); R=lerp(3.7,3.15,u); cam.location=(R*math.sin(a),Y(f)-R*math.cos(a)+.2,lerp(2.10,1.95,u)+.006*math.sin(f*1.7)); aim(cam,(lerp(.0,.12,u),Y(f)+.10,2.12))
    animate(1,N,cf,[cam])
    for f in range(0,N+2): cam.data.dof.focus_distance=lerp(3.4,3.05,prog(f,0,N)); cam.data.dof.keyframe_insert('focus_distance',frame=f)
# ---------------------------------------------------------------- s13 : home to the pad
@shot('s13',72)
def s13(sc,N):
    c=Craft(smear=True); c.spin(1,N,97); sky('qwantani_dusk_2_puresky',64,.55,2.3,(1,.56,.30),el=6,amb=1.05,cap=5,tint=(.80,.96,1.10))
    base=dunes(4.5,70,80,51,.25)
    def h(X,Y): r=np.sqrt(X**2+(Y+1)**2); k=np.clip((r-6.5)/16,0,1); k=k*k*(3-2*k); return base(X,Y)*k+.035*fbm(X/2.2,Y/2.2,7,4)*(1-k)-.02
    sm=sand_mat(.8,(.40,.27,.18),(.28,.185,.12)); haze(sm,(.25,.20,.23),420,.9); terrain(h,sm,(-22,22,-20,30),(760,860)); rk=rock_mat(); haze(rk,(.30,.21,.26),430,.95); mountains(900,92,14,(90,270),rk); rk2=rock_mat(); haze(rk2,(.40,.27,.31),420,.97); mountains(1900,300,23,(90,270),rk2)
    p=pad(16); p['m'].node_tree.nodes['Emission'].inputs['Strength'].default_value=5   # low enough for the ring to stay brand orange after tone mapping
    for o in [p['ring'],p['num']]+p['ticks']: o.location.z+=.035
    # the ring washes the sand: real area light under a soft disc
    for i in range(16):
        a=2*math.pi*i/16; area(f'w{i}',(2.75*math.cos(a),2.75*math.sin(a),.16),(2.75*math.cos(a)*2,2.75*math.sin(a)*2,0),.9,5,(1,.30,.06),sy=.05); area(f'v{i}',(2.75*math.cos(a),2.75*math.sin(a),.05),(1.5*math.cos(a),1.5*math.sin(a),1.4),.9,9,(1,.34,.08),sy=.10)
    Z=lambda f:cat([(-2,3.6),(12,2.35),(30,1.15),(46,.42),(58,.06),(62,.05),(80,.05)],f)
    def fn(f): k=1-prog(f,40,60); c.root.location=(cat([(0,.5),(24,.12),(50,0),(80,0)],f),cat([(0,2.4),(20,.8),(48,0),(80,0)],f),Z(f)); c.root.rotation_euler=(math.radians(cat([(0,-9),(20,-5),(44,-1),(58,0),(80,0)],f)+.6*k*math.sin(f*.4)),math.radians(1.6*k*math.sin(f*.27)),0)
    animate(1,N,fn,[c.root]); fill(c,(-2.6,-4.5,2.6),150,(1,.80,.62),2.0); cam=camera(34,4)
    def cf(f): u=outq(prog(f,-10,N+8),2); cam.location=(lerp(-2.1,-.8,u),lerp(-8.0,-9.8,u),lerp(2.5,3.0,u)); aim(cam,(0,-1.6,lerp(1.15,.98,u)))
    animate(1,N,cf,[cam])
    for f in range(0,N+2): cam.data.dof.focus_distance=7.4; cam.data.dof.keyframe_insert('focus_distance',frame=f)
    r=rnd(12); parts=[]
    for i in range(80):
        b=r.uniform(-14,50); a=r.uniform(0,6.28); q=r.uniform(1.6,3.2); s=1.15-prog(b,0,60)*.5; parts.append(dict(b=b,life=r.uniform(34,58),p=(q*math.cos(a),q*math.sin(a)+.6,.05),v=(3.4*s*math.cos(a),3.4*s*math.sin(a),r.uniform(.05,.35)),s0=1.5,s1=r.uniform(4,7.5),a=r.uniform(.10,.26),rot=r.uniform(0,6),w=.16))
    dust(cam,N,parts,dust_mat(warm=(.62,.42,.34),cool=(.36,.25,.24),sun=(.2,0,.8)))
