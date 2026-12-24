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
def footmat(c):
    """rubber mat on the perforated footplate, so no sky shows through where the pilot's shoes would be"""
    me=bpy.data.meshes.new('footmat'); me.from_pydata([(x,y,z) for y,z in((-.43,.068),(-.70,.086),(-.94,.292)) for x in(-.185,.185)],[],[(0,1,3,2),(2,3,5,4)]); o=link(bpy.data.objects.new('footmat',me)); o.parent=c.root
    m=bpy.data.materials.new('footmat'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.012,.012,.013,1); b.inputs['Roughness'].default_value=.8; me.materials.append(m)
@shot('s08',48)
def s08(sc,N):
    c=Craft(smear=True); footmat(c); c.spin(1,N); _,d=sky('belfast_sunset_puresky',66,1.0,9,(1,.46,.17),el=6,amb=.9,cap=8)
    base=dunes(3.2,60,90,4,.35)
    def h(X,Y):
        crest=4.3*np.exp(-((Y-17-2*np.sin(X/13))/np.where(Y>17+2*np.sin(X/13),9,4.6))**2); side=np.exp(-(X/60)**2); return base(X,Y)*.35+crest*(.55+.45*side)-.6
    sm=sand_mat(1.0); haze(sm,(.62,.30,.19),700,.85); terrain(h,sm,(-34,34,-6,62),(760,760)); rk=rock_mat(); haze(rk,(.60,.30,.22),1500,.92); mountains(1100,150,3,(100,260),rk)
    z0=H(h,0,17)
    P=lambda f:V(cat([(-3,(2.6,23,z0-.7)),(5,(1.9,18.6,z0+.7)),(16,(1.2,14.6,z0+1.5)),(28,(.2,10.0,z0+.9)),(38,(-1.0,4.6,z0-.5)),(49,(-2.8,-4.2,z0-1.5))],f))
    def fn(f): p=P(f); v=P(f+.5)-P(f-.5); c.root.location=p; c.root.rotation_euler=(math.radians(cat([(0,-15),(10,-13),(24,-8),(40,-5),(48,-5)],f)),math.radians(cat([(0,8),(16,-6),(34,-13),(48,-20)],f)),math.radians(cat([(0,6),(20,2),(48,-10)],f)))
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
# ---------------------------------------------------------------- s09 : flat-out over the dry lake, camera clamped to the airframe
S9=[float(v) for v in os.environ.get('S9','-1.93,.20,.80,-1.30,.42').split(',')]
@shot('s09',48)
def s09(sc,N):
    c=Craft(smear=True); c.spin(1,N,101); sky('industrial_sunset_02_puresky',-66,.8,9,(1,.52,.22),el=8,amb=.9,cap=8)
    pm=playa_mat(); haze(pm,(.75,.42,.24),650,.9); h=lambda X,Y:.05*fbm(X/6,Y/6,3,4)+.35*fbm(X/70,Y/70,9,3)-.2
    terrain(h,pm,(-30,30,-60,40),(300,500),drop=.04); rk=rock_mat(); haze(rk,(.72,.42,.28),1300,.9); mountains(800,120,11,(-120,120),rk)
    Y=lambda f:18-f*1.16
    def fn(f): c.root.location=(0,Y(f),1.55+.10*math.sin(f*.17)); c.root.rotation_euler=(math.radians(13+1.2*math.sin(f*.23)),math.radians(2.0*math.sin(f*.19)),math.radians(1.2*math.sin(f*.11)))
    fill(c,(-3.4,1.4,1.6),70,(1,.80,.60),2.0,(-.8,-1.0,.6)); cam=camera(20,7); cam.parent=c.root
    def cf(f): j=lambda a,w:a*math.sin(f*w); cam.location=(S9[0]+j(.004,2.3),S9[1]+j(.003,1.9),S9[2]+j(.005,2.9)); aim(cam,(S9[3],-3,S9[4]),math.radians(j(.25,1.7)))
    animate(1,N,fn,[c.root]); animate(1,N,cf,[cam]); cam.data.dof.focus_distance=2.2
    r=rnd(8); parts=[]
    for i in range(170):
        b=r.uniform(-26,46); y=Y(b)+r.uniform(-1.6,2.0); parts.append(dict(b=b,life=r.uniform(26,50),p=(r.uniform(-1.8,2.2),y,r.uniform(.0,.25)),v=(r.uniform(-2.4,2.4),r.uniform(-9,-2),r.uniform(.3,1.3)),s0=r.uniform(.7,1.6),s1=r.uniform(3,6),a=r.uniform(.45,.9),rot=r.uniform(0,6),w=r.uniform(-.5,.5)))
    dust(cam,N,parts,dust_mat(warm=(1.3,.68,.34),cool=(.45,.24,.16),sun=(.3,0,.8)))
