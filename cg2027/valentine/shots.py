"""Valentine's film. From the ground the lanterns are scattered lights; from the air they are a heart.
Nobody is on screen: while the seat is empty the aircraft is parked with still rotors, and every moment in the air is seen from the seat."""
exec(open('/home/user/productvideo/cg2027/ces/shots.py').read().split('# ============================================================ driver')[0]); S={}
exec(open('/home/user/productvideo/cg2027/valentine/props.py').read())
TB=V((0,-3.35,0)); HW=27.0; HC=(0,-3.35)          # table; heart width and centre
LAMPS=heart(86,HW,*HC,jit=.10)
def pools():
    """light of the lanterns on the salt, splatted once: noise-free and free of 86 lamps. 48 m square round the heart"""
    p=f'{SP}/tex/val_pools.hdr'
    if not os.path.exists(p):
        import cv2; n=2048; w=48.; g=(np.arange(n)+.5)/n*w-w/2; X,Y=np.meshgrid(g,g); A=np.zeros((n,n),'f4')
        for x,y in LAMPS: d2=(X-x+HC[0])**2+(Y-y+HC[1])**2; A+=(.055**2)/(d2+.055**2)*np.exp(-d2/2.6)
        cv2.imwrite(p,np.repeat(A[::-1,:,None],3,2).astype('f4'))
    return p
def water():
    """a hand's breadth of rain on a salt flat: mirror at a low angle, salt polygons from above"""
    m=mat('water',(.2,.2,.25),0,.015); nt,N,L,b=nodes(m); b.inputs['IOR'].default_value=1.33; g=N.new('ShaderNodeNewGeometry'); P=g.outputs['Position']
    def tex(t,sc_,det=2,**k):
        n=N.new(t); n.inputs['Scale'].default_value=sc_
        if 'Detail' in n.inputs: n.inputs['Detail'].default_value=det
        for a,v in k.items(): setattr(n,a,v)
        return n
    def mth(op,a,v=None,c=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,q in enumerate((a,v,c)):
            if q is None: continue
            if hasattr(q,'links'): L.new(q,n.inputs[i])
            else: n.inputs[i].default_value=q
        return n.outputs[0]
    def rng(x,a,b_,c=0,d=1,smooth_=True):
        n=N.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP' if smooth_ else 'LINEAR'; L.new(x,n.inputs[0])
        for i,q in zip((1,2,3,4),(a,b_,c,d)): n.inputs[i].default_value=q
        return n.outputs[0]
    wz=tex('ShaderNodeTexNoise',.7,4); L.new(P,wz.inputs['Vector']); wa=N.new('ShaderNodeVectorMath'); wa.operation='MULTIPLY_ADD'; wa.inputs[1].default_value=(.55,.55,0); L.new(wz.outputs[1],wa.inputs[0]); L.new(P,wa.inputs[2])
    v=tex('ShaderNodeTexVoronoi',.62,feature='DISTANCE_TO_EDGE'); L.new(wa.outputs[0],v.inputs['Vector']); ridge=rng(v.outputs[0],.0,.11,1,0); fine=tex('ShaderNodeTexNoise',5,8); L.new(P,fine.inputs['Vector']); big=tex('ShaderNodeTexNoise',.11,5); L.new(P,big.inputs['Vector'])
    k=mth('MULTIPLY',ridge,rng(fine.outputs[0],.36,.68,.10,1)); k=mth('MULTIPLY',k,rng(big.outputs[0],.40,.64,.12,1)); c=N.new('ShaderNodeMix'); c.data_type='RGBA'; c.inputs[6].default_value=(.052,.046,.085,1); c.inputs[7].default_value=(.20,.165,.23,1); L.new(k,c.inputs[0]); dp=N.new('ShaderNodeMix'); dp.data_type='RGBA'; dp.blend_type='MULTIPLY'; dp.inputs[0].default_value=1; L.new(c.outputs[2],dp.inputs[6]); vv=N.new('ShaderNodeCombineColor'); s=rng(big.outputs[0],.3,.7,.62,1.25); [L.new(s,vv.inputs[i]) for i in range(3)]; L.new(vv.outputs[0],dp.inputs[7]); L.new(dp.outputs[2],b.inputs['Base Color'])
    # lantern pools as emission tinted by the salt itself
    im=N.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(pools(),check_existing=True); im.extension='CLIP'; im.image.colorspace_settings.name='Non-Color'; mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/48,1/48,1); mp.inputs['Location'].default_value=(.5-HC[0]/48,.5-HC[1]/48,0); L.new(P,mp.inputs[0]); L.new(mp.outputs[0],im.inputs[0]); e=N.new('ShaderNodeMix'); e.data_type='RGBA'; e.blend_type='MULTIPLY'; e.inputs[0].default_value=1; e.inputs[7].default_value=(1,.40,.11,1); L.new(dp.outputs[2],e.inputs[6]); L.new(e.outputs[2],b.inputs['Emission Color']); pw=mth('MULTIPLY',im.outputs[0],62.0); L.new(pw,b.inputs['Emission Strength']); m.cycles.emission_sampling='NONE'
    # ripples flatten toward grazing view (iz), where they would be finer than a pixel and sparkle
    # still water with a breath of wind, and rings that run out from the lift-off point (values 'amp' and 'ph' are keyed)
    cd=N.new('ShaderNodeCameraData'); iz=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Incoming'],iz.inputs[0]); fade=mth('MULTIPLY',rng(cd.outputs['View Distance'],4,60,1,.10),rng(iz.outputs[2],.045,.15,0,1)); w1=tex('ShaderNodeTexNoise',3.2,3); L.new(P,w1.inputs['Vector']); sp=N.new('ShaderNodeSeparateXYZ'); L.new(P,sp.inputs[0]); R=mth('SQRT',mth('ADD',mth('POWER',sp.outputs[0],2.),mth('POWER',sp.outputs[1],2.))); amp=N.new('ShaderNodeValue'); amp.name='amp'; amp.outputs[0].default_value=0; ph=N.new('ShaderNodeValue'); ph.name='ph'; ph.outputs[0].default_value=0; fr=N.new('ShaderNodeValue'); fr.name='front'; fr.outputs[0].default_value=0
    wn=tex('ShaderNodeTexNoise',1.1,2); L.new(P,wn.inputs['Vector']); Rw=mth('MULTIPLY_ADD',wn.outputs[0],.9,R); s1=mth('SINE',mth('SUBTRACT',mth('MULTIPLY',Rw,9.5),ph.outputs[0])); s2=mth('MULTIPLY',mth('SINE',mth('SUBTRACT',mth('MULTIPLY',R,17.0),mth('MULTIPLY',ph.outputs[0],1.35))),.4); env=mth('SUBTRACT',1.,mth('SMOOTH_MIN',1.,mth('MAXIMUM',0.,mth('MULTIPLY',mth('SUBTRACT',R,fr.outputs[0]),.55)),.2)); rip=mth('MULTIPLY',mth('MULTIPLY',mth('ADD',s1,s2),env),amp.outputs[0]); h=mth('ADD',mth('MULTIPLY',w1.outputs[0],.55),rip)
    bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.008; L.new(h,bp.inputs['Height']); L.new(fade,bp.inputs['Strength']); L.new(bp.outputs[0],b.inputs['Normal']); L.new(mth('MULTIPLY_ADD',mth('SUBTRACT',rng(k,.3,.9,.015,.32),.015),rng(iz.outputs[2],.045,.15,0,1),.004),b.inputs['Roughness']); return m
def flat(az=180,light=1.0,expo=1.0):
    """mirror flat at dusk; the last glow sits at az"""
    sky('qwantani_dusk_2_puresky',az,.36*expo,.55*light,(1,.42,.36),el=4,amb=1.0,cap=6,tint=(1.10,.86,1.02),angle=9)
    for o in bpy.data.objects:                       # the sun lamp lights, but the water must not show its disc
        if o.type=='LIGHT' and o.data.type=='SUN': o.visible_glossy=False
    w=water(); bpy.ops.mesh.primitive_plane_add(size=9000); g=bpy.context.object; g.name='water'; g.data.materials.append(w); rk=rock_mat(); haze(rk,(.30,.20,.30),520,.95); mountains(1500,120,14,(-180,180),rk); rk2=rock_mat(); haze(rk2,(.42,.27,.36),520,.97); mountains(3000,300,23,(-180,180),rk2); return w