# ---------------------------------------------------------------- s10 : only the shadow
@shot('s10',48)
def s10(sc,N):
    """the aircraft stays out of frame: its shadow runs over the ripples and across a crest"""
    c=Craft(smear=True); c.spin(1,N,89); el=50; AZ=14; sky('qwantani_sunset_puresky',AZ,.7,12,(1,.60,.31),el=el,amb=.85,cap=6,angle=.22)
    base=dunes(2.6,30,28,21,.05); h=lambda X,Y:base(X,Y); sm=sand_mat(1.25,(.52,.32,.18),(.42,.245,.13)); terrain(h,sm,(-34,34,-52,26),(1000,1150),200,200)
    Y=lambda f:4-f*.62; sway=lambda f:1.0*math.sin(f*.055+.3); HT=10.0; L=HT/math.tan(math.radians(el)); SX,SY=-L*math.cos(math.radians(AZ)),-L*math.sin(math.radians(AZ))
    def fn(f): y=Y(f); x=sway(f); c.root.location=(x-SX,y-SY,HT+.3); c.root.rotation_euler=(math.radians(8),math.radians(-9*math.cos(f*.055+.3)),math.radians(9*math.cos(f*.055+.3)))
    animate(1,N,fn,[c.root]); cam=camera(50)   # everything below is framed on the shadow point (sway, Y)
    def cf(f): u=prog(f,1,N); a=math.radians(lerp(-62,-50,u)); dx=lerp(-1.6,-1.0,u); dy=lerp(-.7,.1,u); cam.location=(sway(f)*.8+dx*math.cos(a)-dy*math.sin(a),Y(f)+dx*math.sin(a)+dy*math.cos(a),lerp(15.0,16.5,u)); cam.rotation_mode='XYZ'; cam.rotation_euler=(0,0,a)
    animate(1,N,cf,[cam])
# ---------------------------------------------------------------- s11 : scale
@shot('s11',48)
def s11(sc,N):
    c=Craft(smear=True,lite=False); c.spin(1,N,97); sky('belfast_sunset_puresky',-86,1.0,9,(1,.46,.17),el=6,amb=.9,cap=8)
    base=dunes(1.6,40,75,31,.3); h=lambda X,Y:base(X,Y)*np.clip(1.3-np.abs(X)*0/60,.4,1.3); sm=sand_mat(1.0,(.48,.25,.13),(.33,.155,.078)); haze(sm,(.80,.40,.22),420,.93); terrain(h,sm,(-26,26,-62,18),(600,900)); rk=rock_mat(); haze(rk,(.74,.38,.24),620,.92)
    r=rnd(3)
    for i,(x,y,R,z) in enumerate([(-120,-260,30,52),(150,-330,44,70),(-250,-520,60,80),(300,-640,80,96),(-150,-820,60,64),(-420,-900,110,90)]): butte(x,y,R,z,rk,i)
    mountains(1300,120,5,(-70,70),rk)
    # far and small: a light machine between very large rocks, going away from us into the sun
    Y=lambda f:-26-f*1.15; X=lambda f:cat([(0,-5.5),(16,-2.0),(34,3.2),(49,5.0)],f)
    def fn(f): c.root.location=(X(f),Y(f),cat([(0,3.4),(20,6.4),(49,14.5)],f)); c.root.rotation_euler=(math.radians(11),math.radians(cat([(0,-16),(16,-15),(34,-6),(49,10)],f)),math.radians(cat([(0,9),(24,8),(49,-2)],f)))
    animate(1,N,fn,[c.root]); cam=camera(58,8)
    def cf(f): u=prog(f,1,N); cam.location=(lerp(1.5,.8,u),lerp(12,-28,u),lerp(3.4,5.4,u)); aim(cam,(lerp(-1.2,3.0,u),-90,lerp(10.4,14.6,u)),math.radians(lerp(.8,-.8,u)))
    animate(1,N,cf,[cam])
    for f in range(0,N+2): cam.data.dof.focus_distance=lerp(12,-28,prog(f,1,N))-Y(f); cam.data.dof.keyframe_insert('focus_distance',frame=f)
    parts=[]
    for i in range(80):
        b=r.uniform(-34,46); y=Y(b)-r.uniform(-1.5,2.5); x=X(b)+r.uniform(-2.0,2.0); parts.append(dict(b=b,life=r.uniform(36,64),p=(x,y,H(h,x,y)+.2),v=(r.uniform(-2.4,2.4),r.uniform(-4,-1),r.uniform(.2,.9)),s0=1.8,s1=r.uniform(5,9),a=r.uniform(.16,.36),rot=r.uniform(0,6),w=.16))
    dust(cam,N,parts,dust_mat(warm=(1.35,.78,.46),cool=(.72,.40,.26),sun=(0,0,1)))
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
# ---------------------------------------------------------------- s12 : through the gap, from the seat
@shot('s12',60)
def s12(sc,N):
    c=Craft(smear=True); c.spin(1,N,97); sky('belfast_sunset_puresky',-80,1.0,9,(1,.46,.17),el=6,amb=1.0,cap=8)
    base=dunes(1.8,40,75,37,.3); h=lambda X,Y:base(X,Y); sm=sand_mat(1.0,(.48,.25,.13),(.33,.155,.078)); haze(sm,(.80,.40,.22),420,.93); terrain(h,sm,(-34,34,-110,18),(560,1100)); rk=rock_mat(); haze(rk,(.74,.38,.24),620,.92)
    for i,(x,y,R,z) in enumerate([(-50,-105,17,46),(47,-150,19,54),(-66,-235,24,62),(92,-300,34,76),(-40,-430,30,70),(150,-520,60,90),(-230,-560,70,96),(330,-860,110,110)]): butte(x,y,R,z,rk,i+11)
    mountains(1300,120,9,(-80,80),rk)
    Y=lambda f:2-f*1.25; X=lambda f:cat([(0,-3.0),(22,1.2),(44,2.6),(61,-1.0)],f); bank=lambda f:cat([(0,-13),(16,-9),(32,3),(48,12),(61,9)],f)
    def fn(f): c.root.location=(X(f),Y(f),cat([(0,6.5),(30,8.0),(61,10.5)],f)); c.root.rotation_euler=(math.radians(9+.5*math.sin(f*.5)),math.radians(bank(f)),math.radians(cat([(0,5),(26,2),(61,-7)],f)))
    animate(1,N,fn,[c.root]); cam=camera(21,6); cam.parent=c.root; fill(c,(0,1.6,2.6),26,(1,.80,.62),1.6,(0,-.8,.7))
    def cf(f): cam.location=EYE+V((.003*math.sin(f*2.3),0,.004*math.sin(f*2.9))); aim(cam,(0,-3,1.06))
    animate(1,N,cf,[cam]); cam.data.dof.focus_distance=6