def rip(w,pts_amp,rate=.55,f0=0,speed=.22,N=100):
    n=w.node_tree.nodes
    for f in range(0,N+2):
        n['ph'].outputs[0].default_value=(f-f0)*rate; n['ph'].outputs[0].keyframe_insert('default_value',frame=f); n['front'].outputs[0].default_value=max(0,(f-f0)*speed); n['front'].outputs[0].keyframe_insert('default_value',frame=f); n['amp'].outputs[0].default_value=pts_amp(f); n['amp'].outputs[0].keyframe_insert('default_value',frame=f)
def flick(f,s=0): return 1+.07*math.sin(f*1.13+s)+.05*math.sin(f*2.41+1.3*s)+.03*math.sin(f*.37)
def burn(c,N,on=lambda f:1.0,lean=lambda f:0.0,yaw=0,p=5.0,seed=0):
    """keys flame shape, lamp and wax glow. on 0..1, lean in degrees towards yaw"""
    fl,lp=c['flame'],c['lamp']; fl.rotation_mode='XYZ'
    for f in range(0,N+2):
        k=on(f); s=max(.001,k); q=flick(f,seed); fl.scale=(s*(1.02-.05*q),s*(1.02-.05*q),s*1.25*(.55+.45*q)*(1-.35*min(1,abs(lean(f))/70))); L_=math.radians(lean(f)+2.2*math.sin(f*.31+seed)); fl.rotation_euler=(L_*math.cos(yaw),L_*math.sin(yaw),0) if yaw else (L_,math.radians(2*math.sin(f*.43)),0); lp.data.energy=p*k*q; c['gain'].inputs[1].default_value=14*(.8+.2*q); c['glow'].inputs[1].default_value=1.6*k*q
        fl.keyframe_insert('scale',frame=f); fl.keyframe_insert('rotation_euler',frame=f); lp.data.keyframe_insert('energy',frame=f); c['glow'].inputs[1].keyframe_insert('default_value',frame=f)
    linear(fl)
def dinner(petal=True):
    e,c,T=table(TB); bud(e,(.115,.150,T),(.030,-.020)); 
    if petal: petals(9,lambda r:(TB.x+r.uniform(-.26,.26),TB.y+r.uniform(-.02,.28),T+.006),velvet('vp'),4); petals(46,lambda r:(TB.x+r.gauss(0,1.0),TB.y+r.gauss(-.2,.9),.006),bpy.data.materials['vp'],9)
    bentwood(None,(TB.x+.03,TB.y-.72,0),math.radians(4)); return e,c,T
def blade_dir(o):
    """direction of the blade line in the prop's own plane (line average, so either tip counts the same)"""
    v=np.array([tuple(q.co) for q in o.data.vertices])[:,:2]; r=np.hypot(*v.T); k=v[r>r.max()*.85]; a=np.arctan2(k[:,1],k[:,0]); return .5*math.atan2(np.sin(2*a).mean(),np.cos(2*a).mean())
def parked(): 
    c=Craft()
    for i,o in enumerate(c.props): o.rotation_mode='XYZ'; o.rotation_euler.z=math.radians(i*37+12)
    return c
# ---------------------------------------------------------------- 1. the candle
@shot('v01',75)
def v01(sc,N):
    flat(178); parked(); e,c,T=dinner(); lanterns(LAMPS); burn(c,N,lambda f:back(prog(f,3,16),2.2),p=5.5)
    area('soft',(-1.6,-4.6,1.9),(0,-3.3,.85),1.2,9,(1,.70,.62)); cam=camera(58,1.7); P=TB+V((0,.115,T+.30))
    cam_anim(cam,N,mix((.20,-4.30,1.16),(.40,-4.72,1.20),smooth),mix((.035,-3.26,.965),(.03,-3.20,.93),smooth),focus=lambda u:(0.0,-3.24,1.03))