# ---------------------------------------------------------------- s13 : parked on the pad, rotors still, the seat is free
@shot('s13',72)
def s13(sc,N):
    c=Craft(); sky('qwantani_dusk_2_puresky',64,.55,2.3,(1,.56,.30),el=6,amb=1.05,cap=5,tint=(.80,.96,1.10))
    base=dunes(4.5,70,80,51,.25)
    def h(X,Y): r=np.sqrt(X**2+(Y+1)**2); k=np.clip((r-6.5)/16,0,1); k=k*k*(3-2*k); return base(X,Y)*k+.035*fbm(X/2.2,Y/2.2,7,4)*(1-k)-.02
    sm=sand_mat(.8,(.40,.27,.18),(.28,.185,.12)); haze(sm,(.25,.20,.23),420,.9); terrain(h,sm,(-22,22,-20,30),(760,860)); rk=rock_mat(); haze(rk,(.30,.21,.26),430,.95); mountains(900,92,14,(90,270),rk); rk2=rock_mat(); haze(rk2,(.40,.27,.31),420,.97); mountains(1900,300,23,(90,270),rk2)
    p=pad(16)
    for o in [p['ring'],p['num']]+p['ticks']: o.location.z+=.035
    # the ring washes the sand: real area light under a soft disc
    for i in range(16):
        a=2*math.pi*i/16; area(f'w{i}',(2.75*math.cos(a),2.75*math.sin(a),.16),(2.75*math.cos(a)*2,2.75*math.sin(a)*2,0),.9,5,(1,.30,.06),sy=.05); area(f'v{i}',(2.75*math.cos(a),2.75*math.sin(a),.05),(1.5*math.cos(a),1.5*math.sin(a),1.4),.9,9,(1,.34,.08),sy=.10)
    for i,o in enumerate(c.props): o.rotation_euler.z=math.radians(i*37+12)
    fill(c,(-2.6,-4.5,2.6),150,(1,.80,.62),2.0); area('seat',(0,-1.0,2.6),(0,.45,.8),.5,46,(1,.90,.78)); cam=camera(34,4); u_=lambda f:smoother(prog(f,-8,50))
    def cf(f): u=u_(f); cam.location=(lerp(-1.25,-.8,u),lerp(-3.3,-9.8,u)-.25*prog(f,40,N),lerp(1.55,3.0,u)); aim(cam,V((0,.35,.92)).lerp(V((0,-1.6,.98)),u))
    animate(1,N,cf,[cam])
    for f in range(0,N+2): cam.data.dof.focus_distance=lerp(3.7,9.0,u_(f)); cam.data.dof.keyframe_insert('focus_distance',frame=f)