# ---------------------------------------------------------------- 2. table for one
@shot('v02',60)
def v02(sc,N):
    flat(178); parked(); e,c,T=dinner(); lanterns(LAMPS); burn(c,N,p=7); area('key',(3.2,-6.5,3.4),(0,-1.4,.7),2.2,70,(1,.66,.52)); area('cool',(4.5,2.5,2.6),(0,-.2,.8),2.0,45,(.62,.70,1))
    cam=camera(35,3.2); cam_anim(cam,N,mix((6.9,-4.3,.78),(7.5,-3.9,.88),lambda u:u),mix((0,-1.62,.82),(0,-1.50,.84),lambda u:u),focus=lambda u:(.2,-2.4,.8))
# ---------------------------------------------------------------- 3. reserved
@shot('v03',45)
def v03(sc,N):
    flat(178); parked(); e,c,T=dinner(); lanterns(LAMPS); burn(c,N,p=6)
    tent(None,(.030,.085,.262),(0,0,math.radians(7))); r=link(bpy.data.objects.new('loose',None)); r.location=(-.165,-.045,.266); r.rotation_euler=(0,0,math.radians(-86)); st=mat('stem2',(.035,.095,.022),0,.5); rod('s',[(0,0,.010),(0,.08,.008),(.004,.17,.014),(0,.222,.028)],.0030,st,parent=r); rose_head(velvet(),.046,r,(0,.226,.032),(math.radians(-58),0,.3)); calyx(st,r,(0,.224,.030),(math.radians(-58),0,0),.040); leaf(st,r,(0,.07,.012),1.1,1.2); leaf(st,r,(0,.12,.012),-1.2)
    area('key',(-.55,-1.35,2.1),(0,.05,.3),.45,19,(1,.70,.50)); area('rim',(1.3,.5,1.9),(0,.1,.4),.7,14,(1,.50,.46)); cam=camera(64,2.6); cam_anim(cam,N,mix((.19,-.70,1.16),(.14,-.64,1.09),lambda u:u),mix((.0,.05,.335),(.0,.05,.32),lambda u:u),focus=lambda u:(.03,.02,.30))
# ---------------------------------------------------------------- 4. take the seat
@shot('v04',30)
def v04(sc,N):
    w=flat(-90); c=Craft(); e,cd,T=dinner(); lanterns(LAMPS); burn(cd,N,lean=lambda f:26*smooth(prog(f,17,30)),p=6)
    A0=[math.radians(a)-blade_dir(o) for a,o in zip((-16,9,14,-21,22,-8,11,-13),c.props)]      # parked spread left and right, not end-on to the lens
    def fn(f):
        for i,o in enumerate(c.props): o.rotation_mode='XYZ'; o.rotation_euler.z=A0[i]+math.radians((1 if i%2 else -1)*.42*max(0,f-15)**2)
    animate(1,N,fn,c.props); rip(w,lambda f:.9*smooth(prog(f,17,30)),f0=16,N=N); area('l',(1.9,1.4,2.2),(0,.4,.9),.8,40,(1,.60,.50)); area('r',(-1.9,1.4,2.2),(0,.4,.9),.8,26,(.70,.74,1)); cam=camera(21,4); u_=lambda f:smooth(prog(f,-5,17))
    def cf(f): u=u_(f); cam.location=V((0,2.35,1.22)).lerp(EYE,u); aim(cam,(0,-3,lerp(1.02,.80,u)))
    animate(1,N,cf,[cam])
    for f in range(0,N+2): cam.data.dof.focus_distance=lerp(1.8,3.6,u_(f)); cam.data.dof.keyframe_insert('focus_distance',frame=f)
# ---------------------------------------------------------------- 5. the candle goes out
@shot('v05',30)
def v05(sc,N):
    w=flat(-60); e,c,T=dinner(petal=False); lanterns(LAMPS); OUT=15; burn(c,N,lambda f:1 if f<OUT-3 else max(0,(OUT-f)/3)*(.6+.4*(f%2)),lambda f:18+42*smooth(prog(f,2,OUT))+9*math.sin(f*2.1),p=5.5); mt=velvet('vp'); O=petals(26,lambda r:(TB.x+r.uniform(-.30,.30),TB.y+r.uniform(-.1,.30),T+.008),mt,12); rn=rnd(5); K=[(o.location.copy(),V((rn.uniform(-.35,.35),rn.uniform(-2.0,-.9),rn.uniform(.25,1.25))),rn.uniform(3,13),[rn.uniform(-9,9) for _ in range(3)],o.rotation_euler.copy()) for o in O]
    def fn(f):
        for o,(p,v,b,sp,r0) in zip(O,K): t=max(0,f-b)/24; o.location=p+v*t+V((.10*math.sin(t*7+b),0,-.55*t*t+.05*math.sin(t*9+b))); o.rotation_euler=[a+q*t for a,q in zip(r0,sp)]
    animate(1,N,fn,O); smoke(TB+V((0,.115,T+c['z']+.012)),OUT,N); area('soft',(1.5,-2.2,1.8),(0,-3.2,.95),1.0,11,(1,.66,.60)); cam=camera(62,2.0); cam_anim(cam,N,mix((-.62,-2.44,1.13),(-.58,-2.46,1.14),lambda u:u),mix((.02,-3.30,1.04),(.02,-3.32,1.06),lambda u:u),focus=lambda u:(0,-3.235,1.04))
def smoke(p,f0,N):
    """the thread a candle leaves: a lit ribbon that curls and drifts with the wash"""
    m=bpy.data.materials.new('smoke'); m.use_nodes=True; nt=m.node_tree; N_,L=nt.nodes,nt.links; N_.clear(); o=N_.new('ShaderNodeOutputMaterial'); x=N_.new('ShaderNodeMixShader'); t=N_.new('ShaderNodeBsdfTransparent'); e=N_.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.90,.94,1); e.inputs[1].default_value=1.05; at=N_.new('ShaderNodeAttribute'); at.attribute_name='a'; L.new(at.outputs['Fac'],x.inputs[0]); L.new(t.outputs[0],x.inputs[1]); L.new(e.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0]); n=60; k=9; m.cycles.emission_sampling='NONE'
    for f in range(f0-1,N+1):
        age=(f-f0+1)/24; H_=.85*age+.03; Vt=[];A_=[]
        for i in range(n):
            u=i/(n-1); q=age*(1-u); y=-.30*u*age*(.4+u); X=-.07*age*u+.020*math.sin(u*7-q*11)*u**.7*(1+age*2); z=H_*u**.8; wd=(.0030+.042*u*age); a=.55*(1-u)**.7*(1-math.exp(-u*30))*min(1,age*7)
            for j in range(k): s=2*j/(k-1)-1; Vt.append((p.x+X+s*wd*math.cos(u*4+f*.10),p.y+y+s*wd*math.sin(u*4+f*.10),p.z+z)); A_.append(a*(1-s*s)**1.5)
        ob=mesh('sm',Vt,[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(n-1) for j in range(k-1)],m); at_=ob.data.attributes.new('a','FLOAT','POINT'); at_.data.foreach_set('value',np.array(A_,'f4'))
        for g,h in((f-1,True),(f,False),(f+1,True)): ob.hide_render=h; ob.keyframe_insert('hide_render',frame=g)
# ---------------------------------------------------------------- 6. lift-off, from the seat
@shot('v06',45)
def v06(sc,N):
    w=flat(-90); c=Craft(smear=True); c.spin(1,N,83); e,cd,T=dinner(petal=False); burn(cd,N,lambda f:0,p=0); lanterns(LAMPS); rip(w,lambda f:1.0,f0=-22,N=N); area('l',(1.9,1.4,2.2),(0,.4,.9),.8,30,(1,.60,.50)).parent=c.root; area('r',(-1.9,1.4,2.2),(0,.4,.9),.8,20,(.70,.74,1)).parent=c.root
    def fn(f): u=prog(f,-6,52); c.root.location=(.35*math.sin(u*2),-1.2*u*u,11.5*u**2.1); c.root.rotation_euler=(math.radians(cat([(0,-1),(14,-3),(30,6),(46,13)],f)+.35*math.sin(f*2.1)),math.radians(1.1*math.sin(f*.21)),math.radians(2*math.sin(u*2)))
    animate(1,N,fn,[c.root]); cam=camera(21,5); cam.parent=c.root
    def cf(f): cam.location=EYE+V((.003*math.sin(f*2.9),0,.004*math.sin(f*3.7))); aim(cam,(0,-3,lerp(.80,.62,smooth(prog(f,1,N)))))
    animate(1,N,cf,[cam]); cam.data.dof.focus_distance=7
# ---------------------------------------------------------------- 7. from up here it is a heart (the title sits inside it)
@shot('v07',135)
def v07(sc,N):
    w=flat(-90); e,cd,T=dinner(petal=False); burn(cd,N,lambda f:0,p=0); lanterns(LAMPS); me=bpy.data.meshes.new('pbox'); me.from_pydata([(TB.x+x*2.7,TB.y-.2+y*2.7,z) for z in(0,T) for x in(-1,0,1) for y in(-1,0,1)],[],[]); link(bpy.data.objects.new('pbox',me)).hide_render=True   # the downwash of v05 took the petals; pbox marks the area to patch
    # seen from straight above, four cloth corners + rose, candle and cloche read as a cat's face: draw the corners in and turn table and chair
    co=next(o for o in e.children if o.name.startswith('cloth')); q=np.empty(len(co.data.vertices)*3); co.data.vertices.foreach_get('co',q); q=q.reshape(-1,3); r=np.hypot(q[:,0],q[:,1]); k=np.where(r>.40,(.40+(r-.40)*.12)/np.maximum(r,1e-6),1); q[:,0]*=k; q[:,1]*=k; co.data.vertices.foreach_set('co',q.ravel()); co.data.update()
    TH=math.radians(118); e.rotation_euler.z+=TH; ch=bpy.data.objects['chair']; d=V(ch.location)-TB; ch.location=TB+V((d.x*math.cos(TH)-d.y*math.sin(TH),d.x*math.sin(TH)+d.y*math.cos(TH),d.z)); ch.rotation_euler.z+=TH
    rip(w,lambda f:2.6*(1-.55*smooth(prog(f,20,120))),rate=.42,f0=-30,speed=.16,N=N); cam=camera(28)
    def cf(f): u=smooth(prog(f,-14,74))**.80; h=lerp(3.6,44.0,u)+1.4*prog(f,60,N); cam.location=(lerp(.5,0,u),lerp(-1.4,HC[1]-.1,u),h); cam.rotation_mode='XYZ'; cam.rotation_euler=(math.radians(lerp(9,0,u)),0,math.radians(lerp(-38,0,smooth(prog(f,-14,84)))))
    animate(1,N,cf,[cam])
# ============================================================ driver
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('--f',default=''); ap.add_argument('--w',type=int,default=1600); ap.add_argument('--spp',type=int,default=8); ap.add_argument('--out',default=f'{SP}/frames/valentine'); ap.add_argument('--tag',default=''); ap.add_argument('--patch',action='store_true'); a=ap.parse_args()
    fn,N=S[a.shot]; sc=reset(a.w,round(a.w*9/16),spp=a.spp,bounces=5); sc.cycles.diffuse_bounces=1; sc.cycles.glossy_bounces=3; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=64; sc.cycles.min_transparent_bounces=64; sc.render.motion_blur_shutter=.45
    fn(sc,N); fr=[int(x) for x in a.f.split(',')] if a.f else range(1,N+1); os.makedirs(f'{a.out}/{a.shot}{a.tag}',exist_ok=True)
    for f in fr:
        p=f'{a.out}/{a.shot}{a.tag}/{f:04d}.exr'
        if os.path.exists(p) and not a.tag: continue
        if a.patch: import patch; t=time.time(); k=patch.frame(sc,f,f'{SP}/frames/valentine/{a.shot}/{f:04d}.exr',p,'pbox' not in bpy.data.objects,('pbox',) if 'pbox' in bpy.data.objects else patch.COWLS); print('P',a.shot,f,round(k,3),round(time.time()-t,1),flush=True); continue   # only the cowls, blended into the finished frame
        sc.frame_set(f); sc.render.filepath=p+'.part.exr'; t=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.part.exr',p); print('F',a.shot,f,round(time.time()-t,1),flush=True)
